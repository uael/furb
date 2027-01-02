//! What follows from each thing that happens. It owns how all sessions stand, and touches no disk, no process and no clock: what happened
//! comes in, and what is to be done goes out.

use self::fleet::Far;
use crate::{jobs::STOPPED, kits::Offers, looks, looks::Of, settings::text, site::{FULL, Info, TWICE, wrong}, stand::{Open, Stand, head}, trees::made, work::{AWAY, Body, Came, Stepped}};
use furb_log::{Entry, row_of};
use furb_machine::{files::{Places, digest}, here};
use furb_protocol::{Account, Command, Does, Git, Hello, Kit, Line, May, Origin, Page, Person, Stands, State, Stuck, Told, What, Word, Wrong};
use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet}, mem, path::{Path, PathBuf}, time::{Duration, SystemTime}};

pub(crate) mod fleet;

/// A session that hears nothing for so many seconds lets its Python go, unless somebody looks at it.
const STAYS: f64 = 10.0;
/// A session that cannot go on tries again after so many seconds, and after so many more each time: only its log knows whether it has work.
const AGAIN: f64 = 15.0;
/// So many sessions keep their Python at once, though they have nothing to do, and so many compute at once for people who wait.
pub(crate) const MOST: usize = 24;
/// So many seconds pass between two looks at the settings and the kits, while somebody uses them.
const WATCH: f64 = 1.0;
/// So many for a face that nobody looks at.
const SELDOM: f64 = 15.0;
/// For so many seconds the accounts count as they were when a face comes.
const OFFERS: f64 = 60.0;
/// So many while somebody stays there.
const FRESH: f64 = 300.0;
/// So many seconds pass between two looks at a repository where no agent did anything, while somebody is there.
const GIT: f64 = 30.0;
const HOUR: f64 = 3600.0;
/// The log alone stays of a session that somebody ended so many seconds ago.
const DAY: f64 = 24.0 * HOUR;
/// So many sessions of a project are asked what a person said there.
const NEAR: usize = 40;
/// After so many seconds with no word from his face a person counts as gone.
const HERE: f64 = 35.0;
/// What each window of him reads while something that a crash met is still paused.
const STILL: &str = "furb ended, and nobody had asked for it. What was at work is paused: ctrl+z lets a session go on";

#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub(crate) enum Whom {
  Face(u64),
  /// What came about by itself, such as a session that the disk did not let go.
  Nobody,
  /// A call `furb` of a session, by the id of that and the name of the call.
  Call(String, String),
}

pub(crate) enum Happened {
  Joined { face: u64, who: String },
  Left { face: u64 },
  Line { whom: Whom, line: Line },
  Stepped { id: String, body: Option<Box<Body>>, stepped: Box<Stepped> },
  Rested { id: String },
  /// Its past is played again, and has come so many hundredths far.
  Opens { id: String, part: usize },
  Came { id: String, came: Came },
  /// Something for each face that follows a session, which no row holds.
  Follows { id: String, told: Told },
  /// How far the work on an open call is by now.
  Goes { id: String, name: String, goes: Goes },
  Notice(String),
  /// Another program of furb stands on the disk than the one that serves.
  Newer(String),
  /// The past for a face that opened a session, and what its commands wrote that still run.
  Opened { face: u64, id: String, again: bool, page: Page, commands: Option<Value>, wrote: Vec<Told> },
  /// A session has its folder, the model that the settings chose if nobody named one, the last row of its past when it is a copy, and whether its files came from another machine.
  Begun { whom: Whom, key: String, chosen: String, row: i64, info: Info, project: PathBuf, far: bool },
  Answered { whom: Whom, told: Told },
  Watched(Option<Box<Watched>>),
  Due,
  /// What git says of a folder, and how many seconds that took.
  Git { folder: PathBuf, git: Option<Git>, took: f64 },
  Offers(Offers),
  Tick,
  /// The files of who said a line went to another machine: the line as it goes there, and their commit.
  Sent { at: String, key: String, told: Result<(Line, String), String> },
  /// What an agent reads of the files that came back with an answer.
  Fetched { at: String, key: String, told: Result<String, String> },
  /// The link of its own by which git carries files to or from a machine failed, so what waited for them goes again.
  Dropped { at: String, key: String, why: String },
  /// What a link to another machine says, or why it ended.
  Linked { link: u64, told: Result<Box<Told>, String> },
}

pub(crate) struct Watched {
  pub(crate) changed: bool,
  pub(crate) kits: Vec<Kit>,
  pub(crate) limits: Limits,
  pub(crate) wrong: Faults,
  /// The projects whose folder has another name or place by now.
  pub(crate) moved: Vec<(String, PathBuf)>,
}

pub(crate) enum Act {
  Tell { face: u64, told: Told },
  /// Lets a session hear what came. With `first` a person waits for it.
  Step { info: Info, stand: Stand, body: Option<Box<Body>>, came: Vec<Came>, first: bool },
  /// A person waits by now for a session that has something to do, so what its kits look up goes first too.
  First(String),
  Rest { info: Info, stand: Stand, body: Box<Body> },
  Start { info: Info, name: String, model: String, his: bool },
  /// Stops a call. A reply that names a model for `anew` begins again with that.
  Stop { id: String, name: String, anew: Option<String> },
  Hold { id: String, name: String, on: bool },
  Open { face: u64, info: Info, after: Option<i64>, most: usize, row: i64, commands: i64, runs: Vec<String> },
  Look { whom: Whom, line: Line, of: Box<Of> },
  /// Tells what came of a word by now, under the key with which it was said.
  Recall { whom: Whom, key: String, info: Info, row: i64 },
  /// Finds the project of a new session, makes its worktree, for the files that came as `origin` or as a new `tree`, and copies the past of another one, which has this model, up to a row.
  Begin { whom: Whom, key: String, info: Info, copy: Option<(String, Option<i64>, String)>, origin: Option<Origin>, tree: bool },
  /// Brings the files of a session to another machine, before the line of it that needs them there, if they are of the repository `to`.
  Sends { at: String, key: String, line: Line, info: Info, to: Option<PathBuf> },
  /// Brings back what a session there made of them, by its id and its name.
  Fetches { at: String, key: String, info: Info, name: String, value: Value },
  /// Links with another machine after so many seconds.
  Link { link: u64, at: String, after: f64 },
  Unlink(u64),
  Pass { link: u64, line: Line },
  Remove { info: Info, top: PathBuf, whom: Whom, key: String },
  /// Looks whether a file changed that these sessions read from, or one of these projects has another folder.
  Watch { all: Vec<Info>, projects: BTreeMap<String, PathBuf> },
  /// Asks git about the folder of a session.
  Git(Info),
  Settings(Info),
  Spare(String),
  /// Takes away what a session left on the disk for no use. Of one that is `away` for so many seconds no thread has anything meanwhile.
  Tidy { info: Info, stand: Stand, away: Option<f64> },
  /// Packs what these sessions have from before their last cut, each by its id with the row of that, and whether nobody waits for its log.
  Pack(Vec<(String, i64, bool)>),
  Offers(f64),
  Login { face: u64, key: String, service: String, name: String },
  Program { face: u64, key: String, info: Info, kit: String, file: String, words: Vec<String> },
  Types { face: u64, key: String, of: String, text: String },
  Put(Info, Option<Box<Stand>>),
  Note { who: String, name: String, value: Value },
  /// Tells a face all that is kept for its person. What came for him before stands in it, and what comes later is told behind it.
  Notes { face: u64, who: String },
  Allow { who: String, project: String, may: Option<May> },
  /// Ends the daemon once this face has its answer. Without it he would say it to the next one too.
  End { face: u64 },
}

#[derive(Default)]
enum Phase {
  #[default]
  Away,
  /// A thread has it, and while that opens it so many hundredths of its past have played.
  Busy(Option<usize>),
  /// It has nothing to do, and lets its Python go at this moment.
  Ready { until: f64, body: Option<Box<Body>> },
  Halted { why: String, until: f64 },
  /// The daemon ended several times in a row as it opened. It opens again at this moment, whatever comes for it.
  Apart { why: String, until: f64 },
}

/// How far the work on an open call is. No log holds it, since a start of the daemon begins each open call again.
pub(crate) enum Goes {
  /// It has no place yet, for this reason, and each look tries it again.
  Waits(Stuck),
  /// Somebody has it. With a reason it does not get on, as while no model can answer.
  Runs(Option<Stuck>),
}

impl Goes {
  const fn stuck(&self) -> Option<&Stuck> {
    match self {
      Self::Waits(stuck) | Self::Runs(Some(stuck)) => Some(stuck),
      Self::Runs(None) => None,
    }
  }
}

#[derive(Default)]
struct Session {
  info: Info,
  top: PathBuf,
  stand: Stand,
  phase: Phase,
  again: f64,
  /// What came and is in no log yet.
  inbox: Vec<Came>,
  /// It was put away just now, so what still ends there is no work.
  ends: bool,
  /// How far each open call is, by its row: one that is not here is new. A step gives the stand back as it was, so this stands beside it.
  calls: BTreeMap<i64, Goes>,
  /// The rows of its outbox that others have by now.
  heard: BTreeSet<i64>,
  /// Who follows it. One that still waits for the past keeps here what came meanwhile.
  faces: BTreeMap<u64, Option<Vec<Told>>>,
  commands: Vec<Command>,
  prints: BTreeMap<String, (Whom, String)>,
  leaves: Option<(Whom, String, Option<i64>)>,
  /// When its second copy was made last, and up to which row.
  spared: (f64, i64),
  shown: String,
}

/// What is wrong, each with the ids of the projects that it concerns, an empty one for furb.
pub(crate) type Faults = Vec<(Wrong, BTreeSet<String>)>;

#[derive(Default)]
struct Face {
  who: String,
  /// When it said last that a person looks at it.
  here: f64,
  /// The projects whose list it follows: all for an empty name.
  list: Option<String>,
  wrong: Option<Vec<Wrong>>,
}

#[derive(Clone, Debug, Default)]
pub(crate) struct Limits {
  /// Of all, or 0.
  pub(crate) most: u64,
  /// Of the models whose names begin so.
  pub(crate) models: BTreeMap<String, u64>,
  pub(crate) names: BTreeMap<String, String>,
  /// The other machines that he added, each with the stamp of the way that a kit laid for it, if one did.
  pub(crate) machines: BTreeMap<String, Option<(u64, SystemTime)>>,
  /// Whether they may begin sessions here.
  pub(crate) takes: bool,
  /// Whether the disk has no room for anything new.
  pub(crate) full: bool,
}

struct Waits {
  whom: Whom,
  key: String,
  ask: bool,
  run: bool,
}

#[derive(Default)]
pub(crate) struct Core {
  hello: Hello,
  roots: Places,
  sessions: BTreeMap<String, Session>,
  projects: BTreeMap<String, PathBuf>,
  /// Each one with his project, or none for all, and his right. Who lost it stays with none, so that what he began ends also after a kill.
  people: Vec<(String, String, Option<May>)>,
  faces: BTreeMap<u64, Face>,
  waits: BTreeMap<String, Waits>,
  /// When it looked last whether a setting or a kit changed.
  looked: f64,
  gits: Gits,
  /// Until when no other look begins while the last one has no end, since one can hang.
  out: f64,
  offered: f64,
  tidied: f64,
  kits: Vec<Kit>,
  accounts: Vec<Account>,
  limits: Limits,
  wrong: Faults,
  /// Which sessions a crash met at work that did not go on since.
  still: BTreeSet<String>,
  gone: BTreeMap<String, f64>,
  /// The other machines by their names, and each link to one with the face for which it is, if for one.
  far: BTreeMap<String, Far>,
  links: BTreeMap<u64, (String, Option<u64>)>,
  linked: u64,
  /// The program that a restart would take, when it is another one.
  newer: Option<String>,
  shown: Vec<Person>,
  acts: Vec<Act>,
}

/// Why a name reaches nobody.
const SEVERAL: &str = "several sessions are meant by";

/// Where a name leads: to the id of a session here, or to a machine and an id there, or a name that its daemon tells.
#[derive(PartialEq)]
enum To { Here(String), There(String, String) }

/// The folder in which the name of a session is alone: its worktree, or that of its project, also where furb made one for it alone.
fn alone<'a>(info: &'a Info, top: &'a Path) -> &'a Path { if info.tree.as_os_str().is_empty() || fleet::grown(&info.id, &info.tree) { top } else { &info.tree } }

/// The folder in which its name has to be the only one, or none for all of this machine: who began one from another machine calls it by its
/// name and this machine, wherever it works, and one with no folder has no other.
fn among<'a>(info: &'a Info, top: &'a Path, far: bool) -> Option<&'a Path> {
  let all = far || fleet::grown(&info.id, &info.tree) || info.by.find('@').is_some_and(|at| at > 0) || info.folder.ends_with(format!("{}/no-folder", info.id));
  (!all).then(|| alone(info, top))
}

/// Whether this is the id of a session, which no session has as its name.
pub(crate) fn is_id(name: &str) -> bool { name.len() == 16 && name.bytes().all(|sign| sign.is_ascii_hexdigit()) }

/// What ends a name at the begin of a message, or parts two of them.
fn parts(sign: char) -> bool { sign.is_whitespace() || ",:;".contains(sign) }

/// The id of the session for which words are that begin with it as a window writes one behind @, `@review notes (session ID of PLACE)`, and
/// the words behind it. A second @ behind what parts two names begins another one, as in `SESSION` of the widgets, so the first has no id.
fn meant_in(text: &str) -> Option<(&str, &str)> {
  let (name, rest) = text.strip_prefix('@')?.split_once(" (session ")?;
  let (id, place) = rest.split_once(" of ")?;
  let one = !name.contains(['(', ')', '\n']) && !name.rsplit('@').skip(1).any(|part| part.ends_with(parts));
  let (_, rest) = place.split_once(')')?;
  (one && is_id(id)).then_some((id, rest))
}

/// When git is asked next about each folder, whether an answer is still out, since one can hang, and what it said last.
type Gits = BTreeMap<PathBuf, (f64, bool, Option<Git>)>;

impl Session {
  fn works(&self, row: i64) -> bool { matches!(self.calls.get(&row), Some(Goes::Runs(_))) }

  fn stands(&self, gits: &Gits) -> Stands {
    let stand = &self.stand;
    let (mut does, mut why, mut on, mut until, mut since) = (stand.does(), String::new(), String::new(), None, stand.since);
    let asked = stand.open.values().find(|one| one.asks_people());
    if let Phase::Halted { why: halted, .. } | Phase::Apart { why: halted, .. } = &self.phase {
      (does, why) = (Does::Halted, halted.clone());
    } else if let Phase::Busy(Some(part)) = self.phase {
      (does, why) = (Does::Opens, format!("{part}%"));
    } else if self.away() {
      does = Does::Ended;
    } else if does == Does::Waits && let Some((row, one)) = stand.waits() {
      why = if one.text.is_empty() { format!("{}{row}", one.kind) } else { head(&one.text, 200) };
      on.clone_from(&one.to);
      since = one.since;
    } else if does == Does::Asks && let Some(one) = asked {
      since = one.since;
    } else if does == Does::Waits {
      // An hour as it stands on the wall of its person, or the program that waits for another one.
      let day = stand.sleeps.and_then(|at| Duration::try_from_secs_f64(at + f64::from(stand.zone)).ok()).map(|at| at.as_secs() / 60 % 1440);
      why = day.map_or_else(|| stand.running.keys().find(|name| !name.starts_with("first")).cloned().unwrap_or_default(), |at| format!("{:02}:{:02}", at / 60, at % 60));
      until = stand.sleeps;
    } else if does == Does::Works && let Some(one) = self.calls.values().find_map(Goes::stuck) {
      (why, until) = (one.why.clone(), one.until);
    }
    Stands {
      id: self.info.id.clone(), name: self.info.name.clone(), at: String::new(), project: self.info.project.clone(), folder: self.info.folder.clone(), top: self.top.clone(), tree: self.info.tree.clone(), made: made(&self.info).then_some(self.stand.setup), git: gits.get(&self.info.folder).and_then(|one| one.2.clone()), by: self.info.by.split('@').next().filter(|id| is_id(id)).unwrap_or(&self.info.by).to_owned(), does, why, away: None, on, until, since, began: if stand.began > 0.0 { stand.began } else { since }, born: self.info.born, last: stand.last,
      first: stand.first.clone(), said: stand.said.clone(), question: asked.map_or_default(|one| one.text.clone()),
      model: if stand.model.is_empty() { self.info.model.clone() } else { stand.model.clone() }, used: stand.used, cached: stand.cached, written: stand.written, lasts: stand.lasts, window: stand.window, cost: stand.cost, tokens: stand.tokens,
    }
  }

  /// Where a path of its agent is on the disk, as `.` for the folder in which its next command runs. That folder can begin with `~` or
  /// `$FURB_ROOT`, so nothing else joins a path to it.
  fn real(&self, roots: &Places, path: &str) -> PathBuf { self.info.places(roots).real(&self.stand.cwd, path).components().collect() }

  fn state(&self, roots: &Places, gits: &Gits, unread: BTreeSet<i64>) -> State {
    let mut runs = self.stand.runs();
    for one in &mut runs {
      one.stuck = row_of(&one.name).and_then(|row| self.calls.get(&row)?.stuck().cloned());
    }
    State { stands: self.stands(gits), cwd: self.real(roots, "."), lies: PathBuf::new(), runs, asks: self.stand.asks(), owes: self.stand.owes.iter().filter_map(|name| self.stand.asked.get(name).cloned()).collect(), held: self.stand.held.clone(), clock: self.stand.clock, commands: self.commands.clone(), row: self.stand.row, read: self.stand.read, unread, cuts: self.stand.cuts.clone() }
  }

  /// Whether a person waits for what it does next: he looks at it, or his word is the last that came.
  fn first(&self) -> bool {
    let his = |key: &String| key.starts_with('@');
    !self.faces.is_empty() || !self.prints.is_empty() || self.stand.asked.values().any(his) || self.inbox.iter().filter_map(|came| came.key.as_ref()).any(his)
  }

  /// Whether a change of a setting or a kit acts on it at once, and not when it wakes.
  fn watched(&self) -> bool { !self.away() && (!self.faces.is_empty() || !matches!(self.phase, Phase::Away) || self.seeks()) }

  /// Whether a reply of it still waits for the first word of a model.
  fn seeks(&self) -> bool { self.stand.open.values().any(|open| open.kind == "reply" && !open.began) }

  /// Whether somebody put it away and nothing works there.
  fn away(&self) -> bool { self.info.ended && (self.ends || self.stand.rested()) }

  /// When its agent wants to be woken. One that was put away is woken only for a program that runs.
  fn clock(&self) -> Option<f64> { self.stand.clock.filter(|_| !self.info.ended || !self.stand.running.is_empty()) }

  fn tree(&self) -> &Path { alone(&self.info, &self.top) }

  /// Whether its folder is this one, by any end of its path.
  fn lies(&self, end: &str) -> bool { !end.is_empty() && self.tree().ends_with(end) }

  /// Whether a name means it: its id, its own, one of before, which its agent has until it hears the new one, or that with its folder.
  fn bears(&self, name: &str) -> bool { [&self.info.id, &self.info.name, &self.stand.name].into_iter().chain(&self.stand.was).any(|one| one == name) || name.strip_prefix(&*self.info.name).and_then(|end| end.strip_prefix('@')).is_some_and(|end| self.lies(end)) }

  fn next(&self) -> Option<f64> {
    let clock = self.clock();
    match &self.phase {
      Phase::Busy(_) => None,
      Phase::Away => clock,
      Phase::Ready { until, body } => {
        let rests = if body.as_ref().is_some_and(|body| body.dear()) { 0.0 } else { *until };
        Some(clock.unwrap_or(rests).min(rests))
      }
      Phase::Halted { until, .. } | Phase::Apart { until, .. } => Some(*until),
    }
  }
}

/// The commands of all kits as data, from the parameters as Python writes them.
fn commands(kits: &Value) -> Vec<Command> {
  let mut all = Vec::new();
  for (kit, one) in kits.as_object().into_iter().flatten() {
    for (name, told) in one.as_object().into_iter().flatten() {
      let words = told[0].as_array().into_iter().flatten().filter_map(Value::as_str).map(word).collect();
      all.push(Command { name: name.clone(), kit: kit.clone(), about: text(told, 1), words });
    }
  }
  all
}

fn word(text: &str) -> Word {
  let name: String = text.chars().take_while(|c| !matches!(c, ':' | '=')).collect();
  let rest = text.get(name.len()..).unwrap_or_default();
  let (kind, must) = match rest.strip_prefix(':') {
    Some(kind) => kind.split_once(" = ").map_or((kind, true), |(kind, _)| (kind, false)),
    None => ("", rest.is_empty()),
  };
  let kind = kind.trim().trim_matches('\'').to_owned();
  let choices = kind.strip_prefix("typing.Literal[").and_then(|all| all.strip_suffix(']')).and_then(|all| serde_json::from_str(&format!("[{}]", all.replace('\'', "\""))).ok()).unwrap_or_default();
  Word { name: name.trim().to_owned(), kind, choices, must }
}

impl Core {
  /// The sessions as the index holds them. Those that were at work go on at once, but those in `still` are paused.
  pub(crate) fn new(hello: Hello, mut sessions: Vec<(Info, Stand, u32)>, projects: BTreeMap<String, PathBuf>, people: Vec<(String, String, Option<May>)>, seen: Option<Watched>, roots: Places, still: BTreeSet<String>) -> Self {
    let (now, busy): (f64, Vec<String>) = (hello.now, sessions.iter().filter(|(.., opens)| (1..=TWICE).contains(opens)).map(|(info, ..)| info.id.clone()).collect());
    // One of those that were opening ended furb, and nobody knows which. So they open one by one, and each try is twice as far apart.
    sessions.sort_by_key(|(.., opens)| *opens);
    let mut place = 0.0;
    let sessions = sessions.into_iter().map(|(info, mut stand, opens)| {
      let phase = if opens > TWICE {
        place += 1.0;
        let waits = place * f64::from(1_u32 << (opens - TWICE - 1).min(11));
        Phase::Apart { why: format!("furb ended {opens} times in a row as it opened, so it opens again in {}", if waits < 100.0 { format!("{waits:.0} s") } else { format!("{:.0} min", waits / 60.0) }), until: now + waits }
      } else {
        Phase::Away
      };
      let top = projects.get(&info.project).cloned().unwrap_or_default();
      let inbox: Vec<Came> = mem::take(&mut stand.unheard).into_iter().map(|said| Came::new(said.into())).collect();
      let ends = inbox.iter().any(|came| came.text(1) == AWAY);
      (info.id.clone(), Session { info, top, stand, phase, inbox, ends, ..Session::default() })
    }).collect();
    let mut core = Self { hello, roots, still: still.clone(), sessions, projects, people, looked: now, tidied: now - HOUR + 10.0, ..Self::default() };
    if let Some(seen) = seen {
      core.happens(Happened::Watched(Some(Box::new(seen))), now);
    }
    for id in still {
      core.comes(&id, Came::set("pause()"));
    }
    for id in busy {
      core.steps(&id, true);
    }
    core.ends();
    core
  }

  /// The next moment at which something comes due by itself.
  pub(crate) fn next(&self, now: f64) -> Option<f64> {
    let watch = self.watches(now).map(|every| self.out.max(self.looked + every));
    self.sessions.values().filter_map(Session::next).chain(watch).chain(self.git(now).map(|(at, _)| at)).min_by(f64::total_cmp)
  }

  /// After how many seconds it looks again at settings and kits: soon while somebody is there or an agent is awake, else never.
  fn watches(&self, now: f64) -> Option<f64> {
    let awake = self.sessions.values().any(|one| matches!(one.phase, Phase::Busy(_) | Phase::Ready { .. }) || one.seeks()) || self.faces.values().any(|face| now < face.here + HERE);
    if awake || self.limits.full { Some(WATCH) } else { (!self.faces.is_empty()).then_some(SELDOM) }
  }

  /// The folder about which git is asked next, and when: while somebody is there, each one where a session is that nobody put away.
  fn git(&self, now: f64) -> Option<(f64, &Info)> {
    if !self.faces.values().any(|face| now < face.here + HERE) {
      return None;
    }
    let due = |one: &Session| match self.gits.get(&one.info.folder) {
      Some((_, true, _)) => None,
      at => Some(at.map_or(0.0, |one| one.0)),
    };
    self.sessions.values().filter(|one| !one.away()).filter_map(|one| Some((due(one)?, &one.info))).min_by(|one, other| one.0.total_cmp(&other.0))
  }

  /// What is to do now. All that a face is told passes here, so nobody else hears what is for the owner alone.
  pub(crate) fn acts(&mut self) -> Vec<Act> {
    let mut acts = mem::take(&mut self.acts);
    acts.retain_mut(|act| {
      let Act::Tell { face, told } = act else { return true };
      let guest = self.faces.get(face).is_some_and(|one| one.who != self.hello.you);
      if guest && let Told::Settings(settings) = told {
        looks::hides(settings);
      }
      !guest || !matches!(told, Told::Accounts(_) | Told::Notice(_))
    });
    acts
  }

  #[expect(clippy::too_many_lines, reason = "each thing that happens is one arm")]
  pub(crate) fn happens(&mut self, happened: Happened, now: f64) {
    match happened {
      Happened::Joined { face, who } => {
        self.tell(&Whom::Face(face), Told::Hello(Hello { you: who.clone(), owner: who == self.hello.you, now, ..self.hello.clone() }));
        self.acts.push(Act::Notes { face, who: who.clone() });
        for told in [Told::Kits(self.kits.clone()), Told::Accounts(self.accounts.clone()), Told::People(self.everybody(now))].into_iter().chain(self.newer.clone().map(Told::Newer)) {
          self.acts.push(Act::Tell { face, told });
        }
        self.faces.insert(face, Face { who, ..Face::default() });
        self.warns();
        self.offers(now, OFFERS);
      }
      Happened::Left { face } => {
        let (who, seen) = self.faces.remove(&face).map_or_default(|face| (face.who, face.here > 0.0));
        if seen {
          self.gone.insert(who, now);
        }
        for one in self.sessions.values_mut() {
          one.faces.remove(&face);
        }
        self.waits.retain(|_, one| one.whom != Whom::Face(face));
        self.left(face);
        // A program that a command line ran ends with it. What a person began in a window goes on without that, and so does what an agent on
        // another machine runs: its key says whose it is, and the next link asks for it again.
        if !seen {
          let cut: Vec<(String, String)> = self.sessions.iter().flat_map(|(id, one)| one.prints.iter().filter(|(_, (whom, key))| *whom == Whom::Face(face) && fleet::order(key).is_none()).map(|(name, _)| (id.clone(), name.clone()))).collect();
          for (id, name) in cut {
            self.comes(&id, Came::new(json!(["run", format!("stop({})", json!(name)), "furb", ""])));
          }
        }
      }
      Happened::Line { whom, line } => self.line(&whom, line, now),
      Happened::Stepped { id, body, stepped } => self.stepped(&id, body, *stepped, now),
      Happened::Opens { id, part } => {
        if let Some(one) = self.sessions.get_mut(&id) {
          one.phase = Phase::Busy(Some(part));
        }
        self.show(&id);
      }
      Happened::Rested { id } => {
        if let Some(one) = self.sessions.get_mut(&id) {
          one.phase = Phase::Away;
        }
        self.steps(&id, false);
        self.leaves(&id);
      }
      Happened::Came { id, came } => self.comes(&id, came),
      Happened::Follows { id, told } => self.follow(&id, &told),
      Happened::Goes { id, name, goes } => {
        if let Some(one) = self.sessions.get_mut(&id) && let Some(row) = one.stand.named(&name) {
          if let (Some(Goes::Runs(was)), Goes::Runs(is)) = (one.calls.get(&row), &goes) && was.is_some() != is.is_some() {
            // A limit was met or is over, so what the accounts said before is old.
            self.acts.push(Act::Offers(0.0));
          }
          one.calls.insert(row, goes);
        }
        self.show(&id);
      }
      Happened::Notice(text) => self.tells(&Told::Notice(text)),
      Happened::Newer(name) => {
        self.tells(&Told::Newer(name.clone()));
        self.newer = Some(name);
      }
      Happened::Opened { face, id, again, page, commands: kits, wrote } => {
        let unread = self.unread(&id);
        let Some(one) = self.sessions.get_mut(&id) else { return };
        if let Some(kits) = kits {
          one.commands = commands(&kits);
        }
        let Some(waits) = one.faces.get_mut(&face) else { return };
        let later = waits.take().unwrap_or_default();
        let mut first = [Told::State(Box::new(one.state(&self.roots, &self.gits, unread))), Told::Rows(page)];
        if again {
          first.reverse();
        }
        self.acts.extend(first.into_iter().chain(wrote).chain(later).map(|told| Act::Tell { face, told }));
      }
      Happened::Begun { whom, key, chosen, row, mut info, project, far } => {
        // Who began it was removed meanwhile, and one of nobody has the rights of the owner.
        if whom != Whom::Nobody && !info.by.contains('@') && !self.sessions.contains_key(&info.by) {
          return self.acts.push(Act::Remove { info, top: project, whom, key });
        }
        let id = info.id.clone();
        self.moves(&info.project, &project);
        info.name = self.free(&info.name, among(&info, &project, far), &id);
        let stand = Stand { name: info.name.clone(), model: info.model.clone(), chosen, row, read: row, since: now, at: now, ..Stand::default() };
        if !self.sessions.contains_key(&id) {
          self.acts.push(Act::Put(info.clone(), Some(stand.clone().into())));
        }
        self.sessions.entry(id.clone()).or_insert_with(|| Session { info, stand, top: project, ..Session::default() });
        self.begun(&whom, key, &id);
        self.steps(&id, true);
        self.show(&id);
      }
      Happened::Answered { whom, told } => self.tell(&whom, told),
      Happened::Offers(Offers { accounts, first, .. }) => {
        if accounts != self.accounts {
          self.accounts.clone_from(&accounts);
          self.tells(&Told::Accounts(accounts));
        }
        // One that began before anybody could answer names who does, before he writes a word.
        for id in self.those(|one| !first.is_empty() && one.watched() && one.stand.model.is_empty()) {
          self.comes(&id, Came::set(format!("me.model = me.model or {}", json!(first))));
        }
      }
      Happened::Due => self.looked = 0.0,
      Happened::Git { folder, git, took } => {
        // A large repository is asked less often, so this never takes more than a twentieth of a core for it.
        let (again, usual) = (now + 20.0 * took, now + GIT);
        let at = self.gits.entry(folder.clone()).or_default();
        (at.0, at.1) = (if at.0 > now { again.max(usual) } else { again }, false);
        if at.2 != git {
          at.2 = git;
          for id in self.those(|one| one.info.folder == folder) {
            self.show(&id);
          }
        }
      }
      Happened::Watched(None) => self.out = 0.0,
      Happened::Watched(Some(seen)) => {
        self.out = 0.0;
        let Watched { changed, kits, limits, wrong, moved } = *seen;
        // What went comes first, since a window can keep both by one name.
        let mut news: Vec<Kit> = self.kits.iter().filter(|one| !kits.iter().any(|new| new.name == one.name && new.folder == one.folder)).map(|one| Kit { on: false, window: String::new(), settings: Value::Null, ..one.clone() }).collect();
        news.extend(kits.iter().filter(|one| !self.kits.contains(one)).cloned());
        self.kits = kits;
        if !news.is_empty() {
          self.tells(&Told::Kits(news));
        }
        let was = mem::replace(&mut self.limits, limits);
        self.machines(&was);
        for id in self.those(|_| was.full) {
          self.begins(&id);
        }
        self.wrong = wrong;
        self.warns();
        for (project, folder) in moved {
          self.moves(&project, &folder);
        }
        if changed {
          self.acts.push(Act::Offers(0.0));
          self.acts.extend(self.sessions.values().filter(|one| !one.faces.is_empty()).map(|one| Act::Settings(one.info.clone())));
          for id in self.those(Session::watched) {
            self.renews(&id, false);
            self.steps(&id, true);
          }
          self.places();
        }
      }
      Happened::Tick => self.tick(now),
      Happened::Linked { link, told } => self.linked(link, told, now),
      Happened::Sent { at, key, told } => self.sent(&at, &key, told),
      Happened::Fetched { at, key, told } => self.fetched(&at, &key, told),
      Happened::Dropped { at, key, why } => self.dropped(&at, &key, &why, now),
    }
    self.tidies(now);
    while let Some(info) = self.git(now).filter(|(at, _)| *at <= now).map(|(_, info)| info.clone()) {
      let at = self.gits.entry(info.folder.clone()).or_default();
      (at.0, at.1) = (f64::INFINITY, true);
      self.acts.push(Act::Git(info));
    }
    if now >= self.out && (self.looked == 0.0 || self.watches(now).is_some_and(|every| now >= self.looked + every)) {
      (self.looked, self.out) = (now, now + 10.0);
      let all: Vec<_> = self.sessions.values().filter(|one| one.watched() || !one.faces.is_empty()).map(|one| one.info.clone()).collect();
      let projects = all.iter().filter_map(|info| Some((info.project.clone(), self.projects.get(&info.project)?.clone()))).collect();
      self.acts.push(Act::Watch { all, projects });
      self.offers(now, FRESH);
      let people = self.everybody(now);
      if people != self.shown {
        self.shown.clone_from(&people);
        self.tells(&Told::People(people));
      }
    }
  }

  fn tidies(&mut self, now: f64) {
    if now < self.tidied + HOUR {
      return;
    }
    self.tidied = now;
    let cut = |one: &Session| Some((one.info.id.clone(), one.stand.cuts.last()?.0, one.faces.is_empty() && matches!(one.phase, Phase::Away) && now > one.stand.at + HOUR));
    let packs = self.sessions.values().filter_map(cut).collect();
    for one in self.sessions.values_mut() {
      let away = Some(now - one.stand.at).filter(|since| *since > HOUR && one.away() && matches!(one.phase, Phase::Away));
      if away.is_some() {
        one.phase = Phase::Busy(None);
      }
      // A kill can come between its log and its second copy.
      self.acts.extend([Act::Spare(one.info.id.clone()), Act::Tidy { info: one.info.clone(), stand: one.stand.clone(), away }]);
    }
    self.acts.push(Act::Pack(packs));
  }

  /// Tells each face of the owner what is wrong with furb itself and in the project of each session that it follows, when that changed.
  fn warns(&mut self) {
    self.still.retain(|id| self.sessions.get(id).is_some_and(|one| !one.info.ended));
    let paused = (!self.still.is_empty()).then(|| wrong("paused", true, STILL.to_owned(), String::new()));
    let paused: Vec<Wrong> = paused.into_iter().chain(self.unlisted().filter_map(|(_, why)| Some(wrong("machine", false, why?, String::new())))).collect();
    for (id, face) in self.faces.iter_mut().filter(|(_, face)| face.who == self.hello.you) {
      let near: BTreeSet<&str> = self.sessions.values().filter(|one| one.faces.contains_key(id)).map(|one| one.info.project.as_str()).chain([""]).collect();
      let all: Vec<Wrong> = self.wrong.iter().filter(|(_, of)| of.iter().any(|one| near.contains(one.as_str()))).map(|(one, _)| one.clone()).chain(paused.clone()).collect();
      if face.wrong.as_ref() != Some(&all) {
        self.acts.push(Act::Tell { face: *id, told: Told::Faults(all.clone()) });
        face.wrong = Some(all);
      }
    }
  }

  /// Asks the providers how their accounts stand when that is so many seconds old and somebody can see it.
  fn offers(&mut self, now: f64, old: f64) {
    if now > self.offered + old && !self.faces.is_empty() {
      self.offered = now;
      self.acts.push(Act::Offers(OFFERS));
    }
  }

  fn moves(&mut self, project: &str, to: &Path) {
    let Some(from) = self.projects.insert(project.to_owned(), to.to_owned()).filter(|from| from != to) else { return };
    for id in self.those(|one| one.info.project == project) {
      let Some(one) = self.sessions.get_mut(&id) else { continue };
      to.clone_into(&mut one.top);
      for at in [&mut one.info.folder, &mut one.info.tree] {
        if let Ok(rest) = at.strip_prefix(&from) {
          *at = to.join(rest).components().collect();
        }
      }
      self.show(&id);
    }
  }

  fn unread(&self, id: &str) -> BTreeSet<i64> {
    let came = self.sessions.values().flat_map(|one| &one.stand.words).filter(|(from, _)| from == id).map(|(_, row)| *row);
    came.chain(self.sessions.get(id).into_iter().flat_map(|one| one.stand.outbox.iter().copied())).collect()
  }

  fn tells(&mut self, told: &Told) { self.acts.extend(self.faces.keys().map(|face| Act::Tell { face: *face, told: told.clone() })); }

  fn everybody(&self, now: f64) -> Vec<Person> {
    let person = |name: &str, may: May| {
      let faces: u32 = self.faces.values().filter(|face| face.who == name && now < face.here + HERE).map(|_| 1).sum();
      Person { name: name.to_owned(), may, here: faces > 0, faces, gone: self.gone.get(name).copied().unwrap_or(0.0) }
    };
    let mut all = vec![person(&self.hello.you, May::Command)];
    for (name, may) in self.people.iter().filter_map(|(name, _, may)| Some((name, (*may)?))) {
      match all.iter_mut().find(|one| one.name == *name) {
        Some(one) => one.may = one.may.max(may),
        None => all.push(person(name, may)),
      }
    }
    all
  }

  /// Whether so many agents work with this model, or at all, that a reply called at `since` has to wait, as for an older one that
  /// still opens after a start.
  fn full(&self, model: &str, since: f64) -> bool {
    let Limits { most, models, names, .. } = &self.limits;
    let real = |word: &str| names.get(word.split('/').next().unwrap_or_default()).map_or_else(|| word.to_owned(), String::clone);
    let work = |head: &str| self.sessions.values().filter(|one| one.stand.open.iter().any(|(row, open)| open.kind == "reply" && real(&open.text).starts_with(head) && (one.works(*row) || open.since < since && !one.calls.contains_key(row) && matches!(one.phase, Phase::Busy(_))))).count() as u64;
    *most > 0 && work("") >= *most || models.iter().any(|(head, most)| real(model).starts_with(head.as_str()) && work(head) >= *most)
  }

  /// Begins the replies that waited for a place, the oldest first.
  fn places(&mut self) {
    let mut waits: Vec<_> = self.sessions.iter().filter_map(|(id, one)| Some((one.stand.open.iter().find(|(row, open)| open.kind == "reply" && !one.works(**row))?.1.since, id.clone()))).collect();
    waits.sort_by(|one, other| one.0.total_cmp(&other.0));
    for (_, id) in waits {
      self.begins(&id);
      self.show(&id);
    }
  }

  fn those(&self, which: impl Fn(&Session) -> bool) -> Vec<String> { self.sessions.iter().filter(|(_, one)| which(one)).map(|(id, _)| id.clone()).collect() }

  fn tick(&mut self, now: f64) {
    for id in self.those(|one| one.next().is_some_and(|at| at <= now)) {
      let Some(one) = self.sessions.get_mut(&id) else { continue };
      if matches!(one.phase, Phase::Apart { .. } | Phase::Halted { .. }) {
        one.phase = Phase::Away;
        self.steps(&id, true);
      } else if one.clock().is_some_and(|clock| clock <= now) {
        self.comes(&id, Came::new(json!(["clock"])));
      } else {
        self.rests(&id);
      }
    }
  }

  fn rests(&mut self, id: &str) {
    self.spares(id, f64::MAX);
    let Some(one) = self.sessions.get_mut(id) else { return };
    if let Phase::Ready { body, .. } = mem::replace(&mut one.phase, Phase::Away) && let Some(body) = body {
      one.phase = Phase::Busy(None);
      self.acts.push(Act::Rest { info: one.info.clone(), stand: one.stand.clone(), body });
    }
  }

  /// Brings the second copy of a session up to its log: at once when it rests, and each minute while it works.
  fn spares(&mut self, id: &str, now: f64) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    let every = if one.stand.does() == Does::Rests { 1.0 } else { 60.0 };
    if one.stand.row > one.spared.1 && now > one.spared.0 + every {
      one.spared = (now.min(one.stand.at), one.stand.row);
      self.acts.push(Act::Spare(id.to_owned()));
    }
  }

  fn comes(&mut self, id: &str, came: Came) {
    if let Some(one) = self.sessions.get_mut(id) {
      one.ends &= !matches!(came.kind(), "say" | "run");
      // One that a person put away works for an agent, and is away again.
      if one.info.ended && came.kind() == "say" && came.text(1) != "furb" && (!one.info.his || came.text(1).starts_with('@')) {
        (one.info.ended, one.info.his) = (false, false);
        self.acts.push(Act::Put(one.info.clone(), None));
      }
      if came.kind() == "done" && ["bash", "write"].iter().any(|kind| came.text(1).starts_with(kind)) && let Some(at) = self.gits.get_mut(&one.info.folder) {
        at.0 = 0.0;
      }
      one.inbox.push(came);
    }
    self.steps(id, false);
  }

  /// Gives a session all that came for it, unless a thread has it. With `opens` also when nothing came.
  fn steps(&mut self, id: &str, opens: bool) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    let first = one.first();
    if first && matches!(one.phase, Phase::Busy(_)) {
      self.acts.push(Act::First(id.to_owned()));
    }
    if matches!(one.phase, Phase::Busy(_) | Phase::Apart { .. }) || one.inbox.is_empty() && !opens {
      return;
    }
    let body = if let Phase::Ready { body, .. } = mem::replace(&mut one.phase, Phase::Busy(None)) { body } else { None };
    self.acts.push(Act::Step { info: one.info.clone(), stand: one.stand.clone(), body, came: mem::take(&mut one.inbox), first });
  }

  fn stepped(&mut self, id: &str, body: Option<Box<Body>>, stepped: Stepped, now: f64) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    let Stepped { mut stand, rows, kept, refused: no, back, todo, unheard, commands: kits, halted, mended: _ } = stepped;
    one.heard.retain(|row| stand.outbox.remove(row));
    let gone: Vec<String> = one.stand.open.iter().filter(|(row, _)| back && !stand.open.contains_key(row)).map(|(row, open)| open.name(row)).collect();
    let mut taken = one.stand.asked.clone();
    taken.retain(|name, _| back && !stand.asked.contains_key(name));
    let other = one.stand.model != stand.model;
    let cut = stand.cuts.last() > one.stand.cuts.last();
    let over = one.stand.open.iter().any(|(row, open)| open.kind == "reply" && !(stand.open.contains_key(row) && one.calls.contains_key(row)));
    for name in gone {
      self.holds(id, "stop", &name, row_of(&name).unwrap_or_default());
    }
    self.over(id, taken, "its session went back to before this question");
    let Some(one) = self.sessions.get_mut(id) else { return };
    let looks = one.faces.keys().filter_map(|face| self.faces.get(face)).any(|face| now < face.here + HERE);
    let until = now + if looks { HERE } else { STAYS };
    let heard: BTreeSet<String> = one.stand.words.symmetric_difference(&stand.words).map(|(from, _)| from.clone()).collect();
    let goes_on = self.still.contains(id) && (!stand.paused() || one.info.ended);
    if mem::replace(&mut one.stand, stand).row == 0 {
      self.acts.push(Act::Put(one.info.clone(), None));
    }
    if let Some(kits) = kits {
      one.commands = commands(&kits);
    }
    one.calls.retain(|row, _| one.stand.open.contains_key(row));
    one.again = if halted.is_some() { one.again + AGAIN } else { 0.0 };
    one.phase = match &halted {
      Some(why) => Phase::Halted { why: why.clone(), until: now + one.again },
      None => Phase::Ready { until, body },
    };
    // Who speaks hears at once that it found no place. The end of a call waits for the next try, and so does an answer to this agent.
    let (refused, again): (Vec<_>, Vec<_>) = unheard.into_iter().partition(|came| came.key.as_ref().is_some_and(|key| came.kind() == "say" || self.waits.contains_key(key)));
    one.inbox.splice(..0, again);
    let name = one.info.name.clone();
    for came in refused {
      // A stop holds also while the agent cannot hear it: what it began ends, and it reads so once it goes on.
      if came.kind() == "run" && came.text(1).lines().last().map(str::trim) == Some("stop()") && let Some(one) = self.sessions.get(id) {
        let open = one.stand.open.iter().filter(|(_, open)| open.kind != "ask");
        self.acts.extend(open.map(|(row, open)| Act::Stop { id: id.to_owned(), name: open.name(row), anew: None }));
      }
      self.unheard(&name, &came, halted.as_deref().unwrap_or_default());
    }
    for (key, why) in no {
      if let Some(waits) = self.waits.remove(&key) {
        self.tell(&waits.whom, Told::refused(waits.key, why));
      }
    }
    if !rows.is_empty() {
      self.follow(id, &Told::Rows(Page { session: id.to_owned(), rows, first: false }));
    }
    for (key, row, again) in kept {
      self.kept(id, &key, row, again);
    }
    if goes_on {
      self.still.remove(id);
      self.warns();
    }
    self.prints(id);
    if cut {
      self.cools(id);
    }
    for call in todo {
      self.others(id, &call);
    }
    if over {
      // Who waits longer has a place before the next reply of this one, and who waited for this one to open hears of it.
      self.places();
      // What it used is off the limit of its account.
      self.offers(now, OFFERS);
    }
    // What begins in this step has the new model already.
    if other {
      self.renews(id, true);
    }
    // What waits for one that somebody removed is refused, and begins no step more.
    self.leaves(id);
    self.begins(id);
    if halted.is_none() {
      self.spares(id, now);
      self.steps(id, false);
    }
    self.show(id);
    for from in heard {
      self.show(&from);
    }
    let ready: Vec<_> = self.sessions.iter().filter_map(|(id, one)| if let Phase::Ready { until, .. } = one.phase { Some((until, id.clone())) } else { None }).collect();
    if ready.len() > MOST && let Some((_, oldest)) = ready.into_iter().min_by(|one, other| one.0.total_cmp(&other.0)) {
      self.rests(&oldest);
    }
  }

  /// Tells who spoke to a session that it did not hear, and why: a face at once, an agent by the end of its question or by a word of furb.
  fn unheard(&mut self, to: &str, came: &Came, why: &str) {
    let Some(key) = &came.key else { return };
    if let Some(waits) = self.waits.remove(key) {
      self.tell(&waits.whom, Told::refused(waits.key, why));
    } else if came.kind() == "say" && let Some((from, name)) = key.split_once(' ') {
      let why = format!("{to} did not hear it: {why}");
      let said = if name.starts_with("ask") { json!(["done", name, null, why]) } else { json!(["say", "furb", format!("{why}. You said: {}", head(came.text(2), 200))]) };
      self.comes(from, Came::keyed(key.clone(), said));
    }
  }

  fn kept(&mut self, id: &str, key: &str, row: i64, again: bool) {
    if let Some(waits) = self.waits.remove(key) {
      // The state first, else a question stands open behind its answer.
      self.show(id);
      if again && row == 0 {
        return self.tell(&waits.whom, Told::refused(waits.key, "this question is over: somebody answered it, or it was taken back"));
      }
      let Some(one) = self.sessions.get_mut(id) else { return };
      if waits.run {
        one.prints.insert(format!("run{}", row + 1), (waits.whom.clone(), waits.key.clone()));
      }
      if again && waits.ask {
        // Heard before the link broke, so its answer can stand in the log already. Else it comes once it is there.
        self.acts.push(Act::Recall { whom: waits.whom.clone(), key: waits.key.clone(), info: one.info.clone(), row });
      }
      self.tell(&waits.whom, Told::Kept { key: waits.key.clone(), row });
      if waits.ask {
        self.waits.insert(key.to_owned(), waits);
      }
    } else if let Some((from, row)) = key.split_once(' ').and_then(|(from, row)| Some((from, row.parse::<i64>().ok()?))) {
      self.heard(from, row);
    }
  }

  fn heard(&mut self, id: &str, row: i64) {
    if let Some(one) = self.sessions.get_mut(id) && (one.stand.outbox.remove(&row) || matches!(one.phase, Phase::Busy(_))) {
      one.heard.insert(row);
    }
  }

  fn prints(&mut self, id: &str) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    for (name, (whom, key)) in one.prints.extract_if(.., |name, _| !one.stand.running.contains_key(name)) {
      // The log holds all that it printed, also before the daemon began anew.
      self.acts.extend(row_of(&name).map(|row| Act::Recall { whom, key, info: one.info.clone(), row: row - 1 }));
    }
  }

  fn follow(&mut self, id: &str, told: &Told) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    for (face, waits) in &mut one.faces {
      match waits {
        Some(later) => later.push(told.clone()),
        None => self.acts.push(Act::Tell { face: *face, told: told.clone() }),
      }
    }
  }

  /// Shows how a session stands to each one who follows it or its list, when that changed.
  fn show(&mut self, id: &str) {
    let unread = self.unread(id);
    let Some(one) = self.sessions.get_mut(id) else { return };
    let state = one.state(&self.roots, &self.gits, unread);
    let text = serde_json::to_string(&state).unwrap_or_default();
    if text == one.shown {
      return;
    }
    one.shown = text;
    let (project, stands) = (one.info.project.clone(), state.stands.clone());
    self.follow(id, &Told::State(Box::new(state)));
    for (face, one) in &self.faces {
      if one.list.as_ref().is_some_and(|list| list.is_empty() || *list == project) && self.right(&one.who, &project).is_some() {
        self.acts.push(Act::Tell { face: *face, told: Told::Sessions(vec![stands.clone()]) });
      }
    }
  }

  fn took(&mut self, whom: &Whom, key: String) { self.tell(whom, Told::Kept { key, row: 0 }); }

  fn tell(&mut self, whom: &Whom, told: Told) {
    match whom {
      Whom::Face(face) => self.acts.push(Act::Tell { face: *face, told }),
      Whom::Nobody => {}
      Whom::Call(id, name) => {
        let does = || self.sessions.get(id).and_then(|one| one.stand.open.get(&row_of(name)?)?.form.get("do")?.as_str());
        let done = match told {
          Told::Given { value, .. } => json!(["done", name, value, null]),
          Told::Refused { why, printed, .. } => json!(["done", name, null, printed + &why]),
          Told::Kept { row, .. } if !matches!(does(), Some("ask" | "run")) => json!(["done", name, row, null]),
          // An answer ends that call, and what a face alone is told ends none.
          _ => return,
        };
        self.comes(&id.clone(), Came::new(done));
      }
    }
  }

  /// Begins each open call that no thread has. What a paused agent had begun in an earlier daemon waits until it goes on.
  fn begins(&mut self, id: &str) { self.begins_those(id, |_, _| true); }

  fn begins_those(&mut self, id: &str, which: impl Fn(i64, &Open) -> bool) {
    let Some(one) = self.sessions.get(id).filter(|_| !self.limits.full) else { return };
    let (now, model, still) = (one.stand.at, one.stand.model.clone(), one.stand.paused());
    let new: Vec<_> = one.stand.open.iter().filter(|(row, open)| which(**row, open) && open.kind != "run" && !open.waits && !(still && (open.kind == "reply" || open.by.starts_with("reply"))) && matches!(one.calls.get(row), None | Some(Goes::Waits(_)))).map(|(at, open)| (*at, open.clone())).collect();
    for (row, open) in new {
      let name = open.name(row);
      let waits = open.kind == "reply" && !open.first && self.full(&model, open.since);
      let Some(one) = self.sessions.get_mut(id) else { return };
      if waits {
        one.calls.insert(row, Goes::Waits(Stuck { why: "as many agents work as the settings allow".to_owned(), until: None, turn: true }));
        continue;
      }
      one.calls.insert(row, Goes::Runs(None));
      if matches!(open.kind.as_str(), "furb" | "look") {
        // What a face can ask, an agent can. Said again after a start of the daemon it bears the same key, so it counts once.
        let mut line = open.form;
        if let Some(line) = line.as_object_mut() {
          line.insert("key".to_owned(), json!(name));
        }
        match serde_json::from_value(line) {
          Ok(line) => self.line(&Whom::Call(id.to_owned(), name), line, now),
          Err(why) => self.comes(id, Came::fails(&name, format!("this line says nothing that furb knows: {why}"))),
        }
      } else if open.kind == "kit" {
        self.comes(id, Came::new(json!(["kit", name, open.text])));
      } else if open.kind != "ask" {
        self.acts.push(Act::Start { info: one.info.clone(), name, model: model.clone(), his: !open.whose.is_empty() });
      } else if !open.asks_people() && open.to != one.info.name {
        let kind = open.form.get("type").and_then(Value::as_str).unwrap_or("str").to_owned();
        // Who has it already keeps it, whoever bears that name by now.
        let key = format!("{id} {name}");
        self.asked(&key).map_or_else(|| self.reaches(&self.person(id), id, None, &open.to), |(to, _)| Ok(To::Here(to))).and_then(|to| match to {
          To::Here(to) => {
            let from = self.called(id, &to);
            self.comes(&to, Came::keyed(key, json!(["say", format!("{from}.{name}"), format!("{}\n[{from} asks and waits for {kind}]", open.text), kind])));
            Ok(())
          }
          To::There(at, there) => self.signs(id, &name, there, What::Ask { text: open.text, kind }).and_then(|line| self.asks(&at, Whom::Call(id.to_owned(), name.clone()), line)),
        }).unwrap_or_else(|why| self.comes(id, Came::fails(&name, why)));
      }
    }
  }

  /// A call that others have to hear, or that takes hold of one of its own.
  fn others(&mut self, id: &str, call: &Entry) {
    let key = format!("{id} {}", call.row);
    match call.kind() {
      "say" => {
        // What it asked before these words, or did there by a line, comes there before them.
        self.begins_those(id, |row, open| row < call.row && matches!(&*open.kind, "ask" | "furb"));
        self.reaches(&self.person(id), id, None, call.text(1)).and_then(|to| match to {
          To::Here(to) => {
            let from = self.called(id, &to);
            let who = if call.text(2).is_empty() { from } else { format!("{from} about {}", call.text(2)) };
            self.comes(&to, Came::keyed(key.clone(), json!(["say", who, call.text(3)])));
            Ok(())
          }
          To::There(at, there) => self.signs(id, &call.row.to_string(), there, What::Say { text: call.text(3).to_owned(), about: call.text(2).to_owned(), apart: false }).and_then(|line| self.asks(&at, Whom::Nobody, line)),
        }).unwrap_or_else(|why| self.comes(id, Came::keyed(key, json!(["say", "furb", format!("Nobody heard your words: {why}")]))));
      }
      "answer" => {
        let Some(asked) = self.sessions.get(id).and_then(|one| one.stand.asked.get(call.text(1)).cloned()) else { return self.heard(id, call.row) };
        self.answers(&key, &asked, call.said.get(2).cloned().unwrap_or_default(), call.text(3));
        if !matches!(asked.split_once(' '), Some((from, _)) if self.sessions.contains_key(from)) {
          self.heard(id, call.row);
        }
      }
      kind => {
        if kind != "resume" && call.text(1).is_empty() {
          self.cools(id);
        }
        if !self.holds(id, kind, call.text(1), call.row) {
          self.heard(id, call.row);
        }
      }
    }
  }

  /// A line of an agent for a session on another machine, where it stands by its name and that of this one.
  fn signs(&self, id: &str, name: &str, session: String, what: What) -> Result<Line, String> {
    if self.person(id) != self.hello.you {
      return Err(format!("only {} and his agents reach his other machines", self.hello.you));
    }
    let own = self.sessions.get(id).map_or("", |one| &*one.info.name);
    Ok(Line { key: format!("{id} {name}"), session, by: format!("{own}@{}", here()), from: None, what })
  }

  /// Ends the program of the last reply, which lives on to keep the past warm: nobody pays for one that rests or that no reply reads again.
  fn cools(&mut self, id: &str) {
    if let Some(one) = self.sessions.get(id) && row_of(&one.stand.reply).is_some_and(|row| !one.stand.open.contains_key(&row)) {
      self.acts.push(Act::Stop { id: id.to_owned(), name: one.stand.reply.clone(), anew: None });
    }
  }

  fn answers(&mut self, key: &str, asked: &str, value: Value, why: &str) {
    if let Some(waits) = self.waits.remove(asked) {
      let told = if why.is_empty() { Told::Given { key: waits.key, value } } else { Told::refused(waits.key, why) };
      self.tell(&waits.whom, told);
    } else if let Some((from, name)) = asked.split_once(' ') && self.sessions.contains_key(from) {
      let error = if why.is_empty() { Value::Null } else { Value::String(why.to_owned()) };
      self.comes(from, Came::keyed(key.to_owned(), json!(["done", name, value, error])));
    }
  }

  /// Tells who asked these of a session that no answer comes.
  fn over(&mut self, id: &str, asks: BTreeMap<String, String>, why: &str) {
    for (name, asked) in asks {
      self.answers(&format!("{id} stop {name}"), &asked, Value::Null, why);
    }
  }

  /// Lets each reply that has said nothing yet begin anew with what counts now: with the `other` model that somebody took, else only one
  /// that something keeps from going on. One that only waits its turn has a model that thinks, and its thought would be lost.
  fn renews(&mut self, id: &str, other: bool) {
    let Some(one) = self.sessions.get(id) else { return };
    for (row, _) in one.stand.open.iter().filter(|(_, open)| open.kind == "reply" && !open.began) {
      if let Some(Goes::Runs(stuck)) = one.calls.get(row) && (other || stuck.as_ref().is_some_and(|stuck| !stuck.turn)) {
        self.acts.push(Act::Stop { id: id.to_owned(), name: format!("reply{row}"), anew: Some(one.stand.model.clone()) });
      }
    }
  }

  /// Takes a session away that somebody removed, once no thread has it.
  fn leaves(&mut self, id: &str) {
    if !self.sessions.get(id).is_some_and(|one| one.leaves.is_some() && !matches!(one.phase, Phase::Busy(_))) {
      return;
    }
    if let Some(one) = self.sessions.get_mut(id) && let Some((whom, key, Some(row))) = &one.leaves && (one.stand.came > *row || one.inbox.iter().any(|came| matches!(came.kind(), "say" | "run"))) {
      let (whom, told) = (whom.clone(), Told::refused(key.clone(), "somebody said or ran something there since, so it stays"));
      one.leaves = None;
      return self.tell(&whom, told);
    }
    let Some(Session { info, top, stand, faces, inbox, prints, leaves: Some((whom, key, _)), .. }) = self.sessions.remove(id) else { return };
    let why = "its session was removed";
    for came in &inbox {
      self.unheard(&info.name, came, why);
    }
    for (whom, key) in prints.into_values() {
      self.tell(&whom, Told::refused(key, why));
    }
    self.over(id, stand.asked, why);
    let looks = self.faces.iter().filter(|(face, one)| faces.contains_key(face) || one.list.as_ref().is_some_and(|list| list.is_empty() || *list == info.project));
    self.acts.extend(looks.map(|(face, _)| Act::Tell { face: *face, told: Told::Removed(info.id.clone()) }));
    // What it began belongs from here on to who began it, so no agent loses the person for whom it works.
    for one in self.sessions.values_mut().filter(|one| one.info.by == info.id) {
      one.info.by.clone_from(&info.by);
      self.acts.push(Act::Put(one.info.clone(), None));
    }
    self.acts.push(Act::Remove { info, top, whom, key });
    self.warns();
  }

  /// Who has a question, and the name with which it came there.
  fn asked(&self, key: &str) -> Option<(String, String)> { self.sessions.iter().find_map(|(to, one)| Some((to.clone(), one.stand.asked.iter().find(|(_, asked)| *asked == key)?.0.clone()))) }

  /// Stops, pauses or resumes a call of an agent by its call of this row, and says whether that waits for another machine.
  fn holds(&mut self, id: &str, kind: &str, name: &str, by: i64) -> bool {
    let Some(one) = self.sessions.get_mut(id) else { return false };
    if let Some(asked) = one.stand.asked.get(name).cloned() {
      if kind == "stop" {
        self.answers(&format!("{id} stop {name}"), &asked, Value::Null, "it was stopped by who owed it");
      }
      return false;
    }
    let key = format!("{id} {name}");
    let Some((row, open)) = one.stand.named(name).and_then(|row| Some((row, one.stand.open.get(&row)?.clone()))) else {
      return ["ask", "furb"].iter().any(|kind| name.starts_with(kind)) && self.holds_there(None, &key, by, kind);
    };
    let begun = one.works(row);
    if !begun && kind == "stop" {
      // Nobody begins it any more until it hears its end, which comes below.
      one.calls.insert(row, Goes::Runs(None));
    }
    let to = open.form.get("in").and_then(Value::as_str).filter(|_| open.to.is_empty()).unwrap_or(&open.to);
    let there = self.said_there(&key).or_else(|| self.leads(to).ok().flatten().map(|(at, _)| at));
    let waits = there.as_ref().is_some_and(|at| self.holds_there(Some(at), &key, by, kind));
    let Some(one) = self.sessions.get_mut(id) else { return waits };
    if kind != "stop" && (!begun || open.kind != "ask") {
      if !begun && let Some(open) = one.stand.open.get_mut(&row) {
        open.waits = kind == "pause";
      }
      self.acts.push(Act::Hold { id: id.to_owned(), name: name.to_owned(), on: kind == "pause" });
      return waits;
    }
    if there.is_none() && begun && open.kind == "ask" && !open.asks_people() {
      // There it bears the name with which it came, whoever has another one by now.
      let to = self.asked(&key).or_else(|| self.meant(&self.person(id), id, None, &open.to).ok().map(|to| (to.clone(), format!("{}.{name}", self.called(id, &to)))));
      if let Some((to, ask)) = to {
        let who = self.called(id, &to);
        if let Some(code) = self.takes_hold(&to, (&key, &ask), kind) {
          self.comes(&to, Came::new(json!(["run", code, who, ""])));
        }
      }
    } else if there.is_none() && open.kind != "ask" {
      // One that has not begun here can run all the same, since the daemon before this one began it.
      self.acts.push(Act::Stop { id: id.to_owned(), name: name.to_owned(), anew: None });
      if begun {
        return waits;
      }
    }
    if kind == "stop" {
      self.comes(id, Came::new(json!(["done", name, null, STOPPED, true])));
    }
    waits
  }

  /// Takes hold of what came to a session by this key and bears this name there, and gives what it has to run for that. What nobody heard
  /// yet is heard no more.
  fn takes_hold(&mut self, to: &str, (key, name): (&str, &str), kind: &str) -> Option<String> {
    let one = self.sessions.get_mut(to)?;
    let came = one.inbox.len();
    one.inbox.retain(|came| kind != "stop" || came.key.as_deref() != Some(key));
    if one.inbox.len() < came {
      return None;
    }
    let (of, program) = (json!(name), one.stand.keys.contains_key(name));
    Some(match kind {
      // All that it does there is for this question when it had no other work as that came, nobody else gave it some since, and it owes no more.
      // What it owes it knows alone: a stop right behind another one is written here before that one took its question away.
      "stop" if !program && key.split(' ').next() == Some(&*one.stand.alone) => format!("if {of} in asks:\n  stop({of})\n  if not asks:\n    stop()"),
      // What a program from elsewhere runs is for its maker one call, which stands still as a whole. What it held itself stays so.
      "pause" if program => format!("if {of} not in held:\n  me.stood = vars(me).get('stood', {{}}) | {{{of}: [k for k, a in calls.items() if a.program == {of} and k not in held]}}\n  for k in [{of}, *me.stood[{of}]]: pause(k)"),
      "resume" if program => format!("if {of} in held:\n  for k in [{of}, *vars(me).get('stood', {{}}).pop({of}, ())]: k in held and resume(k)"),
      _ => format!("{kind}({of})"),
    })
  }

  /// The words when a name means none of these sessions for sure.
  fn whom(&self, who: &str, name: &str, why: &str, all: &[&Session]) -> String {
    let names: BTreeSet<_> = all.iter().filter(|one| self.right(who, &one.info.project).is_some()).map(|one| self.whole(one)).collect();
    if names.is_empty() && is_id(name) {
      let silent = Vec::from_iter(self.unlisted().map(|(at, _)| at)).join(" or ");
      return format!("no session has the id {name}: it was removed{}", if silent.is_empty() { silent } else { format!(", or stands on {silent}, where nobody has answered yet") });
    }
    if names.is_empty() { format!("no session is named {name:?}") } else { format!("{why} {name:?}. Say whom you mean: {}", Vec::from_iter(names).join(", ")) }
  }

  /// The session that a name means: one that bears it now, in the worktree of who says it first, then in his project. Or else the one open in
  /// the folder of this name. One typed in a folder reaches no other project in silence, and one that fits several alike means none.
  fn meant(&self, who: &str, near: &str, from: Option<&Path>, name: &str) -> Result<String, String> {
    let all: Vec<&Session> = self.sessions.values().filter(|one| one.bears(name)).collect();
    if all.is_empty() {
      let there: Vec<&Session> = self.sessions.values().filter(|one| one.lies(name) && !one.info.ended && one.info.id != near).collect();
      return if let [one] = *there { Ok(one.info.id.clone()) } else { Err(self.whom(who, name, SEVERAL, &there)) };
    }
    self.nearest(who, near, from, name, &all)
  }

  /// The one rule for a question, a message and a line. A name that means a session here and one elsewhere leads nowhere.
  fn reaches(&self, who: &str, near: &str, from: Option<&Path>, name: &str) -> Result<To, String> {
    Ok(if let Some((at, there)) = self.leads(name)? { To::There(at, there) } else { To::Here(self.meant(who, near, from, name)?) })
  }

  /// The session with whose name the words of a person begin, and those behind it. The longest name counts, as in a window, since one can
  /// be the begin of another. A name alone reaches his project, one with its folder or its machine and an id each session.
  fn named_in<'a>(&self, who: &str, own: Option<&str>, text: &'a str) -> Result<Option<(To, &'a str)>, String> {
    if let Some((id, rest)) = meant_in(text) {
      let to = self.reaches(who, "", None, id)?;
      return Ok(Some((to, rest.trim_start_matches(parts))));
    }
    let project = own.and_then(|id| self.sessions.get(id)).map_or("", |one| &one.info.project);
    let Some(said) = text.strip_prefix('@').filter(|_| self.person_in(who, project, text).is_none()) else { return Ok(None) };
    let ends = |name: &str, alone: bool, place: &dyn Fn(&str) -> bool| {
      let rest = said.strip_prefix(name)?;
      let end = rest.split(parts).next()?;
      (if end.is_empty() { alone } else { end.strip_prefix('@').is_some_and(place) }).then_some(name.len() + end.len())
    };
    let here = self.sessions.values().filter(|one| !one.info.ended).filter_map(|one| Some((ends(&one.info.name, one.info.project == project, &|end| one.lies(end))?, one)));
    let afar = |one: Stands| ends(one.name.strip_suffix(&*one.at)?.strip_suffix('@')?, false, &|at| self.machine(at) == Some(&one.at));
    let (here, there) = (here.collect::<Vec<_>>(), self.elsewhere().filter_map(afar).max());
    let Some(long) = here.iter().map(|(long, _)| *long).max().max(there) else { return Ok(None) };
    let those: Vec<&Session> = here.iter().filter(|(own, _)| *own == long).map(|(_, one)| *one).collect();
    let (name, rest) = said.split_at(long);
    // Of several on another machine the daemon there says which there are, as for a name alone.
    let to = if there == Some(long) { self.reaches(who, "", None, name)? } else { To::Here(self.nearest(who, own.unwrap_or_default(), None, name, &those)?) };
    Ok(Some((to, rest.trim_start_matches(parts))))
  }

  /// The person who has a right in a project and with whose name words begin.
  fn person_in<'a>(&self, who: &str, project: &str, text: &'a str) -> Option<&'a str> { text.split(parts).next().filter(|to| *to != who && self.right(to, project).is_some()) }

  /// The one of these that bear a name which stands nearest to who says it.
  fn nearest(&self, who: &str, near: &str, from: Option<&Path>, name: &str, all: &[&Session]) -> Result<String, String> {
    let (plain, own) = (!name.contains('@') && !self.sessions.contains_key(name), self.sessions.get(near).map(|one| (one.info.project.as_str(), one.tree())));
    let typed = from.filter(|_| plain && own.is_none()).map(|from| self.place(from));
    let there: Vec<&Session> = all.iter().copied().filter(|one| typed.is_none_or(|typed| typed.is_some_and(|(project, _)| project == one.info.project))).collect();
    let (project, tree) = own.or(typed.flatten()).filter(|_| plain).unzip();
    let rank = |one: &Session| (one.info.id == name, one.info.name == name, tree == Some(one.tree()), one.info.by == near && !one.info.ended, project == Some(one.info.project.as_str()), !one.info.ended);
    let open = |one: &Session| !one.info.ended && self.right(who, &one.info.project).is_some();
    // The best of the open ones counts beside one that was put away, or a question goes to that one while another project has the one that works.
    let (top, opened) = (there.iter().map(|one| rank(one)).max(), there.iter().filter(|one| open(one)).map(|one| rank(one)).max());
    let best: Vec<&Session> = there.iter().copied().filter(|one| Some(rank(one)) == if open(one) { opened } else { top }).collect();
    let sure = best.iter().max_by(|one, other| one.info.born.total_cmp(&other.info.born)).filter(|one| best.iter().all(|other| other.tree() == one.tree()));
    sure.map(|one| one.info.id.clone()).ok_or_else(|| if best.is_empty() { self.whom(who, name, "no session of this project is named", all) } else { self.whom(who, name, SEVERAL, &best) })
  }

  /// Its name with the shortest end of its folder that fits no other one. While it is open those that ended do not count.
  fn whole(&self, one: &Session) -> String {
    let alone = |end: &&Path| !self.sessions.values().any(|other| other.tree() != one.tree() && (one.info.ended || !other.info.ended) && other.tree().ends_with(end));
    let end = one.tree().ancestors().skip(1).filter_map(|up| one.tree().strip_prefix(up).ok()).find(alone).unwrap_or(one.tree());
    format!("{}@{}", one.info.name, end.display())
  }

  /// The name of a session for another one: in another worktree or project its folder stands behind it, since one of the same name can be there too.
  fn called(&self, id: &str, to: &str) -> String {
    let Some(one) = self.sessions.get(id) else { return String::new() };
    if self.sessions.get(to).is_none_or(|to| to.tree() == one.tree()) { one.info.name.clone() } else { self.whole(one) }
  }

  /// Says that a session stands. An agent gets the name by which it reaches that one from its own folder.
  fn begun(&mut self, whom: &Whom, key: String, id: &str) {
    let Some(mut stands) = self.sessions.get(id).map(|one| Stands { by: one.info.by.clone(), ..one.stands(&self.gits) }) else { return };
    if let Whom::Call(by, _) = whom {
      stands.name = self.called(id, by);
    }
    self.tell(whom, Told::Given { key, value: json!(stands) });
  }

  /// Ends what somebody began who lost his right: his runs, his asks, the work of his sessions, and what his words began if he spoke last.
  fn ends(&mut self) {
    let lost = |who: &str, project: &str, takes| self.people.iter().any(|(name, ..)| name == who) && self.right(who, project) < Some(takes);
    let mut stops: Vec<(String, String)> = Vec::new();
    for (id, one) in self.sessions.iter().filter(|(_, one)| !one.stand.open.is_empty() || !one.stand.running.is_empty()) {
      let (stand, project) = (&one.stand, one.info.project.as_str());
      if lost(&self.person(id), project, May::Command) || lost(&stand.spoke.0, project, May::Speak) {
        stops.push((id.clone(), "stop()".to_owned()));
        continue;
      }
      let runs = stand.open.iter().filter(|(_, open)| lost(&open.whose, project, May::Command)).map(|(row, open)| open.name(row));
      let asks = stand.asked.iter().filter(|(name, key)| stand.owes.contains(name) && lost(key.split(' ').next().unwrap_or_default(), project, May::Speak)).map(|(name, _)| name.clone());
      let hands = stand.hands.iter().filter(|(_, who)| lost(who, project, May::Command)).map(|(name, _)| name.clone());
      let names: BTreeSet<String> = runs.chain(asks).chain(hands).map(|name| format!("stop({})", json!(name))).collect();
      if !names.is_empty() {
        stops.push((id.clone(), Vec::from_iter(names).join("\n")));
      }
    }
    for (id, code) in stops {
      self.comes(&id, Came::new(json!(["run", code, self.hello.you, ""])));
    }
  }

  /// The name for this session: the one that is asked, or the first with a number that no other one of its worktree has, or with none no other
  /// one here, and nobody as its id. One in a worktree that furb made is called from another machine by its name alone, so nobody gets that.
  /// What ends a name or parts two in a message goes from it, so that `@NAME` there means one.
  fn free(&self, name: &str, tree: Option<&Path>, own: &str) -> String {
    let taken: BTreeSet<&str> = self.sessions.iter().filter(|(id, one)| *id != own && tree.is_none_or(|tree| one.tree() == tree || fleet::grown(id, &one.info.tree))).map(|(_, one)| one.info.name.as_str()).collect();
    let name = name.split(|sign| parts(sign) || "@\"()".contains(sign)).filter(|part| !part.is_empty()).collect::<Vec<_>>().join(" ");
    let name = if name.is_empty() { "main" } else { &name };
    let more = (2..=taken.len() + 2).map(|n| format!("{name}{n}"));
    [name.to_owned()].into_iter().chain(more).find(|name| !is_id(name) && !taken.contains(name.as_str())).unwrap_or_default()
  }

  /// The project and the worktree in which a folder lies, as far as anybody knows them by now.
  fn place(&self, folder: &Path) -> Option<(&str, &Path)> {
    let trees = self.sessions.values().flat_map(|one| [one.tree(), &one.info.tree].map(|tree| (one.info.project.as_str(), tree)));
    let all = self.projects.iter().map(|(id, top)| (id.as_str(), top.as_path())).chain(trees);
    all.filter(|(_, top)| !top.as_os_str().is_empty() && folder.starts_with(top)).max_by_key(|(_, top)| top.as_os_str().len())
  }

  /// What somebody may do in a project, and with an empty one in all of them.
  fn right(&self, who: &str, project: &str) -> Option<May> {
    let own = || self.people.iter().filter_map(|(name, of, may)| (name == who && (of.is_empty() || of == project)).then_some(*may)?).max();
    if who == self.hello.you { Some(May::Command) } else { own() }
  }

  /// The person for whom an agent works: who began it, or who began the agent that did.
  fn person(&self, id: &str) -> String {
    let mut by = id;
    while let Some(one) = self.sessions.get(by) {
      by = &one.info.by;
    }
    if by.starts_with('@') { by.to_owned() } else { self.hello.you.clone() }
  }

  /// The one question of rights: may he do this here. What belongs to no session he may read with a right anywhere, and finds what is his.
  fn may(&self, who: &str, project: &str, what: &What) -> Result<(), String> {
    let anywhere = project.is_empty() && what.takes() == Some(May::Read) && self.people.iter().any(|(name, _, may)| name == who && may.is_some());
    match self.right(who, project).or(anywhere.then_some(May::Read)) {
      Some(own) if who == self.hello.you || what.takes().is_some_and(|takes| own >= takes) => Ok(()),
      Some(_) => Err(format!("{who} may not do that here. {} can allow it", self.hello.you)),
      None => Err(format!("{who} has no right here. {} can give one", self.hello.you)),
    }
  }

  fn line(&mut self, whom: &Whom, line: Line, now: f64) {
    let key = line.key.clone();
    if let Err(why) = self.does(whom, line, now) {
      self.tell(whom, Told::refused(key, why));
    }
  }

  #[expect(clippy::too_many_lines, reason = "each act of a face is one arm")]
  fn does(&mut self, whom: &Whom, mut line: Line, now: f64) -> Result<(), String> {
    let face = match whom {
      Whom::Face(face) => self.faces.get(face).map_or_default(|face| face.who.clone()),
      _ => String::new(),
    };
    // An agent has the rights of the person for whom it works, and speaks by its own name. By a link only the owner lets one speak.
    let agent = match whom {
      Whom::Call(id, _) => Some(id.clone()),
      _ if line.by.is_empty() || face != self.hello.you => None,
      // A name that fits several is no word of the person.
      _ => self.meant(&face, "", None, &line.by).map(Some).or_else(|why| if why.starts_with(SEVERAL) { Err(why) } else { Ok(None) })?,
    };
    // An agent of another machine: by its name here, since that one can call itself otherwise, and by its id.
    let afar = Some(&line.by).filter(|by| agent.is_none() && by.find('@').is_some_and(|at| at > 0));
    let afar = afar.map(|by| self.elsewhere().find(|one| line.key.split(' ').next() == Some(&*one.id)).map_or_else(|| by.clone(), |one| one.name));
    let near = afar.as_ref().and_then(|by| Some(format!("{}@{}", line.key.split_once(' ')?.0, by.rsplit('@').next()?)));
    let person = agent.as_ref().map_or(face, |id| self.person(id));
    let who = agent.as_ref().and_then(|id| self.sessions.get(id)).map(|one| one.info.name.clone()).or_else(|| afar.clone()).unwrap_or_else(|| person.clone());
    let (far, near) = (afar.is_some(), agent.clone().or(near).or_else(|| afar.clone()).unwrap_or_default());
    // A yes, a right and an answer to people come from a person, whatever his agents may do. A command of his is a program he runs in one.
    let his = matches!(whom, Whom::Call(id, name) if self.sessions.get(id).and_then(|one| one.stand.open.get(&row_of(name)?)).is_some_and(|open| !open.whose.is_empty()));
    let begins = if let What::Begin { name, .. } = &line.what { name.rsplit_once('@').map(|(_, at)| (at.to_owned(), self.machine(at).cloned())) } else { None };
    if let Some((at, None)) = &begins {
      return Err(format!("no machine is named {at:?}. A person adds one to `machines` in /config. {}", if self.far.is_empty() { "None is there yet".to_owned() } else { format!("There are {}", Vec::from_iter(self.far.keys().cloned()).join(", ")) }));
    }
    if matches!(line.what, What::Note { .. } | What::Sessions { .. }) {
      // What a window keeps and lists is of its own machine, whichever session it shows.
      line.session.clear();
    }
    // Words that begin with the name of a session are for that one, by whatever door they came. A window says those for several to each.
    let mut to = begins.and_then(|(_, at)| at).map(|at| To::There(at, String::new()));
    if let What::Say { text, apart: false, .. } = &line.what && near.is_empty() {
      let own = self.meant(&person, "", line.from.as_deref(), &line.session).ok();
      let mut said = &**text;
      while let Some((one, rest)) = self.named_in(&person, own.as_deref(), said)? {
        if to.as_ref().is_some_and(|to| *to != one) {
          return Err("it begins with the names of several sessions, and one line reaches one. Say it to each".to_owned());
        }
        (to, said) = (Some(one), rest);
      }
    }
    let named = to.is_some() || matches!(line.what, What::Say { apart: true, .. });
    if to.is_none() && !line.session.is_empty() {
      // Who follows a question goes to who has it, by its key.
      let one = self.asked(&line.key).map_or_else(|| self.reaches(&person, &near, line.from.as_deref(), &line.session), |(to, _)| Ok(To::Here(to)));
      // Behind a kill it comes again, by an id of 16 letters, and its session is gone.
      if one.is_err() && matches!(line.what, What::Remove { .. }) && is_id(&line.session) {
        self.took(whom, line.key);
        return Ok(());
      }
      to = Some(one?);
    }
    if let Some(To::There(at, there)) = to {
      if person != self.hello.you {
        return Err(format!("only {} and his agents reach his other machines", self.hello.you));
      }
      if matches!(&line.what, What::Begin { copy: Some(_), .. }) {
        return Err(format!("a copy lives on the machine of its source. Begin a new one at {at}, and tell it what it needs"));
      }
      let from = agent.clone().unwrap_or_default();
      (line.by, line.session, line.from) = (if his { String::new() } else if agent.is_some() { format!("{who}@{}", here()) } else { afar.unwrap_or_default() }, there, None);
      if let Whom::Call(id, name) = whom {
        line.key = format!("{id} {name}");
      }
      let What::Begin { folder, name, .. } = &mut line.what else { return self.passes(whom, &at, line) };
      name.truncate(name.rfind('@').unwrap_or_default());
      *folder = self.folder(&from, mem::take(folder));
      return self.asks(&at, whom.clone(), line);
    }
    let session = if let Some(To::Here(id)) = to { Some(id) } else { agent };
    let project = match &line.what {
      What::Begin { folder, .. } if session.is_none() => self.place(folder).map_or_default(|(project, _)| project.to_owned()),
      _ => session.as_ref().and_then(|id| self.sessions.get(id)).map_or_default(|one| one.info.project.clone()),
    };
    self.may(&person, &project, &line.what)?;
    if !self.limits.takes && matches!(line.what, What::Begin { .. }) && (far || line.by.starts_with('@')) {
      return Err(format!("{} takes no sessions from other machines, by the setting `takes` there", here()));
    }
    let itself = !near.is_empty() && !his;
    if itself && (matches!(line.what, What::Allow { .. } | What::Answer { .. }) || matches!(&line.what, What::Set { name, .. } if name == "trust")) {
      return Err("only a person can say that, by a line of his own".to_owned());
    }
    if self.limits.full && matches!(line.what, What::Begin { .. } | What::Say { .. } | What::Ask { .. }) {
      return Err(FULL.to_owned());
    }
    let key = line.key.clone();
    // A name can go to another session, and an id never does. The words of an agent bear their row there, and its calls their name. A
    // script beside it that takes such a key gets a space before it, or the word of the agent would count as said.
    let taken = !near.is_empty() && !matches!(whom, Whom::Call(..)) && ["", "ask", "furb"].contains(&key.trim_end_matches(|sign: char| sign.is_ascii_digit()));
    let full = format!("{} {}{key}", if near.is_empty() { &person } else { &near }, if taken { " " } else { "" });
    // An agent elsewhere can get another name, and its machine too. Its key begins with its id, also where a program of a person said it.
    let full = if far || near.is_empty() && person == self.hello.you && key.contains(' ') { key.clone() } else { full };
    let own = || session.clone().ok_or_else(|| "say which session, by `in`".to_owned());
    let signs = || if let Whom::Face(face) = whom { Ok(*face) } else { Err("only a face says that: run `furb login` or `furb restart`".to_owned()) };
    match line.what {
      What::Sessions { folder, ended } => {
        let folder = folder.map(|folder| self.folder(&near, folder));
        let value = self.list(whom, &person, folder.as_deref(), ended);
        self.tell(whom, Told::Given { key, value });
      }
      What::Open { after, most } => {
        let id = own()?;
        let (Some(one), Whom::Face(face)) = (self.sessions.get_mut(&id), whom) else { return Err("an agent follows none".to_owned()) };
        one.faces.insert(*face, Some(Vec::new()));
        let row = one.stand.row;
        let runs = one.stand.open.iter().filter(|(_, open)| open.kind == "bash").map(|(row, _)| format!("bash{row}")).collect();
        self.acts.extend([Act::First(id), Act::Open { face: *face, info: one.info.clone(), after, most, row, commands: one.stand.commands, runs }]);
        self.warns();
        self.tell(whom, Told::Kept { key, row });
      }
      What::Close => {
        if let (Some(one), Whom::Face(face)) = (self.sessions.get_mut(&own()?), whom) {
          one.faces.remove(face);
        }
        self.took(whom, key);
      }
      What::Say { text, about, .. } => {
        // Words that begin with the name of a person who has a right here are for him, and no agent answers them.
        let to = self.person_in(&person, &project, &text).filter(|_| near.is_empty() && !named);
        let who = to.map_or_else(|| who.clone(), |to| format!("{who} to {to}"));
        let who = if about.is_empty() { who } else { format!("{who} about {about}") };
        self.speaks(&own()?, (whom, key, full), json!(["say", who, text]), false, false);
      }
      What::Ask { text, kind } => self.speaks(&own()?, (whom, key, full), json!(["say", format!("{who}.{}", if far { line.key.split_once(' ').map_or("", |(_, name)| name) } else { "" }), format!("{text}\n[{who} asks and waits for {kind}]"), kind]), true, false),
      What::Run { code, did, stays } => self.speaks(&own()?, (whom, key, full), json!(["run", code, who, did]), false, !stays),
      What::Answer { name, value, refused } => {
        let id = own()?;
        let open = self.sessions.get(&id).and_then(|one| one.stand.open.get(&one.stand.named(&name)?));
        // One that is over goes on to the log, which knows whether this answer ended it.
        if !name.starts_with("ask") || !open.is_none_or(Open::asks_people) {
          return Err(format!("{name} is no question to people"));
        }
        let to = open.map_or_default(|open| open.to.clone());
        if !matches!(to.as_str(), "" | "@people") && to != person {
          return Err(format!("{name} is for {to} to answer"));
        }
        if person != self.hello.you {
          self.comes(&id, Came::tells(&format!("{person} answers {name}")));
        }
        let error = if refused.is_empty() { Value::Null } else { Value::String(refused) };
        self.speaks(&id, (whom, key, full), json!(["done", name, value, error]), false, false);
      }
      What::Begin { folder, name, model, copy, origin, tree } => {
        let folder = self.folder(&near, folder);
        let id = origin.as_ref().map(|origin| origin.id.clone()).filter(|id| is_id(id));
        let mut info = Info { id: id.unwrap_or_else(|| digest(full.as_bytes()).chars().take(16).collect()), name, model, project: String::new(), folder, tree: PathBuf::new(), by: if near.is_empty() { person.clone() } else { near }, born: now, ended: false, his: false };
        let copy = match copy {
          Some((name, row)) => {
            let of = self.meant(&person, &info.by, line.from.as_deref(), &name)?;
            let one = self.sessions.get(&of);
            if info.name.is_empty() {
              info.name = one.map_or_default(|one| one.info.name.clone());
            }
            Some((of, row, one.map_or_default(|one| one.stand.model.clone())))
          }
          None => None,
        };
        if self.sessions.contains_key(&info.id) {
          self.begun(whom, key, &info.id);
        } else {
          self.acts.push(Act::Begin { whom: whom.clone(), key, info, copy, origin, tree });
        }
      }
      What::Hold { of, how } => {
        if !["stop", "pause", "resume"].contains(&&*how) {
          return Err(format!("{how:?} is none of stop, pause and resume"));
        }
        let of = if far || of.contains(' ') { of } else { format!("{} {of}", if near.is_empty() { &person } else { &near }) };
        let runs = || self.sessions.iter().find_map(|(to, one)| Some((to.clone(), one.stand.keys.iter().find(|(_, key)| **key == of)?.0.clone())));
        if let Some((to, name)) = self.asked(&of).or_else(runs) {
          // It counts as heard once the log there holds it, so a kill before that brings it again.
          if let Some(code) = self.takes_hold(&to, (&of, &name), &how) {
            self.speaks(&to, (whom, key, full), json!(["run", code, who, ""]), false, false);
            return Ok(());
          }
        } else if how == "stop" {
          self.sessions.values_mut().for_each(|one| one.inbox.retain(|came| came.key.as_ref() != Some(&of)));
        }
        self.took(whom, key);
      }
      What::Name { name } => {
        let id = own()?;
        let name = self.free(&name, self.sessions.get(&id).and_then(|one| among(&one.info, &one.top, far)), &id);
        let Some(one) = self.sessions.get_mut(&id) else { return Ok(()) };
        // A window sends the name of its place at each start, and a kit that hears it sends it back: once 107 times in ten seconds.
        if one.info.name == name && one.stand.name == name {
          self.took(whom, key);
          return Ok(());
        }
        one.info.name.clone_from(&name);
        // Until its birth is whole no log says how it was called, so the index does, for who asks again after a kill.
        if one.stand.row > 0 {
          self.acts.push(Act::Put(one.info.clone(), None));
        }
        self.speaks(&id, (whom, key, full), json!(["set", format!("me.name = {}", json!(name))]), false, false);
      }
      What::End { through } => {
        let id = own()?;
        let Some(one) = self.sessions.get_mut(&id) else { return Ok(()) };
        let how = match line.from {
          Some(from) if !through.is_empty() && near != one.info.by => format!(": `furb end` in {}, through {through}", from.display()),
          None if itself && near != one.info.by => ": an agent".to_owned(),
          _ => String::new(),
        };
        (one.info.ended, one.info.his) = (true, his || near.is_empty() || one.info.his);
        self.acts.push(Act::Put(one.info.clone(), None));
        let (why, asked) = (format!("{who} ended {} before it answered", one.info.name), one.stand.asked.clone());
        // A birth holds the program below back, and what is asked meanwhile counts. So this ends at its own row what is owed by then.
        one.inbox.push(Came::set(format!("[answer(Refused({}), id) for id in [*asks]]", json!(why))));
        self.over(&id, asked, &why);
        self.speaks(&id, (whom, key, full), json!(["run", AWAY, "furb", format!("{who} put this session away{how}")]), false, false);
        if let Some(one) = self.sessions.get_mut(&id) {
          one.ends = true;
        }
      }
      What::Note { name, value } => {
        let others = self.faces.iter().filter(|(face, one)| one.who == person && Whom::Face(**face) != *whom);
        self.acts.extend(others.map(|(face, _)| Act::Tell { face: *face, told: Told::Notes([(name.clone(), value.clone())].into()) }));
        self.acts.push(Act::Note { who: person, name, value });
        self.took(whom, key);
      }
      What::Allow { who, may, project: here } => {
        let project = if here { project } else { String::new() };
        // Each agent that somebody used within a week reads it with its next reply, and none is woken for it.
        let had: Vec<_> = self.sessions.iter().filter(|(_, one)| !one.info.ended && now < one.stand.last + 7.0 * DAY).map(|(id, one)| (id.clone(), self.right(&who, &one.info.project))).collect();
        self.people.retain(|(name, of, _)| (name, of) != (&who, &project));
        self.people.push((who.clone(), project.clone(), may));
        // A lost right acts at once, also on what he looks at.
        let blind = self.those(|one| self.right(&who, &one.info.project).is_none());
        for (face, _) in self.faces.iter().filter(|(_, one)| one.who == who) {
          for id in &blind {
            self.sessions.get_mut(id).map(|one| one.faces.remove(face));
            self.acts.push(Act::Tell { face: *face, told: Told::Removed(id.clone()) });
          }
        }
        for (id, had) in had {
          let has = self.sessions.get(&id).and_then(|one| self.right(&who, &one.info.project));
          if has != had {
            self.comes(&id, Came::tells(&has.map_or_else(|| format!("{who} has no right here any more"), |may| format!("{who} has the right to {} here from now on", json!(may).as_str().unwrap_or_default()))));
          }
        }
        self.acts.push(Act::Allow { who, project, may });
        self.ends();
        self.took(whom, key);
      }
      What::Login { service, name } => self.acts.push(Act::Login { face: signs()?, key, service, name }),
      What::Program { kit, file, words } => {
        let info = self.sessions.get(&own()?).map_or_default(|one| one.info.clone());
        self.acts.push(Act::Program { face: signs()?, key, info, kit, file, words });
      }
      What::Types { of, text } => self.acts.push(Act::Types { face: signs()?, key, of, text }),
      What::As { .. } => self.took(whom, key),
      What::Restart => {
        let face = signs()?;
        self.took(whom, key);
        self.acts.push(Act::End { face });
      }
      What::Here => {
        if let Whom::Face(id) = whom && let Some(face) = self.faces.get_mut(id) {
          face.here = now;
          // So what he looks at on another machine is awake too.
          let line = Line { key: key.clone(), session: String::new(), by: String::new(), from: None, what: What::Here };
          self.acts.extend(self.links.iter().filter(|(_, (_, of))| *of == Some(*id)).map(|(link, _)| Act::Pass { link: *link, line: line.clone() }));
          // What he looks at is awake when his next word comes.
          for id in self.those(|one| one.faces.contains_key(id) && !one.info.ended) {
            match self.sessions.get_mut(&id).map(|one| &mut one.phase) {
              Some(Phase::Ready { until, .. }) => *until = now + HERE,
              Some(Phase::Away) => self.steps(&id, true),
              _ => {}
            }
          }
        }
        self.took(whom, key);
      }
      What::Back { row } => self.speaks(&own()?, (whom, key, full), json!(["back", row, who]), false, false),
      What::Remove { row } => {
        let id = own()?;
        if let Some(one) = self.sessions.get_mut(&id) {
          one.leaves = Some((whom.clone(), key, row));
        }
        self.leaves(&id);
      }
      What::People => self.tell(whom, Told::Given { key, value: json!(self.everybody(now)) }),
      // The rest waits for the disk or a program, and `looks` alone names each.
      _ => {
        let mut of = Of { first: matches!(whom, Whom::Face(_)), agent: matches!(whom, Whom::Call(..)), by: if itself { near } else { String::new() }, guest: person != self.hello.you, who: person, ..Of::default() };
        if let Some(one) = session.as_ref().and_then(|id| self.sessions.get(id)) {
          (of.info, of.cwd, of.row) = (one.info.clone(), one.real(&self.roots, "."), one.stand.row);
          of.first |= !one.faces.is_empty();
          if let Whom::Call(_, name) = whom {
            // The kit that asked, since a newer one can stand in its place once a new daemon begins this again.
            of.mark = row_of(name).and_then(|row| one.stand.open.get(&row)?.form.get("mark")?.as_str().map(str::to_owned));
          }
          if matches!(line.what, What::Sent { .. }) {
            let mut near: Vec<&Session> = self.sessions.values().filter(|one| one.info.project == project).collect();
            near.sort_by(|one, other| other.stand.at.total_cmp(&one.stand.at));
            of.near = near.into_iter().take(NEAR).map(|one| one.info.clone()).collect();
          }
        }
        self.acts.push(Act::Look { whom: whom.clone(), line, of: Box::new(of) });
      }
    }
    Ok(())
  }

  /// A folder that a line names. An agent names it from where it works.
  fn folder(&self, near: &str, folder: PathBuf) -> PathBuf {
    self.sessions.get(near).filter(|_| !folder.as_os_str().is_empty()).map(|one| one.real(&self.roots, &folder.to_string_lossy())).unwrap_or(folder)
  }

  /// The sessions of a folder, or of all. From here on this face hears of each that changes.
  fn list(&mut self, whom: &Whom, who: &str, folder: Option<&Path>, ended: bool) -> Value {
    // For a face it is the folder of a project already, or no project is there.
    let exact = |folder: &Path| self.projects.iter().find(|(_, top)| *top == folder).map(|(id, _)| id.as_str());
    let list = folder.map_or_default(|folder| if matches!(whom, Whom::Face(_)) { exact(folder) } else { self.place(folder).map(|(project, _)| project) }.unwrap_or("none").to_owned());
    let all: Vec<Stands> = self.sessions.values().filter(|one| self.right(who, &one.info.project).is_some() && (list.is_empty() || one.info.project == list) && (ended || !one.away())).map(|one| one.stands(&self.gits)).chain(self.elsewhere().filter(|one| who == self.hello.you && (list.is_empty() || one.project == list) && (ended || one.does != Does::Ended))).collect();
    if let Whom::Face(face) = whom && let Some(face) = self.faces.get_mut(face) {
      face.list = Some(list);
    }
    json!(all)
  }

  /// Brings the words of a line to a session, and remembers who waits for what comes of them.
  fn speaks(&mut self, id: &str, (whom, key, full): (&Whom, String, String), said: Value, ask: bool, run: bool) {
    if let Some(one) = self.sessions.get(id).filter(|one| matches!(one.phase, Phase::Apart { until, .. } if until > self.looked + 30.0)) {
      let why = format!("{} waits for its next try, since furb ended each time as it opened. `furb repair` opens it now", one.info.name);
      return self.tell(whom, Told::refused(key, why));
    }
    // A word that he said on an old link can come behind the same one on the new link, which alone still waits.
    let newest = match (self.waits.get(&full).map(|one| &one.whom), whom) {
      (Some(Whom::Face(now)), Whom::Face(old)) => now <= old,
      _ => true,
    };
    if newest {
      self.waits.insert(full.clone(), Waits { whom: whom.clone(), key, ask, run });
    }
    self.comes(id, Came::keyed(full, said));
  }
}
