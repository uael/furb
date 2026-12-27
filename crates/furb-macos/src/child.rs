//! child: the window itself, which is a `furb page` beside this program. Both say lines of JSON, by the form at the top of `crates/furb/src/page.rs`.
use serde::Deserialize;
use serde_json::Value;
use std::{env, io::{BufRead as _, BufReader, Read as _, Write as _}, path::Path, process::{Command, Stdio}, sync::mpsc::{self, Sender}, thread};

pub(crate) const BOLD: u16 = 1;
pub(crate) const DIMMED: u16 = 2;
pub(crate) const ITALIC: u16 = 4;
pub(crate) const UNDER: u16 = 8;
pub(crate) const STRIKE: u16 = 16;
pub(crate) const REVERSE: u16 = 32;
pub(crate) const CARET: u16 = 64;
pub(crate) const LARGE: u16 = 1 << 15;

#[derive(Default, Deserialize)]
pub(crate) struct Page {
  /// A later one lies over those before it.
  pub(crate) rows: Vec<Row>,
  /// Where the talk stands: its first row, how many it has and how wide it is. Then how many rows it went down since the page before.
  #[serde(default)]
  pub(crate) feed: [f64; 4],
}

/// One row: new, or the one with the number `was` of the page before.
#[derive(Default, Deserialize)]
#[serde(default)]
pub(crate) struct Row {
  pub(crate) y: isize,
  pub(crate) x: usize,
  pub(crate) was: Option<usize>,
  pub(crate) runs: Vec<Run>,
  /// It is one of the talk, of which some come too that stand above and below it.
  pub(crate) feed: bool,
}

/// Signs beside each other with one look, each `wide`, or with none of it as wide as the letters of words are. A gap has no text.
#[derive(Clone, Default, Deserialize)]
#[serde(default)]
pub(crate) struct Run {
  pub(crate) text: String,
  pub(crate) wide: usize,
  pub(crate) ink: u32,
  pub(crate) paper: u32,
  pub(crate) marks: u16,
  /// Which place of a press in its row it is. 0 where a press does nothing.
  pub(crate) on: usize,
  /// Its text is one sign of several characters. In any other run each character is a sign.
  pub(crate) one: bool,
}

impl Run {
  pub(crate) fn cut(&self) -> impl Iterator<Item = &str> { self.text.split_inclusive(|_| !self.one) }
  /// Whether these are letters of words, and no code or signs.
  pub(crate) fn reads(&self) -> bool { self.wide == 0 }
}

#[derive(Default, Deserialize)]
#[serde(default)]
struct Line {
  form: Option<u32>,
  page: Option<Page>,
  act: Option<Value>,
}

pub(crate) enum Says {
  /// It begins, also anew in a newer furb, and waits for the room.
  Begins,
  Shows(Page),
  Does(Value),
  /// It is over, for this reason, or since he closed it.
  Ended(String),
}

/// The form of its lines that this app knows.
const FORM: u32 = 1;
const OLDER: &str = "Your furb and this app are not of one age, since one of both was replaced. Quit furb and open it again.";

pub(crate) struct Child(Option<Sender<String>>);

impl Child {
  /// Begins it, and gives what it says to `hears`, on a thread of its own.
  pub(crate) fn begin(program: &Path, session: &str, hears: impl Fn(Says) + Send + 'static) -> Self {
    let (to, lines) = mpsc::channel::<String>();
    let mut command = Command::new(program);
    command.arg("page").args(Some(session).filter(|name| !name.is_empty())).current_dir(env::home_dir().unwrap_or_else(|| "/".into()));
    let spawned = command.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn();
    let place = program.display().to_string();
    thread::spawn(move || {
      let mut child = match spawned {
        Ok(child) => child,
        Err(why) => return hears(Says::Ended(format!("furb does not begin. {place}: {why}"))),
      };
      if let Some(mut stdin) = child.stdin.take() {
        // It alone writes, so a window that reads nothing for a while holds up no key.
        thread::spawn(move || lines.into_iter().take_while(|line| writeln!(stdin, "{line}").is_ok()).for_each(drop));
      }
      for line in child.stdout.take().into_iter().flat_map(|out| BufReader::new(out).lines()).map_while(Result::ok) {
        // A word of a newer furb that this one does not know says nothing here.
        let Line { form, page, act } = serde_json::from_str(&line).unwrap_or_default();
        form.map(|form| if form == FORM { Says::Begins } else { Says::Ended(OLDER.to_owned()) }).into_iter().chain(page.map(Says::Shows)).chain(act.map(Says::Does)).for_each(&hears);
      }
      let mut why = String::new();
      let read = child.stderr.take().map_or(Ok(0), |mut from| from.read_to_string(&mut why));
      let done = child.wait().is_ok_and(|end| end.success()) && read.is_ok();
      hears(Says::Ended(if done { String::new() } else if why.trim().is_empty() { "furb ended and said no reason.".to_owned() } else { why.trim().to_owned() }));
    });
    Self(Some(to))
  }

  /// One that ended says so by itself, so what no longer reaches it is dropped here.
  pub(crate) fn says(&self, line: &Value) { if let Some(to) = &self.0 { to.send(line.to_string()).unwrap_or_default() } }

  /// Asks it to keep what he wrote and to end, which it then says.
  pub(crate) fn closes(&mut self) { self.0 = None }
}
