//! count: what reaches the global allocator, so that a test can bound it. It counts for each thread, since the tests share a process.
#![cfg(test)]
#![expect(unused, reason = "an allocator is reached through a shared reference, and each value here is that of one thread")]
use std::{alloc::{GlobalAlloc, Layout, System}, backtrace::Backtrace, cell::{Cell, RefCell}, env};

struct Counted;

#[global_allocator]
static ALL: Counted = Counted;

/// Calls of the global allocator, and the bytes that they asked for.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub(crate) struct Count {
  pub(crate) calls: u64,
  pub(crate) bytes: u64,
}

thread_local! {
  static COUNT: Cell<Count> = const { Cell::new(Count { calls: 0, bytes: 0 }) };
  static TRACED: Cell<bool> = const { Cell::new(false) };
  static FOUND: RefCell<Vec<(usize, Backtrace)>> = const { RefCell::new(Vec::new()) };
}

fn note(size: usize) {
  let before = COUNT.try_with(Cell::get).unwrap_or_default();
  if TRACED.try_with(|traced| traced.replace(false)) == Ok(true) {
    FOUND.with_borrow_mut(|found| found.push((size, Backtrace::force_capture())));
    TRACED.set(true);
  }
  // What the trace took itself counts for nothing.
  let _ended = COUNT.try_with(|count| count.set(Count { calls: before.calls + 1, bytes: before.bytes + size as u64 }));
}

// SAFETY: each call goes to the allocator of the system with the same words, and counting changes none of them. What grows is a new call by the
// default of the trait, so it counts too.
#[expect(unsafe_code, reason = "an allocator is an unsafe trait")]
unsafe impl GlobalAlloc for Counted {
  unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
    note(layout.size());
    // SAFETY: the caller keeps the rules of `alloc`.
    unsafe { System.alloc(layout) }
  }

  unsafe fn dealloc(&self, at: *mut u8, layout: Layout) {
    // SAFETY: the caller keeps the rules of `dealloc`.
    unsafe { System.dealloc(at, layout) }
  }
}

/// Count from here, and keep where each call comes from when that is asked for and `FURB_TRACE` is set.
pub(crate) fn begin(traced: bool) -> Count {
  TRACED.set(traced && env::var_os("FURB_TRACE").is_some());
  COUNT.get()
}

impl Count {
  /// Print what this thread took in each round since then, after the trace of each call, and give the calls.
  pub(crate) fn told(self, name: &str, rounds: u64) -> u64 {
    let now = COUNT.get();
    TRACED.set(false);
    for (size, trace) in FOUND.take() {
      println!("@{name} {rounds} {size}\n{trace}");
    }
    let calls = (now.calls - self.calls) / rounds;
    println!("{name}: {calls} calls and {} bytes a round, over {rounds} rounds", (now.bytes - self.bytes) / rounds);
    calls
  }
}

/// How far a count may stand below its bound.
const LOOSE: u64 = 3;

/// Hold a count to its bound, from both sides: under a loose bound the next needless copy passes.
pub(crate) fn held(name: &str, calls: u64, bound: u64) {
  assert!(calls <= bound, "a {name} takes {calls} calls of the global allocator, and {bound} at most: `FURB_TRACE=1` prints where each comes from");
  assert!(calls + LOOSE >= bound, "a {name} takes {calls} calls of the global allocator, so its bound of {bound} is loose: set it to {}", calls + 1);
}

#[cfg(test)]
mod tests {
  use super::*;

  #[test]
  fn each_call_counts_and_what_keeps_its_room_does_not() {
    let mut kept = String::with_capacity(64);
    let before = begin(false);
    kept.push_str("sixty-four bytes hold this");
    assert_eq!(COUNT.get(), before);
    let more = kept.clone();
    assert_eq!(COUNT.get(), Count { calls: before.calls + 1, bytes: before.bytes + more.len() as u64 });
  }
}
