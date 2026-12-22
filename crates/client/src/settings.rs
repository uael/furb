//! The settings of a session as its configs give them, which the operator reads and changes from
//! the window: each key with the value that wins for it, its layer, and the property that a schema
//! gives it, from furb or from a skill, or each skill of the session with how it plays, which he
//! turns on or off.

use furb_wire::{
  card::Skill,
  config::{Layer, SKILLS, Setting},
  protocol::{Answer, Config, Frame, Verb},
};
use std::{collections::HashMap, mem};

use serde_json::Value;

use crate::{
  Aim, Asked, Client, Editor, Link,
  outbox::{ONLY_READS, unread},
};

/// The settings of a session while the operator reads them: its machine and its record, whether
/// he reads its skills in place of its keys, whether they changed since its machine gave them, the
/// keys or the skills once it gave them, or why it gave none, the change of one that the client did
/// not ask yet, the editor of one while he edits it, and by its key each value that he changed and
/// that the machine did not take yet.
#[derive(Debug, Clone, Default, PartialEq)]
pub struct Settings {
  pub life: (usize, String),
  pub skills: bool,
  pub stale: bool,
  pub read: Option<Result<Vec<Setting>, String>>,
  pub played: Option<Result<Vec<Skill>, String>>,
  pub change: Option<Config>,
  pub editor: Option<Editor>,
  pub drafts: HashMap<Vec<String>, Value>,
}

impl Client {
  /// The settings of the session that the input sends to, or its skills, read again, or why none
  /// shows: a new session has no life to read them from yet. What he changed in the settings of the
  /// same session and did not save stays.
  pub fn read_settings(&mut self, skills: bool) -> Result<(), String> {
    let life = match self.target() {
      Aim::Thread(key) => (key.0, key.1.clone()),
      Aim::Session(at, life) => (at, life.to_owned()),
      Aim::New(..) => {
        return Err("Send a first message: the settings are those of a session.".to_owned());
      }
    };
    let before = self.settings.take().filter(|one| one.life == life);
    let drafts = before.map(|one| one.drafts).unwrap_or_default();
    self.settings = Some(Settings { life, skills, stale: true, drafts, ..Settings::default() });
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
      let key = if let Config::Set { key, .. } = &config { key.clone() } else { Vec::new() };
      return Some((at, Verb::Config { life, config }, Asked::Setting(key)));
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
      (Asked::Setting(key), Some(Frame::Reply { .. })) => {
        settings.drafts.remove(key);
        (settings.stale, self.set) = (true, true);
      }
      (_, Some(frame)) => self.notice = Some(unread(&frame)),
      (_, None) => {
        settings.stale = true;
        if matches!(asked, Asked::Setting(_)) {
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
    self.change(key, Some(value), None);
    true
  }

  /// The setting at a place among the settings, once its machine gave them.
  pub fn setting(&self, at: usize) -> Option<&Setting> {
    self.settings.as_ref()?.read.as_ref()?.as_ref().ok()?.get(at)
  }

  /// A setting changed by one step, by its place among the settings, in the layer that a change of
  /// its key writes: a boolean flips, and a key that takes some values only takes the next one.
  /// Whether it stepped: a key of another kind takes a value that he writes.
  pub fn step_setting(&mut self, at: usize) -> bool {
    let Some((key, value)) = self.setting(at).and_then(|one| Some((one.key.clone(), next(one)?)))
    else {
      return false;
    };
    let layer = self.layer_of(&key);
    self.change(key, Some(value), Some(layer));
    true
  }

  /// The change of a key to a value, or a key taken out of its layer when it has none, which the
  /// client asks next, in a layer, or in that of the scope of the key when none is named. One that
  /// cannot go now says why and waits for nothing.
  pub(crate) fn change(&mut self, key: Vec<String>, value: Option<Value>, layer: Option<Layer>) {
    let Some(at) = self.settings.as_ref().map(|one| one.life.0) else { return };
    let reads = || self.only_reads(at).then(|| ONLY_READS.to_owned());
    if let Some(why) = self.away(at).or_else(reads) {
      self.notice = Some(why);
    } else if let Some(settings) = self.settings.as_mut() {
      settings.change = Some(Config::Set { key, value, layer });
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
