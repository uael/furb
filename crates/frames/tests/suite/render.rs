//! The command `render`, whose copy of a record and of its image can hold gigabytes.

use std::{
  fs,
  process::{Command, Output},
};

use crate::{put, yard};

#[test]
fn a_render_that_fails_leaves_no_copy_and_removes_each_one_that_a_killed_render_left() {
  let yard = yard("render");
  let temp = yard.join("temp");
  for name in ["furb-render-1", "furb-render-2"] {
    put(&temp.join(name).join("lock"), "");
    put(&temp.join(name).join("project/rec.jsonl"), "a copy");
  }
  let live = fs::File::open(temp.join("furb-render-2/lock"));
  let live = live.unwrap_or_else(|no| panic!("the lock of a live render: {no}"));
  live.lock_shared().unwrap_or_else(|no| panic!("the lock of a live render: {no}"));
  let mut render = Command::new(env!("CARGO_BIN_EXE_furb-frames"));
  render.args(["render", "no-record.jsonl"]).current_dir(&*yard);
  for name in ["TMPDIR", "TMP", "TEMP"] {
    render.env(name, &temp);
  }
  let Output { status, stderr, .. } =
    render.output().unwrap_or_else(|no| panic!("furb-frames did not start: {no}"));
  let said = String::from_utf8_lossy(&stderr);
  assert!(!status.success() && said.contains("no-record.jsonl"), "{said}");
  let left = fs::read_dir(&temp).into_iter().flatten().flatten();
  let mut left: Vec<String> =
    left.map(|one| one.file_name().to_string_lossy().into_owned()).collect();
  left.sort();
  assert_eq!(left, ["furb-render-2", "furb-render.lock"]);
}
