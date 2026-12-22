//! The yard of a test: a folder of its own in the temporary directory, which goes when the test
//! ends. The tests of each package of the workspace share it: the crate as a module of its tests,
//! and each suite of `tests/` by a path, as `common/pipes.rs`.
#![allow(
  clippy::panic,
  reason = "a panic is how a test fails, and a suite whose yard is a test module allows it already"
)]
#![allow(dead_code, reason = "a suite takes the part of the yard that it needs")]

use std::{
  env, fs,
  ops::Deref,
  path::{Path, PathBuf},
  sync::atomic::{AtomicUsize, Ordering},
};

/// The env var that keeps the folder of each yard, so that a failure can still be read there.
const KEEP: &str = "FURB_KEEP_YARDS";

/// A folder of one test in the temporary directory, which goes with the yard when the test ends, on
/// a pass and on a failure, unless the env var `FURB_KEEP_YARDS` is set. The yard reads as a path
/// in it, the folder itself unless [`Yard::within`] names a file or a folder beneath.
pub(crate) struct Yard {
  base: PathBuf,
  at: PathBuf,
}

impl Yard {
  /// The folder of this name in the temporary directory, made empty.
  pub(crate) fn new(name: impl AsRef<Path>) -> Self {
    let yard = Self::unmade(name);
    if let Err(no) = fs::create_dir_all(&yard.base) {
      panic!("the yard {} was not made: {no}", yard.base.display());
    }
    yard
  }

  /// The folder of this name in the temporary directory, which the test or the code that it tests
  /// makes. The name takes a count of the yards of the process after it: the tests of a program run
  /// on threads of one process, and two of them that name the same yard hold a folder each.
  pub(crate) fn unmade(name: impl AsRef<Path>) -> Self {
    static MADE: AtomicUsize = AtomicUsize::new(0);
    let mut name = name.as_ref().as_os_str().to_owned();
    name.push(format!("-{}", MADE.fetch_add(1, Ordering::Relaxed)));
    Self::exact(name)
  }

  /// The folder of exactly this name, made empty, for a test whose later life finds it again by its
  /// name alone. No other test of the process may name it.
  pub(crate) fn named(name: impl AsRef<Path>) -> Self {
    let yard = Self::exact(name);
    if let Err(no) = fs::create_dir_all(&yard.base) {
      panic!("the yard {} was not made: {no}", yard.base.display());
    }
    yard
  }

  fn exact(name: impl AsRef<Path>) -> Self {
    let base = temp().join(name);
    drop(fs::remove_dir_all(&base));
    Self { at: base.clone(), base }
  }

  /// The same yard, read as this path beneath its folder.
  pub(crate) fn within(mut self, path: impl AsRef<Path>) -> Self {
    self.at = self.at.join(path);
    self
  }
}

/// A program of a test at `at`: a hard link to one file for each text, which the temporary
/// directory keeps for each later test. The system examines a new program the first time that it
/// starts it: on macOS a script takes about 200 ms when the machine is idle, against 4 ms after,
/// and seconds when many tests start new programs at once. The verdict holds for the file, so each
/// test of each process that starts the same text pays it once. A script that reads a path of its
/// test finds it beside `$0`, which names the link. It gives the shared file, which a test can
/// start once outside its yard, so that the check falls before its clock.
#[cfg(unix)]
pub(crate) fn program(at: &Path, text: &str) -> PathBuf {
  use std::{
    hash::{DefaultHasher, Hash, Hasher},
    io,
    os::unix::fs::PermissionsExt,
    process,
  };
  static MADE: AtomicUsize = AtomicUsize::new(0);
  let mut hash = DefaultHasher::new();
  text.hash(&mut hash);
  let shared = temp().join(format!("furb-program-{:016x}", hash.finish()));
  if !shared.exists() {
    // Each process writes a copy of its own, then links it in place: the first link wins, and a
    // later one meets the program and drops its copy, so no test starts a file that another writes.
    let own = temp().join(format!(
      "furb-program-{}-{}",
      process::id(),
      MADE.fetch_add(1, Ordering::Relaxed)
    ));
    let written = fs::write(&own, text)
      .and_then(|()| fs::set_permissions(&own, fs::Permissions::from_mode(0o755)));
    if let Err(no) = written {
      panic!("the program {} was not written: {no}", own.display());
    }
    match fs::hard_link(&own, &shared) {
      Err(no) if no.kind() != io::ErrorKind::AlreadyExists => {
        panic!("the program {} was not linked: {no}", shared.display())
      }
      _ => drop(fs::remove_file(&own)),
    }
  }
  // The link takes a fresh name, then moves over `at`, so the program stands whole at its path
  // at each moment, also when it replaces another.
  let fresh = at.with_file_name(format!(
    ".furb-program-{}-{}",
    process::id(),
    MADE.fetch_add(1, Ordering::Relaxed)
  ));
  if let Err(no) = fs::hard_link(&shared, &fresh).and_then(|()| fs::rename(&fresh, at)) {
    panic!("the program {} was not linked at {}: {no}", shared.display(), at.display());
  }
  shared
}

/// The temporary directory with no link in it, as a process that starts there reads its folder and
/// as the daemon names a record: on macOS it stands under `/var`, a link to `/private/var`, and
/// on a runner of Windows under a short name of the user, as `RUNNER~1`.
fn temp() -> PathBuf {
  let temp = env::temp_dir();
  let Ok(real) = fs::canonicalize(&temp) else { return temp };
  // Windows gives a resolved path the prefix `\\?\`, which no folder of a process has.
  match real.to_str().and_then(|one| one.strip_prefix(r"\\?\")) {
    Some(plain) => PathBuf::from(plain),
    None => real,
  }
}

impl Deref for Yard {
  type Target = Path;

  fn deref(&self) -> &Path {
    &self.at
  }
}

impl AsRef<Path> for Yard {
  fn as_ref(&self) -> &Path {
    &self.at
  }
}

impl From<&Yard> for PathBuf {
  fn from(yard: &Yard) -> Self {
    yard.at.clone()
  }
}

impl Drop for Yard {
  fn drop(&mut self) {
    if env::var_os(KEEP).is_some() {
      eprintln!("{KEEP} keeps {}", self.base.display());
    } else {
      drop(fs::remove_dir_all(&self.base));
    }
  }
}
