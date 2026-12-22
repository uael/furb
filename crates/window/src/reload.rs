//! The window gives its place to a new build of itself: while it runs, it watches its program, and
//! once a build replaced it, it writes where it stands in a file beside its cards, ends, and starts
//! the new program, which opens where this one stood: on the same thread, at the same place of its
//! feed, with the same draft. A person who works on furb from its window sees each build at once.
//! A terminal that resumes its programs after a restart, as the Program Resume Protocol (OSC 7577)
//! says, takes the command that opens the window again where it stood, from a file that the window
//! keeps as it moves, and the window keeps the token of that terminal from each program it starts.

use std::{
  env, fs,
  path::{Path, PathBuf},
  process,
  time::{Duration, SystemTime, UNIX_EPOCH},
};

use furb_client::{Anchor, Folded, Key, Opened, Pasted, Place};
use furb_host::{built, speaks};
use jiff::{Timestamp, tz::TimeZone};
use serde::{Deserialize, Serialize};

use crate::model::Model;

/// The variable by which a window tells the program that it starts that it opens where it stood.
pub(crate) const RELOADED: &str = "FURB_RELOADED";

/// Where a window stood: the thread that the operator opened from the list, the agent or the sub
/// thread of it that he read, the place of the feed, the draft, and the moment of the time of the
/// thread that he held, none for now. A window that gives its place writes it, and so does each
/// send, as [`Seen`] says.
#[derive(Debug, Default, Clone, PartialEq, Serialize, Deserialize)]
pub struct Stood {
  pub thread: Option<Key>,
  pub agent: Option<String>,
  pub top: Option<(usize, isize)>,
  pub draft: String,
  pub python: bool,
}

/// What a window gives to the one that takes its place: where it stood, and what the marks of its
/// draft stand for, each image and each long text that a paste folded, with the line that the
/// message is about. A mark alone would send its own name in the place of what he pasted.
#[derive(Debug, Default, Serialize, Deserialize)]
pub(crate) struct Handed {
  #[serde(flatten)]
  pub(crate) stood: Stood,
  #[serde(default)]
  pub(crate) images: Vec<Pasted>,
  #[serde(default)]
  pub(crate) folds: Vec<Folded>,
  #[serde(default)]
  pub(crate) anchor: Option<Anchor>,
}

/// What the operator saw when he sent a message: the size of the window and where it stood, which
/// `furb-frames render --seen` draws again as text, cells and an image. The window writes it at
/// each send in `seen-<pid>.json` beside its cards, the file of its process.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Seen {
  pub cols: u16,
  pub rows: u16,
  pub stood: Stood,
}

/// The file where the window of a process writes what the operator saw, beside its cards.
pub(crate) fn seen_of(kept: &Path) -> PathBuf {
  kept.with_file_name(format!("seen-{}.json", process::id()))
}

/// The variable by which a terminal that resumes its programs after a restart gives the token of
/// their reports, as the Program Resume Protocol (OSC 7577) names it.
pub(crate) const TOKEN: &str = "OSC7577_TOKEN";

/// How long a place kept for a resume stays once no window wrote it.
const RESUMES_FOR: Duration = Duration::from_hours(30 * 24);

/// The token of a terminal that resumes its programs, taken from the environment of the window, so
/// no program that the window starts, as its daemon, the editor or the part of a kit, reports a
/// command in its place. The window takes it before it starts a thread. An empty token is none.
#[expect(
  unsafe_code,
  reason = "the standard library removes a variable of the environment only in an unsafe call"
)]
pub(crate) fn token() -> Option<String> {
  let token = env::var(TOKEN).ok().filter(|one| !one.is_empty());
  // SAFETY: the window starts no thread before it takes the token, so no other thread reads or
  // writes the environment while it goes.
  unsafe { env::remove_var(TOKEN) };
  token
}

/// The file where a window that a terminal can resume keeps where it stands, beside its cards: a
/// new name for each window that no terminal resumed, so two windows never share one.
pub(crate) fn resumes(kept: &Path) -> PathBuf {
  let since = SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default();
  kept.with_file_name(format!("resume-{}-{}.json", process::id(), since.as_millis()))
}

/// Each place kept for a resume that no window wrote for [`RESUMES_FOR`] removed: a terminal never
/// says when it drops the command that names one, and a window writes its place as it opens.
pub(crate) fn aged(kept: &Path) {
  let Some(entries) = kept.parent().and_then(|folder| fs::read_dir(folder).ok()) else { return };
  for entry in entries.flatten() {
    let name = entry.file_name();
    let name = name.to_string_lossy();
    let written = entry.metadata().and_then(|one| one.modified()).ok();
    let old = written.and_then(|at| at.elapsed().ok()).is_some_and(|age| age > RESUMES_FOR);
    if old && name.starts_with("resume-") && name.ends_with(".json") {
      fs::remove_file(entry.path()).ok();
    }
  }
}

/// The command that brings a window back after its terminal restarts: its program, the file where
/// it keeps where it stands, and whether it only reads. None for a path that is no text, which no
/// report carries.
pub(crate) fn resumed(program: &Path, file: &Path, reads: bool) -> Option<Vec<String>> {
  let mut words = vec![program.to_str()?.to_owned(), "--resume".to_owned()];
  words.push(file.to_str()?.to_owned());
  if reads {
    words.push("--read".to_owned());
  }
  Some(words)
}

/// The process that wrote the file can differ from the one that reads it, as on Windows.
/// A build that said only "1" wrote the file with no process id.
pub(crate) fn previous(kept: &Path) -> Option<PathBuf> {
  let from = env::var(RELOADED).ok()?;
  match from.as_str() {
    "1" => Some(kept.with_file_name("reload.json")),
    name => Some(Stood::file(kept, name.strip_prefix("pid:")?.parse().ok()?)),
  }
}

/// The time at which a build wrote a program, as a person reads it on this computer, which names
/// the build that a window runs after it gave its place.
pub(crate) fn built_at(program: &Path) -> Option<String> {
  let written = fs::metadata(program).ok()?.modified().ok()?;
  let at = Timestamp::try_from(written).ok()?.to_zoned_datetime(TimeZone::system());
  Some(at.strftime("%H:%M").to_string())
}

/// The watch of the program of a window: its path, its build when the window opened, its build at
/// the last look, as [`built`] gives them, and the protocol that a build said that it speaks.
pub(crate) struct Watch {
  program: PathBuf,
  born: Option<String>,
  seen: Option<String>,
  said: Option<(Option<String>, Option<u32>)>,
}

impl Watch {
  pub(crate) fn new(program: PathBuf) -> Self {
    let born = built(&program);
    Self { program, seen: born.clone(), born, said: None }
  }

  /// Whether a build replaced the program and it held still since the last look, so the build
  /// wrote it whole, and it speaks `protocol` when one is given: the protocol of the daemon of this
  /// computer, which refuses a window of another one. A window of a later protocol stays on its
  /// build until the daemon follows its own, so no build leaves the window away from its daemon.
  pub(crate) fn replaced(&mut self, protocol: Option<u32>) -> bool {
    let now = built(&self.program);
    let still = now.is_some() && now != self.born && now == self.seen;
    self.seen = now;
    still && protocol.is_none_or(|protocol| self.speaks(protocol))
  }

  /// Whether the build that the watch saw last speaks a protocol, which it asks once a build.
  fn speaks(&mut self, protocol: u32) -> bool {
    if self.said.as_ref().is_none_or(|(build, _)| *build != self.seen) {
      self.said = Some((self.seen.clone(), speaks(&self.program)));
    }
    self.said.as_ref().is_some_and(|(_, said)| *said == Some(protocol))
  }
}

impl Model {
  /// Where the window stands now.
  pub(crate) fn stood(&self) -> Stood {
    let opened = self.client.thread.as_ref();
    let root = opened.map(Opened::root);
    let agent = opened.filter(|one| one.from.is_some()).map(|one| one.thread.key.2.clone());
    let top = opened.and_then(|one| one.top).map(|one| (one.at, one.row));
    let draft = &self.client.draft;
    Stood {
      thread: root.map(|one| one.thread.key.clone()).filter(|key| !key.2.is_empty()),
      agent,
      top,
      draft: draft.text.clone(),
      python: draft.python,
    }
  }

  /// What the window gives to the one that takes its place.
  pub(crate) fn handed(&self) -> Handed {
    let draft = &self.client.draft;
    let (images, folds) = (draft.images.clone(), draft.folds.clone());
    Handed { stood: self.stood(), images, folds, anchor: draft.anchor.clone() }
  }

  /// The window opened where the window before it stood, which gave it its place.
  pub(crate) fn resume(&mut self, handed: Handed) {
    let Handed { stood, images, folds, anchor } = handed;
    if let Some(key) = stood.thread {
      self.client.selected = Some(key);
      self.open_thread();
      if let Some(agent) = stood.agent {
        self.open_agent(agent);
      }
      if let Some(opened) = self.client.thread.as_mut() {
        opened.top = stood.top.map(|(at, row)| Place { at, row });
      }
    }
    // The editor takes the draft back, and the draft holds it, as a recall of the history does.
    let draft = &mut self.client.draft;
    (draft.python, draft.images, draft.folds, draft.anchor) = (stood.python, images, folds, anchor);
    if !stood.draft.is_empty() {
      self.client.restore = Some(stood.draft.clone());
      self.client.draft.text = stood.draft;
    }
  }
}
