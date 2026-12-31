//! The other machines of a person. Their sessions stand in his list here as `judge@box`, and each word for one goes to the daemon there.
//!
//! A session stays on its machine, and the log there is what is true: this daemon keeps nothing of it, and a start asks again. One link for
//! each machine brings its list and takes what agents here say. A face that opens a session there gets a link of its own, so what comes
//! back is for it alone. While a machine is out of reach its sessions stand as halted, with the reason. What agents and faces said waits
//! here by its key and goes again once the machine is back, which counts it once, and a face follows on behind the last row that it has.

use super::{Act, Core, Happened, Whom};
use crate::{site::Info, work::Came};
use furb_machine::{aside, here};
use furb_protocol::{Does, Home, Line, State, Stands, Told, What, far};
use serde::Deserialize as _;
use serde_json::json;
use std::{collections::{BTreeMap, BTreeSet}, mem, path::{Path, PathBuf}, sync::mpsc::{Receiver, Sender}, thread, time::Duration};

/// A link that held for so many seconds failed by chance, and the next one begins at once.
const HELD: f64 = 10.0;
/// The key of the line that asks for the list there.
const LIST: &str = "list";
/// What stands behind the key of a question where furb asks for the files that were changed for it.
const BACK: &str = " back";

#[derive(Default)]
enum Is {
  /// The first link is on its way.
  #[default]
  Asked,
  Here,
  Lost(String),
}

/// What an agent here said, or who begins one there, until the answer comes.
struct Said {
  whom: Whom,
  line: Line,
  /// The row of a question there, or 0.
  row: i64,
  /// Nobody waits for it any more, so it is stopped there as soon as its row is known.
  over: bool,
  /// The files of who says it go there first.
  files: bool,
  /// The answer, while the files that were changed for it come back.
  answer: Option<Told>,
}

/// What a face has of a machine.
#[derive(Default)]
struct Looks {
  /// Its link, or 0 while there is none.
  link: u64,
  /// The last state of each session that it follows.
  states: BTreeMap<String, Box<State>>,
  /// What it said and what has no answer, and how it opened each that it follows.
  lines: Vec<Line>,
}

#[derive(Default)]
pub(super) struct Far {
  is: Is,
  link: u64,
  /// How often its link ended in a row, and since when it holds.
  fails: u32,
  since: f64,
  home: PathBuf,
  stands: BTreeMap<String, Stands>,
  said: BTreeMap<String, Said>,
  /// Those with a worktree of their own, for files that came from another machine.
  grown: BTreeSet<String>,
  /// Each face that speaks with a session there.
  faces: BTreeMap<u64, Looks>,
}

impl Looks {
  /// Keeps what a new link has to say again.
  fn hears(&mut self, told: &Told) {
    match told {
      Told::Rows(page) => {
        for line in self.lines.iter_mut().filter(|line| line.session == page.session) {
          if let What::Open { after, .. } = &mut line.what {
            *after = page.rows.last().map(|row| row.row).max(*after);
          }
        }
      }
      // An open one lasts, and the end of a run or an ask comes behind its row.
      Told::Kept { key, .. } => self.lines.retain(|line| line.key != *key || matches!(line.what, What::Open { .. } | What::Ask { .. } | What::Run { .. })),
      Told::Given { key, .. } | Told::Refused { key, .. } => self.lines.retain(|line| line.key != *key),
      _ => {}
    }
  }
}

impl Far {
  fn halts(&self, stands: &mut Stands) {
    if let Is::Lost(why) = &self.is && stands.does != Does::Ended {
      (stands.does, stands.why) = (Does::Halted, tries(why));
    }
  }

  /// How a session there stands for who looks from here.
  fn shows(&self, id: &str) -> Option<Stands> {
    let mut stands = self.stands.get(id)?.clone();
    self.halts(&mut stands);
    Some(stands)
  }
}

/// Whether this is the worktree that furb made for a session whose files came from another machine.
pub(crate) fn grown(id: &str, tree: &Path) -> bool { tree.parent().is_some_and(|one| one.ends_with(Path::new(id).join("tree"))) }

fn tries(why: &str) -> String { format!("{why}. furb tries again by itself") }

/// Links with a machine after so many seconds, says each line there, and tells what comes back until one of the two ends it.
pub(crate) fn links(home: &Home, (link, at, after): (u64, &str, f64), lines: &Receiver<Line>, says: &Sender<Happened>) {
  thread::sleep(Duration::from_secs_f64(after));
  let ends = move |why: String| Happened::Linked { link, told: Err(why) };
  match far(home, at, false) {
    Ok((mut mouth, mut ears)) => {
      let (says, at) = (says.clone(), at.to_owned());
      aside("hears", move || {
        while let Some(told) = ears.hear() && says.send(Happened::Linked { link, told: Ok(Box::new(told)) }).is_ok() {}
        let why = ears.ends();
        drop(says.send(ends(if why.is_empty() { format!("furb ended at {at}") } else { format!("the link to {at} is lost: {why}") })));
      }, |_| ());
      while let Ok(line) = lines.recv() && mouth.say(&line).is_ok() {}
      drop(mouth.rests());
    }
    Err(why) => drop(says.send(ends(why.0))),
  }
}

impl Core {
  /// Links with each machine that he added, and forgets each one that he took away.
  pub(super) fn machines(&mut self) {
    let gone: Vec<String> = self.far.keys().filter(|at| !self.limits.machines.contains(*at)).cloned().collect();
    for at in gone {
      self.unlinks(|(of, _)| *of == at);
      let Some(far) = self.far.remove(&at) else { continue };
      for id in far.stands.into_keys() {
        self.tells(&Told::Removed(id));
      }
      for (key, said) in far.said {
        self.ends_there(&key, &said, Told::refused(key.clone(), format!("{at} is no machine of furb any more")));
      }
    }
    for at in self.limits.machines.clone() {
      if !self.far.contains_key(&at) {
        let link = self.joins(&at, None, 0.0);
        self.far.insert(at, Far { link, ..Far::default() });
      }
    }
  }

  fn joins(&mut self, at: &str, face: Option<u64>, after: f64) -> u64 {
    self.linked += 1;
    self.links.insert(self.linked, (at.to_owned(), face));
    self.acts.push(Act::Link { link: self.linked, at: at.to_owned(), after });
    self.linked
  }

  fn unlinks(&mut self, which: impl Fn(&(String, Option<u64>)) -> bool) {
    self.acts.extend(self.links.extract_if(.., |_, of| which(of)).map(|(link, _)| Act::Unlink(link)));
  }

  /// A face left, and so do its links.
  pub(super) fn left(&mut self, face: u64) {
    self.unlinks(|(_, of)| *of == Some(face));
    for far in self.far.values_mut() {
      far.faces.remove(&face);
    }
  }

  /// The machine to which a name leads, and the session there: `judge@box`, or the id of one.
  pub(super) fn leads(&self, name: &str) -> Result<Option<(String, String)>, String> {
    if let Some((at, _)) = self.far.iter().find(|(_, far)| far.stands.contains_key(name)) {
      return Ok(Some((at.clone(), name.to_owned())));
    }
    let Some((own, at)) = name.rsplit_once('@') else { return Ok(None) };
    let Some(far) = self.far.get(at) else { return Ok(None) };
    if let Some(one) = self.sessions.values().find(|one| one.bears(name)) {
      return Err(format!("{name:?} is a session in the folder {} here, and one on the machine {at}. Say the first as {}, and the other by its id", one.tree().display(), one.info.id));
    }
    let mut those = far.stands.values().filter(|one| one.name == name);
    // Of several with that name the daemon there says which there are.
    let one = those.next().filter(|_| those.next().is_none()).map_or(own, |one| &one.id);
    Ok(Some((at.to_owned(), one.to_owned())))
  }

  /// Passes a line to a session there. A face hears what comes of it by a link of its own.
  pub(super) fn passes(&mut self, whom: &Whom, at: &str, line: Line) -> Result<(), String> {
    let Whom::Face(face) = *whom else { return self.asks(at, whom.clone(), line) };
    let (opens, words) = (matches!(line.what, What::Open { .. }), matches!(line.what, What::Say { .. } | What::Ask { .. } | What::Run { .. } | What::End));
    let Some(far) = self.far.get_mut(at) else { return Ok(()) };
    let looks = far.faces.entry(face).or_default();
    if opens || matches!(line.what, What::Close) {
      looks.lines.retain(|one| one.session != line.session || !matches!(one.what, What::Open { .. }));
    }
    looks.lines.push(line.clone());
    let state = looks.states.get(&line.session).cloned();
    if matches!(far.is, Is::Here) {
      match looks.link {
        0 => self.follows_on(at, face),
        way => self.acts.push(Act::Pass { link: way, line }),
      }
    } else if opens && let Some(stands) = far.shows(&line.session) {
      let state = if let Some(state) = state { State { stands, ..*state } } else { bare(stands) };
      self.tell(whom, Told::State(Box::new(state)));
    } else if words && let Is::Lost(why) = &far.is {
      let why = tries(why);
      self.tell(whom, Told::Notice(why));
    }
    Ok(())
  }

  /// Gives a face a link of its own, and says there what it said and what has no answer.
  fn follows_on(&mut self, at: &str, face: u64) {
    let link = self.joins(at, Some(face), 0.0);
    let Some(looks) = self.far.get_mut(at).and_then(|far| far.faces.get_mut(&face)) else { return };
    looks.link = link;
    self.acts.extend(looks.lines.iter().map(|line| Act::Pass { link, line: line.clone() }));
  }

  /// Says a line there for an agent here, or for who begins one there, and keeps it until its answer.
  pub(super) fn asks(&mut self, at: &str, whom: Whom, line: Line) -> Result<(), String> {
    let Some(far) = self.far.get_mut(at) else { return Err(format!("no machine is named {at:?}")) };
    let waits = matches!(line.what, What::Ask { .. } | What::Say { .. });
    let key = line.key.clone();
    if let Is::Lost(why) = &far.is && !waits {
      return Err(tries(why));
    }
    let own = |id: &String| self.sessions.get(id).is_some_and(|one| far.grown.contains(&line.session) && far.stands.get(&line.session).is_some_and(|there| there.top == one.top));
    let files = match (&line.what, &whom) {
      (What::Begin { .. } | What::Send, _) => true,
      (What::Ask { .. }, Whom::Call(id, _)) => own(id),
      _ => false,
    };
    far.said.insert(key.clone(), Said { whom, line, row: 0, over: false, files, answer: None });
    match far.is {
      Is::Here => self.goes(at, &key),
      Is::Lost(_) => self.late(at, &[key]),
      Is::Asked => {}
    }
    Ok(())
  }

  /// Says there what waits for it, behind the files that it needs.
  fn goes(&mut self, at: &str, key: &str) {
    let Some((way, said)) = self.far.get(at).and_then(|far| Some((far.link, far.said.get(key)?))) else { return };
    let line = said.line.clone();
    self.acts.push(if said.files {
      let info = if let Whom::Call(id, _) = &said.whom { self.sessions.get(id) } else { None };
      // Alone they go from where he works, which can be another repository than that of a question.
      let info = info.map(|one| if matches!(line.what, What::Send) { Info { folder: one.real(&self.roots, "."), ..one.info.clone() } } else { one.info.clone() });
      Act::Sends { at: at.to_owned(), key: key.to_owned(), line, info: info.unwrap_or_default() }
    } else {
      Act::Pass { link: way, line }
    });
  }

  /// The files went, or did not. A question goes on without them, and nothing else does.
  pub(super) fn sent(&mut self, at: &str, key: &str, told: Result<(Line, String), String>) {
    let Some(far) = self.far.get_mut(at) else { return };
    let Some(said) = far.said.get_mut(key) else { return };
    let asks = matches!(said.line.what, What::Ask { .. });
    match told {
      Ok((line, _)) if asks || matches!(line.what, What::Begin { .. }) => (said.line, said.files) = (line, false),
      // They go once it answers again.
      Err(_) if asks && !matches!(far.is, Is::Here) => return,
      Err(why) if asks => {
        said.files = false;
        if let Some((id, _)) = key.split_once(' ') {
          self.comes(id, Came::new(json!(["say", "furb", format!("Your files did not go to {at} with your question: {why}")])));
        }
      }
      told => {
        let Some(said) = far.said.remove(key) else { return };
        let told = told.map_or_else(|why| Told::refused(key, why), |(_, commit)| Told::Given { key: key.to_owned(), value: json!(commit) });
        return self.ends_there(key, &said, told);
      }
    }
    if self.far.get(at).is_some_and(|far| matches!(far.is, Is::Here)) {
      self.goes(at, key);
    }
  }

  /// What was changed there for a question came back, so its answer goes to who asked.
  pub(super) fn fetched(&mut self, at: &str, key: &str, told: &str) {
    let Some(said) = self.far.get_mut(at).and_then(|far| far.said.remove(key)) else { return };
    if let Some((id, _)) = key.split_once(' ').filter(|_| !told.is_empty()) {
      self.comes(id, Came::new(json!(["say", "furb", told])));
    }
    if let Some(answer) = said.answer.clone() {
      self.ends_there(key, &said, answer);
    }
  }

  /// The machine on which a call of an agent here is at work.
  pub(super) fn said_there(&self, key: &str) -> Option<String> { self.far.iter().find(|(_, far)| far.said.contains_key(key)).map(|(at, _)| at.clone()) }

  /// Tells who asked there that he waits, and why.
  fn late(&mut self, at: &str, keys: &[String]) {
    let Some(Is::Lost(why)) = self.far.get(at).map(|far| &far.is) else { return };
    let why = tries(why);
    for (id, name) in keys.iter().filter_map(|key| key.split_once(' ')) {
      let waits = if name.starts_with("ask") { format!("{name} waits until {at} answers, and stop({}) takes it back", json!(name)) } else { format!("What you said there arrives once {at} answers") };
      self.comes(id, Came::new(json!(["say", "furb", format!("{why}. {waits}")])));
    }
  }

  /// What one of the links says.
  pub(super) fn linked(&mut self, link: u64, told: Result<Box<Told>, String>, now: f64) {
    let Some((at, face)) = self.links.get(&link).cloned() else { return };
    let told = match told {
      Ok(told) => *told,
      Err(why) => return self.loses(&at, why, now),
    };
    match (told, face) {
      (Told::State(mut state), Some(face)) => {
        self.moves_here(&at, &mut state.stands);
        if let Some(looks) = self.far.get_mut(&at).and_then(|far| far.faces.get_mut(&face)) {
          looks.states.insert(state.stands.id.clone(), state.clone());
        }
        self.tell(&Whom::Face(face), Told::State(state));
      }
      (told @ (Told::Rows(_) | Told::Grows { .. } | Told::Settings(_) | Told::Signs { .. } | Told::Kept { .. } | Told::Given { .. } | Told::Refused { .. }), Some(face)) => {
        if let Some(looks) = self.far.get_mut(&at).and_then(|far| far.faces.get_mut(&face)) {
          looks.hears(&told);
        }
        self.tell(&Whom::Face(face), told);
      }
      (Told::Hello(hello), None) => self.finds(&at, hello.home, now),
      (Told::Sessions(all), None) => self.changes(&at, all),
      (Told::Removed(id), None) => {
        if self.far.get_mut(&at).and_then(|far| far.stands.remove(&id)).is_some() {
          self.tells(&Told::Removed(id));
        }
      }
      (Told::Given { key, value }, None) if key == LIST => {
        let all: Vec<Stands> = serde_json::from_value(value).unwrap_or_default();
        let had = self.far.get_mut(&at).map_or_default(|far| mem::take(&mut far.stands));
        let has: BTreeSet<&String> = all.iter().map(|one| &one.id).collect();
        for id in had.into_keys().filter(|id| !has.contains(id)) {
          self.tells(&Told::Removed(id));
        }
        self.changes(&at, all);
      }
      (told, None) => {
        if let Told::Kept { key, .. } | Told::Given { key, .. } | Told::Refused { key, .. } = &told {
          self.hears_back(&at, key, &told);
        }
      }
      _ => {}
    }
  }

  /// A machine answers. What agents said there goes again by its key, which counts it once, and each face follows on.
  fn finds(&mut self, at: &str, home: PathBuf, now: f64) {
    let Some(far) = self.far.get_mut(at) else { return };
    (far.is, far.since, far.home) = (Is::Here, now, home);
    let (link, list) = (far.link, Line { key: LIST.to_owned(), session: String::new(), by: String::new(), from: None, what: What::Sessions { folder: None, ended: true } });
    self.acts.push(Act::Pass { link, line: list });
    let (said, faces): (Vec<String>, Vec<u64>) = (far.said.keys().cloned().collect(), far.faces.keys().copied().collect());
    for key in said {
      self.goes(at, &key);
    }
    for face in faces {
      self.follows_on(at, face);
    }
  }

  fn loses(&mut self, at: &str, why: String, now: f64) {
    let Some(far) = self.far.get_mut(at) else { return };
    let had = matches!(far.is, Is::Here);
    if had && now > far.since + HELD {
      far.fails = 0;
    }
    far.fails += 1;
    // Once it failed again after a link that held, who asked there hears it.
    let tells = far.fails == if far.since > 0.0 { 2 } else { 1 };
    far.is = Is::Lost(why);
    let after = if far.fails < 2 { 0.0 } else { f64::from(1_u32 << far.fails.min(5)) };
    let keys: Vec<String> = far.said.iter().filter(|(_, said)| tells && !said.over && matches!(said.line.what, What::Ask { .. } | What::Say { .. })).map(|(key, _)| key.clone()).collect();
    let all: Vec<Stands> = far.stands.keys().filter_map(|id| far.shows(id)).collect();
    let mut halted = Vec::new();
    for (face, looks) in &mut far.faces {
      looks.link = 0;
      halted.extend(looks.states.values().map(|state| (*face, state.clone())));
    }
    for (_, state) in &mut halted {
      far.halts(&mut state.stands);
    }
    self.unlinks(|(of, _)| of == at);
    let link = self.joins(at, None, after);
    self.far.get_mut(at).into_iter().for_each(|far| far.link = link);
    self.acts.extend(halted.into_iter().map(|(face, state)| Act::Tell { face, told: Told::State(state) }));
    self.lists(&all);
    self.late(at, &keys);
    self.warns();
  }

  /// What an agent here said, or who begins one there, gets its answer.
  fn hears_back(&mut self, at: &str, key: &str, told: &Told) {
    if let Some(of) = key.strip_suffix(BACK) {
      return self.gives_back(at, of, told);
    }
    let Some(far) = self.far.get_mut(at) else { return };
    let Some(said) = far.said.get_mut(key) else { return };
    if let Told::Given { .. } = told && matches!(said.line.what, What::Ask { .. }) && matches!(said.whom, Whom::Call(..)) && far.grown.contains(&said.line.session) {
      said.answer = Some(told.clone());
      let line = Line { key: format!("{key}{BACK}"), what: What::Commit, ..said.line.clone() };
      return self.acts.push(Act::Pass { link: far.link, line });
    }
    if let Told::Kept { row, .. } = *told && matches!(said.line.what, What::Ask { .. } | What::Run { .. }) {
      said.row = row;
      if said.over {
        self.holds_there(at, key, "stop");
      }
      return;
    }
    let Some(said) = far.said.remove(key) else { return };
    let told = match told {
      Told::Given { value, .. } if matches!(said.line.what, What::Begin { .. }) => {
        let Ok(mut stands) = Stands::deserialize(value) else { return };
        let by = stands.by.clone();
        self.changes(at, vec![stands.clone()]);
        self.moves_here(at, &mut stands);
        // By this name the one there knows who began it.
        stands.by = by;
        Told::Given { key: key.to_owned(), value: json!(stands) }
      }
      Told::Refused { why, .. } if matches!(said.line.what, What::Begin { origin: None, .. }) => Told::refused(key, format!("{why}. Your folder is no repository of git, and only the files of one go along to {at}")),
      told => told.clone(),
    };
    self.ends_there(key, &said, told);
  }

  /// The commit of what stands there now. Where nobody changed anything the answer is all.
  fn gives_back(&mut self, at: &str, key: &str, told: &Told) {
    let Some((far, said)) = self.far.get(at).and_then(|far| Some((far, far.said.get(key)?))) else { return };
    let (id, name) = (said.line.session.clone(), far.stands.get(&said.line.session).map_or_default(|one| one.name.clone()));
    let info = if let Whom::Call(id, _) = &said.whom { self.sessions.get(id).map(|one| one.info.clone()) } else { None };
    match (told, info) {
      (Told::Given { value, .. }, Some(info)) if value["commit"] != value["base"] => self.acts.push(Act::Fetches { at: at.to_owned(), key: key.to_owned(), info, id, name, value: value.clone() }),
      (Told::Refused { why, .. }, _) => self.fetched(at, key, &format!("What {name} changed there did not come back: {why}")),
      _ => self.fetched(at, key, ""),
    }
  }

  fn ends_there(&mut self, key: &str, said: &Said, told: Told) {
    if said.whom != Whom::Nobody {
      return self.tell(&said.whom, told);
    }
    // The words of an agent bear their row, and what stops a question there bears none.
    let Some((id, row)) = key.split_once(' ').and_then(|(id, row)| Some((id, row.parse::<i64>().ok()?))) else { return };
    if let Told::Refused { why, .. } = told {
      self.comes(id, Came::keyed(key.to_owned(), json!(["say", "furb", format!("Nobody heard your words: {why}")])));
    }
    self.heard(id, row);
  }

  /// Stops, pauses or resumes there what somebody here asked. What works there for this question alone ends with it.
  pub(super) fn holds_there(&mut self, at: &str, key: &str, kind: &str) {
    let Some(far) = self.far.get_mut(at) else { return };
    let Some(said) = far.said.get_mut(key) else { return };
    let (here, stops) = (matches!(far.is, Is::Here), kind == "stop");
    if here && said.row > 0 {
      let runs = matches!(said.line.what, What::Run { .. });
      let name = if runs { format!("run{}", said.row + 1) } else { format!("{}.ask{}", said.line.by, said.row) };
      let code = format!("{kind}({}){}", json!(name), if stops && !runs { "\nif not asks: stop()" } else { "" });
      let line = Line { key: format!("{key} {kind} {}", furb_protocol::key()), what: What::Run { code, did: String::new(), stays: true }, ..said.line.clone() };
      if stops {
        far.said.remove(key);
      }
      drop(self.asks(at, Whom::Nobody, line));
    } else if stops && (!here || said.files) && said.row == 0 {
      // It never arrived, or it comes to nothing there by this word: an answer reaches nobody.
      far.said.remove(key);
    } else if stops {
      (said.over, said.whom) = (true, Whom::Nobody);
    }
  }

  /// Shows how sessions there stand by now to each one who follows the list.
  fn changes(&mut self, at: &str, mut all: Vec<Stands>) {
    // One that it has from a third machine is shown by that one.
    all.retain(|one| one.at.is_empty());
    let mut stuck = Vec::new();
    for one in &mut all {
      let own = grown(&one.id, &one.tree);
      self.moves_here(at, one);
      let Some(far) = self.far.get_mut(at) else { return };
      if own {
        far.grown.insert(one.id.clone());
      }
      let was = far.stands.insert(one.id.clone(), one.clone());
      // A missing account is said to who waits for the answer. A limit that ends by itself is not.
      if one.until.is_none() && !one.why.is_empty() && matches!(one.does, Does::Works | Does::Halted) && was.is_none_or(|was| was.why != one.why) {
        let asks = far.said.iter().filter(|(_, said)| said.whom != Whom::Nobody && matches!(said.line.what, What::Ask { .. }) && (said.line.session == one.id || one.name == format!("{}@{at}", said.line.session)));
        stuck.extend(asks.map(|(key, _)| (key.clone(), format!("{} does not get on: {}", one.name, one.why))));
      }
    }
    self.lists(&all);
    for (key, why) in stuck {
      if let Some((id, _)) = key.split_once(' ') {
        self.comes(id, Came::new(json!(["say", "furb", why])));
      }
    }
  }

  fn lists(&mut self, all: &[Stands]) {
    for (face, one) in self.faces.iter().filter(|(_, one)| one.who == self.hello.you) {
      let Some(list) = &one.list else { continue };
      let those: Vec<Stands> = all.iter().filter(|one| list.is_empty() || one.project == *list).cloned().collect();
      if !those.is_empty() {
        self.acts.push(Act::Tell { face: *face, told: Told::Sessions(those) });
      }
    }
  }

  /// The sessions of all machines as they stand in a list here.
  pub(super) fn elsewhere(&self) -> impl Iterator<Item = Stands> { self.far.values().flat_map(|far| far.stands.keys().filter_map(|id| far.shows(id))) }

  /// Each machine that never answered, which no row of the list can say.
  pub(super) fn silent(&self) -> impl Iterator<Item = String> { self.far.values().filter(|far| far.stands.is_empty()).filter_map(|far| if let Is::Lost(why) = &far.is { Some(tries(why)) } else { None }) }

  /// Gives a session there the name that it has here, and the project of the same folder below his home.
  fn moves_here(&self, at: &str, one: &mut Stands) {
    let Some(far) = self.far.get(at) else { return };
    one.name = format!("{}@{at}", one.name);
    at.clone_into(&mut one.at);
    if grown(&one.id, &one.tree) {
      // It stands for the folder of its project, which is what a person knows.
      one.folder = one.top.join(one.folder.strip_prefix(mem::take(&mut one.tree)).unwrap_or(Path::new("")));
    }
    for path in [&mut one.folder, &mut one.top, &mut one.tree] {
      if let Ok(rest) = path.strip_prefix(&far.home) {
        *path = self.hello.home.join(rest);
      }
    }
    if let Some((id, _)) = self.projects.iter().find(|(_, top)| **top == one.top) {
      one.project.clone_from(id);
    }
    if let Some(by) = one.by.strip_suffix(&format!("@{}", here())) && let Ok(id) = self.meant(&self.hello.you, "", None, by) {
      one.by = id;
    }
  }

  /// Follows the machines whose faces look on, so what a person looks at there is awake.
  pub(super) fn looks_there(&mut self, face: u64, line: &Line) {
    let links = self.links.iter().filter(|(_, (_, of))| *of == Some(face)).map(|(link, _)| Act::Pass { link: *link, line: line.clone() });
    self.acts.extend(links);
  }
}

/// All that is known of a session on a machine that does not answer.
fn bare(stands: Stands) -> State {
  State { cwd: stands.folder.clone(), stands, runs: Vec::new(), asks: Vec::new(), owes: Vec::new(), held: Vec::new(), clock: None, commands: Vec::new(), row: 0, read: 0, unread: BTreeSet::new(), cuts: Vec::new() }
}
