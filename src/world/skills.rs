//! The ear of the skills, which answers a read of `skills://` with one finder for each skill, with
//! code or with none: the folders of skills on the disk, the kits of the project and of the
//! configs, and the official kits that the crate carries. It answers the act `skill`, which
//! loads a skill on a chain, and a write of `skills://` and a name, which writes the word of a
//! skill, and a read of `settings://`, which gives the keys of a skill in the configs, so its word
//! reads them. [`kit`] gives the World part of a kit, which the ear of the kits runs.

use std::{
  collections::BTreeMap,
  fs, io,
  path::{Component, Path, PathBuf},
};

use furb_wire::card::Skill as Played;
use serde_json::{Map, Value};

use crate::{
  ear::{Co, Ear, hear, observing, say},
  engine::ROOT,
  fact::Fact,
  skill::{
    ENABLE, MANIFEST, Manifest, Place, Places, SERVED as SCHEME, SKILL, Skill, carried, clash,
    declared, enabled, frontmatter, imports_furb, kit_in, load, manifested, manifests, rooted,
    served, turned_on, word,
  },
  value::{Fault, Text, entry},
  world::{
    config::{self, Layers},
    files::{self, read},
    here,
  },
};

/// The scheme of the values of the configs, which a word reads: `settings://` gives each key with
/// the value that wins for it, and `settings://` and a name the value of that key, as the object of
/// the keys of a skill.
const CONFIGS: &str = "settings://";

/// The first line of the index, which says how a chain loads and reads a skill.
const USE: &str = "skill(name) loads a skill: a skill with code plays its word and tells its \
                   interface, and any other tells its SKILL.md. skill() plays each default skill. \
                   read(\"skills://<name>\") gives the word of a skill with code, and \
                   read(\"skills://<name>/<file>\") a file of its folder. \
                   read(\"settings://<name>\") gives the keys of a skill in the configs, as JSON.";

/// One skill or kit that the ear found: its name, what it is for, its manifest when it is a kit,
/// or why its manifest declares no kit, the text of its skill when it has one, and where its files
/// stand.
struct Found {
  name: String,
  description: String,
  kit: Option<Result<Manifest, String>>,
  skill: Option<String>,
  place: Place,
}

impl Found {
  /// What a folder holds, under the name that its manifest gives, else the frontmatter of its
  /// skill, else the name of its folder, and with the description of its manifest, else of its
  /// skill.
  fn of(
    kit: Option<Result<Manifest, String>>,
    skill: Option<String>,
    folder: &str,
    place: Place,
  ) -> Self {
    let front = skill.as_deref().map(frontmatter).unwrap_or_default();
    let declared = kit.as_ref().and_then(|one| one.as_ref().ok());
    let given = |pick: fn(&Manifest) -> &str, key| {
      declared
        .map(pick)
        .filter(|one| !one.is_empty())
        .or_else(|| front.field(key))
        .map(str::to_owned)
    };
    let name = given(|one| &one.name, "name").unwrap_or_else(|| folder.to_owned());
    let description = given(|one| &one.description, "description").unwrap_or_default();
    Self { name, description, kit, skill, place }
  }

  /// The manifest of a kit that declares one.
  fn manifest(&self) -> Option<&Manifest> {
    self.kit.as_ref()?.as_ref().ok()
  }

  /// Whether the skill has code: a kit with a word, or a manifest that declares no kit, whose load
  /// says why.
  fn coded(&self) -> bool {
    self.kit.as_ref().is_some_and(|one| one.as_ref().map_or(true, |kit| kit.word.is_some()))
  }

  /// Whether the kit plays by default.
  fn default(&self) -> bool {
    self.manifest().is_some_and(|kit| kit.default)
  }

  /// The line of the index of the skill: its name, the marks that hold of code, on and default,
  /// and what it is for.
  fn line(&self, on: bool) -> String {
    let marks: Vec<&str> = [(self.coded(), "code"), (on, "on"), (self.default(), "default")]
      .into_iter()
      .filter_map(|(holds, mark)| holds.then_some(mark))
      .collect();
    let marked = if marks.is_empty() { String::new() } else { format!(" ({})", marks.join(", ")) };
    format!("{}{marked}: {}", self.name, self.description)
  }

  /// The kit of a skill with code, as its manifest and the files of its folder give it, with
  /// the file of its word that this ear serves.
  fn loaded(&self) -> Result<Skill, Fault> {
    let kit = match &self.kit {
      Some(Ok(kit)) => kit,
      Some(Err(why)) => return Err(Fault::refused(self.declaring(why))),
      None => return Err(Fault::refused(format!("The skill {} is no kit.", self.name))),
    };
    let read = |file: &str| filed(self, file, "").map(|got| got.content).map_err(|no| no.message());
    let mut one = manifested(kit, read).map_err(|why| Fault::refused(self.declaring(&why)))?;
    one.file = served(&one.name);
    Ok(one)
  }

  /// Why the manifest of the kit refused, with its path when it stands on the disk.
  fn declaring(&self, why: &str) -> String {
    match &self.place {
      Place::Folder(folder) => format!("{why}: {}", folder.join(MANIFEST).display()),
      Place::Shipped(_) => why.to_owned(),
    }
  }

  /// The program of the process of the kit, as the fact enable names it: under `~` when it
  /// stands in the home of these places, and empty when the kit names none.
  fn program(&self, places: &Places) -> String {
    let Place::Folder(folder) = &self.place else { return String::new() };
    let at = self.manifest().and_then(|kit| programmed(folder, kit));
    at.map(|at| tilded(&at, places)).unwrap_or_default()
  }
}

/// What the ear holds to answer one act: the chain that asked, the skills that it finds, the
/// kits that the life runs, and the places of the user and of the project.
struct Seen {
  chain: String,
  found: Vec<Found>,
  runs: Vec<Skill>,
  places: Places,
  project: PathBuf,
}

impl Seen {
  /// Whether the life runs a skill on the chain.
  fn on(&self, one: &Found) -> bool {
    self.runs.iter().any(|two| two.name == one.name && (!two.root || self.chain == ROOT))
  }

  /// Refuses a kit that [`clash`] keeps from playing beside these kits.
  fn clears(&self, one: &Skill, runs: &[Skill]) -> Result<(), Fault> {
    let why = clash(one, runs, &|name| replaced(&self.found, name));
    why.map_or(Ok(()), |why| Err(Fault::refused(why)))
  }

  /// The skill of a name, or the refusal that names it.
  fn named(&self, name: &str) -> Result<&Found, Fault> {
    let found = self.found.iter().find(|one| one.name == name);
    found.ok_or_else(|| Fault::refused(format!("There is no skill {name}.")))
  }
}

/// The ear of the skills. It answers a read of `skills://` with the index of the skills of the
/// chain, a read of `skills://` and a name with the word of a skill with code, which the life last
/// enabled or else its file holds, or with the SKILL.md file of a skill with none, and a read of
/// `skills://`, a name, a slash and a file with that file of the folder of the skill. It answers
/// the act `skill` of a name with the prose and the interface of a skill with code, or its code
/// when it ships no interface, after it says the fact enable the first time that the life plays
/// that word, and with the SKILL.md file of a skill with none. The act with no name plays each
/// default skill that the life does not run. A write of `skills://` and a name writes the word of a
/// skill with code in `.furb/skills` of the project, and says the fact enable again when the
/// life runs it, which reloads it. A read of `settings://` gives the values of the configs, as
/// [`configs`] says. It finds the skills in `.furb/skills`, `.agents/skills` and
/// `.claude/skills` of the working directory of the chain and of each folder above it, nearest
/// first, then in `skills` of the config directory of the user, then in the folders of the
/// kits of the project in `.furb/skills` and of each folder that a config turns on, then
/// in the official kits.
pub fn skills(places: Places) -> Box<dyn Ear> {
  observing(Some(&["read", "write", "skill"]), move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if !a.question() || !matches!(a.kind(), "read" | "write" | "skill") {
        continue;
      }
      let path = match a.kind() {
        "read" => a.word(1).and_then(|one| one.as_str().map(str::to_owned)),
        "write" => a.word(1).and_then(Text::of).map(|one| one.path),
        _ => Some(SCHEME.to_owned()),
      };
      let configured =
        a.kind() == "read" && path.as_deref().is_some_and(|one| one.starts_with(CONFIGS));
      let scheme = if configured { CONFIGS } else { SCHEME };
      let Some(asked) = path.as_deref().and_then(|one| one.strip_prefix(scheme)) else { continue };
      let asked = asked.to_owned();
      let home = places.home.as_deref();
      let here = here(&mut co, a.on(), home).await?;
      let project = project(&mut co, home).await?.unwrap_or_else(|| here.clone());
      let places = places.clone();
      let found = found(&here, &project, &places);
      let runs = enabled(&rooted(&mut co, ENABLE).await?);
      let seen = Seen { chain: a.on().to_owned(), found, runs, places, project };
      let answer = match a.kind() {
        "read" if configured => configs(&seen, &asked),
        "read" => answered(&seen, &asked),
        "skill" => {
          let name = a.word(1).and_then(|one| one.as_str().map(str::to_owned)).unwrap_or_default();
          loaded(&mut co, &seen, &name)
        }
        _ => {
          let content = a.word(1).and_then(Text::of).map(|one| one.content).unwrap_or_default();
          written(&mut co, &seen, &asked, &content)
        }
      };
      let answer = answer.map_or_else(|no| no.object(), |one| one.object());
      say(&mut co, Fact::says("done", a.about(), [answer]));
    }
  })
}

/// The path that shows each kit that a life finds in its project, by the name of the kit: its
/// interface, or its word when its manifest names no interface.
pub(crate) fn shown(project: &Path, places: &Places) -> BTreeMap<String, String> {
  let path = |one: Found| {
    let interface = one.manifest()?.interface.as_deref();
    let path =
      interface.map_or_else(|| served(&one.name), |file| format!("{}/{file}", served(&one.name)));
    Some((one.name, path))
  };
  found(project, project, places).into_iter().filter_map(path).collect()
}

/// The names that the manifest of the kit of a name replaces, as a life finds that kit in its
/// project.
pub(crate) fn replaces(name: &str, project: &Path, places: &Places) -> Vec<String> {
  replaced(&found(project, project, places), name)
}

/// The names that the manifest of the kit of a name replaces, among the skills found.
fn replaced(found: &[Found], name: &str) -> Vec<String> {
  let kit = found.iter().find(|one| one.name == name).and_then(Found::manifest);
  kit.map(|kit| kit.replaces.clone()).unwrap_or_default()
}

/// The skills of a life as its root finds them, in the order of their names: those that a chain
/// finds in its working directory `cwd`, which stands in the directory of the standing, the
/// project, each with how it plays, as [`Played`] says. The facts of the root say which skills the
/// life runs, which play on the root.
pub fn played(directory: &str, cwd: &str, places: &Places, root: &[Fact]) -> Vec<Played> {
  let home = places.home.as_deref();
  let project = files::placed(Path::new(""), directory, home).unwrap_or_default();
  let here = files::placed(&project, cwd, home).unwrap_or_else(|_| project.clone());
  let on = turned_on(places, &project).map(|got| got.0).unwrap_or_default();
  let runs = enabled(root);
  let row = |one: Found| {
    let folder = match &one.place {
      Place::Folder(folder) => Some(tilded(folder, places)),
      Place::Shipped(_) => None,
    };
    // A kit that a config gives by its path plays from there, an official one too.
    let given = on.iter().find(|two| two.0 == one.name).and_then(|two| match &two.1 {
      Place::Folder(root) => Some(tilded(root, places)),
      Place::Shipped(_) => None,
    });
    let official = manifests().any(|(kit, _)| kit.name == one.name);
    let turned_by = match given.or_else(|| folder.clone().filter(|_| !official)) {
      _ if !one.coded() => Value::Null,
      Some(path) => Value::String(path),
      None => Value::Bool(true),
    };
    Played {
      plays: runs.iter().any(|two| two.name == one.name),
      on: on.iter().any(|two| two.0 == one.name),
      default: one.default(),
      from: folder.unwrap_or_else(|| "furb".to_owned()),
      turned_by,
      name: one.name,
      description: one.description,
    }
  };
  found(&here, &project, places).into_iter().map(row).collect()
}

/// The name of each skill of the index that a read of `skills://` gives, with what it is for, as
/// [`Found::line`] writes it, past the first line, which says how to load a skill.
pub(crate) fn indexed(index: &str) -> impl Iterator<Item = (&str, &str)> {
  index.lines().skip(1).filter_map(|line| {
    let (head, about) = line.split_once(": ")?;
    Some((head.split_once(" (").map_or(head, |marked| marked.0), about))
  })
}

/// The answer of a read of `skills://` and what follows it: the index, the word or the manifest of
/// a skill, or a file of its folder.
fn answered(seen: &Seen, asked: &str) -> Result<Text, Fault> {
  let path = format!("{SCHEME}{asked}");
  if asked.is_empty() {
    let lines = seen.found.iter().map(|one| one.line(seen.on(one)));
    return Ok(Text::new(
      SCHEME,
      [USE.to_owned()].into_iter().chain(lines).collect::<Vec<_>>().join("\n"),
    ));
  }
  let (name, file) = asked.split_once('/').map_or((asked, None), |(one, two)| (one, Some(two)));
  let one = seen.named(name)?;
  match (file, &one.place) {
    (Some(file), _) => filed(one, file, &path),
    (None, _) if one.coded() => worded(one, &seen.runs, &path),
    (None, Place::Folder(folder)) => read(&folder.join(taught(one)), seen.places.home.as_deref()),
    (None, _) => filed(one, taught(one), &path),
  }
}

/// The file that a read of a skill with no code gives: its SKILL.md, else the manifest of its kit.
fn taught(one: &Found) -> &'static str {
  if one.skill.is_some() { SKILL } else { MANIFEST }
}

/// The answer of a read of `settings://` and what follows it: the value of each key of the
/// configs as one JSON object, or the value of the key of a name. The keys of a skill whose
/// manifest names a file of keys under `furb-config` come with the default of each key that no
/// config gives, whether the configs turn the skill on or a folder of skills holds it, and a skill
/// whose keys no config gives comes as an empty object. Any other name that no config gives and no
/// schema names is refused.
fn configs(seen: &Seen, asked: &str) -> Result<Text, Fault> {
  let path = format!("{CONFIGS}{asked}");
  let refused = |no: config::Error| Fault::refused(no.to_string());
  let mut values =
    Layers::new(&seen.project, Some(seen.places.config.clone())).values().map_err(refused)?;
  if asked.is_empty() {
    return Ok(Text::new(path, json(&Value::Object(values))));
  }
  let mut value = values.remove(asked);
  if let Some(one) = seen.found.iter().find(|one| one.name == asked) {
    let within = value.get_or_insert_with(|| Value::Object(Map::new()));
    if let Some(file) = one.manifest().and_then(|kit| kit.config.as_deref())
      && let Value::Object(within) = within
    {
      let text = filed(one, file, &path)?.content;
      for (key, default) in config::defaults(asked, &text).map_err(refused)? {
        within.entry(key).or_insert(default);
      }
    }
  }
  let value = value
    .ok_or_else(|| Fault::refused(format!("No config gives {path}, and no schema names it.")))?;
  Ok(Text::new(path, json(&value)))
}

/// A value as the JSON text that a word reads, one key on each line.
fn json(value: &Value) -> String {
  serde_json::to_string_pretty(value).unwrap_or_default()
}

/// The answer of the act `skill`: the prose and the interface or the code of a skill with code,
/// once the fact enable plays its word, the SKILL.md file of a skill with none, or, with no name,
/// the line of each default skill, once each that the life does not run plays.
fn loaded(co: &mut Co, seen: &Seen, name: &str) -> Result<Text, Fault> {
  if name.is_empty() {
    let defaults: Vec<&Found> =
      seen.found.iter().filter(|one| one.default() && one.coded()).collect();
    let mut runs = seen.runs.clone();
    for one in &defaults {
      if !runs.iter().any(|two| two.name == one.name) {
        let loaded = one.loaded()?;
        seen.clears(&loaded, &runs)?;
        say(co, loaded.played(&one.program(&seen.places)));
        runs.push(loaded);
      }
    }
    let lines = defaults.iter().map(|one| one.line(true)).collect::<Vec<_>>().join("\n");
    return Ok(Text::new(SCHEME, lines));
  }
  let one = seen.named(name)?;
  let path = format!("{SCHEME}{name}");
  if !one.coded() {
    return answered(seen, name);
  }
  let loaded = one.loaded()?;
  if !seen.runs.iter().any(|two| two.name == name && two.word == loaded.word) {
    seen.clears(&loaded, &seen.runs)?;
    say(co, loaded.played(&one.program(&seen.places)));
  }
  let shown = match one.manifest().and_then(|kit| kit.interface.as_deref()) {
    Some(file) => filed(one, file, &path)?.content,
    None => loaded.word,
  };
  let prose = one.skill.as_deref().map(body).unwrap_or_default().trim().to_owned();
  Ok(Text::new(
    path,
    [prose, shown].into_iter().filter(|one| !one.is_empty()).collect::<Vec<_>>().join("\n\n"),
  ))
}

/// The answer of a write of `skills://` and a name: the word of a skill with code written in the
/// folder of the skill in `.furb/skills` of the project, after a copy of its folder there when
/// it stands elsewhere, with the imports of furb that the top of its file holds. The fact enable
/// with the new word reloads the skill when the life runs it. A word that the skill refuses, as one
/// that binds a name of the engine at its top or that [`clash`] refuses, changes no file, and no
/// copy of the folder stands.
fn written(co: &mut Co, seen: &Seen, name: &str, content: &str) -> Result<Text, Fault> {
  let one = seen.named(name)?;
  let Some((kit, file)) = one.manifest().and_then(|kit| Some((kit, kit.word.as_deref()?))) else {
    return Err(Fault::refused(format!("The skill {name} has no code to write.")));
  };
  let given = content.trim_matches('\n');
  let made = manifested(kit, |_| Ok(given)).map_err(Fault::refused)?;
  seen.clears(&made, &seen.runs)?;
  let target = seen.project.join(".furb").join("skills").join(name);
  let stays = matches!(&one.place, Place::Folder(folder) if *folder == target);
  if !stays {
    copied(one, &target)?;
  }
  let at = target.join(file);
  let before = fs::read_to_string(&at).unwrap_or_default();
  let imports: Vec<&str> = before
    .lines()
    .take_while(|line| line.is_empty() || imports_furb(line) || line.starts_with([' ', ')']))
    .collect();
  let imports = imports.join("\n").trim_end().to_owned();
  let whole =
    if imports.is_empty() { format!("{given}\n") } else { format!("{imports}\n\n\n{given}\n") };
  fs::write(&at, whole).map_err(|no| Fault::refused(format!("{no}: {}", at.display())))?;
  if seen.runs.iter().any(|two| two.name == name) {
    let program = programmed(&target, kit).map(|at| tilded(&at, &seen.places));
    say(co, load(name, &target)?.played(&program.unwrap_or_default()));
  }
  Ok(Text::new(format!("{SCHEME}{name}"), given))
}

/// Each file of the folder of a skill, and the files that the crate carries of an official one,
/// copied in a folder.
fn copied(one: &Found, target: &Path) -> Result<(), Fault> {
  let failed = |no: io::Error| Fault::refused(format!("{no}: {}", target.display()));
  fs::create_dir_all(target).map_err(failed)?;
  match &one.place {
    Place::Folder(folder) => {
      for file in fs::read_dir(folder).map_err(failed)?.filter_map(Result::ok) {
        if file.path().is_file() {
          fs::copy(file.path(), target.join(file.file_name())).map_err(failed)?;
        }
      }
    }
    Place::Shipped(files) => {
      for (file, text) in *files {
        fs::write(target.join(file), text).map_err(failed)?;
      }
    }
  }
  Ok(())
}

/// The body of a manifest: its text after its frontmatter.
fn body(text: &str) -> &str {
  let Some(rest) = text.strip_prefix("---\n").or_else(|| text.strip_prefix("---\r\n")) else {
    return text;
  };
  rest.split_once("\n---").map_or("", |(_, after)| after.split_once('\n').map_or("", |two| two.1))
}

/// The folder of the project that the standing names, or none while it names none.
pub(crate) async fn project(co: &mut Co, home: Option<&Path>) -> Result<Option<PathBuf>, Fault> {
  let got = co.call("standing", vec![], vec![]).await?;
  let named = entry(&got.as_ref(), 1).and_then(|one| one.as_str().map(str::to_owned));
  Ok(named.and_then(|one| files::placed(Path::new(""), &one, home).ok()))
}

/// The word of a skill with code: the word that the life last enabled for it, or else the word of
/// its file.
fn worded(one: &Found, runs: &[Skill], path: &str) -> Result<Text, Fault> {
  if let Some(two) = runs.iter().rev().find(|two| two.name == one.name) {
    return Ok(Text::new(path, two.word.clone()));
  }
  let Some(file) = one.manifest().and_then(|kit| kit.word.as_deref()) else {
    return one.loaded().map(|kit| Text::new(path, kit.word));
  };
  Ok(Text::new(path, word(&filed(one, file, path)?.content)))
}

/// A file of the folder of a skill, at the path that the chain read, and a refusal for a file that
/// leaves the folder or that the folder does not hold.
fn filed(one: &Found, file: &str, path: &str) -> Result<Text, Fault> {
  let missing = || Fault::refused(format!("The skill {} holds no file {file}.", one.name));
  if !Path::new(file).components().all(|part| matches!(part, Component::Normal(_))) {
    return Err(missing());
  }
  match &one.place {
    Place::Folder(folder) => read(&folder.join(file), None).map(|got| Text::new(path, got.content)),
    Place::Shipped(files) => Ok(Text::new(path, carried(files, file).ok_or_else(missing)?)),
  }
}

/// The World part of a kit: the program of its process, and the kinds of the acts that it answers,
/// which its manifest names under `process` and `acts`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub(crate) struct Kit {
  pub(crate) program: PathBuf,
  pub(crate) acts: Vec<String>,
}

/// The kit of a skill that a fact enable names, as a life whose folder is `here` finds it: the
/// program that the fact names, with the manifest of the nearest folder above it, else the program
/// that the manifest of the skill of that name names, in its folder or, for an official skill, in
/// the copy of the files that the crate carries. A fact enable of a build before the program names
/// none, so a life finds the process of such a fact by the name of its skill, as it finds it now.
/// It is none when the manifest names no process, and when the file leaves the folder.
pub(crate) fn kit(name: &str, program: Option<&str>, here: &Path, places: &Places) -> Option<Kit> {
  if let Some(program) = program.filter(|one| !one.is_empty()) {
    let program = files::placed(Path::new(""), program, places.home.as_deref()).ok()?;
    let kit = program.ancestors().skip(1).find_map(|one| declared(one).ok())?;
    return Some(Kit { acts: kit.acts, program });
  }
  let one = found(here, here, places).into_iter().find(|one| one.name == name)?;
  let kit = one.manifest()?;
  kit.process.as_ref()?;
  let program = programmed(&one.place.folder(name, places)?, kit)?;
  Some(Kit { acts: kit.acts.clone(), program })
}

/// The program of the process that the manifest of a kit in a folder names, unless the file
/// leaves the folder.
fn programmed(folder: &Path, kit: &Manifest) -> Option<PathBuf> {
  let file = kit.process.as_deref()?;
  let inside = Path::new(file).components().all(|part| matches!(part, Component::Normal(_)));
  inside.then(|| folder.join(file))
}

/// A path of the machine under `~` when it stands in the home of these places.
fn tilded(path: &Path, places: &Places) -> String {
  files::tilded(path, places.home.as_deref())
}

/// The skills of a chain that stands in `here`, in the order of their names: each folder that holds
/// a SKILL.md file or a manifest of a kit in the folders of skills, then the kits of the project
/// and of the configs, then the official ones. A name that an earlier place holds wins.
fn found(here: &Path, project: &Path, places: &Places) -> Vec<Found> {
  let roots =
    here.ancestors().flat_map(|one| [one.join(".furb"), one.join(".agents"), one.join(".claude")]);
  let roots = roots.map(|one| one.join("skills")).chain([places.config.join("skills")]);
  let mut folders: Vec<PathBuf> = roots.flat_map(|root| inside(&root)).collect();
  let configured = turned_on(places, project).map(|got| got.0).unwrap_or_default().into_iter();
  folders.extend(configured.filter_map(|(_, place)| match place {
    Place::Folder(root) => Some(root),
    Place::Shipped(_) => None,
  }));
  let mut out: Vec<Found> = Vec::new();
  let mut keep = |one: Found| {
    if !out.iter().any(|two| two.name == one.name) {
      out.push(one);
    }
  };
  for folder in folders {
    let skill = read(&folder.join(SKILL), places.home.as_deref()).ok().map(|one| one.content);
    let kit = kit_in(&folder);
    if kit.is_none() && skill.is_none() {
      continue;
    }
    let name = folder.file_name().map(|one| one.to_string_lossy().into_owned()).unwrap_or_default();
    keep(Found::of(kit, skill, &name, Place::Folder(folder)));
  }
  for (kit, files) in manifests() {
    let (name, skill) = (kit.name.clone(), carried(files, SKILL).map(str::to_owned));
    keep(Found::of(Some(Ok(kit)), skill, &name, Place::Shipped(files)));
  }
  out.sort_by(|one, two| one.name.cmp(&two.name));
  out
}

/// The folders in a folder, in the order of their names, or none when it cannot be read.
fn inside(root: &Path) -> Vec<PathBuf> {
  let Ok(held) = fs::read_dir(root) else { return Vec::new() };
  let mut folders: Vec<PathBuf> = held.filter_map(|one| one.ok().map(|one| one.path())).collect();
  folders.sort();
  folders
}
