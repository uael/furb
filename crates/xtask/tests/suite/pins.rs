//! The task `pins`, on a repository in a yard that carries a kit of another repository there.
#![expect(clippy::panic, reason = "a panic is how a test fails")]

use std::{
  fs,
  path::{Path, PathBuf},
  process,
};

use toml::Table;

use crate::{ended, git, held, xtask, yard::Yard};

const HEAD: &str = "# The pins.\n# A person writes this head.\n";
const PINS: &str = ".agents/skills/pins.toml";
/// The sha256 of each file of the kit, as `shasum -a 256` gives it.
const ONE: &str = "42e14e4092cbc66afe6d6b858aa43f80f184d359c5c0575557227d7357cd0d1c";
const TWO: &str = "293d390dc4d1bc831b3acd27d51e8c51093caed28e617fe3663a8285ffa25eb6";
const TEST: &str = "03481a56daf9beb1a49e467a3e3ccd654ea68771567825a9745662410dc8a94c";

/// The repository of the kit `say`, and one that carries the kit, with no copy of it yet.
struct Carried {
  kit: PathBuf,
  home: PathBuf,
  /// The commits of the kit: the second one changes the word, and moves the test.
  commits: [String; 2],
}

fn carried(yard: &Path) -> Carried {
  let (kit, home) = (yard.join("kit"), yard.join("home"));
  let files = [
    (".gitattributes", "/.* export-ignore\n/README.md export-ignore\n"),
    ("README.md", "The page of the kit.\n"),
    ("say.py", "said = 1\n"),
    ("test/test_one.py", "assert True\n"),
  ];
  held(&kit, &files);
  git(&kit, &["commit", "-qm", "one"]);
  let one = git(&kit, &["rev-parse", "HEAD"]);
  written(&kit.join("say.py"), "said = 2\n");
  git(&kit, &["mv", "test/test_one.py", "test/test_two.py"]);
  git(&kit, &["commit", "-qam", "two"]);
  let two = git(&kit, &["rev-parse", "HEAD"]);
  held(&home, &[(PINS, &pinned(&kit, &one))]);
  Carried { kit, home, commits: [one, two] }
}

/// The file of the pins with the kit at a commit, and no sum yet.
fn pinned(kit: &Path, commit: &str) -> String {
  format!("{HEAD}\n[say]\nsource = '{}'\ncommit = \"{commit}\"\n", kit.display())
}

fn written(path: &Path, text: &str) {
  fs::write(path, text).unwrap_or_else(|no| panic!("{} was not made: {no}", path.display()));
}

/// What the task says with these words: its code, its output and its errors.
fn said(home: &Path, words: &[&str]) -> (Option<i32>, String, String) {
  ended(&mut xtask(home, [&["pins"][..], words].concat()))
}

fn table(text: &str) -> Table {
  toml::from_str(text).unwrap_or_else(|no| panic!("{text} is no table: {no}"))
}

fn passed() -> (Option<i32>, String, String) {
  (Some(0), String::new(), String::new())
}

#[test]
fn a_copy_fails_where_it_is_not_as_its_pin_names_it() {
  let yard = Yard::new(format!("xtask-pins-{}", process::id()));
  let Carried { kit, home, .. } = carried(&yard);
  assert_eq!(said(&home, &["--fetch"]), passed());
  assert_eq!(said(&home, &[]), passed(), "a copy that a fetch wrote is as its pin names it");
  let copy = home.join(".agents/skills/say");
  written(&copy.join("say.py"), "said = 3\n");
  written(&copy.join("more.py"), "");
  fs::remove_file(copy.join("test/test_one.py")).unwrap_or_else(|no| panic!("the test: {no}"));
  let wrong = format!(
    "\
.agents/skills/say/more.py is not as its pin names it
.agents/skills/say/say.py is not as its pin names it
.agents/skills/say/test/test_one.py is not as its pin names it
.agents/skills/say is a copy of {}: change the kit there, name the new commit in {PINS}, then run \
     cargo xtask pins --fetch
",
    kit.display()
  );
  assert_eq!(said(&home, &[]), (Some(1), String::new(), wrong));
}

#[test]
fn a_fetch_writes_the_kit_at_the_commit_of_its_pin_and_the_sum_of_each_file() {
  let yard = Yard::new(format!("xtask-pins-{}", process::id()));
  let Carried { kit, home, commits: [one, two] } = carried(&yard);
  let copy = home.join(".agents/skills/say");
  for (commit, sum, test, gone) in [
    (one, ONE, "test/test_one.py", "test/test_two.py"),
    (two, TWO, "test/test_two.py", "test/test_one.py"),
  ] {
    let text = fs::read_to_string(home.join(PINS)).unwrap_or_default();
    let pins = table(&text);
    let before = pins["say"]["commit"].as_str().unwrap_or_default();
    written(&home.join(PINS), &text.replace(before, &commit));
    assert_eq!(said(&home, &["--fetch"]), passed());
    let text = fs::read_to_string(home.join(PINS)).unwrap_or_default();
    let files = format!("[say.files]\n\"say.py\" = \"{sum}\"\n\"{test}\" = \"{TEST}\"\n");
    let whole = pinned(&kit, &commit) + &files;
    assert_eq!(table(&text), table(&whole));
    assert!(text.starts_with(HEAD), "{text}");
    assert!(copy.join(test).is_file() && !copy.join(gone).exists(), "{test} stands alone");
    assert!(!copy.join("README.md").exists(), "the page of the kit is no part of it");
    assert_eq!(said(&home, &[]), passed());
  }
}

#[test]
fn a_pin_that_names_a_branch_is_refused() {
  let yard = Yard::new(format!("xtask-pins-{}", process::id()));
  let Carried { kit, home, .. } = carried(&yard);
  written(&home.join(PINS), &pinned(&kit, "main"));
  let why = "cargo xtask: the pin of the kit say names the commit \"main\": name its full hash of \
             40 digits, since a branch or a tag can move\n";
  for words in [&[][..], &["--fetch"]] {
    assert_eq!(said(&home, words), (Some(1), String::new(), why.to_owned()));
  }
}
