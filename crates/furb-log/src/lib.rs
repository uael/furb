//! The one truth of a session: all that happened to its agent, in one file of SQLite.
//!
//! An *event* is what came to the agent. A *call* is what its programs asked for because of it. An event and its calls are one *step*, which the log holds whole
//! or not at all. All rows stand in one line of numbers, and a call is named by its kind and its row, as `bash12`.
//!
//! An agent *began* where a row `born` stands, at its birth and at each new beginning of its memory. The events after the last one, played
//! again, give the agent as it is. What stood before is there to read alone.
//!
//! The agent can go back to before a row. Nothing is deleted then: a row `back` says where to, and [`Log::line`] says which rows are the past of the agent since.

pub use furb_machine::{Fault, Result};

use furb_machine::{At as _, files::{digest, room, there}};
use rusqlite::{CachedStatement, Connection, ErrorCode, OpenFlags, OptionalExtension as _, Row, params};
use serde_json::{Value, json};
use std::{fs, mem, ops::RangeInclusive, path::{Path, PathBuf}, process::Command, thread, time::Duration};

/// The letters `furb`, as the `application_id` of the file, so no file of another program is taken for a log.
const FURB: i32 = i32::from_be_bytes(*b"furb");

/// The version of all that a home keeps of its sessions: each row of a log with its events and calls, the index, what `crosses.py` brings
/// into a new memory, and what a daemon says to an engine that was born before it. The next one opens no session of a stranger, so a person
/// says yes to it first.
///
/// None is needed for a table more, for one more item at the end of an event or a call, for another `Stand` or for another saved memory: a
/// daemon that cannot read one of these two works it out anew from the rows.
const VERSION: i64 = 102;

/// Only `F_FULLFSYNC` reaches the disk on macOS. A log that rests takes no memory for pages that the system keeps anyway.
const COMMITS: &str = "pragma journal_mode = wal; pragma synchronous = normal; pragma fullfsync = on; pragma journal_size_limit = 1048576; pragma cache_size = -256;";

const FIELDS: &str = "row, at, cause, key, by, line, said";

/// A text of more bytes stands apart, and each row that says it names it. Rows are read so, and written so in a row `begin` alone for now.
const LONG: usize = 1000;

/// What names such a text. No name of an agent holds a space.
const APART: &str = "the text";

/// What names the past itself among what crosses into a new memory, beside each name of the agent.
const PAST: &str = "me.history";

/// The log of one session, open to write. One alone has it.
///
/// In a process that has one open nothing but SQLite opens its file: the close of any other handle on
/// it frees all locks of that process there, and two could write.
#[derive(Debug)]
pub struct Log {
  db: Connection,
  path: PathBuf,
}

#[derive(Clone, Debug, PartialEq)]
pub struct Entry {
  pub row: i64,
  /// When, in seconds since 1970.
  pub at: f64,
  /// The row of the event of its step, which is its own for the event itself.
  pub cause: i64,
  /// What names the event for who brought it, so it counts once.
  pub key: Option<String>,
  /// The program that made this call, or an empty text for the engine and a kit. An event has none.
  pub by: Option<String>,
  pub line: Option<u32>,
  /// Its kind, then its words.
  pub said: Vec<Value>,
}

impl Entry {
  pub fn kind(&self) -> &str { self.text(0) }
  /// The word at a place, when it is a text.
  pub fn text(&self, at: usize) -> &str { word(&self.said, at) }
  pub fn name(&self) -> String { format!("{}{}", self.kind(), self.row) }
}

/// The word at a place, or an empty text.
pub fn word(said: &[Value], at: usize) -> &str { said.get(at).and_then(Value::as_str).unwrap_or_default() }

/// The number at a place, or 0.
pub fn number(said: &[Value], at: usize) -> i64 { said.get(at).and_then(Value::as_i64).unwrap_or(0) }

#[derive(Clone, Debug)]
pub struct Step {
  pub event: Entry,
  /// Its calls, in the order of their rows.
  pub calls: Vec<Entry>,
}

/// Whether a file is still empty. One of another program or version is a fault for a person, which ends with `to`.
fn begins(db: &Connection, to: &str) -> Result<bool> {
  let (made, version, tables): (i32, i64, i64) = db.query_row("select application_id, user_version, (select count(*) from sqlite_master) from pragma_application_id, pragma_user_version", [], |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?)))?;
  if tables > 0 && (made, version) != (FURB, VERSION) {
    return Err(Fault(format!("Another furb made this, with the version {version}, and this one knows {VERSION} alone. Nothing was changed. {to}")));
  }
  Ok(tables == 0)
}

/// Takes a file whose tables are made next for one of this furb, or says why it is none, with `to` as what he can do.
pub fn takes(db: &Connection, to: &str) -> Result<()> {
  if begins(db, to)? {
    // Beside a journal that a kill left nobody can open a file to read alone, so none is on the disk yet.
    db.execute_batch(&format!("pragma journal_mode = memory; pragma application_id = {FURB}; pragma user_version = {VERSION};"))?;
  }
  Ok(())
}

impl Log {
  /// Opens a log, or begins one where nothing stands. A file of another program, or a log of another version, stays as it is.
  pub fn open(path: &Path) -> Result<Self> {
    let db = Connection::open(path)?;
    db.busy_timeout(Duration::from_secs(60))?; // a tool of a person can hold it, and what he says waits for that
    takes(&db, &format!("Begin a new session in place of {}", path.display()))?;
    db.execute_batch(&[COMMITS, include_str!("tables.sql")].concat())?; // a kill between two tables leaves the next open the rest
    Ok(Self { db, path: path.to_owned() })
  }

  /// Opens a log beside the one who writes there, to read alone. Where nothing stands yet, as before the first step of a session, it is an
  /// empty one.
  pub fn reads(path: &Path) -> Result<Self> {
    let stands = there(fs::metadata(path)).at(path)?.is_some();
    let mut db = if stands { Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY)? } else { Connection::open_in_memory()? };
    if begins(&db, "Begin a new session in its place")? {
      db = Connection::open_in_memory()?;
      db.execute_batch(include_str!("tables.sql"))?;
    }
    db.pragma_update(None, "mmap_size", i64::MAX)?;
    Ok(Self { db, path: path.to_owned() })
  }

  pub fn path(&self) -> &Path { &self.path }

  /// The number of the last row, or 0.
  pub fn last(&self) -> Result<i64> { Ok(self.db.query_row("select coalesce(max(row), 0) from log", [], |r| r.get(0))?) }

  /// Keeps some steps at once, with what the session is and how it stands after them, so that a log alone is enough to have it back.
  ///
  /// With `sync` it returns once the disk itself holds them, so whatever follows from them can begin. Without it a loss of power can take them, and a kill not.
  ///
  /// While the disk is full it waits for room.
  pub fn record(&mut self, steps: &[Step], stands: &str, sync: bool) -> Result<()> {
    let mut full = true;
    loop {
      match self.puts(steps, stands, sync) {
        // A step whose last page was written and whose sync failed can stand once the log opens anew. Only the same step over it is sure.
        Err(why) if mem::replace(&mut full, room(&self.path)? < 64 << 20) && matches!(why.sqlite_error_code(), Some(ErrorCode::DiskFull | ErrorCode::SystemIoFailure)) => thread::sleep(Duration::from_millis(500)),
        got => return Ok(got?),
      }
    }
  }

  fn puts(&mut self, steps: &[Step], stands: &str, sync: bool) -> rusqlite::Result<()> {
    self.db.pragma_update(None, "synchronous", if sync { "full" } else { "normal" })?;
    let to = self.db.transaction()?;
    {
      let mut put = to.prepare_cached("insert into log(row, at, cause, key, by, line, kind, said) values(?, ?, ?, ?, ?, ?, ?, ?)")?;
      for step in steps {
        for one in [&step.event].into_iter().chain(&step.calls) {
          let said = one.said.iter().map(|word| apart(word, &to, one.kind() == "begin")).collect::<rusqlite::Result<Value>>()?;
          put.execute(params![one.row, one.at, one.cause, one.key, one.by, one.line, one.kind(), said.to_string()])?;
        }
      }
      to.prepare_cached("insert or replace into stands(one, said) values(1, ?)")?.execute([stands])?;
    }
    to.commit()
  }

  /// What [`Self::record`] was given last for the session.
  pub fn stands(&self) -> Result<Option<String>> { Ok(self.db.query_row("select said from stands", [], |r| r.get(0)).optional()?) }

  /// A question to this log. None sorts: SQLite does that in a file on the disk, with all the words of the rows in it.
  fn asks(&self, question: &str) -> Result<CachedStatement<'_>> {
    debug_assert!(!self.db.prepare(&format!("explain query plan {question}"))?.raw_query().mapped(|row| row.get::<_, String>(3)).any(|one| one.is_ok_and(|one| one.ends_with("ORDER BY"))), "it sorts: {question}");
    Ok(self.db.prepare_cached(question)?)
  }

  pub fn holds(&self, key: &str) -> Result<Option<Entry>> { self.one("key = ?", params![key]) }

  pub fn entry(&self, row: i64) -> Result<Option<Entry>> { self.one("row = ?", params![row]) }

  /// The first event at a row or after it.
  pub fn next(&self, row: i64) -> Result<Option<Entry>> { self.one("by is null and row >= ? order by row limit 1", params![row]) }

  pub fn end(&self, name: &str) -> Result<Option<Entry>> { self.one("kind = 'done' and row > ? and json_extract(said, '$[1]') = ? order by row desc limit 1", params![row_of(name).unwrap_or(0), name]) }

  /// All the text of a program that came so far.
  pub fn wrote(&self, name: &str) -> Result<String> {
    let parts = self.all("kind = 'wrote' and by is null and row > ? and json_extract(said, '$[1]') = ? order by row", params![row_of(name).unwrap_or(0), name])?;
    Ok(parts.iter().map(|part| part.text(2)).collect())
  }

  /// The row `born` of the memory that the agent had at a row.
  pub fn born(&self, top: i64) -> Result<Option<Entry>> {
    let last = |span: RangeInclusive<i64>| self.one("kind = 'born' and by is null and row between ? and ? order by row desc limit 1", params![span.start(), span.end()]);
    self.line(top)?.into_iter().rev().find_map(|span| last(span).transpose()).transpose()
  }

  /// Which rows are the past of the agent as it was after a row, the oldest first. It is one span until the agent goes back.
  pub fn line(&self, mut top: i64) -> Result<Vec<RangeInclusive<i64>>> {
    let mut spans = Vec::new();
    while let Some(back) = self.one("kind = 'back' and by is null and row <= ? order by row desc limit 1", params![top])? {
      spans.push(back.row + 1..=top);
      top = back.said.get(1).and_then(Value::as_i64).unwrap_or(1) - 1;
    }
    spans.push(1..=top);
    spans.reverse();
    Ok(spans)
  }

  /// The row `born` from which the agent, as it was after the row `top`, is played, and each event after it in its order.
  pub fn past(&self, top: i64) -> Result<(Option<Entry>, Vec<Entry>)> {
    let (born, mut events) = (self.born(top)?, Vec::new());
    let from = born.as_ref().map_or(1, |born| born.row + 1);
    for span in self.line(top)? {
      events.append(&mut self.all("by is null and row between ? and ? order by row", params![from.max(*span.start()), span.end()])?);
    }
    Ok((born, events))
  }

  pub fn calls(&self, event: i64) -> Result<Vec<Entry>> {
    // A step has its rows behind its event, so the first event after it ends the look.
    self.all("row > ?1 and row < coalesce((select row from log where row > ?1 and by is null order by row limit 1), ?2) order by row", params![event, i64::MAX])
  }

  /// What the model reads as it stands at the row `top`, a name and a text for each part: all that its last request sent, or after a cut
  /// what stayed of that and what every past begins with. What came since then is in neither.
  pub fn sent(&self, top: i64) -> Result<Vec<(String, String)>> {
    let mut asked = Vec::new();
    'all: for span in self.line(top)?.into_iter().rev() {
      let mut look = self.asks(&format!("select {FIELDS} from log not indexed where (kind = 'reply' and by is not null or kind = 'begin' and by is null) and row between ? and ? order by row desc"))?;
      let mut rows = look.query(params![span.start(), span.end()])?;
      while let Some(row) = rows.next()? {
        let one = self.entry_at(row)?;
        if one.kind() == "begin" {
          let Some(past) = one.said.get(2).and_then(|names| names.get(PAST)?.get(1)).filter(|_| asked.is_empty()) else { continue };
          let begins = self.all("kind = 'told' and by = 'first' and row between ? and ? order by row", params![one.row, span.end()])?;
          let stays: Vec<Vec<(String, String)>> = serde_json::from_value(self.whole(vec![past.clone()])?.into())?;
          return Ok(begins.iter().map(|one| (one.text(1).to_owned(), one.text(2).to_owned())).chain(stays.into_iter().flatten()).collect());
        }
        let (_, _, same, new): (String, String, usize, Vec<(String, String)>) = serde_json::from_value(one.said.into())?;
        asked.push((same, new));
        if same == 0 {
          break 'all;
        }
      }
    }
    Ok(asked.into_iter().rev().fold(Vec::new(), |mut all, (same, mut new)| {
      all.truncate(same);
      all.append(&mut new);
      all
    }))
  }

  /// At most `most` rows before one, the oldest first, for which `look` gives something. It ends before what `look` counts passes 1 MB.
  pub fn before<T>(&self, before: i64, most: usize, until: i64, mut look: impl FnMut(Entry) -> Option<(T, usize)>) -> Result<(Vec<T>, bool)> {
    let mut find = self.asks(&format!("select {FIELDS} from log where row < ? order by row desc"))?;
    let mut rows = find.query([before])?;
    let (mut got, mut size) = (Vec::new(), 0);
    while let Some(row) = rows.next()? {
      let entry = self.entry_at(row)?;
      if (got.len() >= most || size > 1 << 20) && entry.row < until {
        got.reverse();
        return Ok((got, false));
      }
      if let Some((one, takes)) = look(entry) {
        size += takes;
        got.push(one);
      }
    }
    got.reverse();
    Ok((got, true))
  }

  pub fn after(&self, row: i64) -> Result<Vec<Entry>> { self.all("row > ? order by row", params![row]) }

  /// The last rows before one that hold a text in any case, the newest first.
  pub fn find(&self, text: &str, before: i64, most: usize) -> Result<Vec<Entry>> {
    // A row is JSON, so the words are looked for as JSON writes them, less its quotes. `instr` reads no sign of them as a pattern.
    let (text, written) = (text.to_ascii_lowercase(), serde_json::to_string(text)?.to_ascii_lowercase());
    let written = written.get(1..written.len() - 1).unwrap_or_default();
    let mut look = self.asks(&format!("select {FIELDS} from log not indexed where row < ? and kind in ('say', 'wrote', 'done', 'told', 'ask', 'bash') and (instr(lower(said), ?)
      or exists(select 1 from json_tree(said) as part where part.key = '{APART}' and part.atom in (select sha from text where instr(lower(text), ?)))) order by row desc"))?;
    // The digest of a text can hold them too, and that is no word of anybody.
    let holds = |one: &Result<Entry>| one.as_ref().map_or(true, |one| serde_json::to_string(&one.said).is_ok_and(|said| said.to_ascii_lowercase().contains(written)));
    look.query_and_then(params![before, written, text], |row| self.entry_at(row))?.filter(holds).take(most).collect()
  }

  /// The last words of somebody to the agent, the newest first.
  pub fn said(&self, who: &str, most: usize) -> Result<Vec<Entry>> {
    self.all("kind = 'say' and by is null and (json_extract(said, '$[1]') = ?1 or json_extract(said, '$[1]') like ?1 || ' about %') order by row desc limit ?2", params![who, i64::try_from(most).unwrap_or(i64::MAX)])
  }

  /// Keeps a text of furb by its digest, which it gives, so that a past plays on the text with which it was lived.
  pub fn keep(&self, text: &str) -> Result<String> { Ok(keep(&self.db, text)?) }

  /// A text that [`Self::keep`] kept.
  pub fn text(&self, sha: &str) -> Result<String> {
    self.db.query_row("select text from text where sha = ?", [sha], |r| r.get(0)).optional()?.ok_or_else(|| Fault(format!("{} lacks the text {sha}", self.path.display())))
  }

  /// The words of a row with each text that stands apart. All else gives them so, but for a row `begin`, since nobody reads what crossed.
  pub fn whole(&self, said: Vec<Value>) -> Result<Vec<Value>> {
    said.into_iter().map(|word| Ok(match word {
      Value::Array(all) => self.whole(all)?.into(),
      Value::Object(all) => match all.get(APART).and_then(Value::as_str).filter(|sha| all.len() == 1 && sha.len() == 64) {
        Some(sha) => self.text(sha)?.into(),
        None => {
          let (names, all): (Vec<_>, Vec<_>) = all.into_iter().unzip();
          Value::Object(names.into_iter().map(own).zip(self.whole(all)?).collect())
        }
      },
      word => word,
    })).collect()
  }

  /// Copies the log to a place where nothing stands, also beside who writes here. It costs nearly nothing where the disk can clone a file.
  ///
  /// With a row it is the past of another session, up to that row. That one has none of the keys, so what is said to one is not taken for
  /// said to the other. Once a row is gone it does not say how it stands: who opens it plays it.
  pub fn copy(&self, to: &Path, row: Option<i64>) -> Result<()> {
    let [new, wal, old] = ["-new", "-new-wal", "-wal"].map(|end| PathBuf::from(format!("{}{end}", to.display())));
    for left in [&new, &wal, &old] {
      there(fs::remove_file(left)).at(left)?;
    }
    // While this reads, each page of now stands in the log or in its `-wal`. One can move over meanwhile, so that file comes last.
    let now = self.db.unchecked_transaction()?;
    self.last()?;
    for (from, to) in [(self.path.clone(), &new), (PathBuf::from(format!("{}-wal", self.path.display())), &wal)] {
      // A program of its own, since a file that closes in this one takes the locks of SQLite away.
      let (program, how) = if cfg!(target_os = "macos") { ("/bin/cp", "-c") } else { ("cp", "--reflink=auto") };
      let done = Command::new(program).arg(how).args([&from, to]).output().at(program)?;
      if !done.status.success() {
        return Err(Fault(String::from_utf8_lossy(&done.stderr).trim().to_owned()));
      }
    }
    drop(now);
    let db = Connection::open(&new)?;
    if let Some(row) = row {
      db.execute_batch(&format!("begin; delete from log where row > {row}; delete from stands where changes() > 0; update log set key = null where key is not null; commit;"))?;
    }
    db.execute_batch("pragma wal_checkpoint(truncate);")?; // the one file that gets the name holds all
    db.close().map_err(|(_, why)| why)?;
    fs::rename(&new, to).at(to)
  }

  /// Brings this log up to the one at `source`, of which it is a second copy: it takes each row and each text that it lacks.
  pub fn follow(&self, source: &Path) -> Result<()> {
    // Without the leave to make a file, or an empty log comes in the place of one that went meanwhile.
    let db = Connection::open_with_flags(&self.path, OpenFlags::SQLITE_OPEN_READ_WRITE)?;
    db.execute_batch(COMMITS)?;
    db.execute("attach database ? as source", [source.to_string_lossy()])?;
    Ok(db.execute_batch(include_str!("follow.sql"))?)
  }

  fn one(&self, which: &str, by: impl rusqlite::Params) -> Result<Option<Entry>> { Ok(self.all(which, by)?.into_iter().next()) }

  fn all(&self, which: &str, by: impl rusqlite::Params) -> Result<Vec<Entry>> {
    self.asks(&format!("select {FIELDS} from log where {which}"))?.query_and_then(by, |row| self.entry_at(row))?.collect()
  }

  fn entry_at(&self, row: &Row<'_>) -> Result<Entry> {
    let said: Vec<Value> = serde_json::from_str(row.get_ref(6)?.as_str()?)?;
    let said = if said.first().is_some_and(|kind| kind == "begin") { said } else { self.whole(said)? };
    Ok(Entry { row: row.get(0)?, at: row.get(1)?, cause: row.get(2)?, key: row.get(3)?, by: row.get(4)?, line: row.get(5)?, said })
  }
}

/// What is wrong with the log at a path, or nothing when each part of it can be read.
///
/// That reads all of it. A fault says that nobody can read it now, as with no
/// right to it or on a disk that fails: it can be whole, so nothing may take its place.
pub fn damage(path: &Path) -> Result<Option<String>> {
  let said = Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY).and_then(|db| db.query_row("pragma quick_check(1)", [], |r| r.get::<_, String>(0)));
  match said {
    Ok(said) => Ok((said != "ok").then_some(said)),
    Err(why) if matches!(why.sqlite_error_code(), Some(ErrorCode::DatabaseCorrupt | ErrorCode::NotADatabase)) => Ok(Some(why.to_string())),
    Err(why) => Err(Fault::at(path)(why)),
  }
}

/// The row of a call by its name, as 12 for `bash12`.
pub fn row_of(name: &str) -> Option<i64> { name.trim_start_matches(|c: char| !c.is_ascii_digit()).parse().ok() }

fn keep(db: &Connection, text: &str) -> rusqlite::Result<String> {
  let sha = digest(text.as_bytes());
  db.prepare_cached("insert or ignore into text(sha, text) values(?, ?)")?.execute([&sha, text])?;
  Ok(sha)
}

/// A word as a row holds it, where each `long` text is named by its digest.
fn apart(word: &Value, to: &Connection, long: bool) -> rusqlite::Result<Value> {
  Ok(match word {
    Value::String(text) if long && text.len() > LONG => json!({ APART: keep(to, text)? }),
    Value::Array(all) => all.iter().map(|one| apart(one, to, long)).collect::<rusqlite::Result<_>>()?,
    Value::Object(all) => Value::Object(all.iter().map(|(name, one)| Ok((format!("{name}{}", if name.starts_with(APART) { " " } else { "" }), apart(one, to, long)?))).collect::<rusqlite::Result<_>>()?),
    word => word.clone(),
  })
}

/// A name of an agent that begins as [`APART`] is written with one space more, so none is taken for it. A furb of before wrote it as it is.
fn own(name: String) -> String { if name.starts_with(APART) { name.strip_suffix(' ').unwrap_or(&name).to_owned() } else { name } }
