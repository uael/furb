//! Which pages of a mapped file this process wrote since, as the system knows it.

use rustix::param::page_size;

pub(crate) fn written(memory: &[u8], part: usize) -> Vec<bool> {
  let size = page_size();
  let pages = if memory.as_ptr().addr().is_multiple_of(size) { pages(memory, size) } else { None }.unwrap_or_default();
  (0..memory.len().div_ceil(part)).map(|at| pages.get(at * part / size).copied().unwrap_or(true)).collect()
}

/// The marks of `sys/mman.h` that no page of a file has: one that went to the swap, a copy, and one with no file.
#[cfg(target_os = "macos")]
const OWN: u8 = 0x20 | 0x40 | 0x80;

#[cfg(target_os = "macos")]
fn pages(memory: &[u8], size: usize) -> Option<Vec<bool>> {
  let mut marks = vec![0_u8; memory.len().div_ceil(size)];
  // SAFETY: It reads no byte of this memory, which is mapped while the slice stands and begins at a page. It writes one byte for each
  // of its pages, and `marks` has as many.
  #[expect(unsafe_code, reason = "to find what changed by each byte read 250 MB/s for 60 agents, and no safe call asks the system")]
  let got = unsafe { libc::mincore(memory.as_ptr().cast(), memory.len(), marks.as_mut_ptr().cast()) };
  (got == 0).then(|| marks.iter().map(|mark| mark & OWN != 0).collect())
}

/// Linux keeps a number of 64 bits for each page: the first bit says that it is in memory, the second in the swap, and the third that
/// it is one of a file.
#[cfg(target_os = "linux")]
fn pages(memory: &[u8], size: usize) -> Option<Vec<bool>> {
  use std::{fs::File, os::unix::fs::FileExt};
  let mut marks = vec![0_u8; memory.len().div_ceil(size) * 8];
  File::open("/proc/self/pagemap").ok()?.read_exact_at(&mut marks, (memory.as_ptr().addr() / size * 8) as u64).ok()?;
  Some(marks.as_chunks().0.iter().map(|mark| matches!(u64::from_ne_bytes(*mark) >> 61, 0b010 | 0b100 | 0b110)).collect())
}
