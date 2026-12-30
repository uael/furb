use crate::files::Places;
use std::path::{Path, PathBuf};

pub(crate) fn real(places: &Places, cwd: &str, path: &str) -> PathBuf {
  for (mark, root) in [("furb:/", &places.furb), ("$FURB_ROOT", &places.furb), ("$FURB_HOME", &places.kept), ("~", &places.home)].into_iter().chain(places.own.as_ref().map(|own| ("$TMPDIR", own))) {
    if let Ok(rest) = Path::new(path).strip_prefix(mark) {
      return root.join(rest).components().collect();
    }
  }
  if matches!(cwd, "." | "") { places.folder.join(path) } else { real(places, ".", cwd).join(path) }
}

pub(crate) fn short(home: &Path, path: &Path) -> String {
  let at = path.strip_prefix(home).map_or_else(|_| path.to_owned(), |rest| Path::new("~").join(rest));
  at.components().collect::<PathBuf>().display().to_string()
}
