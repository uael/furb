//! The thread that each peer reads, told again to it at each change.
//!
//! A peer that reads the end of a thread hears a frame `thread` with each exchange of the end that
//! is new or changed since it last heard it, with the agents and the context as they stand. A task
//! of the daemon waits for an event of the life that a page reads, an act or what a model wrote,
//! takes each event that waits with it, asks the life the page of the end again at once and tells
//! the difference. So the life does no work for a thread that no peer reads, and a page costs the
//! life the rungs that changed since the last page of the task, as `furb::view::Rendered` says, at
//! most once in [`MOMENT`].

use std::time::Duration;

use furb::view::{self, Page, Reach, Rendered};
use tokio::{
  sync::{
    broadcast::{
      Receiver,
      error::{RecvError, TryRecvError},
    },
    watch,
  },
  time::sleep,
};

use crate::{
  event::Event,
  life::{Command, LifeHandle, Logged, Reply},
  protocol::Frame,
  serve::Outbox,
};

/// How long a task waits after a page before it asks the next one: the line that a model writes
/// moves at most at this pace, 30 times a second.
const MOMENT: Duration = Duration::from_millis(33);

/// The thread that a peer reads, which the task tells.
pub(crate) struct Read {
  pub(crate) handle: LifeHandle,
  /// Each event of the life from before the page that the peer was given.
  pub(crate) heard: Receiver<Logged>,
  pub(crate) outbox: Outbox,
  pub(crate) life: String,
  pub(crate) thread: String,
  pub(crate) limit: usize,
}

impl Read {
  /// The peer can leave the thread before the first page arrives.
  pub(crate) async fn told(self, page: Page, mut until: watch::Receiver<()>) {
    tokio::select! {
      biased;
      _ = until.changed() => {}
      () = self.changes(page) => {}
    }
  }

  /// The changes of the thread since the page that the peer was given.
  async fn changes(mut self, mut told: Page) {
    let reach = Reach { before: None, limit: self.limit };
    let mut rendered = Box::new(Rendered::new(&self.thread, reach));
    loop {
      match self.heard.recv().await {
        Ok((_, event)) if matches!(*event, Event::Ended(_)) => return,
        Ok((_, event)) if !moves(&event) => continue,
        Ok(_) | Err(RecvError::Lagged(_)) => {}
        Err(RecvError::Closed) => return,
      }
      if !self.gathered() {
        return;
      }
      let command = Command::Retell { rendered };
      let Ok(Reply::Retold(page, kept)) = self.handle.send(command).await else { return };
      rendered = kept;
      let changed: Vec<_> =
        page.exchanges.iter().filter(|one| !told.exchanges.contains(one)).cloned().collect();
      // What a page holds beside its exchanges, which a frame tells whole.
      let moved = page.above != told.above
        || page.agents != told.agents
        || page.context != told.context
        || page.sub != told.sub
        || page.folder != told.folder
        || page.views != told.views;
      if !changed.is_empty() || moved {
        let page = Page { exchanges: changed, ..page.clone() };
        let frame = Frame::Thread { life: self.life.clone(), thread: self.thread.clone(), page };
        if self.outbox.send(frame).is_err() {
          return;
        }
      }
      told = page;
      // The events of the pause wait in the channel, so the next page answers each of them.
      sleep(MOMENT).await;
    }
  }

  /// Each event that waits, taken so that one page answers all of them: false once the life is
  /// gone.
  fn gathered(&mut self) -> bool {
    loop {
      match self.heard.try_recv() {
        Ok((_, event)) if matches!(*event, Event::Ended(_)) => return false,
        Ok(_) | Err(TryRecvError::Lagged(_)) => {}
        Err(TryRecvError::Empty) => return true,
        Err(TryRecvError::Closed) => return false,
      }
    }
  }
}

/// Whether an event can change a page: an act, what a model writes, a retry of its call, and what
/// a command writes.
fn moves(event: &Event) -> bool {
  match event {
    Event::Act(_) | Event::Text { .. } | Event::Retried { .. } => true,
    Event::Fact(fact) => view::wrote(fact),
    _ => false,
  }
}
