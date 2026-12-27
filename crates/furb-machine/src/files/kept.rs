//! The files that furb makes for itself alone: how one says what it is, and what happens to another file in its place.

use crate::files::{FRONT, Kept, Kind, whole::{aside, replace, there}};
use memmap2::MmapMut;
use std::{fs, io::{self, Read as _}, path::Path};

/// The first line. Its own length depends on the kind alone, so a file can say how much follows it.
fn head(kind: Kind, size: usize) -> String {
  format!("furb {} {} {size:012}\n", kind.name, kind.version)
}

pub(crate) fn kept(path: &Path, kind: Kind) -> io::Result<Option<Kept>> {
  let Some(mut file) = there(fs::File::open(path))? else { return Ok(None) };
  let mut front = Vec::with_capacity(FRONT);
  file.by_ref().take(FRONT as u64).read_to_end(&mut front)?;
  let all = usize::try_from(file.metadata()?.len()).map_err(io::Error::other)?;
  let size = all.saturating_sub(FRONT);
  if size > 0 && let Some(rest) = front.strip_prefix(head(kind, all - head(kind, 0).len()).as_bytes()) {
    let note = rest.split(|byte| *byte == b'\n').next().unwrap_or_default();
    return Ok(Some(Kept { note: String::from_utf8_lossy(note).into_owned(), file, size }));
  }
  // A second furb that begins at the same moment can have set it aside already.
  there(aside(path, path))?;
  Ok(None)
}

pub(crate) fn keep(path: &Path, kind: Kind, note: &str, text: &[u8]) -> io::Result<()> {
  kept(path, kind)?;
  let front = format!("{}{note}\n", head(kind, FRONT + text.len() - head(kind, 0).len()));
  assert!(front.len() <= FRONT && !note.contains('\n'), "a note is one line that fits before the text");
  // It is mapped, since macOS counts a large buffer that was freed as held for good.
  let mut all = MmapMut::map_anon(FRONT + text.len())?;
  let (first, rest) = all.split_at_mut(FRONT);
  first.split_at_mut(front.len()).0.copy_from_slice(front.as_bytes());
  rest.copy_from_slice(text);
  replace(path, &all)
}
