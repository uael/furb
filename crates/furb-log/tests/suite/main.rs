//! What the log promises, on real files.
#![cfg(test)]
#![expect(clippy::unwrap_used, clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]

use furb_log::{Entry, Log, Step};
use rusqlite::Connection;
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf, process};

fn place(name: &str) -> PathBuf {
  let folder = env::temp_dir().join(format!("furb-log-{name}-{}", process::id()));
  fs::create_dir_all(&folder).unwrap();
  folder
}

fn step(row: i64, event: &Value, calls: &[Value]) -> Step {
  let one = |row: i64, cause: i64, by: Option<&str>, said: &Value| Entry { row, at: 1.5, cause, key: None, by: by.map(str::to_owned), line: None, said: said.as_array().unwrap().clone() };
  Step { event: one(row, row, None, event), calls: (row + 1..).zip(calls).map(|(n, said)| one(n, row, Some("reply1"), said)).collect() }
}

fn keeps(log: &mut Log, steps: &[Step]) { log.record(steps, "{}", false).unwrap(); }

#[test]
fn a_step_stands_whole_and_an_open_call_ends_once() {
  let folder = place("step");
  let path = folder.join("log");
  let mut log = Log::open(&path).unwrap();
  let mut first = step(1, &json!(["say", "@ada", "Hi"]), &[json!(["bash", "ls"]), json!(["told", "x", "y"])]);
  first.event.key = Some("k".to_owned());
  keeps(&mut log, &[first.clone()]);
  assert!(log.record(&[step(4, &json!(["clock"]), &[]), first.clone()], "{}", false).is_err(), "a row that stands already");
  assert_eq!(log.last().unwrap(), 3, "nothing of a step that failed is there");
  drop(log);
  let mut log = Log::open(&path).unwrap();
  assert_eq!(log.holds("k").unwrap(), Some(first.event));
  assert_eq!(log.calls(1).unwrap().iter().map(Entry::name).collect::<Vec<_>>(), ["bash2", "told3"]);
  keeps(&mut log, &[step(4, &json!(["done", "bash2", ["$ ls", "", 0], null]), &[])]);
  assert_eq!(log.end("bash2").unwrap().unwrap().row, 4);
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn a_way_back_leaves_out_what_came_between_and_can_be_undone() {
  let folder = place("back");
  let mut log = Log::open(&folder.join("log")).unwrap();
  let say = |row: i64, text: &str| step(row, &json!(["say", "@ada", text]), &[]);
  keeps(&mut log, &[step(1, &json!(["born"]), &[]), say(2, "a"), say(3, "b"), say(4, "c"), step(5, &json!(["back", 3]), &[]), say(6, "d")]);
  let told = |log: &Log| log.past(log.last().unwrap()).unwrap().1.iter().map(|one| one.text(2).to_owned()).collect::<String>();
  assert_eq!(told(&log), "ad");
  keeps(&mut log, &[step(7, &json!(["back", 5]), &[])]);
  assert_eq!(told(&log), "abc");
  keeps(&mut log, &[step(8, &json!(["born"]), &[]), say(9, "e")]);
  assert_eq!(told(&log), "e");
  assert_eq!(log.past(9).unwrap().0.unwrap().row, 8);
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn what_crosses_into_two_memories_as_it_was_is_written_once() {
  // 27 MB of names stood in the log six times after one compact, and the next word of the agent came after 8 s.
  let folder = place("crossed");
  let path = folder.join("log");
  let mut log = Log::open(&path).unwrap();
  let (large, other) = ("a".repeat(3_000_000), "b".repeat(2000));
  let begin = [json!(["begin", "state", {"n": ["n = loaded(_)", large], "the text": ["", other], "z": ["z = 1", ""]}, 7])];
  let words = begin[0].as_array().unwrap().clone();
  let field = json!(["clock", {"the text": "a".repeat(64)}]);
  keeps(&mut log, &[step(1, &field, &begin), step(3, &begin[0], &[]), step(4, &field, &begin), step(6, &begin[0], &[])]);
  assert_eq!(log.entry(4).unwrap().unwrap().said[1], field[1], "a field of an agent is no place of a text");
  let past = log.past(6).unwrap().1;
  assert!(past.iter().all(|one| serde_json::to_string(&one.said).unwrap().len() < 1000), "a row names what is long");
  assert_eq!(log.whole(past[1].said.clone()).unwrap(), words);
  let copy = folder.join("copy");
  log.copy(&copy, Some(3)).unwrap();
  assert_eq!(Log::open(&copy).unwrap().whole(past[1].said.clone()).unwrap(), words);
  drop(log);
  assert!(fs::metadata(&path).unwrap().len() < 4_000_000, "it stands there once");
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn what_a_model_read_is_folded_from_its_requests() {
  let folder = place("sent");
  let mut log = Log::open(&folder.join("log")).unwrap();
  keeps(&mut log, &[
    step(1, &json!(["say", "@ada", "Hi"]), &[json!(["reply", "m", 0, [["a", "1"], ["b", "2"]]])]),
    step(3, &json!(["clock"]), &[json!(["reply", "m", 2, [["c", "3"]]])]),
    step(5, &json!(["clock"]), &[json!(["reply", "m", 1, [["d", "50%_\"x"]]])]),
  ]);
  let names = |top: i64| log.sent(top).unwrap().into_iter().map(|(name, _)| name).collect::<String>();
  assert_eq!((names(6), names(4), names(2)), ("ad".to_owned(), "abc".to_owned(), "ab".to_owned()));
  assert_eq!(log.find("hi", 9, 5).unwrap().len(), 1);
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn a_word_is_found_as_it_was_said_whatever_signs_it_holds() {
  // /find showed nothing for `my_name`, which was said: the signs that a pattern reads were lost from the words.
  let folder = place("find");
  let mut log = Log::open(&folder.join("log")).unwrap();
  let said = [r"my_name", "50% done", r"a\b", "\"yes\"", "cost $0 today", "two\nlines"];
  keeps(&mut log, &(1..).zip(said).map(|(row, text)| step(row, &json!(["say", "@ada", text]), &[])).collect::<Vec<_>>());
  let rows = |text: &str| log.find(text, 99, 9).unwrap().into_iter().map(|one| one.row).collect::<Vec<_>>();
  for (row, text) in (1..).zip(said) {
    assert_eq!(rows(text), [row], "{text}");
  }
  assert_eq!(rows("MY_NAME"), [1], "in any case");
  assert_eq!((rows("myname"), rows("5% done_"), rows("my%e")), (vec![], vec![], vec![]), "no sign stands for another one");
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn a_log_in_which_nothing_stands_yet_is_an_empty_past() {
  let folder = place("nothing");
  let path = folder.join("log");
  let looks = |when: &str| {
    let log = Log::reads(&path).map_err(|why| format!("{when}: {why}")).unwrap();
    assert_eq!(log.last().unwrap(), 0, "{when}");
    assert_eq!(log.before(i64::MAX, 9, i64::MAX, |one| Some((one.row, 1))).unwrap(), (vec![], true), "{when}");
  };
  looks("before the first step");
  fs::write(&path, "").unwrap();
  looks("as SQLite made the file");
  Connection::open(&path).unwrap().execute_batch("pragma journal_mode = wal; pragma application_id = 1;").unwrap();
  looks("before its tables stand there");
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn a_log_that_went_gives_no_second_copy_and_none_comes_in_its_place() {
  let folder = place("went");
  let (path, spare) = (folder.join("log"), folder.join("spare"));
  let mut log = Log::open(&path).unwrap();
  keeps(&mut log, &[step(1, &json!(["say", "@ada", "Hi"]), &[])]);
  Log::open(&spare).unwrap().follow(&path).unwrap();
  drop(log);
  fs::remove_file(&path).unwrap();
  assert!(Log::open(&spare).unwrap().follow(&path).is_err() && !path.exists());
  assert_eq!(Log::reads(&spare).unwrap().last().unwrap(), 1);
}

/// A second copy took the right to write in the log as long as it read there, so a session with a long past could not hear the first question to it.
#[test]
fn who_copies_a_log_gets_it_whole_and_lets_its_session_write() {
  let folder = place("beside");
  let [path, spare, twin, fork] = ["log", "spare", "twin", "fork"].map(|name| folder.join(name));
  let mut log = Log::open(&path).unwrap();
  let mut first = step(1, &json!(["say", "@ada", "Hi"]), &[]);
  first.event.key = Some("k".to_owned());
  keeps(&mut log, &[first, step(2, &json!(["clock"]), &[])]);
  let session = Connection::open(&path).unwrap();
  session.execute_batch("begin immediate").unwrap();
  Log::open(&spare).unwrap().follow(&path).unwrap();
  let log = Log::reads(&path).unwrap();
  log.copy(&twin, None).unwrap();
  log.copy(&fork, Some(1)).unwrap();
  let holds = |path: &PathBuf| { let log = Log::open(path).unwrap(); (log.last().unwrap(), log.holds("k").unwrap().is_some(), log.stands().unwrap().is_some()) };
  assert_eq!([&spare, &twin, &fork].map(holds), [(2, true, true), (2, true, true), (1, false, false)]);
  fs::remove_dir_all(folder).unwrap();
}
