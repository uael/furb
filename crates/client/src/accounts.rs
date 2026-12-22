//! The accounts of the claude command line where the operator works, with what each used of its
//! limits, which the client asks of the machine of the target of the input. A turn of any life of
//! the machine moves them, so the client asks them again each minute while a thread is open.

use std::time::Duration;

use furb_wire::protocol::{Account, Answer, Frame, Verb};

use crate::{Asked, Client, outbox::unread};

/// How long the client holds the accounts of a folder before it asks them again.
const EVERY: Duration = Duration::from_mins(1);

/// What a machine last said of the accounts of a folder: the accounts, or why it read none, and
/// the moment when it did, on the clock of the loaders.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Limited {
  pub accounts: Result<Vec<Account>, String>,
  pub read: Duration,
}

impl Client {
  /// The accounts of the folder of the target of the input, in the order that a new conversation
  /// tries them, or why its machine read none: no account until the machine gave them.
  pub fn accounts(&self) -> Result<&[Account], &str> {
    let held = self
      .target_folder()
      .and_then(|(at, folder)| self.machines.get(at)?.limited.get(folder.as_ref()));
    held.map_or(Ok(&[]), |one| one.accounts.as_deref().map_err(String::as_str))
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
    // The folder of a life names the home as `~`, and a daemon reads the configs of a whole path
    // alone.
    let rest =
      folder.strip_prefix('~').filter(|one| one.is_empty() || one.starts_with(['/', '\\']));
    let whole = rest.zip(told.home.as_deref()).map(|(rest, home)| format!("{home}{rest}"));
    let cwd = whole.unwrap_or_else(|| folder.to_string());
    let asked = Asked::Accounts(folder.into_owned());
    let asking = self.asked.iter().any(|(key, one)| key.0 == at && *one == asked);
    (!fresh && !asking).then_some((at, Verb::Accounts { cwd: Some(cwd), config: None }, asked))
  }

  /// The answer of a machine to the ask of the accounts of a folder, or why it read none, as a
  /// config that names no account. What it said before stays when it went away first.
  pub(crate) fn told_accounts(&mut self, at: usize, folder: String, heard: Option<Frame>) {
    let accounts = match heard {
      Some(Frame::Reply { answer: Answer::Accounts(accounts), .. }) => Ok(accounts),
      Some(frame) => Err(unread(&frame)),
      None => return,
    };
    let read = self.moved;
    if let Some(told) = self.machines.get_mut(at) {
      told.limited.insert(folder, Limited { accounts, read });
    }
  }
}
