//! The link of a command to the daemon, and what a person and a command say to each other while it waits.

use furb_machine::{Fault, Result, here, now, takes};
use furb_protocol::{Asked, Does, HANGS, Line, Mouth, Place, State, Stuck, Told, What, at, hangs, join, key};
use rustix::termios::{self, LocalModes, OptionalActions, Termios};
use serde_json::{Value, json};
use signal_hook::{consts::{SIGHUP, SIGINT, SIGTERM}, iterator::Signals, low_level::emulate_default_handler};
use std::{collections::{BTreeMap, BTreeSet}, env, fmt::Display, io::{self, IsTerminal as _}, mem, process::{self, Stdio}, sync::mpsc::{self, Receiver, Sender}, thread, time::{Duration, Instant}};

/// After so long with no word a command looks at what it waits for.
const TICK: Duration = Duration::from_secs(5);

/// After so long with no model that answers an ask ends.
const VAIN: Duration = Duration::from_mins(5);

const NOBODY: &str = "Nobody looks at furb now, and a script waits for you. Decide by yourself, or tell it what only a person can decide";

enum Comes {
  Told(Told),
  Typed(String),
  Gone,
}

/// A terminal that shows nothing of what a person types, such as a key, until this goes or a signal ends the command.
struct Hidden(Termios);

impl Hidden {
  /// Nothing where no person types.
  fn begins() -> Option<Self> {
    let (own, mut modes) = (Self(termios::tcgetattr(io::stdin()).ok()?), termios::tcgetattr(io::stdin()).ok()?);
    let (mut signals, was) = (Signals::new([SIGHUP, SIGINT, SIGTERM]).ok()?, modes.clone());
    thread::spawn(move || {
      for signal in &mut signals {
        drop(Self(was.clone()));
        drop(emulate_default_handler(signal));
      }
    });
    modes.local_modes.remove(LocalModes::ECHO);
    termios::tcsetattr(io::stdin(), OptionalActions::Now, &modes).ok()?;
    Some(own)
  }
}

impl Drop for Hidden {
  fn drop(&mut self) { let _shown = termios::tcsetattr(io::stdin(), OptionalActions::Now, &self.0); }
}

pub(crate) struct Link {
  place: Place,
  mouth: Mouth,
  comes: (Sender<Comes>, Receiver<Comes>),
  types: bool,
  /// What he read already of what is wrong.
  told: BTreeSet<String>,
}

/// Joins the daemon, and tries for as long as `again` says when that fails.
fn joined(place: &Place, says: &Sender<Comes>, again: Duration) -> Result<Mouth> {
  // A machine that ends each link at once is asked no more often than this.
  thread::sleep(again.min(Duration::from_secs(1)));
  let (begun, says, _linked, mut got) = (Instant::now(), says.clone(), hangs(), join(place, true));
  if let Err(why) = &got && !again.is_zero() {
    tells(format!("{why}. It tries on for {} minutes", again.as_secs() / 60));
  }
  while got.is_err() && begun.elapsed() < again {
    thread::sleep(TICK);
    got = join(place, true);
  }
  let (mouth, mut ears) = got?;
  thread::spawn(move || {
    while let Some(told) = ears.hear() && says.send(Comes::Told(told)).is_ok() {}
    Some(ears.ends()).filter(|why| !why.is_empty()).into_iter().for_each(|why| tells(format!("the link is lost: {why}")));
    says.send(Comes::Gone).is_ok()
  });
  Ok(mouth)
}

/// Tells who gave a command something beside its result, which stands in stdout alone.
#[expect(clippy::print_stderr, reason = "stdout is the answer")]
pub(crate) fn tells(text: impl Display) {
  rewrites("");
  eprintln!("furb: {text}");
}

/// Puts a text in place of the one that stands at a terminal while a command waits. It keeps to its line, and a script gets nothing of it.
#[expect(clippy::print_stderr, reason = "stdout is the answer")]
fn rewrites(text: &str) {
  if io::stderr().is_terminal() {
    eprint!("\r\x1b[K\x1b[?7l{text}\x1b[?7h");
  }
}

impl Link {
  pub(crate) fn new() -> Result<Self> {
    let (place, comes) = (Place::found()?, mpsc::channel());
    Ok(Self { mouth: joined(&place, &comes.0, Duration::ZERO)?, place, comes, types: false, told: BTreeSet::new() })
  }

  /// Hears from now on what a person types. The end of stdin is one empty line.
  fn types(&mut self) {
    if !mem::replace(&mut self.types, true) {
      let says = self.comes.0.clone();
      thread::spawn(move || io::stdin().lines().map_while(io::Result::ok).chain([String::new()]).all(|text| says.send(Comes::Typed(text)).is_ok()));
    }
  }

  /// Says a line, and waits for what it asks for. When the daemon ends meanwhile it says the same line to the next, which counts it once.
  pub(crate) fn asks(&mut self, session: &str, what: What) -> Result<Value> {
    // Another machine knows no session and no folder of this one, so an agent speaks there by its name and that of its machine.
    let from = env::current_dir().and_then(|folder| folder.canonicalize()).ok().filter(|_| at().is_none());
    let mut by = env::var("FURB_SESSION").unwrap_or_default();
    if at().is_some() && !by.is_empty() {
      by = format!("{}@{}", env::var("FURB_NAME").unwrap_or(by), here());
    }
    let line = Line { key: key(), session: session.to_owned(), by, from, what };
    let (person, mut waits) = (line.by.is_empty(), Waits { asks: matches!(line.what, What::Ask { .. }), ..Waits::default() });
    let lasts = waits.asks || matches!(line.what, What::Run { .. });
    let to = |session: &str, what: What| Line { key: key(), session: session.to_owned(), what, ..line.clone() };
    let (began, mut last) = (Instant::now(), Instant::now());
    // What he pastes for a sign-in can be a key, also before it is asked for.
    let hidden = matches!(line.what, What::Login { .. }).then(Hidden::begins).flatten();
    // What a script gave comes only once, and the program of a sign-in begins anew with the next daemon. A person reads its new page first.
    let mut gave = Vec::new();
    loop {
      // When nobody hears it the link ends too.
      drop(self.mouth.say(&line));
      for text in &gave {
        drop(self.mouth.say(&to(&line.session, What::Types { of: line.key.clone(), text: String::clone(text) })));
      }
      let mut heard = false;
      loop {
        let come = self.comes.1.recv_timeout(TICK);
        heard |= matches!(come, Ok(Comes::Told(_)));
        let mut next = Vec::new();
        match come {
          Ok(Comes::Gone) => break,
          Ok(Comes::Typed(text)) if matches!(line.what, What::Login { .. }) => {
            if hidden.is_none() {
              gave.push(text.clone());
            } else if !text.is_empty() {
              tells(format!("It came, with {} signs", text.chars().count()));
            }
            next.push(to(&line.session, What::Types { of: line.key.clone(), text }));
          }
          Ok(Comes::Typed(text)) => next.extend(waits.typed(text.trim()).map(|(of, what)| to(&of, what))),
          Ok(Comes::Told(told)) => match told {
            Told::Given { key, value } if key == line.key => {
              rewrites("");
              return Ok(value);
            }
            Told::Refused { key, why, printed } if key == line.key => {
              rewrites("");
              print!("{printed}");
              return Err(Fault(why));
            }
            Told::Kept { key, row } if key == line.key => {
              if !lasts {
                return Ok(json!(row));
              }
              waits.row = row;
              next.push(to(&line.session, What::Open { after: None, most: 0 }));
            }
            Told::Signs { key, open, says, asks } if key == line.key => {
              if !open.is_empty() {
                tells(format!("{says}:\n\n  {open}\n"));
                // With no desktop here he opens it where he has one.
                drop(process::Command::new(if cfg!(target_os = "macos") { "open" } else { "xdg-open" }).arg(&open).stdout(Stdio::null()).stderr(Stdio::null()).status());
              } else if !says.is_empty() {
                tells(says);
              }
              if !asks.is_empty() {
                tells(format!("{asks}:"));
                self.types();
              }
            }
            Told::People(all) => waits.here = all.iter().any(|one| one.here),
            Told::State(state) => {
              next.extend(waits.stands(*state));
              waits.stuck.iter().filter(|(_, new)| self.told.insert(new.why.clone())).for_each(|(_, new)| tells(shell(&new.why)));
              if !waits.open.is_empty() && person && io::stdin().is_terminal() { self.types(); }
            }
            Told::Refused { key, .. } if waits.seen.contains(&key) => {}
            Told::Refused { why: text, .. } | Told::Notice(text) => tells(text),
            Told::Faults(all) => all.iter().filter(|one| self.told.insert(one.says.clone())).for_each(tells),
            _ => {}
          },
          Err(_) if matches!(line.what, What::Restart) && at().is_none() => {
            drop(takes(&self.place.home.lock(), TICK)?);
            self.mouth = joined(&self.place, &self.comes.0, Duration::ZERO)?;
            return Ok(Value::Null);
          }
          Err(_) if !heard => {
            tells(HANGS);
            heard = true;
          }
          Err(_) if self.types || waits.here => {}
          Err(_) => next.extend(waits.nobody(person)?.into_iter().map(|(of, what)| to(&of, what))),
        }
        waits.over()?;
        for line in next {
          drop(self.mouth.say(&line));
        }
        if lasts && waits.open.is_empty() && last.elapsed() >= TICK {
          last = Instant::now();
          rewrites(&format!("furb: {} s: {}", began.elapsed().as_secs(), waits.work()));
        }
      }
      // Another machine is out of reach for a while, as when one of the two slept, and its agents work on.
      self.mouth = joined(&self.place, &self.comes.0, at().map_or(Duration::ZERO, |_| VAIN))?;
      (waits.all, waits.open, waits.seen) = Default::default();
    }
  }
}

#[derive(Default)]
struct Waits {
  asks: bool,
  /// The row of its line. What began before has nothing to do with it.
  row: i64,
  here: bool,
  /// Its session, and how each stands that it waits for: one that was asked can ask another one, and that one a person.
  first: Option<String>,
  all: BTreeMap<String, State>,
  /// The questions to people, each with its session and whether furb itself asks since that agent cannot go on.
  open: Vec<(String, bool, Asked)>,
  seen: BTreeSet<String>,
  stuck: Option<(Instant, Stuck)>,
}

impl Waits {
  /// Takes how a session stands, tells what is new, and gives the lines that follow whom it asks. A name counts there as for who asks.
  fn stands(&mut self, state: State) -> Vec<Line> {
    let row = |name: &str| name.trim_start_matches(char::is_alphabetic).parse().unwrap_or(i64::MAX);
    let first = self.first.get_or_insert_with(|| state.stands.id.clone()).clone();
    self.all.insert(state.stands.id.clone(), state);
    let (mut behind, mut at) = (vec![(first.clone(), 0.0)], 0);
    let (mut asks, mut next, mut stuck) = (Vec::new(), Vec::new(), None);
    while let Some((id, since)) = behind.get(at).cloned() {
      at += 1;
      let Some(state) = self.all.get(&id) else { continue };
      let by = |name: &str| state.runs.iter().find(|run| run.name == name).map_or("", |run| run.by.as_str());
      let ours = |name: &str, at: f64| if id == first { row(by(name)).min(row(name)) >= self.row } else { at >= since };
      let own = |name: &str| by(name) == "reply";
      let whole = self.asks || id != first;
      asks.extend(state.asks.iter().filter(|one| ours(&one.name, one.at) && (whole || !own(&one.name))).map(|one| (id.clone(), own(&one.name), one.clone())));
      let halted = (state.stands.does == Does::Halted).then(|| Stuck { why: state.stands.why.clone(), until: None, turn: false });
      stuck = stuck.or_else(|| state.runs.iter().find_map(|run| run.stuck.clone()).filter(|_| whole).or(halted));
      for run in state.runs.iter().filter(|run| run.name.starts_with("ask") && !run.to.is_empty() && !run.to.starts_with('@') && ours(&run.name, run.since)) {
        let key = format!("{id} {}", run.name);
        if self.seen.insert(key.clone()) {
          next.push(Line { key: key.clone(), session: run.to.clone(), by: id.clone(), from: None, what: What::Open { after: None, most: 0 } });
        }
        let new: Vec<_> = self.all.iter().filter(|(id, one)| one.owes.contains(&key) && behind.iter().all(|(known, _)| known != *id)).map(|(id, _)| (id.clone(), run.since)).collect();
        behind.extend(new);
      }
    }
    self.open.retain(|(of, _, one)| asks.iter().any(|(id, _, open)| id == of && open.name == one.name));
    for (id, own, one) in asks {
      if self.seen.insert(format!("{id} {}", one.name)) {
        let labels: Vec<String> = (1..).zip(options(&one.form)).map(|(at, (label, _))| format!("\n  {at} {label}")).collect();
        tells(format!("{} asks: {}{}", self.all.get(&id).map_or("", |state| &state.stands.name), one.text, labels.concat()));
        self.open.push((id, own, one));
      }
    }
    let since = self.stuck.take().map_or_else(Instant::now, |(since, _)| since);
    self.stuck = stuck.map(|stuck| (since, stuck));
    next
  }

  fn work(&self) -> String {
    let what = |State { stands, runs, .. }: &State| match runs.iter().rfind(|run| run.name.starts_with("bash") || run.name.starts_with("ask") && !run.to.is_empty()) {
      _ if stands.does == Does::Opens => format!("wakes up, {}", stands.why),
      Some(run) if run.to.is_empty() => format!("runs {}", run.text.lines().next().unwrap_or_default()),
      Some(run) => format!("waits for {}", run.to),
      None => "works".to_owned(),
    };
    let all: Vec<_> = self.all.values().filter(|one| one.stands.does != Does::Rests).map(|one| format!("{} {}", one.stands.name, what(one))).collect();
    if all.is_empty() { "the agent wakes up".to_owned() } else { all.join(", ") }
  }

  fn over(&self) -> Result<()> {
    let Some((since, Stuck { why, until, turn: false })) = &self.stuck else { return Ok(()) };
    // Only a person can end what begins with a command.
    let most = if why.starts_with('/') && !self.here && !io::stdin().is_terminal() { TICK } else { VAIN };
    if since.elapsed() > most || until.is_some_and(|until| until > now() + VAIN.as_secs_f64()) { Err(stays(&format!("no model answers: {}", shell(why)))) } else { Ok(()) }
  }

  /// What the agent reads when no person can answer it. With nothing left that it could do by itself the ask fails.
  fn nobody(&mut self, person: bool) -> Result<Vec<(String, What)>> {
    mem::take(&mut self.open).into_iter().map(|(of, own, one)| if own || !person { Err(stays(&format!("nobody is there to answer: {}", one.text))) } else { Ok((of, What::Answer { name: one.name, value: Value::Null, refused: NOBODY.to_owned() })) }).collect()
  }

  /// The answer that a person typed to the oldest question. An empty line leaves it to the agent.
  fn typed(&mut self, text: &str) -> Option<(String, What)> {
    let value = answers(&self.open.first()?.2.form, text);
    if value.is_none() && !text.is_empty() {
      tells("that is no answer to it");
      return None;
    }
    let refused = if value.is_none() { "He leaves it to you" } else { "" }.to_owned();
    let (of, _, one) = self.open.remove(0);
    Some((of, What::Answer { name: one.name, value: value.unwrap_or_default(), refused }))
  }
}

/// A reason with what a shell can do, in place of the command of the window.
fn shell(why: &str) -> String {
  let Some((does, why)) = why.strip_prefix('/').and_then(|why| why.split_once(". ")) else { return why.to_owned() };
  let how = if does.starts_with("login") { "Type `furb " } else { "Open furb and type `/" };
  if does == "model" { format!("{why}. Name one by `furb begin NAME --model MODEL`") } else { format!("{why}. {how}{does}`") }
}

fn stays(why: &str) -> Fault { Fault(format!("{why}\nWhat you asked stays with the session, and `furb log` tells what comes of it")) }

fn options(form: &Value) -> impl Iterator<Item = (&str, &Value)> {
  form["options"].as_array().into_iter().flatten().filter_map(|one| Some((one.get("label")?.as_str()?, one.get("value")?)))
}

/// What somebody typed as the value that a question wants. An option goes by its number or by its words.
fn answers(form: &Value, text: &str) -> Option<Value> {
  let one = |text: &str| {
    let found = (1..).zip(options(form)).find(|(at, (label, _))| *label == text || text == at.to_string());
    found.map(|(_, (_, value))| value.clone()).or_else(|| form.get("free").is_some().then(|| json!(text)))
  };
  match form["kind"].as_str()? {
    _ if text.is_empty() => None,
    "text" => Some(json!(text)),
    "yes" => ["no", "n", "yes", "y"].iter().position(|word| *word == text).map(|at| json!(at > 1)),
    "one" => one(text),
    "many" => text.split(',').map(|text| one(text.trim())).collect(),
    _ => serde_json::from_str(text).ok(),
  }
}
