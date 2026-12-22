//! The editor of one setting as the window draws it, as a list part: each value of a list, each
//! name of an object, or the value that he writes, then what he does to it. A row for each thing
//! that he can do says it in words, so a click does what a key does.

use furb::world::config::Property;
use furb_client::{Edit, Editor, Filling, Matched, ranked};
use serde_json::{Value, json};

use crate::{
  line::cut,
  model::Model,
  pick::{Choice, Entry, Pick, Picker},
  settings::{VALUE, named, said, shown, word, worded},
};

impl Model {
  /// The rows of the part of a setting that he edits.
  pub(crate) fn edited(&self) -> Vec<Entry> {
    let Some(editor) = self.client.editor() else { return Vec::new() };
    let setting = self.client.edited_setting();
    let mut names = vec![setting.map_or_else(|| worded(&editor.key), named)];
    names.extend(self.client.trail_of_part());
    let mut rows = self.parts(&names.join(" · "));
    if rows.is_empty() {
      rows.push(self.written(editor, names));
      rows.extend(self.offers());
    }
    if editor.filling == Filling::Part {
      rows.extend(self.edits(editor));
    }
    rows
  }

  /// The rows of the values of a list, each with its place, or of an object, each with its name,
  /// under a head, then the row that adds one; none while the part is a value that he writes.
  fn parts(&self, head: &str) -> Vec<Entry> {
    let Some(items) = self.client.items() else { return Vec::new() };
    let list = self.client.part().is_some_and(Value::is_array);
    let wide = items.len().to_string().len();
    let entry = |left: String, right: String, edit| Entry {
      part: head.to_owned().into(),
      left,
      right,
      tone: Some(self.tokens.text),
      choice: Choice::Edit(edit),
      ..Entry::default()
    };
    let mut rows = Vec::with_capacity(items.len() + 1);
    for one in items {
      let (left, right) = if list {
        (format!("{:>wide$}  {}", one.name, said(one.value)), String::new())
      } else {
        (one.name, cut(&shown(one.value, None), VALUE))
      };
      rows.push(entry(left, right, Edit::Open(one.at)));
    }
    let add = if list { "Add a value" } else { "Add a name" };
    rows.push(entry(add.to_owned(), String::new(), Edit::Add));
    rows
  }

  /// The row of the value that he writes: its key, what it does and what it takes, and at its right
  /// the value that he writes as it would stand, else in the hue of a fault that its key does not
  /// take it, so he reads the refusal before he sends it. A boolean shows the box that enter turns.
  fn written(&self, editor: &Editor, mut names: Vec<String>) -> Entry {
    let property = self.client.part_property();
    let does = property.map_or_else(String::new, |one| format!("{} ", one.description));
    let text = self.picker.as_ref().map_or("", |one| one.filter.as_str());
    let key = editor.key.join(".");
    if editor.filling == Filling::Name {
      let (part, left) = (names.join(" · ").into(), "The name".to_owned());
      let choice = Choice::Edit(Edit::Write);
      return Entry { part, left, says: does, key, choice, ..Entry::default() };
    }
    let takes = property.map_or_else(|| "any value of JSON".to_owned(), Property::wanted);
    let danger = self.tokens.danger;
    let turns = self.client.part().filter(|one| one.is_boolean() && text.is_empty());
    let (right, tone, edit) = match (turns, self.client.written(text)) {
      (Some(on), _) => (shown(on, None), None, Edit::Flip),
      (None, Ok(value)) if property.is_none_or(|one| one.takes(&value)) => {
        (cut(&shown(&value, None), VALUE), None, Edit::Write)
      }
      (None, Ok(_)) => (format!("not {takes}"), Some(danger), Edit::Write),
      (None, Err(why)) => (why.to_owned(), (!text.is_empty()).then_some(danger), Edit::Write),
    };
    let left = names.pop().unwrap_or_default();
    let (part, says) = (names.join(" · ").into(), format!("  {does}It takes {takes}."));
    let choice = Choice::Edit(edit);
    Entry { part, left, says, right, tone, key, choice, ..Entry::default() }
  }

  /// The rows of what his text can be, the best match of it first, under the text that he writes,
  /// or that the machine did not give its models yet.
  fn offers(&self) -> Vec<Entry> {
    let values = self.client.edit_offers();
    let texts: Vec<String> = values.iter().map(said).collect();
    let row = |one: Matched| {
      let (left, value) = (texts.get(one.at)?.clone(), values.get(one.at)?.clone());
      let choice = Choice::Edit(Edit::Take(value));
      Some(Entry { part: "Choose one".into(), left, lit: one.lit, choice, ..Entry::default() })
    };
    let found = ranked(self.sought(), texts.iter().map(String::as_str));
    let mut rows: Vec<Entry> = found.into_iter().filter_map(row).collect();
    if self.client.filled_format().is_some() {
      // The models that the efforts wait on too, with no row that signs in to a provider.
      rows.extend(self.unread(Pick::Efforts));
    }
    rows
  }

  /// The text that finds an offer: what he writes, and none while the value stands as it was, so
  /// each other one shows.
  fn sought(&self) -> &str {
    let text = self.picker.as_ref().map_or("", |one| one.filter.trim());
    if text == self.client.edit_text() { "" } else { text }
  }

  /// Whether the text that he writes finds an offer, which enter then takes in place of the text:
  /// the row over it takes the text as it stands.
  pub(crate) fn finds_offer(&self) -> bool {
    let writes = |one: &Picker| matches!(one.of, Pick::Value | Pick::Name);
    let offer = |one: &Entry| matches!(one.choice, Choice::Edit(Edit::Take(_)));
    self.picker.as_ref().is_some_and(writes)
      && !self.sought().is_empty()
      && self.edited().get(1).is_some_and(offer)
  }

  /// The rows of what he does to the part, under its values: save or drop what he changed, give a
  /// new value a kind that a text does not write, write the part as JSON, move it in its list, and
  /// remove it.
  fn edits(&self, editor: &Editor) -> Vec<Entry> {
    let part = self.client.part();
    let holds = part.is_some_and(|one| one.is_array() || one.is_object());
    let (root, drafted) = (editor.at.is_empty(), self.client.setting_draft(&editor.key).is_some());
    let place = self.client.part_place();
    let layer = self.client.edited_setting().and_then(|one| one.layer);
    let act = |left: &str, edit| (left.to_owned(), edit);
    let mut acts = Vec::new();
    if drafted && holds {
      let save = format!("Save it in the {} config", word(self.client.edited_layer()));
      acts.push((save, Edit::Save));
    }
    if drafted && (holds || root) {
      acts.push(act("Drop the changes", Edit::Drop));
    }
    if part.is_none() && self.client.part_property().is_none() {
      acts.push(act("Make it a list of values", Edit::Make(json!([]))));
      acts.push(act("Make it names with values", Edit::Make(json!({}))));
    }
    if holds {
      acts.push(act("Write it as JSON", Edit::Json));
    }
    if place.is_some_and(|(at, _)| at > 0) {
      acts.push(act("Move it up", Edit::Move(-1)));
    }
    if place.is_some_and(|(at, many)| at + 1 < many) {
      acts.push(act("Move it down", Edit::Move(1)));
    }
    if part.is_some() && !root {
      acts.push(act("Remove it", Edit::Remove));
    }
    if root && let Some(layer) = layer {
      acts.push((format!("Take it out of the {} config", word(layer)), Edit::Remove));
    }
    let entry = |(left, edit)| Entry {
      part: "Do".into(),
      left,
      choice: Choice::Edit(edit),
      ..Entry::default()
    };
    acts.into_iter().map(entry).collect()
  }

  /// A setting taken: it takes one step in its row, or the editor opens on it.
  pub(crate) fn took_setting(&mut self, place: usize, picker: Picker) {
    if self.client.step_setting(place) {
      self.picker = Some(picker);
    } else {
      self.client.open_setting(place);
      // What the machine said of another setting says nothing of this one. A draft that it refused
      // keeps why.
      let refused = self.client.editor().map(|one| self.client.setting_draft(&one.key).is_some());
      if refused != Some(true) {
        self.client.notice = None;
      }
      self.edit_shown();
    }
  }

  /// A row of the editor taken. A text that writes nothing yet says what it lacks and stays.
  pub(crate) fn took_edit(&mut self, edit: Edit, picker: Picker) {
    match self.client.written(&picker.filter) {
      Err(why) if edit == Edit::Write => {
        self.client.notice = Some(why.to_owned());
        self.picker = Some(picker);
      }
      _ => self.edit(edit, &picker.filter),
    }
  }

  /// One step of the editor, then the part that it shows, or the settings once it left the one that
  /// he edited.
  fn edit(&mut self, edit: Edit, text: &str) {
    if self.client.edit(edit, text) {
      self.edit_shown();
    } else {
      self.edit_left();
    }
  }

  /// The list part on what the editor shows, on the part that he left last when it lists it.
  fn edit_shown(&mut self) {
    let of = match self.client.editor().map(|one| one.filling) {
      Some(Filling::Name) => Pick::Name,
      _ if self.client.items().is_some() => Pick::Parts,
      _ => Pick::Value,
    };
    let filter = self.client.edit_text();
    self.picker = Some(Picker { of, filter, at: 0, effort: None, tab: String::new() });
    let left = self.client.editor().map(|one| Choice::Edit(Edit::Open(one.from.clone())));
    let at = self.entries().iter().position(|one| Some(&one.choice) == left.as_ref());
    if let Some(picker) = self.picker.as_mut() {
      picker.at = at.unwrap_or_default();
    }
  }

  /// The settings again, on the row of the one that he edited.
  fn edit_left(&mut self) {
    self.set_back(self.client.edited_place().unwrap_or_default());
  }

  /// The editor gone back one step, or left. What he changed and did not save stays, and the window
  /// says so.
  pub(crate) fn edit_back(&mut self) {
    if self.client.edit_back() {
      return self.edit_shown();
    }
    let key = self.client.editor().map(|one| one.key.clone()).unwrap_or_default();
    if self.client.setting_draft(&key).is_some() {
      let why = format!("{} is not saved. Open it again to save it.", worded(&key));
      self.client.notice = Some(why);
    }
    self.edit_left();
  }

  /// Whether the open list part holds the values of a list in their order, which no filter hides.
  pub(crate) fn orders(&self) -> bool {
    let whole = |one: &Picker| one.of == Pick::Parts && one.filter.is_empty();
    self.picker.as_ref().is_some_and(whole) && self.client.part().is_some_and(Value::is_array)
  }

  /// The chosen value of a list that he edits moved by a count of places. Whether the list took the
  /// key.
  pub(crate) fn ordered(&mut self, by: isize) -> bool {
    if !self.orders() {
      return false;
    }
    let at = self.picker.as_ref().map(|one| one.at).unwrap_or_default();
    let chosen = self.entries().into_iter().nth(at).map(|one| one.choice);
    if let Some(Choice::Edit(open @ Edit::Open(_))) = chosen {
      self.client.edit(open, "");
      self.edit(Edit::Move(by), "");
    }
    true
  }
}
