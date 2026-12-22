//! The lives that a client holds, and how far the open of each stands.
//!
//! A client holds the life of each thread that it reads and of each session that it writes in: it
//! asks the daemon to open the life, and attaches it in the same step. An open that runs tells
//! each of its stages. A life that stood when the client asked it opens with nothing to show.

use std::time::Duration;

use furb_wire::Stage;

use crate::Client;

/// A life of the client: its machine and its record.
pub type Life = (usize, String);

/// How many times a refused open goes again after the loss of its machine: a client that waits a
/// quarter of a second before each of them waits for a minute.
const TRIES: u32 = 240;

/// Where the open of a life that the client holds stands with the daemon: to be asked, asked
/// under the id of its request, refused after a loss and to be asked again after a pause, as
/// [`Client::reopen`] says, answered, so each verb of the life may go, or ended by a fault, with
/// why, so only its views answer: the client reads its threads and sends it nothing.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Ask {
  Due,
  Sent(u64),
  Again,
  Answered,
  Failed(String),
}

/// A life that the client holds: the folder that it opens in when no life holds its record, the
/// actor that a new life takes, where its open stands with the daemon, when the client asked it,
/// whether its life stood then, each stage that its open reached, and how many times more a refused
/// open goes again.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Hold {
  pub cwd: Option<String>,
  pub actor: Option<String>,
  pub ask: Ask,
  pub since: Duration,
  pub stood: bool,
  pub steps: Vec<Step>,
  pub tries: u32,
}

/// A stage that an open reached: its work done and its work known, in the unit of the stage, and
/// when it started, as the client heard it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Step {
  pub stage: Stage,
  pub done: u64,
  pub of: u64,
  pub at: Duration,
}

impl Hold {
  /// When the open ended: the moment of its last stage once that stage is whole.
  pub fn ended(&self) -> Option<Duration> {
    let last = self.steps.last()?;
    (last.stage == Stage::Log && last.done == last.of).then_some(last.at)
  }

  /// Whether the open of the life runs: a life that a fault ended opens no more.
  pub fn runs(&self) -> bool {
    !self.stood && self.ended().is_none() && self.failed().is_none()
  }

  /// Why a fault ended the life, which then only reads.
  pub fn failed(&self) -> Option<&str> {
    match &self.ask {
      Ask::Failed(why) => Some(why),
      _ => None,
    }
  }

  /// The share of the stage that runs, while it counts work that is not done: a stage whose work
  /// is done waits for the next one, and has no share to show.
  pub fn share(&self) -> Option<u64> {
    self.steps.last().filter(|one| one.done < one.of).map(|one| one.done * 100 / one.of)
  }

  /// A stage that the open reached, or the next numbers of the stage that runs. A stage that comes
  /// before the last one starts a new open, as at a rebirth of the life.
  fn heard(&mut self, mut step: Step) {
    let again =
      self.ended().is_some() || self.steps.last().is_some_and(|last| step.stage < last.stage);
    if again {
      (self.steps, self.since, self.stood) = (Vec::new(), step.at, false);
    }
    // The first stage starts with the open, whatever the time that its frame took to come.
    if self.steps.is_empty() {
      step.at = self.since;
    }
    match self.steps.last_mut() {
      Some(last) if last.stage == step.stage => (last.done, last.of) = (step.done, step.of),
      _ => self.steps.push(step),
    }
  }
}

impl Client {
  /// The life of a record held by the client from now on: the client asks to open it, in a folder
  /// when no life holds the record. A life that the client holds stays as it is.
  pub fn hold(&mut self, key: Life, cwd: Option<String>, since: Duration) {
    if self.holds.contains_key(&key) {
      return;
    }
    let cards = self.machines.get(key.0).map(|told| &told.cards[..]).unwrap_or_default();
    let stood = cards.iter().any(|card| card.life == key.1 && card.held);
    let steps = Vec::new();
    let hold = Hold { cwd, actor: None, ask: Ask::Due, since, stood, steps, tries: 0 };
    self.holds.insert(key, hold);
  }

  /// The open of a life asked of its machine under the id of its request. A life of a machine that
  /// the client does not dial stays as it is.
  pub fn asked_open(&mut self, life: &Life, id: Option<u64>) {
    if let (Some(hold), Some(id)) = (self.holds.get_mut(life), id) {
      hold.ask = Ask::Sent(id);
    }
  }

  /// Whether the daemon answered the open of a life, so each verb of the life may go.
  pub fn stands(&self, at: usize, life: &str) -> bool {
    self.held(at, life).is_some_and(|hold| hold.ask == Ask::Answered)
  }

  /// Whether the open of a life that the client holds waits for its answer, so a read of the life
  /// goes after it.
  pub fn awaits_open(&self, at: usize, life: &str) -> bool {
    let waits = |hold: &Hold| matches!(hold.ask, Ask::Due | Ask::Sent(_) | Ask::Again);
    self.held(at, life).is_some_and(waits)
  }

  /// The hold of a life, found by its machine and its record with no copy of either: a client
  /// holds a few lives.
  pub(crate) fn held(&self, at: usize, life: &str) -> Option<&Hold> {
    self.holds.iter().find_map(|(key, hold)| (key.0 == at && key.1 == life).then_some(hold))
  }

  /// Whether the views of a life answer: it stands, or a fault ended it and it still shows.
  pub fn reads(&self, at: usize, life: &str) -> bool {
    let hold = self.held(at, life);
    hold.is_some_and(|hold| hold.ask == Ask::Answered || hold.failed().is_some())
  }

  /// Why a life only reads: a fault ended it, or its card says why no life opens its record,
  /// which the client knows before any open.
  pub fn fault_of(&self, at: usize, life: &str) -> Option<&str> {
    let held = self.held(at, life).and_then(Hold::failed);
    let card = || self.machines.get(at)?.cards.iter().find(|card| card.life == life);
    held.or_else(|| card()?.refused.as_deref())
  }

  /// The answer of the daemon to the open of a life under the id of its request: each verb of the
  /// life may go.
  pub fn answered_open(&mut self, at: usize, id: u64) {
    let asked = |(key, hold): &(&Life, &mut Hold)| key.0 == at && hold.ask == Ask::Sent(id);
    if let Some((_, hold)) = self.holds.iter_mut().find(asked) {
      (hold.ask, hold.tries) = (Ask::Answered, 0);
    }
  }

  /// Each life of a machine whose connection ended opened again once the machine answers. The life
  /// that its last daemon held can end after that daemon, and it owns its record until then, so
  /// the next daemon refuses the open: a refused open goes again, [`TRIES`] times at most.
  pub fn reopen(&mut self, at: usize) {
    for (_, hold) in self.holds.iter_mut().filter(|one| one.0.0 == at) {
      (hold.ask, hold.tries) = (Ask::Due, TRIES);
    }
  }

  /// Whether the open of a life that a daemon refused goes again after a pause.
  pub fn retries(&mut self, life: &Life) -> bool {
    let Some(hold) = self.holds.get_mut(life).filter(|one| one.tries > 0) else { return false };
    (hold.ask, hold.tries) = (Ask::Again, hold.tries - 1);
    self.paused.push(life.clone());
    true
  }

  /// The refused open of a life asked again, once its pause ended.
  pub fn resumes(&mut self, life: &Life) {
    if let Some(hold) = self.holds.get_mut(life).filter(|hold| hold.ask == Ask::Again) {
      hold.ask = Ask::Due;
    }
  }

  /// A stage of the open of a life that a machine told, as the client hears it now: whether the
  /// window holds that life.
  pub fn opening(&mut self, at: usize, life: String, step: Step) -> bool {
    let Some(hold) = self.holds.get_mut(&(at, life)) else { return false };
    hold.heard(step);
    true
  }

  /// The life of a record let go, once its machine says that no life holds it: its life ended, and
  /// a later verb opens it again. The thread that the operator reads there asks its page again
  /// once a new life stands, since that life tells no change of it until the client reads its end.
  pub fn let_go(&mut self, at: usize, life: &str) {
    let key = (at, life.to_owned());
    if self.holds.get(&key).is_some_and(|hold| hold.ask == Ask::Answered) {
      self.holds.remove(&key);
    }
    // A page that the client asked still comes, so the thread waits for it before it asks again.
    let read =
      self.thread.as_mut().filter(|one| one.thread.key.0 == at && one.thread.key.1 == life);
    if let Some(opened) = read {
      opened.thread.again = true;
    }
  }
}
