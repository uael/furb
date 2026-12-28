//! link: how a window stands in touch with the daemon, and with the programs beside it. One thread joins the daemon, reads each line, and joins again once it
//! is gone. Another one writes. So neither a daemon that hangs nor a full socket ever holds a key. A program has such threads of its own.
use super::Events;
use crate::{Fault, Result, face::SECRET};
use furb_protocol::{Mouth, Place, join};
use serde_json::value::RawValue;
use std::{collections::{HashMap, HashSet}, io::{BufRead as _, BufReader, Read as _, Write as _}, os::unix::{net::UnixStream, process::CommandExt as _}, process::{Command, Stdio}, sync::{Arc, mpsc::{Receiver, SyncSender, channel, sync_channel}}, thread, time::{Duration, Instant}};

/// The milliseconds before it joins again, by how many links ended since one stood for [`LONG`]. The first come soon, since a kill is over at once.
const AGAIN: [u64; 6] = [0, 50, 100, 250, 1000, 5000];
const LONG: Duration = Duration::from_secs(10);
/// So many lines wait at most, for the widgets as for the daemon.
const MOST: usize = 1000;
/// So many bytes of the daemon go into one step, so that a key never waits for all that it has to say.
const STEP: usize = 1 << 20;

/// Lines go in at the first. The second one ends once the daemon has read all of them and let go too.
type Way = (SyncSender<String>, Receiver<()>);

enum Heard {
  Linked(Way),
  Told(String),
  Lost(String),
  /// A program with this name wrote a line, or ended for this reason.
  Line(String, String),
  Ended(String, String, u32),
}

#[derive(Clone)]
struct Says(SyncSender<Heard>, Arc<UnixStream>);

impl Says {
  fn say(&self, heard: Heard) -> bool {
    let goes_on = self.0.send(heard).is_ok();
    // One that is full wakes the window already.
    let _full = (&*self.1).write(&[1]);
    goes_on
  }
}

pub(super) struct Link {
  hears: Receiver<Heard>,
  says: Says,
  way: Option<Way>,
  /// The programs beside the window by their names. Each takes lines until its sender goes, which shuts its stdin.
  beside: HashMap<String, SyncSender<String>>,
  /// The number of each program that has not ended, for the process that takes the place of this one: they are its children then.
  pub(super) runs: HashSet<u32>,
  /// Has something to read once there is something to hear.
  pub(super) wakes: UnixStream,
  /// The last step did not take all that came.
  pub(super) more: bool,
}

impl Link {
  pub(super) fn start(place: &Place) -> Result<Self> {
    let ((wakes, wake), (says, hears)) = (UnixStream::pair()?, sync_channel(MOST));
    wakes.set_nonblocking(true)?;
    wake.set_nonblocking(true)?;
    let says = Says(says, Arc::new(wake));
    let (place, own) = (place.clone(), says.clone());
    thread::spawn(move || holds(&place, &own));
    Ok(Self { hears, says, way: None, beside: HashMap::new(), runs: HashSet::new(), wakes, more: false })
  }

  /// Gives the widgets what the daemon said. Between two links that is nothing: a sandbox that begins anew has no use for the rest of the one before.
  pub(super) fn hears(&mut self, events: &mut Events) -> Result<()> {
    while (&self.wakes).read(&mut [0; 1024]).is_ok_and(|size| size == 1024) {}
    let mut size = 0;
    while size < STEP && let Ok(heard) = self.hears.try_recv() {
      match heard {
        Heard::Linked(way) => {
          self.way = Some(way);
          events.add(&["linked"])?;
        }
        Heard::Told(line) => if self.way.is_some() && let Ok(line) = serde_json::from_str::<&RawValue>(&line) {
          size += line.get().len();
          events.add(&("told", line))?;
        }
        Heard::Lost(why) => {
          self.way = None;
          events.add(&("lost", why))?;
        }
        Heard::Line(name, line) => {
          size += line.len();
          match serde_json::from_str::<&RawValue>(&line) {
            Ok(value) => events.add(&("line", name, value))?,
            Err(_) => events.add(&("line", name, line))?,
          }
        }
        Heard::Ended(name, why, id) => {
          self.beside.remove(&name);
          self.runs.remove(&id);
          events.add(&("ended", name, why))?;
        }
      }
    }
    self.more = size >= STEP;
    Ok(())
  }

  /// Says a line. With no link it is gone, and so is the link of a daemon that takes none for so long: the widgets say all again that has no answer.
  pub(super) fn give(&mut self, line: &str) {
    if self.way.as_ref().is_some_and(|(gives, _)| gives.try_send(line.to_owned()).is_err()) {
      self.way = None;
    }
  }

  /// Begins a program beside the window, in the environment and the folder of the window. A key of the terminal ends the window alone, and never this one.
  pub(super) fn starts(&mut self, name: &str, words: &[String]) -> Result<()> {
    let [program, words @ ..] = words else { return Err(Fault("the command is empty".to_owned())) };
    let mut child = Command::new(program).args(words).env_remove(SECRET).stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).process_group(0).spawn().map_err(Fault::at(program))?;
    let ((gives, takes), pipes) = (sync_channel::<String>(MOST), (child.stdin.take(), child.stdout.take(), child.stderr.take()));
    let (Some(mut stdin), Some(stdout), Some(stderr)) = pipes else { return Ok(()) };
    thread::spawn(move || while takes.recv().is_ok_and(|line| writeln!(stdin, "{line}").is_ok()) {});
    let last = thread::spawn(|| BufReader::new(stderr).lines().map_while(Result::ok).last());
    let (says, own, id) = (self.says.clone(), name.to_owned(), child.id());
    self.runs.insert(id);
    thread::spawn(move || {
      for line in BufReader::new(stdout).lines().map_while(Result::ok) {
        says.say(Heard::Line(own.clone(), line));
      }
      let (end, said) = (child.wait(), last.join().ok().flatten());
      let why = match end {
        Ok(end) if end.success() => String::new(),
        Ok(end) => said.unwrap_or_else(|| end.to_string()),
        Err(why) => why.to_string(),
      };
      says.say(Heard::Ended(own, why, id));
    });
    self.beside.insert(name.to_owned(), gives);
    Ok(())
  }

  /// Gives a program one line of JSON, or shuts its stdin with `null`, by which it knows that it shall end.
  pub(super) fn says(&mut self, name: &str, line: &str) -> Result<()> {
    if line == "null" {
      self.beside.remove(name);
    } else if self.beside.get(name).is_some_and(|gives| gives.try_send(line.to_owned()).is_err()) {
      return Err(Fault(format!("{name} takes no line")));
    }
    Ok(())
  }

  /// Begins another link, which tells everything from the start. The programs hear the end of their widgets.
  pub(super) fn anew(&mut self) {
    self.way = None;
    self.beside.clear();
  }

  /// Waits a moment until the daemon has read all that was said: a window that begins anew asks for the draft by another link, which can be read first.
  pub(super) fn end(&mut self) {
    if let Some((gives, ended)) = self.way.take() {
      drop(gives);
      let _stuck = ended.recv_timeout(Duration::from_secs(3));
    }
  }
}

/// Joins the daemon again and again, until nobody hears it any more.
fn holds(place: &Place, says: &Says) {
  let mut missed = 0;
  loop {
    let begun = Instant::now();
    let why = match join(&place.home, &place.program) {
      Err(why) => why.to_string(),
      Ok((mouth, mut ears)) => {
        let ((gives, takes), (_ends, ended)) = (sync_channel(MOST), channel::<()>());
        thread::spawn(move || writes(mouth, &takes));
        if !says.say(Heard::Linked((gives, ended))) {
          return;
        }
        while let Some(line) = ears.line() {
          if !says.say(Heard::Told(line)) {
            return;
          }
        }
        String::new()
      }
    };
    if !says.say(Heard::Lost(why)) {
      return;
    }
    missed = if begun.elapsed() > LONG { 0 } else { missed + 1 };
    thread::sleep(Duration::from_millis(AGAIN.get(missed).copied().unwrap_or(5000)));
  }
}

/// Writes until the window lets go of the link or the daemon is gone. The daemon ends the link once it has read the last line.
fn writes(mut mouth: Mouth, takes: &Receiver<String>) {
  while takes.recv().is_ok_and(|line| mouth.text(&line).is_ok()) {}
  drop(mouth.rests());
}
