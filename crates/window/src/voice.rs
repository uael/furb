//! The voice of the operator in the input. While he holds the space bar, the view of a kit that
//! binds the bar hears the hold and says what he speaks, which the window writes above the input,
//! then at the caret once he lets the bar go. A terminal tells a held key only by its repeats, so a
//! space that comes as soon after the one before as a repeat comes starts the record, and the
//! spaces of the hold leave the input: one tap of the bar stays a space. With no view that binds
//! the bar, each space types.

use std::time::{Duration, Instant};

use furb_client::Form;

/// A space this soon after the space before it is a repeat of the bar that he holds, which a
/// terminal sends far sooner than a hand types two spaces.
const REPEATS: Duration = Duration::from_millis(100);

/// The longest pause of a terminal between the press of a key and its first repeat.
const FIRST: Duration = Duration::from_secs(2);

/// How long a record that stops waits for the final text of its view. A view asks models over the
/// network, as a kit of dictation asks a speech model and then a language model, and a key that
/// he types ends the wait sooner.
pub(crate) const WRITTEN: Duration = Duration::from_secs(60);

/// How long a record runs with no text before its row says that none came yet.
pub(crate) const QUIET: Duration = Duration::from_secs(4);

/// How long the repeats of the bar stop before the record ends: he let the bar go.
pub(crate) const RELEASED: Duration = Duration::from_millis(200);

/// The same pause where the terminal tells the release of the bar, which ends the record itself. A
/// busy machine gives the repeats late, so this pause ends only a record whose release went to
/// another window.
const UNTOLD: Duration = Duration::from_secs(5);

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

/// The spaces that he typed one after the other, and the record while one runs.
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
  pub(crate) record: Option<Record>,
}

/// A record that the window let go of before its final text: that text writes nothing, also after
/// the next record starts. A view that gives no final text holds it for [`WRITTEN`] at most, and a
/// hold that he cancelled leaves none, since its view gives it no text.
pub(crate) struct Late {
  pub(crate) until: Instant,
  /// Whether the input holds no text of the record, which he did not drop.
  pub(crate) lost: bool,
}

/// A record of his voice: the text of the input around the caret where the voice writes, when it
/// began, the last repeat of the bar, whether a text of it came, whether the window told its ear
/// that he let the bar go, and that ear.
pub(crate) struct Record {
  pub(crate) before: String,
  pub(crate) after: String,
  pub(crate) began: Instant,
  pub(crate) last: Instant,
  pub(crate) drafted: bool,
  pub(crate) stops: bool,
  pub(crate) ear: Ear,
}

/// The hold node that hears a record, whose view says its text with its effects.
#[derive(Clone)]
pub(crate) struct Ear {
  pub(crate) viewer: String,
  pub(crate) node: String,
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
