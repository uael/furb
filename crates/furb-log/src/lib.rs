//! The one truth of a session: all that happened to its agent, in one file of SQLite.
//!
//! An *event* is what came to the agent. A *call* is what its programs asked for because of it. An event and its calls are one *step*,
//! which the log holds whole or not at all. All rows stand in one line of numbers, and a call is named by its kind and row: `bash12`.
//!
//! An agent *began* where a row `born` stands, at its birth and at each new beginning of its memory. The events after the last one, played
//! again, give the agent as it is. What stood before is there to read alone.
//!
//! The agent can go back to before a row. Nothing is deleted then: a row `back` says where to, and [`Log::line`] which rows are its past.

pub use furb_machine::{Fault, Result};

use furb_machine::{At as _, files::{digest, room, there}};
use rusqlite::{CachedStatement, Connection, ErrorCode, OpenFlags, OptionalExtension as _, Row, Transaction, TransactionBehavior, params};
use serde_json::{Value, json};
use std::{cell::RefCell, collections::{BTreeMap, BTreeSet, btree_map::Entry as Slot}, fs, mem, ops::RangeInclusive, path::{Path, PathBuf}, process::Command, thread, time::Duration};

/// The letters `furb`, as the `application_id` of the file, so no file of another program is taken for a log.
const FURB: i32 = i32::from_be_bytes(*b"furb");

/// The version of all that a home keeps of its sessions: each row of a log, the index, what `crosses.py` brings into a new memory, and what
/// a daemon says to an engine born before it. The next one opens no session of a stranger, so a person says yes to it first.
///
/// None is needed for a table more, for one more item at the end of an event or a call, for another `Stand` or for another saved memory: a
/// daemon that cannot read one of these two works it out anew from the rows.
const VERSION: i64 = 102;

/// Only `F_FULLFSYNC` reaches the disk on macOS. A log that rests takes no memory for pages that the system keeps anyway.
const COMMITS: &str = "pragma journal_mode = wal; pragma synchronous = normal; pragma fullfsync = on; pragma journal_size_limit = 1048576; pragma cache_size = -256;";

const FIELDS: &str = "row, at, cause, key, by, line, said";

/// A text of more bytes stands apart, and each row that says it names it.
const LONG: usize = 1000;

/// What names such a text. No name of an agent holds a space.
const APART: &str = "the text";

/// What names all words of a row `begin` of an earlier life, which stand apart as one text.
const WORDS: &str = "the words";

/// How much text a pack holds: what crossed from one life into the next, which hardly differs from cut to cut, and all else, which a reader
/// wants in a moment.
const CROSSED: usize = 64 << 20;
const OTHERS: usize = 4 << 20;

/// What names the past itself among what crosses into a new memory, beside each name of the agent.
const PAST: &str = "me.history";

/// The log of one session, open to write. One alone has it.
///
/// While one is open only SQLite opens its file: the close of another handle frees all locks of this process there, and two could write.
#[derive(Debug)]
pub struct Log {
  db: Connection,
  path: PathBuf,
  /// The two packs that it read last, by their numbers, until something new comes: a row names what crossed beside what was read.
  read: RefCell<[(i64, Vec<u8>); 2]>,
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
  pub fn text(&self, at: usize) -> &str { word(&self.said, at) }
  pub fn name(&self) -> String { format!("{}{}", self.kind(), self.row) }
}

/// The word at a place, or an empty text.
pub fn word(said: &[Value], at: usize) -> &str { said.get(at).and_then(Value::as_str).unwrap_or_default() }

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
    Ok(Self { db, path: path.to_owned(), read: RefCell::default() })
  }

  /// Opens a log beside the one who writes there, to read alone. Where nothing stands yet, as before its first step, it is empty.
  pub fn reads(path: &Path) -> Result<Self> {
    let stands = there(fs::metadata(path)).at(path)?.is_some();
    let mut db = if stands { Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_ONLY)? } else { Connection::open_in_memory()? };
    if begins(&db, "Begin a new session in its place")? {
      db = Connection::open_in_memory()?;
      db.execute_batch(include_str!("tables.sql"))?;
    }
    db.pragma_update(None, "mmap_size", i64::MAX)?;
    Ok(Self { db, path: path.to_owned(), read: RefCell::default() })
  }

  pub fn path(&self) -> &Path { &self.path }

  pub fn last(&self) -> Result<i64> { Ok(self.db.query_row("select coalesce(max(row), 0) from log", [], |r| r.get(0))?) }

  /// Keeps some steps at once, with what the session is and how it stands after them, so that a log alone is enough to have it back.
  ///
  /// With `sync` it returns once the disk itself holds them, so what follows from them can begin. Without it a loss of power can take them.
  ///
  /// While the disk is full it waits for room.
  pub fn record(&mut self, steps: &[Step], stands: &str, sync: bool) -> Result<()> {
    self.read.take();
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
          let said = one.said.iter().map(|word| apart(word, &to)).collect::<rusqlite::Result<Value>>()?;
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

  pub fn kind(&self, row: i64) -> Result<Option<String>> { Ok(self.asks("select kind from log where row = ?")?.query_row([row], |r| r.get(0)).optional()?) }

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
          let begins = self.all("kind = 'told' and by glob 'first*' and row between ? and ? order by row", params![one.row, span.end()])?;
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

  /// At most `most` rows before one, the oldest first, and whether none is left: down to `until` in any case, and within 1 MB at most `more`
  /// on to where their first program began. `look` gives a row as it shows, its size and that beginning.
  pub fn before<T>(&self, row: i64, most: usize, until: i64, more: i64, look: impl Fn(&Entry) -> Option<(T, usize, Option<i64>)>) -> Result<(Vec<T>, bool)> {
    // What no face draws can be a whole past, as what a reply sends, so it is not read. Nor is all of a long list of furb or a kit:
    // 1,000 signs of it show, 8 at least a value, and one more tells that some are left.
    let mut find = self.asks("select row, at, cause, key, by, line, case when kind = 'reply' then json_array(kind, said -> '$[1]')
      when kind = 'done' and octet_length(said) > 32768 and substr(said, 10, 4) in ('furb', 'look') and json_type(said, '$[2]') = 'array' then json_array(kind, said -> 1,
        json((select json_group_array(said -> fullkey) from json_each(said, '$[2]') where key < 126))) else said end from log
      where row < ? and (kind in ('say', 'wrote', 'back', 'done') or by is not null and kind not in ('commands', 'begin')) order by row desc")?;
    let mut rows = find.query([row])?;
    let (mut got, mut all, mut size, mut from, mut least) = (Vec::new(), true, 0, i64::MAX, 0);
    while let Some(row) = rows.next()? {
      let at: i64 = row.get(0)?;
      if got.len() <= most {
        least = at - more;
      }
      all = at >= until || size <= 1 << 20 && (got.len() < most || at >= from);
      if !all { break; }
      if let Some((one, takes, began)) = look(&self.entry_at(row)?) {
        size += takes;
        from = from.min(began.filter(|began| *began >= least).unwrap_or(from));
        got.push(one);
      }
    }
    got.reverse();
    Ok((got, all))
  }

  pub fn after(&self, row: i64) -> Result<Vec<Entry>> { self.all("row > ? order by row", params![row]) }

  /// The last rows before one that hold a text in any case, the newest first, each as `shows` gives it. One of which it gives nothing
  /// takes no place of another.
  pub fn find<T>(&self, text: &str, before: i64, most: usize, shows: impl Fn(&Entry) -> Option<T>) -> Result<Vec<T>> {
    // A row is JSON, so the words are looked for as JSON writes them, less its quotes. `instr` reads no sign of them as a pattern.
    // Each text is read with its own row: all at once a word said just now came after 3.5 s in a log of 1 GB, and so after 0.1 s.
    let (text, written) = (text.to_ascii_lowercase(), serde_json::to_string(text)?.to_ascii_lowercase());
    let written = written.get(1..written.len() - 1).unwrap_or_default();
    let packed = if self.has_packs()? { format!("exists(select 1 from json_tree(said) as part join packed on sha = part.atom where part.key = '{APART}')") } else { "0".to_owned() };
    let mut look = self.asks(&format!("select {FIELDS}, instr(lower(said), ?2) or exists(select 1 from json_tree(said) as part join text on sha = part.atom where part.key = '{APART}' and instr(lower(text), ?3)) as plain
      from log not indexed where row < ?1 and kind in ('say', 'wrote', 'done', 'told', 'ask', 'bash') and (plain or {packed}) order by row desc"))?;
    let (mut rows, mut found, mut packs) = (look.query(params![before, written, text])?, Vec::new(), BTreeMap::new());
    while found.len() < most && let Some(row) = rows.next()? {
      let mut near: bool = row.get(7)?;
      for sha in names(row.get_ref(6)?.as_str()?) {
        if !near && let Some((pack, at, size)) = self.packed(sha)? {
          // Rows of all times name texts of one pack, so each is opened once, and only where the words stand in it stays.
          let hits: &mut Vec<usize> = match packs.entry(pack) {
            Slot::Occupied(hits) => hits.into_mut(),
            Slot::Vacant(slot) => slot.insert(String::from_utf8(self.unpacks(pack)?)?.to_ascii_lowercase().match_indices(&text).map(|(hit, _)| hit).collect()),
          };
          near = hits.get(hits.partition_point(|hit| *hit < at)).is_some_and(|hit| *hit < at + size);
        }
      }
      // The digest of a text can hold them too, and that is no word of anybody.
      if near && let one = self.entry_at(row)? && serde_json::to_string(&one.said)?.to_ascii_lowercase().contains(written) && let Some(shown) = shows(&one) {
        found.push(shown);
      }
    }
    Ok(found)
  }

  /// The last words of somebody to the agent, the newest first.
  pub fn said(&self, who: &str, most: usize) -> Result<Vec<Entry>> {
    self.all("kind = 'say' and by is null and (json_extract(said, '$[1]') = ?1 or json_extract(said, '$[1]') like ?1 || ' about %') order by row desc limit ?2", params![who, i64::try_from(most).unwrap_or(i64::MAX)])
  }

  /// Keeps a text of furb by its digest, which it gives, so that a past plays on the text with which it was lived.
  pub fn keep(&self, text: &str) -> Result<String> { Ok(keep(&self.db, text)?) }

  pub fn text(&self, sha: &str) -> Result<String> {
    if let Some(text) = self.asks("select text from text where sha = ?")?.query_row([sha], |r| r.get(0)).optional()? {
      return Ok(text);
    }
    let lacks = || Fault(format!("{} lacks the text {sha}", self.path.display()));
    let (pack, at, size) = if self.has_packs()? { self.packed(sha)? } else { None }.ok_or_else(lacks)?;
    let mut read = self.read.borrow_mut();
    let [last, other] = &mut *read;
    if last.0 != pack {
      mem::swap(last, other);
    }
    if last.0 != pack {
      *last = <_>::default(); // before the next one takes its room
      *last = (pack, self.unpacks(pack)?);
    }
    last.1.get(at..at + size).and_then(|text| str::from_utf8(text).ok()).map(str::to_owned).ok_or_else(lacks)
  }

  /// Whether it has the tables of the packs by now, which one of a furb of before gets once a newer one opens it.
  fn has_packs(&self) -> Result<bool> { Ok(self.db.table_exists(Some("main"), "packed")?) }

  /// In which pack a text stands, from where on and how long it is.
  fn packed(&self, sha: &str) -> Result<Option<(i64, usize, usize)>> {
    let found: Option<(i64, i64, i64)> = self.asks("select pack, at, size from packed where sha = ?")?.query_row([sha], |r| Ok((r.get(0)?, r.get(1)?, r.get(2)?))).optional()?;
    found.map(|(pack, at, size)| Ok((pack, usize::try_from(at)?, usize::try_from(size)?))).transpose()
  }

  /// What a pack holds. SQLite sees no wrong byte within a value, so the pack itself says so, and all else of the log goes on.
  fn unpacks(&self, pack: i64) -> Result<Vec<u8>> {
    let all = self.asks("select said from pack where one = ?")?.query_row([pack], |r| Ok(zstd::decode_all(r.get_ref(0)?.as_blob()?)))?;
    all.map_err(|why| Fault(format!("{} is damaged where it holds what was said before an earlier cut, in pack {pack}: {why}. The session itself goes on", self.path.display())))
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
    let to = db.unchecked_transaction()?; // an immediate one would keep the session of `source` from writing until this ends
    to.execute_batch(include_str!("follow.sql"))?;
    // They read each row of the past, and this comes each minute. A source that no newer furb opened has no such table.
    if to.table_exists(Some("source"), "pack")? && to.query_row("select coalesce(max(one), 0) > (select coalesce(max(one), 0) from main.pack) from source.pack", [], |r| r.get(0))? {
      to.execute_batch(include_str!("follow_packs.sql"))?;
    }
    Ok(to.commit()?)
  }

  fn one(&self, which: &str, by: impl rusqlite::Params) -> Result<Option<Entry>> { Ok(self.all(which, by)?.into_iter().next()) }

  fn all(&self, which: &str, by: impl rusqlite::Params) -> Result<Vec<Entry>> {
    self.asks(&format!("select {FIELDS} from log where {which}"))?.query_and_then(by, |row| self.entry_at(row))?.collect()
  }

  fn entry_at(&self, row: &Row<'_>) -> Result<Entry> {
    let said: Vec<Value> = serde_json::from_str(row.get_ref(6)?.as_str()?)?;
    let apart = said.get(1).and_then(|all| all.get(WORDS)?.as_str()).filter(|_| said.len() == 2);
    let said = if said.first().is_none_or(|kind| kind != "begin") { self.whole(said)? } else if let Some(sha) = apart { serde_json::from_str(&self.text(sha)?)? } else { said };
    Ok(Entry { row: row.get(0)?, at: row.get(1)?, cause: row.get(2)?, key: row.get(3)?, by: row.get(4)?, line: row.get(5)?, said })
  }
}

/// A log that stands, for a work on its files alone, or none where nothing was written yet.
fn stands_at(path: &Path) -> Result<Option<Log>> {
  let db = Connection::open_with_flags(path, OpenFlags::SQLITE_OPEN_READ_WRITE)?;
  db.busy_timeout(Duration::from_secs(60))?;
  Ok(if begins(&db, "It stays as it is")? { None } else { Some(Log { db, path: path.to_owned(), read: RefCell::default() }) })
}

/// Makes one pack of what only an earlier life of the agent names, and says whether there was enough for one.
///
/// Others read and write there meanwhile, and when one packs the same, that pack stands. A text of before that a row names anew stays in its
/// pack, so none is lost: each stands apart by itself, or in a pack.
pub fn packs(path: &Path) -> Result<bool> {
  let Some(log) = stands_at(path)? else { return Ok(false) };
  log.db.execute_batch(&[COMMITS, include_str!("tables.sql")].concat())?;
  let now = log.db.unchecked_transaction()?;
  let Some(born) = log.born(log.last()?)? else { return Ok(false) };
  // Each name of a text in some rows, wherever it stands in one.
  let named = |which: &str| -> Result<BTreeSet<String>> {
    let (mut all, mut rows) = (BTreeSet::new(), log.asks(&format!("select said from log where {which}"))?);
    let mut each = rows.query([born.row])?;
    while let Some(row) = each.next()? { all.extend(names(row.get_ref(0)?.as_str()?).map(str::to_owned)); }
    Ok(all)
  };
  let lives = named("row >= ?")?;
  let mut pack = Pack::default();
  let mut begins = Vec::new();
  let mut rows = log.asks("select row, said from log where kind = 'begin' and row < ? and length(said) > 200 order by row")?;
  let mut each = rows.query([born.row])?;
  while pack.all.len() < CROSSED && let Some(row) = each.next()? {
    let said = row.get_ref(1)?.as_str()?;
    begins.push((row.get::<_, i64>(0)?, json!(["begin", { WORDS: pack.takes(&log.db, &digest(said.as_bytes()), Some(said))? }]).to_string()));
    for sha in names(said).filter(|sha| !lives.contains(*sha)) {
      pack.takes(&log.db, sha, None)?;
    }
  }
  drop(each);
  drop(rows);
  if pack.all.len() < CROSSED {
    (pack, begins) = <_>::default();
    let waits = named("kind = 'begin' and row < ? and length(said) > 200")?;
    let mut texts = log.asks("select sha, text from text order by rowid")?;
    let mut each = texts.query([])?;
    while pack.all.len() < OTHERS && let Some(row) = each.next()? {
      let sha = row.get_ref(0)?.as_str()?;
      if !lives.contains(sha) && !waits.contains(sha) {
        pack.takes(&log.db, sha, Some(row.get_ref(1)?.as_str()?))?;
      }
    }
    if pack.all.len() < OTHERS {
      return Ok(false);
    }
  }
  drop(now);
  let mut small = zstd::bulk::Compressor::new(3)?;
  small.long_distance_matching(true)?;
  small.window_log(27)?;
  small.include_checksum(true)?;
  let said = small.compress(&pack.all)?;
  let to = Transaction::new_unchecked(&log.db, TransactionBehavior::Immediate)?;
  to.execute("insert into pack(said) values(?)", [said])?;
  let one = to.last_insert_rowid();
  for (sha, place) in &pack.names {
    if let Some((at, size)) = place && to.prepare_cached("insert or ignore into packed values(?, ?, ?, ?)")?.execute(params![sha, one, at, size])? == 0 {
      return Ok(true);
    }
    to.prepare_cached("delete from text where sha = ?")?.execute([sha])?;
  }
  for (row, said) in begins {
    to.prepare_cached("update log set said = ? where row = ?")?.execute(params![said, row])?;
  }
  to.commit()?;
  Ok(true)
}

/// Gives the disk what a log holds for nothing, once that is all but one of so many parts of it, as half by 2. Who writes there waits meanwhile.
pub fn shrinks(path: &Path, parts: i64) -> Result<()> {
  let Some(Log { db, .. }) = stands_at(path)? else { return Ok(()) };
  let (free, all): (i64, i64) = db.query_row("select freelist_count, page_count from pragma_freelist_count, pragma_page_count", [], |r| Ok((r.get(0)?, r.get(1)?)))?;
  if free * parts > all * (parts - 1) {
    db.execute_batch(&[COMMITS, "vacuum; pragma wal_checkpoint(truncate);"].concat())?;
  }
  Ok(())
}

/// The texts of a pack behind each other, and where each one stands, or none where an older pack holds it.
#[derive(Default)]
struct Pack {
  all: Vec<u8>,
  names: Vec<(String, Option<(i64, i64)>)>,
  had: BTreeSet<String>,
}

impl Pack {
  /// Takes a text by its name, once. One that stands in an older pack only goes from beside it.
  fn takes(&mut self, db: &Connection, sha: &str, text: Option<&str>) -> rusqlite::Result<String> {
    if self.had.insert(sha.to_owned()) {
      let (at, mut find) = (self.all.len(), db.prepare_cached("select text from text where sha = ?")?);
      let mut found = find.query([sha])?;
      if db.prepare_cached("select 1 from packed where sha = ?")?.exists([sha])? {
        self.names.push((sha.to_owned(), None));
        return Ok(sha.to_owned());
      }
      if let Some(text) = text {
        self.all.extend_from_slice(text.as_bytes());
      } else if let Some(row) = found.next()? {
        self.all.extend_from_slice(row.get_ref(0)?.as_str()?.as_bytes());
      } else {
        return Ok(sha.to_owned()); // it only looks like a name
      }
      let number = |at: usize| i64::try_from(at).unwrap_or(i64::MAX);
      self.names.push((sha.to_owned(), Some((number(at), number(self.all.len() - at)))));
      self.all.push(0); // so no words are found that begin in one and end in the next
    }
    Ok(sha.to_owned())
  }
}

/// Each name of a text in a row, and what else looks like one.
fn names(said: &str) -> impl Iterator<Item = &str> { said.split('"').filter(|one| one.len() == 64 && one.bytes().all(|sign| sign.is_ascii_hexdigit())) }

/// What is wrong with the log at a path, or nothing when each part of it can be read.
///
/// That reads all of it. A fault says that nobody can read it now, as with no right to it: it can be whole, so nothing may take its place.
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

/// A word as a row holds it, where each long text is named by its digest.
fn apart(word: &Value, to: &Connection) -> rusqlite::Result<Value> {
  Ok(match word {
    Value::String(text) if text.len() > LONG => json!({ APART: keep(to, text)? }),
    Value::Array(all) => all.iter().map(|one| apart(one, to)).collect::<rusqlite::Result<_>>()?,
    Value::Object(all) => Value::Object(all.iter().map(|(name, one)| Ok((format!("{name}{}", if name.starts_with(APART) { " " } else { "" }), apart(one, to)?))).collect::<rusqlite::Result<_>>()?),
    word => word.clone(),
  })
}

/// A name of an agent that begins as [`APART`] is written with one space more, so none is taken for it. A furb of before wrote it as it is.
fn own(name: String) -> String { if name.starts_with(APART) { name.strip_suffix(' ').unwrap_or(&name).to_owned() } else { name } }
