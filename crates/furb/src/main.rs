//! The commands of furb. `furb --help` tells them.
#![expect(clippy::print_stdout, reason = "a command tells who gave it what came of it")]

use clap::{Args, Parser, Subcommand};
use furb_machine::{At as _, Fault, Result, job};
use furb_protocol::{Did, Does, Page, Place, Stands, What, at, join};
use serde_json::{Value, json};
mod link;
mod page;
use link::{Link, tells};
use std::{env, ffi::OsString, fmt::Display, fs, io::{self, IsTerminal as _, Write as _}, os::unix::process::CommandExt as _, path::{self, Path, PathBuf}, process, thread};

/// furb: an agent whose every reply is a program that runs at once.
#[derive(Parser)]
// Other programs name the way back to the last session so, and `furb` alone is that way.
#[command(version, disable_help_subcommand = true, arg = clap::arg!(-c --resume).alias("continue").hide(true))]
struct Furb {
  /// The session that the window opens, by its name or its id. With none it is the last one of this folder, or a new one.
  name: Option<String>,
  /// Do it on another machine, as `ssh` names it. furb has to stand there too. A folder is one of that machine, from the home of the person there.
  #[arg(long, value_name = "MACHINE", global = true)]
  at: Option<String>,
  /// The folder in which furb keeps all of you, in the place of `FURB_HOME`.
  #[arg(long, value_name = "FOLDER", global = true)]
  home: Option<PathBuf>,
  #[command(subcommand)]
  command: Option<Command>,
}

/// Which sessions a command means.
#[derive(Args)]
struct Those {
  /// Their names or ids.
  names: Vec<String>,
  /// All that are open in the project of this folder.
  #[arg(long, value_name = "FOLDER")]
  project: Option<PathBuf>,
}

#[derive(Subcommand)]
enum Command {
  /// Begin a session with no window, and tell its name.
  Begin {
    /// Its name. One that the project has already gets a number.
    #[arg(default_value = "")]
    name: String,
    /// The folder in which it works.
    #[arg(long = "in", value_name = "FOLDER", default_value = ".")]
    folder: PathBuf,
    /// Give it no folder, but a place of its own for its files.
    #[arg(long, conflicts_with = "folder")]
    no_folder: bool,
    /// Its model with its effort, as opus/high.
    #[arg(long, default_value = "")]
    model: String,
    /// A file with the first words to it, or - for stdin.
    #[arg(long, value_name = "FILE")]
    words: Option<PathBuf>,
    /// Pause it from its birth. The words wait until `furb resume`.
    #[arg(long)]
    paused: bool,
  },
  /// Say something to a session. It returns once the session has it.
  Say {
    /// Its name or id.
    name: String,
    /// The words, or - for stdin.
    words: Vec<String>,
  },
  /// Ask a session, and print its answer.
  Ask {
    /// Its name or id.
    name: String,
    /// The question, or - for stdin.
    words: Vec<String>,
    /// The type of the answer, as Python writes it.
    #[arg(long = "type", default_value = "str")]
    kind: String,
  },
  /// Run a program in a session with no model between, and print what it printed.
  Run {
    /// Its name or id.
    name: String,
    /// The program, or - for stdin.
    code: Vec<String>,
  },
  /// Pause sessions: what runs may end, and nothing new begins.
  Pause(Those),
  /// Let sessions go on.
  Resume(Those),
  /// End sessions. A word to one opens it again.
  End(Those),
  /// List the sessions.
  Sessions {
    /// Those of the project of this folder alone.
    #[arg(long = "in", value_name = "FOLDER")]
    folder: Option<PathBuf>,
    /// Those that ended too.
    #[arg(long)]
    all: bool,
    /// As JSON.
    #[arg(long)]
    json: bool,
  },
  /// Print the past of a session.
  Log {
    /// Its name or id.
    name: String,
    /// How many rows, the last ones. A line on stderr says when others stand before them.
    #[arg(long, default_value_t = 200)]
    last: usize,
    /// Only the rows that failed: a call, or a program. `--last` counts those.
    #[arg(long)]
    faults: bool,
    /// As JSON, one row in each line.
    #[arg(long)]
    json: bool,
  },
  /// Sign in at a provider of models. Each session has them from then on.
  Login {
    /// codex for `ChatGPT`, openrouter, one that a kit brings, or any other service.
    service: String,
    /// The account, when there are several.
    #[arg(default_value = "")]
    name: String,
  },
  /// End the daemon. The next command begins the newest one, and what runs goes on.
  Restart,
  /// Repair what keeps furb or a session from starting, and tell what was wrong.
  Repair,
  /// Pass on what a face says by stdin and what it hears by stdout. `furb --at` runs this on the other machine.
  Link,
  /// Show a window in another program, which draws its pages and says what the person does. The head of `src/page.rs` has its lines.
  #[command(hide = true)]
  Page {
    /// The session, by its name or its id.
    #[arg(default_value = "")]
    name: String,
  },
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

  /// Says the same to each session that a command means.
  fn each(&mut self, Those { mut names, project }: Those, what: &What) -> Result<()> {
    if let Some(folder) = project {
      names.extend(self.sessions(Some(whole(&folder)?))?.into_iter().map(|one| one.id));
    }
    if names.is_empty() {
      return Err(Fault("name a session, or all of a project by --project FOLDER. `furb` opens the last session here, and `furb sessions` lists all".to_owned()));
    }
    names.iter().try_for_each(|name| self.asks(name, what.clone()).map(drop))
  }
}

fn run(code: &str) -> What { What::Run { code: code.to_owned(), did: String::new(), stays: false } }

fn whole(folder: &Path) -> Result<PathBuf> { if at().is_some() { Ok(folder.to_owned()) } else { fs::canonicalize(folder).at(folder) } }

/// Is a face for somebody whose furb runs elsewhere, until he or the daemon ends it.
fn passes() -> Result<()> {
  let place = Place::found()?;
  let (mut mouth, mut ears) = join(&place.home, &place.program)?;
  thread::spawn(move || {
    let mut said = io::stdin().lines();
    while said.next().is_some_and(|line| line.is_ok_and(|line| mouth.text(&line).is_ok())) {}
    mouth.rests()
  });
  while let Some(line) = ears.line()? {
    says(line.trim_end());
  }
  Ok(())
}

/// The words of a command, with all of stdin in the place of a dash at their end.
fn words(words: &[String]) -> Result<String> {
  let own = words.strip_suffix(&["-".to_owned()]);
  if own.is_some() || words.is_empty() && !io::stdin().is_terminal() {
    let text = io::read_to_string(io::stdin())?;
    return Ok(own.filter(|own| !own.is_empty()).map_or_else(|| text.clone(), |own| format!("{}\n{text}", own.join(" "))));
  }
  if words.is_empty() { Err(Fault("the words are missing".to_owned())) } else { Ok(words.join(" ")) }
}

fn main() {
  // A word that nobody reads any more, as behind `| head`, is no fault.
  if let Err(why) = does(Furb::parse()) {
    tells(why);
    // A script reads by this code that it failed.
    process::exit(1);
  }
}

fn does(furb: Furb) -> Result<()> {
  // From here on both stand in the environment, so a window that begins anew keeps them.
  let home = furb.home.map(|folder| path::absolute(&folder).at(&folder)).transpose()?;
  let mut named = vec![("FURB_HOME", home.map(PathBuf::into_os_string)), ("FURB_AT", furb.at.map(OsString::from))];
  named.retain(|(name, value)| value.is_some() && env::var_os(name) != *value);
  if !named.is_empty() {
    let program = Place::program()?;
    return Err(Fault::at(&program)(process::Command::new(&program).args(env::args_os().skip(1)).envs(named.into_iter().filter_map(|(name, value)| Some((name, value?)))).exec()));
  }
  if let (Some(name), Some(_)) = (&furb.name, &furb.command) {
    return Err(Fault(format!("{name} is no command. The session stands behind it, as in `furb say {name} Hello`")));
  }
  let Some(command) = furb.command else { return furb_tui::open(&Place::found()?, furb.name.as_deref().unwrap_or_default()) };
  match command {
    Command::Link => passes()?,
    Command::Serve => furb_daemon::serve(Place::found()?)?,
    Command::Page { name } => page::open(&Place::found()?, name)?,
    Command::Repair => {
      for line in furb_daemon::repair(Place::found()?)? {
        says(line);
      }
      says(format!("furb serves {} sessions", Link::new()?.sessions(None)?.len()));
    }
    Command::Keep { folder } => job::keep(&folder).at(&folder)?,
    Command::Begin { name, folder, no_folder, model, words: file, paused } => {
      let mut link = Link::new()?;
      let first = file.map(|file| if file.as_os_str() == "-" { words(&["-".to_owned()]) } else { fs::read_to_string(&file).at(&file) }).transpose()?;
      let one: Stands = serde_json::from_value(link.asks("", What::Begin { folder: if no_folder { PathBuf::new() } else { whole(&folder)? }, name, model, copy: None })?)?;
      if paused {
        link.asks(&one.id, run("pause()"))?;
      }
      if let Some(text) = first {
        link.asks(&one.id, What::Say { text, about: String::new() })?;
      }
      says(format!("{} {}", one.name, one.id));
    }
    Command::Say { name, words: said } => drop(Link::new()?.asks(&name, What::Say { text: words(&said)?, about: String::new() })?),
    Command::Ask { name, words: said, kind } => says(plain(&Link::new()?.asks(&name, What::Ask { text: words(&said)?, kind })?)),
    Command::Run { name, code } => print!("{}", Link::new()?.asks(&name, run(&words(&code)?))?.as_str().unwrap_or_default()),
    Command::Pause(those) => Link::new()?.each(those, &run("pause()"))?,
    Command::Resume(those) => Link::new()?.each(those, &run("if '' in held: resume()"))?,
    Command::End(those) => Link::new()?.each(those, &What::End)?,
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
        tells(format!("the rows before {} are not here. `--last {}` shows them too", first.row, end.row));
      }
      for row in shown {
        says(if json { serde_json::to_string(&row)? } else { format!("{:>6} {}", row.row, told(&row.did)) });
      }
    }
    Command::Login { service, name } => says(Link::new()?.asks("", What::Login { service, name })?.as_str().unwrap_or_default()),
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

/// One row as one paragraph.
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
