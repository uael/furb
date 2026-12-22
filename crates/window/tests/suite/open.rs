//! The open of a session at rest from its card, on a real daemon whose model answers from a script.
//! A test holds an open at the catalog of its models until it makes a file, so the clock of the
//! window, which the test moves, says how long the open took.
#![expect(clippy::string_slice, reason = "a panic is how a test fails")]
#![cfg(test)]

use std::{
  env,
  fs::{self, File},
  path::{Path, PathBuf},
  process::{self, Command},
  time::Duration,
};

use furb_host::protocol::{Answer, Verb};
use furb_window::{Options, Stood, open, tokens::AWAY};
use opentui::testing::TestApp;

use crate::{
  cards::{app, options, row, shows},
  daemon::{ANSWERS, Daemon, PATIENCE},
  screens::screen,
};

// What only the tests of a session at rest use, which run on unix alone.
#[cfg(unix)]
use crate::{
  cards::CLOCK,
  daemon::aged,
  thread::{at, clicked},
};
#[cfg(unix)]
use opentui::style::Color;

/// The columns of the left side of the window, at the left of the list.
const LEFT: usize = 61;

/// The message of the thread of a session at rest, whose first line is its title.
pub(crate) fn message(title: &str) -> String {
  format!("{title}\n{ANSWERS}")
}

/// The options of a window in the project of its daemon, whose home folder is the folder of that
/// daemon, so a path of a record shows the same in each run.
pub(crate) fn homed(daemon: &Daemon) -> Options {
  let (folder, home) = (daemon.file("furb"), daemon.file("furb").parent().map(PathBuf::from));
  Options { folder, home, ..options(&daemon.file("cards.json")) }
}

/// A machine with sessions at rest, one for each title, whose model answered the one thread of
/// each: its daemon, which holds each open that a window asks, and the file that lets the opens
/// go. The window shows their cards, each record a second newer than the one before it, so the
/// list gives them one order whatever the second at which each life ended.
#[cfg(unix)]
fn resting(app: &TestApp, titles: &[&str]) -> (Daemon, PathBuf) {
  let mut daemon = Daemon::bound(app);
  daemon.project("furb");
  let go = daemon.holding();
  daemon.served();
  let mut peer = daemon.peer();
  for (at, title) in titles.iter().enumerate() {
    let life = peer.rested(&record(&daemon, at), &message(title), None);
    aged(&life, CLOCK, u64::try_from(titles.len() - at).unwrap());
  }
  open(app, vec![daemon.machine("mac")], homed(&daemon));
  // The daemon ends once it holds no peer and no life, so the peer of the test goes only once the
  // window holds the daemon and its cards.
  for title in titles {
    row(app, &title[..15]);
  }
  drop(peer);
  (daemon, go)
}

/// The record of a session at rest of a machine, by its place among the titles of the machine.
#[cfg(unix)]
pub(crate) fn record(daemon: &Daemon, at: usize) -> PathBuf {
  daemon.file("furb").join(".furb").join("sessions").join(format!("rest{at}.jsonl"))
}

/// The open of the thread that shows read its record whole, which it does once the catalog holds
/// it, so neither its row nor its card shows a share. The stage of the read and its end come as two
/// frames, which a loaded machine tells after a frame with neither.
#[cfg(unix)]
fn read_whole(app: &TestApp) {
  let whole = || {
    let text = app.text();
    text.contains("Opening · asks for the models") && !text.contains('%')
  };
  assert!(app.wait_until(PATIENCE, whole), "{}", app.text());
}

/// The card of a thread clicked.
pub(crate) fn card(app: &TestApp, title: &str) {
  app.click(80, row(app, &title[..15]));
}

/// The rows of the left side of a frame, with no blank at their end, which the list beside them
/// pads.
fn left(app: &TestApp) -> Vec<String> {
  let left = |line: &str| line.chars().take(LEFT).collect::<String>().trim_end().to_owned();
  app.text().lines().map(left).collect()
}

#[test]
fn a_session_whose_daemon_ended_opens_in_a_window_of_a_new_daemon_and_shows_the_same_thread() {
  let title = "remove the gate from the engine";
  let first = app();
  let mut daemon = Daemon::bound(&first);
  let sessions = daemon.project("furb");
  daemon.served();
  let record = sessions.join("gate.jsonl");
  let mut peer = daemon.peer();
  peer.rested(&record, &message(title), None);
  open(&first, vec![daemon.machine("mac")], homed(&daemon));
  card(&first, title);
  shows(&first, "Two stages hold most");
  // The window says that he read the end of the thread, and the record keeps it once its card
  // tells it.
  first.advance(AWAY);
  shows(&first, "Resolved 1");
  let before = left(&first);
  // The daemon ends with the app whose runtime serves it, and its lives with it.
  drop((peer, first));
  let second = app();
  daemon.again(&second);
  daemon.served();
  let free = || File::open(lease(&record)).is_ok_and(|lease| lease.try_lock().is_ok());
  assert!(second.wait_until(PATIENCE, free), "the life of the first daemon keeps its record");
  open(&second, vec![daemon.machine("mac")], homed(&daemon));
  // So the thread stands with the resolved ones.
  second.click(80, row(&second, "Resolved 1"));
  // A press on the row under it in less time would select a word, as a double click does.
  second.advance(Duration::from_secs(1));
  card(&second, title);
  shows(&second, "Two stages hold most");
  assert_eq!(left(&second), before);
  screen("open-stood", &second);
}

#[test]
fn a_window_dials_its_machine_again_after_a_handover_and_its_thread_comes_back_where_he_read() {
  let title = "remove the gate from the engine";
  let (app, host, upgraded) = (app(), app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let record = sessions.join("gate.jsonl");
  let mut peer = daemon.peer();
  peer.rested(&record, &message(title), None);
  open(&app, vec![daemon.machine("mac")], homed(&daemon));
  card(&app, title);
  shows(&app, "Two stages hold most");
  app.advance(AWAY);
  shows(&app, "Resolved 1");
  let before = left(&app);
  // A daemon of a new build takes the place of the one that runs, which closes each window: the
  // window dials the machine again, and the life of its thread opens there again.
  daemon.upgraded(&upgraded);
  assert!(app.wait_until(PATIENCE, || daemon.watched()), "{}", app.text());
  shows(&app, "This computer");
  assert_eq!(left(&app), before);
}

/// While the machine is away, the input keeps his words, and they go once he sends them after it
/// answers again. The end of the runtime that serves a daemon closes its peers on unix; the test
/// of a handover proves the return of the window on each system.
#[cfg(unix)]
#[test]
fn while_the_machine_is_away_the_input_keeps_his_words_until_it_answers() {
  let title = "remove the gate from the engine";
  let (app, host, again) = (app(), app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let record = sessions.join("gate.jsonl");
  let mut peer = daemon.peer();
  peer.rested(&record, &message(title), None);
  open(&app, vec![daemon.machine("mac")], homed(&daemon));
  card(&app, title);
  shows(&app, "Two stages hold most");
  // The daemon ends with the app whose runtime serves it, and its lives with it.
  drop((peer, host));
  shows(&app, "mac offline");
  app.paste("and the seed?");
  app.press("enter");
  let frame = shows(&app, "mac is away, so nothing went");
  assert!(frame.contains("┃ and the seed?") && frame.contains("Two stages hold most"), "{frame}");
  let free = || File::open(lease(&record)).is_ok_and(|lease| lease.try_lock().is_ok());
  assert!(app.wait_until(PATIENCE, free), "the life of the first daemon keeps its record");
  daemon.back(&again);
  daemon.served();
  shows(&app, "This computer");
  app.press("enter");
  let mut peer = daemon.peer();
  let life = record.display().to_string();
  let said = || {
    let Answer::Cards(cards) = peer.ask(Verb::Cards) else { return false };
    let Some(card) = cards.into_iter().find(|card| card.life == life) else { return false };
    let page = Verb::Thread {
      life: life.clone(),
      thread: card.thread.prompt.to_string(),
      before: None,
      limit: 5,
      at: None,
    };
    // The card can stand before the life that the window opens again lives, which refuses a page.
    matches!(peer.tried(page), Ok(Answer::Page(page)) if page.exchanges.iter().any(|one| one.text == "and the seed?"))
  };
  assert!(app.wait_until(PATIENCE, said), "{}", app.text());
}

/// The file whose lock is the lease of a record.
pub(crate) fn lease(record: &Path) -> PathBuf {
  record.with_extension("jsonl.lock")
}

#[cfg(unix)]
#[test]
fn an_open_that_ends_under_400_ms_shows_no_bar_and_its_page_takes_the_rows_of_the_card() {
  let title = "remove the gate from the engine";
  let app = app();
  let (_daemon, go) = resting(&app, &[title]);
  card(&app, title);
  // The first frame shows the head, and the message of the thread as its card holds it.
  let frame = shows(&app, &format!("┃ {title}"));
  assert!(!frame.contains("Opening"), "{frame}");
  screen("open-first", &app);
  app.advance(Duration::from_millis(399));
  File::create(&go).unwrap();
  let mut bar = false;
  let page = app.wait_until(PATIENCE, || {
    let frame = app.text();
    bar |= frame.contains("Opening");
    frame.contains("Two stages hold most")
  });
  assert!(page && !bar, "{}", app.text());
}

#[cfg(unix)]
#[test]
fn the_head_names_the_stage_of_an_open_and_counts_its_seconds_then_shows_each_stage_after_5_s() {
  let title = "remove the gate from the engine";
  let app = app();
  let (daemon, go) = resting(&app, &[title]);
  card(&app, title);
  shows(&app, &format!("┃ {title}"));
  app.advance(Duration::from_millis(400));
  shows(&app, "Opening · asks for the models");
  app.advance(Duration::from_millis(600));
  shows(&app, "1.0 s");
  // The record is read whole, and the open waits for the catalog: the card says that it opens,
  // with no share.
  let whole = |frame: String| frame.lines().any(|line| line.trim_end().ends_with("⠹ Opening ▌"));
  assert!(app.wait_until(PATIENCE, || whole(app.text())), "{}", app.text());
  screen("open-bar", &app);
  app.advance(Duration::from_secs(4));
  let frame = shows(&app, "5.0 s");
  // The row of the open, then the row of each stage: the read, which counts the bytes of the
  // record, and the wait for the catalog. The record holds the paths of the folder of the test, so
  // its size differs on each system, and the rows stand here in place of a capture. The machine
  // tells the second stage before or after the clock of the test moves, so no time of it stands
  // here.
  let bytes = fs::metadata(record(&daemon, 0)).unwrap().len();
  let rows: Vec<String> = left(&app)[1..4].iter().map(|row| row.trim_end().to_owned()).collect();
  let read = format!("    ✓ reads the record{:>27}", format!("{} KB", (bytes + 500) / 1000));
  assert_eq!(rows[0], format!("  Opening · asks for the models{:>28}", "5.0 s"), "{frame}");
  assert!(
    rows[1].starts_with(&read) && rows[2].starts_with("    ⠹ asks for the models"),
    "{frame}"
  );
  // Past its bound of 15 seconds, the row of the open takes the color of attention.
  app.advance(Duration::from_secs(11));
  let frame = shows(&app, "16 s, over 15 s");
  let opening = app.render();
  let (x, y) = at(&app, "Opening ·", 0);
  let cell = usize::from(y) * opening.width as usize + usize::from(x);
  assert_eq!(opening.cells[cell].fg, Color::hex(0x76_99fe), "{frame}");
  // The bar goes when the page comes, with no time of its own.
  File::create(&go).unwrap();
  let frame = shows(&app, "Two stages hold most");
  assert!(!frame.contains("Opening"), "{frame}");
}

#[cfg(unix)]
#[test]
fn a_first_message_says_how_far_the_open_of_its_session_stands_until_its_model_works() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  daemon.project("furb");
  let go = daemon.holding();
  daemon.served();
  open(&app, vec![daemon.machine("mac")], homed(&daemon));
  shows(&app, "Ask for a change");
  app.paste(&message("where does the time go"));
  app.press("enter");
  // The row of hints says at once what the message waits for, then for how long.
  shows(&app, " Opening · asks for the models");
  app.advance(Duration::from_secs(3));
  shows(&app, " Opening 3 s · asks for the models");
  screen("open-message", &app);
  File::create(&go).unwrap();
  let frame = shows(&app, "A reply opens this thread again");
  assert!(frame.contains("Two stages hold most"), "{frame}");
}

#[cfg(unix)]
#[test]
fn a_message_written_while_the_session_opens_goes_once_it_stands_and_gets_its_answer() {
  let title = "remove the gate from the engine";
  let app = app();
  let (_daemon, go) = resting(&app, &[title]);
  card(&app, title);
  app.advance(Duration::from_secs(1));
  let frame = shows(&app, "┃ Your message goes once the session is open");
  assert!(frame.contains("⎋ back"), "{frame}");
  app.paste(&format!("and the replay {ANSWERS}"));
  app.press("enter");
  shows(&app, "┃ and the replay");
  File::create(&go).unwrap();
  shows(&app, "3  found = 2");
}

#[cfg(unix)]
#[test]
fn an_escape_goes_back_while_it_opens_and_the_same_card_joins_the_same_open() {
  let (gate, time) = ("remove the gate from the engine", "where does the time of a resume go");
  let app = app();
  let (_daemon, go) = resting(&app, &[gate, time]);
  card(&app, gate);
  app.advance(Duration::from_secs(1));
  shows(&app, "1.0 s");
  read_whole(&app);
  app.press("escape");
  let frame = shows(&app, "go to anything");
  assert!(frame.contains("Opening"), "the open goes on:\n{frame}");
  // A second open runs beside the first.
  card(&app, time);
  app.advance(Duration::from_secs(1));
  let frame = shows(&app, &format!("furb · {}", &time[..20]));
  // The head of the thread, and the card of each open.
  assert_eq!(frame.matches(" Opening").count(), 3, "{frame}");
  read_whole(&app);
  app.press("escape");
  screen("open-home", &app);
  // The first card again: its open counts from its first ask.
  card(&app, gate);
  shows(&app, "2.0 s");
  File::create(&go).unwrap();
  shows(&app, "Two stages hold most");
}

#[cfg(unix)]
#[test]
fn an_open_that_fails_says_why_and_how_to_go_back_and_loses_no_draft() {
  let title = "remove the gate from the engine";
  let app = app();
  let (daemon, _) = resting(&app, &[title]);
  // Another holder owns the lease of the record, so the daemon refuses the open at once.
  let owner = File::create(lease(&record(&daemon, 0))).unwrap();
  owner.try_lock().unwrap();
  card(&app, title);
  app.advance(Duration::from_secs(1));
  let frame = shows(&app, "The record stays as it was.");
  assert!(frame.contains("Another process owns"), "{frame}");
  assert!(!frame.contains("Opening"), "{frame}");
  // A message to the thread is refused the same way, and comes back to the input whole. The
  // thread shows it while its open goes, under the input that is empty and says what a reply
  // does, so the wait is for the input that holds it.
  app.paste("and the replay");
  app.press("enter");
  let back = app.wait_until(PATIENCE, || {
    let frame = app.text();
    frame.contains("┃ and the replay") && !frame.contains("A reply opens this thread again")
  });
  assert!(back, "the message never came back to the input:\n{}", app.text());
  assert!(app.text().contains("Another process owns"), "{}", app.text());
  // The machine says that no life holds the record: the card rests again.
  shows(&app, "• now");
  screen("open-failed", &app);
  // The way back takes a click, as its key does, and lights under the pointer.
  clicked(&app, "⎋ back", 0, 0);
  shows(&app, "go to anything");
}

#[test]
fn a_session_that_a_life_holds_opens_with_no_bar_and_its_other_window_goes_on() {
  let title = "remove the gate from the engine";
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("gate.jsonl"), true);
  let prompt = peer.said(&life, &message(title));
  open(&app, vec![daemon.machine("mac")], homed(&daemon));
  card(&app, title);
  app.advance(Duration::from_secs(1));
  let frame = shows(&app, "Two stages hold most");
  assert!(!frame.contains("Opening"), "{frame}");
  // The other window of the life says one more message in the thread, which this one shows.
  let message = format!("and the replay {ANSWERS}");
  let reply = Verb::Prompt { life, shape: "None".to_owned(), message, to: None, on: Some(prompt) };
  assert!(matches!(peer.ask(reply), Answer::Act(_)));
  shows(&app, "┃ and the replay");
  shows(&app, "3  found = 2");
}

/// A session whose record stands before the stable cut opens in no life: the window still reads
/// its thread, says why it ended with no work that moves, and takes no message for it.
#[cfg(unix)]
#[test]
fn a_session_that_a_fault_ended_shows_its_thread_and_why_and_takes_no_message() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  daemon.project("furb");
  daemon.served();
  let before = Path::new(env!("CARGO_MANIFEST_DIR")).join("../../tests/replay/speaker.jsonl");
  fs::copy(before, record(&daemon, 0)).unwrap();
  open(&app, vec![daemon.machine("mac")], homed(&daemon));
  // Its cards rest with the resolved ones, which a click on their head unfolds, and each says
  // that the window only reads it.
  shows(&app, "Resolved 4 ▸");
  clicked(&app, "Resolved 4 ▸", 0, 0);
  clicked(&app, "read only", 0, 0);
  shows(&app, "1  b = await bash('echo a')");
  let frame = shows(&app, "The window reads this session and sends it nothing.");
  let left: Vec<String> = frame.lines().map(|line| line.chars().take(LEFT).collect()).collect();
  assert_eq!(
    left[1].trim_end(),
    "  The record comes from a build before the stable cut of",
    "{frame}"
  );
  assert!(frame.contains("The window sends nothing to this session"), "{frame}");
  // The thread shows no work and no button that resolves it; the list beside it keeps its parts.
  let left = left.join("\n");
  assert!(!left.contains("Working") && !left.contains("Resolve"), "{frame}");
  app.paste("Run it.");
  app.press("enter");
  shows(&app, "Nothing went: the record comes from");
}

#[cfg(unix)]
#[test]
fn a_session_that_opens_holds_back_no_message_to_another_session() {
  let (slow, quick) = ("remove the gate from the engine", "run the bench of the replay");
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  let go = daemon.holding();
  daemon.served();
  let mut peer = daemon.peer();
  let (gate, bench) = (sessions.join("gate.jsonl"), sessions.join("bench.jsonl"));
  peer.rested(&gate, &message(slow), None);
  let life = peer.opened(&bench, true);
  peer.said(&life, &message(quick));
  open(&app, vec![daemon.machine("mac")], homed(&daemon));
  let took = |record: &Path, text: &str| {
    app.wait_until(PATIENCE, || fs::read_to_string(record).unwrap_or_default().contains(text))
  };
  // The life of the first thread opens on a claude command line that waits, and his message too.
  card(&app, slow);
  app.paste("and the seed?");
  app.press("enter");
  shows(&app, "┃ and the seed?");
  // The life of the other thread stands, so it takes his next message at once.
  card(&app, quick);
  shows(&app, "Two stages hold most");
  app.paste("and the boot?");
  app.press("enter");
  assert!(took(&bench, "and the boot?"), "{}", app.text());
  // The open that waits ends by a bound of its own, after which both messages go in any window: the
  // first one must still wait here.
  let first = fs::read_to_string(&gate).unwrap();
  assert!(!first.contains("and the seed?"), "the second message went only after the first");
  fs::write(go, "").unwrap();
  assert!(took(&gate, "and the seed?"), "{}", app.text());
}

#[test]
fn a_window_gives_its_place_to_a_new_build_of_its_program_where_it_stood() {
  const OTHER: &str = "FURB_OTHER_CARDS";
  let other = env::var_os(OTHER);
  let (title, draft) = if other.is_some() {
    ("inspect the other chain", "and the model?")
  } else {
    ("remove the gate from the engine", "and the seed?")
  };
  let (first, host, second) = (app(), app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  peer.rested(&sessions.join("gate.jsonl"), &message(title), None);
  let program = daemon.file("furb-window");
  fs::write(&program, "the build before").unwrap();
  let mut options = homed(&daemon);
  if let Some(cards) = &other {
    options.kept = cards.into();
  }
  let watched = Options { program: Some(program.clone()), ..options.clone() };
  open(&first, vec![daemon.machine("mac")], watched);
  card(&first, title);
  shows(&first, "Two stages hold most");
  first.paste(draft);
  // A build replaces the program, and the window gives its place once the program holds still.
  let stood = Stood::file(&options.kept, process::id());
  first.advance(Duration::from_secs(2));
  assert!(!stood.exists());
  fs::copy(env!("CARGO_BIN_EXE_furb-window"), &program).unwrap();
  first.advance(Duration::from_secs(1));
  first.advance(Duration::from_secs(1));
  assert!(stood.is_file());
  // The peer of the test stays: the daemon of a machine waits for the new build for its grace, and
  // the daemon of the test, which has none, would end with its last peer before a slow open of the
  // new build dials it.
  drop(first);
  // A second process with the same cache reloads before this window takes its place back.
  if other.is_none() {
    let test = "open::a_window_gives_its_place_to_a_new_build_of_its_program_where_it_stood";
    let child = Command::new(env::current_exe().unwrap())
      .args([test, "--exact", "--nocapture"])
      .env(OTHER, &options.kept)
      .env("FURB_RELOADED", format!("pid:{}", process::id()))
      .output()
      .unwrap();
    let out = String::from_utf8_lossy(&child.stdout) + String::from_utf8_lossy(&child.stderr);
    assert!(child.status.success() && out.contains("1 passed"), "{out}");
    assert!(stood.is_file(), "the second window took the place of the first");
  }
  // The new build opens where the window before stood: on its thread, with its draft.
  open(&second, vec![daemon.machine("mac")], Options { reloaded: true, ..options });
  shows(&second, "Two stages hold most");
  shows(&second, draft);
  assert!(!stood.exists());
  // A send of the draft says what the window before held.
  second.press("enter");
  shows(&second, &format!("┃ {draft}"));
}

#[test]
fn a_long_draft_comes_back_whole_in_the_window_of_the_new_build() {
  let title = "remove the gate from the engine";
  let (first, host, second) = (app(), app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  peer.rested(&sessions.join("gate.jsonl"), &message(title), None);
  let program = daemon.file("furb-window");
  fs::write(&program, "the build before").unwrap();
  let watched = Options { program: Some(program.clone()), ..homed(&daemon) };
  open(&first, vec![daemon.machine("mac")], watched);
  card(&first, title);
  shows(&first, "Two stages hold most");
  // A draft of many lines, each typed, as he writes a long message.
  for line in 1..=40 {
    first.type_text(&format!("the line {line} of a long draft that he wrote by hand"));
    first.press("shift+enter");
  }
  first.type_text("the last line of the draft");
  let stood = Stood::file(&homed(&daemon).kept, process::id());
  fs::copy(env!("CARGO_BIN_EXE_furb-window"), &program).unwrap();
  first.advance(Duration::from_secs(1));
  first.advance(Duration::from_secs(1));
  assert!(stood.is_file());
  drop(first);
  // The new build opens with the whole draft in its input, and the place of the window before
  // goes only once the draft stands there.
  open(&second, vec![daemon.machine("mac")], Options { reloaded: true, ..homed(&daemon) });
  shows(&second, "the last line of the draft");
  assert!(!stood.exists());
  second.press("enter");
  shows(&second, "┃ the last line of the draft");
  // The message that he sent is the whole draft, from its first line.
  let record = sessions.join("gate.jsonl");
  let said = || fs::read_to_string(&record).unwrap_or_default();
  let whole = second.wait_until(PATIENCE, || {
    let said = said();
    said.contains("the line 1 of a long draft") && said.contains("the last line of the draft")
  });
  assert!(whole, "{}", said());
}

#[test]
fn a_long_paste_of_a_draft_goes_whole_from_the_window_of_the_new_build() {
  let title = "remove the gate from the engine";
  let (first, host, second) = (app(), app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  peer.rested(&sessions.join("gate.jsonl"), &message(title), None);
  let program = daemon.file("furb-window");
  fs::write(&program, "the build before").unwrap();
  let watched = Options { program: Some(program.clone()), ..homed(&daemon) };
  open(&first, vec![daemon.machine("mac")], watched);
  card(&first, title);
  shows(&first, "Two stages hold most");
  let trace = (1..=40).map(|at| format!("frame {at} of the trace")).collect::<Vec<_>>().join("\n");
  first.paste(&trace);
  shows(&first, "≡ paste-1 · 40 lines");
  fs::copy(env!("CARGO_BIN_EXE_furb-window"), &program).unwrap();
  first.advance(Duration::from_secs(1));
  first.advance(Duration::from_secs(1));
  assert!(Stood::file(&homed(&daemon).kept, process::id()).is_file());
  drop(first);
  open(&second, vec![daemon.machine("mac")], Options { reloaded: true, ..homed(&daemon) });
  shows(&second, "≡ paste-1 · 40 lines");
  second.press("enter");
  let record = sessions.join("gate.jsonl");
  let whole = || fs::read_to_string(&record).unwrap_or_default().contains("frame 40 of the trace");
  assert!(second.wait_until(PATIENCE, whole), "{}", second.text());
}

#[cfg(unix)]
#[test]
fn a_new_build_waits_for_a_message_on_its_way_and_takes_one_that_never_went_as_its_draft() {
  let title = "remove the gate from the engine";
  let (app, host) = (app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  let go = daemon.holding();
  daemon.served();
  let mut peer = daemon.peer();
  peer.rested(&sessions.join("gate.jsonl"), &message(title), None);
  let program = daemon.file("furb-window");
  fs::write(&program, "the build before").unwrap();
  let watched = Options { program: Some(program.clone()), ..homed(&daemon) };
  open(&app, vec![daemon.machine("mac")], watched);
  card(&app, title);
  // The life of the thread opens on a claude command line that waits, so his message waits too.
  app.paste("and the seed?");
  app.press("enter");
  shows(&app, "┃ and the seed?");
  fs::copy(env!("CARGO_BIN_EXE_furb-window"), &program).unwrap();
  let stood = Stood::file(&homed(&daemon).kept, process::id());
  for _ in 0..3 {
    app.advance(Duration::from_secs(1));
  }
  assert!(!stood.exists(), "the window left with his message on its way");
  for _ in 0..60 {
    app.advance(Duration::from_secs(1));
  }
  let kept = fs::read_to_string(&stood).unwrap();
  assert!(kept.contains("and the seed?"), "{kept}");
  fs::write(go, "").unwrap();
}

#[test]
fn a_window_that_its_terminal_resumes_opens_where_it_stood_until_he_leaves_it() {
  let (title, draft) = ("remove the gate from the engine", "and the seed?");
  let (first, host, second) = (app(), app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  peer.rested(&sessions.join("gate.jsonl"), &message(title), None);
  let place = daemon.file("resume-1.json");
  let resumed = || Options { resume: Some(place.clone()), ..homed(&daemon) };
  open(&first, vec![daemon.machine("mac")], resumed());
  card(&first, title);
  shows(&first, "Two stages hold most");
  first.paste(draft);
  let kept = || fs::read_to_string(&place).unwrap_or_default().contains(draft);
  first.advance(Duration::from_secs(1));
  assert!(first.wait_until(PATIENCE, kept), "the window kept no place");
  // The terminal ends with no leave of the operator, as at a restart, and its place stays.
  drop(first);
  open(&second, vec![daemon.machine("mac")], resumed());
  shows(&second, "Two stages hold most");
  shows(&second, draft);
  // He leaves the window himself, so no later window opens there.
  second.press("ctrl+c");
  second.press("ctrl+d");
  second.press("ctrl+d");
  assert!(second.wait_until(PATIENCE, || !place.exists()), "{}", second.text());
}

/// The words of the last report of the Program Resume Protocol in what a program wrote to its
/// terminal: the keys of its body, none before the first report ends.
#[cfg(unix)]
fn reported(wrote: &[u8]) -> Vec<(String, String)> {
  let wrote = String::from_utf8_lossy(wrote);
  let Some((_, last)) = wrote.rsplit_once("\u{1b}]7577;") else { return Vec::new() };
  let Some(end) = last.find(['\u{1b}', '\u{7}']) else { return Vec::new() };
  let pair = |one: &str| one.split_once('=').map(|(key, value)| (key.into(), value.into()));
  last[..end].split(':').filter_map(pair).collect()
}

#[cfg(unix)]
#[test]
fn a_window_reports_the_command_that_resumes_it_and_no_program_that_it_starts_gets_the_token() {
  use opentui::pty::Pty;
  use std::{io::Write, os::unix::fs::PermissionsExt};
  const TOKEN: &str = "the-token-of-one-terminal-of-a-test";
  let app = app();
  let daemon = Daemon::bound(&app);
  // The window starts the program furb beside it as its daemon, which here writes what it was
  // given.
  let (program, furb) = (daemon.file("furb-window"), daemon.file("furb"));
  let given = daemon.file("given");
  fs::copy(env!("CARGO_BIN_EXE_furb-window"), &program).unwrap();
  fs::write(&furb, format!("#!/bin/sh\nenv > '{}'\n", given.display())).unwrap();
  fs::set_permissions(&furb, fs::Permissions::from_mode(0o755)).unwrap();
  let home = daemon.file("home");
  fs::create_dir_all(&home).unwrap();
  let mut command = Command::new(&program);
  command.current_dir(&home).env("HOME", &home).env("OSC7577_TOKEN", TOKEN);
  command.env("XDG_CACHE_HOME", home.join("cache")).env("XDG_CONFIG_HOME", home.join("config"));
  let wrote = daemon.file("wrote");
  let heard = File::create(&wrote).unwrap();
  let pty = Pty::spawn(&app, command, 100, 30).unwrap();
  pty.on_output(move |_, bytes| (&heard).write_all(bytes).unwrap());
  let read = || fs::read(&wrote).unwrap();
  let said = |key: &str| reported(&read()).into_iter().find(|one| one.0 == key).map(|one| one.1);
  let screen = || String::from_utf8_lossy(&read()).into_owned();
  assert!(app.wait_until(PATIENCE, || said("argv").is_some()), "no report: {:?}", screen());
  assert_eq!(said("pid"), Some(pty.pid().to_string()));
  assert_eq!(said("mac").map(|one| one.len()), Some(64));
  assert!(!screen().contains(TOKEN), "the window wrote the token to its terminal");
  assert!(app.wait_until(PATIENCE, || given.exists()), "the window started no daemon");
  let given = fs::read_to_string(&given).unwrap();
  assert!(!given.contains("OSC7577"), "the daemon of the window got the token");
  // He leaves the window himself, so its terminal keeps no command that brings it back.
  pty.write(b"\x04").unwrap();
  app.wait_until(Duration::from_millis(300), || false);
  pty.write(b"\x04").unwrap();
  assert!(app.wait_until(PATIENCE, || !pty.is_running()), "the window never left: {:?}", screen());
  assert_eq!(said("clear").as_deref(), Some("1"), "{:?}", screen());
}

#[test]
fn the_window_names_the_revision_and_the_time_of_its_build() {
  let said = Command::new(env!("CARGO_BIN_EXE_furb-window")).arg("--version").output().unwrap();
  assert!(said.status.success(), "{said:?}");
  let line = String::from_utf8(said.stdout).unwrap();
  let git = Command::new("git")
    .args(["rev-parse", "--short=12", "HEAD"])
    .current_dir(env!("CARGO_MANIFEST_DIR"))
    .output()
    .unwrap();
  let revision = if git.status.success() {
    String::from_utf8(git.stdout).unwrap().trim().to_owned()
  } else {
    "unknown".to_owned()
  };
  let words: Vec<&str> = line.split_whitespace().collect();
  assert_eq!(
    words[..4],
    ["furb-window", env!("CARGO_PKG_VERSION"), revision.as_str(), "built"],
    "{line}"
  );
  // The date and the time at which the build wrote the program.
  assert_eq!(words[4..].iter().map(|one| one.len()).collect::<Vec<_>>(), [10, 8], "{line}");
}

#[cfg(unix)]
#[test]
fn a_window_keeps_its_build_while_the_new_one_speaks_another_protocol_than_its_daemon() {
  use furb_host::protocol::PROTOCOL;
  use std::os::unix::fs::PermissionsExt;
  let title = "remove the gate from the engine";
  let (app, host) = (app(), app());
  let mut daemon = Daemon::bound(&host);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  peer.rested(&sessions.join("gate.jsonl"), &message(title), None);
  let program = daemon.file("furb-window");
  fs::write(&program, "the build before").unwrap();
  let watched = Options { program: Some(program.clone()), ..homed(&daemon) };
  open(&app, vec![daemon.machine("mac")], watched);
  // The cards show once the daemon welcomed the window, which names its protocol.
  card(&app, title);
  // A build of the window of the next protocol, while the daemon of this computer still speaks
  // this one and would refuse it.
  fs::write(&program, format!("#!/bin/sh\necho {}\n", PROTOCOL + 1)).unwrap();
  fs::set_permissions(&program, fs::Permissions::from_mode(0o755)).unwrap();
  for _ in 0..3 {
    app.advance(Duration::from_secs(1));
  }
  assert!(!Stood::file(&homed(&daemon).kept, process::id()).exists());
}

#[cfg(unix)]
#[test]
fn a_window_starts_no_handover_of_the_daemon_of_its_machine_on_a_new_build_of_furb() {
  use std::os::unix::fs::PermissionsExt;
  let (app, host) = (app(), app());
  let mut daemon = Daemon::bound(&host);
  daemon.served();
  // The program that serves the daemon writes each command that it was given.
  let (furb, asked) = (daemon.file("furb"), daemon.file("asked"));
  let wrote = |build: &str| {
    fs::write(&furb, format!("#!/bin/sh\n# {build}\necho \"$@\" >> '{}'\n", asked.display()))
      .unwrap();
    fs::set_permissions(&furb, fs::Permissions::from_mode(0o755)).unwrap();
  };
  wrote("the build of the test");
  open(&app, vec![daemon.served_by("mac", &furb)], homed(&daemon));
  let said = || fs::read_to_string(&asked).unwrap_or_default();
  let asks =
    |count: usize, within: Duration| app.wait_until(within, || said().lines().count() >= count);
  // The daemon runs the program of the test, not the program furb, and follows its own build: the
  // window starts no program, also once a new build of furb stands there.
  assert!(!asks(1, Duration::from_secs(2)), "{}", said());
  wrote("a later build, which is longer");
  assert!(!asks(1, Duration::from_secs(2)), "{}", said());
}
