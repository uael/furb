//! What the log promises, on real files.
#![cfg(test)]
#![expect(clippy::unwrap_used, clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]

use furb_log::{Entry, Log, Step, packs, shrinks};
use furb_machine::files::digest;
use rusqlite::Connection;
use serde_json::{Value, json};
use std::{env, fs, path::PathBuf, process, thread};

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
fn a_long_text_that_comes_again_is_written_once() {
  // 27 MB of names stood in the log six times, and the next word of the agent came after 8 s. Of 8 GB of logs a quarter was files that an agent read again.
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
  let read = json!(["done", "read7", [large, other], null]);
  keeps(&mut log, &[step(8, &read, &[]), step(9, &read, &[])]);
  assert_eq!(log.entry(9).unwrap().unwrap().said, *read.as_array().unwrap());
  let rows = |one: &Entry| Some(one.row);
  assert_eq!(["AAAA", &digest(large.as_bytes())].map(|text| log.find(text, 99, 9, rows).unwrap().len()), [2, 0], "it is found by its words, and by no digest");
  let all = log.find("AAAA", 99, 9, rows).unwrap();
  assert_eq!(log.find("AAAA", 99, 1, |one| rows(one).filter(|row| *row != all[0])).unwrap(), all[1..], "one that is not shown takes no place");
  let copy = folder.join("copy");
  log.copy(&copy, Some(3)).unwrap();
  assert_eq!(Log::open(&copy).unwrap().whole(past[1].said.clone()).unwrap(), words);
  drop(log);
  assert!(fs::metadata(&path).unwrap().len() < 4_000_000, "it stands there once");
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn what_an_earlier_life_said_stands_packed_and_reads_the_same() {
  // The logs of all sessions took a fifth of a disk, and most of it was what crossed from cut to cut.
  let folder = place("packs");
  let [path, spare, twin] = ["log", "spare", "twin"].map(|name| folder.join(name));
  let mut log = Log::open(&path).unwrap();
  let (crossed, read, lives) = ("a".repeat(65 << 20), "Seen ".repeat(1 << 20), "c".repeat(5000));
  let begin = json!(["begin", "s".repeat(300), {"n": ["n = loaded(_)", crossed], "z": ["z = 1", lives]}, 7]);
  keeps(&mut log, &[step(1, &json!(["say", "@ada", "Hi"]), &[begin]), step(3, &json!(["done", "read7", [read, lives], null]), &[])]);
  Log::open(&spare).unwrap().follow(&path).unwrap();
  Connection::open(&path).unwrap().execute_batch("drop table pack; drop table packed").unwrap(); // no newer furb opened it
  let early = Log::reads(&path).unwrap();
  assert!(!packs(&path).unwrap(), "the only life of an agent stays as it is");
  keeps(&mut log, &[step(4, &json!(["born", "x"]), &[]), step(5, &json!(["done", "read9", [lives], null]), &[])]);
  let whole = |log: &Log| (1..6).map(|row| log.whole(log.entry(row).unwrap().unwrap().said).unwrap()).collect::<Vec<_>>();
  let before = whole(&log);
  let both = [path.clone(), path.clone()].map(|path| thread::spawn(move || packs(&path).unwrap()));
  assert!(both.into_iter().any(|one| one.join().unwrap()));
  while packs(&path).unwrap() {}
  let count = |question| Connection::open(&path).unwrap().query_row(question, [], |r| r.get::<_, i64>(0)).unwrap();
  assert_eq!([count("select count(*) from pack"), count("select count(distinct pack) from packed")], [2, 2], "what crossed, then what was read, each once");
  assert!(whole(&log) == before && whole(&early) == before, "who has it open reads the same");
  assert_eq!(log.find("seen seen", 99, 9, |one| Some(one.row)).unwrap(), [3]);
  let plain = |path| Connection::open(path).unwrap().query_row("select group_concat(length(text)) from text", [], |r| r.get::<_, String>(0)).unwrap();
  assert_eq!(plain(&path), "5000", "what the life of now names stands by itself");
  keeps(&mut log, &[step(6, &json!(["done", "read10", [read], null]), &[])]);
  assert_eq!(log.entry(6).unwrap().unwrap().said[2][0], read.as_str(), "a packed text comes again");
  let fresh = "New ".repeat(1 << 21);
  keeps(&mut log, &[step(7, &json!(["done", "read11", [fresh], null]), &[]), step(8, &json!(["born", "x"]), &[]), step(9, &json!(["done", "read12", [lives], null]), &[])]);
  assert_eq!([(); 2].map(|()| packs(&path).unwrap()), [true, false], "what an older pack holds is packed once");
  assert_eq!((plain(&path), log.entry(6).unwrap().unwrap().said[2][0].as_str()), ("5000".to_owned(), Some(read.as_str())));
  Log::open(&spare).unwrap().follow(&path).unwrap();
  log.copy(&twin, Some(3)).unwrap();
  drop(log);
  shrinks(&path, 2).unwrap();
  for path in [&path, &spare] {
    assert!(whole(&Log::open(path).unwrap()) == before && whole(&Log::reads(path).unwrap()) == before, "{}", path.display());
  }
  assert_eq!(plain(&spare), plain(&path));
  assert_eq!(Log::open(&twin).unwrap().entry(3).unwrap().unwrap().said, before[2]);
  assert!(fs::metadata(&path).unwrap().len() < 6_000_000, "the disk has its room again");
  // The furb of before made its logs with no pack.
  Connection::open(&twin).unwrap().execute_batch("drop table pack; drop table packed").unwrap();
  let old = Log::reads(&twin).unwrap();
  assert!(old.text("0").is_err() && old.find("nothing of it", 99, 9, |one| Some(one.row)).unwrap().is_empty());
  let other = folder.join("other");
  Connection::open(&other).unwrap().execute_batch("create table born(one); insert into born values(1)").unwrap();
  let bytes = fs::read(&other).unwrap();
  assert!(packs(&other).is_err() && shrinks(&other, 2).is_err() && fs::read(&other).unwrap() == bytes, "what another program made stays as it is");
  let new = folder.join("new");
  Log::open(&new).unwrap().follow(&twin).unwrap();
  assert_eq!(Log::open(&new).unwrap().last().unwrap(), 3);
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
  assert_eq!(log.find("hi", 9, 5, |one| Some(one.row)).unwrap().len(), 1);
  fs::remove_dir_all(folder).unwrap();
}

/// A second copy held the right to write as long as it read, so a session with a long past did not hear the first question to it.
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
  fs::remove_file(&path).unwrap();
  assert!(Log::open(&spare).unwrap().follow(&path).is_err() && !path.exists(), "a log that went gives no second copy, and none comes in its place");
  fs::remove_dir_all(folder).unwrap();
}
