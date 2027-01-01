//! The settings: four files that join key by key, the later one before the one above it.

use crate::site::reads;
use furb_machine::{At as _, Fault, Result, files::{replace, there}};
use furb_protocol::Setting;
use serde_json::{Map, Value, json, value::Index};
use std::{collections::BTreeMap, fs, iter::once, path::{Path, PathBuf}};
use toml_edit::{Document, DocumentMut, Item, Table, TableLike, value};

/// The settings of furb itself: the key, its title, its type, its default and words for its values as JSON, and what it does.
const OWN: [(&str, &str, &str, &str, &str, &str); 15] = [
  ("model", "Model", "model", "\"\"", "{}", "The model for new sessions, with its effort, such as opus/high. If you set none, furb takes the one that Codex or a similar program uses here"),
  ("names", "Model aliases", "table", "{}", "{}", "Short names for models, such as cheap = \"haiku\". Of a list, furb takes the first model that is available"),
  ("agents.most", "Agents working at the same time", "number", "0", "{\"0\": \"no limit\"}", "More wait for their turn. 0 means no limit"),
  ("agents.limits", "Agents per model at the same time", "table", "{}", "{}", "opus = 4 counts every model whose name starts with opus"),
  ("memory", "Memory for one command", "number", "50", "{\"0\": \"no limit\", \"*\": \"* percent\"}", "How much of this machine's memory a command and everything it started may use. furb stops one that uses more. 0 means no limit"),
  ("memory_all", "Memory for all commands together", "number", "60", "{\"0\": \"no limit\", \"*\": \"* percent\"}", "How much of this machine's memory the commands of all sessions may use. Above that, furb stops the largest one. 0 means no limit"),
  ("outside", "Where agents may write", "list of tables", r#"[{"what": "~/.cache", "why": "cache"}, {"what": "~/Library/Caches", "why": "cache"}, {"what": "~/.npm", "why": "cache"}, {"what": "~/.cargo/registry", "why": "cache"}, {"what": "~/.cargo/git", "why": "cache"}, {"what": "~/.cargo/.*", "why": "cache"}, {"what": "~/.rustup", "why": "cache"}, {"what": "~/.local/share/uv", "why": "cache"}, {"what": "~/.local/state", "why": "cache"}, {"what": "~/go/pkg", "why": "cache"}, {"what": "~/.swiftpm", "why": "cache"}, {"what": "~/Library/Developer/Xcode/DerivedData", "why": "cache"}]"#, r#"{"fields": {"what": {"type": "text", "about": "A folder or a file. With * at the end, all whose path starts like this. Or the name of a program, which then runs without limits"}, "why": {"type": "text", "about": "What needs it"}, "project": {"type": "text", "about": "Only in this project. Empty means in all of them"}}}"#, "Besides the project and the temporary folders of the system. An agent that needs more asks you. On a Mac this also limits every command it runs, unless furb itself runs in a sandbox, elsewhere only the files that furb writes for it. With / in the list nothing is limited"),
  ("machines", "Your other machines", "list of text", "[]", "{}", "As ssh names them, such as box. Their sessions stand in your list as judge@box, and your agents can start agents there"),
  ("takes", "Sessions from your other machines", "yes or no", "true", "{}", "With no, your other machines can't start sessions here, but you can by furb --at. They still see those that you have, and can use its local models if you lend them"),
  ("spare", "Folder for backups", "text", "\"\"", "{}", "Each session is also copied there while it works, for example to another disk"),
  ("goes_on", "Continue after a crash", "yes or no", "true", "{}", "If furb or the machine stops unexpectedly, each agent continues its work by itself afterwards. With no, agents stay paused until you resume them"),
  ("quiet", "Mark an agent without a result after", "seconds", "1200", "{}", "The session list then shows how long it has had none"),
  ("motion", "Animations", "yes or no", "true", "{}", "Moving lights and spinners show what is working. Without them nothing in the window moves by itself"),
  ("sidebar", "Sidebar", "left or right", "\"right\"", "{}", "The side it takes in a wide window"),
  ("edge", "Colored line beside your messages", "yes or no", "true", "{}", "It stands beside the input too"),
];

/// Each setting that there is, with its default: those of furb, and those that the `kit.toml` of a kit names.
pub(crate) fn known(kits: &BTreeMap<String, (PathBuf, Value)>) -> Vec<Setting> {
  let json = |text| serde_json::from_str::<Value>(text).unwrap_or_default();
  let mut all = Vec::from(OWN.map(|(key, title, kind, default, words, about)| {
    let mut words = json(words);
    let fields = words.as_object_mut().and_then(|words| words.remove("fields")).unwrap_or_default();
    Setting { words, fields, ..unset(key.to_owned(), [title, kind, about], json(default)) }
  }));
  for (name, (folder, kit)) in kits {
    all.push(unset(format!("kits.{name}.on"), [&text(kit, "title"), "yes or no", &text(kit, "about")], true.into()));
    all.push(Setting { value: json!(folder), ..unset(format!("kits.{name}.from"), ["Its folder", "text", ""], Value::Null) });
    for (key, one) in each(kit, "settings") {
      let own = unset(format!("kits.{name}.{key}"), [&text(one, "title"), &text(one, "type"), &text(one, "about")], one["default"].clone());
      all.push(Setting { words: one.get("words").cloned().unwrap_or_else(|| json!({})), fields: one["fields"].clone(), ..own });
    }
    if folder.join("agent.py").exists() {
      let about = "An agent reads everything about this kit when it starts. Otherwise it reads one line until it needs more";
      all.push(unset(format!("kits.{name}.shown"), ["Always tell the agent what this kit can do", "yes or no", about], (kit["shown"] == true).into()));
    }
  }
  all
}

/// A setting of which no file says anything, so its value is its default.
fn unset(key: String, [title, kind, about]: [&str; 3], default: Value) -> Setting {
  Setting { key, title: title.to_owned(), value: default.clone(), default, about: about.to_owned(), kind: kind.to_owned(), words: json!({}), fields: Value::Null, file: None }
}

/// Whether a setting can hold a key or a token, itself or in one of its fields.
pub(crate) fn secret(kind: &str, fields: &Value) -> bool { kind == "secret" || fields.as_object().is_some_and(|all| all.values().any(|one| one["type"] == "secret")) }

fn fits(kind: &str, value: &Value) -> bool {
  match kind {
    "text" | "model" => value.is_string(),
    "number" | "seconds" => value.as_f64().is_some_and(|n| n >= 0.0),
    "yes or no" => value.is_boolean(),
    "table" | "secret" => value.is_object(),
    _ if kind.starts_with("list") => value.is_array(),
    _ if kind.contains(" or ") => value.as_str().is_some_and(|value| kind.split(" or ").any(|one| one == value)),
    _ => true,
  }
}

/// A value for the words of a refusal. What can hold a key is named by its form alone, and so is all that is long.
fn shown(kind: &str, fields: &Value, value: &Value) -> String {
  match value {
    Value::String(text) if secret(kind, fields) || text.len() > 20 => "a text".to_owned(),
    Value::Number(_) if secret(kind, fields) => "a number".to_owned(),
    Value::Array(_) => "a list".to_owned(),
    Value::Object(_) => "a table".to_owned(),
    value => value.to_string(),
  }
}

/// Why a value cannot work there, or nothing when it can.
fn refuses(Setting { key, kind, fields, .. }: &Setting, new: &Value) -> Option<String> {
  let parts = new.as_array().into_iter().flatten().chain([new]).filter_map(Value::as_object).flatten().filter_map(|(name, one)| Some((format!("{name} in {key}"), fields.get(name)?["type"].as_str()?, one)));
  let (name, kind, one) = once((key.clone(), kind.as_str(), new)).chain(parts).find(|(_, kind, one)| !one.is_null() && !fits(kind, one))?;
  Some(if kind == "secret" { format!("{name} says where a key stands, as {{ file = \"~/a.key\" }}, and never the key itself") } else { format!("{name} takes {kind}, and not {}", shown(kind, fields, one)) })
}

/// Changes one setting in a file, whose other lines stay as they are, and gives what it says then. Null takes its line away.
pub(crate) fn set(path: &Path, setting: &Setting, new: &Value) -> Result<String> {
  if let Some(why) = refuses(setting, new) {
    return Err(Fault(why));
  }
  let text = there(reads(path)).at(path)?.unwrap_or_default();
  whole(path, &text)?;
  let mut file: DocumentMut = text.parse().at(path)?;
  let mut table: &mut dyn TableLike = file.as_table_mut();
  let (tables, last) = setting.key.rsplit_once('.').unwrap_or(("", &setting.key));
  for part in tables.split('.').filter(|part| !part.is_empty()) {
    let mut new = Table::new();
    new.set_implicit(true);
    table = table.entry(part).or_insert(Item::Table(new)).as_table_like_mut().ok_or_else(|| format!("{part} is no table")).at(path)?;
  }
  if new.is_null() { drop(table.remove(last)) } else { drop(table.insert(last, value(toml(new)))) }
  if let Some(folder) = path.parent() {
    fs::create_dir_all(folder).at(folder)?;
  }
  let text = file.to_string();
  replace(path, text.as_bytes()).at(path)?;
  Ok(text)
}

fn toml(value: &Value) -> toml_edit::Value {
  match value {
    Value::Bool(yes) => (*yes).into(),
    Value::Number(n) => n.as_i64().map_or_else(|| n.as_f64().unwrap_or(0.0).into(), toml_edit::Value::from),
    Value::Array(all) => all.iter().map(toml).collect(),
    Value::Object(all) => all.iter().filter(|(_, one)| !one.is_null()).map(|(key, one)| (key.as_str(), toml(one))).collect(),
    text => text.as_str().unwrap_or_default().into(),
  }
}

#[derive(Debug, Default)]
pub(crate) struct Joined {
  /// Each key with what the files say of it, the last one in front of the others, and where.
  pub(crate) keys: BTreeMap<String, Vec<(Value, PathBuf, usize)>>,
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
    _ => Value::String(item.to_string().trim().to_owned()),
  }
}

pub(crate) fn table(text: &str) -> Value { Document::parse(text).map_or_else(|_| Value::Object(Map::new()), |file| plain(file.as_item())) }

impl Joined {
  pub(crate) fn get(&self, key: &str) -> &Value { self.keys.get(key).and_then(|said| said.last()).map_or(&Value::Null, |one| &one.0) }

  /// The other machines of the person, by the names that can stand in a path and behind an @.
  pub(crate) fn machines(&self) -> impl Iterator<Item = &str> { self.get("machines").as_array().into_iter().flatten().filter_map(Value::as_str).filter(|at| !at.is_empty() && !at.contains(['/', '@'])) }

  /// What a file says of a kit by a name that it had before counts for the one that it has now, whose own line wins in the same file.
  pub(crate) fn renames(&mut self, was: &BTreeMap<String, String>, files: &[PathBuf]) {
    for (was, name) in was {
      let was = format!("kits.{was}.");
      for (key, mut said) in self.keys.extract_if(was.clone().., |key, _| key.starts_with(&was)).collect::<Vec<_>>() {
        let now = self.keys.entry(key.replacen(&was, &format!("kits.{name}."), 1)).or_default();
        said.append(now);
        said.sort_by_key(|(_, path, _)| files.iter().position(|one| one == path));
        *now = said;
      }
    }
  }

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
          None => match key.strip_prefix("kits.").and_then(|rest| rest.split_once('.')) {
            Some((kit, _)) if !known.iter().any(|one| one.key == format!("kits.{kit}.on")) => {
              format!("no kit {kit} is there. It counts again once its folder stands in $FURB_HOME/kits or where kits.{kit}.from says")
            }
            _ => format!("no setting is named {key}"),
          },
        };
        wrong.push((path.clone(), *line, why));
        false
      });
      !said.is_empty()
    });
  }

  /// Each setting with its value of now and the line that gives it.
  pub(crate) fn fill(&self, mut known: Vec<Setting>) -> Vec<Setting> {
    for one in &mut known {
      one.file = self.over(&one.key, &mut one.value);
    }
    known
  }

  /// What a kit reads: its own table, over the defaults that its `kit.toml` names.
  pub(crate) fn kit(&self, name: &str, kit: &Value) -> Value {
    let shown = ("shown".to_owned(), Value::Bool(kit["shown"] == true));
    let own = each(kit, "settings").map(|(key, one)| (key.clone(), one["default"].clone()));
    let mut given: Value = [shown].into_iter().chain(own).collect();
    self.over(&format!("kits.{name}"), &mut given);
    given
  }

  /// Lays what the files say of a key and of each one below it over its default, and gives the last line that does.
  fn over(&self, key: &str, value: &mut Value) -> Option<(PathBuf, usize)> {
    let mut file = None;
    for (at, said) in &self.keys {
      let Some(rest) = at.strip_prefix(key).filter(|rest| rest.is_empty() || rest.starts_with('.')) else { continue };
      let Some((new, path, line)) = said.last() else { continue };
      let mut into = &mut *value;
      for part in rest.split('.').skip(1) {
        if !into.is_object() {
          *into = json!({});
        }
        into = &mut into[part];
      }
      *into = new.clone();
      file = Some((path.clone(), *line));
    }
    file
  }
}

pub(crate) fn text(of: &Value, key: impl Index) -> String { of[key].as_str().unwrap_or_default().to_owned() }

pub(crate) fn each<'a>(of: &'a Value, key: &str) -> impl Iterator<Item = (&'a String, &'a Value)> { of[key].as_object().into_iter().flatten() }
