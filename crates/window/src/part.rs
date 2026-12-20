//! The window parts of the kits that the configs of this machine turn on, as
//! [`furb::skill::parts`] gives them: a program of a kit that the window starts on its own machine,
//! tells the frames of the view of the part on its stdin, as a daemon tells a skill, and hears its
//! verbs of a view on its stdout, one frame of JSON for each line. No record keeps them, and what a
//! part reaches, as the microphone, is the one of the machine of the operator.

use std::collections::VecDeque;

use furb::{skill::Running, world::config::Layers};
use furb_host::protocol::{BOUND, Frame};
use futures::{SinkExt, StreamExt};
use tokio::{
  process::{ChildStderr, ChildStdin, ChildStdout},
  runtime::Handle,
  sync::{
    mpsc::{self, UnboundedSender},
    oneshot,
  },
};
use tokio_util::codec::{FramedRead, FramedWrite, LinesCodec, LinesCodecError};

/// The lines of the output of a program of the window.
pub(crate) type Lines = FramedRead<ChildStdout, LinesCodec>;

/// What a window part tells the window: that it started, a line of its output, or its end.
pub(crate) enum Parted {
  /// A part started, or why it did not.
  Opened(Box<Opened>),
  /// A line of the part of the view of a viewer.
  Drew(String, Heard),
  /// The part of the kit of that name ended, with the last lines of its stderr.
  Ended(String, String),
}

/// A window part that started: the name of its kit, the configs of its project and of this machine,
/// and the part that runs, or why it did not. It goes in a box, since on Windows it is far larger
/// than the other news of a part.
pub(crate) struct Opened {
  pub(crate) name: String,
  pub(crate) layers: Layers,
  pub(crate) got: Result<Running, String>,
}

/// A line of the output of a program of the window, none once it ends, and the rest of its output.
pub(crate) struct Heard {
  pub(crate) line: Option<Result<String, LinesCodecError>>,
  pub(crate) lines: Lines,
}

/// How many of the last lines of its stderr a part that ends tells.
const TAIL: usize = 5;

/// A window part that runs: the name of its kit, the viewer of its view, the configs whose values
/// it asks, what tells it each frame, and the last lines of its stderr, which come once it ends.
/// It ends with the window, which drops it.
pub(crate) struct Part {
  pub(crate) name: String,
  pub(crate) viewer: String,
  pub(crate) layers: Layers,
  says: UnboundedSender<String>,
  pub(crate) said: Option<oneshot::Receiver<String>>,
  _running: Running,
}

impl Part {
  /// The part of a kit that started, with the viewer of its view, and its stdout as lines. The
  /// window tells it the mount of its view next.
  pub(crate) fn begun(
    (name, layers): (String, Layers),
    mut running: Running,
    viewer: String,
    runtime: &Handle,
  ) -> Result<(Self, Lines), String> {
    let gone = || format!("The window part of the kit {name} gave no pipe.");
    let input = running.child.stdin.take().ok_or_else(gone)?;
    let output = running.child.stdout.take().ok_or_else(gone)?;
    let errors = running.child.stderr.take().ok_or_else(gone)?;
    let (told, said) = oneshot::channel();
    drop(runtime.spawn(async move { drop(told.send(tail(errors).await)) }));
    let says = written(input, runtime);
    let part = Self { name, viewer, layers, says, said: Some(said), _running: running };
    Ok((part, FramedRead::new(output, LinesCodec::new_with_max_length(BOUND))))
  }

  /// A frame told to the part, which a part that is gone does not hear: its output, which ended,
  /// says so.
  pub(crate) fn tell(&self, frame: &Frame) {
    // A frame holds strings, numbers and maps with keys of text, which JSON always writes.
    if let Ok(line) = serde_json::to_string(frame) {
      drop(self.says.send(line));
    }
  }
}

/// The last lines of a stderr, read until it ends, so a part that writes much there never waits.
async fn tail(errors: ChildStderr) -> String {
  let mut lines = FramedRead::new(errors, LinesCodec::new_with_max_length(BOUND));
  let mut last = VecDeque::with_capacity(TAIL);
  while let Some(Ok(line)) = lines.next().await {
    if last.len() == TAIL {
      last.pop_front();
    }
    last.push_back(line);
  }
  Vec::from(last).join("\n")
}

/// What writes each line on the stdin of a program, in order. The task ends once the holder drops
/// the sender, and the stdin of the program closes with it, which ends the program.
pub(crate) fn written<T: AsRef<str> + Send + 'static>(
  input: ChildStdin,
  runtime: &Handle,
) -> UnboundedSender<T> {
  let (says, mut heard) = mpsc::unbounded_channel::<T>();
  drop(runtime.spawn(async move {
    let mut lines = FramedWrite::new(input, LinesCodec::new());
    while let Some(line) = heard.recv().await {
      if lines.send(line.as_ref()).await.is_err() {
        break;
      }
    }
  }));
  says
}
