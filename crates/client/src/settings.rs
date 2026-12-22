//! The settings of a session as its configs give them, which the operator reads and changes from
//! the window: each key with the value that wins for it, its layer, and the property that a schema
//! gives it, from furb or from a skill, or each skill of the session with how it plays, which he
//! turns on or off.

use furb_wire::{
  card::Skill,
  config::{Kind, SKILLS, Setting},
  protocol::{Answer, Config, Frame, Verb},
};
use std::mem;

use serde_json::Value;

use crate::{
  Aim, Asked, Client, Link,
  outbox::{ONLY_READS, unread},
};

/// The settings of a session while the operator reads them: its machine and its record, whether
/// he reads its skills in place of its keys, whether they changed since its machine gave them, the
/// keys or the skills once it gave them, or why it gave none, and the change of one that the client
/// did not ask yet.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Settings {
  pub life: (usize, String),
  pub skills: bool,
  pub stale: bool,
  pub read: Option<Result<Vec<Setting>, String>>,
  pub played: Option<Result<Vec<Skill>, String>>,
  pub change: Option<Config>,
}

impl Client {
  /// The settings of the session that the input sends to, or its skills, read again, or why none
  /// shows: a new session has no life to read them from yet.
  pub fn read_settings(&mut self, skills: bool) -> Result<(), String> {
    let life = match self.target() {
      Aim::Thread(key) => (key.0, key.1.clone()),
      Aim::Session(at, life) => (at, life.to_owned()),
      Aim::New(..) => {
        return Err("Send a first message: the settings are those of a session.".to_owned());
      }
    };
    self.settings = Some(Settings { life, skills, stale: true, ..Settings::default() });
    Ok(())
  }

  /// The ask of a change of a setting, else of the settings that the operator reads while they
  /// changed since their machine gave them. Each waits while the machine lists no card or the open
  /// of the life waits for its answer, since a verb that goes nowhere has no answer.
  pub(crate) fn settings_due(&mut self) -> Option<(usize, Verb, Asked)> {
    let (at, life) = self.settings.as_ref()?.life.clone();
    let listed = self.machines.get(at).is_some_and(|told| told.link == Link::Listed);
    if !listed || self.awaits_open(at, &life) {
      return None;
    }
    let settings = self.settings.as_mut()?;
    if let Some(config) = settings.change.take() {
      return Some((at, Verb::Config { life, config }, Asked::Setting));
    }
    if !mem::take(&mut settings.stale) {
      return None;
    }
    if settings.skills {
      return Some((at, Verb::Plays { life }, Asked::Plays));
    }
    Some((at, Verb::Config { life, config: Config::Get }, Asked::Settings))
  }

  /// What a machine said to the ask of the settings, or of a change of one, or none when it went
  /// away first: the settings that it gave, or why it gave none. A read that fails after one that
  /// did not keeps what the operator reads, and the client says why; one that the loss of the
  /// machine cut goes again once the machine answers. A change that the machine took reads them
  /// again, and the client says why it refused one or that it may not have taken it. The sign-in of
  /// Codex ends as its machine answered it.
  pub fn configured(&mut self, asked: &Asked, heard: Option<Frame>) {
    if *asked == Asked::SignIn {
      return self.signed_in(heard);
    }
    let Some(settings) = self.settings.as_mut() else { return };
    match (asked, heard) {
      (Asked::Settings, Some(Frame::Reply { answer: Answer::Values(values), .. })) => {
        let read =
          values.into_iter().map(serde_json::from_value).collect::<Result<_, serde_json::Error>>();
        settings.read = Some(read.map_err(|no| no.to_string()));
      }
      (Asked::Plays, Some(Frame::Reply { answer: Answer::Skills(read), .. })) => {
        settings.played = Some(Ok(read));
      }
      (Asked::Settings, Some(frame)) if !matches!(settings.read, Some(Ok(_))) => {
        settings.read = Some(Err(unread(&frame)));
      }
      (Asked::Plays, Some(frame)) if !matches!(settings.played, Some(Ok(_))) => {
        settings.played = Some(Err(unread(&frame)));
      }
      (Asked::Setting, Some(Frame::Reply { .. })) => (settings.stale, self.set) = (true, true),
      (_, Some(frame)) => self.notice = Some(unread(&frame)),
      (_, None) => {
        settings.stale = true;
        if *asked == Asked::Setting {
          let why =
            "The machine went away before it said that it took the change. Look at it again.";
          self.notice = Some(why.to_owned());
        }
      }
    }
  }

  /// The settings or the skills read again, after their machine gave none.
  pub fn read_again(&mut self) {
    if let Some(settings) = self.settings.as_mut() {
      (settings.read, settings.played, settings.stale) = (None, None, true);
    }
  }

  /// The skill at a place among the skills that play, once its machine gave them.
  pub fn skill_at(&self, at: usize) -> Option<&Skill> {
    self.settings.as_ref()?.played.as_ref()?.as_ref().ok()?.get(at)
  }

  /// A skill with code turned off when the configs turn it on, else on, in the layer of the scope
  /// of its key, by its place among the skills. Whether it turned: a skill with no code plays no
  /// word.
  pub fn turn_skill(&mut self, at: usize) -> bool {
    let Some(one) = self.skill_at(at).filter(|one| !one.turned_by.is_null()) else { return false };
    let key = vec![SKILLS.to_owned(), one.name.clone()];
    let value = if one.on { Value::Bool(false) } else { one.turned_by.clone() };
    self.change(key, value);
    true
  }

  /// The setting at a place among the settings, once its machine gave them.
  pub fn setting(&self, at: usize) -> Option<&Setting> {
    self.settings.as_ref()?.read.as_ref()?.as_ref().ok()?.get(at)
  }

  /// A setting changed by one step, by its place among the settings, in the layer of the scope of
  /// its key: a boolean flips, and a key that takes some values only takes the next one. Whether
  /// it stepped: a key of another kind takes a value that he writes.
  pub fn step_setting(&mut self, at: usize) -> bool {
    let Some(value) = self.setting(at).and_then(next) else { return false };
    self.change_setting(at, value);
    true
  }

  /// A setting given the value that he wrote, as JSON, or as the text itself for a key of text or
  /// a text that is no JSON. The machine refuses a value that the property of its key does not
  /// take, and the client says why.
  pub fn write_setting(&mut self, at: usize, text: &str) {
    if let Some(value) = self.setting_value(at, text) {
      self.change_setting(at, value);
    }
  }

  /// The value that a text writes for a setting: JSON, but a text for a key that takes a text, and
  /// a text that is no JSON as it stands.
  pub fn setting_value(&self, at: usize, text: &str) -> Option<Value> {
    let setting = self.setting(at)?;
    let text = text.trim();
    let string = setting.property.as_ref().is_some_and(|one| one.kind == Kind::String);
    let value = serde_json::from_str(text).ok().filter(|_| !string);
    Some(value.unwrap_or_else(|| Value::String(text.to_owned())))
  }

  /// The text that the value of a setting is written as: a text as it stands, any other value as
  /// JSON.
  pub fn setting_text(&self, at: usize) -> String {
    match self.setting(at).map(|one| &one.value) {
      Some(Value::String(text)) => text.clone(),
      Some(value) => value.to_string(),
      None => String::new(),
    }
  }

  /// The change of a setting to a value, by its place among the settings.
  fn change_setting(&mut self, at: usize, value: Value) {
    if let Some(key) = self.setting(at).map(|one| one.key.clone()) {
      self.change(key, value);
    }
  }

  /// The change of a key to a value, which the client asks next, in the layer of the scope of the
  /// key. One that cannot go now says why and waits for nothing.
  fn change(&mut self, key: Vec<String>, value: Value) {
    let Some(at) = self.settings.as_ref().map(|one| one.life.0) else { return };
    let reads = || self.only_reads(at).then(|| ONLY_READS.to_owned());
    if let Some(why) = self.away(at).or_else(reads) {
      self.notice = Some(why);
    } else if let Some(settings) = self.settings.as_mut() {
      settings.change = Some(Config::Set { key, value: Some(value), layer: None });
    }
  }
}

/// The value one step after the value of a setting: the other boolean, or the value after it
/// among the values that its property names, the first after the last.
fn next(setting: &Setting) -> Option<Value> {
  let values = setting.property.as_ref().map_or(&[][..], |one| one.values.as_slice());
  match (&setting.value, values) {
    (Value::Bool(on), _) => Some(Value::Bool(!on)),
    (_, []) => None,
    (value, values) => {
      let at = values.iter().position(|one| one == value).map_or(0, |at| at + 1);
      values.get(at % values.len()).cloned()
    }
  }
}
