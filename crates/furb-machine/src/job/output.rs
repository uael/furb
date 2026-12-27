//! What a command wrote, for a reader that takes no more than it can hold.

use std::{fs, io::{self, Read as _, Seek as _, SeekFrom, Write as _}, os::unix::fs::FileExt as _, path::Path};

use crate::job::{Output, Tail};

/// More of an output than this enters no agent.
const MOST: u64 = 1 << 20;

pub(crate) fn output(path: &Path) -> Output {
  let read = || -> io::Result<Output> {
    let mut file = fs::File::open(path)?;
    let size = file.metadata()?.len();
    let (mut bytes, cut) = (Vec::new(), size > MOST);
    if cut {
      (&file).take(MOST / 2).read_to_end(&mut bytes)?;
      write!(bytes, "\n[{} bytes left out: all of it stands in {}]\n", size - MOST, path.display())?;
      file.seek(SeekFrom::Start(size - MOST / 2))?;
    }
    file.take(if cut { MOST / 2 } else { u64::MAX }).read_to_end(&mut bytes)?;
    Ok(Output { text: String::from_utf8_lossy(&bytes).into_owned(), cut })
  };
  read().unwrap_or_else(|why| Output { text: format!("[{}: {why}]", path.display()), cut: false })
}

pub(crate) fn look(tail: &mut Tail) { tail.1 = tail.0.metadata().map_or(tail.1, |is| is.len()); }

pub(crate) fn more(tail: &Tail, from: u64) -> Option<(String, u64)> {
  // Most calls find nothing new, and then no room is taken.
  if tail.1 <= from {
    return None;
  }
  let mut bytes = vec![0; 64 << 10];
  let size = tail.0.read_at(&mut bytes, from).ok()?;
  bytes.truncate(size);
  let torn = bytes.utf8_chunks().last().map_or(&[][..], |last| last.invalid());
  if str::from_utf8(torn).is_err_and(|why| why.error_len().is_none()) {
    bytes.truncate(bytes.len() - torn.len());
  }
  let upto = from + u64::try_from(bytes.len()).ok()?;
  (upto > from).then(|| (String::from_utf8_lossy(&bytes).into_owned(), upto))
}
