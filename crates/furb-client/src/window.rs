//! window: the loop. It waits for a key, a line of the daemon or the next moment due, lets the widgets make one step and shows their page.
mod draw;
mod hand;
mod link;
mod solid;

use crate::{Fault, Here, Result, face::{Act, Face, HANDED, Room}, tree::Tree};
use bumpalo::Bump;
use draw::{Painter, STILL};
use furb_agent::{Interpreter, Sandbox, Start, Stopped};
use furb_machine::now;
use furb_protocol::{Place, at, hangs, join};
use hand::Hand;
use link::Link;
use rustix::{event::{PollFd, PollFlags, Timespec, poll}, fs::fsync, io::Errno, process::{Pid, WaitOptions, wait, waitpid}};
use serde::{Deserialize, Serialize};
use serde_json::{Map, Value, json, value::RawValue};
use sha2::{Digest as _, Sha256};
use std::{env, ffi::OsStr, fs::{self, File}, io::{self, IsTerminal as _, Write as _}, iter, mem, os::unix::process::CommandExt as _, path::{Path, PathBuf}, process::{self, Command}, sync::mpsc::{self, RecvTimeoutError}, thread, time::{Duration, Instant, SystemTime}};

/// The longest wait. The clock of a wait stands still while the machine sleeps, so what is due is looked up again.
const LOOK: f64 = 10.0;
/// After this a person who opens furb reads why nothing stands there yet.
const LOADS: Duration = Duration::from_millis(300);
/// A step of the widgets that computes longer than this is cut: about a second.
const FUEL: u64 = 10_000_000_000;
/// After so many faults, each within so many seconds of the last, the window leaves the session that he sees.
const FAULTS: u32 = 3;
const CALM: f64 = 30.0;
/// What the widgets keep before the name of the kit whose code runs now, which zeros fill up to so many bytes: `runs` in window.py.
const RUNS: &[u8] = b"\x01kit\x02";
const NAMED: usize = 64;
/// In `HANDED` for a furb that a window tries first: it draws a page for nobody, and its end says whether it can.
const TRIES: &str = "tries";
/// So many snapshots of widgets stay, those that were used last. Each is some 25 MB.
const SNAPSHOTS: usize = 3;

/// What the widgets must hear in one step, as a list of JSON.
#[derive(Default)]
struct Events(Vec<u8>);

impl Events {
  fn add(&mut self, event: &impl Serialize) -> Result<()> {
    self.0.push(b',');
    Ok(serde_json::to_writer(&mut self.0, event)?)
  }

  fn takes(&mut self, event: &str) { self.0.push(b','); self.0.extend_from_slice(event.as_bytes()); }

  fn first(&mut self, event: &str) { self.0.splice(..0, iter::once(b',').chain(event.bytes())); }

  fn whole(&mut self) -> &[u8] {
    if let Some(first) = self.0.first_mut() { *first = b'['; } else { self.0.push(b'['); }
    self.0.push(b']');
    &self.0
  }
}

#[derive(Deserialize)]
struct Answer<'a> {
  /// When they want the next step, if nothing comes before.
  clock: Option<f64>,
  #[serde(borrow)]
  calls: Vec<(String, &'a RawValue, &'a RawValue)>,
  /// The whole page, or nothing when it stays as it is.
  #[serde(borrow)]
  page: Option<&'a RawValue>,
}

enum Goes {
  On,
  /// The person closed it, or it cannot go on for this reason.
  Out(String),
  /// The program begins again in this face, and hears when he last touched it.
  Anew(String),
}

struct Window<'a> {
  here: &'a Here<'a>,
  /// The session that he sees, as the widgets named it last. The next sandbox and the next program begin with it.
  session: String,
  interpreter: Interpreter,
  texts: [String; 2],
  sandbox: Sandbox,
  face: Box<dyn Face>,
  painter: Painter,
  hand: Hand,
  link: Link,
  /// The file with what he said and has no answer yet.
  waits: PathBuf,
  room: Room,
  clock: Option<f64>,
  /// Since when he sees the last page that nothing of his came before.
  shown: f64,
  next: Events,
  /// How many sandboxes failed, how many of them soon after another by no fault of a kit, and when the last of these did.
  cuts: u32,
  faults: u32,
  failed: f64,
  /// The sessions that the window left, since it failed in them.
  left: Vec<String>,
  /// The kits in whose code a step was cut. Each is off alone with the code beside it, as the widgets say, and with null until they do.
  off: Map<String, Value>,
  /// The line that keeps what he writes and where he stands, for the next sandbox, until the daemon has it.
  kept: String,
  /// When what moves by itself is drawn next, and the seconds between two pictures, as the widgets say them.
  picture: f64,
  pace: f64,
  /// What a widget asked last that the window could not do.
  wrong: String,
  goes: Goes,
}

/// The kernel of the widgets, and these with those of the kits of furb as one text, each behind its name, so a fault says where it stands.
fn texts(root: &Path) -> Result<[String; 2]> {
  let folder = root.join("crates/furb-client/widgets");
  let read = |name: &str| fs::read_to_string(folder.join(name)).map_err(Fault::at(folder.join(name)));
  let mut names: Vec<String> = fs::read_dir(&folder).map_err(Fault::at(&folder))?.flatten().filter_map(|one| one.file_name().into_string().ok()).filter(|name| Path::new(name).extension() == Some(OsStr::new("py")) && name != "kernel.py").collect();
  names.extend(fs::read_dir(root.join("kits")).into_iter().flatten().flatten().filter_map(|kit| Some(format!("../../../kits/{}/window.py", kit.file_name().to_str()?))).filter(|name| folder.join(name).exists()));
  names.sort_unstable_by_key(|name| (name != "window.py", name != "widgets.py", name.clone()));
  let mut all = String::new();
  for name in names {
    all.extend(["\u{c}", &name, "\n", &read(&name)?, "\n"]);
  }
  Ok([read("kernel.py")?, all])
}

/// A sandbox that has seen nothing yet, out of the snapshot of these texts. One that is missing is made, which takes seconds.
fn fresh(cache: &Path, interpreter: &Interpreter, [kernel, engine]: &[String; 2]) -> Result<Sandbox> {
  let snapshot = snapshot(cache, interpreter.name(), kernel, engine);
  let sandbox = interpreter.open(&Start { memory: None, snapshot: &snapshot, kernel, engine, kits: &[], chance: 0 })?;
  // The clock of its file says when it was used last. One that is open keeps what it holds, also when its file goes.
  let _old = File::open(&snapshot).and_then(|file| file.set_modified(SystemTime::now()));
  let used = |path: &PathBuf| fs::metadata(path).and_then(|file| file.modified()).ok();
  let mut all: Vec<PathBuf> = fs::read_dir(cache).into_iter().flatten().flatten().map(|one| one.path()).filter(|path| path.file_name().is_some_and(|name| name.to_string_lossy().starts_with("window."))).collect();
  all.sort_by_cached_key(used);
  for old in all.iter().rev().skip(SNAPSHOTS) {
    let _gone = fs::remove_file(old);
  }
  Ok(sandbox)
}

fn snapshot(cache: &Path, interpreter: &str, kernel: &str, engine: &str) -> PathBuf {
  let sign = Sha256::new().chain_update(kernel).chain_update([0]).chain_update(engine).finalize();
  let name = sign.iter().take(8).fold(0, |all, byte| all << 8 | u64::from(*byte));
  cache.join(format!("window.{name:016x}.{interpreter}"))
}

/// The command that `own KIT FILE ..` means: that file of the kit as it stands on this computer, whatever another one says of it.
fn own(place: &Place, words: Vec<String>) -> Vec<String> {
  let [first, kit, file, rest @ ..] = &*words else { return words };
  if first != "own" {
    return words;
  }
  let found = [&place.home.0, &place.root].into_iter().map(|at| at.join("kits").join(kit).join(file)).find(|path| path.exists());
  let begins = found.map_or_else(|| ["-cimport sys; exit(sys.argv[1])".to_owned(), format!("the kit {kit} is not on this computer")], |path| ["-B".to_owned(), path.to_string_lossy().into_owned()]);
  ["python3".to_owned()].into_iter().chain(begins).chain(rest.iter().cloned()).collect()
}

/// The program of furb to begin now. An install can have taken away the one by which this window began.
fn program(place: &Place) -> Result<String> { Ok(place.home.goes_on(&place.program)?.to_string_lossy().into_owned()) }

/// When he last touched the page that this process took over, and the programs beside it. A shell can bear the word of another window.
fn handed() -> Option<(f64, Vec<Pid>)> {
  let said = env::var(HANDED).ok()?;
  let mut words = said.strip_prefix(&format!("{} ", process::id()))?.split(' ');
  Some((words.next()?.parse().ok()?, words.filter_map(|id| Pid::from_raw(id.parse().ok()?)).collect()))
}

pub(crate) fn open(here: &Here<'_>) -> Result<()> {
  let place = here.place;
  let cache = &place.cache;
  fs::create_dir_all(cache).map_err(Fault::at(cache))?;
  if env::var_os(HANDED).is_some_and(|how| how == TRIES) {
    let mut sandbox = fresh(cache, &Interpreter::new(&place.interpreter, cache)?.with_fuel(FUEL), &texts(&place.root)?)?;
    let open = json!([["open", {"id": TRIES, "folder": place.root, "width": 120, "height": 40, "cell": null}]]);
    return sandbox.hear(now(), 1, open.to_string().as_bytes()).map(drop).map_err(|(Stopped::Cut(why) | Stopped::Raised(why))| Fault(why));
  }
  if let Some((_, left)) = handed() {
    // They stay children of this process, dead until waited for, as does the daemon if this window began it. A wait for none ends at once.
    let serves = fs::read(place.home.lock()).ok().and_then(|says| Pid::from_raw(i32::from_le_bytes(*says.first_chunk()?)));
    while wait(WaitOptions::NOHANG).is_ok_and(|one| one.is_some()) {}
    for id in left.into_iter().chain(serves) {
      thread::spawn(move || waitpid(Some(id), WaitOptions::empty()));
    }
  }
  // The first link to another machine comes before the terminal is taken, where `ssh` asks, and says all of it when none comes.
  let first = at().filter(|_| handed().is_none() && io::stdin().is_terminal()).map(|_| (hangs(), join(place, true)).1).transpose()?;
  // The terminal at once, so that what he types meanwhile comes as it was typed.
  let (mut face, link, texts) = ((here.face)()?, Link::start(place, first)?, texts(&here.place.root)?);
  let room = face.room();
  let (told, comes) = mpsc::channel::<()>();
  // To compile the interpreter takes seconds, once for each build of it, and a screen with nothing on it reads as a crash.
  let (interpreter, sandbox) = thread::scope(|scope| {
    let work = scope.spawn(|| {
      let _ends = told;
      let interpreter = Interpreter::new(&place.interpreter, cache)?.with_fuel(FUEL);
      fresh(cache, &interpreter, &texts).map(|sandbox| (interpreter, sandbox))
    });
    let (began, mut said) = (Instant::now(), None);
    while comes.recv_timeout(LOADS) == Err(RecvTimeoutError::Timeout) {
      // It stands anew after each turn of a phone, and its time says that it lives.
      let now = Some((began.elapsed().as_secs(), face.room()));
      if now != said && handed().is_none() {
        face.does(Act::Waits(format!("Getting furb ready  {}s\nonce for each new version", began.elapsed().as_secs())))?;
        said = now;
      }
    }
    work.join().unwrap_or_else(|_| Err(Fault("the interpreter of the window did not begin".to_owned())))
  })?;
  let mut window = Window {
    here, session: here.session.to_owned(), interpreter, texts, sandbox, face, painter: Painter::default(), hand: Hand::default(), link, waits: PathBuf::new(), room, clock: None, shown: 0.0, next: Events::default(), cuts: 0, faults: 0, failed: 0.0, left: Vec::new(), off: Map::new(), kept: String::new(),
    picture: 0.0, pace: 0.1, wrong: String::new(), goes: Goes::On,
  };
  window.begin()?;
  window.live()?;
  window.link.end();
  let Window { goes, mut face, session, link, .. } = window;
  match goes {
    Goes::Anew(touched) => {
      let program = program(place)?;
      let left = link.runs.iter().map(u32::to_string).collect::<Vec<_>>().join(" ");
      face.does(Act::Over)?;
      drop(face);
      Err(Fault::at(&program)(Command::new(&program).args(here.words).args(Some(session).filter(|name| !name.is_empty())).env(HANDED, format!("{} {touched} {left}", process::id())).exec()))
    }
    Goes::Out(why) if !why.is_empty() => Err(Fault(why)),
    Goes::Out(_) | Goes::On => Ok(()),
  }
}

impl Window<'_> {
  /// What a new sandbox hears first. Its name is in the key of each line that it sends, and two lines with one key count once.
  fn begin(&mut self) -> Result<()> {
    self.face.does(Act::Asks)?;
    let id = format!("{:x}{:x}.{}", process::id(), now().to_bits() >> 12, self.cuts);
    let (room, at) = (self.room, at());
    // The folder in which he stands is one of this machine.
    let folder = if at.is_some() { PathBuf::new() } else { env::current_dir()? };
    let (mut waits, torn) = self.waited(&id);
    waits.extend(serde_json::from_str::<Option<Value>>(&mem::take(&mut self.kept)).ok().flatten());
    // When it is no kit, the second fault in a row takes all of them off for a while.
    let bare = if self.faults > 1 && now() - self.failed < CALM { CALM } else { 0.0 };
    self.next.add(&("open", json!({"id": id, "waits": waits, "session": self.session, "at": at, "far": env::var_os("SSH_CONNECTION").is_some(), "lent": env::var_os("FURB_LENT").is_some(), "root": self.here.place.root, "folder": folder, "width": room.wide, "height": room.high, "cell": room.cell, "off": self.off, "left": self.left, "bare": bare, "parts": self.face.parts(), "touched": handed().filter(|_| self.cuts == 0).map(|(touched, _)| touched)})))?;
    torn.iter().try_for_each(|path| self.next.add(&("note", format!("what waited here from before cannot be read, so a message of yours can be lost. It stands in {}", path.display()))))
  }

  /// The lines that wait in the files of other windows, such as killed ones, for that of this one. What cannot be read stays, and is named.
  fn waited(&mut self, id: &str) -> (Vec<Value>, Vec<PathBuf>) {
    // What he said to another machine, or as somebody else, is for no other daemon.
    let whose: String = [at(), env::var("FURB_AS").ok()].into_iter().flatten().collect();
    let folder = self.here.place.home.0.join("waits").join(whose);
    let mut files: Vec<_> = fs::read_dir(&folder).into_iter().flatten().flatten().map(|one| one.path()).filter(|path| path.is_file() && path.extension() != Some(OsStr::new("torn"))).filter_map(|path| Some((path.metadata().ok()?.modified().ok()?, path))).collect();
    files.sort_unstable();
    let (mut lines, mut torn) = (Vec::new(), Vec::new());
    for (_, path) in &files {
      if let Some(those) = fs::read(path).ok().and_then(|text| serde_json::from_slice::<Vec<Value>>(&text).ok()) {
        lines.extend(those);
      } else if path.extension() == Some(OsStr::new("json")) && fs::rename(path, path.with_extension("torn")).is_ok() {
        torn.push(path.with_extension("torn"));
      }
    }
    self.waits = folder.join(format!("{id}.json"));
    if self.keeps(&json!(lines).to_string()).is_ok() {
      for (_, path) in files {
        drop(fs::remove_file(path));
      }
    }
    (lines, torn)
  }

  /// Puts the lines that wait into the file of this window in one step, and takes it away with the last one.
  fn keeps(&self, lines: &str) -> Result<()> {
    if lines == "[]" {
      return fs::remove_file(&self.waits).or_else(|why| if why.kind() == io::ErrorKind::NotFound { Ok(()) } else { Err(why) }).map_err(Fault::at(&self.waits));
    }
    let new = self.waits.with_extension("new");
    // It makes no home that somebody deleted.
    fs::metadata(&self.here.place.home.0).and_then(|_| fs::create_dir_all(new.parent().unwrap_or(&new))).and_then(|()| File::create(&new)).and_then(|mut file| file.write_all(lines.as_bytes()).and_then(|()| Ok(fsync(&file)?))).and_then(|()| fs::rename(&new, &self.waits)).map_err(Fault::at(&new))
  }

  fn live(&mut self) -> Result<()> {
    let (mut bump, mut events) = (Bump::new(), Events::default());
    while matches!(self.goes, Goes::On) {
      bump.reset();
      self.wait(&mut events, &bump)?;
      // What he does comes before all that the daemon has to say.
      if !events.0.is_empty() {
        self.step(&mut events, &bump)?;
      }
      mem::swap(&mut events, &mut self.next);
      self.link.hears(&mut events)?;
      self.hand.passed(&self.painter, &mut events)?;
      if !events.0.is_empty() || [self.clock, self.painter.tells].into_iter().flatten().any(|due| due <= now()) {
        self.step(&mut events, &bump)?;
      }
      self.painter.time = now();
      if mem::take(&mut self.hand.redraw) || self.painter.lives() && self.picture <= self.painter.time {
        self.picture = self.painter.time + self.pace;
        self.face.shows(&self.painter.again())?;
      }
    }
    // Behind `rests` the widgets never opened.
    if self.faults > FAULTS {
      return Ok(());
    }
    events.add(&["goes"])?;
    self.step(&mut events, &bump)
  }

  /// Waits until something came or is due, and gives what the person did.
  fn wait(&mut self, events: &mut Events, arena: &Bump) -> Result<()> {
    let at = now();
    let dues = [self.clock, self.painter.tells, self.hand.due(), self.face.due(), (self.link.more || !self.next.0.is_empty()).then_some(at), self.painter.lives().then_some(self.picture)];
    let most = Timespec::try_from(Duration::from_secs_f64((dues.into_iter().flatten().fold(at + LOOK, f64::min) - at).max(0.0)))?;
    let [keys, ends] = self.face.waits().map(|one| PollFd::from_borrowed_fd(one, PollFlags::IN));
    let mut all = [keys, ends, PollFd::new(&self.link.wakes, PollFlags::IN)];
    match poll(&mut all, Some(&most)) {
      Ok(_) | Err(Errno::INTR) => {}
      Err(why) => return Err(Fault::at("the terminal")(why)),
    }
    let [keys, ..] = &all;
    let came = !keys.revents().is_empty();
    if now() - self.shown > STILL {
      self.painter.seen = self.painter.seen.max(self.shown);
    }
    let Some(inputs) = self.face.read(came, arena) else {
      self.goes = Goes::Out(String::new());
      return Ok(());
    };
    for (count, input) in inputs.into_iter().enumerate() {
      // A held key or a flick brings a hundred at once, and each can cost a whole list: a dozen share the fuel of one step.
      if count % 12 == 0 && !events.0.is_empty() {
        self.step(events, arena)?;
      }
      match input.what {
        "draws" | "resized" => self.sized()?,
        "turned" => self.face.does(Act::Asks)?,
        "event" => events.takes(input.text),
        _ => {
          self.hand.redraw |= input.what == "few";
          // A terminal that does not tell when it turns light or dark is asked each time that a person comes back to it.
          if input.what == "focused" && !input.text.is_empty() {
            self.face.does(Act::Asks)?;
          }
          self.hand.said(input, &mut self.painter, events)?;
        }
      }
    }
    self.painter.seen = now();
    self.hand.moved(&mut self.painter, &mut *self.face, events)
  }

  /// Takes the size of the face. What it tells of its cells once it draws images moves nothing.
  fn sized(&mut self) -> Result<()> {
    let room = self.face.room();
    let had = mem::replace(&mut self.room, room);
    if (Room { cell: room.cell, ..had }) != room {
      self.next.add(&("size", room.wide, room.high))?;
    }
    if had.cell != room.cell {
      self.next.add(&("cell", room.cell))?;
    }
    Ok(())
  }

  fn step(&mut self, events: &mut Events, arena: &Bump) -> Result<()> {
    if let Some(news) = self.painter.news() {
      events.first(news);
    }
    let said = self.sandbox.hear(now(), i64::try_from(self.sandbox.spent()).unwrap_or(i64::MAX), events.whole()).map(|text| &*arena.alloc_str(text));
    let answer = said.and_then(|text| serde_json::from_str::<Answer<'_>>(text).map_err(|why| Stopped::Raised(why.to_string())));
    let Answer { clock, calls, page } = match answer {
      Ok(answer) => answer,
      Err(Stopped::Cut(why) | Stopped::Raised(why)) => return self.fails(&why, events),
    };
    events.0.clear();
    // A widget that asks to be drawn without end takes the machine from nobody, while what moves by itself costs no widget.
    self.clock = clock.map(|at| at.max(now() + self.pace.max(1.0 / 30.0)));
    for (kind, one, more) in calls {
      // A widget that asks so at each step would make a new step by each word on it.
      if let Err(why) = self.call(&kind, one.get(), more.get(), arena) && self.wrong != why.0 {
        self.next.add(&("note", format!("a window cannot do {kind}: {why}")))?;
        self.wrong = why.0;
      }
    }
    let Some(page) = page else { return Ok(()) };
    self.painter.time = now();
    self.picture = self.painter.time + self.pace;
    let Some(page) = self.painter.frame(Tree::of(page.get(), arena)?, self.room, self.hand.redraw, arena)? else {
      self.hand.slides();
      self.hand.redraw = true;
      return self.step(events, arena);
    };
    // What waits there already was struck on the page of before, however long a slow machine drew this one.
    if poll(&mut self.face.waits().map(|one| PollFd::from_borrowed_fd(one, PollFlags::IN)), Some(&Timespec::default())) == Ok(0) {
      self.shown = now();
    }
    self.face.shows(&page)?;
    if self.painter.moved != 0 {
      self.hand.slides();
    }
    self.hand.redraw = false;
    Ok(())
  }

  /// The kit whose code ran as the last step ended, which the memory of the sandbox still says.
  fn runs(&self) -> Option<String> {
    let mut names = self.sandbox.memory().windows(NAMED).filter_map(|place| place.strip_prefix(RUNS)).map(|name| name.split(|sign| *sign == 0).next().unwrap_or_default());
    names.find(|name| !name.is_empty() && *name != b"furb" && name.iter().all(|sign| sign.is_ascii_alphanumeric() || b"-_".contains(sign))).and_then(|name| String::from_utf8(name.to_vec()).ok())
  }

  /// A step with no answer: the page stays until the widgets stand in a new sandbox. A kit in whose code it ended goes off alone.
  fn fails(&mut self, why: &str, events: &mut Events) -> Result<()> {
    let mut typed: Vec<Value> = serde_json::from_slice(&mem::take(&mut events.0)).unwrap_or_default();
    let kit = self.runs().filter(|kit| self.off.get(kit) != Some(&Value::Null));
    typed.retain(|one| kit.is_some() && matches!(one[0].as_str(), Some("type" | "paste")));
    self.cuts += 1;
    if kit.is_none() {
      self.faults = if now() - self.failed < CALM { self.faults + 1 } else { 1 };
      self.failed = now();
    }
    let place = kit.as_ref().map_or_default(|kit| format!(", in the kit {kit}"));
    self.notes(&format!("{place}: {why}"))?;
    let last = why.lines().last().unwrap_or_default().split(" with no `await`").next().unwrap_or_default();
    let leaves = kit.is_none() && self.faults >= FAULTS;
    if leaves && !self.session.is_empty() {
      self.left.push(mem::take(&mut self.session));
    }
    self.next.0.clear();
    self.sandbox = fresh(&self.here.place.cache, &self.interpreter, &self.texts)?;
    self.link.anew();
    let alone = kit.is_some();
    self.off.extend(kit.map(|kit| (kit, Value::Null)));
    self.begin()?;
    typed.iter().try_for_each(|one| self.next.add(one))?;
    if leaves && self.faults > FAULTS {
      return self.rests(last);
    }
    let did = if leaves { "could not show that session, so it left it. Its agents go on, and the list of sessions opens it again" } else { "failed and began again" };
    if alone { Ok(()) } else { self.next.add(&("note", format!("the window {did}: {last}"))) }
  }

  /// No session can be shown: says so with no widget, until a key of his tries again or closes the window.
  fn rests(&mut self, why: &str) -> Result<()> {
    let kept = "Your agents go on, and your draft is kept.";
    let ends = Goes::Out(format!("the window closed, since it failed {} times in a row: {why}\n{kept} `furb` opens it again, and `furb NAME` another session. What failed stands in {}", self.faults, self.here.place.home.faults().display()));
    // An app says this in its own window, and begins again at his enter.
    if self.face.parts() {
      self.goes = ends;
      return Ok(());
    }
    loop {
      let short: String = why.chars().filter(|sign| !sign.is_control()).take(self.face.room().wide).collect();
      self.face.does(Act::Waits(format!("The window failed {} times in a row\n{short}\n\n{kept}\nenter tries again   ctrl+c closes", self.faults)))?;
      let (arena, mut all) = (Bump::new(), self.face.waits().map(|one| PollFd::from_borrowed_fd(one, PollFlags::IN)));
      match poll(&mut all, None) {
        Ok(_) | Err(Errno::INTR) => {}
        Err(why) => return Err(Fault::at("the terminal")(why)),
      }
      let came = !all[0].revents().is_empty();
      let Some(inputs) = self.face.read(came, &arena) else {
        self.goes = Goes::Out(String::new());
        return Ok(());
      };
      for input in inputs {
        match (input.what, input.text) {
          ("key", "ctrl+c") => {
            self.goes = ends;
            return Ok(());
          }
          ("key", "enter") => {
            (self.faults, self.hand.redraw) = (FAULTS - 1, true);
            return self.sized();
          }
          _ => {}
        }
      }
    }
  }

  /// Keeps a fault in the home by one write, or two windows tear it. A furb that does not start seeks its own there, past each `note: `.
  fn notes(&self, why: &str) -> Result<()> {
    let faults = self.here.place.home.faults();
    let line = format!("note: {:.0} the window of {}, session {}{}\n", now(), self.here.place.root.display(), self.session, why.trim_end().replace('\n', " "));
    File::options().create(true).append(true).open(&faults).and_then(|mut file| file.write_all(line.as_bytes())).map_err(Fault::at(&faults))
  }

  fn call(&mut self, kind: &str, one: &str, more: &str, arena: &Bump) -> Result<()> {
    let text = || Tree::of(one, arena).map(Tree::text);
    match kind {
      "send" => self.link.give(one),
      "waits" => self.keeps(one)?,
      "keeps" => one.clone_into(&mut self.kept),
      "off" => self.off = serde_json::from_str(one)?,
      "session" => {
        text()?.clone_into(&mut self.session);
        self.painter.leaves();
      }
      "pace" => self.pace = serde_json::from_str(one)?,
      "theme" => self.painter.dress(Tree::of(one, arena)?),
      "act" => self.face.does(serde_json::from_str(one)?)?,
      "becomes" => self.becomes(serde_json::from_str(one)?)?,
      "editor" => self.edits(text()?)?,
      "start" => self.link.starts(text()?, &own(self.here.place, serde_json::from_str(more)?))?,
      "give" => self.link.says(text()?, more)?,
      "anew" if one == "true" => self.link.starts("anew", &["env".to_owned(), format!("{HANDED}={TRIES}"), program(self.here.place)?])?,
      "anew" => self.goes = Goes::Anew(one.to_owned()),
      "fault" => drop(self.notes(&format!(": {}", text()?))),
      "quit" => self.goes = Goes::Out(text()?.to_owned()),
      _ => return Err(Fault("nothing here has that name".to_owned())),
    }
    Ok(())
  }

  /// Gives the face to a program, of which `furb` is this very one.
  fn becomes(&mut self, mut words: Vec<String>) -> Result<()> {
    if let Some(first) = words.first_mut().filter(|first| *first == "furb") {
      *first = program(self.here.place)?;
    }
    self.lends(Act::Becomes(words))
  }

  /// Another program has the face until it ends. All of the page is drawn anew then.
  fn lends(&mut self, act: Act) -> Result<()> {
    let done = self.face.does(act);
    self.hand.redraw = true;
    self.sized()?;
    done
  }

  /// Lets him write a text in his own editor. The file goes once its words are here, and stays when the editor failed.
  fn edits(&mut self, text: &str) -> Result<()> {
    let path = self.here.place.home.0.join(format!("edit.{}.md", process::id()));
    fs::write(&path, text).map_err(Fault::at(&path))?;
    let done = self.lends(Act::Edit(path.clone())).and_then(|()| fs::read_to_string(&path).map_err(Fault::at(&path)));
    match done {
      Ok(said) => {
        self.next.add(&("edited", said.trim_end_matches('\n')))?;
        fs::remove_file(&path).map_err(Fault::at(&path))
      }
      Err(why) => self.next.add(&("note", format!("{why}, so your message is as it was. What you saved stands in {}", path.display()))),
    }
  }
}
