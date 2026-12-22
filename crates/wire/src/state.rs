//! The one set of states of the work of a life, which an act, a thread, a chain and a session each
//! take.

use std::collections::HashMap;

use schemars::JsonSchema;
use serde::{Deserialize, Serialize};

use crate::act::{Act, Kind, RunState};

/// The state of work: it asks the operator, it ended while the operator looked away, it failed, a
/// pause holds it, its model thinks or writes its word, a word or a command of it runs, it waits
/// for a timed wait alone, its word awaits a prompt on another chain, it ended well, a cancel ended
/// it, or it rests. The order is the order of the roll-up. Only a window says unread, since only
/// it knows what its operator saw.
#[derive(
  Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash, Serialize, Deserialize, JsonSchema,
)]
#[serde(rename_all = "snake_case")]
pub enum State {
  Asks,
  Unread,
  Failed,
  Paused,
  Thinks,
  Runs,
  Waits,
  Delegates,
  Done,
  Cancelled,
  Idle,
}

impl State {
  /// Whether the state is work that is not done: a model that thinks, a word or a command that
  /// runs, a timed wait, or a word that awaits another chain.
  pub fn busy(self) -> bool {
    matches!(self, Self::Thinks | Self::Runs | Self::Waits | Self::Delegates)
  }

  /// The state of one act. A rung whose word has not come yet is its model that thinks while a
  /// reply of it runs, and rests while it waits for its turn, and an act that is no work and lives,
  /// as a chain or a grant, is work that waits on another chain.
  pub fn of(act: &Act) -> Self {
    let done = act.done();
    if act.owed() {
      Self::Asks
    } else if act.pause.is_some() && !done {
      Self::Paused
    } else if act.cancelled() {
      Self::Cancelled
    } else if act.failed() {
      Self::Failed
    } else if !done && !act.kind.work() {
      Self::Delegates
    } else if done && (act.kind != Kind::Rung || act.run != Some(RunState::Running)) {
      Self::Done
    } else if act.kind == Kind::Rung && !done && act.word.is_none() {
      if act.asking { Self::Thinks } else { Self::Idle }
    } else if act.kind == Kind::Wait && !done {
      Self::Waits
    } else {
      Self::Runs
    }
  }
}

/// What the work of a chain that is not done does, from its own acts and the prompts that its words
/// made on other chains: a model that writes a word of it thinks, a command of it runs, a timed
/// wait of it with no other live work waits, a word of it that awaits only another chain delegates,
/// and a chain whose open rungs only wait for their turn rests.
pub fn working(local: &[&Act], remote: &[&Act]) -> State {
  let open: Vec<&Act> = local.iter().copied().filter(|act| !act.done()).collect();
  let turn = |act: &Act| act.kind == Kind::Rung && act.word.is_none();
  let rungs = || open.iter().filter(|act| act.kind == Kind::Rung);
  if open.iter().any(|act| turn(act) && act.asking) {
    State::Thinks
  } else if open.iter().any(|act| act.kind == Kind::Bash) {
    State::Runs
  } else if open.iter().any(|act| act.kind == Kind::Wait) {
    // A wait beside an agent that a rung of the work made, or a prompt on another chain, runs with
    // that work: only a wait with no other live work waits.
    let agent = open.iter().any(|act| {
      act.kind == Kind::Prompt
        && open.iter().any(|one| one.kind == Kind::Rung && *one.id == *act.by)
    });
    if agent || remote.iter().any(|act| !act.done()) { State::Runs } else { State::Waits }
  } else if remote.iter().any(|act| !act.done()) {
    State::Delegates
  } else if rungs().any(|act| turn(act)) && rungs().all(|act| turn(act)) {
    State::Idle
  } else {
    State::Runs
  }
}

/// The state of a chain, from the acts that stand in it, in the order they began, and the prompts
/// that its words made on other chains. It asks while the operator owes a prompt of it, a pause
/// holds it while it holds a live act of work, it works while one lives, and else its last act of
/// work says whether a cancel or a fault ended it. A chain whose prompts all closed is done, and
/// one with no prompt rests.
pub fn chain_state(on: &[&Act], remote: &[&Act]) -> State {
  if on.iter().any(|act| act.owed()) {
    return State::Asks;
  }
  let live: Vec<&Act> = on.iter().copied().filter(|act| act.kind.work()).collect();
  if live.iter().any(|act| act.pause.is_some() && !act.done()) {
    return State::Paused;
  }
  if live.iter().any(|act| !act.done()) {
    return working(&live, remote);
  }
  match live.last() {
    Some(last) if last.cancelled() => State::Cancelled,
    Some(last) if last.failed() => State::Failed,
    _ if live.iter().any(|act| act.kind == Kind::Prompt) => State::Done,
    _ => State::Idle,
  }
}

/// The state of each act, and of each chain from the acts that stand in it.
pub fn restate(acts: &mut [Act]) {
  let ids: HashMap<&str, &Act> = acts.iter().map(|act| (act.id.as_ref(), act)).collect();
  let states: Vec<State> = acts
    .iter()
    .map(|act| {
      if act.kind != Kind::Chain {
        return State::of(act);
      }
      let on: Vec<&Act> =
        acts.iter().filter(|one| one.chain == act.id && one.id != act.id).collect();
      let remote: Vec<&Act> = acts
        .iter()
        .filter(|one| one.kind == Kind::Prompt && one.chain != act.id)
        .filter(|one| ids.get(one.by.as_ref()).is_some_and(|maker| maker.chain == act.id))
        .collect();
      chain_state(&on, &remote)
    })
    .collect();
  for (act, state) in acts.iter_mut().zip(states) {
    act.state = state;
  }
}
