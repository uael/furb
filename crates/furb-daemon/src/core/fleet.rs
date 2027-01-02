//! The other machines of a person. Their sessions stand in his list here as `judge@box`, and each word for one goes to the daemon there.
//!
//! A session stays on its machine, and the log there is what is true: this daemon keeps nothing of it, and a start asks again. One link for
//! each machine brings its list and takes what agents here say. A face that opens a session there gets a link of its own, so what comes
//! back is for it alone. While a machine is out of reach its sessions stand as halted, with the reason. What agents and faces said waits
//! here by its key and goes again once the machine is back, which counts it once, and a face follows on behind the last row that it has.

use super::{Act, Core, Happened, Whom, is_id};
use crate::{site::Info, work::Came};
use furb_log::row_of;
use furb_machine::{aside, here};
use furb_protocol::{Does, Home, Line, State, Stands, Told, What, far};
use serde::Deserialize as _;
use serde_json::json;
use std::{collections::{BTreeMap, BTreeSet}, mem, path::{Path, PathBuf}, sync::mpsc::{Receiver, Sender}, thread, time::Duration};

/// A link that held for so many seconds failed by chance, and the next one begins at once.
const HELD: f64 = 10.0;
/// The key of the line that asks for the list there.
const LIST: &str = "list";
/// How a refusal ends that says that a folder is not there, on each system.
const MISSING: &str = "(os error 2)";
/// How the reason ends why a machine is lost.
const AGAIN: &str = ". furb tries again by itself";
/// What stands behind the key of a question where furb asks for the files that were changed for it.
const BACK: &str = " back";

#[derive(Default)]
enum Is {
  /// The first link is on its way.
  #[default]
  Asked,
  Here,
  /// Why it does not answer, and since when, through each try.
  Lost(String, f64),
}

/// How far that is which was said there.
enum Goes {
  /// Files go there first, and then its line.
  Files,
  /// They are on their way.
  Sends,
  Line,
  /// No receipt came yet.
  Said,
  /// It stands in the log there, so a stop of it finds it.
  Stands,
  /// This is its answer, and the files that were changed for it come back.
  Back(Told),
}

/// What an agent here said, or who begins one there, until the answer comes.
struct Said {
  whom: Whom,
  line: Line,
  goes: Goes,
  /// Whether files go along, so what was changed in them comes back.
  brings: bool,
  /// What takes hold of it once it stands there, each with its row.
  holds: Vec<(i64, String)>,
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

  /// Whether this face shows a session there, which says by itself that its machine is away.
  fn opens(&self) -> bool { self.lines.iter().any(|one| matches!(one.what, What::Open { .. })) }
}

impl Far {
  /// Why it does not answer.
  fn lost(&self) -> Option<String> { if let Is::Lost(why, _) = &self.is { Some(why.clone()) } else { None } }

  fn halts(&self, stands: &mut Stands) {
    if let Is::Lost(why, since) = &self.is && stands.does != Does::Ended {
      (stands.does, stands.away, stands.why, stands.since) = (Does::Halted, Some(cause(&stands.at, why)), why.clone(), *since);
    }
  }

  /// Each session there with this name.
  fn named(&self, name: &str) -> impl Iterator<Item = &str> { self.stands.values().filter(move |one| one.name.rsplit_once('@').is_some_and(|(own, _)| own == name)).map(|one| &*one.id) }

  /// How a session there stands for who looks from here.
  fn shows(&self, id: &str) -> Option<Stands> {
    let mut stands = self.stands.get(id)?.clone();
    self.halts(&mut stands);
    Some(stands)
  }
}

/// Why a machine does not answer, and nothing where it only sleeps or is offline, which `ssh` says by its words alone.
fn cause(at: &str, why: &str) -> String {
  let why = why.split_once(": ").filter(|(head, _)| head.contains(at)).map_or(why, |(_, why)| why).trim_end_matches(AGAIN);
  let low = why.to_lowercase();
  if ["it sleeps", "timed out", "timeout", "is down", "no route", "unreachable"].iter().any(|one| low.contains(one)) { String::new() } else { why.to_owned() }
}

/// Whether somebody who said this line waits for what comes of it.
const fn speaks(what: &What) -> bool { matches!(what, What::Say { .. } | What::Ask { .. } | What::Run { .. } | What::End) }

/// Whether it ends with the link over which it was said, so no later one says it again.
const fn passing(what: &What) -> bool { matches!(what, What::Login { .. } | What::Program { .. } | What::Types { .. }) }

/// Who said a line, and its row there, for one of an agent.
pub(super) fn order(key: &str) -> Option<(&str, i64)> { key.split_once(' ').filter(|(id, _)| is_id(id)).and_then(|(id, name)| Some((id, row_of(name)?))) }

/// Whether this is the worktree that furb made for a session whose files came from another machine.
pub(crate) fn grown(id: &str, tree: &Path) -> bool { tree.parent().is_some_and(|one| one.ends_with(Path::new(id).join("tree"))) }

/// Links with a machine after so many seconds, says each line there, and tells what comes back until one of the two ends it.
pub(crate) fn links(home: &Home, (link, at, after): (u64, &str, f64), lines: &Receiver<Line>, says: &Sender<Happened>) {
  thread::sleep(Duration::from_secs_f64(after));
  let ends = move |why: String| Happened::Linked { link, told: Err(why) };
  match far(home, at, false, 15) {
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
  /// Whether a line waits for a machine that is away. Any other one is refused at once, before it began there, but one that the daemon before
  /// this one said can be under way there.
  fn waits(&self, whom: &Whom, what: &What) -> bool {
    let open = |id: &str, name: &str| self.sessions.get(id)?.stand.open.get(&row_of(name)?);
    matches!(what, What::Ask { .. } | What::Say { .. } | What::Hold { .. }) || matches!(whom, Whom::Call(id, name) if open(id, name).is_some_and(|open| open.since < self.hello.now))
  }

  /// Links with each machine that he added, and forgets each one that he took away.
  pub(super) fn machines(&mut self, was: &super::Limits) {
    let gone: Vec<String> = self.far.keys().filter(|at| !self.limits.machines.contains_key(*at)).cloned().collect();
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
    for (at, way) in self.limits.machines.clone() {
      // By a way that a kit laid meanwhile it can answer now, where the link before it waits on.
      if self.far.get(&at).is_none_or(|far| was.machines.get(&at) != Some(&way) && !matches!(far.is, Is::Here)) {
        self.unlinks(|(of, _)| *of == at);
        let link = self.joins(&at, None, 0.0);
        let far = self.far.entry(at).or_default();
        (far.link, far.fails) = (link, 0);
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

  /// The machine that somebody means: by its name here, or by the short one with which it signs what its agents say.
  pub(super) fn machine(&self, name: &str) -> Option<&String> {
    let mut short = self.far.keys().filter(|at| at.split('.').next() == Some(name));
    self.far.get_key_value(name).map(|(at, _)| at).or_else(|| short.next().filter(|_| short.next().is_none()))
  }

  /// Each machine whose sessions nobody here knows yet, which no row of the list can say, and why it did not answer.
  pub(super) fn unlisted(&self) -> impl Iterator<Item = (&str, Option<String>)> {
    self.far.iter().filter(|(_, far)| far.stands.is_empty() && !matches!(far.is, Is::Here)).map(|(at, far)| (&**at, far.lost()))
  }

  /// The machine to which a name leads, and the session there: `judge@box`, or the id of one. As `id@box` that leads there before its list came too.
  pub(super) fn leads(&self, name: &str) -> Result<Option<(String, String)>, String> {
    if let Some((at, _)) = self.far.iter().find(|(_, far)| far.stands.contains_key(name)) {
      return Ok(Some((at.clone(), name.to_owned())));
    }
    let Some((own, at)) = name.rsplit_once('@') else { return Ok(None) };
    let Some((at, far)) = self.machine(at).and_then(|at| self.far.get_key_value(at)) else { return Ok(None) };
    if let Some(one) = self.sessions.values().find(|one| !one.info.ended && one.bears(name)) {
      return Err(format!("{name:?} is a session in the folder {} here, and one on the machine {at}. Say the first as {}, and the other by its id", one.tree().display(), one.info.id));
    }
    let mut those = far.named(own);
    // Of several with that name the daemon there says which there are.
    let one = those.next().filter(|_| those.next().is_none()).unwrap_or(own);
    Ok(Some((at.clone(), one.to_owned())))
  }

  /// Passes a line to a session there. A face hears what comes of it by a link of its own.
  pub(super) fn passes(&mut self, whom: &Whom, at: &str, line: Line) -> Result<(), String> {
    let Whom::Face(face) = *whom else { return self.asks(at, whom.clone(), line) };
    let opens = matches!(line.what, What::Open { .. });
    let Some(far) = self.far.get_mut(at) else { return Ok(()) };
    if passing(&line.what) && let Some(why) = far.lost() {
      return Err(why);
    }
    let looks = far.faces.entry(face).or_default();
    if opens || matches!(line.what, What::Close) {
      looks.lines.retain(|one| one.session != line.session || !matches!(one.what, What::Open { .. }));
    }
    looks.lines.push(line.clone());
    let state = looks.states.get(&line.session).cloned();
    let words = speaks(&line.what) && !looks.opens();
    if matches!(far.is, Is::Here) {
      match looks.link {
        0 => self.follows_on(at, face),
        way => self.acts.push(Act::Pass { link: way, line }),
      }
    } else if opens && let Some(stands) = far.shows(&line.session) {
      let state = if let Some(state) = state { State { stands, ..*state } } else { bare(stands) };
      self.tell(whom, Told::State(Box::new(state)));
    } else if words && let Some(why) = far.lost() {
      self.tell(whom, Told::Notice(why));
    }
    Ok(())
  }

  fn looks(&mut self, at: &str, face: u64) -> Option<&mut Looks> { self.far.get_mut(at)?.faces.get_mut(&face) }

  /// Gives a face a link of its own, and says there what it said and what has no answer.
  fn follows_on(&mut self, at: &str, face: u64) {
    let link = self.joins(at, Some(face), 0.0);
    let Some(looks) = self.looks(at, face) else { return };
    looks.link = link;
    for line in looks.lines.clone() {
      self.acts.push(Act::Pass { link, line });
    }
  }

  /// Says a line there for an agent here, or for who begins one there, and keeps it until its answer.
  pub(super) fn asks(&mut self, at: &str, whom: Whom, line: Line) -> Result<(), String> {
    let waits = self.waits(&whom, &line.what);
    let Some(far) = self.far.get_mut(at) else { return Err(format!("no machine is named {at:?}")) };
    let key = line.key.clone();
    if !waits && let Some(why) = far.lost() {
      return Err(why);
    }
    let brings = match (&line.what, &whom) {
      // An agent works on what its maker has open. A person finds what he begins there in his folder of that machine.
      (What::Begin { folder, .. }, _) => !folder.as_os_str().is_empty() && (matches!(whom, Whom::Call(..)) || !line.by.is_empty()),
      (What::Send, _) => true,
      _ => false,
    };
    let goes = if brings || matches!(line.what, What::Ask { .. }) { Goes::Files } else { Goes::Line };
    far.said.insert(key.clone(), Said { whom, line, goes, brings, holds: Vec::new() });
    if matches!(far.is, Is::Lost(..)) { self.late(at, &[key]) } else { self.goes(at) }
    Ok(())
  }

  /// Says there all whose turn it is. Who reads his words there has them in their order, so they wait for the files of what he said before.
  fn goes(&mut self, at: &str) {
    let Some(far) = self.far.get_mut(at).filter(|far| matches!(far.is, Is::Here)) else { return };
    let mut all: Vec<(i64, String, String)> = far.said.iter().map(|(key, one)| (order(key).map_or(0, |(_, row)| row), key.clone(), far.named(&one.line.session).next().unwrap_or(&one.line.session).to_owned())).collect();
    all.sort_unstable();
    let mut behind = BTreeSet::new();
    for (_, key, to) in all {
      let (whose, Some(said)) = ((order(&key).map_or(&*key, |(id, _)| id).to_owned(), to), far.said.get_mut(&key)) else { continue };
      if behind.contains(&whose) {
        continue;
      }
      let one = if let Whom::Call(id, _) = &said.whom { self.sessions.get(id) } else { None };
      // Those of a question go to one that works on files from here. The disk says whether they are of its repository.
      let asks = matches!(said.line.what, What::Ask { .. });
      let to = far.stands.get(&said.line.session).filter(|there| asks && one.is_some() && far.grown.contains(&there.id)).map(|there| there.top.clone());
      let mut line = said.line.clone();
      match said.goes {
        Goes::Files if !asks || to.is_some() => {
          said.goes = Goes::Sends;
          behind.insert(whose);
          // Alone they go from where he works, which can be another repository than that of a question.
          let info = one.map(|one| if matches!(line.what, What::Send) { Info { folder: one.real(&self.roots, "."), ..one.info.clone() } } else { one.info.clone() });
          self.acts.push(Act::Sends { at: at.to_owned(), key, line, info: info.unwrap_or_default(), to });
        }
        Goes::Sends => drop(behind.insert(whose)),
        Goes::Files | Goes::Line => {
          said.goes = Goes::Said;
          if let What::Begin { folder, .. } = &mut line.what {
            *folder = self.roots.short(folder).into();
            if line.by.is_empty() {
              // No agent, but the person at this machine, who can have shut the one there for others.
              line.by = format!("@{}", here());
            }
          }
          self.acts.push(Act::Pass { link: far.link, line });
        }
        Goes::Said | Goes::Stands | Goes::Back(_) => {}
      }
    }
  }

  /// The files went, or did not. A question goes on without them, and nothing else does.
  pub(super) fn sent(&mut self, at: &str, key: &str, told: Result<(Line, String), String>) {
    let Some(far) = self.far.get_mut(at) else { return };
    let Some(said) = far.said.get_mut(key) else { return };
    let asks = matches!(said.line.what, What::Ask { .. });
    if asks {
      said.brings = !matches!(&told, Ok((_, commit)) if commit.is_empty());
    }
    match told {
      Ok((line, _)) if asks || matches!(line.what, What::Begin { .. }) => (said.line, said.goes) = (line, Goes::Line),
      // They go once it answers again.
      Err(_) if asks && !matches!(far.is, Is::Here) => said.goes = Goes::Files,
      Err(why) if asks => {
        said.goes = Goes::Line;
        if let Some((id, _)) = key.split_once(' ') {
          self.comes(id, Came::says(format!("Your files did not go to {at} with your question: {why}")));
        }
      }
      told => {
        let Some(said) = far.said.remove(key) else { return };
        let told = told.map_or_else(|why| Told::refused(key, why), |(_, commit)| Told::Given { key: key.to_owned(), value: json!(commit) });
        self.ends_there(key, &said, told);
      }
    }
    self.goes(at);
  }

  /// What was changed there for a question came back, so its answer goes to who asked. Behind a lost link both come once more.
  pub(super) fn fetched(&mut self, at: &str, key: &str, told: Result<String, String>) {
    let Some(far) = self.far.get_mut(at) else { return };
    let Some(Goes::Back(answer)) = far.said.get(key).map(|said| &said.goes) else { return };
    let (answer, Some(said), told) = (answer.clone(), far.said.remove(key), told.unwrap_or_else(|why| why)) else { return };
    if let Some((id, _)) = key.split_once(' ').filter(|_| !told.is_empty()) {
      self.comes(id, Came::says(told));
    }
    self.ends_there(key, &said, answer);
  }

  /// The machine on which a call of an agent here is at work.
  pub(super) fn said_there(&self, key: &str) -> Option<String> { self.far.iter().find(|(_, far)| far.said.contains_key(key)).map(|(at, _)| at.clone()) }

  /// Tells who asked there that he waits, and why.
  fn late(&mut self, at: &str, keys: &[String]) {
    for key in keys {
      let Some((said, why)) = self.far.get(at).and_then(|far| Some((far.said.get(key)?, far.lost()?))) else { continue };
      match (key.split_once(' '), &said.line.what, said.whom.clone()) {
        (Some((id, name)), _, Whom::Call(..)) => self.comes(id, Came::says(format!("{why}. {name} waits until {at} answers, and stop({}) takes it back", json!(name)))),
        (Some((id, _)), What::Say { .. }, _) => self.comes(id, Came::says(format!("{why}. What you said there arrives once {at} answers"))),
        (.., whom) => self.tell(&whom, Told::Notice(why)),
      }
    }
  }

  /// What one of the links says.
  pub(super) fn linked(&mut self, link: u64, told: Result<Box<Told>, String>, now: f64) {
    let Some((at, face)) = self.links.get(&link).cloned() else { return };
    let told = match told {
      Ok(told) => *told,
      Err(why) => return self.loses(&at, &why, now),
    };
    match (told, face) {
      (Told::State(mut state), Some(face)) => {
        state.lies = self.lies_here(&at, &state.stands, &state.cwd);
        self.moves_here(&at, &mut state.stands);
        for run in &mut state.runs {
          self.named(&mut run.to, &at);
        }
        self.looks(&at, face).map(|looks| looks.states.insert(state.stands.id.clone(), state.clone()));
        self.tell(&Whom::Face(face), Told::State(state));
      }
      (told @ (Told::Rows(_) | Told::Grows { .. } | Told::Settings(_) | Told::Line { .. } | Told::Signs { .. } | Told::Kept { .. } | Told::Given { .. } | Told::Refused { .. }), Some(face)) => {
        self.looks(&at, face).into_iter().for_each(|looks| looks.hears(&told));
        self.tell(&Whom::Face(face), told);
      }
      (Told::Hello(hello), None) if hello.serves == self.hello.serves => {
        self.unlinks(|(of, _)| *of == at);
        let why = format!("{at} is this machine itself, so take it out of `machines` in /config");
        self.is_lost(&at, &why, now);
      }
      (Told::Hello(hello), None) => {
        let Some(far) = self.far.get_mut(&at) else { return };
        far.home = hello.home;
        let list = Line { key: LIST.to_owned(), session: String::new(), by: String::new(), from: None, what: What::Sessions { folder: None, ended: true } };
        self.acts.push(Act::Pass { link, line: list });
      }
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
        self.finds(&at, now);
      }
      // Who is a guest there sees no list, and hears at each act what he may do.
      (Told::Refused { key, .. }, None) if key == LIST => self.finds(&at, now),
      (told, None) => {
        if let Told::Kept { key, .. } | Told::Given { key, .. } | Told::Refused { key, .. } = &told {
          self.hears_back(&at, key, &told);
        }
      }
      _ => {}
    }
  }

  /// A machine answers, and its sessions are known. What agents said there goes again by its key, which counts it once, and each face follows on.
  fn finds(&mut self, at: &str, now: f64) {
    let Some(far) = self.far.get_mut(at) else { return };
    (far.is, far.since) = (Is::Here, now);
    let faces: Vec<u64> = far.faces.keys().copied().collect();
    self.warns();
    self.goes(at);
    for face in faces {
      self.follows_on(at, face);
    }
  }

  /// Its link can hold on where git got none, and what waits goes only over a new one. One that ended already tries by itself.
  pub(super) fn dropped(&mut self, at: &str, key: &str, why: &str, now: f64) {
    let Some(far) = self.far.get_mut(at) else { return };
    if let Some(said) = far.said.get_mut(key).filter(|said| matches!(said.goes, Goes::Sends)) {
      said.goes = Goes::Files;
    }
    if matches!(far.is, Is::Here) {
      self.loses(at, why, now);
    }
  }

  fn loses(&mut self, at: &str, why: &str, now: f64) {
    let Some(far) = self.far.get_mut(at) else { return };
    let had = matches!(far.is, Is::Here);
    if had && now > far.since + HELD {
      far.fails = 0;
    }
    far.fails += 1;
    // Once it failed again after a link that held, who asked there hears it.
    let tells = far.fails == if far.since > 0.0 { 2 } else { 1 };
    let after = if far.fails < 2 { 0.0 } else { f64::from(1_u32 << far.fails.min(5)) };
    self.unlinks(|(of, _)| of == at);
    let link = self.joins(at, None, after);
    self.far.get_mut(at).into_iter().for_each(|far| far.link = link);
    let keys = self.is_lost(at, &format!("{why}{AGAIN}"), now);
    if tells {
      self.late(at, &keys);
      let Some((far, why)) = self.far.get(at).and_then(|far| Some((far, far.lost()?))) else { return };
      let waits = far.faces.iter().filter(|(_, looks)| !looks.opens() && looks.lines.iter().any(|line| speaks(&line.what)));
      self.acts.extend(waits.map(|(face, _)| Act::Tell { face: *face, told: Told::Notice(why.clone()) }));
    }
  }

  /// Shows that a machine is out of reach, refuses what does not wait for it, and gives the keys of what does.
  fn is_lost(&mut self, at: &str, why: &str, now: f64) -> Vec<String> {
    // What went there once can be under way.
    let over: BTreeSet<String> = self.far.get(at).filter(|far| far.since == 0.0).into_iter().flat_map(|far| &far.said).filter(|(_, said)| !self.waits(&said.whom, &said.line.what)).map(|(key, _)| key.clone()).collect();
    let Some(far) = self.far.get_mut(at) else { return Vec::new() };
    far.is = Is::Lost(why.to_owned(), if let Is::Lost(_, since) = far.is { since } else { now });
    let refused: Vec<_> = far.said.extract_if(.., |key, _| over.contains(key)).collect();
    // All of it goes again, and its key counts it once.
    for said in far.said.values_mut().filter(|said| !matches!(said.goes, Goes::Files | Goes::Sends)) {
      said.goes = Goes::Line;
    }
    let keys = far.said.keys().cloned().collect();
    let all: Vec<Stands> = far.stands.keys().filter_map(|id| far.shows(id)).collect();
    let mut halted = Vec::new();
    for (face, looks) in &mut far.faces {
      looks.link = 0;
      self.acts.extend(looks.lines.extract_if(.., |line| passing(&line.what)).map(|line| Act::Tell { face: *face, told: Told::refused(line.key, why) }));
      halted.extend(looks.states.values().map(|state| (*face, state.clone())));
    }
    for (_, state) in &mut halted {
      far.halts(&mut state.stands);
    }
    for (key, said) in refused {
      self.ends_there(&key, &said, Told::refused(key.clone(), why.to_owned()));
    }
    self.acts.extend(halted.into_iter().map(|(face, state)| Act::Tell { face, told: Told::State(state) }));
    self.lists(&all);
    self.warns();
    keys
  }

  /// What an agent here said, or who begins one there, gets its answer.
  fn hears_back(&mut self, at: &str, key: &str, told: &Told) {
    if let Some(of) = key.strip_suffix(BACK) {
      return self.gives_back(at, of, told);
    }
    let Some(far) = self.far.get_mut(at) else { return };
    let Some(said) = far.said.get_mut(key) else { return };
    if let Told::Given { .. } = told && matches!(said.line.what, What::Ask { .. }) && said.brings {
      said.goes = Goes::Back(told.clone());
      let line = Line { key: format!("{key}{BACK}"), what: What::Commit, ..said.line.clone() };
      return self.acts.push(Act::Pass { link: far.link, line });
    }
    if matches!(told, Told::Kept { .. }) && matches!(said.line.what, What::Ask { .. } | What::Run { .. }) {
      said.goes = Goes::Stands;
      for (row, how) in mem::take(&mut said.holds) {
        self.holds_there(Some(at), key, row, &how);
      }
      return;
    }
    if let Told::Refused { why, .. } = told && let What::Begin { folder, .. } = &said.line.what && !said.brings && !folder.as_os_str().is_empty() && why.ends_with(MISSING) {
      // The folder is not there, so it comes along.
      (said.goes, said.brings) = (Goes::Files, true);
      return self.goes(at);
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
      Told::Refused { why, .. } if said.brings && matches!(said.line.what, What::Begin { origin: None, .. }) => Told::refused(key, format!("{why}. Your folder is no repository of git, and only the files of one go along to {at}")),
      told => told.clone(),
    };
    self.ends_there(key, &said, told);
  }

  /// The commit of what stands there now. Where nobody changed anything the answer is all.
  fn gives_back(&mut self, at: &str, key: &str, told: &Told) {
    let Some((far, said)) = self.far.get(at).and_then(|far| Some((far, far.said.get(key)?))) else { return };
    let name = far.stands.get(&said.line.session).map_or_default(|one| one.name.clone());
    let info = if let Whom::Call(id, _) = &said.whom { self.sessions.get(id).map(|one| one.info.clone()) } else { None };
    match (told, info) {
      (Told::Given { value, .. }, Some(info)) if value["commit"] != value["base"] => self.acts.push(Act::Fetches { at: at.to_owned(), key: key.to_owned(), info, name, value: value.clone() }),
      (Told::Refused { why, .. }, _) => self.fetched(at, key, Err(format!("What {name} changed there did not come back: {why}"))),
      _ => self.fetched(at, key, Ok(String::new())),
    }
  }

  fn ends_there(&mut self, key: &str, said: &Said, told: Told) {
    if said.whom != Whom::Nobody {
      return self.tell(&said.whom, told);
    }
    // The words of an agent bear their row, and so does what takes hold of a question.
    let Some((id, row)) = key.split_once(' ').and_then(|(id, row)| Some((id, row.parse::<i64>().ok()?))) else { return };
    if self.said_there(key).is_some() {
      return;
    }
    if let Told::Refused { why, .. } = told && matches!(said.line.what, What::Say { .. }) {
      self.comes(id, Came::keyed(key.to_owned(), json!(["say", "furb", format!("Nobody heard your words: {why}")])));
    }
    self.heard(id, row);
  }

  /// Stops, pauses or resumes there what an agent here asked, by a call of this row, and says whether that waits for a machine. With no
  /// name of one it goes to all: behind a start nobody knows where a question went whose end its agent had.
  pub(super) fn holds_there(&mut self, at: Option<&str>, key: &str, row: i64, how: &str) -> bool {
    let Some((id, _)) = key.split_once(' ') else { return false };
    let mut waits = false;
    for at in at.map_or_else(|| self.far.keys().cloned().collect(), |at| vec![at.to_owned()]) {
      let Some(far) = self.far.get_mut(&at) else { continue };
      if let Some(said) = far.said.get_mut(key) {
        // One that was not said yet ends here, and who has it from before hears so too.
        if matches!(said.goes, Goes::Said) || how != "stop" && !matches!(said.goes, Goes::Stands | Goes::Back(_)) {
          said.holds.push((row, how.to_owned()));
          if how == "stop" {
            said.whom = Whom::Nobody;
          }
          waits = true;
          continue;
        }
        if how == "stop" {
          far.said.remove(key);
          self.goes(&at);
        }
      }
      let line = self.signs(id, &row.to_string(), String::new(), What::Hold { of: key.to_owned(), how: how.to_owned() });
      waits |= line.and_then(|line| self.asks(&at, Whom::Nobody, line)).is_ok();
    }
    waits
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
        self.comes(id, Came::says(why));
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

  /// Gives the name of a session, as one there says it, for who reads it here. A person has one name for all, and so has a session on a
  /// machine that both know.
  fn named(&self, name: &mut String, at: &str) {
    if !name.is_empty() && !name.starts_with('@') && !name.rsplit_once('@').is_some_and(|(_, end)| end == here() || self.machine(end).is_some()) {
      *name = format!("{name}@{at}");
    }
  }

  /// Where a path of a session there lies here: a worktree that furb made stands for the folder of its project, which is what a person knows,
  /// and his home there for the one here.
  fn lies_here(&self, at: &str, one: &Stands, path: &Path) -> PathBuf {
    let path = if grown(&one.id, &one.tree) && let Ok(rest) = path.strip_prefix(&one.tree) { one.top.join(rest) } else { path.to_owned() };
    let rest = self.far.get(at).and_then(|far| path.strip_prefix(&far.home).ok());
    rest.map_or_else(|| path.clone(), |rest| self.hello.home.join(rest)).components().collect()
  }

  /// Gives a session there the name that it has here, and the project of the same folder below his home.
  fn moves_here(&self, at: &str, one: &mut Stands) {
    let own = grown(&one.id, &one.tree);
    let [folder, top, tree] = [&one.folder, &one.top, &one.tree].map(|path| self.lies_here(at, one, path));
    (one.folder, one.top, one.tree) = (folder, top, if own { PathBuf::new() } else { tree });
    one.name = format!("{}@{at}", one.name);
    self.named(&mut one.on, at);
    at.clone_into(&mut one.at);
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
  State { cwd: stands.folder.clone(), lies: PathBuf::new(), stands, runs: Vec::new(), asks: Vec::new(), owes: Vec::new(), held: Vec::new(), clock: None, commands: Vec::new(), row: 0, read: 0, unread: BTreeSet::new(), cuts: Vec::new() }
}
