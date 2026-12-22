//! One life of the real engine, driven by the crate from end to end, on ears alone.
//!
//! What the engine does is the suite's to prove, on both engines. What this proves is the crate: an
//! engine boots on the ears of the World that the crate writes, and on a provider that the test
//! writes as a coroutine, as a host does. The files read and write, a command runs on this machine
//! and speaks as it writes, a wait ends at its due, a function of the host is called back, a fault
//! crosses as itself, and the record the store kept opens a second life. The bound of a turn stands
//! beside the engine, in `src/engine.test.rs`.
#![expect(clippy::string_slice, reason = "a panic is how a test fails")]
#![expect(clippy::panic_in_result_fn, reason = "a panic is how a test fails")]
#![expect(clippy::disallowed_methods, reason = "a test blocks on its runtime and fails by a panic")]

#[path = "../common/lived.rs"]
mod lived;

use lived::{Lived, done, on, paused, provider, said};

/// The provider of a life of the suite takes each word under the bound of a turn of the engine.
fn answered(_nth: usize) {}

/// A path as a model reads it: `~` for the home of the user, where the path stands under it, as on
/// a runner of Windows, whose temporary folder does.
fn tilded(path: &Path) -> String {
  match env::home_dir().and_then(|home| path.strip_prefix(home).ok().map(Path::to_owned)) {
    Some(rest) => format!("~{}{}", path::MAIN_SEPARATOR, rest.display()),
    None => path.display().to_string(),
  }
}

use std::{
  collections::VecDeque,
  fs,
  sync::{
    Arc,
    mpsc::{self, Receiver, Sender},
  },
  task::{Wake, Waker},
  thread,
  time::{Duration, Instant},
};

use futures::{FutureExt, future::lazy, stream};
use rig_core::{
  completion::Usage,
  streaming::StreamFinal,
  test_utils::{MockCompletionModel, MockStreamEvent},
};
#[cfg(unix)]
use rustix::{
  io::Errno,
  process::{Pid, test_kill_process},
};

use furb::skill::Places;
use furb::{
  Act, Ear, Engine, Exit, Fact, Fault, Hands, Object, Text,
  ear::{Co, Next, ear, hear, hearing, lasting, say},
  engine::CRASHES,
  verbs, world,
};

use crate::{
  drive::{block_on, waker},
  yard::Yard,
};
use furb::{value::ObjectRef, wire};
use std::{
  collections::HashSet,
  env, future,
  path::{self, Path},
  process,
  process::Command,
  sync::atomic::{AtomicUsize, Ordering},
};

#[test]
fn the_files_serve_a_read_and_a_write_of_the_real_engine() {
  let mut lived = Lived::new("reads", &[], true).unwrap();
  let root = lived.root();
  let got =
    lived.engine.write(&Text::new("a.txt", "one\ntwo\n"), verbs::Write { on: on(&root) }).unwrap();
  assert_eq!(got, Text::new(tilded(&lived.at.join("a.txt")), "one\ntwo\n"));
  let got =
    lived.engine.read("a.txt", verbs::Read { on: on(&root), ..Default::default() }).unwrap();
  assert_eq!(got.content, "one\ntwo\n");
  let no =
    lived.engine.read("none.txt", verbs::Read { on: on(&root), ..Default::default() }).unwrap_err();
  assert_eq!(no.name, "Refused");
  assert!(no.message().contains("There is no file at"), "{no}");
  // A byte order mark is a character of the text, which a read keeps and a write writes again.
  fs::write(lived.at.join("table.csv"), "\u{feff}name,value\n").unwrap();
  let got =
    lived.engine.read("table.csv", verbs::Read { on: on(&root), ..Default::default() }).unwrap();
  assert_eq!(got.content, "\u{feff}name,value\n");
  let changed = Text::new("table.csv", got.content.replace("value", "amount"));
  lived.engine.write(&changed, verbs::Write { on: on(&root) }).unwrap();
  assert_eq!(fs::read(lived.at.join("table.csv")).unwrap()[..3], [0xef, 0xbb, 0xbf]);
}

#[test]
fn a_command_runs_on_this_machine_and_speaks_its_exit_from_its_own_thread() {
  let mut lived = Lived::new("commands", &[], true).unwrap();
  let apart = lived.engine.span(-250, -1).unwrap();
  let with = verbs::Bash { show_err: Some(apart), on: on(&lived.root()), ..Default::default() };
  let exit: Exit = block_on(lived.engine.bash("echo hi; echo no >&2", with).unwrap()).unwrap();
  assert_eq!(exit.code, Some(0));
  assert_eq!(exit.stdout.content, "hi\n");
  assert_eq!(exit.stderr.content, "no\n");
  // A command that the engine merges says its stderr in its stdout.
  let with = verbs::Bash { on: on(&lived.root()), ..Default::default() };
  let exit: Exit = block_on(lived.engine.bash("echo hi; echo no >&2", with).unwrap()).unwrap();
  assert_eq!((exit.stdout.content.as_str(), exit.stderr.content.as_str()), ("hi\nno\n", ""));
}

#[test]
fn a_command_whose_stdin_is_neither_a_text_nor_none_has_a_stdin_that_is_empty_and_closed() {
  let mut lived = Lived::new("flag", &[], true).unwrap();
  let root = lived.root();
  // The flag of a record made before the stdin was a text, False or True.
  for flag in [false, true] {
    let kwargs = vec![
      ("stdin", Object::bool(flag)),
      ("timeout", Object::float(5.0)),
      ("on", Object::string(&root)),
    ];
    let id = lived.engine.verb("bash", &[Object::string("cat; echo end")], kwargs).unwrap();
    let id = id.as_ref().as_str().expect("the name of the command").to_owned();
    let exit =
      Exit::of(lived.settled(&id).unwrap().as_ref()).expect("the command came to its exit");
    assert_eq!((exit.code, exit.stdout.content.as_str()), (Some(0), "end\n"), "the flag {flag}");
  }
}

#[test]
fn the_world_writes_the_stderr_of_a_merged_command_into_its_stdout() {
  let mut lived = Lived::new("merged", &[], true).unwrap();
  let root = lived.root();
  let with = verbs::Bash { on: on(&root), ..Default::default() };
  let act = lived.engine.bash("printf a; printf b >&2; printf c", with).unwrap();
  let id = act.id().to_owned();
  let exit: Exit = block_on(act).unwrap();
  assert_eq!((exit.stdout.content.as_str(), exit.stderr.content.as_str()), ("abc", ""));
  let facts =
    lived.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let outs: Vec<(String, String)> = facts
    .iter()
    .filter(|one| one.kind() == "out" && one.about() == id)
    .map(|one| {
      let word =
        |at| one.word(at).and_then(|it| it.as_str().map(str::to_owned)).unwrap_or_default();
      (word(0), word(1))
    })
    .collect();
  // The parts of a stream come as the pipe gives them, so the test joins them.
  assert!(outs.iter().all(|(_, stream)| stream == "stdout"), "no out of the stderr: {outs:?}");
  assert_eq!(outs.iter().map(|(text, _)| text.as_str()).collect::<String>(), "abc");
  let door = || verbs::Read { on: on(&root), ..Default::default() };
  assert_eq!(lived.engine.read(&format!("{id}/stdout"), door()).unwrap().content, "abc");
  assert_eq!(lived.engine.read(&format!("{id}/stderr"), door()).unwrap().content, "");
}

#[test]
fn a_command_that_writes_more_than_its_cap_keeps_its_first_and_its_last_bytes_and_marks_the_cut() {
  let mut lived = Lived::new("cap", &[], true).unwrap();
  let root = lived.root();
  let with = verbs::Bash { timeout: Some(120.0), on: on(&root), ..Default::default() };
  let act = lived.engine.bash("seq -f %.0f 1 12000000", with).unwrap();
  let id = act.id().to_owned();
  let exit: Exit = block_on(act).unwrap();
  let text = exit.stdout.content;
  assert_eq!(exit.code, Some(0));
  assert!(text.len() < 9 << 20, "the exit holds {} bytes", text.len());
  assert!(text.starts_with("1\n2\n3\n"), "{:?}", &text[..20]);
  assert!(text.ends_with("\n11999999\n12000000\n"));
  assert!(text.contains("bytes cut ..."));
  let facts =
    lived.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let said: usize = facts
    .iter()
    .filter(|one| one.kind() == "out" && one.about() == id)
    .map(|one| one.word(0).and_then(|it| it.as_str().map(str::len)).unwrap_or_default())
    .sum();
  assert!(said < 5 << 20, "the record holds {said} bytes of out");
  let door = verbs::Read { on: on(&root), ..Default::default() };
  let read = lived.engine.read(&format!("{id}/stdout"), door).unwrap();
  assert!(read.content.len() < 9 << 20, "a read gives {} bytes", read.content.len());
}

/// The text of each out of a command, in order.
fn outs(lived: &mut Lived, root: &str, id: &str) -> Vec<String> {
  let facts =
    lived.engine.transcript(verbs::Transcript { on: on(root), of: None, at: None }).unwrap();
  let text = |one: &Fact| one.word(0).and_then(|it| it.as_str().map(str::to_owned));
  facts.iter().filter(|one| one.kind() == "out" && one.about() == id).filter_map(text).collect()
}

/// The line that a stream says once it passes its head of 4 MiB.
const OVER: &str = "\n[output over 4194304 bytes: the exit keeps its first and its last bytes]\n";

#[test]
fn a_stream_past_its_caps_keeps_its_head_and_its_tail_whole_and_counts_the_cut() {
  let mut lived = Lived::new("whole", &[], true).unwrap();
  let root = lived.root();
  let with = verbs::Bash { timeout: Some(120.0), on: on(&root), ..Default::default() };
  // A head and a tail of 4 MiB each end in the middle of an é, which neither keeps.
  let line = "printf a; yes é | head -n 5000000 | tr -d '\\n'; printf b";
  let act = lived.engine.bash(line, with).unwrap();
  let id = act.id().to_owned();
  let exit: Exit = block_on(act).unwrap();
  let (head, tail) = (format!("a{}", "é".repeat(2_097_151)), format!("{}b", "é".repeat(2_097_151)));
  let cut = 10_000_002 - head.len() - tail.len();
  assert_eq!(exit.stdout.content, format!("{head}\n[... {cut} bytes cut ...]\n{tail}"));
  assert_eq!(outs(&mut lived, &root, &id).concat(), format!("{head}{OVER}"));
}

#[test]
fn a_stream_past_its_head_and_within_both_caps_is_kept_whole_in_its_exit() {
  let mut lived = Lived::new("within", &[], true).unwrap();
  let root = lived.root();
  let with = verbs::Bash { timeout: Some(120.0), on: on(&root), ..Default::default() };
  let act = lived.engine.bash("yes é | head -n 3000000 | tr -d '\\n'", with).unwrap();
  let id = act.id().to_owned();
  let exit: Exit = block_on(act).unwrap();
  assert_eq!(exit.stdout.content, "é".repeat(3_000_000));
  assert_eq!(outs(&mut lived, &root, &id).concat(), format!("{}{OVER}", "é".repeat(2_097_152)));
}

#[test]
fn a_command_that_writes_a_line_at_a_time_says_what_comes_within_a_tenth_of_a_second_as_one_fact() {
  let mut lived = Lived::new("gathers", &[], true).unwrap();
  let root = lived.root();
  let line = "i=1; while [ $i -le 50 ]; do echo line$i; sleep 0.001; i=$((i+1)); done";
  let act = lived.engine.bash(line, verbs::Bash { on: on(&root), ..Default::default() }).unwrap();
  let id = act.id().to_owned();
  let began = Instant::now();
  let exit: Exit = block_on(act).unwrap();
  // The command wrote for no longer than this, so it said at most one fact for each tenth of it,
  // whatever the load of the machine.
  let tenths = began.elapsed().as_millis() / 100 + 1;
  let lines = (1..=50).fold(String::new(), |all, n| format!("{all}line{n}\n"));
  assert_eq!(exit.stdout.content, lines);
  let outs = outs(&mut lived, &root, &id);
  assert!(outs.len() as u128 <= tenths, "{} facts in {tenths} tenths", outs.len());
  assert_eq!(outs.concat(), lines, "the facts say each line once, in order");
}

#[test]
fn a_stream_is_read_whole_in_utf8_and_a_character_cut_at_a_read_waits_for_the_next() {
  let mut lived = Lived::new("utf8", &[], true).unwrap();
  let root = lived.root();
  // A heart split by a pause across two reads, a byte that no utf-8 holds, and a heart cut at the
  // end of the stream.
  let line = "printf 'a\\342\\231'; sleep 0.2; printf '\\245 x\\377y \\342\\231'";
  let act = lived.engine.bash(line, verbs::Bash { on: on(&root), ..Default::default() }).unwrap();
  let id = act.id().to_owned();
  let exit: Exit = block_on(act).unwrap();
  assert_eq!(exit.stdout.content, "a\u{2665} x\u{fffd}y \u{fffd}");
  let outs = outs(&mut lived, &root, &id);
  assert_eq!(outs.first().map(String::as_str), Some("a"), "the cut heart waits for the next read");
  assert_eq!(outs.concat(), exit.stdout.content);
}

#[test]
#[cfg(unix)]
fn the_processes_that_a_cancelled_command_started_end_with_it() {
  let mut lived = Lived::new("group", &[], true).unwrap();
  let root = lived.root();
  let with = verbs::Bash { on: on(&root), ..Default::default() };
  let id = lived.engine.bash("sleep 60 & echo $!; wait", with).unwrap().id().to_owned();
  let door = || verbs::Read { on: on(&root), ..Default::default() };
  let waker = waker();
  let said = loop {
    let said = lived.engine.read(&format!("{id}/stdout"), door()).unwrap().content;
    if said.ends_with('\n') {
      break said;
    }
    lived.engine.pump(&waker).unwrap();
    thread::park_timeout(Duration::from_millis(20));
  };
  let pid = Pid::from_raw(said.trim().parse().unwrap()).unwrap();
  assert_eq!(test_kill_process(pid), Ok(()), "the process that the command started runs");
  lived.engine.cancel(&id, verbs::Cancel::default()).unwrap();
  let ended = (0..500).any(|_| {
    lived.engine.pump(&waker).unwrap();
    thread::park_timeout(Duration::from_millis(20));
    test_kill_process(pid) == Err(Errno::SRCH)
  });
  assert!(ended, "the process that the command started outlives it");
}

#[test]
fn a_text_fed_to_a_command_that_reads_no_more_is_refused_and_its_close_is_not() {
  let mut lived = Lived::new("unread", &[], true).unwrap();
  let root = lived.root();
  let line = "exec 0<&-; printf closed; exec sleep 30";
  let with = verbs::Bash { stdin: Some(None), on: on(&root), ..Default::default() };
  let id = lived.engine.bash(line, with).unwrap().id().to_owned();
  let door = || verbs::Read { on: on(&root), ..Default::default() };
  let waker = waker();
  while lived.engine.read(&format!("{id}/stdout"), door()).unwrap().content != "closed" {
    lived.engine.pump(&waker).unwrap();
    thread::park_timeout(Duration::from_millis(20));
  }
  // The first text finds the stdin closed as it is written, so a later one is refused.
  let fed = |lived: &mut Lived, text: &str| {
    lived.engine.write(&Text::new(format!("{id}/stdin"), text), verbs::Write { on: on(&root) })
  };
  let refused = (0..500)
    .find_map(|_| {
      let got = fed(&mut lived, "x\n").err();
      lived.engine.pump(&waker).unwrap();
      thread::park_timeout(Duration::from_millis(10));
      got
    })
    .expect("a text is refused");
  assert_eq!(refused.message(), "the command reads no more");
  assert!(fed(&mut lived, "").is_ok(), "a close is not refused");
}

#[test]
fn a_command_is_fed_what_the_operator_writes_into_its_stdin() {
  let mut lived = Lived::new("feeds", &[], true).unwrap();
  let root = lived.root();
  let act = lived
    .engine
    .bash("cat", verbs::Bash { stdin: Some(None), on: on(&root), ..Default::default() })
    .unwrap();
  let id = act.id().to_owned();
  let stdin = Text::new(format!("{id}/stdin"), "fed\n");
  lived.engine.write(&stdin, verbs::Write { on: on(&root) }).unwrap();
  lived
    .engine
    .write(&Text::new(format!("{id}/stdin"), ""), verbs::Write { on: on(&root) })
    .unwrap();
  let exit = Exit::of(lived.settled(&id).unwrap().as_ref()).expect("the command came to its exit");
  assert_eq!(exit.stdout.content, "fed\n");
}

#[test]
fn a_command_is_fed_a_stdin_of_text_whole_at_its_start_and_then_its_stdin_closes() {
  let mut lived = Lived::new("given", &[], true).unwrap();
  let with = verbs::Bash {
    stdin: Some(Some("one\ntwo\n".to_owned())),
    on: on(&lived.root()),
    ..Default::default()
  };
  // cat ends only at the end of its stdin, so the end of the command says that the stdin closed.
  let exit: Exit = block_on(lived.engine.bash("cat; echo end", with).unwrap()).unwrap();
  assert_eq!((exit.code, exit.stdout.content.as_str()), (Some(0), "one\ntwo\nend\n"));
}

#[test]
fn a_timeout_or_a_wait_past_the_longest_timer_runs_its_full_time() {
  let mut lived = Lived::new("long", &[], true).unwrap();
  let root = lived.root();
  let wait = lived
    .engine
    .wait(&[root.as_str()], verbs::Wait { seconds: Some(1e300), on: on(&root) })
    .unwrap();
  let wait = wait.id().to_owned();
  let with = verbs::Bash { timeout: Some(1e300), on: on(&root), ..Default::default() };
  let exit: Exit = block_on(lived.engine.bash("echo finished", with).unwrap()).unwrap();
  assert_eq!((exit.code, exit.stdout.content.as_str()), (Some(0), "finished\n"));
  assert!(lived.engine.outcome(&wait).unwrap().is_none(), "the wait runs on");
}

#[test]
fn a_command_runs_where_a_request_for_an_editor_or_a_terminal_fails_at_once() {
  let mut lived = Lived::new("unasked", &[], true).unwrap();
  let root = lived.root();
  let with = verbs::Bash { timeout: Some(30.0), on: on(&root), ..Default::default() };
  let line = r#"printf '%s %s %s %s' "$GIT_EDITOR" "$VISUAL" "$EDITOR" "$GIT_TERMINAL_PROMPT""#;
  let exit: Exit = block_on(lived.engine.bash(line, with).unwrap()).unwrap();
  assert_eq!(exit.stdout.content, "false false false 0");
  // A commit with no message opens the editor, which is `false` here: the commit fails at once.
  let with = verbs::Bash { timeout: Some(30.0), on: on(&root), ..Default::default() };
  // A hook of git hands its own index to each command that it runs, which the repository of the
  // test must not use.
  let line = "unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_PREFIX; cd \"$TMPDIR\" && rm -rf unasked && git init -q unasked && cd unasked && echo a > a \
              && git add a && git -c user.name=t -c user.email=t@t commit";
  let begun = Instant::now();
  let exit: Exit = block_on(lived.engine.bash(line, with).unwrap()).unwrap();
  assert!(matches!(exit.code, Some(code) if code != 0), "{exit:?}");
  assert!(begun.elapsed() < Duration::from_secs(25), "the commit waited for an editor");
  assert!(exit.stdout.content.to_lowercase().contains("editor"), "{}", exit.stdout.content);
}

#[test]
#[cfg(unix)]
fn a_timeout_ends_the_command_though_a_process_of_it_left_its_group_holding_the_stream() {
  // A process in a session of its own is in no group that the World ends, and it holds the stdout
  // of the command for LONG seconds, so an exit before LONG has passed proves that the timeout
  // ended the act, not the stream.
  const LONG: u64 = 60;
  let mut lived = Lived::new("escaped", &[], true).unwrap();
  let with = verbs::Bash { timeout: Some(0.3), on: on(&lived.root()), ..Default::default() };
  let line = format!("perl -e 'use POSIX; POSIX::setsid(); sleep {LONG}' & echo $!; sleep {LONG}");
  let begun = Instant::now();
  let exit: Exit = block_on(lived.engine.bash(&line, with).unwrap()).unwrap();
  let took = begun.elapsed();
  let pid = exit.stdout.content.lines().next().unwrap_or_default().to_owned();
  Command::new("kill").arg(&pid).status().unwrap();
  assert_eq!(exit.code, None);
  assert!(took < Duration::from_secs(LONG / 2), "the act outlived its timeout, for {took:?}");
}

#[test]
fn a_command_that_outlives_its_timeout_ends_with_no_code() {
  // Each process of the command sleeps for LONG, and the one in the background holds the stdout of
  // the command, which the World reads to its end before it says the exit. So an exit before LONG
  // has passed proves that the World ended every process at the timeout, and the bound holds under
  // any load that delays the test by less than LONG.
  const LONG: u64 = 120;
  let mut lived = Lived::new("late", &[], true).unwrap();
  let with = verbs::Bash { timeout: Some(0.2), on: on(&lived.root()), ..Default::default() };
  let begun = Instant::now();
  let exit: Exit =
    block_on(lived.engine.bash(&format!("sleep {LONG} & sleep {LONG}"), with).unwrap()).unwrap();
  assert_eq!(exit.code, None);
  let took = begun.elapsed();
  assert!(
    took < Duration::from_secs(LONG),
    "a process of the command outlived its timeout, for {took:?}"
  );
}

#[test]
fn a_command_ends_once_its_shell_exited_and_a_drain_passed_though_a_process_of_it_holds_a_stream() {
  // The shell exits at once, and the process in the background holds the stdout for LONG seconds,
  // so an exit before LONG has passed proves that the World did not wait for that process.
  const LONG: u64 = 20;
  let mut lived = Lived::new("behind", &[], true).unwrap();
  let with = verbs::Bash { timeout: Some(600.0), on: on(&lived.root()), ..Default::default() };
  let begun = Instant::now();
  let line = format!("echo before; sleep {LONG} & echo $!");
  let exit: Exit = block_on(lived.engine.bash(&line, with).unwrap()).unwrap();
  let took = begun.elapsed();
  let pid = exit.stdout.content.lines().last().unwrap_or_default().to_owned();
  Command::new("kill").arg(&pid).status().unwrap();
  assert_eq!(exit.code, Some(0));
  assert!(
    exit.stdout.content.starts_with("before\n"),
    "the stdout holds what was read: {:?}",
    exit.stdout.content
  );
  assert!(
    took < Duration::from_secs(LONG / 2),
    "the command waited for a process of it that holds a stream, for {took:?}"
  );
}

#[cfg(unix)]
#[test]
fn a_command_ends_though_a_process_that_left_its_group_holds_its_streams() {
  // The child leaves the group of the command and holds its streams for LONG, as the master of an
  // ssh does, so an exit before LONG has passed proves that the World did not wait for the streams.
  const LONG: u64 = 120;
  let mut lived = Lived::new("left", &[], true).unwrap();
  let with = verbs::Bash { timeout: Some(600.0), on: on(&lived.root()), ..Default::default() };
  let begun = Instant::now();
  let line = format!("perl -e 'use POSIX; setsid(); sleep {LONG}' & echo $!");
  let exit: Exit = block_on(lived.engine.bash(&line, with).unwrap()).unwrap();
  let took = begun.elapsed();
  let pid = exit.stdout.content.trim().to_owned();
  Command::new("kill").arg(&pid).status().unwrap();
  assert_eq!(exit.code, Some(0));
  assert!(pid.parse::<u32>().is_ok(), "the stdout says the child: {:?}", exit.stdout.content);
  assert!(
    took < Duration::from_secs(LONG),
    "the command waited for a child that left its group, for {took:?}"
  );
}

#[test]
fn a_cd_comes_to_the_directory_that_stands_there_and_a_cd_where_none_stands_is_refused() {
  let mut lived = Lived::new("moved", &[], true).unwrap();
  let root = lived.root();
  let into = lived.at.join("into");
  fs::create_dir_all(&into).expect("a directory of the test");
  let shown = tilded(&into);
  let into = into.display().to_string();
  assert_eq!(lived.engine.cd(&into, verbs::Cd { on: on(&root) }).unwrap(), shown);
  let no = lived.engine.cd("nowhere", verbs::Cd { on: on(&root) }).unwrap_err();
  assert_eq!(no.name, "Refused");
  assert!(no.message().contains("There is no directory at"), "{no}");
  assert_eq!(lived.engine.cwd(verbs::Cwd { on: on(&root) }).unwrap(), shown);
}

#[test]
fn a_command_that_does_not_start_is_closed_with_why_and_the_chain_is_told() {
  let mut lived = Lived::new("unstarted", &[], true).unwrap();
  let root = lived.root();
  let gone = lived.at.join("gone");
  fs::create_dir_all(&gone).expect("a directory of the test");
  lived.engine.cd(&gone.display().to_string(), verbs::Cd { on: on(&root) }).unwrap();
  fs::remove_dir(&gone).expect("the directory goes");
  let with = verbs::Bash { on: on(&root), ..Default::default() };
  let no = block_on(lived.engine.bash("echo hi", with).unwrap()).unwrap_err();
  assert_eq!(no.name, "Refused");
  assert!(no.message().contains("\"echo hi\" did not start"), "{no}");
  let told = lived.engine.turns(verbs::Turns { on: on(&root) }).unwrap();
  let told = told.iter().map(|one| one.as_ref().py_repr()).collect::<Vec<_>>().join("\n");
  assert!(told.contains("#bash1 closed"), "{told}");
}

#[test]
fn the_world_ends_a_command_at_a_cancel_of_its_prompt_and_never_at_a_close_of_it() {
  let words = ["await bash('sleep 5')", "c = bash('sleep 0.2; echo late')\nawait c\nclose(1)"];
  let mut lived = Lived::new("controls", &words, true).unwrap();
  let root = lived.root();
  let cancelled = lived
    .engine
    .prompt(Object::string("int"), verbs::Prompt { on: on(&root), ..Default::default() })
    .unwrap()
    .id()
    .to_owned();
  while lived.engine.get("bash1").unwrap().is_none() {
    thread::sleep(Duration::from_millis(5));
    drop(lived.engine.peek("bash1", verbs::Peek::default()));
  }
  lived.engine.cancel(&cancelled, verbs::Cancel::default()).unwrap();
  assert_eq!(lived.settled("bash1").unwrap_err().name, "CancelledError");
  let got = block_on(
    lived
      .engine
      .prompt(Object::string("int"), verbs::Prompt { on: on(&root), ..Default::default() })
      .unwrap(),
  )
  .unwrap();
  assert_eq!(got.as_ref().as_int(), Some(1));
  let exit =
    Exit::of(lived.settled("bash2").unwrap().as_ref()).expect("the command came to its exit");
  assert_eq!((exit.code, exit.stdout.content.as_str()), (Some(0), "late\n"));
  let dones =
    lived.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let dones = dones.iter().filter(|one| one.kind() == "done" && one.about() == "bash1").count();
  assert_eq!(dones, 1, "the World said no second done of the command a control ended");
}

#[cfg(unix)]
#[test]
fn a_cancel_of_a_command_ends_the_process_that_it_started_and_not_only_its_shell() {
  let pid = env::temp_dir().join(format!("furb-cancel-{}.pid", process::id()));
  drop(fs::remove_file(&pid));
  let word = format!("await bash('sleep 30 & echo $! > {}; wait')", pid.display());
  let mut lived = Lived::new("slay", &[word.as_str()], true).unwrap();
  let root = lived.root();
  let cancelled = lived
    .engine
    .prompt(Object::string("int"), verbs::Prompt { on: on(&root), ..Default::default() })
    .unwrap()
    .id()
    .to_owned();
  let started = Instant::now();
  while fs::read_to_string(&pid).map_or(true, |text| text.trim().is_empty()) {
    assert!(started.elapsed() < Duration::from_secs(20), "the command never started its process");
    thread::sleep(Duration::from_millis(10));
    // A command starts in a work of its ear, which goes on while the life is driven.
    lived.engine.pump(Waker::noop()).unwrap();
  }
  let sleeper = fs::read_to_string(&pid).unwrap().trim().to_owned();
  lived.engine.cancel(&cancelled, verbs::Cancel::default()).unwrap();
  assert_eq!(lived.settled("bash1").unwrap_err().name, "CancelledError");
  let alive = || Command::new("kill").args(["-0", &sleeper]).output().unwrap().status.success();
  let waited = Instant::now();
  while alive() && waited.elapsed() < Duration::from_secs(10) {
    thread::sleep(Duration::from_millis(20));
  }
  drop(fs::remove_file(&pid));
  assert!(!alive(), "the process {sleeper} of the cancelled command still runs");
}

#[test]
fn a_wait_is_done_when_its_time_is_up_and_it_says_when_it_is_due() {
  let mut lived = Lived::new("waits", &[], true).unwrap();
  let root = lived.root();
  let act =
    lived.engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(0.1), on: on(&root) }).unwrap();
  let id = act.id().to_owned();
  block_on(act).unwrap();
  let facts =
    lived.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let kinds: Vec<(String, String)> = facts
    .iter()
    .filter(|one| one.about() == id)
    .map(|one| (one.kind().to_owned(), one.by().to_owned()))
    .collect();
  let expected = [("wait", "operator"), ("started", "time"), ("due", "time"), ("done", "time")];
  assert_eq!(kinds, expected.map(|(a, b)| (a.to_owned(), b.to_owned())));
}

#[test]
fn a_wait_for_an_act_is_done_with_its_name_when_it_ends_first_and_the_time_ear_stops_its_timer() {
  let mut lived = Lived::new("first", &[], true).unwrap();
  let root = lived.root();
  // The first command of a process waits for the PATH of the login shell of the user, which can
  // take longer than the wait: a command before it pays that, so the command below ends first.
  let with = verbs::Bash { on: on(&root), ..Default::default() };
  block_on(lived.engine.bash("true", with.clone()).unwrap()).unwrap();
  let command = lived.engine.bash("sleep 0.1", with).unwrap().id().to_owned();
  let act =
    lived.engine.wait(&[&command], verbs::Wait { seconds: Some(0.5), on: on(&root) }).unwrap();
  let id = act.id().to_owned();
  assert_eq!(
    block_on(act).unwrap(),
    Some(command.clone()),
    "the wait is done with the name of its act"
  );
  let later =
    lived.engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(0.8), on: on(&root) }).unwrap();
  block_on(later).unwrap();
  let facts =
    lived.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let dones: Vec<String> = facts
    .iter()
    .filter(|one| one.kind() == "done" && one.about() == id)
    .map(|one| one.by().to_owned())
    .collect();
  assert_eq!(dones, [id], "the ear of the wait said it done, and the time ear stopped its timer");
}

#[test]
fn a_wait_that_a_wake_starts_again_in_a_later_life_ends_when_it_was_due() {
  let (root, _yard) = {
    let mut first = Lived::new("due", &[], true).unwrap();
    let root = first.root();
    let act = first
      .engine
      .wait(&[root.as_str()], verbs::Wait { seconds: Some(0.4), on: on(&root) })
      .unwrap();
    assert_eq!(act.id(), "wait1");
    (root, first.end())
  };
  let mut second = Lived::new("due", &[], false).unwrap();
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  let due =
    second.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let due = due
    .iter()
    .find(|one| one.kind() == "due")
    .and_then(|one| one.word(0).and_then(|one| one.as_float()));
  assert!(due.is_some(), "the record said the due again");
  second.engine.wake(&root).unwrap();
  assert_eq!(second.settled("wait1").unwrap().as_ref().type_name(), "NoneType");
  let facts =
    second.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  assert_eq!(
    facts.iter().filter(|one| one.kind() == "due").count(),
    1,
    "the time ear said no second due"
  );
}

#[test]
fn a_function_of_the_host_is_called_back_by_the_sandbox_with_what_the_word_gave_it() {
  let mut lived = Lived::new("callables", &[], true).unwrap();
  let (tell, seen) = mpsc::channel();
  let mut hands = Hands::default();
  let show = hands.callable(move |args| {
    let lines = args.first().and_then(|one| one.as_ref().items()).map_or(0, |lines| lines.len());
    tell.send(lines).unwrap();
    Ok(Object::list([Object::int(2)]))
  });
  lived.engine.hand(hands);
  let got = lived.engine.word("show(['one', 'two', 'three'])", vec![("show", show)]).unwrap();
  assert_eq!(seen.try_iter().collect::<Vec<_>>(), [3], "the function was given the lines");
  assert_eq!(got.py_repr(), "[2]", "the word got what the function gave");
  let mut hands = Hands::default();
  let bad = hands.callable(|_| Err(Fault::refused("not lines")));
  lived.engine.hand(hands);
  let no = lived.engine.word("show(1)", vec![("show", bad)]);
  assert_eq!(
    no.unwrap_err().name,
    "RuntimeError",
    "what the function raised is raised in the word"
  );
}

#[test]
fn a_command_an_earlier_life_did_not_end_runs_no_more_and_ends_as_interrupted_at_the_wake_with_what_it_said()
 {
  let line = "printf x >> count; printf ready; exec sleep 30";
  let (id, at) = {
    let mut first = Lived::new("cut", &[], true).unwrap();
    let root = first.root();
    let with = verbs::Bash { stdin: Some(None), on: on(&root), ..Default::default() };
    let id = first.engine.bash(line, with).unwrap().id().to_owned();
    let door = || verbs::Read { on: on(&root), ..Default::default() };
    let waker = waker();
    while first.engine.read(&format!("{id}/stdout"), door()).unwrap().content != "ready" {
      first.engine.pump(&waker).unwrap();
      thread::park_timeout(Duration::from_millis(20));
    }
    (id, first.end())
  };
  let mut second = Lived::new("cut", &[], false).unwrap();
  let root = second.root();
  let door = || verbs::Read { on: on(&root), ..Default::default() };
  let fed =
    second.engine.write(&Text::new(format!("{id}/stdin"), "a\n"), verbs::Write { on: on(&root) });
  assert_eq!(fed.unwrap_err().name, "Refused", "a command that a crash cut takes no write");
  second.engine.wake(&root).unwrap();
  let why = second.settled(&id).unwrap_err();
  assert_eq!(why.name, "Refused");
  assert_eq!(
    why.message(),
    format!("{id} was interrupted: the life that ran it ended before it did")
  );
  assert_eq!(second.engine.read(&format!("{id}/stdout"), door()).unwrap().content, "ready");
  second.engine.wake(&root).unwrap();
  assert_eq!(fs::read_to_string(at.join("count")).unwrap(), "x", "no life runs it again");
}

#[test]
fn a_wait_that_a_wake_starts_again_says_nothing_after_a_cancel() {
  let _yard = {
    let mut first = Lived::new("hushed", &[], true).unwrap();
    let root = first.root();
    first.engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(0.2), on: on(&root) }).unwrap();
    first.end()
  };
  let mut second = Lived::new("hushed", &[], false).unwrap();
  let root = second.root();
  second.engine.wake(&root).unwrap();
  second.engine.cancel("wait1", verbs::Cancel::default()).unwrap();
  assert_eq!(second.settled("wait1").unwrap_err().name, "CancelledError");
  // A later wait outlives the deadline of the first.
  let later = second
    .engine
    .wait(&[root.as_str()], verbs::Wait { seconds: Some(0.4), on: on(&root) })
    .unwrap();
  block_on(later).unwrap();
  let facts =
    second.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let dones = facts.iter().filter(|one| one.kind() == "done" && one.about() == "wait1");
  assert_eq!(dones.map(|one| one.by().to_owned()).collect::<Vec<_>>(), ["wait1"]);
}

#[test]
fn a_life_syncs_its_store_at_the_end_of_each_run_and_not_after_each_entry() {
  let (writes, ledger) = mpsc::channel();
  let (record, store) = world::keeping(Ledger(writes)).unwrap();
  let at = Yard::new(format!("furb-engine-ledger-{}", process::id()));
  let words = VecDeque::from(["close(1)".to_owned()]);
  let scratch = world::Scratch::own();
  let ears = [
    ("provider", provider(at.to_path_buf(), words, mpsc::channel().0)),
    ("files", world::files(scratch.clone(), Places::under(at.join("config")), None)),
    ("bash", world::bash(scratch, Places::here().home)),
    ("time", world::time()),
    ("store", store),
  ];
  let mut engine = Engine::boot(record, ears).unwrap();
  let root = engine.root().to_owned();
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = engine.prompt(Object::string("int"), with).unwrap();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(1));
  let ledger: Vec<&str> = ledger.try_iter().collect();
  let (keeps, syncs) =
    ["keep", "sync"].map(|one| ledger.iter().filter(|it| **it == one).count()).into();
  assert_eq!(ledger.last(), Some(&"sync"), "the last run synced what it kept: {ledger:?}");
  assert!(syncs < keeps, "{syncs} syncs for {keeps} entries: {ledger:?}");
}

#[test]
fn a_store_on_a_full_disk_loses_no_entry_keeps_none_twice_and_tells_the_operator() {
  let ((fills, filled), (lands, landed), (refusals, denied)) =
    (mpsc::channel(), mpsc::channel(), mpsc::channel());
  let store = Full { disk: Disk { full: true, rooms: filled }, kept: lands, refused: refusals };
  let (record, store) = world::keeping(store).unwrap();
  let at = Yard::new(format!("furb-engine-full-{}", process::id()));
  let words = VecDeque::from(["close(1)".to_owned(), "close(2)".to_owned()]);
  let scratch = world::Scratch::own();
  let ears = [
    ("provider", provider(at.to_path_buf(), words, mpsc::channel().0)),
    ("files", world::files(scratch.clone(), Places::under(at.join("config")), None)),
    ("bash", world::bash(scratch, Places::here().home)),
    ("time", world::time()),
    ("store", store),
  ];
  let mut engine = Engine::boot(record, ears).unwrap();
  let root = engine.root().to_owned();
  let told = |engine: &mut Engine| {
    let facts = engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
    let theirs = facts.iter().filter(|one| one.kind() == "prompt" && one.by() == "store");
    theirs.map(|one| format!("{one:?}")).collect::<Vec<_>>()
  };
  let settle = |engine: &mut Engine| {
    let wait =
      engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(0.1), on: on(&root) }).unwrap();
    block_on(wait).unwrap();
  };
  // The life goes on while the disk is full, and the operator hears it once. The work of the World
  // waits for the record, so a model of the test answers as it hears.
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = engine.prompt(Object::string("int"), with.clone()).unwrap();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(1));
  let (mut were_kept, mut were_refused): (Vec<String>, Vec<String>) =
    (landed.try_iter().collect(), denied.try_iter().collect());
  assert_eq!(were_kept, Vec::<String>::new());
  assert_ne!(were_refused, Vec::<String>::new());
  let first = told(&mut engine);
  assert_eq!(first.len(), 1, "{first:?}");
  assert!(first[0].contains("cannot be written: No space left on device"), "{first:?}");
  // The disk has room again: each entry lands once, in order, and the operator hears it.
  fills.send(false).unwrap();
  let act = engine.prompt(Object::string("int"), with).unwrap();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(2));
  settle(&mut engine);
  were_kept.extend(landed.try_iter());
  were_refused.extend(denied.try_iter());
  let (kept, refused) = (were_kept, were_refused);
  let once: HashSet<_> = kept.iter().collect();
  assert_eq!(once.len(), kept.len(), "an entry was kept twice: {kept:?}");
  let mut waited: Vec<&String> = Vec::new();
  for one in &refused {
    if !waited.contains(&one) {
      waited.push(one);
    }
  }
  assert_eq!(
    kept[..waited.len()].iter().collect::<Vec<_>>(),
    waited,
    "the entries that waited, in order"
  );
  let second = told(&mut engine);
  assert_eq!(second.len(), 2, "{second:?}");
  assert!(second[1].contains("is written again"), "{second:?}");
}

#[test]
fn a_second_life_on_the_record_the_store_kept_makes_the_same_acts_again() {
  let (root, id, _yard) = {
    let mut first = Lived::new("again", &["close(len(read('a.txt').lines))"], true).unwrap();
    let root = first.root();
    fs::write(first.at.join("a.txt"), "one\ntwo\n").unwrap();
    let with = verbs::Prompt {
      message: Some("count the lines".to_owned()),
      on: on(&root),
      ..Default::default()
    };
    let act = first.engine.prompt(Object::string("int"), with).unwrap();
    let id = act.id().to_owned();
    assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(2));
    // The provider asks for the turns while it hears, and they hold the message of the prompt.
    assert_eq!(first.read().len(), 1);
    assert!(first.read()[0].contains("count the lines"));
    (root, id, first.end())
  };
  let mut second = Lived::new("again", &[], false).unwrap();
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert_eq!(second.root(), root);
  assert_eq!(
    second.engine.get(&id).unwrap().map(|one| one.kind().to_owned()).as_deref(),
    Some("prompt")
  );
  assert_eq!(second.read().len(), 0, "a later life asks no model for what the record holds");
  assert_eq!(second.settled(&id).unwrap().as_ref().as_int(), Some(2));
  let turn =
    second.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let turn = turn.iter().find(|one| one.kind() == "done" && one.about() == "reply1");
  let turn = turn.and_then(|one| one.word(0)).map(|one| one.type_name().to_owned());
  assert_eq!(
    turn.as_deref(),
    Some("tuple"),
    "the record gives back the tuple that the provider said"
  );
}

#[test]
fn a_word_that_calls_the_operating_system_or_imports_a_module_that_monty_lacks_raises_there_and_goes_on()
 {
  let mut lived = Lived::new("sandboxed", &[], true).unwrap();
  let root = lived.root();
  let word = "got = []\n\
              try:\n  open('a.txt')\nexcept RuntimeError as no:\n  got.append(str(no))\n\
              try:\n  import numpy\nexcept ModuleNotFoundError as no:\n  got.append(str(no))\n\
              close(got)";
  let rung = verbs::Rung { word: Some(word.to_owned()), on: on(&root), ..Default::default() };
  let got = block_on(lived.engine.rung(rung).unwrap()).unwrap();
  assert_eq!(
    got.as_ref().py_repr(),
    "['open asks the operating system, and a life asks nothing of it', \"No module named 'numpy'\"]"
  );
}

#[test]
fn an_exception_whose_arguments_are_no_text_ends_the_word_or_the_ear_that_raised_it_and_the_life_goes_on()
 {
  let raised = ["ValueError(1)", "KeyError(('a', 1))", "ValueError('a', 2)", "RuntimeError(None)"];
  let ear = "def bad(id):\n  yield 'started', id\n  while True:\n    match (yield):\n      \
             case ('cd', *_):\n        raise ValueError(2)\nact('bad', '', bad)\ncd('.')";
  let mut first = Lived::new("arguments", &[], true).unwrap();
  let root = first.root();
  let run = |lived: &mut Lived, word: String| {
    let rung = verbs::Rung { word: Some(word), on: on(&root), ..Default::default() };
    lived.engine.rung(rung).map(|act| (act.id().to_owned(), block_on(act)))
  };
  let mut rungs = Vec::new();
  for one in raised {
    let (id, came) = run(&mut first, format!("raise {one}")).unwrap();
    assert!(came.is_err(), "the word ends with what it raised: {one}");
    rungs.push(id);
  }
  run(&mut first, ear.to_owned()).unwrap().1.unwrap();
  let shown = format!("close([repr(peek(x)) for x in {rungs:?}] + [str(peek('bad1'))])");
  let want = "['ValueError(1)', \"KeyError(('a', 1))\", \"ValueError('a', 2)\", \
              'RuntimeError(None)', 'bad1 raised ValueError(2)']";
  assert_eq!(run(&mut first, shown.clone()).unwrap().1.unwrap().as_ref().py_repr(), want);
  let _yard = first.end();
  let mut second = Lived::new("arguments", &[], false).unwrap();
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert_eq!(run(&mut second, shown).unwrap().1.unwrap().as_ref().py_repr(), want);
}

#[test]
fn the_work_an_earlier_life_left_is_pending_until_a_wake_that_this_life_says() {
  let (root, _yard) = {
    let mut first = Lived::new("pending", &[], true).unwrap();
    let root = first.root();
    let word = Some("await wait(600, __name__)".to_owned());
    first.engine.rung(verbs::Rung { word, on: on(&root), ..Default::default() }).unwrap();
    let apart = first.engine.chain(verbs::Chain::default()).unwrap().id().to_owned();
    first.engine.pause(&apart, verbs::Pause::default()).unwrap();
    first
      .engine
      .wait(&[apart.as_str()], verbs::Wait { seconds: Some(600.0), on: on(&apart) })
      .unwrap();
    assert!(
      first.engine.pending().unwrap().is_empty(),
      "the work of a life is no work of an earlier one"
    );
    assert_eq!(
      first.engine.saved().unwrap(),
      "saved",
      "a record with no work of an earlier life rests"
    );
    (root, first.end())
  };
  let mut second = Lived::new("pending", &[], false).unwrap();
  second
    .engine
    .wait(&[root.as_str()], verbs::Wait { seconds: Some(600.0), on: on(&root) })
    .unwrap();
  // The wait of the chain that a pause holds waits for the wake of that chain, and the wait of this
  // life is its own.
  let pending =
    second.engine.pending().unwrap().into_iter().map(|(id, kind)| format!("{id} {kind}"));
  assert_eq!(pending.collect::<Vec<_>>(), ["rung1 rung", "wait1 wait"]);
  assert_eq!(
    second.engine.saved().unwrap(),
    "runs",
    "the work that the next open resumes is work that runs"
  );
  second.engine.wake(&root).unwrap();
  assert!(second.engine.pending().unwrap().is_empty(), "the wake put that work to the World again");
  drop(second);
  // A life after the one whose wake ran that work again finds it pending again, though the journal
  // says the started of that second run again.
  let mut third = Lived::new("pending", &[], false).unwrap();
  let pending =
    third.engine.pending().unwrap().into_iter().map(|(id, kind)| format!("{id} {kind}"));
  assert_eq!(pending.collect::<Vec<_>>(), ["rung1 rung", "wait1 wait", "wait3 wait"]);
}

#[test]
fn a_replay_gives_a_word_the_facts_of_the_world_that_the_first_life_gave() {
  let word = "b = bash('echo hi')\nawait b\nseen = [x[:3] for x in transcript(of='bash') if x[1] == b]\n\
    went = peek(b).code\nlast = bash('echo ' + str(len(seen)))\nawait last";
  let bash = |lived: &mut Lived, root: &str| {
    let of = Some("bash".to_owned());
    let facts = lived.engine.transcript(verbs::Transcript { on: on(root), of, at: None }).unwrap();
    let text = |one: &Fact, at| one.word(at).and_then(|x| x.as_str().map(str::to_owned));
    let shown = |one: &Fact| {
      (one.kind().to_owned(), one.about().to_owned(), one.by().to_owned(), text(one, 1))
    };
    facts.iter().map(shown).collect::<Vec<_>>()
  };
  let (root, live, _yard) = {
    let mut first = Lived::new("speaker", &[], true).unwrap();
    let root = first.root();
    let rung = verbs::Rung { word: Some(word.to_owned()), on: on(&root), ..Default::default() };
    let rung = first.engine.rung(rung).unwrap().id().to_owned();
    assert!(first.settled(&rung).is_ok());
    assert_eq!(first.engine.pending().unwrap(), Vec::<(String, String)>::new());
    let live = bash(&mut first, &root);
    (root, live, first.end())
  };
  let started = live.iter().filter(|one| one.0 == "started" && one.2 == "bash").count();
  assert_eq!(started, 2, "the ear of commands said the started of each command: {live:?}");
  let mut second = Lived::new("speaker", &[], false).unwrap();
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert_eq!(
    bash(&mut second, &root),
    live,
    "the replay gives the view of bash that the first life gave"
  );
}

#[test]
fn an_act_that_lives_end_while_it_runs_again_and_again_is_parked_until_a_retry() {
  let (root, _yard) = {
    let mut first = Lived::new("parked", &["WAIT"], true).unwrap();
    let root = first.root();
    let message = Some("count".to_owned());
    first
      .engine
      .prompt(
        Object::string("None"),
        verbs::Prompt { message, on: on(&root), ..Default::default() },
      )
      .unwrap();
    (root, first.end())
  };
  let started = |lived: &mut Lived| {
    let mut count = |of: Option<String>| {
      let facts =
        lived.engine.transcript(verbs::Transcript { on: on(&root), of, at: None }).unwrap();
      facts.iter().filter(|one| one.kind() == "started" && one.about() == "reply1").count()
    };
    count(None) - count(Some("journal".to_owned()))
  };
  let reply = || vec![("reply1".to_owned(), "reply".to_owned())];
  // Each life that a host wakes as it opens asks the model again, and ends while the reply runs.
  for _ in 1..CRASHES {
    let mut again = Lived::new("parked", &["WAIT"], false).unwrap();
    assert_eq!(again.engine.parked().unwrap(), Vec::<(String, String)>::new());
    assert_ne!(again.engine.pending().unwrap(), Vec::<(String, String)>::new());
    again.engine.wake(&root).unwrap();
    assert_eq!(started(&mut again), 1);
  }
  let mut parked = Lived::new("parked", &["WAIT"], false).unwrap();
  assert_eq!(parked.engine.parked().unwrap(), reply());
  assert!(parked.engine.pending().unwrap().is_empty(), "a parked act is pending no more");
  parked.engine.wake(&root).unwrap();
  assert_eq!(started(&mut parked), 0, "a wake puts no parked act to the outside");
  let word = Some("x = 1".to_owned());
  let rung = parked.engine.rung(verbs::Rung { word, on: on(&root), ..Default::default() }).unwrap();
  let rung = rung.id().to_owned();
  assert!(parked.settled(&rung).is_ok(), "the ears behind the park hear as before");
  parked.engine.retry("reply1").unwrap();
  assert_eq!(started(&mut parked), 1, "a retry puts it to the outside after the wake");
  assert_eq!(parked.engine.parked().unwrap(), Vec::<(String, String)>::new());
  assert_eq!(parked.engine.retry("reply1").unwrap_err().name, "Refused");
  drop(parked);
  // A retry before any wake puts the act to the outside as well.
  let mut retried = Lived::new("parked", &["WAIT"], false).unwrap();
  assert_eq!(retried.engine.parked().unwrap(), reply());
  retried.engine.retry("reply1").unwrap();
  assert_eq!(started(&mut retried), 1);
  retried.engine.cancel("reply1", verbs::Cancel::default()).unwrap();
  assert_eq!(retried.settled("reply1").unwrap_err().name, "CancelledError");
}

#[test]
fn a_key_of_the_client_makes_its_act_once_across_a_crash_and_a_retry() {
  let word = || vec![("word", Object::string("close(1)"))];
  let (root, id, _yard) = {
    let mut first = Lived::new("keyed", &[], true).unwrap();
    let root = first.root();
    let id = first.engine.keyed("k1", "rung", &[], word()).unwrap();
    assert_eq!(
      first.engine.keyed("k1", "rung", &[], word()).unwrap(),
      id,
      "a retry in the same life"
    );
    assert_ne!(
      first.engine.keyed("k2", "rung", &[], word()).unwrap(),
      id,
      "another key makes another act"
    );
    // A host that crashed after it kept the key of k3 and before it kept the act.
    first.engine.say("key", &root, vec![Object::string("k3"), Object::string("rung")]).unwrap();
    (root, id, first.end())
  };
  let mut second = Lived::new("keyed", &[], false).unwrap();
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert_eq!(
    second.engine.keyed("k1", "rung", &[], word()).unwrap(),
    id,
    "a retry in a later life"
  );
  let made = second.engine.keyed("k3", "rung", &[], word()).unwrap();
  assert_eq!(made, "rung3", "the key that the crash left with no act makes its act");
  drop(second);
  let mut third = Lived::new("keyed", &[], false).unwrap();
  assert_eq!(third.engine.keyed("k3", "rung", &[], word()).unwrap(), made);
  let facts =
    third.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let rungs = facts.iter().filter(|one| one.kind() == "rung" && one.by() == "operator").count();
  assert_eq!(rungs, 3);
}

#[test]
fn the_work_of_an_ear_tells_a_verb_in_its_turn_and_under_its_name() {
  let (mut engine, gate) = paused("uttered");
  let root = engine.root().to_owned();
  let act =
    engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(9.0), on: on(&root) }).unwrap();
  let id = act.id().to_owned();
  gate.send(()).unwrap();
  block_on(act).unwrap();
  let facts = engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let said: Vec<(String, String)> = facts
    .iter()
    .filter(|one| one.by() == "pauser")
    .map(|one| (one.kind().to_owned(), one.about().to_owned()))
    .collect();
  let expected = [("started", &id), ("tell", &root), ("pause", &root), ("due", &id), ("done", &id)];
  assert_eq!(said, expected.map(|(kind, about)| (kind.to_owned(), about.clone())));
}

#[test]
fn what_the_work_of_an_ear_came_to_lands_after_the_run_that_began_it() {
  let at = env::temp_dir().join(format!("furb-engine-landed-{}", process::id()));
  let ears = [("provider", provider(at, VecDeque::new(), mpsc::channel().0)), ("quick", quick())];
  let mut engine = Engine::boot(Vec::<Object>::new(), ears).unwrap();
  let root = engine.root().to_owned();
  let word = Some("w = wait(9, __name__)".to_owned());
  engine.rung(verbs::Rung { word, on: on(&root), ..Default::default() }).unwrap();
  block_on(Act::<Object>::of(&mut engine, "wait1")).unwrap();
  let facts = engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let at = |kind: &str, about: &str| {
    facts.iter().position(|one| one.kind() == kind && one.about() == about).expect("the fact")
  };
  let (asked, done) = (at("wait", "wait1"), at("done", "wait1"));
  let ran =
    facts[asked..done].iter().any(|one| one.kind() == "done" && one.about().starts_with("run"));
  assert!(ran, "the run that said the wait was over before its done came");
}

#[test]
fn the_work_of_an_ear_speaks_when_the_life_drives_it_and_never_while_the_ear_hears() {
  // Two waits end in one drive. The first wakes a word that waits on a rung that waits on it, the
  // second a word that waits on it alone, and each word then makes a wait. What the second wait
  // came to lands after all that the first one caused, as a later life says it again, so the later
  // life makes each act under the name it had.
  let at = Yard::new(format!("furb-engine-alone-{}", process::id()));
  let life = |at: &Path| {
    let (record, store) = world::store(at.join("record.jsonl")).unwrap();
    let ears = [
      ("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0)),
      ("quick", quick()),
      ("store", store),
    ];
    Engine::boot(record, ears).unwrap()
  };
  let makers = |engine: &mut Engine| {
    ["wait3", "wait4"].map(|id| engine.get(id).unwrap().map(|one| one.by().to_owned()))
  };
  let first = {
    let mut engine = life(&at);
    let root = engine.root().to_owned();
    let words = [
      "deep = rung(\"await wait(9, __name__)\")\nawait deep\nwait(1, __name__)",
      "await wait(9, __name__)\nwait(2, __name__)",
    ];
    let mut ids = Vec::new();
    for word in words {
      let word = Some(word.to_owned());
      ids.push(
        engine
          .rung(verbs::Rung { word, on: on(&root), ..Default::default() })
          .unwrap()
          .id()
          .to_owned(),
      );
    }
    for id in ids {
      block_on(Act::<Object>::of(&mut engine, &id)).unwrap();
    }
    makers(&mut engine)
  };
  let mut second = life(&at);
  assert!(second.raised().is_none(), "{:?}", second.raised());
  assert_eq!(makers(&mut second), first);
  assert_eq!(first, [Some("rung1".to_owned()), Some("rung3".to_owned())]);
}

#[test]
fn the_work_of_an_ear_takes_what_its_verb_came_to_when_the_life_drives_it_and_never_while_the_ear_hears()
 {
  // The work of caller makes wait2, which early ends while the work of caller has not taken what
  // its verb gave. The work of caller goes on at the next drive, so the done of wait1 lands after
  // all that the done of wait2 made.
  let at = env::temp_dir().join(format!("furb-engine-answered-{}", process::id()));
  let ears = [
    ("provider", provider(at, VecDeque::new(), mpsc::channel().0)),
    ("early", early()),
    ("caller", caller()),
    ("seer", seer()),
  ];
  let mut engine = Engine::boot(Vec::<Object>::new(), ears).unwrap();
  let root = engine.root().to_owned();
  let act =
    engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(1.0), on: on(&root) }).unwrap();
  block_on(act).unwrap();
  let facts = engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let at = |kind: &str, about: &str| {
    facts.iter().position(|one| one.kind() == kind && one.about() == about).expect("the fact")
  };
  assert!(at("seen", "wait2") < at("done", "wait1"), "the done of wait1 came while caller heard");
}

#[test]
fn a_drive_that_finds_nothing_to_do_wakes_nobody() {
  let mut lived = Lived::new("idle", &[], true).unwrap();
  let counted = Arc::new(Counted(AtomicUsize::new(0)));
  let waker = Waker::from(Arc::clone(&counted));
  lived.engine.pump(&waker).unwrap();
  let woken = counted.0.load(Ordering::SeqCst);
  lived.engine.pump(&waker).unwrap();
  lived.engine.pump(&waker).unwrap();
  assert_eq!(counted.0.load(Ordering::SeqCst), woken, "a drive with nothing to do wakes nobody");
}

#[test]
fn an_ear_of_the_host_hears_the_read_of_a_generator_that_map_walks() {
  // map() reads the generator on the loop of the sandbox, so the read reaches the first ear of the
  // host that the engine drives, and the word goes on with what that ear gave.
  let word =
    "def h(p):\n  return read(p).content\nclose(len(''.join(map(str, (h(p) for p in ['a.txt'])))))";
  let mut lived = Lived::new("reached", &[word], true).unwrap();
  fs::write(lived.at.join("a.txt"), "one\ntwo\n").unwrap();
  let root = lived.root();
  let (spies, heard) = mpsc::channel();
  lived.engine.drive(spy(spies), "spy").unwrap();
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = lived.engine.prompt(Object::string("int"), with).unwrap();
  let id = act.id().to_owned();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(8));
  let facts =
    lived.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let raised = facts.iter().find(|one| one.kind() == "done" && one.about() == "rung1");
  let raised = raised.and_then(|one| one.word(0)).and_then(|one| Fault::of(one));
  // A close that the word says goes past its own rung, so the word runs to its end.
  assert_eq!(raised.map(|one| one.name), None);
  let heard: Vec<(String, String)> = heard.try_iter().collect();
  assert!(heard.contains(&("read".to_owned(), "read1".to_owned())), "the spy heard the read");
  assert!(heard.contains(&("done".to_owned(), id)), "the spy heard the done of the prompt");
}

#[test]
fn a_key_of_sorted_and_a_function_of_map_wait_on_an_act() {
  // Each callback calls a verb that reaches an ear of the host, which the sandbox steps on its own
  // loop.
  let word = "def h(p):\n  return len(read(p).content)\norder = sorted(['a.txt', 'b.txt'], key=h)\n\
              close(sum(map(h, order)) * 100 + h(order[0]))";
  let mut lived = Lived::new("called", &[word], true).unwrap();
  fs::write(lived.at.join("a.txt"), "one\ntwo\n").unwrap();
  fs::write(lived.at.join("b.txt"), "x\n").unwrap();
  let root = lived.root();
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = lived.engine.prompt(Object::string("int"), with).unwrap();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(1002));
}

#[test]
fn an_overflow_that_an_ear_gives_comes_into_the_life_as_the_class_of_the_engine_that_is_a_refused()
{
  let (_yard, mut engine, root) = probed("overflow", vec![("probe", overflowing())]);
  let no = probe(&mut engine, &root).unwrap_err();
  assert_eq!(no.name, "Overflow");
  assert!(no.message().contains("too long"), "{no}");
  let kept = engine.word("issubclass(Overflow, Refused)", vec![]).unwrap();
  assert_eq!(kept.as_ref().as_bool(), Some(true));
}

#[test]
fn an_ear_of_the_crate_that_raises_refuses_that_act_starts_again_and_tells_the_operator_once() {
  let ears = vec![("probe", lasting(prober(&[1, 3]), || prober(&[1, 3])))];
  let (_yard, mut engine, root) = probed("lasting", ears);
  let no = probe(&mut engine, &root).unwrap_err();
  assert_eq!(no.name, "Refused");
  assert!(no.message().contains("The ear probe raised Refused: probe 1 broke"), "{no}");
  assert_eq!(probe(&mut engine, &root).unwrap().as_ref().as_int(), Some(2));
  assert!(probe(&mut engine, &root).unwrap_err().message().contains("probe 3 broke"));
  assert_eq!(probe(&mut engine, &root).unwrap().as_ref().as_int(), Some(4));
  let told = notices(&mut engine);
  assert_eq!(told.len(), 1, "{told:?}");
  assert!(told[0].contains("probe 1 broke. It starts again and takes the next act."), "{told:?}");
}

#[test]
fn an_ear_that_cannot_start_again_tells_the_operator_why_it_ended() {
  let ears = vec![("probe", prober(&[1]))];
  let (_yard, mut engine, root) = probed("unlasting", ears);
  assert!(probe(&mut engine, &root).unwrap_err().message().contains("probe 1 broke"));
  let no = probe(&mut engine, &root).unwrap_err();
  assert!(no.message().contains("nothing takes probe"), "{no}");
  let told = notices(&mut engine);
  assert_eq!(told.len(), 1, "{told:?}");
  assert!(told[0].contains("probe 1 broke. It cannot start again."), "{told:?}");
}

#[test]
fn a_statement_that_a_model_streams_and_that_prompts_another_chain_has_its_reply_taken_by_the_same_provider()
 {
  let at = Yard::new(format!("furb-engine-streamed-{}", process::id()));
  let turn = |text: &str| {
    [
      MockStreamEvent::text(text),
      MockStreamEvent::FinalResponse(StreamFinal::new("mock", Usage::new())),
    ]
  };
  // The first statement runs as the model writes the rest, and it makes a second chain ask the same
  // provider.
  let first = "p = prompt(int, 'n', on=chain('two'))\nx = await p\nclose(x + 1)";
  let life = |model: MockCompletionModel| {
    let (record, store) = world::store(at.join("record.jsonl")).expect("the store opens");
    let models = vec![world::Model::new("m", 200_000, model)];
    let provider = world::Provider::new(at.display().to_string(), models);
    let scratch = world::Scratch::own();
    let ears: [(&str, Box<dyn Ear>); 4] = [
      ("provider", provider.ear()),
      ("files", world::files(scratch.clone(), Places::under(at.join("config")), None)),
      ("bash", world::bash(scratch, Places::here().home)),
      ("store", store),
    ];
    Engine::boot(record, ears).expect("the life opens")
  };
  let mut engine = life(MockCompletionModel::from_stream_turns([turn(first), turn("close(2)")]));
  let root = engine.root().to_owned();
  let with =
    verbs::Prompt { message: Some("count".to_owned()), on: on(&root), ..Default::default() };
  let id = engine.prompt(Object::string("int"), with).expect("a prompt is made").id().to_owned();
  let waker = waker();
  let end = Instant::now() + Duration::from_secs(10);
  let answered = |engine: &mut Engine| {
    engine.peek(&id, verbs::Peek::default()).is_ok_and(|one| one.as_ref().as_int() == Some(3))
  };
  while !answered(&mut engine) && Instant::now() < end {
    engine.pump(&waker).expect("the engine is driven");
    thread::park_timeout(Duration::from_millis(20));
  }
  let (taken, replies) = taken_replies(&mut engine, &root);
  assert_eq!(taken, 2, "{replies:?}");
  assert!(
    answered(&mut engine),
    "the word that ran in parts closes with what the second chain gave"
  );
  drop(engine);
  // The record keeps each writing, so a later life runs each part where this one ran it, with no
  // drift, and asks the model nothing again.
  let mut second = life(MockCompletionModel::from_stream_turns(Vec::<[MockStreamEvent; 2]>::new()));
  second.pump(&waker).expect("the engine is driven");
  assert!(second.raised().is_none(), "{:?}", second.raised());
  assert!(answered(&mut second), "the later life holds what the prompt came to");
}

#[test]
fn what_an_ear_says_of_its_own_accord_lands_while_it_stands_at_a_yield_and_takes_each_act_that_it_makes()
 {
  // The note lands before teller calls the verb of its second thing, so teller takes the wait that
  // the note makes.
  let at = env::temp_dir().join(format!("furb-engine-yield-{}", process::id()));
  let ears = [
    ("provider", provider(at, VecDeque::new(), mpsc::channel().0)),
    ("teller", teller()),
    ("noter", noter()),
  ];
  let mut engine = Engine::boot(Vec::<Object>::new(), ears).unwrap();
  let root = engine.root().to_owned();
  let act =
    engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(1.0), on: on(&root) }).unwrap();
  block_on(act).unwrap();
  let facts = engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let made: Vec<String> = facts
    .iter()
    .filter(|one| one.kind() == "wait" && one.question() && one.by() == "noter")
    .map(|one| one.about().to_owned())
    .collect();
  assert_eq!(made.len(), 1, "the note makes one wait");
  let owned: Vec<(&str, &str)> = facts
    .iter()
    .filter(|one| one.about() == made[0] && matches!(one.kind(), "started" | "done"))
    .map(|one| (one.kind(), one.by()))
    .collect();
  assert_eq!(
    owned,
    [("started", "teller"), ("done", "teller")],
    "teller takes the wait that its note made"
  );
}

#[test]
fn a_kernel_that_raises_ends_each_run_whose_word_it_lost_so_a_later_message_gets_its_step() {
  lost_runs_end(Lived::new("lost", &LOST, true).unwrap());
}

#[test]
fn a_life_whose_acts_a_skill_said_under_its_name_replays_with_no_drift() {
  let (root, facts, _yard) = {
    let mut first = Lived::new("spoken", &[], true).unwrap();
    let root = first.root();
    let before = first.engine.site(Some("skill/k")).unwrap();
    let to = Some("operator".to_owned());
    let with = verbs::Prompt { message: Some("from k".to_owned()), to, on: on(&root) };
    first.engine.prompt(Object::string("None"), with).unwrap();
    let with = verbs::Rung { word: Some("x = 1".to_owned()), on: on(&root), ..Default::default() };
    block_on(first.engine.rung(with).unwrap()).unwrap();
    assert_eq!(first.engine.site(Some(&before)).unwrap(), "skill/k");
    let facts =
      first.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
    let spoken = facts.iter().filter(|one| one.question() && one.by() == "skill/k").count();
    assert_eq!(spoken, 2, "the prompt and the rung are of the skill");
    (root, facts.iter().filter_map(said).collect::<Vec<_>>(), first.end())
  };
  let mut second = Lived::new("spoken", &[], false).expect("the replay opens the life");
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert!(second.engine.stopped().is_none(), "{:?}", second.engine.stopped());
  let again =
    second.engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let again = again.iter().filter_map(said).collect::<Vec<_>>();
  assert_eq!(again[..facts.len().min(again.len())], facts[..]);
}

#[test]
fn a_life_whose_act_holds_a_callable_in_its_words_replays_with_no_drift() {
  let (_yard, root, record) =
    lived_once("callable", "a = act('bash', '', None, 'true', '', 30.0, lambda: 0)\nclose(8)");
  assert!(record.contains(r#"{"is":"made","id":"#), "the record holds the callable by its number");
  let second = Lived::new("callable", &[], false).expect("the replay opens the life");
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert!(second.engine.stopped().is_none(), "{:?}", second.engine.stopped());
  assert_eq!(second.root(), root);
}

#[test]
fn a_life_whose_act_holds_a_coroutine_in_its_words_replays_with_no_drift() {
  let word =
    "async def c():\n  return 0\na = act('bash', '', None, 'true', '', 30.0, c())\nclose(8)";
  let (_yard, root, record) = lived_once("coroutine", word);
  assert!(
    record.contains(r#""Repr('<coroutine object c>')""#),
    "the record holds the coroutine as monty shows it, with no address"
  );
  let second = Lived::new("coroutine", &[], false).expect("the replay opens the life");
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert!(second.engine.stopped().is_none(), "{:?}", second.engine.stopped());
  assert_eq!(second.root(), root);
}

#[test]
fn an_ear_of_a_word_hears_a_fact_before_the_outside_answers_it_in_a_replay_as_it_did_live() {
  // The ear look notes pong once pong is done, and reads it as it hears ping, which the ear echo of
  // the outside answers with the done of pong. Live, each ear of the engine hears a fact before
  // each ear of the outside, so look notes nothing, and pong2 comes next. A replay that says the
  // done before look hears ping makes look note it, where the record holds pong2 of the next rung.
  let at = Yard::new(format!("furb-engine-order-{}", process::id()));
  let life = |at: &Path| {
    let (record, store) = world::store(at.join("record.jsonl")).unwrap();
    let ears = [
      ("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0)),
      ("echo", echo()),
      ("store", store),
    ];
    Engine::boot(record, ears).unwrap()
  };
  let word = "def pong():\n  pass\ndef note():\n  pass\np = act('pong', '', None)\n\
    def look(name):\n  yield {'ping'}\n  while True:\n    peek(p, 0) and act('note', '', None)\n    \
    yield {'ping'}\nact('look', '', look)\nsay('ping', str(p))";
  let noted = |engine: &mut Engine| engine.get("note1").unwrap().is_some();
  let first = {
    let mut engine = life(&at);
    let root = engine.root().to_owned();
    for word in [word, "act('pong', '', None)"] {
      let word = Some(word.to_owned());
      let rung = engine.rung(verbs::Rung { word, on: on(&root), ..Default::default() }).unwrap();
      let rung = rung.id().to_owned();
      block_on(Act::<Object>::of(&mut engine, &rung)).unwrap();
    }
    assert_eq!(engine.peek("pong1", verbs::Peek::default()).unwrap().as_ref().as_int(), Some(7));
    noted(&mut engine)
  };
  assert!(!first, "look heard ping while pong ran");
  let mut second = life(&at);
  assert!(second.raised().is_none(), "{:?}", second.raised());
  assert!(second.stopped().is_none(), "{:?}", second.stopped());
  assert_eq!(noted(&mut second), first);
}

/// An ear of the outside that takes each pong, and ends it with 7 when it hears a ping of it.
fn echo() -> Box<dyn Ear> {
  ear(move |mut co| async move {
    let mut took = HashSet::new();
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "pong" && a.question() {
        took.insert(a.about().to_owned());
        say(&mut co, Fact::says("started", a.about(), []));
      } else if a.kind() == "ping" && took.remove(a.about()) {
        say(&mut co, done(a.about(), Object::int(7)));
      }
    }
  })
}

#[test]
fn a_life_whose_act_holds_the_repr_of_an_object_in_its_words_replays_with_no_drift() {
  let word = "class A:\n  pass\na = await bash(f\"echo '{A()}'\")\nclose(8)";
  let (_yard, root, record) = lived_once("address", word);
  // The session writes no address in a repr, so a life on another heap makes the same words.
  assert!(
    record.contains("A object>'") && !record.contains(" object at 0x"),
    "the record holds no address"
  );
  let path = env::temp_dir().join(format!("furb-engine-address-{}", process::id()));
  fs::write(path.join("record.jsonl"), &record).unwrap();
  let second = Lived::new("address", &[], false).expect("the replay opens the life");
  assert!(second.engine.raised().is_none(), "{:?}", second.engine.raised());
  assert!(second.engine.stopped().is_none(), "{:?}", second.engine.stopped());
  assert_eq!(second.root(), root);
}

#[test]
fn the_work_of_an_act_ends_at_a_later_take_of_it_and_at_its_first_done_whoever_says_it() {
  let at = env::temp_dir().join(format!("furb-engine-taken-{}", process::id()));
  let (end, ends) = mpsc::channel();
  let ears =
    [("provider", provider(at, VecDeque::new(), mpsc::channel().0)), ("twice", twice(end))];
  let mut engine = Engine::boot(Vec::<Object>::new(), ears).unwrap();
  let root = engine.root().to_owned();
  let wait = engine
    .wait(&[root.as_str()], verbs::Wait { seconds: Some(9.0), on: on(&root) })
    .unwrap()
    .id()
    .to_owned();
  engine.pump(Waker::noop()).unwrap();
  assert_eq!(ends.try_iter().count(), 1, "the second take ended the first work");
  engine.cancel(&wait, verbs::Cancel::default()).unwrap();
  engine.pump(Waker::noop()).unwrap();
  assert_eq!(ends.try_iter().count(), 1, "the done that the cancel said ended the second work");
}

#[test]
fn an_ear_that_hears_with_no_work_takes_again_an_act_that_an_earlier_life_took() {
  let at = Yard::new(format!("furb-engine-held-{}", process::id()));
  let life = |ends: bool| {
    let (record, store) = world::store(at.join("record.jsonl")).unwrap();
    let ears = [
      ("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0)),
      ("holder", holder(ends)),
      ("store", store),
    ];
    Engine::boot(record, ears).unwrap()
  };
  let root = {
    let mut first = life(false);
    let root = first.root().to_owned();
    first.wait(&[root.as_str()], verbs::Wait { seconds: Some(9.0), on: on(&root) }).unwrap();
    root
  };
  let mut second = life(true);
  second.wake(&root).unwrap();
  assert!(block_on(Act::<Object>::of(&mut second, "wait1")).is_ok(), "the ear took the wait again");
}

/// A life whose store did not keep an entry gives no carry: the entries that wait end with the
/// life, so a record moved to this build would lack them.
#[test]
fn a_life_whose_record_did_not_keep_each_entry_does_not_cross() {
  let at = Yard::new(format!("furb-engine-cross-full-{}", process::id()));
  let record = at.join("record.jsonl");
  let (fills, rooms) = mpsc::channel();
  let filled =
    Filled { lines: world::Lines::open(&record).unwrap(), disk: Disk { full: false, rooms } };
  let (entries, store) = world::keeping(filled).unwrap();
  let ears = [
    ("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0)),
    ("waiter", waiter(mpsc::channel().0)),
    ("store", store),
  ];
  let mut engine = Engine::boot(entries, ears).unwrap();
  let root = engine.root().to_owned();
  let kept = world::kept(&record).unwrap().len();
  fills.send(true).unwrap();
  let wait = verbs::Wait { seconds: Some(1.0), on: on(&root) };
  engine.wait(&[root.as_str()], wait).unwrap();
  engine.pump(&waker()).unwrap();
  assert_eq!(
    engine.crossing().unwrap_err().message(),
    "a life whose record did not keep each entry does not cross"
  );
  assert_eq!(world::kept(&record).unwrap().len(), kept, "the record holds no entry of the wait");
}

#[test]
fn the_work_of_an_act_starts_only_once_the_record_holds_the_act() {
  let at = Yard::new(format!("furb-engine-unkept-{}", process::id()));
  let record = at.join("record.jsonl");
  let (fills, rooms) = mpsc::channel();
  let filled =
    Filled { lines: world::Lines::open(&record).unwrap(), disk: Disk { full: false, rooms } };
  let (entries, store) = world::keeping(filled).unwrap();
  let (begins, began) = mpsc::channel();
  let ears = [
    ("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0)),
    ("waiter", waiter(begins)),
    ("store", store),
  ];
  let mut engine = Engine::boot(entries, ears).unwrap();
  let root = engine.root().to_owned();
  fills.send(true).unwrap();
  let wait = verbs::Wait { seconds: Some(1.0), on: on(&root) };
  let id = engine.wait(&[root.as_str()], wait).unwrap().id().to_owned();
  let wake = waker();
  for _ in 0..3 {
    engine.pump(&wake).unwrap();
  }
  // A later life makes again each act that its record lacks, so a work that began now could run
  // twice.
  assert_eq!(began.try_iter().count(), 0, "a work began whose act the record does not hold");
  fills.send(false).unwrap();
  block_on(Act::<Object>::of(&mut engine, &id)).unwrap();
  assert_eq!(began.try_iter().count(), 1);
  let kept: Vec<String> = world::kept(&record)
    .unwrap()
    .iter()
    .map(|one| one.as_ref().py_repr().chars().take(40).collect())
    .collect();
  let at = |head: &str| kept.iter().position(|one| one.starts_with(head));
  let (asked, ended) = (at(&format!("[['wait', '{id}'")), at(&format!("[['done', '{id}'")));
  assert!(asked.is_some() && asked < ended, "the record holds the act before its end: {kept:#?}");
}

/// A store that keeps nothing and writes in a ledger each entry that it keeps and each sync.
struct Ledger(Sender<&'static str>);

impl world::Store for Ledger {
  fn entries(&mut self) -> Result<Vec<Object>, Fault> {
    Ok(Vec::new())
  }

  fn keep(&mut self, _: ObjectRef<'_>) -> Result<(), Fault> {
    self.0.send("keep").unwrap();
    Ok(())
  }

  fn sync(&mut self) -> Result<(), Fault> {
    self.0.send("sync").unwrap();
    Ok(())
  }
}

/// A disk of a test store, which the test fills and empties by a message.
struct Disk {
  full: bool,
  rooms: Receiver<bool>,
}

impl Disk {
  /// Whether the disk is full, as the test said last.
  fn full(&mut self) -> bool {
    self.full = self.rooms.try_iter().last().unwrap_or(self.full);
    self.full
  }
}

/// A store whose disk can be full: while it is, it refuses each entry and each sync. It sends each
/// entry that it keeps and each entry that it refuses.
struct Full {
  disk: Disk,
  kept: Sender<String>,
  refused: Sender<String>,
}

impl world::Store for Full {
  fn entries(&mut self) -> Result<Vec<Object>, Fault> {
    Ok(Vec::new())
  }

  fn keep(&mut self, entry: ObjectRef<'_>) -> Result<(), Fault> {
    let line = wire::record(entry).to_string();
    if self.disk.full() {
      self.refused.send(line).unwrap();
      return Err(Fault::refused("No space left on device (os error 28): the record"));
    }
    self.kept.send(line).unwrap();
    Ok(())
  }

  fn sync(&mut self) -> Result<(), Fault> {
    if self.disk.full() {
      Err(Fault::refused("No space left on device (os error 28): the record"))
    } else {
      Ok(())
    }
  }
}

/// An ear that takes each wait and ends it by a work that is ready at once, which says the wait
/// done.
fn quick() -> Box<dyn Ear> {
  ear(move |mut co: Co<String>| async move {
    loop {
      match co.next().await {
        Next::Heard(a) | Next::Resumed(a) => {
          if a.kind() == "wait" && a.question() {
            say(&mut co, Fact::says("started", a.about(), []));
            co.work(stream::once(future::ready(a.about().to_owned())));
          }
        }
        Next::Worked(about) => {
          say(&mut co, done(&about, Object::none()));
        }
      }
    }
  })
}

/// An ear that takes each wait that the ear `caller` made, and ends it by a work that is ready at
/// once.
fn early() -> Box<dyn Ear> {
  ear(move |mut co: Co<String>| async move {
    loop {
      match co.next().await {
        Next::Heard(a) | Next::Resumed(a) => {
          if a.kind() == "wait" && a.question() && a.by() == "caller" {
            say(&mut co, Fact::says("started", a.about(), []));
            co.work(stream::once(future::ready(a.about().to_owned())));
          }
        }
        Next::Worked(about) => say(&mut co, done(&about, Object::none())),
      }
    }
  })
}

/// An ear that takes each wait of the operator, and ends it by a work that is ready at once, which
/// makes a wait of its own on the same chain first.
fn caller() -> Box<dyn Ear> {
  ear(move |mut co: Co<(String, String)>| async move {
    loop {
      match co.next().await {
        Next::Heard(a) | Next::Resumed(a) => {
          if a.kind() == "wait" && a.question() && a.by() == "operator" {
            say(&mut co, Fact::says("started", a.about(), []));
            co.work(stream::once(future::ready((a.about().to_owned(), a.on().to_owned()))));
          }
        }
        Next::Worked((about, on)) => {
          drop(
            co.call(
              "wait",
              vec![Object::float(2.0), Object::string(on.clone())],
              vec![("on", Object::string(on))],
            )
            .await,
          );
          say(&mut co, done(&about, Object::none()));
        }
      }
    }
  })
}

/// An ear that says it saw the done of each wait, as it hears it.
fn seer() -> Box<dyn Ear> {
  ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "done" && a.about().starts_with("wait") {
        say(&mut co, Fact::says("seen", a.about(), []));
      }
    }
  })
}

/// A waker that counts how often it is woken.
struct Counted(AtomicUsize);

impl Wake for Counted {
  fn wake(self: Arc<Self>) {
    self.0.fetch_add(1, Ordering::SeqCst);
  }
}

/// An ear that keeps the kind and the subject of every fact it hears.
fn spy(heard: Sender<(String, String)>) -> Box<dyn Ear> {
  ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      heard.send((a.kind().to_owned(), a.about().to_owned())).unwrap();
    }
  })
}

/// An ear of the test that takes each probe, and raises at the probes that `raises` names, by their
/// count, which the name of each probe holds.
fn prober(raises: &'static [i64]) -> Box<dyn Ear> {
  hearing(&["probe"], move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() != "probe" || !a.question() {
        continue;
      }
      let n: i64 = a.about().trim_start_matches("probe").parse().unwrap();
      if raises.contains(&n) {
        return Err(Fault::refused(format!("probe {n} broke")));
      }
      say(&mut co, done(a.about(), Object::int(n)));
    }
  })
}

/// A life on the provider of the test and on these ears, and its root.
fn probed(yard: &str, ears: Vec<(&str, Box<dyn Ear>)>) -> (Yard, Engine, String) {
  let at = Yard::new(format!("furb-engine-{yard}-{}", process::id()));
  let mut all = vec![("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0))];
  all.extend(ears);
  let engine = Engine::boot(Vec::new(), all).unwrap_or_else(|no| panic!("{no}"));
  let root = engine.root().to_owned();
  (at, engine, root)
}

/// One probe on the root, and what it came to.
fn probe(engine: &mut Engine, root: &str) -> Result<Object, Fault> {
  // The ear makes the act, since a later life makes again what an ear made through the ear.
  let operator = engine.site(Some("probe")).unwrap_or_else(|no| panic!("{no}"));
  let made =
    engine.verb("act", &[Object::string("probe"), Object::string(root), Object::none()], vec![]);
  engine.site(Some(&operator)).unwrap_or_else(|no| panic!("{no}"));
  let name =
    made.unwrap_or_else(|no| panic!("{no}")).as_ref().as_str().unwrap_or_default().to_owned();
  block_on(Act::<Object>::of(engine, &name))
}

/// The messages of the prompts to the operator on the root.
fn notices(engine: &mut Engine) -> Vec<String> {
  let got = engine
    .word("[str(x[5]) for x in transcript(ROOT, 'prompt') if x[6] == OPERATOR]", vec![])
    .unwrap();
  got
    .as_ref()
    .items()
    .unwrap_or_default()
    .into_iter()
    .map(|one| one.as_str().unwrap_or_default().to_owned())
    .collect()
}

/// An ear of the test that answers each probe with an Overflow, as the provider does past a window.
fn overflowing() -> Box<dyn Ear> {
  hearing(&["probe"], move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "probe" && a.question() {
        let why = Fault::new("Overflow", vec![Object::string("m answered nothing: too long")]);
        say(&mut co, done(a.about(), why.object()));
      }
    }
  })
}

/// What the provider took, in the chains of the root: the number of replies that it took, and each
/// reply with its chain.
fn taken_replies(engine: &mut Engine, root: &str) -> (usize, Vec<(String, String)>) {
  let mut facts = engine
    .transcript(verbs::Transcript { on: on(root), of: None, at: None })
    .expect("a transcript");
  let chains: Vec<String> = facts
    .iter()
    .filter(|one| one.kind() == "chain" && one.question())
    .map(|one| one.about().to_owned())
    .collect();
  for chain in &chains {
    facts.extend(
      engine
        .transcript(verbs::Transcript { on: on(chain), of: None, at: None })
        .expect("a transcript"),
    );
  }
  // A chain with no source holds the setup of the root, so a reply of the setup stands in more than
  // one transcript, and each reply is read on its own chain.
  let mut replies: Vec<(String, String)> = Vec::new();
  for one in facts.iter().filter(|one| one.kind() == "reply" && one.question()) {
    let reply = (one.about().to_owned(), one.on().to_owned());
    if !replies.contains(&reply) {
      replies.push(reply);
    }
  }
  let mut taken = 0;
  for (reply, chain) in &replies {
    let held = engine
      .transcript(verbs::Transcript { on: on(chain), of: None, at: None })
      .expect("a transcript");
    // The crafted rung of the stand that a chain plays on itself answers its reply itself, and no
    // provider takes it.
    if held.iter().any(|one| one.about() == reply && one.kind() == "done" && one.by() == reply) {
      continue;
    }
    taken += 1;
    let owned: Vec<&str> = held
      .iter()
      .filter(|one| one.about() == reply && matches!(one.kind(), "started" | "done"))
      .map(Fact::kind)
      .collect();
    assert_eq!(owned, ["started", "done"], "the provider takes {reply} before it is done");
  }
  (taken, replies)
}

/// An ear that takes each wait, and ends the wait of the operator by a work of two things that are
/// ready at once: at the first it notes the wait, and at the second it calls a verb and says the
/// wait done.
fn teller() -> Box<dyn Ear> {
  ear(move |mut co: Co<(u8, String, String)>| async move {
    loop {
      match co.next().await {
        Next::Heard(a) if a.kind() == "wait" && a.question() => {
          say(&mut co, Fact::says("started", a.about(), []));
          if a.by() != "operator" {
            say(&mut co, done(a.about(), Object::none()));
            continue;
          }
          let (about, on) = (a.about().to_owned(), a.on().to_owned());
          co.work(stream::iter([(1, about.clone(), on.clone()), (2, about, on)]));
        }
        Next::Heard(_) | Next::Resumed(_) => {}
        Next::Worked((1, about, on)) => {
          say(&mut co, Fact::says("note", &on, [Object::string(about)]));
        }
        Next::Worked((_, about, on)) => {
          drop(co.call("get", vec![Object::string(on)], vec![]).await);
          say(&mut co, done(&about, Object::none()));
        }
      }
    }
  })
}

/// An ear that makes a wait on the chain of each note that it hears, which the ear `teller` takes.
fn noter() -> Box<dyn Ear> {
  ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "note" {
        let on = vec![("on", Object::string(a.about()))];
        drop(co.call("wait", vec![Object::float(3.0), Object::string(a.about())], on).await);
      }
    }
  })
}

/// The words of the model in a life whose Kernel raises while two runs await.
const LOST: [&str; 5] = [
  "await wait(600, __name__)\nclose(1)",
  "await wait(0.2, __name__)\nclose(2)",
  "close(7)",
  "close(7)",
  "close(7)",
];

/// The scenario of the lost runs: the Kernel raises while two runs await, and each prompt is asked
/// again after the loss, a later one first.
fn lost_runs_end(mut lived: Lived) {
  let root = lived.root();
  // The Kernel asserts that Exit is a type as it carries a word past an act that it awaited,
  // so with Exit rebound it raises at the end of the short wait, and loses the word that
  // awaits the long one too.
  lived
    .engine
    .word("globals().update(Exited=Exit, Exit=None)", vec![])
    .unwrap_or_else(|no| panic!("{no}"));
  let ask = |lived: &mut Lived| {
    let with = verbs::Prompt { on: on(&root), ..Default::default() };
    lived
      .engine
      .prompt(Object::string("int"), with)
      .unwrap_or_else(|no| panic!("{no}"))
      .id()
      .to_owned()
  };
  let first = ask(&mut lived);
  let second = ask(&mut lived);
  let pause = lived
    .engine
    .wait(&[root.as_str()], verbs::Wait { seconds: Some(1.0), on: on(&root) })
    .unwrap_or_else(|no| panic!("{no}"));
  block_on(pause).unwrap_or_else(|no| panic!("{no}"));
  lived.engine.word("globals().update(Exit=Exited)", vec![]).unwrap_or_else(|no| panic!("{no}"));
  let told = notices(&mut lived.engine);
  assert!(told.iter().any(|one| one.contains("The ear kernel raised AssertionError")), "{told:?}");
  let third = ask(&mut lived);
  let deadline = lived
    .engine
    .wait(&[&third], verbs::Wait { seconds: Some(20.0), on: on(&root) })
    .unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(
    block_on(deadline).unwrap_or_else(|no| panic!("{no}")),
    Some(third.clone()),
    "the later message gets its step"
  );
  for one in [third, first, second] {
    assert_eq!(
      lived.settled(&one).unwrap_or_else(|no| panic!("{no}")).as_ref().as_int(),
      Some(7),
      "{one}, asked again after the loss"
    );
  }
}

/// The folder, the root and the record of a life that a word of `word` ran in, which a prompt of
/// the root asked for. The folder goes when the test ends, after the replay reads it.
fn lived_once(yard: &str, word: &str) -> (Option<Yard>, String, String) {
  let mut first = Lived::new(yard, &[word], true).unwrap_or_else(|no| panic!("{no}"));
  let root = first.root();
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = first.engine.prompt(Object::string("int"), with).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(
    block_on(act).unwrap_or_else(|no| panic!("{no}")).as_ref().as_int(),
    Some(8),
    "the word runs"
  );
  let record =
    fs::read_to_string(first.at.join("record.jsonl")).unwrap_or_else(|no| panic!("{no}"));
  (first.yard.take(), root, record)
}

/// A work that gives nothing, and tells `ends` its end as it drops.
fn counted(ends: &Sender<()>) -> impl futures::Stream<Item = ()> + 'static {
  /// What ends with the work.
  struct Ends(Sender<()>);
  impl Drop for Ends {
    fn drop(&mut self) {
      self.0.send(()).unwrap();
    }
  }
  stream::unfold(Ends(ends.clone()), |held| async move {
    future::pending::<()>().await;
    Some(((), held))
  })
}

/// An ear that takes each wait twice, each time with a work that gives nothing.
fn twice(ends: Sender<()>) -> Box<dyn Ear> {
  ear(move |mut co: Co<()>| async move {
    loop {
      if let Next::Heard(a) = co.next().await
        && a.kind() == "wait"
        && a.question()
      {
        say(&mut co, Fact::says("started", a.about(), []));
        co.take(a.about(), counted(&ends));
        co.take(a.about(), counted(&ends));
      }
    }
  })
}

/// An ear with no work that takes each wait, and ends it at once when `ends`.
fn holder(ends: bool) -> Box<dyn Ear> {
  ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "wait" && a.question() {
        say(&mut co, Fact::says("started", a.about(), []));
        if ends {
          say(&mut co, done(a.about(), Object::none()));
        }
      }
    }
  })
}

/// A file of lines on a disk that the test fills: each keep and each sync fails while it is full.
struct Filled {
  lines: world::Lines,
  disk: Disk,
}

impl world::Store for Filled {
  fn entries(&mut self) -> Result<Vec<Object>, Fault> {
    self.lines.entries()
  }

  fn keep(&mut self, entry: ObjectRef<'_>) -> Result<(), Fault> {
    if self.disk.full() {
      return Err(Fault::refused("No space left on device (os error 28): the record"));
    }
    self.lines.keep(entry)
  }

  fn sync(&mut self) -> Result<(), Fault> {
    if self.disk.full() {
      return Err(Fault::refused("No space left on device (os error 28): the record"));
    }
    self.lines.sync()
  }
}

/// An ear that takes each wait and ends it by its work, which notes that it began.
fn waiter(began: Sender<()>) -> Box<dyn Ear> {
  hearing(&["wait"], move |mut co: Co<String>| async move {
    loop {
      match co.next().await {
        Next::Heard(a) | Next::Resumed(a) if a.kind() == "wait" && a.question() => {
          say(&mut co, Fact::says("started", a.about(), []));
          let (about, began) = (a.about().to_owned(), began.clone());
          co.take(
            &about.clone(),
            stream::once(lazy(move |_| began.send(()).unwrap()).map(|()| about)),
          );
        }
        Next::Worked(about) => say(&mut co, done(&about, Object::none())),
        _ => {}
      }
    }
  })
}

#[test]
fn a_generator_that_a_builtin_steps_waits_on_an_act() {
  let word = "def h(p):\n  return read(p).content\nclose(len(''.join(h(p) for p in ['a.txt'])))";
  let mut lived = Lived::new("joined", &[word], true).unwrap();
  fs::write(lived.at.join("a.txt"), "one\ntwo\n").unwrap();
  let root = lived.root();
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = lived.engine.prompt(Object::string("int"), with).unwrap();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(8));
}

#[test]
fn an_ear_that_ends_after_it_says_still_has_each_saying_heard() {
  let at = env::temp_dir().join(format!("furb-engine-briefly-{}", process::id()));
  let ears =
    [("provider", provider(at, VecDeque::new(), mpsc::channel().0)), ("briefly", briefly())];
  let mut engine = Engine::boot(Vec::<Object>::new(), ears).unwrap();
  let root = engine.root().to_owned();
  let act =
    engine.wait(&[root.as_str()], verbs::Wait { seconds: Some(9.0), on: on(&root) }).unwrap();
  let id = act.id().to_owned();
  block_on(act).unwrap();
  let facts = engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap();
  let heard: Vec<&str> = facts.iter().filter(|one| one.about() == id).map(Fact::kind).collect();
  assert_eq!(heard, ["wait", "started", "done"]);
}

#[test]
fn a_read_of_a_name_runs_no_code_of_the_life_and_shows_a_value_of_the_life_by_its_fields() {
  let word = "from dataclasses import dataclass\n@dataclass\nclass P:\n  x: int\nseen = []\nclass Loud:\n  def \
              __init__(self):\n    self.a = 1\n    self.p = P(2)\n  def __repr__(self):\n    seen.append(1)\n    \
              return 'loud'\nloud = Loud()\nmany = [P(3), 'four']\nnumbers = [1, 'two']\nnested = [2.0, {'is': 'str', 'args': [[1.0]]}]\n\
              marked = [P(5), {'is': 1}]\nclose(0)";
  let mut lived = Lived::new("inspected", &[word], true).unwrap();
  let root = lived.root();
  let with = verbs::Prompt { on: on(&root), ..Default::default() };
  let act = lived.engine.prompt(Object::string("int"), with).unwrap();
  assert_eq!(block_on(act).unwrap().as_ref().as_int(), Some(0));
  let facts = |engine: &mut Engine| {
    engine.transcript(verbs::Transcript { on: on(&root), of: None, at: None }).unwrap().len()
  };
  let before = facts(&mut lived.engine);
  let mut read = |name: &str| {
    let (kind, shown, _) = lived.engine.inspect(name, None).unwrap();
    format!("{kind} {shown}")
  };
  assert_eq!(read("numbers"), "list [1, 'two']");
  assert_eq!(
    read("nested"),
    "list [2.0, {'is': 'str', 'args': [[1.0]]}]",
    "a value of the builtins at any depth keeps the representation of Python"
  );
  assert_eq!(
    read("marked"),
    "list [P(x=5), {'is': 1}]",
    "a map that holds the key is shows as a map"
  );
  // The representation of a value of a class of the life is code of the life, which a read never
  // runs: the read shows its fields, as a debugger does.
  assert_eq!(read("loud"), "Loud Loud(a=1, p=P(x=2))");
  assert_eq!(read("many"), "list [P(x=3), 'four']");
  assert_eq!(read("seen"), "list []");
  assert_eq!(facts(&mut lived.engine), before);
}

/// An ear that says a wait started and done, and ends in the same poll.
fn briefly() -> Box<dyn Ear> {
  ear(move |mut co| async move {
    loop {
      let a = hear(&mut co).await;
      if a.kind() == "wait" && a.question() {
        say(&mut co, Fact::says("started", a.about(), []));
        say(&mut co, done(a.about(), Object::none()));
        return Ok(());
      }
    }
  })
}

#[test]
fn a_boot_drops_each_entry_of_its_record_once_the_sandbox_holds_it() {
  let at = Yard::new(format!("furb-engine-held-{}", process::id()));
  let path = at.join("record.jsonl");
  let large = "a".repeat(1 << 20);
  let words: VecDeque<String> = (0..8).map(|n| format!("close('{n}{large}')")).collect();
  {
    let (record, store) = world::store(path.clone()).unwrap();
    let ears =
      [("provider", provider(at.to_path_buf(), words, mpsc::channel().0)), ("store", store)];
    let mut engine = Engine::boot(record, ears).unwrap();
    let root = engine.root().to_owned();
    for _ in 0..8 {
      let with = verbs::Prompt { on: on(&root), ..Default::default() };
      block_on(engine.prompt(Object::string("str"), with).unwrap()).unwrap();
    }
  }
  let before = furb_heap::mark();
  let (record, store) = world::store(path).unwrap();
  let read = furb_heap::held() - before;
  let ears = [
    ("provider", provider(at.to_path_buf(), VecDeque::new(), mpsc::channel().0)),
    ("store", store),
  ];
  let engine = Engine::boot(record, ears).unwrap();
  let most = furb_heap::most() - before;
  drop(engine);
  // The sandbox holds the entries, the journal and each word that runs again, about four times the
  // record, and a list of the host held through the replay is a fifth.
  assert!(2 * most < 9 * read, "the boot held {most} bytes at once for a record of {read} bytes");
}
