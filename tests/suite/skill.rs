//! What a kit is and where a host finds it: the word of a file, a folder loaded under its
//! name, and the
//! configs of the user and of the project. Then the ear of the kits, in lives of the real
//! engine on the
//! record that the store keeps.

use std::{
  collections::BTreeSet,
  env, fs,
  path::{self, Path, PathBuf},
  process,
};

use crate::{
  opened::{closed, opening, yard},
  yard::Yard,
};
use furb::skill::{
  Enabled, Places, Skill, configs, configured, definitions, enabled, enabled_by, frontmatter, load,
  played, projected, reloads, word,
};
use furb::value::{Text, entry};
use furb::{
  Ear, Engine, Fact, Object,
  ear::{ear, hear, say},
  verbs, world,
};

/// A directory of its own for one test, and empty.
fn place(name: &str) -> Yard {
  Yard::new(format!("furb-kit-{name}-{}", process::id()))
}

/// A folder of a kit: its manifest and the file of its word.
fn folder(root: &Path, manifest: &str, word: &str) {
  fs::create_dir_all(root).unwrap();
  fs::write(root.join("furb.toml"), manifest).unwrap();
  fs::write(root.join("note.py"), word).unwrap();
}

/// A config file, with the folders above it.
fn config(file: &Path, text: &str) {
  fs::create_dir_all(file.parent().unwrap()).unwrap();
  fs::write(file, text).unwrap();
}

fn note(word: &str) -> Skill {
  Skill {
    name: "note".to_owned(),
    word: word.to_owned(),
    life: "note()".to_owned(),
    root: false,
    file: String::new(),
  }
}

/// The manifest of a kit: a `furb.toml` with its name, a description, and each field that it is
/// given, as a string.
fn kit(name: &str, fields: &[(&str, &str)]) -> String {
  let mut text = format!("name = {name:?}\ndescription = \"A note.\"\n");
  text.extend(fields.iter().map(|(key, value)| format!("{key} = {value:?}\n")));
  text
}

/// The places of a test: the config directory `user` of its directory, and no home.
fn places(at: &Path) -> Places {
  Places { config: at.join("user"), home: None }
}

/// A kit that a folder loaded, with no file, once its file is `skills://` and its name, which
/// the ear of the skills serves, whatever the folder.
fn served(one: Skill) -> Skill {
  assert_eq!(one.file, format!("skills://{}", one.name));
  Skill { file: String::new(), ..one }
}

#[test]
fn a_frontmatter_gives_each_field_on_one_line() {
  let pair = |text: &str| {
    let got = frontmatter(text);
    (got.field("name").map(str::to_owned), got.field("description").map(str::to_owned))
  };
  let some = |name: &str, description: &str| (Some(name.to_owned()), Some(description.to_owned()));
  assert_eq!(
    pair("---\nname: brew\ndescription: Make tea.\n---\nBody."),
    some("brew", "Make tea.")
  );
  assert_eq!(
    pair("---\r\nname: 'brew'\r\ndescription: \"Make: tea.\"\r\n---\r\n"),
    some("brew", "Make: tea.")
  );
  assert_eq!(
    pair("---\nname: brew\ndescription: |\n  Make\n  tea.\nlicense: none\n---\n"),
    some("brew", "Make tea.")
  );
  assert_eq!(
    pair("---\nname: brew\ndescription: >-\n  Make\n\n  tea.\n---\n"),
    some("brew", "Make tea.")
  );
  assert_eq!(pair("---\ndescription: Make tea.\n---\n"), (None, Some("Make tea.".to_owned())));
  assert_eq!(
    pair("# Brew\n\nname: brew\n"),
    (None, None),
    "a file that opens with no --- has no frontmatter"
  );
  let held = frontmatter("---\nname: brew\nmetadata:\n  github: example\nlicense: none\n---\n");
  assert_eq!(
    (held.field("metadata"), held.field("license")),
    (Some("github: example"), Some("none"))
  );
}

#[test]
fn the_word_of_a_file_is_the_file_less_its_imports_of_furb_and_its_runs_of_empty_lines() {
  let file = "from furb.engine import (\r\n  Text,\r\n  read,\r\n)\r\nfrom furb import engine\r\nimport furb\r\n\r\n\r\ndef note(on=''):\r\n  return read('n', on=on)\r\n\r\n\r\n\r\n\r\nclass Note:\r\n\r\n  x = 1\r\n\r\n";
  assert_eq!(word(file), "def note(on=''):\n  return read('n', on=on)\n\n\nclass Note:\n\n  x = 1");
  assert_eq!(word("import json\nfrom furb.engine import read\nx = 1\n"), "import json\nx = 1");
  let others = "import furbish\nfrom furbish import x\nimport furb.engine\nfrom furb import (\n  read,\n)\ny = x";
  assert_eq!(
    word(others),
    "import furbish\nfrom furbish import x\ny = x",
    "a module of another name stays"
  );
}

#[test]
fn a_folder_loads_under_the_name_its_manifest_gives_with_the_word_of_its_file() {
  let at = place("load");
  folder(&at.join("good"), &kit("note", &[("word", "note.py"), ("life", "note()")]), "x = 1\n");
  assert_eq!(served(load("note", &at.join("good")).unwrap()), note("x = 1"));
  folder(&at.join("bare"), &kit("note", &[("word", "note.py")]), "x = 1\n");
  assert_eq!(load("note", &at.join("bare")).unwrap().life, "");
  folder(&at.join("parted"), &kit("note", &[("window", "part.sh")]), "");
  assert_eq!(
    served(load("note", &at.join("parted")).unwrap()),
    Skill { life: String::new(), ..note("") },
    "a kit with no word, as one that only gives a window part, plays nothing on a chain"
  );
  let refused = |root: &str, name: &str| load(name, &at.join(root)).unwrap_err().message();
  let manifest = |root: &str| at.join(root).join("furb.toml").display().to_string();
  let named = "The manifest must give the name ";
  assert_eq!(
    refused("good", "notes"),
    format!("{named}notes, a letter then letters, digits and -: {}", manifest("good"))
  );
  assert!(refused("good", "Note").starts_with(named));
  folder(&at.join("wordless"), &kit("note", &[("word", "none.py")]), "");
  assert!(refused("wordless", "note").starts_with("none.py: "), "{}", refused("wordless", "note"));
  folder(&at.join("broken"), "{", "");
  assert!(refused("broken", "note").ends_with(&manifest("broken")));
  folder(&at.join("nameless"), "word = \"note.py\"\n", "");
  assert_eq!(
    refused("nameless", "note"),
    format!("missing field `name`: {}", manifest("nameless"))
  );
  let skilled = |root: &str, text: &str| {
    fs::create_dir_all(at.join(root)).unwrap();
    fs::write(at.join(root).join("SKILL.md"), text).unwrap();
  };
  let declares = "A kit declares itself in furb.toml at its root";
  skilled("plain", "---\nname: note\ndescription: A skill with no code.\n---\n");
  assert_eq!(refused("plain", "note"), format!("{declares}: {}", manifest("plain")));
  assert_eq!(refused("nowhere", "note"), format!("{declares}: {}", manifest("nowhere")));
  skilled(
    "former",
    "---\nname: note\ndescription: A note.\nmetadata:\n  furb-word: note.py\n---\n",
  );
  assert_eq!(
    refused("former", "note"),
    format!(
      "{declares}, and a SKILL.md only teaches a model: move each field furb-<name> of its \
       metadata to <name> in furb.toml: {}",
      manifest("former")
    )
  );
}

#[test]
fn the_configs_turn_on_each_skill_they_give_a_folder_the_project_after_the_user() {
  let at = place("configs");
  let places = Places { config: at.join("user"), home: Some(at.join("home")) };
  let project = at.join("project");
  let names = |got: Vec<Skill>| got.into_iter().map(|one| one.name).collect::<Vec<_>>();
  assert_eq!(
    names(configured(&places, &project).unwrap().0),
    ["catchup", "memory", "skills", "compaction", "naming"],
    "the official ones that play by default are on"
  );
  folder(&at.join("home").join("tilde"), &kit("tilde", &[("word", "note.py")]), "t = 1");
  folder(&at.join("user").join("near"), &kit("near", &[("word", "note.py")]), "n = 1");
  folder(&project.join("far"), &kit("far", &[("word", "note.py")]), "f = 1");
  config(
    &at.join("user").join("config.json"),
    r#"{"skills": {"tilde": "~/tilde", "near": "near", "far": false, "skills": false}}"#,
  );
  assert_eq!(
    names(configured(&places, &project).unwrap().0),
    ["catchup", "memory", "compaction", "naming", "tilde", "near"]
  );
  config(
    &project.join(".furb").join("config.json"),
    r#"{"skills": {"near": false, "far": "../far", "tilde": true, "skills": true, "web": true}}"#,
  );
  assert_eq!(
    names(configured(&places, &project).unwrap().0),
    ["catchup", "memory", "skills", "compaction", "naming", "web", "tilde", "far"],
    "each stands where a config first names it, after the official ones"
  );
}

/// A person runs another version of a kit that furb carries as he runs any kit: a config gives its
/// folder or its source.
#[test]
fn a_config_that_gives_the_folder_of_an_official_kit_plays_that_one_in_the_place_of_the_carried_one()
 {
  let at = place("replaced");
  let places = places(&at);
  let project = at.join("project");
  let played = |name: &str| {
    let (on, refused) = configured(&places, &project).unwrap();
    assert_eq!(refused, Vec::<String>::new());
    (on.iter().position(|one| one.name == name), on.into_iter().find(|one| one.name == name))
  };
  let (carried_at, carried) = played("compaction");
  let theirs = kit("compaction", &[("word", "note.py"), ("life", "note()")]);
  folder(&at.join("user").join("kits").join("mine"), &theirs, "mine = 1");
  let user = at.join("user").join("config.json");
  config(&user, r#"{"skills": {"compaction": "kits/mine"}}"#);
  let given = played("compaction");
  assert_eq!(given.0, carried_at, "it plays in the place of the carried one");
  assert_eq!(given.1.as_ref().map(|one| one.word.as_str()), Some("mine = 1"));
  let shared = project.join(".furb").join("config.json");
  config(&shared, r#"{"skills": {"compaction": true}}"#);
  assert_eq!(played("compaction"), given, "true keeps the folder that an earlier config gave");
  config(&shared, r#"{"skills": {"compaction": false}}"#);
  assert_eq!(played("compaction").1, None, "false turns it off");
  config(&user, r#"{"skills": {"compaction": true}}"#);
  fs::remove_file(shared).unwrap();
  assert_eq!(played("compaction").1, carried, "true alone plays the carried one");
}

#[test]
fn a_config_that_is_not_of_the_form_is_refused_with_its_path() {
  let at = place("refusals");
  let places = Places { config: at.to_path_buf(), home: None };
  let file = at.join("config.json");
  let read = |text: &str| {
    config(&file, text);
    configured(&places, &at.join("project"))
  };
  let refused = |text: &str| read(text).unwrap_err().message();
  let shown = file.display();
  assert_eq!(read(r#"{"theme": "dark"}"#).unwrap().0.len(), 5, "a config may name no kit");
  assert_eq!(refused("[]"), format!("A config is a map, whose skills is a map: {shown}"));
  assert_eq!(
    refused(r#"{"skills": []}"#),
    format!("A config is a map, whose skills is a map: {shown}")
  );
  let form = "is true, false, or the path of its folder";
  assert_eq!(refused(r#"{"skills": {"note": 1}}"#), format!("The skill note {form}: {shown}"));
  assert_eq!(
    refused(r#"{"skills": {"skills": ["."]}}"#),
    format!("The skill skills {form}: {shown}")
  );
  assert_eq!(
    refused(r#"{"skills": {"note": true}}"#),
    format!("No config gives the folder of the skill note: {shown}")
  );
  assert!(refused("{").ends_with(&format!(": {shown}")));
}

#[test]
fn a_manifest_names_no_field_but_those_that_it_knows() {
  let at = place("fields");
  folder(&at.join("good"), &kit("note", &[("word", "note.py")]), "x = 1\n");
  assert_eq!(
    served(load("note", &at.join("good")).unwrap()),
    Skill { life: String::new(), ..note("x = 1") }
  );
  let refused = |root: &str| load("note", &at.join(root)).unwrap_err().message();
  let manifest = |root: &str| at.join(root).join("furb.toml").display().to_string();
  folder(&at.join("bad"), &kit("note", &[("word", "note.py"), ("view", "view.ts")]), "x = 1\n");
  let fields = "`name`, `description`, `word`, `life`, `interface`, `default`, `plays`, `replaces`, \
                `process`, `acts`, `config`, `models`, `window`, `themes`";
  assert_eq!(
    refused("bad"),
    format!("unknown field `view`, expected one of {fields}: {}", manifest("bad"))
  );
  folder(&at.join("unsure"), &kit("note", &[("word", "note.py"), ("default", "maybe")]), "");
  assert_eq!(
    refused("unsure"),
    format!("invalid type: string \"maybe\", expected a boolean: {}", manifest("unsure"))
  );
}

/// The word of the kit of the tests, which reads a file of the directory of the chain.
const NOTE: &str = "def note(on=\"\"):\n  return read(\"note.txt\", on=on)";

/// The ear that answers a stand with the standing of the tests: the operator alone, in their
/// directory.
fn standing(at: PathBuf) -> Box<dyn Ear> {
  ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "stand" && a.question() {
        let operator = Object::list([Object::string("operator"), Object::list([]), Object::int(1)]);
        let here = Object::string(at.display().to_string());
        let standing = Object::list([Object::list([operator]), here, Object::string("operator")]);
        say(&mut co, Fact::says("done", a.about(), [standing]));
      }
    }
  })
}

/// A life in a directory of the tests, on the record that the store keeps there, given these
/// kits.
fn lived(at: &Path, given: Vec<Skill>) -> Engine {
  let (record, store) = world::store(at.join("record.jsonl")).unwrap();
  let ears = [
    ("extensions", played(given, places(at))),
    ("stand", standing(at.to_owned())),
    ("files", world::files(world::Scratch::own(), places(at), None)),
    ("store", store),
  ];
  let engine = Engine::boot(record, ears).unwrap();
  assert!(engine.raised().is_none(), "{:?}", engine.raised());
  engine
}

/// The word of a rung: the content of the text that the ear of the kits gives it, or the
/// word that a rung of another maker holds.
fn worded(one: &Fact) -> String {
  let word = one.word(1);
  let text = word.and_then(Text::of).map(|one| one.content);
  text.or_else(|| word.and_then(|one| one.as_str().map(str::to_owned))).unwrap_or_default()
}

/// Each rung that the ear of the kits made on these chains, and not on an origin of one: its
/// name, its chain
/// and its word.
fn rungs(engine: &mut Engine, chains: &[&str]) -> Vec<(String, String, String)> {
  let mut out = Vec::new();
  for chain in chains {
    let on = verbs::Transcript { on: Some((*chain).to_owned()), of: None, at: None };
    for one in engine.transcript(on).unwrap() {
      if one.kind() == "rung" && one.by() == "extensions" && one.on() == *chain {
        out.push((one.about().to_owned(), (*chain).to_owned(), worded(&one)));
      }
    }
  }
  out
}

fn rung(id: &str, chain: &str, word: &str) -> (String, String, String) {
  (id.to_owned(), chain.to_owned(), word.to_owned())
}

#[test]
fn a_chain_that_a_word_makes_takes_each_skill_before_what_the_word_says_on_it() {
  let at = place("word");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let word = "prompt(None, 'task', on=chain('w'))\nprompt(None, 'more', on=chain('s', 'chain1'))";
  let shown = |engine: &mut Engine, chain: &str| {
    let on = verbs::Transcript { on: Some(chain.to_owned()), of: None, at: None };
    let facts = engine.transcript(on).unwrap();
    facts
      .iter()
      .map(|one| (one.kind().to_owned(), one.about().to_owned(), one.by().to_owned()))
      .collect::<Vec<_>>()
  };
  let first = {
    let mut engine = lived(&at, vec![note(NOTE)]);
    let word = Some(word.to_owned());
    engine.rung(verbs::Rung { word, on: Some("chain1".to_owned()), ..Default::default() }).unwrap();
    ["chain2", "chain3"].map(|chain| shown(&mut engine, chain))
  };
  for facts in &first {
    let at =
      |kind: &str, by: &str| facts.iter().position(|one| one.0 == kind && one.2.starts_with(by));
    assert!(at("rung", "extensions").unwrap() < at("prompt", "rung").unwrap(), "{facts:?}");
  }
  let mut engine = lived(&at, vec![note(NOTE)]);
  let again = ["chain2", "chain3"].map(|chain| shown(&mut engine, chain));
  let places = |all: &[Vec<(String, String, String)>; 2]| {
    all.clone().map(|facts| facts.into_iter().map(|one| (one.0, one.1)).collect::<Vec<_>>())
  };
  let lived = places(&first);
  let mut again = places(&again);
  for (one, was) in again.iter_mut().zip(&lived) {
    one.truncate(was.len());
  }
  assert_eq!(
    again, lived,
    "a later life plays the same rungs at the same place, then catches up at its tip"
  );
}

#[test]
fn a_life_enables_at_its_tip_each_skill_it_is_given_and_plays_its_word_then_its_life_word() {
  let at = place("tip");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let mut engine = lived(&at, vec![note(NOTE)]);
  let kept = world::kept(at.join("record.jsonl")).unwrap();
  let facts = kept.iter().map(|one| Fact::of(entry(&one.as_ref(), 0).unwrap()).unwrap());
  let facts = facts.map(|one| (one.kind().to_owned(), one.by().to_owned())).collect::<Vec<_>>();
  let expected = [
    ("chain", "operator"),
    ("made", "store"),
    ("stand", "operator"),
    ("done", "stand"),
    ("enable", "extensions"),
  ];
  assert_eq!(facts[..5], expected.map(|(kind, by)| (kind.to_owned(), by.to_owned())));
  let enable = Fact::of(entry(&kept[4].as_ref(), 0).unwrap()).unwrap();
  let words: Vec<_> = (0..3).map(|at| enable.word(at).and_then(|one| one.as_str())).collect();
  assert_eq!(
    (enable.about(), words),
    ("chain1", vec![Some("note"), Some(NOTE), Some("note()")]),
    "the fact is about the root, and carries the name, the word and the life word"
  );
  assert_eq!(
    facts[5],
    ("rung".to_owned(), "extensions".to_owned()),
    "the rung stands right after the fact, since the ear made it as it heard that fact"
  );
  let full = format!("{NOTE}\n\nnote()");
  assert_eq!(rungs(&mut engine, &["chain1"]), [rung("rung1", "chain1", &full)]);
  let turns = engine.turns(verbs::Turns { on: Some("chain1".to_owned()) }).unwrap();
  let told = entry(&turns.last().unwrap().as_ref(), 1).unwrap().as_str().unwrap().to_owned();
  assert!(told.contains(&format!("{full}\n\n#read1\nread1_path = 'note.txt'\n")), "{told}");
}

#[test]
fn a_chain_takes_each_skill_at_its_birth_and_a_later_life_plays_the_same_rungs_again() {
  let at = place("later");
  let full = format!("{NOTE}\n\nnote()");
  {
    let mut engine = lived(&at, vec![note(NOTE)]);
    engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
    let from = verbs::Chain { source: Some("chain1".to_owned()), ..Default::default() };
    engine.chain(from).unwrap();
    // The chain from a source made the rung of its origin again, so it takes the life word alone.
    let expected = [
      rung("rung1", "chain1", &full),
      rung("rung2", "chain2", &full),
      rung("rung5", "chain3", "note()"),
    ];
    assert_eq!(rungs(&mut engine, &["chain1", "chain2", "chain3"]), expected);
  }
  let other = Skill {
    name: "other".to_owned(),
    word: "o = 1".to_owned(),
    life: String::new(),
    root: false,
    file: String::new(),
  };
  let mut engine = lived(&at, vec![note(NOTE), other]);
  let expected = [
    rung("rung1", "chain1", &full),
    rung("rung6", "chain1", "o = 1"),
    rung("rung2", "chain2", &full),
    rung("rung7", "chain2", "o = 1"),
    rung("rung5", "chain3", "note()"),
    rung("rung8", "chain3", "o = 1"),
  ];
  assert_eq!(
    rungs(&mut engine, &["chain1", "chain2", "chain3"]),
    expected,
    "a later life plays the same rungs again, and a new kit after them"
  );
}

#[test]
fn a_chain_that_a_jump_makes_takes_no_skill_again_and_a_new_skill_plays_on_it_once() {
  let at = place("jump");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let full = format!("{NOTE}\n\nnote()");
  // Each rung that the ear made on the chain that the root went on as, its prefix among them.
  let played = |engine: &mut Engine| {
    let on = verbs::Transcript { on: Some("chain2".to_owned()), of: None, at: None };
    let facts = engine.transcript(on).unwrap();
    let ours = facts.into_iter().filter(|one| one.kind() == "rung" && one.by() == "extensions");
    ours.map(|one| (one.about().to_owned(), worded(&one))).collect::<Vec<_>>()
  };
  {
    let mut engine = lived(&at, vec![note(NOTE)]);
    let jump = verbs::Jump { on: Some("chain1".to_owned()), ..Default::default() };
    engine.jump(jump).unwrap();
    assert_eq!(played(&mut engine), [("rung1".to_owned(), full.clone())]);
  }
  let other = Skill {
    name: "other".to_owned(),
    word: "o = 1".to_owned(),
    life: String::new(),
    root: false,
    file: String::new(),
  };
  let mut engine = lived(&at, vec![note(NOTE), other]);
  assert_eq!(
    played(&mut engine),
    [("rung1".to_owned(), full), ("rung4".to_owned(), "o = 1".to_owned())],
    "a later life plays a new kit once, on the chain that the root went on as"
  );
}

#[test]
fn the_definitions_of_a_word_are_its_imports_its_functions_its_classes_its_types_and_its_names_in_capitals()
 {
  let word = "import json\nfrom re import sub\n\nseen = []\nLIMIT = 2\nA = B = 3\nTOP: int = 4\nLATER: int\nmixed_Case = 5\n\n\
              @staticmethod\ndef note(on=\"\"):\n  return read(\"note.txt\", on=on)\n\nclass Note:\n  x = 1\n\ntype Pair = \
              tuple[int, int]\n\nnote()\nif LIMIT:\n  OTHER = 1";
  assert_eq!(
    definitions(word),
    "import json\n\nfrom re import sub\n\nLIMIT = 2\n\nA = B = 3\n\nTOP: int = 4\n\n@staticmethod\ndef note(on=\"\"):\n  \
     return read(\"note.txt\", on=on)\n\nclass Note:\n  x = 1\n\ntype Pair = tuple[int, int]"
  );
  assert_eq!(definitions("def broken(:"), "def broken(:", "a word that does not parse stays whole");
}

#[test]
fn a_tuple_of_names_in_capitals_is_a_definition_so_a_default_that_reads_one_finds_it() {
  let word = "EVERY, FLOOR = 300.0, 900.0\n(TOP, [LOW, HIGH]) = 1, [2, 3]\nleft, RIGHT = 1, 2\n\n\
              def desk(every=EVERY):\n  return every";
  assert_eq!(
    definitions(word),
    "EVERY, FLOOR = 300.0, 900.0\n\n(TOP, [LOW, HIGH]) = 1, [2, 3]\n\ndef desk(every=EVERY):\n  return every"
  );
}

#[test]
fn a_manifest_says_whether_its_skill_plays_on_every_chain_or_on_the_root_alone() {
  let at = place("plays");
  let manifest =
    |plays: &str| kit("note", &[("word", "note.py"), ("life", "note()"), ("plays", plays)]);
  folder(&at.join("every"), &manifest("every"), "x = 1\n");
  assert_eq!(served(load("note", &at.join("every")).unwrap()), note("x = 1"));
  folder(&at.join("root"), &manifest("root"), "x = 1\n");
  assert_eq!(
    served(load("note", &at.join("root")).unwrap()),
    Skill { root: true, ..note("x = 1") }
  );
  let refused = |root: &str| load("note", &at.join(root)).unwrap_err().message();
  let file = |root: &str| at.join(root).join("furb.toml").display().to_string();
  folder(&at.join("some"), &manifest("some"), "x = 1\n");
  assert_eq!(
    refused("some"),
    format!("unknown variant `some`, expected `every` or `root`: {}", file("some"))
  );
}

#[test]
fn a_word_that_binds_a_name_of_the_engine_at_its_top_is_refused_and_an_import_of_the_engine_is_not()
{
  let at = place("engine");
  let manifest = kit("note", &[("word", "note.py")]);
  let word = "import re\nimport json as wait\n\n\ndef filled(template: str) -> str:\n  return template\n\n\nturns = re.escape('a')\n";
  folder(&at.join("bad"), &manifest, word);
  let file = at.join("bad").join("furb.toml").display().to_string();
  assert_eq!(
    load("note", &at.join("bad")).unwrap_err().message(),
    format!(
      "The word note.py binds wait, filled, turns of the engine at its top, which each word of a \
       chain reads: give each a name of its own: {file}"
    )
  );
  let word = "import re\nfrom typing import Any\n\nhint: Any = re.escape('a')\n";
  folder(&at.join("good"), &manifest, word);
  assert_eq!(load("note", &at.join("good")).unwrap().word, word.trim_end());
}

#[test]
fn a_skill_of_a_config_that_does_not_load_does_not_play_and_the_others_do() {
  let at = place("unplayed");
  let places = Places { config: at.join("user"), home: None };
  let project = at.join("project");
  let word = "def filled(template: str) -> str:\n  return template\n";
  folder(&project.join("near"), &kit("near", &[("word", "note.py")]), word);
  config(&project.join(".furb").join("config.json"), r#"{"skills": {"near": "../near"}}"#);
  let (on, refused) = configured(&places, &project).unwrap();
  assert_eq!(
    on.into_iter().map(|one| one.name).collect::<Vec<_>>(),
    ["catchup", "memory", "skills", "compaction", "naming"]
  );
  let manifest = project.join(".furb").join("..").join("near").join("furb.toml");
  let manifest = manifest.display();
  assert_eq!(
    refused,
    [format!(
      "The skill near does not play: The word note.py binds filled of the engine at its top, \
       which each word of a chain reads: give each a name of its own: {manifest}"
    )]
  );
}

#[test]
fn a_skill_of_the_config_of_the_user_goes_through_the_same_check_and_a_refused_word_leaves_no_copy()
{
  let at = place("userword");
  let places = places(&at);
  let (user, project) = (at.join("user"), at.join("project"));
  let manifest = kit("mine", &[("word", "note.py")]);
  config(&user.join("config.json"), r#"{"skills": {"mine": "mine"}}"#);
  folder(&user.join("mine"), &manifest, "def filled(template: str) -> str:\n  return template\n");
  let (on, refused) = configured(&places, &project).unwrap();
  assert!(on.iter().all(|one| one.name != "mine"));
  let file = user.join("mine").join("furb.toml").display().to_string();
  assert_eq!(
    refused,
    [format!(
      "The skill mine does not play: The word note.py binds filled of the engine at its top, \
       which each word of a chain reads: give each a name of its own: {file}"
    )]
  );
  assert!(!user.join("words").join("mine").exists(), "a refused word leaves no copy");
  let noted = "def noted(template: str) -> str:\n  return template\n";
  folder(&user.join("mine"), &manifest, noted);
  let (on, refused) = configured(&places, &project).unwrap();
  let mine = on.iter().find(|one| one.name == "mine").map(|one| one.word.as_str());
  assert_eq!((refused, mine), (Vec::<String>::new(), Some(noted.trim_end())));
  let file = on.iter().find(|one| one.name == "mine").map(|one| one.file.as_str());
  assert_eq!(file, Some("skills://mine"), "the ear of the skills serves a word that passes");
  assert!(!user.join("words").exists(), "a word that passes leaves no copy either");
}

/// The notes that the ear of the kits told the root of a life.
fn notes(engine: &mut Engine) -> Vec<String> {
  let on = verbs::Transcript { on: Some("chain1".to_owned()), of: None, at: None };
  let facts = engine.transcript(on).unwrap();
  let told = facts.iter().filter(|one| one.kind() == "tell" && one.by() == "extensions");
  let notes = told.filter_map(|one| one.word(0).and_then(|notes| entry(&notes, 0)));
  notes.filter_map(|note| note.as_str().map(str::to_owned)).collect()
}

#[test]
fn the_ear_tells_the_root_once_why_each_skill_that_does_not_play_does_not_play() {
  let at = yard("told");
  let skills = at.join(".furb").join("skills");
  for name in ["a", "b"] {
    let word = "def filled(template: str) -> str:\n  return template\n";
    folder(&skills.join(name), &kit(name, &[("word", "note.py")]), word);
  }
  config(
    &at.join(".furb").join("config.json"),
    r#"{"skills": {"a": "skills/a", "b": "skills/b"}}"#,
  );
  let (mut engine, _) = opening(&at, true).boot::<String>([]).unwrap();
  engine.stand(verbs::Stand { on: Some("chain1".to_owned()) }).unwrap();
  let why = |name: &str| {
    format!(
      "The skill {name} does not play: The word note.py binds filled of the engine at its top, \
       which each word of a chain reads: give each a name of its own: {}",
      skills.join(name).join("furb.toml").display()
    )
  };
  assert_eq!(notes(&mut engine), [format!("{}\n{}", why("a"), why("b"))]);
}

#[test]
fn a_life_that_opens_again_on_its_record_replays_the_note_of_the_former_key_and_tells_it_no_more() {
  let at = yard("retold");
  let file = at.join(".furb").join("config.json");
  config(&file, r#"{"extensions": {"memory": false}}"#);
  let why =
    format!("The key extensions of {} is now skills, so it turns nothing on", file.display());
  let opened = || notes(&mut opening(&at, true).boot::<String>([]).unwrap().0);
  assert_eq!([opened(), opened(), opened()], [[why.clone()], [why.clone()], [why]]);
}

#[test]
fn a_skill_of_the_root_alone_plays_on_the_root_and_on_a_chain_whose_source_had_it() {
  let at = place("rooted");
  let first = format!("{NOTE}\n\nseen = ['first']");
  let full = format!("{first}\n\nnote()");
  let rooted = |word: &str| Skill { root: true, ..note(word) };
  let chains = ["chain1", "chain2", "chain3"];
  {
    let mut engine = lived(&at, vec![rooted(&first)]);
    engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
    let from = verbs::Chain { source: Some("chain1".to_owned()), ..Default::default() };
    engine.chain(from).unwrap();
    let expected = [rung("rung1", "chain1", &full), rung("rung4", "chain3", "note()")];
    assert_eq!(rungs(&mut engine, &chains), expected, "a chain with no source takes nothing");
  }
  let kept = world::kept(at.join("record.jsonl")).unwrap();
  let mut facts = kept.iter().map(|one| Fact::of(entry(&one.as_ref(), 0).unwrap()).unwrap());
  let enable = facts.rfind(|one| one.kind() == "enable").unwrap();
  assert_eq!(
    enable.word(3).and_then(|one| one.as_str()),
    Some("root"),
    "the fact carries root last"
  );
  let newer = "def note(on=\"\"):\n  return read(\"other.txt\", on=on)";
  let mut engine = lived(&at, vec![rooted(newer)]);
  let expected = [
    ("chain1".to_owned(), full),
    ("chain1".to_owned(), newer.to_owned()),
    ("chain3".to_owned(), "note()".to_owned()),
    ("chain3".to_owned(), newer.to_owned()),
  ];
  assert_eq!(
    words(&mut engine, &chains),
    expected,
    "a reload plays on each chain that has it alone"
  );
  let root = engine
    .transcript(verbs::Transcript { on: Some("chain1".to_owned()), of: None, at: None })
    .unwrap();
  assert_eq!(enabled(&root), [rooted(newer)]);
}

/// A life in a directory of the tests whose standing names a doctrine, so the ear of the kits
/// sets up its root,
/// given these kits, each with the file of its word in that directory.
fn set_up(at: &Path, given: Vec<Skill>) -> Engine {
  set_up_in(at, given, at)
}

/// A life as `set_up` opens it, whose standing names another directory.
fn set_up_in(at: &Path, given: Vec<Skill>, directory: &Path) -> Engine {
  fs::write(at.join("DOCTRINE.md"), "Work.\n").unwrap();
  let doctrine = at.join("DOCTRINE.md").display().to_string();
  let here = directory.to_owned();
  let given: Vec<Skill> = given
    .into_iter()
    .map(|one| {
      let file = at.join(format!("{}.py", one.name));
      fs::write(&file, &one.word).unwrap();
      Skill { file: file.display().to_string(), ..one }
    })
    .collect();
  // The standing gives each kit, as the provider of a life does, so the engine seeds the
  // root from it.
  let advertised: Vec<world::Advertised> = given
    .iter()
    .filter(|one| !(one.word.trim().is_empty() && one.life.is_empty()))
    .map(|one| {
      let file = if one.word.trim().is_empty() { String::new() } else { one.file.clone() };
      (one.name.clone(), file, one.life.clone(), one.root, String::new())
    })
    .collect();
  let stand = ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "stand" && a.question() {
        let operator = Object::list([Object::string("operator"), Object::list([]), Object::int(1)]);
        let place = Object::string(here.display().to_string());
        let standing = Object::list([
          Object::list([operator]),
          place,
          Object::string("operator"),
          Object::string(&doctrine),
          Object::list(advertised.iter().map(|(name, file, life, root, _)| {
            let texts = [name, file, life].map(Object::string);
            Object::list(texts.into_iter().chain([Object::bool(*root)]))
          })),
        ]);
        say(&mut co, Fact::says("done", a.about(), [standing]));
      }
    }
  });
  let (record, store) = world::store(at.join("record.jsonl")).unwrap();
  let ears = [
    ("extensions", played(given, places(at))),
    ("stand", stand),
    ("skills", world::skills::skills(places(at))),
    ("files", world::files(world::Scratch::own(), places(at), None)),
    ("store", store),
  ];
  let engine = Engine::boot(record, ears).unwrap();
  assert!(engine.raised().is_none(), "{:?}", engine.raised());
  engine
}

#[test]
fn the_setup_of_the_root_ends_with_the_skills_of_the_root_alone_and_a_chain_with_no_source_holds_none_of_them()
 {
  let at = place("setup");
  let shared = Skill { name: "shared".to_owned(), life: "y = 2".to_owned(), ..note("x = 1") };
  let rooted =
    Skill { name: "rooted".to_owned(), life: String::new(), root: true, ..note("z = 3") };
  let mut engine = set_up(&at, vec![shared, rooted]);
  let rooted = at.join("rooted.py").display().to_string();
  let texts = |engine: &mut Engine, chain: &str| -> Vec<String> {
    let turns = engine.turns(verbs::Turns { on: Some(chain.to_owned()) }).unwrap();
    turns.iter().map(|one| entry(&one.as_ref(), 1).unwrap().as_str().unwrap().to_owned()).collect()
  };
  let root = texts(&mut engine, "chain1");
  let life = root.iter().position(|one| one == "y = 2").unwrap();
  let hidden = |path: &str| format!("rung(read({}, HIDDEN))", Object::string(path).py_repr());
  let shared = at.join("shared.py").display().to_string();
  let (shared, rooted) = (hidden(&shared), hidden(&rooted));
  assert_eq!(
    root[life - 4..life - 2],
    [shared, String::new()],
    "the rung of a file, whose turn after it tells no code: {root:?}"
  );
  assert_eq!(root[life + 2], rooted, "{root:?}");
  let stood = format!("stand()\ncd({})", Object::string(at.display().to_string()).py_repr());
  assert_eq!(
    root[life - 2],
    stood,
    "the stand comes after the files, before the life words: {root:?}"
  );
  let told = &root[life - 1];
  assert!(
    told.starts_with("#stand2\nstand2_roster = ") && told.contains("\n\n#cd1\ncd1_path = "),
    "{root:?}"
  );
  let last = &root[life + 3];
  assert!(last.starts_with("#chain1\nchain1_label = 'root'"), "{last}");
  assert!(last.ends_with("chain1: Act[Never] = Act('chain1')"), "{last}");
  engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
  let two = texts(&mut engine, "chain2");
  assert_eq!(two[..=life], root[..=life], "a chain with no source holds the shared setup");
  assert!(
    two[life + 1].starts_with("#chain2\n"),
    "a chain with no source plays the stand of the setup and none of its own: {two:?}"
  );
  assert!(two.iter().all(|one| !one.contains(&rooted) && one != "z = 3"), "{two:?}");
  assert!(two.last().unwrap().contains("#chain2\nchain2_label = 'two'"), "{two:?}");
}

#[test]
fn a_chain_with_no_source_takes_each_skill_that_the_life_enabled_after_the_setup() {
  let at = place("after-setup");
  folder(&at.join(".furb").join("skills").join("note"), &kit("note", &[("word", "note.py")]), NOTE);
  let shared = Skill { name: "shared".to_owned(), life: String::new(), ..note("x = 1") };
  let mut engine = set_up(&at, vec![shared]);
  let file = projected(&at)[1].display().to_string();
  let write = verbs::Write { on: Some("chain1".to_owned()) };
  engine.write(&Text::new(file, r#"{"skills": {"note": "skills/note"}}"#), write).unwrap();
  engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
  let words: Vec<String> = rungs(&mut engine, &["chain2"]).into_iter().map(|one| one.2).collect();
  assert_eq!(words, [NOTE], "the setup holds shared, so only the later kit plays");
}

#[test]
fn a_birth_that_the_record_holds_rings_no_kit_again_and_a_new_birth_rings_each_kit() {
  let at = yard("births");
  let skills = at.join(".furb").join("skills");
  let manifest = kit("noted", &[("word", "note.py"), ("plays", "root")]);
  folder(&skills.join("noted"), &manifest, "noted_x = 1\n");
  let record = at.join("record.jsonl");
  {
    let (mut engine, _) = opening(&at, true).boot::<String>([]).unwrap();
    closed(&mut engine, "close(await skill('noted'))");
    engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
    assert_eq!(rungs(&mut engine, &["chain2"]), [], "a kit of the root alone rings no other chain");
  }
  // The kit now plays on every chain, so the record holds a birth with no rung of a kit that the
  // ear rings at a new birth, as a build whose ear rang fewer kits at a birth left it.
  let text = fs::read_to_string(&record).unwrap();
  let enable = r#"[["enable","chain1","skills","noted","#;
  let flipped: String = text
    .lines()
    .map(|line| {
      if line.starts_with(enable) {
        line.replacen(r#","root","#, r#","","#, 1) + "\n"
      } else {
        format!("{line}\n")
      }
    })
    .collect();
  assert_ne!(flipped, text, "the record holds the enable of the kit");
  fs::write(&record, flipped).unwrap();
  fs::remove_file(at.join("record.jsonl.image")).ok();
  let (mut engine, _) = opening(&at, true).boot::<String>([]).unwrap();
  assert!(engine.raised().is_none(), "{:?}", engine.raised());
  assert_eq!(
    rungs(&mut engine, &["chain2"]),
    [],
    "the replay of a birth rings what the record holds"
  );
  engine.chain(verbs::Chain { label: Some("three".to_owned()), ..Default::default() }).unwrap();
  let later = rungs(&mut engine, &["chain3"]);
  assert_eq!(later.len(), 1, "a new birth rings each kit that the life enabled: {later:?}");
}

#[test]
fn the_setup_plays_no_read_and_no_run_for_a_skill_whose_word_is_blank() {
  let at = place("blank");
  let kept = Skill { name: "kept".to_owned(), life: String::new(), ..note("x = 1") };
  let blank = Skill { name: "blank".to_owned(), life: String::new(), ..note("\n") };
  let mut engine = set_up(&at, vec![kept, blank]);
  let on = verbs::Transcript { on: Some("chain1".to_owned()), of: None, at: None };
  let text = |one: &Fact, at: usize| one.word(at).and_then(|one| one.as_str().map(str::to_owned));
  let mut runs = Vec::new();
  let mut reads = Vec::new();
  for one in engine.transcript(on).unwrap() {
    match one.kind() {
      "run" if one.by() == "extensions" => runs.push(text(&one, 2).unwrap_or_default()),
      "rung" if one.by() == "chain1" => reads.push(text(&one, 1).unwrap_or_default()),
      _ => {}
    }
  }
  assert!(runs.is_empty(), "the setup makes no run of its own: {runs:?}");
  assert!(reads.iter().any(|one| one.contains("kept.py")), "{reads:?}");
  assert!(reads.iter().all(|one| !one.contains("blank.py")), "nor a read of its file: {reads:?}");
}

#[test]
fn a_later_life_on_a_new_standing_plays_a_stand_on_each_chain_and_a_cd_where_the_chain_ran_none_of_its_own()
 {
  let at = place("restand");
  let (sub, other) = (at.join("sub"), at.join("other"));
  fs::create_dir_all(&sub).unwrap();
  fs::create_dir_all(&other).unwrap();
  let last = |engine: &mut Engine, chain: &str| -> String {
    let turns = engine.turns(verbs::Turns { on: Some(chain.to_owned()) }).unwrap();
    let mut said =
      turns.iter().filter(|one| entry(&one.as_ref(), 0).unwrap().as_str() == Some("assistant"));
    entry(&said.next_back().unwrap().as_ref(), 1).unwrap().as_str().unwrap().to_owned()
  };
  let stand = |engine: &mut Engine, chain: &str| -> String {
    let turns = engine.turns(verbs::Turns { on: Some(chain.to_owned()) }).unwrap();
    let said =
      turns.iter().filter(|one| entry(&one.as_ref(), 0).unwrap().as_str() == Some("assistant"));
    let mut words = said.map(|one| entry(&one.as_ref(), 1).unwrap().as_str().unwrap().to_owned());
    words.find(|one| one.starts_with("stand()")).unwrap()
  };
  let mut engine = set_up(&at, vec![]);
  for label in ["two", "three"] {
    engine.chain(verbs::Chain { label: Some(label.to_owned()), ..Default::default() }).unwrap();
  }
  let moved = verbs::Rung {
    word: Some("cd('sub')".to_owned()),
    on: Some("chain3".to_owned()),
    ..Default::default()
  };
  engine.rung(moved).unwrap();
  let stood = format!("stand()\ncd({})", Object::string(at.display().to_string()).py_repr());
  assert_eq!(
    stand(&mut engine, "chain2"),
    stood,
    "a chain with no source holds the standing of the setup"
  );
  drop(engine);
  let mut engine = set_up_in(&at, vec![], &other);
  let stood = format!("stand()\ncd({})", Object::string(other.display().to_string()).py_repr());
  assert_eq!(last(&mut engine, "chain1"), stood, "the cd of the setup is no cd of the root");
  assert_eq!(last(&mut engine, "chain2"), stood);
  assert_eq!(
    last(&mut engine, "chain3"),
    "stand()",
    "a chain that ran a cd of its own stays where it stands"
  );
  let cwd = |engine: &mut Engine, chain: &str| {
    engine.cwd(verbs::Cwd { on: Some(chain.to_owned()) }).unwrap()
  };
  let (two, three) = (cwd(&mut engine, "chain2"), cwd(&mut engine, "chain3"));
  assert!(Path::new(&two).ends_with("other"), "the cd moved the chain: {two}");
  assert!(Path::new(&three).ends_with("sub"), "its own cd holds: {three}");
  drop(engine);
  let mut engine = set_up_in(&at, vec![], &other);
  assert_eq!(
    last(&mut engine, "chain2"),
    stood,
    "a later life on the same standing plays nothing more"
  );
}

/// The chain and the word of each rung that the ear of the kits made on these chains, in
/// order.
fn words(engine: &mut Engine, chains: &[&str]) -> Vec<(String, String)> {
  rungs(engine, chains).into_iter().map(|(_, chain, word)| (chain, word)).collect()
}

/// The words of each fact enable that the record at a place keeps.
fn enables(at: &Path) -> Vec<String> {
  let kept = world::kept(at.join("record.jsonl")).unwrap();
  let facts = kept.iter().map(|one| Fact::of(entry(&one.as_ref(), 0).unwrap()).unwrap());
  let enabled = facts
    .filter(|one| one.kind() == "enable")
    .map(|one| one.word(1).unwrap().as_str().unwrap().to_owned());
  enabled.collect()
}

#[test]
fn a_later_life_given_a_new_word_reloads_it_and_each_chain_plays_what_changed_alone_so_its_state_stays()
 {
  let at = place("reload");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let first = format!("{NOTE}\n\nseen = ['first']");
  let newer = "seen = []\n\ndef note(on=\"\"):\n  return read(\"other.txt\", on=on)\n\nLIMIT = 2";
  let defined = "def note(on=\"\"):\n  return read(\"other.txt\", on=on)\n\nLIMIT = 2";
  let full = format!("{first}\n\nnote()");
  {
    let mut engine = lived(&at, vec![note(&first)]);
    engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
  }
  let expected = [
    ("chain1".to_owned(), full.clone()),
    ("chain1".to_owned(), defined.to_owned()),
    ("chain2".to_owned(), full),
    ("chain2".to_owned(), defined.to_owned()),
  ];
  {
    let mut engine = lived(&at, vec![note(newer)]);
    assert_eq!(words(&mut engine, &["chain1", "chain2"]), expected);
    let word = Some("write(Text('seen.txt', repr((seen, LIMIT))))".to_owned());
    engine.rung(verbs::Rung { word, on: Some("chain1".to_owned()), ..Default::default() }).unwrap();
    assert_eq!(
      fs::read_to_string(at.join("seen.txt")).unwrap(),
      "(['first'], 2)",
      "a name of state keeps its value"
    );
  }
  assert_eq!(enables(&at), [first.clone(), newer.to_owned()]);
  let mut engine = lived(&at, vec![note(newer)]);
  assert_eq!(
    words(&mut engine, &["chain1", "chain2"]),
    expected,
    "a later life plays the same rungs again"
  );
  assert_eq!(enables(&at), [first, newer.to_owned()], "and enables nothing more");
  let root = engine
    .transcript(verbs::Transcript { on: Some("chain1".to_owned()), of: None, at: None })
    .unwrap();
  assert_eq!(enabled(&root), [note(newer)], "the life runs the word that it enabled last");
}

#[test]
fn the_reloads_of_a_word_are_each_definition_that_changed_and_each_name_of_state_that_only_it_assigns()
 {
  let all = |was: &str, word: &str| reloads(was, word, &mut BTreeSet::new());
  let word = "import json\n\nseen = []\nLIMIT = 2\nnames: dict = globals().setdefault(\"names\", {})\nmixed_Case = 5\nleft, right = 1, 2\nLATER: int\n\ndef note():\n  return 1\n\nnote()\nif LIMIT:\n  other = 1";
  assert_eq!(
    all("", word),
    "import json\n\nseen = globals().setdefault(\"seen\", [])\n\nLIMIT = 2\n\nnames: dict = globals().setdefault(\"names\", {})\n\nmixed_Case = globals().setdefault(\"mixed_Case\", 5)\n\ndef note():\n  return 1"
  );
  assert_eq!(all(word, word), "", "a word that did not change plays nothing");
  let newer = word.replace("return 1", "return 2").replace("seen = []", "seen = [1]");
  assert_eq!(
    all(word, &newer),
    "def note():\n  return 2",
    "a chain keeps the value of a name of state that the former word assigned"
  );
  assert_eq!(all(word, &word.replace("\nnote()", "\nnote(1)")), "", "a call is no definition");
  assert_eq!(all(word, "def broken(:"), "def broken(:", "a word that does not parse stays whole");
}

#[test]
fn a_definition_that_reads_a_changed_name_as_it_runs_reloads_with_it_and_one_that_reads_it_at_a_call_does_not()
 {
  let was = "LIMIT = 1\n\nTWICE = LIMIT * 2\n\nclass Base:\n  x = 1\n\nclass Child(Base):\n  pass\n\ndef held(most=TWICE):\n  return most\n\ndef called(most: LIMIT = 0):\n  return LIMIT";
  let mut moved = BTreeSet::new();
  assert_eq!(
    reloads(was, &was.replace("LIMIT = 1", "LIMIT = 3"), &mut moved),
    "LIMIT = 3\n\nTWICE = LIMIT * 2\n\ndef held(most=TWICE):\n  return most"
  );
  let later = "def after(most=TWICE):\n  return most\n\ndef apart():\n  return TWICE";
  assert_eq!(
    reloads(later, later, &mut moved),
    "def after(most=TWICE):\n  return most",
    "a kit after it that did not change plays what holds a former value alone"
  );
  assert_eq!(
    reloads(was, &was.replace("x = 1", "x = 2"), &mut BTreeSet::new()),
    "class Base:\n  x = 2\n\nclass Child(Base):\n  pass"
  );
}

#[test]
fn a_reload_plays_a_new_function_and_a_new_name_of_state_and_keeps_the_state_that_a_chain_holds() {
  let at = place("fresh");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let first = format!("{NOTE}\n\nseen = ['first']");
  let newer = "seen = []\nfresh: dict = {'made': 1}\nTRAIN = 3\n\ndef trained():\n  return TRAIN";
  let defined = "fresh: dict = globals().setdefault(\"fresh\", {'made': 1})\n\nTRAIN = 3\n\ndef trained():\n  return TRAIN";
  let full = format!("{first}\n\nnote()");
  {
    let mut engine = lived(&at, vec![note(&first)]);
    engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
  }
  let expected = [
    ("chain1".to_owned(), full.clone()),
    ("chain1".to_owned(), defined.to_owned()),
    ("chain2".to_owned(), full),
    ("chain2".to_owned(), defined.to_owned()),
  ];
  let mut engine = lived(&at, vec![note(newer)]);
  assert_eq!(words(&mut engine, &["chain1", "chain2"]), expected);
  for chain in ["chain1", "chain2"] {
    let word = Some("write(Text('seen.txt', repr((seen, fresh, trained()))))".to_owned());
    engine.rung(verbs::Rung { word, on: Some(chain.to_owned()), ..Default::default() }).unwrap();
    assert_eq!(
      fs::read_to_string(at.join("seen.txt")).unwrap(),
      "(['first'], {'made': 1}, 3)",
      "a new function and a new name of state play, and the state that the chain holds stays"
    );
  }
}

#[test]
fn a_reload_plays_again_what_a_later_kit_binds_of_the_names_that_moved_and_nothing_of_a_kit_that_none_reaches()
 {
  let at = place("later");
  let later = "def greeting():\n  return 'over'";
  let over = Skill {
    name: "over".to_owned(),
    word: format!("{later}\n\ndef apart():\n  return 'apart'"),
    life: String::new(),
    root: false,
    file: String::new(),
  };
  let manifest = format!("{}replaces = [\"greeting\"]\n", kit("over", &[("word", "note.py")]));
  folder(&at.join(".furb").join("skills").join("over"), &manifest, &over.word);
  let first = format!("{NOTE}\n\ndef greeting():\n  return 'note'");
  let newer = format!("{first}\n\nLIMIT = 2");
  let moved = newer.replace("'note'", "'moved'");
  drop(lived(&at, vec![note(&first), over.clone()]));
  drop(lived(&at, vec![note(&newer), over.clone()]));
  let mut engine = lived(&at, vec![note(&moved), over.clone()]);
  let expected = [
    format!("{first}\n\nnote()"),
    over.word,
    "LIMIT = 2".to_owned(),
    "def greeting():\n  return 'moved'".to_owned(),
    later.to_owned(),
  ];
  assert_eq!(words(&mut engine, &["chain1"]), expected.map(|word| ("chain1".to_owned(), word)));
  let word = Some("write(Text('greeting.txt', greeting()))".to_owned());
  engine.rung(verbs::Rung { word, on: Some("chain1".to_owned()), ..Default::default() }).unwrap();
  assert_eq!(
    fs::read_to_string(at.join("greeting.txt")).unwrap(),
    "over",
    "the later kit binds greeting again"
  );
}

/// Why the kit `one` that binds `greeted` does not play beside the kit `two` that binds it too,
/// when the kit `last` of the two plays last.
fn clashes(one: &str, two: &str, last: &str) -> String {
  format!(
    "The skill {one} does not play: The kit {one} binds greeted, which the kit {two} binds too, \
     and each word of a chain reads the last one: give each a name of its own, or name it under \
     replaces in the furb.toml of {last}, which plays last"
  )
}

#[test]
fn a_kit_that_binds_a_name_of_a_kit_before_it_does_not_play_unless_its_manifest_replaces_that_name()
{
  let at = place("clash");
  let places = places(&at);
  let project = at.join("project");
  let word = |of: &str| {
    format!(
      "import re\nfrom typing import Any\n\n\ndef greeted() -> Any:\n  return re.escape('{of}')\n"
    )
  };
  let manifest = |name: &str| kit(name, &[("word", "note.py")]);
  folder(&project.join("near"), &manifest("near"), &word("near"));
  folder(&project.join("over"), &manifest("over"), &word("over"));
  let given = r#"{"skills": {"near": "../near", "over": "../over"}}"#;
  config(&project.join(".furb").join("config.json"), given);
  let playing = || {
    let (on, refused) = configured(&places, &project).unwrap();
    (on.into_iter().map(|one| one.name).skip(5).collect::<Vec<_>>(), refused)
  };
  assert_eq!(playing(), (vec!["near".to_owned()], vec![clashes("over", "near", "over")]));
  let replacing = format!("{}replaces = [\"greeted\"]\n", manifest("over"));
  folder(&project.join("over"), &replacing, &word("over"));
  assert_eq!(playing(), (vec!["near".to_owned(), "over".to_owned()], vec![]));
}

#[test]
fn a_new_word_that_takes_a_name_of_a_kit_that_the_life_runs_after_it_leaves_both_as_they_run() {
  let at = place("clash-reload");
  let greeted = |of: &str| format!("def greeted():\n  return '{of}'");
  let over = Skill {
    name: "over".to_owned(),
    word: greeted("over"),
    life: String::new(),
    root: false,
    file: String::new(),
  };
  drop(lived(&at, vec![note(NOTE), over.clone()]));
  let newer = format!("{NOTE}\n\n{}", greeted("note"));
  drop(lived(&at, vec![note(&newer), over.clone()]));
  let mut engine = lived(&at, vec![note(&newer), over.clone()]);
  assert_eq!(enables(&at), [NOTE.to_owned(), over.word]);
  assert_eq!(
    notes(&mut engine),
    [clashes("note", "over", "over")],
    "each later open tells it no more"
  );
}

#[test]
fn a_new_chain_tells_no_word_of_a_kit_that_another_chain_loaded_and_runs_its_names() {
  let at = yard("unheard");
  let word = "def noted():\n  return 'noted here'\n";
  let manifest = kit("noted", &[("word", "note.py")]);
  folder(&at.join(".furb").join("skills").join("noted"), &manifest, word);
  let (mut engine, _) = opening(&at, true).boot::<String>([]).unwrap();
  closed(&mut engine, "close(await skill('noted'))");
  engine.chain(verbs::Chain { label: Some("two".to_owned()), ..Default::default() }).unwrap();
  let on = Some("chain2".to_owned());
  let turns = engine.turns(verbs::Turns { on: on.clone() }).unwrap();
  let told: String = turns.iter().map(|one| one.as_ref().py_repr()).collect();
  assert_eq!(
    (
      told.matches("noted here").count(),
      told.matches("rung(read('skills://noted', HIDDEN))").count()
    ),
    (0, 1),
    "a new chain tells the name of the kit once and none of its word: {told}"
  );
  let word = Some("write(Text('noted.txt', noted()))".to_owned());
  engine.rung(verbs::Rung { word, on, ..Default::default() }).unwrap();
  assert_eq!(fs::read_to_string(at.join("noted.txt")).unwrap(), "noted here");
}

#[test]
fn a_write_of_the_life_in_the_folder_of_a_skill_that_a_config_turns_on_reloads_it() {
  let at = place("rewrite");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let root = at.join(".furb").join("skills").join("note");
  folder(&root, &kit("note", &[("word", "note.py"), ("life", "note()")]), NOTE);
  config(&at.join(".furb").join("config.json"), r#"{"skills": {"note": "skills/note"}}"#);
  let mut engine = lived(&at, vec![load("note", &root).unwrap()]);
  let newer = "def note(on=\"\"):\n  return read(\"other.txt\", on=on)\n";
  let file = root.join("note.py").display().to_string();
  engine.write(&Text::new(file, newer), verbs::Write { on: Some("chain1".to_owned()) }).unwrap();
  let expected =
    [NOTE, "note()", newer.trim_end()].map(|word| ("chain1".to_owned(), word.to_owned()));
  assert_eq!(words(&mut engine, &["chain1"]), expected);
  assert_eq!(enables(&at), [NOTE.to_owned(), newer.trim_end().to_owned()]);
  fs::write(at.join("elsewhere.py"), "").unwrap();
  let other = at.join("elsewhere.py").display().to_string();
  engine
    .write(&Text::new(other, "X = 1\n"), verbs::Write { on: Some("chain1".to_owned()) })
    .unwrap();
  assert_eq!(enables(&at).len(), 2, "a write outside the folder of a kit reloads nothing");
}

#[test]
fn a_stand_after_a_reload_enables_no_former_word_of_a_kit_that_the_life_runs() {
  let at = place("stand-reload");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  let root = at.join(".furb").join("skills").join("note");
  folder(&root, &kit("note", &[("word", "note.py"), ("life", "note()")]), NOTE);
  config(&at.join(".furb").join("config.json"), r#"{"skills": {"note": "skills/note"}}"#);
  let mut engine = lived(&at, vec![load("note", &root).unwrap()]);
  let newer = "def note(on=\"\"):\n  return read(\"other.txt\", on=on)\n";
  let file = root.join("note.py").display().to_string();
  engine.write(&Text::new(file, newer), verbs::Write { on: Some("chain1".to_owned()) }).unwrap();
  engine.stand(verbs::Stand { on: Some("chain1".to_owned()) }).unwrap();
  assert_eq!(
    enables(&at),
    [NOTE.to_owned(), newer.trim_end().to_owned()],
    "the word that the host gave at the boot does not come back"
  );
}

#[test]
fn the_local_config_of_a_project_comes_after_its_config_and_wins_for_a_name() {
  let at = place("local");
  let places = Places { config: at.join("user"), home: None };
  let project = at.join("project");
  let furb = project.join(".furb");
  assert_eq!(
    configs(&places.config, &project),
    [at.join("user").join("config.json"), furb.join("config.json"), furb.join("config.local.json")],
    "each reader reads the user, the project, then the local config of the project"
  );
  folder(&project.join("near"), &kit("near", &[("word", "note.py")]), "n = 1");
  config(&furb.join("config.json"), r#"{"skills": {"near": "../near", "skills": false}}"#);
  let names = |got: Vec<Skill>| got.into_iter().map(|one| one.name).collect::<Vec<_>>();
  assert_eq!(
    names(configured(&places, &project).unwrap().0),
    ["catchup", "memory", "compaction", "naming", "near"]
  );
  config(
    &furb.join("config.local.json"),
    r#"{"skills": {"near": false, "skills": true, "web": true}}"#,
  );
  assert_eq!(
    names(configured(&places, &project).unwrap().0),
    ["catchup", "memory", "skills", "compaction", "naming", "web"],
    "the local config wins for a name"
  );
}

#[test]
fn a_worktree_with_no_local_config_reads_the_one_of_its_main_checkout_and_its_own_wins() {
  let at = place("worktree");
  let places = Places { config: at.join("user"), home: None };
  let (main, tree) = (at.join("main"), at.join("tree"));
  let marks = main.join(".git/worktrees/tree");
  fs::create_dir_all(&marks).unwrap();
  fs::create_dir_all(&tree).unwrap();
  fs::write(tree.join(".git"), format!("gitdir: {}\n", marks.display())).unwrap();
  config(&main.join(".furb/config.local.json"), r#"{"skills": {"web": true}}"#);
  let names = || configured(&places, &tree).unwrap().0.into_iter().map(|one| one.name).collect();
  let turned: Vec<String> = names();
  assert_eq!(turned, ["catchup", "memory", "skills", "compaction", "naming", "web"]);
  assert_eq!(
    projected(&tree),
    [tree.join(".furb/config.json"), main.join(".furb/config.local.json")]
  );
  config(&tree.join(".furb/config.local.json"), r#"{"skills": {"web": false}}"#);
  let turned: Vec<String> = names();
  assert_eq!(turned, ["catchup", "memory", "skills", "compaction", "naming"], "its own wins");
}

#[test]
fn a_write_of_the_local_config_of_the_project_turns_on_each_skill_that_it_gives_by_its_path() {
  let at = place("local-write");
  fs::write(at.join("note.txt"), "noted\n").unwrap();
  folder(&at.join(".furb").join("skills").join("note"), &kit("note", &[("word", "note.py")]), NOTE);
  let mut engine = lived(&at, vec![]);
  let file = projected(&at)[1].display().to_string();
  let text = r#"{"skills": {"note": "skills/note"}}"#;
  engine.write(&Text::new(file, text), verbs::Write { on: Some("chain1".to_owned()) }).unwrap();
  assert_eq!(enables(&at), [NOTE.to_owned()]);
}
#[test]
fn a_write_of_the_config_of_the_user_turns_on_each_skill_that_it_gives_by_its_path() {
  let at = place("user-write");
  fs::create_dir_all(at.join("user")).unwrap();
  folder(&at.join("kits").join("note"), &kit("note", &[("word", "note.py")]), NOTE);
  let mut engine = lived(&at, vec![]);
  let text = r#"{"skills": {"note": "../kits/note"}}"#;
  let write = verbs::Write { on: Some("chain1".to_owned()) };
  engine.write(&Text::new("config://config.json".to_owned(), text), write).unwrap();
  assert_eq!(enables(&at), [NOTE.to_owned()]);
}
#[test]
fn a_write_of_a_config_that_gives_another_folder_for_a_kit_that_the_life_runs_reloads_it() {
  let at = place("replaced-write");
  fs::create_dir_all(at.join("user")).unwrap();
  folder(&at.join("kits").join("note"), &kit("note", &[("word", "note.py")]), NOTE);
  let mut engine = lived(&at, vec![Skill { life: String::new(), ..note("x = 1") }]);
  let text = r#"{"skills": {"note": "../kits/note"}}"#;
  for _ in 0..2 {
    let write = verbs::Write { on: Some("chain1".to_owned()) };
    engine.write(&Text::new("config://config.json".to_owned(), text), write).unwrap();
  }
  assert_eq!(enables(&at), ["x = 1".to_owned(), NOTE.to_owned()], "a word that it runs stays");
}
#[test]
fn a_write_of_a_config_that_gives_the_former_key_tells_the_note_at_each_write() {
  let at = place("former-write");
  folder(&at.join(".furb").join("skills").join("note"), &kit("note", &[("word", "note.py")]), NOTE);
  let mut engine = lived(&at, vec![]);
  let file = projected(&at)[1].display().to_string();
  let text = r#"{"extensions": {"note": "skills/note"}}"#;
  for _ in 0..2 {
    engine
      .write(&Text::new(file.clone(), text), verbs::Write { on: Some("chain1".to_owned()) })
      .unwrap();
  }
  let on = verbs::Transcript { on: Some("chain1".to_owned()), of: None, at: None };
  let told = engine
    .transcript(on)
    .unwrap()
    .iter()
    .filter(|one| one.kind() == "tell")
    .filter_map(|one| one.word(0).and_then(|notes| entry(&notes, 0)))
    .filter_map(|note| note.as_str().map(str::to_owned))
    .filter(|note| note.contains("is now skills"))
    .collect::<Vec<_>>();
  let note = format!("The key extensions of {file} is now skills, so it turns nothing on");
  assert_eq!(
    told,
    [note.clone(), note],
    "a note that an open replays is not a note that a write tells"
  );
  assert_eq!(enables(&at), Vec::<String>::new(), "the former key turns nothing on");
}

#[test]
fn a_fact_enable_gives_the_name_of_its_skill_and_the_program_that_it_names() {
  let at = yard("enable");
  let skills = at.join(".furb").join("skills");
  let noted = kit("noted", &[("word", "note.py"), ("process", "run.py")]);
  folder(&skills.join("noted"), &noted, "noted_x = 1\n");
  folder(&skills.join("bare"), &kit("bare", &[("word", "note.py")]), "bare_x = 1\n");
  let (mut engine, _) = opening(&at, true).boot::<String>([]).unwrap();
  closed(&mut engine, "close([await skill('noted'), await skill('bare')])");
  let on = verbs::Transcript { on: Some("chain1".to_owned()), of: None, at: None };
  let facts = engine.transcript(on).unwrap();
  let enabled: Vec<Enabled> = facts.iter().filter_map(enabled_by).collect();
  assert_eq!(enabled.len(), facts.iter().filter(|one| one.kind() == "enable").count());
  let has = |name: &str, program: Option<&str>| Enabled {
    name: name.to_owned(),
    program: program.map(str::to_owned),
    view: None,
  };
  // The World writes a path under the home of the user with `~`, as a yard in the temporary folder
  // of Windows, which stands in the home.
  let program = skills.join("noted").join("run.py");
  let program =
    match env::home_dir().and_then(|home| Some(program.strip_prefix(home).ok()?.to_owned())) {
      Some(rest) => format!("~{}{}", path::MAIN_SEPARATOR, rest.display()),
      None => program.display().to_string(),
    };
  assert_eq!(enabled[0], has("catchup", None), "an enable of a config names no program");
  assert_eq!(enabled[enabled.len() - 2..], [has("noted", Some(&program)), has("bare", Some(""))]);
}

#[test]
fn a_skill_of_the_project_with_no_word_and_the_name_of_an_official_one_leaves_that_one_on() {
  let at = Yard::new("plain-official");
  let plain = at.join(".furb").join("skills").join("memory").join("SKILL.md");
  config(&plain, "---\nname: memory\ndescription: How this project keeps its notes.\n---\n");
  let (on, refused) = configured(&places(&at), &at).expect("the configs read");
  assert!(on.iter().any(|one| one.name == "memory"), "{on:?}");
  assert!(refused.is_empty(), "{refused:?}");
}

#[test]
fn a_config_that_gives_the_former_key_turns_nothing_on_and_says_that_the_key_is_now_skills() {
  let at = Yard::new("former-key");
  let file = at.join(".furb").join("config.json");
  config(&file, r#"{"extensions": {"memory": false, "notes": "notes"}}"#);
  let (on, refused) = configured(&places(&at), &at).expect("the configs read");
  assert!(on.iter().any(|one| one.name == "memory"), "{on:?}");
  assert!(!on.iter().any(|one| one.name == "notes"), "{on:?}");
  let told =
    format!("The key extensions of {} is now skills, so it turns nothing on", file.display());
  assert_eq!(refused, [told]);
}

/// The crate on crates.io holds the manifest, the word and the interface of each official
/// kit, which the build of the crate includes: a folder of `.agents/skills` that holds the
/// file of its word. The other skills of that folder are no part of the crate.
#[test]
fn the_crate_holds_each_official_skill() {
  let root = Path::new(env!("CARGO_MANIFEST_DIR"));
  let manifest = fs::read_to_string(root.join("Cargo.toml")).unwrap();
  let folders = fs::read_dir(root.join(".agents").join("skills")).unwrap();
  let mut lacked = Vec::new();
  let mut official = Vec::new();
  for folder in folders {
    let name = folder.unwrap().file_name().to_string_lossy().into_owned();
    if !root.join(".agents/skills").join(&name).join(format!("{name}.py")).is_file() {
      continue;
    }
    official.push(name.clone());
    for file in ["furb.toml".to_owned(), format!("{name}.py*")] {
      let line = format!("\"/.agents/skills/{name}/{file}\"");
      if !manifest.contains(&line) {
        lacked.push(line);
      }
    }
  }
  let at = place("official");
  let each: serde_json::Map<_, _> =
    official.iter().map(|name| (name.clone(), true.into())).collect();
  let turned = serde_json::json!({ "skills": each }).to_string();
  config(&at.join("user").join("config.json"), &turned);
  let (on, refused) = configured(&places(&at), &at).unwrap();
  let on: Vec<String> = on.into_iter().map(|one| one.name).collect();
  assert!(refused.is_empty(), "{refused:?}");
  assert!(
    official.iter().all(|name| on.contains(name)),
    "each folder is an official skill: {on:?}"
  );
  assert!(lacked.is_empty(), "the include of Cargo.toml lacks {lacked:?}");
}

#[test]
fn a_word_of_a_skill_that_binds_a_name_of_the_engine_in_a_block_a_def_a_walrus_a_capture_or_a_global_binds_it()
 {
  let at = place("bound");
  let bound = |word: &str| {
    folder(&at.join("bound"), &kit("note", &[("word", "note.py")]), word);
    load("note", &at.join("bound")).err().map(|no| no.message())
  };
  let binds = |name: &str| {
    Some(format!(
      "The word note.py binds {name} of the engine at its top, which each word of a chain reads: \
       give each a name of its own: {}",
      at.join("bound").join("furb.toml").display()
    ))
  };
  assert_eq!(bound("if True:\n  over = 1"), binds("over"));
  assert_eq!(bound("def under():\n  pass"), binds("under"));
  assert_eq!(bound("(question := 1)"), binds("question"));
  assert_eq!(bound("match 1:\n  case scope:\n    pass"), binds("scope"));
  assert_eq!(bound("def f():\n  global lineage\n  lineage = 1"), binds("lineage"));
  assert_eq!(bound("accepts = None\nactor = 'x'\nimport re"), None);
}
