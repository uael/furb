//! What follows from each thing that happens. It owns how all sessions stand, and touches no disk, no process and no clock: what happened comes in, and what is
//! to be done goes out.

use crate::{jobs::STOPPED, looks, looks::Of, site::{Info, OPENS, TWICE}, stand::{Open, Stand, head}, work::{Body, Came, Stepped}};
use furb_log::{Entry, row_of};
use furb_machine::files::{Places, digest};
use furb_protocol::{Account, Command, Does, Hello, Kit, Line, May, Page, Person, Row, Settings, Stands, State, Stuck, Told, What, Word};
use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet}, mem, path::{Path, PathBuf}};

/// A session that hears nothing for so many seconds lets its Python go, unless somebody looks at it.
const STAYS: f64 = 10.0;
/// After so many seconds what found no place in a log is tried again.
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
/// So often it looks for what nobody uses.
const HOUR: f64 = 3600.0;
/// The log alone stays of a session that somebody ended so many seconds ago.
const WEEK: f64 = 7.0 * 24.0 * HOUR;
/// So many sessions of a project are asked what a person said there.
const NEAR: usize = 40;
/// After so many seconds with no word from his face a person counts as gone.
const HERE: f64 = 35.0;

/// Who wants an answer.
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub(crate) enum Whom {
  Face(u64),
  /// A person whose link closed before his line was heard. Nobody waits for the answer.
  Gone(String),
  /// A call `furb` of a session, by the id of that and the name of the call.
  Call(String, String),
}

pub(crate) enum Happened {
  Joined { face: u64, who: String },
  Left { face: u64 },
  Line { whom: Whom, line: Line },
  /// A session heard what came, and gives its Python back.
  Stepped { id: String, body: Option<Box<Body>>, stepped: Box<Stepped> },
  Rested { id: String },
  /// Its past is played again, and has come so many hundredths far.
  Opens { id: String, part: usize },
  Came { id: String, came: Came },
  Grows { id: String, name: String, thinks: bool, from: u64, text: String },
  Stuck { id: String, name: String, stuck: Option<Stuck> },
  /// Nobody can answer a reply as things stand, for this reason.
  Unanswered { id: String, name: String, why: String },
  /// One line for people.
  Notice(String),
  /// Another program of furb stands on the disk than the one that serves.
  Newer(String),
  /// The past for a face that opened a session, and what its commands wrote that still run.
  Opened { face: u64, id: String, page: Page, commands: Option<Value>, wrote: Vec<Told> },
  /// A session has its folder, the model that the settings chose for it, if nobody named one, and its past when it is a copy.
  Begun { whom: Whom, key: String, chosen: String, info: Info, project: PathBuf, copy: bool },
  Answered { whom: Whom, told: Told },
  Watched(Box<Watched>),
  /// Somebody changed a setting, so a look is due.
  Due,
  /// All settings of a session, after a change.
  Settings { id: String, settings: Settings },
  Accounts(Vec<Account>),
  Tick,
}

/// What a look at the settings, the kits and the projects found.
pub(crate) struct Watched {
  /// Whether a setting or a kit is another one than at the last look.
  pub(crate) changed: bool,
  pub(crate) kits: Vec<Kit>,
  pub(crate) limits: Limits,
  /// Each line of the settings that counts as not there, for a person.
  /// Each belongs to projects by their ids, or to furb itself for an empty one.
  pub(crate) wrong: Wrong,
  /// The projects whose folder has another name or place by now.
  pub(crate) moved: Vec<(String, PathBuf)>,
}

pub(crate) enum Act {
  Tell { face: u64, told: Told },
  /// Lets a session hear what came. With `first` a person waits for it.
  Step { info: Info, stand: Stand, body: Option<Box<Body>>, came: Vec<Came>, first: bool },
  /// A person waits by now for a session that has something to do. With `opens` he has it open, so what its kits look up goes first too.
  First { id: String, opens: bool },
  Rest { info: Info, stand: Stand, body: Box<Body> },
  /// Begins the call of a row, or goes on with it.
  Start { info: Info, name: String, model: String },
  /// Stops a call. A reply that names a model for `anew` begins again with that.
  Stop { id: String, name: String, anew: Option<String> },
  Hold { id: String, name: String, on: bool },
  Open { face: u64, info: Info, after: Option<i64>, most: usize, row: i64, commands: i64, runs: Vec<String> },
  /// Answers what only the disk knows.
  Look { whom: Whom, line: Line, of: Box<Of> },
  /// Tells what came of a word by now, under the key with which it was said.
  Recall { whom: Whom, key: String, info: Info, row: i64 },
  /// Finds the project of a new session, and copies the past of another one up to a row.
  Begin { whom: Whom, key: String, info: Info, copy: Option<(String, Option<i64>)> },
  /// Puts all files of a session into the trash.
  Remove { info: Info, whom: Whom, key: String },
  /// Looks whether a file changed that these sessions read from, or one of these projects has another folder.
  Watch { all: Vec<Info>, projects: BTreeMap<String, PathBuf> },
  /// Reads the settings of a session for who follows it.
  Settings(Info),
  /// Brings the second copy of a session up to its log.
  Spare(String),
  /// Takes away what a session left on the disk and has no use for. Of one that is `over`, which no thread has meanwhile, its log alone stays.
  Tidy { info: Info, stand: Stand, over: bool },
  /// Asks the providers how their accounts stand.
  Offers,
  Login { face: u64, key: String, service: String, name: String },
  Types { face: u64, key: String, of: String, text: String },
  Put(Info),
  Note { who: String, name: String, value: Value },
  /// Tells a face all that is kept for its person. What came for him before stands in it, and what comes later is told behind it.
  Notes { face: u64, who: String },
  Allow { who: String, project: String, may: Option<May> },
  End,
}

enum Phase {
  /// Its Python is not in memory.
  Away,
  /// A thread has it.
  Busy,
  /// It has nothing to do, and lets its Python go at this moment.
  Ready { until: f64, body: Option<Box<Body>> },
  /// It could not go on, at this moment.
  Halted { why: String, at: f64 },
  /// The daemon ended several times in a row as it opened. So it opens again at this moment and not before, whatever comes for it, and all others go on.
  Apart { why: String, until: f64 },
}

/// How far the work on an open call is. No log holds it, since a start of the daemon begins each open call again.
enum Goes {
  /// It has no place yet, for this reason, and each look tries it again.
  Waits(Stuck),
  /// Somebody has it. With a reason it does not get on.
  Runs(Option<Stuck>),
  /// No model can answer it until a setting, a kit, an account or the model is another one.
  Vain(Stuck),
}

impl Goes {
  const fn stuck(&self) -> Option<&Stuck> {
    match self {
      Self::Waits(stuck) | Self::Vain(stuck) | Self::Runs(Some(stuck)) => Some(stuck),
      Self::Runs(None) => None,
    }
  }

  const fn vain(&self) -> bool { matches!(self, Self::Vain(_)) }
}

struct Session {
  info: Info,
  /// The folder of its project.
  top: PathBuf,
  stand: Stand,
  phase: Phase,
  /// What came and is in no log yet.
  inbox: Vec<Came>,
  /// How far each open call is, by its row, and one that is not here is new. A step takes the stand along and gives it back as it was, so this stands beside it.
  calls: BTreeMap<i64, Goes>,
  /// The rows of its outbox that others have by now.
  heard: BTreeSet<i64>,
  /// Who follows it. One that still waits for the past keeps here what came meanwhile.
  faces: BTreeMap<u64, Option<Vec<Told>>>,
  commands: Vec<Command>,
  /// Who waits for what a program of his prints.
  prints: BTreeMap<String, (Whom, String)>,
  /// The last number that an ask of a person got.
  asks: i64,
  /// Who waits until it is removed.
  leaves: Option<(Whom, String)>,
  /// The lines that came before anybody read its log, when only its first step can do so, as for a copy: until then nobody knows how it stands.
  later: Option<Vec<(Whom, Line)>>,
  /// How many hundredths of its past have played, while a thread opens it.
  plays: Option<usize>,
  /// When its second copy was made last, and up to which row.
  spared: (f64, i64),
  shown: String,
}

/// Lines of what is wrong, each with the ids of the projects that it concerns, and an empty one for furb itself.
pub(crate) type Wrong = BTreeMap<String, BTreeSet<String>>;

struct Face {
  who: String,
  /// When it said last that a person looks at it.
  here: f64,
  /// The projects whose list it follows: all for an empty name.
  list: Option<String>,
  /// The lines of what is wrong that it has.
  warned: BTreeSet<String>,
}

/// How many agents may work at once.
#[derive(Clone, Debug, Default)]
pub(crate) struct Limits {
  /// Of all, or 0.
  pub(crate) most: u64,
  /// Of the models whose names begin so.
  pub(crate) models: BTreeMap<String, u64>,
  /// The model for which each name stands.
  pub(crate) names: BTreeMap<String, String>,
  /// Whether the disk has no room for anything new.
  pub(crate) full: bool,
}

/// What somebody waits for who sent a line.
struct Waits {
  whom: Whom,
  key: String,
  ask: bool,
  run: bool,
}

pub(crate) struct Core {
  hello: Hello,
  /// Where the paths of every agent lie, but for its own folders.
  roots: Places,
  sessions: BTreeMap<String, Session>,
  projects: BTreeMap<String, PathBuf>,
  /// Each one with his project, or none for all, and his right. Who lost it stays with none, so that what he began ends also after a kill.
  people: Vec<(String, String, Option<May>)>,
  faces: BTreeMap<u64, Face>,
  waits: BTreeMap<String, Waits>,
  /// When it looked last whether a setting or a kit changed.
  looked: f64,
  /// When it asked last how the accounts stand.
  offered: f64,
  /// When it looked last for what nobody uses.
  tidied: f64,
  kits: Vec<Kit>,
  accounts: Vec<Account>,
  limits: Limits,
  /// Each line of the settings that counts as not there.
  wrong: Wrong,
  /// When each person left his last face.
  gone: BTreeMap<String, f64>,
  /// The program that a restart would take, when it is another one.
  newer: Option<String>,
  /// The people as the faces know them.
  shown: String,
  acts: Vec<Act>,
}

impl Session {
  fn new(info: Info, stand: Stand, top: PathBuf) -> Self {
    Self { info, top, stand, phase: Phase::Away, inbox: Vec::new(), calls: BTreeMap::new(), heard: BTreeSet::new(), faces: BTreeMap::new(), commands: Vec::new(), prints: BTreeMap::new(), asks: 0, leaves: None, later: None, plays: None, spared: (0.0, 0), shown: String::new() }
  }

  /// Whether somebody has an open call already.
  fn works(&self, row: i64) -> bool { matches!(self.calls.get(&row), Some(Goes::Runs(_))) }

  fn stands(&self) -> Stands {
    let stand = &self.stand;
    let (mut does, mut why, mut on, mut until) = (stand.does(), String::new(), String::new(), None);
    if let Phase::Halted { why: halted, .. } | Phase::Apart { why: halted, .. } = &self.phase {
      (does, why) = (Does::Halted, halted.clone());
    } else if let Some(part) = self.plays {
      (does, why) = (Does::Opens, format!("{part}%"));
    } else if self.later.is_some() {
      // It was at work, and its log is being read.
      does = Does::Works;
    } else if self.info.ended {
      does = Does::Ended;
    } else if does == Does::Waits && let Some((row, one)) = stand.waits() {
      why = if one.text.is_empty() { format!("{}{row}", one.kind) } else { head(&one.text, 200) };
      on.clone_from(&one.to);
    } else if does == Does::Works && let Some(one) = self.calls.values().find_map(Goes::stuck) {
      (why, until) = (one.why.clone(), one.until);
    }
    Stands {
      id: self.info.id.clone(), name: self.info.name.clone(), project: self.info.project.clone(), folder: self.info.folder.clone(), top: self.top.clone(), by: self.info.by.clone(), does, why, on, until, since: stand.since, born: self.info.born, last: stand.last,
      first: stand.first.clone(), said: stand.said.clone(), question: stand.open.values().find(|one| one.asks_people()).map_or_default(|one| one.text.clone()),
      model: if stand.model.is_empty() { self.info.model.clone() } else { stand.model.clone() }, used: stand.used, cached: stand.cached, written: stand.written, lasts: stand.lasts, window: stand.window, cost: stand.cost,
    }
  }

  /// Where a path of its agent is on the disk, as `.` for the folder in which its next command runs. That folder can begin with `~` or `$FURB_ROOT`, so nothing
  /// else joins a path to it.
  fn real(&self, roots: &Places, path: &str) -> PathBuf { self.info.places(roots).real(&self.stand.cwd, path).components().collect() }

  fn state(&self, roots: &Places, unread: Vec<i64>) -> State {
    let mut runs = self.stand.runs();
    for one in &mut runs {
      one.stuck = row_of(&one.name).and_then(|row| self.calls.get(&row)?.stuck().cloned());
    }
    State { stands: self.stands(), cwd: self.real(roots, "."), runs, asks: self.stand.asks(), owes: self.stand.owes.iter().filter_map(|name| self.stand.asked.get(name).cloned()).collect(), held: self.stand.held.clone(), clock: self.stand.clock, commands: self.commands.clone(), row: self.stand.row, read: self.stand.read, unread, cuts: self.stand.cuts.clone() }
  }

  /// Whether a person waits for what it does next: he looks at it, or his word is the last that came.
  fn first(&self) -> bool {
    let his = |key: &String| key.starts_with('@');
    !self.faces.is_empty() || !self.prints.is_empty() || self.stand.asked.values().any(his) || self.inbox.iter().filter_map(|came| came.key.as_ref()).any(his)
  }

  /// Whether a change of a setting or a kit acts on it at once, and not when it wakes.
  fn watched(&self) -> bool { !self.info.ended && (!self.faces.is_empty() || !matches!(self.phase, Phase::Away) || self.seeks()) }

  /// Whether a reply of it still waits for the first word of a model.
  fn seeks(&self) -> bool { self.stand.open.values().any(|open| open.kind == "reply" && !open.began) }

  /// When its agent wants to be woken. One that was put away is woken only for a program that runs, as for who asked it since.
  fn clock(&self) -> Option<f64> { self.stand.clock.filter(|_| !self.info.ended || !self.stand.running.is_empty()) }

  /// The folder of its project by its last name.
  fn place(&self) -> String { self.top.file_name().map_or_default(|top| top.to_string_lossy().into_owned()) }

  /// Whether a name means it: its own, one that it bore before or that its agent has until it hears the new one, or its own with the folder of its project behind an @.
  fn bears(&self, name: &str) -> bool { self.info.name == name || self.stand.name == name || self.stand.was.iter().any(|was| was == name) || name.rsplit_once('@').is_some_and(|(own, top)| own == self.info.name && top == self.place()) }

  /// When something comes due for it by itself.
  fn next(&self) -> Option<f64> {
    let clock = self.clock();
    match &self.phase {
      Phase::Busy => None,
      Phase::Away => clock,
      Phase::Ready { until, body } => {
        let rests = if body.as_ref().is_some_and(|body| body.dear()) { 0.0 } else { *until };
        Some(clock.map_or(rests, |clock| clock.min(rests)))
      }
      Phase::Halted { at, .. } => (!self.inbox.is_empty()).then_some(at + AGAIN),
      Phase::Apart { until, .. } => until.is_finite().then_some(*until),
    }
  }
}

/// The commands of all kits as data, from the parameters as Python writes them.
fn commands(kits: &Value) -> Vec<Command> {
  let mut all = Vec::new();
  for (kit, one) in kits.as_object().into_iter().flatten() {
    for (name, told) in one.as_object().into_iter().flatten() {
      let words = told.get(0).and_then(Value::as_array).into_iter().flatten().filter_map(Value::as_str).map(word).collect();
      let about = told.get(1).and_then(Value::as_str).unwrap_or_default().to_owned();
      all.push(Command { name: name.clone(), kit: kit.clone(), about, words });
    }
  }
  all
}

fn word(text: &str) -> Word {
  let name: String = text.chars().take_while(|c| !matches!(c, ':' | '=')).collect();
  let rest = text.get(name.len()..).unwrap_or_default();
  let (kind, must) = match rest.strip_prefix(':') {
    Some(kind) => kind.split_once(" = ").map_or((kind, true), |(kind, _)| (kind, false)),
    None => ("", rest.is_empty() && !name.starts_with('*')),
  };
  let kind = kind.trim().trim_matches('\'').to_owned();
  let choices = kind.strip_prefix("typing.Literal[").and_then(|all| all.strip_suffix(']')).and_then(|all| serde_json::from_str(&format!("[{}]", all.replace('\'', "\""))).ok()).unwrap_or_default();
  Word { name: name.trim().to_owned(), kind, choices, must }
}

impl Core {
  /// The sessions as the index holds them. Those that were at work go on at once.
  pub(crate) fn new(hello: Hello, sessions: Vec<(Info, Stand, u32)>, projects: BTreeMap<String, PathBuf>, people: Vec<(String, String, Option<May>)>, seen: Option<Watched>, roots: Places) -> Self {
    let (now, busy): (f64, Vec<String>) = (hello.now, sessions.iter().filter(|(.., opens)| (1..=TWICE).contains(opens)).map(|(info, ..)| info.id.clone()).collect());
    let sessions = sessions.into_iter().map(|(info, stand, opens)| {
      let why = format!("furb ended {opens} times in a row as it opened");
      let phase = match opens {
        0..=TWICE => Phase::Away,
        // Somebody else ended furb perhaps, so each try waits twice as long as the one before.
        3..=OPENS => {
          let waits = f64::from(1_u32 << (opens - TWICE - 1));
          Phase::Apart { why: format!("{why}, so it opens again in {waits:.0} s"), until: now + waits }
        }
        _ => Phase::Apart { why: format!("{why}, so it stands aside and all others go on"), until: f64::INFINITY },
      };
      let top = projects.get(&info.project).cloned().unwrap_or_default();
      (info.id.clone(), Session { later: ((1..=OPENS).contains(&opens) && stand.at == 0.0).then(Vec::new), phase, ..Session::new(info, stand, top) })
    }).collect();
    let mut core = Self { hello, roots, sessions, projects, people, faces: BTreeMap::new(), waits: BTreeMap::new(), looked: now, offered: 0.0, tidied: now - HOUR + 10.0, kits: Vec::new(), accounts: Vec::new(), limits: Limits::default(), wrong: Wrong::new(), gone: BTreeMap::new(), newer: None, shown: String::new(), acts: Vec::new() };
    if let Some(seen) = seen {
      core.happens(Happened::Watched(Box::new(seen)), now);
    }
    for id in busy {
      core.steps(&id, true);
    }
    core.ends();
    core
  }

  /// The next moment at which something comes due by itself.
  pub(crate) fn next(&self, now: f64) -> Option<f64> {
    let watch = self.watches(now).map(|every| self.looked + every);
    self.sessions.values().filter_map(Session::next).chain(watch).min_by(f64::total_cmp)
  }

  /// After how many seconds it looks again at the settings and the kits: soon while somebody is there or an agent is awake, and never when nobody would see it.
  fn watches(&self, now: f64) -> Option<f64> {
    let awake = self.sessions.values().any(|one| matches!(one.phase, Phase::Busy | Phase::Ready { .. }) || one.seeks()) || self.faces.values().any(|face| now < face.here + HERE);
    if awake || self.limits.full { Some(WATCH) } else { (!self.faces.is_empty()).then_some(SELDOM) }
  }

  /// What is to do now. All that a face is told passes here, so nobody else hears what is for the owner alone.
  pub(crate) fn acts(&mut self) -> Vec<Act> {
    let mut acts = mem::take(&mut self.acts);
    acts.retain_mut(|act| match act {
      Act::Tell { face, told } if self.faces.get(face).is_some_and(|one| one.who != self.hello.you) => match told {
        Told::Accounts(_) => false,
        Told::Settings(settings) => {
          looks::hides(settings);
          true
        }
        _ => true,
      },
      _ => true,
    });
    acts
  }

  #[expect(clippy::too_many_lines, reason = "each thing that happens is one arm")]
  pub(crate) fn happens(&mut self, happened: Happened, now: f64) {
    match happened {
      Happened::Joined { face, who } => {
        self.acts.push(Act::Tell { face, told: Told::Hello(Hello { you: who.clone(), owner: who == self.hello.you, now, ..self.hello.clone() }) });
        self.acts.push(Act::Notes { face, who: who.clone() });
        for told in [Told::Kits(self.kits.clone()), Told::Accounts(self.accounts.clone()), Told::People(self.everybody(now))].into_iter().chain(self.newer.clone().map(Told::Newer)) {
          self.acts.push(Act::Tell { face, told });
        }
        self.faces.insert(face, Face { who, here: 0.0, list: None, warned: BTreeSet::new() });
        self.warns(face);
        self.offers(now, OFFERS);
      }
      Happened::Left { face } => {
        let seen = self.faces.get(&face).is_some_and(|face| face.here > 0.0);
        let who = self.faces.remove(&face).map(|face| {
          if face.here > 0.0 {
            self.gone.insert(face.who.clone(), now);
          }
          face.who
        });
        for one in self.sessions.values_mut() {
          one.faces.remove(&face);
          // What he said before he went is heard. Only his look at the session goes with him.
          one.later.iter_mut().for_each(|later| later.retain_mut(|(whom, line)| {
            if *whom != Whom::Face(face) {
              return true;
            }
            *whom = Whom::Gone(who.clone().unwrap_or_default());
            !matches!(line.what, What::Open { .. })
          }));
        }
        self.waits.retain(|_, one| one.whom != Whom::Face(face));
        // A program that a command line ran ends with it. What a person began in a window goes on without that.
        if !seen {
          let cut: Vec<(String, String)> = self.sessions.iter().flat_map(|(id, one)| one.prints.iter().filter(|(_, (whom, _))| *whom == Whom::Face(face)).map(|(name, _)| (id.clone(), name.clone()))).collect();
          for (id, name) in cut {
            self.comes(&id, Came::new(json!(["run", format!("# furb\nstop({})", json!(name))])));
          }
        }
      }
      Happened::Line { whom, line } => self.line(&whom, line, now),
      Happened::Stepped { id, body, stepped } => self.stepped(&id, body, *stepped, now),
      Happened::Opens { id, part } => {
        if let Some(one) = self.sessions.get_mut(&id) {
          one.plays = Some(part);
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
      Happened::Grows { id, name, thinks, from, text } => self.follow(&id, &Told::Grows { session: id.clone(), name, thinks, from, text }),
      Happened::Stuck { id, name, stuck } => {
        if let Some(one) = self.sessions.get_mut(&id) && let Some(Goes::Runs(was)) = one.stand.named(&name).and_then(|row| one.calls.get_mut(&row)) {
          if stuck.is_some() != was.is_some() {
            // A limit was met or is over, so what the accounts said before is old. The next look at the settings asks them.
            self.offered = 0.0;
          }
          *was = stuck;
        }
        self.show(&id);
      }
      Happened::Unanswered { id, name, why } => {
        if let Some(one) = self.sessions.get_mut(&id) && let Some(row) = one.stand.named(&name) {
          one.calls.insert(row, Goes::Vain(Stuck { why, until: None, turn: false }));
        }
        self.show(&id);
      }
      Happened::Notice(text) => self.notice(&text),
      Happened::Newer(name) => {
        self.tells(&Told::Newer(name.clone()));
        self.newer = Some(name);
      }
      Happened::Opened { face, id, page, commands: kits, wrote } => {
        let unread = self.unread(&id);
        let Some(one) = self.sessions.get_mut(&id) else { return };
        if let Some(kits) = kits {
          one.commands = commands(&kits);
        }
        let Some(waits) = one.faces.get_mut(&face) else { return };
        let later = waits.take().unwrap_or_default();
        let first = [Told::State(Box::new(one.state(&self.roots, unread))), Told::Rows(page)];
        self.acts.extend(first.into_iter().chain(wrote).chain(later).map(|told| Act::Tell { face, told }));
      }
      Happened::Begun { whom, key, chosen, mut info, project, copy } => {
        let id = info.id.clone();
        self.moves(&info.project, &project);
        if !self.sessions.contains_key(&id) {
          info.name = self.free(&info.name, &info.project, &id);
          self.acts.push(Act::Put(info.clone()));
        }
        let stand = Stand { name: info.name.clone(), model: info.model.clone(), chosen, since: now, at: now, ..Stand::default() };
        // A copy has a past that nobody read yet.
        let one = self.sessions.entry(id.clone()).or_insert_with(|| Session { later: copy.then(Vec::new), ..Session::new(info, stand, project) });
        let value = json!(one.stands());
        self.tell(&whom, Told::Given { key, value });
        self.steps(&id, true);
        self.show(&id);
      }
      Happened::Answered { whom, told } => self.tell(&whom, told),
      Happened::Accounts(accounts) => {
        if json!(accounts) != json!(self.accounts) {
          self.accounts.clone_from(&accounts);
          self.tells(&Told::Accounts(accounts));
          self.tries();
        }
      }
      Happened::Settings { id, settings } => self.follow(&id, &Told::Settings(Box::new(settings))),
      Happened::Due => self.looked = 0.0,
      Happened::Watched(seen) => {
        let Watched { changed, kits, limits, wrong, moved } = *seen;
        self.watched(kits);
        let was = mem::replace(&mut self.limits, limits);
        if was.full && !self.limits.full {
          let all: Vec<String> = self.sessions.keys().cloned().collect();
          for id in all {
            self.begins(&id);
          }
        }
        self.wrong = wrong;
        let faces: Vec<u64> = self.faces.keys().copied().collect();
        for face in faces {
          self.warns(face);
        }
        for (project, folder) in moved {
          self.moves(&project, &folder);
        }
        if !changed {
          return;
        }
        self.acts.push(Act::Offers);
        let followed = self.sessions.values().filter(|one| !one.faces.is_empty()).map(|one| Act::Settings(one.info.clone()));
        self.acts.extend(followed);
        let watched: Vec<String> = self.sessions.iter().filter(|(_, one)| one.watched()).map(|(id, _)| id.clone()).collect();
        for id in watched {
          self.renews(&id, false);
          self.steps(&id, true);
        }
        self.tries();
        self.places();
      }
      Happened::Tick => self.tick(now),
    }
    self.tidies(now);
    if self.looked == 0.0 || self.watches(now).is_some_and(|every| now >= self.looked + every) {
      self.looked = now;
      let all: Vec<Info> = self.sessions.values().filter(|one| one.watched()).map(|one| one.info.clone()).collect();
      let projects = all.iter().filter_map(|info| self.projects.get_key_value(&info.project)).map(|(id, folder)| (id.clone(), folder.clone())).collect();
      self.acts.push(Act::Watch { all, projects });
      self.offers(now, FRESH);
      let people = self.everybody(now);
      let shown = json!(people).to_string();
      if shown != self.shown {
        self.shown = shown;
        self.tells(&Told::People(people));
      }
    }
  }

  /// Lets go of what nobody uses.
  fn tidies(&mut self, now: f64) {
    if now < self.tidied + HOUR {
      return;
    }
    self.tidied = now;
    for one in self.sessions.values_mut() {
      let over = one.info.ended && now > one.stand.at + WEEK && matches!(one.phase, Phase::Away);
      if over {
        one.phase = Phase::Busy;
      }
      self.acts.push(Act::Tidy { info: one.info.clone(), stand: one.stand.clone(), over });
    }
  }

  /// Tells a face of the owner once what is wrong with furb itself, and what is wrong in the project of each session that it follows.
  fn warns(&mut self, id: u64) {
    let Some(face) = self.faces.get_mut(&id).filter(|face| face.who == self.hello.you) else { return };
    let near: BTreeSet<&str> = self.sessions.values().filter(|one| one.faces.contains_key(&id)).map(|one| one.info.project.as_str()).chain([""]).collect();
    face.warned.retain(|line| self.wrong.contains_key(line));
    for (line, _) in self.wrong.iter().filter(|(_, of)| of.iter().any(|one| near.contains(one.as_str()))) {
      if face.warned.insert(line.clone()) {
        self.acts.push(Act::Tell { face: id, told: Told::Notice(line.clone()) });
      }
    }
  }

  /// Tells the owner a line that belongs to no session.
  fn notice(&mut self, text: &str) {
    let own = self.faces.iter().filter(|(_, face)| face.who == self.hello.you).map(|(face, _)| Act::Tell { face: *face, told: Told::Notice(text.to_owned()) });
    self.acts.extend(own);
  }

  /// Begins each reply again that nobody could answer.
  fn tries(&mut self) {
    let all: Vec<String> = self.sessions.iter_mut().filter_map(|(id, one)| (one.calls.extract_if(.., |_, goes| goes.vain()).count() > 0).then(|| id.clone())).collect();
    for id in all {
      self.begins(&id);
      self.show(&id);
    }
  }

  /// Asks the providers how their accounts stand when that is so many seconds old and somebody can see it.
  fn offers(&mut self, now: f64, old: f64) {
    if now > self.offered + old && !self.faces.is_empty() {
      self.offered = now;
      self.acts.push(Act::Offers);
    }
  }

  /// From now on a project has this folder, with all that its sessions have there.
  fn moves(&mut self, project: &str, to: &Path) {
    let Some(from) = self.projects.insert(project.to_owned(), to.to_owned()).filter(|from| from != to) else { return };
    let mut all = Vec::new();
    for (id, one) in self.sessions.iter_mut().filter(|(_, one)| one.info.project == project) {
      to.clone_into(&mut one.top);
      let cwd = one.real(&self.roots, ".");
      if let Ok(rest) = one.info.folder.strip_prefix(&from) {
        one.info.folder = to.join(rest).components().collect();
        self.acts.push(Act::Put(one.info.clone()));
        all.push((id.clone(), one.stand.cwd.clone(), cwd.strip_prefix(&from).ok().map(|rest| to.join(rest).components().collect::<PathBuf>())));
      }
    }
    for (id, was, cwd) in all {
      if let Some(cwd) = cwd {
        self.comes(&id, Came::set(format!("if me.cwd == {}: me.cwd = {}", json!(was), json!(cwd))));
      }
      self.show(&id);
    }
  }

  /// The rows of what a session said to others that they have not read yet.
  fn unread(&self, id: &str) -> Vec<i64> {
    let came = self.sessions.values().flat_map(|one| &one.stand.words).filter(|(from, _)| from == id).map(|(_, row)| *row);
    let all: BTreeSet<i64> = came.chain(self.sessions.get(id).into_iter().flat_map(|one| one.stand.outbox.iter().copied())).collect();
    all.into_iter().collect()
  }

  /// Says something to every face.
  fn tells(&mut self, told: &Told) {
    for face in self.faces.keys() {
      self.acts.push(Act::Tell { face: *face, told: told.clone() });
    }
  }

  /// Takes the kits as they are now, and tells each face what changed of them.
  fn watched(&mut self, kits: Vec<Kit>) {
    let old: BTreeMap<String, Value> = self.kits.iter().map(|one| (one.name.clone(), json!(one))).collect();
    let mut news: Vec<Kit> = kits.iter().filter(|one| old.get(&one.name) != Some(&json!(one))).cloned().collect();
    news.extend(self.kits.iter().filter(|one| !kits.iter().any(|new| new.name == one.name)).map(|one| Kit { on: false, window: String::new(), ..one.clone() }));
    self.kits = kits;
    if !news.is_empty() {
      self.tells(&Told::Kits(news));
    }
  }

  /// Each one who has a right here.
  fn everybody(&self, now: f64) -> Vec<Person> {
    let person = |name: &str, may: May| {
      let faces = (0..).zip(self.faces.values().filter(|face| face.who == name && now < face.here + HERE)).last().map_or(0, |(before, _)| before + 1);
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

  /// Whether so many agents work with this model, or at all, that another one has to wait.
  fn full(&self, model: &str) -> bool {
    let Limits { most, models, names, .. } = &self.limits;
    let real = |word: &str| names.get(word.split('/').next().unwrap_or_default()).map_or_else(|| word.to_owned(), String::clone);
    let work = |head: &str| self.sessions.values().filter(|one| one.stand.open.iter().any(|(row, open)| open.kind == "reply" && real(&open.text).starts_with(head) && one.works(*row))).count() as u64;
    *most > 0 && work("") >= *most || models.iter().any(|(head, most)| real(model).starts_with(head.as_str()) && work(head) >= *most)
  }

  /// Begins the replies that waited for a place, the oldest first.
  fn places(&mut self) {
    let mut waits: Vec<(f64, String)> = self.sessions.iter().filter_map(|(id, one)| Some((one.stand.open.iter().find(|(row, open)| open.kind == "reply" && !one.works(**row))?.1.since, id.clone()))).collect();
    waits.sort_by(|one, other| one.0.total_cmp(&other.0));
    for (_, id) in waits {
      self.begins(&id);
      self.show(&id);
    }
  }

  fn tick(&mut self, now: f64) {
    let due: Vec<String> = self.sessions.iter().filter(|(_, one)| one.next().is_some_and(|at| at <= now)).map(|(id, _)| id.clone()).collect();
    for id in due {
      let Some(one) = self.sessions.get_mut(&id) else { continue };
      if matches!(one.phase, Phase::Apart { .. }) {
        one.phase = Phase::Away;
        self.steps(&id, true);
      } else if one.clock().is_some_and(|clock| clock <= now) {
        self.comes(&id, Came::new(json!(["clock"])));
      } else if matches!(one.phase, Phase::Halted { .. }) {
        self.steps(&id, true);
      } else {
        self.rests(&id);
      }
    }
  }

  /// Lets the Python of a session go.
  fn rests(&mut self, id: &str) {
    self.spares(id, f64::MAX);
    let Some(one) = self.sessions.get_mut(id) else { return };
    if let Phase::Ready { body, .. } = mem::replace(&mut one.phase, Phase::Away) && let Some(body) = body {
      one.phase = Phase::Busy;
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
      one.inbox.push(came);
    }
    self.steps(id, false);
  }

  /// Gives a session all that came for it, unless a thread has it. With `opens` also when nothing came.
  fn steps(&mut self, id: &str, opens: bool) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    let first = one.first();
    if first && matches!(one.phase, Phase::Busy) {
      self.acts.push(Act::First { id: id.to_owned(), opens: !one.faces.is_empty() });
    }
    if matches!(one.phase, Phase::Busy | Phase::Apart { .. }) || one.inbox.is_empty() && !opens {
      return;
    }
    let body = if let Phase::Ready { body, .. } = mem::replace(&mut one.phase, Phase::Busy) { body } else { None };
    self.acts.push(Act::Step { info: one.info.clone(), stand: one.stand.clone(), body, came: mem::take(&mut one.inbox), first });
  }

  fn stepped(&mut self, id: &str, body: Option<Box<Body>>, stepped: Stepped, now: f64) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    let Stepped { mut stand, rows, kept, refused: no, back, todo, unheard, commands: kits, halted } = stepped;
    one.heard.retain(|row| stand.outbox.remove(row));
    let gone: Vec<String> = one.stand.open.iter().filter(|(row, _)| back && !stand.open.contains_key(row)).map(|(row, open)| format!("{}{row}", open.kind)).collect();
    let taken: Vec<(String, String)> = one.stand.asked.iter().filter(|(name, _)| back && !stand.asked.contains_key(*name)).map(|(name, key)| (name.clone(), key.clone())).collect();
    let other = one.stand.model != stand.model;
    let cut = stand.cuts.last() > one.stand.cuts.last();
    let over = one.stand.open.iter().any(|(row, open)| open.kind == "reply" && !stand.open.contains_key(row));
    for name in gone {
      self.holds(id, "stop", &name);
    }
    for (name, asked) in taken {
      self.answers(&format!("{id} stop {name}"), &asked, Value::Null, "its session went back to before this question");
    }
    let Some(one) = self.sessions.get_mut(id) else { return };
    let looks = one.faces.keys().filter_map(|face| self.faces.get(face)).any(|face| now < face.here + HERE);
    let (later, until) = (one.later.take(), now + if looks { HERE } else { STAYS });
    one.plays = None;
    let heard: BTreeSet<String> = one.stand.words.iter().filter(|word| !stand.words.contains(word)).chain(stand.words.iter().filter(|word| !one.stand.words.contains(word))).map(|(from, _)| from.clone()).collect();
    one.stand = stand;
    if let Some(kits) = kits {
      one.commands = commands(&kits);
    }
    // With another model somebody may answer.
    one.calls.retain(|row, goes| one.stand.open.contains_key(row) && !(other && goes.vain()));
    one.phase = match &halted {
      Some(why) => Phase::Halted { why: why.clone(), at: now },
      None => Phase::Ready { until, body },
    };
    let (mut refused, newer) = (Vec::new(), mem::take(&mut one.inbox));
    for came in unheard {
      // Who speaks hears at once that it found no place. The end of a call waits for the next try, and so does an answer to this agent.
      if came.key.as_ref().is_some_and(|key| came.kind() == "say" || self.waits.contains_key(key)) { refused.push(came) } else { one.inbox.push(came) }
    }
    one.inbox.extend(newer);
    let name = one.info.name.clone();
    for came in refused {
      // A stop holds also while the agent cannot hear it: what it began ends, and it reads so once it goes on.
      if came.kind() == "run" && came.text(1).lines().last() == Some("stop()") && let Some(one) = self.sessions.get(id) {
        let runs = one.stand.open.iter().filter(|(row, open)| open.kind != "ask" && one.works(**row)).map(|(row, open)| format!("{}{row}", open.kind));
        self.acts.extend(runs.map(|name| Act::Stop { id: id.to_owned(), name, anew: None }));
      }
      self.unheard(&name, &came, halted.as_deref().unwrap_or_default());
    }
    for (key, why) in no {
      if let Some(waits) = self.waits.remove(&key) {
        self.tell(&waits.whom, Told::refused(waits.key, why));
      }
    }
    for (key, row, again) in kept {
      self.kept(id, &key, row, again);
    }
    self.rows(id, rows);
    if cut {
      self.cools(id);
    }
    for call in todo {
      self.others(id, &call);
    }
    if over {
      // Who waits longer has a place before the next reply of this one.
      self.places();
    }
    // What begins in this step has the new model already.
    if other {
      self.renews(id, true);
    }
    self.begins(id);
    if over {
      // What it used is off the limit of its account.
      self.offers(now, OFFERS);
    }
    if halted.is_none() {
      self.spares(id, now);
      self.steps(id, false);
    }
    self.show(id);
    for from in heard {
      self.show(&from);
    }
    for (whom, line) in later.into_iter().flatten() {
      self.line(&whom, line, now);
    }
    self.leaves(id);
    let ready: Vec<(f64, String)> = self.sessions.iter().filter_map(|(id, one)| if let Phase::Ready { until, .. } = one.phase { Some((until, id.clone())) } else { None }).collect();
    if ready.len() > MOST && let Some((_, oldest)) = ready.into_iter().min_by(|one, other| one.0.total_cmp(&other.0)) {
      self.rests(&oldest);
    }
  }

  /// Tells who said something to a session that it did not hear it, and why: a face at once, an agent by the end of its question or by a word of furb.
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

  /// A word has its place in a log.
  fn kept(&mut self, id: &str, key: &str, row: i64, again: bool) {
    if let Some(waits) = self.waits.get(key) {
      let (whom, own, ask, run) = (waits.whom.clone(), waits.key.clone(), waits.ask, waits.run);
      if !ask {
        self.waits.remove(key);
      }
      if again && row == 0 {
        self.waits.remove(key);
        self.tell(&whom, Told::refused(own, "this question is over: somebody answered it, or it was taken back"));
        return;
      }
      let Some(one) = self.sessions.get_mut(id) else { return };
      if run {
        one.prints.insert(format!("run{}", row + 1), (whom.clone(), own.clone()));
      }
      if again && ask {
        // It was heard before the link broke, so its answer can stand in the log already. Else it comes once it is there.
        self.acts.push(Act::Recall { whom: whom.clone(), key: own.clone(), info: one.info.clone(), row });
      }
      self.tell(&whom, Told::Kept { key: own, row });
    } else if let Some((from, row)) = key.split_once(' ').and_then(|(from, row)| Some((from, row.parse::<i64>().ok()?))) {
      self.heard(from, row);
    }
  }

  /// What a session said to others has arrived.
  fn heard(&mut self, id: &str, row: i64) {
    if let Some(one) = self.sessions.get_mut(id) && (one.stand.outbox.remove(&row) || matches!(one.phase, Phase::Busy)) {
      one.heard.insert(row);
    }
  }

  fn rows(&mut self, id: &str, rows: Vec<Row>) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    let over: Vec<String> = one.prints.keys().filter(|name| !one.stand.running.contains_key(*name)).cloned().collect();
    for name in over {
      // The log holds all that it printed, also before the daemon began anew.
      if let (Some(row), Some((whom, key))) = (row_of(&name), one.prints.remove(&name)) {
        self.acts.push(Act::Recall { whom, key, info: one.info.clone(), row: row - 1 });
      }
    }
    if !rows.is_empty() {
      self.follow(id, &Told::Rows(Page { session: id.to_owned(), rows, first: false }));
    }
  }

  /// Says something to each face that follows a session.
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
    let state = one.state(&self.roots, unread);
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

  fn tell(&mut self, whom: &Whom, told: Told) {
    match whom {
      Whom::Face(face) => self.acts.push(Act::Tell { face: *face, told }),
      Whom::Gone(_) => {}
      Whom::Call(id, name) => {
        let done = match told {
          Told::Given { value, .. } => json!(["done", name, value, null]),
          Told::Refused { why, printed, .. } => json!(["done", name, null, printed + &why]),
          Told::Kept { row, .. } => {
            let does = self.sessions.get(id).and_then(|one| one.stand.open.get(&row_of(name)?)?.form.get("do")?.as_str());
            if matches!(does, Some("ask" | "run")) {
              return;
            }
            json!(["done", name, row, null])
          }
          Told::Hello(_) | Told::State(_) | Told::Rows(_) | Told::Grows { .. } | Told::Sessions(_) | Told::Removed(_) | Told::Notes(_) | Told::Settings(_) | Told::People(_) | Told::Accounts(_) | Told::Signs { .. } | Told::Kits(_) | Told::Newer(_) | Told::Notice(_) => return,
        };
        self.comes(&id.clone(), Came::new(done));
      }
    }
  }

  /// Begins each open call that no thread has.
  fn begins(&mut self, id: &str) {
    let Some(one) = self.sessions.get(id).filter(|_| !self.limits.full) else { return };
    let now = one.stand.at;
    let new: Vec<(i64, Open)> = one.stand.open.iter().filter(|(row, open)| open.kind != "run" && !open.waits && matches!(one.calls.get(row), None | Some(Goes::Waits(_)))).map(|(row, open)| (*row, open.clone())).collect();
    for (row, open) in new {
      let name = format!("{}{row}", open.kind);
      let Some(one) = self.sessions.get_mut(id) else { return };
      let model = one.stand.model.clone();
      if open.kind == "reply" && !open.first && self.full(&model) {
        if let Some(one) = self.sessions.get_mut(id) {
          one.calls.insert(row, Goes::Waits(Stuck { why: "as many agents work as the settings allow".to_owned(), until: None, turn: true }));
        }
        continue;
      }
      let Some(one) = self.sessions.get_mut(id) else { return };
      one.calls.insert(row, Goes::Runs(None));
      if matches!(open.kind.as_str(), "furb" | "look") {
        // What a face can ask, an agent can. Said again after a start of the daemon it bears the same key, so it counts once.
        let mut line = open.form;
        if let Some(line) = line.as_object_mut() {
          line.insert("key".to_owned(), json!(name));
        }
        match serde_json::from_value(line) {
          Ok(line) => self.line(&Whom::Call(id.to_owned(), name), line, now),
          Err(why) => self.comes(id, Came::new(json!(["done", name, null, format!("this line says nothing that furb knows: {why}")]))),
        }
      } else if open.kind != "ask" {
        self.acts.push(Act::Start { info: one.info.clone(), name, model });
      } else if !open.asks_people() && open.to != one.info.name {
        let kind = open.form.get("type").and_then(Value::as_str).unwrap_or("str").to_owned();
        match self.found(&self.person(id), id, &open.to) {
          Ok(to) => {
            let from = self.called(id, &to);
            self.comes(&to, Came::keyed(format!("{id} {name}"), json!(["say", format!("{from}.{name}"), format!("{}\n[{from} asks and waits for {kind}]", open.text), kind])));
          }
          Err(why) => self.comes(id, Came::new(json!(["done", name, null, why]))),
        }
      }
    }
  }

  /// A call that others have to hear, or that takes hold of one of its own.
  fn others(&mut self, id: &str, call: &Entry) {
    let key = format!("{id} {}", call.row);
    match call.kind() {
      "say" => {
        match self.found(&self.person(id), id, call.text(1)) {
          Ok(to) => {
            let from = self.called(id, &to);
            let who = if call.text(2).is_empty() { from } else { format!("{from} about {}", call.text(2)) };
            self.comes(&to, Came::keyed(key, json!(["say", who, call.text(3)])));
          }
          Err(why) => self.comes(id, Came::keyed(key, json!(["say", "furb", format!("Nobody heard your words: {why}")]))),
        }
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
        self.holds(id, kind, call.text(1));
        self.heard(id, call.row);
      }
    }
  }

  /// Ends the program of the last reply, which lives on to keep the past of the model warm: nobody pays for one that rests or that no reply reads again.
  fn cools(&mut self, id: &str) {
    if let Some(one) = self.sessions.get(id) && row_of(&one.stand.reply).is_some_and(|row| !one.stand.open.contains_key(&row)) {
      self.acts.push(Act::Stop { id: id.to_owned(), name: one.stand.reply.clone(), anew: None });
    }
  }

  /// Gives an answer, or why there is none, to who asked with this key.
  fn answers(&mut self, key: &str, asked: &str, value: Value, why: &str) {
    if let Some(waits) = self.waits.remove(asked) {
      let told = if why.is_empty() { Told::Given { key: waits.key, value } } else { Told::refused(waits.key, why) };
      self.tell(&waits.whom, told);
    } else if let Some((from, name)) = asked.split_once(' ') && self.sessions.contains_key(from) {
      let error = if why.is_empty() { Value::Null } else { Value::String(why.to_owned()) };
      self.comes(from, Came::keyed(key.to_owned(), json!(["done", name, value, error])));
    }
  }

  /// Lets each reply that has said nothing yet begin anew with what counts now: with the `other` model that somebody took, else only one that something keeps
  /// from going on. One that only waits its turn has a model that thinks, and its thought would be lost.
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
    if !self.sessions.get(id).is_some_and(|one| one.leaves.is_some() && !matches!(one.phase, Phase::Busy)) {
      return;
    }
    let Some(Session { info, stand, faces, inbox, prints, leaves: Some((whom, key)), .. }) = self.sessions.remove(id) else { return };
    for came in &inbox {
      self.unheard(&info.name, came, "its session was removed");
    }
    for (whom, key) in prints.into_values() {
      self.tell(&whom, Told::refused(key, "its session was removed"));
    }
    for (name, asked) in stand.asked {
      self.answers(&format!("{id} stop {name}"), &asked, Value::Null, "its session was removed");
    }
    for face in self.faces.iter().filter(|(face, one)| faces.contains_key(face) || one.list.as_ref().is_some_and(|list| list.is_empty() || *list == info.project)).map(|(face, _)| *face) {
      self.acts.push(Act::Tell { face, told: Told::Removed(info.id.clone()) });
    }
    // What it began belongs from here on to who began it, so no agent loses the person for whom it works.
    for one in self.sessions.values_mut().filter(|one| one.info.by == info.id) {
      one.info.by.clone_from(&info.by);
      self.acts.push(Act::Put(one.info.clone()));
    }
    self.acts.push(Act::Remove { info, whom, key });
  }

  /// Stops, pauses or resumes something by its name.
  fn holds(&mut self, id: &str, kind: &str, name: &str) {
    let Some(one) = self.sessions.get_mut(id) else { return };
    if let Some(asked) = one.stand.asked.get(name).cloned() {
      if kind == "stop" {
        self.answers(&format!("{id} stop {name}"), &asked, Value::Null, "it was stopped by who owed it");
      }
      return;
    }
    let Some((row, open)) = one.stand.named(name).and_then(|row| Some((row, one.stand.open.get(&row)?.clone()))) else { return };
    let begun = one.works(row);
    if kind != "stop" && !begun {
      if let Some(open) = one.stand.open.get_mut(&row) {
        open.waits = kind == "pause";
      }
      self.acts.push(Act::Hold { id: id.to_owned(), name: name.to_owned(), on: kind == "pause" });
      return;
    }
    if !begun {
      // Nobody begins it any more until it hears its end, which comes below.
      one.calls.insert(row, Goes::Runs(None));
    }
    if open.kind == "ask" && !open.asks_people() {
      // There it bears the name with which it came, whoever has another one by now. One that nobody heard yet is heard no more.
      let key = format!("{id} {name}");
      let there = self.sessions.iter().find_map(|(to, one)| Some((to.clone(), one.stand.asked.iter().find(|(_, asked)| **asked == key)?.0.clone())));
      let there = there.or_else(|| self.found(&self.person(id), id, &open.to).ok().map(|to| (to.clone(), format!("{}.{name}", self.called(id, &to)))));
      if begun && let Some((to, ask)) = there {
        let who = self.called(id, &to);
        let Some(one) = self.sessions.get_mut(&to) else { return };
        let came = one.inbox.len();
        one.inbox.retain(|came| kind != "stop" || came.key.as_ref() != Some(&key));
        if one.inbox.len() == came {
          // When nobody else spoke there since, all that it does is for this question.
          let all = if kind == "stop" && one.stand.spoke.0 == id { "\nstop()" } else { "" };
          self.comes(&to, Came::new(json!(["run", format!("{kind}({}){all}", json!(ask)), who, ""])));
        }
      }
    } else if begun && open.kind != "ask" {
      self.acts.push(if kind == "stop" { Act::Stop { id: id.to_owned(), name: name.to_owned(), anew: None } } else { Act::Hold { id: id.to_owned(), name: name.to_owned(), on: kind == "pause" } });
      return;
    }
    if kind == "stop" {
      self.comes(id, Came::new(json!(["done", name, null, STOPPED, true])));
    }
  }

  /// The session that a name means to one: that of its project first, and the newest of those that bore it before when none bears it now.
  fn named(&self, near: &str, name: &str) -> Option<String> {
    if self.sessions.contains_key(name) {
      return Some(name.to_owned());
    }
    let project = self.sessions.get(near).map(|one| &one.info.project);
    Self::best(name, project, self.sessions.values().filter(|one| one.bears(name)))
  }

  fn best<'a>(name: &str, project: Option<&String>, all: impl Iterator<Item = &'a Session>) -> Option<String> {
    let rank = |one: &Session| (one.info.name == name, Some(&one.info.project) == project, !one.info.ended);
    all.max_by(|one, other| rank(one).cmp(&rank(other)).then(one.info.born.total_cmp(&other.info.born))).map(|one| one.info.id.clone())
  }

  /// The session of this name, or else the one that is open in the project of this name.
  fn found(&self, who: &str, near: &str, name: &str) -> Result<String, String> {
    if let Some(id) = self.named(near, name) {
      return Ok(id);
    }
    let all: Vec<&Session> = self.sessions.values().filter(|one| one.place() == name && !one.info.ended && one.info.id != near).collect();
    if let [one] = *all { Ok(one.info.id.clone()) } else { Err(self.whom(who, name, &format!("the project {name} has several sessions"), &all)) }
  }

  /// The words when a name means none of these sessions for sure.
  fn whom(&self, who: &str, name: &str, why: &str, all: &[&Session]) -> String {
    let others: BTreeSet<String> = all.iter().filter(|one| self.right(who, &one.info.project).is_some()).map(|one| format!("{}@{}", one.info.name, one.place())).collect();
    if others.is_empty() { format!("no session is named {name:?}") } else { format!("{why}. Say whom you mean: {}", Vec::from_iter(others).join(", ")) }
  }

  /// The session that a line means. A name that a person gives in a folder is one of the project there, and reaches no other project in silence.
  fn meant(&self, who: &str, near: &str, from: Option<&Path>, name: &str) -> Result<String, String> {
    let all: Vec<&Session> = self.sessions.values().filter(|one| one.bears(name)).collect();
    if all.is_empty() || self.sessions.contains_key(near) || self.sessions.contains_key(name) || name.contains('@') {
      return self.found(who, near, name);
    }
    let project = from.map_or_else(|| all.first().map(|one| &one.info.project), |from| self.project(from));
    let here = |one: &Session| Some(&one.info.project) == project;
    let sure = if from.is_some() { all.iter().any(|one| here(one)) } else { all.iter().all(|one| here(one)) };
    Self::best(name, project, all.iter().copied().filter(|one| sure && here(one))).ok_or_else(|| self.whom(who, name, &format!("no session of this project is named {name:?}"), &all))
  }

  /// The name of a session for another one: in another project its folder stands behind it, since one of the same name can be there too.
  fn called(&self, id: &str, to: &str) -> String {
    let Some(one) = self.sessions.get(id) else { return String::new() };
    if self.sessions.get(to).is_none_or(|to| to.info.project == one.info.project) { one.info.name.clone() } else { format!("{}@{}", one.info.name, one.place()) }
  }

  /// Ends what somebody began who has no right to it any more: what he ran, what he asked, what his own sessions do, and what his words began where nobody spoke after him.
  fn ends(&mut self) {
    let lost = |who: &str, project: &str, takes: May| self.people.iter().any(|(name, ..)| name == who) && self.right(who, project) < Some(takes);
    let mut stops: Vec<(String, String)> = Vec::new();
    for (id, one) in self.sessions.iter().filter(|(_, one)| !one.stand.open.is_empty() || !one.stand.running.is_empty()) {
      let (stand, project) = (&one.stand, one.info.project.as_str());
      if lost(&self.person(id), project, May::Command) || lost(&stand.spoke.0, project, May::Speak) {
        stops.push((id.clone(), "stop()".to_owned()));
        continue;
      }
      let runs = stand.open.iter().filter(|(_, open)| lost(&open.whose, project, May::Command)).map(|(row, open)| format!("{}{row}", open.kind));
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

  /// The name for this session: the one that is asked, or the first with a number that no other one of the project has.
  fn free(&self, name: &str, project: &str, own: &str) -> String {
    let taken: BTreeSet<&str> = self.sessions.iter().filter(|(id, one)| *id != own && one.info.project == project).map(|(_, one)| one.info.name.as_str()).collect();
    let name = if name.is_empty() { "main" } else { name };
    let more = (2..=taken.len() + 1).map(|n| format!("{name}{n}"));
    [name.to_owned()].into_iter().chain(more).find(|name| !taken.contains(name.as_str())).unwrap_or_default()
  }

  /// The project in which a folder lies, as far as anybody knows it by now.
  fn project(&self, folder: &Path) -> Option<&String> { self.projects.iter().filter(|(_, top)| folder.starts_with(top)).max_by_key(|(_, top)| top.as_os_str().len()).map(|(id, _)| id) }

  /// What somebody may do in a project, and with an empty one in all of them.
  fn right(&self, who: &str, project: &str) -> Option<May> {
    let own = || self.people.iter().filter(|(name, of, _)| name == who && (of.is_empty() || of == project)).filter_map(|(.., may)| *may).max();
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

  /// The one question of rights: may this one do this here. What belongs to no session he may read once he has a right anywhere, and finds there what is his.
  fn may(&self, who: &str, project: &str, what: &What) -> Result<(), String> {
    if who == self.hello.you {
      return Ok(());
    }
    let anywhere = project.is_empty() && what.takes() == May::Read && self.people.iter().any(|(name, _, may)| name == who && may.is_some());
    match self.right(who, project).or(anywhere.then_some(May::Read)) {
      Some(own) if own >= what.takes() && !what.owners() => Ok(()),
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
  fn does(&mut self, whom: &Whom, line: Line, now: f64) -> Result<(), String> {
    let face = match whom {
      Whom::Face(face) => self.faces.get(face).map_or_default(|face| face.who.clone()),
      Whom::Gone(who) => who.clone(),
      Whom::Call(..) => String::new(),
    };
    // An agent has the rights of the person for whom it works, and speaks by its own name. By a link only the owner lets one speak.
    let agent = match whom {
      Whom::Call(id, _) => Some(id.clone()),
      Whom::Face(_) | Whom::Gone(_) => self.named("", &line.by).filter(|_| face == self.hello.you),
    };
    // One of another machine says its name and that of the machine, and is an agent here too.
    let afar = Some(line.by.clone()).filter(|by| agent.is_none() && by.find('@').is_some_and(|at| at > 0));
    let person = agent.as_ref().map_or(face, |id| self.person(id));
    let who = agent.as_ref().and_then(|id| self.sessions.get(id)).map(|one| one.info.name.clone()).or_else(|| afar.clone()).unwrap_or_else(|| person.clone());
    let near = agent.clone().or(afar).unwrap_or_default();
    let session = if line.session.is_empty() { agent } else { Some(self.meant(&person, &near, line.from.as_deref(), &line.session)?) };
    let project = match &line.what {
      What::Begin { folder, .. } if session.is_none() => self.project(folder).cloned().unwrap_or_default(),
      _ => session.as_ref().and_then(|id| self.sessions.get(id)).map_or_default(|one| one.info.project.clone()),
    };
    self.may(&person, &project, &line.what)?;
    // A yes, a right and an answer to people come from a person, whatever his agents may do for him. A command of his is a program that he runs in one.
    let his = matches!(whom, Whom::Call(id, name) if self.sessions.get(id).and_then(|one| one.stand.open.get(&row_of(name)?)).is_some_and(|open| !open.whose.is_empty()));
    if !near.is_empty() && !his && (matches!(line.what, What::Allow { .. } | What::Answer { .. }) || matches!(&line.what, What::Set { name, .. } if name == "trust")) {
      return Err("only a person can say that, by a line of his own".to_owned());
    }
    if self.limits.full && matches!(line.what, What::Begin { .. } | What::Say { .. } | What::Ask { .. }) {
      return Err("the disk has less than 64 MiB left, so furb takes nothing new until there is room".to_owned());
    }
    if let Some(later) = session.as_ref().and_then(|id| self.sessions.get_mut(id)).and_then(|one| one.later.as_mut()) {
      later.push((whom.clone(), line));
      return Ok(());
    }
    let key = line.key.clone();
    // A name can go to another session, and an id never does.
    let full = format!("{} {key}", if near.is_empty() { &person } else { &near });
    let own = || session.clone().ok_or_else(|| "say which session, by `in`".to_owned());
    match line.what {
      What::Sessions { folder, ended } => {
        let folder = folder.map(|folder| self.folder(&near, folder));
        let value = self.list(whom, &person, folder.as_deref(), ended);
        self.tell(whom, Told::Given { key, value });
      }
      What::Open { after, most } => {
        let row = self.opens(whom, &own()?, after, most)?;
        self.tell(whom, Told::Kept { key, row });
      }
      What::Close => {
        if let (Some(one), Whom::Face(face)) = (self.sessions.get_mut(&own()?), whom) {
          one.faces.remove(face);
        }
        self.tell(whom, Told::Kept { key, row: 0 });
      }
      What::Say { text, about } => {
        // Words that begin with the name of a person who has a right here are for him, and no agent answers them.
        let first = text.split([' ', ',', ':', '\n']).next().filter(|_| near.is_empty());
        let to = first.filter(|to| *to != person && self.right(to, &project).is_some());
        // And those that begin with the name of another session of the project are for that one, by whatever door they came.
        let named = first.filter(|_| to.is_none()).and_then(|first| first.strip_prefix('@')).and_then(|name| self.sessions.values().find(|one| one.info.name == name && one.info.project == project && !one.info.ended)).map(|one| one.info.id.clone());
        let who = to.map_or_else(|| who.clone(), |to| format!("{who} to {to}"));
        let who = if about.is_empty() { who } else { format!("{who} about {about}") };
        self.speaks(&named.map_or_else(own, Ok)?, whom, key, full, json!(["say", who, text]), false, false);
      }
      What::Ask { text, kind } => {
        let id = own()?;
        let Some(one) = self.sessions.get_mut(&id) else { return Ok(()) };
        one.asks = one.asks.max(one.stand.row) + 1;
        let name = format!("{who}.ask{}", one.asks);
        self.speaks(&id, whom, key, full, json!(["say", name, format!("{text}\n[{who} asks and waits for {kind}]"), kind]), true, false);
      }
      What::Run { code, did, stays } => self.speaks(&own()?, whom, key, full, json!(["run", code, who, did]), false, !stays),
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
        self.speaks(&id, whom, key, full, json!(["done", name, value, error]), false, false);
      }
      What::Begin { folder, name, model, copy } => {
        let folder = self.folder(&near, folder);
        let mut info = Info { id: digest(full.as_bytes()).chars().take(16).collect(), name, model, project: String::new(), folder, by: if self.sessions.contains_key(&near) { near } else { person.clone() }, born: now, ended: false };
        let copy = match copy {
          Some((name, row)) => {
            let of = self.meant(&person, &info.by, line.from.as_deref(), &name)?;
            if let Some(one) = self.sessions.get(&of) {
              info.name = if info.name.is_empty() { one.info.name.clone() } else { info.name };
              info.model = if info.model.is_empty() { one.stand.model.clone() } else { info.model };
            }
            Some((of, row))
          }
          None => None,
        };
        self.births(whom, key, info, copy);
      }
      What::Name { name } => {
        let id = own()?;
        let name = self.free(&name, &project, &id);
        let Some(one) = self.sessions.get_mut(&id) else { return Ok(()) };
        // A window sends the name of its place each time that it begins, and a kit that hears the new one sends it back: 107 times in ten seconds, once.
        if one.info.name == name {
          self.tell(whom, Told::Kept { key, row: 0 });
          return Ok(());
        }
        one.info.name.clone_from(&name);
        self.acts.push(Act::Put(one.info.clone()));
        self.speaks(&id, whom, key, full, json!(["set", format!("me.name = {}", json!(name))]), false, false);
      }
      What::End => {
        let id = own()?;
        let Some(one) = self.sessions.get_mut(&id) else { return Ok(()) };
        one.info.ended = true;
        self.acts.push(Act::Put(one.info.clone()));
        let (name, asked) = (one.info.name.clone(), one.stand.asked.clone());
        for (ask, asked) in asked {
          self.answers(&format!("{id} stop {ask}"), &asked, Value::Null, &format!("{who} ended {name} before it answered"));
        }
        self.speaks(&id, whom, key, full, json!(["run", format!("# furb put this session away for {who}\nasks.clear()\nstop()")]), false, false);
      }
      What::Note { name, value } => {
        self.notes(whom, &person, name, value);
        self.tell(whom, Told::Kept { key, row: 0 });
      }
      What::Allow { who, may, project: here } => {
        let project = if here { project } else { String::new() };
        // Each agent that somebody used within a week reads it with its next reply, and none is woken for it.
        let had: Vec<(String, Option<May>)> = self.sessions.iter().filter(|(_, one)| !one.info.ended && now < one.stand.last + WEEK).map(|(id, one)| (id.clone(), self.right(&who, &one.info.project))).collect();
        self.people.retain(|(name, of, _)| (name, of) != (&who, &project));
        self.people.push((who.clone(), project.clone(), may));
        // A lost right acts at once, also on what he looks at.
        let blind: Vec<String> = self.sessions.iter().filter(|(_, one)| self.right(&who, &one.info.project).is_none()).map(|(id, _)| id.clone()).collect();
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
        self.tell(whom, Told::Kept { key, row: 0 });
      }
      What::Login { .. } | What::Types { .. } if matches!(whom, Whom::Call(..)) => return Err("a person signs in, by /login or `furb login`".to_owned()),
      What::Login { service, name } => {
        if let Whom::Face(face) = whom {
          self.acts.push(Act::Login { face: *face, key, service, name });
        }
      }
      What::Types { of, text } => {
        if let Whom::Face(face) = whom {
          self.acts.push(Act::Types { face: *face, key, of, text });
        }
      }
      What::As { .. } => self.tell(whom, Told::Kept { key, row: 0 }),
      What::Restart => {
        self.tell(whom, Told::Kept { key, row: 0 });
        self.acts.push(Act::End);
      }
      What::Here => {
        if let Whom::Face(id) = whom && let Some(face) = self.faces.get_mut(id) {
          face.here = now;
          // What he looks at is awake when his next word comes.
          let looks: Vec<String> = self.sessions.iter().filter(|(_, one)| one.faces.contains_key(id) && !one.info.ended).map(|(id, _)| id.clone()).collect();
          for id in looks {
            match self.sessions.get_mut(&id).map(|one| &mut one.phase) {
              Some(Phase::Ready { until, .. }) => *until = now + HERE,
              Some(Phase::Away) => self.steps(&id, true),
              _ => {}
            }
          }
        }
      }
      What::Back { row } => self.speaks(&own()?, whom, key, full, json!(["back", row]), false, false),
      What::Remove => {
        let id = own()?;
        if let Some(one) = self.sessions.get_mut(&id) {
          one.leaves = Some((whom.clone(), key));
        }
        self.leaves(&id);
      }
      What::People => {
        let value = json!(self.everybody(now));
        self.tell(whom, Told::Given { key, value });
      }
      What::Past { .. } | What::Sent { .. } | What::Whole { .. } | What::Find { .. } | What::Context { .. } | What::Paths { .. } | What::Bytes { .. } | What::Settings | What::Set { .. } | What::Models | What::Look { .. } => {
        let mut of = Of { first: matches!(whom, Whom::Face(_)), agent: matches!(whom, Whom::Call(..)), guest: person != self.hello.you, who: person, ..Of::default() };
        if let Some(one) = session.as_ref().and_then(|id| self.sessions.get(id)) {
          (of.info, of.cwd, of.row) = (one.info.clone(), one.real(&self.roots, "."), one.stand.row);
          of.first |= !one.faces.is_empty();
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

  /// Lets a face follow a session, for the last row that this has now.
  fn opens(&mut self, whom: &Whom, id: &str, after: Option<i64>, most: usize) -> Result<i64, String> {
    let (Some(one), Whom::Face(face)) = (self.sessions.get_mut(id), whom) else { return Err("an agent follows no session".to_owned()) };
    one.faces.insert(*face, Some(Vec::new()));
    self.acts.push(Act::First { id: id.to_owned(), opens: true });
    let runs = one.stand.open.iter().filter(|(_, open)| open.kind == "bash").map(|(row, _)| format!("bash{row}")).collect();
    self.acts.push(Act::Open { face: *face, info: one.info.clone(), after, most, row: one.stand.row, commands: one.stand.commands, runs });
    let row = one.stand.row;
    self.warns(*face);
    Ok(row)
  }

  /// Keeps something for a person, and tells his other faces.
  fn notes(&mut self, whom: &Whom, person: &str, name: String, value: Value) {
    for (face, _) in self.faces.iter().filter(|(face, one)| one.who == person && Whom::Face(**face) != *whom) {
      self.acts.push(Act::Tell { face: *face, told: Told::Notes([(name.clone(), value.clone())].into()) });
    }
    self.acts.push(Act::Note { who: person.to_owned(), name, value });
  }

  /// The sessions of a folder, or of all. From here on this face hears of each that changes.
  /// A folder that a line names. An agent names it from where it works.
  fn folder(&self, near: &str, folder: PathBuf) -> PathBuf {
    self.sessions.get(near).filter(|_| !folder.as_os_str().is_empty()).map(|one| one.real(&self.roots, &folder.to_string_lossy())).unwrap_or(folder)
  }

  fn list(&mut self, whom: &Whom, who: &str, folder: Option<&Path>, ended: bool) -> Value {
    // For a face it is the folder of a project already, or no project is there.
    let exact = |folder: &Path| self.projects.iter().find(|(_, top)| *top == folder).map(|(id, _)| id);
    let list = folder.map_or_default(|folder| if matches!(whom, Whom::Face(_)) { exact(folder) } else { self.project(folder) }.cloned().unwrap_or_else(|| "none".to_owned()));
    let all: Vec<Stands> = self.sessions.values().filter(|one| self.right(who, &one.info.project).is_some() && (list.is_empty() || one.info.project == list) && (ended || !one.info.ended)).map(Session::stands).collect();
    if let Whom::Face(face) = whom && let Some(face) = self.faces.get_mut(face) {
      face.list = Some(list);
    }
    json!(all)
  }

  fn births(&mut self, whom: &Whom, key: String, info: Info, copy: Option<(String, Option<i64>)>) {
    match self.sessions.get(&info.id) {
      Some(one) => {
        let value = json!(one.stands());
        self.tell(whom, Told::Given { key, value });
      }
      None => self.acts.push(Act::Begin { whom: whom.clone(), key, info, copy }),
    }
  }

  /// Brings the words of a line to a session, and remembers who waits for what comes of them.
  #[expect(clippy::too_many_arguments, reason = "each is a part of one line")]
  fn speaks(&mut self, id: &str, whom: &Whom, key: String, full: String, said: Value, ask: bool, run: bool) {
    if let Some(one) = self.sessions.get(id).filter(|one| matches!(one.phase, Phase::Apart { until, .. } if until.is_infinite())) {
      let why = format!("{} stands aside, since furb ended again and again as it opened. `furb repair` lets it open again", one.info.name);
      return self.tell(whom, Told::refused(key, why));
    }
    // The links of one person are read in any order, and a word that he said on the old one can come behind the same word on the new one, which alone still waits.
    let newest = match (self.waits.get(&full).map(|one| &one.whom), whom) {
      (Some(Whom::Face(now)), Whom::Face(old)) => now <= old,
      (Some(Whom::Face(_)), Whom::Gone(_)) => false,
      _ => true,
    };
    if newest {
      self.waits.insert(full.clone(), Waits { whom: whom.clone(), key, ask, run });
    }
    if let Some(one) = self.sessions.get_mut(id) && one.info.ended && said.get(0).and_then(Value::as_str) == Some("say") {
      one.info.ended = false;
      self.acts.push(Act::Put(one.info.clone()));
    }
    self.comes(id, Came::keyed(full, said));
  }
}
