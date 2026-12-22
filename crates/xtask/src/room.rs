//! The room that a build needs on its disk. A build that fills the disk stops each other work of
//! the machine, and the life of a session with it, so a task that starts one looks first.

use std::path::Path;

#[cfg(unix)]
use rustix::fs::statvfs;

use crate::{Fault, budget, git};

/// Refuse a build in the folder `at`, made or not, when its disk has less room than `room_gb` of
/// `crates/xtask/budgets.toml`, and name each tree of the clone that holds a build. It removes
/// none: only the one who works in a tree knows that its build can go.
pub(crate) fn kept(root: &Path, at: &Path) -> Result<(), Fault> {
  let Some(need) = budget::room(root)? else { return Ok(()) };
  let Some(free) = at.ancestors().find_map(free).filter(|free| *free < need) else {
    return Ok(());
  };
  let listed = git(root, &["worktree", "list", "--porcelain"])?;
  let trees = listed.lines().filter_map(|line| line.strip_prefix("worktree "));
  let built: Vec<&str> = trees.filter(|tree| Path::new(tree).join("target").is_dir()).collect();
  Err(Fault::Full { path: at.to_owned(), free, need, built: built.join(", ") })
}

/// The whole GB that a user can still write on the disk of a folder, none when it does not stand.
#[cfg(unix)]
fn free(at: &Path) -> Option<u64> {
  let disk = statvfs(at).ok()?;
  Some(disk.f_bavail.saturating_mul(disk.f_frsize) >> 30)
}

/// No task reads the room of a disk on Windows, so a build there starts whatever it is.
#[cfg(not(unix))]
fn free(_: &Path) -> Option<u64> {
  None
}
