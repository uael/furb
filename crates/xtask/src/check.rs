//! The task `check`: every gate that the changed files reach, each lane at once in a target folder
//! of its own, judged by the wall of `crates/xtask/budgets.toml`.
//!
//! A lane is a gate with its own build: the hooks of a commit, clippy, the tests of the crates, the
//! suite of python, the bindings of TypeScript, and the lint of Linux and Windows. Each builds in
//! `<target>/check/<lane>`, so no lane waits on the lock of another, and none writes the programs
//! that a window and a daemon follow. Each lane writes its log there, and the task prints one line
//! for each lane, and the lines of each failure.

use std::{
  collections::BTreeSet,
  env, fs,
  io::{self, BufRead as _, BufReader, Write as _},
  num::NonZero,
  path::{Path, PathBuf},
  process::{self, Child, ChildStdout, Command as Process, ExitCode, ExitStatus, Stdio},
  thread,
  time::Instant,
};

use clap::ValueEnum;
use fancy_regex::Regex;
use serde::Deserialize;
use sha2::{Digest as _, Sha256};

use crate::{Fault, budget, git, room};

/// The options of the task, which `cargo xtask check --help` gives.
#[derive(clap::Args)]
pub(crate) struct Check {
  /// The ref that the change starts from: the files differ from the commit where HEAD left it. By
  /// default the upstream of the branch, else origin/main.
  #[arg(long)]
  base: Option<String>,
  /// Check each file of the tree, not only the changed ones.
  #[arg(long, conflicts_with = "base")]
  all: bool,
  /// Check these files, in place of the files that changed since the base.
  #[arg(long, num_args = 1.., conflicts_with_all = ["base", "all"])]
  files: Vec<String>,
  /// Run only these lanes, as `--lane rust --lane python`.
  #[arg(long = "lane", value_enum)]
  lanes: Vec<Name>,
  /// Run only the tests whose names match this pattern: a regex of nextest, an expression of
  /// `pytest -k`, a filter of the files of `bun run test`.
  #[arg(long)]
  tests: Option<String>,
  /// Leave out this test of python, one that stays red on purpose, by its id, as
  /// `tests/test_rung.py::test_name`.
  #[arg(long)]
  deselect: Vec<String>,
  /// Print the commands of each lane, and run none.
  #[arg(long)]
  plan: bool,
}

/// A lane of the check.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord, ValueEnum)]
pub(crate) enum Name {
  /// The hooks of a commit on the changed files: formats, lints, types, paths and packs.
  Form,
  /// clippy of each crate that the change reaches and of each crate that depends on one.
  Lint,
  /// The tests of those crates, with cargo nextest.
  Rust,
  /// The suite of python that the change reaches, on the wheels of this tree.
  Python,
  /// The build, the types, the lint and the tests of the bindings of TypeScript.
  Typescript,
  /// clippy of the workspace on Linux and Windows.
  Targets,
}

/// A command of a lane, in the root of the tree.
struct Step {
  program: String,
  args: Vec<String>,
}

/// A lane and its commands, in order: the first that fails ends it.
struct Lane {
  name: Name,
  steps: Vec<Step>,
}

/// What a lane came to: whether it passed, its seconds and its log.
struct Ran {
  name: Name,
  passed: bool,
  seconds: u64,
  log: PathBuf,
}

impl Check {
  pub(crate) fn run(&self, root: &Path) -> Result<ExitCode, Fault> {
    let files = if self.all {
      None
    } else if self.files.is_empty() {
      Some(changed(root, self.base.as_deref())?)
    } else {
      Some(self.files.clone())
    };
    if files.as_ref().is_some_and(Vec::is_empty) {
      println!("No file changed.");
      return Ok(ExitCode::SUCCESS);
    }
    let lanes: Vec<Lane> = plan(root, files.as_deref(), self.tests.as_deref(), &self.deselect)?
      .into_iter()
      .filter(|lane| self.lanes.is_empty() || self.lanes.contains(&lane.name))
      .collect();
    let target = target(root);
    if self.plan {
      for lane in &lanes {
        for step in &lane.steps {
          println!("{}: {} {}", lane.name.word(), step.program, step.args.join(" "));
        }
      }
      return Ok(ExitCode::SUCCESS);
    }
    room::kept(root, &target)?;
    budget::within(root, "check", || ran(root, &target, &lanes))
  }
}

impl Name {
  fn word(self) -> String {
    self.to_possible_value().map(|one| one.get_name().to_owned()).unwrap_or_default()
  }
}

/// The files that changed since the base, committed or not, and each new file.
fn changed(root: &Path, base: Option<&str>) -> Result<Vec<String>, Fault> {
  let upstream = git(root, &["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}"]);
  let base = base.map_or_else(
    || upstream.map_or_else(|_| "origin/main".to_owned(), |one| one.trim().to_owned()),
    str::to_owned,
  );
  let start = git(root, &["merge-base", "HEAD", &base])?;
  let mut files = git(root, &["diff", "--name-only", "--diff-filter=d", start.trim()])?;
  files.push_str(&git(root, &["ls-files", "--others", "--exclude-standard"])?);
  let files: BTreeSet<String> =
    files.lines().filter(|line| !line.is_empty()).map(str::to_owned).collect();
  Ok(files.into_iter().collect())
}

/// The folder of the builds of the tree: `CARGO_TARGET_DIR`, else `target` of the root.
fn target(root: &Path) -> PathBuf {
  env::var_os("CARGO_TARGET_DIR").map_or_else(|| root.join("target"), |one| root.join(one))
}

/// The lanes that the files reach, or every lane for every file.
fn plan(
  root: &Path,
  files: Option<&[String]>,
  tests: Option<&str>,
  deselect: &[String],
) -> Result<Vec<Lane>, Fault> {
  let step = |program: &str, args: &[&str]| Step {
    program: program.to_owned(),
    args: args.iter().map(|one| (*one).to_owned()).collect(),
  };
  let mut lanes = vec![Lane { name: Name::Form, steps: vec![form(files)] }];
  if let Some(packages) = reach::packages(root, files)? {
    let lint = [&["clippy"][..], &strs(&packages), &["--all-targets", "--", "-D", "warnings"]];
    lanes.push(Lane { name: Name::Lint, steps: vec![step("cargo", &lint.concat())] });
    // Most tests wait on a socket, a timer or a child, so the run used 5 of 14 cores at one test
    // for each core: three tests for each core ran it in 38 s where it took 50 s, at the same CPU
    // time.
    let threads = (3 * cores()).to_string();
    let mut run =
      [&["nextest", "run"][..], &strs(&packages), &["--no-fail-fast", "--test-threads"]].concat();
    run.push(&threads);
    let filter = tests.map(|words| format!("test(/{words}/)"));
    if let Some(filter) = &filter {
      run.extend(["-E", filter.as_str()]);
    }
    lanes.push(Lane { name: Name::Rust, steps: vec![step("cargo", &run)] });
    let xtask = env::current_exe().map_err(|source| Fault::Read { path: root.into(), source })?;
    lanes.push(Lane {
      name: Name::Targets,
      steps: vec![step(&xtask.to_string_lossy(), &["targets"])],
    });
  }
  if let Some(paths) = reach::python(root, files)? {
    let mut run = vec!["run", "--no-sync", "pytest", "-q"];
    if !paths.is_empty() || tests.is_some() {
      run.push("--no-cov");
    }
    run.extend(strs(&paths));
    for one in deselect {
      run.extend(["--deselect", one.as_str()]);
    }
    if let Some(words) = tests {
      run.extend(["-k", words]);
    }
    // No test of python runs the command line of this tree, so its wheel, which took 13 s of the 24
    // s of the sync, stays out.
    let sync = step("uv", &["sync", "--inexact", "--no-install-package", "furb-cli"]);
    lanes.push(Lane { name: Name::Python, steps: vec![sync, step("uv", &run)] });
  }
  if reach::typescript(files)? {
    let mut test = vec!["run", "test"];
    test.extend(tests);
    let steps = [&["install", "--frozen-lockfile"][..], &["run", "build"], &["run", "check"]]
      .into_iter()
      .chain([&["run", "lint"][..], &test])
      .map(|args| step("bun", args))
      .collect();
    lanes.push(Lane { name: Name::Typescript, steps });
  }
  lanes.sort_by_key(|lane| lane.name);
  Ok(lanes)
}

/// The cores of the machine.
fn cores() -> usize {
  thread::available_parallelism().map_or(1, NonZero::get)
}

/// The hooks of a commit on the files, or on each file of the tree.
fn form(files: Option<&[String]>) -> Step {
  let head = ["script/hooks/pre-commit", "run"].map(str::to_owned);
  let tail = files.map_or_else(
    || vec!["--all-files".to_owned()],
    |files| [&["--files".to_owned()][..], files].concat(),
  );
  Step { program: "sh".to_owned(), args: [&head[..], &tail].concat() }
}

fn strs(words: &[String]) -> Vec<&str> {
  words.iter().map(String::as_str).collect()
}

/// Each lane at once, then a line for each and the failures of each that failed, and the code and
/// the lines of the whole run, which the budget judges.
fn ran(root: &Path, target: &Path, lanes: &[Lane]) -> Result<(Option<i32>, Vec<String>), Fault> {
  let folder = target.join("check");
  fs::create_dir_all(&folder).map_err(|source| Fault::Read { path: folder.clone(), source })?;
  let began = Instant::now();
  let folder = folder.as_path();
  let results: Vec<Result<Ran, Fault>> = thread::scope(|scope| {
    let handles: Vec<_> =
      lanes.iter().map(|lane| scope.spawn(move || lane.run(root, folder, began))).collect();
    handles
      .into_iter()
      .zip(lanes)
      .map(|(handle, lane)| {
        handle.join().unwrap_or_else(|_| Err(Fault::Panicked(lane.name.word())))
      })
      .collect()
  });
  let mut logged = Vec::new();
  let mut failed = false;
  for outcome in results {
    let done = outcome?;
    let text = fs::read_to_string(&done.log).unwrap_or_default();
    if done.passed {
      println!("{} passed in {} s", done.name.word(), done.seconds);
    } else {
      failed = true;
      println!(
        "{} FAILED in {} s, its log is {}:",
        done.name.word(),
        done.seconds,
        done.log.display()
      );
      faults(&text)?.iter().for_each(|line| println!("  {line}"));
    }
    logged.extend(text.lines().map(str::to_owned));
  }
  Ok((Some(i32::from(failed)), logged))
}

/// The lines of a log that name a failure, or its tail when none does.
fn faults(text: &str) -> Result<Vec<&str>, Fault> {
  let fault = Regex::new(
    r"^\s*(FAIL|TIMEOUT|SIGSEGV|SIGABRT|LEAK) |^FAILED |^E\s|panicked at|^error(\[|:)|^ *--> |Failed$|^- hook id|goes past|^a test left|^\(fail\)",
  )?;
  let mut found = Vec::new();
  for line in text.lines() {
    if fault.is_match(line)? && !found.contains(&line) {
      found.push(line);
    }
  }
  let tail = text.lines().count().saturating_sub(40);
  Ok(if found.is_empty() {
    text.lines().skip(tail).collect()
  } else {
    found.into_iter().take(80).collect()
  })
}

impl Lane {
  /// Each step of the lane into its log, in a target folder of its own; the tests of the crates
  /// run on the cache of the tests, and a scratch directory that one of them leaves fails it.
  fn run(&self, root: &Path, folder: &Path, began: Instant) -> Result<Ran, Fault> {
    let log = folder.join(format!("{}.log", self.name.word()));
    let file =
      fs::File::create(&log).map_err(|source| Fault::Read { path: log.clone(), source })?;
    // Each run takes a cache of its own: another run of the tests in the tree at once writes in the
    // cache of the tree, and its scratch directories are no fault of this run.
    let cache = PathBuf::from(format!("{}-{}", cache(root).display(), process::id()));
    let mut passed = true;
    for step in &self.steps {
      let out = || file.try_clone().map(Stdio::from);
      let failed = |source| Fault::Spawn { program: step.program.clone(), source };
      let mut command = Process::new(&step.program);
      command
        .args(&step.args)
        .current_dir(root)
        .env("CARGO_TARGET_DIR", folder.join(self.name.word()))
        // A crate of the workspace builds again at each change and runs once, so here it takes no
        // optimization: past level 0 a change of one unit of a crate writes nearly each other unit
        // of it again, since the optimizer moves code between them.
        .env("CARGO_PROFILE_DEV_OPT_LEVEL", "0")
        .env("UV_NO_SYNC", "1")
        .stdout(out().map_err(failed)?)
        .stderr(out().map_err(failed)?);
      if self.name == Name::Rust {
        command.env("XDG_CACHE_HOME", &cache).env("FURB_TEST_CACHE", &cache);
        // The tests wait for the build of each crate, so at a wide change this lane ends last: its
        // cargo takes each core, also in a shell that gives fewer jobs to each other build.
        command.env("CARGO_BUILD_JOBS", cores().to_string());
        // A test makes sockets under the temporary folder, whose path takes 104 bytes at most: the
        // folder of a session of an agent is too long for it, so the tests take the short one.
        if cfg!(unix) {
          command.env("TMPDIR", "/tmp");
        }
      }
      let ended =
        if self.name == Name::Rust { tested(&mut command, &file) } else { command.status() };
      passed = ended.map_err(failed)?.success();
      if !passed {
        break;
      }
    }
    if self.name == Name::Rust {
      let left: Vec<String> = scratches(&cache).into_iter().collect();
      if left.is_empty() {
        // The cache of a run that left nothing goes with it; one that left a scratch directory
        // stays for its reader.
        drop(fs::remove_dir_all(&cache));
      } else {
        let said = format!(
          "a test left a scratch directory in the cache {}: {}\n",
          cache.display(),
          left.join(", ")
        );
        io::Write::write_all(&mut &file, said.as_bytes())
          .map_err(|source| Fault::Read { path: log.clone(), source })?;
        passed = false;
      }
    }
    Ok(Ran { name: self.name, passed, seconds: began.elapsed().as_secs(), log })
  }
}

/// The cache of furb that the tests of the crates read in place of the one of the machine, which
/// the setup of `.config/nextest.toml` names too: under a short name in the temporary folder, since
/// a socket that a command makes in a scratch directory under it takes 104 bytes of path at most.
fn cache(root: &Path) -> PathBuf {
  let real = fs::canonicalize(root).unwrap_or_else(|_| root.to_owned());
  let hash = Sha256::digest(real.to_string_lossy().as_bytes());
  let short = hash.iter().take(4).fold(0_u32, |head, byte| head << 8 | u32::from(*byte));
  let folder = if cfg!(windows) { env::temp_dir() } else { PathBuf::from("/tmp") };
  folder.join(format!("furb-cache-{short:08x}"))
}

/// Runs the tests of the crates, and starts each test program once as soon as cargo ends it, to
/// list its tests: macOS scans a program of 100 MB for about 1 s at its first start, one program at
/// a time, and the runner starts none before the last is built, so it would wait for each scan.
fn tested(command: &mut Process, log: &fs::File) -> io::Result<ExitStatus> {
  let words = ["--cargo-message-format", "json-render-diagnostics"];
  let mut runner = command.args(words).stdout(Stdio::piped()).spawn()?;
  let listed = runner.stdout.take().map(|out| started(out, log)).transpose();
  let ended = runner.wait()?;
  for mut program in listed?.into_iter().flatten() {
    program.wait()?;
  }
  Ok(ended)
}

/// Starts each test program that a message of cargo names, to list its tests, and writes each line
/// that is no message to the log.
fn started(out: ChildStdout, mut log: &fs::File) -> io::Result<Vec<Child>> {
  /// A message of cargo, which names a program where cargo built one.
  #[derive(Deserialize)]
  struct Message {
    executable: Option<PathBuf>,
    profile: Option<Profile>,
  }
  /// Whether the program runs the tests of its target: a start of any other runs the target itself.
  #[derive(Deserialize)]
  struct Profile {
    test: bool,
  }
  let mut listed = Vec::new();
  for line in BufReader::new(out).lines() {
    let line = line?;
    match serde_json::from_str::<Message>(&line) {
      Ok(Message { executable: Some(program), profile: Some(Profile { test: true }) }) => {
        let mut program = Process::new(program);
        program.args(["--list", "--format", "terse"]).stdout(Stdio::null()).stderr(Stdio::null());
        // The runner starts it again with these words, and names a program that does not start.
        listed.extend(program.spawn());
      }
      Ok(_) => {}
      Err(_) => writeln!(log, "{line}")?,
    }
  }
  Ok(listed)
}

/// The scratch directories of the records in a cache of furb.
fn scratches(cache: &Path) -> BTreeSet<String> {
  fs::read_dir(cache.join("furb").join("scratch")).map_or_else(
    |_| BTreeSet::new(),
    |entries| {
      entries
        .filter_map(Result::ok)
        .filter(|one| one.path().is_dir())
        .map(|one| one.file_name().to_string_lossy().into_owned())
        .collect()
    },
  )
}

mod reach;
