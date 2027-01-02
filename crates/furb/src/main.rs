//! The commands of furb. `furb --help` tells them.
#![expect(clippy::print_stdout, reason = "a command tells who gave it what came of it")]

use clap::{Args, Parser, Subcommand};
use furb_machine::{At as _, Fault, Result, above, job, waited};
use furb_protocol::{Did, Does, Home, Page, Place, Stands, What, at, hangs, join};
use serde_json::{Value, json};
mod git;
mod link;
mod page;
use link::{Link, tells};
use std::{env, ffi::OsString, fmt::Display, fs, io::{self, BufRead as _, BufReader, IsTerminal as _, Read as _, Write as _}, os::unix::process::CommandExt as _, path::{self, Path, PathBuf}, process, sync::mpsc, thread};

/// A coding agent that replies in Python.
#[derive(Parser)]
// Other programs name the way back to the last session so, and `furb` alone is that way.
#[command(version = Place::program().ok().and_then(|own| Place::above(&own)).map_or_else(|| env!("CARGO_PKG_VERSION").to_owned(), |root| Place::version(&root)), disable_help_subcommand = true, arg = clap::arg!(-c --resume).alias("continue").hide(true))]
struct Furb {
  /// The session to open, by name or ID. Without one, furb opens the last session of this folder or starts a new one.
  name: Option<String>,
  /// Run this on another machine over SSH, by a name that `ssh` knows, where furb is installed. Folders are those there, from your home.
  #[arg(long, value_name = "MACHINE", global = true)]
  at: Option<String>,
  /// Where furb keeps your sessions and settings, instead of `FURB_HOME`.
  #[arg(long, value_name = "FOLDER", global = true)]
  home: Option<PathBuf>,
  #[command(subcommand)]
  command: Option<Command>,
}

/// Which sessions a command means.
#[derive(Args)]
struct Those {
  /// The sessions, by name or ID.
  names: Vec<String>,
  /// All open sessions of the project in this folder.
  #[arg(long, value_name = "FOLDER")]
  project: Option<PathBuf>,
}

#[derive(Subcommand)]
enum Command {
  /// Start a session without opening the window, and print its name and ID.
  Begin {
    /// A name for the session. If the project already has it, furb adds a number.
    #[arg(default_value = "")]
    name: String,
    /// The folder to work in.
    #[arg(long = "in", value_name = "FOLDER", default_value = ".")]
    folder: PathBuf,
    /// Work outside of any project, in an empty folder of its own.
    #[arg(long, conflicts_with = "folder")]
    no_folder: bool,
    /// The model and its effort, such as opus/high.
    #[arg(long, default_value = "")]
    model: String,
    /// A file with the first message, or - for stdin.
    #[arg(long, value_name = "FILE")]
    words: Option<PathBuf>,
    /// Start it paused. Messages wait until `furb resume`.
    #[arg(long)]
    paused: bool,
  },
  /// Send a message to a session, without waiting for an answer.
  Say {
    /// The session, by name or ID.
    name: String,
    /// The message, or - for stdin.
    words: Vec<String>,
  },
  /// Ask a session something, and print the answer.
  Ask {
    /// The session, by name or ID.
    name: String,
    /// The question, or - for stdin.
    words: Vec<String>,
    /// The type of the answer, written as in Python, such as `list[str]`.
    #[arg(long = "type", default_value = "str")]
    kind: String,
  },
  /// Run Python in a session without asking the model, and print its output.
  Run {
    /// The session, by name or ID.
    name: String,
    /// The code, or - for stdin.
    code: Vec<String>,
  },
  /// Pause sessions. Running commands finish, and nothing new starts.
  Pause(Those),
  /// Resume paused sessions.
  Resume(Those),
  /// End sessions. A new message opens one again.
  End(Those),
  /// List the open sessions.
  Sessions {
    /// Only those of the project in this folder.
    #[arg(long = "in", value_name = "FOLDER")]
    folder: Option<PathBuf>,
    /// Include sessions that ended.
    #[arg(long)]
    all: bool,
    /// Print JSON.
    #[arg(long)]
    json: bool,
  },
  /// Print the history of a session.
  Log {
    /// The session, by name or ID.
    name: String,
    /// How many of the latest rows to print. If there are earlier ones, stderr says so.
    #[arg(long, default_value_t = 200)]
    last: usize,
    /// Only what failed. `--last` then counts failures.
    #[arg(long)]
    faults: bool,
    /// Print JSON, one object per line.
    #[arg(long)]
    json: bool,
  },
  /// Sign in to a model provider, for all your sessions.
  Login {
    #[arg(help = "codex for your ChatGPT plan, anthropic, openrouter, a service that a kit adds, or any other by its name")]
    service: String,
    /// A name for this account, if you have several.
    #[arg(default_value = "")]
    name: String,
  },
  /// Bring the newest furb and its official kits. Running work continues.
  Update,
  /// Stop furb's background process. Your next command starts the newest version, and running work continues.
  Restart,
  /// Find out why furb or a session doesn't start, and fix what it can.
  Repair,
  /// Connect another program to furb, by lines of JSON on stdin and stdout. `furb --at` runs this on the other machine.
  Link,
  /// Show a window in another program, which draws its pages and says what the person does. The head of `src/page.rs` has its lines.
  #[command(hide = true)]
  Page {
    /// The session, by its name or its id.
    #[arg(default_value = "")]
    name: String,
  },
  /// Speak with the git or a port of another machine, for the daemon and for a kit.
  #[command(hide = true)]
  Carries { to: String, words: String },
  /// Serve all sessions of this person. Each other command begins it when none serves.
  #[command(hide = true)]
  Serve,
  /// Keep one command to its limits, for the daemon.
  #[command(hide = true)]
  Keep {
    /// The folder of the job.
    folder: PathBuf,
  },
}

impl Link {
  /// The open sessions of the project of a folder, or of all with none.
  fn sessions(&mut self, folder: Option<PathBuf>) -> Result<Vec<Stands>> {
    Ok(serde_json::from_value(self.asks("", What::Sessions { folder, ended: false })?)?)
  }

  fn each(&mut self, Those { mut names, project }: Those, what: &What) -> Result<()> {
    if let Some(folder) = project {
      names.extend(self.sessions(Some(whole(&folder)?))?.into_iter().map(|one| one.id));
    }
    if names.is_empty() {
      return Err(Fault("name a session, or use --project FOLDER for all of a project. `furb` opens the last session here, and `furb sessions` lists all".to_owned()));
    }
    names.iter().try_for_each(|name| self.asks(name, what.clone()).map(drop))
  }
}

fn run(code: &str) -> What { What::Run { code: code.to_owned(), did: String::new(), stays: false } }

/// `/update` of the window, behind the version there.
const UPDATE: &str = "try: update\nexcept NameError: raise Refused('the kit store, which brings it, is off. Turn it on in /kits')\nprint('You have', await bash('furb --version'))\nprint(await update('furb'))";

fn whole(folder: &Path) -> Result<PathBuf> { if at().is_some() { Ok(folder.to_owned()) } else { fs::canonicalize(folder).at(folder) } }

/// Is a face for somebody whose furb runs elsewhere, until he or the daemon ends it.
#[expect(clippy::exit, reason = "a git elsewhere has all, and the daemon goes on saying what no one reads")]
fn passes() -> Result<()> {
  let (place, linked) = (Place::found()?, hangs());
  let ((mut mouth, mut ears), (busy, carries)) = (join(&place, true)?, mpsc::channel());
  drop(linked);
  let hears = thread::spawn(move || {
    let (mut from, mut first) = (BufReader::new(io::stdin()), String::new());
    from.read_line(&mut first)?;
    if let Some(words) = git::asked(&first).filter(|_| at().is_none()) && busy.send(()).is_ok() {
      git::serves(&words, from);
      process::exit(0);
    }
    mouth.passes(first.as_bytes().chain(from)).and_then(|_| mouth.rests())
  });
  while let Some(line) = ears.line() {
    says(line.trim_end());
  }
  // What it carries needs no daemon, so it goes on while a newer furb takes over, and ends this process by itself.
  if carries.try_recv().is_ok() {
    drop(hears.join());
  }
  Some(ears.ends()).filter(|why| !why.is_empty()).map_or(Ok(()), |why| Err(Fault(format!("the link is lost: {why}"))))
}

/// The words of a command, with all of stdin in the place of a dash at their end.
fn words(words: &[String]) -> Result<String> {
  let own = words.strip_suffix(&["-".to_owned()]);
  if own.is_some() || words.is_empty() && !io::stdin().is_terminal() {
    let text = io::read_to_string(io::stdin())?;
    return Ok(own.filter(|own| !own.is_empty()).map_or_else(|| text.clone(), |own| format!("{}\n{text}", own.join(" "))));
  }
  if words.is_empty() { Err(Fault("there is no text. Write it after the name, or - for stdin".to_owned())) } else { Ok(words.join(" ")) }
}

fn main() {
  // A word that nobody reads any more, as behind `| head`, is no fault.
  if let Err(why) = does(Furb::parse()) {
    tells(why);
    process::exit(1);
  }
}

fn does(furb: Furb) -> Result<()> {
  // From here on both stand in the environment, so a window that begins anew keeps them.
  let home = furb.home.map(|folder| path::absolute(&folder).at(&folder)).transpose()?;
  // Only one that begins so has the turn of an app. Its number stays through that, and what it starts has another.
  let first = cfg!(target_os = "macos") && matches!(furb.command, None | Some(Command::Page { .. } | Command::Serve));
  // It says itself that it is no part of what begins it, which can be a window of an older furb.
  let serves = matches!(furb.command, Some(Command::Serve)).then(Home::found).transpose()?.map(|home| home.0.into());
  let mut named = vec![("FURB_HOME", home.map(PathBuf::into_os_string)), ("FURB_AT", furb.at.map(OsString::from)), ("FURB_FIRST", first.then(|| process::id().to_string().into())), ("FURB_JOB", serves)];
  named.retain(|(name, value)| value.is_some() && env::var_os(name) != *value);
  if !named.is_empty() {
    let program = Place::program()?;
    return Err(Fault::at(&program)(waited(&program).args(env::args_os().skip(1)).envs(named.into_iter().filter_map(|(name, value)| Some((name, value?)))).exec()));
  }
  if let (Some(name), Some(_)) = (&furb.name, &furb.command) {
    return Err(Fault(format!("{name} is not a command. A session comes after the command, as in `furb say {name} Hello`")));
  }
  let Some(command) = furb.command else { return furb_tui::open(&Place::found()?, furb.name.as_deref().unwrap_or_default()) };
  match command {
    Command::Link => passes()?,
    Command::Carries { to, words } => git::carries(&to, &words)?,
    Command::Serve => furb_daemon::serve(Place::found()?)?,
    Command::Page { name } => page::open(&Place::found()?, name)?,
    Command::Repair => {
      for line in furb_daemon::repair(Place::found()?)? {
        says(line);
      }
      says(format!("furb is running, with {} open sessions", Link::new()?.sessions(None)?.len()));
    }
    Command::Keep { folder } => job::keep(&folder).at(&folder)?,
    Command::Begin { name, folder, no_folder, model, words: file, paused } => {
      let mut link = Link::new()?;
      let first = file.map(|file| if *file == *"-" { words(&["-".to_owned()]) } else { fs::read_to_string(&file).at(&file) }).transpose()?;
      let one: Stands = serde_json::from_value(link.asks("", What::Begin { folder: if no_folder { PathBuf::new() } else { whole(&folder)? }, name, model, copy: None, origin: None, tree: false })?)?;
      if paused {
        link.asks(&one.id, run("pause()"))?;
      }
      if let Some(text) = first {
        link.asks(&one.id, What::Say { text, about: String::new(), apart: false })?;
      }
      says(format!("{} {}", one.name, one.id));
    }
    Command::Say { name, words: said } => drop(Link::new()?.asks(&name, What::Say { text: words(&said)?, about: String::new(), apart: false })?),
    Command::Ask { name, words: said, kind } => says(plain(&Link::new()?.asks(&name, What::Ask { text: words(&said)?, kind })?)),
    Command::Run { name, code } => print!("{}", Link::new()?.asks(&name, run(&words(&code)?))?.as_str().unwrap_or_default()),
    Command::Pause(those) => Link::new()?.each(those, &run("pause()"))?,
    Command::Resume(those) => Link::new()?.each(those, &run("if '' in held: resume()"))?,
    Command::End(those) => Link::new()?.each(those, &What::End { through: format!("`furb end` in {}, through {}", env::current_dir().unwrap_or_default().display(), above()) })?,
    Command::Sessions { folder, all, json } => {
      let got = Link::new()?.asks("", What::Sessions { folder: folder.as_deref().map(whole).transpose()?, ended: all })?;
      if json {
        says(got);
      } else {
        table(serde_json::from_value(got)?);
      }
    }
    Command::Log { name, last, faults, json } => {
      let (mut link, mut before, mut rows) = (Link::new()?, i64::MAX, Vec::new());
      let whole = loop {
        let page: Page = serde_json::from_value(link.asks(&name, What::Past { before, most: last, until: None })?)?;
        // A page ends before 1 MB, so more than that comes page by page, back to the first row.
        before = page.rows.first().map_or(0, |row| row.row);
        rows.splice(0..0, page.rows.into_iter().filter(|row| !faults || failed(&row.did)));
        if page.first || rows.len() >= last {
          break page.first;
        }
      };
      let shown = rows.split_off(rows.len().saturating_sub(last));
      if let (Some(first), Some(end)) = (shown.first(), shown.last()) && !(whole && rows.is_empty()) {
        tells(format!("the rows before {} are left out. `--last {}` prints them too", first.row, end.row));
      }
      for row in shown {
        says(if json { serde_json::to_string(&row)? } else { format!("{:>6} {}", row.row, told(&row.did)) });
      }
    }
    Command::Login { service, name } => says(Link::new()?.asks("", What::Login { service, name })?.as_str().unwrap_or_default()),
    Command::Update => {
      tells("looking for a newer furb and kits. Running work continues");
      let mut link = Link::new()?;
      let own: Stands = serde_json::from_value(link.asks("", What::Begin { folder: PathBuf::new(), name: "update".to_owned(), model: String::new(), copy: None, origin: None, tree: false })?)?;
      let got = link.asks(&own.id, run(UPDATE));
      link.asks(&own.id, What::End { through: String::new() })?;
      // With no Python above it.
      let got = got.map_err(|Fault(why)| Fault(format!("{}\nWhat isn't updated works as before", why.split_once("furb.Refused: ").map_or(&*why, |(_, why)| why).trim_end())))?;
      print!("{}", got.as_str().unwrap_or_default());
    }
    Command::Restart => drop(Link::new()?.asks("", What::Restart)?),
  }
  Ok(())
}

/// Writes a line for who asked. Once nobody reads any more, as behind `head`, furb ends without a word.
#[expect(clippy::exit, reason = "nobody is there who could hear more")]
fn says(line: impl Display) {
  if writeln!(io::stdout(), "{line}").is_err() {
    process::exit(0);
  }
}

/// Whether a call or a program failed there. What was stopped ended by somebody's word, and not by a fault.
fn failed(did: &Did) -> bool {
  match did {
    Did::Ended { fails, stopped, .. } => *fails && stopped.is_empty(),
    Did::Told { name, fault, .. } => fault.is_some() || name == "fault",
    _ => false,
  }
}

/// A value as text, and one that is a text already without its quotes.
fn plain(value: &Value) -> String { value.as_str().map_or_else(|| value.to_string(), str::to_owned) }

/// A part of a row behind the words that lead to it, or nothing where the row has none.
fn part(leads: &str, text: &str) -> String { if text.is_empty() { String::new() } else { format!("{leads}{text}") } }

fn told(did: &Did) -> String {
  match did {
    Did::Said { who, to, about, text, ask } => format!("{who}{}{}{}: {text}", part(" to ", to), part(" about ", about), part(" asks as ", ask)),
    Did::Call { name, by, line, words, .. } => format!("{by}{} began {name}: {}", line.map_or_default(|line| format!(":{line}")), words.iter().map(plain).collect::<Vec<_>>().join(" | ")),
    Did::Wrote { name, text } => format!("{name} wrote\n{}", text.trim_end()),
    Did::Told { name, text, .. } => format!("{name} told\n{}", text.trim_end()),
    Did::Ended { name, error, stopped, value, code, .. } => {
      let gave = if value.is_null() && !error.is_empty() { String::new() } else { plain(value) };
      let exit = code.filter(|code| *code != 0).map_or_default(|code| format!(", exit {code}"));
      format!("{name} {}{exit}: {error}{}{}{gave}", if failed(did) { "failed" } else { "ended" }, part(", by ", stopped), if error.is_empty() || gave.is_empty() { "" } else { "\n" })
    }
    Did::Cut { text, .. } => format!("it began anew: {text}"),
    Did::Back { to } => format!("it went back to before {to}"),
  }
}

fn table(mut all: Vec<Stands>) {
  all.sort_by_key(|one| one.does != Does::Asks);
  let rows: Vec<[String; 4]> = all.into_iter().map(|one| {
    let why = if one.does == Does::Asks { one.question.chars().take(120).collect() } else { one.why };
    // A reply that nobody answers yet is work that waits.
    let does = json!(if one.does == Does::Works && !why.is_empty() { Does::Waits } else { one.does });
    let words: Vec<_> = why.split_whitespace().collect();
    let does = [does.as_str().unwrap_or_default(), &words.join(" ")].join(": ");
    [one.name, does.trim_end_matches(": ").to_owned(), one.model, one.folder.display().to_string()]
  }).collect();
  let wide = |at: usize| rows.iter().filter_map(|row| row.get(at)).map(|text| text.chars().count()).max().unwrap_or(0);
  let (a, b, c) = (wide(0), wide(1), wide(2));
  for [name, does, model, folder] in &rows {
    says(format!("{name:a$}  {does:b$}  {model:c$}  {folder}"));
  }
}
