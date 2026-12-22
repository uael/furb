//! The voice of the operator in the input. While he holds the space bar, the program of the
//! speech, Whisper on this Mac, writes what he says into the input as he says it, in the language
//! that he speaks, and the record ends when he lets the bar go. A terminal tells a held key only
//! by its repeats, so a space that comes as soon after the one before as a repeat comes starts the
//! record, and the spaces of the hold leave the input: one tap of the bar stays a space. The
//! program starts with the window and readies the speech with no microphone, so a record only
//! opens the microphone, and a tap never opens it.

use std::{
  fs, io,
  path::{Path, PathBuf},
  process::{self, Stdio},
  time::{Duration, Instant},
};

use crate::part;
use furb_client::Form;
use serde::Deserialize;
use tokio::{
  process::{Child, ChildStdout, Command},
  runtime::Handle,
  sync::mpsc::UnboundedSender,
};

/// A space this soon after the space before it is a repeat of the bar that he holds, which a
/// terminal sends far sooner than a hand types two spaces.
const REPEATS: Duration = Duration::from_millis(100);

/// The longest pause of a terminal between the press of a key and its first repeat.
const FIRST: Duration = Duration::from_secs(2);

/// How long a record that stops waits for the final text of the program of the speech, before it
/// ends with the text so far.
const STOPPED: Duration = Duration::from_secs(3);

/// How long a record that stops waits for the final text of a view. A view asks models over the
/// network, as a kit of dictation asks a speech model and then a language model, and a key that
/// he types ends the wait sooner.
const WRITTEN: Duration = Duration::from_secs(60);

/// How long a record runs with no text before its row says that none came yet.
pub(crate) const QUIET: Duration = Duration::from_secs(4);

/// How long the repeats of the bar stop before the record ends: he let the bar go.
pub(crate) const RELEASED: Duration = Duration::from_millis(200);

/// The same pause where the terminal tells the release of the bar, which ends the record itself. A
/// busy machine gives the repeats late, so this pause ends only a record whose release went to
/// another window.
const UNTOLD: Duration = Duration::from_secs(5);

/// The variable that names the program of the speech in the place of the one that the build
/// carries.
pub(crate) const LISTEN: &str = "FURB_LISTEN";

/// The program of the speech that the build carries, `listen`, which is empty where it has none.
const CARRIED: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/listen"));

/// What the window shows while it listens. A draft above the input leaves its text and
/// its pastes intact until the final words arrive.
#[derive(Default)]
pub(crate) struct Listening {
  pub(crate) step: Step,
  pub(crate) levels: Vec<u8>,
  pub(crate) preview: String,
}

/// How far a record came, which its row says, so he never waits on a row that says nothing.
#[derive(Default, Clone, Copy, PartialEq, Eq)]
pub(crate) enum Step {
  /// He speaks.
  #[default]
  Speaks,
  /// He speaks, and no text came for [`QUIET`].
  Quiet,
  /// He let the bar go, and the ear writes the final text.
  Writes,
}

/// The spaces that he typed one after the other, the program of the speech while it runs, and the
/// record while one runs.
#[derive(Default)]
pub(crate) struct Voice {
  run: Option<Run>,
  /// Whether the terminal told a release or a repeat of a key as such, which a terminal tells only
  /// with the keys of Kitty that tell each kind of event.
  pub(crate) releases: bool,
  /// Escape ends the recording before the operator lets go of the bar. Its repeats still
  /// belong to that hold, even when another key comes between them.
  pub(crate) cancelled: bool,
  /// The record that the window let go of before its final text, while that text may still come.
  pub(crate) late: Option<Late>,
  pub(crate) listener: Option<Listener>,
  pub(crate) record: Option<Record>,
}

/// The program of the speech, and what tells it to start and to stop a record. It ends with the
/// window, which drops it.
pub(crate) struct Listener {
  _child: Child,
  says: UnboundedSender<&'static str>,
}

/// A record that the window let go of before its final text: that text writes nothing, also after
/// the next record starts. An ear that gives no final text holds it for [`Ear::waits`] at most.
pub(crate) struct Late {
  pub(crate) until: Instant,
  /// Whether the input holds no text of the record, which he did not drop.
  pub(crate) lost: bool,
}

/// A record of his voice: the text of the input around the caret where the voice writes, when it
/// began, the last repeat of the bar, whether a text of it came, whether the window told its ear to
/// stop, and that ear.
pub(crate) struct Record {
  pub(crate) before: String,
  pub(crate) after: String,
  pub(crate) began: Instant,
  pub(crate) last: Instant,
  pub(crate) drafted: bool,
  pub(crate) stops: bool,
  pub(crate) ear: Ear,
}

/// What hears a record and gives its text: the program of the speech, or the hold node of a view,
/// whose skill says the text with its effects.
#[derive(Clone)]
pub(crate) enum Ear {
  Program,
  View { viewer: String, node: String },
}

/// The spaces of a run, which come one after the other: when the last came, how many the input
/// typed, and the form of a question as it stood before the run, which a tap ticks.
#[derive(Clone)]
pub(crate) struct Run {
  last: Instant,
  pub(crate) typed: usize,
  pub(crate) form: Option<Form>,
}

/// What a space does.
pub(crate) enum Space {
  /// It is a tap: the input or a part takes it, as a key of his typing. The first tap of a run
  /// keeps the form as it stood.
  Taps(bool),
  /// It starts a record, once the taps of the run are undone: the spaces that the input typed
  /// leave it, and the form stands again as before the run.
  Starts(Box<Run>),
  /// It is a repeat of the bar during the record.
  Holds,
}

/// A line of the program of the speech.
#[derive(Debug, Deserialize)]
#[serde(untagged)]
pub(crate) enum Said {
  Ready {
    #[serde(rename = "ready")]
    _ready: bool,
  },
  Loading {
    loading: Stage,
    #[serde(default)]
    done: Option<u8>,
  },
  Level {
    level: u8,
  },
  Text {
    text: String,
    #[serde(default, rename = "final")]
    ends: bool,
  },
  Fault {
    error: String,
  },
}

/// What the program of the speech does before it is ready: it downloads its model, with the share
/// done, or prepares it for this Mac.
#[derive(Debug, Deserialize)]
#[serde(rename_all = "snake_case")]
pub(crate) enum Stage {
  Download,
  Prepare,
}

impl Ear {
  /// How long a record that stops waits for the final text of this ear.
  pub(crate) fn waits(&self) -> Duration {
    match self {
      Self::Program => STOPPED,
      Self::View { .. } => WRITTEN,
    }
  }
}

impl Voice {
  /// A space that he pressed at a moment.
  pub(crate) fn space(&mut self, now: Instant) -> Space {
    // A record that stops holds no more spaces: he let the bar go, so each space after it types.
    if let Some(record) = self.record.as_mut().filter(|one| !one.stops) {
      record.last = now;
      return Space::Holds;
    }
    match self.run.take() {
      Some(run) if now.saturating_duration_since(run.last) <= REPEATS => {
        Space::Starts(Box::new(run))
      }
      // A run holds the taps that the first repeat of a hold can follow, which a terminal sends at
      // most two seconds after the press.
      Some(run) if now.saturating_duration_since(run.last) <= FIRST => {
        self.run = Some(Run { last: now, ..run });
        Space::Taps(false)
      }
      _ => {
        self.run = Some(Run { last: now, typed: 0, form: None });
        Space::Taps(true)
      }
    }
  }

  /// Where the last tap went: to a part, or to the input, which typed it.
  pub(crate) fn tapped(&mut self, parted: bool) {
    if let Some(run) = self.run.as_mut().filter(|_| !parted) {
      run.typed += 1;
    }
  }

  /// The form of a question that a tap ticks, as it stands before the first tap of a run.
  pub(crate) fn keep(&mut self, form: Option<Form>) {
    if let Some(run) = &mut self.run {
      run.form = form;
    }
  }

  /// How long the repeats of the bar stop before the record ends on this terminal.
  pub(crate) fn pause(&self) -> Duration {
    if self.releases { UNTOLD } else { RELEASED }
  }

  /// A key that is no space, which ends a run of spaces.
  pub(crate) fn other(&mut self) {
    self.run = None;
  }
}

impl Listener {
  /// A line told to the program: `start` or `stop`. Whether the program still hears.
  pub(crate) fn say(&self, line: &'static str) -> bool {
    self.says.send(line).is_ok()
  }
}

/// The program of the speech: the one that the window names, else the one that the build carries,
/// written once in a folder. None where the build carries none.
pub(crate) fn program(named: Option<&Path>, folder: &Path) -> io::Result<Option<PathBuf>> {
  if let Some(named) = named {
    return Ok(Some(named.to_owned()));
  }
  if CARRIED.is_empty() {
    return Ok(None);
  }
  // The program stands at one path for each build: the system keeps the model that it compiled for
  // the Neural Engine by that path, and a new path compiled it again for minutes. A build whose
  // bytes differ takes the place of the one before, under a name of its process and by a rename, so
  // a program that runs keeps its file and two windows never collide.
  let build = folder.join("speech");
  let path = build.join("listen");
  if fs::read(&path).ok().as_deref() != Some(CARRIED) {
    fs::create_dir_all(&build)?;
    let written = build.join(format!("listen.{}.part", process::id()));
    fs::write(&written, CARRIED)?;
    #[cfg(unix)]
    {
      use std::os::unix::fs::PermissionsExt;
      fs::set_permissions(&written, fs::Permissions::from_mode(0o755))?;
    }
    fs::rename(&written, &path)?;
  }
  Ok(Some(path))
}

/// The program started on a runtime, on the folder of its models, the language that he speaks and
/// its task, with what tells it each line, and its output.
pub(crate) fn started(
  program: &Path,
  models: &Path,
  (language, task): (&str, &str),
  runtime: &Handle,
) -> io::Result<(Listener, ChildStdout)> {
  let _runtime = runtime.enter();
  let mut child = Command::new(program)
    .arg(models)
    .args([language, task])
    .stdin(Stdio::piped())
    .stdout(Stdio::piped())
    .stderr(Stdio::null())
    .kill_on_drop(true)
    .spawn()?;
  let gone = || io::Error::other("the program of the speech gave no pipe");
  let input = child.stdin.take().ok_or_else(gone)?;
  let output = child.stdout.take().ok_or_else(gone)?;
  let says = part::written(input, runtime);
  Ok((Listener { _child: child, says }, output))
}
