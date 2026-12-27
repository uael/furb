//! The supervisor: the whole life of the process that runs one command and writes down how it ended.

use crate::{files::{replace, room, there}, goes_first, held, job::{End, How, Spec, folder::{BORN, GROUP, OWN, PEAK, SUPERVISOR, halts, left, open, settle}, processes::{Kin, Leader, MARK, Weight}, together::Together}};
use rustix::{io::{Errno, FdFlags, fcntl_setfd}, process::{Signal, kill_process_group, setsid}};
use std::{env, fs::{self, File}, io::{self, Write as _}, os::unix::{fs::{FileExt as _, MetadataExt as _}, process::{CommandExt as _, ExitStatusExt as _}}};
use std::{path::Path, process::{self, Child, Command, Stdio}, sync::mpsc::{self, Receiver, RecvTimeoutError}, thread::{self, JoinHandle, sleep}, time::{Duration, Instant}};

/// What a command gets to end itself after it was told to.
const GRACE: Duration = Duration::from_secs(2);
/// How often a supervisor looks whether a command lives that is no child of its own.
const LOOK: Duration = Duration::from_millis(50);
/// So many of these looks a command gets that seems to leave something behind, and so many times KILL.
const SETTLES: u8 = 24;
/// How often it looks at the folder of its job and at what the command wrote there.
const WATCH: Duration = Duration::from_millis(250);
/// Less memory than this is not written down, so most commands cost the disk nothing.
const NOTED: u64 = 1 << 28;
/// More than this no command may write to its output.
const MOST: u64 = 1 << 30;
/// With less room than this on the disk, a command that wrote more than `KEPT` is what fills it.
const ROOM: u64 = 128 << 20;
const KEPT: u64 = 16 << 20;
/// What Linux ends first when it has no memory left, from 0 to 1000: a process of a command, and never furb or another program.
const FIRST: (&str, &str) = ("/proc/self/oom_score_adj", "500");

/// A claim that stands already is that of a supervisor that was killed, and an end that of one that left something running.
pub(crate) fn keep(folder: &Path) -> io::Result<()> {
  setsid()?;
  // On a full machine its look at the memory would come too late.
  goes_first();
  if folder.join("end").exists() {
    return stayed(folder);
  }
  let began = folder.join("claim").exists();
  let claim = fs::OpenOptions::new().read(true).write(true).create(true).truncate(false).open(folder.join("claim"))?;
  roomy(|| claim.write_all_at(&process::id().to_le_bytes(), SUPERVISOR))?;
  if !began {
    roomy(|| claim.write_all_at(&claim.metadata()?.ino().to_le_bytes(), OWN))?;
  }
  let spec: Spec = serde_json::from_slice(&fs::read(folder.join("job.json"))?)?;
  let (how, code) = if began {
    adopted(folder, &claim, &spec)?
  } else if folder.join("stop").exists() {
    (How::Stopped, 0)
  } else {
    started(folder, &claim, &spec)?
  };
  if how == How::Full {
    cut(folder)?;
  }
  let left = stays(folder)?;
  if let Some(names) = left.as_ref().filter(|names| !spec.apart && !names.is_empty()) {
    told(folder, &spec, &format!("[A part of it still runs after its end: {names}]"))?;
  }
  if how == How::Late && let Some(limit) = spec.timeout {
    told(folder, &spec, &format!("[ended after {limit} s, its timeout]"))?;
  }
  // The folder can have moved away, and then nobody waits for the end.
  if gone(folder, &claim)? {
    return Ok(());
  }
  roomy(|| replace(&folder.join("end"), puns::as_bytes(&End { how, left: left.is_some(), code: code.into() })))?;
  if left.is_some() {
    // Whoever waits for the end waits for this process and its lock, so another one stays with what is left, and takes no lock.
    Command::new(env::current_exe()?).arg("keep").arg(folder).stdin(Stdio::null()).stdout(Stdio::null()).spawn()?;
  }
  Ok(())
}

/// Hold what a command left behind to the same bounds of memory and output, until none of it runs or the folder is gone.
fn stayed(folder: &Path) -> io::Result<()> {
  let claim = File::open(folder.join("claim"))?;
  let spec: Spec = serde_json::from_slice(&fs::read(folder.join("job.json"))?)?;
  let leader = Leader::read(&claim, GROUP);
  let (place, own) = (folder.to_owned(), claim.try_clone()?);
  let over = ends(move || {
    while !gone(&place, &own)? && left(&place)?.is_some() {
      sleep(GRACE);
    }
    Ok(())
  });
  let mut full = false;
  loop {
    match due(folder, &claim, (&spec, None), leader, &over)?.0 {
      How::Stopped | How::Ended => return Ok(()),
      How::Full => {
        for _ in 0..SETTLES {
          if !signalled(leader, Signal::KILL)? {
            break;
          }
          sleep(LOOK);
        }
        cut(folder)?;
        if !full {
          told(folder, &spec, "[what it left running was ended, since it wrote more than 1 GB or left the disk with no room]")?;
        }
        full = true;
      }
      // What was too much is ended and told by now.
      How::Memory | How::Late | How::Failed | How::Lost => {}
    }
    sleep(GRACE);
  }
}

/// Leave the beginning alone of what filled the disk.
fn cut(folder: &Path) -> io::Result<()> {
  for path in ["out", "err"].map(|name| folder.join(name)) {
    if fs::metadata(&path).is_ok_and(|one| one.len() > KEPT) {
      fs::OpenOptions::new().write(true).open(&path)?.set_len(KEPT)?;
    }
  }
  Ok(())
}

/// Say why it was ended, as the last line of what it wrote. Once the command itself is over nobody reads that, so [`Spec::tells`] says it.
fn told(folder: &Path, spec: &Spec, why: &str) -> io::Result<()> {
  let to = open(folder, if spec.apart { "err" } else { "out" })?;
  roomy(|| (&to).write_all(format!("\n{why}\n").as_bytes()))?;
  if folder.join("end").exists() && !spec.tells.is_empty() {
    let words = format!("What {} left running: {why}", folder.file_name().unwrap_or_default().display());
    Command::new(env::current_exe()?).args(&spec.tells).arg(words).envs(spec.env.iter().map(|(k, v)| (k, v))).stdin(Stdio::null()).stdout(Stdio::null()).spawn()?;
  }
  Ok(())
}

/// Do it once the disk has room for it.
fn roomy(work: impl Fn() -> io::Result<()>) -> io::Result<()> {
  loop {
    match work() {
      Err(why) if why.kind() == io::ErrorKind::StorageFull => sleep(GRACE),
      got => return got,
    }
  }
}

/// Whether the folder of the job no longer holds the claim of this supervisor.
fn gone(folder: &Path, claim: &File) -> io::Result<bool> {
  let own = claim.metadata()?;
  Ok(fs::metadata(folder.join("claim")).map_or(true, |now| (now.dev(), now.ino()) != (own.dev(), own.ino())))
}

/// Run the command to its end.
fn started(folder: &Path, claim: &File, spec: &Spec) -> io::Result<(How, i32)> {
  let out = open(folder, "out")?;
  let mut child = match spawned(folder, spec, &out, claim.try_clone()?) {
    Ok(child) => child,
    Err(why) => {
      // The system says of neither the program nor the folder which of them is missing.
      let program = spec.program.first().map_or("", String::as_str);
      let why = if !spec.cwd.is_dir() {
        format!("the folder in which it works is gone: {}. Make it again, or take another one\n", spec.cwd.display())
      } else if why.kind() == io::ErrorKind::NotFound {
        format!("{program} is not on this machine, or not in the PATH of your shell. Install it\n")
      } else {
        format!("{program}: {why}\n")
      };
      let said = if spec.apart { open(folder, "err")? } else { out };
      roomy(|| (&said).write_all(why.as_bytes()))?;
      return Ok((How::Failed, 127));
    }
  };
  let leader = known(claim)?;
  // Who paused it before the claim named it could halt nobody.
  if halts(folder) {
    settle(folder);
  }
  let (how, status) = bounded(folder, claim, (spec, spec.timeout), leader, &ends(move || child.wait()))?;
  Ok((how, status.map_or(0, |one| one.code().unwrap_or_else(|| 128 + one.signal().unwrap_or(0)))))
}

/// Bring a command to its end whose supervisor was killed.
fn adopted(folder: &Path, claim: &File, spec: &Spec) -> io::Result<(How, i32)> {
  let alive = folder.join("alive");
  // After a restart of the machine a number with no birth can be a stranger's, so it counts only while something of the command lives.
  if Leader::read(claim, GROUP).is_some_and(|one| one.born == 0) && held(&alive)?.is_some() {
    claim.set_len(GROUP)?;
  }
  let leader = known(claim)?;
  let ran = fs::metadata(&alive).and_then(|one| one.modified()).map_or(0.0, |at| at.elapsed().unwrap_or_default().as_secs_f64());
  let over = ends(move || {
    // A command can close what it inherited, so a free `alive` says nothing of one whose number is known.
    while leader.map_or_else(|| held(&alive).map(|free| free.is_none()), |leader| Ok(leader.lives()))? {
      sleep(LOOK);
    }
    Ok(())
  });
  let (how, _) = bounded(folder, claim, (spec, spec.timeout.map(|most| most - ran)), leader, &over)?;
  Ok((if how == How::Ended { How::Lost } else { how }, 0))
}

/// What still runs of a command that just ended, as [`left`] says it.
fn stays(folder: &Path) -> io::Result<Option<String>> {
  // macOS can tell its end before a process frees its locks, and one that got KILL still stands in its group for a moment. What
  // hides its variables counts for a second.
  for _ in 0..SETTLES {
    if left(folder)?.is_none() {
      return Ok(None);
    }
    sleep(LOOK);
  }
  left(folder)
}

/// The command by its number and its birth. Who finds no birth beside the number, after a kill, writes that of now.
fn known(claim: &File) -> io::Result<Option<Leader>> {
  let Some(Leader { id, born: 0 }) = Leader::read(claim, GROUP) else { return Ok(Leader::read(claim, GROUP)) };
  let leader = Leader::of(id);
  roomy(|| claim.write_all_at(&leader.born.to_le_bytes(), BORN))?;
  Ok(Some(leader))
}

/// The most memory that the claim names, and the thread that writes it there.
struct Noted {
  most: u64,
  writes: Option<JoinHandle<()>>,
}

impl Noted {
  /// Write what the command holds once it is a tenth more than what stands, so it is known after the machine went down. A machine that is
  /// short of memory can take seconds for it, and the next look at the memory must not wait for that. What fails is lost with no harm.
  fn note(&mut self, claim: &File, weight: &Weight) -> io::Result<()> {
    if weight.sum <= self.most || self.writes.as_ref().is_some_and(|one| !one.is_finished()) {
      return Ok(());
    }
    self.most = weight.sum.saturating_add(weight.sum / 10);
    let (claim, words) = (claim.try_clone()?, [weight.sum.to_le_bytes(), weight.all.to_le_bytes()].concat());
    self.writes = Some(thread::spawn(move || drop(claim.write_all_at(&words, PEAK).and_then(|()| claim.sync_data()))));
    Ok(())
  }
}

/// Hears from a thread of its own what this wait gives at its end.
fn ends<T: Send + 'static>(wait: impl FnOnce() -> io::Result<T> + Send + 'static) -> Receiver<io::Result<T>> {
  let (says, hears) = mpsc::channel();
  thread::spawn(move || {
    goes_first();
    drop(says.send(wait()));
  });
  hears
}

/// Waits for the end of a command, which gives what `over` said, or for a reason to end it. Its time stands still while it is paused.
fn due<T>(folder: &Path, claim: &File, (spec, limit): (&Spec, Option<f64>), leader: Option<Leader>, over: &Receiver<io::Result<T>>) -> io::Result<(How, Option<T>)> {
  let (mut kin, mut noted) = (Kin::of(folder), Noted { most: NOTED, writes: None });
  let (mut rest, mut last) = (Duration::from_secs_f64(limit.unwrap_or(1e9).clamp(0.0, 1e9)), Instant::now());
  // What it holds and what stands in its folder have a time each: the first can be due fifty times a second.
  let (mut all, mut next, mut watch) = (None, last, last);
  loop {
    let look = if leader.is_some() { next.min(watch) } else { watch };
    match over.recv_timeout(look.saturating_duration_since(Instant::now())) {
      Ok(end) => return Ok((How::Ended, Some(end?))),
      Err(RecvTimeoutError::Timeout) => {}
      Err(RecvTimeoutError::Disconnected) => return Err(io::Error::other("the wait for its end broke")),
    }
    if let Some(leader) = leader && next <= Instant::now() {
      let began = Instant::now();
      let Some(weight) = kin.weigh(leader) else { return Err(io::Error::other("the system does not tell its memory")) };
      if let Some((path, _)) = &spec.together && all.is_none() {
        all = Together::open(path).ok();
      }
      let others = all.as_mut().and_then(|all| all.says(weight.sum).ok()).zip(spec.together.as_ref()).map(|(others, (_, share))| (*share, others));
      match weight.fits(spec.memory, others) {
        // One look that takes long, as at many pages, is no reason to do nothing else.
        Ok(wait) => next = began + Duration::from_secs_f64(wait).max(began.elapsed() * 2),
        Err(why) => {
          // What it holds counts no more from here on: else one that was lighter a moment ago takes it for one that stays, and ends too.
          let _untold = all.map(|mut all| all.says(0));
          let why = kin.end(leader, &weight, &why);
          told(folder, spec, &why)?;
          return Ok((How::Memory, None));
        }
      }
      noted.note(claim, &weight)?;
    }
    if watch <= Instant::now() {
      if folder.join("stop").exists() || gone(folder, claim)? {
        return Ok((How::Stopped, None));
      }
      let wrote: u64 = ["out", "err"].iter().filter_map(|name| fs::metadata(folder.join(name)).ok()).map(|one| one.len()).sum();
      if wrote > MOST || wrote > KEPT && room(folder)? < ROOM {
        return Ok((How::Full, None));
      }
      let went = last.elapsed();
      last += went;
      if halts(folder) {
        // Its beginning moves on by as much, so another supervisor counts none of it either.
        let alive = File::open(folder.join("alive"))?;
        alive.set_modified(alive.metadata()?.modified()? + went)?;
      } else {
        rest = rest.saturating_sub(went);
        if rest.is_zero() {
          return Ok((How::Late, None));
        }
      }
      watch = last + WATCH.min(rest);
    }
  }
}

/// Wait for the end of a command, and bring it about once it is due. One that nobody can end gives nothing beside the reason.
fn bounded<T>(folder: &Path, claim: &File, bounds: (&Spec, Option<f64>), leader: Option<Leader>, over: &Receiver<io::Result<T>>) -> io::Result<(How, Option<T>)> {
  let (how, end) = due(folder, claim, bounds, leader, over)?;
  if end.is_some() {
    return Ok((how, end));
  }
  signalled(leader, Signal::TERM)?;
  // One that is paused hears it as it goes on.
  signalled(leader, Signal::CONT)?;
  let mut got = over.recv_timeout(GRACE).ok();
  // On macOS a process born at that moment gets no signal, so the group gets KILL until nobody in it can. One of another user never does.
  for _ in 0..SETTLES {
    let met = signalled(leader, Signal::KILL)?;
    if got.is_none() {
      got = over.recv_timeout(GRACE).ok();
    } else if met {
      sleep(LOOK);
    } else {
      break;
    }
  }
  Ok((how, got.transpose()?))
}

/// Signal what lives of a command, and say whether anything got it.
fn signalled(leader: Option<Leader>, signal: Signal) -> io::Result<bool> {
  match leader.filter(|one| !one.replaced()).map_or(Err(Errno::SRCH), |one| kill_process_group(one.id, signal)) {
    Ok(()) => Ok(true),
    Err(Errno::SRCH | Errno::PERM) => Ok(false),
    Err(why) => Err(why.into()),
  }
}

/// Starts the command. It writes its own id into the claim before its program begins, so no kill leaves a command that nobody can find.
fn spawned(folder: &Path, spec: &Spec, out: &File, claim: File) -> io::Result<Child> {
  let [program, words @ ..] = spec.program.as_slice() else { return Err(io::Error::other("no program is named")) };
  let mut command = Command::new(program);
  command.args(words).current_dir(&spec.cwd).envs(spec.env.iter().map(|(k, v)| (k, v))).env(MARK, folder).process_group(0);
  let said = if spec.apart { open(folder, "err")? } else { out.try_clone()? };
  let given = there(File::open(folder.join("stdin")))?.map_or_else(Stdio::null, Into::into);
  command.stdin(given).stdout(out.try_clone()?).stderr(said);
  let own = move || claim.write_all_at(&process::id().to_le_bytes(), GROUP).map(|()| drop(fs::write(FIRST.0, FIRST.1)));
  #[expect(unsafe_code, reason = "no safe call does anything between the birth of a process and its program")]
  // SAFETY: it asks for its id and writes some bytes into two files, by system calls alone that take no lock and no memory.
  unsafe { command.pre_exec(own) };
  // The command alone holds this lock from now on, with each process that it starts and that closes nothing.
  let alive = open(folder, "alive")?;
  alive.lock()?;
  fcntl_setfd(&alive, FdFlags::empty())?;
  command.spawn()
}
