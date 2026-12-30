//! What a session has running outside: commands, replies and files. Each has a thread that waits for it and says what comes of it.

use crate::{now, pool::{caught, held}, core::{Goes, Happened}, kits::Offers, site::{Asks, Info, Site}, tidy::inside, work::Came};
use furb_log::{Entry, Log, Result, row_of};
use furb_machine::{At as _, Fault, aside, files::{self, there}, job::{self, End, How, Output, Spec, Tail}};
use furb_protocol::{Stuck, Told};
use serde_json::{Value, json};
use std::{fs, io, mem, path::{Path, PathBuf}, sync::{Arc, mpsc::{self, RecvTimeoutError, Sender}}, thread, time::{Duration, Instant}};

pub(crate) struct Job {
  pub(crate) site: Arc<Site>,
  pub(crate) info: Info,
  pub(crate) name: String,
  /// The model that a reply asks when its program has not begun.
  pub(crate) model: String,
  pub(crate) says: Sender<Happened>,
  pub(crate) left: Sender<PathBuf>,
}

/// So often a program that asks a model begins again at once when it is gone.
const TRIES: u32 = 3;

/// So many bytes at most, the last, does a face get at one look of what a running command wrote.
const SHOWN: u64 = 16_000;

/// What the running commands of a session wrote last, which no row holds.
pub(crate) fn wrote(site: &Site, id: &str, runs: Vec<String>) -> Vec<Told> {
  let last = |name: String| {
    let mut tail = Tail::open(&place(site, id, &name).join("out"))?;
    tail.look();
    let from = tail.last(SHOWN);
    Some(Told::Grows { session: id.to_owned(), name, thinks: false, from, text: tail.more(from)?.0 })
  };
  runs.into_iter().filter_map(last).collect()
}

pub(crate) fn place(site: &Site, id: &str, name: &str) -> PathBuf { site.folder(id).join("jobs").join(name) }

/// Guards what commands left running, and tells their agents of it.
pub(crate) fn guards(site: &Arc<Site>, says: Sender<Happened>) -> Sender<PathBuf> {
  let (left, hears) = mpsc::channel();
  let (all, first) = (site.folder(""), left.clone());
  aside("left", move || {
    // The folders alone say what the daemon before left, so no session has to wake.
    inside(&all).iter().flat_map(|one| inside(&one.join("jobs"))).for_each(move |job| drop(first.send(job)));
    job::guard(&hears, |job, why| {
      let part = |up| job.iter().rev().nth(up).unwrap_or_default().to_string_lossy();
      // Its words are its key: a guard that goes on after a kill says them again, and the log takes them once.
      let said = format!("What {} left running: {why}", part(0));
      drop(says.send(Happened::Came { id: part(2).into_owned(), came: Came::keyed(said.clone(), json!(["say", "furb", said])) }));
    });
  }, |_| ());
  left
}

/// Stops a job. One with no folder yet gets an empty one, so its thread finds it stopped. With `anew` a reply begins again, on that model.
pub(crate) fn stop(site: &Site, id: &str, name: &str, anew: Option<&str>) -> io::Result<()> {
  if name.starts_with("write") {
    return files::stop(&site.folder(id).join("writes").join(name));
  }
  if !name.starts_with("bash") && !name.starts_with("reply") {
    return Ok(());
  }
  let (folder, _alone) = (place(site, id, name), held(&site.jobs));
  job::make(&folder, &Spec { program: vec!["true".to_owned()], cwd: site.home.0.clone(), ..Spec::default() }, &[])?;
  match anew {
    Some(model) => fs::write(folder.join(ANEW), model)?,
    None => drop(there(fs::remove_file(folder.join(ANEW)))?),
  }
  job::stop(&folder)
}

/// In the folder of a reply: the model with which it begins again once its program ended.
const ANEW: &str = "anew";

impl Job {
  pub(crate) fn lacks(&self, why: &io::Error) {
    self.site.tells("programs", true, "No program begins on this machine, so no command runs and no model answers. furb tries again by itself".to_owned(), why.to_string());
    self.goes(Some(Stuck { why: format!("furb can begin no program now, and tries again: {why}"), until: None, turn: false }));
  }

  fn say(&self, came: Value) { self.tell(Happened::Came { id: self.info.id.clone(), came: Came::new(came) }); }

  fn tell(&self, happened: Happened) { drop(self.says.send(happened)); }

  fn goes(&self, stuck: Option<Stuck>) { self.tell(Happened::Goes { id: self.info.id.clone(), name: self.name.clone(), goes: Goes::Runs(stuck) }); }

  fn grows(&self, name: &str, thinks: bool, from: u64, text: String) { self.tell(Happened::Follows { id: self.info.id.clone(), told: Told::Grows { session: self.info.id.clone(), name: name.to_owned(), thinks, from, text } }); }

  pub(crate) fn run(&self) {
    let name = &self.name;
    let ends = caught(|| self.does());
    let ends = ends.unwrap_or_else(|why| ended(Value::Null, why.0, self.site.folder(&self.info.id).join("writes").join(name).with_extension("stop").exists()));
    self.say(["done".into(), name.as_str().into()].into_iter().chain(ends).collect());
  }

  /// Nobody holds it longer than he reads: a command can wait for days, and a hundred at once.
  fn log(&self) -> Result<Log> { Log::reads(&self.site.folder(&self.info.id).join("log")) }

  /// What stands behind its name in its end.
  fn does(&self) -> Result<Vec<Value>> {
    let call = row_of(&self.name).map(|row| self.log()?.entry(row)).transpose()?.flatten().ok_or_else(|| Fault(format!("its log holds no {}", self.name)))?;
    match call.kind() {
      "bash" => self.bash(&call),
      "read" => Ok(ended(self.read(&call)?, "", false)),
      "write" => Ok(ended(self.write(&call)?, "", false)),
      "reply" => self.reply(&call),
      kind => Err(Fault(format!("nothing here knows the call {kind}"))),
    }
  }

  fn bash(&self, call: &Entry) -> Result<Vec<Value>> {
    let folder = place(&self.site, &self.info.id, &call.name());
    let (wall, mut env) = (self.site.wall(&self.info), self.site.env(&self.info));
    let home = wall.get(2).map(|home| home.trim_start_matches("HOME=").to_owned());
    env.push(("FURB_CALL".to_owned(), call.name()));
    let spec = Spec { program: [wall, shell(call.text(1))].concat(), cwd: self.site.places(&self.info).real(".", call.text(4)), env, timeout: call.said.get(3).and_then(Value::as_f64), memory: self.site.memory(&self.info), together: self.site.together(&self.info), apart: false };
    job::roomy(|| job::make(&folder, &spec, &[("stdin", call.text(2).as_bytes())])).at(&folder)?;
    let mut from = 0;
    let end = self.watch(&folder, Duration::from_millis(200), |tail| {
      from = from.max(tail.last(SHOWN));
      while let Some((text, next)) = tail.more(from) {
        self.grows(&call.name(), false, from, text);
        from = next;
      }
      true
    })?;
    Ok(judged(call, end.ok_or_else(|| Fault("nobody waited for it".to_owned()))?, &folder, home.as_deref()))
  }

  /// Runs a job to its end, and looks again and again at what it writes, until `hears` says that this is enough. While the system begins no
  /// program it says so, and tries again.
  fn watch(&self, folder: &Path, every: Duration, mut hears: impl FnMut(&mut Tail) -> bool) -> Result<Option<End>> {
    let runs = || {
      let (site, place, left, (says, ends)) = (Arc::clone(&self.site), folder.to_owned(), self.left.clone(), mpsc::channel());
      aside("waits", move || drop((says.send(job::run(&place, &|| site.program())), left.send(place))), |why| self.lacks(why));
      ends
    };
    let (path, mut tail, mut ends, mut seen, mut since) = (folder.join("out"), None, runs(), 0, Instant::now());
    loop {
      // The longer nothing came the less often it looks, so what comes is late by a fiftieth of that silence.
      let end = ends.recv_timeout((since.elapsed() / 50).clamp(every, Duration::from_secs(1)));
      if tail.is_none() && let Some(new) = Tail::open(&path) {
        self.site.mended("programs");
        // Why a reply waits stands until its program writes, or each try would hide it.
        if !self.name.starts_with("reply") {
          self.goes(None);
        }
        tail = Some(new);
      }
      let more = tail.as_mut().is_none_or(|tail| {
        tail.look();
        if mem::replace(&mut seen, tail.last(0)) < tail.last(0) {
          since = Instant::now();
        }
        hears(tail)
      });
      match end {
        Ok(Err(why)) if tail.is_none() && why.kind() != io::ErrorKind::Other && folder.exists() => {
          self.lacks(&why);
          thread::sleep(Duration::from_secs(1));
          ends = runs();
        }
        Ok(end) => return Ok(Some(end.at(folder)?)),
        Err(RecvTimeoutError::Timeout) if more => {}
        Err(_) => return Ok(None),
      }
    }
  }

  fn read(&self, call: &Entry) -> Result<Value> {
    if let Some(code) = call.said.get(3).and_then(Value::as_str) {
      return Ok(json!([call.text(1), code]));
    }
    let got = files::read(&self.site.places(&self.info), call.text(1), call.text(2)).map_err(Fault)?;
    Ok(json!([call.text(1), got]))
  }

  fn write(&self, call: &Entry) -> Result<Value> {
    let (path, text, places) = (call.text(1), call.text(2), self.site.places(&self.info));
    let real = places.real(call.text(3), path);
    // Its scratch folder is its own, so what it writes there takes the place of what stands.
    let own = call.text(4).is_empty() && real.starts_with(self.site.folder(&self.info.id).join("tmp"));
    let before = &if own { files::read(&places, path, call.text(3)).unwrap_or_default() } else { call.text(4).to_owned() };
    let mark = format!("{}.{}", self.info.id.get(..8).unwrap_or(&self.info.id), call.name());
    let notes = self.site.folder(&self.info.id).join("writes");
    let both = files::write(&real, path, before, text, &mark, &notes.join(call.name())).map_err(Fault)?;
    // Behind a text in which somebody else wrote too stands the one that the agent knows.
    Ok(both.map_or_else(|| json!([path, text]), |both| json!([path, both, null, text])))
  }

  /// Makes the folder in which a program of a kit asks a model, unless that program has begun or a stop made it. While nobody can answer it
  /// says for what the reply waits, and looks again: what changes while it looks, nobody could tell it.
  fn asks(&self, call: &Entry, folder: &Path, model: &str) -> Result<()> {
    let mut told = String::new();
    while !folder.exists() {
      let why = if model.is_empty() {
        let Offers { models, accounts, .. } = self.site.offers();
        if models.iter().any(|one| !one.by.is_empty()) { "/model. No model is chosen yet" } else if accounts.is_empty() { "/kits. No kit that is on asks a model" } else { "/login. No account is signed in yet" }.to_owned()
      } else if let Ok(Asks { model, name, by, program, settings }) = self.site.provider(&self.info, model) {
        let log = self.log()?;
        let born = log.born(call.row)?.ok_or_else(|| Fault("its log has no begin".to_owned()))?;
        let ask = json!({"agent": self.info.id, "model": model, "system": log.text(born.text(2))?, "history": log.sent(call.row)?, "settings": settings, "images": self.site.home.0.join("images")}).to_string();
        let program = ["python3", "-BS", &program.display().to_string()].map(str::to_owned).to_vec();
        let spec = Spec { program, cwd: folder.to_owned(), env: self.site.env(&self.info), memory: Some(0.5), together: self.site.together(&self.info), apart: true, ..Spec::default() };
        return job::roomy(|| job::make(folder, &spec, &[("ask.json", ask.as_bytes()), ("kit", format!("{name}\n{by}").as_bytes())])).at(folder);
      } else {
        format!("/kits. No kit that is on asks {model}")
      };
      if why != told {
        self.goes(Some(Stuck { why: why.clone(), until: None, turn: false }));
        told = why;
      }
      rests(folder)?;
    }
    Ok(())
  }

  /// Asks a model by the program of a kit, which writes one JSON object to a line. `kits/PROVIDER.md` says what they hold. It gives what
  /// that used, and why the reply broke off, or null.
  fn reply(&self, call: &Entry) -> Result<Vec<Value>> {
    let (name, mut model, mut tries) = (call.name(), self.model.clone(), 0);
    let folder = place(&self.site, &self.info.id, &name);
    // After a start of the daemon the program may have written more than its agent heard.
    let heard = self.log()?.wrote(&name)?.len();
    // Nobody saw what changed while no daemon lived, so one that waits since then begins anew, with the kit and the settings of now.
    let last: Value = fs::read_to_string(folder.join("out")).ok().and_then(|out| serde_json::from_str(out.lines().last()?).ok()).unwrap_or_default();
    if heard == 0 && last.get("turn").is_none() && last.get("waits").is_some_and(|why| why != "") {
      stop(&self.site, &self.info.id, &name, Some(&model))?;
    }
    loop {
      self.asks(call, &folder, &model)?;
      let (Writes { at, used, done, begun }, end) = self.writes(&name, &folder, &model, heard)?;
      if let Some(why) = done {
        let version = |key: &str| used.get(key)?.as_str();
        if let (Some(was), Some(is)) = (version("was"), version("model")) {
          self.tell(Happened::Notice(format!("{} is {is} from now on. It was {was}", model.split('/').next().unwrap_or_default())));
        }
        return Ok(ended(used, why, false));
      }
      let alone = held(&self.site.jobs);
      let anew = fs::read_to_string(folder.join(ANEW)).ok();
      let stopped = end.is_some_and(|end| end.how == How::Stopped);
      let told = fs::read_to_string(folder.join("err")).unwrap_or_default();
      // One that wrote a line may have asked its service, and each try more would pay for the whole past.
      if heard + at > 0 || stopped && anew.is_none() || tries >= TRIES && begun {
        let why = if !stopped { format!("{}the program stopped. {}", if heard + at > 0 { "cut: " } else { "" }, told.trim()).trim_end_matches(['.', ' ']).to_owned() } else if anew.is_some() { "cut: another model answers from here on".to_owned() } else { STOPPED.to_owned() };
        return Ok(ended(used, why, stopped && anew.is_none()));
      }
      // Nothing came of it yet, so it begins again and nobody hears a word twice.
      tries = if anew.is_some() { 0 } else { tries + 1 };
      model = anew.unwrap_or(model);
      job::clear(&folder).at(&folder)?;
      drop(alone);
      if tries > TRIES {
        let (last, wait) = (told.trim().lines().last().unwrap_or("it gives no reason"), 5 * (tries - TRIES).min(12));
        let why = format!("The program that asks the model does not start: {}. /model", last.trim_end_matches(['.', ' ']));
        self.goes(Some(Stuck { why, until: Some(now() + f64::from(wait)), turn: false }));
        (0..wait).try_for_each(|_| rests(&folder))?;
      }
    }
  }

  /// Hears what the program of a reply writes, to the line `done` or to its end. Once its kit is turned off nobody hears more of it.
  fn writes(&self, name: &str, folder: &Path, model: &str, heard: usize) -> Result<(Writes, Option<End>)> {
    let (mut all, mut from, mut rest, mut version, mut off) = (Writes::default(), 0, String::new(), u64::MAX, false);
    let mut thought = 0;
    let end = self.watch(folder, Duration::from_millis(30), |tail| {
      // The kit that answers, or by whose program it does, also when it went off with no daemon there. One torn for a moment is not off.
      let kits = || fs::read_to_string(folder.join("kit")).unwrap_or_default();
      if mem::replace(&mut version, self.site.version()) != version && kits().lines().any(|one| self.site.counts(&self.info).off(one)) {
        off = stop(&self.site, &self.info.id, name, Some(model)).is_ok();
      }
      if off {
        return true;
      }
      let (mut text, mut thinks) = (String::new(), String::new());
      while let Some((more, next)) = tail.more(from) {
        from = next;
        rest.push_str(&more);
      }
      while let Some((line, _)) = rest.split_once('\n') {
        let said = &serde_json::from_str::<Value>(line).unwrap_or_default();
        rest.drain(..=line.len());
        if let Some(more) = said["text"].as_str() {
          let skip = heard.saturating_sub(all.at).min(more.len());
          all.at += more.len();
          text.push_str(more.get(skip..).unwrap_or_default());
        }
        thinks.extend(said["thinks"].as_str());
        if let Some(why) = said["waits"].as_str() {
          let stuck = (!why.is_empty()).then(|| Stuck { why: why.to_owned(), until: said["until"].as_f64(), turn: said["turn"].as_bool().unwrap_or(false) });
          self.goes(stuck);
        } else if !all.begun {
          self.goes(None);
        }
        all.begun = true;
        all.used = said.get("used").cloned().unwrap_or(all.used.take());
        all.done = said["done"].as_str().map(str::to_owned).or(all.done.take());
      }
      if !thinks.is_empty() {
        let from = thought;
        thought += thinks.len() as u64;
        self.grows(name, true, from, thinks);
      }
      if !text.is_empty() {
        self.say(json!(["wrote", name, text]));
      }
      all.done.is_none()
    })?;
    Ok((all, end))
  }
}

/// A second for a reply that waits. A stop is heard at once, and one whose session was removed ends here.
fn rests(folder: &Path) -> Result<()> {
  for _ in 0..5 {
    thread::sleep(Duration::from_millis(if folder.exists() { 0 } else { 200 }));
  }
  fs::metadata(folder.with_file_name("")).at(folder).map(drop)
}

#[derive(Default)]
struct Writes {
  at: usize,
  used: Value,
  done: Option<String>,
  begun: bool,
}

/// Bash with a command. A `cd` that fails ends it, unless the command itself says what then: what follows was meant for another folder, and
/// can delete here. The first trap ends with a pipe of the same exits, since the bash of macOS else takes its own for `PIPESTATUS`, and a
/// check that failed looks well. An `eval` for any number of them leaves its own. A search that finds nothing ends with `NOTHING` here, and
/// so does its pipe when nothing else in it failed: in `pytest | grep FAILED` that is the other one.
fn shell(command: &str) -> Vec<String> {
  let begins = r#"_f() { command "$@" || return $(($?==1?201:$?)); }; grep() { _f grep "$@" || return; }; egrep() { _f egrep "$@" || return; }; pgrep() { _f pgrep "$@" || return; }; rg() { _f rg "$@" || return; }
git() { case ${1-}/${2-}/${3-} in grep/*|-*/grep/*|-*/grep) _f git "$@" || return;; *) command git "$@" || return;; esac; }
set -E; trap '_s=${PIPESTATUS[*]}; case $BASH_COMMAND in cd|cd\ *|pushd\ *) exit 1;; esac; _p=($_s); case ${#_p[*]} in 1) (exit $_p);; 2) (exit $_p)|(exit ${_p[1]});; 3) (exit $_p)|(exit ${_p[1]})|(exit ${_p[2]});; *) (exit $_p)|(exit ${_p[1]})|(exit ${_p[2]})|(exit ${_p[3]});; esac' ERR
trap 'if [ $? = 201 ]; then case $- in *e*) exit 1;; esac; for _c in ${_s-}; do case $_c in 0|141|201);; *) exit $_c;; esac; done; fi' EXIT; "#;
  ["bash", "-o", "pipefail", "-c", &format!("{begins}{command}")].map(str::to_owned).to_vec()
}

/// Puts a wall of macOS around a command: nothing in there lists the home of a person or takes it away, so what walks down to delete stops
/// before the first file. Out of it goes what has a wall of its own, is root or goes on for a person, `ls`, and `git` for a home in git.
pub(crate) fn wall(home: &Path) -> Vec<String> {
  let wall = r#"(version 1)(allow default)(deny file-read-data (literal (param "HOME")))(deny file-write-unlink (literal (param "HOME")))
(allow process-exec (require-all (regex #"\.app/Contents/(MacOS|Frameworks|Helpers)/") (require-not (regex #"/Python\.app/"))) (with no-sandbox))
(allow process-exec (regex #"/chrome-headless-shell$" #"/(ls|ps|sudo|top|crontab|at|atq|atrm|batch|su|login|newgrp|quota|sandbox-exec|open|launchctl|log|tmux|screen|furb|git)$") (with no-sandbox))"#;
  ["/usr/bin/sandbox-exec", "-D", &format!("HOME={}", home.display()), "-p", wall].map(str::to_owned).to_vec()
}

/// What a text names right in this home, and nothing where it names the home itself.
fn names<'a>(text: &'a str, home: &str) -> Vec<&'a str> {
  let ends = [' ', '\n', ';', '|', '&', ')', '\'', ':', ','];
  let words = [" ~", "$HOME", home].into_iter().flat_map(|one| text.split(one).skip(1)).filter_map(|rest| rest.split(ends).next());
  words.filter(|word| word.is_empty() || word.starts_with(['/', '"'])).filter_map(|word| word.trim_start_matches(['/', '"']).split('/').next()).collect()
}

/// The code of a search that found nothing. A person and an agent read 1, as the search itself gave it.
const NOTHING: i32 = 201;

/// What a call says that somebody stopped. Who did stands behind it.
pub(crate) const STOPPED: &str = "it was stopped";

/// What stands in the end of a call behind its name. That somebody stopped it is known here, and who it was only by the step that takes it.
fn ended(value: Value, why: impl Into<String>, stopped: bool) -> Vec<Value> {
  let why = why.into();
  [value, if why.is_empty() { Value::Null } else { why.into() }].into_iter().chain(stopped.then_some(true.into())).collect()
}

/// The end of a command: its first line, its output, its code and whether it failed. Only one that has no code of its own says why.
fn judged(call: &Entry, end: End, folder: &Path, home: Option<&str>) -> Vec<Value> {
  let command = call.text(1);
  // Its own program set this limit, so it may go on, with the code by which the command `timeout` says the same.
  let is = if end.how == How::Late { 124 } else { end.code.get() };
  let code = if is == NOTHING { 1 } else { is };
  let place = folder.join("out");
  let Output { text: mut out, cut } = job::output(&place);
  // A pattern that nobody could follow says nothing by itself, and its command can end well.
  if home.is_some_and(|home| names(command, home).iter().any(|one| one.contains('*')) || out.contains("not permitted") && [command, &out].iter().any(|text| names(text, home).contains(&""))) {
    out = format!("{}\n[furb lets no command list the home folder itself, so that none can empty it. `ls -A ~` does: go on with the folders in it that you need]", out.trim_end());
  }
  let why = match end.how {
    How::Ended | How::Failed | How::Late => String::new(),
    How::Full => "it was ended, since it wrote more than 1 GB or left the disk with no room. Let it write less".to_owned(),
    How::Memory => "it was ended for the memory that it held, as its last line says. Let it do less at once".to_owned(),
    // After the machine went down its peak says whether its memory can have been the cause.
    How::Lost => format!("the process that kept it was killed from outside, so nobody has its exit code. It runs no more, unless this FURB_HOME is a copy of another one, for which it runs on. Look what of it was done before you run it again{}", job::peak(folder).map_or_default(|peak| format!(". It had held {:.1} of the {:.0} GB of this machine at most", peak.held, peak.machine))),
    How::Stopped => STOPPED.to_owned(),
  };
  let own = why.is_empty();
  let takes = || call.said.get(5).and_then(Value::as_array).is_none_or(|ok| ok.contains(&code.into()));
  let fails = !own || !takes() && ![141, NOTHING].contains(&is);
  let head: String = command.chars().take(80).collect();
  let exit = if own && code != 0 { format!(", exit {code}") } else { String::new() };
  let whole = if cut { format!(", its two ends: all of it stands in {}", place.display()) } else { String::new() };
  ended(json!([format!("$ {head}{exit}{whole}"), out, own.then_some(code), fails]), why, end.how == How::Stopped)
}

#[cfg(test)]
#[expect(clippy::unwrap_used, clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]
mod tests {
  use std::process::Command;

  #[test]
  fn a_cd_that_fails_ends_the_command() {
    let says = |command: &str| {
      let words = super::shell(command);
      let out = Command::new(&words[0]).args(&words[1..]).output().unwrap();
      (out.status.code(), String::from_utf8(out.stdout).unwrap())
    };
    for ends in ["cd /nowhere\necho on", "f() { cd /nowhere; echo on; }; f", "(cd /nowhere; echo on)", "pushd /nowhere; echo on"] {
      assert_eq!(says(ends), (Some(1), String::new()), "{ends}");
    }
    for goes_on in ["cd /nowhere || cd /usr; echo on", "if cd /nowhere; then echo no; fi; echo on", "false; echo on"] {
      assert_eq!(says(goes_on), (Some(0), "on\n".to_owned()), "{goes_on}");
    }
    assert_eq!(says("(echo on; exit 3) | cat"), (Some(3), "on\n".to_owned()), "a pipe whose first part fails");
    let empty = |command: &str| says(command).0 == Some(super::NOTHING);
    for none in ["grep x /dev/null", "echo on; grep x /dev/null", "yes | head -1 | grep x | grep -v y", "git -C /etc grep --no-index 'x;y' hosts 2>&1 | cat;", "for one in 1; do rg x /dev/null || grep x /dev/null; done 2>/dev/null", "set -u; v=$(grep x /dev/null)"] {
      assert!(empty(none), "{none}");
    }
    for fails in ["false && grep x /dev/null", "false | grep n /etc/hosts", "set -e; false; grep x /dev/null", "set -e; grep x /dev/null", "git -C / commit -m 'a grep x'", "(exit 2) | grep x", "grep x /dev/null; false", "grep x /nowhere 2>/dev/null"] {
      assert!(!empty(fails), "{fails}");
    }
  }

  #[test]
  #[cfg(target_os = "macos")]
  fn no_command_empties_a_home() {
    use std::{env, fs, process};
    assert_eq!(super::names("rm ~ $HOME/*; ls /u/me/a ~x", "/u/me"), ["", "*", "a"]);
    let home = fs::canonicalize(env::temp_dir()).unwrap().join(format!("home{}", process::id()));
    let plays = |wall: &[String], command: &str| {
      fs::create_dir_all(home.join("src/shop")).unwrap();
      fs::write(home.join("src/letter"), "his").unwrap();
      let words = [wall, &super::shell(&format!("cd ~/src/shop; {command}"))].concat();
      let end = Command::new(&words[0]).args(&words[1..]).env("HOME", &home).output().unwrap();
      (end.status.success(), home.join("src/letter").exists())
    };
    let wall = super::wall(&home);
    for empties in ["/bin/rm -rf ~", "find ~ -delete", "python3 -c 'import os, shutil; shutil.rmtree(os.environ[\"HOME\"])'", "mv ~ $HOME.gone && /bin/rm -rf $HOME.gone"] {
      assert_eq!((plays(&[], empties).1, plays(&wall, empties)), (false, (false, true)), "{empties}");
    }
    for goes in ["ls ~", "/bin/rm -rf ~/src/shop", "/usr/bin/log show --last 1s", "echo a > ~/new; /bin/rm ~/new"] {
      assert_eq!(plays(&wall, goes), (true, true), "{goes}");
    }
    fs::remove_dir_all(home).unwrap();
  }
}
