//! What all commands of a person hold together. Each supervisor writes into one file what its own command holds, and reads there what the others hold. So the bound
//! for all needs no process of its own, and it holds while no daemon runs.

use crate::{base::opened, job::processes::Leader};
use rustix::process::getpid;
use std::{fs::File, io::{self, Read as _, Seek as _}, os::unix::fs::FileExt as _, path::Path};

/// A row names a supervisor by its number and its birth, and says behind them what its command holds.
const ROW: usize = 20;
const HOLDS: u64 = 12;
/// A change of less than this is not written down, so what rests costs the disk nothing.
const LITTLE: u64 = 1 << 24;

pub(crate) struct Together {
  file: File,
  at: u64,
  said: u64,
}

impl Together {
  /// Takes the first row whose supervisor is gone.
  pub(crate) fn open(path: &Path) -> io::Result<Self> {
    let (mut file, own) = (opened(path)?, Leader::of(getpid()));
    // Two that begin at the same moment would take the same one.
    file.lock()?;
    let rows = rows(&mut file)?;
    let at = (rows.iter().position(|(of, _)| of.id == own.id || !of.signed()).unwrap_or(rows.len()) * ROW) as u64;
    file.write_all_at(&[&own.tells()[..], &[0; 8]].concat(), at)?;
    file.unlock()?;
    Ok(Self { file, at, said: 0 })
  }

  /// Says what this command holds, and gives what each other one holds, with the number of its supervisor.
  pub(crate) fn says(&mut self, holds: u64) -> io::Result<Vec<(u64, i32)>> {
    if self.said.abs_diff(holds) > LITTLE || holds == 0 {
      self.file.write_all_at(&holds.to_le_bytes(), self.at + HOLDS)?;
      self.said = holds;
    }
    Ok(rows(&mut self.file)?.into_iter().filter(|(of, holds)| *holds > 0 && of.id != getpid() && of.signed()).map(|(of, holds)| (holds, of.id.as_raw_pid())).collect())
  }
}

fn rows(file: &mut File) -> io::Result<Vec<(Leader, u64)>> {
  let mut all = Vec::new();
  file.rewind()?;
  file.read_to_end(&mut all)?;
  Ok(all.as_chunks::<ROW>().0.iter().filter_map(|row| Some((Leader::told(row)?, u64::from_le_bytes(*row.last_chunk()?)))).collect())
}
