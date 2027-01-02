//! One session at work: its Python and its log, on one thread at a time.
//!
//! A step is all or nothing. The Python hears an event, what the engine leaves to the host within the same moment follows at once, and then
//! the log takes all of it in one commit. When that fails, the Python is thrown away with it, and the next try begins from the log.

use crate::{looks, note, pool::caught, site::{Info, Site, TWICE}, stand::{Stand, read, tokens}, tidy::{self, inside}, view};
use furb_agent::{Sandbox, Said, Start, Stopped};
use furb_log::{Entry, Fault, Log, Result, Step, number, word};
use furb_machine::{At as _, files::{Kind, digest, keep, kept, replace, there}, job, now, zone};
use furb_protocol::{Row, Scope};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet, VecDeque}, fs, mem, path::{Path, PathBuf}, result, time::{Duration, Instant}};

/// The saved memory of a session, beside its log. It is a cache: without it the past is played from its begin.
const HEAP: Kind = Kind { name: "heap", version: 1 };
/// So many instructions a play takes about a second. What is worth less is not saved.
const WORTH: u64 = 1_500_000_000;
/// The bytes of memory that no session needs for long: 43 of 46 had 26 to 56 MB, and one text by mistake left two of them with 900.
const LARGE: usize = 1 << 28;
/// How the text begins that brings its names from one memory into the next. Its digest follows.
const CROSSES: &str = "define(\"crosses ";
/// The mark of a `crosses.py` that asks for its parts one by one, before its digest.
const LENT: &str = "crosses lent ";
/// A past that plays for longer than this tells how far it is, and again after each: a window draws at every word.
const MOMENT: Duration = Duration::from_millis(300);

#[derive(Clone, Debug, PartialEq)]
pub(crate) struct Came {
  /// What names it for who brought it. It counts once.
  pub(crate) key: Option<String>,
  pub(crate) said: Vec<Value>,
}

impl Came {
  pub(crate) fn new(said: Value) -> Self { Self { key: None, said: if let Value::Array(said) = said { said } else { vec![said] } } }
  pub(crate) fn fails(name: &str, why: impl Into<Value>) -> Self { Self::new(json!(["done", name, null, why.into()])) }
  pub(crate) fn says(text: impl Into<Value>) -> Self { Self::new(json!(["say", "furb", text.into()])) }
  pub(crate) fn keyed(key: String, said: Value) -> Self { Self { key: Some(key), ..Self::new(said) } }
  /// A word of furb that the agent reads with its next reply, and that wakes it for none.
  pub(crate) fn tells(text: &str) -> Self { Self::set(format!("tell('furb', {})", json!(text))) }
  pub(crate) fn set(code: impl Into<Value>) -> Self { Self::new(Value::Array(vec!["set".into(), code.into()])) }
  pub(crate) fn kind(&self) -> &str { self.text(0) }
  pub(crate) fn text(&self, at: usize) -> &str { word(&self.said, at) }
  /// Takes its row, which names an ask by a line too: a name guessed before stood in the past of a copy. An `ask()` bears its row in the
  /// log of who asks, which can be the same number, so a 0 stands before this one.
  fn takes(&mut self, row: i64) -> i64 {
    if self.kind() == "say" && let [_, Value::String(who), _, _] = self.said.as_mut_slice() && who.ends_with('.') {
      *who = format!("{who}ask0{row}");
    }
    row
  }
}

pub(crate) struct Body {
  sandbox: Sandbox,
  log: Log,
  /// The row where its memory began.
  born: i64,
  /// The instructions since the memory was saved.
  spent: u64,
  /// Those of them that were played as it opened.
  opened: u64,
  /// The time of its last event, which never goes back.
  now: f64,
  version: u64,
  /// The size from which on it wants a new memory, since that of a module never shrinks. Kept beside the saved
  /// one: taken from its size, it doubled with each rest.
  room: usize,
}

impl Body {
  /// Whether its engine or kernel is another one than furb has: it keeps both until its past is cut.
  fn old(&self, site: &Site) -> Result<bool> {
    let born = self.log.entry(self.born)?;
    Ok(born.is_some_and(|born| site.texts().is_ok_and(|[kernel, engine, _]| [kernel, engine].map(|text| digest(text.as_bytes())) != [born.text(1), born.text(2)])))
  }

  fn new(sandbox: Sandbox, log: Log, born: i64, now: f64) -> Self { Self { room: LARGE, sandbox, log, born, spent: 0, opened: 0, now, version: 0 } }

  /// What a program took for a moment goes with its memory once none runs: the next one has all names and commands. So does the engine
  /// of an older release with its kits: the window that a person has is made for those of now.
  fn renews(&self, site: &Site, stand: &mut Stand) -> Option<Came> {
    let idle = stand.running.is_empty() && stand.open.values().all(|open| open.kind == "bash");
    (idle && (stand.furb.replace(site.number().to_owned()).as_deref() != Some(site.number()) || self.sandbox.memory().len() > self.room)).then(|| Came::set("me.anew = 1"))
  }

  /// Whether a kill would cost so much that its memory is saved as soon as nothing comes, and not only when it rests.
  pub(crate) fn dear(&self) -> bool { self.spent > self.opened + 4 * WORTH }
}

/// Twice what it began with: so large names that stay ask for no new memory again and again.
fn room(sandbox: &Sandbox) -> usize { LARGE.max(2 * sandbox.memory().len()) }

#[derive(Clone, Copy)]
pub(crate) struct On<'a> {
  pub(crate) site: &'a Site,
  pub(crate) info: &'a Info,
  pub(crate) now: f64,
  /// Hears how many hundredths of its past have played, when that takes long.
  pub(crate) again: &'a dyn Fn(usize),
}

#[derive(Default)]
pub(crate) struct Stepped {
  pub(crate) stand: Stand,
  pub(crate) rows: Vec<Row>,
  /// The key and the row of what has its place in the log, and whether it had it before.
  pub(crate) kept: Vec<(String, i64, bool)>,
  /// The key of what cannot be, and why.
  pub(crate) refused: Vec<(String, String)>,
  /// Whether it went back, so what it began since then is to be stopped.
  pub(crate) back: bool,
  pub(crate) mended: u8,
  pub(crate) todo: Vec<Entry>,
  /// What it has to hear yet, as the log stands.
  pub(crate) unheard: Vec<Came>,
  /// The last `commands` of its engine, when they changed or the session was opened.
  pub(crate) commands: Option<Value>,
  pub(crate) halted: Option<String>,
}

/// Lets a session hear what came. Without a body it is opened first, and one that has no log is born.
pub(crate) fn step(on: On<'_>, body: Option<Body>, stand: Stand, came: Vec<Came>) -> (Option<Body>, Stepped) {
  let mut gives = Stepped { stand, unheard: came, ..Stepped::default() };
  // So ends a reply that could not read the past to send it.
  let unread = gives.unheard.iter().any(|came| came.text(3).starts_with("rusqlite"));
  // A step that breaks furb itself sets its session aside, and no other.
  let mut heard = if unread { Err(Fault(String::new())) } else { caught(|| hears(on, body, &mut gives, None)) };
  if heard.is_err() {
    // A part of its log that nobody can read shows at any step.
    let damage = furb_log::damage(&on.site.folder(&on.info.id).join("log")).ok().flatten();
    if unread || damage.is_some() {
      heard = caught(|| hears(on, None, &mut gives, damage.as_deref()));
    }
  }
  match heard {
    Ok(body) => (Some(body), Stepped { unheard: Vec::new(), ..gives }),
    Err(why) => {
      drop(on.site.index().forgives(&on.info.id));
      (None, Stepped { halted: Some(why.0), ..gives })
    }
  }
}

fn hears(on: On<'_>, body: Option<Body>, gives: &mut Stepped, damage: Option<&str>) -> Result<Body> {
  let (On { site, info, now, .. }, anew, mut queue) = (on, body.is_none(), VecDeque::from(gives.unheard.clone()));
  let mut body = body.map_or_else(|| open(on, gives, &mut queue, damage), Ok)?;
  let (mut steps, mut stand) = (Vec::<Step>::new(), gives.stand.clone());
  let (mut told, mut before, mut off) = (String::new(), None, BTreeSet::new());
  // One that is born now hears it at its next step, since nothing can come before `born`.
  if (body.version != site.version() || stand.zone != zone(now)) && body.log.last()? > 0 {
    body.version = site.version();
    ahead(&mut queue, loads(site, info, &mut stand, now, body.old(site)?)?.into_iter().chain(body.renews(site, &mut stand)).collect());
  }
  while let Some(mut came) = queue.pop_front().or_else(|| body.renews(site, &mut stand)) {
    // Said again while the first one waits here, which answers for both: the log refuses a step with two.
    if came.key.is_some() && steps.iter().any(|step| step.event.key == came.key) {
      continue;
    }
    if let Some(key) = &came.key && let Some(old) = body.log.holds(key)? {
      gives.kept.push((key.clone(), old.row, true));
      continue;
    }
    // What ended is over: a job that was stopped can still say something.
    if matches!(came.kind(), "done" | "wrote" | "kit") && stand.named(came.text(1)).is_none() {
      gives.kept.extend(came.key.map(|key| (key, 0, true)));
      continue;
    }
    if came.kind() == "back" {
      commit(info, &mut body, gives, &mut steps, &stand, (Some(&came), &queue))?;
      body = goes_back(on, body, gives, came, &mut queue)?;
      stand = gives.stand.clone();
      continue;
    }
    if came.kind() == "kit" {
      ahead(&mut queue, turns_on(site, info, &body, &mut stand, &came));
      continue;
    }
    // What carried a stop out does not know whose it was: the row `stop` says so.
    if came.kind() == "done" && came.said.get(4) == Some(&Value::Bool(true)) {
      let open = stand.named(came.text(1)).and_then(|row| stand.open.get(&row));
      came.said.splice(4.., open.map(|open| open.stopped.as_str()).filter(|by| !by.is_empty()).map(Value::from));
    }
    // How much it reads and may read stands there before it goes on.
    if came.kind() == "done" && came.text(1).starts_with("reply") && told != came.text(1) && let Some(set) = came.said.get(2).and_then(used) {
      came.text(1).clone_into(&mut told);
      queue.push_front(came);
      queue.push_front(Came::set(set));
      continue;
    }
    let row = came.takes(stand.row + 1);
    body.now = now.max(body.now);
    if came.kind() == "born" {
      before = Some((steps.len(), [&came].into_iter().chain(&queue).cloned().collect(), stand.clone()));
      body.sandbox = fresh(site, &body.log, &came.said)?;
      (body.born, body.spent, body.opened) = (row, 0, 0);
    }
    let heard = if came.kind() == "born" { Ok(Said::default()) } else { hear(&mut body.sandbox, body.now, row, &came.said) };
    let said = match heard {
      Ok(said) => said,
      Err(why) => {
        let (blamed, begins, who) = (came.key.as_deref() == Some("blamed"), came.kind() == "begin" && came.said.len() > 1, body.sandbox.runs().to_owned());
        let (stays, crosses) = (before.is_some() && begins, begins || came.text(1).starts_with(CROSSES));
        // One that catches its stop falls with the engine, and so does a hook.
        let runs = matches!(why, Stopped::Cut(_)).then_some(&who).filter(|who| if let Some(kit) = who.strip_prefix('@') { !stays && !came.text(1).starts_with(&format!("load(\"{kit}\"")) && off.insert(kit.to_owned()) } else { !blamed && !who.starts_with("first") && stand.running.contains_key(*who) });
        let why = who.strip_prefix('@').filter(|_| stays).map_or_else(|| why.to_string(), |kit| format!("{}: {why}", whose(kit, &stand)));
        // An engine that cannot take what the agent had leaves him in the memory of before, where his past is cut already.
        if let Some((many, birth, was)) = before.take().filter(|_| stays || came.kind() == "set") {
          steps.truncate(many);
          stand = was;
          // A kit that fails in a birth leaves none of it in the log: it comes again without it, and the memory of before stands till then.
          if !stays {
            queue = birth;
            queue.retain(|one| *one != came);
            blame(came, None, &why, &mut queue, gives, &mut stand);
            continue;
          }
          stand.loaded.clone_from(&gives.stand.loaded);
        }
        // What held so far holds. The Python is taken from there, and hears why this event has no place.
        commit(info, &mut body, gives, &mut steps, &stand, (Some(&came), &queue))?;
        // One that cannot hear a word, or what furb has it do, hears nothing more.
        if runs.is_none() && (blamed || !matches!(came.kind(), "set" | "wrote" | "done" | "begin")) {
          body = mends(on, body, gives, came, &why, &mut queue)?;
          continue;
        }
        body = Body { room: usize::MAX, ..opened(on, body.log)? };
        if runs.is_none() && (stand.closes() || crosses) {
          ahead(&mut queue, stays_there(came, crosses, &why));
        } else {
          blame(came, runs.map(String::as_str), &why, &mut queue, gives, &mut stand);
        }
        continue;
      }
    };
    body.spent += body.sandbox.spent();
    if came.kind() == "begin" {
      (body.room, before) = (room(&body.sandbox), None);
    }
    let event = Entry { row, at: body.now, cause: row, key: came.key.filter(|key| key != "blamed"), by: None, line: None, said: came.said };
    let calls: Vec<Entry> = (row + 1..).zip(&said.calls).map(|(n, call)| entry(n, row, body.now, call)).collect();
    let step = Step { event, calls };
    stand.hears(&step, &said);
    follows(site, info, &body, &mut stand, &step, &mut queue)?;
    steps.push(step);
  }
  commit(info, &mut body, gives, &mut steps, &stand, (None, &queue))?;
  if anew {
    site.index().stands(info, &gives.stand, true)?;
    let folder = site.folder(&info.id);
    if let Some(lost) = Lost::of(&folder) && body.log.holds(&lost.key)?.is_some() {
      fs::remove_file(Lost::path(&folder)).at(&folder)?;
    }
  }
  Ok(body)
}

/// What each agent keeps of its modules from the start, and what puts it back.
const KEEPS: &str = "__import__('sys').was = {n: {k: v for k, v in vars(m).items() if callable(v)} for n, m in __import__('sys').modules.items() if n != '__main__'}";
const MENDS: &str = "[vars(__import__('sys').modules[n]).update(had) for n, had in getattr(__import__('sys'), 'was', {}).items()]; share()";
/// Before the digest of the settings of a kit that is off.
const OFF: &str = "off ";

/// Puts the modules back, or begins a new memory where that is no help.
fn mends(on: On<'_>, body: Body, gives: &mut Stepped, came: Came, why: &str, queue: &mut VecDeque<Came>) -> Result<Body> {
  let fault = format!("it cannot hear {}: {why}", came.kind());
  if !came.text(1).starts_with(MENDS) {
    queue.push_front(came);
  }
  let mend = |more: &str| Came { key: Some("blamed".to_owned()), ..Came::set(format!("{MENDS}; {more}")) };
  gives.mended += 1;
  if gives.mended == 1 {
    let told = format!("A program broke a module on which furb stands: {why}. Each is as it was at first, and all goes on");
    queue.push_front(mend(&format!("tell('furb', {})", json!(told))));
  } else if gives.mended == 2 && gives.stand.last > body.log.entry(body.born)?.map_or(0.0, |born| born.at) {
    let ran = gives.stand.open.iter().filter(|(_, open)| matches!(open.kind.as_str(), "run" | "reply")).map(|(row, open)| Came::fails(&open.name(row), format!("cut: {why}")));
    let told = format!("You go on in a new memory with your names: {why}. Your programs were stopped, their commands go on");
    let anew = mend("held.difference_update(running); running.clear(); loop._scheduled.clear(); loop._ready.clear(); loop.waits = []; me.anew = 1");
    ahead(queue, [anew].into_iter().chain(ran).chain([Came::tells(&told)]).collect());
  } else {
    return Err(Fault(fault));
  }
  opened(on, body.log)
}

/// Takes the session back to before the step of a row. One that cannot be played stays where it is, and says why.
fn goes_back(on: On<'_>, body: Body, gives: &mut Stepped, came: Came, queue: &mut VecDeque<Came>) -> Result<Body> {
  let (path, row) = (body.log.path().to_owned(), gives.stand.row + 1);
  let to = body.log.entry(number(&came.said, 1))?.map_or(0, |one| one.cause);
  match as_it_was(on, Log::open(&path)?, to - 1) {
    Err(why) => {
      gives.refused.extend(came.key.map(|key| (key, format!("it cannot go back there: {why}"))));
      Ok(body)
    }
    Ok((mut body, mut stand, ends)) => {
      (stand.row, stand.at) = (row, on.now);
      stand.open.values_mut().for_each(|open| came.text(2).clone_into(&mut open.stopped));
      let event = Entry { row, at: on.now, cause: row, key: came.key, by: None, line: None, said: vec!["back".into(), to.into()] };
      gives.back = true;
      ahead(queue, ends);
      // Who has to take more back than the talk, as the files of a kit, hears from where: all since the first of these rows is undone.
      queue.push_front(Came::new(json!(["went", to, row])));
      commit(on.info, &mut body, gives, &mut vec![Step { event, calls: Vec::new() }], &stand, (None, queue))?;
      Ok(body)
    }
  }
}

/// What tells an agent how much its reply read and how much it can read.
fn used(used: &Value) -> Option<String> {
  let read = read(Some(used));
  (read > 0).then(|| format!("me.used, me.window = {read}, {}", tokens(Some(used), "reads")))
}

/// Lets an agent hear an event. What its names hold is lent to its new memory, unless its `crosses.py` is an older one.
fn hear(sandbox: &mut Sandbox, at: f64, row: i64, said: &[Value]) -> result::Result<Said, Stopped> {
  let [kind, state, Value::Object(names), mark, ..] = said else { return sandbox.step(at, row, said) };
  if kind != "begin" {
    return sandbox.step(at, row, said);
  }
  let (lends, mut names, mut lent) = (mark.as_str().is_some_and(|mark| mark.starts_with(LENT)), names.clone(), BTreeMap::new());
  for (name, one) in &mut names {
    if let Some(part) = one.get_mut(1).filter(|_| lends) && let Value::String(text) = part {
      let size = text.len();
      lent.insert(name.clone(), mem::take(text));
      *part = size.into();
    }
  }
  sandbox.lend(lent);
  sandbox.step(at, row, &json!([kind, state, names]))
}

/// A call as the engine says it: its kind, the program with its line, and its words.
fn entry(row: i64, cause: i64, at: f64, call: &[Value]) -> Entry {
  let by = word(call, 1);
  let (by, line) = by.rsplit_once(':').and_then(|(by, line)| Some((by, Some(line.parse().ok()?)))).unwrap_or((by, None));
  Entry { row, at, cause, key: None, by: Some(by.into()), line, said: call.iter().take(1).chain(call.iter().skip(2)).cloned().collect() }
}

/// Brings all steps into the log at once, with what the session is and how it stands, and tells what came of them.
fn commit(info: &Info, body: &mut Body, gives: &mut Stepped, steps: &mut Vec<Step>, stand: &Stand, (came, queue): (Option<&Came>, &VecDeque<Came>)) -> Result<()> {
  if steps.is_empty() {
    return Ok(());
  }
  // What reaches out must not be forgotten by a machine that goes down: its row would name something else then.
  let out = steps.iter().flat_map(|step| &step.calls).any(|call| stand.open.contains_key(&call.row) || stand.outbox.contains(&call.row));
  let next: Vec<Came> = came.into_iter().chain(queue).cloned().collect();
  // Behind a kill who brought a word says it again, a reply its text, and an engine its `begin`.
  let alone = next.iter().filter(|one| one.key.is_none() && one.kind() != "begin" && !one.text(1).starts_with("reply"));
  let stand = Stand { unheard: alone.map(|one| one.said.clone()).collect(), ..stand.clone() };
  body.log.record(steps, &serde_json::to_string(&(info, &stand))?, out || steps.iter().any(|step| step.event.key.is_some()))?;
  (gives.unheard, gives.stand) = (next, stand);
  for step in mem::take(steps) {
    gives.kept.extend(step.event.key.clone().map(|key| (key, step.event.row, false)));
    gives.rows.extend([&step.event].into_iter().chain(&step.calls).filter_map(|one| view::row(one, false, &body.log)));
    gives.commands = step.calls.iter().rfind(|call| call.kind() == "commands").and_then(|call| call.said.get(1).cloned()).or(gives.commands.take());
    gives.todo.extend(step.calls.into_iter().filter(|call| gives.stand.outbox.contains(&call.row)));
  }
  Ok(())
}

/// Turns on the kit of an open call. Its end comes behind what loads, so one that a kill cut is still open, and a start does it again.
fn turns_on(site: &Site, info: &Info, body: &Body, stand: &mut Stand, came: &Came) -> Vec<Came> {
  let (name, kit, mut all) = (came.text(1), came.text(2), Vec::new());
  let told = site.kit(info, kit).and_then(|has| {
    if !has {
      return Ok(format!("{kit} is on. It has no verbs"));
    }
    looks::set(site, info, &format!("kits.{kit}.shown"), &true.into(), Scope::Session)?; // the session shows them from now on
    let old = body.old(site)?; // whole, so one that failed says why again. An older one that is on can read a setting that went
    stand.loaded.get_mut(kit).into_iter().filter(|one| !old || one[1].starts_with(OFF)).for_each(|one| OFF.clone_into(&mut one[1]));
    all = loads(site, info, stand, body.now, old)?;
    Ok(format!("{kit} is on"))
  });
  all.push(told.map_or_else(|why| Came::fails(name, why.0), |on| Came::new(json!(["done", name, on, null]))));
  all
}

/// What the engine leaves to the host and what needs nothing from outside, so it follows in the same moment.
fn follows(site: &Site, info: &Info, body: &Body, stand: &mut Stand, step: &Step, queue: &mut VecDeque<Came>) -> Result<()> {
  let mut next = Vec::new();
  for call in &step.calls {
    let name = call.name();
    match call.kind() {
      "run" => next.extend([Came::new(json!(["wrote", name, call.text(1)])), Came::new(json!(["done", name, null, null]))]),
      "ask" if call.text(1) == stand.name => next.push(Came::new(json!(["say", name, call.text(3), call.text(2)]))),
      "answer" if stand.named(call.text(1)).is_some() => {
        stand.outbox.remove(&call.row);
        next.push(Came::new(json!(["done", call.text(1), call.said.get(2), call.said.get(3)])));
      }
      "write" if call.text(1).starts_with("furb://__main__/") => {
        let (path, text) = (json!(call.text(1)), json!(call.text(2)));
        next.extend([Came::set(format!("define({path}, {text}, names)")), Came::new(json!(["done", name, [path, text], null]))]);
      }
      // What ended in this step comes first: he could not take it along, and asks again behind it.
      "begin" if next.is_empty() => {
        let [_, _, text] = site.texts()?;
        let mark = format!("{LENT}{}", digest(text.as_bytes()));
        let crosses = Came::set(format!("define({}, {}, vars(sys.modules.setdefault('crosses', types.ModuleType('crosses'))))", json!(mark), json!(text)));
        let begin = Came::new(call.said.clone().into());
        // Whatever its engine is, it says so again once it has the text of now.
        next.extend(if call.text(3) == mark { beginning((site, info, step.event.at), &body.log, stand, vec![crosses, begin])? } else { vec![crosses] });
      }
      _ => {}
    }
  }
  ahead(queue, next);
  Ok(())
}

fn ahead(queue: &mut VecDeque<Came>, all: Vec<Came>) { all.into_iter().rev().for_each(|came| queue.push_front(came)); }

/// What brings the kits of a session to what stands on the disk: those that are new or changed, and those that went. While its engine or
/// kernel is an `old` one it keeps its copy of what furb brings, which was made for that one: all of them come together as it begins anew.
fn loads(site: &Site, info: &Info, stand: &mut Stand, now: f64, old: bool) -> Result<Vec<Came>> {
  let counts = site.counts(info);
  // One that cannot be read is left out, and the settings name it.
  let (on, model) = (counts.lives().filter_map(|(name, _)| site.load(&counts, name).ok()).collect::<Vec<_>>(), counts.model());
  let zone = zone(now);
  let mut all: Vec<_> = (mem::replace(&mut stand.zone, zone) != zone).then(|| Came::set(format!("me.zone = {zone}"))).into_iter().collect();
  // Its log says from where its project moved, so it hears that once, whatever ended in between.
  if let Some(top) = site.index().projects()?.remove(&info.project).filter(|top| *top != stand.top) {
    if stand.top.is_absolute() && let Ok(rest) = site.places(info).real(".", &stand.cwd).strip_prefix(&stand.top) {
      all.push(Came::set(format!("me.cwd = {}", json!(top.join(rest)))));
    }
    stand.top = top;
  }
  let gone = stand.loaded.extract_if(.., |name, _| !on.iter().any(|one| one.name == *name));
  all.extend(gone.map(|(name, _)| Came::set(format!("load({})", json!(name)))));
  // One that nobody gave a model of its own follows the setting.
  if !model.is_empty() && model != stand.chosen {
    if stand.model == stand.chosen {
      all.push(Came::set(format!("me.model = {}", json!(model))));
    }
    stand.chosen = model;
  }
  for mut one in on {
    let line = match stand.loaded.get(&one.name).and_then(|[mark, given]| Some((mark, given, site.copy(mark, &one.name)?))) {
      Some((mark, given, copy)) if *mark == one.mark[0] || old && one.ours => {
        (one.mark[0], one.folder) = (mark.clone(), copy);
        match given.strip_prefix(OFF) {
          // One that went off stays so until it or a setting of it changes.
          Some(given) if *given == one.mark[1] => continue,
          Some(_) => { one.code = fs::read_to_string(one.folder.join("agent.py")).at(&one.folder)?; Some(one.whole()) }
          None => (*given != one.mark[1]).then(|| one.given()),
        }
      }
      _ => Some(one.whole()),
    };
    all.extend(line.map(Came::set));
    stand.loaded.insert(one.name, one.mark);
  }
  Ok(all)
}

/// What a new memory hears first, with the newest engine and kits, up to this `begin`.
fn beginning((site, info, now): (&Site, &Info, f64), log: &Log, stand: &mut Stand, begin: Vec<Came>) -> Result<Vec<Came>> {
  let [kernel, engine, _] = site.texts()?;
  let (kernel, engine) = (log.keep(&kernel)?, log.keep(&engine)?);
  let born = |kits: &[String]| vec!["born".into(), kernel.as_str().into(), engine.as_str().into(), site.interpreter.name().into(), info.chance().into(), json!(kits)];
  stand.zone = zone(now);
  stand.loaded.clear();
  stand.furb = Some(site.number().to_owned());
  let (mut kits, sets): (Vec<Came>, Vec<Came>) = loads(site, info, stand, now, false)?.into_iter().partition(|came| came.text(1).starts_with("load("));
  let mut held = kits.iter().map(|kit| log.keep(kit.text(1))).collect::<Result<Vec<_>>>()?;
  let first = Came::set(format!("me.name, me.model, me.cwd, me.zone = {}, {}, {}, {}", json!(info.name), json!(info.model), json!(info.folder), stand.zone));
  // All with the same kits share one snapshot. A kit that fails there, or whose first turn never ends, comes alone, so its fault is told.
  if fresh(site, log, &born(&held)).is_ok_and(|mut one| one.step(now, 2, &first.said).is_ok()) { kits.clear() } else { held.clear() }
  // What crosses at `begin` was packed before `sets` changed.
  Ok([Came::new(Value::Array(born(&held))), first].into_iter().chain(kits).chain(begin).chain(sets).collect())
}

/// What an agent hears who could not begin anew, as when that takes longer than a step may. He stays, and what else came now comes again.
/// No `begin` reaches him there: his engine can be an older one, and the kits are of now.
fn stays_there(came: Came, crosses: bool, why: &str) -> Vec<Came> {
  let why = Came::tells(&format!("You go on in the memory of before, with all that you had, since you could not begin anew with all your names: {why}"));
  [Came::set("me.cut, me.anew = loop.row, False"), why].into_iter().chain((!crosses).then_some(came)).collect()
}

/// Whose hook or job it is, as the kernel names it.
fn whose(name: &str, stand: &Stand) -> String {
  format!("{}{name}", if stand.loaded.contains_key(name) { "the kit " } else { "" }).replace("__main__", "what you began by on() or start()")
}

/// An event that no step could hear is told. Its program stops, or the kit of its hook goes off, and it comes again. Else it is a fault.
fn blame(came: Came, runs: Option<&str>, why: &str, queue: &mut VecDeque<Came>, gives: &mut Stepped, stand: &mut Stand) {
  let stops = runs.or_else(|| (came.kind() == "wrote").then(|| came.text(1)));
  let off = runs.map_or_else(|| came.text(1).strip_prefix("load(\"").filter(|_| came.kind() == "set").and_then(|kit| kit.split_once('"')).map(|(kit, _)| kit), |who| who.strip_prefix('@'));
  off.and_then(|kit| stand.loaded.get_mut(kit)).into_iter().for_each(|known| known[1].insert_str(0, OFF));
  let what = match (stops, came.kind()) {
    _ if let Some(kit) = off => format!("{} is off", whose(kit, stand)),
    (Some(name), _) => format!("{name} was stopped"),
    (_, "set") => "furb could not put something in place".to_owned(),
    _ => format!("the end of {} could not be heard", came.text(1)),
  };
  let why = format!("{what}: {why}");
  // Who asked for a kit hears by that call why it is off.
  if let Some(end) = queue.front_mut().filter(|end| came.kind() == "set" && end.kind() == "done" && end.text(1).starts_with("kit")) {
    *end = Came::fails(end.text(1), why);
    return;
  }
  // By no program: that would wait for the end of a start, which can hang on this very one.
  let next = stops.map(|name| name.strip_prefix('@').map_or(("stop", name), |kit| ("load", kit))).map(|(ends, name)| Came::set(format!("program.set('furb'); {ends}({}); program.set('')", json!(name)))).or_else(|| (came.kind() == "done").then(|| Came::fails(came.text(1), &*why)));
  if runs.is_some() {
    let own = off.filter(|name| !stand.loaded.contains_key(*name)).map(|name| json!(name)); // no kit: what begins by that name later runs
    let later = own.map(|name| Came::set(format!("kits.pop({name}, 0); __import__('linecache').cache.pop({name}, 0)")));
    ahead(queue, [came].into_iter().chain(later).collect());
  } else {
    gives.refused.extend(came.key.map(|key| (key, why.clone())));
  }
  // A start begins the past anew, so what is said before it would be gone.
  let at = queue.iter().position(|next| next.kind() == "begin").map_or(0, |at| at + 1);
  queue.insert(at, Came::keyed("blamed".to_owned(), json!(["say", "furb", why])));
  ahead(queue, next.map(|next| Came { key: Some("blamed".to_owned()), ..next }).into_iter().collect());
}

/// Opens a session. A log that is gone or damaged comes back from its spare first, and the agent hears so.
fn open(on: On<'_>, gives: &mut Stepped, queue: &mut VecDeque<Came>, damage: Option<&str>) -> Result<Body> {
  let On { site, info, .. } = on;
  let folder = site.folder(&info.id);
  // Nothing else makes them, so who still works for a session that a person removed brings none of it back.
  [folder.join("tmp"), folder.join("jobs"), folder.join("writes"), site.private(&info.project)].iter().try_for_each(|one| fs::create_dir_all(one).at(one))?;
  if site.index().opens(&info.id)?.iter().any(|many| *many > TWICE) {
    // It can be its saved memory that ends furb each time, and the log holds all of it.
    there(fs::remove_file(folder.join("heap"))).at(&folder)?;
  }
  site.stands_again(info)?;
  let (known, log) = (gives.stand.row, folder.join("log"));
  // An empty file in its place is no better than none.
  let empty = Log::reads(&log).and_then(|log| log.last()).is_ok_and(|last| last == 0);
  let gone = empty && (known > 0 || site.spare(&info.id).exists() && site.second(&info.id)?.is_some());
  if let Some(why) = damage.or_else(|| gone.then_some(GONE)) {
    gives.stand = Stand { name: info.name.clone(), model: info.model.clone(), ..Stand::default() };
    lost(site, &info.id, known, why)?;
    gives.back = true;
  }
  let heard = queue.len();
  let body = opens(on, gives, queue)?;
  let own = queue.len() - heard;
  if let Some(Lost { key, row, text }) = Lost::of(&folder) && body.log.holds(&key)?.is_none() {
    for (row, open) in &gives.stand.open {
      let name = open.name(row);
      let why = match open.kind.as_str() {
        "reply" => "cut: the log was lost from here on",
        kind @ ("bash" | "write") if !folder.join(if kind == "bash" { "jobs" } else { "writes" }).join(&name).exists() => "nobody knows whether it ran, since what was kept of it went with the log. Look what of it was done before you do it again",
        _ => continue,
      };
      queue.push_front(Came::fails(&name, why));
    }
    // Each program went on after this, and nobody knows how far, so none does the rest twice. The word of a person that it had stays.
    if !gives.stand.running.is_empty() {
      queue.push_front(Came::set(format!("news.update(['@' + who for who in news if who[:1] == '@']); {ENDS}")));
    }
    gives.stand.row = gives.stand.row.max(row);
    queue.push_back(Came::keyed(key, json!(["say", "furb", text])));
  }
  if let Some((key, code, did)) = site.sets_up(info)? && body.log.holds(&key)?.is_none() {
    // Before the words that wake it, since what they ask for needs the folder.
    queue.insert(own, Came::keyed(key, json!(["run", code, if info.by.starts_with('@') { &info.by } else { &site.owner }, did, true])));
  }
  Ok(body)
}

/// So many rows further on a session goes on whose log was lost, since others heard of calls that nobody knows any more.
const JUMP: i64 = 1_000_000;

/// Ends each program of an agent. A birth that this meets halfway comes once more, since the calls of that one end too.
const ENDS: &str = "[t.cancel() for t in running.values()]; me.anew |= running.pop('first', 0) != 0";

const GONE: &str = "it is gone";

/// What an agent has to hear of its log that was lost. It stands in a file until the new log has it.
#[derive(Serialize, Deserialize)]
struct Lost {
  key: String,
  row: i64,
  text: String,
}

impl Lost {
  fn path(folder: &Path) -> PathBuf { folder.join("lost") }
  fn of(folder: &Path) -> Option<Self> { serde_json::from_slice(&fs::read(Self::path(folder)).ok()?).ok() }
}

/// Sets a log aside that nobody can read, and puts its spare in its place.
fn lost(site: &Site, id: &str, known: i64, why: &str) -> Result<()> {
  let (folder, at) = (site.folder(id), now());
  let aside = folder.join(format!("damaged{at:.0}"));
  let back = site.second(id).map_err(|at| Fault(format!("its log could not be read: {why}. {at}")))?;
  let last = back.as_ref().map_or(0, |(_, one)| one.row);
  if Lost::of(&folder).is_none() {
    // A damaged log can still give what people said last.
    let said = Log::reads(&folder.join("log")).and_then(|log| log.after(last)).ok().filter(|_| why != GONE);
    let said = said.map_or_else(|| "Whether people wrote to you after it nobody knows".to_owned(), |rows| {
      let all: Vec<_> = rows.iter().filter(|one| one.by.is_none() && one.kind() == "say" && one.text(1).starts_with('@')).map(|one| one.text(2)).collect();
      format!("People wrote to you after it: {}", json!(all))
    });
    let text = match &back {
      Some((_, one)) => format!("Your log could not be read: {why}. You go on from its second copy, which ends {:.0} s ago with the row {last}. {said}. Each program of yours ended there. You remember nothing of what you did since then, but files, other agents and people do: look before you do it again.", at - one.at),
      None => format!("Your log could not be read: {why}. It had no second copy, so you begin anew and remember nothing of before. Files, other agents and people do: ask before you do something again."),
    };
    let notice = Lost { key: format!("lost {at}"), row: (known.max(last) / JUMP + 1) * JUMP, text: format!("{text} What is left of the old one lies in {}", aside.display()) };
    replace(&Lost::path(&folder), &serde_json::to_vec(&notice)?).at(&folder)?;
  }
  fs::create_dir_all(&aside).at(&aside)?;
  for name in ["log", "log-wal", "log-shm", "heap"] {
    there(fs::rename(folder.join(name), aside.join(name))).at(&folder)?;
  }
  // Nobody would hear of these any more.
  for path in inside(&folder.join("jobs")) {
    if path.file_name().and_then(|name| furb_log::row_of(name.to_str()?)).is_some_and(|row| row > last) {
      job::stop(&path)?;
    }
  }
  if let Some((copy, _)) = back {
    Log::reads(&copy)?.copy(&folder.join("log"), None)?;
  }
  Ok(())
}

/// Ends all that goes on in a session. What its kits began has no program, so `stop()` alone leaves it.
pub(crate) const AWAY: &str = "_ = [a.cancel() for a in [*calls.values()] if not a.program and a.id[:4] == 'bash']\nstop()";

/// The end of a session that somebody put away while its log could not take it, as its own list says and its log does not.
pub(crate) fn unended(info: &Info, was: &Info) -> Option<[Came; 2]> {
  let ends = || [Came::set("[answer(Refused('it was put away before it answered'), id) for id in [*asks]]"), Came::new(json!(["run", AWAY, "furb", "this session was put away"]))];
  (info.ended && !was.ended).then(ends)
}

/// Opens the log of a session, or lets it be born.
fn opens(on: On<'_>, gives: &mut Stepped, queue: &mut VecDeque<Came>) -> Result<Body> {
  let On { site, info, now, .. } = on;
  // Before the settings are read, so one that changes meanwhile is heard at the next step.
  let version = site.version();
  let log = Log::open(&site.folder(&info.id).join("log"))?;
  let stands = log.stands()?;
  let mut stood = stands.as_deref().and_then(|stands| serde_json::from_str::<(Info, Stand)>(stands).ok());
  if let Some((was, stand)) = stood.take_if(|(whose, _)| whose.id == info.id) {
    gives.stand = stand;
    if queue.iter().all(|came| came.text(1) != AWAY) {
      ahead(queue, unended(info, &was).into_iter().flatten().collect());
    }
    gives.todo = gives.stand.outbox.iter().filter_map(|row| log.entry(*row).transpose()).collect::<Result<_>>()?;
    gives.commands = log.entry(gives.stand.commands)?.and_then(|one| one.said.get(1).cloned());
    return opened(on, log);
  }
  let last = log.last()?;
  if last > 0 {
    let unread = stands.is_some() && stood.is_none();
    let (body, mut stand) = match stood {
      Some((_, stand)) => (opened(on, log)?, stand),
      None => as_it_was(on, log, last).map(|(body, stand, _)| (body, stand))?,
    };
    if unread {
      // Another build wrote how it stood, in words unknown to this one.
      gives.stand = stand;
      return Ok(body);
    }
    // It hears what it is before what came sooner, and none of that asks for a reply. Its chance is its own.
    let by = if info.by.starts_with('@') { &info.by } else { &stand.name };
    queue.push_front(Came::tells(&format!("You are {}, a copy of {} from here on, made by {by}. What ran there goes on there", info.name, stand.name)));
    for (row, open) in stand.open.iter_mut().rev() {
      open.waits = true; // it never begins here
      queue.push_front(Came::fails(&open.name(row), format!("it runs in {} alone, of which you are a copy", stand.name)));
    }
    let quiet = format!("asks.clear(); held.difference_update({{'', '@', *calls}}); __import__('random').seed(); [setattr(a, 'heard', True) for a in calls.values()]; {ENDS}");
    queue.push_front(Came::set(format!("me.name, me.model, me.of = {}, {}, {}; {quiet}", json!(info.name), json!(if info.model.is_empty() { &stand.model } else { &info.model }), json!(stand.name))));
    // What others asked or told its source is for that one alone, and what the kits there have under way is no work of the copy.
    gives.stand = Stand { name: info.name.clone(), top: PathBuf::new(), was: Vec::new(), chosen: String::new(), outbox: BTreeSet::new(), loaded: BTreeMap::new(), first: String::new(), said: None, spoke: Default::default(), alone: String::new(), asked: BTreeMap::new(), words: BTreeSet::new(), ..stand };
    return Ok(body);
  }
  let first = beginning((site, info, now), &log, &mut gives.stand, vec![Came::new(json!(["begin"]))])?;
  let sandbox = fresh(site, &log, &first.first().map_or_default(|born| born.said.clone()))?;
  ahead(queue, first);
  Ok(Body { version, ..Body::new(sandbox, log, 1, 0.0) })
}

/// A memory that has heard nothing, of the texts that a row `born` names.
fn fresh(site: &Site, log: &Log, born: &[Value]) -> Result<Sandbox> {
  let (kernel, engine) = (log.text(word(born, 1))?, log.text(word(born, 2))?);
  let kits = born.get(5).and_then(Value::as_array).into_iter().flatten().filter_map(Value::as_str).map(|kit| log.text(kit)).chain([Ok(KEEPS.to_owned())]).collect::<Result<Vec<_>>>()?;
  let by = site.by(word(born, 3));
  let snapshot = site.cache.join(format!("{}.{}", digest(format!("{kernel}\0{engine}\0{}", kits.join("\0")).as_bytes()), by.name()));
  if !snapshot.exists() {
    tidy::cache(&site.cache, by.name());
  }
  by.open(&Start { memory: None, snapshot: &snapshot, kernel: &kernel, engine: &engine, kits: &kits, chance: number(born, 4) })
}

/// The Python of a log at its last row: its saved memory, then each event since, played again.
fn opened(on: On<'_>, log: Log) -> Result<Body> {
  let On { site, info, .. } = on;
  let (Some(born), events) = log.past(log.last()?)? else { return Err(Fault(format!("{} has no begin", log.path().display()))) };
  let heap = site.folder(&info.id).join("heap");
  let by = site.by(born.text(3));
  // A memory that the disk or somebody else spoiled, or of a moment that is no more in the past, counts for nothing.
  let saved = kept(&heap, HEAP).ok().flatten().and_then(|file| {
    let note: Vec<_> = file.note().split(' ').collect();
    let &[of, row, with, print, ref room @ ..] = note.as_slice() else { return None };
    let row: i64 = row.parse().ok()?;
    let fits = with == by.name() && of == born.row.to_string() && events.iter().any(|one| one.row == row);
    let sandbox = fits.then(|| by.open(&Start { memory: Some(&file), snapshot: &heap, kernel: "", engine: "", kits: &[], chance: number(&born.said, 4) }))?.ok()?;
    sandbox.memory().get(..file.size()).is_some_and(|memory| furb_agent::print(memory) == print).then(|| (row, room.first().and_then(|room| room.parse().ok()).unwrap_or(LARGE), sandbox))
  });
  let (from, room, sandbox) = saved.map_or_else(|| Ok((0, LARGE, fresh(site, &log, &born.said)?)), Ok::<_, Fault>)?;
  let mut body = Body { room, ..Body::new(sandbox, log, born.row, born.at) };
  again(on, &mut body, events.into_iter().filter(|one| one.row > from).collect(), |_, _| {})?;
  Ok(body)
}

fn again(on: On<'_>, body: &mut Body, events: Vec<Entry>, mut heard: impl FnMut(&Step, &Said)) -> Result<()> {
  let (many, mut told) = (events.len(), Instant::now());
  for (n, event) in events.into_iter().enumerate() {
    if told.elapsed() > MOMENT {
      told = Instant::now();
      (on.again)(n * 100 / many);
    }
    let row = event.row;
    let (step, said) = plays(body, event).map_err(|Fault(why)| {
      let copy = json!({"do": "begin", "folder": on.info.folder, "name": format!("{}-before", on.info.name), "copy": [on.info.name, row - 1]});
      Fault(format!("{why}. A copy goes on from before it with all that it knew: furb run ANOTHER 'await call(\"furb\", {copy})'"))
    })?;
    heard(&step, &said);
  }
  body.opened = body.spent;
  Ok(())
}

/// Lets a memory hear an event of its past once more. It has to ask for the same, and other words are told.
fn plays(body: &mut Body, mut event: Entry) -> Result<(Step, Said)> {
  let (row, mut calls) = (event.row, body.log.calls(event.row)?);
  for one in [&mut event].into_iter().chain(&mut calls).filter(|one| one.kind() == "begin") {
    one.said = body.log.whole(mem::take(&mut one.said))?;
  }
  let said = hear(&mut body.sandbox, event.at, row, &event.said).at(format!("row {row} of its past does not play"))?;
  if !said.calls.iter().map(|call| word(call, 0)).eq(calls.iter().map(Entry::kind)) {
    return Err(Fault(format!("row {row} of its past plays otherwise than it was")));
  }
  if let Some((was, _)) = calls.iter().zip(&said.calls).find(|(was, now)| was.said.get(1..) != now.get(2..)) {
    note(&format!("{} of {} plays with other words than it was", was.name(), body.log.path().display()));
  }
  body.spent += body.sandbox.spent();
  if event.kind() == "begin" {
    body.room = room(&body.sandbox);
  }
  body.now = event.at.max(body.now);
  Ok((Step { event, calls }, said))
}

/// The session as it was after a row, worked out from its log alone, and what its open calls came to since.
fn as_it_was(on: On<'_>, log: Log, top: i64) -> Result<(Body, Stand, Vec<Came>)> {
  let (Some(born), events) = log.past(top)? else { return Err(Fault("it had not begun by then".to_owned())) };
  let mut stand = Stand::default();
  for span in log.line(top)? {
    let mut row = *span.start();
    while let Some(event) = log.next(row)?.filter(|event| event.row <= born.row.min(*span.end())) {
      let calls = log.calls(event.row)?;
      row = calls.last().unwrap_or(&event).row + 1;
      stand.hears(&Step { event, calls }, &Said::default());
    }
  }
  let mut body = Body::new(fresh(on.site, &log, &born.said)?, log, born.row, born.at);
  again(on, &mut body, events, |step, said| stand.hears(step, said))?;
  // Whoever had to hear something did so then.
  stand.outbox.clear();
  stand.row = body.log.last()?;
  let mut ends = Vec::new();
  for (row, open) in &stand.open {
    let name = open.name(row);
    if open.kind == "reply" {
      ends.push(Came::new(json!(["done", name, null, "cut: the agent went back to this moment", true])));
    } else if let Some(end) = body.log.end(&name)? {
      ends.push(Came { key: None, said: end.said });
    }
  }
  Ok((body, stand, ends))
}

/// Lets the living part go. Its memory is saved when to play it again would take long.
pub(crate) fn rest(site: &Site, info: &Info, body: Body, stand: &Stand) -> Result<()> {
  if body.spent > WORTH {
    let (born, events) = body.log.past(stand.row)?;
    let note = format!("{} {} {} {} {}", body.born, events.last().map_or(0, |one| one.row), site.by(born.as_ref().map_or("", |born| born.text(3))).name(), furb_agent::print(body.sandbox.memory()), body.room.min(room(&body.sandbox)));
    let heap = site.folder(&info.id).join("heap");
    keep(&heap, HEAP, &note, body.sandbox.memory()).at(&heap)?;
  }
  // Its log closes after that, so who finds it closed finds all that it left.
  site.index().stands(info, stand, !stand.rests())?;
  drop(body);
  Ok(())
}

#[cfg(test)]
mod tests {
  use super::{Came, On, step};
  use crate::{site::{Info, Site}, stand::Stand};
  use furb_machine::Result;
  use furb_protocol::Place;
  use serde_json::json;
  use std::{env, io::stdin, path::PathBuf};

  /// One session in the folder `YEAR`, with no daemon, no socket and a clock that its caller gives: each line of stdin is `[now, event]`,
  /// and each line of stderr says what came of it.
  #[test]
  #[ignore = "check/year.py gives it the events of a year"]
  #[expect(clippy::print_stderr, clippy::unwrap_used, reason = "check/year.py plays it and reads what it says")]
  fn a_year_goes_by_the_steps_of_the_daemon() -> Result<()> {
    let folder = PathBuf::from(env::var_os("YEAR").unwrap());
    let mut place = Place::found()?;
    place.home.0.clone_from(&folder);
    let info = Info { id: "0123456789abcdef".into(), name: "main".into(), model: "scripted/echo".into(), folder, ..Info::default() };
    let (site, mut stand, mut body) = (Site::new(place)?, Stand::default(), None);
    for line in stdin().lines() {
      let (now, event) = serde_json::from_str(&line?)?;
      let (left, stepped) = step(On { site: &site, info: &info, now, again: &|_| {} }, body, stand, vec![Came::new(event)]);
      // In one piece, since stderr writes each part of a value by itself.
      let said = json!({"rows": stepped.rows, "stand": stepped.stand, "why": stepped.halted}).to_string();
      (body, stand) = (left, stepped.stand);
      eprintln!("{said}");
    }
    Ok(())
  }
}
