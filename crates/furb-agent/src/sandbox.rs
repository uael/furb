//! One living Python, and how words pass into it and out of it.

use crate::{Stopped, exports::Host};
use std::{io::{Cursor, Write as _}, ops::Range, pin::pin, task::{Context, Poll, Waker}};
use wasmtime::{Instance, Memory, Store, Trap};

pub(crate) struct Sandbox {
  pub(crate) fuel: u64,
  pub(crate) store: Store<Host>,
  pub(crate) made: Instance,
  pub(crate) memory: Memory,
  /// Where in its memory the answer of the last step stands.
  pub(crate) said: Range<usize>,
}

/// What a sandbox computes. It runs on a stack of its own, so it is a future, and it waits for nothing.
pub(crate) fn ready<F: Future>(work: F) -> F::Output {
  let mut work = pin!(work);
  loop {
    if let Poll::Ready(done) = work.as_mut().poll(&mut Context::from_waker(Waker::noop())) {
      return done;
    }
  }
}

impl Sandbox {
  pub(crate) fn spent(&self) -> u64 { self.fuel.saturating_sub(self.store.get_fuel().unwrap_or_default()) }

  pub(crate) fn memory(&self) -> &[u8] { self.memory.data(&self.store) }

  /// The answer to the last event, as the kernel gave it.
  pub(crate) fn text(&self) -> &str {
    self.memory().get(self.said.clone()).and_then(|text| str::from_utf8(text).ok()).unwrap_or_default()
  }

  /// One event, given as JSON with the time and the row that the log gives it.
  pub(crate) async fn hear(&mut self, now: f64, row: i64, event: &[u8]) -> Result<(), Stopped> {
    let host = self.store.data_mut();
    (host.now, host.chance) = (now, row.unsigned_abs() ^ host.own ^ now.to_bits());
    let mut head = Cursor::new([0; 64]);
    write!(head, "[{now:?},{row},").map_err(|why| Stopped::Raised(why.to_string()))?;
    let size = usize::try_from(head.position()).unwrap_or(0);
    self.call("step", &[head.get_ref().get(..size).unwrap_or_default(), event, b"]"]).await
  }

  pub(crate) async fn call(&mut self, export: &str, words: &[&[u8]]) -> Result<(), Stopped> {
    match self.pass(export, words).await {
      Ok(true) => Ok(()),
      Ok(false) if !self.text().trim_end().ends_with("\nMemoryError") => Err(Stopped::Raised(self.text().to_owned())),
      // Each trap is a cut, also `unreachable`: with that one interpreter.c ends a step in which Python has no room to raise.
      Err(why) if why.downcast_ref() == Some(&Trap::OutOfFuel) => Err(Stopped::Cut("it computed for too long with no `await`: give heavy work to python3 by bash()".to_owned())),
      why => Err(Stopped::Cut(why.map_or_else(|why| format!("{:#}", why.root_cause()), |_| "its memory is full".to_owned()))),
    }
  }

  /// Give a socket its words, and say whether it did what they ask.
  async fn pass(&mut self, export: &str, words: &[&[u8]]) -> wasmtime::Result<bool> {
    self.store.set_fuel(self.fuel)?;
    let size = i32::try_from(words.iter().map(|part| part.len()).sum::<usize>())?;
    let room = self.made.get_typed_func::<i32, i32>(&mut self.store, "room")?;
    let mut at = usize::try_from(room.call_async(&mut self.store, size).await?)?;
    for part in words {
      self.memory.write(&mut self.store, at, part)?;
      at += part.len();
    }
    let size = self.made.get_typed_func::<i32, i32>(&mut self.store, export)?.call_async(&mut self.store, size).await?;
    let said = self.made.get_typed_func::<(), i32>(&mut self.store, "said")?;
    let at = usize::try_from(said.call_async(&mut self.store, ()).await?)?;
    self.said = at..at + usize::try_from(size.unsigned_abs())?;
    Ok(size >= 0)
  }
}
