//! Which lanes and which tests the files of a change reach.
//!
//! A file of the engine, of its Kernel, of the crate that the suite builds, of a manifest or of the
//! harness reaches the whole suite of python. A test file reaches itself, a file of a kit the tests
//! of that kit, and a script the tests that name it. A file of a crate reaches that crate and each
//! crate that depends on it, and a manifest of cargo reaches the workspace. Every file, as `--all`
//! gives it, reaches the whole of each lane.

use std::{collections::BTreeSet, fs, path::Path};

use fancy_regex::Regex;

use crate::Fault;

/// What the whole suite of python reads: a change of one of them reaches every test.
const WHOLE: &str = r"^(src/|build/|build\.rs$|crates/python/|docs/examples/python/|pyproject\.toml$|Cargo\.(toml|lock)$|rust-toolchain\.toml$|uv\.lock$|\.furb/config\.json$)";
/// The harness of each suite of python.
const HARNESS: [&str; 4] = [
  "tests/conftest.py",
  "tests/outside/conftest.py",
  "tests/outside/doubles.py",
  ".agents/skills/conftest.py",
];
/// The files that the suite of python reads.
const PYTHON: &str = r"^((src|build|tests|\.agents/skills|\.furb|crates/python|script|crates/xtask/python|docs/examples/python)/.*\.(py|pyi|toml|json|rs|lock)|(pyproject|Cargo|rust-toolchain)\.toml|(uv|Cargo)\.lock)$";
const CONTRACT: &str =
  r"^(tests/(?!outside/)|\.agents/skills/[^/]+/test/|\.furb/skills/[^/]+/test/)";
const TEST: &str =
  r"^(tests|\.agents/skills/[^/]+/test|\.furb/skills(/[^/]+/test)?)/(.+/)?test_[^/]*\.py$";
const SKILL: &str = r"^((?:\.furb|\.agents)/skills/[^/]+)/";
const SCRIPT: &str = r"^(?:script/(?:hooks/)?|crates/xtask/python/)([^/]+)\.(?:py|sh)$";
const LAWS: &str = "tests/test_hygiene.py";
/// The files that the crates and their tests read.
const RUST: &str = r"^((src|crates|\.agents/skills|tests|docs/examples)/.*|build\.rs|Cargo\.toml|Cargo\.lock|rust-toolchain\.toml|DOCTRINE\.md)$";
/// The files that reach the workspace whole.
const MANIFEST: &str = r"^(Cargo\.(toml|lock)|rust-toolchain\.toml|\.cargo/.*)$";
/// The files that the bindings of TypeScript read: their own and those of the crate that the addon
/// links.
const TYPESCRIPT: &str = r"^(crates/typescript/.*|package\.json|bun\.lock|biome\.json|tsconfig.*\.json|docs/examples/typescript/.*|src/.*|build\.rs|Cargo\.(toml|lock)|rust-toolchain\.toml)$";

fn matches(pattern: &str, path: &str) -> Result<bool, Fault> {
  Ok(Regex::new(pattern)?.is_match(path)?)
}

/// The test paths of python that the files reach: none for no lane, an empty list for the whole
/// suite.
pub(super) fn python(root: &Path, files: Option<&[String]>) -> Result<Option<Vec<String>>, Fault> {
  let Some(files) = files else { return Ok(Some(Vec::new())) };
  let mut found = BTreeSet::new();
  let mut any = false;
  for path in files {
    if !matches(PYTHON, path)? {
      continue;
    }
    any = true;
    let test = Regex::new(TEST)?.is_match(path)?;
    if matches(WHOLE, path)?
      || HARNESS.contains(&path.as_str())
      || (path.starts_with("tests/") && !test)
    {
      return Ok(Some(Vec::new()));
    }
    if test {
      found.insert(path.clone());
      if matches(CONTRACT, path)? {
        found.insert(LAWS.to_owned());
      }
    } else if let Some(hit) = Regex::new(SKILL)?.captures(path)? {
      let skill = hit.get(1).map_or("", |one| one.as_str());
      found.insert(LAWS.to_owned());
      if skill.starts_with(".furb/") {
        found.insert(".furb/skills".to_owned());
      }
      found.insert(format!("{skill}/test"));
    } else if let Some(hit) = Regex::new(SCRIPT)?.captures(path)? {
      let stem = hit.get(1).map_or("", |one| one.as_str());
      found.extend(naming(root, path, stem)?);
    }
  }
  let kept: Vec<String> = found.into_iter().filter(|one| root.join(one).exists()).collect();
  Ok((any && !kept.is_empty()).then_some(kept))
}

/// Each test file of python that names a script, by its file or as a module that it imports.
fn naming(root: &Path, path: &str, stem: &str) -> Result<Vec<String>, Fault> {
  let name =
    Path::new(path).file_name().map_or(String::new(), |one| one.to_string_lossy().into_owned());
  let marks = [
    name,
    format!("import {stem}"),
    format!("from {stem} "),
    format!("script.{stem}"),
    format!("python.{stem}"),
    format!("\"{stem}\""),
  ];
  let listed = crate::git(
    root,
    &[
      "ls-files",
      "--",
      "tests/**/test_*.py",
      "script/hooks/test_*.py",
      ".furb/skills/**/test_*.py",
    ],
  )?;
  let mut found = Vec::new();
  for one in listed.lines() {
    let text = fs::read_to_string(root.join(one)).unwrap_or_default();
    if marks.iter().any(|mark| text.contains(mark.as_str())) {
      found.push(one.to_owned());
    }
  }
  Ok(found)
}

/// The words of cargo that name the crates that the files reach, each crate that depends on one of
/// them, and the feature of the bindings when furb is among them; none when no crate is reached.
pub(super) fn packages(
  root: &Path,
  files: Option<&[String]>,
) -> Result<Option<Vec<String>>, Fault> {
  let typed = ["--features".to_owned(), "furb/typescript".to_owned()];
  let whole = || Some([&["--workspace".to_owned()][..], &typed].concat());
  let Some(files) = files else { return Ok(whole()) };
  let rust: Vec<&String> = files
    .iter()
    .filter(|path| matches(RUST, path).unwrap_or(false) && !prose(path) && !tested(path))
    .collect();
  if rust.is_empty() {
    return Ok(None);
  }
  if rust.iter().any(|path| matches(MANIFEST, path).unwrap_or(false)) {
    return Ok(whole());
  }
  let crates = metadata(root)?;
  let owner = |path: &str| {
    crates
      .iter()
      .filter(|(_, home, _)| !home.is_empty() && path.starts_with(&format!("{home}/")))
      .max_by_key(|(_, home, _)| home.len())
      .map_or_else(|| "furb".to_owned(), |(name, _, _)| name.clone())
  };
  let mut reached: BTreeSet<String> = rust.iter().map(|path| owner(path)).collect();
  loop {
    let more: BTreeSet<String> = crates
      .iter()
      .filter(|(name, _, uses)| {
        !reached.contains(name) && uses.iter().any(|one| reached.contains(one))
      })
      .map(|(name, _, _)| name.clone())
      .collect();
    if more.is_empty() {
      break;
    }
    reached.extend(more);
  }
  let mut words: Vec<String> =
    reached.iter().flat_map(|one| ["-p".to_owned(), one.clone()]).collect();
  if reached.contains("furb") {
    words.extend(typed);
  }
  Ok(Some(words))
}

/// Each package of the workspace: its name, its folder from the root, and the packages it uses, as
/// the manifests say them, so a plan needs no cargo: the tests of an archive run where none is.
fn metadata(root: &Path) -> Result<Vec<(String, String, Vec<String>)>, Fault> {
  let top = manifest(root, "")?;
  let workspace = crate::field(&top, "workspace");
  let listed = |key: &str| -> Vec<String> {
    crate::field(workspace, key)
      .as_array()
      .map(|all| all.iter().filter_map(|one| one.as_str().map(str::to_owned)).collect())
      .unwrap_or_default()
  };
  let excluded = listed("exclude");
  let mut homes = vec![String::new()];
  for member in listed("members") {
    match member.rsplit_once('/') {
      Some((folder, "[a-z]*")) => {
        let entries = fs::read_dir(root.join(folder))
          .map_err(|source| Fault::Read { path: root.join(folder), source })?;
        let mut found: Vec<String> = entries
          .flatten()
          .map(|one| one.file_name().to_string_lossy().into_owned())
          .filter(|name| name.starts_with(|first: char| first.is_ascii_lowercase()))
          .map(|name| format!("{folder}/{name}"))
          .filter(|home| root.join(home).join("Cargo.toml").is_file())
          .collect();
        found.sort();
        homes.extend(found);
      }
      _ => homes.push(member),
    }
  }
  homes.retain(|home| !excluded.contains(home));
  let mut packages = Vec::new();
  for home in homes {
    let data = if home.is_empty() { top.clone() } else { manifest(root, &home)? };
    let Some(name) = crate::field(crate::field(&data, "package"), "name").as_str() else {
      continue;
    };
    let mut tables = vec![&data];
    if let Some(targets) = crate::field(&data, "target").as_object() {
      tables.extend(targets.values());
    }
    let uses = tables
      .iter()
      .flat_map(|table| {
        ["dependencies", "dev-dependencies", "build-dependencies"]
          .map(|kind| crate::field(table, kind))
      })
      .filter_map(serde_json::Value::as_object)
      .flat_map(|deps| deps.iter())
      .map(|(key, dep)| crate::field(dep, "package").as_str().unwrap_or(key).to_owned())
      .collect();
    packages.push((name.to_owned(), home, uses));
  }
  Ok(packages)
}

/// The manifest of the package in a folder from the root, as JSON.
fn manifest(root: &Path, home: &str) -> Result<serde_json::Value, Fault> {
  let path = root.join(home).join("Cargo.toml");
  let text =
    fs::read_to_string(&path).map_err(|source| Fault::Read { path: path.clone(), source })?;
  toml::from_str(&text)
    .map_err(|no| Fault::Cargo { args: format!("read {}", path.display()), stderr: no.to_string() })
}

/// Whether the files reach the bindings of TypeScript.
pub(super) fn typescript(files: Option<&[String]>) -> Result<bool, Fault> {
  let Some(files) = files else { return Ok(true) };
  for path in files {
    if matches(TYPESCRIPT, path)? {
      return Ok(true);
    }
  }
  Ok(false)
}

/// Whether a file is a test of python, which no crate reads.
fn tested(path: &str) -> bool {
  path.starts_with("tests/")
    && Path::new(path).extension().is_some_and(|one| one == "py" || one == "pyi")
}

/// Whether a file is prose that no crate reads, as a guide of a crate, but the doctrine, which the
/// engine carries.
fn prose(path: &str) -> bool {
  Path::new(path).extension().is_some_and(|one| one.eq_ignore_ascii_case("md"))
    && path != "DOCTRINE.md"
}
