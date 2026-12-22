//! The settings of a session as a list part, on a real daemon: a tab for each group of keys, furb
//! and each kit that declares keys, which the arrows and a click show.

#![cfg(test)]

use std::fs;

use furb_window::open;
use opentui::testing::TestApp;

use crate::{
  cards::{app, options, row, shows},
  daemon::{ANSWERS, Daemon, PATIENCE},
};

#[test]
fn the_settings_show_one_group_of_keys_and_the_arrows_and_a_click_show_each_other() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("settings.jsonl"), true);
  peer.said(&life, "which settings hold here");
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "which settings h"));
  shows(&app, "which settings hold here");
  // The kit naming, which plays by default, declares a key, so it has a tab.
  app.press("ctrl+x");
  app.press(",");
  let furb = shows(&app, "max_thinking_tokens");
  assert!(furb.contains("furb   naming") && !furb.contains("naming.actor"), "{furb}");
  app.press("right");
  let shown = app.wait_until(PATIENCE, || {
    let frame = app.text();
    frame.contains("naming.actor") && !frame.contains("max_thinking_tokens")
  });
  assert!(shown, "{}", app.text());
  let tabs = row(&app, "furb   naming");
  let column = app.text().lines().nth(usize::from(tabs)).and_then(|one| one.find("furb"));
  app.click(u16::try_from(column.unwrap_or_default()).unwrap_or_default(), tabs);
  shows(&app, "max_thinking_tokens");
}

#[test]
fn the_settings_say_each_key_and_each_value_in_words_and_no_layer_for_a_default() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  let config = r#"{"notes": {"shown": {"order": "new", "width": 80}}}"#;
  fs::write(daemon.file("config").join("config.json"), config).unwrap();
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("settings.jsonl"), true);
  peer.said(&life, "which settings hold here");
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "which settings h"));
  shows(&app, "which settings hold here");
  app.press("ctrl+x");
  app.press(",");
  let frame = shows(&app, "Max thinking tokens");
  // The chosen row names its key as a config writes it, and no other row does.
  assert!(frame.contains("Key  max_thinking_tokens"), "{frame}");
  assert!(!frame.contains("scratch_days"), "{frame}");
  let shown_at = |name: &str| frame.lines().find(|one| one.contains(name)).unwrap_or_default();
  assert!(shown_at("Automatic ").contains(" none"), "{frame}");
  assert!(!shown_at("Max thinking tokens").contains("default"), "{frame}");
  // The key finds its row too, as he reads it in a config.
  app.type_text("scratch_d");
  shows(&app, "Key  scratch_days");
  // An object says each of its names with its value.
  for _ in "scratch_d".chars() {
    app.press("backspace");
  }
  app.type_text("notes.sh");
  shows(&app, "order new · width 80");
}

#[test]
fn a_value_that_the_machine_refuses_says_why_in_the_foot_of_the_settings_that_cover_the_hints() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("settings.jsonl"), true);
  peer.said(&life, "which settings hold here");
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "which settings h"));
  shows(&app, "which settings hold here");
  // A small window, where the part of the settings covers the row of hints.
  app.resize(80, 24);
  app.press("ctrl+x");
  app.press(",");
  shows(&app, "max_thinking_tokens");
  app.type_text("thinking");
  app.press("enter");
  app.type_text("x");
  shows(&app, "not an integer");
  app.press("enter");
  let frame = shows(&app, "takes an integer, and \"32768x\" is not");
  assert!(frame.contains("Search a setting"), "{frame}");
}

#[test]
fn a_session_that_rests_says_why_it_gives_no_settings_and_no_turns_until_a_message_opens_it() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("settings.jsonl"), true);
  peer.said(&life, "which settings hold here");
  peer.left(&life);
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "which settings h"));
  shows(&app, "which settings hold here");
  app.press("ctrl+x");
  app.press("s");
  shows(&app, "Pause it");
  app.type_text("pause");
  app.press("enter");
  let ended = app.wait_until(PATIENCE, || !app.text().trim_start().starts_with('●'));
  assert!(ended, "{}", app.text());
  app.press("ctrl+x");
  app.press(",");
  let frame = shows(&app, "Read the settings again");
  assert!(frame.contains("This session rests: a message to it opens it."), "{frame}");
  app.press("escape");
  app.press("ctrl+x");
  app.press(".");
  let frame = shows(&app, "No turns came: This session rests");
  assert!(frame.contains("reads them again") && !frame.contains("the system prompt"), "{frame}");
  app.press("escape");
  app.type_text(&format!("what is left {ANSWERS}"));
  app.press("enter");
  shows(&app, "The open takes");
  app.press("ctrl+x");
  app.press(",");
  shows(&app, "Max thinking tokens");
}

/// The column where the part of the settings starts in a frame: that of its title.
fn left(frame: &str) -> Option<usize> {
  frame.lines().find_map(|one| one.find("Settings"))
}

#[test]
fn the_settings_keep_their_columns_while_he_types_a_search_and_changes_the_group() {
  // A wide window, where the part takes the columns that its rows ask and not those of the window.
  let app = TestApp::new(200, 60);
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("settings.jsonl"), true);
  peer.said(&life, "which settings hold here");
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(170, row(&app, "which settings h"));
  shows(&app, "which settings hold here");
  app.press("ctrl+x");
  app.press(",");
  let opened = left(&shows(&app, "max_thinking_tokens"));
  app.press("right");
  let grouped = app.wait_until(PATIENCE, || !app.text().contains("max_thinking_tokens"));
  assert!(grouped, "{}", app.text());
  assert_eq!(left(&app.text()), opened, "{}", app.text());
  app.type_text("naming.ac");
  let found = app.wait_until(PATIENCE, || app.text().contains("1 / 1"));
  assert!(found, "{}", app.text());
  assert_eq!(left(&app.text()), opened, "{}", app.text());
}
