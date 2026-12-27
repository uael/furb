//! The supervisor: the whole life of the process that runs one command and writes down how it ended.

use crate::{files::{replace, room, there}, goes_first, held, job::{End, How, Spec, folder::{BORN, GROUP, OWN, PEAK, SUPERVISOR, halts, left, open, settle}, processes::{Kin, Leader, MARK, Weight}, together::Together}};
use compio::{process::{Child, Command}, runtime::{JoinHandle, spawn_blocking}, time::{sleep, timeout}};
use futures_util::{FutureExt as _, select_biased};
use rustix::{io::{Errno, FdFlags, fcntl_setfd}, process::{Signal, kill_process_group, setsid}};
use std::{env, fs::{self, File}, io::{self, Write as _}, os::unix::{fs::{FileExt as _, MetadataExt as _}, process::ExitStatusExt as _}};
use std::{path::Path, pin::pin, process, time::{Duration, Instant}};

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
pub(crate) async fn keep(folder: &Path) -> io::Result<()> {
  setsid()?;
  // On a full machine its look at the memory would come too late.
  goes_first();
  if folder.join("end").exists() {
    return stayed(folder).await;
  }
  let began = folder.join("claim").exists();
  let claim = fs::OpenOptions::new().read(true).write(true).create(true).truncate(false).open(folder.join("claim"))?;
  roomy(|| claim.write_all_at(&process::id().to_le_bytes(), SUPERVISOR)).await?;
  if !began {
    roomy(|| claim.write_all_at(&claim.metadata()?.ino().to_le_bytes(), OWN)).await?;
  }
  let spec: Spec = serde_json::from_slice(&fs::read(folder.join("job.json"))?)?;
  let end = if began {
    adopted(folder, &claim, &spec).await?
  } else if folder.join("stop").exists() {
    End { how: How::Stopped, left: false, code: 0.into() }
  } else {
    started(folder, &claim, &spec).await?
  };
  if end.how == How::Late && let Some(limit) = spec.timeout {
    told(folder, &spec, &format!("[ended after {limit} s, its timeout]")).await?;
  }
  if end.how == How::Full {
    cut(folder)?;
  }
  // The folder can have moved away, and then nobody waits for the end.
  if gone(folder, &claim)? {
    return Ok(());
  }
  roomy(|| replace(&folder.join("end"), puns::as_bytes(&end))).await?;
  if end.left {
    // Whoever waits for the end waits for this process and its lock, so another one stays with what is left, and takes no lock.
    let own = env::current_exe()?;
    process::Command::new(own).arg("keep").arg(folder).stdin(process::Stdio::null()).stdout(process::Stdio::null()).spawn()?;
  }
  Ok(())
}

/// Hold what a command left behind to the same bounds of memory and output, until none of it runs or the folder is gone.
async fn stayed(folder: &Path) -> io::Result<()> {
  let claim = File::open(folder.join("claim"))?;
  let spec: Spec = serde_json::from_slice(&fs::read(folder.join("job.json"))?)?;
  let leader = Leader::read(&claim, GROUP);
  let over = async {
    while !gone(folder, &claim)? && left(folder)? {
      sleep(GRACE).await;
    }
    io::Result::Ok(())
  };
  let (mut over, mut full) = (pin!(over.fuse()), false);
  loop {
    let how = select_biased! {
      end = over => return end,
      how = due(folder, &claim, (&spec, None), leader).fuse() => how?,
    };
    match how {
      How::Stopped => return Ok(()),
      How::Full => {
        for _ in 0..SETTLES {
          if !signalled(leader, Signal::KILL)? {
            break;
          }
          sleep(LOOK).await;
        }
        cut(folder)?;
        if !full {
          told(folder, &spec, "[what it left running was ended, since it wrote more than 1 GB or left the disk with no room]").await?;
        }
        full = true;
      }
      // What was too much is ended and told by now.
      How::Memory | How::Ended | How::Late | How::Failed | How::Lost => {}
    }
    sleep(GRACE).await;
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

/// Say why it was ended, as the last line of what it wrote. Once the command itself is over nobody reads that any more, so [`Spec::tells`] says it.
async fn told(folder: &Path, spec: &Spec, why: &str) -> io::Result<()> {
  let to = open(folder, if spec.apart { "err" } else { "out" })?;
  roomy(|| (&to).write_all(format!("\n{why}\n").as_bytes())).await?;
  if folder.join("end").exists() && !spec.tells.is_empty() {
    let words = format!("What {} left running: {why}", folder.file_name().unwrap_or_default().display());
    process::Command::new(env::current_exe()?).args(&spec.tells).arg(words).envs(spec.env.iter().map(|(k, v)| (k, v))).stdin(process::Stdio::null()).stdout(process::Stdio::null()).spawn()?;
  }
  Ok(())
}

/// Do it once the disk has room for it.
async fn roomy(work: impl Fn() -> io::Result<()>) -> io::Result<()> {
  loop {
    match work() {
      Err(why) if why.kind() == io::ErrorKind::StorageFull => sleep(GRACE).await,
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
async fn started(folder: &Path, claim: &File, spec: &Spec) -> io::Result<End> {
  let out = open(folder, "out")?;
  let child = match spawned(folder, spec, &out, claim.try_clone()?) {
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
      roomy(|| (&said).write_all(why.as_bytes())).await?;
      return Ok(End { how: How::Failed, left: false, code: 127.into() });
    }
  };
  let leader = known(claim).await?;
  // Who paused it before the claim named it could halt nobody.
  if halts(folder) {
    settle(folder);
  }
  let (how, status) = bounded(leader, due(folder, claim, (spec, spec.timeout), leader), child.wait()).await?;
  Ok(End { how, left: stays(folder).await?, code: status.map_or(0, |one| one.code().unwrap_or_else(|| 128 + one.signal().unwrap_or(0))).into() })
}

/// Bring a command to its end whose supervisor was killed.
async fn adopted(folder: &Path, claim: &File, spec: &Spec) -> io::Result<End> {
  let alive = folder.join("alive");
  // After a restart of the machine a number with no birth can be that of a stranger, so it counts only while something of the command lives.
  if Leader::read(claim, GROUP).is_some_and(|one| one.born == 0) && held(&alive)?.is_some() {
    claim.set_len(GROUP)?;
  }
  let leader = known(claim).await?;
  let ran = fs::metadata(&alive).and_then(|one| one.modified()).map_or(0.0, |at| at.elapsed().unwrap_or_default().as_secs_f64());
  let (how, _) = bounded(leader, due(folder, claim, (spec, spec.timeout.map(|most| most - ran)), leader), async {
    // A command can close what it inherited, so a free `alive` says nothing of one whose number is known.
    while leader.map_or_else(|| held(&alive).map(|free| free.is_none()), |leader| Ok(leader.lives()))? {
      sleep(LOOK).await;
    }
    Ok(())
  }).await?;
  Ok(End { how: if how == How::Ended { How::Lost } else { how }, left: stays(folder).await?, code: 0.into() })
}

/// Whether something still runs of a command that just ended.
async fn stays(folder: &Path) -> io::Result<bool> {
  // macOS can tell the end of a process before it frees the locks of its files, and one that got KILL still stands in its group for a moment. What
  // hides its variables counts for a second.
  for _ in 0..SETTLES {
    if !left(folder)? {
      return Ok(false);
    }
    sleep(LOOK).await;
  }
  left(folder)
}

/// The command by its number and its birth. Who finds no birth beside the number, after a kill, writes that of now.
async fn known(claim: &File) -> io::Result<Option<Leader>> {
  let Some(Leader { id, born: 0 }) = Leader::read(claim, GROUP) else { return Ok(Leader::read(claim, GROUP)) };
  let leader = Leader::of(id);
  roomy(|| claim.write_all_at(&leader.born.to_le_bytes(), BORN)).await?;
  Ok(Some(leader))
}

/// The most memory that the claim names, and the thread that writes it there.
struct Noted {
  most: u64,
  writes: Option<JoinHandle<io::Result<()>>>,
}

impl Noted {
  /// Write down what the command holds once it is a tenth more than what stands, so that it is known after the machine went down. A machine that is
  /// short of memory can take seconds for it, and the next look at the memory must not wait for that. What fails is lost with no harm.
  fn note(&mut self, claim: &File, weight: &Weight) -> io::Result<()> {
    if weight.sum <= self.most {
      return Ok(());
    }
    if let Some(mut one) = self.writes.take() && (&mut one).now_or_never().is_none() {
      self.writes = Some(one);
      return Ok(());
    }
    self.most = weight.sum.saturating_add(weight.sum / 10);
    let (claim, words) = (claim.try_clone()?, [weight.sum.to_le_bytes(), weight.all.to_le_bytes()].concat());
    self.writes = Some(spawn_blocking(move || claim.write_all_at(&words, PEAK).and_then(|()| claim.sync_data())));
    Ok(())
  }
}

/// Ready once the command must end, with the reason. Its time stands still while it is paused.
async fn due(folder: &Path, claim: &File, (spec, limit): (&Spec, Option<f64>), leader: Option<Leader>) -> io::Result<How> {
  let (mut kin, mut noted) = (Kin::of(folder), Noted { most: NOTED, writes: None });
  let (mut rest, mut last) = (Duration::from_secs_f64(limit.unwrap_or(1e9).clamp(0.0, 1e9)), Instant::now());
  // What it holds and what stands in its folder have a time each: the first can be due fifty times a second.
  let (mut all, mut next, mut watch) = (None, last, last);
  loop {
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
          told(folder, spec, &why).await?;
          return Ok(How::Memory);
        }
      }
      noted.note(claim, &weight)?;
    }
    if watch <= Instant::now() {
      if folder.join("stop").exists() || gone(folder, claim)? {
        return Ok(How::Stopped);
      }
      let wrote: u64 = ["out", "err"].iter().filter_map(|name| fs::metadata(folder.join(name)).ok()).map(|one| one.len()).sum();
      if wrote > MOST || wrote > KEPT && room(folder)? < ROOM {
        return Ok(How::Full);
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
          return Ok(How::Late);
        }
      }
      watch = last + WATCH.min(rest);
    }
    let look = if leader.is_some() { next.min(watch) } else { watch };
    sleep(look.saturating_duration_since(Instant::now())).await;
  }
}

/// Wait for the end of a command, and bring it about once it is due. One that nobody can end gives nothing beside the reason.
async fn bounded<T>(
  leader: Option<Leader>, due: impl Future<Output = io::Result<How>>, wait: impl Future<Output = io::Result<T>>,
) -> io::Result<(How, Option<T>)> {
  let (mut wait, mut due) = (pin!(wait.fuse()), pin!(due.fuse()));
  let how = select_biased! {
    got = wait => return Ok((How::Ended, Some(got?))),
    how = due => how?,
  };
  signalled(leader, Signal::TERM)?;
  // One that is paused hears it as it goes on.
  signalled(leader, Signal::CONT)?;
  let mut got = timeout(GRACE, wait.as_mut()).await.ok();
  // On macOS a process that is born at that moment gets no signal, so the group gets KILL until nobody in it can. One of another user never does.
  for _ in 0..SETTLES {
    let met = signalled(leader, Signal::KILL)?;
    if got.is_none() {
      got = timeout(GRACE, wait.as_mut()).await.ok();
    } else if met {
      sleep(LOOK).await;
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
  let given = there(File::open(folder.join("stdin")))?.map_or_else(process::Stdio::null, Into::into);
  let Ok(_) = command.stdin(given);
  let Ok(_) = command.stdout(out.try_clone()?);
  let Ok(_) = command.stderr(said);
  let own = move || claim.write_all_at(&process::id().to_le_bytes(), GROUP);
  #[expect(unsafe_code, reason = "no safe call does anything between the birth of a process and its program")]
  // SAFETY: it asks for its id and writes four bytes, two system calls that take no lock and no memory.
  unsafe { command.pre_exec(own) };
  // The command alone holds this lock from now on, with each process that it starts and that closes nothing.
  let alive = open(folder, "alive")?;
  alive.lock()?;
  fcntl_setfd(&alive, FdFlags::empty())?;
  let own = fs::read_to_string(FIRST.0).unwrap_or_default();
  let _refused = own.is_empty() || fs::write(FIRST.0, FIRST.1).is_err();
  let child = command.spawn();
  let _refused = own.is_empty() || fs::write(FIRST.0, own.trim()).is_err();
  child
}
