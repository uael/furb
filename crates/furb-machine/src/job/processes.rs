use crate::{base::opened, job::folder::OWN};
use rustix::process::{Pid, Signal, getpgid, getpid, kill_process};
use std::{collections::HashSet, ffi::OsStr, fs::File, io, os::unix::{ffi::OsStrExt as _, fs::{FileExt as _, MetadataExt as _}}, path::{Path, PathBuf}, sync::mpsc, thread, time::{Duration, Instant}};
use system::{all, held, machine, process, ran, words};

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
  pub(crate) fn told(row: &[u8]) -> Option<Self> { Some(Self { id: Pid::from_raw(i32::from_le_bytes(*row.first_chunk()?))?, born: row.get(4..)?.first_chunk().map_or(0, |born| u64::from_le_bytes(*born)) }) }

  pub(crate) fn tells(self) -> Vec<u8> { [&self.id.as_raw_pid().to_le_bytes()[..], &self.born.to_le_bytes()].concat() }

  /// Whether the process that wrote its own number and birth somewhere still lives.
  pub(crate) fn signed(self) -> bool { self.born != 0 && process(self.id).is_some_and(|now| now.born == self.born) }

  pub(crate) fn of(id: Pid) -> Self { Self { id, born: process(id).map_or(0, |one| one.born) } }

  /// The one whose id stands in a file at `place`, with its birth behind it, or nothing as long as nobody wrote it.
  pub(crate) fn read(file: &File, place: u64) -> Option<Self> {
    let (mut row, mut own) = ([0; 12], [0; 8]);
    // In a copy of a home a claim still names the command of the first one, which nobody may stop or judge from there.
    if file.read_exact_at(&mut own, OWN).is_ok() && file.metadata().ok()?.ino() != u64::from_le_bytes(own) {
      return None;
    }
    // After a kill a claim can end before the birth, which is 0 then.
    let size = file.read_at(&mut row, place).ok()?;
    Self::told(row.get(..size)?)
  }

  /// Whether the process that has this number now is another one.
  pub(crate) fn replaced(self) -> bool { self.born != 0 && process(self.id).is_some_and(|now| now.born != self.born) }

  pub(crate) fn lives(self) -> bool {
    // macOS tells the birth of no process of another user, such as one by `sudo`, but its group.
    let there = process(self.id).is_some() || cfg!(target_os = "macos") && getpgid(Some(self.id)) == Ok(self.id);
    there && !self.replaced()
  }
}

pub(crate) fn sign(lock: &File) -> io::Result<()> {
  // In its place, since the lock is on this open file.
  lock.write_all_at(&Leader::of(getpid()).tells(), 0)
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
    ended |= Leader::read(&file, 0).is_some_and(|one| one.id != getpid() && one.signed() && kill_process(one.id, Signal::KILL).is_ok());
  }
  Ok(None)
}

/// So many looks at most find all of a command that starts processes while it is halted, and so many in a row with nothing new end them.
const HALTS: u8 = 200;
const QUIET: u8 = 20;

/// So many GB can commands take in a second at the most.
const FASTEST: f64 = 20.0;
/// So many seconds pass at the least and at the most between two looks at the memory.
const SOONEST: f64 = 0.02;
const LATEST: f64 = 1.0;
/// What holds more than this part of a command that must end goes first.
const HEAVY: u64 = 16;

pub(crate) struct Weight {
  pub(crate) sum: u64,
  pub(crate) all: u64,
  short: bool,
}

impl Weight {
  /// After how many seconds at the latest somebody has to look again, or in words which bound it passed: the `share` of the machine for
  /// this command, or that for `all`, of which the heaviest go until the others have room.
  pub(crate) fn fits(&self, share: Option<f64>, all: Option<(f64, (u64, u64))>) -> Result<f64, String> {
    let (part, why) = if self.short { (3.0, " while the machine is critically short of it") } else { (1.0, "") };
    let (sum, machine) = (gb(self.sum), gb(self.all));
    let of = format!("GB of the {machine:.1} GB of this machine{why}");
    let mut room = f64::INFINITY;
    if let Some(share) = share {
      let most = machine * share / part;
      if sum > most {
        return Err(format!("with all that it started it held {sum:.1} GB of memory, and may hold {most:.1} {of}, by the setting memory"));
      }
      room = most - sum;
    }
    if let Some((share, (others, less))) = all {
      let (most, whole) = (machine * share / part, sum + gb(others));
      if sum + gb(less) > most {
        return Err(format!("all commands of furb together held {whole:.1} GB of memory, and they may hold {most:.1} {of}, by the setting memory_all. This one held {sum:.1} GB, and those that hold less go on. Run it again with fewer beside it"));
      }
      room = room.min(most - whole);
    }
    Ok((room / FASTEST).clamp(SOONEST, LATEST))
  }
}

/// The variable that each process of a command has from its beginning, with the folder of its job, and that each one gets which it starts.
/// What belongs to no job has its home there, as the daemon: a command that began it would halt and end all others with itself.
pub(crate) const MARK: &str = "FURB_JOB";

/// Whose a process is by its [`MARK`]: of this job, of the home in which that lies, or of neither.
#[derive(PartialEq)]
enum Of { Job, Home, Other }

/// Gives nothing while the system hides the variables of a process, and so its PATH too.
fn whose(id: Pid, folder: &Path) -> Option<Of> {
  let words = words(id)?;
  let named = |name: &str| words.split(|sign| *sign == 0).find_map(|word| word.strip_prefix(name.as_bytes())?.strip_prefix(b"=")).map(|at| Path::new(OsStr::from_bytes(at)));
  match named(MARK) {
    Some(at) if at == folder => Some(Of::Job),
    Some(at) if folder.starts_with(at) => Some(Of::Home),
    at => at.or_else(|| named("PATH")).map(|_| Of::Other),
  }
}

/// All that a command started, by what each look found: its group, the children of each, and what bears its mark, wherever that went. What
/// is of its home is none of it, whoever began that.
pub(crate) struct Kin {
  all: Vec<Process>,
  /// The groups that it had as its end began, since what loses its parent at that moment may have no other sign.
  groups: Vec<i32>,
  folder: PathBuf,
  /// Those alive that bear another mark or none, by number and birth.
  strangers: HashSet<(Pid, u64)>,
  /// How long each of `all` had run when `holds` was asked last, when that changed last, and when all of it was looked for.
  ran: Option<Vec<u64>>,
  busy: Instant,
  looked: Instant,
  holds: Vec<u64>,
}

impl Kin {
  pub(crate) fn of(folder: &Path) -> Self {
    let now = Instant::now();
    Self { all: Vec::new(), groups: Vec::new(), folder: folder.to_owned(), strangers: HashSet::new(), ran: None, busy: now, looked: now, holds: Vec::new() }
  }

  /// Looks for all of it anew, and says whether it found one more.
  fn look(&mut self, leader: Leader) -> bool {
    // Each look takes the name anew, since a process that begins another program keeps its number and its birth.
    let (mut known, mut others): (Vec<_>, Vec<_>) = all().into_iter().partition(|now| self.all.iter().any(|one| (now.id, now.born) == (one.id, one.born)));
    // Until its program begins, a daemon looks like the command that starts it, and can be halted with that.
    known.extract_if(.., |one| whose(one.id, &self.folder) == Some(Of::Home)).for_each(|one| kill_process(one.id, Signal::CONT).unwrap_or_default());
    self.all = known;
    self.strangers = others.iter().map(|one| (one.id, one.born)).filter(|one| self.strangers.contains(one)).collect();
    // As in `runs`: no group of that number is left once a stranger has it.
    let (had, own) = (self.all.len(), !leader.replaced());
    loop {
      let ours = |one: &mut Process| {
        let near = own && one.group == leader.id.as_raw_pid() || self.groups.contains(&one.group) || self.all.iter().any(|known| known.id.as_raw_pid() == one.parent);
        let asks = near || one.born >= leader.born && !self.strangers.contains(&(one.id, one.born));
        match asks.then(|| whose(one.id, &self.folder)).flatten() {
          None => near,
          Some(Of::Job) => true,
          Some(of) => {
            self.strangers.insert((one.id, one.born));
            near && of == Of::Other
          }
        }
      };
      let more: Vec<Process> = others.extract_if(.., ours).collect();
      if more.is_empty() {
        return self.all.len() > had;
      }
      self.all.extend(more);
    }
  }

  pub(crate) fn left(folder: &Path, leader: Leader) -> Option<String> {
    let mut kin = Self::of(folder);
    kin.look(leader).then(|| kin.names())
  }

  /// One that is gone, or that belongs to another user, is no reason to spare the others.
  fn signal(&self, signal: Signal) { self.all.iter().for_each(|one| kill_process(one.id, signal).unwrap_or_default()); }

  /// Halts all of it. What copies itself halts only behind that call, so on a busy machine a child comes late, and so many looks in a row
  /// must find nobody new.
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

  /// Halts all that a command started while it is `held`, or lets it go on. Several can do this at once, as when somebody pauses and
  /// resumes it within a moment: each asks again behind its last signal, so the last one of all is right.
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

  /// What all of it holds. What did not run since the last look holds what it held, so a command that waits is asked for that alone. What
  /// may bear no mark yet is looked for all the same, each time once it waited twice as long.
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
    let (all, short) = machine()?;
    Some(Weight { sum: self.holds.iter().sum(), all, short })
  }

  pub(crate) fn names(&self) -> String { self.all.iter().map(|one| format!("{} (pid {})", one.name, one.id)).collect::<Vec<_>>().join(", ") }

  pub(crate) fn blames(&self, why: &str) -> String {
    let largest = self.holds.iter().zip(&self.all).max_by_key(|(holds, _)| **holds).map_or_default(|(holds, one)| format!(". The largest was {} with {:.1} GB", one.name, gb(*holds)));
    format!("furb ended this command: {why}{largest}.")
  }

  /// Ends all of it at once. `notes` writes that down behind the first blow, since a machine with no memory left can wait for its disk.
  pub(crate) fn end(&mut self, leader: Leader, notes: impl FnOnce()) {
    let sum: u64 = self.holds.iter().sum();
    let heavy: Vec<Pid> = self.holds.iter().zip(&self.all).filter(|(holds, _)| **holds > sum / HEAVY).map(|(_, one)| one.id).collect();
    // Each is halted first, so none is gone that tells whose child one is. What holds much goes before that half second, behind the note.
    self.signal(Signal::STOP);
    self.look(leader);
    self.groups = self.all.iter().map(|one| one.group).collect();
    notes();
    self.all.retain(|one| !heavy.contains(&one.id) || kill_process(one.id, Signal::KILL).is_err());
    self.halt(leader, || false);
    self.signal(Signal::KILL);
  }
}

#[expect(clippy::cast_precision_loss, reason = "a person reads one digit of it, and no bound is so sharp")]
pub(crate) fn gb(bytes: u64) -> f64 { bytes as f64 / 1e9 }

#[cfg(target_os = "macos")]
mod system {
  use super::Process;
  use rustix::process::Pid;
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

  pub(super) fn ran(id: Pid) -> Option<u64> { used(id).map(|one| one.ri_user_time + one.ri_system_time) }

  #[expect(unsafe_code, reason = "no safe call tells what another process used")]
  fn used(id: Pid) -> Option<libc::rusage_info_v0> {
    // SAFETY: it holds numbers alone, and each of them may be zero.
    let mut one: libc::rusage_info_v0 = unsafe { zeroed() };
    // SAFETY: with `RUSAGE_INFO_V0` the system writes this struct and nothing behind it, and keeps no pointer.
    let got = unsafe { libc::proc_pid_rusage(id.as_raw_pid(), libc::RUSAGE_INFO_V0, (&raw mut one).cast()) };
    (got == 0).then_some(one)
  }

  /// The words of a process, and the variables of its beginning. A program of macOS shows none of these, nor does any in the moment in which
  /// it becomes another one, as `/usr/bin/python3` becomes the Python of Xcode.
  pub(super) fn words(id: Pid) -> Option<Vec<u8>> {
    // As much as all words and variables of a process may take.
    let (mut name, mut words) = ([libc::CTL_KERN, libc::KERN_PROCARGS2, id.as_raw_pid()], vec![0_u8; 1 << 20]);
    let mut size = words.len();
    #[expect(unsafe_code, reason = "no safe call tells the variables of another process")]
    // SAFETY: the name has three numbers, and the system writes at most `size` bytes into the list, which is its size. It keeps no pointer.
    let got = unsafe { libc::sysctl(name.as_mut_ptr(), 3, words.as_mut_ptr().cast(), &raw mut size, null_mut(), 0) };
    words.truncate(size);
    (got == 0).then_some(words)
  }

  fn number(name: &CStr) -> Option<u64> {
    let (mut value, mut size) = (0_u64, size_of::<u64>());
    #[expect(unsafe_code, reason = "no safe call reads a value of the system")]
    // SAFETY: the name ends with a zero. The system writes at most `size` bytes into the number, and refuses a value that is larger.
    let got = unsafe { libc::sysctlbyname(name.as_ptr(), (&raw mut value).cast(), &raw mut size, null_mut(), 0) };
    (got == 0).then_some(value)
  }

  /// The memory of the machine, and whether it is critically short of it. With no segment left in its compressor macOS stops unwarned.
  pub(super) fn machine() -> Option<(u64, bool)> {
    let packed = number(c"vm.compressor.segment.total").zip(number(c"vm.compressor.segment.limit")).is_some_and(|(used, most)| used > most / 2);
    Some((number(c"hw.memsize")?, packed || number(c"kern.memorystatus_vm_pressure_level") == Some(CRITICAL)))
  }
}

#[cfg(target_os = "linux")]
mod system {
  use super::Process;
  use rustix::process::Pid;
  use std::{fs, io, sync::LazyLock};

  /// What tells this start of the machine from each other one. Linux counts a birth from there, so after a restart a stranger can have the number and the birth of a command of before.
  static START: LazyLock<u64> = LazyLock::new(|| fs::read_to_string("/proc/sys/kernel/random/boot_id").ok().and_then(|id| u64::from_str_radix(id.get(..8)?, 16).ok()).unwrap_or(0) << 32);

  pub(super) fn process(id: Pid) -> Option<Process> {
    let bytes = fs::read(format!("/proc/{}/stat", id.as_raw_pid())).ok()?;
    let text = String::from_utf8_lossy(&bytes);
    // The name stands in brackets and can hold any sign, also a bracket.
    let (head, rest) = text.rsplit_once(") ")?;
    let mut rest = rest.split(' ');
    // One that ended and that nobody asked for its end still stands there.
    let lives = !matches!(rest.next()?, "Z" | "X");
    let (parent, group) = (rest.next()?.parse().ok()?, rest.next()?.parse().ok()?);
    let born = *START ^ rest.nth(16)?.parse::<u64>().ok()?;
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

  /// The variables of its beginning. One of another user gives nothing.
  pub(super) fn words(id: Pid) -> Option<Vec<u8>> { fs::read(format!("/proc/{}/environ", id.as_raw_pid())).ok() }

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

#[cfg(test)]
#[expect(clippy::unwrap_used, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::{Kin, Leader};
  use rustix::process::Pid;
  use std::{os::unix::process::CommandExt as _, path::Path, process::Command};

  #[test]
  fn who_got_the_number_of_an_ended_command_is_no_part_of_it() {
    let mut other = Command::new("sleep").arg("60").process_group(0).spawn().unwrap();
    let left = Kin::left(Path::new("/gone"), Leader { born: 1, id: Pid::from_child(&other) });
    other.kill().unwrap();
    other.wait().unwrap();
    assert_eq!(left, None);
  }

  #[cfg(target_os = "linux")]
  #[test]
  fn a_process_with_the_birth_of_another_start_of_the_machine_is_a_stranger() {
    use std::fs;
    let own = Leader::of(super::getpid());
    let since_start: u64 = fs::read_to_string("/proc/self/stat").unwrap().rsplit_once(") ").unwrap().1.split(' ').nth(19).unwrap().parse().unwrap();
    assert!(own.lives());
    assert!(!Leader { born: since_start, ..own }.lives());
  }
}
