//! furb, driven as a process, as an operator or a client drives it: the commands and the window it
//! hands the terminal to.
//!
//! Every life runs on the real engine and on the real ears of the crate, and a claude command line
//! that answers from a script stands in for the models, so no test asks one. The fake answers each
//! line of input with the next word the test gave it, and it counts what it answered.
#![expect(clippy::string_slice, reason = "a panic is how a test fails")]
#![expect(clippy::panic, reason = "a panic is how a test fails")]
#![cfg(unix)]
#![expect(clippy::expect_used, reason = "a test blocks on its runtime and fails by a panic")]

use crate::pipes;
use crate::yard;

use std::path::MAIN_SEPARATOR;
use std::process;
use std::process::ExitStatus;
use std::{
  env, fs,
  io::{BufRead, BufReader, Read, Write},
  net::TcpListener,
  path::{Path, PathBuf},
  process::{Child, Command, Output, Stdio},
  sync::mpsc,
  thread,
  time::{Duration, Instant},
};

use serde_json::{Value, json};
use sha2::{Digest, Sha256};

/// The fake claude of the tests of the crate, which answers the Nth turn with the word of the file
/// word.N beside it.
const FAKE: &str = include_str!("../../../../src/world/provider/claude/fake-claude.sh");

/// A word that counts the lines of the file of the yard.
const COUNT: &str = "close(len(read('a.txt').lines))";

/// The env var that keeps the folder of each yard, so that a failure can still be read there.
const KEEP: &str = "FURB_KEEP_YARDS";

/// A directory of one test, and the fake claude beside it. The folder goes with the yard, on a
/// pass and on a failure, unless the env var `FURB_KEEP_YARDS` is set.
struct Yard {
  base: PathBuf,
  at: PathBuf,
  fake: PathBuf,
}

impl Drop for Yard {
  fn drop(&mut self) {
    if env::var_os(KEEP).is_some() {
      eprintln!("{KEEP} keeps {}", self.base.display());
    } else {
      drop(fs::remove_dir_all(&self.base));
    }
  }
}

impl Yard {
  fn new(name: &str) -> Self {
    // A process that starts in the yard reads its directory as the system gives it, with no link in
    // it: on macOS the temporary directory is under /var, a link to /private/var. So the yard is
    // that path too.
    let base = env::temp_dir().join(format!("furb-cli-{name}-{}", process::id()));
    drop(fs::remove_dir_all(&base));
    fs::create_dir_all(&base).expect("the root of the yard");
    let root = fs::canonicalize(&base).expect("the root of the yard, with no link");
    let (at, fake) = (root.join("work"), root.join("fake"));
    fs::create_dir_all(&at).expect("a yard of the test");
    fs::create_dir_all(&fake).expect("a home of the fake");
    // The life of a test names no session, since a name asks the fake claude out of the order
    // of its words.
    fs::create_dir_all(root.join("config")).expect("the config directory");
    fs::write(root.join("config").join("config.json"), r#"{"skills": {"naming": false}}"#)
      .expect("the config");
    fs::write(at.join("a.txt"), "one\ntwo\nthree\n").expect("the file a word reads");
    program(&fake.join("claude"), FAKE);
    Self { base, at, fake }
  }

  /// The words the fake answers with, in order.
  fn words(&self, words: &[&str]) {
    for (at, word) in words.iter().enumerate() {
      let said = serde_json::to_string(word).expect("a word as JSON");
      fs::write(self.fake.join(format!("word.{}", at + 1)), said).expect("the word is written");
    }
  }

  /// How many turns the fake answered.
  fn answered(&self) -> usize {
    let count = fs::read_to_string(self.fake.join("count")).unwrap_or_default();
    count.trim().parse().unwrap_or_default()
  }

  fn record(&self) -> PathBuf {
    self.at.join("record.jsonl")
  }

  /// furb with these words, in the yard, on the fake claude and on the config directory and the
  /// cache of the yard, and with no window, no local server and no most of thought that the machine
  /// names.
  fn furb(&self, words: &[&str]) -> Command {
    let mut command = Command::new(crate::program(&self.at));
    command.args(words).current_dir(&self.at);
    command.env("FURB_CLAUDE_BIN", self.fake.join("claude")).env_remove("FURB_WINDOW");
    let names = ["FURB_LOCAL_URL", "FURB_LOCAL_KEY", "FURB_LOCAL_WINDOW", "FURB_LOCAL_TOKENS"];
    for name in names.into_iter().chain(["MAX_THINKING_TOKENS"]) {
      command.env_remove(name);
    }
    command.env("FURB_CONFIG_DIR", self.config()).env("XDG_CACHE_HOME", self.at.join("cache"));
    command
  }

  /// The config directory of the user, in the yard.
  fn config(&self) -> PathBuf {
    self.fake.with_file_name("config")
  }

  /// furb with these words, on the record of the yard.
  fn kept(&self, words: &[&str]) -> Command {
    let mut command = self.furb(words);
    command.arg("--record").arg(self.record());
    command
  }
}

/// A program of the test, written and made to run.
fn program(at: &Path, script: &str) {
  yard::program(at, script);
}

/// A local server of models on a port of this machine, which lists one model, `m`, and answers each
/// chat completion with this word; and each request it reads, as it reads it. A test of the command
/// line sees no helper of the tests of the crate, so this fake is a second one.
fn served(word: &str) -> (u16, mpsc::Receiver<String>) {
  let listener = TcpListener::bind("127.0.0.1:0").expect("a port of this machine");
  let port = listener.local_addr().expect("the port").port();
  let listing =
    json!({"object": "list", "data": [{"id": "m", "object": "model", "meta": {"n_ctx": 1000}}]});
  let chunk = |delta: Value, usage: Value| {
    let one = json!({"id": "c", "object": "chat.completion.chunk", "created": 0, "model": "m",
      "choices": [{"index": 0, "delta": delta, "finish_reason": usage.is_object().then_some("stop")}],
      "usage": usage});
    format!("data: {one}\n\n")
  };
  let usage = json!({"prompt_tokens": 100, "completion_tokens": 5, "total_tokens": 105});
  let turn =
    [chunk(json!({"role": "assistant", "content": word}), Value::Null), chunk(json!({}), usage)];
  let turn = format!("{}data: [DONE]\n\n", turn.concat());
  let (tells, told) = mpsc::channel();
  thread::spawn(move || {
    for stream in listener.incoming() {
      let Ok(stream) = stream else { return };
      let mut reader = BufReader::new(stream);
      let mut head = String::new();
      while !head.ends_with("\r\n\r\n") {
        if reader.read_line(&mut head).unwrap_or_default() == 0 {
          break;
        }
      }
      let length = head.lines().find_map(|line| {
        let length = line.to_ascii_lowercase().strip_prefix("content-length: ")?.trim().to_owned();
        length.parse::<usize>().ok()
      });
      let mut body = vec![0; length.unwrap_or_default()];
      drop(reader.read_exact(&mut body));
      let listed = head.starts_with("GET /v1/models ");
      drop(tells.send(format!("{head}{}", String::from_utf8_lossy(&body))));
      let (kind, answer) = if listed {
        ("application/json", listing.to_string())
      } else {
        ("text/event-stream", turn.clone())
      };
      let head = format!("HTTP/1.1 200 OK\r\ncontent-type: {kind}\r\nconnection: close\r\n\r\n");
      drop(reader.into_inner().write_all(format!("{head}{answer}").as_bytes()));
    }
  });
  (port, told)
}

/// What a command did, given this input.
fn ran(mut command: Command, input: &str) -> Output {
  let piped = || Stdio::piped();
  let mut child =
    command.stdin(piped()).stdout(piped()).stderr(piped()).spawn().expect("furb starts");
  let mut stdin = child.stdin.take().expect("the stdin of furb");
  stdin.write_all(input.as_bytes()).expect("furb reads its input");
  drop(stdin);
  child.wait_with_output().expect("furb ends")
}

/// The sha256 of some bytes, as hex, as the maker of a record gives it to its audit.
pub(crate) fn sha256(bytes: &[u8]) -> String {
  Sha256::digest(bytes).iter().map(|byte| format!("{byte:02x}")).collect::<Vec<_>>().concat()
}

/// What a command did, once it ended well. A failure names its status, since a process that a
/// signal ended says nothing on its pipes.
fn passed(command: Command, input: &str) -> Output {
  let output = ran(command, input);
  assert!(
    output.status.success(),
    "furb ended with {}: {}",
    output.status,
    String::from_utf8_lossy(&output.stderr)
  );
  output
}

/// What a command printed on stdout, once it ended well.
fn printed(command: Command, input: &str) -> String {
  String::from_utf8_lossy(&passed(command, input).stdout).into_owned()
}

/// What a command said on stderr, once it failed.
fn refused(command: Command, input: &str) -> String {
  let output = ran(command, input);
  assert_eq!(
    output.status.code(),
    Some(1),
    "furb ended with {}: {}",
    output.status,
    String::from_utf8_lossy(&output.stdout)
  );
  String::from_utf8_lossy(&output.stderr).into_owned()
}

#[test]
fn a_word_its_caller_wrote_runs_on_the_root() {
  let yard = Yard::new("run");
  assert_eq!(printed(yard.furb(&["run", "k = 1\nclose(k + 1)"]), ""), "2\n");
  assert_eq!(printed(yard.furb(&["run", "k = 1"]), ""), "None\n");
  assert!(!yard.record().exists(), "a life given no record keeps none");
}

/// The entries of a record, whose facts made name the engine that a change makes of theirs.
#[expect(clippy::indexing_slicing, reason = "a key that a value of JSON lacks reads as null")]
fn on_engine(held: &str, change: impl Fn(&str) -> String) -> String {
  let mut text = String::new();
  for line in held.split_inclusive('\n') {
    let mut entry: Value = serde_json::from_str(line).expect("an entry");
    if entry[0][0] != "made" {
      text.push_str(line);
      continue;
    }
    let fact = &mut entry[0];
    let engine = change(fact[7].as_str().expect("the engine"));
    let texts = [
      engine.as_str(),
      fact[8].as_str().expect("the kernel"),
      fact[9].as_str().expect("the checkpointer"),
    ];
    fact[3] = json!(sha256(format!("{}\0", texts.join("\0")).as_bytes()));
    fact[7] = json!(engine);
    text.push_str(&entry.to_string());
    text.push('\n');
  }
  text
}

/// The report of the audit of a record of these entries, whose maker says their hash.
fn audited(yard: &Yard, text: &str) -> Value {
  let copy = yard.at.join("audited.jsonl");
  fs::write(&copy, text).expect("the copy");
  let mut audit = yard.furb(&["audit"]);
  audit.arg(&copy).arg(sha256(text.as_bytes()));
  serde_json::from_slice(&ran(audit, "").stdout).expect("a report of JSON")
}

/// The replies of a record that the provider took, in order.
#[expect(clippy::indexing_slicing, reason = "a key that a value of JSON lacks reads as null")]
fn taken(held: &str) -> Vec<String> {
  let facts = held.lines().map(|line| serde_json::from_str::<Value>(line).expect("an entry"));
  let text = |one: &Value| one.as_str().unwrap_or_default().to_owned();
  facts
    .map(|entry| [0, 1, 2].map(|at| text(&entry[0][at])))
    .filter(|[kind, about, by]| kind == "started" && about.starts_with("reply") && by == "provider")
    .map(|[_, about, _]| about)
    .collect()
}

#[test]
fn a_command_on_a_record_of_another_engine_moves_it_to_this_build_once() {
  let yard = Yard::new("crosses");
  assert_eq!(printed(yard.kept(&["run", "k = 1"]), ""), "None\n");
  let made = |text: &str| -> Vec<Value> {
    let entries = text.lines().map(|line| serde_json::from_str::<Value>(line).expect("an entry"));
    entries.map(|entry| entry[0].clone()).filter(|fact| fact[0] == "made").collect()
  };
  let held = fs::read_to_string(yard.record()).expect("the record");
  let ours = made(&held).last().expect("the fact made of this build")[3].clone();
  // The last segment runs another engine, as a build of the program of this one with a line of
  // comment more names it, and the image of this build goes, as another build would hold none.
  let text = on_engine(&held, |engine| format!("{engine}# Another engine.\n"));
  fs::write(yard.record(), text).expect("the record of another engine");
  fs::remove_file(yard.record().with_extension("jsonl.image")).expect("the image of this build");
  assert_eq!(printed(yard.kept(&["run", "close(k + 1)"]), ""), "2\n");
  let crossed = made(&fs::read_to_string(yard.record()).expect("the record"));
  assert_eq!(crossed.len(), 2, "the life moved to this build before its word ran: {crossed:?}");
  assert_eq!(crossed[1][3], ours, "the second fact made names this build");
  assert_eq!(printed(yard.kept(&["run", "close(k + 2)"]), ""), "3\n");
  let again = made(&fs::read_to_string(yard.record()).expect("the record"));
  assert_eq!(again.len(), 2, "a life of this build on its own record moves no more");
}

/// An engine before this one named the ears of its host in listening, and a word that printed them
/// replays only in a life that holds each of them, in the last segment and in one before it.
#[test]
fn a_word_of_an_older_engine_that_names_the_ears_of_its_host_replays_across_a_crossing() {
  let yard = Yard::new("named");
  let word = r#"await bash("true # " + " ".join(listening()))"#;
  assert_eq!(printed(yard.kept(&["run", word]), ""), "None\n");
  let held = fs::read_to_string(yard.record()).expect("the record");
  let outside = "operator birth kernel console events upgrade changes provider extensions skills \
                 kits files bash time store log";
  let named = held.replace("true # chain1", &format!("true # {outside} chain1"));
  let text = on_engine(&named, |engine| {
    let acts = "return {name: g for name, g in alive.items() if name in known}";
    assert!(named != held && engine.contains(acts), "{held}");
    engine.replace(acts, "return dict(alive)")
  });
  let report = audited(&yard, &text);
  assert_eq!(report["agrees"], json!(true), "{report}");
  fs::write(yard.record(), text).expect("the record of an older engine");
  fs::remove_file(yard.record().with_extension("jsonl.image")).expect("the image of this build");
  assert_eq!(printed(yard.kept(&["run", "close(2)"]), ""), "2\n");
  let report = audited(&yard, &fs::read_to_string(yard.record()).expect("the record"));
  assert_eq!((&report["agrees"], &report["crossings"]), (&json!(true), &json!(1)), "{report}");
}

#[test]
fn a_life_is_opened_on_the_record_it_is_given_and_resumed_from_it() {
  let yard = Yard::new("resumed");
  fs::create_dir_all(yard.at.join(".furb")).expect("the folder of the project");
  let off = r#"{"skills": {"catchup": false, "memory": false, "skills": false, "compaction": false, "furb-kit": false, "web": false, "mcp": false}}"#;
  fs::write(yard.at.join(".furb/config.json"), off).expect("a config of the project");
  assert_eq!(printed(yard.kept(&["run", "k = 3"]), ""), "None\n");
  assert_eq!(printed(yard.kept(&["run", "debug(t\"{k=}\")\nclose(k + 1)"]), ""), "4\n");
  let kinds: Vec<String> = fs::read_to_string(yard.record())
    .expect("the record")
    .lines()
    .map(|line| serde_json::from_str::<Value>(line).expect("an entry")[0][0].to_string())
    .collect();
  let stands = kinds.iter().filter(|kind| *kind == "\"stand\"").count();
  assert_eq!(
    stands, 3,
    "the first life keeps its stand and the stand that its setup tells, and the second, which \
     opens from the image of the first, stands its root once, as each later life does: {kinds:?}"
  );
  let before = fs::read(yard.record()).expect("the record");
  assert_eq!(
    ran(yard.furb(&["turns"]), "").status.code(),
    Some(2),
    "turns reads a record it is given"
  );
  let elsewhere = yard.at.join("elsewhere");
  fs::create_dir_all(&elsewhere).expect("another directory, whose configs turn the kits on");
  let mut turns = yard.furb(&["turns", "--record"]);
  turns.arg(yard.record()).arg("--cwd").arg(&elsewhere);
  let said = printed(turns, "");
  assert!(
    said.contains("#rung5 debugged\nrung5_debug = 'k=3'"),
    "the turns of a record run every word again: {said}"
  );
  assert!(!said.contains("remember()"), "an inspection enables no kit: {said}");
  assert_eq!(fs::read(yard.record()).expect("the record"), before, "an inspection keeps nothing");
}

/// The facts after an image come from a life that opened from it. A life that opens from its image
/// is the life that the replay of the record gives, so
/// the entries that it writes replay in a life that opens by the record.
#[test]
fn a_life_goes_on_from_its_image_and_its_record_replays_with_no_drift() {
  let yard = Yard::new("imaged");
  assert_eq!(printed(yard.kept(&["run", "k = 41"]), ""), "None\n");
  let image = PathBuf::from(format!("{}.image", yard.record().display()));
  assert!(image.is_file(), "a life that keeps its record ends with its image");
  // A twin of the life opens by its record: each way to open writes the same entries.
  let twin = Yard::new("imaged-twin");
  assert_eq!(printed(twin.kept(&["run", "k = 41"]), ""), "None\n");
  fs::remove_file(PathBuf::from(format!("{}.image", twin.record().display()))).expect("its image");
  let heads = |yard: &Yard, from: usize| -> Vec<String> {
    let record = fs::read_to_string(yard.record()).expect("the record");
    let entries = record.lines().skip(from).map(serde_json::from_str::<Value>);
    entries
      .map(|entry| entry.map_or_else(|no| no.to_string(), |one| format!("{}", one[0][1])))
      .collect()
  };
  let born = heads(&yard, 0).len();
  assert_eq!(printed(yard.kept(&["run", "k += 1"]), ""), "None\n");
  assert_eq!(printed(twin.kept(&["run", "k += 1"]), ""), "None\n");
  let added = heads(&yard, born);
  assert!(added.len() > 2, "a life that opens from its image stands its root and runs its rung");
  assert_eq!(added, heads(&twin, born), "a life opens from its image as it opens by its record");
  let turns = || {
    let mut turns = yard.furb(&["turns", "--record"]);
    turns.arg(yard.record());
    printed(turns, "")
  };
  let imaged = turns();
  fs::write(&image, "an image that names no tip").expect("a torn image");
  assert_eq!(turns(), imaged, "the turns of the image are the turns of the record");
  assert_eq!(printed(yard.kept(&["run", "close(k)"]), ""), "42\n");
  let held = fs::read(&image).expect("the image of the life that opened by the record");
  assert!(
    held.starts_with(b"{\"version\":"),
    "a life that keeps drops an image that does not agree"
  );
  assert_eq!(printed(yard.kept(&["run", "close(k + 1)"]), ""), "43\n");
}

/// A life that went on from its image and wrote no later one, as a life that crashed, kept entries
/// after the image. The next life opens from the image and says those entries again, so a crash
/// costs its tail alone.
#[test]
fn a_life_opens_from_an_image_that_its_record_passed_and_says_the_entries_after_it_again() {
  let yard = Yard::new("image-tail");
  assert_eq!(printed(yard.kept(&["run", "k = 41"]), ""), "None\n");
  let image = PathBuf::from(format!("{}.image", yard.record().display()));
  let first = fs::read(&image).expect("the image of the first life");
  assert_eq!(printed(yard.kept(&["run", "k += 1"]), ""), "None\n");
  // The second life leaves no image, as a life that crashed: the image of the first one stands.
  fs::write(&image, &first).expect("the image of the first life again");
  let record = || fs::read_to_string(yard.record()).expect("the record");
  let stands = |record: &str| record.lines().filter(|line| line.starts_with("[[\"stand\"")).count();
  let before = stands(&record());
  assert_eq!(printed(yard.kept(&["run", "close(k)"]), ""), "42\n");
  assert_eq!(stands(&record()), before + 1, "a life that opens from an image stands its root once");
  assert_ne!(fs::read(&image).expect("the image of the third life"), first);
  // The log holds the line of keep of each entry one time, in order: the lines that the second
  // life wrote after the image went before the third life said their facts again.
  let log = fs::read_to_string(format!("{}.log", yard.record().display())).expect("the log");
  let keeps: Vec<&str> = log.lines().filter(|line| line.starts_with("[\"keep\",\"\",")).collect();
  assert_eq!(keeps.len(), record().lines().count());
  assert!(keeps.iter().zip(1..).all(|(line, n)| *line == format!("[\"keep\",\"\",{n}]")));
}

/// The key of an image names the version of the meaning of what it holds, the python of the record
/// that its session runs, and the dump version of monty. A build of another version or of another
/// python of the record takes no such image, and neither does a monty that does not read the dump:
/// the life opens by its record.
#[test]
fn a_life_opens_by_its_record_when_the_version_or_the_dump_of_its_image_is_another() {
  let yard = Yard::new("image-build");
  assert_eq!(printed(yard.kept(&["run", "k = 41"]), ""), "None\n");
  let image = PathBuf::from(format!("{}.image", yard.record().display()));
  let stands = || {
    let record = fs::read_to_string(yard.record()).expect("the record");
    record.lines().filter(|line| line.starts_with("[[\"stand\"")).count()
  };
  for (field, other) in [("version", json!(0)), ("record", json!("another")), ("dump", json!(0))] {
    // The key is the first line of the file, and the body starts after it.
    let held = fs::read(&image).expect("the image");
    let end = held.iter().position(|byte| *byte == b'\n').expect("the line of the key");
    let mut key: Value = serde_json::from_slice(&held[..end]).expect("the key");
    key[field] = other;
    let rekeyed = [serde_json::to_vec(&key).expect("the key"), held[end..].to_vec()].concat();
    fs::write(&image, rekeyed).expect("the image under another key");
    let before = stands();
    assert_eq!(printed(yard.kept(&["run", "k += 1"]), ""), "None\n");
    assert_eq!(stands(), before + 1, "a life on an image of another {field} stands its root once");
  }
  let before = stands();
  assert_eq!(printed(yard.kept(&["run", "close(k)"]), ""), "44\n");
  assert_eq!(stands(), before + 1, "the life that opens from its image stands its root once");
}

#[test]
fn a_word_run_on_a_record_that_holds_pending_work_asks_that_work_again_with_no_wake() {
  let yard = Yard::new("pending");
  // The fake claude gives no answer to a turn that holds WAIT, so the reply runs until the life
  // ends.
  let said = printed(yard.kept(&["run", "prompt(str, 'WAIT', on=chain('w'))\nclose(1)"]), "");
  assert_eq!(said, "1\n");
  let output = ran(yard.kept(&["run", "close(2)"]), "");
  assert!(output.status.success());
  assert_eq!(String::from_utf8_lossy(&output.stdout), "2\n");
  assert_eq!(String::from_utf8_lossy(&output.stderr), "", "the open names no work that waits");
  // The reply that waits is the one whose start the record holds and whose end it lacks.
  let record = fs::read_to_string(yard.record()).expect("the record");
  let named = |line: &str, kind: &str| {
    let rest = line.strip_prefix(&format!(r#"[["{kind}",""#))?;
    Some(rest.split('"').next().unwrap_or_default().to_owned())
  };
  let started: Vec<String> = record
    .lines()
    .filter(|line| line.contains(r#""provider"]"#))
    .filter_map(|line| named(line, "started"))
    .collect();
  let done: Vec<String> = record.lines().filter_map(|line| named(line, "done")).collect();
  let left: Vec<&String> = started.iter().filter(|id| !done.contains(id)).collect();
  assert_eq!(
    left.len(),
    2,
    "the second life asked again the reply that the first one left: {left:?}"
  );
  assert_eq!(left[0], left[1], "one reply, asked once in each life: {left:?}");
}

/// What a command did, or nothing when it still ran after this many seconds and was killed.
fn ran_within(mut command: Command, seconds: u64) -> Option<Output> {
  let piped = || Stdio::piped();
  let child =
    command.stdin(Stdio::null()).stdout(piped()).stderr(piped()).spawn().expect("furb starts");
  pipes::finished(child, Duration::from_secs(seconds))
}

#[test]
fn a_command_that_fills_both_pipes_is_read_to_its_end_within_the_bound() {
  let mut command = Command::new("sh");
  command.args(["-c", "head -c 300000 /dev/zero; head -c 300000 /dev/zero >&2"]);
  let output = ran_within(command, 30).expect("the command ends");
  assert_eq!((output.stdout.len(), output.stderr.len()), (300_000, 300_000));
}

#[test]
fn a_command_that_runs_past_the_bound_is_killed_and_gives_nothing() {
  let mut command = Command::new("sh");
  command.args(["-c", "exec sleep 30"]);
  let started = Instant::now();
  assert!(ran_within(command, 1).is_none());
  assert!(started.elapsed() < Duration::from_secs(20));
}

#[test]
fn a_record_is_printed_as_facts_each_after_the_number_of_its_line() {
  let yard = Yard::new("facts");
  fs::create_dir_all(yard.at.join(".furb")).expect("the folder of the project");
  let off = r#"{"skills": {"catchup": false, "memory": false, "skills": false, "compaction": false, "furb-kit": false, "web": false, "mcp": false}}"#;
  fs::write(yard.at.join(".furb/config.json"), off).expect("a config of the project");
  assert_eq!(printed(yard.kept(&["run", "k = 3"]), ""), "None\n");
  let facts = |words: &[&str]| {
    let mut command = yard.furb(&["facts", "--record"]);
    command.arg(yard.record()).args(words);
    printed(command, "")
  };
  let all = facts(&[]);
  let lines = fs::read_to_string(yard.record()).expect("the record").lines().count();
  let numbers: Vec<String> =
    all.lines().map(|line| line.split(": ").next().unwrap_or_default().to_owned()).collect();
  let expected: Vec<String> = (1..=lines).map(|n| n.to_string()).collect();
  assert_eq!(numbers, expected, "one fact for each line of the record: {all}");
  assert!(all.starts_with("1: ['chain', 'chain1', 'operator', '', 'root', '']\n"), "{all}");
  let rung = facts(&["--act", "rung4"]);
  assert!(rung.ends_with(": ['rung', 'rung4', 'operator', 'chain1', 'k = 3', '', '']\n"), "{rung}");
  assert_eq!(rung.lines().count(), 1, "the facts about one act: {rung}");
  assert!(all.contains(&rung), "a fact keeps the number of its line: {all}");
  assert_eq!(facts(&["--chain", "chain1"]), all, "every fact of this record is on the root");
  assert_eq!(facts(&["--chain", "chain2"]), "", "no fact is on a chain the record does not hold");
  let mut missing = yard.furb(&["facts", "--record", "nope.jsonl"]);
  missing.current_dir(&yard.at);
  assert!(refused(missing, "").contains("No record at nope.jsonl."), "a record that is not there");
}
#[test]
fn a_life_runs_the_skills_that_its_record_enables_and_those_that_the_configs_turn_on() {
  let yard = Yard::new("skills");
  let skill = yard.at.join(".furb/skills/brew/SKILL.md");
  fs::create_dir_all(skill.parent().expect("a folder")).expect("the folder of a skill");
  fs::write(&skill, "---\nname: brew\ndescription: Make tea.\n---\n").expect("a skill");
  fs::write(yard.at.join("CLAUDE.md"), "Use two spaces.\n").expect("a memory file");
  let every = "catchup: catchup()\nmemory: await recall()\nskills: await listed()\ncompaction: compacted(); fitted()\n";
  assert_eq!(printed(yard.furb(&["skills"]), ""), every, "the official kits are on");
  let path = printed(yard.kept(&["run", "close((await skill('brew')).path)"]), "");
  // The World writes a path under the home of the user with ~ in place of the home.
  let home = env::home_dir().filter(|home| home.parent().is_some());
  let shown = match home.as_deref().and_then(|home| skill.strip_prefix(home).ok()) {
    Some(rest) => format!("~{}{}", MAIN_SEPARATOR, rest.display()),
    None => skill.display().to_string(),
  };
  assert_eq!(path, format!("{shown:?}\n").replace('"', "'"));
  let mut turns = yard.furb(&["turns", "--record"]);
  turns.arg(yard.record());
  let said = printed(turns, "");
  // The memory file comes after the reads of the folders that memory lists.
  assert!(
    said.contains("/CLAUDE.md'\nread") && said.contains("_text = 'Use two spaces.'"),
    "{said}"
  );
  fs::create_dir_all(yard.at.join(".furb")).expect("the folder of the project");
  fs::write(yard.at.join(".furb/config.json"), r#"{"skills": {"memory": false}}"#)
    .expect("a config of the project");
  assert_eq!(
    printed(yard.furb(&["skills"]), ""),
    "catchup: catchup()\nskills: await listed()\ncompaction: compacted(); fitted()\n"
  );
  assert_eq!(printed(yard.kept(&["skills"]), ""), every, "a life runs what its record enables");
}

/// git, run in a folder of the test with a name and a mail of its own, to its end.
fn git(at: &Path, words: &[&str]) {
  let mut command = Command::new("git");
  command.current_dir(at).args(["-c", "user.name=furb", "-c", "user.email=furb@example.com"]);
  let status = command.args(words).stdout(Stdio::null()).status().expect("git runs");
  assert!(status.success(), "git {words:?} failed");
}

#[test]
fn a_kit_installs_from_its_source_into_the_config_directory_and_plays_by_that_source() {
  let yard = Yard::new("install");
  let repository = yard.config().with_file_name("brew");
  fs::create_dir_all(&repository).expect("the folder of the repository");
  let manifest = "name = \"brew\"\ndescription = \"Make tea.\"\nword = \"brew.py\"\n";
  fs::write(repository.join("furb.toml"), manifest).expect("the manifest");
  let brewed = |tea: &str| {
    let word = format!("def brew():\n  return {tea:?}\n");
    fs::write(repository.join("brew.py"), word).expect("the word");
  };
  brewed("tea");
  git(&repository, &["init", "-q"]);
  git(&repository, &["add", "."]);
  git(&repository, &["commit", "-q", "-m", "one"]);
  let source = format!("git:file://{}", repository.display());
  assert_eq!(printed(yard.furb(&["install", source.as_str()]), ""), "brew\n");
  let config = fs::read_to_string(yard.config().join("config.json")).expect("the config");
  let config: Value = serde_json::from_str(&config).expect("a config of JSON");
  assert_eq!(config["skills"]["brew"], json!(source), "the config of the user names the source");
  assert_eq!(printed(yard.furb(&["run", "close(brew())"]), ""), "'tea'\n");
  brewed("green tea");
  git(&repository, &["commit", "-q", "-a", "-m", "two"]);
  assert_eq!(printed(yard.furb(&["install"]), ""), "brew\n", "each source is fetched again");
  assert_eq!(printed(yard.furb(&["run", "close(brew())"]), ""), "'green tea'\n");
  fs::remove_dir_all(yard.config().join("kits")).expect("the fetched kits");
  assert_eq!(printed(yard.kept(&["run", "close(1)"]), ""), "1\n");
  let mut turns = yard.furb(&["turns", "--record"]);
  turns.arg(yard.record());
  let said = printed(turns, "");
  assert!(said.contains("The skill brew is not installed: run `furb install`"), "{said}");
}

#[test]
fn a_prompt_of_the_operator_is_answered_at_the_terminal() {
  let yard = Yard::new("terminal");
  let output =
    passed(yard.furb(&["prompt", "say a word", "--to", "operator", "--shape", "str"]), "a word\n");
  assert_eq!(String::from_utf8_lossy(&output.stdout), "'a word'\n");
  let asked = String::from_utf8_lossy(&output.stderr);
  assert_eq!(asked, "prompt1 wants a str: say a word\n> ");
  let nothing = ["prompt", "say nothing", "--to", "operator", "--shape", "None"];
  let output = passed(yard.furb(&nothing), "");
  assert_eq!(String::from_utf8_lossy(&output.stdout), "None\n", "a notice reads no line");
  assert_eq!(String::from_utf8_lossy(&output.stderr), "prompt1 tells: say nothing\n");
  let said =
    refused(yard.furb(&["prompt", "count", "--to", "operator", "--shape", "int"]), "many\n");
  assert!(
    said.ends_with("furb: Refused: \"many\" is no int: invalid digit found in string\n"),
    "{said}"
  );
  let said = refused(yard.furb(&["prompt", "count", "--to", "operator", "--shape", "int"]), "");
  assert!(
    said.ends_with("furb: Refused: the operator cannot be read: the input is over\n"),
    "{said}"
  );
  let pick = ["prompt", "pick one", "--to", "operator", "--shape", "Literal['a', 'b']"];
  let output = passed(yard.furb(&pick), "b\n");
  assert_eq!(
    String::from_utf8_lossy(&output.stdout),
    "'b'\n",
    "a Literal is answered by one of its values"
  );
  let output = passed(yard.furb(&pick), "c\n");
  assert_eq!(String::from_utf8_lossy(&output.stdout), "'c'\n", "a Literal ends with his own words");
  let said = refused(yard.furb(&["prompt", "a set", "--to", "operator", "--shape", "set"]), "");
  assert_eq!(
    said, "furb: Refused: the operator answers no set\n",
    "a shape the operator answers not is not shown"
  );
}

#[test]
fn a_prompt_of_the_operator_that_names_no_shape_wants_a_str() {
  let yard = Yard::new("no-shape");
  yard.words(&["close(None)", "close('done')"]);
  assert_eq!(printed(yard.furb(&["prompt", "work"]), ""), "'done'\n");
}

#[test]
fn a_model_answers_a_prompt_of_any_shape() {
  let yard = Yard::new("any-shape");
  yard.words(&["close(['a', 'b'])"]);
  assert_eq!(
    printed(yard.furb(&["prompt", "two words", "--shape", "list[str]"]), ""),
    "['a', 'b']\n"
  );
}

#[test]
fn a_word_that_a_model_wraps_in_a_fence_runs_less_the_fence_and_its_chain_is_told_once() {
  let yard = Yard::new("fence");
  yard.words(&["```python\nx = 1\nclose(x + 2)\n```"]);
  assert_eq!(printed(yard.kept(&["prompt", "three", "--shape", "int"]), ""), "3\n");
  assert_eq!(yard.answered(), 1);
  let record = fs::read_to_string(yard.record()).expect("the record");
  let told: Vec<&str> =
    record.lines().filter(|line| line.contains("wrapped its word in a fence")).collect();
  assert_eq!(
    told.len(),
    1,
    "{}",
    told.iter().map(|line| &line[..line.len().min(400)]).collect::<Vec<_>>().join("\n")
  );
  assert!(!record.contains("```"), "{record}");
}

#[test]
fn a_word_that_a_model_wraps_in_a_tool_call_runs_less_its_markup_and_the_next_turn_holds_none_of_it()
 {
  let yard = Yard::new("invoke");
  let call = "<invoke name=\"bash\">\n<parameter name=\"command\">ls</parameter>\n</invoke>";
  yard.words(&[call, "close(5)"]);
  assert_eq!(printed(yard.kept(&["prompt", "five", "--shape", "int"]), ""), "5\n");
  assert_eq!(yard.answered(), 2);
  let input = fs::read_to_string(yard.fake.join("in")).expect("the input of the fake");
  let next = input.lines().last().unwrap_or_default();
  // The turn holds the whole chain again: read only its last paragraphs.
  let tail = &next[next.rfind("wrapped its word").unwrap_or(0)..];
  assert!(tail.contains("raised") && next.contains("wrapped its word"), "{tail}");
  assert!(!tail.contains("invoke") && !tail.contains("parameter"), "{tail}");
}

#[test]
fn the_life_of_a_prompt_offers_the_model_of_the_actor_it_names() {
  for (name, roster) in [("to", &[][..]), ("to-named", &["--roster", "haiku"][..])] {
    let yard = Yard::new(name);
    yard.words(&["close('hi')"]);
    let words = [&["prompt", "hi", "--to", "sonnet/high", "--shape", "str"][..], roster].concat();
    assert_eq!(printed(yard.furb(&words), ""), "'hi'\n", "{name}");
  }
}

#[test]
fn a_prompt_the_record_already_holds_is_taken_up_and_never_asked_again() {
  let yard = Yard::new("again");
  let asked = ["prompt", "say a number", "--to", "operator", "--shape", "int"];
  assert_eq!(printed(yard.kept(&asked), "7\n"), "7\n");
  assert_eq!(
    printed(yard.kept(&asked), ""),
    "7\n",
    "the record answers, and the operator is asked nothing"
  );
  yard.words(&[COUNT]);
  let counted = ["prompt", "count the lines", "--shape", "int"];
  assert_eq!(printed(yard.kept(&counted), ""), "3\n");
  assert_eq!(printed(yard.kept(&counted), ""), "3\n");
  assert_eq!(yard.answered(), 1, "a later life asks no model for what its record holds");
  let mut turns = yard.furb(&["turns", "--record"]);
  turns.arg(yard.record());
  let said = printed(turns, "");
  // The root reads its setup first, which holds nothing of its stand, then stands (446827a9a).
  assert!(
    said.starts_with("[user] chain()\n[assistant] debug(t\"{standing()[4]=}\")\n[user] #rung"),
    "the turn of the kits of the root comes first: {said}"
  );
  let order = [
    "\n[assistant] read('",
    "\n[assistant] stand()\ncd('",
    "\n[user] #stand",
    "\n[user] #chain1\nchain1_label = 'root'\n",
  ];
  let at: Vec<_> = order.iter().map(|one| said.find(one)).collect();
  assert!(
    at.iter().all(Option::is_some) && at.is_sorted(),
    "then the read of the doctrine, the stand and the root itself: {said}"
  );
  assert!(said.contains(" debugged\n"), "the setup of the root is answered: {said}");
  let paragraphs = "\n\n#prompt1\nprompt1_message = 'say a number'\nprompt1: Act[int] = Act('prompt1')\n\n#prompt1 closed by console\nprompt1_value = 7";
  assert!(said.contains(paragraphs), "the turns of a root as a model read them: {said}");
  assert!(said.contains(&format!("\n[assistant] {COUNT}\n")), "{said}");
}

#[test]
fn a_prompt_the_world_paused_ends_its_command_with_why_and_goes_on_when_it_is_taken_up() {
  let yard = Yard::new("paused");
  let counted = ["prompt", "count the lines", "--shape", "int"];
  // A missing program is a failure that passes, which the provider asks again for minutes: this one
  // fails at once.
  let broken = yard.at.join("broken");
  program(&broken, "#!/bin/sh\necho 'claude is broken' >&2\nexit 1\n");
  let mut failing = yard.kept(&counted);
  failing.env("FURB_CLAUDE_BIN", &broken);
  let said = refused(failing, "");
  assert!(
    said.contains("furb: prompt1 is paused: claude-cli:opus/high answered nothing: "),
    "{said}"
  );
  assert!(said.contains("A wake from a client of the daemon makes it go on."), "{said}");
  yard.words(&[COUNT]);
  assert_eq!(printed(yard.kept(&counted), ""), "3\n", "the command wakes the prompt it takes up");
  assert_eq!(yard.answered(), 1);
}

#[test]
#[expect(clippy::disallowed_methods, reason = "the test reads the record of a life that it kills")]
fn a_prompt_said_again_after_a_kill_cut_its_work_resumes_that_work_once_and_its_model_reads_no_wake()
 {
  let yard = Yard::new("cut-prompt");
  yard.words(&["await bash('sleep 60')", COUNT]);
  let counted = ["prompt", "count the lines", "--shape", "int"];
  let mut first = yard.kept(&counted);
  first.stdin(Stdio::null()).stdout(Stdio::null()).stderr(Stdio::null());
  let mut child = first.spawn().expect("furb starts");
  let started = Instant::now();
  let running = || {
    let record = fs::read_to_string(yard.record()).unwrap_or_default();
    record.lines().any(|line| line.starts_with(r#"[["started","bash"#))
  };
  while !running() {
    assert!(started.elapsed() < Duration::from_secs(240), "the command of the word never started");
    thread::sleep(Duration::from_millis(100));
  }
  child.kill().expect("the kill ends the life");
  child.wait().expect("the life ended");
  assert_eq!(printed(yard.kept(&counted), ""), "3\n");
  let record = fs::read_to_string(yard.record()).expect("the record");
  let woken = |id: &str| {
    let wake = format!(r#"[["wake","{id}","#);
    record.lines().filter(|line| line.starts_with(&wake)).count()
  };
  assert_eq!(woken("bash1"), 1, "the open resumes the command that the kill cut: {record}");
  assert_eq!(woken("prompt1"), 0, "the word still runs, so nothing wakes its prompt: {record}");
  assert!(!record.contains("#prompt1 woke by"), "no pause held the prompt: {record}");
}

#[test]
fn furb_hands_the_terminal_to_the_window_with_no_word() {
  let yard = Yard::new("window");
  let window = yard.at.join("window");
  program(&window, "#!/bin/sh\nprintf '%s\\n' \"$#\"\nexit 3\n");
  let mut command = yard.furb(&[]);
  command.env("FURB_WINDOW", &window);
  let output = ran(command, "");
  assert_eq!(output.status.code(), Some(3), "furb ends with the code of the window");
  assert_eq!(String::from_utf8_lossy(&output.stdout), "0\n", "the window takes no word");
}

#[test]
fn furb_with_read_hands_the_terminal_to_a_window_that_only_reads() {
  let yard = Yard::new("window-read");
  let window = yard.at.join("window");
  program(&window, "#!/bin/sh\nprintf '%s\\n' \"$@\"\n");
  let mut command = yard.furb(&["--read"]);
  command.env("FURB_WINDOW", &window);
  let output = ran(command, "");
  assert_eq!(String::from_utf8_lossy(&output.stdout), "--read\n", "the window takes the word");
}

#[test]
fn a_prompt_to_a_model_of_a_local_server_is_answered_by_that_server() {
  let yard = Yard::new("local");
  let (port, asked) = served(COUNT);
  let mut command = yard.kept(&["prompt", "count", "--shape", "int", "--model", "local:m"]);
  command.env("FURB_LOCAL_URL", format!("http://127.0.0.1:{port}")).env("FURB_LOCAL_KEY", "k");
  assert_eq!(printed(command, ""), "3\n");
  let requests: Vec<String> = asked.try_iter().collect();
  let lines: Vec<&str> = requests.iter().filter_map(|one| one.lines().next()).collect();
  assert_eq!(lines, ["GET /v1/models HTTP/1.1", "POST /v1/chat/completions HTTP/1.1"]);
  let keyed = |one: &String| one.to_ascii_lowercase().contains("authorization: bearer k");
  assert!(requests.iter().all(keyed), "{requests:?}");
  let body: Value = serde_json::from_str(requests[1].split("\r\n\r\n").nth(1).unwrap_or_default())
    .expect("a JSON body");
  assert_eq!((&body["model"], &body["max_tokens"]), (&json!("m"), &json!(250)));
  assert_eq!(yard.answered(), 0, "no claude is asked");
}

/// The first line that a program wrote on its stdout, or a failure after a minute.
fn said_first(child: &mut Child) -> String {
  let out = child.stdout.take().expect("the program has a stdout");
  let (said, heard) = mpsc::channel();
  thread::spawn(move || {
    let mut line = String::new();
    let read = BufReader::new(out).read_line(&mut line).map(|_| line);
    said.send(read).ok();
  });
  let line = heard.recv_timeout(Duration::from_secs(60)).expect("the program says a line in time");
  line.expect("the stdout of the program reads")
}

/// The end of a program, which a minute bounds: past it, the program is killed and the test fails.
fn ended(mut child: Child) -> ExitStatus {
  let pid = child.id();
  let (said, heard) = mpsc::channel();
  thread::spawn(move || {
    said.send(child.wait()).ok();
  });
  let Ok(status) = heard.recv_timeout(Duration::from_secs(60)) else {
    Command::new("kill").arg("-9").arg(pid.to_string()).status().ok();
    panic!("the program {pid} did not end in time")
  };
  status.expect("the program is awaited")
}

#[test]
fn furb_host_serves_one_daemon_on_the_machine_and_an_upgrade_takes_its_place() {
  let yard = Yard::new("host");
  // The cache of the yard is too deep for the path of a socket, which macOS bounds at 104 bytes.
  let cache = yard::Yard::unmade(format!("fc{}", process::id()));
  let host = |words: &[&str]| {
    let mut command = yard.furb(words);
    command.env("XDG_CACHE_HOME", &*cache);
    command
  };
  let refused = |output: Output| {
    let said = String::from_utf8_lossy(&output.stderr).into_owned();
    assert!(!output.status.success() && said.contains("a daemon already listens"), "{said}");
  };
  let mut first = host(&["host"]).stdout(Stdio::piped()).spawn().expect("furb host runs");
  let said = said_first(&mut first);
  assert!(said.starts_with("furb host listens in "), "{said:?}");
  refused(host(&["host"]).output().expect("furb host runs"));
  let mut upgraded =
    host(&["host", "upgrade"]).stdout(Stdio::null()).spawn().expect("the upgrade runs");
  assert!(ended(first).success(), "the daemon that ran gives its place and ends");
  refused(host(&["host"]).output().expect("furb host runs"));
  upgraded.kill().expect("the new daemon ends");
  ended(upgraded);
}

#[test]
fn a_command_that_prints_ends_with_no_word_when_the_reader_of_stdout_closes_the_pipe() {
  let yard = Yard::new("pipe");
  let asked = ["prompt", "say a number", "--to", "operator", "--shape", "int"];
  assert_eq!(printed(yard.kept(&asked), "7\n"), "7\n");
  for words in [["facts", "--record"], ["turns", "--record"]] {
    let mut command = yard.furb(&words);
    command.arg(yard.record()).stdout(Stdio::piped()).stderr(Stdio::piped());
    let mut child = command.spawn().expect("furb starts");
    // The reader is gone before furb prints its first line, as a `head` that took its line is.
    drop(child.stdout.take());
    let ended = child.wait_with_output().expect("furb ends");
    let said = String::from_utf8_lossy(&ended.stderr).into_owned();
    assert!(said.is_empty(), "{words:?} says nothing on a closed pipe: {said}");
    assert_eq!(ended.status.code(), Some(0), "{words:?} ends quietly on a closed pipe");
  }
}

#[test]
fn the_turns_of_a_record_that_a_life_kept_end_with_its_own_last_turn_whatever_model_is_named() {
  let yard = Yard::new("inspected");
  let asked = ["prompt", "say a number", "--to", "operator", "--shape", "int"];
  assert_eq!(printed(yard.kept(&asked), "7\n"), "7\n");
  let before = fs::read(yard.record()).expect("the record");
  let turns = |model: &[&str]| {
    let mut command = yard.furb(&["turns", "--record"]);
    command.arg(yard.record()).args(model);
    printed(command, "")
  };
  let said = turns(&[]);
  assert!(said.ends_with("\nprompt1_value = 7\n"), "an inspection adds no turn of its own: {said}");
  assert!(
    !said.contains("\n#chain1 caught up"),
    "no word file is gone for a life that stands as its record: {said}"
  );
  assert_eq!(turns(&["--model", "claude-cli:haiku"]), said, "an inspection stands as its record");
  assert_eq!(fs::read(yard.record()).expect("the record"), before, "an inspection keeps nothing");
}

#[test]
fn an_audit_of_a_record_agrees_with_its_hash_and_names_a_hash_that_its_bytes_do_not_have() {
  let yard = Yard::new("audit");
  yard.words(&[COUNT]);
  assert_eq!(printed(yard.kept(&["prompt", "count the lines", "--shape", "int"]), ""), "3\n");
  let record = yard.record();
  let held = fs::read(&record).expect("the record");
  let sha = sha256(&held);
  let mut audit = yard.furb(&["audit"]);
  audit.arg(&record).arg(&sha);
  let report: Value = serde_json::from_str(&printed(audit, "")).expect("a report of JSON");
  assert_eq!((report["agrees"].clone(), report["wrong"].clone()), (json!(true), json!([])));
  let answers = report["answers"].as_array().expect("the answers");
  assert!(
    !answers.is_empty() && answers.iter().all(|one| one["record"] == one["replay"]),
    "{answers:?}"
  );
  let words = report["words"].as_array().expect("the words");
  assert!(!words.is_empty() && words.iter().all(|one| one["record"] == one["run"]), "{words:?}");
  assert_eq!(fs::read(&record).expect("the record"), held, "the audit leaves the record as it was");
  let mut wrong = yard.furb(&["audit"]);
  wrong.arg(&record).arg("0".repeat(64));
  let said = ran(wrong, "");
  assert_eq!(said.status.code(), Some(1));
  let report: Value = serde_json::from_slice(&said.stdout).expect("a report of JSON");
  assert_eq!(
    report["wrong"],
    json!([format!("the record hashes as {sha}, not as {}", "0".repeat(64))])
  );
}

#[test]
fn an_audit_proves_each_segment_of_a_record_and_names_an_act_that_a_changed_word_makes_again_otherwise()
 {
  let yard = Yard::new("audit-corpus");
  let corpus = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../tests/corpus/next/crossed.jsonl");
  let held = fs::read_to_string(&corpus).expect("the record of the corpus");
  let audit = |text: &str| {
    let copy = yard.record();
    fs::write(&copy, text).expect("the copy");
    let mut audit = yard.furb(&["audit"]);
    audit.arg(&copy).arg(sha256(text.as_bytes()));
    serde_json::from_slice::<Value>(&ran(audit, "").stdout).expect("a report of JSON")
  };
  let report = audit(&held);
  assert_eq!((report["agrees"].clone(), report["crossings"].clone()), (json!(true), json!(1)));
  // A record of a build before the digest holds none, so the audit renders none of its requests.
  assert_eq!((report["requests"].clone(), report["lost"].clone()), (json!(0), json!([])));
  let last = held.lines().rfind(|line| line.contains(r#"["done","reply"#)).expect("an answer");
  let changed = held.replacen(last, &last.replacen("close(", "close(0 or ", 1), 1);
  // The replay stops at the first act that does not agree with the record, and names it: the run
  // of the answer that the change made otherwise.
  let report = audit(&changed);
  assert_eq!(report["agrees"], json!(false));
  let named =
    |one: &str| one.starts_with("the replay stops: ") && one.contains("the life made ('run', ");
  assert!(
    report["wrong"]
      .as_array()
      .is_some_and(|wrong| wrong.iter().any(|one| one.as_str().is_some_and(named))),
    "{report}"
  );
}

#[test]
fn an_audit_names_the_first_reply_whose_request_renders_otherwise_than_its_model_read_it() {
  let yard = Yard::new("audit-request");
  yard.words(&["await bash('echo first')", "await bash('echo second')", COUNT]);
  // The message names an image that stands beside the record, which the copy of the audit lacks.
  let image = b"\x89PNG\r\n\x1a\nan image";
  let gallery = PathBuf::from(format!("{}.images", yard.record().display()));
  fs::create_dir_all(&gallery).expect("the directory of the images");
  let name = format!("{}.png", sha256(image));
  fs::write(gallery.join(&name), image).expect("the image");
  let asks = format!("count the lines of ![shot](furb-image://{name}) here");
  assert_eq!(printed(yard.kept(&["prompt", &asks, "--shape", "int"]), ""), "3\n");
  let held = fs::read_to_string(yard.record()).expect("the record");
  let replies = taken(&held);
  assert_eq!(replies.len(), 3, "{replies:?}");
  // An answer holds its word, which the life runs, and then its blocks, which only the later
  // requests of the chain read.
  let done = format!(r#"[["done","{}""#, replies[0]);
  let answer = held.lines().find(|line| line.starts_with(&done)).expect("the first answer");
  let (word, blocks) = answer.rsplit_once("echo first").expect("the blocks of the answer");
  assert!(word.contains("echo first"), "the answer holds its word before its blocks: {answer}");
  let changed = held.replacen(answer, &format!("{word}echo other{blocks}"), 1);
  let report = audited(&yard, &changed);
  let wrong = report["wrong"].as_array().expect("what does not agree");
  let named = format!("the request of {} on chain1 renders otherwise: ", replies[1]);
  assert!(
    wrong.len() == 1 && wrong[0].as_str().is_some_and(|one| one.starts_with(&named)),
    "the audit names {}: {wrong:?}",
    replies[1]
  );
  let report = audited(&yard, &held);
  assert_eq!((report["agrees"].clone(), report["wrong"].clone()), (json!(true), json!([])));
  assert_eq!((report["requests"].clone(), report["lost"].clone()), (json!(3), json!([])));
}

#[test]
fn an_audit_finds_that_the_first_request_after_a_crossing_starts_with_the_one_before_it() {
  let yard = Yard::new("audit-crossing");
  yard.words(&["await bash('echo first')", COUNT, COUNT]);
  let prompt = || yard.kept(&["prompt", "count the lines", "--shape", "int"]);
  assert_eq!(printed(prompt(), ""), "3\n");
  let held = fs::read_to_string(yard.record()).expect("the record");
  let other = on_engine(&held, |engine| format!("{engine}# Another engine.\n"));
  fs::write(yard.record(), other).expect("the record of another engine");
  fs::remove_file(yard.record().with_extension("jsonl.image")).expect("the image of this build");
  assert_eq!(printed(prompt(), ""), "3\n");
  let held = fs::read_to_string(yard.record()).expect("the record");
  assert_eq!(taken(&held).len(), 3);
  let report = audited(&yard, &held);
  assert_eq!((report["agrees"].clone(), report["crossings"].clone()), (json!(true), json!(1)));
  assert_eq!((report["requests"].clone(), report["lost"].clone()), (json!(3), json!([])));
}

#[test]
fn a_chain_reads_the_engine_that_it_read_first_after_each_open_and_each_crossing() {
  let yard = Yard::new("audit-image");
  yard.words(&[COUNT, COUNT, COUNT]);
  let prompt = |message: &str| {
    let asked = yard.kept(&["prompt", message, "--shape", "int"]);
    assert_eq!(printed(asked, ""), "3\n");
  };
  // The last segment runs another engine, which holds one line more, and the image of this build
  // goes, so the next open crosses.
  let moved = |line: &str| {
    let held = fs::read_to_string(yard.record()).expect("the record");
    let (before, last) = held.split_at(held.rfind(r#"[["made","#).expect("a fact made"));
    let last = on_engine(last, |engine| format!("{engine}{line}\n"));
    fs::write(yard.record(), format!("{before}{last}")).expect("the record of another engine");
    fs::remove_file(yard.record().with_extension("jsonl.image")).expect("the image of this build");
  };
  assert_eq!(printed(yard.kept(&["run", "k = 1"]), ""), "None\n");
  moved("first_engine = True");
  prompt("count the lines");
  // This life opens from the image of the one that crossed.
  prompt("count the lines again");
  // No chain reads a comment of the engine, so the tell of the first crossing stays as it was.
  moved("# Another engine.");
  prompt("count the lines once more");
  let report = audited(&yard, &fs::read_to_string(yard.record()).expect("the record"));
  assert_eq!((report["agrees"].clone(), report["wrong"].clone()), (json!(true), json!([])));
  assert_eq!((report["crossings"].clone(), report["requests"].clone()), (json!(2), json!(3)));
  assert_eq!(report["lost"], json!([]), "each request starts with the one before it");
}

#[test]
fn an_audit_names_each_reply_whose_request_does_not_start_with_the_one_before_it() {
  let yard = Yard::new("audit-lost");
  yard.words(&["await bash('echo first')", COUNT]);
  assert_eq!(printed(yard.kept(&["prompt", "count the lines", "--shape", "int"]), ""), "3\n");
  let held = fs::read_to_string(yard.record()).expect("the record");
  // This engine joins the tells of each earlier turn otherwise as the chain grows, so no request
  // starts with the one before it.
  let grows = r#"("\n\n" + "\n" * len(transcript(on))).join(sent)"#;
  let other = on_engine(&held, |engine| engine.replace(r#""\n\n".join(sent)"#, grows));
  assert_ne!(other, on_engine(&held, str::to_owned), "the engine changes");
  let report = audited(&yard, &other);
  assert_eq!(report["lost"], json!(taken(&held)[1..]), "{report}");
}
