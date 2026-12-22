//! The ears that the host gives each life, before the ears of the crate: one list, so each life of
//! a machine opens the same way, and the record of one host opens in another.

use std::{
  collections::HashSet,
  env, fmt, io,
  process::{Command, Stdio},
  sync::{Arc, Mutex, PoisonError},
};

use furb::{
  Ear, Fact, Fault, Object,
  checkpoint::CHECKPOINT,
  ear::{Co, hear, observing, say},
  engine::ROOT,
  view::{Fold, Name, Pause, followed},
  wire::outward,
  world::{Asked, CONSOLE},
};
use serde::{
  Deserialize, Deserializer, Serialize,
  de::{IgnoredAny, MapAccess, SeqAccess, Visitor},
};
use serde_json::{Map, Value, json};
use tokio::sync::mpsc::UnboundedSender;

use crate::{
  changes::Journal,
  event::Event,
  serve::{PROGRAM, built},
};

/// The ears of the host, each under its name, in the order of boot: the console of the operator,
/// the ear that tells each fact as events, the ear of the upgrade, and the ear of the journal of
/// the changes of files of a life that keeps a record.
pub(crate) fn ears(
  told: UnboundedSender<Event>,
  journal: Option<&Journal>,
  record: Option<&str>,
) -> Vec<(&'static str, Box<dyn Ear>)> {
  let upgrade = upgrade(record.map(str::to_owned));
  let mut ears = vec![(CONSOLE, console()), (EVENTS, events(told)), (UPGRADE, upgrade)];
  if let Some(journal) = journal {
    ears.push((CHANGES, journal.ear()));
  }
  ears
}

/// The ears of [`ears`] under the same names in the same order, each with nothing that it hears or
/// does. A word that names what listens says these names, so a replay of the record of a host makes
/// that word again only with them.
pub fn silent() -> Vec<(&'static str, Box<dyn Ear>)> {
  let ear = || {
    observing(Some(&[]), |mut co| async move {
      loop {
        hear(&mut co).await;
      }
    })
  };
  [CONSOLE, EVENTS, UPGRADE, CHANGES].into_iter().map(|name| (name, ear())).collect()
}

const EVENTS: &str = "events";
const CHANGES: &str = "changes";

/// The console of the operator, which takes each prompt to the operator as every console of furb
/// takes it. A client sees the prompt in the events of its act, and answers it with a command.
fn console() -> Box<dyn Ear> {
  observing(Some(&["prompt"]), |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      Asked::taken(&mut co, &a).await?;
    }
  })
}

/// The act by which a word moves furb to its newest build.
const UPGRADE: &str = "upgrade";

/// What the upgrade says when no build replaced the program of this process.
const NEWEST: &str = "furb runs its newest build.";

/// The build of the program of this process that the ear of the upgrade started last.
static STARTED: Mutex<Option<String>> = Mutex::new(None);

/// The ear of the upgrade, which answers the act `upgrade` with what it did. When a build replaced
/// the program of this process since it started, it starts that program as `furb host upgrade`,
/// once for each build, which takes the place of the daemon of this machine, and each life opens
/// again on it. The new program names the record of this life, whose commands its handover does
/// not wait for. A program that a build writes now cannot start, and the act is refused.
/// With no new build no life opens again, so the ear stands the root itself: a stand that no word
/// makes reads the configs, the accounts and the models again, as a reload promises.
fn upgrade(record: Option<String>) -> Box<dyn Ear> {
  observing(Some(&[UPGRADE]), move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if !a.question() || a.kind() != UPGRADE {
        continue;
      }
      let moved = newest(record.as_deref());
      if matches!(moved, Ok(NEWEST)) {
        co.call("stand", vec![], vec![("on", Object::string(ROOT))]).await?;
      }
      let answer = match moved {
        Ok(said) => Object::string(said),
        Err(no) => Fault::refused(format!("furb cannot start its newest build: {no}")).object(),
      };
      say(&mut co, Fact::says("done", a.about(), [answer]));
    }
  })
}

/// What the upgrade did: the start of the newest build, in a group of its own, so the end of the
/// daemon that it takes the place of does not end it, for the life of a record when one asked it.
/// The daemon and each act upgrade start the newest build here alone.
pub(crate) fn newest(from: Option<&str>) -> io::Result<&'static str> {
  let program = env::current_exe()?;
  let unread = || io::Error::other("its program cannot be read, as while a build writes it");
  let now = built(&program).ok_or_else(unread)?;
  if PROGRAM.as_ref() == Some(&now) {
    return Ok(NEWEST);
  }
  let mut started = STARTED.lock().unwrap_or_else(PoisonError::into_inner);
  if started.as_ref() == Some(&now) {
    return Ok("furb moves to its newest build already.");
  }
  let mut command = Command::new(&program);
  command.args(["host", "upgrade"]).stdin(Stdio::null());
  if let Some(record) = from {
    command.args(["--from", record]);
  }
  #[cfg(unix)]
  {
    use std::os::unix::process::CommandExt;
    command.process_group(0);
  }
  #[cfg(windows)]
  {
    use std::os::windows::process::CommandExt;
    use windows_sys::Win32::System::Threading::{CREATE_NEW_PROCESS_GROUP, DETACHED_PROCESS};
    command.creation_flags(CREATE_NEW_PROCESS_GROUP | DETACHED_PROCESS);
  }
  // The new build outlives this process, which ends at the handover, and nothing waits for it.
  drop(command.spawn()?);
  *started = Some(now);
  Ok("The newest build of furb takes the place of the daemon, and each life opens again on it.")
}

/// What the ear of the events keeps of the facts that it heard, which the image of a life holds:
/// the fold of the acts, the last pause or wake of each act or chain, in order, and each name that
/// a fact told.
#[derive(Default, Serialize, Deserialize)]
struct Heard {
  fold: Fold,
  controls: Vec<Fact>,
  seen: HashSet<String>,
}

/// The ear that hears each fact, and tells it, each act that it changes with its meaning, and the
/// chain that it changes. An act that an ear of the engine took is said to no other ear, so its
/// first fact tells it first, as the log of a life shows it.
fn events(told: UnboundedSender<Event>) -> Box<dyn Ear> {
  observing(None, move |mut co| async move {
    co.keeps(Heard::default())?;
    loop {
      let a = hear(&mut co).await;
      // The ear holds what it keeps while it steps, and gives it back before it waits again,
      // where the image of the life reads it, between two runs.
      let mut heard: Heard = co.held()?;
      let goes = stepped(&mut co, &mut heard, a, &told).await;
      co.keep(heard);
      if !goes? {
        return Ok(());
      }
    }
  })
}

/// One fact told, after the act that it is about when no fact told that act yet, and whether the
/// life still hears the ear.
async fn stepped<W: 'static>(
  co: &mut Co<W>,
  heard: &mut Heard,
  a: Fact,
  told: &UnboundedSender<Event>,
) -> Result<bool, Fault> {
  let Heard { fold, controls, seen } = heard;
  let fresh = seen.insert(a.about().to_owned());
  // A wake puts an act that an earlier life took to the outside again: its question is no new fact.
  if a.question() && !fresh {
    return Ok(true);
  }
  let mut facts = Vec::new();
  if fresh && !a.question() && !a.about().is_empty() {
    let made = co.call("get", vec![Object::string(a.about())], vec![]).await?;
    facts.extend(Fact::owned(made));
  }
  facts.push(a);
  for one in &facts {
    let (covered, born) = covered(co, fold, controls, one).await?;
    let fact = json_of(one);
    let acts = fold.hear(&fact, &covered, born);
    let chain = fold.chain_of(one.about()).map(|chain| Event::Changed(chain.to_owned()));
    let events =
      [Event::Fact(fact)].into_iter().chain(acts.into_iter().map(|act| Event::Act(Arc::new(act))));
    for event in events.chain(chain) {
      if told.send(event).is_err() {
        return Ok(false);
      }
    }
  }
  Ok(true)
}

/// A fact as JSON reads it. The fact of a module tells no words, since a module is no plain value,
/// and a checkpoint tells what a view reads of it, as [`viewed`] says.
pub(crate) fn json_of(a: &Fact) -> Value {
  match a.kind() {
    "module" => json!(["module", a.about(), a.by()]),
    _ => viewed(outward(a.object().as_ref())),
  }
}

/// The keys of each chain of a checkpoint that no view reads: its turns and its module, which
/// hold the most of a checkpoint.
const UNREAD: [&str; 3] = ["turns", "definitions", "values"];

/// A fact less what no view reads of it: the turns and the module of each chain of a checkpoint.
fn viewed(mut fact: Value) -> Value {
  if fact.get(0).and_then(Value::as_str) == Some(CHECKPOINT) {
    let chains = fact.get_mut(3).and_then(|data| data.get_mut("chains"));
    for chain in chains.and_then(Value::as_array_mut).into_iter().flatten() {
      if let Some(chain) = chain.as_object_mut() {
        chain.retain(|key, _| !UNREAD.contains(&key.as_str()));
      }
    }
  }
  fact
}

/// A fact as [`json_of`] gives it, read from a line of JSON of what a record tells, as the log of
/// a life writes it: one parse, and no value of the sandbox made. Nothing for a line that holds no
/// fact. The parse makes no value of what no view reads of a checkpoint, so the line of a large
/// checkpoint costs no more than what a view keeps of it.
pub(crate) fn json_of_line(line: &str) -> Option<Value> {
  let Lined(mut fact) = serde_json::from_str(line).ok()?;
  let held = fact.as_array_mut()?;
  if held.len() < 2 || !held.iter().take(2).all(Value::is_string) {
    return None;
  }
  if held.first().and_then(Value::as_str) == Some("module") {
    held.resize(3, json!(""));
  }
  Some(fact)
}

/// A fact parsed from its line, as [`json_of_line`] reads it.
struct Lined(Value);

impl<'de> Deserialize<'de> for Lined {
  fn deserialize<D: Deserializer<'de>>(read: D) -> Result<Self, D::Error> {
    read.deserialize_seq(Self(Value::Null))
  }
}

impl<'de> Visitor<'de> for Lined {
  type Value = Self;

  fn expecting(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
    out.write_str("a fact")
  }

  fn visit_seq<A: SeqAccess<'de>>(self, mut seq: A) -> Result<Self, A::Error> {
    let mut fact: Vec<Value> = Vec::new();
    loop {
      let checkpoint = fact.len() == 3 && fact.first().and_then(Value::as_str) == Some(CHECKPOINT);
      let next = if checkpoint {
        seq.next_element::<Data>()?.map(|data| Value::Object(data.0))
      } else {
        seq.next_element::<Value>()?
      };
      let Some(next) = next else { return Ok(Self(Value::Array(fact))) };
      fact.push(next);
    }
  }
}

/// The data of a checkpoint, with each chain as a view reads it.
struct Data(Map<String, Value>);

impl<'de> Deserialize<'de> for Data {
  fn deserialize<D: Deserializer<'de>>(read: D) -> Result<Self, D::Error> {
    read.deserialize_map(Self(Map::new()))
  }
}

impl<'de> Visitor<'de> for Data {
  type Value = Self;

  fn expecting(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
    out.write_str("the data of a checkpoint")
  }

  fn visit_map<A: MapAccess<'de>>(mut self, mut map: A) -> Result<Self, A::Error> {
    while let Some(key) = map.next_key::<String>()? {
      let value = match key.as_str() {
        "chains" => Value::Array(
          map.next_value::<Vec<Chain>>()?.into_iter().map(|one| Value::Object(one.0)).collect(),
        ),
        _ => map.next_value::<Value>()?,
      };
      self.0.insert(key, value);
    }
    Ok(self)
  }
}

/// A chain of a checkpoint less its keys that no view reads, which the parse passes over.
struct Chain(Map<String, Value>);

impl<'de> Deserialize<'de> for Chain {
  fn deserialize<D: Deserializer<'de>>(read: D) -> Result<Self, D::Error> {
    read.deserialize_map(Self(Map::new()))
  }
}

impl<'de> Visitor<'de> for Chain {
  type Value = Self;

  fn expecting(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
    out.write_str("a chain of a checkpoint")
  }

  fn visit_map<A: MapAccess<'de>>(mut self, mut map: A) -> Result<Self, A::Error> {
    while let Some(key) = map.next_key::<String>()? {
      if UNREAD.contains(&key.as_str()) {
        map.next_value::<IgnoredAny>()?;
      } else {
        let value = map.next_value::<Value>()?;
        self.0.insert(key, value);
      }
    }
    Ok(self)
  }
}

/// What the engine alone says of a fact: each live act that a pause or a wake covers, and the pause
/// that holds a new act, which is the last control that covers it when that control is a pause.
async fn covered<W: 'static>(
  co: &mut Co<W>,
  fold: &Fold,
  controls: &mut Vec<Fact>,
  a: &Fact,
) -> Result<(Vec<Name>, Option<Pause>), Fault> {
  let mut found = Vec::new();
  if !a.question() && matches!(a.kind(), "pause" | "wake") {
    controls.retain(|one| one.about() != a.about());
    controls.push(a.clone());
    for id in fold.open(a.kind() == "pause") {
      if covers(co, a, &id).await? {
        found.push(id);
      }
    }
  } else if a.question() && followed(a.kind()) {
    let oldest = controls.iter().position(|one| one.kind() == "pause").unwrap_or(controls.len());
    for control in controls.iter().skip(oldest).rev() {
      if covers(co, control, a.about()).await? {
        return Ok((found, Pause::of(&json_of(control))));
      }
    }
  }
  Ok((found, None))
}

/// Whether a pause or a wake covers an act, as the engine reads it.
async fn covers<W: 'static>(co: &mut Co<W>, control: &Fact, id: &str) -> Result<bool, Fault> {
  let got = co.call("covers", vec![control.object().clone(), Object::string(id)], vec![]).await?;
  Ok(got.as_ref().as_bool().unwrap_or_default())
}
