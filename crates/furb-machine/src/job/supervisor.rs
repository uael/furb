//! The supervisor: the whole life of the process that runs one command and writes down how it ended.

use crate::{aside, base::{goes_first, opened}, files::{replace, room, there}, held, job::{End, How, Spec, folder::{BORN, GROUP, OWN, PEAK, SUPERVISOR, goes_on, halts, left, open, runs, settle}, processes::{Kin, Leader, MARK, Weight}, together::Together}, waited};
use rustix::{io::{Errno, FdFlags, fcntl_setfd}, process::{Resource, Signal, kill_process_group, setrlimit, setsid}};
use std::{collections::BTreeMap, fs::{self, File}, io::{self, Write as _}, os::unix::{fs::{FileExt as _, MetadataExt as _}, process::{CommandExt as _, ExitStatusExt as _}}};
use std::{path::{Path, PathBuf}, process::{self, Child, Command, Stdio}, sync::mpsc::{self, Receiver, RecvTimeoutError}, thread::{self, JoinHandle, sleep}, time::{Duration, Instant, SystemTime}};

/// What a command gets to end itself after it was told to.
const GRACE: Duration = Duration::from_secs(2);
/// How often a supervisor looks whether a command lives that is no child of its own.
const LOOK: Duration = Duration::from_millis(50);
/// So many of these looks a command gets that seems to leave something behind, and so many times KILL.
const SETTLES: u32 = 24;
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

/// A claim that stands already is that of a supervisor that was killed.
pub(crate) fn keep(folder: &Path) -> io::Result<()> {
  setsid()?;
  // On a full machine its look at the memory would come too late.
  goes_first();
  let spec: Spec = serde_json::from_slice(&fs::read(folder.join("job.json"))?)?;
  let began = folder.join("claim").exists();
  let claim = roomy(|| opened(&folder.join("claim")))?;
  roomy(|| claim.write_all_at(&process::id().to_le_bytes(), SUPERVISOR))?;
  if !began {
    roomy(|| claim.write_all_at(&claim.metadata()?.ino().to_le_bytes(), OWN))?;
  }
  let (how, code) = if began { adopted(folder, &claim, &spec)? } else { started(folder, &claim, &spec)? };
  if how == How::Full {
    cut(folder)?;
  }
  let (left, how) = stays(folder, &claim, &spec, how)?;
  if let Some(names) = left.as_ref().filter(|_| !spec.apart) {
    told(folder, &spec, &format!("[A part of it still runs after its end: {names}]"))?;
  }
  if how == How::Late && let Some(limit) = spec.timeout {
    told(folder, &spec, &format!("[ended after {limit} s, its timeout]"))?;
  }
  // The folder can have moved away, and then nobody waits for the end.
  if gone(folder, &claim)? {
    return Ok(());
  }
  roomy(|| replace(&folder.join("end"), puns::as_bytes(&End { how, left: left.is_some(), code: code.into() })))
}

struct Load {
  leader: Leader,
  kin: Kin,
  all: Option<Together>,
  next: Instant,
  /// Why the one before began to end it, whom a kill met there.
  ending: Option<String>,
}

impl Load {
  fn of(folder: &Path, leader: Leader) -> Self { Self { leader, kin: Kin::of(folder), all: None, next: Instant::now(), ending: fs::read_to_string(folder.join("ending")).ok() } }

  fn end(&mut self, folder: &Path, why: &str) -> String {
    let why = self.kin.blames(why);
    // A disk with no room for that is no reason to let it go on.
    self.kin.end(self.leader, || drop(fs::write(folder.join("ending"), &why)));
    why
  }

  /// What it holds now, or why all of it was ended.
  fn look(&mut self, folder: &Path, spec: &Spec) -> io::Result<Result<Weight, String>> {
    if let Some(why) = self.ending.take() {
      self.kin.end(self.leader, || ());
      return Ok(Err(why));
    }
    let began = Instant::now();
    let weight = self.kin.weigh(self.leader).ok_or_else(|| io::Error::other("the system does not tell its memory"))?;
    if let Some((path, _)) = &spec.together && self.all.is_none() {
      self.all = Together::open(path).ok();
    }
    let fits = |others| weight.fits(spec.memory, others);
    let all = self.all.as_mut().zip(spec.together.as_ref()).and_then(|(all, (_, share))| all.judges(weight.sum, |others| fits(Some((*share, others)))).ok());
    Ok(match all.unwrap_or_else(|| fits(None)) {
      Ok(wait) => {
        if weight.halted { self.kin.settles(self.leader, || halts(folder)); }
        // One look that takes long, as at many pages, is no reason to do nothing else.
        self.next = began + Duration::from_secs_f64(wait).max(began.elapsed() * 2);
        Ok(weight)
      }
      Err(why) => {
        self.all = None;
        Err(self.end(folder, &why))
      }
    })
  }
}

struct Left {
  ended: SystemTime,
  end: End,
  claim: File,
  spec: Spec,
  load: Load,
}

impl Left {
  fn of(folder: &Path) -> Option<Self> {
    let (path, claim) = (folder.join("end"), File::open(folder.join("claim")).ok()?);
    let (ended, end) = (fs::metadata(&path).and_then(|one| one.modified()).ok()?, *puns::from_bytes::<End>(&fs::read(path).ok()?).ok()?);
    (end.left || young(ended)).then_some(())?;
    goes_on(folder); // the daemon before this one can have died in a look
    Some(Self { ended, end, load: Load::of(folder, Leader::read(&claim, GROUP)?), claim, spec: serde_json::from_slice(&fs::read(folder.join("job.json")).ok()?).ok()? })
  }

  /// Whether some of it still runs. `tells` hears why it was ended.
  fn runs(&mut self, folder: &Path, tells: &impl Fn(&Path, &str)) -> io::Result<bool> {
    if gone(folder, &self.claim)? {
      return Ok(false);
    }
    let mut ended = self.load.look(folder, &self.spec)?.err();
    let runs = !self.load.kin.names().is_empty() || runs(folder, Some(self.load.leader))?;
    if (runs || ended.is_some()) && full(folder)? {
      ended.get_or_insert_with(|| self.load.end(folder, "it wrote more than 1 GB or left the disk with no room"));
      cut(folder)?;
    }
    if runs && !self.end.left && !young(self.ended) {
      self.end.left = true;
      // By this the next furb guards it, once the disk had room.
      drop(replace(&folder.join("end"), puns::as_bytes(&self.end)));
      ended = ended.or(left(folder)?);
    }
    if let Some(why) = ended.filter(|_| !self.spec.apart) {
      tells(folder, &why);
    }
    Ok(runs || young(self.ended))
  }
}

/// Whether what a command left can hide yet: macOS shows the variables of none that is becoming another program.
fn young(ended: SystemTime) -> bool { ended.elapsed().is_ok_and(|since| since < GRACE * 5) }

pub(crate) fn guard(folders: &Receiver<PathBuf>, tells: impl Fn(&Path, &str)) {
  goes_first();
  let mut all = BTreeMap::<PathBuf, Left>::new();
  loop {
    let wait = all.values().map(|one| one.load.next).min().map_or(Duration::MAX, |next| next.saturating_duration_since(Instant::now()));
    match folders.recv_timeout(wait) {
      Ok(folder) => if !all.contains_key(&folder) && let Some(one) = Left::of(&folder) {
        all.insert(folder, one);
      },
      Err(RecvTimeoutError::Timeout) => {}
      Err(RecvTimeoutError::Disconnected) => return,
    }
    // Those that are due soon go along, so a machine at rest wakes once for all of them.
    let soon = Instant::now() + WATCH;
    all.retain(|folder, one| one.load.next > soon || one.runs(folder, &tells).unwrap_or_else(|why| {
      // What the program of a reply left is of no agent, who would ask his model for it. A folder that is gone went between two looks.
      if !one.spec.apart && folder.exists() {
        tells(folder, &format!("furb holds it to no bound any more: {why}"));
      }
      false
    }));
  }
}

fn cut(folder: &Path) -> io::Result<()> {
  for path in ["out", "err"].map(|name| folder.join(name)) {
    if fs::metadata(&path).is_ok_and(|one| one.len() > KEPT) {
      fs::OpenOptions::new().write(true).open(&path)?.set_len(KEPT)?;
    }
  }
  Ok(())
}

/// Say why it was ended, as the last line of what it wrote.
fn told(folder: &Path, spec: &Spec, why: &str) -> io::Result<()> {
  let to = open(folder, if spec.apart { "err" } else { "out" })?;
  roomy(|| (&to).write_all(format!("\n{why}\n").as_bytes()))
}

fn full(folder: &Path) -> io::Result<bool> {
  let wrote: u64 = ["out", "err"].iter().filter_map(|name| fs::metadata(folder.join(name)).ok()).map(|one| one.len()).sum();
  Ok(wrote > MOST || wrote > KEPT && room(folder)? < ROOM)
}

/// Does it again while the disk has no room.
pub fn roomy<T>(work: impl Fn() -> io::Result<T>) -> io::Result<T> {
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

fn started(folder: &Path, claim: &File, spec: &Spec) -> io::Result<(How, i32)> {
  // It can wait long for room, so each try looks for a stop first.
  let mut child = match roomy(|| (!folder.join("stop").exists()).then(|| spawned(folder, spec, claim.try_clone()?)).transpose()) {
    Ok(Some(child)) => child,
    Ok(None) => return Ok((How::Stopped, 0)),
    Err(why) => {
      // The system says of neither the program nor the folder which of them is missing.
      let program = spec.program.first().map_or("", String::as_str);
      let why = if !spec.cwd.is_dir() {
        format!("the folder in which it works is gone: {}. Make it again, or take another one\n", spec.cwd.display())
      } else if why.kind() == io::ErrorKind::NotFound {
        format!("{program} is not on this machine, or not in the PATH of your shell. Install it\n")
      } else {
        format!("{program} in {}: {why}\n", spec.cwd.display())
      };
      roomy(|| open(folder, if spec.apart { "err" } else { "out" })?.write_all(why.as_bytes()))?;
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
  goes_on(folder); // so can the one before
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

/// What still runs of a command that ended, and how that was. Its bounds hold it here too, since what it left can begin itself over and over.
fn stays(folder: &Path, claim: &File, spec: &Spec, mut how: How) -> io::Result<(Option<String>, How)> {
  // macOS can tell its end before a process frees its locks, and one that got KILL still stands in its group for a moment. This goes by the
  // clock, since a look at what begins itself over and over takes seconds, and until its end is told nobody holds it to a bound.
  let (leader, mut until) = (Leader::read(claim, GROUP), Instant::now() + LOOK * SETTLES);
  let mut load = leader.map(|one| Load::of(folder, one));
  loop {
    if let Some(Err(why)) = load.as_mut().map(|one| one.look(folder, spec)).transpose()? {
      told(folder, spec, &why)?;
      there(fs::remove_file(folder.join("ending")))?;
      // Its shell ended well, and nobody may take that for the end of what it began.
      if how == How::Ended { how = How::Memory; }
      // What got KILL here needs its moment too.
      (load, until) = (None, Instant::now() + LOOK * SETTLES);
    }
    let names = load.as_ref().map_or_else(|| left(folder), |one| super::folder::known(folder, leader, one.kin.names()))?;
    if names.is_none() || Instant::now() > until {
      return Ok((names, how));
    }
    sleep(LOOK);
  }
}

/// The command by its number and its birth. Who finds no birth beside the number, after a kill, writes that of now.
fn known(claim: &File) -> io::Result<Option<Leader>> {
  let Some(Leader { id, born: 0 }) = Leader::read(claim, GROUP) else { return Ok(Leader::read(claim, GROUP)) };
  let leader = Leader::of(id);
  roomy(|| claim.write_all_at(&leader.born.to_le_bytes(), BORN))?;
  Ok(Some(leader))
}

/// Hears from a thread of its own what this wait gives at its end.
fn ends<T: Send + 'static>(wait: impl FnOnce() -> io::Result<T> + Send + 'static) -> Receiver<io::Result<T>> {
  let (says, hears) = mpsc::channel();
  aside("ends", move || {
    goes_first();
    drop(says.send(wait()));
  }, |_| ());
  hears
}

/// Waits for the end of a command, which gives what `over` said, or for a reason to end it. Its time stands still while it is paused.
fn due<T>(folder: &Path, claim: &File, (spec, limit): (&Spec, Option<f64>), leader: Option<Leader>, over: &Receiver<io::Result<T>>) -> io::Result<(How, Option<T>)> {
  let (mut load, mut most, mut writes) = (leader.map(|leader| Load::of(folder, leader)), NOTED, None::<JoinHandle<()>>);
  let (mut rest, mut last) = (Duration::from_secs_f64(limit.unwrap_or(1e9).clamp(0.0, 1e9)), Instant::now());
  // What it holds and what stands in its folder have a time each: the first can be due fifty times a second.
  let mut watch = last;
  loop {
    let look = load.as_ref().map_or(watch, |load| load.next.min(watch));
    match over.recv_timeout(look.saturating_duration_since(Instant::now())) {
      Ok(end) => return Ok((How::Ended, Some(end?))),
      Err(RecvTimeoutError::Timeout) => {}
      Err(RecvTimeoutError::Disconnected) => return Err(io::Error::other("the wait for its end broke")),
    }
    if let Some(load) = &mut load && load.next <= Instant::now() {
      let weight = match load.look(folder, spec)? {
        Ok(weight) => weight,
        Err(why) => {
          told(folder, spec, &why)?;
          there(fs::remove_file(folder.join("ending")))?;
          return Ok((How::Memory, None));
        }
      };
      // The claim names what it holds once that is a tenth more than what stands there, so it is known after the machine went down. A
      // machine that is short of memory can take seconds for it, and the next look must not wait.
      if weight.sum > most && writes.as_ref().is_none_or(JoinHandle::is_finished) {
        most = weight.sum.saturating_add(weight.sum / 10);
        let (claim, words) = (claim.try_clone()?, [weight.sum.to_le_bytes(), weight.all.to_le_bytes()].concat());
        writes = thread::Builder::new().spawn(move || drop(claim.write_all_at(&words, PEAK).and_then(|()| claim.sync_data()))).ok();
      }
    }
    if watch <= Instant::now() {
      if folder.join("stop").exists() || gone(folder, claim)? {
        return Ok((How::Stopped, None));
      }
      if full(folder)? {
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

/// Wait for the end of a command, and bring it about once it is due. Only one that ends by itself gives what that wait said.
fn bounded<T>(folder: &Path, claim: &File, bounds: (&Spec, Option<f64>), leader: Option<Leader>, over: &Receiver<io::Result<T>>) -> io::Result<(How, Option<T>)> {
  let (how, end) = due(folder, claim, bounds, leader, over)?;
  if end.is_none() {
    signalled(leader, Signal::TERM)?;
    // One that is paused hears it as it goes on.
    signalled(leader, Signal::CONT)?;
    drop(over.recv_timeout(GRACE));
    // On macOS a process born at that moment gets no signal, so the group gets KILL until nobody in it can. One of another user never does.
    for _ in 0..SETTLES {
      if !signalled(leader, Signal::KILL)? {
        break;
      }
      sleep(LOOK);
    }
  }
  Ok((how, end))
}

fn signalled(leader: Option<Leader>, signal: Signal) -> io::Result<bool> {
  match leader.filter(|one| !one.replaced()).map_or(Err(Errno::SRCH), |one| kill_process_group(one.id, signal)) {
    Ok(()) => Ok(true),
    Err(Errno::SRCH | Errno::PERM) => Ok(false),
    Err(why) => Err(why.into()),
  }
}

/// Starts the command. It writes its own id into the claim before its program begins, so no kill leaves a command that nobody can find.
fn spawned(folder: &Path, spec: &Spec, claim: File) -> io::Result<Child> {
  let [program, words @ ..] = spec.program.as_slice() else { return Err(io::Error::other("no program is named")) };
  let mut command = if spec.apart { waited(program) } else { Command::new(program) };
  #[expect(clippy::disallowed_methods, reason = "it holds its own locks")]
  command.args(words).current_dir(&spec.cwd).envs(spec.env.iter().map(|(k, v)| (k, v))).env(MARK, folder).process_group(0);
  if !spec.apart { // a program of a kit stays small too
    command.env_remove("MallocSpaceEfficient");
  }
  let out = open(folder, "out")?;
  let said = if spec.apart { open(folder, "err")? } else { out.try_clone()? };
  let given = there(File::open(folder.join("stdin")))?.map_or_else(Stdio::null, Into::into);
  command.stdin(given).stdout(out).stderr(said);
  let limit = super::processes::permitted();
  let own = move || {
    setrlimit(Resource::Nproc, limit)?;
    claim.write_all_at(&process::id().to_le_bytes(), GROUP).map(|()| drop(fs::write(FIRST.0, FIRST.1)))
  };
  #[expect(unsafe_code, reason = "no safe call does anything between the birth of a process and its program")]
  // SAFETY: it sets a limit, asks for its id and writes some bytes into two files, by system calls alone that take no lock and no memory.
  unsafe { command.pre_exec(own) };
  // The command alone holds this lock from now on, with each process that it starts and that closes nothing.
  let alive = open(folder, "alive")?;
  alive.lock()?;
  fcntl_setfd(&alive, FdFlags::empty())?;
  command.spawn()
}
