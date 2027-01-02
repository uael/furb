//! What a kit does outside of any agent: its functions in `look.py`, its program for a window, and the models that its program knows.

use crate::{looks::Of, note, pool::held, settings::{Joined, each, secret, text}, site::{Info, Site}, view::cut};
use furb_machine::{Fault, Result, aside, now, waited};
use furb_protocol::{Account, Kit, Model};
use rustix::{io::ioctl_fionbio, process::{Pid, Signal, kill_process_group}};
use serde_json::{Value, json};
use std::{collections::BTreeMap, fs, io::{ErrorKind, Read, Write as _}, os::{fd::AsFd, unix::process::CommandExt as _}, path::Path, process::{Command, Stdio}, thread, time::{Duration, Instant}};

/// Calls a function of the `look.py` in a folder. What this prints itself goes before the last line, so it does no harm.
const LOOK: &str = "import json, os, sys; folder, name, words, cwd = json.load(sys.stdin); os.path.isdir(cwd) and os.chdir(cwd); sys.path.insert(0, folder); import look; print('\\n' + json.dumps(getattr(look, name)(*words)))";

#[derive(Clone, Debug, Default)]
pub(crate) struct Offers {
  /// The model of a person who chose none.
  pub(crate) first: String,
  /// The names that stand for one of their models, as `cheap`, while no setting says otherwise.
  pub(crate) names: BTreeMap<String, String>,
  pub(crate) models: Vec<Model>,
  pub(crate) accounts: Vec<Account>,
}

impl Offers {
  pub(crate) fn model(&self, word: &str) -> Option<&Model> { self.models.iter().find(|one| word.strip_prefix(one.name.as_str()).is_some_and(|rest| rest.is_empty() || rest.starts_with('/'))) }

  /// Whether an account can answer for a model that falls to `*`. While none is known nobody can say.
  pub(crate) fn serves(&self, model: &str) -> bool { self.accounts.is_empty() || self.model(model).is_some() || self.accounts.iter().any(|one| model.split('/').next() == Some(&one.of)) }

  /// The names that stand for a model, each with that.
  pub(crate) fn all(&self, joined: &Joined) -> BTreeMap<String, String> { joined.keys.keys().filter_map(|key| key.strip_prefix("names.")).chain(self.names.keys().map(String::as_str)).map(|name| (name.to_owned(), self.named(joined, name))).collect() }

  /// What a word means as a model: that for which a name stands by the settings, or else by the kits, and of a list the first one that
  /// somebody answers now. An effort behind the name counts before the one that it stands for. Any other word is a model itself.
  pub(crate) fn named(&self, joined: &Joined, word: &str) -> String {
    let (name, effort) = word.split_once('/').map_or((word, None), |(name, effort)| (name, Some(effort)));
    let all: Vec<String> = match joined.get(&format!("names.{name}")) {
      Value::Null => self.names.get(name).cloned().into_iter().collect(),
      Value::Array(all) => all.iter().filter_map(Value::as_str).map(str::to_owned).collect(),
      one => one.as_str().map(str::to_owned).into_iter().collect(),
    };
    let there = |one: &&String| self.model(one).is_some_and(|one| one.why.is_empty());
    match (all.iter().find(there).or(all.first()), effort) {
      (Some(model), Some(effort)) => format!("{}/{effort}", self.model(model).map_or(model, |one| &one.name)),
      (Some(model), None) => model.clone(),
      (None, _) => word.to_owned(),
    }
  }
}

/// Runs a program to its end for what it wrote, where none in time is a fault.
pub(crate) fn runs(program: &mut Command, stdin: &str, most: Duration) -> Result<String> { runs_on(program.stdin(Stdio::piped()), stdin, most) }

/// The same, on the stdin that the program has, such as a lock that it holds to its own end.
pub(crate) fn runs_on(program: &mut Command, stdin: &str, most: Duration) -> Result<String> { ends(program, stdin, most).map_err(|why| named("it", why))?.ok_or_else(|| late(most)) }

fn named(who: &str, why: Fault) -> Fault { if why.0.is_empty() { Fault(format!("{who} failed with no word")) } else { why } }

// A window knows it by "had no end".
fn late(most: Duration) -> Fault { Fault(format!("it had no end after {} seconds, so it was stopped", most.as_secs())) }

/// The same, and nothing past its time: all that it began ends with it.
fn ends(program: &mut Command, stdin: &str, most: Duration) -> Result<Option<String>> {
  let mut child = program.stdout(Stdio::piped()).stderr(Stdio::piped()).process_group(0).spawn()?;
  let (mut gives, mut takes, mut told, mut left) = (child.stdin.take(), (child.stdout.take(), child.stderr.take()), (Vec::new(), Vec::new()), stdin.as_bytes());
  for pipe in [gives.as_ref().map(AsFd::as_fd), takes.0.as_ref().map(AsFd::as_fd), takes.1.as_ref().map(AsFd::as_fd)].into_iter().flatten() {
    ioctl_fionbio(pipe, true)?;
  }
  let begun = Instant::now();
  let end = loop {
    // One that ends before it read all of it says by its end what is wrong.
    while let Some(pipe) = &mut gives {
      match pipe.write(left) {
        Ok(wrote) if wrote < left.len() => left = left.get(wrote..).unwrap_or_default(),
        Err(why) if why.kind() == ErrorKind::WouldBlock => break,
        _ => gives = None,
      }
    }
    // Asked before the read: behind its end the pipes hold all that it wrote, and a process that it left behind can hold them open for ever.
    let end = child.try_wait()?;
    let more = [drains(&mut takes.0, &mut told.0), drains(&mut takes.1, &mut told.1)].contains(&true);
    match end {
      Some(end) => break end,
      None if begun.elapsed() > most => {
        let _gone = kill_process_group(Pid::from_child(&child), Signal::KILL);
        aside("waits", move || drop(child.wait()), |_| ()); // in a disk that is away it dies only once that answers
        return Ok(None);
      }
      None if more => {}
      None => thread::sleep(Duration::from_millis(3)),
    }
  };
  let text = |all: &[u8]| String::from_utf8_lossy(all).into_owned();
  if end.success() { Ok(Some(text(&told.0))) } else { Err(Fault(reason(&text(&told.1)))) }
}

/// Takes what stands in a pipe now, at most more than one can hold, and says whether there was any.
fn drains(pipe: &mut Option<impl Read>, all: &mut Vec<u8>) -> bool {
  let was = all.len();
  if let Some(pipe) = pipe {
    // Its error says that nothing more stands there yet.
    let _empty = pipe.take(1 << 20).read_to_end(all);
  }
  all.len() > was
}

/// Why a program of Python failed: the words that it left with, or its error and the line of the kit where it rose.
fn reason(told: &str) -> String {
  let Some((_, trace)) = told.rsplit_once("Traceback (most recent call last):") else { return cut(told.trim(), true, &mut 0, 2000) };
  let place = trace.lines().rev().find_map(|line| {
    let (path, rest) = line.trim().strip_prefix("File \"")?.split_once("\", line ")?;
    Some(format!(" ({}:{})", Path::new(path).file_name()?.to_str()?, rest.split(',').next()?))
  });
  let why: Vec<&str> = trace.lines().skip(1).filter(|line| !line.starts_with(' ')).collect();
  format!("{}{}", why.join("\n").trim(), place.unwrap_or_default())
}

pub(crate) fn python(wall: &[String], env: Vec<(String, String)>) -> Command {
  // `site` takes a fifth of a start, and no kit was promised it.
  let mut words = wall.iter().map(String::as_str).chain(["python3", "-BS"]);
  let mut python = waited(words.next().unwrap_or_default());
  python.args(words).envs(env);
  python
}

impl Site {
  /// Calls a function of the `look.py` of a kit, in the folder where the agent of a session works, and for an agent that of the copy that
  /// it loaded.
  pub(crate) fn look(&self, Of { info, cwd, agent, mark, .. }: &Of, kit: &str, name: &str, words: &[Value]) -> Result<Value> {
    let (counts, most) = (self.counts(info), Duration::from_secs(10));
    let (folder, _) = counts.kit(kit)?;
    let folder = &mark.as_ref().and_then(|mark| self.copy(mark, kit)).unwrap_or_else(|| folder.clone());
    if !folder.join("look.py").exists() {
      return Err(Fault(format!("the kit {kit} has no look.py")));
    }
    let said = json!([folder, name, words, cwd]).to_string();
    let (wall, env) = self.behind(&counts, kit, &said, self.lets(&counts, false), "", *agent);
    let Some(out) = ends(python(&wall, env).args(["-c", LOOK]).stdin(Stdio::piped()), &said, most).map_err(|why| named(&format!("{name} of the kit {kit}"), why))? else {
      note(&format!("{name} of the kit {kit}: {}", late(most)));
      return Err(late(most));
    };
    Ok(serde_json::from_str(out.trim_end().rsplit('\n').next().unwrap_or_default())?)
  }

  /// Each kit as a face needs it, for a person and for the sessions that somebody uses. One that is on in any of them has its window.
  pub(crate) fn kits(&self, sessions: &[Info]) -> Vec<Kit> {
    // Two sessions can each have made a kit of one name.
    let (mut all, own) = (Vec::<Kit>::new(), |at: &Path| at.starts_with(self.home.0.join("sessions")).then(|| at.to_owned()));
    for info in [&Info::default()].into_iter().chain(sessions) {
      let counts = self.counts(info);
      for (name, (folder, kit)) in &counts.kits {
        let (on, old) = (counts.on(name), all.iter_mut().find(|one| one.name == *name && own(&one.folder) == own(folder)));
        if old.as_ref().is_some_and(|old| old.on || !on) {
          continue;
        }
        let mut settings = counts.joined.kit(name, kit);
        // No window has to know a key, so none gets one.
        for (key, one) in each(kit, "settings").filter(|(_, one)| secret(&text(one, "type"), &one["fields"])) {
          settings.as_object_mut().and_then(|all| all.insert(key.clone(), one["default"].clone()));
        }
        if let Some(old) = old {
          (old.on, old.settings) = (true, settings);
        } else {
          let window = fs::read_to_string(folder.join("window.py")).unwrap_or_default();
          all.push(Kit { name: name.clone(), title: text(kit, "title"), about: text(kit, "about"), on, window, settings, folder: folder.clone() });
        }
      }
    }
    all
  }

  /// What the programs that ask models offered last. Who asks before they answered for the settings of now waits for them.
  pub(crate) fn offers(&self) -> Offers { self.renewed(f64::INFINITY) }

  /// Asks them again, unless they answered within so many seconds. Those who come at one moment wait for one answer.
  pub(crate) fn renewed(&self, within: f64) -> Offers {
    let come = now() - within;
    let kept = || held(&self.offers).as_ref().filter(|(at, of, _)| *at >= come && *of == self.version()).map(|(.., offers)| offers.clone());
    if let Some(offers) = kept() {
      return offers;
    }
    // Before the lock, since a disk that goes away holds for ever whoever reads there.
    let (version, counts) = (self.version(), &self.counts(&Info::default()));
    let env = &self.env(counts, false);
    let _one = held(&self.asking);
    if let Some(offers) = kept() {
      return offers;
    }
    let at = now();
    let mut all = Offers::default();
    thread::scope(|threads| {
      // All of them run before the first one is waited for.
      let asked: Vec<_> = counts.lives().filter_map(|(name, (folder, kit))| {
        let program = folder.join(kit.pointer("/provider/program")?.as_str()?);
        let given = json!({"settings": counts.given(name, kit)}).to_string();
        Some((name, kit, thread::Builder::new().spawn_scoped(threads, move || {
          runs(python(&[], env.clone()).arg(program).arg("models"), &given, Duration::from_secs(20)).and_then(|out| Ok(serde_json::from_str::<Value>(&out)?))
        })))
      }).collect();
      for (name, kit, told) in asked {
        match told.map_err(Fault::from).and_then(|told| told.join().unwrap_or_else(|_| Err(Fault("furb itself failed at it".to_owned())))) {
          Ok(told) => offered(&mut all, name, kit, &told),
          Err(why) => all.accounts.push(Account { name: name.clone(), kit: name.clone(), why: why.0, ..Account::default() }),
        }
      }
    });
    *held(&self.offers) = Some((at, version, all.clone()));
    all
  }
}

/// Takes in what one program offers, as `kits/PROVIDER.md` says it.
fn offered(all: &mut Offers, name: &str, kit: &Value, told: &Value) {
  let rest = kit.pointer("/provider/models").and_then(Value::as_array).is_some_and(|all| all.iter().any(|one| one == "*"));
  if rest || all.first.is_empty() {
    all.first = text(told, "first");
  }
  for (name, model) in each(told, "names") {
    all.names.entry(name.clone()).or_insert_with(|| model.as_str().unwrap_or_default().to_owned());
  }
  for (model, one) in each(told, "models") {
    let usd = |at: &str| one.pointer(at)?.as_f64();
    let words = |key: &str| Some(one[key].as_array()?.iter().filter_map(Value::as_str).map(str::to_owned).collect());
    all.models.push(Model { name: model.clone(), kit: name.to_owned(), efforts: words("efforts").unwrap_or_default(), effort: text(one, "effort"), takes: words("takes"), window: one["reads"].as_u64().unwrap_or(0), price: usd("/price/0").zip(usd("/price/1")), version: text(one, "model"), by: text(one, "by"), why: text(one, "why") });
  }
  for one in told["accounts"].as_array().into_iter().flatten() {
    let limits = each(one, "limits").map(|(limit, both)| (limit.clone(), both[0].as_f64().unwrap_or(0.0), both[1].as_f64())).collect();
    all.accounts.push(Account { name: text(one, "name"), of: text(one, "of"), who: text(one, "who"), until: one["until"].as_f64(), kit: name.to_owned(), limits, told: one["told"].as_f64(), twin: text(one, "twin"), why: text(one, "why"), said: text(one, "said") });
  }
}
