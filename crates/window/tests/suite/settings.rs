//! The settings of a session as a list part, on a real daemon: a tab for each group of keys, furb
//! and each kit that declares keys, which the arrows and a click show.

#![cfg(test)]

use std::{
  fs,
  path::{Path, PathBuf},
};

use furb_window::open;
use opentui::testing::TestApp;
use serde_json::{Value, json};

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
  assert_eq!(frame.matches("takes an integer").count(), 1, "{frame}");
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

/// A window on the settings of a session of a project whose user has a config, with the daemon that
/// serves it and the file of that config.
fn settled(app: &TestApp, config: &str) -> (Daemon, PathBuf) {
  settled_on(app, Daemon::bound(app), config)
}

/// The same window on a daemon that the test made.
fn settled_on(app: &TestApp, mut daemon: Daemon, config: &str) -> (Daemon, PathBuf) {
  let sessions = daemon.project("furb");
  let user = daemon.file("config").join("config.json");
  fs::write(&user, config).unwrap();
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("settings.jsonl"), true);
  peer.said(&life, "which settings hold here");
  open(app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(app, "which settings h"));
  shows(app, "which settings hold here");
  app.press("ctrl+x");
  app.press(",");
  shows(app, "max_thinking_tokens");
  (daemon, user)
}

/// The value that a config holds, or null while it is no JSON on the disk.
fn held(config: &Path) -> Value {
  let text = fs::read_to_string(config).unwrap_or_default();
  serde_json::from_str(&text).unwrap_or_default()
}

/// A text that filters the open list part typed, and its first row taken.
fn takes(app: &TestApp, text: &str) {
  app.type_text(text);
  app.press("enter");
}

#[test]
fn a_list_of_the_settings_changes_value_by_value_and_goes_to_the_config_that_gives_it_once_saved() {
  let app = app();
  let before = json!({"fallbacks": ["claude-cli:opus/high", "codex:gpt-5"]});
  let (_daemon, user) = settled(&app, &before.to_string());
  takes(&app, "fallbacks");
  let frame = shows(&app, "Add a value");
  assert!(frame.contains("1  claude-cli:opus/high"), "{frame}");
  assert!(frame.contains("order") && !frame.contains("Save it"), "{frame}");
  // The right arrow moves the chosen value one place down.
  app.press("right");
  shows(&app, "2  claude-cli:opus/high");
  app.press("down");
  takes(&app, "");
  // A value that he did not write yet says so and stays.
  shows(&app, "Write the value");
  app.press("enter");
  shows(&app, "Write the value first.");
  takes(&app, "local:qwen3");
  let frame = shows(&app, "3  local:qwen3");
  assert!(frame.contains("Save it in the user config"), "{frame}");
  assert_eq!(held(&user), before, "no config holds a draft");
  takes(&app, "save");
  let after = json!({"fallbacks": ["codex:gpt-5", "claude-cli:opus/high", "local:qwen3"]});
  assert!(app.wait_until(PATIENCE, || held(&user) == after), "{}\n{}", held(&user), app.text());
  shows(&app, "codex:gpt-5, claude-cli:opus/high");
}

#[test]
fn a_part_deep_in_a_setting_stays_in_a_draft_that_the_machine_refused_until_he_drops_it() {
  let app = app();
  let office = json!({"url": "http://127.0.0.1:9/v1", "models": {"qwen": {"window": 4096}}});
  let before = json!({"providers": {"office": office}});
  let (_daemon, user) = settled(&app, &before.to_string());
  takes(&app, "providers.office");
  shows(&app, "http://127.0.0.1:9/v1");
  takes(&app, "models");
  shows(&app, "Providers · office · models");
  takes(&app, "qwen");
  shows(&app, "Providers · office · models · qwen");
  takes(&app, "window");
  shows(&app, "▌4096");
  for _ in "4096".chars() {
    app.press("backspace");
  }
  takes(&app, "wide");
  shows(&app, "Save it in the user config");
  takes(&app, "save");
  let frame = shows(&app, "The change was not kept");
  assert!(frame.contains("not saved"), "{frame}");
  assert_eq!(held(&user), before);
  // Another setting says nothing of that refusal.
  takes(&app, "fallbacks");
  let other = app.wait_until(PATIENCE, || {
    let frame = app.text();
    frame.contains("Add a value") && !frame.contains("The change was not kept")
  });
  assert!(other, "{}", app.text());
  app.press("escape");
  shows(&app, "Search a setting");
  // The setting opens again on what he changed, and drops it when he says so.
  takes(&app, "providers.office");
  takes(&app, "drop");
  let dropped = app.wait_until(PATIENCE, || {
    let frame = app.text();
    frame.contains("Search a setting") && !frame.contains("not saved")
  });
  assert!(dropped, "{}", app.text());
}

#[test]
fn a_name_added_to_the_classes_is_a_setting_that_he_takes_out_again() {
  let app = app();
  let (daemon, _) = settled(&app, "{}");
  let project = daemon.file("furb").join(".furb/config.json");
  takes(&app, "classes");
  shows(&app, "Write the name");
  takes(&app, "codex:gpt-5");
  shows(&app, "Classes · codex:gpt-5");
  // A class that furb does not know says what it takes before he sends it.
  app.type_text("fast");
  shows(&app, "not one of \"cheap\", \"dear\"");
  for _ in "fast".chars() {
    app.press("backspace");
  }
  takes(&app, "cheap");
  let added = json!({"classes": {"codex:gpt-5": "cheap"}});
  let kept = app.wait_until(PATIENCE, || held(&project) == added);
  assert!(kept, "{}\n{}", held(&project), app.text());
  shows(&app, "cheap  project");
  takes(&app, "classes.codex");
  shows(&app, "Take it out of the project config");
  // The classes that it can be stand between its value and what he does to it.
  for _ in ["cheap", "dear", "take it out"] {
    app.press("down");
  }
  app.press("enter");
  let gone = app.wait_until(PATIENCE, || held(&project) == json!({"classes": {}}));
  assert!(gone, "{}\n{}", held(&project), app.text());
}

#[cfg(unix)]
#[test]
fn what_a_setting_can_be_stands_under_the_text_that_finds_it_and_enter_takes_it() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  daemon.catalog();
  let (daemon, _) = settled_on(&app, daemon, "{}");
  let project = daemon.file("furb").join(".furb/config.json");
  takes(&app, "fallbacks");
  shows(&app, "Add a value");
  app.press("enter");
  // The actors of the machine: each model, and each model at each of its efforts.
  let frame = shows(&app, "claude-cli:opus/high");
  assert!(frame.contains("Choose one") && !frame.contains("Make it"), "{frame}");
  app.type_text("sonnet");
  let found = app.wait_until(PATIENCE, || !app.text().contains("claude-cli:opus"));
  assert!(found, "{}", app.text());
  app.press("enter");
  shows(&app, "1  claude-cli:sonnet");
  takes(&app, "save");
  let saved = json!({"fallbacks": ["claude-cli:sonnet"]});
  assert!(app.wait_until(PATIENCE, || held(&project) == saved), "{}", app.text());
  shows(&app, "Search a setting");
  // The name of a class is a model, with no effort, and its value one of the two classes.
  takes(&app, "classes");
  let frame = shows(&app, "claude-cli:haiku");
  assert!(!frame.contains("claude-cli:haiku/"), "{frame}");
  takes(&app, "haiku");
  shows(&app, "Classes · claude-cli:haiku");
  app.press("down");
  app.press("down");
  app.press("enter");
  let classed =
    json!({"fallbacks": ["claude-cli:sonnet"], "classes": {"claude-cli:haiku": "dear"}});
  assert!(app.wait_until(PATIENCE, || held(&project) == classed), "{}", app.text());
}
