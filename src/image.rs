//! The image of a life beside its record, `<record>.image`: the state that the replay of the record
//! gives at its tip, kept so that a later life opens with no replay. It is a cache: it is derived
//! from the record and checked against it, and a reader takes no image that does not agree, so the
//! open then goes by the record, and a life that keeps the record drops the image once it stands
//! so. The record holds no fact of it.
//!
//! An image holds what a build reads by the names of its fields: the session, which monty dumps
//! under its dump version, and the half of the host, the part of each ear and the part of the
//! host of the life, as JSON. So a build reads the image of another build as the rule of monty
//! for its dumps says: a new field with a default, a field that goes and a new variant read an
//! image of before, a parse that fails is no image, and [`VERSION`] says the rest of the meaning.
//! A host gives its part a version of its own in that part. The key names the texts that the
//! session runs: those of the engine, of the Kernel and of the checkpointer, as
//! [`world::engine`] names them, and the python of the record, [`crate::RECORD`]. A build of
//! other texts of the engine or of another python of the record opens the image, as it replays a
//! record of them, and the life then moves to the texts of the build as a step of its own, which
//! [`Engine::cross`] writes. Only a
//! life that keeps its record writes an image, since only that record holds each fact that the
//! life said.
//!
//! The file holds its key, one line of JSON that spaces may end, then its body. The key names the
//! tip of the record that the life stood at, those texts and that version, the dump version of
//! monty, which stands while monty reads it, whether the scratch directory of the record holds a
//! file, since a life that opens from its image makes no file of it again, and the digest of the
//! body as the file holds it, since monty checks no byte of a dump. A body is the session that
//! monty dumps, then the half of the host, as JSON, then the part of the host of the life: what
//! that host keeps of the life beside its engine, as the log of its events, which the crate carries
//! and does not read. The key names where each part ends. The file lands whole, as each write of
//! the World, so no reader meets a part of an image.
//!
//! A record only grows, so an image agrees with a record that holds entries after the tip that it
//! names: a life that went on from the image and wrote no later one, as a life that crashed, kept
//! them. The life that opens from the image says them again, as a boot says a record again, so a
//! crash costs its tail alone. A fact that names an engine after the image is a birth of its own,
//! which no life of the image went on to: the image agrees no more.

use base16ct::lower;
use std::{
  fmt::Display,
  fs::{self, File},
  io::{self, BufRead, BufReader, BufWriter, IntoInnerError, Read, Seek, SeekFrom, Write},
  ops::{Range, RangeInclusive},
  path::{Path, PathBuf},
};

use memmap2::{Mmap, MmapOptions};
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

use crate::{
  Engine,
  engine::Half,
  value::Fault,
  world::{self, Format, Scratch, Tip, beside, disk},
};

/// The meaning of what an image holds beside its session and the texts that it runs. A change of
/// the build that reads an image of before to another meaning with no fault of the parse, as a
/// field that keeps its name and its type and holds another thing, raises it, and the test of the
/// image of the corpus then asks for its image again.
///
/// Version 3 holds each long text of the fold of the acts once. Version 2 holds each in full, which
/// the fold reads as well, so a life opens from an image of either.
const VERSION: u32 = 3;
const READS: RangeInclusive<u32> = 2..=VERSION;

/// What an image names, by which a reader checks it before it trusts a byte of its body.
#[derive(Serialize, Deserialize, PartialEq, Eq)]
struct Key {
  version: u32,
  /// The digest of the python of the record, which the session holds.
  record: String,
  /// The texts of the engine, of the Kernel and of the checkpointer of the build.
  engine: String,
  dump: u16,
  /// The tip of the record that the life stood at.
  #[serde(flatten)]
  tip: Tip,
  /// Whether the scratch directory of the record holds a file. A life that opens from its image
  /// makes no file of it again, so an image agrees only while the directory holds its files.
  scratch: bool,
  #[serde(flatten)]
  parts: Parts,
}

/// What a key names of its body: its digest, the bytes of the session in it, then those of the
/// half of the host after it. The part of the host of the life is the rest.
#[derive(Clone, Serialize, Deserialize, PartialEq, Eq)]
struct Parts {
  body: String,
  session: usize,
  half: usize,
}

impl Key {
  /// The key that this build writes for a body of these parts, at the first `bytes` bytes of a
  /// record, or at its tip now.
  fn of(record: &Path, bytes: Option<u64>, parts: Parts) -> io::Result<Self> {
    Ok(Self {
      version: VERSION,
      record: lower::encode_string(&Sha256::digest(crate::RECORD)),
      engine: world::engine(),
      dump: monty::DUMP_VERSION,
      tip: Tip::of(record, bytes)?,
      scratch: Scratch::of(record).ok().flatten().is_some_and(|one| one.holds()),
      parts,
    })
  }

  /// Whether this key is the one that this build writes for the body that it names, at the bytes
  /// of the record that it names, but for an earlier version of [`READS`], for a dump of an earlier
  /// version that monty still reads and for the texts of the engine, of the Kernel and of the checkpointer and the python of the
  /// record, which the session holds and this build runs as it replays a record of them, and which
  /// a crossing then moves to those of this build: the record holds those bytes as the life
  /// of the image left them. A record only grows, so the bytes after them are entries that a later
  /// life kept, and a life of the image goes on from it only while none of them is a birth of its
  /// own.
  fn stands(&self, record: &Path) -> bool {
    let read = READS.contains(&self.version) && monty::dump_version_loads(self.dump);
    let ours = Self::of(record, Some(self.tip.bytes), self.parts.clone());
    let held = |now: Self| Self {
      version: self.version,
      dump: self.dump,
      engine: self.engine.clone(),
      record: self.record.clone(),
      ..now
    };
    read && ours.is_ok_and(|now| held(now) == *self) && world::goes_after(record, self.tip.bytes)
  }
}

/// An image that agrees with its record: its half of the host, the file that holds its session and
/// the part of the host of the life, with where each stands in it, and the bytes of the record at
/// the tip that it names, which each entry that a later life kept stands after. The image holds no
/// byte of its file: a session and a part of the host are each as large as the life, so each is
/// read from the file when it is asked for, and the part of the host as it is parsed.
pub(crate) struct Image {
  pub(crate) half: Half,
  pub(crate) bytes: u64,
  file: File,
  session: Range<u64>,
  host: Range<u64>,
}

impl Image {
  /// The session of the image, as monty loads it, mapped from its file, so the process holds no
  /// copy of it: a session is as large as the life, and its load holds the life beside it.
  pub(crate) fn session(&self) -> io::Result<Mmap> {
    mapped(&self.file, &self.session)
  }

  /// The part of the host, mapped as the session is, so a host that reads its version and
  /// refuses it holds no copy of the events of an old build.
  pub(crate) fn host(&self) -> io::Result<Mmap> {
    mapped(&self.file, &self.host)
  }
}

/// The bytes of a part of a file, mapped into memory, which the system reads as they are read.
#[expect(
  unsafe_code,
  reason = "the standard library maps no file, and memmap2 maps one only unsafely"
)]
fn mapped(file: &File, part: &Range<u64>) -> io::Result<Mmap> {
  let len = usize::try_from(part.end.saturating_sub(part.start)).map_err(io::Error::other)?;
  // SAFETY: the map reads the file as long as the map lives, so a write of the file in that time
  // would change the bytes under it. No build writes an image in place: each write lands in a part
  // file of its own, which takes the place of the image by a rename, and a removal or a rename
  // leaves the file that a map reads as it was, until the map goes.
  unsafe { MmapOptions::new().offset(part.start).len(len).map(file) }
}

/// Where the image of a record stands.
fn path(record: &Path) -> PathBuf {
  beside(record, ".image")
}

/// The image of a record, when one stands beside it that this build reads and that names the
/// record as it stands now, as far as the tip of the life that wrote it. A record that is no file
/// of lines has none. The read changes no file: an image that does not agree stays until a life
/// that keeps the record stands on it by the record, as [`drop_of`] says.
pub(crate) fn read(record: &Path) -> Option<Image> {
  if !matches!(Format::of(record), Format::Lines) {
    return None;
  }
  agreed(record, File::open(path(record)).ok()?).ok().flatten()
}

/// The image of a record, dropped, once a life that keeps the record stands on it by the record:
/// that life goes on from no image, so none is the image of what it keeps. A life that only reads
/// the record, and one whose open fails, as on a record that drifts, leaves each file beside the
/// record as it was. One that cannot go is refused again at the next open, until a later one takes
/// its place.
pub(crate) fn drop_of(record: &Path) {
  fs::remove_file(path(record)).ok();
}

/// Whether the image of a record names the record as it stands now, as far as the tip of the life
/// that wrote it, in a shape that this build reads, by its key alone: no byte of its body is read.
/// A host asks it before an open, to know whether the life reads its record. An image that agrees
/// here and does not load, as one whose body is torn, or one that a crossing of the record passed,
/// makes the life open by its record.
pub fn agrees(record: &Path) -> bool {
  key(record).is_some_and(|key| key.stands(record))
}

/// Whether the image beside a record is the one that this build writes at its tip now, by its key
/// alone: an image lands whole, so a file whose key names its parts holds their body.
fn at_tip(record: &Path) -> bool {
  key(record)
    .is_some_and(|key| Key::of(record, None, key.parts.clone()).is_ok_and(|now| now == key))
}

/// Whether the image beside a record holds the session of another Monty, whose dump this build does
/// not read. The life of that image opens here by its record alone, on a Monty that can end a word
/// otherwise than the record says, and it then drifts. A host asks it before it takes the life from
/// the build that runs it.
pub fn foreign(record: &Path) -> bool {
  key(record).is_some_and(|key| !monty::dump_version_loads(key.dump))
}

/// The key of the image beside a record, when a file holds one.
fn key(record: &Path) -> Option<Key> {
  let mut key = Vec::new();
  let file = File::open(path(record)).ok()?;
  BufReader::new(file).read_until(b'\n', &mut key).ok()?;
  serde_json::from_slice(&key).ok()
}

/// The image that a file holds, when its key is the key of its body at the bytes of the record that
/// it names. The digest of the body is read in one pass that keeps no byte of it.
fn agreed(record: &Path, file: File) -> io::Result<Option<Image>> {
  let mut read = BufReader::with_capacity(BUFFER, file);
  let mut key = Vec::new();
  let start = read.read_until(b'\n', &mut key)? as u64;
  let Ok(key) = serde_json::from_slice::<Key>(&key) else { return Ok(None) };
  // The key is checked first: the digest reads each byte of a body as large as the life.
  if !key.stands(record) {
    return Ok(None);
  }
  let mut summed = Summed::new(io::sink());
  let end = start + io::copy(&mut read, &mut summed)?;
  if key.parts.body != lower::encode_string(&summed.digest.finalize()) {
    return Ok(None);
  }
  let size = |bytes: usize| u64::try_from(bytes).unwrap_or(u64::MAX);
  let session = start..start.saturating_add(size(key.parts.session));
  let host = session.end.saturating_add(size(key.parts.half))..end;
  if host.start > end {
    return Ok(None);
  }
  let mut file = read.into_inner();
  file.seek(SeekFrom::Start(session.end))?;
  let half = BufReader::new((&file).take(host.start - session.end));
  let Ok(half) = serde_json::from_reader(half) else { return Ok(None) };
  Ok(Some(Image { half, bytes: key.tip.bytes, file, session, host }))
}

/// The image of the life of an engine, written beside its record, which stands at its tip: each
/// entry that the life said is in the record. `host` is what the host of the life keeps of it
/// beside its engine, which the open of a later life gives back to that host. It says whether the
/// record has an image at its tip, as [`take`] says: an image that this build wrote at that tip
/// stands, and is not written again.
pub fn keep(engine: &mut Engine, record: &Path, host: &impl Serialize) -> Result<bool, Fault> {
  if engine.unkept() == 0 && at_tip(record) {
    return Ok(true);
  }
  let Some(taken) = take(engine, record)? else { return Ok(false) };
  taken.write(host)?;
  Ok(true)
}

/// The image of the life of an engine as it stands now, at the tip of its record, which a host
/// writes later, from any thread, while the life goes on: the life is needed only to take it. A
/// life that cannot stand again from an image gives none, as [`Engine::image`] says, and neither
/// does a life whose record lacks an entry that it said, as on a full disk.
pub fn take(engine: &mut Engine, record: &Path) -> Result<Option<Taken>, Fault> {
  if engine.unkept() > 0 || !matches!(Format::of(record), Format::Lines) {
    return Ok(None);
  }
  let Some((half, session)) = engine.image()? else { return Ok(None) };
  let widest = Parts {
    body: lower::encode_string(&Sha256::digest([])),
    session: usize::MAX,
    half: usize::MAX,
  };
  let key = Key::of(record, None, widest).map_err(|no| unkept(&no))?;
  Ok(Some(Taken { key, half, session, path: path(record) }))
}

/// The image of a life that [`take`] took and no file holds yet: its key names the tip of the
/// record when the life stood there.
pub struct Taken {
  key: Key,
  half: Half,
  session: Vec<u8>,
  path: PathBuf,
}

impl Taken {
  /// The image written beside its record, with `host`, what the host of the life kept of it when
  /// the image was taken.
  pub fn write(self, host: &impl Serialize) -> Result<(), Fault> {
    let Self { mut key, half, session, path } = self;
    // The key stands before the body and names its digest and its parts, which only the write of
    // the body gives. So the file takes a line as wide as the widest key first, then each part of
    // the body in turn, which no second buffer holds, then the key over that line: the spaces that
    // stay after it are a part of no value.
    let filled = disk::filled(&path, disk::Access::Owner, |file| {
      let mut line = vec![b' '; serde_json::to_vec(&key)?.len()];
      line.push(b'\n');
      file.write_all(&line)?;
      let mut body = BufWriter::with_capacity(BUFFER, Summed::new(&mut *file));
      body.write_all(&session)?;
      serde_json::to_writer(&mut body, &half)?;
      body.flush()?;
      let half = body.get_ref().bytes - session.len();
      serde_json::to_writer(&mut body, host)?;
      let summed = body.into_inner().map_err(IntoInnerError::into_error)?;
      let body = lower::encode_string(&summed.digest.finalize());
      key.parts = Parts { body, session: session.len(), half };
      file.seek(SeekFrom::Start(0))?;
      file.write_all(&serde_json::to_vec(&key)?)
    });
    filled.map_err(|no| unkept(&no))
  }
}

/// Why a life keeps no image.
fn unkept(no: &dyn Display) -> Fault {
  Fault::refused(format!("the life keeps no image: {no}"))
}

/// How many bytes of a body wait for the file and for the digest at a time.
const BUFFER: usize = 1 << 20;

/// A writer that passes each byte on, with the count and the digest of the bytes that passed.
struct Summed<W> {
  to: W,
  digest: Sha256,
  bytes: usize,
}

impl<W> Summed<W> {
  fn new(to: W) -> Self {
    Self { to, digest: Sha256::new(), bytes: 0 }
  }
}

impl<W: Write> Write for Summed<W> {
  fn write(&mut self, part: &[u8]) -> io::Result<usize> {
    let passed = self.to.write(part)?;
    self.digest.update(part.get(..passed).unwrap_or(part));
    self.bytes += passed;
    Ok(passed)
  }

  fn flush(&mut self) -> io::Result<()> {
    self.to.flush()
  }
}

#[cfg(test)]
#[path = "image.test.rs"]
mod test;
