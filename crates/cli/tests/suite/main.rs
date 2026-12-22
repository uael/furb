//! The integration tests of the crate, one module for each part, in one binary: cargo links the
//! crate once for them, and runs the tests of every part at the same time.

use std::{
  fs, io,
  path::{Path, PathBuf},
};

use furb_host::built;

#[cfg(unix)]
#[path = "../../../../tests/common/pipes.rs"]
#[expect(clippy::expect_used, reason = "a test fails by a panic where its process fails")]
mod pipes;

#[path = "../../../../tests/common/tailscale.rs"]
mod tailscale;
#[path = "../../../../tests/common/yard.rs"]
mod yard;

mod found;
mod furb;
mod held;
mod host;
mod kills;
mod window;

/// The program furb of this build of the suite, at one hard link beside it that each test starts
/// and no test removes. A build of the tree, as `cargo build` or the wheel that `uv sync` builds,
/// puts another program at the path that cargo gives while the suite runs, and a daemon follows a
/// new program at its path: it would hand its lives over in the middle of the test.
///
/// The link stands outside the folder of each test, since macOS checks a program at its start, for
/// about 1 s when the program is new, and reads it by any of its links. When a test that ends
/// removes that link, the system ends the start of another test with SIGKILL, which says nothing.
/// The next start also waits for a new check. A system that refuses the link, as a disk with no
/// hard links, runs the program at its path.
fn program() -> PathBuf {
  let made = Path::new(env!("CARGO_BIN_EXE_furb"));
  linked(made).unwrap_or_else(|_refused| made.to_owned())
}

/// The link of a program in a folder that the build of the program names. The test that makes it
/// removes the links of the builds before, since each keeps a whole program on the disk.
fn linked(made: &Path) -> io::Result<PathBuf> {
  let (Some(build), Some(name)) = (built(made), made.file_name()) else {
    return Err(io::ErrorKind::NotFound.into());
  };
  let tested = made.with_file_name("tested");
  let folder = tested.join(build);
  let link = folder.join(name);
  if link.is_file() {
    return Ok(link);
  }
  fs::create_dir_all(&folder)?;
  match fs::hard_link(made, &link) {
    Err(no) if no.kind() == io::ErrorKind::AlreadyExists => return Ok(link),
    done => done?,
  }
  for before in fs::read_dir(&tested)? {
    let before = before?.path();
    if before != folder {
      drop(fs::remove_dir_all(before));
    }
  }
  Ok(link)
}
