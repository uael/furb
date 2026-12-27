//! The furb of before: a copy of all with which this one serves, for when a newer one does not start. `furb_protocol::join` starts it then.

use furb_machine::{At as _, Fault, Result, files::{digest, there}};
use std::{fs, path::{Path, PathBuf}, time::SystemTime};

/// What furb runs with, below its folder.
const TEXTS: [&str; 4] = ["crates/furb-agent/text", "crates/furb-agent/interpreter/kernel.py", "crates/furb-client/widgets", "kits"];

/// Which file stands at a path, by its size and its time, so a build that takes its place is seen.
pub(crate) fn stamp(path: &Path) -> Option<(u64, SystemTime)> { fs::metadata(path).ok().and_then(|one| Some((one.len(), one.modified().ok()?))) }

/// Each file at or below a path, with its place in the copy. What git keeps there is none of it, nor what Python makes.
pub(crate) fn below(from: PathBuf, to: PathBuf, all: &mut Vec<(PathBuf, PathBuf)>) -> Result<()> {
  if from.is_dir() {
    for one in fs::read_dir(&from).at(&from)? {
      let name = one?.file_name();
      if !name.as_encoded_bytes().starts_with(b".") && name != "__pycache__" {
        below(from.join(&name), to.join(&name), all)?;
      }
    }
  } else if from.is_file() {
    all.push((from, to));
  }
  // A link can lead back to where it stands.
  if all.len() > 10_000 { Err(Fault("more than 10,000 files lie in one folder".to_owned())) } else { Ok(()) }
}

/// All with which a furb runs, and what tells it from another one.
pub(crate) struct Furb {
  /// Each file, with its place in the copy.
  all: Vec<(PathBuf, PathBuf)>,
  mark: String,
}

impl Furb {
  pub(crate) fn stands(root: &Path, program: &Path, interpreter: &Path) -> Result<Self> {
    let mut all = vec![(program.to_owned(), "furb".into())];
    for text in TEXTS {
      below(root.join(text), text.into(), &mut all)?;
    }
    all.extend(["interpreter.wasm", "library.json"].map(|name| (interpreter.join(name), Path::new("interpreter").join(name))));
    let mark: Vec<String> = all.iter().map(|(from, to)| format!("{} {:?}", to.display(), stamp(from))).collect();
    Ok(Self { mark: digest(mark.join("\n").as_bytes()), all })
  }
}

/// Copies the furb that serves, as it stood at its start, into `before`, unless it stands there already or is that one. Once another build landed over it
/// nothing is copied: nobody has seen that one serve.
pub(crate) fn keeps(home: &Path, root: &Path, program: &Path, interpreter: &Path, serves: Furb) -> Result<()> {
  let (before, new, old) = (home.join("before"), home.join("before.new"), home.join("before.old"));
  if fs::canonicalize(&before).is_ok_and(|before| root.starts_with(before)) {
    return Ok(());
  }
  let Furb { all, mark } = serves;
  let other = || Furb::stands(root, program, interpreter).map_or(true, |now| now.mark != mark);
  if fs::read_to_string(before.join("mark")).is_ok_and(|was| was == mark) || other() {
    return Ok(());
  }
  // It makes no home that somebody deleted.
  there(fs::remove_dir_all(&new)).and_then(|_| fs::create_dir(&new)).at(&new)?;
  for (from, to) in all {
    let to = new.join(to);
    to.parent().map_or(Ok(()), fs::create_dir_all).at(&to)?;
    fs::copy(&from, &to).at(&from)?;
  }
  // It can land while this copies.
  if other() {
    return fs::remove_dir_all(&new).at(&new);
  }
  fs::write(new.join("mark"), &mark).at(&new)?;
  there(fs::remove_dir_all(&old)).at(&old)?;
  there(fs::rename(&before, &old)).at(&before)?;
  fs::rename(&new, &before).at(&new)?;
  there(fs::remove_dir_all(&old)).map(drop).at(&old)
}

#[cfg(test)]
mod tests {
  use super::*;
  use std::{env, process};

  #[test]
  fn only_a_furb_that_served_is_kept() -> Result<()> {
    let home = env::temp_dir().join(format!("furb-before-{}", process::id()));
    let root = home.join("root");
    let (program, interpreter) = (root.join("furb"), root.join("interpreter"));
    for path in TEXTS.into_iter().chain(["furb", "interpreter/interpreter.wasm", "interpreter/library.json"]) {
      let path = root.join(path);
      fs::create_dir_all(path.parent().unwrap_or(&root))?;
      fs::write(&path, "one")?;
    }
    let stands = || Furb::stands(&root, &program, &interpreter);
    let keep = |serves| keeps(&home, &root, &program, &interpreter, serves);
    let first = stands()?;
    fs::write(&program, "newer")?;
    keep(first)?;
    assert!(!home.join("before").exists(), "one that nobody saw serve is kept");
    keep(stands()?)?;
    let third = stands()?;
    fs::write(root.join(TEXTS[0]), "next")?;
    keep(third)?;
    let kept = |name: &str| fs::read_to_string(home.join("before").join(name));
    assert!(kept("furb")? == "newer" && kept(TEXTS[0])? == "one", "it is not the one that served");
    fs::remove_dir_all(&home)?;
    assert!(keep(stands()?).is_err() && !home.exists(), "a home that somebody deleted is there again");
    Ok(())
  }
}
