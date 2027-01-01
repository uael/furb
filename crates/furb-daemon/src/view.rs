use crate::stand::read;
use furb_log::{Entry, Log, Result, number, row_of};
use furb_protocol::{Did, Failed, Row};
use serde_json::Value;
use std::collections::HashMap;
use std::mem;

/// So much of a text a face gets with its row, in bytes.
const MOST: usize = 8 << 10;
/// The same for the text of a cut, which an agent wrote for itself.
const PAST: usize = 40_000;

/// A text cut to its begin, or to its end, with how much was left out.
pub(crate) fn cut(text: &str, end: bool, left: &mut u64, most: usize) -> String {
  let over = text.len().saturating_sub(most);
  *left += over as u64;
  if end { text.get(text.ceil_char_boundary(over)..) } else { text.get(..text.floor_char_boundary(most)) }.unwrap_or_default().to_owned()
}

/// A value with its texts cut. Once `room` is spent a list ends, and an object keeps its keys, by which a face reads it.
fn short(value: &Value, left: &mut u64, most: usize, room: &mut usize) -> Value {
  let has = *room;
  *room = has.saturating_sub(value.as_str().map_or(8, str::len));
  match value {
    Value::String(text) => cut(text, false, left, most.min(has)).into(),
    Value::Array(all) => {
      let some: Vec<_> = all.iter().map_while(|one| (*room > 0).then(|| short(one, left, most, room))).collect();
      all.iter().skip(some.len()).for_each(|one| *left += one.to_string().len() as u64);
      some.into()
    }
    Value::Object(all) => all.iter().map(|(key, one)| (key.clone(), short(one, left, most, room))).collect(),
    _ => value.clone(),
  }
}

/// The line is one of this program, and none of a kit or of a script that it ran, which nobody sees here.
fn failed(name: &str, text: &str) -> Failed {
  let own = format!("File \"{name}\", line ");
  let line = text.lines().filter_map(|line| line.trim_start().strip_prefix(&own)?.split(',').next()?.parse().ok()).next_back();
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
    (None, "back") => Did::Back { to: number(&entry.said, 1) },
    (None, "done") => ended(entry, call(row_of(entry.text(1))?).as_ref(), &mut left, most),
    (None, _) | (Some(_), "commands" | "begin") => return None,
    // What a start tells of the past is a note of a kit, and no cut.
    (Some(_), "told") if entry.text(1) == "past" && call(entry.cause).is_some_and(|event| event.kind() != "begin") => Did::Cut { text: cut(entry.text(2), false, &mut left, most.max(PAST)), clear: entry.said.get(3) == Some(&Value::Bool(true)) },
    // Words that came stand there already, as the event that brought them.
    (Some(_), "told") if call(entry.cause).is_some_and(|event| event.kind() == "say" && event.text(1) == entry.text(1)) => return None,
    (Some(by), "told") => {
      let name = if by == "first" && entry.text(1).trim_start_matches("program ").starts_with("first") { by.clone() } else { owned(1) };
      Did::Told { name, text: cut(entry.text(2), true, &mut left, most), fault: (entry.text(3) == "raised").then(|| failed(entry.text(1), entry.text(2))) }
    }
    (Some(by), kind) => {
      let words = entry.said.get(1..).unwrap_or_default();
      // The rows that a reply sends are what [`furb_protocol::What::Context`] gives. A reply can make a call `run` too, in any name.
      let words = if kind == "reply" || kind == "run" && !by.is_empty() { words.get(..1).unwrap_or_default() } else { words };
      Did::Call { name: entry.name(), kind: kind.to_owned(), by: by.clone(), line: entry.line, words: words.iter().map(|word| short(word, &mut left, most, &mut { usize::MAX })).collect() }
    }
  };
  Some(Row { row: entry.row, at: entry.at, cause: entry.cause, key: entry.key.as_deref().and_then(|key| key.split_once(' ')).map_or_default(|(_, key)| key.trim_start().to_owned()), did, left })
}

fn ended(entry: &Entry, call: Option<&Entry>, left: &mut u64, most: usize) -> Did {
  let value = entry.said.get(2).unwrap_or(&Value::Null);
  let part = |at: usize| value[at].as_str().unwrap_or_default();
  let who = match call.filter(|call| call.kind() == "ask") {
    Some(call) => entry.key.as_deref().and_then(|key| key.split_once(' ')).map_or("", |(who, _)| if who.starts_with('@') { who } else { call.text(1) }).to_owned(),
    None => String::new(),
  };
  let fails = !entry.text(3).is_empty() || value[3] == true;
  let (mut lines, mut gone, mut code) = (0, 0, None);
  let value = match call.map(Entry::kind) {
    Some(kind @ ("bash" | "read")) => {
      lines = part(1).lines().count() as u64;
      code = value[2].as_i64().and_then(|code| i32::try_from(code).ok());
      // Few people open a read.
      cut(part(1), true, left, if kind == "read" { most.saturating_sub(MOST) } else { most / 2 }).into()
    }
    Some("write") => {
      (lines, gone) = call.map_or((0, 0), |call| differ(call.text(4), call.text(2)));
      part(0).into()
    }
    Some("reply") => Value::Null,
    _ => short(value, left, most, &mut { most }),
  };
  let read = if call.is_some_and(|call| call.kind() == "reply") { read(entry.said.get(2)) } else { 0 };
  Did::Ended { who, read, name: entry.text(1).to_owned(), error: cut(entry.text(3), false, left, most), fails, stopped: entry.text(4).to_owned(), value, code, lines, gone }
}

fn differ(old: &str, new: &str) -> (u64, u64) {
  let mut count = HashMap::<&str, i64>::new();
  for (text, sign) in [(new, 1), (old, -1)] { text.lines().for_each(|line| *count.entry(line).or_default() += sign); }
  count.values().fold((0, 0), |(came, went), n| (came + n.max(&0).unsigned_abs(), went + n.min(&0).unsigned_abs()))
}

/// So many rows more the first page of a face gets at most, to begin where its first program does. Of 100 replies on real logs 99 have fewer than 600.
const WHOLE: i64 = 1000;

/// The row at which the program began of which this row tells.
fn began(row: &Row) -> Option<i64> {
  let (Did::Call { by: name, .. } | Did::Wrote { name, .. } | Did::Told { name, .. } | Did::Ended { name, .. }) = &row.did else { return None };
  if name.starts_with("reply") || name.starts_with("run") { row_of(name) } else { None }
}

/// A page of a log for a face: at most `most` rows before one, down to `until` in any case.
/// `size` is what the face has already of the 1 MB at which a page ends, and grows by what this one holds.
fn page_on(log: &Log, before: i64, most: usize, until: i64, size: &mut usize) -> Result<(Vec<Row>, bool)> {
  let mut had = *size;
  log.before(before, most, until, |entry| {
    let row = row(&entry, false, log)?;
    let takes = entry.said.iter().map(|word| word.as_str().map_or(64, |text| text.len().min(MOST))).sum::<usize>();
    *size += takes;
    Some((row, takes + mem::take(&mut had)))
  })
}

pub(crate) fn page(log: &Log, before: i64, most: usize, until: i64) -> Result<(Vec<Row>, bool)> { page_on(log, before, most, until, &mut 0) }

/// The page with which a face opens a session: its last rows, and on to where the first of their programs began, while the page has room for that.
/// A face gives the work of a program its place and its title by the row that began it, so one with no such row draws them otherwise than one that saw it.
pub(crate) fn last(log: &Log, before: i64, most: usize) -> Result<(Vec<Row>, bool)> {
  let mut size = 0;
  let (mut rows, mut first) = page_on(log, before, most, i64::MAX, &mut size)?;
  let Some(mut top) = rows.first().map(|one| one.row) else { return Ok((rows, first)) };
  let least = top - WHOLE;
  while let Some(from) = rows.iter().filter_map(began).filter(|from| (least..top).contains(from)).min() {
    let (mut more, all) = page_on(log, top, usize::try_from(top - from).unwrap_or_default(), i64::MAX, &mut size)?;
    let came = more.len();
    more.retain(|one| one.row >= from);
    if more.first().is_none_or(|one| one.row > from) {
      break;
    }
    first = all && more.len() == came;
    more.append(&mut rows);
    (rows, top) = (more, from);
  }
  Ok((rows, first))
}
