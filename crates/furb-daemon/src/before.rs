//! The furb of before: a copy of all with which this one serves, for when a newer one does not start. `furb_protocol::join` starts it then.

use furb_machine::{At as _, Fault, Result, files::{digest, there}};
use rustix::fs::sync;
use std::{fs, path::{Path, PathBuf}, time::SystemTime};

const TEXTS: [&str; 7] = ["version", "crates/furb-daemon/bin", "crates/furb-agent/text", "crates/furb-agent/interpreter/kernel.py", "crates/furb-agent/interpreter/crosses.py", "crates/furb-client/widgets", "kits"];

/// Which file stands at a path, by its size and its time, so a build that takes its place is seen.
pub(crate) fn stamp(at: &Path) -> Option<(u64, SystemTime)> { let one = fs::metadata(at).ok()?; Some((one.len(), one.modified().ok()?)) }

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

/// Copies files to their places in a folder. One that goes meanwhile is none of it.
pub(crate) fn copies(all: &[(PathBuf, PathBuf)], folder: &Path) -> Result<()> {
  for (from, to) in all {
    // Level by level: `create_dir_all` brings back a home that somebody deleted meanwhile.
    let mut at = folder.to_owned();
    for one in to.parent().into_iter().flat_map(Path::components) {
      at.push(one);
      fs::create_dir(&at).or_else(|why| if at.is_dir() { Ok(()) } else { Err(why) }).at(&at)?;
    }
    let to = folder.join(to);
    there(fs::copy(from, &to)).at(from)?;
  }
  Ok(())
}

pub(crate) struct Furb {
  all: Vec<(PathBuf, PathBuf)>,
  mark: String,
}

impl Furb {
  pub(crate) fn stands(root: &Path, program: &Path, interpreter: &Path) -> Result<Self> {
    let mut all = vec![(program.to_owned(), "furb".into())];
    for text in TEXTS {
      below(root.join(text), text.into(), &mut all)?;
    }
    // Also what is compiled from it, or the way back would wait for that. In a tree archives lie beside it, which are none of furb.
    for one in fs::read_dir(interpreter).at(interpreter)? {
      let name = PathBuf::from(one?.file_name());
      if name.extension().is_some_and(|end| end == "wasm" || end == "json" || end == "cwasm") {
        all.push((interpreter.join(&name), Path::new("interpreter").join(name)));
      }
    }
    let mark: Vec<String> = all.iter().map(|(from, to)| format!("{} {:?}", to.display(), stamp(from))).collect();
    Ok(Self { mark: digest(mark.join("\n").as_bytes()), all })
  }
}

/// Copies the furb that serves, as it stood at its start, into `before`, unless it stands there already or is that one. Once another build
/// landed over it nothing is kept: nobody has seen that one serve.
pub(crate) fn keeps(home: &Path, root: &Path, program: &Path, interpreter: &Path, serves: Furb) -> Result<()> {
  let (before, new, old) = (home.join("before"), home.join("before.new"), home.join("before.old"));
  let Furb { all, mark } = serves;
  if before.canonicalize().is_ok_and(|at| root.starts_with(at)) || fs::read_to_string(before.join("mark")).is_ok_and(|was| was == mark) {
    return Ok(());
  }
  // It makes no home that somebody deleted.
  there(fs::remove_dir_all(&new)).and_then(|_| fs::create_dir(&new)).at(&new)?;
  copies(&all, &new).inspect_err(|_| drop(fs::remove_dir_all(&new)))?;
  // It can land also while this copies.
  if Furb::stands(root, program, interpreter).map_or(true, |now| now.mark != mark) {
    return fs::remove_dir_all(&new).at(&new);
  }
  fs::write(new.join("mark"), &mark).at(&new)?;
  sync(); // a power cut behind the rename left files with no byte in them under their last name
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
    let at = env::temp_dir().join(format!("furb-before-{}", process::id()));
    let (home, root) = (at.join("home"), at.join("root"));
    fs::create_dir_all(&home)?;
    let (program, interpreter) = (root.join("furb"), root.join("interpreter"));
    for path in TEXTS.into_iter().chain(["furb", "interpreter/interpreter.wasm", "interpreter/made.cwasm"]) {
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
    assert_eq!(kept("interpreter/made.cwasm")?, "one", "the way back compiles for seconds");
    keep(stands()?)?;
    assert_eq!(kept(TEXTS[0])?, "next", "a newer one that served takes its place");
    fs::remove_dir_all(&home)?;
    assert!(keep(stands()?).is_err() && !home.exists(), "a home that somebody deleted is there again");
    let copied = copies(&[(program.clone(), "interpreter/furb".into())], &home);
    assert!(copied.is_err() && !home.exists(), "one that was deleted while furb copied is there again");
    fs::remove_dir_all(&at)?;
    Ok(())
  }
}
