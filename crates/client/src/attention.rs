//! What needs the operator outside the window: the count of the cards that need him, which the
//! title of the terminal says, and the notices of the desktop while the terminal has no focus.

use std::{
  collections::{HashMap, HashSet},
  mem,
  time::Duration,
};

use furb_wire::{Standing, protocol::Card};

use crate::{Client, Key};

/// How long a thread works before its end earns a notice.
pub const LONG: Duration = Duration::from_secs(60);

/// What the client tells outside its window: how many cards need the operator, and the notices
/// that it sends now.
#[derive(Debug, Default, PartialEq, Eq)]
pub struct Attention {
  pub count: usize,
  pub notices: Vec<Notice>,
}

/// A notice of the desktop: the title of the thread, and why it calls him.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Notice {
  pub title: String,
  pub why: &'static str,
}

/// What the client attended last: each card that needed the operator, and when each card that
/// works began, on the clock of the loaders.
#[derive(Debug, Default)]
pub(crate) struct Attended {
  needed: HashSet<Key>,
  working: HashMap<Key, Duration>,
}

impl Client {
  /// What needs the operator now. A card that comes to need him, or a thread of his that ends
  /// after it worked for [`LONG`], gives a notice only while the terminal has no focus. A thread of
  /// an agent is no card, so it gives none.
  pub fn attention(&mut self) -> Attention {
    let before = mem::take(&mut self.attended);
    let mut notices = Vec::new();
    for (_, key, card) in &self.settled {
      let needs = self.machines.get(key.0).is_some_and(|one| card.needs(&one.login));
      if needs {
        if self.away && !before.needed.contains(key) {
          notices.push(Notice { title: card.thread.title.clone(), why: why(card) });
        }
        self.attended.needed.insert(key.clone());
      }
      if matches!(card.thread.standing, Standing::Thinks | Standing::Runs | Standing::Delegates) {
        let began = before.working.get(key).copied().unwrap_or(self.moved);
        self.attended.working.insert(key.clone(), began);
      } else if let Some(began) = before.working.get(key)
        && self.away
        && !needs
        && self.moved.saturating_sub(*began) >= LONG
      {
        notices.push(Notice { title: card.thread.title.clone(), why: "Done" });
      }
    }
    Attention { count: self.attended.needed.len(), notices }
  }
}

/// Why a card that needs the operator calls him.
fn why(card: &Card) -> &'static str {
  match card.thread.standing {
    Standing::Asks { .. } => "Asks you",
    Standing::Failed => "Failed",
    _ => "Paused",
  }
}
