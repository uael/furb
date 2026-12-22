//! The window of furb: what a person looks at, drawn in the terminal with OpenTUI.
//!
//! The window is a thin view of the daemon of each machine. It dials a daemon as `docs/protocol.md`
//! says, with the types of `furb-host`, and it starts the daemon of this machine when none listens.
//! When a connection ends, it dials that machine again until it answers.
//! Its model keeps what the daemons told and where the hand of the operator is. Each part of the
//! [`Screen`] shows a function of the model and draws only when its value changes. The window
//! keeps no state that a daemon or the fold of `furb::view` gives, and no rule of a card.
//!
//! [`run`] is the program `furb-window`. [`open`] draws the window on an app that stands already,
//! as the headless app of a test. [`tokens`] holds each color, each loader and each role of a text
//! of the design, which each screen reads.

mod cells;
mod code;
mod complete;
mod context;
mod error;
mod feed;
mod hand;
mod history;
mod home;
mod input;
mod kept;
mod keys;
mod kit;
mod limits;
mod line;
mod link;
mod list;
mod machine;
mod model;
mod names;
mod opens;
mod part;
mod pick;
mod picture;
mod prose;
mod pull;
mod question;
mod reload;
mod review;
mod running;
mod screen;
mod settings;
mod status;
mod thread;
pub mod tokens;
mod transcript;
mod voice;

use std::{
  env, fs, io,
  path::{Path, PathBuf},
  process::{self, Command},
  time::{SystemTime, UNIX_EPOCH},
};

use furb::{skill::Places, world};
use jiff::{Timestamp, tz::TimeZone};
use opentui::{
  App, AppOptions,
  host::HostOptions,
  native::{KittyKeyboard, MouseTracking, TerminalOptions},
};

pub use error::Error;
pub use keys::System;
pub use machine::{Machine, Reach, Tailnet};
use reload::RELOADED;
pub use reload::{Seen, Stood};
use screen::Screen;
pub use status::{clear, program};
use voice::LISTEN;

/// The revision of git that this build of the window was made from, as its build script read it
/// from the checkout, or `unknown` for a build outside a checkout.
pub const REVISION: &str = env!("FURB_WINDOW_REVISION");

/// What `furb-window --version` says: the version, the revision of [`REVISION`] and the time at
/// which the build wrote this program, in the zone of this computer. A reload takes the place of
/// the process and keeps its id and its start time, so the start that `ps` gives names no build.
#[must_use]
pub fn version() -> String {
  let written =
    env::current_exe().ok().and_then(|program| fs::metadata(program).ok()?.modified().ok());
  let at = written.and_then(|written| Timestamp::try_from(written).ok());
  let built = at.map_or_else(
    || "unknown".to_owned(),
    |at| at.to_zoned_datetime(TimeZone::system()).strftime("%Y-%m-%d %H:%M:%S").to_string(),
  );
  format!("furb-window {} {REVISION} built {built}", env!("CARGO_PKG_VERSION"))
}

impl Stood {
  /// The file beside the cards where one window gives its place to its next build. Two windows
  /// can share the cards and take a new build at the same time.
  #[must_use]
  pub fn file(kept: &Path, pid: u32) -> PathBuf {
    kept.with_file_name(format!("reload-{pid}.json"))
  }
}

/// What a window stands on, beside its machines.
#[derive(Debug, Clone)]
pub struct Options {
  /// The folder of the window, whose project a new session starts in.
  pub folder: PathBuf,
  /// The home folder of the operator, which a path shows as `~`.
  pub home: Option<PathBuf>,
  /// The file where the window keeps the cards that it saw.
  pub kept: PathBuf,
  /// The zone of each hour that the window writes.
  pub zone: TimeZone,
  /// The millisecond of the clock, from the epoch of unix.
  pub clock: fn() -> u64,
  /// Whether the clocks of the window stand still, as a capture of its frames asks with
  /// `FURB_STILL_CLOCK`, the second of its clock: no mark moves and no time passes, so two
  /// captures of one walk are equal.
  pub still: bool,
  /// The system of the client, which says how a text of the window writes a key.
  pub system: System,
  /// The opener of an address of a link in the browser of the client.
  pub browse: fn(&str) -> io::Result<()>,
  /// The editor of the operator, which writes the file of the input and ends: the program that
  /// `VISUAL` or else `EDITOR` names, with its words, else `vi`, or `notepad` on Windows.
  pub edit: fn(&Path) -> io::Result<()>,
  /// The program of the window, which it watches: once a build replaces it, the window writes where
  /// it stands beside its cards and ends, and the new program starts in its place. None watches
  /// nothing.
  pub program: Option<PathBuf>,
  /// Whether the window before this one gave it its place, so it opens where that one stood: on its
  /// thread, at its place of the feed, with its draft.
  pub reloaded: bool,
  /// Where the window finds the other machines of the tailnet, each of which joins its machines
  /// once its daemon takes a dial. None looks for none.
  pub tailnet: Option<Tailnet>,
  /// The program that writes the voice of the operator as text while he holds the space bar, as
  /// lines of JSON: none takes the one that the build carries, the speech of macOS. The program
  /// reads it from `FURB_LISTEN`.
  pub listen: Option<PathBuf>,
  /// The file where the window keeps where it stands for a terminal that resumes it after a
  /// restart, as the Program Resume Protocol says, and which it opens from when it holds a place.
  /// None keeps none.
  pub resume: Option<PathBuf>,
  /// Where the window reads the configs of its machine: the list of its other machines, and the
  /// kits whose window parts it starts.
  pub places: Places,
}

impl Options {
  /// The window of the program: in the folder of its process, on the cache of furb, in the zone
  /// and on the clock of this machine.
  pub fn here() -> Result<Self, Error> {
    let folder = env::current_dir().map_err(Error::Folder)?;
    // The daemon names a record by its path with no link, so a new record of the folder takes it.
    let folder = dunce::canonicalize(&folder).unwrap_or(folder);
    let kept = world::cache().ok_or(Error::NoCache)?.join("window").join("cards.json");
    let clock = || {
      let wall = || {
        let since = SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default();
        u64::try_from(since.as_millis()).unwrap_or(u64::MAX)
      };
      still().unwrap_or_else(wall)
    };
    let (zone, system) = (TimeZone::system(), System::here());
    // The home holds no link either, so a path of the folder shows its home as `~`.
    let home = env::home_dir().map(|home| dunce::canonicalize(&home).unwrap_or(home));
    let browse = world::browse;
    let edit = edited;
    let still = still().is_some();
    let program = env::current_exe().ok();
    let reloaded = env::var_os(RELOADED).is_some();
    let tailnet = Tailnet::here();
    let listen = env::var_os(LISTEN).map(PathBuf::from);
    let places = Places::here();
    Ok(Self {
      folder,
      home,
      kept,
      zone,
      clock,
      still,
      system,
      browse,
      edit,
      program,
      reloaded,
      tailnet,
      listen,
      places,
      resume: None,
    })
  }
}

/// The file of the input written in the editor of the operator, as [`Options::edit`] names it.
fn edited(file: &Path) -> io::Result<()> {
  let named = |key: &str| env::var(key).ok().filter(|one| !one.trim().is_empty());
  let fallback = if cfg!(windows) { "notepad" } else { "vi" };
  let editor = named("VISUAL").or_else(|| named("EDITOR")).unwrap_or_else(|| fallback.to_owned());
  let mut words = editor.split_whitespace();
  let program = words.next().unwrap_or(fallback);
  let status = Command::new(program).args(words).arg(file).status()?;
  if status.success() {
    Ok(())
  } else {
    Err(io::Error::other(format!("{editor} ended with {status}")))
  }
}

/// The millisecond at which the clocks of the window stand still, from the second that
/// `FURB_STILL_CLOCK` names.
fn still() -> Option<u64> {
  env::var("FURB_STILL_CLOCK").ok()?.parse::<u64>().ok().map(|second| second * 1000)
}

/// The window on the terminal of the program, on the daemon of this machine, until the operator
/// leaves it. The app asks the terminal for its colors, so the window stands on its background,
/// for each move of the pointer, so what takes a click rises under it, and, where it speaks the
/// keys of Kitty, for the release of each key, so a tap of the space bar tells itself from a hold.
/// A terminal that resumes its programs gets the command that brings the window back where it
/// stood, from the file of `resume` when one is given.
pub fn run(reads: bool, resume: Option<PathBuf>) -> Result<(), Error> {
  let token = reload::token();
  let mut options = Options::here()?;
  reload::aged(&options.kept);
  options.resume = resume.or_else(|| token.as_ref().map(|_| reload::resumes(&options.kept)));
  let mut machines = vec![Machine { reads, ..Machine::here()? }];
  machines.extend(machine::listed(&options.places.config.join(machine::LISTED), reads)?);
  let terminal =
    TerminalOptions { mouse: MouseTracking::Motion, ..HostOptions::default().terminal };
  let kitty_keyboard = terminal.kitty_keyboard | KittyKeyboard::EVENT_TYPES;
  let terminal = TerminalOptions { kitty_keyboard, ..terminal };
  let host = HostOptions { terminal, ..HostOptions::default() };
  let app = App::new(AppOptions { palette_size: 16, host, ..AppOptions::default() })?;
  if let Some(token) = &token {
    app.set_program_resume_token(token.clone());
  }
  let program = options.program.clone();
  let place = reload::previous(&options.kept);
  let reloads = hand::opened(&app, machines, options, place);
  app.run()?;
  match program.filter(|_| reloads.try_recv().is_ok()) {
    Some(program) => Err(Error::Reload { source: started(&program, token.as_deref()), program }),
    None => Ok(()),
  }
}

/// The new build of the window started in the place of this one, with its words and the token of
/// its terminal, on the terminal that this one left: on unix it takes the place of this process,
/// which never returns but with the fault that stopped it.
fn started(program: &Path, token: Option<&str>) -> io::Error {
  let mut command = Command::new(program);
  command.args(env::args_os().skip(1)).env(RELOADED, format!("pid:{}", process::id()));
  if let Some(token) = token {
    command.env(reload::TOKEN, token);
  }
  #[cfg(unix)]
  {
    use std::os::unix::process::CommandExt;
    command.exec()
  }
  #[cfg(not(unix))]
  {
    match command.status() {
      Ok(status) => process::exit(status.code().unwrap_or(1)),
      Err(fault) => fault,
    }
  }
}

/// The window drawn on an app, on the daemon of each machine, which it dials at once. The first
/// machine is the one of the window. A reload on an app takes the place of this process, not
/// the one that started it.
pub fn open(app: &App, machines: Vec<Machine>, options: Options) {
  let place = options.reloaded.then(|| Stood::file(&options.kept, process::id()));
  hand::opened(app, machines, options, place);
}
