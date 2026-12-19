//! The program that serves the daemon and the machines that `machines.json` names, which no door
//! of the window reaches: a window with no furb ends before it draws, and a window reads the file
//! only as it starts on a terminal.

use std::{env, fs, path::Path, process};

use super::{Reach, furb, listed};

#[test]
fn a_window_with_no_furb_names_where_it_looked_and_what_to_run() {
  let beside = env::temp_dir().join("furb-window-test-no-such-folder").join("furb");
  let no = furb(beside.clone(), Path::new("").as_os_str()).expect_err("no furb stands there");
  let said = format!(
    "no program furb stands at {} or on PATH, so nothing serves the daemon: build it in the tree of the window with `cargo build -p furb-cli`, or install furb",
    beside.display()
  );
  assert_eq!(no.to_string(), said);
}

#[test]
fn a_window_reaches_by_tls_each_machine_that_machines_json_names_with_its_keys_beside_the_file() {
  let folder = env::temp_dir().join(format!("furb-window-listed-{}", process::id()));
  fs::create_dir_all(&folder).expect("a folder");
  let path = folder.join("machines.json");
  assert!(listed(&path, false).expect("no file names none").is_empty());
  let tests = Path::new(env!("CARGO_MANIFEST_DIR")).join("../host/tests/tls");
  let keys = |name: &str| {
    serde_json::json!({
      "address": format!("{name}.example:7862"),
      "certificate": tests.join("alice.pem"),
      "key": tests.join("alice.key"),
      "authority": "authority.pem",
    })
  };
  fs::copy(tests.join("authority.pem"), folder.join("authority.pem")).expect("the authority");
  let file = serde_json::json!({ "studio": keys("studio"), "lab": keys("lab") });
  fs::write(&path, file.to_string()).expect("the file");
  let machines = listed(&path, true).expect("the machines");
  let named: Vec<_> = machines.iter().map(|one| (one.name.as_str(), one.reads)).collect();
  assert_eq!(named, [("lab", true), ("studio", true)]);
  assert!(machines.iter().all(|one| matches!(one.reach, Reach::Tls(_))));
  fs::write(&path, r#"{"studio": {"address": "studio.example:7862"}}"#).expect("the file");
  let no = listed(&path, false).map(|_| ()).expect_err("a machine with no keys");
  assert_eq!(
    no.to_string(),
    format!(
      "{} names no machines that the window reads: missing field `certificate` at line 1 column 45",
      path.display()
    )
  );
  fs::remove_dir_all(&folder).expect("the folder goes");
}
