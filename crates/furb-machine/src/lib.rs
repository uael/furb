//! What furb does on the machine for an agent.
//!
//! - [`files`] reads and changes files. A kill leaves each of them whole, and no text is written over one that the agent never read.
//! - [`job`] runs commands that go on without furb, so a restart finds them running or finds how they ended.
//!
//! Nothing here knows what a session is or keeps a state in memory: what must outlive a kill stands in files, and the caller says where.

use rustix::system::uname;
use std::{env, error::Error, ffi::OsStr, fmt, fs::File, io, path::Path, process::Command, result, sync::mpsc, thread, time::{Duration, SystemTime, UNIX_EPOCH}};

pub mod files;
pub mod job;
mod base;

/// What went wrong, in words for a person: what failed, where, and why. Each crate of furb gives this one.
///
/// It is no [`Error`] itself, so `?` takes each error into it, with the name of the crate that it comes from. The error of a file says no
/// path, so give it one by [`Fault::at`].
pub struct Fault(pub String);

pub type Result<T, E = Fault> = result::Result<T, E>;

impl Fault {
  /// Says where an error came about, such as `map_err(Fault::at("the terminal"))`. For that of a result there is [`At`].
  pub fn at<E: fmt::Display>(place: impl AsRef<Path>) -> impl Fn(E) -> Self { move |why| Self(format!("{}: {why}", place.as_ref().display())) }
}

/// Says where the error of a result came about, such as `fs::read(&path).at(&path)?`.
pub trait At<T> {
  /// The same result, with this place before what went wrong.
  fn at(self, place: impl AsRef<Path>) -> Result<T>;
}

impl<T, E: fmt::Display> At<T> for Result<T, E> {
  fn at(self, place: impl AsRef<Path>) -> Result<T> { self.map_err(Fault::at(place)) }
}

impl<E: Error + 'static> From<E> for Fault { fn from(why: E) -> Self { base::from(&why) } }

impl fmt::Display for Fault { fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str(&self.0) } }

/// A program that ends with it prints it so.
impl fmt::Debug for Fault { fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str(&self.0) } }

pub fn now() -> f64 { SystemTime::now().duration_since(UNIX_EPOCH).map_or(0.0, |since| since.as_secs_f64()) }

/// The name of this machine, as others read it behind the `@` of an agent.
pub fn here() -> String { uname().nodename().to_string_lossy().split('.').next().unwrap_or_default().to_owned() }

/// How many seconds the clock on the wall is ahead of UTC at a moment.
pub fn zone(at: f64) -> i32 { base::zone(at) }

/// A program on which a person waits. Its first thread has the turn of an app before other work of a Mac, and what it starts the usual one.
pub fn waited(program: impl AsRef<OsStr>) -> Command {
  let app = Path::new("/usr/sbin/taskpolicy");
  // What a program of the system starts loses each library that a person or a check puts below it.
  if !app.exists() || env::vars_os().any(|(name, _)| name.as_encoded_bytes().starts_with(b"DYLD_")) {
    return Command::new(program);
  }
  let mut waited = Command::new(app);
  waited.arg("-a").arg(program);
  waited
}

/// The words before each call of git by furb.
///
/// An agent writes into the repository, and this runs with all that its person may do, so nothing that a repository names begins a program:
/// no hook, no watch, no signature, and no way to another machine but the one it gets.
pub const GIT: [&str; 21] = [
  "git", "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=false", "-c", "core.alternateRefsCommand=true", "-c", "push.gpgSign=false", "-c", "gc.auto=0",
  "-c", "maintenance.auto=false", "-c", "receive.autogc=false", "-c", "receive.shallowUpdate=true", "-c", "protocol.allow=never", "-c", "protocol.ssh.allow=always",
];

/// Does it on a thread of its own. While the system gives none, `lacks` hears why and it tries again: who waits for it would wait for ever.
pub fn aside<F: FnOnce() + Send + 'static>(name: &str, does: F, lacks: impl Fn(&io::Error)) {
  let (mut gives, mut takes) = mpsc::channel::<F>(); // a thread that never began would take the work along
  while let Err(why) = thread::Builder::new().name(name.to_owned()).spawn(move || takes.recv().map(|does| does())) {
    lacks(&why);
    thread::sleep(Duration::from_secs(1));
    (gives, takes) = mpsc::channel();
  }
  drop(gives.send(does));
}

/// Lets this process, and what it starts, have 10,240 files open at once, or as many as the system allows.
///
/// The usual bound is 256 on macOS and 1024 on Linux, and each session keeps some open.
pub fn opens_many() -> io::Result<()> { base::opens_many() }

/// Takes the lock of the file at `path`, which is made when it is missing. It gives nothing while another process holds it.
///
/// The lock ends with the last copy of the file that this gives, so also with each process that got one.
pub fn held(path: &Path) -> io::Result<Option<File>> { base::held(path) }

/// Writes who this process is into a file whose lock it holds, so that [`takes`] can end it.
///
/// Each one that takes the lock signs anew, since the file keeps the name of the one before.
pub fn sign(lock: &File) -> io::Result<()> { job::processes::sign(lock) }

/// The names of the programs that began this one, the nearest first, as far as the system tells them and four at most.
pub fn above() -> String { job::processes::above() }

/// Takes the lock of the file at `path` from the process that holds it, which ends with no word before, and says whether one was ended.
///
/// This stands in the row for the lock before that one ends. So of many that begin again the moment it is gone, as each window does, none
/// comes first. It gives nothing when one lives on for so long, as one does that waits for a disk.
pub fn takes(path: &Path, within: Duration) -> io::Result<Option<(File, bool)>> { job::processes::takes(path, within) }
