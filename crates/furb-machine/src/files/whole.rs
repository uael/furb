//! Texts as a whole: how one takes the place of another, and what tells two of them apart.
//!
//! A text is written beside its place, synced, and then renamed into it, which the system does at once. The rename stands in the folder,
//! so the folder is synced after it, or a loss of power could take it back.
//!
//! After a kill only its name tells what a file beside is. One that ends in `.part` is a text of furb, perhaps not whole. One that ends
//! in `.new` is whole: the new text, or the one whose place it took. No other text is ever removed.

#[cfg(target_vendor = "apple")]
use rustix::fs::{CloneFlags, fclonefileat};
use rustix::{fs::{CWD, RenameFlags, fsync, renameat_with, statvfs}, io::Errno};
use sha2::{Digest as _, Sha256};
use std::{fmt, fs, io::{self, Seek as _, Write as _}, iter, os::unix::fs::{OpenOptionsExt as _, PermissionsExt as _}, path::{Path, PathBuf}, process};

pub(crate) fn replace(path: &Path, text: &[u8]) -> io::Result<()> {
  let path = followed(path);
  let turn = turn(&path)?;
  let mut n = 0_u32;
  let new = loop {
    let new = beside(&path, &format!("{}-{n}", process::id()), "part");
    match lay(&path, &new, text) {
      Err(why) if why.kind() == io::ErrorKind::AlreadyExists => n += 1,
      laid => break laid.map(|()| new)?,
    }
  };
  fs::rename(&new, &path).or_else(|why| cleared(&new).and(Err(why)))?;
  turn.sync_all()
}

/// What came of a write.
pub(crate) enum Put {
  /// The new text stands in its place.
  Stands,
  /// The text that it replaces still stands there.
  Before,
  /// Another text than the expected one stands there, and stays.
  Other,
  /// The same, but a text of someone else lost its place meanwhile, and stands here now.
  Aside(PathBuf),
}

/// One write: its place, its two names beside it, the digests of what it replaces and of what it brings, and the note that says after a kill how far it
/// came: both digests from before the two texts change places, and nothing once the new one stands.
pub(crate) struct Write<'a> {
  path: PathBuf,
  part: PathBuf,
  new: PathBuf,
  note: &'a Path,
  before: Option<&'a str>,
  after: &'a str,
}

impl<'a> Write<'a> {
  pub(crate) fn new(path: &Path, before: Option<&'a str>, after: &'a str, mark: &str, note: &'a Path) -> Self {
    let path = followed(path);
    Write { part: beside(&path, mark, "part"), new: beside(&path, mark, "new"), path, note, before, after }
  }

  /// Puts the text in its place, unless something else stands there than what it replaces.
  pub(crate) fn put(&self, text: &str) -> io::Result<Put> {
    self.path.parent().map_or(Ok(()), fs::create_dir_all)?;
    let turn = turn(&self.path)?;
    if self.before == Some(self.after) {
      let same = held(&self.path)?.as_deref() == self.before;
      return Ok(if same { Put::Stands } else { Put::Other });
    }
    lay(&self.path, &self.part, text.as_bytes())?;
    if self.note.with_extension("stop").exists() {
      return cleared(&self.part).and(Err(io::Error::other("it was stopped before its text came to its place, so nothing is written")));
    }
    let put = if let Some(before) = self.before {
      lays(self.note, format!("{before} {}", self.after).as_bytes())?;
      self.exchanged()
    } else {
      moved(&self.part, &self.path).map(|free| if free { self.stands() } else { Put::Other })
    };
    cleared(&self.part)?;
    turn.sync_all()?;
    put
  }

  /// The two files change places in one step, and only then is it read what stood there. So no edit of another falls between a look and the
  /// write: it is found in the file beside, and goes back.
  fn exchanged(&self) -> io::Result<Put> {
    if !moved(&self.part, &self.new)? {
      return Err(io::ErrorKind::AlreadyExists.into());
    }
    let put = match swapped(&self.new, &self.path) {
      Ok(()) if holds(&self.new, self.before) => Ok(self.stands()),
      Ok(()) => return self.back(),
      Err(why) if lacks(why) && holds(&self.path, self.before) => fs::rename(&self.new, &self.path).map(|()| self.stands()),
      Err(why) if lacks(why) || why == Errno::NOENT => Ok(Put::Other),
      Err(why) => Err(why.into()),
    };
    cleared(&self.new)?;
    put
  }

  /// Gives the place back to the text that stands beside it. What someone wrote there meanwhile is newer, so a second exchange leaves it.
  fn back(&self) -> io::Result<Put> {
    for _ in 0..2 {
      if swapped(&self.new, &self.path).is_err() || holds(&self.new, Some(self.after)) {
        break;
      }
    }
    if holds(&self.new, Some(self.after)) { cleared(&self.new).map(|()| Put::Other) } else { aside(&self.new, &self.path).map(Put::Aside) }
  }

  /// Notes that the text stands, before what it replaced goes. With no room for the note a kill right here has it written once more, which changes nothing
  /// while nobody else wrote at its lines.
  fn stands(&self) -> Put {
    drop(lays(self.note, b""));
    Put::Stands
  }

  /// Brings to its end what a kill cut off of this same write, and says whether its text had come to its place. Others may have written there since, so
  /// what stands there now says nothing about it.
  pub(crate) fn ended(path: &Path, mark: &str, note: &Path) -> io::Result<Put> {
    let said = there(fs::read_to_string(note))?;
    let (before, after) = said.as_deref().and_then(|said| said.split_once(' ')).unzip();
    let write = Write::new(path, before, after.unwrap_or_default(), mark, note);
    let stood = said.as_deref() == Some("");
    let put = if stood { Put::Stands } else { Put::Before };
    if [&write.part, &write.new].iter().all(|at| fs::symlink_metadata(at).is_err()) {
      return Ok(put);
    }
    let turn = turn(&write.path)?;
    cleared(&write.part)?;
    let put = match held(&write.new)?.as_deref() {
      None => put,
      Some(was) if stood || Some(was) == after => put,
      was if was == before => write.stands(),
      _ if holds(&write.path, after) => return write.back(),
      _ => return aside(&write.new, &write.path).map(Put::Aside),
    };
    cleared(&write.new)?;
    turn.sync_all()?;
    Ok(put)
  }
}

/// Gives a file a name after `name` that nothing has, and says which.
pub(crate) fn aside(from: &Path, name: &Path) -> io::Result<PathBuf> {
  let mut n = 1_u32;
  loop {
    let to = name.with_added_extension(format!("aside{n}"));
    if moved(from, &to)? {
      return Ok(to);
    }
    n += 1;
  }
}

/// Gives a file another name, unless something has that name.
fn moved(from: &Path, to: &Path) -> io::Result<bool> {
  match renameat_with(CWD, from, CWD, to, RenameFlags::NOREPLACE) {
    Err(Errno::EXIST) => Ok(false),
    Err(why) if lacks(why) => if fs::symlink_metadata(to).is_ok() { Ok(false) } else { fs::rename(from, to).map(|()| true) },
    done => Ok(done.map(|()| true)?),
  }
}

fn swapped(one: &Path, other: &Path) -> Result<(), Errno> { renameat_with(CWD, one, CWD, other, RenameFlags::EXCHANGE) }

pub(crate) fn there<T>(got: io::Result<T>) -> io::Result<Option<T>> {
  got.map(Some).or_else(|why| if why.kind() == io::ErrorKind::NotFound { Ok(None) } else { Err(why) })
}

/// Removes a file, when it stands there.
fn cleared(path: &Path) -> io::Result<()> { there(fs::remove_file(path)).map(drop) }

pub(crate) fn copy(mut from: &fs::File, to: &Path) -> io::Result<()> {
  #[cfg(target_vendor = "apple")]
  match fclonefileat(from, CWD, to, CloneFlags::empty()) {
    Err(why) if lacks(why) || why == Errno::XDEV => {}
    done => return Ok(done?),
  }
  from.rewind()?;
  io::copy(&mut from, &mut fs::File::create_new(to)?).map(drop)
}

/// Whether a disk knows no such rename, no such copy or no lock.
fn lacks(why: Errno) -> bool {
  [Errno::NOTSUP, Errno::OPNOTSUPP, Errno::INVAL, Errno::NOSYS].contains(&why)
}

/// The turn of one write among all that furb writes in a folder, in each session of this machine. It ends when the value is dropped, or
/// with the process.
///
/// The folder itself holds the lock, so each name of a file finds it and no file of a lock stays behind. A disk with no locks goes
/// without: [`Write::put`] still finds the text of another, and only a reader can then see a text that is taken back.
fn turn(path: &Path) -> io::Result<fs::File> {
  let folder = path.file_name().and(path.parent()).ok_or_else(|| io::Error::other("no name of a file"))?;
  let turn = fs::File::open(folder)?;
  match turn.lock() {
    Err(why) if !Errno::from_io_error(&why).is_some_and(lacks) => Err(why),
    _ => Ok(turn),
  }
}

/// The digest of a file, or nothing where none stands. What is no file with a text, such as a folder or a pipe, is a fault.
fn held(path: &Path) -> io::Result<Option<String>> {
  match there(fs::symlink_metadata(path))? {
    None => Ok(None),
    Some(one) if !one.is_file() => Err(io::Error::other("it is no file with a text")),
    Some(_) => fs::read(path).map(|text| Some(digest(&text))),
  }
}

fn holds(path: &Path, text: Option<&str>) -> bool { held(path).is_ok_and(|now| now.as_deref() == text) }

/// The file that a path names, also through a link, and the place where it would stand when the link names none.
fn followed(path: &Path) -> PathBuf {
  fs::canonicalize(path).unwrap_or_else(|_| {
    let links = iter::successors(Some(path.to_path_buf()), |path| fs::read_link(path).ok().map(|to| path.with_file_name(to)));
    // The system itself follows no more links than these, so a ring of them ends here.
    links.take(33).last().unwrap_or_else(|| path.to_path_buf())
  })
}

fn beside(path: &Path, mark: &str, end: &str) -> PathBuf {
  path.with_file_name(format!(".{}.{mark}.{end}", path.file_name().unwrap_or_default().display()))
}

/// Writes a text where nothing stands, with the permissions of the file at `like`. One that does not get whole leaves nothing there.
fn lay(like: &Path, at: &Path, text: &[u8]) -> io::Result<()> {
  // Who made it must read it, or it could not be told from the text of another.
  let mode = fs::metadata(like).ok().map(|old| old.permissions().mode() & 0o7777 | 0o400);
  // It is made so, or others could read a secret while it is written. The system can take some of it away there, so it is said again.
  let mut file = fs::OpenOptions::new().write(true).create_new(true).mode(mode.unwrap_or(0o666)).open(at)?;
  let given = |file: &fs::File| mode.map_or(Ok(()), |mode| file.set_permissions(fs::Permissions::from_mode(mode)));
  let whole = file.write_all(text).and_then(|()| given(&file)).and_then(|()| file.sync_all());
  whole.or_else(|why| cleared(at).and(Err(why)))
}

pub(crate) fn lays(path: &Path, text: &[u8]) -> io::Result<()> {
  let new = path.with_extension("new");
  fs::write(&new, text)?;
  fs::rename(new, path)
}

pub(crate) fn room(path: &Path) -> io::Result<u64> {
  let disk = statvfs(path)?;
  Ok(disk.f_bavail.saturating_mul(disk.f_frsize))
}

pub(crate) fn digest(text: &[u8]) -> String {
  let hash = Sha256::digest(text);
  fmt::from_fn(|f| hash.iter().try_for_each(|byte| write!(f, "{byte:02x}"))).to_string()
}

pub(crate) fn sync(paths: &[PathBuf]) -> io::Result<()> {
  let mut last = None;
  for path in paths {
    if let Some(file) = there(fs::File::open(path))? {
      // On macOS this only gives the file to the drive. A full sync of the last one then has the drive write all that it was given.
      fsync(&file)?;
      last = Some(file);
    }
  }
  last.map_or(Ok(()), |file| file.sync_all())
}
