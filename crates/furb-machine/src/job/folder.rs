//! The folder of a job, for those who start it, wait for it and stop it. These files stand beside the ones of the contract:
//!
//! | File | What it says |
//! |---|---|
//! | `job.json` | The `Spec` |
//! | `lock` | Whoever holds its lock is the supervisor, so a free lock says that none lives |
//! | `claim` | A supervisor began: its id, that of the command and its birth, and which file it is. A folder without it never ran |
//! | `alive` | Each process of the command holds its lock, unless it closed what it inherited. So a held one says that a part runs |
//! | `stop` | The job must end. It is empty |
//! | `ending` | Why furb began to end it: whoever guards it after a kill finishes that |
//! | `still` | Which processes a look at a crowd halted, each by its number and its birth, until they go on |
//! | `supervisor` | What a supervisor wrote to stderr |
//! | `end` | An `End`: the job is over. A free `lock` with no `end` says that the supervisor was killed |
//!
//! Beside the folder a file with the name of the job and `.held` says that somebody paused it: its processes are halted, and its time
//! stands still. It can stand there before the folder does.

use crate::{files::there, held, job::{End, How, Peak, Supervisor, Spec, output::output, supervisor::roomy, processes::{Kin, Leader, gb}}};
use rustix::process::{Signal, kill_process, test_kill_process_group};
use std::{fs::{self, File}, io::{self, Write as _}, os::unix::fs::FileExt as _, path::Path, process, sync::{Mutex, PoisonError}};

/// So many supervisors of one job may be killed before its end is given up.
const SUPERVISORS: u8 = 5;

/// Where a claim holds the id of the supervisor, that of the command, which leads the process group of all that it starts, and its birth.
pub(crate) const SUPERVISOR: u64 = 0;
pub(crate) const GROUP: u64 = 4;
pub(crate) const BORN: u64 = 8;
/// The most memory that the command held, and that of the machine, 8 bytes each. They are 0 until that is much.
pub(crate) const PEAK: u64 = 16;
/// The number of the file itself on its disk, which no copy has.
pub(crate) const OWN: u64 = 32;

pub(crate) const STILL: &str = "still";

/// What still runs of a command that ended, in its group or elsewhere, each by its name and number.
pub(crate) fn left(folder: &Path) -> io::Result<Option<String>> {
  let group = named(folder, GROUP);
  known(folder, group, group.map_or_default(|one| Kin::left(folder, one)))
}

/// The same by what a look found.
pub(crate) fn known(folder: &Path, leader: Option<Leader>, names: String) -> io::Result<Option<String>> {
  Ok(if names.is_empty() { runs(folder, leader)?.then(|| "one that hides its name".to_owned()) } else { Some(names) })
}

fn named(folder: &Path, place: u64) -> Option<Leader> { Leader::read(&File::open(folder.join("claim")).ok()?, place) }

/// Whether something of a command runs, also what hides its name.
pub(crate) fn runs(folder: &Path, leader: Option<Leader>) -> io::Result<bool> {
  // The system gives the number to nobody else while the group has a member, so another process with it says that none is left.
  Ok(leader.is_some_and(|one| one.lives() || test_kill_process_group(one.id).is_ok() && !one.replaced()) || held(&folder.join("alive"))?.is_none())
}

pub(crate) fn open(folder: &Path, name: &str) -> io::Result<File> {
  fs::OpenOptions::new().append(true).create(true).open(folder.join(name))
}

static MAKES: Mutex<()> = Mutex::new(());

pub(crate) fn make(folder: &Path, spec: &Spec, files: &[(&str, &[u8])]) -> io::Result<()> {
  // One at a time: 300 threads at once made each open of the whole process wait for 20 s.
  let _one = MAKES.lock().unwrap_or_else(PoisonError::into_inner);
  // A stop can make it in the moment in which it begins, and the first of them holds.
  if folder.exists() {
    return Ok(());
  }
  let new = folder.with_added_extension("new");
  there(fs::remove_dir_all(&new))?;
  fs::create_dir(&new)?;
  let spec = serde_json::to_vec(spec)?;
  for (name, text) in files.iter().copied().chain([("job.json", spec.as_slice())]) {
    fs::OpenOptions::new().write(true).create_new(true).open(new.join(name))?.write_all(text)?;
  }
  fs::rename(new, folder)
}

pub(crate) fn peak(folder: &Path) -> Option<Peak> {
  let (claim, mut held, mut machine) = (File::open(folder.join("claim")).ok()?, [0; 8], [0; 8]);
  claim.read_exact_at(&mut held, PEAK).and_then(|()| claim.read_exact_at(&mut machine, PEAK + 8)).ok()?;
  (held != [0; 8]).then(|| Peak { held: gb(u64::from_le_bytes(held)), machine: gb(u64::from_le_bytes(machine)) })
}

pub(crate) fn stop(folder: &Path) -> io::Result<()> {
  // The loop of a session calls this, so it waits for no disk: the log holds each stop, and a loss of power ends the command too.
  there(open(folder, "stop")).map(drop)
}

pub(crate) fn hold(folder: &Path, on: bool) -> io::Result<()> {
  let mark = folder.with_added_extension("held");
  if on { File::create(mark).map(drop) } else { there(fs::remove_file(mark)).map(drop) }
}

pub(crate) fn halts(folder: &Path) -> bool { folder.with_added_extension("held").exists() && !folder.join("stop").exists() }

pub(crate) fn settle(folder: &Path) {
  if let Some(leader) = named(folder, GROUP).filter(|one| !one.replaced()) {
    Kin::settle(folder, leader, || halts(folder));
  }
}

/// Lets go on what a look halted that a kill met there: each by its number and birth, since one that left its parent may bear no other sign.
/// What its person halted himself stays so.
pub(crate) fn goes_on(folder: &Path) {
  let Ok(rows) = fs::read(folder.join(STILL)) else { return };
  rows.chunks(12).filter_map(Leader::told).filter(|one| one.signed()).for_each(|one| kill_process(one.id, Signal::CONT).unwrap_or_default());
  settle(folder);
}

/// What another thread cleared meanwhile is gone, as asked.
pub(crate) fn clear(folder: &Path) -> io::Result<()> { there(cleared(folder)).map(|_| ()) }

fn cleared(folder: &Path) -> io::Result<()> {
  // Several threads can clear one folder. Under its own name it is whole until it is gone, so none makes a lock anew in what is half gone.
  let gone = folder.with_extension("gone");
  if folder != gone {
    // The lock is held until that name is gone, so no supervisor begins in it meanwhile.
    let lock = held(&folder.join("lock"))?;
    if lock.is_none() || left(folder)?.is_some() {
      return Ok(());
    }
    fs::rename(folder, &gone)?;
  }
  fs::remove_dir_all(gone)
}

pub(crate) fn stop_all(jobs: &Path, supervisor: Supervisor<'_>) -> io::Result<()> {
  let Some(all) = there(fs::read_dir(jobs))? else { return Ok(()) };
  let mut folders = all.map(|one| one.map(|one| one.path())).collect::<io::Result<Vec<_>>>()?;
  // One that a kill left half made never ran, and one that it left half gone is over.
  folders.retain(|one| one.join("job.json").exists() && one.extension().is_none());
  // All are asked before one is waited for. One that cannot be stopped runs on, so nobody waits for it here.
  let asked: Vec<_> = folders.into_iter().map(|folder| (stop(&folder), folder)).collect();
  let mut got = Ok(());
  for (asked, folder) in asked {
    let end = asked.and_then(|()| run(&folder, supervisor));
    got = got.and(end.map(drop).map_err(|why| io::Error::new(why.kind(), format!("{}: {why}", folder.display()))));
  }
  got
}

/// Waits for the end of a job. When its supervisor was killed, the next one goes on.
pub(crate) fn run(folder: &Path, supervisor: Supervisor<'_>) -> io::Result<End> {
  for _ in 0..SUPERVISORS {
    if let Some(end) = roomy(|| waited(folder, supervisor))? {
      return Ok(end);
    }
  }
  let said = output(&folder.join("supervisor")).text;
  Err(io::Error::other(format!("{SUPERVISORS} supervisors of it ended before it did, so a part of it may still run\n{said}")))
}

/// Starts a supervisor, unless one runs or the job is over, and waits until none runs. It gives nothing when that one was killed.
fn waited(folder: &Path, supervisor: Supervisor<'_>) -> io::Result<Option<End>> {
  let (mut own, lock) = (None, held(&folder.join("lock"))?);
  // Whoever halted the one that runs, nobody else would ever let it go on.
  if lock.is_none() && let Some(one) = named(folder, SUPERVISOR) {
    kill_process(one.id, Signal::CONT).unwrap_or_default();
  }
  if let Some(lock) = lock && !folder.join("end").exists() {
    // One that never began needs no program for its end.
    if folder.join("stop").exists() && !folder.join("claim").exists() {
      return Ok(Some(End { how: How::Stopped, left: false, code: 0.into() }));
    }
    let (log, program) = (open(folder, "supervisor")?, supervisor().map_err(|why| io::Error::new(io::ErrorKind::NotFound, why.0))?);
    // It gets the lock as its stdin, so no moment exists at which nobody holds it.
    own = Some(process::Command::new(&program).arg("keep").arg(folder).stdin(lock).stdout(process::Stdio::null()).stderr(log).spawn().map_err(|why| io::Error::new(why.kind(), format!("{} did not start: {why}", program.display())))?);
  }
  open(folder, "lock")?.lock()?;
  if let Some(mut own) = own {
    own.wait()?;
  }
  let Some(bytes) = there(fs::read(folder.join("end")))? else { return Ok(None) };
  Ok(Some(*puns::from_bytes::<End>(&bytes).map_err(|why| io::Error::other(format!("the file end: {why:?}")))?))
}
