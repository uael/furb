//! The settings: four files that join key by key, the later one before the one above it.

use furb_machine::{At as _, Fault, Result, files::{replace, there}};
use furb_protocol::Setting;
use serde_json::{Map, Value, json, value::Index};
use std::{collections::BTreeMap, fs, path::{Path, PathBuf}};
use toml_edit::{Array, Document, DocumentMut, InlineTable, Item, Table, TableLike, value};

/// The settings of furb itself: the key, its title, its type, its default and words for its values as JSON, and what it does.
const OWN: [(&str, &str, &str, &str, &str, &str); 9] = [
  ("model", "Model", "model", "\"\"", "{}", "Which model a new session takes, with its effort, as opus/high. With none it is the one that Codex or another such program uses here"),
  ("names", "Names for models", "table", "{}", "{}", "Each stands for a model wherever one is named, as cheap = \"haiku\", or for the first one of a list that somebody answers now"),
  ("agents.most", "Agents that work at once", "number", "0", "{\"0\": \"no bound\"}", "One above it waits until another one has its reply. With 0 all work at once"),
  ("agents.limits", "Agents of one model at once", "table", "{}", "{}", "Such as opus = 4, for each model whose name begins so"),
  ("memory", "Memory of one command", "number", "50", "{\"0\": \"no bound\", \"*\": \"* percent\"}", "How many percent of the memory of this machine a command may hold with all that it started. What holds more is ended. With 0 there is no bound"),
  ("memory_all", "Memory of all commands together", "number", "60", "{\"0\": \"no bound\", \"*\": \"* percent\"}", "How many percent of the memory of this machine all commands of all sessions may hold together. Past it the heaviest one is ended. With 0 there is no bound"),
  ("spare", "Folder for second copies", "text", "\"\"", "{}", "Each session is copied there while it works, as to another disk"),
  ("quiet", "Mark an agent without a result after", "seconds", "1200", "{}", "The list shows since when nothing came of its work"),
  ("motion", "Motion", "yes or no", "true", "{}", "A light over what works, and signs that turn. Without it nothing in the window moves by itself"),
];

/// Each setting that there is, with its default: those of furb, and those that the `kit.toml` of a kit names.
pub(crate) fn known(kits: &BTreeMap<String, (PathBuf, Value)>) -> Vec<Setting> {
  let own = OWN.map(|(key, title, kind, default, words, about)| {
    let json = |text| serde_json::from_str::<Value>(text).unwrap_or_default();
    let default = json(default);
    Setting { key: key.to_owned(), title: title.to_owned(), value: default.clone(), default, about: about.to_owned(), kind: kind.to_owned(), words: json(words), fields: Value::Null, file: None }
  });
  let mut all = own.to_vec();
  for (name, (folder, kit)) in kits {
    let whole = Setting { key: format!("kits.{name}.on"), title: text(kit, "title"), value: true.into(), default: true.into(), about: text(kit, "about"), kind: "yes or no".to_owned(), words: json!({}), fields: Value::Null, file: None };
    let from = Setting { key: format!("kits.{name}.from"), title: "Its folder".to_owned(), value: json!(folder), default: Value::Null, about: String::new(), kind: "text".to_owned(), ..whole.clone() };
    let default = json!(starts_shown(kit));
    let about = "An agent reads all that this kit gives it as it begins, and else one line of it until it needs more".to_owned();
    let shown = Setting { key: format!("kits.{name}.shown"), title: "Show its verbs from the start".to_owned(), value: default.clone(), default, about, ..whole.clone() };
    all.extend([whole, from]);
    for (key, one) in each(kit, "settings") {
      let default = one.get("default").cloned().unwrap_or(Value::Null);
      all.push(Setting { key: format!("kits.{name}.{key}"), title: text(one, "title"), value: default.clone(), default, about: text(one, "about"), kind: text(one, "type"), words: one.get("words").cloned().unwrap_or_else(|| json!({})), fields: one.get("fields").cloned().unwrap_or(Value::Null), file: None });
    }
    all.extend(folder.join("agent.py").exists().then_some(shown));
  }
  all
}

/// Whether a kit says of itself that an agent reads its verbs as it begins.
fn starts_shown(kit: &Value) -> bool { kit.get("shown").and_then(Value::as_bool).unwrap_or(false) }

/// Whether a setting can hold a key or a token, itself or in one of its fields.
pub(crate) fn secret(kind: &str, fields: &Value) -> bool { kind == "secret" || fields.as_object().is_some_and(|all| all.values().any(|one| one["type"] == "secret")) }

/// Whether a value is of a type.
fn fits(kind: &str, value: &Value) -> bool {
  match kind {
    "text" | "model" => value.is_string(),
    "number" | "seconds" => value.as_f64().is_some_and(|n| n >= 0.0),
    "yes or no" => value.is_boolean(),
    "table" => value.is_object(),
    "secret" => value.is_string() || value.is_object(),
    _ if kind.starts_with("list") => value.is_array(),
    _ if kind.contains(" or ") => value.as_str().is_some_and(|value| kind.split(" or ").any(|one| one == value)),
    _ => true,
  }
}

/// A value for the words of a refusal. What can hold a key is named by its form alone, and so is all that is long.
fn shown(kind: &str, fields: &Value, value: &Value) -> String {
  match value {
    Value::String(text) if secret(kind, fields) || text.len() > 20 => "a text".to_owned(),
    Value::Array(_) => "a list".to_owned(),
    Value::Object(_) => "a table".to_owned(),
    value => value.to_string(),
  }
}

/// Why a value cannot work there, or nothing when it can.
fn refuses(Setting { key, kind, fields, .. }: &Setting, new: &Value) -> Option<String> {
  if !fits(kind, new) {
    return Some(format!("{key} takes {kind}, and not {}", shown(kind, fields, new)));
  }
  new.as_array().into_iter().flatten().chain([new]).filter_map(Value::as_object).flatten().find_map(|(name, one)| {
    let kind = fields.get(name)?.get("type")?.as_str()?;
    let why = || if kind == "secret" { "says where a key stands, as { file = \"~/a.key\" }, and never the key itself".to_owned() } else { format!("takes {kind}, and not {}", shown(kind, &Value::Null, one)) };
    (!one.is_null() && !if kind == "secret" { one.is_object() } else { fits(kind, one) }).then(|| format!("{name} in {key} {}", why()))
  })
}

/// Why no setting has this key.
fn unknown(key: &str, known: &[Setting]) -> String {
  match key.strip_prefix("kits.").and_then(|rest| rest.split_once('.')) {
    Some((kit, _)) if !known.iter().any(|one| one.key == format!("kits.{kit}.on")) => format!("no kit {kit} is there. It counts again once its folder stands in $FURB_HOME/kits or where kits.{kit}.from says"),
    _ => format!("no setting is named {key}"),
  }
}

/// Changes one setting in a file, whose other lines stay as they are, and gives what it says then. Null takes its line away.
pub(crate) fn set(path: &Path, setting: &Setting, new: &Value) -> Result<String> {
  if let Some(why) = refuses(setting, new).filter(|_| !new.is_null()) {
    return Err(Fault(why));
  }
  let text = there(fs::read_to_string(path)).at(path)?.unwrap_or_default();
  whole(path, &text)?;
  let mut file: DocumentMut = text.parse().at(path)?;
  let mut table: &mut dyn TableLike = file.as_table_mut();
  let (tables, last) = setting.key.rsplit_once('.').unwrap_or(("", &setting.key));
  for part in tables.split('.').filter(|part| !part.is_empty()) {
    let mut new = Table::new();
    new.set_implicit(true);
    table = table.entry(part).or_insert(Item::Table(new)).as_table_like_mut().ok_or_else(|| Fault(format!("{}: {part} is no table", path.display())))?;
  }
  if new.is_null() { drop(table.remove(last)) } else { drop(table.insert(last, value(toml(new)))) }
  if let Some(folder) = path.parent() {
    fs::create_dir_all(folder).at(folder)?;
  }
  let text = file.to_string();
  replace(path, text.as_bytes()).at(path)?;
  Ok(text)
}

/// A plain value as TOML writes it.
fn toml(value: &Value) -> toml_edit::Value {
  match value {
    Value::Bool(yes) => (*yes).into(),
    Value::Number(n) => n.as_i64().map_or_else(|| n.as_f64().unwrap_or(0.0).into(), toml_edit::Value::from),
    Value::Array(all) => all.iter().map(toml).collect::<Array>().into(),
    Value::Object(all) => all.iter().filter(|(_, one)| !one.is_null()).map(|(key, one)| (key.as_str(), toml(one))).collect::<InlineTable>().into(),
    Value::String(text) => text.as_str().into(),
    Value::Null => "".into(),
  }
}

/// All files as one.
#[derive(Debug, Default)]
pub(crate) struct Joined {
  /// Each key with what the files say of it, the last one in front of the others, and where.
  pub(crate) keys: BTreeMap<String, Vec<(Value, PathBuf, usize)>>,
  /// Each line that counts as not there, and why.
  pub(crate) wrong: Vec<(PathBuf, usize, String)>,
}

/// Joins the texts of files. One that is no TOML counts as not there.
pub(crate) fn joined(files: impl IntoIterator<Item = (PathBuf, String)>) -> Joined {
  let mut all = Joined::default();
  for (path, text) in files {
    if let Ok(file) = Document::parse(text.as_str()) {
      flat(file.as_table(), "", &path, &text, &mut all);
    }
  }
  all
}

/// Refuses a text that is no TOML by the number of its line: the line itself can hold a key.
pub(crate) fn whole(path: &Path, text: &str) -> Result<()> { torn(text).map_or(Ok(()), |(line, why)| Err(Fault(format!("{}:{line} cannot be read: {why}", path.display())))) }

/// The line at which a text is no TOML, and why.
pub(crate) fn torn(text: &str) -> Option<(usize, String)> { Document::parse(text).err().map(|why| (why.span().map_or(1, |at| line(text, at.start)), why.message().to_owned())) }

fn line(text: &str, at: usize) -> usize { text.bytes().take(at).filter(|byte| *byte == b'\n').count() + 1 }

fn flat(table: &dyn TableLike, before: &str, path: &Path, text: &str, all: &mut Joined) {
  for (key, item) in table.iter() {
    let key = format!("{before}{key}");
    match item.as_table_like() {
      Some(inside) => flat(inside, &format!("{key}."), path, text, all),
      None => all.keys.entry(key).or_default().push((plain(item), path.to_owned(), line(text, item.span().map_or(0, |at| at.start)))),
    }
  }
}

/// A part of a TOML file as a plain value.
fn plain(item: &Item) -> Value {
  let named = |table: &dyn TableLike| Value::Object(table.iter().map(|(key, one)| (key.to_owned(), plain(one))).collect());
  if let Some(table) = item.as_table_like() {
    return named(table);
  }
  if let Some(all) = item.as_array_of_tables() {
    return all.iter().map(|table| named(table)).collect();
  }
  match item.as_value() {
    Some(toml_edit::Value::String(text)) => Value::String(text.value().clone()),
    Some(toml_edit::Value::Integer(n)) => Value::from(*n.value()),
    Some(toml_edit::Value::Float(n)) => Value::from(*n.value()),
    Some(toml_edit::Value::Boolean(yes)) => Value::Bool(*yes.value()),
    Some(toml_edit::Value::Array(all)) => all.iter().map(|one| plain(&Item::Value(one.clone()))).collect(),
    Some(other) => Value::String(other.to_string().trim().to_owned()),
    None => Value::Null,
  }
}

/// A whole TOML text as a plain value, or an empty one.
pub(crate) fn table(text: &str) -> Value { Document::parse(text).map_or_else(|_| Value::Object(Map::new()), |file| plain(file.as_item())) }

impl Joined {
  pub(crate) fn get(&self, key: &str) -> Option<Value> { self.keys.get(key)?.last().map(|(value, ..)| value.clone()) }

  /// Takes each line out that says nothing, and keeps why.
  pub(crate) fn judge(&mut self, known: &[Setting]) {
    let Self { keys, wrong } = self;
    keys.retain(|key, said| {
      let whole = known.iter().find(|one| one.key == *key);
      let table = known.iter().find(|one| matches!(one.kind.as_str(), "table" | "secret") && key.strip_prefix(&one.key).is_some_and(|rest| rest.starts_with('.')));
      said.retain(|(value, path, line)| {
        let why = match whole {
          Some(one) if fits(&one.kind, value) => return true,
          Some(one) => format!("{key} takes {}, and not {}", one.kind, shown(&one.kind, &one.fields, value)),
          None if table.is_some() => return true,
          None => unknown(key, known),
        };
        wrong.push((path.clone(), *line, why));
        false
      });
      !said.is_empty()
    });
  }

  /// Each setting with its value of now and the line that gives it.
  pub(crate) fn fill(&self, known: Vec<Setting>) -> Vec<Setting> {
    known.into_iter().map(|mut one| {
      let head = format!("{}.", one.key);
      for (key, said) in &self.keys {
        let Some((value, path, line)) = said.last() else { continue };
        if *key == one.key {
          one.value = value.clone();
        } else if let Some(rest) = key.strip_prefix(&head) {
          let mut whole = one.value.as_object().cloned().unwrap_or_default();
          put(&mut whole, rest, value.clone());
          one.value = Value::Object(whole);
        } else {
          continue;
        }
        one.file = Some((path.clone(), *line));
      }
      one
    }).collect()
  }

  /// What a kit reads: its own table, over the defaults that its `kit.toml` names.
  pub(crate) fn kit(&self, name: &str, kit: &Value) -> Value {
    let mut given = Map::from_iter([("shown".to_owned(), starts_shown(kit).into())]);
    for (key, one) in each(kit, "settings") {
      given.insert(key.clone(), one.get("default").cloned().unwrap_or(Value::Null));
    }
    let head = format!("kits.{name}.");
    for (key, said) in &self.keys {
      if let (Some(key), Some((value, ..))) = (key.strip_prefix(&head), said.last()) {
        put(&mut given, key, value.clone());
      }
    }
    Value::Object(given)
  }
}

/// Puts a value at a path such as `limits.week`.
fn put(into: &mut Map<String, Value>, path: &str, value: Value) {
  let Some((part, rest)) = path.split_once('.') else {
    into.insert(path.to_owned(), value);
    return;
  };
  let inside = into.entry(part.to_owned()).or_insert(Value::Null);
  if !inside.is_object() {
    *inside = Value::Object(Map::new());
  }
  if let Some(next) = inside.as_object_mut() {
    put(next, rest, value);
  }
}

/// A plain value as Python writes it.
pub(crate) fn python(value: &Value) -> String {
  match value {
    Value::Null => "None".to_owned(),
    Value::Bool(yes) => if *yes { "True" } else { "False" }.to_owned(),
    Value::Array(all) => format!("[{}]", all.iter().map(python).collect::<Vec<_>>().join(", ")),
    Value::Object(all) => format!("{{{}}}", all.iter().map(|(key, one)| format!("{}: {}", Value::String(key.clone()), python(one))).collect::<Vec<_>>().join(", ")),
    _ => value.to_string(),
  }
}

/// The text under a key of this, or an empty one.
pub(crate) fn text(of: &Value, key: impl Index) -> String { of.get(key).and_then(Value::as_str).unwrap_or_default().to_owned() }

/// What stands under a key of this, by name.
pub(crate) fn each<'a>(of: &'a Value, key: &str) -> impl Iterator<Item = (&'a String, &'a Value)> { of.get(key).and_then(Value::as_object).into_iter().flatten() }
