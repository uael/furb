//! The folder of a job, for those who start it, wait for it and stop it. These files stand beside the ones of the contract:
//!
//! | File | What it says |
//! |---|---|
//! | `job.json` | The `Spec` |
//! | `lock` | Whoever holds its lock is the supervisor, so a free lock says that none lives |
//! | `claim` | A supervisor began: its id, then that of the command and its birth, and which file it is. A folder without this file never ran anything |
//! | `alive` | Each process of the command holds its lock, unless it closed what it inherited. So one that is held says that a part of it runs |
//! | `stop` | The job must end. It is empty |
//! | `supervisor` | What a supervisor wrote to stderr |
//! | `end` | An `End`: the job is over. A free `lock` with no `end` says that the supervisor was killed |
//!
//! Beside the folder a file with the name of the job and `.held` says that somebody paused it: its processes are halted, and its time stands still. It can
//! stand there before the folder does.

use crate::{files::there, held, job::{End, Peak, Supervisor, Spec, output::output, processes::{Kin, Leader, gb}}};
use compio::runtime::spawn_blocking;
use rustix::process::test_kill_process_group;
use std::{fs::{self, File}, io::{self, Write as _}, os::unix::fs::FileExt as _, path::Path, process, sync::{Mutex, PoisonError}};

/// So many supervisors of one job may be killed before its end is given up.
const SUPERVISORS: u8 = 5;

/// Where a claim holds the id of the supervisor, that of the command, which leads the process group of all that it starts, and the birth of the command.
pub(crate) const SUPERVISOR: u64 = 0;
pub(crate) const GROUP: u64 = 4;
pub(crate) const BORN: u64 = 8;
/// The most memory that the command held, and that of the machine, 8 bytes each. They are 0 until that is much.
pub(crate) const PEAK: u64 = 16;
/// The number of the file itself on its disk, which no copy has.
pub(crate) const OWN: u64 = 32;

/// What still runs of a command that ended, in its group or elsewhere, each by its name and number. It is an empty text while that is not sure.
pub(crate) fn left(folder: &Path) -> io::Result<Option<String>> {
  let group = File::open(folder.join("claim")).ok().and_then(|claim| Leader::read(&claim, GROUP));
  let kin = group.and_then(|one| Kin::left(folder, one));
  // The system gives the number to nobody else while the group has a member, so another process with it says that none is left.
  let runs = group.is_some_and(|one| one.lives() || test_kill_process_group(one.id).is_ok() && !one.replaced()) || held(&folder.join("alive"))?.is_none();
  Ok(if runs && kin.as_deref().is_none_or(str::is_empty) { Some("one that hides its name".to_owned()) } else { kin })
}

pub(crate) fn open(folder: &Path, name: &str) -> io::Result<File> {
  fs::OpenOptions::new().append(true).create(true).open(folder.join(name))
}

static MAKES: Mutex<()> = Mutex::new(());

pub(crate) fn make(folder: &Path, spec: &Spec, files: &[(&str, &[u8])]) -> io::Result<()> {
  // One at a time: 300 threads that did this at once made each open of the whole process wait, that of its loop too, for 20 s.
  let _one = MAKES.lock().unwrap_or_else(PoisonError::into_inner);
  // A stop can make it in the moment in which it begins, and the first of them holds.
  if folder.exists() {
    return Ok(());
  }
  let new = folder.with_added_extension("new");
  if new.exists() {
    fs::remove_dir_all(&new)?;
  }
  fs::create_dir(&new)?;
  let spec = serde_json::to_vec(spec)?;
  for (name, text) in files.iter().copied().chain([("job.json", spec.as_slice())]) {
    fs::OpenOptions::new().write(true).create_new(true).open(new.join(name))?.write_all(text)?;
  }
  fs::rename(new, folder)
}

pub(crate) async fn run(folder: &Path, supervisor: &Supervisor) -> Result<End, String> {
  let (place, supervisor) = (folder.to_path_buf(), supervisor.clone());
  spawn_blocking(move || ended(&place, &supervisor).map_err(|why| format!("{}: {why}", place.display()))).await.map_err(|why| format!("{why:?}"))?
}

pub(crate) fn peak(folder: &Path) -> Option<Peak> {
  let (claim, mut held, mut machine) = (File::open(folder.join("claim")).ok()?, [0; 8], [0; 8]);
  claim.read_exact_at(&mut held, PEAK).and_then(|()| claim.read_exact_at(&mut machine, PEAK + 8)).ok()?;
  (held != [0; 8]).then(|| Peak { held: gb(u64::from_le_bytes(held)), machine: gb(u64::from_le_bytes(machine)) })
}

/// Whether a job stands there. A removal takes this file first, so what a kill left of one is none.
fn stands(folder: &Path) -> bool { folder.join("job.json").exists() }

pub(crate) fn program(folder: &Path) -> io::Result<Option<Vec<String>>> {
  let Some(spec) = there(fs::read(folder.join("job.json")))? else { return Ok(None) };
  Ok(Some(serde_json::from_slice::<Spec>(&spec)?.program))
}

pub(crate) fn stop(folder: &Path) -> io::Result<()> {
  if !stands(folder) || folder.join("end").exists() {
    return Ok(());
  }
  // The loop of a session calls this, so it waits for no disk: the log holds each stop, and a loss of power ends the command too.
  there(open(folder, "stop")).map(drop)
}

pub(crate) fn hold(folder: &Path, on: bool) -> io::Result<()> {
  let mark = folder.with_added_extension("held");
  if on { File::create(mark).map(drop) } else { there(fs::remove_file(mark)).map(drop) }
}

pub(crate) fn halts(folder: &Path) -> bool { folder.with_added_extension("held").exists() && !folder.join("stop").exists() }

pub(crate) fn settle(folder: &Path) {
  if let Some(leader) = File::open(folder.join("claim")).ok().and_then(|claim| Leader::read(&claim, GROUP)).filter(|one| one.lives()) {
    Kin::settle(folder, leader, || halts(folder));
  }
}

/// What another thread cleared meanwhile is gone, as asked.
pub(crate) fn clear(folder: &Path) -> io::Result<()> { there(cleared(folder)).map(|_| ()) }

fn cleared(folder: &Path) -> io::Result<()> {
  // Several threads can clear one folder. Under its own name it is whole until it is gone, so none of them makes a lock anew in what is half gone.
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

pub(crate) fn stop_all(jobs: &Path, supervisor: &Supervisor) -> io::Result<()> {
  if !jobs.exists() {
    return Ok(());
  }
  let at = |folder: &Path, why: &io::Error| io::Error::new(why.kind(), format!("{}: {why}", folder.display()));
  let mut folders = fs::read_dir(jobs)?.map(|one| one.map(|one| one.path())).collect::<io::Result<Vec<_>>>()?;
  // One that a kill left half made never ran, and one that it left half gone is over.
  folders.retain(|one| stands(one) && one.extension().is_none());
  let (mut asked, mut got) = (Vec::with_capacity(folders.len()), Ok(()));
  for folder in folders {
    match stop(&folder) {
      Ok(()) => asked.push(folder),
      // It runs on, so nobody waits for it here.
      Err(why) => got = got.and(Err(at(&folder, &why))),
    }
  }
  for folder in asked {
    got = got.and(ended(&folder, supervisor).map(drop).map_err(|why| at(&folder, &why)));
  }
  got
}

/// Waits for the end of a job. When its supervisor was killed, the next one goes on.
fn ended(folder: &Path, supervisor: &Supervisor) -> io::Result<End> {
  for _ in 0..SUPERVISORS {
    if let Some(end) = waited(folder, supervisor)? {
      return Ok(end);
    }
  }
  let said = output(&folder.join("supervisor")).text;
  Err(io::Error::other(format!("{SUPERVISORS} supervisors of it ended before it did, so a part of it may still run\n{said}")))
}

/// Starts a supervisor, unless one runs or the job is over, and waits until none runs. It gives nothing when that one was killed.
fn waited(folder: &Path, supervisor: &Supervisor) -> io::Result<Option<End>> {
  let mut own = None;
  if let Some(lock) = held(&folder.join("lock"))? && !folder.join("end").exists() {
    let log = open(folder, "supervisor")?;
    // It gets the lock as its stdin, so no moment exists at which nobody holds it.
    own = Some(process::Command::new(&supervisor.0).arg("keep").arg(folder).stdin(lock).stdout(process::Stdio::null()).stderr(log).spawn().map_err(|why| io::Error::new(why.kind(), format!("{} did not start: {why}", supervisor.0.display())))?);
  }
  open(folder, "lock")?.lock()?;
  if let Some(mut own) = own {
    own.wait()?;
  }
  let Some(bytes) = there(fs::read(folder.join("end")))? else { return Ok(None) };
  Ok(Some(*puns::from_bytes::<End>(&bytes).map_err(|why| io::Error::other(format!("the file end: {why:?}")))?))
}

#[cfg(test)]
#[expect(clippy::unwrap_used, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::make;
  use crate::job::Spec;
  use std::{env, fs, path::Path, process, thread};

  #[test]
  fn a_job_that_several_make_at_once_stands_for_each_of_them() {
    let own = env::temp_dir().join(format!("furb-makes-{}", process::id()));
    let makes = |folder: &Path| make(folder, &Spec { cwd: own.clone(), ..Spec::default() }, &[]);
    fs::create_dir_all(&own).unwrap();
    for n in 0..50 {
      let folder = own.join(format!("bash{n}"));
      thread::scope(|all| (0..8).map(|_| all.spawn(|| makes(&folder))).collect::<Vec<_>>().into_iter().for_each(|one| one.join().unwrap().unwrap()));
      assert!(folder.join("job.json").exists());
    }
    fs::remove_dir_all(&own).unwrap();
    assert!(makes(&own.join("bash50")).is_err() && !own.exists(), "what a person removed comes back by no job");
  }
}
