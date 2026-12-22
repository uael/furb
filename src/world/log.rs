//! The log of a life, `<record>.log`: every fact that the life says, in the order of the log, as an ear of a host
//! hears it, so a reader shows the life whole with no life. It holds what the record leaves out, as the rungs of each
//! ladder, each run, and each tell of a chain. It is a cache, which each life on the record writes again from its
//! first line, since a later life says every fact of its record again, before it says its own. A life writes it in
//! `<record>.log.new`, which takes the place of the log when the life keeps its first entry, after its replay, and
//! which goes when the life ends before that, so a life whose replay drifts leaves the log of the life before it as it
//! was, and nothing more.
//!
//! A life on a record that crossed to another build says again only the carry of its last engine
//! and the last segment, so its log starts with the lines of the log before it that come before
//! that segment, while that log agrees with the record up to there, then a line of keep for each
//! entry of the segment, and then what the life says. So a reader of the log still finds each fact
//! of the lives before the crossing, and the log agrees with the record.
//!
//! Its first line holds under `entries` how many entries the record held when the life opened,
//! and under `version` the version of the log. Each other line is one fact, as JSON reads a
//! value of the sandbox, but for the line `["keep", "", n]`, which says that
//! the record keeps its entry `n`, counted from 1, there. An act that no fact showed before, since an ear of the
//! engine took it, stands on the line before the first fact about it. The fact of a module stands with no words,
//! since a module is no plain value.
//!
//! The log holds each fact once, so its size follows what the life says and not the count of its
//! jumps and its crossings. The ear is one of [`observing`], so a prefix names each fact that a
//! chain is born with by its kind, its name and its speaker, and a fact carried names its chain
//! alone: the lines above hold those facts whole. The opening of a birth on a carry starts and
//! ends again each act that a value names, and the log leaves out each end that a line above
//! holds, as [`Births`] says. An older build wrote all of them whole, so a log that goes on from
//! such a log takes its lines as [`short`] gives them.
//!
//! The ear writes no
//! fsync of the log. A line waits in a buffer, which the file takes at the end of each run of
//! the sandbox, so a reader sees a fact of the log once its run ends. A line that the file
//! cannot take, as on a full disk, waits in memory with each line after it, and the ear writes
//! them in order at its next line, so the log lacks no fact once the disk has room.
//!
//! A later life makes again no act of its record that an ear of the outside made, unless that ear makes it again, and
//! says no fact about one that it does not make. So when the life keeps its first entry, the log writes each entry of
//! the record about such an act that no line shows, in the order of the record, and the log still holds every act of
//! its record.
//!
//! [`Line`] reads a line of a log from its head, and [`keep`] writes the line of keep, so the
//! format of the log has this one home, which the reader of a record with no life shares.

use serde::{Deserialize, Serialize};
use std::{
  borrow::Cow,
  collections::HashSet,
  fmt::Display,
  fs::{File, OpenOptions},
  io::{BufRead, BufReader, BufWriter, Read, Seek, SeekFrom, Write},
  ops::RangeInclusive,
  path::{Path, PathBuf},
};

use serde_json::{
  Value,
  value::{RawValue, to_raw_value},
};

use crate::{
  ear::{Co, Ear, Kept, hear, observing},
  engine::OPERATOR,
  fact::{Fact, named},
  value::{Fault, Object},
  wire::{outward, parsed},
  world::{Last, beside, each_before, kept, store::MADE},
};
use serde::de;
use std::fs;
use std::mem;

/// The kind of the line that says the record kept an entry there, in the log and in what a
/// record tells.
pub(super) const KEEP: &str = "keep";

/// How many bytes of lines the buffer holds before it hands them to the file.
const BUFFER: usize = 1 << 20;

/// The line that says the record kept its entry `n`, counted from 1, with no end of line.
pub(super) fn keep(n: usize) -> String {
  format!(r#"["{KEEP}","",{n}]"#)
}

/// A line of a log, read from its head alone, so no fact is made.
pub(super) enum Line<'a> {
  /// The map of the first line.
  Head,
  /// The line that says the record kept its entry `n`, with `n` when the line reads one.
  Keep(Option<usize>),
  /// A question, with the name of the act that it makes.
  Question(Cow<'a, str>),
  /// Any other fact.
  Other,
}

impl<'a> Line<'a> {
  /// The line from its first two words, as `["bash","bash3",`. A line whose head holds an escape
  /// is parsed whole.
  pub(super) fn of(text: &'a str) -> Self {
    let Some(rest) = text.strip_prefix("[\"") else {
      return if text.starts_with('{') { Line::Head } else { Line::Other };
    };
    let Some((kind, rest)) = rest.split_once('"') else { return Line::Other };
    let about = rest.strip_prefix(",\"").and_then(|one| one.split_once('"'));
    if kind == KEEP
      && let Some(("", number)) = about
    {
      let at = number.strip_prefix(',').and_then(|one| one.strip_suffix(']'));
      return Line::Keep(at.and_then(|one| one.parse().ok()));
    }
    let name = about.map(|one| one.0);
    if kind.contains('\\') || name.is_some_and(|one| one.contains('\\')) {
      let fact = parsed(text).ok();
      let fact = fact.as_ref().and_then(|one| Fact::of(one.as_ref())).filter(Fact::question);
      return fact.map_or(Line::Other, |one| Line::Question(Cow::Owned(one.about().to_owned())));
    }
    name
      .filter(|one| named(one, kind))
      .map_or(Line::Other, |one| Line::Question(Cow::Borrowed(one)))
  }
}

/// The kind, the name and the speaker of a line that holds a fact, as the line writes them, read
/// from its head alone: nothing for a line of another form.
fn headed(line: &str) -> Option<[&str; 3]> {
  let parts: Vec<&str> = line.splitn(7, '"').collect();
  let ["[", kind, ",", about, ",", by, _] = *parts.as_slice() else { return None };
  Some([kind, about, by])
}

/// A line of an older log as this build writes it: a fact carried as its head alone, and the
/// prefix of a birth on a carry with the head of each of its facts. Each other line stays as it
/// is. The prefix of a fork or of a jump stays whole too: a host told that fact to its readers,
/// and its image finds the line of it again by the digest of the whole line.
fn short(line: &str) -> Cow<'_, str> {
  type Prefix<'a> = (de::IgnoredAny, de::IgnoredAny, de::IgnoredAny, Vec<Vec<&'a RawValue>>);
  let cut = || match headed(line)? {
    ["carried", about, "journal"] => Some(format!(r#"["carried","{about}","journal"]"#)),
    ["prefix", about, "journal"] => {
      let (_, _, _, facts) = serde_json::from_str::<Prefix<'_>>(line).ok()?;
      let heads: Vec<Vec<_>> = facts.iter().map(|one| one.iter().take(3).collect()).collect();
      let heads = serde_json::to_string(&heads).ok()?;
      Some(format!(r#"["prefix","{about}","journal",{heads}]"#))
    }
    _ => None,
  };
  cut().map_or(Cow::Borrowed(line), Cow::Owned)
}

/// What the lines of a log show of the births of its lives: each act that they end, and whether
/// the last of them stands in the opening of a birth on a carry, from its first fact carried to
/// the stand of the operator that ends it. The opening says again the start and the end of each
/// act that a value names, which the carry holds.
#[derive(Default)]
struct Births {
  ended: HashSet<String>,
  opening: bool,
}

impl Births {
  /// Whether the next fact, of this kind, name and speaker, says again what a line above it holds.
  fn again(&mut self, [kind, about, by]: [&str; 3]) -> bool {
    let stands = kind == "stand" && by == OPERATOR;
    self.opening = kind == "carried" || (self.opening && !stands);
    match kind {
      "done" => !self.ended.insert(about.to_owned()) && self.opening,
      "started" => self.opening && self.ended.contains(about),
      _ => false,
    }
  }
}

/// The ear of the log of the record at a path, which held a number of entries when the life opened: it hears every
/// fact, and writes the log again from its first line.
pub fn log(record: impl AsRef<Path>, held: &[Object]) -> Box<dyn Ear> {
  heard(Log::open(record.as_ref(), held, None), 0)
}

/// The ear of [`log`] for the entries of a record that a read for a life gave, whose last segment
/// starts at its last crossing when it crossed: the life says again only the carry and that
/// segment. It takes the names of the questions before that segment from the read.
pub(crate) fn logging(record: impl AsRef<Path>, last: &mut Last) -> Box<dyn Ear> {
  let before = last.crossings.last().map(|one| (one.0, mem::take(&mut last.asked)));
  heard(Log::open(record.as_ref(), &last.entries, before), 0)
}

/// The ear of [`log`] for a life that opens from its image, which reads no entry before it: the
/// log goes on after the last line that the ear of the life of the image wrote, with what that
/// ear knew of it. The record holds `tail` entries after the image, which the life says again.
/// A writer cannot go on from a log of an earlier version, even one with no prefix:
/// a reader would refuse the first prefix that this life adds to it.
pub(crate) fn logging_on(record: &Path, tail: usize) -> Option<Box<dyn Ear>> {
  let path = beside(record, ".log");
  if let Ok(file) = File::open(&path)
    && head(&mut BufReader::new(file))?.get("version")? != VERSION
  {
    return None;
  }
  Some(heard(Log::tipped(path), tail))
}

/// The ear that writes a log, on a record that holds `tail` entries after those that its lines
/// count.
fn heard(mut log: Log, tail: usize) -> Box<dyn Ear> {
  observing(None, move |mut co| async move {
    if let Some(tip) = co.given()? {
      log.tip = tip;
    }
    // A log that never took its place holds no line of the life before, so no line goes after.
    // A life that went on from the image and wrote no later one left lines after those that the
    // image counts, and this life says their facts again, so the log is cut back to those lines.
    if log.fresh.is_none() {
      let (placed, bytes) = (log.tip.placed, log.tip.bytes);
      let sink = &mut log.sink;
      let cut = sink.out.as_mut().is_some_and(|out| {
        let file = out.get_mut();
        let short = file.metadata().is_ok_and(|held| held.len() <= bytes);
        (short || file.set_len(bytes).is_ok()) && file.seek(SeekFrom::End(0)).is_ok()
      });
      if !(placed && cut) {
        sink.out = None;
      }
    }
    // The record keeps each entry that the life says again, so no fact of keep comes for it: the
    // log counts them before their facts, as a log that a life writes again from its record does.
    for _ in 0..tail {
      log.kept();
    }
    co.keep(log);
    loop {
      let a = hear(&mut co).await;
      match a.kind() {
        "keep" => co.kept::<Log>()?.kept(),
        _ => Log::heard(&mut co, &a).await?,
      }
    }
  })
}

/// The ear keeps its log, whose image is what it knows of the lines, and which hands the lines to
/// the file at the end of each run.
impl Kept for Log {
  fn image(&self) -> Option<Box<RawValue>> {
    to_raw_value(&self.tip).ok()
  }

  /// A fault of the file ends no run: the lines wait and the ear writes them again.
  fn ran(&mut self) -> Result<(), Fault> {
    self.sink.flush();
    Ok(())
  }
}

/// The file of the log, and the lines that wait for it.
struct Sink {
  /// The file, in a buffer that fills to [`BUFFER`] bytes, or nothing when the log cannot be
  /// written.
  out: Option<BufWriter<File>>,
  /// The lines that the buffer did not take, as on a full disk, with each line after them, in
  /// order.
  waiting: String,
}

impl Sink {
  /// Lines, each with its end, written after each line that waits.
  fn put(&mut self, lines: &str) {
    if self.out.is_some() {
      self.waiting.push_str(lines);
      self.drain();
    }
  }

  /// Each line that waits, handed to the buffer in order.
  fn drain(&mut self) {
    if let Some(out) = self.out.as_mut()
      && out.write_all(self.waiting.as_bytes()).is_ok()
    {
      self.waiting.clear();
    }
  }

  /// Each line, handed to the file.
  fn flush(&mut self) {
    self.drain();
    if let Some(out) = self.out.as_mut() {
      drop(out.flush());
    }
  }
}

/// The log file, and what the ear knows of it.
struct Log {
  path: PathBuf,
  sink: Sink,
  /// The file that a life writes the log again in, beside the log, until it keeps its first entry.
  fresh: Option<PathBuf>,
  /// What the ear knows of the lines of the log, which the image of the life holds.
  tip: Tip,
  /// The entries of the record about each act that an ear of the outside made, by the name of that act, in the order
  /// of the record, which the log writes when the life keeps its first entry and no line shows that act.
  owed: Vec<(String, Value)>,
  /// What the lines show of the births, which no image holds: a birth writes the log again.
  births: Births,
}

/// What the ear of a log knows of its lines: how many entries the record holds, each name that a
/// line of the log shows as an act, or that names no act, whether the log stands at its path,
/// which it does once the life kept an entry, and the bytes of the lines that the ear wrote.
#[derive(Default, Serialize, Deserialize)]
struct Tip {
  entries: usize,
  seen: HashSet<String>,
  placed: bool,
  bytes: u64,
}

/// The first logs had no version and kept the module globals in a prefix. A global can
/// hold the transcript itself, so a line of such a log can be larger than memory.
const VERSION: u32 = 2;

/// The first line of a log that opens on this many entries.
fn header(entries: usize) -> Value {
  serde_json::json!({ "entries": entries, "version": VERSION })
}

/// The head of a log. A file with no head can start with a whole prefix.
fn head(file: &mut BufReader<File>) -> Option<Value> {
  let mut first = String::new();
  file.take(BUFFER as u64).read_line(&mut first).ok()?;
  serde_json::from_str(first.strip_suffix('\n')?).ok()
}

/// The count of the head and the lines after it. An old log without a prefix still agrees.
/// Check each line by its first bytes alone before a reader can take a whole prefix.
fn lines(path: &Path) -> Option<(usize, BufReader<File>)> {
  let mut file = BufReader::with_capacity(BUFFER, File::open(path).ok()?);
  let head = head(&mut file)?;
  let entries = usize::try_from(head.get("entries")?.as_u64()?).ok()?;
  if let Some(version) = head.get("version") {
    return (version == VERSION).then_some((entries, file));
  }
  let start = file.stream_position().ok()?;
  let prefix = br#"["prefix","#;
  let mut kind = Vec::with_capacity(prefix.len());
  loop {
    kind.clear();
    let mut beginning = file.by_ref().take(prefix.len() as u64);
    if beginning.read_until(b'\n', &mut kind).ok()? == 0 {
      break;
    }
    if kind.as_slice() == prefix {
      return None;
    }
    if !kind.ends_with(b"\n") {
      file.skip_until(b'\n').ok()?;
    }
  }
  file.seek(SeekFrom::Start(start)).ok()?;
  Some((entries, file))
}

/// The name that a line is about, read from its head alone, unless the head holds an escape.
fn about(text: &str) -> Option<Cow<'_, str>> {
  let (kind, rest) = text.strip_prefix("[\"")?.split_once('"')?;
  let name = rest.strip_prefix(",\"").and_then(|one| one.split_once('"')).map(|one| one.0);
  if kind.contains('\\') || name.is_some_and(|one| one.contains('\\')) {
    let value = serde_json::from_str::<Value>(text).ok()?;
    return value.get(1)?.as_str().map(|one| Cow::Owned(one.to_owned()));
  }
  name.map(Cow::Borrowed)
}

/// What a log goes on from: how many bytes the lines of the log before it take, each name that they
/// show, and what they show of the births.
struct Earlier {
  bytes: u64,
  seen: HashSet<String>,
  births: Births,
}

/// Copies the lines of the log at a path that come before a place of the record, with its head, to
/// a file, each as [`short`] gives it, less those that say a line above again: nothing when the log
/// does not agree with the entries that the record holds before that place, of which it is given
/// the count and the questions, as [`agreed`] reads it, and the file then holds lines that do not
/// count. A log of a life that went on after that place holds a line of keep for the entry there,
/// where they end. A log can be larger than memory, so no more than one line stands in memory.
fn earlier(log: &Path, before: usize, mut asked: HashSet<String>, to: &File) -> Option<Earlier> {
  let (mut entries, mut lines) = lines(log)?;
  let mut births = Births::default();
  let mut out = BufWriter::with_capacity(BUFFER, to);
  let first = format!("{}\n", header(entries));
  out.write_all(first.as_bytes()).ok()?;
  let (mut bytes, mut seen) = (first.len() as u64, HashSet::new());
  let mut line = String::new();
  loop {
    line.clear();
    if lines.read_line(&mut line).ok()? == 0 {
      break;
    }
    let whole = line.strip_suffix('\n')?;
    serde_json::from_str::<de::IgnoredAny>(whole).ok()?;
    match Line::of(whole) {
      Line::Keep(at) => {
        let at = at?;
        if at != entries + 1 {
          return None;
        }
        if at > before {
          break;
        }
        entries = at;
      }
      Line::Question(name) => {
        asked.remove(name.as_ref());
      }
      Line::Head | Line::Other => {}
    }
    if let Some(name) = about(whole).filter(|one| !one.is_empty() && !seen.contains(one.as_ref())) {
      seen.insert(name.into_owned());
    }
    if headed(whole).is_some_and(|fact| births.again(fact)) {
      continue;
    }
    let text = short(whole);
    out.write_all(text.as_bytes()).ok()?;
    out.write_all(b"\n").ok()?;
    bytes += text.len() as u64 + 1;
  }
  out.flush().ok()?;
  (entries == before && asked.is_empty()).then_some(Earlier { bytes, seen, births })
}

/// Whether the speaker of a question is an ear of the outside, and not an act, the operator or the
/// journal.
fn outside(by: &str) -> bool {
  !named_act(by) && !matches!(by, "" | "operator" | "journal")
}

/// Whether a name is the name of an act, as `bash3`, and not the name of an ear.
fn named_act(name: &str) -> bool {
  let kind = name.trim_end_matches(|one: char| one.is_ascii_digit());
  !kind.is_empty() && kind.len() < name.len()
}

/// The entries of a record about each act that an ear of the outside made, which a later life does not say again
/// unless that ear makes the act again.
#[derive(Default)]
struct Owed {
  /// The name of each act that an ear of the outside made.
  theirs: HashSet<String>,
  owed: Vec<(String, Value)>,
}

impl Owed {
  fn take(&mut self, entry: &Object) {
    let Some(fact) = Fact::of_entry(entry) else { return };
    if fact.question() && outside(fact.by()) {
      self.theirs.insert(fact.about().to_owned());
    }
    if self.theirs.contains(fact.about()) {
      self.owed.push((fact.about().to_owned(), outward(fact.object().as_ref())));
    }
  }
}

impl Log {
  /// The log of the record at a path, which holds these entries, written again from its first
  /// line, or, when the entries are the last segment, which starts at a place after the names of
  /// the questions before it, from the lines of the log before it that come before that place,
  /// while they agree with the record.
  fn open(record: &Path, held: &[Object], before: Option<(usize, HashSet<String>)>) -> Self {
    let path = beside(record, ".log");
    let fresh = beside(record, ".log.new");
    let tip = before.as_ref().map_or(0, |one| one.0);
    // A log that cannot be opened is not written: the record holds each fact, and a later life
    // writes the log again from it, so the life goes on with no log and loses nothing.
    let mut file = OpenOptions::new().create(true).write(true).truncate(true).open(&fresh).ok();
    let earlier =
      before.and_then(|(at, asked)| Some((at, earlier(&path, at, asked, file.as_ref()?)?)));
    if earlier.is_none() {
      file = file.filter(|mut one| one.set_len(0).is_ok() && one.rewind().is_ok());
    }
    // A log that goes on from an earlier one shows each act of the entries before the last
    // segment, and a new log each act of the record, which is read again before that segment.
    let mut owed = Owed::default();
    // A read that fails leaves a log that lacks those acts, which the record holds.
    if earlier.is_none() && tip > 0 {
      each_before(record, tip, &mut |_, one| owed.take(&one)).ok();
    }
    for one in held {
      owed.take(one);
    }
    let entries = tip + held.len();
    let mut log = Self {
      path,
      sink: Self::sink(file),
      fresh: Some(fresh),
      tip: Tip { entries, ..Tip::default() },
      owed: owed.owed,
      births: Births::default(),
    };
    match earlier {
      Some((at, Earlier { bytes, seen, births })) => {
        (log.tip.seen, log.tip.bytes, log.births) = (seen, bytes, births);
        for n in at + 1..=entries {
          log.line(&keep(n));
        }
        log.sink.flush();
      }
      None => log.line(&header(entries)),
    }
    log
  }

  /// The log of a record that goes on after its last line, for a life that opens from its image,
  /// which gives the ear what it knows of the lines.
  fn tipped(path: PathBuf) -> Self {
    // Not an append handle, which cannot cut the file on Windows: the ear cuts the log back to the
    // lines of the image, then writes after them.
    let file = OpenOptions::new().write(true).open(&path).ok();
    let (tip, births) = (Tip::default(), Births::default());
    Self { path, sink: Self::sink(file), fresh: None, tip, owed: Vec::new(), births }
  }

  /// The sink of a log file, when it opened.
  fn sink(file: Option<File>) -> Sink {
    let out = file.map(|file| BufWriter::with_capacity(BUFFER, file));
    Sink { out, waiting: String::new() }
  }

  /// Whether the log can be written.
  fn live(&self) -> bool {
    self.sink.out.is_some()
  }

  /// A fact that the ear heard, after the act it is about when no line shows that act yet, and no
  /// line for one that a line above holds.
  async fn heard(co: &mut Co, a: &Fact) -> Result<(), Fault> {
    let log = co.kept::<Self>()?;
    if !log.live() {
      return Ok(());
    }
    let about = a.about();
    if log.births.again([a.kind(), about, a.by()]) {
      return Ok(());
    }
    if a.question() {
      if log.tip.seen.insert(about.to_owned()) {
        log.line(&outward(a.object().as_ref()));
      }
      return Ok(());
    }
    if !about.is_empty() && log.tip.seen.insert(about.to_owned()) {
      let made = co.call("get", vec![Object::string(about)], vec![]).await;
      if let Ok(made) = made.as_ref().map(Object::as_ref)
        && made.type_name() != "NoneType"
      {
        co.kept::<Self>()?.line(&outward(made));
      }
    }
    let log = co.kept::<Self>()?;
    match a.kind() {
      "module" => log.line(&serde_json::json!(["module", about, a.by()])),
      _ => log.line(&outward(a.object().as_ref())),
    }
    Ok(())
  }

  /// The line that says the record kept its next entry.
  fn kept(&mut self) {
    let missed: HashSet<String> = self
      .owed
      .iter()
      .map(|(about, _)| about.clone())
      .filter(|one| !self.tip.seen.contains(one))
      .collect();
    for (about, line) in mem::take(&mut self.owed) {
      if missed.contains(&about) {
        self.tip.seen.insert(about);
        self.line(&line);
      }
    }
    if let Some(fresh) = self.fresh.take()
      && self.live()
      && fs::rename(&fresh, &self.path).is_err()
    {
      self.sink.out = None;
      // The next life truncates the file, so one that stays does no harm.
      fs::remove_file(&fresh).unwrap_or_default();
    }
    let entries = {
      let live = self.live();
      let tip = &mut self.tip;
      (tip.entries, tip.placed) = (tip.entries + 1, live);
      tip.entries
    };
    self.line(&keep(entries));
  }

  /// One line, written after each line that waits, or waiting with them when the file cannot take
  /// it.
  fn line(&mut self, value: &impl Display) {
    self.put(&format!("{value}\n"));
  }

  /// Lines, each with its end, written after each line that waits, and counted.
  fn put(&mut self, lines: &str) {
    if self.live() {
      self.tip.bytes += lines.len() as u64;
      self.sink.put(lines);
    }
  }
}

impl Drop for Log {
  /// The file that the life wrote the log again in goes when it never took the place of the log.
  fn drop(&mut self) {
    if let Some(fresh) = self.fresh.take() {
      self.sink.out = None;
      // The next life truncates the file, so one that stays does no harm.
      fs::remove_file(fresh).unwrap_or_default();
    }
  }
}

/// The facts of the log of the record at a path, read with no lease, when the log agrees with the record: each entry
/// that the record holds is one that the log counts. Nothing when the record has no log, or a log that does not agree,
/// as one that an older life left, one that a life that wrote no log made old, or one that a life whose replay drifted
/// left short of an act that the record holds. A last line that a crash tore is left out.
pub fn logged(path: impl AsRef<Path>) -> Result<Option<Vec<Object>>, Fault> {
  let path = path.as_ref();
  let record = kept(path)?;
  let facts = record.iter().map(Fact::of_entry);
  let last = facts.clone().fold(0, |before, fact| sealed(before, fact.as_ref()));
  let asked: HashSet<String> =
    facts.flatten().filter(Fact::question).map(|one| one.about().to_owned()).collect();
  if !agrees(path, record.len(), &asked, last) {
    return Ok(None);
  }
  let Ok(text) = fs::read_to_string(beside(path, ".log")) else {
    return Ok(None);
  };
  let facts = text
    .lines()
    .skip(1)
    .filter(|line| !matches!(Line::of(line), Line::Keep(_)))
    .map_while(|line| parsed(line).ok())
    .collect();
  Ok(Some(facts))
}

/// Whether the log of the record at a path agrees with a record of that many entries and of those
/// questions, as [`logged`] reads it, which the caller read once. The record ends with `sealed`
/// entries that are no facts of a life: the facts made that a crossing wrote, which no life wrote,
/// so they have no line of keep, and a log that lacks the lines of keep of those entries alone
/// still holds each fact of the record.
pub(crate) fn agrees(path: &Path, entries: usize, asked: &HashSet<String>, sealed: usize) -> bool {
  agreed(path, entries.saturating_sub(sealed)..=entries, asked, false)
}

/// How many entries that are no facts of a life end a record, given each kept fact of it in order:
/// the count before a fact, and after it. Such an entry is a fact made, which a crossing writes.
pub(crate) fn sealed(before: usize, fact: Option<&Fact>) -> usize {
  match fact.map(Fact::kind) {
    Some(MADE) => before + 1,
    _ => 0,
  }
}

/// Whether the lines of the log of the record at a path, as far as the line that counts an entry
/// past `entries`, agree with the first `entries` entries of the record and their questions. A
/// record takes an entry before its log takes the line of it, so the log of a life that runs stands
/// behind its record, and agrees with it only so far.
pub(crate) fn agrees_so_far(path: &Path, entries: usize, asked: &HashSet<String>) -> bool {
  agreed(path, entries..=entries, asked, true)
}

/// How many entries of a record the lines of the log at a path count: those of its head and one
/// for each line of keep, and none for a log that does not read.
pub(crate) fn counted(log: &Path) -> usize {
  let Some((held, file)) = lines(log) else { return 0 };
  let lines = file.lines().map_while(Result::ok);
  held + lines.filter(|line| matches!(Line::of(line), Line::Keep(_))).count()
}

/// Whether a log agrees with a record of that many entries and of those questions: its head counts the entries that
/// the record held, its lines of keep count the others in order, each line is JSON but a last one that a crash tore,
/// and it shows each question of the record. Each line is read from its head alone, one at a time, and no fact is
/// made. When `past` says so, the log may count entries past those of the record, and its lines
/// before the first of them are the ones read. The record holds the last of `counts` entries, and
/// the log may count as few as the first of them, when the entries that it lacks are no facts.
fn agreed(path: &Path, counts: RangeInclusive<usize>, asked: &HashSet<String>, past: bool) -> bool {
  let record = *counts.end();
  let Some((mut entries, mut lines)) = lines(&beside(path, ".log")) else { return false };
  let mut asked = asked.clone();
  let mut line = String::new();
  loop {
    line.clear();
    match lines.read_line(&mut line) {
      Ok(0) => break,
      Ok(_) => {}
      Err(_) => return false,
    }
    let ended = line.ends_with('\n');
    let text =
      line.strip_suffix('\n').map_or(line.as_str(), |one| one.strip_suffix('\r').unwrap_or(one));
    if serde_json::from_str::<de::IgnoredAny>(text).is_err() {
      if !ended {
        break;
      }
      return false;
    }
    match Line::of(text) {
      Line::Keep(at) => {
        if at != entries.checked_add(1) {
          return false;
        }
        if entries == record {
          return past && asked.is_empty();
        }
        entries += 1;
      }
      Line::Question(name) => {
        asked.remove(name.as_ref());
      }
      Line::Head | Line::Other => {}
    }
  }
  asked.is_empty() && counts.contains(&entries)
}

#[cfg(test)]
#[path = "log.test.rs"]
mod tests;
