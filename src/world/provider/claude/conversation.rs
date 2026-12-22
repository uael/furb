//! One conversation of the claude command line: what it is fixed at, where it stands, the turns
//! that furb writes for its first process to resume, and each turn, which writes to its process
//! only what the command line has not heard and settles what that turn came to.
use base16ct::lower;
use std::{
  borrow::Cow,
  env,
  path::{Path, PathBuf},
  time::{Duration, Instant},
};

use rig_core::{
  completion::{CompletionError, CompletionResponse},
  message::{
    AssistantContent, DocumentSourceKind, Message, MimeType, ReasoningContent, UserContent,
  },
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use tokio::io::AsyncWriteExt;

use super::{
  Deltas, Error, Program, discover, error, failed, keeper,
  process::{GRACE, Line, Process, Spend, absent, exited, last, stalled},
  protocol::{Event, Finished, Reply, Spent, unexplained},
  refused, worded,
};
use crate::world::provider::{self, answer::counted};
use crate::world::{
  disk::{self, Access},
  provider::{ENV_THINKING, uuid},
};
use std::cmp::Reverse;
use std::fs;
use std::mem;
use std::slice;
use tokio::process;
use tokio::time;

/// The flag by which the command line records its system prompt once for a conversation.
const SNAPSHOT: &str = "--system-prompt-snapshot";

/// The folder of furb in the temporary directory, which holds the directory that each process runs
/// in, the system prompts, the kept conversations and the config dir of each account of a token.
pub(super) fn folder() -> PathBuf {
  env::temp_dir().join("furb-claude")
}

/// The directory that each process runs in: a folder of furb, where the command line finds the
/// memory of no project, and keeps the conversations of furb under one name.
pub(super) fn home() -> Result<PathBuf, CompletionError> {
  let folder = folder();
  fs::create_dir_all(&folder)
    .and_then(|()| fs::canonicalize(&folder))
    .map_err(|no| failed(format!("{} was not made: {no}", folder.display())))
}

/// The file that holds a system prompt, which the command line reads by `--system-prompt-file`, so
/// the command line of a process stays short and `ps` shows it whole. The file stands in the
/// temporary directory under the digest of the prompt, so every process of one prompt reads the one
/// file, and a new file lands whole by a rename.
fn prompt_file(system: &str) -> Result<PathBuf, CompletionError> {
  let folder = folder();
  let file =
    folder.join(format!("{}.md", lower::encode_string(&Sha256::digest(system.as_bytes()))));
  if !file.is_file() {
    disk::write(&file, system.as_bytes(), Access::Shared).map_err(|no| failed(no.to_string()))?;
  }
  Ok(file)
}

/// One conversation of the command line: what it is fixed at, its id, where it stands, and its
/// process. A turn keeps it in a file for a later keeper of its command line, as [`super::keeper`]
/// says, with neither its name nor its system, which its key gives, nor what holds for one turn or
/// one process.
#[derive(Serialize, Deserialize)]
#[expect(
  clippy::unsafe_derive_deserialize,
  reason = "only the expansion of tokio::select! in listened holds unsafe, which reads no field"
)]
pub(super) struct Conversation {
  #[serde(skip)]
  pub(super) name: String,
  #[serde(skip)]
  pub(super) system: String,
  /// The id of the conversation, which the command line keeps it under.
  pub(super) id: String,
  /// The conversation that the first process of this one forks.
  pub(super) parent: Option<String>,
  /// The account that the processes of this conversation run as, which its config dir keeps the
  /// conversation for.
  pub(super) account: Option<usize>,
  /// Whether a process of this conversation stood, so the next resumes it.
  pub(super) resumed: bool,
  /// The config dir of the account of this conversation, none for the default one: the command line
  /// keeps its conversations there, and a first process finds there the turns that it resumes.
  pub(super) store: Option<PathBuf>,
  /// The messages the command line heard, as their meaning alone, the reply of the last turn among
  /// them.
  pub(super) chain: Vec<String>,
  /// The message of a turn that came to no reply, in the blocks that its line held, which the next
  /// request may give again, whole or grown at its end.
  #[serde(default)]
  asked: Option<Message>,
  /// The messages of the last request, which a request that follows it continues.
  #[serde(skip)]
  requested: Vec<String>,
  #[serde(skip)]
  pub(super) process: Option<Process>,
  #[serde(skip, default = "Instant::now")]
  pub(super) used: Instant,
  /// Whether a block of this conversation holds the mark of the cache that ends the turns before
  /// the stand of its chain, as a fork holds each block of the conversation it forks.
  pub(super) marked: bool,
  /// What the command line holds of this conversation, entry by entry, which the first process of
  /// a conversation that replaces this one resumes as far as the two share their turns.
  pub(super) said: Vec<Said>,
  /// What the request of each turn that failed read, which the next turn that comes to a result
  /// pays. A turn that streams leaves none here: its stream told the reader what its request read,
  /// as [`Reply::billed`] says, and the reader pays it.
  #[serde(skip)]
  unpaid: Vec<Unpaid>,
  /// The model that the API says wrote the reply of the last turn that came to a result.
  #[serde(skip)]
  wrote: Option<String>,
}

/// What a request read as far as its stream said: the model that read it and its usage. The command
/// line counts no cost for a request of a turn that came to no result, though the API read its
/// prompt.
pub(super) struct Unpaid {
  pub(super) model: Option<String>,
  pub(super) spent: Spent,
}

impl Unpaid {
  /// What it cost at the price that the catalog gives its model, with a write of the cache at the
  /// price of the time that the mark of the cache lasts: twice a fresh read for an hour.
  pub(super) fn cost(&self) -> f64 {
    let model = self.model.as_deref().unwrap_or_default();
    // The command line runs the models of Anthropic, which the catalog lists under that provider.
    let Some([fresh, out, cached, cache]) = provider::catalog::priced("anthropic", model) else {
      return 0.0;
    };
    let write = if lasting() == "1h" { 2.0 * fresh } else { cache };
    let Spent { input, output, cache_read, cache_creation } = &self.spent;
    let read = counted(*input) * fresh + counted(*cache_read) * cached;
    (read + counted(*output) * out + counted(*cache_creation) * write) / 1e6
  }
}

impl Conversation {
  pub(super) fn new(name: &str, system: &str, id: String) -> Self {
    Self {
      name: name.to_owned(),
      system: system.to_owned(),
      id,
      account: None,
      parent: None,
      resumed: false,
      store: None,
      chain: Vec::new(),
      asked: None,
      requested: Vec::new(),
      process: None,
      used: Instant::now(),
      marked: false,
      said: Vec::new(),
      unpaid: Vec::new(),
      wrote: None,
    }
  }

  /// A new conversation under a new id, on the same account and in the same config dir, which knows
  /// what the command line held of the one that it replaces, and its message that has no reply.
  fn renew(&mut self) -> Result<(), CompletionError> {
    let id = uuid()?;
    let (account, store, said) = (self.account, self.store.take(), mem::take(&mut self.said));
    let (unpaid, asked) = (mem::take(&mut self.unpaid), self.asked.take());
    *self = Self::new(&self.name, &self.system, id);
    self.unpaid = unpaid;
    self.asked = asked;
    self.account = account;
    self.store = store;
    self.said = said;
    Ok(())
  }

  /// Write the turns before the last message as a conversation of the command line under the id of
  /// this one, with the role of each, which the first process of this one resumes, after the
  /// context that [`context`] gives. It says whether it wrote a turn.
  fn seed(&mut self, past: &[Message]) -> Result<bool, CompletionError> {
    let at = home()?;
    let store = self.store()?;
    let cwd = at.to_string_lossy();
    let name: String =
      cwd.chars().map(|one| if one.is_ascii_alphanumeric() { one } else { '-' }).collect();
    let now = jiff::Timestamp::now().to_string();
    let meaning = self.resumes(past)?;
    if self.said.iter().all(|one| one.content.is_empty()) {
      return Ok(false);
    }
    let folder = store.join("projects").join(name);
    let (mut lines, mut parent) = (Vec::new(), None);
    let told = context(&folder, &self.name);
    let named = told.iter().find_map(|one| one.pointer("/attachment/identity/modelId")?.as_str());
    let named = named.map(str::to_owned);
    for mut entry in told {
      let id = uuid()?;
      if let Some(fields) = entry.as_object_mut() {
        let chained =
          [("uuid", json!(id)), ("parentUuid", json!(parent)), ("sessionId", json!(self.id))];
        fields.extend(chained.map(|(key, value)| (key.to_owned(), value)));
        fields.insert("cwd".to_owned(), json!(cwd));
      }
      // A value writes to a Vec with no fault.
      serde_json::to_writer(&mut lines, &entry).ok();
      lines.push(b'\n');
      parent = Some(id);
    }
    for Said { role, content, model, .. } in &self.said {
      if content.is_empty() {
        continue;
      }
      let id = uuid()?;
      let model = model.as_deref().or(named.as_deref());
      let model = model.filter(|_| matches!(role, Role::Assistant));
      let entry = Entry {
        kind: *role,
        uuid: &id,
        parent: parent.as_deref(),
        session: &self.id,
        cwd: &cwd,
        sidechain: false,
        user: "external",
        timestamp: &now,
        message: Turn { role: *role, content, model },
      };
      // A value writes to a Vec with no fault.
      serde_json::to_writer(&mut lines, &entry).ok();
      lines.push(b'\n');
      parent = Some(id);
    }
    let file = folder.join(format!("{}.jsonl", self.id));
    disk::write(&file, &lines, Access::Shared).map_err(|no| failed(no.to_string()))?;
    self.resumed = true;
    self.chain = meaning;
    Ok(true)
  }

  /// The config dir that keeps this conversation: the one of its account, else the one that the
  /// environment names, else `.claude` in the home.
  fn store(&self) -> Result<PathBuf, CompletionError> {
    Ok(match (&self.store, env::var_os("CLAUDE_CONFIG_DIR")) {
      (Some(dir), _) => dir.clone(),
      (None, Some(dir)) => PathBuf::from(dir),
      (None, None) => env::home_dir()
        .ok_or_else(|| failed("no home holds the config dir of claude"))?
        .join(".claude"),
    })
  }

  /// What the command line holds of this conversation once it resumes the turns before the last
  /// message: the entries of the conversation that it replaces as far as the two share their turns,
  /// as the command line held them, with the thought and the text that the model wrote, so the API
  /// reads them again from its cache, then each turn after them as the chain gives it. It gives the
  /// meaning of each of those turns.
  fn resumes(&mut self, past: &[Message]) -> Result<Vec<String>, CompletionError> {
    let meaning: Vec<String> = past.iter().map(canonical).collect();
    let (kept, covered) = shared(&self.said, &meaning);
    self.said.truncate(kept);
    self.marked = self
      .said
      .iter()
      .flat_map(|one| &one.content)
      .any(|block| block.get("cache_control").is_some());
    // The message of the user before the turn stand() ends what every chain of every record
    // shares, since the stand tells the chain where it stands, so its last block takes the mark of
    // the cache.
    let stand = past.iter().position(|one| match one {
      Message::Assistant { content, .. } => content
        .iter()
        .any(|block| matches!(block, AssistantContent::Text(text) if stands(&text.text))),
      _ => false,
    });
    let setup = stand
      .and_then(|at| past.iter().take(at).rposition(|one| matches!(one, Message::User { .. })));
    for (at, message) in past.iter().enumerate().skip(covered) {
      let (role, content): (Role, Vec<Value>) = match message {
        Message::System { .. } => continue,
        Message::User { content } => {
          let mut blocks: Vec<Value> = content.iter().map(said).collect::<Result<_, _>>()?;
          if Some(at) == setup
            && !self.marked
            && let Some(last) = blocks.last_mut().and_then(Value::as_object_mut)
          {
            last.insert("cache_control".to_owned(), json!({"type": "ephemeral", "ttl": lasting()}));
            self.marked = true;
          }
          (Role::User, blocks)
        }
        Message::Assistant { content, .. } => {
          (Role::Assistant, content.iter().flat_map(resumed).collect())
        }
      };
      let meaning = meaning.get(at).cloned().into_iter().collect();
      self.said.push(Said { start: at, meaning, role, content, model: None });
    }
    Ok(meaning)
  }

  /// One turn at what it spends: the messages that the command line has not heard, written as one
  /// line, and the reply it streams.
  ///
  /// A request that continues neither the reply of the last turn nor the last request begins a new
  /// conversation, and so does one that gives a turn of the model that the command line did not
  /// write, as the word of a reply that ended before its result, or a turn that a caller wrote. The
  /// command line takes no such turn on its input: it would read the word as a text of the user,
  /// after a reply of its own in place of the one that it lacks. The new conversation resumes each
  /// turn under its own role.
  ///
  /// The turn after one that came to no reply begins a new conversation too, since a process that
  /// resumes a message with no reply writes in its place that no response was requested, and a
  /// model that reads that reply writes it again. The new conversation gives that message once, in
  /// the blocks that the command line heard and then what it gained since, so the API reads the
  /// blocks that it heard from its cache.
  ///
  /// When the command line holds no conversation under the id that a process resumes, as when its
  /// file is gone, the turn rebuilds it once: a new conversation that resumes the messages of the
  /// request. When that fails too, the failure names the lost conversation and the failed rebuild.
  pub(super) async fn turn(
    &mut self,
    messages: &[Message],
    spend: Spend,
    run: &Run<'_>,
  ) -> Result<CompletionResponse, CompletionError> {
    let incoming: Vec<String> = messages.iter().map(canonical).collect();
    let last = incoming.len().saturating_sub(1);
    let mut given = Cow::Borrowed(messages);
    if let Some(grown) = self.grown(&incoming, messages.last())
      && let Some(one) = given.to_mut().last_mut()
    {
      *one = grown;
    }
    let continues = |held: &[String]| !held.is_empty() && incoming.starts_with(held);
    let start = if self.chain.is_empty() || continues(&self.chain) {
      Some(self.chain.len())
    } else {
      continues(&self.requested).then_some(self.requested.len())
    };
    let unheard = start
      .filter(|&at| at > 0)
      .and_then(|at| messages.get(at..))
      .is_some_and(|rest| rest.iter().any(|one| matches!(one, Message::Assistant { .. })));
    let mut delta: &[Message] = match start {
      // A request that gives again a turn that has a reply sends its last message once more.
      Some(at) if !unheard && !self.unanswered() => given.get(at.min(last)..).unwrap_or_default(),
      _ => {
        self.renew()?;
        &given
      }
    };
    let mut vanished = None;
    loop {
      let mut outcome = Outcome::new(&incoming, given.last());
      let got = self.flight(delta, &spend, run, &mut outcome).await.map_err(worded);
      let got = got.map(|(response, process)| {
        let reply = Message::Assistant { id: None, content: response.choice.clone() };
        let content = response.choice.iter().flat_map(resumed).collect();
        outcome.replied = Some((canonical(&reply), content, self.wrote.take(), process));
        response
      });
      self.settle(outcome);
      match (got, &vanished) {
        (Err(no), None) if matches!(error(&no), Some(Error::Lost(_))) => {
          vanished = Some(self.id.clone());
          self.renew()?;
          delta = &given;
        }
        (Err(no), Some(old)) => {
          let n = messages.len();
          return Err(failed(format!(
            "Claude lost the conversation {old}, and the new one that furb rebuilt from the {n} messages of the \
             chain failed too: {no}"
          )));
        }
        (got, _) => return got,
      }
    }
  }

  /// Whether the last message that the command line holds has no reply, as after a turn that
  /// failed, that its reader dropped, or whose host ended in it.
  fn unanswered(&self) -> bool {
    self.said.last().is_some_and(|one| matches!(one.role, Role::User))
  }

  /// The last message of a request in the blocks that the command line heard of it, then what it
  /// gained since, when the turn that asked it came to no reply and each message before it is the
  /// same.
  fn grown(&self, incoming: &[String], now: Option<&Message>) -> Option<Message> {
    let last = incoming.len().saturating_sub(1);
    let (asked, now) = self.asked.as_ref().zip(now)?;
    let same = incoming.get(..last) == self.chain.get(..last);
    same.then(|| joined(asked, now)).flatten()
  }

  /// A process of the conversation at what it spends: a new one, a resumed one, or the fork of its
  /// parent.
  async fn start(
    &mut self,
    program: &Program,
    spend: &Spend,
    gone: Duration,
  ) -> Result<Process, CompletionError> {
    let print = ["-p", "--input-format", "stream-json", "--output-format", "stream-json"];
    let mut command = program.base_command(&print, true).map_err(|why| refused(why.into()))?;
    command.args(["--verbose", "--include-partial-messages", "--model", &self.name]);
    let prompt = prompt_file(&self.system)?;
    command.arg("--system-prompt-file").arg(&prompt);
    // Else a resumed or forked conversation sends the system prompt that its first request
    // recorded, and not this one. A command line that does not list the flag would refuse it, so it
    // gets none.
    if discover::lists(program, SNAPSHOT).await {
      command.args([SNAPSHOT, "off"]);
    }
    command.current_dir(home()?);
    // A completion needs no tool of the command line, as it needs no server of another and no
    // command of its own.
    command.args(["--tools", ""]);
    match (&self.parent, self.resumed) {
      (_, true) => command.args(["--resume", &self.id]),
      (Some(parent), false) => command.args(["--resume", parent, "--fork-session"]),
      (None, false) => command.args(["--session-id", &self.id]),
    };
    if let Some(effort) = &spend.effort {
      command.args(["--effort", effort]);
    }
    if let Some(most) = spend.thinking {
      command.env(ENV_THINKING, most.to_string());
    }
    // Else the command line adds to a message of the user the memory of the project and of the
    // user, and the file of each @path that the message holds, as the results of a tool.
    command.env("CLAUDE_CODE_DISABLE_AUTO_MEMORY", "1");
    command.env("CLAUDE_CODE_DISABLE_FILE_MENTIONS", "1");
    command.env("CLAUDE_CODE_DISABLE_ATTACHMENTS", "1");
    // Else the command line adds the CLAUDE.md files of the project and of the user to the context.
    command.env("CLAUDE_CODE_DISABLE_CLAUDE_MDS", "1");
    // Else the command line tells the model, after its first message, the directory, the system and
    // the shell that it runs in and that it has no tool, which are not those of the chain.
    command.env("CLAUDE_CODE_DISABLE_ENVIRONMENT_INFO", "1");
    pinned(&mut command);
    let process = Process::spawn(command, program, spend.clone(), gone).await?;
    self.resumed = true;
    Ok(process)
  }

  /// What a turn leaves: the conversation holds its request, what the command line heard of it, and
  /// its reply and the process that wrote it once the turn came to one. A turn that came to no
  /// reply leaves no process, since its stream stands at no boundary that a later turn can trust.
  /// What the command line heard is held from the moment it heard it, by [`Conversation::heard`],
  /// so a turn that is dropped before it settles leaves it too.
  fn settle(&mut self, outcome: Outcome<'_>) {
    self.requested = outcome.incoming.to_vec();
    if outcome.replied.is_none() {
      self.unpaid.extend(outcome.read);
    }
    if let Some(resumed) = outcome.restored {
      self.resumed = resumed;
    }
    if let Some((reply, content, model, process)) = outcome.replied {
      let start = self.chain.len();
      let meaning = vec![reply.clone()];
      self.said.push(Said { start, meaning, role: Role::Assistant, content, model });
      self.chain.push(reply);
      self.asked = None;
      self.process = Some(process);
    }
    self.used = Instant::now();
  }

  /// What the command line heard of a turn whose line it took: the conversation holds it at once,
  /// so that a turn dropped before it settles leaves it, and the next turn sends only what it
  /// gained. It gives what the conversation held before, which it holds again when the process
  /// found no program to run.
  fn heard(&mut self, outcome: &Outcome<'_>, line: Said) -> Heard {
    self.requested = outcome.incoming.to_vec();
    let said = self.said.len();
    self.said.push(line);
    Heard {
      said,
      chain: mem::replace(&mut self.chain, outcome.incoming.to_vec()),
      asked: mem::replace(&mut self.asked, outcome.asked.cloned()),
    }
  }

  /// One flight of a turn: the line of the messages that the command line has not heard, written to
  /// a process at what the turn spends, and the reply that it streams, with that process. The
  /// process stands apart from the conversation until the turn settles, so a turn that is dropped
  /// drops its process, and keeps what the command line heard.
  #[expect(
    clippy::too_many_arguments,
    reason = "a flight takes the messages that the command line has not heard and what the turn spends, beside the run and the outcome that each flight shares"
  )]
  async fn flight(
    &mut self,
    delta: &[Message],
    spend: &Spend,
    run: &Run<'_>,
    outcome: &mut Outcome<'_>,
  ) -> Result<(CompletionResponse, Process), CompletionError> {
    let held = self.process.take();
    // The command line takes no turn of the model on its input: it drops one, or reads it as text
    // of the user. So a first process resumes the turns before the last message from a conversation
    // that furb writes.
    let delta = match delta.split_last() {
      Some((last, past)) if !self.resumed && self.parent.is_none() && self.seed(past)? => {
        slice::from_ref(last)
      }
      _ => delta,
    };
    let before = self.resumed;
    let content = input(delta, &mut self.marked)?;
    // The client composed the turn, so the command line delivers its text as written: no file
    // mention, no slash command and no attachment pass at the start of the turn.
    let message = json!({"role": "user", "content": content});
    let line =
      format!("{}\n", json!({"type": "user", "message": message, "client_composed": true}));
    let start = outcome.incoming.len().saturating_sub(delta.len());
    let meaning = outcome.incoming.get(start..).unwrap_or_default().to_vec();
    let line_said = Said { start, meaning, role: Role::User, content, model: None };
    // A process spends what it started at, so a turn at another effort or another most of thought
    // ends it.
    let kept = held.and_then(|mut one| (one.spend == *spend && one.stands()).then_some(one));
    let mut process = match kept {
      Some(one) => one,
      None => self.start(run.program, spend, run.gone).await?,
    };
    // The stall bounds each wait of the turn: for the process to take its input, to write a line,
    // and to end once its stdout closed.
    let due = time::Instant::now() + run.stall;
    let Process { stdin, tail, .. } = &mut process;
    let wrote = async {
      stdin.write_all(line.as_bytes()).await?;
      stdin.flush().await
    };
    match time::timeout_at(due, tail.beside(wrote)).await {
      Ok(Ok(())) => {}
      Ok(Err(no)) => {
        // A process that took no input ended, and the failure says all that it wrote on its stderr.
        time::timeout(GRACE, process.tail.drained()).await.ok();
        let said = process.tail.said();
        if absent(&process.tail.kept) {
          outcome.restored = Some(before);
          let name = run.program.name();
          return Err(refused(Error::Missing(format!("{name} took no input: {no}{said}"))));
        }
        return Err(failed(format!("claude took no input: {no}{said}")));
      }
      Err(_) => return Err(stalled(run.stall, "")),
    }
    let was = self.heard(outcome, line_said);
    outcome.unheard = Some(was);
    // When the host ends in this turn, the file tells a later keeper that the message has no
    // reply.
    keeper::write(run.file, self).await;
    self.listened(process, run, outcome, before).await
  }

  /// The code of a process that closed its stdout but did not end yet, once it ends before the turn
  /// is due.
  async fn ended_by(
    process: &mut Process,
    due: time::Instant,
    stall: Duration,
    odd: &str,
  ) -> Result<Option<i32>, CompletionError> {
    let waited = process.tail.beside(process.child.wait());
    match time::timeout_at(due, waited).await {
      Ok(status) => Ok(status.ok().and_then(|one| one.code())),
      Err(_) => Err(stalled(stall, odd)),
    }
  }

  /// The response that the result of a turn ends the reply with, with the process that paid for it,
  /// or the failure that the result says.
  fn concluded(
    &mut self,
    result: &Finished,
    reply: Reply,
    mut process: Process,
  ) -> Result<(CompletionResponse, Process), CompletionError> {
    if let Some(session) = &result.session_id {
      session.clone_into(&mut self.id);
    }
    if result.is_error {
      let said = result.result.as_deref().filter(|one| !one.is_empty());
      return Err(failed(said.map_or_else(|| unexplained(result), str::to_owned)));
    }
    self.wrote.clone_from(&reply.model);
    let mut response = reply.response(result, &self.name, &self.id, &mut process.paid);
    // The cost that the result says holds the request of this turn, and no request of an earlier
    // turn that failed, which this turn pays.
    let owed: f64 = mem::take(&mut self.unpaid).iter().map(Unpaid::cost).sum();
    if let Some(raw) = response.raw.as_object_mut() {
      let cost = raw.get("cost").and_then(Value::as_f64).unwrap_or_default();
      raw.insert("cost".to_owned(), json!(cost + owed));
      if process.subscription {
        raw.insert("subscription".to_owned(), json!(true));
      }
    }
    Ok((response, process))
  }

  /// The reply that a process streams for the line that it heard, with that process. A process that
  /// found no program to run heard nothing, and the conversation is resumed as it was before the
  /// turn.
  #[expect(
    clippy::too_many_arguments,
    reason = "the reply takes the process that writes it and whether the conversation was resumed before the turn, beside the run and the outcome that each flight shares"
  )]
  async fn listened(
    &mut self,
    mut process: Process,
    run: &Run<'_>,
    outcome: &mut Outcome<'_>,
    before: bool,
  ) -> Result<(CompletionResponse, Process), CompletionError> {
    let mut reply = Reply::new(run.deltas);
    let mut odd = String::new();
    // Whether the process wrote a line, as a process that found no program to run writes none.
    let mut spoke = false;
    // The code of a process that ended. A process that it started may hold its stdout open, so the
    // turn sees the end of the process itself, and then reads what its stdout holds for a grace.
    let mut ended = None;
    let mut due = time::Instant::now() + run.stall;
    let code = loop {
      let heard = tokio::select! {
        line = process.tail.beside(process.out.line()) => line,
        status = process.child.wait(), if ended.is_none() => {
          ended = Some(status.ok().and_then(|one| one.code()));
          due = time::Instant::now() + GRACE;
          continue;
        }
        () = time::sleep_until(due) => {
          let Some(code) = ended else { return Err(stalled(run.stall, &odd)) };
          break code;
        }
      };
      let event = match heard {
        Line::Event(event) => *event,
        Line::Odd(text) => {
          spoke = true;
          last(&text).clone_into(&mut odd);
          continue;
        }
        Line::Over(Some(why)) => return Err(failed(why)),
        Line::Over(None) => {
          break if let Some(code) = ended {
            code
          } else {
            Self::ended_by(&mut process, due, run.stall, &odd).await?
          };
        }
      };
      spoke = true;
      if !matches!(event, Event::Other | Event::System { .. }) {
        due = time::Instant::now() + run.stall;
      }
      match event {
        Event::Limits { rate_limit_info } => run.program.told(&rate_limit_info)?,
        Event::Stream { event } => reply.streamed(&event),
        Event::Assistant { message } => reply.said(&message),
        Event::Result(result) => return self.concluded(&result, reply, process),
        Event::System { key: Some(key), served_by_anthropic } => {
          process.subscription = key == "none" && served_by_anthropic != Some(false);
        }
        Event::System { .. } | Event::ControlResponse { .. } | Event::Other => {}
      }
      outcome.read = reply.billed();
    };
    let (no, missing) = exited(code, &mut process.tail, run.program, spoke).await;
    if missing {
      self.unhear(outcome, before);
    }
    Err(no)
  }

  /// Puts the conversation back as it was before a turn that no program heard.
  fn unhear(&mut self, outcome: &mut Outcome<'_>, before: bool) {
    if let Some(was) = outcome.unheard.take() {
      (self.chain, self.asked) = (was.chain, was.asked);
      self.said.truncate(was.said);
    }
    outcome.restored = Some(before);
  }
}

/// The kinds of context that the command line tells a conversation once, at the first request of a
/// process whose conversation holds none of them.
const CONTEXT: [&str; 4] = ["environment", "model", "session_context", "date"];

/// How many of the newest conversations of a folder [`context`] reads at most.
const TOLD: usize = 8;

/// The context that the command line told the newest conversation of the model `name` that it keeps
/// in `folder`, as the last entry of each kind of [`CONTEXT`] in it. A seed holds them at its head:
/// else the command line adds them after the last message of the first request of its process,
/// where the model reads them as a message to answer, and where no later seed of the conversation
/// holds them, so the API reads none of the turns after them from its cache. A folder with no such
/// conversation gives none, and the first process of that store adds them once.
fn context(folder: &Path, name: &str) -> Vec<Value> {
  let Ok(entries) = fs::read_dir(folder) else { return Vec::new() };
  let mut files: Vec<_> = entries
    .flatten()
    .map(|one| one.path())
    .filter(|path| path.extension().is_some_and(|ext| ext == "jsonl"))
    .filter_map(|path| Some((fs::metadata(&path).ok()?.modified().ok()?, path)))
    .collect();
  files.sort_by_key(|one| Reverse(one.0));
  files
    .into_iter()
    .take(TOLD)
    .map(|(_, path)| told(&path, name))
    .find(|got| !got.is_empty())
    .unwrap_or_default()
}

/// The last entry of each kind of [`CONTEXT`] in the conversation of a file, none when the model
/// that it names is not `name`, since the command line adds a model that differs after the last
/// message. Each goes without the text that the command line rendered of it, which a build that let
/// it tell its environment kept there, so the command line renders each as its process does now.
fn told(file: &Path, name: &str) -> Vec<Value> {
  let Ok(text) = fs::read_to_string(file) else { return Vec::new() };
  let mut last: [Option<Value>; CONTEXT.len()] = Default::default();
  for line in text.lines().filter(|line| line.contains(r#""type":"attachment""#)) {
    let Ok(mut entry) = serde_json::from_str::<Value>(line) else { continue };
    if let Some(fields) = entry.as_object_mut() {
      fields.remove("rendered");
    }
    let kind = entry.pointer("/attachment/type").and_then(Value::as_str);
    if let Some(slot) =
      CONTEXT.iter().position(|one| Some(*one) == kind).and_then(|at| last.get_mut(at))
    {
      *slot = Some(entry);
    }
  }
  let model = last.iter().flatten().find_map(|one| one.pointer("/attachment/identity/modelId"));
  if model.and_then(Value::as_str).is_some_and(|id| !id.contains(name)) {
    return Vec::new();
  }
  last.into_iter().flatten().collect()
}

/// What a turn runs with: the program as the account of the turn, how long each wait of the turn
/// may go with no progress, how long a process waits for a program that is missing or does not run,
/// where the parts of the reply go as the command line writes them, and the file that keeps the
/// conversation for a later keeper.
pub(super) struct Run<'a> {
  pub(super) program: &'a Program,
  pub(super) stall: Duration,
  pub(super) gone: Duration,
  pub(super) deltas: Option<&'a Deltas>,
  pub(super) file: Option<&'a Path>,
}

/// What one flight of a turn came to, which [`Conversation::settle`] applies however the flight
/// ends.
struct Outcome<'a> {
  /// The messages of the request, as their meaning alone.
  incoming: &'a [String],
  /// The last message of the request, in the blocks that its line holds.
  asked: Option<&'a Message>,
  /// What the conversation held before the command line heard the line of the turn, once it heard
  /// it.
  unheard: Option<Heard>,
  /// Whether the conversation was resumed before the turn, which it is again when the process of
  /// the turn found no program to run, since the command line then holds nothing of the turn.
  restored: Option<bool>,
  /// The reply of the turn, as its meaning alone, and the process that wrote it.
  replied: Option<(String, Vec<Value>, Option<String>, Process)>,
  /// What the request of the turn read as far as its stream said.
  read: Option<Unpaid>,
}

impl<'a> Outcome<'a> {
  /// A flight of these messages that came to nothing yet.
  fn new(incoming: &'a [String], asked: Option<&'a Message>) -> Self {
    Self { incoming, asked, unheard: None, restored: None, replied: None, read: None }
  }
}

/// A turn of a conversation as the command line keeps it, under the names that it reads.
#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct Entry<'a> {
  #[serde(rename = "type")]
  kind: Role,
  uuid: &'a str,
  #[serde(rename = "parentUuid")]
  parent: Option<&'a str>,
  #[serde(rename = "sessionId")]
  session: &'a str,
  cwd: &'a str,
  #[serde(rename = "isSidechain")]
  sidechain: bool,
  #[serde(rename = "userType")]
  user: &'a str,
  timestamp: &'a str,
  message: Turn<'a>,
}

/// The message of a turn: its role, what it holds, and the model that wrote a reply. The command
/// line drops each thought of a reply that names no model, or another model than its own, when it
/// resumes a conversation, so a seed with no model sends the turns without the thoughts that the
/// API cached. A reply that the conversation kept with no model, as one kept by an earlier build,
/// takes the model that the context of the store names.
#[derive(Serialize)]
struct Turn<'a> {
  role: Role,
  content: &'a [Value],
  #[serde(skip_serializing_if = "Option::is_none")]
  model: Option<&'a str>,
}

/// An entry of a conversation as the command line holds it: its role, its blocks, and the messages
/// of the chain that it says, from the place of the first of them. A reply says the message that
/// the model wrote, and a line of input says each message of the turn that it holds.
#[derive(Clone, Serialize, Deserialize)]
pub(super) struct Said {
  start: usize,
  meaning: Vec<String>,
  role: Role,
  content: Vec<Value>,
  /// The model that wrote a reply, as the API names it, which a seed gives the command line.
  #[serde(default)]
  model: Option<String>,
}

/// Who says an entry, under the name that the command line reads.
#[derive(Clone, Copy, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
enum Role {
  User,
  Assistant,
}

/// How many entries of what a conversation held say the messages of a request as they stand, and
/// how many of those messages they say. An entry that says other messages counts once a later entry
/// that counts says each of them again, as the line that holds the turn that the chain gave in
/// place of the reply before it.
fn shared(said: &[Said], meaning: &[String]) -> (usize, usize) {
  let (mut kept, mut covered) = (0, 0);
  for (at, one) in said.iter().enumerate() {
    if one.start > covered {
      break;
    }
    let end = one.start + one.meaning.len();
    if meaning.get(one.start..end) == Some(one.meaning.as_slice()) {
      (kept, covered) = (at + 1, end);
    } else if said.get(at + 1).is_none_or(|next| next.start > one.start) {
      break;
    }
  }
  (kept, covered)
}

/// What a conversation held of what the command line heard: the messages, and the last message that
/// came to no reply.
struct Heard {
  said: usize,
  chain: Vec<String>,
  asked: Option<Message>,
}

/// The blocks of the one line of input that holds every message the command line has not heard: an
/// earlier turn framed as such, and the last message of the user as itself.
fn input(messages: &[Message], marked: &mut bool) -> Result<Vec<Value>, CompletionError> {
  let mut content = Vec::new();
  for (at, message) in messages.iter().enumerate() {
    let (you, blocks): (bool, Vec<Value>) = match message {
      Message::System { .. } => continue,
      Message::User { content } => (false, content.iter().map(said).collect::<Result<_, _>>()?),
      Message::Assistant { content, .. } => {
        let blocks = content.iter().map(|one| match one {
          AssistantContent::Text(text) => Ok(Some(json!({"type": "text", "text": text.text}))),
          AssistantContent::Reasoning(_) => Ok(None),
          _ => Err(failed("The claude command line takes no tool call and no image of its own.")),
        });
        (true, blocks.collect::<Result<Vec<_>, _>>()?.into_iter().flatten().collect())
      }
    };
    if you || at + 1 < messages.len() {
      let who = if you { "you" } else { "user" };
      content.push(json!({"type": "text", "text": format!("[earlier turn: {who}]\n")}));
    }
    content.extend(blocks);
  }
  if content.is_empty() {
    return Err(failed("There is no new message for Claude."));
  }
  cached(&mut content, marked);
  Ok(content)
}

/// The blocks of a message that the command line heard, then what the message that a request gives
/// at its place gained at its end: the text after the text that it heard, and the blocks after the
/// blocks that it heard. It is none when the message changed other than at its end.
fn joined(heard: &Message, now: &Message) -> Option<Message> {
  let (Message::User { content: heard }, Message::User { content: now }) = (heard, now) else {
    return None;
  };
  let (mut rest, mut left) = (now.iter(), "");
  for one in heard {
    let UserContent::Text(was) = one else {
      if rest.next() != Some(one) {
        return None;
      }
      continue;
    };
    if left.is_empty() {
      let Some(UserContent::Text(next)) = rest.next() else { return None };
      left = &next.text;
    }
    left = left.strip_prefix(was.text.as_str())?.trim_start();
  }
  let text = (!left.is_empty()).then(|| UserContent::text(left));
  let content = heard.iter().cloned().chain(text).chain(rest.cloned()).collect();
  Some(Message::User { content })
}

/// The life of each mark of the cache in a request of the command line: an hour, or five minutes
/// when `FORCE_PROMPT_CACHING_5M` forces it on the command line, which no other setting overrides.
/// The API refuses a request that puts a mark of an hour after one of minutes, and the command line
/// marks its system prompt before the messages and the last message after them, so the mark that a
/// conversation writes lives as long as the marks of the command line in each of its requests.
pub(super) fn lasting() -> &'static str {
  if env::var_os("FORCE_PROMPT_CACHING_5M").is_some_and(|one| !one.is_empty()) {
    "5m"
  } else {
    "1h"
  }
}

/// The command line pinned to the life of [`lasting`] in each of its requests. Unpinned, it marks
/// for an hour the turns of a subscription within its limits alone, and for five minutes its
/// compaction, its turns past the limits and every turn on a key of the API, so a mark of an hour
/// in a message made its compaction fail.
fn pinned(command: &mut process::Command) {
  command.env("CLAUDE_CODE_PROMPT_CACHE_TTL", lasting());
  command.env("CLAUDE_CODE_SUBAGENT_PROMPT_CACHE_TTL", lasting());
  command.env_remove("CLAUDE_CODE_MESSAGES_PROMPT_CACHE_TTL");
}

/// The blocks of a message with the block before the turn `stand()` in a conversation marked for
/// the cache: the turns before the stand hold no directory, roster or actor, so every chain of
/// every record on the same engine, doctrine and kits shares them, and the first turn of each
/// later chain and each later record reads them. The mark lives as long as the marks of the command
/// line, as [`lasting`] says, and a conversation marks one block at most, as the command line marks
/// three of the four that a request takes: its own prompt, the system prompt and the end of the
/// request.
pub(super) fn cached(blocks: &mut [Value], marked: &mut bool) {
  let stand = |one: &Value| one.get("text").and_then(Value::as_str).is_some_and(stands);
  let at = (2..blocks.len()).find(|&at| !*marked && blocks.get(at).is_some_and(stand));
  // The block before it frames the turn as one of the model.
  if let Some(frame) = at.and_then(|at| blocks.get_mut(at - 2)).and_then(Value::as_object_mut) {
    frame.insert("cache_control".to_owned(), json!({"type": "ephemeral", "ttl": lasting()}));
    *marked = true;
  }
}

/// Whether the text of a turn of the model is the turn `stand()` of a setup, with its cd when it
/// moved.
fn stands(text: &str) -> bool {
  text.strip_prefix("stand()").is_some_and(|rest| rest.is_empty() || rest.starts_with('\n'))
}

/// One block of a turn of the model as a conversation of the command line holds it: its text, or
/// each part of its thought that the model signed, whole with its signature, so the next reply
/// reads the thought of the turn before it. A signed thought with no text goes too: the API gives
/// one when it omits the display of a thought, and its signature holds the thought. A thought with
/// no signature, as one that the provider cut, goes not at all, since the API takes no thought
/// that its signature does not prove.
fn resumed(block: &AssistantContent) -> Vec<Value> {
  let signed = |one: &ReasoningContent| match one {
    ReasoningContent::Text { text, signature: Some(signature) } => {
      Some(json!({"type": "thinking", "thinking": text, "signature": signature}))
    }
    ReasoningContent::Redacted { data } => Some(json!({"type": "redacted_thinking", "data": data})),
    _ => None,
  };
  match block {
    AssistantContent::Text(text) => vec![json!({"type": "text", "text": text.text})],
    AssistantContent::Reasoning(thought) => thought.content.iter().filter_map(signed).collect(),
    _ => Vec::new(),
  }
}

/// One block of a message of the user, as the input of the command line holds it.
fn said(block: &UserContent) -> Result<Value, CompletionError> {
  match block {
    UserContent::Text(text) => Ok(json!({"type": "text", "text": text.text})),
    UserContent::Image(image) => {
      let DocumentSourceKind::Base64(data) = &image.data else {
        return Err(failed("The claude command line takes an image as base64 alone."));
      };
      let media = image.media_type.as_ref().map(MimeType::to_mime_type);
      let source = json!({"type": "base64", "media_type": media, "data": data});
      Ok(json!({"type": "image", "source": source}))
    }
    _ => Err(failed(
      "The claude command line takes a text or an image from the user, and no tool result.",
    )),
  }
}

/// A message as its meaning alone, so two requests that say the same thing agree. A thought counts
/// by its place alone.
pub(super) fn canonical(message: &Message) -> String {
  let (role, blocks): (&str, Vec<Value>) = match message {
    Message::System { content } => ("system", vec![json!(["text", content])]),
    Message::User { content } => {
      let blocks = content.iter().map(|one| match one {
        UserContent::Text(text) => json!(["text", text.text]),
        one => serde_json::to_value(one).unwrap_or_default(),
      });
      ("user", blocks.collect())
    }
    Message::Assistant { content, .. } => {
      let blocks = content.iter().map(|one| match one {
        AssistantContent::Text(text) => json!(["text", text.text]),
        AssistantContent::Reasoning(_) => json!(["thinking"]),
        one => serde_json::to_value(one).unwrap_or_default(),
      });
      ("assistant", blocks.collect())
    }
  };
  json!([role, blocks]).to_string()
}
