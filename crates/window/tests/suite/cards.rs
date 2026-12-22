//! The list of cards and the home, on a real daemon whose lives a peer of the test drives.

#![cfg(test)]

use std::{fs, path::Path, time::Duration};

use furb::skill::Places;
use furb_host::protocol::Verb;
use furb_window::{Options, System, open};
use jiff::tz::TimeZone;
use opentui::testing::TestApp;

use crate::{
  daemon::{ANSWERS, ASKS, Daemon, Hold, PATIENCE, Peer, WORKS, aged},
  screens::screen,
};

/// The second of the clock of each window of a test: 09:12 of the first day of 2026. Each life of
/// a test stands since a later second, so it shows no age, and a record of a test is as old as its
/// test makes it.
pub(crate) const CLOCK: u64 = 1_767_258_720;
const HOUR: u64 = 3600;

/// A window of 100 columns and 30 rows, as the design draws each screen.
pub(crate) fn app() -> TestApp {
  TestApp::new(100, 30)
}

/// The options of a window of a test, beside the file that it keeps: the folder of that file is
/// its home, with no link in it as the World writes a path, so a folder shows the same from `~` on
/// each system and in each run. The system of the client is macOS, so a capture shows the same keys
/// on each runner.
pub(crate) fn options(kept: &Path) -> Options {
  let home = kept.parent().map(|one| dunce::canonicalize(one).unwrap_or_else(|_| one.to_owned()));
  // No test starts the speech of the build, which would download its model.
  let listen = home.as_ref().map(|one| one.join("no-speech"));
  Options {
    folder: home.clone().unwrap_or_default().join("furb-try"),
    // No test reads the configs of the operator, which would start the window parts of his kits.
    places: Places { config: home.clone().unwrap_or_default().join("config"), home: home.clone() },
    home,
    kept: kept.to_owned(),
    zone: TimeZone::UTC,
    clock: || CLOCK * 1000,
    still: false,
    system: System::MacOs,
    browse: |_| Ok(()),
    edit: |_| Ok(()),
    program: None,
    reloaded: false,
    resume: None,
    tailnet: None,
    listen,
  }
}

/// The frame of a window once it shows a text.
pub(crate) fn shows(app: &TestApp, text: &str) -> String {
  let shown = app.wait_until(PATIENCE, || app.text().contains(text));
  assert!(shown, "the window never showed {text:?}:\n{}", app.text());
  app.text()
}

/// The row of a window that shows a text, read in the frame that shows it: each read of the text
/// draws a new frame, after the frames of the daemon that came, and a card whose state changes
/// there takes a shorter title, as one that waits for a model.
pub(crate) fn row(app: &TestApp, text: &str) -> u16 {
  let mut at = None;
  let shown = app.wait_until(PATIENCE, || {
    at = app.text().lines().position(|line| line.contains(text));
    at.is_some()
  });
  assert!(shown, "the window never showed {text:?}:\n{}", app.text());
  u16::try_from(at.expect("the frame that ended the wait shows the text")).unwrap()
}

#[test]
fn the_first_frame_shows_the_cards_that_the_window_kept_then_each_machine_answers() {
  let first = app();
  let mut daemon = Daemon::bound(&first);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("gate.jsonl"), true);
  peer.said(&life, "remove the gate from the engine");
  let kept = daemon.file("cards.json");
  open(&first, vec![daemon.machine("mac")], options(&kept));
  shows(&first, "remove the gate from…     • now");
  // The window writes its cards a moment after it heard them.
  assert!(!kept.exists());
  first.advance(Duration::from_secs(1));
  assert!(kept.is_file());

  // A second window opens while its machine does not answer: its first frame holds the card,
  // with the hour at which the first window heard it.
  let second = app();
  let mut later = Daemon::bound(&second);
  open(&second, vec![later.machine("mac")], options(&kept));
  let frame = second.text();
  assert!(frame.contains("remove the gate…    as of 09:12"), "{frame}");
  // The machine then answers for itself: it holds no record, so the card goes.
  later.served();
  let frame = shows(&second, "No thread yet in this project.");
  assert!(!frame.contains("remove the gate"), "{frame}");
}

/// Two windows of one machine keep the same file of cards. The temporary file of another window
/// that writes it at the same moment stands beside it, and the cards of this window still take
/// their place.
#[test]
fn a_window_keeps_its_cards_while_another_window_writes_the_same_file() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("gate.jsonl"), true);
  peer.said(&life, "remove the gate from the engine");
  let kept = daemon.file("cards.json");
  fs::create_dir_all(kept.with_extension("new")).unwrap();
  open(&app, vec![daemon.machine("mac")], options(&kept));
  shows(&app, "remove the gate from…     • now");
  app.advance(Duration::from_secs(1));
  assert!(kept.is_file(), "{}", app.text());
}

#[test]
fn a_card_changes_its_state_at_once_and_its_place_once_the_hand_is_away() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let fold = peer.opened(&sessions.join("fold.jsonl"), true);
  peer.said(&fold, &format!("which fold reads the whole record\n{WORKS}"));
  let life = peer.opened(&sessions.join("bench.jsonl"), true);
  let prompt = peer.said(&life, &format!("run the bench of replay\n{WORKS}"));
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  shows(&app, "which fold reads");
  // Both work, so the newest one stands first, or the first by its title within one second.
  let first = |frame: &str| {
    let at = |title: &str| frame.lines().position(|line| line.contains(title));
    at("run the bench") < at("which fold reads")
  };
  assert!(first(&shows(&app, "run the bench")), "{}", app.text());

  // The hand is on the list when the thread stops: the card says so at its place.
  app.hover(80, 12);
  peer.ask(Verb::Cancel { life, act: prompt, why: None });
  let stopped = "run the bench of…       Stopped";
  let frame = shows(&app, stopped);
  assert!(first(&frame), "{frame}");
  app.advance(Duration::from_millis(1499));
  let frame = app.text();
  assert!(first(&frame) && frame.contains(stopped), "{frame}");
  // The hand was away for a second and a half: the card goes under the one that works.
  app.advance(Duration::from_millis(1));
  let frame = app.text();
  assert!(!first(&frame) && frame.contains(stopped), "{frame}");
}

#[test]
fn a_machine_that_does_not_answer_holds_nothing_back_and_the_list_says_so_after_a_moment() {
  let app = app();
  let mut here = Daemon::bound(&app);
  let sessions = here.project("furb");
  here.served();
  let mut peer = here.peer();
  let life = peer.opened(&sessions.join("gate.jsonl"), true);
  peer.said(&life, "remove the gate from the engine");
  // A second machine takes the dial of the window and never answers it.
  let mut far = Daemon::bound(&app);
  open(&app, vec![here.machine("mac"), far.machine("studio")], options(&here.file("cards.json")));
  let frame = shows(&app, "remove the gate from…     • now");
  assert!(frame.contains("2 machines"), "{frame}");
  // A wait under 400 ms shows no loader.
  app.advance(Duration::from_millis(399));
  assert!(!app.text().contains("Dialing"));
  app.advance(Duration::from_millis(1));
  assert!(app.text().contains("⠴ Dialing studio"), "{}", app.text());
  // The machine is gone: the list says so, and the card of the other machine stands.
  far.lost();
  let frame = shows(&app, "studio offline");
  assert!(frame.contains("remove the gate from…     • now"), "{frame}");
  assert!(frame.contains("studio is offline: the daemon closed the connection"), "{frame}");
}

#[test]
fn the_first_run_says_what_the_window_is_for() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  daemon.project("furb-try");
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  // Nothing says that no thread stands before the machine said so. The daemon answers only once
  // it is served, since a daemon that is served answers on its own threads before any frame.
  assert!(!app.text().contains("No thread yet"), "{}", app.text());
  daemon.served();
  shows(&app, "No thread yet in this project.");
  // The launcher names the model of a new session once the machine gave its models.
  shows(&app, "opus  high");
  screen("first-run", &app);
}

/// The cards of a machine that is gone, which a window kept: one session of it worked with no
/// view.
fn studio(kept: &Path) {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb-cloud");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("night.jsonl"), false);
  peer.said(&life, &format!("run the bench of replay each night\n{WORKS}"));
  open(&app, vec![daemon.machine("studio")], options(kept));
  shows(&app, "FC furb-cloud");
  app.advance(Duration::from_secs(1));
}

/// A machine at a start: five sessions of two projects were left at rest some hours ago, one with a
/// thread that the operator paused. One of them works again with no view, one more session asks
/// him, and one failed. The peer holds the views of the two last.
fn started(daemon: &mut Daemon) -> Peer {
  let (furb, photos) = (daemon.project("furb"), daemon.project("photowroom"));
  daemon.served();
  let mut peer = daemon.peer();
  let works = |title: &str| format!("{title}\n{WORKS}");
  let time = peer.rested(&furb.join("time.jsonl"), &works("where does the time go"), None);
  let gate = peer.rested(&furb.join("gate.jsonl"), "remove the gate from the engine", None);
  let seen = Some(Hold::Seen);
  let bench = peer.rested(&photos.join("bench.jsonl"), "which fold reads the whole record", seen);
  let queue = peer.rested(&photos.join("queue.jsonl"), &works("which key sends the queue"), None);
  let paused = Some(Hold::Paused);
  let ground =
    peer.rested(&furb.join("ground.jsonl"), &works("Ground the branch on the carrier"), paused);
  aged(&time, CLOCK, 11 * HOUR);
  aged(&gate, CLOCK, 5 * HOUR);
  aged(&bench, CLOCK, 48 * HOUR);
  aged(&queue, CLOCK, 11 * HOUR + 120);
  aged(&ground, CLOCK, 11 * HOUR + 120);
  peer.opened(&photos.join("queue.jsonl"), false);
  let scope = peer.opened(&furb.join("scope.jsonl"), true);
  peer.said(&scope, &format!("TUI scope for the new window\n{ASKS}"));
  let debug = peer.opened(&furb.join("debug.jsonl"), true);
  let failed = peer.said(&debug, &works("Debug stuck TUI after merge"));
  let refusal = r#"{"is": "Refused", "args": ["the model is out of reach"]}"#.to_owned();
  peer.ask(Verb::Close { life: debug, act: failed, value: refusal });
  peer
}

#[test]
fn the_start_shows_what_waits_and_what_worked_while_no_window_was_open() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let _peer = started(&mut daemon);
  let kept = daemon.file("cards.json");
  studio(&kept);
  let mut far = Daemon::bound(&app);
  open(&app, vec![daemon.machine("mac"), far.machine("studio")], options(&kept));
  far.lost();
  shows(&app, "studio offline");
  shows(&app, "✗ Failed");
  shows(&app, " Resolved 1");
  screen("start", &app);

  // The keys of the list: the next thread that needs him, the next card, and the resolved
  // threads, which a click on their head shows.
  app.press("alt+a");
  app.press("ctrl+x");
  app.press("j");
  // The page of the thread that opened came: it holds the second line of its message, which no
  // card holds.
  shows(&app, "┃ (the model works on it)");
  // The box of the context of the open thread takes the foot of the list, so the list scrolls to
  // its end to show the head of the resolved threads.
  let end = app.wait_until(PATIENCE, || {
    app.scroll(70, 10, true);
    app.text().contains(" Resolved 1 ▸")
  });
  assert!(end, "{}", app.text());
  app.click(70, row(&app, " Resolved 1 ▸"));
  app.hover(70, row(&app, "where does the time go"));
  screen("start-selected", &app);

  // Under 100 columns the list stands over the home, on a key.
  app.resize(80, 30);
  screen("start-narrow", &app);
  app.press("ctrl+x");
  app.press("l");
  screen("start-narrow-list", &app);
}

#[test]
fn a_session_starts_on_a_machine_of_the_tailnet_that_the_window_finds_and_the_launcher_picks() {
  let app = app();
  let mut here = Daemon::bound(&app);
  here.project("furb");
  here.served();
  // The second machine stands on the tailnet, where Tailscale names it and names the operator by
  // a login, and the window finds it there with no word of the operator.
  let mut far = Daemon::bound(&app);
  let lab = far.project("lab");
  let tailnet = Some(far.tailed("studio", "demo@github"));
  far.peer().rested(&lab.join("first.jsonl"), &format!("set up the lab\n{ANSWERS}"), None);
  let options = Options { tailnet, ..options(&here.file("cards.json")) };
  open(&app, vec![here.machine("mac")], options);
  shows(&app, "set up the lab");
  app.press("ctrl+x");
  app.press("h");
  shows(&app, "Search a machine");
  app.type_text("studio");
  // The machine offers its project once it told its projects, which come after its cards.
  let row = |line: &str| line.contains("▌studio") && line.trim_end().ends_with(" lab");
  let offered = app.wait_until(PATIENCE, || app.text().lines().any(row));
  assert!(offered, "{}", app.text());
  app.press("enter");
  shows(&app, "studio ▾   LA lab ▾");
  app.paste(&format!("plan the week {ANSWERS}"));
  app.press("enter");
  let frame = shows(&app, "Two stages hold most");
  assert!(frame.contains("lab"), "{frame}");
  // The session runs on that machine, in its project, and the machine of the window holds none.
  let records = fs::read_dir(&lab).unwrap().flatten();
  let records = records.filter(|one| one.path().extension().is_some_and(|ext| ext == "jsonl"));
  assert_eq!(records.count(), 2, "{frame}");
  // The capture waits for the thread to rest, so it shows no loader at a moment of its turn.
  shows(&app, "✓ Resolved");
  screen("cards-tailnet", &app);
}

#[test]
fn a_session_starts_on_a_machine_that_the_window_reaches_by_tls() {
  let app = app();
  let mut here = Daemon::bound(&app);
  here.project("furb");
  here.served();
  // The second machine stands on another network, where the window reaches it by TLS and its
  // daemon names the operator by the certificate of the window.
  let mut far = Daemon::bound(&app);
  let lab = far.project("lab");
  let studio = far.certified("studio");
  far.peer().rested(&lab.join("first.jsonl"), &format!("set up the lab\n{ANSWERS}"), None);
  open(&app, vec![here.machine("mac"), studio], options(&here.file("cards.json")));
  shows(&app, "set up the lab");
  app.press("ctrl+x");
  app.press("h");
  shows(&app, "Search a machine");
  app.type_text("studio");
  let row = |line: &str| line.contains("▌studio") && line.trim_end().ends_with(" lab");
  let offered = app.wait_until(PATIENCE, || app.text().lines().any(row));
  assert!(offered, "{}", app.text());
  app.press("enter");
  shows(&app, "studio ▾   LA lab ▾");
  app.paste(&format!("plan the week {ANSWERS}"));
  app.press("enter");
  shows(&app, "Two stages hold most");
  // The session runs on that machine, in its project.
  let records = fs::read_dir(&lab).unwrap().flatten();
  let records = records.filter(|one| one.path().extension().is_some_and(|ext| ext == "jsonl"));
  assert_eq!(records.count(), 2, "{}", app.text());
}
