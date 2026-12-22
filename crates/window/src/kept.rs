//! What the window keeps in files of its own: the cards that it saw, which the next window shows
//! in its first frame before a machine answers, and the drafts that the operator emptied.

use std::{
  fs, io,
  path::{Path, PathBuf},
  process,
  sync::atomic::{AtomicU64, Ordering},
};

use serde::{Serialize, de::DeserializeOwned};

/// What a file kept. A file that is missing, or that this build cannot read, keeps nothing: the
/// machines tell their cards again.
pub(crate) fn kept<T: DeserializeOwned + Default>(file: &Path) -> T {
  held(file).unwrap_or_default()
}

/// What a file kept, or none for a file that is missing or that this build cannot read.
pub(crate) fn held<T: DeserializeOwned>(file: &Path) -> Option<T> {
  fs::read(file).ok().and_then(|text| serde_json::from_slice(&text).ok())
}

/// The count of the writes of this window, which names the temporary file of each.
static WRITES: AtomicU64 = AtomicU64::new(0);

/// A value kept in a file. The file takes its place whole, so no window reads half of it. Each
/// write goes through a temporary file of its own, named by the process and the count of its
/// writes, so two windows that keep the same file at once never take the file of each other.
pub(crate) fn keep(file: &Path, value: &impl Serialize) -> io::Result<()> {
  if let Some(folder) = file.parent() {
    fs::create_dir_all(folder)?;
  }
  let new = file.with_extension(format!(
    "{}.{}.new",
    process::id(),
    WRITES.fetch_add(1, Ordering::Relaxed)
  ));
  let written = fs::write(&new, serde_json::to_vec(value)?).and_then(|()| fs::rename(&new, file));
  if written.is_err() {
    fs::remove_file(&new).ok();
  }
  written
}

/// The file of the drafts that the operator emptied, beside the file of the cards.
pub(crate) fn stash_of(cards: &Path) -> PathBuf {
  cards.with_file_name("stash.json")
}
