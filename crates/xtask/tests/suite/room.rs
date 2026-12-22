//! The room that a task leaves on the disk before it builds, on limits that the environment gives.
#![cfg(unix)]

use std::{fs, process};

use crate::{ended, git, held, xtask, yard::Yard};

#[test]
fn a_task_that_builds_starts_nothing_on_a_disk_with_less_room_than_its_limit_and_names_each_build()
{
  let yard = Yard::new(format!("xtask-room-{}", process::id()));
  let main = yard.join("main");
  held(&main, &[("script/hooks/pre-commit", "exit 0\n"), ("a.md", "a\n")]);
  git(&main, &["commit", "-q", "-m", "first"]);
  fs::create_dir_all(main.join("target")).unwrap_or_else(|no| panic!("the target: {no}"));
  let limits = yard.join("budgets.toml");
  let ran = |room: u64, words: &[&str]| {
    fs::write(&limits, format!("[local]\nroom_gb = {room}\n"))
      .unwrap_or_else(|no| panic!("the limits: {no}"));
    let mut task = xtask(&main, words);
    ended(task.env("FURB_BUDGETS", &limits).env_remove("CI").env_remove("CARGO_TARGET_DIR"))
  };
  let one = yard.join("one");
  let at = one.to_string_lossy();
  let (check, new) = (["check", "--files", "a.md"], ["tree", "new", &*at, "first"]);
  for (words, folder) in [(&check[..], main.join("target")), (&new[..], one.clone())] {
    let (code, out, err) = ran(1 << 40, words);
    assert_eq!((code, out.as_str()), (Some(1), ""), "{err}");
    let head = format!("cargo xtask: the disk of {} has ", folder.display());
    let tail = format!("These trees hold a build: {}\n", main.display());
    assert!(err.starts_with(&head) && err.ends_with(&tail), "{err}");
  }
  assert!(!one.exists() && !main.join("target/check").exists(), "a refused task starts nothing");
  let (code, out, err) = ran(1, &check);
  assert!(code == Some(0) && out.starts_with("form passed"), "{out}{err}");
}
