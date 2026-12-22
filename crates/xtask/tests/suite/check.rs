//! The task `check`: which lanes and which commands the files of a change reach.

#[cfg(unix)]
use std::process;
use std::{env, fs, path::Path, process::Command};
#[cfg(unix)]
use std::{num::NonZero, thread};

use crate::{ended, xtask};
#[cfg(unix)]
use crate::{
  held, shimmed,
  yard::{self, Yard},
};

/// The lines of the plan of the check for these files, from the root of the repository.
fn plan(files: &[&str]) -> Vec<String> {
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let (code, out, err) =
    ended(&mut xtask(&root, [&["check", "--plan", "--files"][..], files].concat()));
  assert_eq!(code, Some(0), "{err}");
  out.lines().map(|line| line.split_once(": ").map_or(line, |(lane, _)| lane).to_owned()).collect()
}

/// The command of a lane in the plan for these files.
fn command(files: &[&str], lane: &str) -> String {
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let (_, out, _) = ended(&mut xtask(&root, [&["check", "--plan", "--files"][..], files].concat()));
  out
    .lines()
    .rev()
    .find_map(|line| line.strip_prefix(&format!("{lane}: ")))
    .unwrap_or_default()
    .to_owned()
}

#[test]
fn a_plan_of_a_file_of_rust_needs_no_cargo() {
  // The tests of an archive run where no cargo and no rust stand, so the plan reads the manifests:
  // a PATH that holds git alone finds no cargo, and a cargo of rustup would install its toolchain.
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let path = env::var_os("PATH").unwrap_or_default();
  let git = env::split_paths(&path)
    .find(|one| one.join("git").is_file() || one.join("git.exe").is_file())
    .expect("a git in the PATH");
  let mut planned = xtask(&root, ["check", "--plan", "--files", "crates/window/src/model.rs"]);
  let (code, out, err) = ended(planned.env("PATH", &git));
  assert_eq!(code, Some(0), "{err}");
  assert!(out.contains("-p furb-window"), "{out}");
}

#[test]
fn a_line_of_prose_reaches_the_hooks_of_a_commit_alone() {
  assert_eq!(plan(&["docs/develop.md"]), ["form"]);
}

#[test]
fn a_file_of_the_window_reaches_its_crate_and_the_lint_of_each_system_and_no_suite_of_python() {
  assert_eq!(plan(&["crates/window/src/model.rs"]), ["form", "lint", "rust", "targets"]);
  assert!(command(&["crates/window/src/model.rs"], "rust").contains("-p furb-window"));
  assert!(!command(&["crates/window/src/model.rs"], "rust").contains("-p furb "));
}

#[test]
fn a_file_of_the_engine_reaches_every_lane_and_the_whole_suite_of_python() {
  let lanes = ["form", "lint", "rust", "python", "python", "typescript", "typescript"];
  let got = plan(&["src/furb/engine.py"]);
  assert_eq!(got[..2], lanes[..2]);
  assert!(got.contains(&"targets".to_owned()) && got.contains(&"typescript".to_owned()));
  assert_eq!(command(&["src/furb/engine.py"], "python"), "uv run --no-sync pytest -q");
  assert!(command(&["src/furb/engine.py"], "rust").contains("-p furb -p furb-cli"));
  assert!(command(&["src/furb/engine.py"], "rust").contains("--features furb/typescript"));
}

#[test]
fn a_test_of_the_contract_reaches_itself_and_the_hygiene_laws_alone() {
  assert_eq!(plan(&["tests/test_peek.py"]), ["form", "python", "python"]);
  let run = command(&["tests/test_peek.py"], "python");
  assert_eq!(run, "uv run --no-sync pytest -q --no-cov tests/test_hygiene.py tests/test_peek.py");
}

#[test]
fn a_file_of_a_kit_reaches_its_tests_the_hygiene_laws_and_the_crate_that_carries_it() {
  let run = command(&[".agents/skills/memory/memory.py"], "python");
  assert_eq!(
    run,
    "uv run --no-sync pytest -q --no-cov .agents/skills/memory/test tests/test_hygiene.py"
  );
  assert!(command(&[".agents/skills/memory/memory.py"], "rust").contains("-p furb "));
}

#[test]
fn a_script_reaches_the_tests_that_name_it() {
  let run = command(&["crates/xtask/python/title.py"], "python");
  assert!(
    run.contains("tests/outside/test_title_script.py") && !run.contains("tests/test_boot.py"),
    "{run}"
  );
}

#[test]
fn a_manifest_reaches_the_whole_workspace() {
  assert!(command(&["Cargo.lock"], "rust").contains("--workspace --features furb/typescript"));
  assert!(command(&["Cargo.lock"], "lint").contains("--workspace"));
}

#[test]
fn a_filter_of_tests_reaches_each_runner_and_drops_the_coverage_of_the_whole_suite() {
  let files = ["src/furb/engine.py", "--tests", "unquoted"];
  assert!(command(&files, "rust").ends_with("-E test(/unquoted/)"));
  assert_eq!(command(&files, "python"), "uv run --no-sync pytest -q --no-cov -k unquoted");
}

#[test]
fn a_test_that_stays_red_on_purpose_leaves_the_suite_of_python_and_no_other_lane() {
  let red = "tests/test_hygiene.py::test_that_stays_red";
  let files = ["src/furb/engine.py", "--deselect", red];
  assert_eq!(command(&files, "python"), format!("uv run --no-sync pytest -q --deselect {red}"));
  assert!(!command(&files, "rust").contains(red));
}

#[test]
fn a_folder_that_a_build_stages_beside_the_crates_is_no_member_of_the_workspace() {
  // napi stages the files of a build in a folder of `crates` whose name starts with a dot, with no
  // manifest: a `*` of cargo takes it as a member, and each cargo of another lane then fails.
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let manifest: toml::Table =
    toml::from_str(&fs::read_to_string(root.join("Cargo.toml")).unwrap_or_default())
      .unwrap_or_default();
  let members = manifest["workspace"]["members"].as_array().cloned().unwrap_or_default();
  let members: Vec<&str> = members.iter().filter_map(toml::Value::as_str).collect();
  assert!(members.contains(&"crates/[a-z]*"), "{members:?}");
  assert!(members.iter().all(|one| !one.contains("/*")), "{members:?}");
}

#[test]
fn a_file_of_rust_that_the_wheel_builds_reaches_the_whole_suite_of_python_and_one_of_a_program_none()
 {
  for path in
    ["src/world/files.rs", "build/verbs.rs", "Cargo.toml", "Cargo.lock", "rust-toolchain.toml"]
  {
    assert_eq!(command(&[path], "python"), "uv run --no-sync pytest -q", "{path}");
  }
  for path in ["crates/cli/src/main.rs", "crates/host/src/daemon.rs"] {
    assert!(!plan(&[path]).contains(&"python".to_owned()), "{path}");
  }
}

#[test]
fn a_file_of_the_bindings_reaches_their_build_types_lint_and_tests_whose_lint_fails_on_a_warning() {
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let package = fs::read_to_string(root.join("package.json")).unwrap_or_default();
  assert!(
    package.contains(r#""lint": "biome check "#) && package.contains(" --error-on-warnings\"")
  );
  for path in [
    "crates/typescript/src/index.ts",
    "crates/typescript/test/engine.test.ts",
    "docs/examples/typescript/first.ts",
    "package.json",
    "tsconfig.json",
    "biome.json",
  ] {
    assert!(plan(&[path]).contains(&"typescript".to_owned()), "{path}");
    assert_eq!(command(&[path], "typescript"), "bun run test", "{path}");
  }
  assert!(!plan(&["docs/models.md"]).contains(&"typescript".to_owned()));
}

#[test]
fn the_build_of_the_addon_selects_no_crate_that_the_addon_does_not_link() {
  // The lane typescript builds beside the lane rust, so each crate more that it compiles takes the
  // cores of the tests: over the workspace it built the host, the client and two programs too.
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let build = fs::read_to_string(root.join("crates/typescript/build.ts")).unwrap_or_default();
  assert!(build.contains(r#""crates/typescript/Cargo.toml""#), "{build}");
  // The arguments after `--` go to cargo as they are, and `--package` selects a crate through napi.
  for selects in [r#""--","#, r#""--package","#] {
    assert!(!build.contains(selects), "{selects} in {build}");
  }
}

#[cfg(unix)]
#[test]
fn a_check_builds_the_crates_with_no_optimization_and_a_tree_builds_them_as_a_release_does() {
  let yard = Yard::new(format!("xtask-check-level-{}", process::id()));
  let hook = "echo \"level $CARGO_PROFILE_DEV_OPT_LEVEL\"\n";
  let limits = ("crates/xtask/budgets.toml", "[local]\n");
  held(&yard, &[("script/hooks/pre-commit", hook), ("a.md", "a\n"), limits]);
  let mut task = xtask(&yard, ["check", "--files", "a.md"]);
  let (code, out, err) =
    ended(task.env_remove("CARGO_TARGET_DIR").env_remove("CARGO_PROFILE_DEV_OPT_LEVEL"));
  assert_eq!(code, Some(0), "{out}{err}");
  let log = fs::read_to_string(yard.join("target/check/form.log")).unwrap_or_default();
  assert_eq!(log, "level 0\n");
  // The variable reaches the level of the profile, and no crate that a table of its own sets.
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let manifest: toml::Table =
    toml::from_str(&fs::read_to_string(root.join("Cargo.toml")).unwrap_or_default())
      .unwrap_or_default();
  let dev = &manifest["profile"]["dev"];
  assert_eq!(dev["opt-level"].as_integer(), Some(2));
  for name in ["furb", "furb-wire", "furb-host", "furb-client", "furb-window"] {
    assert!(dev["package"].get(name).is_none(), "{name} has a level of its own");
  }
  // Each allocation of a suite passes its allocator, which no change of furb builds again.
  let heap = dev["package"].get("furb-heap").and_then(|one| one["opt-level"].as_integer());
  assert_eq!(heap, Some(2), "the allocator of the suites takes no optimization in a check");
}

/// A workspace of one crate, whose change reaches the lanes of the crates, with the folder of the
/// programs that stand in for those of the machine.
#[cfg(unix)]
const CRATE: [(&str, &str); 5] = [
  ("crates/xtask/budgets.toml", "[local]\n"),
  ("Cargo.toml", "[workspace]\nmembers = [\"crates/[a-z]*\"]\n"),
  ("crates/one/Cargo.toml", "[package]\nname = \"one\"\n"),
  ("crates/one/src/lib.rs", ""),
  ("shim/kept", ""),
];

#[cfg(unix)]
#[test]
fn each_test_program_starts_while_the_build_goes_on_and_no_other_program_of_the_build_starts() {
  let yard = Yard::new(format!("xtask-check-scan-{}", process::id()));
  held(&yard, &CRATE);
  // Each program tells the words of its start in a file beside it, which stands whole at once.
  let told = "#!/bin/sh\necho \"$*\" > \"$0.new\" && mv \"$0.new\" \"$0.told\"\n";
  for name in ["suite", "example"] {
    yard::program(&yard.join(name), told);
  }
  // This cargo ends two programs, then builds on until the first start of the tests, or fails.
  let cargo = r#"#!/bin/sh
built() { printf '{"profile":{"test":%s},"executable":"%s"}\n' "$2" "$PWD/$1"; }
built example false
built suite true
for _ in $(seq 200); do [ -e suite.told ] && break; sleep 0.05; done
cat suite.told
"#;
  yard::program(&yard.join("shim/cargo"), cargo);
  let mut task = xtask(&yard, ["check", "--lane", "rust", "--files", "crates/one/src/lib.rs"]);
  let (code, out, err) = ended(task.env("PATH", shimmed(&yard)).env_remove("CARGO_TARGET_DIR"));
  assert_eq!(code, Some(0), "{out}{err}");
  let log = fs::read_to_string(yard.join("target/check/rust.log")).unwrap_or_default();
  assert_eq!(log, "--list --format terse\n", "the log holds each line but the messages of cargo");
  assert!(!yard.join("example.told").exists(), "an example is no test program");
}

#[cfg(unix)]
#[test]
fn the_build_of_the_tests_takes_each_core_in_a_shell_that_gives_each_other_build_fewer_jobs() {
  let yard = Yard::new(format!("xtask-check-jobs-{}", process::id()));
  held(&yard, &CRATE);
  yard::program(&yard.join("shim/cargo"), "#!/bin/sh\necho \"$1 $CARGO_BUILD_JOBS\"\n");
  let words = ["check", "--lane", "lint", "--lane", "rust", "--files", "crates/one/src/lib.rs"];
  let mut task = xtask(&yard, words);
  task.env("PATH", shimmed(&yard)).env("CARGO_BUILD_JOBS", "1").env_remove("CARGO_TARGET_DIR");
  let (code, out, err) = ended(&mut task);
  assert_eq!(code, Some(0), "{out}{err}");
  let said = |lane: &str| {
    fs::read_to_string(yard.join(format!("target/check/{lane}.log"))).unwrap_or_default()
  };
  let most = thread::available_parallelism().map_or(1, NonZero::get);
  assert_eq!(said("rust"), format!("nextest {most}\n"));
  assert_eq!(said("lint"), "clippy 1\n");
}

#[cfg(unix)]
#[test]
fn the_runner_of_the_tests_of_the_crates_takes_the_cache_that_the_check_gives_it_else_that_of_the_tree()
 {
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let nextest: toml::Table =
    toml::from_str(&fs::read_to_string(root.join(".config/nextest.toml")).unwrap_or_default())
      .unwrap_or_default();
  let setup =
    nextest["scripts"]["setup"]["cache"]["command"].as_array().cloned().unwrap_or_default();
  let words: Vec<&str> = setup.iter().filter_map(toml::Value::as_str).collect();
  let yard = env::temp_dir().join(format!("furb-check-setup-{}", process::id()));
  fs::create_dir_all(&yard).unwrap_or_default();
  let told = yard.join("env");
  let given = yard.join("cache");
  for chosen in [Some(&given), None] {
    fs::write(&told, "").unwrap_or_default();
    let mut run = Command::new(words[0]);
    run
      .args(&words[1..])
      .current_dir(&root)
      .env("NEXTEST_ENV", &told)
      .env_remove("FURB_TEST_CACHE");
    if let Some(cache) = chosen {
      run.env("FURB_TEST_CACHE", cache);
    }
    assert!(run.status().is_ok_and(|one| one.success()));
    let said = fs::read_to_string(&told).unwrap_or_default();
    match chosen {
      Some(cache) => assert_eq!(said, format!("XDG_CACHE_HOME={}\n", cache.display())),
      None => {
        assert!(said.starts_with("XDG_CACHE_HOME=/tmp/furb-cache-") && said.len() == 40, "{said}");
      }
    }
  }
  fs::remove_dir_all(&yard).unwrap_or_default();
}

#[test]
fn only_the_watch_of_the_memory_reads_the_memory_of_the_machine() {
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let listed = Command::new("git")
    .args(["ls-files", "--", "script", "crates/xtask/src"])
    .current_dir(&root)
    .output()
    .map(|out| String::from_utf8_lossy(&out.stdout).into_owned())
    .unwrap_or_default();
  let readers: Vec<&str> = listed
    .lines()
    .filter(|one| {
      fs::read(root.join(one)).is_ok_and(|text| text.windows(12).any(|w| w == b"memorystatus"))
    })
    .collect();
  assert_eq!(readers, ["crates/xtask/src/memwatch.rs"]);
}
