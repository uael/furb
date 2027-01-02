//! What agents leave on the disk has a bound, and goes by itself.

use crate::{note, pool::held, site::{Info, Site}, stand::Stand};
use furb_log::row_of;
use furb_machine::{At as _, Result, files::{replace, there}, job};
use std::{collections::BTreeMap, ffi::OsStr, fs, os::unix::fs::MetadataExt as _, path::{Path, PathBuf}, time::{Duration, SystemTime}};

/// So many ended calls of a session keep their whole output, the newest first.
const CALLS: usize = 64;
/// All but the last of them share so many bytes.
const LAST: usize = 4;
const BYTES: u64 = 256 << 20;
/// So many memories from which an agent begins stay, one for each choice of kits with their settings: 20 MB each, made in a second.
const STARTS: usize = 16;
const DAY: Duration = Duration::from_hours(24);
/// What nobody used for so long goes, a day after its agent heard of it. Of what holds a GB or more he hears at once, and it goes sooner.
const UNUSED: Duration = Duration::from_hours(7 * 24);
/// What an agent keeps is weighed again after so long, which is less than the hour between two looks.
const WALKED: Duration = Duration::from_mins(50);
const LARGE: Duration = Duration::from_hours(3 * 24);

/// All that lies in a folder, and nothing for one that is not there.
pub(crate) fn inside(folder: &Path) -> Vec<PathBuf> { fs::read_dir(folder).into_iter().flatten().flatten().map(|one| one.path()).collect() }

/// What a path takes on the disk with all below it, and its last use. A look into a folder is no use, a change of what lies there is one.
fn weighs(path: &Path) -> (u64, SystemTime) {
  let Ok(own) = fs::symlink_metadata(path) else { return (0, SystemTime::UNIX_EPOCH) };
  let below = if own.is_dir() { inside(path) } else { Vec::new() };
  sums(&own, below.iter().map(|one| weighs(one)))
}

fn sums(own: &fs::Metadata, below: impl Iterator<Item = (u64, SystemTime)>) -> (u64, SystemTime) {
  let read = own.accessed().ok().filter(|_| !own.is_dir());
  let last = own.modified().into_iter().chain(read).max().unwrap_or(SystemTime::UNIX_EPOCH);
  below.fold((own.blocks() * 512, last), |(bytes, last), one| (bytes + one.0, last.max(one.1)))
}

fn goes(path: &Path) -> Result<()> { there(if path.is_dir() && !path.is_symlink() { fs::remove_dir_all(path) } else { fs::remove_file(path) }).map(drop).at(path) }

/// Takes away what a session has no use for, and names what goes tomorrow. Of one that is away its saved memory goes, and after a day all but
/// its log, which brings all back.
pub(crate) fn session(site: &Site, info: &Info, stand: &Stand, away: Option<f64>) -> Result<Vec<String>> {
  let (own, over) = (site.folder(&info.id), away.is_some_and(|since| since > DAY.as_secs_f64()));
  let past = |call: Option<&OsStr>| row_of(call?.to_str()?).filter(|row| *row <= stand.row && !stand.open.contains_key(row));
  // One that a kill left half gone stands there by its last name.
  let mut jobs: Vec<(i64, PathBuf)> = inside(&own.join("jobs")).into_iter().filter(|path| path.is_dir()).filter_map(|path| Some((past(path.file_stem())?, path))).collect();
  jobs.sort_by(|one, other| other.cmp(one));
  let mut bytes = 0;
  for (n, (_, job)) in jobs.iter().enumerate() {
    // What the log holds as ended runs no longer, also where a kill cut its stop. The program of a reply lives on, to keep its past warm.
    if job.file_name().is_some_and(|name| name.to_string_lossy().starts_with("bash")) {
      job::stop(job).at(job)?;
    }
    bytes += weighs(job).0;
    if over || n >= CALLS || n >= LAST && bytes > BYTES {
      // A stop waits for this lock, so it is held for one folder and not for all.
      let _alone = held(&site.jobs);
      job::hold(job, false).and_then(|()| job::clear(job)).at(job)?;
    }
  }
  // What a write noted is of no use once its agent heard of it.
  inside(&own.join("writes")).iter().filter(|note| past(note.file_stem()).is_some()).try_for_each(|note| goes(note))?;
  if away.is_some() {
    goes(&own.join("heap"))?;
  }
  if over {
    site.fells(info)?;
    // An open helper can work in there.
    if !site.index().helps(&info.id)? {
      goes(&own.join("tmp"))?;
      goes(&own.join("going"))?;
    }
  }
  // To weigh a clone with its build takes seconds of the processor, and a daemon can start many times in an hour.
  let (list, now) = (own.join("going"), SystemTime::now());
  let walked = fs::metadata(&list).and_then(|list| list.modified()).is_ok_and(|at| now.duration_since(at).is_ok_and(|since| since < WALKED));
  if away.is_some() || walked || !own.join("tmp").is_dir() {
    return Ok(Vec::new());
  }
  let new = unused(&own, now)?;
  fs::File::options().append(true).create(true).open(&list).and_then(|list| list.set_modified(now)).at(&list)?;
  Ok(new)
}

/// Takes away what nobody used in the folder for what is temporary, once its agent knew it for a day, and gives the names to tell him now.
fn unused(own: &Path, now: SystemTime) -> Result<Vec<String>> {
  let list = own.join("going");
  let told: BTreeMap<String, SystemTime> = fs::read(&list).ok().and_then(|text| serde_json::from_slice(&text).ok()).unwrap_or_default();
  let (tmp, mut going) = (own.join("tmp"), BTreeMap::new());
  let since = |at: SystemTime| now.duration_since(at).unwrap_or_default();
  // Many keep all their work in one folder, so its large parts count in its place. A link leads out of here.
  let all = inside(&tmp).into_iter().flat_map(|path| {
    let Ok(its) = fs::symlink_metadata(&path) else { return Vec::new() };
    let parts: Vec<_> = if its.is_dir() { inside(&path).into_iter().map(|part| (weighs(&part), part)).collect() } else { Vec::new() };
    let (large, small): (Vec<_>, Vec<_>) = parts.into_iter().partition(|part| part.0.0 >> 30 > 0);
    if large.is_empty() { vec![(sums(&its, small.into_iter().map(|part| part.0)), path)] } else { large }
  });
  for ((bytes, used), path) in all {
    let (name, size) = (path.strip_prefix(&tmp).unwrap_or(&path).to_string_lossy(), (bytes >> 30).checked_ilog2());
    // By another name each time it is four times as large, so he hears of it again.
    let name = size.map_or_else(|| name.to_string(), |size| format!("{name} (over {} GB)", 1 << (size & !1)));
    let over = |used| since(used) > size.map_or(UNUSED, |_| LARGE);
    if over(used) || size.is_some() {
      let at = told.get(&name).copied().unwrap_or(now);
      // To weigh all takes minutes, in which somebody can write here: so what goes is looked at once more at the last moment.
      if over(used) && since(at) >= DAY && over(weighs(&path).1) { goes(&path)?; } else { going.insert(name, at); }
    }
  }
  if going != told {
    replace(&list, &serde_json::to_vec(&going)?).at(&list)?;
  }
  Ok(going.into_keys().filter(|name| !told.contains_key(name)).collect())
}

/// Takes away what can be made again and nobody used for two weeks, and of the memories of a start all but the newest.
pub(crate) fn cache(folder: &Path, interpreter: &str) {
  let mut all: Vec<(SystemTime, PathBuf)> = inside(folder).into_iter().map(|path| (weighs(&path).1, path)).collect();
  all.sort_by(|one, other| other.cmp(one));
  let mut starts = 0;
  for (last, path) in all {
    let start = path.extension().is_some_and(|name| name == interpreter);
    starts += usize::from(start);
    if (start && starts > STARTS || last.elapsed().is_ok_and(|since| since > 2 * UNUSED)) && let Err(why) = goes(&path) {
      note(&format!("what is old in the cache could not be taken away: {why}"));
      break;
    }
  }
}

#[cfg(test)]
#[expect(clippy::unwrap_used, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::{DAY, LARGE, UNUSED, unused};
  use rustix::fs::{FallocateFlags, fallocate};
  use std::{env, fs, os::unix::fs::symlink, process, time::SystemTime};

  #[test]
  fn what_nobody_used_goes_a_day_after_its_agent_heard_so() {
    let own = env::temp_dir().join(format!("furb-tidy-{}", process::id()));
    fs::create_dir_all(own.join("tmp/old")).unwrap();
    fs::write(own.join("tmp/old/a"), "a").unwrap();
    fs::create_dir_all(own.join("tmp/empty")).unwrap();
    fs::create_dir_all(own.join("out")).unwrap();
    let large = fs::File::create(own.join("out/large")).unwrap();
    fallocate(&large, FallocateFlags::empty(), 0, 1 << 30).unwrap();
    symlink(own.join("out"), own.join("tmp/link")).unwrap();
    let now = SystemTime::now();
    assert_eq!(unused(&own, now).unwrap(), [""; 0], "somebody used them");
    fs::remove_dir(own.join("tmp/empty")).unwrap();
    let later = now + UNUSED + DAY;
    fs::write(own.join("tmp/new"), "b").unwrap();
    fs::File::options().write(true).open(own.join("tmp/new")).unwrap().set_modified(later).unwrap();
    assert_eq!(unused(&own, later).unwrap(), ["link", "old"]);
    assert_eq!(unused(&own, later + DAY / 2).unwrap(), [""; 0], "he heard it once");
    assert!(own.join("tmp/old/a").exists());
    assert_eq!(unused(&own, later + DAY).unwrap(), [""; 0]);
    assert!(!own.join("tmp/old").exists() && own.join("tmp/new").exists());
    assert!(!own.join("tmp/link").is_symlink() && own.join("out/large").exists(), "what a link leads to stays");
    fs::create_dir(own.join("tmp/work")).unwrap();
    fs::rename(own.join("tmp/new"), own.join("tmp/work/new")).unwrap();
    fs::rename(own.join("out/large"), own.join("tmp/work/large")).unwrap();
    for (size, name) in [(1, "work/large (over 1 GB)"), (4, "work/large (over 4 GB)")] {
      fallocate(&large, FallocateFlags::empty(), 0, size << 30).unwrap();
      large.set_modified(later).unwrap();
      assert_eq!(unused(&own, later).unwrap(), [name], "he hears at once of what is large, and again");
    }
    assert_eq!(unused(&own, later + LARGE).unwrap(), [""; 0]);
    assert!(own.join("tmp/work/large").exists(), "it goes before its time");
    unused(&own, later + LARGE + DAY).unwrap();
    assert!(!own.join("tmp/work/large").exists() && own.join("tmp/work/new").exists());
    fs::remove_dir_all(own).unwrap();
  }
}
