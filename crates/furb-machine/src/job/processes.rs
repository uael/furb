//! What the system tells of processes and of its memory.

use crate::{base::opened, job::folder::OWN};
use rustix::process::{Pid, Signal, getpgid, getpid, kill_process};
use std::{collections::HashSet, fs::File, io, os::unix::{ffi::OsStrExt as _, fs::{FileExt as _, MetadataExt as _}}, path::Path, sync::{OnceLock, mpsc}, thread, time::{Duration, Instant, SystemTime, UNIX_EPOCH}};
use system::{all, bears, held, machine, may_bear, process, ran};

/// A process as the system shows it while it lives. Its number goes to another one later, but never with the same birth.
struct Process {
  id: Pid,
  parent: i32,
  group: i32,
  born: u64,
  name: String,
}

/// The process that leads the group of a command, as the claim names it. A birth of 0 is one that nobody could tell.
#[derive(Clone, Copy)]
pub(crate) struct Leader {
  pub(crate) id: Pid,
  pub(crate) born: u64,
}

impl Leader {
  /// The one that these bytes name: its number, and its birth behind it.
  pub(crate) fn told(row: &[u8]) -> Option<Self> { Some(Self { id: Pid::from_raw(i32::from_le_bytes(*row.first_chunk()?))?, born: u64::from_le_bytes(*row.get(4..)?.first_chunk()?) }) }

  /// Whether the process that wrote its own number and birth somewhere still lives.
  pub(crate) fn signed(self) -> bool { self.born != 0 && process(self.id).is_some_and(|now| now.born == self.born) }

  pub(crate) fn of(id: Pid) -> Self { Self { id, born: process(id).map_or(0, |one| one.born) } }

  /// The one whose id stands in a file at `place`, with its birth behind it, or nothing as long as nobody wrote it.
  pub(crate) fn read(file: &File, place: u64) -> Option<Self> {
    let (mut id, mut born, mut own) = ([0; 4], [0; 8], [0; 8]);
    file.read_exact_at(&mut id, place).ok()?;
    // In a copy of a home a claim still names the command of the first one, which nobody may stop or judge from there.
    if file.read_exact_at(&mut own, OWN).is_ok() && file.metadata().ok()?.ino() != u64::from_le_bytes(own) {
      return None;
    }
    // After a kill a claim can end before the birth.
    let born = file.read_exact_at(&mut born, place + 4).map_or(0, |()| u64::from_le_bytes(born));
    Some(Self { id: Pid::from_raw(i32::from_le_bytes(id))?, born })
  }

  /// Whether the one that a file names at `place` lives, by its birth.
  pub(crate) fn stands(path: &Path, place: u64) -> bool { File::open(path).ok().and_then(|file| Self::read(&file, place)).is_some_and(|one| one.born != 0 && one.lives()) }

  /// Whether the process that has this number now is another one.
  pub(crate) fn replaced(self) -> bool { self.born != 0 && process(self.id).is_some_and(|now| now.born != self.born) }

  pub(crate) fn lives(self) -> bool {
    // macOS tells the birth of no process of another user, such as one by `sudo`, but its group.
    let there = process(self.id).is_some() || cfg!(target_os = "macos") && getpgid(Some(self.id)) == Ok(self.id);
    there && !self.replaced()
  }
}

pub(crate) fn sign(lock: &File) -> io::Result<()> {
  let own = Leader::of(getpid());
  let mut words = [0; 12];
  words[..4].copy_from_slice(&own.id.as_raw_pid().to_le_bytes());
  words[4..].copy_from_slice(&own.born.to_le_bytes());
  // In its place, since the lock is on this open file.
  lock.write_all_at(&words, 0)
}

/// The process that signed this file last, when it lives and is another one than this.
pub(crate) fn signer(file: &File) -> Option<Leader> {
  // The number can be that of a stranger since, so its birth tells.
  Leader::read(file, 0).filter(|one| one.id != getpid() && one.signed())
}

pub(crate) fn takes(path: &Path, within: Duration) -> io::Result<Option<(File, bool)>> {
  let (file, until) = (opened(path)?, Instant::now() + within);
  let (row, (says, hears)) = (file.try_clone()?, mpsc::channel());
  thread::Builder::new().name("lock".to_owned()).spawn(move || says.send(row.lock()))?;
  let mut ended = false;
  while Instant::now() < until {
    if let Ok(got) = hears.recv_timeout(Duration::from_millis(20)) {
      return got.map(|()| Some((file, ended)));
    }
    // Only now does somebody hold it. A free one can name the daemon of another home, from which this one was copied.
    ended |= signer(&file).is_some_and(|one| kill_process(one.id, Signal::KILL).is_ok());
  }
  Ok(None)
}

/// So many looks at most find all of a command that starts processes while it is halted, and so many in a row that found nothing new end them.
const HALTS: u8 = 200;
const QUIET: u8 = 20;

/// So many GB can commands take in a second at the most: one that wrote as fast as it could took 11 here, and four at once 15.
const FASTEST: f64 = 20.0;
/// So many seconds pass at the least and at the most between two looks at the memory.
const SOONEST: f64 = 0.02;
const LATEST: f64 = 1.0;
/// What holds more than this part of a command that must end goes first.
const HEAVY: u64 = 16;

/// What a command holds at one look, each of its processes in the order of [`Kin`], and the memory of the machine.
pub(crate) struct Weight {
  holds: Vec<u64>,
  pub(crate) sum: u64,
  pub(crate) all: u64,
  short: bool,
}

impl Weight {
  /// After how many seconds somebody has to look again, since up to the next bound it takes as long at the least. Past one it says in words which: the `share` of
  /// the machine for this command, or that for `all`, of which the heaviest go until the others have room. While the machine is short of memory each is a third.
  pub(crate) fn fits(&self, share: Option<f64>, all: Option<(f64, Vec<(u64, i32)>)>) -> Result<f64, String> {
    let (part, why) = if self.short { (3.0, " while the machine is critically short of it") } else { (1.0, "") };
    let (sum, machine) = (gb(self.sum), gb(self.all));
    let of = format!("GB of the {machine:.1} GB of this machine{why}");
    let mut room = f64::INFINITY;
    if let Some(share) = share {
      let most = machine * share / part;
      if sum > most {
        return Err(format!("with all that it started it held {sum:.1} GB of memory, and it may hold {most:.1} {of}, by the setting memory"));
      }
      room = most - sum;
    }
    if let Some((share, others)) = all {
      let (most, own) = (machine * share / part, (self.sum, getpid().as_raw_pid()));
      let whole = sum + gb(others.iter().map(|one| one.0).sum());
      if sum + gb(others.iter().filter(|one| **one < own).map(|one| one.0).sum()) > most {
        return Err(format!("all commands of furb together held {whole:.1} GB of memory, and they may hold {most:.1} {of}, by the setting memory_all. This one held {sum:.1} GB, and those that hold less go on. Run it again with fewer beside it"));
      }
      room = room.min(most - whole);
    }
    Ok((room / FASTEST).clamp(SOONEST, LATEST))
  }
}

/// The variable that each process of a command has from its beginning, with the folder of its job, and that each one gets which it starts.
pub(crate) const MARK: &str = "FURB_JOB";
/// So many strangers are remembered at the most, as on a machine that builds.
const STRANGERS: usize = 1 << 14;

/// All that a command started, by what each look found: its group, the children of each, and what bears its mark, wherever that went. So one that left the group
/// and lost its parent is found too, but for a program of macOS itself, which shows its variables to nobody: what that one starts is found again.
pub(crate) struct Kin {
  all: Vec<Process>,
  /// The groups that it had as its end began, since what loses its parent at that moment may have no other sign.
  groups: Vec<i32>,
  mark: Vec<u8>,
  /// Those that bear another mark or none, by number and birth.
  strangers: HashSet<(Pid, u64)>,
  /// How long each of it had run when `holds` was asked last, when that changed last, and when all of it was looked for.
  ran: Option<Vec<u64>>,
  busy: Instant,
  looked: Instant,
  holds: Vec<u64>,
}

impl Kin {
  pub(crate) fn of(folder: &Path) -> Self {
    let (mark, now) = ([MARK.as_bytes(), b"=", folder.as_os_str().as_bytes()].concat(), Instant::now());
    Self { all: Vec::new(), groups: Vec::new(), mark, strangers: HashSet::new(), ran: None, busy: now, looked: now, holds: Vec::new() }
  }

  /// Looks for all of it anew, and says whether it found one more.
  fn look(&mut self, leader: Leader) -> bool {
    // Each look takes the name anew, since a process that begins another program keeps its number and its birth.
    let (known, mut others): (Vec<_>, Vec<_>) = all().into_iter().partition(|now| self.all.iter().any(|one| (now.id, now.born) == (one.id, one.born)));
    self.all = known;
    if self.strangers.len() > STRANGERS {
      self.strangers.clear();
    }
    let had = self.all.len();
    loop {
      let ours = |one: &mut Process| {
        one.group == leader.id.as_raw_pid() || self.groups.contains(&one.group) || self.all.iter().any(|known| known.id.as_raw_pid() == one.parent)
          || one.born >= leader.born && !self.strangers.contains(&(one.id, one.born)) && bears(one.id, &self.mark).is_some_and(|ours| ours || !self.strangers.insert((one.id, one.born)))
      };
      let more: Vec<Process> = others.extract_if(.., ours).collect();
      if more.is_empty() {
        return self.all.len() > had;
      }
      self.all.extend(more);
    }
  }

  /// What runs of it, each by its name and number. One of the last second that has no parent any more and hides its variables can be a program of macOS that begins
  /// the real one, or that of a stranger: it gives an empty text. The parent that just ended still has its number there, and shows nothing else.
  pub(crate) fn left(folder: &Path, leader: Leader) -> Option<String> {
    let (mut kin, since) = (Self::of(folder), SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default().as_micros().saturating_sub(1_000_000));
    if kin.look(leader) {
      return Some(kin.all.iter().map(|one| format!("{} (pid {})", one.name, one.id)).collect::<Vec<_>>().join(", "));
    }
    let orphan = |one: &Process, all: &[Process]| !all.iter().any(|other| other.id.as_raw_pid() == one.parent);
    let young = |all: Vec<Process>| all.iter().any(|one| one.born >= leader.born && u128::from(one.born) > since && orphan(one, &all) && may_bear(one.id, &kin.mark));
    (cfg!(target_os = "macos") && young(all())).then(String::new)
  }

  /// How many got the signal. One that is gone, or that belongs to another user, is no reason to spare the others.
  fn signal(&self, signal: Signal) -> usize { self.all.iter().filter(|one| kill_process(one.id, signal).is_ok()).count() }

  /// Halts all of it. One that copies itself halts only behind that call, and on a busy machine its child came after a look that had found nobody new: so many
  /// looks in a row must find none. It ends at once when it is `over`.
  fn halt(&mut self, leader: Leader, over: impl Fn() -> bool) {
    let mut quiet = 0;
    for _ in 0..HALTS {
      self.signal(Signal::STOP);
      quiet = if self.look(leader) { 0 } else { quiet + 1 };
      if over() || quiet == QUIET {
        break;
      }
      thread::sleep(Duration::from_millis(20));
    }
  }

  /// Halts all that a command started while it is `held`, or lets it go on. Several can do this at once for one command, as when somebody pauses and resumes it
  /// within a moment: each asks again behind its last signal, so the last signal of all is the right one.
  pub(crate) fn settle(folder: &Path, leader: Leader, held: impl Fn() -> bool) {
    let mut kin = Self::of(folder);
    kin.look(leader);
    loop {
      let on = held();
      if on { kin.halt(leader, || !held()); } else { kin.signal(Signal::CONT); }
      if held() == on {
        return;
      }
    }
  }

  /// What all of it holds. What did not run since the last look began nothing and holds what it held, so a command that waits is asked for that alone. What it
  /// left behind may not bear its mark yet, or hide it, so it is looked for all the same, each time once it waited twice as long.
  pub(crate) fn weigh(&mut self, leader: Leader) -> Option<Weight> {
    let (now, ran) = (Instant::now(), self.all.iter().map(|one| ran(one.id)).collect::<Option<Vec<_>>>());
    if ran.is_none() || ran != self.ran {
      (self.ran, self.busy) = (ran, now);
    }
    if (now - self.looked) * 2 >= now - self.busy {
      self.looked = now;
      self.look(leader);
      self.holds = self.all.iter().map(|one| held(one.id)).collect();
    }
    let holds = self.holds.clone();
    let (all, short) = machine()?;
    Some(Weight { sum: holds.iter().sum(), holds, all, short })
  }

  /// Ends all of it at once and says so, with `why` in words.
  pub(crate) fn end(&mut self, leader: Leader, Weight { holds, sum, .. }: &Weight, why: &str) -> String {
    let largest = holds.iter().zip(&self.all).max_by_key(|(holds, _)| **holds).map_or_default(|(holds, one)| format!(". The largest was {} with {:.1} GB", one.name, gb(*holds)));
    let heavy: Vec<Pid> = holds.iter().zip(&self.all).filter(|(holds, _)| **holds > sum / HEAVY).map(|(_, one)| one.id).collect();
    // Each is halted first, so none is gone that would tell whose child one is. That takes half a second, in which others can take 10 GB: so what holds much
    // goes before it.
    self.signal(Signal::STOP);
    self.look(leader);
    self.groups = self.all.iter().map(|one| one.group).collect();
    let first = heavy.iter().filter(|one| kill_process(**one, Signal::KILL).is_ok()).count();
    self.halt(leader, || false);
    self.all.retain(|one| !heavy.contains(&one.id));
    let ended = first + self.signal(Signal::KILL);
    format!("furb ended this command, {ended} of its {} processes: {why}{largest}.", heavy.len() + self.all.len())
  }
}

#[expect(clippy::cast_precision_loss, clippy::cast_possible_truncation, clippy::cast_sign_loss, reason = "no bound is so sharp, and one that is too large or below zero ends at the last number that there is")]
pub(crate) fn share(of: f64) -> u64 {
  static ALL: OnceLock<u64> = OnceLock::new();
  (*ALL.get_or_init(|| machine().map_or(u64::MAX, |(all, _)| all)) as f64 * of) as u64
}

#[expect(clippy::cast_precision_loss, reason = "a person reads one digit of it, and no bound is so sharp")]
pub(crate) fn gb(bytes: u64) -> f64 { bytes as f64 / 1e9 }

#[cfg(target_os = "macos")]
mod system {
  use super::Process;
  use rustix::process::{Pid, getpid};
  use std::{ffi::CStr, mem::{size_of, zeroed}, ptr::null_mut};

  /// The level of `kern.memorystatus_vm_pressure_level` at which macOS begins to end programs.
  const CRITICAL: u64 = 4;

  #[expect(unsafe_code, reason = "no safe call tells the birth, the parent and the group of another process, and `ps` takes 20 ms")]
  pub(super) fn process(id: Pid) -> Option<Process> {
    let size = i32::try_from(size_of::<libc::proc_bsdinfo>()).ok()?;
    // SAFETY: it holds numbers alone, and each of them may be zero.
    let mut one: libc::proc_bsdinfo = unsafe { zeroed() };
    // SAFETY: the system writes at most `size` bytes into it, which is its size, and keeps no pointer.
    let got = unsafe { libc::proc_pidinfo(id.as_raw_pid(), libc::PROC_PIDTBSDINFO, 0, (&raw mut one).cast(), size) };
    let name = one.pbi_comm.iter().take_while(|sign| **sign != 0).map(|sign| char::from(sign.cast_unsigned())).collect();
    let born = one.pbi_start_tvsec * 1_000_000 + one.pbi_start_tvusec;
    (got == size).then_some(Process { id, parent: one.pbi_ppid.cast_signed(), group: one.pbi_pgid.cast_signed(), born, name })
  }

  pub(super) fn all() -> Vec<Process> {
    // Room for each process that macOS permits by itself. One more would only be missed until the next look.
    let mut ids = vec![0_i32; 16 << 10];
    let size = i32::try_from(size_of_val(&*ids)).unwrap_or(0);
    #[expect(unsafe_code, reason = "no safe call lists the processes")]
    // SAFETY: the system writes at most `size` bytes into the list, which is its size, and keeps no pointer.
    let count = unsafe { libc::proc_listallpids(ids.as_mut_ptr().cast(), size) };
    ids.iter().take(usize::try_from(count).unwrap_or(0)).filter_map(|id| process(Pid::from_raw(*id)?)).collect()
  }

  /// The memory that would come back with its end, also what the system pressed together or wrote to the disk.
  pub(super) fn held(id: Pid) -> u64 { used(id).map_or(0, |one| one.ri_phys_footprint) }

  /// How long it ran.
  pub(super) fn ran(id: Pid) -> Option<u64> { used(id).map(|one| one.ri_user_time + one.ri_system_time) }

  #[expect(unsafe_code, reason = "no safe call tells what another process used")]
  fn used(id: Pid) -> Option<libc::rusage_info_v0> {
    // SAFETY: it holds numbers alone, and each of them may be zero.
    let mut one: libc::rusage_info_v0 = unsafe { zeroed() };
    // SAFETY: with `RUSAGE_INFO_V0` the system writes this struct and nothing behind it, and keeps no pointer.
    let got = unsafe { libc::proc_pid_rusage(id.as_raw_pid(), libc::RUSAGE_INFO_V0, (&raw mut one).cast()) };
    (got == 0).then_some(one)
  }

  /// Whether a process has this variable from its beginning. A program of macOS shows none, nor does any in the moment in which it becomes another one, as
  /// `/usr/bin/python3` becomes the Python of Xcode: both give nothing.
  pub(super) fn bears(id: Pid, mark: &[u8]) -> Option<bool> {
    // As much as all words and variables of a process may take.
    let (mut name, mut words) = ([libc::CTL_KERN, libc::KERN_PROCARGS2, id.as_raw_pid()], vec![0_u8; 1 << 20]);
    let mut size = words.len();
    #[expect(unsafe_code, reason = "no safe call tells the variables of another process")]
    // SAFETY: the name has three numbers, and the system writes at most `size` bytes into the list, which is its size. It keeps no pointer.
    let got = unsafe { libc::sysctl(name.as_mut_ptr(), 3, words.as_mut_ptr().cast(), &raw mut size, null_mut(), 0) };
    let mut words = words.get(..size)?.split(|sign| *sign == 0);
    if got != 0 { None } else { words.clone().any(|word| word == mark).then_some(true).or_else(|| words.any(|word| word.starts_with(b"PATH=")).then_some(false)) }
  }

  /// Whether it has this variable, or shows none and can yet come from furb: what launchd begins, as it does each second, stands in a coalition of its own.
  pub(super) fn may_bear(id: Pid, mark: &[u8]) -> bool { bears(id, mark).unwrap_or_else(|| coalition(id).is_some_and(|its| coalition(getpid()) == Some(its))) }

  /// The number that a process shares with all that began it and that it begins, also once its parent is gone.
  fn coalition(id: Pid) -> Option<u64> {
    /// `PROC_PIDCOALITIONINFO` of the system, with its five numbers.
    const COALITION: libc::c_int = 20;
    let mut words = [0_u64; 5];
    let size = i32::try_from(size_of_val(&words)).ok()?;
    #[expect(unsafe_code, reason = "no safe call tells the coalition of a process")]
    // SAFETY: the system writes at most `size` bytes into the numbers, which is their size, and keeps no pointer.
    let got = unsafe { libc::proc_pidinfo(id.as_raw_pid(), COALITION, 0, words.as_mut_ptr().cast(), size) };
    (got == size).then_some(words[0])
  }

  fn number(name: &CStr) -> Option<u64> {
    let (mut value, mut size) = (0_u64, size_of::<u64>());
    #[expect(unsafe_code, reason = "no safe call reads a value of the system")]
    // SAFETY: the name ends with a zero. The system writes at most `size` bytes into the number, and refuses a value that is larger.
    let got = unsafe { libc::sysctlbyname(name.as_ptr(), (&raw mut value).cast(), &raw mut size, null_mut(), 0) };
    (got == 0).then_some(value)
  }

  /// The memory of the machine, and whether it is critically short of it. macOS stops with a panic once the segments of its compressor are used up, which it did
  /// twice with no word of a pressure before, so half of them counts as short too.
  pub(super) fn machine() -> Option<(u64, bool)> {
    let packed = number(c"vm.compressor.segment.total").zip(number(c"vm.compressor.segment.limit")).is_some_and(|(used, most)| used > most / 2);
    Some((number(c"hw.memsize")?, packed || number(c"kern.memorystatus_vm_pressure_level") == Some(CRITICAL)))
  }
}

#[cfg(target_os = "linux")]
mod system {
  use super::Process;
  use rustix::process::Pid;
  use std::{fs, io, sync::OnceLock};

  /// What tells this start of the machine from each other one. Linux counts a birth from there, so after a restart a stranger can have the number and the birth of a command of before.
  fn start() -> u64 {
    static START: OnceLock<u64> = OnceLock::new();
    *START.get_or_init(|| fs::read_to_string("/proc/sys/kernel/random/boot_id").ok().and_then(|id| u64::from_str_radix(id.get(..8)?, 16).ok()).unwrap_or(0) << 32)
  }

  pub(super) fn process(id: Pid) -> Option<Process> {
    let bytes = fs::read(format!("/proc/{}/stat", id.as_raw_pid())).ok()?;
    let text = String::from_utf8_lossy(&bytes);
    // The name stands in brackets and can hold any sign, also a bracket.
    let (head, rest) = text.rsplit_once(") ")?;
    let mut rest = rest.split(' ');
    // One that ended and that nobody asked for its end still stands there.
    let lives = !matches!(rest.next()?, "Z" | "X");
    let (parent, group) = (rest.next()?.parse().ok()?, rest.next()?.parse().ok()?);
    let born = start() ^ rest.nth(16)?.parse::<u64>().ok()?;
    lives.then(|| Process { id, parent, group, born, name: head.split_once('(').map_or("", |(_, name)| name).to_owned() })
  }

  pub(super) fn all() -> Vec<Process> {
    let names = fs::read_dir("/proc").into_iter().flatten().filter_map(|one| one.ok()?.file_name().to_str()?.parse().ok());
    names.filter_map(|id| process(Pid::from_raw(id)?)).collect()
  }

  /// The sum of the lines that begin with one of these names, in bytes. The system counts them in kB.
  fn sum(text: &str, names: &[&str]) -> u64 {
    text.lines().filter_map(|line| line.split_once(':')).filter(|(name, _)| names.contains(name)).filter_map(|(_, rest)| rest.trim().strip_suffix(" kB")?.parse::<u64>().ok()).sum::<u64>() << 10
  }

  /// Whether a process has this variable from its beginning. One of another user gives nothing.
  pub(super) fn bears(id: Pid, mark: &[u8]) -> Option<bool> { Some(fs::read(format!("/proc/{}/environ", id.as_raw_pid())).ok()?.split(|sign| *sign == 0).any(|word| word == mark)) }

  /// Whether it has this variable, which no process hides here.
  pub(super) fn may_bear(id: Pid, mark: &[u8]) -> bool { bears(id, mark) == Some(true) }

  /// What it holds alone, with its part of what it shares: the copies of one server share most of theirs.
  pub(super) fn held(id: Pid) -> u64 { fs::read_to_string(format!("/proc/{}/smaps_rollup", id.as_raw_pid())).map_or(0, |text| sum(&text, &["Pss", "SwapPss"])) }

  /// How long its threads ran. The time of the whole process comes in hundredths of a second alone, in which a short run is lost.
  pub(super) fn ran(id: Pid) -> Option<u64> {
    let of = |one: io::Result<fs::DirEntry>| fs::read_to_string(one.ok()?.path().join("schedstat")).ok()?.split(' ').next()?.parse::<u64>().ok();
    fs::read_dir(format!("/proc/{}/task", id.as_raw_pid())).ok()?.map(of).sum()
  }

  /// The memory of the machine, or of the container that has less, and whether it is critically short of it.
  pub(super) fn machine() -> Option<(u64, bool)> {
    let text = fs::read_to_string("/proc/meminfo").ok()?;
    let [all, free] = ["MemTotal", "MemAvailable"].map(|name| sum(&text, &[name]));
    let most = fs::read_to_string("/sys/fs/cgroup/memory.max").ok().and_then(|most| most.trim().parse().ok());
    (all > 0).then_some((all.min(most.unwrap_or(u64::MAX)), free < all / 20))
  }
}

#[cfg(all(test, target_os = "linux"))]
#[expect(clippy::unwrap_used, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::Leader;
  use rustix::process::getpid;
  use std::fs;

  #[test]
  fn a_process_with_the_birth_of_another_start_of_the_machine_is_a_stranger() {
    let own = Leader::of(getpid());
    let since_start: u64 = fs::read_to_string("/proc/self/stat").unwrap().rsplit_once(") ").unwrap().1.split(' ').nth(19).unwrap().parse().unwrap();
    assert!(own.lives());
    assert!(!Leader { born: since_start, ..own }.lives());
  }
}
