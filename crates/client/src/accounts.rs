//! The accounts of the claude command line where the operator works, with what each used of its
//! limits, which the client asks of the machine of the target of the input. A turn of any life of
//! the machine moves them, so the client asks them again each minute while a thread is open.

use std::time::Duration;

use furb_wire::protocol::{Account, Answer, Frame, Verb};

use crate::{Asked, Client};

/// How long the client holds the accounts of a folder before it asks them again.
const EVERY: Duration = Duration::from_mins(1);

/// The accounts of a folder as its machine last gave them, and the moment when it did, on the
/// clock of the loaders.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Limited {
  pub accounts: Vec<Account>,
  pub read: Duration,
}

impl Client {
  /// The accounts of the folder of the target of the input, in the order that a new conversation
  /// tries them: none until the machine gave them.
  pub fn accounts(&self) -> &[Account] {
    let held = self
      .target_folder()
      .and_then(|(at, folder)| self.machines.get(at)?.limited.get(folder.as_ref()));
    held.map_or(&[], |one| &one.accounts)
  }

  /// The ask of the accounts that is due, with its machine, while a thread is open.
  pub(crate) fn accounts_due(&self) -> Option<(usize, Verb, Asked)> {
    self.thread.as_ref()?;
    let (at, folder) = self.target_folder()?;
    let told = self.machines.get(at)?;
    let fresh = told
      .limited
      .get(folder.as_ref())
      .is_some_and(|one| self.moved.saturating_sub(one.read) < EVERY);
    let asked = Asked::Accounts(folder.into_owned());
    let asking = self.asked.iter().any(|(key, one)| key.0 == at && *one == asked);
    let Asked::Accounts(folder) = &asked else { return None };
    let verb = Verb::Accounts { cwd: Some(folder.clone()), config: None };
    (!fresh && !asking).then_some((at, verb, asked))
  }

  /// The answer of a machine to the ask of the accounts of a folder. A refusal leaves none, since
  /// the open of a life of that folder says what is wrong in its configs.
  pub(crate) fn told_accounts(&mut self, at: usize, folder: String, heard: Option<Frame>) {
    let accounts = match heard {
      Some(Frame::Reply { answer: Answer::Accounts(accounts), .. }) => accounts,
      _ => Vec::new(),
    };
    let read = self.moved;
    if let Some(told) = self.machines.get_mut(at) {
      told.limited.insert(folder, Limited { accounts, read });
    }
  }
}
