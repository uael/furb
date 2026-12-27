//! The paths that a word of a person can mean.

use crate::kits::runs;
use furb_machine::files::Places;
use std::{collections::BTreeSet, fs, path::Path, process::Command, time::Duration};

/// So many paths a face gets.
const MOST: usize = 100;
/// So many entries of a folder with no repository are looked at.
const WALK: usize = 20_000;

/// The best paths for a word, each as one can write it there: what a folder holds when the word names one, else all below `cwd` that fit.
pub(crate) fn paths(places: &Places, cwd: &Path, word: &str, folders: bool) -> Vec<String> {
  let (head, last) = word.rfind('/').map_or(("", word), |at| word.split_at(at + 1));
  let base = places.real(&cwd.to_string_lossy(), if head.is_empty() { "." } else { head });
  let inside = inside(&base).into_iter().filter(|one| !one.starts_with('.') || last.starts_with('.')).map(|one| format!("{head}{one}"));
  let all: Vec<String> = if head.is_empty() && !word.is_empty() { below(cwd) } else { inside.collect() };
  let mut fits: Vec<(usize, String)> = all.into_iter().filter(|one| !folders || one.ends_with('/')).filter_map(|one| Some((rank(one.strip_prefix(head)?, last)?, one))).collect();
  fits.sort_by(|(one, a), (other, b)| (one, a.len(), a).cmp(&(other, b.len(), b)));
  fits.into_iter().map(|(_, one)| one).take(MOST).collect()
}

/// How well a word fits a path: the lower the better.
fn rank(path: &str, word: &str) -> Option<usize> {
  let (path, word) = (path.to_lowercase(), word.to_lowercase());
  let name = path.trim_end_matches('/').rsplit('/').next().unwrap_or_default();
  let mut rest = path.chars();
  let fits = [name == word, name.starts_with(&word), name.contains(&word), path.contains(&word), word.chars().all(|sign| rest.any(|one| one == sign))];
  fits.iter().position(|fits| *fits)
}

/// The names in a folder, each folder with a slash at its end.
fn inside(folder: &Path) -> Vec<String> {
  fs::read_dir(folder).into_iter().flatten().filter_map(|one| {
    let one = one.ok()?;
    Some(format!("{}{}", one.file_name().to_str()?, if one.path().is_dir() { "/" } else { "" }))
  }).collect()
}

/// Each file and folder below one: what git knows and what it does not ignore, or with no repository the first ones that a walk finds.
fn below(folder: &Path) -> Vec<String> {
  let listed = runs(Command::new("git").args(["ls-files", "-z", "-co", "--exclude-standard"]).current_dir(folder), "", Duration::from_secs(5));
  let files = listed.map_or_else(|_| walked(folder), |all| all.split('\0').filter(|one| !one.is_empty()).map(str::to_owned).collect());
  let mut all = BTreeSet::new();
  for file in files {
    for (at, _) in file.match_indices('/') {
      all.extend(file.get(..=at).map(str::to_owned));
    }
    all.insert(file);
  }
  all.into_iter().collect()
}

fn walked(folder: &Path) -> Vec<String> {
  let shown = |one: &String| !one.starts_with('.') && one != "node_modules/" && one != "target/";
  let near = |at: &str| inside(&folder.join(at)).into_iter().filter(shown).map(|one| format!("{at}{one}")).collect::<Vec<_>>();
  let (mut all, mut n) = (near(""), 0);
  // What stands near comes first, so one project with many files hides no other.
  while let Some(at) = all.get(n).filter(|_| all.len() <= WALK) {
    let more = if at.ends_with('/') { near(at) } else { Vec::new() };
    all.extend(more);
    n += 1;
  }
  all
}
