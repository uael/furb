//! The task `pins`, for the kits that furb carries and that stand in a repository of their own.
//!
//! The folder of such a kit in `.agents/skills` is a copy, which the crate, the suite and the laws
//! of furb read with no network. `.agents/skills/pins.toml` names the repository of each, its
//! commit and the sha256 of each file, so a change of a copy that its repository does not hold
//! fails before it lands.

use std::{
  collections::{BTreeMap, BTreeSet},
  fs,
  io::{self, Read as _},
  path::Path,
  process::ExitCode,
};

use serde::{Deserialize, Serialize};
use sha2::{Digest as _, Sha256};
use tar::{Archive, EntryType};

use crate::Fault;

const KITS: &str = ".agents/skills";
const PINS: &str = ".agents/skills/pins.toml";

/// A kit at a commit of its repository.
#[derive(Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
struct Pin {
  /// The URL that git fetches.
  source: String,
  /// The full hash of the commit, since a branch or a tag can move.
  commit: String,
  /// The sha256 of each file of the copy, by its path in the folder of the kit. A pin that a person
  /// adds holds none until a fetch writes them.
  #[serde(default)]
  files: BTreeMap<String, String>,
}

/// Name each file of a copy that is not as its pin names it, and fail when one stands: a file that
/// changed, one that is gone, and one that the pin does not hold. A file that git ignores is none.
pub(crate) fn check(root: &Path) -> Result<ExitCode, Fault> {
  let (_, pins) = read(root)?;
  let mut code = ExitCode::SUCCESS;
  for (kit, pin) in &pins {
    let home = format!("{KITS}/{kit}");
    let wrong = differing(root, &home, pin)?;
    if !wrong.is_empty() {
      code = ExitCode::FAILURE;
      for file in &wrong {
        eprintln!("{home}/{file} is not as its pin names it");
      }
      eprintln!(
        "{home} is a copy of {}: change the kit there, name the new commit in {PINS}, then run \
         cargo xtask pins --fetch",
        pin.source
      );
    }
  }
  Ok(code)
}

/// Write each kit at the commit of its pin over its copy, and the sha256 of each file in the pin. A
/// file that the pin held and that the commit lacks goes.
pub(crate) fn fetch(root: &Path) -> Result<ExitCode, Fault> {
  let (head, mut pins) = read(root)?;
  // Each kit comes before the first write, so a fetch that fails changes no copy.
  let kits = pins.values().map(|pin| archived(root, pin)).collect::<Result<Vec<_>, _>>()?;
  for ((kit, pin), files) in pins.iter_mut().zip(kits) {
    let home = root.join(KITS).join(kit);
    for gone in pin.files.keys().filter(|file| !files.contains_key(*file)) {
      let path = home.join(gone);
      if let Err(source) = fs::remove_file(&path)
        && source.kind() != io::ErrorKind::NotFound
      {
        return Err(Fault::Read { path, source });
      }
    }
    for (file, bytes) in &files {
      let path = home.join(file);
      path
        .parent()
        .map_or(Ok(()), fs::create_dir_all)
        .and_then(|()| fs::write(&path, bytes))
        .map_err(|source| Fault::Read { path, source })?;
    }
    pin.files = files.into_iter().map(|(file, bytes)| (file, digest(&bytes))).collect();
  }
  let text = format!("{head}\n{}", toml::to_string(&pins)?);
  let path = root.join(PINS);
  fs::write(&path, text).map_err(|source| Fault::Read { path, source })?;
  Ok(ExitCode::SUCCESS)
}

/// The comment at the head of the file of the pins, and the pin of each kit by its name.
fn read(root: &Path) -> Result<(String, BTreeMap<String, Pin>), Fault> {
  let path = root.join(PINS);
  let text = fs::read_to_string(&path).map_err(|source| Fault::Read { path, source })?;
  let pins: BTreeMap<String, Pin> = toml::from_str(&text)?;
  let full =
    |pin: &Pin| pin.commit.len() == 40 && pin.commit.chars().all(|c| c.is_ascii_hexdigit());
  if let Some((kit, pin)) = pins.iter().find(|(_, pin)| !full(pin)) {
    return Err(Fault::Unpinned { kit: kit.clone(), commit: pin.commit.clone() });
  }
  let head = text.split_inclusive('\n').take_while(|line| line.starts_with('#')).collect();
  Ok((head, pins))
}

/// Each file of the folder of a kit that git holds or would add, and each one that the pin names,
/// whose sha256 is not the one of the pin.
fn differing(root: &Path, home: &str, pin: &Pin) -> Result<Vec<String>, Fault> {
  let listed = crate::git(
    root,
    &["ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", home],
  )?;
  let held = listed.split('\0').filter_map(|path| path.strip_prefix(home)?.strip_prefix('/'));
  let files: BTreeSet<&str> = held.chain(pin.files.keys().map(String::as_str)).collect();
  let mut wrong = Vec::new();
  for file in files {
    let path = root.join(home).join(file);
    let sum = match fs::read(&path) {
      Ok(bytes) => Some(digest(&bytes)),
      Err(no) if no.kind() == io::ErrorKind::NotFound => None,
      Err(source) => return Err(Fault::Read { path, source }),
    };
    if sum.as_ref() != pin.files.get(file) {
      wrong.push(file.to_owned());
    }
  }
  Ok(wrong)
}

/// Each file of a kit at the commit of its pin, by its path, as `git archive` gives it: the
/// repository of the kit says in its `.gitattributes`, by `export-ignore`, what is no part of the
/// kit, as its page and its workflows. The commit comes into the objects of this clone, under no
/// ref, so git removes it in time.
fn archived(root: &Path, pin: &Pin) -> Result<BTreeMap<String, Vec<u8>>, Fault> {
  let fetch = ["fetch", "--quiet", "--no-tags", "--no-write-fetch-head", &pin.source, &pin.commit];
  crate::git(root, &fetch)?;
  // The bytes that the commit holds, on Windows too.
  let plain = ["-c", "core.autocrlf=false", "-c", "core.eol=lf"];
  let tar =
    crate::git_bytes(root, &[&plain[..], &["archive", "--format=tar", &pin.commit]].concat())?;
  let failed = |source| Fault::Read { path: pin.source.clone().into(), source };
  let mut archive = Archive::new(tar.as_slice());
  let mut files = BTreeMap::new();
  for entry in archive.entries().map_err(failed)? {
    let mut entry = entry.map_err(failed)?;
    let path = entry.path().map_err(failed)?.to_string_lossy().into_owned();
    match entry.header().entry_type() {
      EntryType::Regular => {
        let mut bytes = Vec::new();
        entry.read_to_end(&mut bytes).map_err(failed)?;
        files.insert(path, bytes);
      }
      // The header of the archive holds the hash of the commit.
      EntryType::Directory | EntryType::XGlobalHeader => {}
      _ => return Err(failed(io::Error::other(format!("{path} is neither a file nor a folder")))),
    }
  }
  Ok(files)
}

/// The sha256 of the bytes of a file, as hex.
fn digest(bytes: &[u8]) -> String {
  Sha256::digest(bytes).iter().map(|byte| format!("{byte:02x}")).collect::<Vec<_>>().concat()
}
