//! The memory of a test: the allocator of the system, which counts the bytes that each thread holds
//! and the most that it held since a mark, so a test bounds what one step holds at once.

use std::{
  alloc::{GlobalAlloc, Layout, System},
  cell::Cell,
};

/// The allocator of the system, which counts on each thread what it allocates and frees.
pub(crate) struct Counted;

thread_local! {
  /// The bytes that this thread holds, and the most that it held since its last mark. A block
  /// that another thread frees counts on that thread, so a count can fall below zero.
  static HELD: Cell<(isize, isize)> = const { Cell::new((0, 0)) };
}

/// The bytes of a block, as a count.
fn bytes(size: usize) -> isize {
  isize::try_from(size).unwrap_or(isize::MAX)
}

/// The count of this thread, moved by `by` bytes.
fn count(by: isize) {
  // A thread that ends frees its last blocks after its locals went, and those count nowhere.
  HELD
    .try_with(|held| {
      let (now, most) = held.get();
      let now = now.saturating_add(by);
      held.set((now, most.max(now)));
    })
    .unwrap_or(());
}

/// The bytes that this thread holds now, which become the most that it held: the start of a step.
pub(crate) fn mark() -> isize {
  HELD.with(|held| {
    let (now, _) = held.get();
    held.set((now, now));
    now
  })
}

/// The bytes that this thread holds now.
pub(crate) fn held() -> isize {
  HELD.with(|held| held.get().0)
}

/// The most bytes that this thread held since its last mark.
pub(crate) fn most() -> isize {
  HELD.with(|held| held.get().1)
}

#[expect(
  unsafe_code,
  reason = "a global allocator implements GlobalAlloc, which is an unsafe trait"
)]
// SAFETY: each method gives its call to `System` as it came, so each block keeps the contract of
// the allocator of the system, and the count reads and writes a cell of this thread alone.
unsafe impl GlobalAlloc for Counted {
  unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
    count(bytes(layout.size()));
    // SAFETY: the caller gives a layout of a size that is not zero, as `GlobalAlloc::alloc` asks.
    unsafe { System.alloc(layout) }
  }

  unsafe fn alloc_zeroed(&self, layout: Layout) -> *mut u8 {
    count(bytes(layout.size()));
    // SAFETY: the caller gives a layout of a size that is not zero, as `GlobalAlloc::alloc` asks.
    unsafe { System.alloc_zeroed(layout) }
  }

  unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
    count(-bytes(layout.size()));
    // SAFETY: `ptr` is a block that this allocator gave from `System` with `layout`.
    unsafe { System.dealloc(ptr, layout) }
  }

  unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
    count(bytes(new_size).saturating_sub(bytes(layout.size())));
    // SAFETY: `ptr` is a block that this allocator gave from `System` with `layout`, and the caller
    // gives a new size that is not zero and that rounds up to no more than `isize::MAX`.
    unsafe { System.realloc(ptr, layout, new_size) }
  }
}
