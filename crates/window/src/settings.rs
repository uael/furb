//! The settings of the session of the input, as a list part: each key in words with what it does,
//! the value that wins for it as a person says it, and the layer that gives it, which a default
//! has none of, or that he did not save what he changed. The chosen row names its key as a config
//! writes it. Enter flips a boolean, takes the next of the values of a key that takes some values
//! only, or opens the editor of any other value. Its skills and kits, as a list part too: enter
//! opens the view of a kit, where he turns it on or off and reloads it, and adds the mention of a
//! skill with no code to the draft.

use std::borrow::Cow;

use crate::cells::Cells;
use furb::view::Skill;
use furb::world::config::{Layer, Property, Setting};
use serde_json::Value;

use crate::{
  keys::Does,
  line::{capital, cut, wrapped},
  model::Model,
  pick::{Choice, Entry},
};

impl Model {
  /// The rows of the settings, once their machine gave them, one for each key: an object of furb
  /// whose names are keys under it, as the skills, says how many it holds and takes the name of
  /// one more, and each of those keys stands after it and says what the object says.
  pub(crate) fn settings(&self) -> Vec<Entry> {
    let settings = self.client.settings.as_ref();
    let Some(Ok(read)) = settings.and_then(|one| one.read.as_ref()) else { return Vec::new() };
    let under = |one: &[String]| read.iter().find(|two| two.key == one && two.property.is_some());
    // The layers take the room of the widest, so the values and the layers each end in one column.
    let layers = read.iter().map(|one| self.gives(one).len()).max().unwrap_or_default();
    let row = |(place, one): (usize, &Setting)| {
      let property = one.property.as_ref().or_else(|| under(one.key.get(..1)?)?.property.as_ref());
      let says = property.map(|one| format!("  {}", one.description));
      // Each kit names its keys, a name in an object of furb stands with furb, and a key that no
      // schema names stands apart.
      let part = match &one.skill {
        Some(kit) => Cow::Owned(kit.clone()),
        None if property.is_some() => Cow::Borrowed("furb"),
        None => Cow::Borrowed("No schema"),
      };
      let draft = self.client.setting_draft(&one.key);
      let inner = |two: &&Setting| two.key.len() > one.key.len() && two.key.starts_with(&one.key);
      let value = match read.iter().filter(inner).count() {
        0 => cut(&shown(draft.unwrap_or(&one.value), one.property.as_ref()), VALUE),
        names => format!("{names} set"),
      };
      // A value that a config gives reads bright, and one that he did not save takes the accent, so
      // the eye finds what he changed.
      let given = one.layer.is_some().then_some(self.tokens.text);
      Entry {
        part,
        left: named(one),
        says: says.unwrap_or_default(),
        right: format!("{value}  {:>layers$}", self.gives(one)),
        tone: draft.map(|_| self.tokens.accent).or(given),
        key: one.key.join("."),
        choice: Choice::Setting(place),
        ..Entry::default()
      }
    };
    read.iter().enumerate().map(row).collect()
  }

  /// The layer that gives the value of a setting, nothing for a default, or that what he changed of
  /// it waits for him to save it.
  fn gives(&self, one: &Setting) -> &'static str {
    match self.client.setting_draft(&one.key) {
      Some(_) => "not saved",
      None => one.layer.map_or("", word),
    }
  }

  /// The rows of the skills, once their machine gave them: the kits that play first, then
  /// those that play on need, then the skills with no code, each with what it is for, how it plays
  /// and where it comes from.
  pub(crate) fn played(&self) -> Vec<Entry> {
    let settings = self.client.settings.as_ref();
    let Some(Ok(read)) = settings.and_then(|one| one.played.as_ref()) else { return Vec::new() };
    // Where each comes from: furb, or the folder that holds its folder of skills, as `~/.claude`,
    // since the row names the skill already. It takes the room of the widest up to `FROM`, so how
    // each plays ends in one column and a long folder never takes the room of the name.
    let from = |one: &Skill| {
      let tail = format!("/skills/{}", one.name);
      cut(one.from.strip_suffix(&tail).unwrap_or(&one.from), FROM)
    };
    let froms = read.iter().map(|one| from(one).width()).max().unwrap_or_default();
    let row = |(place, one): (usize, &Skill)| {
      let (part, stands) = match (!one.turned_by.is_null(), one.plays, one.on) {
        (false, ..) => ("Skills", "read on need"),
        (true, true, true) if one.default => ("Play", "on by default"),
        (true, true, true) => ("Play", "on"),
        (true, true, false) => ("Play", "on · off at the next session"),
        (true, false, true) => ("On need", "off · on at the next session"),
        (true, false, false) => ("On need", "off"),
      };
      // A kit that plays reads bright, and one that changes at the next session takes the
      // accent, as the model in use does in Models, so the eye finds what plays and what changes.
      let tone = match (one.plays, one.on) {
        _ if one.turned_by.is_null() => None,
        (true, true) => Some(self.tokens.text),
        (true, false) | (false, true) => Some(self.tokens.accent),
        (false, false) => None,
      };
      Entry {
        part: Cow::Borrowed(part),
        left: one.name.clone(),
        says: format!("  {}", one.description),
        right: format!("{stands}  {:<froms$}", from(one)),
        tone,
        choice: Choice::Skill(place),
        ..Entry::default()
      }
    };
    let mut rows: Vec<Entry> = read.iter().enumerate().map(row).collect();
    let order =
      |one: &Entry| ["Play", "On need", "Skills"].iter().position(|part| *part == one.part);
    rows.sort_by_key(order);
    rows
  }
}

/// The key of a setting in words, as `Max thinking tokens` and `Naming · actor`. A key that no
/// schema names stands as the config writes it.
pub(crate) fn named(one: &Setting) -> String {
  if one.property.is_none() && one.key.len() == 1 {
    return one.key.concat();
  }
  worded(&one.key)
}

/// The names of a key in words.
pub(crate) fn worded(key: &[String]) -> String {
  capital(&key.join(" · ").replace('_', " "))
}

/// A value as the control that an enter is on it: a truth as a box that it ticks, as `[x] on`, and
/// a value of a key that takes some values only with the sign that an enter takes the next.
pub(crate) fn shown(value: &Value, property: Option<&Property>) -> String {
  match value {
    Value::Bool(true) => "[x] on".to_owned(),
    Value::Bool(false) => "[ ] off".to_owned(),
    value if property.is_some_and(|one| !one.values.is_empty()) => format!("{} ›", said(value)),
    value => said(value),
  }
}

/// A value as a person says it: a text with no quotes, the items of a list, each name of an
/// object with its value, and `none` for one that holds nothing.
pub(crate) fn said(value: &Value) -> String {
  let said = match value {
    Value::Null => String::new(),
    Value::String(text) => text.clone(),
    Value::Array(items) => items.iter().map(said).collect::<Vec<_>>().join(", "),
    // An object of objects, as the providers, holds more than a row says, so the row counts it.
    Value::Object(named) if named.values().any(|one| one.is_object() || one.is_array()) => {
      format!("{} set", named.len())
    }
    Value::Object(named) => {
      let pair = |(name, one): (&String, &Value)| format!("{name} {}", said(one));
      named.iter().map(pair).collect::<Vec<_>>().join(" · ")
    }
    other => other.to_string(),
  };
  if said.is_empty() { "none".to_owned() } else { said }
}

/// The most columns of a value in its row, so a long one never takes the room of the name.
pub(crate) const VALUE: usize = 40;

/// The most columns of where a skill comes from in its row.
const FROM: usize = 12;

/// A layer of the configs in one word.
pub(crate) const fn word(layer: Layer) -> &'static str {
  match layer {
    Layer::User => "user",
    Layer::Project => "project",
    Layer::Local => "local",
  }
}

impl Model {
  /// The rows of the view of one kit, by its place among the skills: what it is for, where
  /// it comes from, how it plays now and the change that waits for the next session, then what he
  /// does to it in place: turn it on or off, reload the kits of the session, or mention it in
  /// the message.
  pub(crate) fn skill(&self, place: usize) -> Vec<Entry> {
    let Some(one) = self.client.skill_at(place) else { return Vec::new() };
    let about =
      |left: String| Entry { part: Cow::Owned(one.name.clone()), left, ..Entry::default() };
    let mut rows: Vec<Entry> = wrapped(&one.description, ABOUT).into_iter().map(about).collect();
    rows.push(about(format!("From      {}", one.from)));
    let now = if one.plays { "plays in this session" } else { "does not play in this session" };
    rows.push(about(format!("Now       {now}")));
    if one.plays != one.on && !one.turned_by.is_null() {
      let next = if one.on { "on" } else { "off" };
      rows.push(about(format!("Next      {next} at the next session")));
    }
    let act = |left: &str, choice| Entry {
      part: Cow::Borrowed("Do"),
      left: left.to_owned(),
      choice,
      ..Entry::default()
    };
    if !one.turned_by.is_null() {
      let turn = if one.on { "Turn it off" } else { "Turn it on" };
      rows.push(act(turn, Choice::Turn(place)));
    }
    rows.push(act("Reload the skills of this session", Choice::Key(Does::Reload)));
    rows.push(act("Mention it in the message", Choice::Added(format!("/{}", one.name))));
    rows
  }
}

/// The columns of the rows of a list part that hold a text: what a kit is for in its view, and why
/// a read came to nothing.
pub(crate) const ABOUT: usize = 72;
