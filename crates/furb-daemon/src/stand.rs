//! How a session stands, worked out from its rows alone. It is kept with each step, so a start asks no log for it.

use crate::settings::text;
use furb_agent::Said;
use furb_log::{Entry, Step, row_of};
use furb_protocol::{Asked, Does, Made, Runs, Spoken};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet}, fmt::Display, mem, path::PathBuf};

/// What stands behind the id of a session in the key of the program that sets up its folder.
pub(crate) const SETUP: &str = " worktree ";

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(default)]
pub(crate) struct Stand {
  pub(crate) row: i64,
  pub(crate) at: f64,
  /// When somebody spoke or something ended last. What its clock, its settings, a start and a kit do by themselves counts for nobody.
  pub(crate) last: f64,
  pub(crate) read: i64,
  pub(crate) name: String,
  /// The names that it bore before. Each still finds it while nobody else bears it.
  pub(crate) was: Vec<String>,
  pub(crate) model: String,
  /// The model that the settings named when it took theirs, or nothing for one that got a model of its own.
  pub(crate) chosen: String,
  pub(crate) cwd: String,
  /// The folder of its project as its agent knows it.
  pub(crate) top: PathBuf,
  pub(crate) running: BTreeMap<String, f64>,
  pub(crate) owes: Vec<String>,
  pub(crate) held: Vec<String>,
  pub(crate) clock: Option<f64>,
  pub(crate) sleeps: Option<f64>,
  /// Each call that waits for its end, by its row.
  pub(crate) open: BTreeMap<i64, Open>,
  /// The rows of what others have still to hear.
  pub(crate) outbox: BTreeSet<i64>,
  /// Who spoke to it last, a person or the id of a session, and in which row.
  pub(crate) spoke: (String, i64),
  /// The row of the last words or program that somebody brought.
  pub(crate) came: i64,
  /// For whom alone it works: who spoke while it had nothing else to do, and nobody once it works for a second one too.
  pub(crate) alone: String,
  /// Who gave each program that a line brought, a person or a session, while it runs.
  pub(crate) hands: BTreeMap<String, String>,
  /// The key with which each of these programs came.
  pub(crate) keys: BTreeMap<String, String>,
  /// The key with which each ask came that it owes, by its name.
  pub(crate) asked: BTreeMap<String, String>,
  /// Each kit that it has, with the digests of its text and settings. One that failed stands here too, so it comes again only once changed.
  pub(crate) loaded: BTreeMap<String, [String; 2]>,
  /// The last reply, whose program can live on after its end.
  pub(crate) reply: String,
  pub(crate) commands: i64,
  /// The release that brought its engine, or tried to.
  pub(crate) furb: Option<String>,
  pub(crate) first: String,
  pub(crate) said: Option<Spoken>,
  pub(crate) used: u64,
  pub(crate) cached: u64,
  pub(crate) written: u64,
  pub(crate) lasts: f64,
  pub(crate) window: u64,
  pub(crate) cost: f64,
  pub(crate) tokens: u64,
  pub(crate) since: f64,
  pub(crate) began: f64,
  /// The seconds by which the clock of the person is ahead of UTC, as its agent knows them.
  pub(crate) zone: i32,
  /// The row of the text that stands for the past which its agent cut last.
  pub(crate) past: i64,
  /// When it did, until it begins anew.
  pub(crate) cut: Option<f64>,
  /// Both of each cut before that.
  pub(crate) cuts: Vec<(i64, f64)>,
  /// What other sessions said and no reply has read yet: the id of who said it, and the row that it has there.
  pub(crate) words: BTreeSet<(String, i64)>,
  /// How many seconds its last long commands took, by their words.
  pub(crate) took: Vec<(String, Vec<f64>)>,
  /// How the command stands that it began to set up its folder.
  pub(crate) setup: Made,
  /// What it has to hear yet and nobody says again: the step before it failed.
  pub(crate) unheard: Vec<Vec<Value>>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub(crate) struct Open {
  pub(crate) kind: String,
  pub(crate) by: String,
  pub(crate) line: Option<u32>,
  pub(crate) since: f64,
  pub(crate) text: String,
  pub(crate) to: String,
  /// What an answer to it is, or the line of a face that it stands for.
  pub(crate) form: Value,
  pub(crate) limit: Option<f64>,
  pub(crate) began: bool,
  /// Whether it was paused before it began, as one for which somebody has to say yes. It begins with its `resume`.
  pub(crate) waits: bool,
  /// The person who brought it by his own line, as a program that he ran and each call of that, or nothing for what an agent does.
  pub(crate) whose: String,
  /// Who stopped it: a person, a session, or the program that did. Its end comes later and says so.
  pub(crate) stopped: String,
  /// Whether it is the first reply to the words of a person, which waits for no place.
  pub(crate) first: bool,
}

pub(crate) fn head(text: &str, most: usize) -> String { text.trim().chars().take(most).collect() }

pub(crate) fn line(text: &str, most: usize) -> String { text.trim().lines().next().unwrap_or_default().chars().take(most).collect() }

impl Open {
  pub(crate) fn name(&self, row: impl Display) -> String { format!("{}{row}", self.kind) }

  fn new(call: &Entry, loaded: &BTreeMap<String, [String; 2]>) -> Self {
    let one = Self { kind: call.kind().to_owned(), by: call.by.clone().unwrap_or_default(), line: call.line, since: call.at, text: head(call.text(1), 200), ..Self::default() };
    match call.kind() {
      "ask" => Self {
        text: call.text(3).to_owned(),
        to: call.text(1).to_owned(),
        // Another agent reads the type as it was written, and a face as data.
        form: if call.text(1).starts_with('@') { call.said.get(4).filter(|form| form.is_object()).cloned().unwrap_or_else(|| form(call.text(2))) } else { json!({"type": call.text(2)}) },
        ..one
      },
      "bash" => Self { limit: call.said.get(3).and_then(Value::as_f64), ..one },
      "furb" => Self { form: call.said.get(1).cloned().unwrap_or_default(), ..one },
      "look" => Self { form: json!({"do": "look", "kit": call.text(1), "name": call.text(2), "words": call.said.get(3), "mark": loaded.get(call.text(1)).map(|[mark, _]| mark)}), ..one },
      _ => one,
    }
  }

  pub(crate) fn asks_people(&self) -> bool { self.kind == "ask" && self.to.starts_with('@') }
}

/// What an answer is, as data for a face, from its type in Python.
fn form(kind: &str) -> Value {
  let options = |inside: &str| {
    let values: Vec<Value> = serde_json::from_str(&format!("[{}]", inside.replace('\'', "\""))).unwrap_or_default();
    values.into_iter().map(|value| json!({"label": value.as_str().map_or_else(|| value.to_string(), str::to_owned), "value": value})).collect::<Vec<_>>()
  };
  let inside = |head: &str, tail: &str| kind.strip_prefix(head).and_then(|rest| rest.strip_suffix(tail));
  match kind {
    "str" => json!({"kind": "text"}),
    "bool" => json!({"kind": "yes"}),
    "int" | "float" => json!({"kind": "number"}),
    _ if let Some(all) = inside("list[typing.Literal[", "]]") => json!({"kind": "many", "options": options(all)}),
    _ if let Some(all) = inside("typing.Literal[", "]") => json!({"kind": "one", "options": options(all)}),
    _ => json!({"kind": "value", "type": kind}),
  }
}

impl Stand {
  /// The row of an open call by its name. Another text with that number in it is none: it would become a path.
  pub(crate) fn named(&self, name: &str) -> Option<i64> { row_of(name).filter(|row| self.open.get(row).is_some_and(|open| name == open.name(row))) }

  pub(crate) fn hears(&mut self, step: &Step, said: &Said) {
    let (was, event) = (self.does(), &step.event);
    self.at = event.at;
    let own = |row| self.open.get(&row).is_some_and(|one| one.by.starts_with("first") || one.by.is_empty() && one.kind != "reply");
    if matches!(event.kind(), "say" | "run") || self.last == 0.0 || event.kind() == "done" && !self.named(event.text(1)).is_some_and(own) {
      self.last = event.at;
    }
    (self.row, self.came) = (step.calls.last().unwrap_or(event).row, if matches!(event.kind(), "say" | "run") { event.row } else { self.came });
    let (from, row) = event.key.as_deref().map_or_default(|key| key.split_once(' ').unwrap_or((key, "")));
    if self.idle() {
      self.alone = if event.kind() == "say" { from.to_owned() } else { String::new() };
    } else if matches!(event.kind(), "say" | "run") && !from.is_empty() && from != self.alone {
      self.alone.clear();
    }
    if event.kind() == "say" {
      if event.text(1) != "furb" && !event.text(1).contains(" to @") {
        self.spoke = (from.to_owned(), event.row);
      }
      self.asked.extend(event.key.clone().filter(|_| event.said.len() > 3).map(|key| (event.text(1).to_owned(), key)));
      self.words.extend(row.parse().ok().map(|row| (from.to_owned(), row)));
    }
    match event.kind() {
      "say" if event.text(1).starts_with('@') => {
        let who = event.text(1).split([' ', '.']).next().unwrap_or_default();
        if self.first.is_empty() {
          self.first = line(event.text(2), 200);
        }
        self.speaks(who.to_owned(), event.text(2), event.at);
      }
      "wrote" => {
        if let Some(open) = self.named(event.text(1)).and_then(|row| self.open.get_mut(&row)) {
          open.began = true;
        }
      }
      "done" => {
        if let Some(open) = self.named(event.text(1)).and_then(|row| self.open.remove(&row)) {
          match open.kind.as_str() {
            "reply" => self.costs(event.said.get(2), event.at),
            "bash" if event.said.get(2).is_some_and(|value| value[3] == false) => self.takes(open.text, event.at - open.since),
            _ => {}
          }
        }
      }
      "begin" => _ = self.closes(),
      _ => {}
    }
    for call in &step.calls {
      match call.kind() {
        "commands" => self.commands = call.row,
        // What a start tells is a note of a kit, and no cut.
        "told" if call.text(1) == "past" && event.kind() != "begin" => {
          self.closes();
          (self.past, self.cut) = (call.row, Some(call.at));
          if call.said.get(3) == Some(&Value::Bool(true)) {
            self.said = None; // /clear leaves no question of before, and a compact keeps the words
          }
        }
        "say" if call.text(1).is_empty() || call.text(1).starts_with('@') => self.speaks(self.name.clone(), call.text(3), call.at),
        // These are over as they are said.
        kind @ ("say" | "answer" | "stop" | "pause" | "resume") => {
          if kind == "pause" && let Some(open) = row_of(call.text(1)).filter(|at| *at > event.row).and_then(|at| self.open.get_mut(&at)) {
            open.waits = true;
          }
          if kind == "stop" {
            self.stops(call);
          }
          self.outbox.insert(call.row);
        }
        "told" | "fault" | "begin" => {}
        kind => {
          let mut open = Open::new(call, &self.loaded);
          if kind == "reply" {
            open.first = self.spoke.0.starts_with('@') && self.spoke.1 > self.read;
            (self.read, self.reply) = (event.row, call.name());
            self.words.clear();
          }
          if kind == "run" && event.kind() == "run" {
            self.hands.insert(call.name(), event.text(2).to_owned());
            self.keys.extend(event.key.clone().map(|key| (call.name(), key)));
          }
          open.whose = self.hands.get(if kind == "run" { call.name() } else { open.by.clone() }.as_str()).filter(|who| who.starts_with('@')).cloned().unwrap_or_default();
          self.open.insert(call.row, open);
        }
      }
    }
    if said.me.is_object() {
      let was = mem::replace(&mut self.name, text(&said.me, "name"));
      if was != self.name {
        self.was.push(was);
        self.was.retain(|one| !one.is_empty() && *one != self.name);
      }
      (self.model, self.cwd) = (text(&said.me, "model"), text(&said.me, "cwd"));
    }
    self.running = said.running.iter().map(|name| {
      let begun = row_of(name).and_then(|row| self.open.get(&row)).map(|one| one.since);
      (name.clone(), self.running.get(name).copied().or(begun).unwrap_or(event.at))
    }).collect();
    self.sets_up(step);
    self.hands.retain(|name, _| self.running.contains_key(name) || row_of(name).is_some_and(|row| self.open.contains_key(&row)));
    self.keys.retain(|name, _| self.hands.contains_key(name));
    // What an agent or a kit holds from its birth on, as a write until some rules were read, is no pause of a person.
    let kept = |name: &String| self.held.contains(name) || !self.named(name).and_then(|row| self.open.get(&row)).is_some_and(|one| one.waits && one.whose.is_empty());
    (self.owes, self.held, self.clock, self.sleeps) = (said.asks.clone(), said.held.iter().filter(|name| kept(name)).cloned().collect(), said.clock, said.sleeps);
    self.times(step, was);
  }

  /// Follows the program that sets up its folder. Who speaks or runs something there has seen that it failed.
  fn sets_up(&mut self, Step { event, calls, .. }: &Step) {
    let its = |name: &str| self.keys.get(name).is_some_and(|key| key.contains(SETUP));
    self.setup = if calls.iter().any(|call| call.kind() == "told" && matches!(call.text(3), "raised" | "stopped") && its(call.text(1))) {
      Made::Failed
    } else if self.running.keys().any(|name| its(name)) {
      Made::Runs
    } else if self.setup == Made::Failed && !matches!(event.kind(), "say" | "run") {
      Made::Failed
    } else {
      Made::Ready
    };
  }

  /// Keeps since when it does what it does, and when that work began.
  fn times(&mut self, step: &Step, was: Does) {
    let (event, does) = (&step.event, self.does());
    let (works, his) = (|does| matches!(does, Does::Works | Does::Waits), |does| matches!(does, Does::Paused | Does::Asks));
    if event.kind() == "say" && event.text(1).starts_with('@') && !event.text(1).contains(" to @") || works(does) && !works(was) && !his(was) {
      self.began = event.at;
    } else if his(was) && does != was {
      self.began += event.at - self.since.max(self.began);
    }
    if does != was || self.since == 0.0 {
      self.since = event.at;
    }
  }

  fn speaks(&mut self, who: String, text: &str, at: f64) {
    self.said = Some(Spoken { who, text: line(text, 200), at, session: String::new(), row: 0 });
  }

  fn stops(&mut self, call: &Entry) {
    let by = call.by.as_deref().filter(|by| !by.is_empty()).unwrap_or("furb");
    let by = self.hands.get(by).map_or(by, String::as_str).to_owned();
    if let Some(open) = self.named(call.text(1)).and_then(|row| self.open.get_mut(&row)) {
      open.stopped = by;
    }
  }

  /// Keeps how long a command took, for the next one of the same words.
  fn takes(&mut self, text: String, seconds: f64) {
    if seconds < 2.0 {
      return;
    }
    let mut all = self.took.iter().position(|(of, _)| *of == text).map_or_default(|at| self.took.remove(at).1);
    all.push(seconds);
    self.took.push((text, all.split_off(all.len().saturating_sub(5))));
    self.took = self.took.split_off(self.took.len().saturating_sub(30));
  }

  /// How many seconds a command of these words takes in the middle.
  fn usual(&self, text: &str) -> Option<f64> {
    let mut all = self.took.iter().find(|(of, _)| of == text)?.1.clone();
    all.sort_by(f64::total_cmp);
    all.get(all.len() / 2).copied()
  }

  fn costs(&mut self, used: Option<&Value>, at: f64) {
    let (number, count) = (|key: &str| number(used, key), |key: &str| tokens(used, key));
    let read = read(used);
    if read > 0 {
      (self.used, self.cached, self.written) = (read, count("read"), count("written"));
      self.lasts = if number("lasts") > 0.0 { at + number("lasts") } else { 0.0 };
    }
    self.window = if count("reads") > 0 { count("reads") } else { self.window };
    self.cost += number("usd");
    self.tokens += read + count("out");
  }

  pub(crate) fn closes(&mut self) -> bool {
    let last = self.cut.take().map(|at| (self.past, at));
    self.cuts.extend(last);
    last.is_some()
  }

  /// Whether nobody paused a call, or the program that made it.
  fn goes(&self, row: i64, one: &Open) -> bool { !self.held.iter().any(|name| *name == one.by || *name == format!("{}{row}", one.kind)) }

  /// The first call on which it waits, one that nobody paused before all others. What a kit or `first` began by itself is nobody's work.
  pub(crate) fn waits(&self) -> Option<(&i64, &Open)> { self.open.iter().filter(|(_, one)| !one.by.is_empty() && !one.by.starts_with("first")).min_by_key(|(row, one)| !self.goes(**row, one)) }

  /// Whether it has no work of anybody. While it begins it owes nothing yet of what came, so words that no reply read count too.
  fn idle(&self) -> bool { self.spoke.1 <= self.read && self.rested() }

  /// Whether nobody waits for it and nothing goes on there, also none that is paused.
  pub(crate) fn rested(&self) -> bool { self.owes.is_empty() && self.waits().is_none() && self.open.values().all(|one| one.kind != "reply") && self.running.keys().all(|name| name.starts_with("first")) }

  pub(crate) fn does(&self) -> Does {
    let writes = || self.open.iter().filter(|(_, one)| one.kind == "reply");
    if self.paused() {
      Does::Paused
    } else if writes().any(|(row, one)| self.goes(*row, one)) {
      Does::Works
    } else if self.open.values().any(Open::asks_people) {
      Does::Asks
    } else if self.waits().or_else(|| writes().next()).is_some_and(|(row, one)| !self.goes(*row, one)) {
      Does::Paused
    } else if self.waits().is_some() || self.running.keys().any(|name| !name.starts_with("first")) {
      Does::Waits
    } else if self.running.keys().any(|name| name.split('-').next() != Some("first")) {
      Does::Works // a kit reads what the next reply needs, as `first memory1`
    } else {
      Does::Rests
    }
  }

  pub(crate) fn paused(&self) -> bool { self.held.iter().any(String::is_empty) }

  pub(crate) fn works(&self) -> bool { matches!(self.does(), Does::Works | Does::Waits) }

  /// Whether nothing of it waits, so a start of the daemon has nothing to do for it but to look at its clock.
  pub(crate) fn rests(&self) -> bool { self.open.is_empty() && self.outbox.is_empty() }

  /// Each call that is open, and each program whose text is whole and that still runs.
  pub(crate) fn runs(&self) -> Vec<Runs> {
    let calls = self.open.iter().map(|(row, one)| Runs { name: format!("{}{row}", one.kind), by: one.by.clone(), since: one.since, line: one.line, text: head(&one.text, 200), to: one.to.clone(), limit: one.limit, usual: self.usual(&one.text), ..Runs::default() });
    let programs = self.running.iter().filter(|(name, _)| row_of(name).is_some_and(|row| !self.open.contains_key(&row)));
    let mut all: Vec<Runs> = calls.chain(programs.map(|(name, &since)| Runs { name: name.clone(), since, ..Runs::default() })).collect();
    all.sort_by(|one, other| one.since.total_cmp(&other.since));
    all
  }

  pub(crate) fn asks(&self) -> Vec<Asked> {
    self.open.iter().filter(|(_, one)| one.asks_people()).map(|(row, one)| Asked { name: format!("ask{row}"), to: one.to.clone(), text: one.text.clone(), at: one.since, form: one.form.clone() }).collect()
  }
}

fn number(used: Option<&Value>, key: &str) -> f64 { used.and_then(|used| used[key].as_f64()).unwrap_or(0.0).max(0.0) }

#[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, reason = "a count of tokens is small and never below zero")]
pub(crate) fn tokens(used: Option<&Value>, key: &str) -> u64 { number(used, key) as u64 }

/// How many tokens a reply read, by what it says that it used.
pub(crate) fn read(used: Option<&Value>) -> u64 { ["read", "written", "new"].into_iter().map(|key| tokens(used, key)).sum() }
