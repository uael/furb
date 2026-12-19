//! The fetch of a kit from the source that a config gives, as [`super::install`] says.

use std::{fs, path::PathBuf, process::Stdio, time::Duration};

use tokio::{process::Command, time};

use super::{InstallError, KITS, MANIFEST, Places, Skill, frontmatter, load};

/// How long one program of a fetch runs before the fetch ends it and fails.
const LIMIT: Duration = Duration::from_secs(600);

/// The program of npm, which Windows runs as a script of commands.
const NPM: &str = if cfg!(windows) { "npm.cmd" } else { "npm" };

/// Where the kit of a source comes from.
enum Source<'a> {
  /// A repository of git: the URL that git fetches, the ref that the source names, and the folder
  /// of the kit in the folder `git` of [`KITS`].
  Git { url: String, reference: Option<&'a str>, place: PathBuf },
  /// A package of npm, as npm names it with its version, and its name.
  Npm { spec: &'a str, name: &'a str },
}

impl<'a> Source<'a> {
  /// The source that a text gives, or none for a text that names no source, as a path.
  fn of(given: &'a str) -> Option<Self> {
    if let Some(spec) = given.strip_prefix("npm:") {
      // The version follows the last @ that does not open the scope of the name.
      let at = spec.char_indices().rev().find(|&(at, one)| one == '@' && at > 0);
      let name = spec.get(..at.map_or(spec.len(), |(at, _)| at))?;
      return Some(Self::Npm { spec, name });
    }
    let rest = given.strip_prefix("git:")?;
    let (scheme, bare) = rest.split_once("://").map_or((None, rest), |(one, two)| (Some(one), two));
    let (authority, path) = bare.split_at_checked(bare.find('/').unwrap_or(bare.len()))?;
    let (path, reference) = match path.rsplit_once('@') {
      Some((path, reference)) if !reference.is_empty() => (path, Some(reference)),
      _ => (path, None),
    };
    let repository = format!("{authority}{path}");
    let url = match scheme {
      Some(scheme) => format!("{scheme}://{repository}"),
      None if authority.contains(':') => repository.clone(),
      None => format!("https://{repository}"),
    };
    let place = placed(repository.trim_end_matches(".git").split(['/', ':']));
    Some(Self::Git { url, reference, place })
  }

  /// The folder of the kit of the source, in [`KITS`] of the config directory.
  fn folder(&self, places: &Places) -> PathBuf {
    let kits = places.config.join(KITS);
    match self {
      Self::Git { place, .. } => kits.join("git").join(place),
      Self::Npm { name, .. } => kits.join("npm").join("node_modules").join(placed(name.split('/'))),
    }
  }
}

/// A folder made of the parts of a name, each with no character that a system refuses in a name,
/// and with no part that climbs or stays, so the folder stays inside [`KITS`].
fn placed<'b>(parts: impl Iterator<Item = &'b str>) -> PathBuf {
  let safe = |one: &str| match one {
    "." | ".." => "_".to_owned(),
    one => one.replace(['<', '>', '"', '\\', '|', '?', '*'], "_"),
  };
  parts.filter(|one| !one.is_empty()).map(safe).collect()
}

/// The folder of the kit of a source, or none for a text that names no source.
pub(super) fn folder(given: &str, places: &Places) -> Option<PathBuf> {
  Source::of(given).map(|source| source.folder(places))
}

/// The kit of a source, fetched into its folder, as [`super::install`] says.
pub(super) async fn fetched(given: &str, places: &Places) -> Result<Skill, InstallError> {
  let source = Source::of(given).ok_or_else(|| InstallError::Source(given.to_owned()))?;
  let folder = source.folder(places);
  match &source {
    Source::Git { url, reference, .. } => {
      if !folder.join(".git").exists() {
        ran("git", git().args(["clone", "-q", url.as_str()]).arg(&folder)).await?;
      }
      let reference = reference.unwrap_or("HEAD");
      ran("git", git().arg("-C").arg(&folder).args(["fetch", "-q", "origin", reference])).await?;
      ran("git", git().arg("-C").arg(&folder).args(["reset", "-q", "--hard", "FETCH_HEAD"]))
        .await?;
    }
    Source::Npm { spec, .. } => {
      let prefix = places.config.join(KITS).join("npm");
      let install = ["install", "--no-audit", "--no-fund", "--prefix"];
      ran("npm", Command::new(NPM).args(install).arg(&prefix).arg(spec)).await?;
    }
  }
  // A folder with no manifest refuses its load, which names the manifest.
  let text = fs::read_to_string(folder.join(MANIFEST)).unwrap_or_default();
  load(frontmatter(&text).field("name").unwrap_or_default(), &folder).map_err(InstallError::Loaded)
}

/// A program of git that asks for no password, since a fetch has no terminal to answer.
fn git() -> Command {
  let mut git = Command::new("git");
  git.env("GIT_TERMINAL_PROMPT", "0");
  git
}

/// One program of a fetch, awaited under [`LIMIT`]: the fetch ends a program that passes it.
async fn ran(program: &'static str, command: &mut Command) -> Result<(), InstallError> {
  command.stdin(Stdio::null()).kill_on_drop(true);
  let output = time::timeout(LIMIT, command.output()).await;
  let output = output.map_err(|_elapsed| InstallError::Late { program })?;
  let output = output.map_err(|source| InstallError::Started { program, source })?;
  if output.status.success() {
    Ok(())
  } else {
    let said = String::from_utf8_lossy(&output.stderr).trim().to_owned();
    Err(InstallError::Failed { program, said })
  }
}
