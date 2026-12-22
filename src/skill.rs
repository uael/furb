//! The kits: what a kit is, and where a host finds the ones that a life runs.
//!
//! A kit stands in a folder that holds its manifest, `furb.toml`, which declares the kit: its name,
//! what it does, the file of its word, its life word, the file of its interface, whether it plays
//! by default, where it plays, the program of its process, which the daemon starts when a life
//! plays it, the file of its keys, the file of its models, the program of its window part and
//! the folder of its themes of the window. A `SKILL.md` beside it, the file of a skill, only
//! teaches a model the kit, and no kit needs one.
//! The file of the word is a python module that imports what it uses from `furb.engine`, so an
//! editor reads it. The word is that file less those imports. The official kits are the crate's
//! own, which it carries in the same form.
//!
//! A host finds the kits in the configs that [`configs`] gives, in its order, each
//! `{"skills": {name:
//! true, false, a path or a source}}`: `config.json` in the config directory of the user,
//! `.furb/config.json` in the directory
//! of the life, then `.furb/config.local.json` beside it, which git ignores. A later config wins
//! for a name.
//!
//! A kit enters a life as rungs, and never enters the module of the engine or the system
//! prompt, so a chain
//! that takes one grows at its end, and what a provider caches of it stands. The ear [`extensions`]
//! enables each
//! kit by a fact that the record keeps, and plays the word and the life word as a rung on
//! each chain where the
//! kit plays, and the definitions that changed alone of a new word of a kit that the life runs,
//! which reloads it. Each such rung is given the word as a text, so it runs in the module of the
//! kits of its chain, which no word of a model writes.

use base16ct::lower;
use std::{
  collections::{BTreeMap, BTreeSet},
  env, fs,
  io::{self, ErrorKind},
  mem,
  ops::Range,
  path::{Path, PathBuf},
};

use ruff_text_size::Ranged;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use sha2::{Digest, Sha256};
use tokio::process::Child;

use crate::{
  ENGINE,
  ear::{Co, Ear, hear, observing, say},
  engine::ROOT,
  fact::{Fact, named},
  value::{Fault, Object, ObjectRef, Text, entry},
  world::{self, child::Group, config, files, kits, skills},
};

mod bound;
mod install;
mod reload;

pub use reload::{definitions, reloads};

/// The key of the configs that names the kits that a life runs.
pub use furb_wire::config::SKILLS as KEY;

/// The name of the ear of the skills, which a record holds as the maker of the rungs of their
/// words.
pub(crate) const EAR: &str = "extensions";

/// The key that a config gave in place of [`KEY`] before the rename of extension to skill. It
/// turns nothing on, and the life tells the root that the key is now [`KEY`], with the path of
/// the config.
const FORMER_KEY: &str = "extensions";

/// The name of each skill that the configs turn on, with the place of its files, and the line of
/// each config that still gives [`FORMER_KEY`].
pub(crate) type Turned = (Vec<(String, Place)>, Vec<String>);

/// The line that tells that a config gives [`FORMER_KEY`], which turns nothing on.
fn former(file: &Path, read: &Value) -> Option<String> {
  let at = file.display();
  read
    .get(FORMER_KEY)
    .map(|_| format!("The key {FORMER_KEY} of {at} is now {KEY}, so it turns nothing on"))
}

/// The kind of the fact that enables a kit in a life, which [`extensions`] says and reads.
pub const ENABLE: &str = "enable";

/// The place of the program of a process among the words of a fact enable, which come after the
/// name, the word, the life word, the mark of the root, the file and the digest:
/// [`Skill::said`] writes it and [`enabled_by`] reads it.
const PROGRAM: usize = 6;

/// The place in a fact enable of the value of the root that holds the tree of the view of a kit of
/// a session, after each word that an older fact holds, so an older reader reads none.
const TREE: usize = PROGRAM + 1;

/// The journal, which says the record again in a later life, so a done it says answers no stand of
/// this life.
const JOURNAL: &str = "journal";

/// The kind of the fact by which the seed of a checkpoint makes a chain that jumped go on as the
/// chain that it went on as.
const JUMPED: &str = "jumped";

/// The kind of the fact by which the ear teaches the doctrine to a chain that lives when a stand of
/// this life lands,
/// `("teach", chain, "extensions", actor, path)`, which the record keeps, so a later life reads the
/// doctrine again
/// where the journal says the fact. A chain born later reads it at its birth, from the standing
/// alone.
const TEACH: &str = "teach";

/// The manifest of a kit, `furb.toml` at the root of its folder.
pub const MANIFEST: &str = "furb.toml";

/// The file of a skill, which teaches a model. Beside a manifest it teaches the kit, and its body
/// is the prose that a load of the kit tells.
pub const SKILL: &str = "SKILL.md";

/// The folder of the config directory where [`install()`] fetches the kit of each source.
const KITS: &str = "kits";

/// What the fact enable carries after the life word for a kit that plays on the root alone.
const ROOTED: &str = "root";

/// The manifest of a kit, as its `furb.toml` declares it. Each file that it names stands in the
/// folder of the kit. A field that it does not know is refused, so a typo fails where its author
/// reads it.
#[derive(Clone, Debug, Default, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub(crate) struct Manifest {
  /// The name of the kit: a lower case letter, then lower case letters, digits and `-`. It is the
  /// key that a config gives the kit.
  pub(crate) name: String,
  /// What the kit does and when to use it, which the index of the skills shows. A kit that gives
  /// none takes the description of the [`SKILL`] beside its manifest.
  #[serde(default)]
  pub(crate) description: String,
  /// The file of the word, which each chain where the kit plays runs. A kit with no word plays
  /// nothing on a chain, as one that only gives a window part.
  pub(crate) word: Option<String>,
  /// The life word, a line of python that starts the work of the kit on each chain.
  #[serde(default)]
  pub(crate) life: String,
  /// The file of the interface of the kit, its contract, which a load tells in place of its word.
  pub(crate) interface: Option<String>,
  /// Whether the kit plays by default, unless a config turns it off.
  #[serde(default)]
  pub(crate) default: bool,
  /// Where the kit plays.
  #[serde(default)]
  pub(crate) plays: Plays,
  /// The names of other kits that the word binds again to take their place, as `["SHARE"]` for the
  /// default of a kit. Each other name that two kits bind is refused, as [`clash`] says.
  #[serde(default)]
  pub(crate) replaces: Vec<String>,
  /// The program of the process of the kit, its World part, which the life starts at the first
  /// act of a kind of [`Manifest::acts`]: a module of Python, which a Python runs, a module of
  /// TypeScript or JavaScript, which bun runs, or a program.
  pub(crate) process: Option<String>,
  /// The kinds of the acts that the process answers, as `["mcp_call", "mcp_read"]`.
  #[serde(default)]
  pub(crate) acts: Vec<String>,
  /// The JSON file of the keys that the kit adds to the configs, whose `properties` give each key
  /// by its name, as the `configuration` of an extension of VS Code gives its settings. The configs
  /// hold each key under the name of the kit, as `{"notes": {"folder": "notes"}}`, which
  /// `world::config` reads.
  pub(crate) config: Option<String>,
  /// The JSON file of the models that the kit provides, each by its id with the window that it
  /// reads, its efforts and whether it reads images, as `{"say": {"window": 200000}}`. Each is the
  /// model `<kit>:<id>` of the provider named after the kit, whose turns the process of the kit
  /// answers, as `world::kits` says.
  pub(crate) models: Option<String>,
  /// The program of the window part of the kit, which each window starts on its own machine, as
  /// [`opened`] does, and speaks the frames of a view to on its stdin and its stdout, so what it
  /// reaches, as the microphone, is the one of the machine of the operator, and no record keeps
  /// what it says.
  pub(crate) window: Option<String>,
  /// The folder of the themes of the window that the kit gives, each a file of TOML that
  /// [`themes`] names.
  pub(crate) themes: Option<String>,
}

/// Where a kit plays.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub(crate) enum Plays {
  /// On every chain.
  #[default]
  Every,
  /// On the root alone, and on a chain whose source had it.
  Root,
}

/// The manifest that the text of a `furb.toml` declares, or why it declares none.
pub(crate) fn manifest(text: &str) -> Result<Manifest, String> {
  toml::from_str(text).map_err(|no| no.message().to_owned())
}

/// The manifest of the kit of a folder, or why the folder holds none.
pub(crate) fn declared(root: &Path) -> Result<Manifest, String> {
  kit_in(root).unwrap_or_else(|| Err(format!("A kit declares itself in {MANIFEST} at its root")))
}

/// The manifest of the kit of a folder, or why it declares none, and none for a folder that holds
/// no manifest and whose [`SKILL`] gives no field of a kit, which is no kit.
pub(crate) fn kit_in(root: &Path) -> Option<Result<Manifest, String>> {
  match fs::read_to_string(root.join(MANIFEST)) {
    Ok(text) => Some(manifest(&text)),
    Err(no) if matches!(no.kind(), ErrorKind::NotFound | ErrorKind::NotADirectory) => {
      skill_declares(root).then(|| Err(FORMER.to_owned()))
    }
    Err(no) => Some(Err(no.to_string())),
  }
}

/// Why a folder whose [`SKILL`] still gives the fields of a kit under its metadata, as a build
/// before [`MANIFEST`] read them, holds no kit.
const FORMER: &str = "A kit declares itself in furb.toml at its root, and a SKILL.md only teaches \
                      a model: move each field furb-<name> of its metadata to <name> in furb.toml";

/// Whether the [`SKILL`] of a folder gives a field of a kit, whose name starts with `furb-`.
fn skill_declares(root: &Path) -> bool {
  let text = fs::read_to_string(root.join(SKILL)).unwrap_or_default();
  text.lines().any(|line| line.trim_start().starts_with("furb-"))
}

/// The files of a kit that the crate carries, each with its text, by its name in the folder of that
/// kit.
pub(crate) type Files = &'static [(&'static str, &'static str)];

/// Where the files of a kit stand: a folder on the disk, or the crate, which carries them. A kit
/// gives the same things from both.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) enum Place {
  Folder(PathBuf),
  Shipped(Files),
}

impl Place {
  /// The manifest of the kit, or why the place holds none.
  fn declared(&self) -> Result<Manifest, String> {
    match self {
      Self::Folder(root) => declared(root),
      Self::Shipped(files) => manifest(carried(files, MANIFEST).unwrap_or_default()),
    }
  }

  /// The folder on the disk that holds the files of the kit of a name, which is a copy for a kit
  /// that the crate carries, or none when the config directory takes no copy. The copy leaves out
  /// the word and its interface, which a life runs from its record: a new word then moves no
  /// program, and a word that has the name of a package hides it from no process, as the one of
  /// `mcp` would.
  pub(crate) fn folder(&self, name: &str, places: &Places) -> Option<PathBuf> {
    match self {
      Self::Folder(root) => Some(root.clone()),
      Self::Shipped(files) => {
        let kit = self.declared().ok()?;
        let runs = [kit.word.as_deref(), kit.interface.as_deref()];
        let kept = files.iter().copied().filter(|one| !runs.contains(&Some(one.0)));
        copy(name, &kept.collect::<Vec<_>>(), places)
      }
    }
  }

  /// The text of the file that the manifest of the kit names under a field, or none when the
  /// manifest, the field or the file cannot be read, since such a kit does not play.
  fn text(&self, field: impl FnOnce(Manifest) -> Option<String>) -> Option<String> {
    let file = field(self.declared().ok()?)?;
    match self {
      Self::Folder(root) => fs::read_to_string(root.join(file)).ok(),
      Self::Shipped(files) => carried(files, &file).map(str::to_owned),
    }
  }

  /// The path on the disk of the file that the manifest of the kit of a name names under a field,
  /// or none when the manifest or the field cannot be read.
  fn path(
    &self,
    name: &str,
    places: &Places,
    field: impl FnOnce(Manifest) -> Option<String>,
  ) -> Option<PathBuf> {
    let file = field(self.declared().ok()?)?;
    Some(self.folder(name, places)?.join(file))
  }
}

/// The text of a file of a kit that the crate carries, by its name.
pub(crate) fn carried(files: Files, name: &str) -> Option<&'static str> {
  files.iter().find(|one| one.0 == name).map(|one| one.1)
}

/// The files of each official kit, in the order a life runs them.
const OFFICIAL: [Files; 9] = [
  &[
    ("furb.toml", include_str!("../.agents/skills/catchup/furb.toml")),
    ("catchup.py", include_str!("../.agents/skills/catchup/catchup.py")),
    ("catchup.pyi", include_str!("../.agents/skills/catchup/catchup.pyi")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/memory/furb.toml")),
    ("memory.py", include_str!("../.agents/skills/memory/memory.py")),
    ("memory.pyi", include_str!("../.agents/skills/memory/memory.pyi")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/skills/furb.toml")),
    ("skills.py", include_str!("../.agents/skills/skills/skills.py")),
    ("skills.pyi", include_str!("../.agents/skills/skills/skills.pyi")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/compaction/furb.toml")),
    ("compaction.py", include_str!("../.agents/skills/compaction/compaction.py")),
    ("compaction.pyi", include_str!("../.agents/skills/compaction/compaction.pyi")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/naming/furb.toml")),
    ("naming.py", include_str!("../.agents/skills/naming/naming.py")),
    ("naming.pyi", include_str!("../.agents/skills/naming/naming.pyi")),
    ("keys.json", include_str!("../.agents/skills/naming/keys.json")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/furb-kit/furb.toml")),
    ("furb-kit.py", include_str!("../.agents/skills/furb-kit/furb-kit.py")),
    ("furb-kit.pyi", include_str!("../.agents/skills/furb-kit/furb-kit.pyi")),
    ("SKILL.md", include_str!("../.agents/skills/furb-kit/SKILL.md")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/web/furb.toml")),
    ("web.py", include_str!("../.agents/skills/web/web.py")),
    ("web.pyi", include_str!("../.agents/skills/web/web.pyi")),
    ("process.py", include_str!("../.agents/skills/web/process.py")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/mcp/furb.toml")),
    ("mcp.py", include_str!("../.agents/skills/mcp/mcp.py")),
    ("mcp.pyi", include_str!("../.agents/skills/mcp/mcp.pyi")),
    ("keys.json", include_str!("../.agents/skills/mcp/keys.json")),
    ("process.py", include_str!("../.agents/skills/mcp/process.py")),
  ],
  &[
    ("furb.toml", include_str!("../.agents/skills/grant/furb.toml")),
    ("grant.py", include_str!("../.agents/skills/grant/grant.py")),
    ("grant.pyi", include_str!("../.agents/skills/grant/grant.pyi")),
  ],
];

/// The word by which a door puts a ceiling on a chain: it loads the official kit `grant`,
/// which the engine does not hold, then makes the grant, in dollars, in a share of the window, or
/// both. The kit defines `grant` in a rung that it plays after this word, so the word makes
/// the grant in a rung of its own, which runs after that one. A life that runs no kit
/// `skills` cannot load it, so the word raises there.
pub fn granted(usd: Option<f64>, share: Option<f64>) -> String {
  let python = |one: Option<f64>| one.map_or_else(|| "None".to_owned(), |one| format!("{one:?}"));
  format!("await skill('grant')\nrung('grant(usd={}, share={})')", python(usd), python(share))
}

/// The marks that open a block of lines as the value of a key of a frontmatter.
const BLOCKS: [&str; 6] = ["|", "|-", "|+", ">", ">-", ">+"];

/// The frontmatter of a `SKILL.md` file: each field at its top, in their order, each value on one
/// line. A file that opens with no `---` has none.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Frontmatter {
  pub fields: Vec<(String, String)>,
}

impl Frontmatter {
  /// The value of a field, or none when it is absent or empty.
  pub fn field(&self, key: &str) -> Option<&str> {
    let found = self.fields.iter().find(|one| one.0 == key).map(|one| one.1.as_str());
    found.filter(|one| !one.is_empty())
  }
}

/// The frontmatter of the text of a `SKILL.md` file. A value is the text after its key and the
/// lines under the key that are indented, less the mark of a block and the quotes around it.
pub fn frontmatter(text: &str) -> Frontmatter {
  let mut out = Frontmatter::default();
  let mut lines = text.lines();
  if lines.next().map(str::trim_end) != Some("---") {
    return out;
  }
  for line in lines.take_while(|one| one.trim_end() != "---") {
    match out.fields.last_mut() {
      Some((_, value)) if line.starts_with([' ', '\t']) => {
        value.push(' ');
        value.push_str(line.trim());
      }
      _ => {
        if let Some((key, value)) = line.split_once(':') {
          let value = if BLOCKS.contains(&value.trim()) { "" } else { value };
          out.fields.push((key.trim().to_owned(), value.to_owned()));
        }
      }
    }
  }
  for one in &mut out.fields {
    let value = one.1.trim();
    let bare = ['"', '\''].iter().find_map(|mark| value.strip_prefix(*mark)?.strip_suffix(*mark));
    one.1 = bare.unwrap_or(value).split_whitespace().collect::<Vec<_>>().join(" ");
  }
  out
}

/// Whether a line imports furb or a module of it, as `from furb import`, `from furb.engine import`
/// or `import
/// furb`, which the word of a file leaves out. A module whose name only starts with furb is another
/// module.
pub(crate) fn imports_furb(line: &str) -> bool {
  let module = line.strip_prefix("from ").or_else(|| line.strip_prefix("import "));
  let after = module.and_then(|one| one.strip_prefix("furb"));
  after.is_some_and(|rest| rest.is_empty() || rest.starts_with([' ', '\t', '.', ',']))
}

/// A skill: its name, its word, its life word, which is empty when it has none, whether it
/// plays on the root
/// alone, and the path of the file of its word, with `~` for the home of the user as the World
/// writes a path for a
/// model, which each chain reads as a turn of its setup, and which is empty when no file stands for
/// the word. An
/// kit that plays on the root alone plays on no other chain but one whose source had it,
/// since that chain makes
/// the rung of its source again; any other kit plays on every chain.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[cfg_attr(feature = "typescript", napi_derive::napi(object))]
#[cfg_attr(feature = "python", derive(pyo3::FromPyObject, pyo3::IntoPyObject), pyo3(from_item_all))]
pub struct Skill {
  pub name: String,
  pub word: String,
  pub life: String,
  pub root: bool,
  pub file: String,
}

impl Skill {
  /// The kit that a fact which enables one carries.
  fn of(a: &Fact) -> Option<Self> {
    let text = |at| a.word(at).and_then(|one| one.as_str().map(str::to_owned));
    let root = text(3).as_deref() == Some(ROOTED);
    let file = text(4).unwrap_or_default();
    Some(Self { name: text(0)?, word: text(1)?, life: text(2)?, root, file })
  }

  /// A word of the kit as a rung takes it, under the name of the kit, so the rung tells it: a part
  /// of the word, as a reload plays it, or its life word.
  fn word(&self, word: &str, apart: bool) -> Option<Object> {
    Self::text(&self.name, word, apart)
  }

  /// A word as a rung takes it, and none for a blank word, since a rung with no word asks a model:
  /// a text at this path, which the rung runs in the module of the kits of its chain, or the word
  /// alone for an engine that runs it in the module of the chain.
  fn text(path: &str, word: &str, apart: bool) -> Option<Object> {
    let word = word.trim_matches('\n');
    (!word.trim().is_empty())
      .then(|| if apart { Text::new(path, word).object() } else { Object::string(word) })
  }

  /// The saying that enables the kit, about the root: its name, its word, its life word,
  /// whether it plays on the root alone, the file of its word, and the sha256 of its word in hex.
  /// An enable of a build before the file holds no file, and one before the digest holds none.
  pub(crate) fn enable(&self) -> Fact {
    self.said(None)
  }

  /// The saying that enables the kit of a skill, as [`Skill::enable`] says it, with the
  /// program of the process of the folder that the life played it from last, empty when that
  /// folder names none. An enable of a build before the program holds no program, and one that
  /// the ear of the kits says for a config holds none either.
  pub(crate) fn played(&self, program: &str) -> Fact {
    self.said(Some(program))
  }

  /// The saying that enables the kit, with the program of its process when it gives one.
  fn said(&self, program: Option<&str>) -> Fact {
    let rooted = if self.root { ROOTED } else { "" };
    let digest = digest(&self.word);
    let words: [&str; PROGRAM] = [
      self.name.as_str(),
      self.word.as_str(),
      self.life.as_str(),
      rooted,
      self.file.as_str(),
      digest.as_str(),
    ];
    Fact::says(ENABLE, ROOT, words.into_iter().chain(program).map(Object::string))
  }
}

/// Where the kits of a user stand: the config directory, and the home that a `~` of a config
/// names.
#[derive(Clone, Debug)]
pub struct Places {
  pub config: PathBuf,
  pub home: Option<PathBuf>,
}

impl Places {
  /// The places of this process: the config directory is `FURB_CONFIG_DIR`, else `furb` under
  /// `XDG_CONFIG_HOME`,
  /// under `APPDATA` on Windows, or under `.config` in the home.
  pub fn here() -> Self {
    let var = |key: &str| env::var_os(key).map(PathBuf::from);
    let home = env::home_dir();
    let config = var("FURB_CONFIG_DIR").unwrap_or_else(|| {
      var("XDG_CONFIG_HOME")
        .or_else(|| var("APPDATA").filter(|_| cfg!(windows)))
        .or_else(|| home.as_ref().map(|one| one.join(".config")))
        .unwrap_or_default()
        .join("furb")
    });
    Self { config, home }
  }

  /// The places of this process with another config directory.
  #[must_use]
  pub fn under(config: PathBuf) -> Self {
    Self { config, ..Self::here() }
  }
}

/// The configs that each reader reads, in this order, a later one winning over an earlier one for a
/// name:
/// `config.json` in the config directory of the user, then the configs of the project that
/// [`projected`] gives.
pub fn configs(user: &Path, project: &Path) -> [PathBuf; 3] {
  let [shared, local] = projected(project);
  [user.join("config.json"), shared, local]
}

/// The configs of a project, in the order of [`configs`]: `.furb/config.json`, which git keeps,
/// then `.furb/config.local.json`, which git ignores, so a project keeps there what serves this
/// machine alone, as its local models, its accounts and its local kits. A worktree with no local
/// config of its own reads and writes the one of its main checkout, so each worktree of a clone
/// serves the same machine.
pub fn projected(project: &Path) -> [PathBuf; 2] {
  let [shared, local] = PROJECTED.map(|one| project.join(FOLDER).join(one));
  let main = (!local.exists()).then(|| checkout(project)).flatten();
  [shared, main.map_or(local, |one| one.join(FOLDER).join(PROJECTED[1]))]
}

/// The folder of furb in a project, which holds its configs.
const FOLDER: &str = ".furb";

/// The folder of the themes of the window in the config directory of the user and in the [`FOLDER`]
/// of a project.
const THEMES: &str = "themes";

/// The configs of a project, in its [`FOLDER`]. Each path joins them by component, so a path
/// that a note tells has the separator of the system alone.
const PROJECTED: [&str; 2] = ["config.json", "config.local.json"];

/// The main checkout of a worktree that git links: its `.git` is a file that names its folder
/// in `<main>/.git/worktrees`.
fn checkout(project: &Path) -> Option<PathBuf> {
  let mark = fs::read_to_string(project.join(".git")).ok()?;
  let marks = project.join(mark.strip_prefix("gitdir:")?.trim());
  let git = marks.parent().filter(|one| one.ends_with("worktrees"))?.parent()?;
  git.ends_with(".git").then(|| git.parent().map(Path::to_path_buf)).flatten()
}

/// The official kits, in the order a life runs them, each with the file of its word, which the
/// ear of the skills serves.
#[expect(
  clippy::expect_used,
  reason = "the manifests are files of the build, which `the_crate_holds_each_official_skill` reads whole"
)]
pub fn official() -> Vec<Skill> {
  let whole = "an official kit is whole";
  manifests()
    .map(|(kit, files)| {
      let mut one =
        manifested(&kit, |file| carried(files, file).ok_or_else(|| file.to_owned())).expect(whole);
      one.file = served(&one.name);
      one
    })
    .collect()
}

/// The scheme of the paths that the ear of the skills serves.
pub(crate) const SERVED: &str = "skills://";

/// The file of the word of a kit, `skills://<name>`, which the ear of the skills serves from the
/// word that the life enabled last, so the record serves each word with no copy of it on the disk.
pub(crate) fn served(name: &str) -> String {
  format!("{SERVED}{name}")
}

/// The manifest of each official kit, with its files, in the order a life runs them.
pub(crate) fn manifests() -> impl Iterator<Item = (Manifest, Files)> {
  OFFICIAL.iter().map(|&files| (Place::Shipped(files).declared().unwrap_or_default(), files))
}

/// The client of the protocol of a kit in Python, which the World copies with [`client`] and puts
/// on the `PYTHONPATH` of each process of a kit in Python, so that process imports the
/// `furb.skill` of the build that hosts it, whatever environment runs it.
pub(crate) const SDK: [(&str, &str); 2] = [
  ("furb/skill.py", include_str!("furb/skill.py")),
  ("furb/protocol.py", include_str!("furb/protocol.py")),
];

/// The folder of the copy of [`SDK`], which [`copy`] writes when it differs, or none when the
/// config directory takes no copy.
pub(crate) fn client(places: &Places) -> Option<PathBuf> {
  copy("furb", &SDK, places)
}

/// The folder of the copy of the files of a name, `words/<name>/<digest>` in the config directory,
/// which it writes from those files when that copy differs, or none when the directory takes no
/// copy: a program runs from the disk, and finds beside it each file of its kit. The digest is the
/// start of the sha256 of the files, so each build has a folder of its own: a life of another build
/// that shares the config directory writes its files beside these, and never over the ones that a
/// process of this life runs. A file may stand in a folder of its own there, by its path.
fn copy(name: &str, files: &[(&str, &str)], places: &Places) -> Option<PathBuf> {
  let summed = files.iter().fold(Sha256::new(), |sum, (_, text)| sum.chain_update(text));
  let digest = lower::encode_string(&summed.finalize());
  let held = digest.get(..COPY_DIGEST).unwrap_or(&digest);
  let folder = places.config.join("words").join(name).join(held);
  let written = |(file, text): &(&str, &str)| {
    let copied = folder.join(file);
    fs::read_to_string(&copied).ok().as_deref() == Some(*text)
      || copied.parent().is_some_and(|one| fs::create_dir_all(one).is_ok())
        && fs::write(&copied, text).is_ok()
  };
  files.iter().all(written).then_some(folder)
}

/// The hex digits of the sha256 of a word that name the folder of its copy.
const COPY_DIGEST: usize = 16;

/// The sha256 of a word in hex.
fn digest(word: &str) -> String {
  lower::encode_string(&Sha256::digest(word.as_bytes()))
}

/// The kit in a folder, under the name that its config gives it: its manifest, whose name
/// must be that name, and the word of the file that the manifest names, which the ear of the
/// skills serves at [`served`].
pub fn load(name: &str, root: &Path) -> Result<Skill, Fault> {
  let file = root.join(MANIFEST);
  let refused = |why: String| Fault::refused(format!("{why}: {}", file.display()));
  let kit = declared(root).map_err(refused)?;
  let read = |word: &str| fs::read_to_string(root.join(word)).map_err(|no| format!("{word}: {no}"));
  let mut one = manifested(&kit, read).map_err(refused)?;
  one.file = served(&one.name);
  let lawful = name.starts_with(|one: char| one.is_ascii_lowercase())
    && name.chars().all(|one| one.is_ascii_lowercase() || one.is_ascii_digit() || one == '-');
  if !lawful || one.name != name {
    let why =
      format!("The manifest must give the name {name}, a letter then letters, digits and -");
    return Err(refused(why));
  }
  Ok(one)
}

/// Why [`install()`] fetched no kit.
#[derive(Debug, thiserror::Error)]
pub enum InstallError {
  /// The text names no source.
  #[error("{0} is no source of a kit: git:<repository>[@<ref>] or npm:<name>[@<version>]")]
  Source(String),
  /// A program of the fetch, git or npm, did not start.
  #[error("{program} did not start: {source}")]
  Started { program: &'static str, source: io::Error },
  /// A program of the fetch ended with a failure, with what it wrote on its stderr.
  #[error("{program} failed: {said}")]
  Failed { program: &'static str, said: String },
  /// A program of the fetch ran past ten minutes, and the fetch ended it.
  #[error("{program} ran past ten minutes")]
  Late { program: &'static str },
  /// The folder holds no kit that loads.
  #[error(transparent)]
  Loaded(Fault),
}

/// Fetches the kit of a source into its folder of [`KITS`], which a config that gives the source
/// turns on, and gives that kit. A source is `git:<repository>[@<ref>]` or
/// `npm:<name>[@<version>]`. Git clones a repository once, then fetches the ref, or the head of
/// the remote when the source names none, and sets the folder to it. A repository is
/// `<host>/<path>`, which git reaches over https, or a URL or a `user@host:path` that git takes as
/// it is. Npm installs a package with its dependencies.
/// Error: a text that is no source, a program that fails or runs past ten minutes, or a folder
/// whose kit does not load.
pub async fn install(source: &str, places: &Places) -> Result<Skill, InstallError> {
  install::fetched(source, places).await
}

/// A kit from its manifest, with the text of its word as `read` gives it for the file named.
/// A word that binds a name of the engine at its top is refused, since each word of a chain then
/// reads its value in place of the one of the engine.
pub(crate) fn manifested<T: AsRef<str>>(
  kit: &Manifest,
  read: impl FnOnce(&str) -> Result<T, String>,
) -> Result<Skill, String> {
  let Manifest { name, word: file, life, plays, config, .. } = kit;
  // The configs hold the keys of a kit under its name, so a kit that gives keys takes no name of
  // a key of furb.
  if config::furb_key(name) && config.is_some() {
    return Err(format!(
      "The name {name} is a key of furb in the configs: give the kit a name of its own"
    ));
  }
  let file = file.clone().unwrap_or_default();
  let word = if file.is_empty() { String::new() } else { word(read(&file)?.as_ref()) };
  let bound = bound::engine_bound(&word, ENGINE);
  if !bound.is_empty() {
    let names = bound.join(", ");
    return Err(format!(
      "The word {file} binds {names} of the engine at its top, which each word of a chain reads: \
       give each a name of its own"
    ));
  }
  let root = *plays == Plays::Root;
  Ok(Skill { name: name.clone(), word, life: life.clone(), root, file })
}

/// The kits that the configs of the user and of the project turn on, in the order a life runs them:
/// each official one unless a config turns it off, then each other one in the order a config first
/// names it. A config gives the folder of a kit by its path, which resolves against the folder of
/// the config, `~` being the home, and `true` keeps the path that an earlier config gave. The
/// folder of an official kit plays in the place of the one that furb carries. A kit that does not
/// load, or that [`clash`] refuses, does not play, and the second list says why, one line for each.
/// A config that still gives [`FORMER_KEY`] turns nothing on from it, and the second list says that
/// the key is now [`KEY`].
pub fn configured(places: &Places, project: &Path) -> Result<(Vec<Skill>, Vec<String>), Fault> {
  let official = official();
  let (turned, moved) = turned_on(places, project)?;
  let (mut out, mut replaces) = ((Vec::new(), moved), BTreeMap::new());
  for (name, place) in turned {
    // A copy of an official kit in the folder of the skills of the project prevails over the
    // one that furb carries, for its word and for the file that a chain reads. A skill of that name
    // with no word is a skill of the project alone, and the official one plays.
    let copied = project.join(".furb").join("skills").join(&name);
    let worded = declared(&copied).is_ok_and(|kit| kit.word.is_some());
    let place = match place {
      Place::Shipped(_) if worded => Place::Folder(copied),
      place => place,
    };
    let given = place.declared().map(|kit| kit.replaces).unwrap_or_default();
    match place {
      Place::Folder(root) => loaded(&name, &root, places, &mut out),
      Place::Shipped(_) => out.0.extend(official.iter().find(|one| one.name == name).cloned()),
    }
    replaces.insert(name, given);
  }
  let (on, mut refused) = out;
  let given = |name: &str| replaces.get(name).cloned().unwrap_or_default();
  let on = playing(on, &[], &given, &mut refused);
  Ok((on, refused))
}

/// What gives the names that the manifest of the kit of a name replaces.
pub(crate) type Replaces<'a> = &'a dyn Fn(&str) -> Vec<String>;

/// Why a kit does not play beside the kits that a life runs, in the order that it enabled them, or
/// none: the words of all kits of a chain run in one module, so of two that bind one name each
/// reads the value of the one that plays last. That one takes the place of the name only when its
/// manifest gives it under `replaces`. A kit that the life runs already keeps its place, so its new
/// word is held against the kits before it and after it.
pub(crate) fn clash(one: &Skill, runs: &[Skill], replaces: Replaces<'_>) -> Option<String> {
  let at = runs.iter().position(|two| two.name == one.name).unwrap_or(runs.len());
  runs.iter().enumerate().filter(|(place, _)| *place != at).find_map(|(place, two)| {
    let mut names = bound::both_bound(&one.word, &two.word);
    if names.is_empty() {
      return None;
    }
    let last = if place > at { &two.name } else { &one.name };
    let given = replaces(last);
    names.retain(|name| !given.contains(name));
    (!names.is_empty()).then(|| {
      format!(
        "The kit {} binds {}, which the kit {} binds too, and each word of a chain reads the last \
         one: give each a name of its own, or name it under replaces in the {MANIFEST} of {last}, \
         which plays last",
        one.name,
        names.join(", "),
        two.name
      )
    })
  })
}

/// The kits of `new` that play beside the kits that a life runs and beside each other, in their
/// order. The line that tells why each other one does not play goes in `refused`.
fn playing(
  new: Vec<Skill>,
  runs: &[Skill],
  replaces: Replaces<'_>,
  refused: &mut Vec<String>,
) -> Vec<Skill> {
  let (mut runs, mut on) = (runs.to_vec(), Vec::new());
  for one in new {
    if let Some(why) = clash(&one, &runs, replaces) {
      refused.push(format!("The skill {} does not play: {why}", one.name));
      continue;
    }
    match runs.iter_mut().find(|two| two.name == one.name) {
      Some(two) => two.clone_from(&one),
      None => runs.push(one.clone()),
    }
    on.push(one);
  }
  on
}

/// The kit of a folder under a name, which goes in the first list, or the line that tells why
/// it does not play, which goes in the second: a folder of [`KITS`] that does not stand asks for
/// `furb install`, which fetches it.
fn loaded(name: &str, root: &Path, places: &Places, (on, refused): &mut (Vec<Skill>, Vec<String>)) {
  match load(name, root) {
    Ok(one) => on.push(one),
    Err(_) if !root.exists() && root.starts_with(places.config.join(KITS)) => {
      refused.push(format!("The skill {name} is not installed: run `furb install`"));
    }
    Err(no) => refused.push(format!("The skill {name} does not play: {}", no.message())),
  }
}

/// The name of each kit that the configs turn on, in the order a life runs them, with the place of
/// its files. The second list tells each config that still gives [`FORMER_KEY`].
pub(crate) fn turned_on(places: &Places, project: &Path) -> Result<Turned, Fault> {
  let mut named: Vec<(String, Option<Place>, bool)> =
    manifests().map(|(kit, files)| (kit.name, Some(Place::Shipped(files)), kit.default)).collect();
  let mut moved = Vec::new();
  for file in configs(&places.config, project) {
    let refused = |why: String| Fault::refused(format!("{why}: {}", file.display()));
    let text = match fs::read_to_string(&file) {
      Err(no) if no.kind() == ErrorKind::NotFound => continue,
      got => got.map_err(|no| refused(no.to_string()))?,
    };
    let read: Value = serde_json::from_str(&text).map_err(|no| refused(no.to_string()))?;
    moved.extend(former(&file, &read));
    let skills = match read.get(KEY) {
      Some(Value::Object(skills)) => skills,
      None if read.is_object() => continue,
      _ => return Err(refused("A config is a map, whose skills is a map".to_owned())),
    };
    for (name, form) in skills {
      let at = named.iter().position(|one| &one.0 == name).unwrap_or_else(|| {
        named.push((name.clone(), None, false));
        named.len() - 1
      });
      let Some(one) = named.get_mut(at) else { continue };
      match form {
        Value::Bool(true) if one.1.is_none() => {
          return Err(refused(format!("No config gives the folder of the skill {name}")));
        }
        Value::Bool(on) => one.2 = *on,
        Value::String(path) => {
          (one.1, one.2) = (Some(Place::Folder(beside(&file, path, places))), true);
        }
        _ => {
          let form = "is true, false, or the path of its folder";
          return Err(refused(format!("The skill {name} {form}")));
        }
      }
    }
  }
  let on = named.into_iter().filter(|one| one.2);
  Ok((on.filter_map(|(name, place, _)| Some((name, place?))).collect(), moved))
}

/// The name and the text of the file of the keys of each kit that the configs turn on and whose
/// manifest names one, in the order a life runs them. A place whose manifest cannot be read gives
/// none, since its kit does not play, and a file of keys that cannot be read gives none, so the
/// configs stay readable and writable, and a config can turn that kit off.
pub(crate) fn contributed(places: &Places, project: &Path) -> Result<Vec<(String, String)>, Fault> {
  texts(places, project, |kit| kit.config)
}

/// The name and the text of the file of the models of each kit that the configs turn on and whose
/// manifest names one under `models`, in the order a life runs them, which the catalog offers as
/// the models of the provider of the kit.
pub(crate) fn provided(places: &Places, project: &Path) -> Result<Vec<(String, String)>, Fault> {
  texts(places, project, |kit| kit.models)
}

/// The name of each kit that the configs turn on and the text of the file that its manifest names
/// under a field, as [`Place::text`] reads it, in the order a life runs them.
fn texts(
  places: &Places,
  project: &Path,
  field: fn(Manifest) -> Option<String>,
) -> Result<Vec<(String, String)>, Fault> {
  let on = turned_on(places, project)?.0.into_iter();
  Ok(on.filter_map(|(name, place)| Some((name, place.text(field)?))).collect())
}

/// The window part of a kit: its name, and the file of its program, which [`opened`] starts.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Part {
  pub name: String,
  pub program: PathBuf,
}

/// The window part of each kit that the configs of this machine turn on and whose manifest names
/// one under `window`, in the order a life runs them. A place whose manifest cannot be read gives
/// none, since its kit does not play, and [`configured`] says why.
pub fn parts(places: &Places, project: &Path) -> Result<Vec<Part>, Fault> {
  let part = |(name, place): (String, Place)| {
    Some(Part { program: place.path(&name, places, |kit| kit.window)?, name })
  };
  Ok(turned_on(places, project)?.0.into_iter().filter_map(part).collect())
}

/// The file of each theme of the window on this machine, by its name, that of the file with no
/// `.toml`: those of the folder that the manifest of each kit that the configs turn on names under
/// `themes`, in the order a life runs the kits, then those of the folder
/// [`THEMES`] of the config directory of the user, then those of the same folder of the project. A
/// later one wins for a name, as a later config wins for a key, and [`config::THEME`] always names
/// the theme that the window carries.
pub fn themes(places: &Places, project: &Path) -> Result<BTreeMap<String, PathBuf>, Fault> {
  let kits = turned_on(places, project)?.0.into_iter();
  let kits = kits.filter_map(|(name, place)| place.path(&name, places, |kit| kit.themes));
  let own = [places.config.join(THEMES), project.join(FOLDER).join(THEMES)];
  // A folder that cannot be read gives no theme, as most projects hold none.
  let files = kits.chain(own).filter_map(|folder| fs::read_dir(folder).ok()).flatten();
  let named = files.filter_map(|file| {
    let path = file.ok()?.path();
    let name = path.file_name()?.to_str()?.strip_suffix(".toml")?.to_owned();
    (name != config::THEME).then_some((name, path))
  });
  Ok(named.collect())
}

/// A window part that runs on this machine: its child, whose stdin and stdout carry the frames of
/// its view, and each process that it starts, which ends once the part drops.
pub struct Running {
  pub child: Child,
  _group: Group,
}

/// The window part started on this machine as a life starts the process of a kit, with no life:
/// a module of Python finds the client of this build first, so it imports `furb.skill`.
/// Error: the runner or the program does not start, which the fault says.
pub async fn opened(part: &Part, places: &Places) -> Result<Running, Fault> {
  let Part { name, program } = part;
  let started = kits::spawned(None, name, program, places).await;
  let (child, group) = started.map_err(|no| {
    Fault::refused(format!("The window part {} of the kit {name} {no}", program.display()))
  })?;
  Ok(Running { child, _group: group })
}

/// A path that a config gives, resolved against the folder of the config, with `~` as the home. The
/// path is joined part by part, so each separator is that of the system, as `skills/todo` gives
/// `skills\\todo` on Windows. A source gives the
/// folder of [`KITS`] where [`install()`] fetches its kit.
fn beside(file: &Path, path: &str, places: &Places) -> PathBuf {
  if let Some(folder) = install::folder(path, places) {
    return folder;
  }
  let native = |one: &str| Path::new(one).components().collect::<PathBuf>();
  match (path.strip_prefix('~'), &places.home) {
    (Some(rest), Some(home)) if rest.is_empty() || rest.starts_with(['/', '\\']) => {
      home.join(native(rest.trim_start_matches(['/', '\\'])))
    }
    _ => file.parent().unwrap_or(Path::new("")).join(native(path)),
  }
}

/// The kits that a config turns on by the path of their folder, which a write of that config
/// gives in the middle of a life. A config that is not of the form of a config turns on nothing.
/// A folder whose kit does not load turns on nothing, and the second list says why.
fn turned(file: &Path, text: &str, places: &Places) -> (Vec<Skill>, Vec<String>) {
  let mut out = (Vec::new(), Vec::new());
  let Ok(read) = serde_json::from_str::<Value>(text) else {
    return out;
  };
  out.1.extend(former(file, &read));
  let Some(Value::Object(skills)) = read.get(KEY) else {
    return out;
  };
  for (name, form) in skills {
    if let Some(path) = form.as_str() {
      loaded(name, &beside(file, path, places), places, &mut out);
    }
  }
  out
}

/// The word of a file: the file with its line ends made LF, less each top level import of furb and
/// the lines up to
/// the `)` of one that opens a `(`, with no empty line at its start or at its end, and no run of
/// more than two
/// empty lines.
pub fn word(source: &str) -> String {
  let (mut out, mut empty, mut open) = (String::new(), 0, false);
  for line in source.split('\n').map(|one| one.strip_suffix('\r').unwrap_or(one)) {
    if open || imports_furb(line) {
      open = !line.contains(')') && (open || line.contains('('));
    } else if line.is_empty() {
      empty += 1;
    } else {
      if !out.is_empty() {
        out.push_str(&"\n".repeat(empty.min(2) + 1));
      }
      out.push_str(line);
      empty = 0;
    }
  }
  out
}

/// The kits that a life runs, in the order it first enabled them, each with the word and the
/// life word that
/// it last enabled, as the transcript of its root holds them.
pub fn enabled(root: &[Fact]) -> Vec<Skill> {
  let mut out: Vec<Skill> = Vec::new();
  for one in root.iter().filter(|a| a.kind() == ENABLE).filter_map(Skill::of) {
    match out.iter_mut().find(|two| two.name == one.name) {
      Some(two) => *two = one,
      None => out.push(one),
    }
  }
  out
}

/// What a fact enable says of the process of its skill: the name of the skill, and the program that
/// the fact names, empty when the folder of the skill names none, and none for a fact that names no
/// program, as the fact of a config and the fact of a build before the program.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Enabled {
  pub name: String,
  pub program: Option<String>,
  /// The value of the root that holds the tree of the view of a kit of a session, when it names
  /// one.
  pub view: Option<String>,
}

/// What a fact enable says of the process of its skill, or none for any other fact. It reads the
/// words that [`Skill::said`] writes, so the layout of the fact has one home.
pub fn enabled_by(a: &Fact) -> Option<Enabled> {
  if a.kind() != ENABLE {
    return None;
  }
  let text = |at| a.word(at).and_then(|one| one.as_str().map(str::to_owned));
  let view = text(TREE).filter(|one| !one.is_empty());
  Some(Enabled { name: text(0)?, program: text(PROGRAM), view })
}

/// The ear of the kits, which says and hears the fact enable. `src/furb/AGENTS.md` says what
/// the fact means and
/// when a life says it, under the names enable and life word and in its laws.
///
/// The fact is `("enable", "chain1", "extensions", name, word, life)`, with `"root"` after the life
/// word for an
/// kit that plays on the root alone, then the file, the digest, the program and, for a kit
/// of a session, the value of the root that holds the tree of its view.
/// No contract holds it, so this is the one home of its shape. The ear says it for each kit
/// it is given that the life does not run as it is given, at each
/// stand that this life answers, the first of which is at the tip, and for a kit of a folder
/// that a config
/// turns on, when a write of the life in that folder lands. The fact of a kit that the life
/// runs already
/// reloads it: each chain plays the definitions that its new word changed and each name of state
/// that the former word lacked, so each name of
/// state that it holds keeps its value, and its life word does not run again. Each chain then
/// plays again, of each kit that the life enabled after it, the definitions that bind or read one
/// of those names, so a later kit keeps each name that it binds again. The ear plays the
/// rungs from the fact alone, so a later life plays the same rungs
/// where the journal says the fact again.
pub fn played(given: Vec<Skill>, places: Places) -> Box<dyn Ear> {
  telling(given, Vec::new(), places, None)
}

/// What the ear of the kits keeps of the facts that it heard, which the image of a life
/// holds: the lines that it tells the root at the first stand that the life answers, what the life
/// enabled, in order, each chain in the order of its birth with the kits that it has, the
/// setup of the root, which is the actor and the doctrine that the fact teach names with the
/// enables still to hear before it plays, and whether the root took it.
#[derive(Default, Serialize, Deserialize)]
struct Told {
  refused: Vec<String>,
  /// Whether the engine runs the word of a kit in the module of the kits of its
  /// chain, as [`world::apart`] says, so a rung takes the word as a text.
  #[serde(default)]
  apart: bool,
  enabled: Vec<Skill>,
  chains: Vec<(String, Vec<String>)>,
  teach: Option<(String, String, i64)>,
  taught: bool,
}

/// The ear of [`extensions`], which tells the root once, at the first stand that this life answers,
/// why each kit of `refused` does not play. It runs the word of a kit as the segment of the
/// record that the life boots on says, and rings nothing at a birth that those entries hold, as
/// [`Told::born`] says.
pub(crate) fn telling(
  given: Vec<Skill>,
  refused: Vec<String>,
  places: Places,
  record: Option<&[Object]>,
) -> Box<dyn Ear> {
  let apart = record.is_none_or(world::apart);
  let births = record.unwrap_or_default().iter().filter_map(Fact::of_entry);
  let births = births.filter(|a| a.kind() == "chain" && a.question()).map(|a| a.about().to_owned());
  let heard = ["chain", "stand", "rung", "write", JUMPED, ENABLE, TEACH, config::CONFIGURED];
  let mut offered = Offered { given, places, births: births.collect() };
  observing(Some(&heard), move |mut co| async move {
    co.keeps(Told { refused, apart, ..Told::default() })?;
    loop {
      let a = hear(&mut co).await;
      // The ear holds what it keeps while it steps, and gives it back before it waits again,
      // where the image of the life reads it, between two runs.
      let mut held: Told = co.held()?;
      let stepped = offered.step(&mut co, &mut held, &a).await;
      co.keep(held);
      stepped?;
    }
  })
}

/// What the host gives the ear of the kits: the kits that it turns on, which the first stand that
/// the life answers takes, the places of the life, and each chain whose birth the entries that the
/// life boots on hold.
struct Offered {
  given: Vec<Skill>,
  places: Places,
  births: Vec<String>,
}

impl Offered {
  /// One fact that the ear heard: what it changes of what the ear keeps, and each kit that it
  /// plays.
  async fn step(&mut self, co: &mut Co, held: &mut Told, a: &Fact) -> Result<(), Fault> {
    let Self { given, places, births } = self;
    let new = match a.kind() {
      "chain" if a.question() => {
        let again = births.iter().any(|one| one == a.about());
        return held.born(co, a, again).await;
      }
      JUMPED => {
        held.went(a);
        return Ok(());
      }
      "done" if named(a.about(), "stand") => {
        held.recalled(co).await?;
        if a.by() == JOURNAL { None } else { held.stood(co, given, places).await? }
      }
      TEACH => held.taught_by(a),
      ENABLE if held.teach.is_some() => held.enabled_by(a),
      "done" if named(a.about(), "write") && a.by() != JOURNAL => {
        held.written(co, a, places).await?
      }
      config::CONFIGURED if a.by() != JOURNAL => held.reconfigured(co, a, places).await?,
      ENABLE => Some(Skill::of(a).filter(|one| !held.enabled.contains(one)).into_iter().collect()),
      _ => None,
    };
    match new {
      Some(new) => held.played(co, a, new).await,
      None => Ok(()),
    }
  }
}

impl Told {
  /// Whether the life runs the kit of a name.
  fn runs(&self, name: &str) -> bool {
    self.enabled.iter().any(|one| one.name == name)
  }

  /// A chain at its birth, which the ear hears before the call that made it returns. The chain has
  /// what its origin had, which it made again. A chain with no source in a life whose root took its
  /// setup forks that setup, which holds each kit that the fact teach counts, so the ear plays on
  /// it only each kit that the life enabled after the setup, and on a chain from a source of that
  /// life only each kit that the source has not. A chain that its source made is the chain that a
  /// jump of the source goes on as, with each ear of the source, and the engine puts each act on
  /// the name of the source on it, so the entry of the source stands for it and the ear plays
  /// nothing on it. A birth that the entries that the life boots on hold, `again`, rings nothing:
  /// its chain takes what a birth gives it, and the journal makes again each rung that the record
  /// holds there, so a segment of a build whose ear rang other kits at a birth replays as its life
  /// ran.
  async fn born(&mut self, co: &mut Co, a: &Fact, again: bool) -> Result<(), Fault> {
    let source = a.word(2).and_then(|one| one.as_str().map(str::to_owned));
    if source.as_deref() == Some(a.by()) {
      return Ok(());
    }
    let taught = self.taught;
    let had =
      self.chains.iter().find(|one| Some(&one.0) == source.as_ref()).map(|one| one.1.clone());
    let had = match had {
      None if taught => setup(co).await?,
      had => had.unwrap_or_default(),
    };
    let Self { enabled, chains, apart, .. } = self;
    chains.push((a.about().to_owned(), had));
    if let Some(born) = chains.last_mut() {
      let new: Vec<&Skill> =
        enabled.iter().filter(|one| !taught || !born.1.contains(&one.name)).collect();
      for one in new {
        let words = worded(one, born, *apart);
        for word in words.into_iter().filter(|_| !again) {
          ring(co, &born.0, Some(word)).await?;
        }
      }
    }
    Ok(())
  }

  /// A chain that the seed of a checkpoint makes go on as another, which the seed made too: the
  /// entry of the chain that jumped stands for the other, as the entry of a source stands for the
  /// chain that its jump makes.
  fn went(&mut self, a: &Fact) {
    let to = a.word(0);
    let to = to.as_ref().and_then(ObjectRef::as_str);
    self.chains.retain(|one| Some(one.0.as_str()) != to);
  }

  /// A life born on a checkpoint holds the teach and the enables of its root in the turns that the
  /// checkpoint carries, which no journal says again: the ear reads them there, as a whole replay
  /// of the record hears them, and teaches nothing again. It reads them at a stand that the journal
  /// says again too, so a later life plays the enables of that stand as the life that said them
  /// did.
  async fn recalled(&mut self, co: &mut Co) -> Result<(), Fault> {
    if !self.taught && self.teach.is_none() {
      let (taught_root, enables) = (rooted(co, TEACH).await?, rooted(co, ENABLE).await?);
      if let Some(was) = reborn(&taught_root, &enables, &mut self.chains) {
        self.enabled = was;
        self.taught = true;
      }
    }
    Ok(())
  }

  /// The first stand that this life answers, which sets up the root of a new record when the
  /// standing names a doctrine: the ear says the fact teach, with the count of the enables that
  /// follow it, then each enable, and it plays the setup once it heard them, as the journal of a
  /// later life says them again. Else it gives each kit of the host that the life does not run
  /// with that word. A later stand gives nothing, so a reload of this life stays.
  async fn stood(
    &mut self,
    co: &mut Co,
    given: &mut Vec<Skill>,
    places: &Places,
  ) -> Result<Option<Vec<Skill>>, Fault> {
    let Self { refused, enabled, teach, taught, .. } = self;
    // An open replays the note that the record holds, and makes no new one.
    if !told(co, &refused.join("\n")).await? {
      tell(co, refused);
    }
    refused.clear();
    // The kits of the host hold the words of its boot: a later stand that gave them again would
    // play a word that a reload of this life replaced.
    let given = mem::take(given);
    let new: Vec<Skill> = given.into_iter().filter(|one| !enabled.contains(one)).collect();
    let new = unclashed(co, new, enabled, places).await?;
    if !*taught
      && teach.is_none()
      && let Some((actor, path)) = doctrine(co).await?
      && bare(co).await?
    {
      let count = Object::int(i64::try_from(new.len()).unwrap_or(i64::MAX));
      say(co, Fact::says(TEACH, ROOT, [Object::string(&actor), Object::string(&path), count]));
      for one in &new {
        say(co, one.enable());
      }
      return Ok(None);
    }
    Ok(Some(new))
  }

  /// The fact teach, which names the actor and the doctrine of the setup of the root and the count
  /// of the enables that follow it; with no enable to wait for, the setup plays at once.
  fn taught_by(&mut self, a: &Fact) -> Option<Vec<Skill>> {
    let text = |at| a.word(at).and_then(|one| one.as_str().map(str::to_owned));
    let count = a.word(2).and_then(|one| one.as_int()).unwrap_or(0);
    if let (Some(actor), Some(path)) = (text(0), text(1)) {
      self.teach = Some((actor, path, count));
    }
    (count <= 0).then(Vec::new)
  }

  /// An enable that the setup of the root waits for; the setup plays once the last one came.
  fn enabled_by(&mut self, a: &Fact) -> Option<Vec<Skill>> {
    if let Some(one) = Skill::of(a) {
      match self.enabled.iter_mut().find(|two| two.name == one.name) {
        Some(two) => *two = one,
        None => self.enabled.push(one),
      }
    }
    if let Some(left) = self.teach.as_mut().map(|one| &mut one.2) {
      *left -= 1;
      if *left > 0 {
        return None;
      }
    }
    Some(Vec::new())
  }

  /// A write that lands of a config of the user or of the project, which turns on each kit
  /// that it gives by its path and that the life does not run with that word, as the configs do at
  /// the tip. A write in the folder of a kit that the life runs and that a config turns on reloads
  /// it when its word changed.
  async fn written(
    &self,
    co: &mut Co,
    a: &Fact,
    places: &Places,
  ) -> Result<Option<Vec<Skill>>, Fault> {
    let Some(text) = a.word(0).and_then(Text::of) else { return Ok(None) };
    let home = places.home.as_deref();
    let file = match text.path.strip_prefix(files::CONFIG) {
      Some(path) => places.config.join(path),
      None => match files::placed(Path::new(""), &text.path, home) {
        Ok(file) => file,
        Err(_) => return Ok(None),
      },
    };
    let config = file == places.config.join(PROJECTED[0])
      || file.parent().is_some_and(|one| one.ends_with(FOLDER))
        && PROJECTED.iter().any(|one| file.ends_with(one));
    if !config && !file.parent().is_some_and(|one| one.join(MANIFEST).is_file()) {
      return Ok(None);
    }
    let Some(project) = skills::project(co, home).await? else { return Ok(None) };
    if configs(&places.config, &project).contains(&file) {
      let (found, refused) = turned(&file, &text.content, places);
      tell(co, &refused);
      let new = found.into_iter().filter(|one| !self.enabled.contains(one)).collect();
      return unclashed(co, new, &self.enabled, places).await.map(Some);
    }
    let folders = turned_on(places, &project).map(|got| got.0).unwrap_or_default().into_iter();
    let mut found = (Vec::new(), Vec::new());
    for (name, place) in folders.filter(|one| self.runs(&one.0)) {
      if let Place::Folder(root) = place
        && Some(root.as_path()) == file.parent()
      {
        loaded(&name, &root, places, &mut found);
      }
    }
    tell(co, &found.1);
    let new = found.0.into_iter().filter(|one| !self.enabled.contains(one)).collect();
    unclashed(co, new, &self.enabled, places).await.map(Some)
  }

  /// A change of `skills` in the configs through the host, which plays at once each kit that
  /// it turns on and that the life does not run with that word, as a write of a config does, and
  /// the journal says again the enables that followed it. One that it turns off plays on until the
  /// life ends.
  async fn reconfigured(
    &self,
    co: &mut Co,
    a: &Fact,
    places: &Places,
  ) -> Result<Option<Vec<Skill>>, Fault> {
    let key = a.word(0);
    let part = |at| key.as_ref().and_then(|key| entry(key, at)?.as_str().map(str::to_owned));
    if part(0).as_deref() != Some(KEY) {
      return Ok(None);
    }
    let name = part(1);
    let Some(project) = skills::project(co, places.home.as_deref()).await? else { return Ok(None) };
    let (found, refused) =
      configured(places, &project).unwrap_or_else(|no| (Vec::new(), vec![no.message()]));
    if !told(co, &refused.join("\n")).await? {
      tell(co, &refused);
    }
    let named = |one: &Skill| name.as_ref().is_none_or(|name| *name == one.name);
    let new = found.into_iter().filter(|one| !self.enabled.contains(one) && named(one)).collect();
    unclashed(co, new, &self.enabled, places).await.map(Some)
  }

  /// The kits that a fact turned on, played on each chain that has them. The root of a new
  /// record takes its setup from the engine, which crafts it from the standing, once the fact teach
  /// and each enable after it were heard: each chain then has what the setup of the root gives it.
  /// A kit whose word changed reloads: each chain that has it plays the definitions that changed,
  /// as [`reloads`] gives them, then, of each kit that the life enabled after it and that the chain
  /// has, the ones that bind or read a name that those moved, so a later kit keeps each name that
  /// it binds again, and a word that changed no definition plays nothing. Each enable is said
  /// before any rung
  /// plays. An enable that the journal says again plays
  /// nothing: the record holds each rung that it played, which the life plays again in its place,
  /// so the ear only takes again what each chain has.
  async fn played(&mut self, co: &mut Co, a: &Fact, new: Vec<Skill>) -> Result<(), Fault> {
    let Self { enabled, chains, teach, taught, apart, .. } = self;
    if let Some((_, _, 0)) = teach.take() {
      *taught = true;
      let every = enabled.iter().filter(|one| !one.root).map(|one| one.name.clone()).collect();
      if let Some(root) = chains.iter_mut().find(|one| one.0 == ROOT) {
        root.1 = every;
      }
      return Ok(());
    }
    if a.kind() != ENABLE {
      for one in &new {
        say(co, one.enable());
      }
    }
    let again = a.by() == JOURNAL;
    let (mut former, mut added) = (BTreeMap::new(), Vec::new());
    for one in new {
      match enabled.iter_mut().find(|two| two.name == one.name) {
        Some(two) => {
          let was = mem::replace(two, one);
          if was.word != two.word {
            former.insert(was.name, was.word);
          }
        }
        None => added.push(one),
      }
    }
    if !again && !former.is_empty() {
      for (chain, had) in chains.iter() {
        let mut moved = BTreeSet::new();
        for one in enabled.iter().filter(|one| had.contains(&one.name)) {
          let was = former.get(&one.name).unwrap_or(&one.word);
          let word = reloads(was, &one.word, &mut moved);
          ring(co, chain, one.word(&word, *apart)).await?;
        }
      }
    }
    for one in added {
      for chain in chains.iter_mut() {
        let words = worded(&one, chain, *apart);
        for word in words.into_iter().filter(|_| !again) {
          ring(co, &chain.0, Some(word)).await?;
        }
      }
      enabled.push(one);
    }
    Ok(())
  }
}

/// The kits of `new` that play beside the kits that the life runs, as [`clash`] says. The root is
/// told once why each other one does not play, and the life goes on with the word that it runs.
async fn unclashed(
  co: &mut Co,
  new: Vec<Skill>,
  runs: &[Skill],
  places: &Places,
) -> Result<Vec<Skill>, Fault> {
  let Some(project) = skills::project(co, places.home.as_deref()).await? else { return Ok(new) };
  let mut refused = Vec::new();
  let replaces = |name: &str| skills::replaces(name, &project, places);
  let new = playing(new, runs, &replaces, &mut refused);
  if !told(co, &refused.join("\n")).await? {
    tell(co, &refused);
  }
  Ok(new)
}

/// Tells the root why each skill of these lines does not play, in one note, when there is one.
fn tell(co: &mut Co, refused: &[String]) {
  if !refused.is_empty() {
    say(co, Fact::says("tell", ROOT, [Object::list([Object::string(refused.join("\n"))])]));
  }
}

/// The kits that a root taught before, at its first teach, with the kits that each
/// chain has, or none when the root holds no teach. The teach and each enable after it give each
/// chain every kit but those of the root alone, and the root has too each kit of the
/// root alone that a later enable gave.
fn reborn(
  teach: &[Fact],
  enables: &[Fact],
  chains: &mut [(String, Vec<String>)],
) -> Option<Vec<Skill>> {
  let burst = teach.first()?.word(2).and_then(|one| one.as_int()).unwrap_or(0);
  let all = enabled(enables);
  let every: Vec<String> = all.iter().filter(|one| !one.root).map(|one| one.name.clone()).collect();
  let later =
    enables.iter().skip(usize::try_from(burst).unwrap_or(usize::MAX)).filter_map(Skill::of);
  let root: Vec<String> = later.filter(|one| one.root).map(|one| one.name).collect();
  for (chain, had) in chains.iter_mut() {
    had.clone_from(&every);
    if chain == ROOT {
      for one in &root {
        if !had.contains(one) {
          had.push(one.clone());
        }
      }
    }
  }
  Some(all)
}

/// The name of each kit that the setup of the root holds: the kits of the enables that the fact
/// teach counts, less those of the root alone.
async fn setup(co: &mut Co) -> Result<Vec<String>, Fault> {
  let teach = rooted(co, TEACH).await?;
  let burst = teach.first().and_then(|one| one.word(2)).and_then(|one| one.as_int()).unwrap_or(0);
  let enables = rooted(co, ENABLE).await?;
  let first = enables.iter().take(usize::try_from(burst).unwrap_or(usize::MAX));
  Ok(first.filter_map(Skill::of).filter(|one| !one.root).map(|one| one.name).collect())
}

/// The facts of a kind that the transcript of the root holds, as the root goes on: a root that
/// jumped keeps its own transcript, and the chain that it went on as holds what the root says
/// after, and what a checkpoint carried of it.
pub(crate) async fn rooted<W: 'static>(co: &mut Co<W>, kind: &str) -> Result<Vec<Fact>, Fault> {
  let root = co.call("scope", vec![Object::string(ROOT)], vec![]).await?;
  let of = [root.as_ref().as_str().unwrap_or(ROOT), kind].map(Object::string).to_vec();
  let got = co.call("transcript", of, vec![]).await?;
  Ok((0..).map_while(|at| entry(&got.as_ref(), at)).filter_map(Fact::of).collect())
}

/// Whether a fact of the root holds this note already: a life that opens again on its record
/// replays that fact, so an open never makes the note again.
async fn told(co: &mut Co, note: &str) -> Result<bool, Fault> {
  Ok(rooted(co, "tell").await?.iter().any(|one| {
    one
      .word(0)
      .and_then(|notes| entry(&notes, 0))
      .and_then(|one| one.as_str().map(|one| one == note))
      == Some(true)
  }))
}

/// The bytes of a text that a part of its parse stands on.
fn range(part: impl Ranged) -> Range<usize> {
  usize::from(part.start())..usize::from(part.end())
}

/// The words that play one kit on a chain, which then has it, or its life word alone on a chain
/// that has it, or none. A kit whose file is an address plays the text of that address, so its
/// rung tells the word that reads it and none of its code, which a load of the kit shows by its
/// interface, then its life word in a rung after it, both in the module of the kits of the chain.
/// Its names are bound in that one rung, so a rung made after a load of the kit finds them. A kit
/// with no such file, which nothing serves, plays its word and its life word as one text.
fn worded(one: &Skill, (chain, had): &mut (String, Vec<String>), apart: bool) -> Vec<Object> {
  let words = if had.contains(&one.name) {
    [None, (!one.life.is_empty()).then(|| Object::string(one.life.clone()))]
  } else if one.root && chain != ROOT {
    [None, None]
  } else {
    had.push(one.name.clone());
    if apart && one.file.contains("://") {
      [Skill::text(&one.file, &one.word, apart), one.word(&one.life, apart)]
    } else {
      [one.word(&format!("{}\n\n{}", one.word, one.life), apart), None]
    }
  };
  words.into_iter().flatten().collect()
}

/// The default actor and the path of the doctrine that the standing names, or none while it names
/// no doctrine, as in a
/// record of a build before the doctrine was read.
async fn doctrine(co: &mut Co) -> Result<Option<(String, String)>, Fault> {
  let got = co.call("standing", vec![], vec![]).await?;
  let text = |at| entry(&got.as_ref(), at).and_then(|one| one.as_str().map(str::to_owned));
  Ok(text(2).zip(text(3)))
}

/// Whether the engine seeds the root at this stand, which it does on a root of a new record: the
/// root then holds the bare paragraph `chain()`, which the engine tells as it hears the stand,
/// before this ear hears it, while the fact setup comes only once the shared turns ran.
async fn bare(co: &mut Co) -> Result<bool, Fault> {
  told(co, "chain()").await
}

/// A word played on a chain as a rung, when there is one.
async fn ring(co: &mut Co, chain: &str, word: Option<Object>) -> Result<(), Fault> {
  if let Some(word) = word {
    let on = vec![("on", Object::string(chain))];
    co.call("rung", vec![word], on).await?;
  }
  Ok(())
}

#[cfg(test)]
#[path = "skill.test.rs"]
mod test;
