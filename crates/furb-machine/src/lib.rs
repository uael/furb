//! What furb does on the machine for an agent: it reads and writes files, and it runs commands. Both hold when furb is killed.
//!
//! - [`files`] reads and changes files. A kill leaves each of them whole, and no text is written over one that the agent never read.
//! - [`job`] runs commands that go on without furb, so a restart finds them running or finds how they ended.
//!
//! Nothing here knows what a session is or keeps a state in memory. All that must outlive a kill stands in files, and the caller says where.

use std::{error::Error, fmt, fs::File, io, path::Path, result, time::Duration};

pub mod files;
pub mod job;
mod base;

/// What went wrong, in words for a person: what failed, where, and why. Each crate of furb gives this one.
///
/// It is no [`Error`] itself, so `?` takes each error into it, with the name of the crate that it comes from. The error of a file says no
/// path, so give it one by [`Fault::at`].
pub struct Fault(pub String);

/// What a function of furb gives, or why not.
pub type Result<T, E = Fault> = result::Result<T, E>;

impl Fault {
  /// Says where an error came about, such as `map_err(Fault::at("the terminal"))`. For that of a result there is [`At`].
  pub fn at<E: fmt::Display>(place: impl AsRef<Path>) -> impl Fn(E) -> Self { base::at(place) }
}

/// Says where the error of a result came about, such as `fs::read(&path).at(&path)?`.
pub trait At<T> {
  /// The same result, with this place before what went wrong.
  fn at(self, place: impl AsRef<Path>) -> Result<T>;
}

impl<T, E: fmt::Display> At<T> for Result<T, E> {
  fn at(self, place: impl AsRef<Path>) -> Result<T> { self.map_err(Fault::at(place)) }
}

impl<E: Error + 'static> From<E> for Fault {
  fn from(why: E) -> Self { base::from(&why) }
}

impl fmt::Display for Fault {
  fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str(&self.0) }
}

/// A program that ends with it prints it so.
impl fmt::Debug for Fault {
  fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str(&self.0) }
}

/// A text for a person, with `~` in the place of his home at the head of each path. Give a program the text as it was: to a shell `~` inside
/// of quotes is no folder.
///
/// ```
/// let text = "/home/ada: no /home/ada/a.rs, and FURB=/home/ada/b. /home/adam and /mnt/home/ada stay";
/// assert_eq!(furb_machine::homed("/home/ada".as_ref(), text), "~: no ~/a.rs, and FURB=~/b. /home/adam and /mnt/home/ada stay");
/// assert_eq!(furb_machine::homed("/".as_ref(), "/etc"), "/etc");
/// ```
pub fn homed(home: &Path, text: &str) -> String { base::homed(home, text) }

/// The seconds since 1970.
pub fn now() -> f64 { base::now() }

/// How many seconds the clock on the wall is ahead of UTC at a moment.
pub fn zone(at: f64) -> i32 { base::zone(at) }

/// This share, from 0 to 1, of the memory of the machine, in bytes. Where the system does not tell that memory it is without a bound.
pub fn share(of: f64) -> u64 { job::processes::share(of) }

/// Gives the thread that calls it its turn before the other work of the machine, for one on which a person waits.
///
/// What it starts and each other thread keep the usual turn. A system that knows no such thing leaves all as it was.
pub fn goes_first() { base::goes_first() }

/// Lets this process, and what it starts, have 10,240 files open at once, or as many as the system allows it when that is less.
///
/// The usual bound is 256 on macOS and 1024 on Linux, and a session keeps some files open for each of its agents.
pub fn opens_many() -> io::Result<()> { base::opens_many() }

/// Takes the lock of the file at `path`, which is made when it is missing. It gives nothing while another process holds it.
///
/// Nor while the one that wrote itself last into it by [`sign`] still lives, since one that becomes another program lets go of it for a moment.
/// The lock ends with the last copy of the file that this gives, so also with each process that got one.
pub fn held(path: &Path) -> io::Result<Option<File>> { base::held(path) }

/// Writes who this process is into a file whose lock it holds, so that [`takes`] can end it.
///
/// Each one that takes the lock signs anew, since the file keeps the name of the one before.
pub fn sign(lock: &File) -> io::Result<()> { job::processes::sign(lock) }

/// Takes the lock of the file at `path` from the process that holds it, which ends with no word before, and says whether one was ended.
///
/// This stands in the row for the lock before that one ends. So of many that begin again the moment it is gone, as each window does, none comes first.
/// It gives nothing when one lives on for so long, as one does that waits for a disk.
pub fn takes(path: &Path, within: Duration) -> io::Result<Option<(File, bool)>> { job::processes::takes(path, within) }
