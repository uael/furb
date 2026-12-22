//! The task `budget`, each run on limits, a load and a log of the guard of memory that the
//! environment gives it, as the task reads them.
#![cfg_attr(unix, expect(clippy::panic, reason = "a panic is how a test fails"))]

use std::{fs, path::Path};
#[cfg(unix)]
use std::{
  process,
  time::{SystemTime, UNIX_EPOCH},
};

#[cfg(unix)]
use nix::sys::{
  resource::{UsageWho, getrusage},
  time::TimeValLike,
};

#[cfg(unix)]
use crate::{ended, xtask, yard::Yard};

/// The code of the task and what it printed, for a part and its command, in a yard whose table of
/// limits holds these lines, on a machine of this load.
#[cfg(unix)]
fn ran(
  yard: &Path,
  (limits, load): (&str, &str),
  part: &str,
  command: &[&str],
) -> (Option<i32>, String) {
  fs::write(yard.join("budgets.toml"), format!("[local]\n{limits}"))
    .unwrap_or_else(|no| panic!("the limits were not written: {no}"));
  let mut run = xtask(yard, [&["budget", part, "--"][..], command].concat());
  run
    .env("FURB_BUDGETS", yard.join("budgets.toml"))
    .env("FURB_BUDGET_LOAD", load)
    .env("FURB_WATCH_LOG", yard.join("watch.log"))
    .env_remove("CI");
  let (code, out, _) = ended(&mut run);
  (code, out)
}

/// A command that uses 1.2 s of CPU, just over the limit of 1 s of the tests.
#[cfg(unix)]
const BUSY: [&str; 3] = [
  "python3",
  "-c",
  "import time\nt = time.process_time()\nwhile time.process_time() - t < 1.2:\n  pass",
];

#[cfg(unix)]
#[test]
fn a_run_past_its_wall_limit_fails_and_names_its_slowest_tests_and_one_under_it_passes() {
  let yard = Yard::new(format!("xtask-budget-wall-{}", process::id()));
  let slow = "sleep 1.2; echo '        PASS [   1.200s] (1/2) furb a::slow'; \
              echo '        PASS [   0.100s] (2/2) furb a::quick'";
  let (code, said) = ran(&yard, ("cargo = 1\n", "0"), "cargo", &["sh", "-c", slow]);
  assert_eq!(code, Some(1), "{said}");
  let tail = said.split("Its slowest tests:").nth(1).unwrap_or_default();
  assert_eq!(tail, "\n     1.20 s  furb a::slow\n     0.10 s  furb a::quick\n");
  let (code, said) = ran(&yard, ("cargo = 30\n", "0"), "cargo", &["true"]);
  assert!(code == Some(0) && said.contains("of 30 s") && !said.contains("passed its"), "{said}");
  let (code, _) = ran(&yard, ("cargo = 30\n", "0"), "cargo", &["sh", "-c", "exit 3"]);
  assert_eq!(code, Some(3), "a command that fails gives its own code");
  let (code, said) = ran(&yard, ("", "0"), "cargo", &["sleep", "1.2"]);
  assert!(
    code == Some(0) && said.ends_with("with no limit yet\n"),
    "a part with no limit reports and never fails: {said}"
  );
}

#[cfg(unix)]
#[test]
fn a_loaded_machine_judges_a_run_past_its_wall_limit_by_its_cpu_time_and_a_quiet_one_by_its_wall() {
  let yard = Yard::new(format!("xtask-budget-load-{}", process::id()));
  let (wait, limits) = (["sleep", "1.2"], "pytest = 1\npytest_cpu = 30\n");
  let (code, said) = ran(&yard, (limits, "999"), "pytest", &wait);
  assert!(code == Some(0) && said.contains("its CPU time fits"), "{said}");
  let (code, said) = ran(&yard, (limits, "0"), "pytest", &wait);
  assert!(code == Some(1) && said.contains("passed its wall limit"), "{said}");
  for load in ["0", "999"] {
    let (code, said) = ran(&yard, ("pytest = 100\npytest_cpu = 1\n", load), "pytest", &BUSY);
    assert!(
      code == Some(1) && said.contains("of CPU, ") && said.contains("over its limit"),
      "{load}: {said}"
    );
  }
}

#[cfg(unix)]
#[test]
fn a_kill_is_named_as_one_of_the_guard_of_memory_only_from_a_line_of_its_log_of_this_run() {
  let yard = Yard::new(format!("xtask-budget-guard-{}", process::id()));
  let now = SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |since| since.as_secs());
  let ours = yard.join("target/debug/deps/furb-3bfcea354560c7bc").to_string_lossy().into_owned();
  // The guard writes its line while the run runs, so the command writes the line of this run
  // with the time at which it ends.
  let killed = |old: String, fresh: &str, said: &str| {
    fs::write(yard.join("watch.log"), old).unwrap_or_else(|no| panic!("the log: {no}"));
    let log = yard.join("watch.log");
    let wrote = if fresh.is_empty() {
      String::new()
    } else {
      format!("echo \"$(date +%s) 4242 {fresh}\" >> '{}'; ", log.display())
    };
    ran(
      &yard,
      ("cargo = 100\n", "0"),
      "cargo",
      &["sh", "-c", &format!("{wrote}echo '{said}'; exit 137")],
    )
  };
  let (code, said) = killed(String::new(), &format!("{ours} --test-threads 4"), "");
  assert_eq!(code, Some(137));
  let named = format!(
    "the guard of memory ended a test process of cargo, by its log {}:\n  \
     pid 4242: {ours} --test-threads 4",
    yard.join("watch.log").display()
  );
  assert!(said.contains(&named), "{said}");
  for (old, fresh, printed) in [
    (format!("{} 4242 {ours}\n", now - 3600), "", ""),
    (String::new(), "/elsewhere/target/debug/deps/x-1a", ""),
    (String::new(), "", "(signal: 9, SIGKILL: kill)"),
    (String::new(), "bun test ./a.test.ts", "bun test v1.3.14"),
  ] {
    let (code, said) = killed(old.clone(), fresh, printed);
    assert!(code != Some(0) && !said.contains("guard of memory"), "{old}{fresh}: {said}");
  }
}

#[test]
fn the_check_and_the_gates_run_each_part_through_the_one_home_of_its_limits() {
  let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("../..");
  let read = |path: &str| {
    fs::read_to_string(root.join(path)).unwrap_or_else(|no| panic!("{path} cannot be read: {no}"))
  };
  let limits: toml::Table = toml::from_str(&read("crates/xtask/budgets.toml"))
    .unwrap_or_else(|no| panic!("the limits: {no}"));
  let pytest = |table: &str| limits[table]["pytest"].as_integer().unwrap_or_default();
  assert!(0 < pytest("local") && pytest("local") < pytest("ci"));
  assert!(limits["local"]["pytest_cpu"].as_integer().unwrap_or_default() > 0);
  assert!(read("crates/xtask/src/check.rs").contains(r#"budget::within(root, "check", "#));
  assert!(limits["local"]["check"].as_integer().unwrap_or_default() > 0);
  assert!(
    read(".github/workflows/system.yml").contains("cargo xtask budget pytest -- uv run pytest")
  );
}

#[cfg(unix)]
#[test]
fn the_speed_that_a_probe_measures_scales_a_cpu_limit_and_a_run_with_none_to_scale_takes_no_probe()
{
  let yard = Yard::new(format!("xtask-budget-probe-{}", process::id()));
  // A probe always takes more than 1 ms of CPU, so this machine reads as slower than its quiet
  // time, and the limit of 1 s of CPU grows past the 1.2 s that the command uses.
  let limits = "pytest = 100\npytest_cpu = 1\nprobe_ms = 1\n";
  let (code, said) = ran(&yard, (limits, "0"), "pytest", &BUSY);
  assert!(code == Some(0) && said.contains("the probe of the speed took"), "{said}");
  // A quiet time far over any probe makes the limit far smaller than the 1 s that the table holds,
  // so even the start of python passes it.
  let limits = "pytest = 100\npytest_cpu = 1\nprobe_ms = 1000000\n";
  let (code, said) = ran(&yard, (limits, "0"), "pytest", &["python3", "-c", "pass"]);
  assert!(code == Some(1) && said.contains("the CPU limit of pytest is 0 s"), "{said}");
  // The two probes of a run are nearly all of its CPU time, so a run that takes none uses far less.
  let used = |limits: &str| {
    let before = spent();
    let (code, said) = ran(&yard, (limits, "0"), "pytest", &["true"]);
    assert_eq!(code, Some(0), "{said}");
    spent() - before
  };
  let probed = used("pytest = 100\npytest_cpu = 100\nprobe_ms = 1\n");
  for limits in ["pytest = 100\n", "pytest = 100\npytest_cpu = 100\n"] {
    let bare = used(limits);
    assert!(4 * bare < probed, "{limits}: {bare} ms of CPU, and {probed} ms with the probes");
  }
}

/// The CPU milliseconds of each child that this process waited for: the runner gives each test a
/// process of its own, so they are those of the test.
#[cfg(unix)]
fn spent() -> i64 {
  let used = getrusage(UsageWho::RUSAGE_CHILDREN).unwrap_or_else(|no| panic!("the usage: {no}"));
  used.user_time().num_milliseconds() + used.system_time().num_milliseconds()
}
