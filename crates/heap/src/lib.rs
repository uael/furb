//! The allocator of a test program that bounds memory: the one of the system, which counts what
//! the process holds and asks for, and what each thread does, so a test bounds the heap of a life,
//! the memory of one step, or the allocations of one frame.
//!
//! A program takes this allocator once it names a function of this crate. It is a crate of its own
//! so that a build optimizes it alone: each allocation of a suite passes here, and a check builds
//! the suites with no optimization, where this code took 8 to 24% of the CPU time of the longest
//! tests.

use std::{
  alloc::{GlobalAlloc, Layout, System},
  cell::Cell,
  sync::atomic::{AtomicUsize, Ordering},
};

/// The allocator of each program that links this crate.
#[global_allocator]
static COUNTED: Counted = Counted;

/// The bytes that the process holds.
static LIVE: AtomicUsize = AtomicUsize::new(0);

/// The calls of the process that asked for memory.
static CALLS: AtomicUsize = AtomicUsize::new(0);

thread_local! {
  /// What this thread did.
  static HERE: Cell<Here> = const { Cell::new(Here { calls: 0, held: 0, most: 0 }) };
}

/// What one thread did.
#[derive(Clone, Copy)]
struct Here {
  /// Its calls that asked for memory.
  calls: usize,
  /// The bytes that it holds. A block that another thread frees counts on that thread, so this
  /// count can fall below zero.
  held: isize,
  /// The most bytes that it held since its last mark.
  most: isize,
}

/// The bytes that the process holds now: an exact count of the heap, where the resident size of a
/// process keeps each page that the allocator does not give back.
pub fn live() -> usize {
  LIVE.load(Ordering::Relaxed)
}

/// The calls that asked for memory since the process started, a growth in place among them.
pub fn calls() -> usize {
  CALLS.load(Ordering::Relaxed)
}

/// The calls of this thread that asked for memory since it started, a growth in place among them:
/// the cost of what runs on this thread alone, which no other thread moves.
pub fn calls_here() -> usize {
  HERE.get().calls
}

/// The bytes that this thread holds now, which become the most that it held: the start of a step.
pub fn mark() -> isize {
  let here = HERE.get();
  HERE.set(Here { most: here.held, ..here });
  here.held
}

/// The bytes that this thread holds now.
pub fn held() -> isize {
  HERE.get().held
}

/// The most bytes that this thread held since its last [`mark`].
pub fn most() -> isize {
  HERE.get().most
}

/// The allocator of the system, with its counts.
struct Counted;

#[expect(
  unsafe_code,
  reason = "a count of the heap wraps the allocator of the system, whose trait is unsafe"
)]
// SAFETY: each call goes to the allocator of the system with its own arguments, and the counts
// allocate nothing.
unsafe impl GlobalAlloc for Counted {
  unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
    // SAFETY: the caller keeps the contract of alloc, which is that of the system.
    let at = unsafe { System.alloc(layout) };
    asked(at, layout.size());
    at
  }

  unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
    // SAFETY: the caller keeps the contract of alloc_zeroed, which is that of the system.
    let at = unsafe { System.alloc_zeroed(layout) };
    asked(at, layout.size());
    at
  }

  unsafe fn dealloc(&self, at: *mut u8, layout: Layout) {
    moved(layout.size().wrapping_neg());
    // SAFETY: at came from the allocator of the system with this layout.
    unsafe { System.dealloc(at, layout) }
  }

  unsafe fn realloc(&self, at: *mut u8, layout: Layout, size: usize) -> *mut u8 {
    // SAFETY: at came from the allocator of the system with this layout, and the caller keeps the
    // contract of realloc.
    let grown = unsafe { System.realloc(at, layout, size) };
    asked(grown, size.wrapping_sub(layout.size()));
    grown
  }
}

/// Counts a call that asked for memory, and the bytes of the block that it got, less those of the
/// block that it gave back. A call that the system refused moves no byte.
fn asked(at: *mut u8, by: usize) {
  CALLS.fetch_add(1, Ordering::Relaxed);
  counted(|here| Here { calls: here.calls.wrapping_add(1), ..here });
  if !at.is_null() {
    moved(by);
  }
}

/// Moves the bytes held by a difference that wraps, so fewer bytes are a large one.
fn moved(by: usize) {
  LIVE.fetch_add(by, Ordering::Relaxed);
  counted(|here| {
    let held = here.held.wrapping_add_unsigned(by);
    Here { held, most: here.most.max(held), ..here }
  });
}

/// Changes the counts of this thread. A thread that ends frees its last blocks after its locals
/// went, and those count on the process alone.
fn counted(change: impl FnOnce(Here) -> Here) {
  HERE.try_with(|here| here.set(change(here.get()))).unwrap_or(());
}
