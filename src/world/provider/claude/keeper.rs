//! The keeper of the conversations of the claude command line: one task that lends each
//! conversation to one turn at a time, takes it back, and sweeps the processes and the
//! conversations that no turn needs.
use std::{
  collections::{HashMap, VecDeque},
  fs, io,
  path::{Path, PathBuf},
  sync::Arc,
  time::{Duration, SystemTime},
};

use base16ct::lower;
use rig_core::{completion::CompletionError, message::Message};
use sha2::{Digest, Sha256};
use tokio::{
  sync::{mpsc, oneshot},
  task, time,
};

use super::{
  accounts::Accounts,
  conversation::{Conversation, canonical, home},
  failed,
};
use crate::world::disk::{self, Access};
use std::mem;

/// How many conversations keep a process at most.
const WARM: usize = 8;

/// How many conversations the command line holds at most.
const HELD: usize = 64;

/// How long the file of a conversation stays with no turn that writes it: past the hour that the
/// cache of the API lasts, the file spares a later keeper nothing that a seed of its chain does
/// not give, so a day holds each restart of a host with room.
const KEPT: Duration = Duration::from_hours(24);

/// How long a conversation with no turn keeps its process.
const IDLE: Duration = Duration::from_secs(300);

/// What the keeper of the conversations is asked: to lend the conversation of a key to a turn, or
/// to take it back.
pub(super) enum Kept {
  Lend(Lend),
  Back { key: String, conversation: Box<Conversation> },
}

/// A turn that asks for the conversation of its key: a new conversation to take when the keeper
/// holds none, the messages of the turn, and where the keeper lends it.
pub(super) struct Lend {
  key: String,
  fresh: Box<Conversation>,
  messages: Vec<Message>,
  lent: oneshot::Sender<Lent>,
}

/// The conversation of a key as the keeper holds it: at hand, or lent to a turn, with the turns
/// that wait for it.
enum Slot {
  Idle(Box<Conversation>),
  Lent(VecDeque<oneshot::Sender<Lent>>),
}

/// A conversation lent to a turn, which goes back to the keeper however the turn ends. The keeper
/// hands it to the turn as it is, so a turn that ends after the hand and before it takes it, as a
/// reply cancelled while it waits, gives it back too: the hand drops it, and the drop gives it
/// back.
pub(super) struct Lent {
  key: String,
  conversation: Option<Box<Conversation>>,
  keeper: mpsc::WeakUnboundedSender<Kept>,
  /// The file that keeps the conversation for a later keeper, none with no folder.
  file: Option<PathBuf>,
}

impl Lent {
  #[expect(
    clippy::expect_used,
    reason = "only `taken` and the drop empty it, and each consumes the lent conversation"
  )]
  pub(super) fn conversation(&mut self) -> &mut Conversation {
    self.conversation.as_mut().expect("a lent conversation is held until it goes back")
  }

  /// The conversation written to its file for a later keeper of its command line, as [`write`]
  /// says.
  pub(super) async fn keep(&self) {
    if let Some(conversation) = &self.conversation {
      write(self.file.clone(), conversation).await;
    }
  }

  /// The conversation, which then goes back to no keeper, as the keeper takes it from a hand that
  /// no turn took.
  fn taken(mut self) -> Option<Box<Conversation>> {
    self.conversation.take()
  }
}

impl Drop for Lent {
  fn drop(&mut self) {
    // A keeper that is gone takes nothing back, and the conversation and its process go here.
    if let Some(conversation) = self.conversation.take()
      && let Some(keeper) = self.keeper.upgrade()
    {
      let key = mem::take(&mut self.key);
      drop(keeper.send(Kept::Back { key, conversation }));
    }
  }
}

/// The keeper of the conversations: it lends each to one turn at a time, and the next turn of a
/// conversation lent waits for it; it takes each back, and then sweeps; and it sweeps once in each
/// span that a process may sit idle. It ends when the last clone of the command line goes, and
/// every conversation goes with it, since each conversation that it lends holds only a weak way
/// back to it. A conversation that it holds no longer, as after a restart of its host or a sweep,
/// it takes again from the file in `folder` that the last turn of the conversation wrote, and it
/// first removes each file that no turn wrote for [`KEPT`].
pub(super) async fn kept(
  mut asked: mpsc::UnboundedReceiver<Kept>,
  accounts: Arc<Accounts>,
  back: mpsc::WeakUnboundedSender<Kept>,
  folder: Option<Arc<Path>>,
) {
  if let Some(folder) = folder.clone() {
    drop(task::spawn_blocking(move || pruned(&folder)));
  }
  let mut keeper = Keeper { held: HashMap::new(), accounts, back, folder };
  let mut ticks = time::interval(IDLE);
  ticks.tick().await;
  loop {
    tokio::select! {
      one = asked.recv() => match one {
        None => return,
        Some(Kept::Lend(asked)) => keeper.lend(asked).await,
        Some(Kept::Back { key, conversation }) => {
          keeper.back(key, conversation);
          keeper.swept();
        }
      },
      _ = ticks.tick() => keeper.swept(),
    }
  }
}

/// What the keeper holds: the conversation of each key, the accounts that a new conversation takes,
/// the way back to the keeper that each conversation it lends takes, and the folder of the files of
/// the conversations, none when the system gives furb no folder.
struct Keeper {
  held: HashMap<String, Slot>,
  accounts: Arc<Accounts>,
  back: mpsc::WeakUnboundedSender<Kept>,
  folder: Option<Arc<Path>>,
}

impl Keeper {
  /// The conversation of a key, lent to a turn: the one the keeper holds, or a new one. A turn of a
  /// conversation lent waits for it.
  async fn lend(&mut self, asked: Lend) {
    let Lend { key, fresh, messages, lent } = asked;
    let conversation = match self.held.remove(&key) {
      Some(Slot::Idle(conversation)) => conversation,
      Some(Slot::Lent(mut waiting)) => {
        waiting.push_back(lent);
        self.held.insert(key, Slot::Lent(waiting));
        return;
      }
      None => {
        let restored = self.restored(&key).await;
        self.made(fresh, restored, &messages)
      }
    };
    self.handed(key, conversation, VecDeque::from([lent]));
  }

  /// The conversation of a key that the keeper holds no longer. The one that a turn kept in its
  /// file goes on when the request grows out of it by messages of the user alone; else the command
  /// line holds a reply that the file does not, as after a host that ended in a turn, and it goes
  /// on renewed, so its first process resumes what the two share as the command line held it. With
  /// none, a new conversation forks the idle conversation it grows out of when there is one, so it
  /// takes all that conversation holds. It takes the account that the policy gives, and forks only
  /// a conversation that stands in the same config dir. A kept one goes on only in its own.
  fn made(
    &self,
    mut made: Box<Conversation>,
    restored: Option<Conversation>,
    messages: &[Message],
  ) -> Box<Conversation> {
    let incoming: Vec<String> = messages.iter().map(canonical).collect();
    let grows = |chain: &[String]| {
      !chain.is_empty()
        && chain.len() < incoming.len()
        && incoming.get(..chain.len()) == Some(chain)
        && messages.iter().skip(chain.len()).all(|one| !matches!(one, Message::Assistant { .. }))
    };
    let stands = |one: &Conversation| self.accounts.store(one.account) == one.store.as_deref();
    if let Some(mut restored) = restored.filter(stands)
      && (grows(&restored.chain) || restored.renew().is_ok())
    {
      restored.name = mem::take(&mut made.name);
      restored.system = mem::take(&mut made.system);
      return Box::new(restored);
    }
    made.account = self.accounts.pick(SystemTime::now());
    let store = self.accounts.store(made.account);
    let donor = self
      .held
      .values()
      .filter_map(|one| match one {
        Slot::Idle(one) => Some(one),
        Slot::Lent(_) => None,
      })
      .filter(|one| {
        one.name == made.name
          && one.system == made.system
          && self.accounts.store(one.account) == store
          && grows(&one.chain)
      })
      .max_by_key(|one| one.chain.len());
    if let Some(donor) = donor {
      made.parent = Some(donor.id.clone());
      made.chain.clone_from(&donor.chain);
      made.said.clone_from(&donor.said);
      // The fork resumes each block of its parent, with the mark of the cache that one holds, so
      // it marks none more, and a fork of a fork stays within the four marks that the API takes.
      made.marked = donor.marked;
    }
    made
  }

  /// The conversation that the last turn of a key kept in its file, as [`write`] wrote it. A file
  /// that cannot be read gives none, as a file of a shape before this one does.
  async fn restored(&self, key: &str) -> Option<Conversation> {
    let file = file(self.folder.as_deref()?, key);
    let bytes = task::spawn_blocking(move || fs::read(file)).await.ok()?.ok()?;
    serde_json::from_slice(&bytes).ok()
  }

  /// A conversation taken back: lent to the next turn that waits for it.
  fn back(&mut self, key: String, conversation: Box<Conversation>) {
    let waiting = match self.held.remove(&key) {
      Some(Slot::Lent(waiting)) => waiting,
      _ => VecDeque::new(),
    };
    self.handed(key, conversation, waiting);
  }

  /// A conversation handed to the first of the turns that wait for it that still stands, which the
  /// others wait behind, or kept at hand when none stands.
  fn handed(
    &mut self,
    key: String,
    conversation: Box<Conversation>,
    mut waiting: VecDeque<oneshot::Sender<Lent>>,
  ) {
    let mut conversation = Some(conversation);
    let kept = self.folder.as_deref().map(|folder| file(folder, &key));
    while let Some(next) = waiting.pop_front() {
      let (back, file) = (self.back.clone(), kept.clone());
      match next.send(Lent {
        key: key.clone(),
        conversation: conversation.take(),
        keeper: back,
        file,
      }) {
        Ok(()) => {
          self.held.insert(key, Slot::Lent(waiting));
          return;
        }
        Err(again) => conversation = again.taken(),
      }
    }
    if let Some(conversation) = conversation {
      self.held.insert(key, Slot::Idle(conversation));
    }
  }

  /// What no turn needs goes: the process of a conversation that sat idle too long, or that stands
  /// past the warm ones, the least used first, and a conversation with no process past the held
  /// ones. A conversation lent stands warm.
  fn swept(&mut self) {
    let count = self.held.len();
    let mut idle: Vec<_> = self
      .held
      .iter_mut()
      .filter_map(|(key, one)| match one {
        Slot::Idle(one) => Some((key.clone(), one)),
        Slot::Lent(_) => None,
      })
      .collect();
    idle.sort_by_key(|(_, one)| one.used);
    let mut warm = count - idle.len();
    warm += idle.iter().filter(|(_, one)| one.process.is_some()).count();
    let mut gone = Vec::new();
    for (key, one) in &mut idle {
      if one.process.is_some() && (warm > WARM || one.used.elapsed() > IDLE) {
        one.process = None;
        warm -= 1;
      }
      if one.process.is_none() && count - gone.len() > HELD {
        gone.push(key.clone());
      }
    }
    drop(idle);
    for key in gone {
      self.held.remove(&key);
    }
  }
}

/// The conversation of a key, lent to this turn alone by the keeper, to which it goes back however
/// the turn ends; or why the system gave the keeper no runtime.
pub(super) async fn borrow(
  keeper: &Result<mpsc::UnboundedSender<Kept>, Arc<io::Error>>,
  key: String,
  fresh: Box<Conversation>,
  messages: Vec<Message>,
) -> Result<Lent, CompletionError> {
  let (lent, borrowed) = oneshot::channel();
  let keeper = keeper
    .as_ref()
    .map_err(|no| failed(format!("the conversations of claude have no keeper: {no}")))?;
  let gone = || failed("the keeper of the conversations of claude is gone");
  if keeper.send(Kept::Lend(Lend { key, fresh, messages, lent })).is_err() {
    return Err(gone());
  }
  let Ok(lent) = borrowed.await else { return Err(gone()) };
  Ok(lent)
}

/// The folder of the conversations that the turns of a command line keep, by its program and its
/// words, so each command line keeps its own; none when the system gives furb no folder.
pub(super) fn folder(bin: &Path, args: &[String]) -> Option<PathBuf> {
  let mut digest = Sha256::new();
  digest.update(bin.as_os_str().as_encoded_bytes());
  for one in args {
    digest.update([0]);
    digest.update(one.as_bytes());
  }
  Some(home().ok()?.join("kept").join(lower::encode_string(&digest.finalize())))
}

/// The file of the conversation of a key in a folder of [`folder`], under the digest of the key,
/// since the key holds the whole system prompt.
fn file(folder: &Path, key: &str) -> PathBuf {
  folder.join(format!("{}.json", lower::encode_string(&Sha256::digest(key.as_bytes()))))
}

/// The conversation that a turn holds, written to its file once a process of it stood, since the
/// command line holds nothing of it before. The keeper lends a conversation to one turn at a time
/// and reads a file only for a key that no turn holds, so each read finds the last write. A write
/// that fails leaves the file before it or none, and a later keeper then goes on renewed or anew.
async fn write(file: Option<PathBuf>, conversation: &Conversation) {
  let Some(file) = file.filter(|_| conversation.resumed) else { return };
  // A conversation holds strings, numbers and values of JSON alone, which serialize with no fault.
  let Ok(bytes) = serde_json::to_vec(conversation) else { return };
  drop(task::spawn_blocking(move || disk::write(&file, &bytes, Access::Owner)).await);
}

/// Each file of a folder that no turn wrote for [`KEPT`], removed. A file that cannot be read or
/// removed stays, and the next keeper tries it again.
fn pruned(folder: &Path) {
  let Ok(entries) = fs::read_dir(folder) else { return };
  let now = SystemTime::now();
  for entry in entries.flatten() {
    let modified = entry.metadata().and_then(|one| one.modified());
    if modified.is_ok_and(|at| now.duration_since(at).is_ok_and(|age| age > KEPT)) {
      drop(fs::remove_file(entry.path()));
    }
  }
}
