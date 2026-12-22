//! The editor of one setting as a form: the values of a list, the names of an object, and each of
//! them in turn down to a text, a number or a boolean. What he changes in a list or an object
//! stands in a draft until he saves it, so a value that its machine takes only whole, as an account
//! with its name and its token, is never sent half written. A draft lasts until the machine takes
//! it or he drops it, so a refusal loses nothing.

use std::mem;

use furb_wire::config::{Kind, Layer, Setting};
use serde_json::{Value, json};

use crate::Client;

/// What he fills in the part of a setting that the editor shows.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub enum Filling {
  /// The part as it stands: the values of a list, the names of an object, else its value.
  #[default]
  Part,
  /// The whole part as JSON.
  Json,
  /// The name of a value of the object that the part is.
  Name,
}

/// The part of a setting that the editor shows: the key of the setting, the JSON pointer of the
/// part in its value, which ends with `-` for a value past the last of a list, the pointer of the
/// part that he left last, which a list of parts chooses, and what he fills.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Editor {
  pub key: Vec<String>,
  pub at: String,
  pub from: String,
  pub filling: Filling,
}

/// One step of the editor.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Edit {
  /// The part at a pointer shown.
  Open(String),
  /// A value added to the list or the object that shows.
  Add,
  /// The part written as JSON.
  Json,
  /// The part made an empty list or an empty object, whose values he then adds.
  Make(Value),
  /// The text that he wrote taken, as the value of the part or as the name that he fills.
  Write,
  /// The boolean of the part turned.
  Flip,
  /// The part moved in its list by a count of places.
  Move(isize),
  /// The part removed, or the setting taken out of the layer that gives it.
  Remove,
  /// The draft sent to its machine.
  Save,
  /// The draft forgotten.
  Drop,
}

/// A value of the list or the object that shows: its pointer, its place from one or its name, and
/// the value.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Item<'a> {
  pub at: String,
  pub name: String,
  pub value: &'a Value,
}

impl Client {
  /// The editor on a setting, by its place among the settings. An object of furb whose names are
  /// settings of their own asks for the name of one, which it then shows.
  pub fn open_setting(&mut self, at: usize) {
    let Some(one) = self.setting(at) else { return };
    let filling = if one.spreads() { Filling::Name } else { Filling::Part };
    let editor = Editor { key: one.key.clone(), filling, ..Editor::default() };
    if let Some(settings) = self.settings.as_mut() {
      settings.editor = Some(editor);
    }
  }

  /// The editor, while he edits a setting.
  pub fn editor(&self) -> Option<&Editor> {
    self.settings.as_ref()?.editor.as_ref()
  }

  fn editor_mut(&mut self) -> Option<&mut Editor> {
    self.settings.as_mut()?.editor.as_mut()
  }

  /// The settings that the machine gave, none before it gave them.
  fn given(&self) -> &[Setting] {
    let read = self.settings.as_ref().and_then(|one| one.read.as_ref());
    read.and_then(|one| one.as_ref().ok()).map(Vec::as_slice).unwrap_or_default()
  }

  /// The setting of a key.
  fn setting_of(&self, key: &[String]) -> Option<&Setting> {
    self.given().iter().find(|one| one.key == key)
  }

  /// The setting that the editor edits, or none for a name that no config gives yet.
  pub fn edited_setting(&self) -> Option<&Setting> {
    self.setting_of(&self.editor()?.key)
  }

  /// The place among the settings of the one that the editor edits, else of the object that takes
  /// its name.
  pub fn edited_place(&self) -> Option<usize> {
    let key = &self.editor()?.key;
    let place = |key: &[String]| self.given().iter().position(|one| one.key == key);
    place(key).or_else(|| place(key.get(..1)?))
  }

  /// The value that he changed for a key and that its machine did not take yet.
  pub fn setting_draft(&self, key: &[String]) -> Option<&Value> {
    self.settings.as_ref()?.drafts.get(key)
  }

  /// The whole value of the setting as he changed it, else as it stands.
  fn whole_setting(&self) -> Option<&Value> {
    let key = &self.editor()?.key;
    self.setting_draft(key).or_else(|| self.setting_of(key).map(|one| &one.value))
  }

  /// The value of the part that shows, or none for one that he adds.
  pub fn part(&self) -> Option<&Value> {
    self.whole_setting()?.pointer(&self.editor()?.at).filter(|one| !one.is_null())
  }

  /// The values of the part while it shows as the list or the object that it is, and none for a
  /// part that he writes.
  pub fn items(&self) -> Option<Vec<Item<'_>>> {
    let editor = self.editor().filter(|one| one.filling == Filling::Part)?;
    let item = |name: String, step: &str, value| {
      let at = format!("{}/{step}", editor.at);
      Item { at, name, value }
    };
    match self.part()? {
      Value::Array(list) => {
        let numbered = list.iter().enumerate();
        Some(numbered.map(|(at, one)| item((at + 1).to_string(), &at.to_string(), one)).collect())
      }
      Value::Object(object) => {
        Some(object.iter().map(|(name, one)| item(name.clone(), &escaped(name), one)).collect())
      }
      _ => None,
    }
  }

  /// The names that lead from the setting to the part that shows, a value of a list by its place
  /// from one.
  pub fn trail_of_part(&self) -> Vec<String> {
    let mut held = self.whole_setting();
    let steps = self.editor().map_or("", |one| one.at.as_str()).split('/').skip(1);
    let name = |step: &str| {
      let list = held.is_some_and(Value::is_array);
      held = held.and_then(|one| one.pointer(&format!("/{step}")));
      match step.parse::<usize>() {
        Ok(at) if list => (at + 1).to_string(),
        _ if list => "new".to_owned(),
        _ => plain(step),
      }
    };
    steps.map(name).collect()
  }

  /// The place of the part in the list that holds it, and how many values that list holds.
  pub fn part_place(&self) -> Option<(usize, usize)> {
    let (within, step) = self.editor()?.at.rsplit_once('/')?;
    let list = self.whole_setting()?.pointer(within)?.as_array()?;
    Some((step.parse().ok()?, list.len()))
  }

  /// The text that the editor begins with: a text as it stands, a number, or the part as JSON when
  /// he writes it so, and nothing for a boolean, which he turns, and for a value that he adds.
  pub fn edit_text(&self) -> String {
    let Some(editor) = self.editor() else { return String::new() };
    match (editor.filling, self.part()) {
      (Filling::Part, Some(Value::String(text))) => text.clone(),
      (Filling::Part, Some(Value::Number(number))) => number.to_string(),
      (Filling::Json, Some(value)) => value.to_string(),
      _ => String::new(),
    }
  }

  /// The value that a text writes for what he fills, or what it lacks: JSON, but a text where a
  /// text stands or belongs, and a text that is no JSON as it stands.
  pub fn written(&self, text: &str) -> Result<Value, &'static str> {
    let text = text.trim();
    let filling = self.editor().map(|one| one.filling).unwrap_or_default();
    if text.is_empty() && filling == Filling::Name {
      return Err("Write the name first.");
    }
    if text.is_empty() && self.part().is_none() {
      return Err("Write the value first.");
    }
    let json = serde_json::from_str(text).ok();
    match filling {
      Filling::Json => json.ok_or("This is not JSON."),
      Filling::Part if !self.takes_text() => Ok(json.unwrap_or_else(|| text.into())),
      Filling::Part | Filling::Name => Ok(text.into()),
    }
  }

  /// Whether the part takes a text as it stands: a key of text, a part that is a text, and one that
  /// he adds beside texts alone.
  fn takes_text(&self) -> bool {
    if self.editor().is_some_and(|one| one.at.is_empty()) {
      let property = self.edited_setting().and_then(|one| one.property.as_ref());
      return property.is_some_and(|one| one.kind == Kind::String);
    }
    self.part().map_or_else(|| self.beside(Value::is_string), Value::is_string)
  }

  /// Whether the list or the object that holds the part holds values and each is of a kind.
  fn beside(&self, kind: fn(&Value) -> bool) -> bool {
    let within = self.editor().and_then(|one| one.at.rsplit_once('/'));
    match within.and_then(|(within, _)| self.whole_setting()?.pointer(within)) {
      Some(Value::Array(list)) => !list.is_empty() && list.iter().all(kind),
      Some(Value::Object(object)) => !object.is_empty() && object.values().all(kind),
      _ => false,
    }
  }

  /// The layer that a change of a key writes: the one that gives its value when that one wins over
  /// the scope of the key, since the change would else change nothing, or when the value holds
  /// others, since a part that he removes from a copy of it in another layer would come back; else
  /// the scope of the key, or of the object that holds it.
  pub(crate) fn layer_of(&self, key: &[String]) -> Layer {
    let setting = self.setting_of(key);
    let property = |one: &Setting| one.property.as_ref().map(|one| one.scope);
    let within = || self.setting_of(key.get(..1)?).and_then(property);
    let scope = setting.and_then(property).or_else(within).unwrap_or_default();
    let gives = setting.and_then(|one| {
      let holds = one.value.is_array() || one.value.is_object();
      one.layer.filter(|layer| holds || *layer > scope)
    });
    gives.unwrap_or(scope)
  }

  /// The layer that a save of the setting writes.
  pub fn edited_layer(&self) -> Layer {
    self.editor().map(|one| self.layer_of(&one.key)).unwrap_or_default()
  }

  /// One step of the editor, with the text that he wrote: whether the editor stays on the setting.
  /// A value written for the whole setting goes to its machine at once, and one for a part of it
  /// waits in the draft.
  pub fn edit(&mut self, edit: Edit, text: &str) -> bool {
    match edit {
      Edit::Open(at) => self.open_part(at),
      Edit::Add if self.part().is_some_and(Value::is_array) => {
        let at = self.editor().map(|one| format!("{}/-", one.at)).unwrap_or_default();
        self.open_part(at);
      }
      Edit::Add => self.fills(Filling::Name),
      Edit::Json => self.fills(Filling::Json),
      Edit::Make(value) => self.redraft(|whole, at| put(whole, at, value)),
      Edit::Write => match self.written(text) {
        Ok(Value::String(name)) if self.names() => self.open_name(name),
        Ok(value) => return self.put_part(value),
        Err(_) => {}
      },
      Edit::Flip => {
        let on = self.part().and_then(Value::as_bool).unwrap_or_default();
        return self.put_part(Value::Bool(!on));
      }
      Edit::Move(by) => {
        self.redraft(|whole, at| moved(whole, at, by));
        return self.up();
      }
      Edit::Remove => return self.remove_part(),
      Edit::Save => {
        self.save();
        return false;
      }
      Edit::Drop => {
        self.forget();
        return false;
      }
    }
    true
  }

  /// The editor gone back from what it shows: from a text or a name to the part, and from a part to
  /// the one that holds it. Whether it stays on the setting.
  pub fn edit_back(&mut self) -> bool {
    let spreads = self.edited_setting().is_some_and(Setting::spreads);
    let writes = self.editor().is_some_and(|one| one.filling != Filling::Part);
    if writes && !spreads {
      self.fills(Filling::Part);
      return true;
    }
    self.up()
  }

  /// Whether he fills the name of a value.
  fn names(&self) -> bool {
    self.editor().is_some_and(|one| one.filling == Filling::Name)
  }

  fn fills(&mut self, filling: Filling) {
    if let Some(editor) = self.editor_mut() {
      editor.filling = filling;
    }
  }

  /// The part at a pointer shown. One that he adds beside lists alone, or objects alone, begins as
  /// an empty one of them.
  fn open_part(&mut self, at: String) {
    if let Some(editor) = self.editor_mut() {
      (editor.at, editor.filling) = (at, Filling::Part);
    }
    if self.part().is_some() {
      return;
    }
    if self.beside(Value::is_array) {
      self.redraft(|whole, at| put(whole, at, json!([])));
    } else if self.beside(Value::is_object) {
      self.redraft(|whole, at| put(whole, at, json!({})));
    }
  }

  /// The value of a name shown, which he adds when no value has that name: a setting of its own in
  /// an object of furb whose names are settings, else a part.
  fn open_name(&mut self, name: String) {
    let spreads = self.edited_setting().is_some_and(Setting::spreads);
    let Some(editor) = self.editor_mut() else { return };
    if spreads {
      editor.key.push(name);
      editor.filling = Filling::Part;
    } else {
      let at = format!("{}/{}", editor.at, escaped(&name));
      self.open_part(at);
    }
  }

  /// A value put in the part, and the editor gone up from it, or the whole setting saved.
  fn put_part(&mut self, value: Value) -> bool {
    self.redraft(|whole, at| put(whole, at, value));
    let up = self.up();
    if !up {
      self.save();
    }
    up
  }

  /// The part taken out of its list or its object, or the setting out of the layer that gives it,
  /// so the layer under it, or its default, holds again.
  fn remove_part(&mut self) -> bool {
    self.redraft(taken);
    if self.up() {
      return true;
    }
    let given = self.edited_setting().and_then(|one| Some((one.key.clone(), one.layer?)));
    self.forget();
    if let Some((key, layer)) = given {
      self.change(key, None, Some(layer));
    }
    false
  }

  /// The editor gone up from its part to the list or the object that holds it: whether one does.
  fn up(&mut self) -> bool {
    let Some(editor) = self.editor_mut() else { return false };
    let Some(within) = editor.at.rsplit_once('/').map(|one| one.0.to_owned()) else {
      return false;
    };
    editor.from = mem::replace(&mut editor.at, within);
    editor.filling = Filling::Part;
    true
  }

  /// The draft of the setting changed at the pointer of the part, which then takes the pointer
  /// that the change gives. A draft that says what stands is none.
  fn redraft(&mut self, change: impl FnOnce(&mut Value, &str) -> Option<String>) {
    let Some(Editor { key, at, .. }) = self.editor().cloned() else { return };
    let mut whole = self.whole_setting().cloned().unwrap_or_default();
    let Some(to) = change(&mut whole, &at) else { return };
    let stands = self.setting_of(&key).is_some_and(|one| one.value == whole);
    let Some(settings) = self.settings.as_mut() else { return };
    if stands {
      settings.drafts.remove(&key);
    } else {
      settings.drafts.insert(key, whole);
    }
    if let Some(editor) = settings.editor.as_mut() {
      editor.at = to;
    }
  }

  /// The draft of the setting sent to its machine. It lasts until the machine takes it.
  fn save(&mut self) {
    let Some(key) = self.editor().map(|one| one.key.clone()) else { return };
    if let Some(value) = self.setting_draft(&key).cloned() {
      let layer = self.layer_of(&key);
      self.change(key, Some(value), Some(layer));
    }
  }

  /// The draft of the setting forgotten, so its value stands as its machine gave it.
  fn forget(&mut self) {
    let Some(settings) = self.settings.as_mut() else { return };
    if let Some(editor) = settings.editor.as_ref() {
      settings.drafts.remove(&editor.key);
    }
  }
}

/// A value put at a pointer of another, past the last of a list where the pointer ends with `-`:
/// the pointer where it then stands.
fn put(whole: &mut Value, at: &str, value: Value) -> Option<String> {
  let Some((within, step)) = at.rsplit_once('/') else {
    *whole = value;
    return Some(String::new());
  };
  match whole.pointer_mut(within)? {
    Value::Array(list) if step == "-" => {
      let place = list.len();
      list.push(value);
      return Some(format!("{within}/{place}"));
    }
    Value::Array(list) => *list.get_mut(step.parse::<usize>().ok()?)? = value,
    Value::Object(object) => {
      object.insert(plain(step), value);
    }
    _ => return None,
  }
  Some(at.to_owned())
}

/// The value at a pointer taken out of the list or the object that holds it: the same pointer.
fn taken(whole: &mut Value, at: &str) -> Option<String> {
  let (within, step) = at.rsplit_once('/')?;
  match whole.pointer_mut(within)? {
    Value::Array(list) => {
      let place = step.parse::<usize>().ok().filter(|place| *place < list.len())?;
      list.remove(place);
    }
    Value::Object(object) => {
      object.shift_remove(&plain(step))?;
    }
    _ => return None,
  }
  Some(at.to_owned())
}

/// The value at a pointer moved in its list by a count of places: the pointer where it then stands,
/// or none past an end of the list.
fn moved(whole: &mut Value, at: &str, by: isize) -> Option<String> {
  let (within, step) = at.rsplit_once('/')?;
  let list = whole.pointer_mut(within)?.as_array_mut()?;
  let place = step.parse::<usize>().ok().filter(|place| *place < list.len())?;
  let to = place.checked_add_signed(by).filter(|to| *to < list.len())?;
  let value = list.remove(place);
  list.insert(to, value);
  Some(format!("{within}/{to}"))
}

/// A name as a step of a JSON pointer writes it.
fn escaped(name: &str) -> String {
  name.replace('~', "~0").replace('/', "~1")
}

/// The name that a step of a JSON pointer writes.
fn plain(step: &str) -> String {
  step.replace("~1", "/").replace("~0", "~")
}
