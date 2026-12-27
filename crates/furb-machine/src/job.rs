//! Runs commands that go on when furb is killed.
//!
//! A *job* is one command with a folder of its own. furb does not run the command itself. It starts a *supervisor*, a second process that
//! runs the command, holds it to its time limit, and writes into the folder how it ended. A kill of furb touches neither of them.
//!
//! # The life of a job
//!
//! 1. [`make`] writes the folder, which says what to run. Nothing runs yet.
//! 2. [`run`] starts a supervisor and waits for the end. After a restart, furb calls it again with the same folder. It then waits for the
//!    supervisor that still runs, or reads the end that this one left.
//! 3. [`stop`] asks a job to end early. The job is over only when [`run`] says so.
//!
//! ```no_run
//! # use std::{env, path::Path};
//! # async fn build() -> Result<(), Box<dyn std::error::Error>> {
//! use furb_machine::job::{How, Supervisor, Spec};
//!
//! let folder = Path::new("jobs/build");
//! let program = ["cargo", "build"].map(str::to_owned).to_vec();
//! let spec = Spec { program, cwd: "/src/furb".into(), env: Vec::new(), timeout: Some(600.0), memory: Some(0.5), together: None, apart: false, tells: Vec::new() };
//! furb_machine::job::make(folder, &spec, &[])?;
//!
//! let end = furb_machine::job::run(folder, &Supervisor(env::current_exe()?)).await?;
//! if end.how == How::Ended && end.code.get() == 0 {
//!   println!("{}", furb_machine::job::output(&folder.join("out")).text);
//! }
//! # Ok(())
//! # }
//! ```
//!
//! # When the disk is full or the folder is gone
//!
//! A supervisor ends a command that fills the disk by what it writes, as [`How::Full`]. When something else filled it, the supervisor waits for
//! room to write how its command ended. When the folder of the job is moved or deleted, nobody can hear of the command any more, so the
//! supervisor ends it.
//!
//! # When a command takes the memory of the machine
//!
//! The supervisor adds up what the command holds with all that it started, also what left its process group: once a second, and up to fifty times a second as
//! it comes near a bound, since a command can take 11 GB in one second. Past [`Spec::memory`] all of that is killed at once, since a machine that is out of memory
//! has no time for a kind end. So are the heaviest of all that share a [`Spec::together`], until the others have room, and that needs no daemon. What it held at
//! most goes to the disk as it grows, so [`peak`] tells it also after the machine went down.
//!
//! # When a supervisor is killed
//!
//! The command goes on, and [`run`] starts another supervisor. That one never starts the command again: a command runs at most once. It
//! waits for the command itself, whatever files that one closed, under the same limits, and a [`stop`] still reaches it. Only the exit code
//! is lost, so the job ends as [`How::Lost`]. After a loss of power it ends so too, and the last bytes of `out` can be missing.
//!
//! # The files of a job
//!
//! | File | What it holds |
//! |---|---|
//! | `stdin` | What the command reads. [`make`] writes it when it is given, and without it the command reads nothing |
//! | `out` | What the command wrote to stdout, and to stderr too unless [`Spec::apart`] is set |
//! | `err` | What it wrote to stderr when [`Spec::apart`] is set |
//!
//! They grow while the command runs, and [`Tail`] reads along. All other files belong to the supervisor. While a job is paused by [`hold`]
//! its time stands still, and its other limits and a [`stop`] hold on.

use puns::{Pun, num::i32le};
use serde::{Deserialize, Serialize};
use std::{fs, io, path::{Path, PathBuf}};

mod folder;
pub(crate) mod processes;
mod supervisor;
mod output;
mod reap;
mod together;

/// What a job runs.
#[derive(Debug, Default, Serialize, Deserialize)]
pub struct Spec {
  /// The program and its arguments. No shell reads them.
  pub program: Vec<String>,
  /// The folder in which it runs.
  pub cwd: PathBuf,
  /// Variables that it gets on top of those of furb.
  pub env: Vec<(String, String)>,
  /// The seconds after which it is ended, or nothing when it may run for ever. The time that the machine
  /// sleeps does not count, but it does for a supervisor that took over from one that was killed. Nor does the time while it is held.
  pub timeout: Option<f64>,
  /// The share of the memory of the machine, from 0 to 1, that it may hold with all that it started, or nothing when it may take all.
  /// While the machine is critically short of memory it may hold a third of that.
  pub memory: Option<f64>,
  /// The file that all jobs with one bound share, and the part of the memory of the machine that they may hold together, as [`Self::memory`] is counted.
  #[serde(default)]
  pub together: Option<(PathBuf, f64)>,
  /// Whether stderr goes to a file of its own, `err`, and not to `out`.
  pub apart: bool,
  /// The words with which the program of [`Supervisor`] is started when something is ended that the command left running. What it was and why comes behind them.
  pub tells: Vec<String>,
}

/// The program that is started as a supervisor, with the words `keep <folder>`. It must answer them with a call of [`keep`].
///
/// furb gives itself, so a supervisor is one more process of furb.
#[derive(Clone, Debug)]
pub struct Supervisor(pub PathBuf);

/// How a job came to its end. The number of each case stands in a file, so it never changes.
#[derive(Pun, Clone, Copy, Debug, PartialEq, Eq)]
#[repr(u8)]
pub enum How {
  /// The command ended by itself.
  Ended = 0,
  /// It ran past [`Spec::timeout`] and was ended. The last line of `out` says so with that time. With [`Spec::apart`] it stands in `err`.
  Late = 1,
  /// It was ended by [`stop`], or it had not begun when [`stop`] came and never ran.
  Stopped = 2,
  /// It could not be started. `out` says why, and with [`Spec::apart`] `err`.
  Failed = 3,
  /// Its supervisor was killed, so nobody has its exit code, or it never began. It runs no more.
  Lost = 4,
  /// It wrote more than 1 GiB to `out` and `err`, or it left the disk with no room, and was ended. Both files are then cut to their first 16 MiB.
  Full = 5,
  /// It held more than [`Spec::memory`] with all that it started, or was the heaviest as all passed [`Spec::together`], and all of it was ended at once.
  /// The last line of `out` says how much, and which process held the most. With [`Spec::apart`] it stands in `err`.
  Memory = 6,
}

/// The end of a job, as its file `end` holds it.
#[derive(Pun, Clone, Copy, Debug)]
#[repr(C)]
pub struct End {
  /// What brought it about.
  pub how: How,
  /// Whether the command, as one of another user, or a process that it started still runs. Nobody waits for it or stops it,
  /// but [`Spec::memory`] and the bound of [`How::Full`] hold what is left of its process group until that ends or the folder is gone.
  pub left: bool,
  /// The exit code, or 128 and the number of the signal that ended the command. It is 127 for [`How::Failed`]. Only [`How::Ended`]
  /// and [`How::Failed`] give it a meaning.
  pub code: i32le,
}

/// What a command wrote, as far as an agent can hold it.
#[derive(Debug)]
pub struct Output {
  /// All of it, or its two ends.
  pub text: String,
  /// Whether the middle is left out. The file still holds all.
  pub cut: bool,
}

/// Makes the folder of a job in one that stands, with each of `files` in it by its name. A folder that stands already is left as it is, so a
/// second call after a kill does no harm.
///
/// The folder comes into its place whole: after a kill nothing of it is missing where it stands. A loss of power can leave its files empty.
pub fn make(folder: &Path, spec: &Spec, files: &[(&str, &[u8])]) -> io::Result<()> { folder::make(folder, spec, files) }

/// Runs a job to its end, or waits for the end when it runs already. It needs a runtime of compio.
///
/// Dropping the future stops nothing: the job goes on, and the next call waits for it again.
///
/// # Errors
///
/// It gives up when five supervisors in a row were killed, and a part of the command may then still run. The error says so in words for a
/// person, with what they wrote.
pub async fn run(folder: &Path, supervisor: &Supervisor) -> Result<End, String> { folder::run(folder, supervisor).await }

/// The program of a job with its words, or nothing when no job stands there.
pub fn program(folder: &Path) -> io::Result<Option<Vec<String>>> { folder::program(folder) }

/// Whether the command of a job still runs, also when its supervisor was killed. It takes no lock and starts nothing.
pub fn runs(folder: &Path) -> bool { processes::Leader::stands(&folder.join("claim"), folder::GROUP) }

/// Asks a job to end, and returns at once. A job that has ended, or that has no folder, is left alone.
///
/// The wish is a file, so no kill loses it, and a command that has not begun never runs. Within a quarter of a second the command and what it
/// started in its process group get the signal TERM. What is left of them gets KILL as soon as the command itself has ended, and after two
/// seconds in any case.
pub fn stop(folder: &Path) -> io::Result<()> { folder::stop(folder) }

/// Says that a job is paused, or that it goes on, and returns at once.
///
/// Its time stands still meanwhile, and a [`stop`] ends it all the same. It holds for one that has no folder yet too. [`settle`]
/// brings it about for one that runs, and whoever takes the job away says first that it goes on.
pub fn hold(folder: &Path, on: bool) -> io::Result<()> { folder::hold(folder, on) }

/// Halts all processes of a job that is paused, or lets them go on. It takes up to half a second, and longer on a full machine.
pub fn settle(folder: &Path) { folder::settle(folder); }

/// Removes the folder of a job that is over. One of which a part still runs, as [`End::left`] says, stays as it is.
pub fn clear(folder: &Path) -> io::Result<()> { folder::clear(folder) }

/// Stops each job in the folder `jobs`, and waits until all of them have ended.
///
/// One that cannot be stopped, or whose supervisors are all killed as [`run`] says, keeps no other running: the first fault comes back once
/// the others have ended, and names its folder. That one may still run, and a second call asks it again. What a command left behind when it
/// ended, which is [`End::left`], is not reached.
pub fn stop_all(jobs: &Path, supervisor: &Supervisor) -> io::Result<()> { folder::stop_all(jobs, supervisor) }

/// Reads `out` or `err` as text.
///
/// When the file is larger than 1 MiB, it gives the first 512 KiB and the last 512 KiB, with a line
/// between them that says how much is left out and where all of it stands. A program reads [`Output::cut`] and never looks for that line.
///
/// It never fails: a file that cannot be read gives the reason in its place, in brackets.
pub fn output(path: &Path) -> Output { output::output(path) }

/// The file `out` or `err` of a job that writes on, kept open: macOS looks at a path anew at each open. With it
/// stands how much the last look saw, since to ask for that waits for the disk too.
#[derive(Debug)]
pub struct Tail(fs::File, u64);

impl Tail {
  /// Nothing while no such file stands.
  pub fn open(path: &Path) -> Option<Self> { Some(Self(fs::File::open(path).ok()?, 0)) }
  /// Sees how much stands in the file by now, for each [`Self::more`] until the next look.
  pub fn look(&mut self) { output::look(self) }
  /// Where the last `most` bytes begin of what the last look saw.
  pub fn last(&self, most: u64) -> u64 { self.1.saturating_sub(most) }

  /// Reads what came after the byte `from`, at most 64 KiB, and gives it with the place from which to read next. It gives nothing when
  /// the last look saw no more than that.
  ///
  /// A character that is only half written waits for the next call.
  pub fn more(&self, from: u64) -> Option<(String, u64)> { output::more(self, from) }
}

/// The most memory that a command held with all that it started, as its supervisor saw it, in GB.
#[derive(Clone, Copy, Debug)]
pub struct Peak {
  /// What it held. It can have held a tenth more.
  pub held: f64,
  /// The memory of the whole machine, by which a reader judges whether `held` was much.
  pub machine: f64,
}

/// What the command of a job held at most, or nothing when nobody saw it hold more than 0.27 GB.
pub fn peak(folder: &Path) -> Option<Peak> { folder::peak(folder) }

/// Takes the end of each child that this process had before `exec` put another program into its place, now or once it comes.
///
/// The system keeps the place of a child that ended until its parent asks, and the new program holds no handle of it. Call it before
/// this process starts a child: it would take the end of that one too, and who waits for it would get an error.
pub fn reap() -> io::Result<()> { reap::reap() }

/// The whole life of a supervisor. The program of [`Supervisor`] calls it when it is started with `keep <folder>`, and ends when it returns. It
/// needs a runtime of compio.
///
/// Call it nowhere else: it takes the process out of its session, and it relies on the lock that [`run`] gives it as stdin. Never drop it: the
/// command would run on with nobody to write its end.
pub async fn keep(folder: &Path) -> io::Result<()> { supervisor::keep(folder).await }
