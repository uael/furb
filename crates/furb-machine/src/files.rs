//! The files that an agent reads and writes, and how a kill leaves each of them whole.
//!
//! An *agent* is one model with its living Python. It names files by paths of its own, such as `~/notes.md` or `furb://kits/look.py`, and
//! [`Places`] says where they are on the disk.
//!
//! # How an agent changes a file
//!
//! 1. [`read`] gives the agent a text.
//! 2. [`write`] puts another one in its place. What somebody else changed there meanwhile at other lines stays beside it. At the same lines the write is
//!    refused, so an agent never writes over what it does not know.
//! 3. When furb was killed meanwhile, the same call finds whether the change was made, and clears what the kill left.
//!
//! While a change of `name` is made, `.name.<mark>.part` or `.name.<mark>.new` stands beside it. A file that has such a name already is left alone,
//! and the change is refused. No text of someone else is ever removed: one that finds no way back to its place gets the name
//! `<name>.aside<n>`, and the refusal says so.
//!
//! furb can be killed at any moment, also in the middle of a write. So a file is never changed in place: a new one takes its place whole,
//! by [`replace`] for the files of furb and by [`write`] for those that others write too.
//!
//! # The files of furb itself
//!
//! What furb keeps for itself alone goes through [`keep`] and [`kept`]. Its first line says that furb made it, its [`Kind`] and its length, and
//! its second one is a note of who keeps it.
//! Any other file in that place, and one that is torn, is set aside under another name. So nothing of another program is written over or
//! deleted, whatever stands where furb looks for its own.
//!
//! Each function here waits for the disk. A caller that must not wait runs it on another thread.

use std::{fs::{self, File}, io, path::{Path, PathBuf}};

mod kept;
mod place;
mod texts;
mod whole;
mod written;

/// What an agent gets, or why not, in words for the model that asked.
pub type Outcome<T> = Result<T, String>;

/// Where a path of an agent can begin.
#[derive(Clone, Debug, Default)]
pub struct Places {
  /// The folder of the session. A path with no other beginning is under it.
  pub folder: PathBuf,
  /// The home of the person, for a path that begins with `~`.
  pub home: PathBuf,
  /// The folder of the texts that furb is made of, for a path that begins with `furb://` or `$FURB_ROOT/`.
  pub furb: PathBuf,
  /// The folder that furb keeps for the person, with his kits, for a path that begins with `$FURB_HOME/`, whether that variable is set or not.
  pub kept: PathBuf,
  /// The scratch folder of the agent that asks, which its commands get as `$TMPDIR`, for a path that begins so. A person has none.
  pub own: Option<PathBuf>,
}

/// What a file of furb is for.
#[derive(Clone, Copy, Debug)]
pub struct Kind {
  /// One word, such as `snapshot`.
  pub name: &'static str,
  /// The version of its form. A furb that knows another one sets the file aside.
  pub version: u32,
}

/// How many bytes stand before the text of a file that furb keeps for itself. A file can be mapped only from a multiple of the page of the
/// machine, and this is one on each.
pub const FRONT: usize = 1 << 16;

/// A file that furb keeps for itself. No byte of it changes any more, since a new one takes its place whole. So it can be mapped.
///
/// Only [`kept`] makes one, so nobody maps another file for it.
#[derive(Debug)]
pub struct Kept {
  file: File,
  note: String,
  size: usize,
}

impl Kept {
  /// Open for reading, at the text. The text begins after [`FRONT`] bytes.
  pub fn file(&self) -> &File { &self.file }
  /// The line that was kept with the text.
  pub fn note(&self) -> &str { &self.note }
  /// How many bytes the text has.
  pub fn size(&self) -> usize { self.size }
}

/// Opens a file that furb keeps for itself, or gives nothing when none stands there. Something else, and a part of a text, gets another name.
pub fn kept(path: &Path, kind: Kind) -> io::Result<Option<Kept>> { kept::kept(path, kind) }

/// Whether this process wrote in each `part` bytes of a memory since a [`Kept`] was mapped to its begin.
///
/// Where it says no, the memory holds what the file gave, or zeros behind its end. It reads none of that memory, and says yes for all of it
/// where the system does not tell. It begins at a page of the machine, of which `part` is a whole one or a part.
pub fn written(memory: &[u8], part: usize) -> Vec<bool> { written::written(memory, part) }

/// Keeps `text` and one line about it at `path` for furb itself, as [`replace`] does. Something else that stands there is set aside first.
pub fn keep(path: &Path, kind: Kind, note: &str, text: &[u8]) -> io::Result<()> { kept::keep(path, kind, note, text) }

/// The [`FRONT`] bytes that [`keep`] puts before a text of this size. Who writes only what changed in a clone of the file needs them.
///
/// # Panics
///
/// When `note` is more than one line, or does not fit in these bytes. So does [`keep`].
pub fn front(kind: Kind, note: &str, size: usize) -> Vec<u8> { kept::front(kind, note, size) }

/// Copies an open file to a place where nothing stands. On a disk that can, both share their blocks, so it takes no time.
///
/// It closes no handle of the source, as [`std::fs::copy`] does: a process that closes a file loses each lock that it holds there.
pub fn copy(from: &File, to: &Path) -> io::Result<()> { whole::copy(from, to) }

/// Brings all that was written to these files onto the disk itself, with one wait for the disk however many they are. One that is gone is
/// passed over.
pub fn sync(paths: &[PathBuf]) -> io::Result<()> { whole::sync(paths) }

/// What came of a look at a path, or nothing where nothing stands. Each other fault stays one, so a disk that fails never looks like an empty place.
pub fn there<T>(got: io::Result<T>) -> io::Result<Option<T>> { whole::there(got) }

/// Gives a file the name `<name>.aside<n>` beside its place, one that nothing has, and says which. So nothing in it is lost.
pub fn aside(path: &Path) -> io::Result<PathBuf> { whole::aside(path, path) }

/// Gives the text of a file, or the names in a folder, one on a line.
///
/// It refuses a file over 4 MiB, a file that is not UTF-8, and what is no file, such as a pipe. Where each line ends as Windows writes it, the agent gets `\n`.
pub fn read(places: &Places, path: &str, cwd: &str) -> Outcome<String> { texts::read(places, path, cwd) }

/// Puts `new` in the place of the file at `real`, which `before` was made from. A file that is not there is made.
///
/// When another text stands there, at any moment up to the end of the write, both changes go in, and it gives the text that has them. Where both change
/// the same lines it refuses, names them, and the other text stays. It refuses a file that nobody may write, too. Where each line ends as Windows writes it, it does so after.
/// A disk that cannot exchange two files in one step leaves a gap of some microseconds.
///
/// `path` is the name that the agent gave, for the words of a refusal. `mark` names this one write among all that furb ever makes in that folder, and is the
/// same again after a kill, so the same call then ends what was begun. `note` is a file for this write alone in a folder that stands: it says how far the
/// write came, also when others wrote at the same place before that call. It can go once nobody will make the call again.
pub fn write(real: &Path, path: &str, before: &str, new: &str, mark: &str, note: &Path) -> Outcome<Option<String>> { texts::write(real, path, before, new, mark, note) }

/// Stops the write with this `note`, also one that waits for its turn or that a kill cut off: it ends with a fault and changes nothing. A text that came
/// to its place stands.
pub fn stop(note: &Path) -> io::Result<()> { fs::write(note.with_extension("stop"), "") }

/// Puts `text` in the place of the file at `path`. A kill or a loss of power leaves the old text or the new one, never a part of it.
///
/// Once this returns, the new text is on the disk. A link is followed to the file that it names, and that file keeps its permissions. A folder
/// that is missing is an error: who still writes into a session that a person removed would make it anew.
///
/// The writes of furb in one folder take turns, also those of two sessions.
pub fn replace(path: &Path, text: &[u8]) -> io::Result<()> { whole::replace(path, text) }

/// As [`replace`], for what may be lost with the power: it waits for no disk. One process alone writes there.
pub fn lays(path: &Path, text: &[u8]) -> io::Result<()> { whole::lays(path, text) }

/// The bytes that are free for this person on the disk of `path`.
pub fn room(path: &Path) -> io::Result<u64> { whole::room(path) }

/// The digest of a text: its SHA-256 in hexadecimal digits. Two texts with the same digest are the same text.
pub fn digest(text: &[u8]) -> String { whole::digest(text) }

impl Places {
  /// Where a path of an agent is on the disk. `cwd` is the folder from which the agent counts, or `.` for the folder of the session.
  pub fn real(&self, cwd: &str, path: &str) -> PathBuf { place::real(self, cwd, path) }

  /// A path of the disk for a person and an agent: `~/src` for one under the home of the person, and else the whole of it.
  pub fn short(&self, path: &Path) -> String { place::short(&self.home, path) }
}
