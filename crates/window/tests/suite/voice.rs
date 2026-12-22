//! The voice of the operator in the input, on a program of the speech that says a script: a held
//! space bar writes what he says at the caret as he says it, and its release gives the final text.
//! The program is a script of the shell, so the suite runs on unix alone.
#![expect(clippy::unreachable, reason = "a panic is how a test fails")]
#![cfg(test)]
#![cfg(unix)]

use crate::yard;
use std::{fs, path::PathBuf, time::Duration};

use furb_host::protocol::{
  Answer, Effect, Frame, Gesture, Mount, Node, Shape, Tree, Verb, ViewEffect, ViewEvent,
};
use furb_window::{Options, open};
use opentui::{
  input::KeyEventKind,
  prelude::{KeyCode, KeyEvent, Modifiers},
  testing::TestApp,
};

use crate::{
  cards::{app, options, shows},
  daemon::{ANSWERS, Daemon, Peer},
  input::{credential, sent, typed},
  thread::clicked,
};

/// What the program of a test says: that it is ready, then for each record a level of the
/// microphone and two guesses of the text as he speaks, and the final text once the record stops.
const SAYS: &str = r#"#!/bin/sh
echo '{"ready":true}'
while read -r line; do
  case $line in
    start) echo '{"level":40}'; echo '{"text":"read the"}'; echo '{"text":"read the engine"}' ;;
    stop) echo '{"text":"read the engine.","final":true}' ;;
  esac
done
"#;

/// A program that gives the final text of a stopped record late, after the next record starts.
const LATE: &str = r#"#!/bin/sh
echo '{"ready":true}'
late=
while read -r line; do
  case $line in
    start)
      if test -n "$late"; then echo '{"text":"dropped words.","final":true}'; late=; fi
      echo '{"text":"read the"}'; echo '{"text":"read the engine"}' ;;
    stop) late=1 ;;
  esac
done
"#;

/// A window on a program of the speech that says the script, once its models came.
fn listened() -> (TestApp, Daemon) {
  listened_to(SAYS)
}

/// A window on a program of the speech that says a script, once its models came.
fn listened_to(says: &str) -> (TestApp, Daemon) {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  daemon.project("furb");
  daemon.served();
  let listen = daemon.file("listen");
  yard::program(&listen, says);
  let options = Options { listen: Some(listen), ..options(&daemon.file("cards.json")) };
  open(&app, vec![daemon.machine("mac")], options);
  shows(&app, "opus  high");
  (app, daemon)
}

/// The bar held down as a terminal tells it: a press, its first repeat after a pause, then the
/// repeats that come at once, the first of which starts the record.
fn hold(app: &TestApp) {
  app.type_text(" ");
  app.advance(Duration::from_millis(250));
  app.type_text(" ");
  app.advance(Duration::from_millis(30));
  app.type_text(" ");
}

#[test]
fn a_held_space_previews_above_existing_text_and_writes_the_final_text_at_the_caret() {
  // The newest words must stay visible even when the guess takes more than one row.
  let guess = format!("{}read the engine", "文 ".repeat(120));
  let says = SAYS.replace(r#""read the engine""#, &format!(r#""{guess}""#));
  let (app, _daemon) = listened_to(&says);
  app.paste("please");
  // A guess stays above a nonempty input. Only the final text goes into the input.
  hold(&app);
  shows(&app, "● Listening ");
  shows(&app, "read the engine");
  typed(&app, "please");
  let frame = app.text();
  let mut rows = frame.lines();
  assert!(rows.any(|row| row.contains("read the engine")), "{frame}");
  assert!(rows.any(|row| row.contains("please")), "{frame}");
  // The repeats of the bar hold the record, and their end ends it with the final text.
  app.advance(Duration::from_millis(30));
  app.type_text(" ");
  app.advance(Duration::from_millis(400));
  typed(&app, "please read the engine.");
  assert!(!app.text().contains("● Listening"), "{}", app.text());
  // A tap of the bar types a space.
  app.advance(Duration::from_millis(400));
  app.type_text(" ok");
  typed(&app, "please read the engine. ok");
}

#[test]
fn a_speech_that_ends_before_a_hold_says_nothing_and_the_hold_says_why() {
  // The window starts the program with its first frame, before he asks for his voice, as on a
  // machine whose speech cannot run.
  let (app, _daemon) = listened_to("#!/bin/sh\nexit 0\n");
  app.advance(Duration::from_millis(400));
  assert!(!app.text().contains("The speech ended."), "{}", app.text());
  hold(&app);
  shows(&app, "The speech ended.");
}

/// A space as a terminal tells it with the keys of Kitty that tell each kind of event.
fn space(app: &TestApp, kind: KeyEventKind) {
  let code = KeyCode::Char(' ');
  app.key(KeyEvent { code, modifiers: Modifiers::NONE, kind, base_layout: None, keypad: false });
}

#[test]
fn a_speech_that_gives_no_final_text_ends_its_record_and_a_tap_types_a_space_again() {
  // The program says its guesses and never answers the stop.
  let mute = "#!/bin/sh\necho '{\"ready\":true}'\nwhile read -r line; do\n  case $line in\n    start) echo '{\"text\":\"read the\"}' ;;\n  esac\ndone\n";
  let (app, _daemon) = listened_to(mute);
  app.paste("please");
  hold(&app);
  shows(&app, "read the");
  typed(&app, "please");
  // He let go: the record ends by itself with the text so far, and a space types again.
  app.advance(Duration::from_millis(400));
  app.advance(Duration::from_secs(4));
  shows(&app, "The speech gave no final text");
  typed(&app, "please read the");
  assert!(!app.text().contains("● Listening"), "{}", app.text());
  app.type_text(" ok");
  typed(&app, "please read the ok");
}

#[test]
fn a_key_that_is_no_space_ends_a_record_with_its_text_so_far() {
  let mute = "#!/bin/sh\necho '{\"ready\":true}'\nwhile read -r line; do\n  case $line in\n    start) echo '{\"text\":\"read the\"}' ;;\n  esac\ndone\n";
  let (app, _daemon) = listened_to(mute);
  hold(&app);
  typed(&app, "read the");
  shows(&app, "● Listening");
  app.type_text("x");
  typed(&app, "read thex");
  assert!(!app.text().contains("● Listening"), "{}", app.text());
}

#[test]
fn escape_drops_the_record_and_the_same_hold_cannot_start_another() {
  let (app, _daemon) = listened();
  app.paste("keep this");
  space(&app, KeyEventKind::Press);
  app.advance(Duration::from_millis(250));
  space(&app, KeyEventKind::Repeat);
  app.advance(Duration::from_millis(30));
  space(&app, KeyEventKind::Repeat);
  shows(&app, "● Listening");
  escape(&app);
  typed(&app, "keep this");
  for _ in 0..3 {
    app.advance(Duration::from_millis(30));
    space(&app, KeyEventKind::Repeat);
  }
  assert!(!app.text().contains("● Listening"), "{}", app.text());
  space(&app, KeyEventKind::Release);
  app.type_text(" here");
  typed(&app, "keep this here");
  hold(&app);
  shows(&app, "● Listening");
}

#[test]
fn a_final_text_that_comes_after_the_next_hold_ends_no_record_but_its_own() {
  // The program gives the final text of the record that Escape dropped only after the next start.
  let (app, _daemon) = listened_to(LATE);
  space(&app, KeyEventKind::Press);
  app.advance(Duration::from_millis(250));
  space(&app, KeyEventKind::Repeat);
  app.advance(Duration::from_millis(30));
  space(&app, KeyEventKind::Repeat);
  shows(&app, "● Listening");
  escape(&app);
  space(&app, KeyEventKind::Release);
  hold(&app);
  typed(&app, "read the engine");
  shows(&app, "● Listening");
}

#[test]
fn a_bar_held_through_a_reload_records_from_its_repeats_in_the_new_window() {
  // The new window hears no press: the terminal goes on with the repeats of the bar.
  let (app, _daemon) = listened();
  space(&app, KeyEventKind::Repeat);
  app.advance(Duration::from_millis(30));
  space(&app, KeyEventKind::Repeat);
  typed(&app, "read the engine");
  shows(&app, "● Listening");
  app.advance(Duration::from_millis(400));
  space(&app, KeyEventKind::Release);
  typed(&app, "read the engine.");
}

/// Escape, pressed while the bar is held.
fn escape(app: &TestApp) {
  app.key(KeyEvent {
    code: KeyCode::Escape,
    modifiers: Modifiers::NONE,
    kind: KeyEventKind::Press,
    base_layout: None,
    keypad: false,
  });
}

/// A window on a program of the speech that says the script, with a life whose skill shows a view
/// of one hold node, `bar`: the daemon, the skill and the viewer of its view.
fn held_by_a_view(app: &TestApp) -> (Daemon, Peer, String) {
  let mut daemon = Daemon::bound(app);
  daemon.served();
  let folder = daemon.file("furb-try");
  fs::create_dir_all(&folder).unwrap();
  let sessions = folder.join(".furb").join("sessions");
  let listen = daemon.file("listen");
  yard::program(&listen, SAYS);
  let home = folder.parent().map(PathBuf::from);
  let options =
    Options { folder, home, listen: Some(listen), ..options(&daemon.file("cards.json")) };
  open(app, vec![daemon.machine("mac")], options);
  shows(app, "No thread yet in this project.");
  sent(app, &format!("keep my list {ANSWERS}"));
  shows(app, "opus/high");
  let mut records = fs::read_dir(&sessions).unwrap().map(|one| one.unwrap().path());
  let life = records.find(|one| one.extension().is_some_and(|ext| ext == "jsonl")).unwrap();
  let mut skill = daemon.skill("dictation");
  let attach = Verb::Attach { life: life.display().to_string(), from: u64::MAX };
  assert_eq!(skill.ask(attach), Answer::Done);
  let Frame::ViewMount(Mount { viewer, slot, .. }) =
    skill.heard(app, |frame| matches!(frame, Frame::ViewMount(_)))
  else {
    unreachable!()
  };
  let bar =
    Node { id: "bar".to_owned(), shape: Shape::Hold { label: "Dictate".to_owned(), inert: false } };
  let tree = Tree { viewer: viewer.clone(), slot, version: 1, tree: bar };
  assert_eq!(skill.ask(Verb::ViewTree(tree)), Answer::Done);
  shows(app, "Dictate");
  (daemon, skill, viewer)
}

#[test]
fn a_view_that_binds_the_bar_takes_its_hold_and_writes_its_text_at_the_caret() {
  let app = app();
  let (_daemon, mut skill, viewer) = held_by_a_view(&app);
  let gesture = |kind| {
    Frame::ViewEvent(ViewEvent {
      viewer: viewer.clone(),
      node: "bar".to_owned(),
      kind,
      value: None,
    })
  };
  let said = |text: &str, done| {
    let effect = Effect::Spoken { text: text.to_owned(), done };
    Verb::ViewEffect(ViewEffect { viewer: viewer.clone(), effect })
  };
  let event = |frame: &Frame| matches!(frame, Frame::ViewEvent(_));
  app.paste("please");
  // The view that binds the bar takes its hold, and the program of the window hears nothing.
  hold(&app);
  shows(&app, "● Listening ");
  assert_eq!(skill.heard(&app, event), gesture(Gesture::Hold));
  // A text that is not done stands above the input, which keeps the text of the operator.
  assert_eq!(skill.ask(said("open the", false)), Answer::Done);
  shows(&app, "open the");
  typed(&app, "please");
  // The end of the repeats releases the bar, and the done text goes in at the caret.
  app.advance(Duration::from_millis(400));
  assert_eq!(skill.heard(&app, event), gesture(Gesture::Release));
  assert_eq!(skill.ask(said("open the kit.", true)), Answer::Done);
  typed(&app, "please open the kit.");
  // Escape while the bar is held cancels the hold, and the input stands as before it.
  app.advance(Duration::from_millis(400));
  hold(&app);
  assert_eq!(skill.heard(&app, event), gesture(Gesture::Hold));
  escape(&app);
  assert_eq!(skill.heard(&app, event), gesture(Gesture::Cancel));
  typed(&app, "please open the kit.");
  assert!(!app.text().contains("read the"), "{}", app.text());
}

/// The bar held down as a terminal that tells each kind of event tells it, up to the repeat that
/// starts the record.
fn hold_told(app: &TestApp) {
  space(app, KeyEventKind::Press);
  app.advance(Duration::from_millis(250));
  space(app, KeyEventKind::Repeat);
  app.advance(Duration::from_millis(30));
  space(app, KeyEventKind::Repeat);
}

/// A gesture that the view of the test hears on its bar.
fn gestured(viewer: &str, kind: Gesture) -> Frame {
  let node = "bar".to_owned();
  Frame::ViewEvent(ViewEvent { viewer: viewer.to_owned(), node, kind, value: None })
}

/// A text that the view of the test says of the hold.
fn says_text(viewer: &str, text: &str, done: bool) -> Verb {
  let effect = Effect::Spoken { text: text.to_owned(), done };
  Verb::ViewEffect(ViewEffect { viewer: viewer.to_owned(), effect })
}

#[test]
fn a_late_repeat_ends_no_record_of_a_terminal_that_tells_the_release_of_the_bar() {
  let app = app();
  let (_daemon, mut skill, viewer) = held_by_a_view(&app);
  let event = |frame: &Frame| matches!(frame, Frame::ViewEvent(_));
  app.paste("please");
  hold_told(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  // A busy machine gives the next repeats late. The hold goes on, so Escape cancels it.
  app.advance(Duration::from_millis(900));
  space(&app, KeyEventKind::Repeat);
  app.advance(Duration::from_millis(30));
  space(&app, KeyEventKind::Repeat);
  escape(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Cancel));
  space(&app, KeyEventKind::Release);
  // The release ends the hold at once.
  hold_told(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  space(&app, KeyEventKind::Release);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
  // A release that goes to another window leaves no record open.
  assert_eq!(skill.ask(says_text(&viewer, "open the kit.", true)), Answer::Done);
  typed(&app, "please open the kit.");
  hold_told(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  app.advance(Duration::from_secs(6));
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
}

#[test]
fn a_hold_after_a_cancelled_one_writes_its_text() {
  let app = app();
  let (_daemon, mut skill, viewer) = held_by_a_view(&app);
  let event = |frame: &Frame| matches!(frame, Frame::ViewEvent(_));
  app.paste("please");
  hold(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  escape(&app);
  // The view says nothing of a hold that it heard cancelled.
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Cancel));
  app.advance(Duration::from_millis(400));
  hold(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  app.advance(Duration::from_millis(400));
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
  assert_eq!(skill.ask(says_text(&viewer, "open the kit.", true)), Answer::Done);
  typed(&app, "please open the kit.");
}

#[test]
fn a_hold_before_the_final_text_of_the_one_before_keeps_the_draft_and_takes_its_own_text() {
  let app = app();
  let (_daemon, mut skill, viewer) = held_by_a_view(&app);
  let event = |frame: &Frame| matches!(frame, Frame::ViewEvent(_));
  app.paste("please");
  hold(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  assert_eq!(skill.ask(says_text(&viewer, "open the kit", false)), Answer::Done);
  shows(&app, "open the kit");
  app.advance(Duration::from_millis(400));
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
  hold(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  // The final text of the first hold comes during the second one, which it does not end.
  assert_eq!(skill.ask(says_text(&viewer, "open the kit.", true)), Answer::Done);
  assert_eq!(skill.ask(says_text(&viewer, "and run", false)), Answer::Done);
  shows(&app, "and run");
  app.advance(Duration::from_millis(400));
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
  assert_eq!(skill.ask(says_text(&viewer, "and run it.", true)), Answer::Done);
  typed(&app, "please open the kit and run it.");
}

/// A window part that serves one hold node, `bar`, at the mount of its view, then says a text of
/// the hold at its hold and its done text at its release, a notice when he cancels it, and an open
/// of the settings of its kit when he clicks it.
const PART: &str = r#"#!/bin/sh
n=0
say() { n=$((n+1)); echo "{\"id\":$n,\"verb\":\"view.effect\",\"viewer\":\"$viewer\",\"effect\":$1}"; }
while read -r line; do
  case $line in
    *'"frame":"view.mount"'*)
      viewer=$(printf '%s' "$line" | sed 's/.*"viewer":"\([^"]*\)".*/\1/')
      n=$((n+1))
      echo "{\"id\":$n,\"verb\":\"view.tree\",\"viewer\":\"$viewer\",\"slot\":{\"slot\":\"footer\"},\"version\":1,\"tree\":{\"id\":\"bar\",\"node\":\"hold\",\"label\":\"Dictate\",\"inert\":false}}" ;;
    *'"kind":"hold"'*) say '{"effect":"spoken","text":"open the","done":false}' ;;
    *'"kind":"release"'*) say '{"effect":"spoken","text":"open the kit.","done":true}' ;;
    *'"kind":"cancel"'*) say '{"effect":"notice","text":"The hold was cancelled."}' ;;
    *'"kind":"press"'*) say '{"effect":"open","url":"settings://dictation"}' ;;
  esac
done
"#;

#[test]
fn a_click_on_the_hold_of_a_kit_opens_the_settings_on_the_keys_of_that_kit() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  parted(&app, &mut daemon, PART);
  shows(&app, "Dictate");
  // The settings are those of a session.
  sent(&app, &format!("keep my list {ANSWERS}"));
  shows(&app, "opus/high");
  clicked(&app, "Dictate", 0, 0);
  let frame = shows(&app, "dictation.final");
  assert!(!frame.contains("max_thinking_tokens"), "{frame}");
}

#[test]
fn the_window_part_of_a_kit_of_this_machine_takes_the_hold_of_the_bar_and_writes_its_text_at_the_caret()
 {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  parted(&app, &mut daemon, PART);
  // The window starts the part as it opens, before any session, and draws the view that it serves.
  shows(&app, "Dictate");
  app.paste("please");
  // The part takes the hold, and its text stands above the input until it is done.
  hold(&app);
  shows(&app, "● Listening ");
  shows(&app, "open the");
  typed(&app, "please");
  // The end of the repeats releases the bar, and the done text goes in at the caret.
  app.advance(Duration::from_millis(400));
  typed(&app, "please open the kit.");
  // Escape while the bar is held cancels the hold, and the input stands as before it.
  app.advance(Duration::from_millis(400));
  hold(&app);
  shows(&app, "open the");
  escape(&app);
  shows(&app, "The hold was cancelled.");
  typed(&app, "please open the kit.");
}

#[test]
fn the_final_text_of_a_window_part_that_comes_after_the_wait_of_the_speech_writes_at_the_caret() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  // The part says its final text a second after the release, as a part that asks a model over the
  // network does.
  let slow = PART.replace(r#"*'"kind":"release"'*) say"#, r#"*'"kind":"release"'*) sleep 1; say"#);
  parted(&app, &mut daemon, &slow);
  shows(&app, "Dictate");
  app.paste("please");
  hold(&app);
  shows(&app, "open the");
  // The bar is let go, and the window waits past the three seconds of the program of the speech.
  app.advance(Duration::from_millis(400));
  app.advance(Duration::from_secs(4));
  typed(&app, "please open the kit.");
}

/// The kit `dictation`, whose window part is the script `part`, turned on by the config of the
/// project, and the window open on the daemon.
fn parted(app: &TestApp, daemon: &mut Daemon, part: &str) {
  daemon.served();
  let kit = daemon.file("dictation");
  fs::create_dir_all(&kit).unwrap();
  fs::write(kit.join("furb.toml"), MANIFEST_KEYS).unwrap();
  fs::write(kit.join("keys.json"), KEYS).unwrap();
  let program = kit.join("part.sh");
  yard::program(&program, part);
  let config = daemon.file("furb-try").join(".furb");
  fs::create_dir_all(&config).unwrap();
  let skills = format!(r#"{{"skills":{{"dictation":"{}"}}}}"#, kit.display());
  fs::write(config.join("config.json"), skills).unwrap();
  open(app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
}

/// A window part that serves a hold node and a command node, `voice`, and says a notice with the
/// text of each command that it hears.
const PART_COMMAND: &str = r#"#!/bin/sh
n=0
say() { n=$((n+1)); echo "{\"id\":$n,\"verb\":\"view.effect\",\"viewer\":\"$viewer\",\"effect\":$1}"; }
while read -r line; do
  case $line in
    *'"frame":"view.mount"'*)
      viewer=$(printf '%s' "$line" | sed 's/.*"viewer":"\([^"]*\)".*/\1/')
      n=$((n+1))
      bar='{"id":"bar","node":"hold","label":"Dictate","inert":false}'
      voice='{"id":"voice","node":"command","name":"voice","says":"sends the last recording again","inert":false}'
      echo "{\"id\":$n,\"verb\":\"view.tree\",\"viewer\":\"$viewer\",\"slot\":{\"slot\":\"footer\"},\"version\":1,\"tree\":{\"id\":\"part\",\"node\":\"box\",\"axis\":\"row\",\"gap\":1,\"border\":false,\"children\":[$bar,$voice]}}" ;;
    *'"node":"voice"'*)
      value=$(printf '%s' "$line" | sed 's/.*"value":"\([^"]*\)".*/\1/')
      say "{\"effect\":\"notice\",\"text\":\"voice heard $value\"}" ;;
  esac
done
"#;

#[test]
fn a_command_of_a_view_offers_its_name_after_a_slash_and_takes_its_text_away_from_the_session() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  parted(&app, &mut daemon, PART_COMMAND);
  shows(&app, "Dictate");
  // A slash offers the command of the view with what it does, and its row writes its name.
  app.type_text("/voi");
  shows(&app, "Sends the last recording again");
  app.press("enter");
  typed(&app, "/voice");
  // The text after the name goes to the node alone: the part hears it, and no session starts.
  app.type_text("retry");
  app.press("enter");
  let frame = shows(&app, "voice heard retry");
  assert!(frame.contains("Ask for a change, a review or an answer"), "{frame}");
  assert!(frame.contains("No thread yet in this project.") && !frame.contains("/voice"), "{frame}");
}

/// The manifest of a kit whose window part is the script `part.sh` of its folder, and whose file of
/// keys is `keys.json`.
const MANIFEST_KEYS: &str = "name = \"dictation\"\ndescription = \"Writes the voice of the operator.\"\nwindow = \"part.sh\"\nconfig = \"keys.json\"\n";

/// The keys of the kit: the model of the final text, whose default no config of the test gives.
const KEYS: &str = r#"{"properties":{"final":{"type":"string","default":"scribe","description":"The model of the final text."}}}"#;

/// A window part that serves one hold node, `bar`, and asks at each hold the settings of its kit
/// and the turns of the open thread: it says a draft of the model that the settings give, and a
/// notice of what the turns hold, or of why the window refused them.
const PART_ASKS: &str = r#"#!/bin/sh
n=0
ask() { n=$((n+1)); echo "{\"id\":$n,$1}"; }
say() { ask "\"verb\":\"view.effect\",\"viewer\":\"$viewer\",\"effect\":$1"; }
while read -r line; do
  case $line in
    *'"frame":"view.mount"'*)
      viewer=$(printf '%s' "$line" | sed 's/.*"viewer":"\([^"]*\)".*/\1/')
      ask "\"verb\":\"view.tree\",\"viewer\":\"$viewer\",\"slot\":{\"slot\":\"footer\"},\"version\":1,\"tree\":{\"id\":\"bar\",\"node\":\"hold\",\"label\":\"Dictate\",\"inert\":false}" ;;
    *'"kind":"hold"'*) ask '"verb":"config","life":"","config":{"action":"get"}'; ask '"verb":"turns","life":""' ;;
    *'"value":"mai"'*) say '{"effect":"spoken","text":"final by mai","done":false}' ;;
    *'"value":"scribe"'*) say '{"effect":"spoken","text":"final by scribe","done":false}' ;;
    *'"frame":"refused"'*)
      why=$(printf '%s' "$line" | sed 's/.*"why":"\([^"]*\)".*/\1/')
      say "{\"effect\":\"notice\",\"text\":\"refused: $why\"}" ;;
    *'keep my list'*) say '{"effect":"notice","text":"the turns hold the thread"}' ;;
  esac
done
"#;

#[test]
fn a_window_part_reads_the_settings_of_its_kit_and_the_turns_of_the_open_thread() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  daemon.served();
  let kit = daemon.file("dictation");
  fs::create_dir_all(&kit).unwrap();
  fs::write(kit.join("furb.toml"), MANIFEST_KEYS).unwrap();
  fs::write(kit.join("keys.json"), KEYS).unwrap();
  let part = kit.join("part.sh");
  yard::program(&part, PART_ASKS);
  let folder = daemon.file("furb-try");
  let config = folder.join(".furb");
  fs::create_dir_all(&config).unwrap();
  let skills =
    format!(r#"{{"skills":{{"dictation":"{}"}},"dictation":{{"final":"mai"}}}}"#, kit.display());
  fs::write(config.join("config.json"), skills).unwrap();
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  shows(&app, "Dictate");
  // With no thread open, the part reads the value that the config gives over the default of its
  // key, and the window refuses its turns, which the notice of the part says once the hold ends.
  hold(&app);
  shows(&app, "final by mai");
  escape(&app);
  shows(&app, "refused: No thread is open");
  app.advance(Duration::from_millis(400));
  // Once a message opens a thread, the turns of its chain hold that message.
  sent(&app, &format!("keep my list {ANSWERS}"));
  shows(&app, "opus/high");
  hold(&app);
  escape(&app);
  shows(&app, "the turns hold the thread");
}

/// A window part that counts its starts in the file `starts` beside it, and serves one hold node
/// whose label holds that count.
const STARTS: &str = r#"#!/bin/sh
here=$(dirname "$0")
echo start >> "$here/starts"
n=$(wc -l < "$here/starts" | tr -d ' ')
while read -r line; do
  case $line in
    *'"frame":"view.mount"'*)
      viewer=$(printf '%s' "$line" | sed 's/.*"viewer":"\([^"]*\)".*/\1/')
      echo "{\"id\":1,\"verb\":\"view.tree\",\"viewer\":\"$viewer\",\"slot\":{\"slot\":\"footer\"},\"version\":1,\"tree\":{\"id\":\"bar\",\"node\":\"hold\",\"label\":\"Dictate $n\",\"inert\":false}}" ;;
  esac
done
"#;

#[test]
fn a_sign_in_that_connects_starts_each_window_part_again_so_that_it_reads_the_new_key() {
  // A window part reads the keys of the sign-ins of its machine as it starts, so one that started
  // before a sign-in holds none of the key that the sign-in gives.
  let app = app();
  let mut daemon = Daemon::bound(&app);
  credential(&daemon, true);
  parted(&app, &mut daemon, STARTS);
  shows(&app, "Dictate 1");
  shows(&app, "with opus at high effort");
  app.press("ctrl+x");
  app.press("m");
  shows(&app, "Sign in with ChatGPT");
  app.type_text("chatgpt");
  app.press("enter");
  shows(&app, "Codex is connected");
  // The picker covers the views above the input until it closes.
  escape(&app);
  shows(&app, "Dictate 2");
}

/// A window part whose text of a hold comes a second after the release, whatever he does since. It
/// says how to have a text again that the window refused, and says that text at its command.
const PART_LATE: &str = r#"#!/bin/sh
n=0
say() { n=$((n+1)); echo "{\"id\":$n,\"verb\":\"view.effect\",\"viewer\":\"$viewer\",\"effect\":$1}"; }
while read -r line; do
  case $line in
    *'"frame":"view.mount"'*)
      viewer=$(printf '%s' "$line" | sed 's/.*"viewer":"\([^"]*\)".*/\1/')
      n=$((n+1))
      bar='{"id":"bar","node":"hold","label":"Dictate","inert":false}'
      voice='{"id":"voice","node":"command","name":"voice","says":"sends the last recording again","inert":false}'
      echo "{\"id\":$n,\"verb\":\"view.tree\",\"viewer\":\"$viewer\",\"slot\":{\"slot\":\"footer\"},\"version\":1,\"tree\":{\"id\":\"part\",\"node\":\"box\",\"axis\":\"row\",\"gap\":1,\"border\":false,\"children\":[$bar,$voice]}}" ;;
    *'"kind":"release"'*) sleep 1; say '{"effect":"spoken","text":"open the kit.","done":true}' ;;
    *'"frame":"refused"'*) say '{"effect":"notice","text":"/voice retry sends it again"}' ;;
    *'"node":"voice"'*) say '{"effect":"spoken","text":"open the kit.","done":true}' ;;
  esac
done
"#;

#[test]
fn a_record_says_what_it_waits_on_and_that_the_final_text_comes_after_the_release() {
  let app = app();
  let (_daemon, mut skill, viewer) = held_by_a_view(&app);
  let event = |frame: &Frame| matches!(frame, Frame::ViewEvent(_));
  let notice = |text: &str| {
    let effect = Effect::Notice { text: text.to_owned() };
    Verb::ViewEffect(ViewEffect { viewer: viewer.clone(), effect })
  };
  app.paste("please");
  hold_told(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  let frame = shows(&app, "● Listening ");
  assert!(frame.contains("let go to write") && !frame.contains("no text yet"), "{frame}");
  // The bar is held, and its ear says nothing.
  for _ in 0..3 {
    app.advance(Duration::from_millis(1500));
    space(&app, KeyEventKind::Repeat);
  }
  shows(&app, "no text yet");
  // The ear says what it waits on, in the row of the record.
  assert_eq!(skill.ask(notice("no text yet, waiting for the model")), Answer::Done);
  let frame = shows(&app, "no text yet, waiting for the model");
  assert!(frame.contains("● Listening "), "{frame}");
  // A draft ends that wait.
  assert_eq!(skill.ask(says_text(&viewer, "open the", false)), Answer::Done);
  let frame = shows(&app, "open the");
  assert!(frame.contains("let go to write") && !frame.contains("no text yet"), "{frame}");
  space(&app, KeyEventKind::Release);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
  let frame = shows(&app, "Writes your text");
  assert!(!frame.contains("● Listening"), "{frame}");
  assert_eq!(skill.ask(notice("waiting for the exact model")), Answer::Done);
  let frame = shows(&app, "waiting for the exact model");
  assert!(frame.contains("Writes your text"), "{frame}");
  assert_eq!(skill.ask(says_text(&viewer, "open the kit.", true)), Answer::Done);
  typed(&app, "please open the kit.");
  let frame = app.text();
  assert!(!frame.contains("Writes your text") && !frame.contains("waiting for"), "{frame}");
}

#[test]
fn a_hold_shows_its_drafts_although_the_view_never_ended_the_hold_before_it() {
  let app = app();
  let (_daemon, mut skill, viewer) = held_by_a_view(&app);
  let event = |frame: &Frame| matches!(frame, Frame::ViewEvent(_));
  app.paste("please");
  hold(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  app.advance(Duration::from_millis(400));
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Release));
  // The view gives no final text, and he holds the bar again.
  hold(&app);
  assert_eq!(skill.heard(&app, event), gestured(&viewer, Gesture::Hold));
  assert_eq!(skill.ask(says_text(&viewer, "open the", false)), Answer::Done);
  shows(&app, "open the");
}

#[test]
fn a_text_that_a_key_left_out_says_so_and_a_command_of_its_part_writes_it_again() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  parted(&app, &mut daemon, PART_LATE);
  shows(&app, "Dictate");
  hold(&app);
  shows(&app, "● Listening ");
  app.advance(Duration::from_millis(400));
  shows(&app, "Writes your text");
  // He writes before the text comes: the window says at once that the input leaves it out.
  app.type_text("x");
  shows(&app, "Your voice left no text: you wrote first.");
  // The part hears that its text is lost, and says how to have it again.
  shows(&app, "/voice retry sends it again");
  typed(&app, "x");
  app.press("backspace");
  app.type_text("/voi");
  shows(&app, "Sends the last recording again");
  app.press("enter");
  typed(&app, "/voice");
  app.type_text("retry");
  app.press("enter");
  typed(&app, "open the kit.");
}

#[test]
fn a_window_part_that_ends_during_a_hold_ends_its_record_and_says_why() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let dies = PART.replace(
    r#"*'"kind":"hold"'*) say '{"effect":"spoken","text":"open the","done":false}'"#,
    r#"*'"kind":"hold"'*) echo "no microphone" >&2; exit 3"#,
  );
  parted(&app, &mut daemon, &dies);
  shows(&app, "Dictate");
  hold(&app);
  let frame = shows(&app, "The window part of the kit dictation");
  assert!(!frame.contains("● Listening") && !frame.contains("Writes your text"), "{frame}");
}
