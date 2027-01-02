//! What all commands of a person hold together. Who guards a command writes into one file what that one holds, and reads there what the
//! others hold. So the bound for all needs no process of its own, and it holds while no daemon runs.

use crate::{base::opened, job::processes::Leader};
use rustix::process::getpid;
use std::{fs::File, io::{self, Read as _, Seek as _}, iter::zip, os::unix::fs::FileExt as _, path::Path, thread, time::Duration};

/// A row names the process that guards a command by its number and birth, and behind them what the command holds. With no birth it is free.
const ROW: usize = 20;
const BORN: u64 = 4;
const HOLDS: u64 = 12;
/// A change of less than this is not written down, so what rests costs the disk nothing.
const LITTLE: u64 = 1 << 24;

pub(crate) struct Together {
  file: File,
  at: u64,
  said: u64,
}

impl Together {
  /// Takes the first free row, or one whose process is gone. It fails while somebody else takes one: he can stand still for ever with that
  /// lock, and who waited for him would hear neither a stop nor the end of his own command.
  pub(crate) fn open(path: &Path) -> io::Result<Self> {
    let mut file = opened(path)?;
    // Two that begin at the same moment would take the same one.
    file.try_lock()?;
    let rows = rows(&mut file)?;
    let at = (rows.iter().position(|(of, _)| !of.signed()).unwrap_or(rows.len()) * ROW) as u64;
    file.write_all_at(&[&Leader::of(getpid()).tells()[..], &[0; 8]].concat(), at)?;
    file.unlock()?;
    Ok(Self { file, at, said: 0 })
  }

  /// What `fits` makes of what all others hold, and those that hold less by what stands there. Who has to go drops this first, so he counts
  /// for no other one. Of two that see each other at one moment the second can have room behind the first, so each asks again alone. Who
  /// stands still with that lock keeps nobody.
  pub(crate) fn judges<T, E>(&mut self, holds: u64, fits: impl Fn((u64, u64)) -> Result<T, E>) -> io::Result<Result<T, E>> {
    let first = fits(self.says(holds)?);
    if first.is_ok() || (0..50).all(|_| self.file.try_lock().is_err() && { thread::sleep(Duration::from_millis(1)); true }) {
      return Ok(first);
    }
    let alone = fits(self.says(holds)?);
    if alone.is_ok() {
      self.file.unlock()?;
    }
    Ok(alone)
  }

  fn says(&mut self, holds: u64) -> io::Result<(u64, u64)> {
    if self.said.abs_diff(holds) > LITTLE {
      self.file.write_all_at(&holds.to_le_bytes(), self.at + HOLDS)?;
      self.said = holds;
    }
    let others = zip(rows(&mut self.file)?, (0..).step_by(ROW)).filter(|((of, held), at)| *held > 0 && *at != self.at && of.signed());
    Ok(others.fold((0, 0), |(all, less), ((_, held), at)| (all + held, less + if (held, at) < (self.said, self.at) { held } else { 0 })))
  }
}

impl Drop for Together {
  fn drop(&mut self) { let _stands = self.file.write_all_at(&[0; 16], self.at + BORN); }
}

fn rows(file: &mut File) -> io::Result<Vec<(Leader, u64)>> {
  let mut all = Vec::new();
  file.rewind()?;
  file.read_to_end(&mut all)?;
  Ok(all.as_chunks::<ROW>().0.iter().filter_map(|row| Some((Leader::told(row)?, u64::from_le_bytes(*row.last_chunk()?)))).collect())
}
