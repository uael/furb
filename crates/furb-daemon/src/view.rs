//! The rows of a log as a face reads them.

use crate::stand::read;
use furb_log::{Entry, Log, Result, row_of};
use furb_protocol::{Did, Failed, Row};
use serde_json::Value;
use std::collections::HashMap;

/// So much of a text a face gets with its row, in bytes.
const MOST: usize = 8 << 10;
/// The same for the text of a cut, which an agent wrote for itself.
const PAST: usize = 40_000;

/// A text cut to its begin, or to its end, with how much was left out.
pub(crate) fn cut(text: &str, end: bool, left: &mut u64, most: usize) -> String {
  if text.len() <= most {
    return text.to_owned();
  }
  *left += (text.len() - most) as u64;
  if end { text.get(text.ceil_char_boundary(text.len() - most)..) } else { text.get(..text.floor_char_boundary(most)) }.unwrap_or_default().to_owned()
}

/// A value with each long text in it cut.
fn short(value: &Value, left: &mut u64, most: usize) -> Value {
  match value {
    Value::String(text) => Value::String(cut(text, false, left, most)),
    Value::Array(all) => all.iter().map(|one| short(one, left, most)).collect(),
    Value::Object(all) => all.iter().map(|(key, one)| (key.clone(), short(one, left, most))).collect(),
    _ => value.clone(),
  }
}

/// Where a program failed, from its traceback.
fn failed(text: &str) -> Failed {
  let line = text.lines().filter_map(|line| line.trim_start().strip_prefix("File \"")?.split_once(", line ")?.1.split(',').next()?.parse().ok()).next_back();
  Failed { line, why: text.lines().rfind(|line| !line.trim().is_empty() && !line.starts_with(' ')).unwrap_or_default().to_owned() }
}

/// One row for a face, or nothing for what no face draws. With `whole` no text is cut.
pub(crate) fn row(entry: &Entry, whole: bool, log: &Log) -> Option<Row> {
  let call = |row: i64| log.entry(row).ok().flatten();
  let most = if whole { usize::MAX } else { MOST };
  let mut left = 0;
  let owned = |at: usize| entry.text(at).to_owned();
  let did = match (&entry.by, entry.kind()) {
    (None, "say") => {
      let (who, about) = entry.text(1).split_once(" about ").unwrap_or((entry.text(1), ""));
      let (who, to) = who.split_once(" to ").unwrap_or((who, ""));
      let ask = if entry.said.len() > 3 { who.to_owned() } else { String::new() };
      Did::Said { who: if ask.is_empty() { who } else { who.rsplit_once('.').map_or(who, |(who, _)| who) }.to_owned(), to: to.to_owned(), about: about.to_owned(), text: cut(entry.text(2), false, &mut left, most), ask }
    }
    (None, "wrote") => Did::Wrote { name: owned(1), text: cut(entry.text(2), false, &mut left, most) },
    (None, "back") => Did::Back { to: entry.said.get(1).and_then(Value::as_i64).unwrap_or(0) },
    (None, "done") => ended(entry, call(row_of(entry.text(1))?).as_ref(), &mut left, most),
    (None, _) | (Some(_), "commands" | "begin") => return None,
    // What a start tells of the past is a note of a kit, and no cut.
    (Some(_), "told") if entry.text(1) == "past" && call(entry.cause).is_some_and(|event| event.kind() != "begin") => Did::Cut { text: cut(entry.text(2), false, &mut left, most.max(PAST)), clear: entry.said.get(3) == Some(&Value::Bool(true)) },
    // Words that came stand there already, as the event that brought them.
    (Some(_), "told") if call(entry.cause).is_some_and(|event| event.kind() == "say" && event.text(1) == entry.text(1)) => return None,
    (Some(_), "told") => {
      let text = entry.text(2);
      Did::Told { name: owned(1), text: cut(text, true, &mut left, most), fault: (entry.text(3) == "raised").then(|| failed(text)) }
    }
    (Some(by), kind) => {
      let words = entry.said.get(1..).unwrap_or_default();
      // The rows that a reply sends are what [`furb_protocol::What::Context`] gives. A reply can make a call `run` too, in any name.
      let words = if kind == "reply" || kind == "run" && !by.is_empty() { words.get(..1).unwrap_or_default() } else { words };
      Did::Call { name: entry.name(), kind: kind.to_owned(), by: by.clone(), line: entry.line, words: words.iter().map(|word| short(word, &mut left, most)).collect() }
    }
  };
  Some(Row { row: entry.row, at: entry.at, cause: entry.cause, key: entry.key.as_deref().and_then(|key| key.split_once(' ')).map_or_default(|(_, key)| key.trim_start().to_owned()), did, left })
}

fn ended(entry: &Entry, call: Option<&Entry>, left: &mut u64, most: usize) -> Did {
  let value = entry.said.get(2).unwrap_or(&Value::Null);
  let part = |at: usize| value.get(at).and_then(Value::as_str).unwrap_or_default();
  let count = |text: &str| text.lines().count() as u64;
  let who = match call.map(|call| (call.kind(), call)) {
    Some(("ask", call)) => entry.key.as_deref().and_then(|key| key.split_once(' ')).map_or("", |(who, _)| if who.starts_with('@') { who } else { call.text(1) }),
    // The name alone: a guest reads this row, and the address behind the name is not for him.
    Some(("reply", _)) => value.get("by").and_then(Value::as_str).and_then(|by| by.split(" (").next()).unwrap_or_default(),
    _ => "",
  }
  .to_owned();
  let fails = !entry.text(3).is_empty() || value.get(3) == Some(&Value::Bool(true));
  let (mut lines, mut gone, mut code) = (0, 0, None);
  let value = match call.map(Entry::kind) {
    Some("bash") => {
      lines = count(part(1));
      code = value.get(2).and_then(Value::as_i64).and_then(|code| i32::try_from(code).ok());
      Value::String(cut(part(1), true, left, most / 2))
    }
    Some("read") => {
      lines = count(part(1));
      Value::String(part(0).to_owned())
    }
    Some("write") => {
      let (added, took) = call.map_or((0, 0), |call| differ(call.text(4), call.text(2)));
      (lines, gone) = (added, took);
      Value::String(part(0).to_owned())
    }
    Some("reply") => value.get("why").cloned().unwrap_or_default(),
    _ => short(value, left, most),
  };
  let read = if call.is_some_and(|call| call.kind() == "reply") { read(entry.said.get(2)) } else { 0 };
  Did::Ended { who, read, name: entry.text(1).to_owned(), error: cut(entry.text(3), false, left, most), fails, stopped: entry.text(4).to_owned(), value, code, lines, gone }
}

/// How many lines a text has that another one has not, and the other way round.
fn differ(old: &str, new: &str) -> (u64, u64) {
  let mut count = HashMap::<&str, i64>::new();
  new.lines().for_each(|line| *count.entry(line).or_default() += 1);
  old.lines().for_each(|line| *count.entry(line).or_default() -= 1);
  let (mut added, mut gone) = (0, 0);
  for n in count.into_values() {
    if n > 0 { added += n.unsigned_abs() } else { gone += n.unsigned_abs() }
  }
  (added, gone)
}

/// A page of a log for a face: at most `most` rows before one, down to `until` in any case.
pub(crate) fn page(log: &Log, before: i64, most: usize, until: i64) -> Result<(Vec<Row>, bool)> {
  log.before(before, most, until, |entry| {
    let row = row(&entry, false, log)?;
    let size = entry.said.iter().map(|word| word.as_str().map_or(64, |text| text.len().min(MOST))).sum();
    Some((row, size))
  })
}

#[cfg(test)]
mod tests {
  use super::{Did, Entry, ended};
  use serde_json::{Value, json};

  #[test]
  fn a_reply_ends_with_the_name_of_its_account_and_why_it_answered() {
    let row = |said: Value| Entry { row: 2, at: 0.0, cause: 2, key: None, by: None, line: None, said: said.as_array().cloned().unwrap_or_default() };
    let done = row(json!(["done", "reply1", {"by": "second (ada@example.com)", "why": "first is at its limit", "read": 5, "written": 3, "new": 1, "wrote": 40}, null]));
    assert!(matches!(ended(&done, Some(&row(json!(["reply"]))), &mut 0, 100), Did::Ended { who, value, read: 9, .. } if who == "second" && value == "first is at its limit"));
  }
}
