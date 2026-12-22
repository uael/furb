//! A theme that a kit gives, on a real daemon: the operator picks it in the settings, the whole
//! screen takes its colors at once, and an edit of its file changes them with no restart.

#![cfg(test)]

use std::{fs, time::Duration};

use furb_window::{open, tokens::Tokens};
use opentui::{style::Color, testing::TestApp};
use serde_json::json;

use crate::{
  cards::{app, options, row, shows},
  daemon::{Daemon, PATIENCE},
};

/// The manifest of a kit that gives themes alone.
const MANIFEST: &str =
  "name = \"dusk\"\ndescription = \"A theme of violets.\"\nthemes = \"looks\"\n";

/// A theme of each role and of code, with variables, one of which names another, and an index of
/// the colors of a terminal.
const DUSK: &str = include_str!("../dusk.toml");

/// The message of the operator in the thread, whose bar tells it from its card in the list.
const MESSAGE: &str = "┃ which theme holds here";

/// The colors of the last letter of a text of the window: its own and that of its ground.
fn colors(app: &TestApp, text: &str) -> Option<(Color, Color)> {
  let frame = app.render();
  let shown = frame.text();
  let (y, line) = shown.lines().enumerate().find(|(_, line)| line.contains(text))?;
  let end = line.split(text).next()?.chars().count() + text.chars().count();
  let cell = frame.cells.get(y * frame.width as usize + end - 1)?;
  Some((cell.fg, cell.bg))
}

/// Each letter of the window that keeps a color of the theme of furb, with that color.
fn kept(app: &TestApp) -> Vec<(String, Color)> {
  let furb = Tokens::on(None);
  let texts = [furb.text, furb.prose, furb.muted, furb.accent, furb.attention, furb.danger];
  let grounds = [furb.base, furb.raised, furb.lifted, furb.border];
  let own: Vec<Color> = texts.into_iter().chain(furb.hues).chain(grounds).collect();
  let frame = app.render();
  let letters = frame.cells.iter().filter(|cell| !cell.symbol.trim().is_empty());
  let kept = letters.flat_map(|cell| [cell.fg, cell.bg].map(|color| (cell.symbol.clone(), color)));
  kept.filter(|(_, color)| own.contains(color)).collect()
}

#[test]
fn a_theme_of_a_kit_colors_the_window_once_he_picks_it_and_again_at_each_edit_of_its_file() {
  let app = app();
  let mut daemon = Daemon::bound(&app);
  let sessions = daemon.project("furb");
  // The kit as a person installs it: a folder that the config of the user turns on by its path.
  let kit = daemon.file("dusk");
  let look = kit.join("looks").join("dusk.toml");
  fs::create_dir_all(kit.join("looks")).unwrap();
  fs::write(kit.join("furb.toml"), MANIFEST).unwrap();
  fs::write(&look, DUSK).unwrap();
  let skills = json!({ "skills": { "dusk": kit.display().to_string() } }).to_string();
  fs::write(daemon.file("config").join("config.json"), skills).unwrap();
  daemon.served();
  let mut peer = daemon.peer();
  let life = peer.opened(&sessions.join("theme.jsonl"), true);
  peer.said(&life, "which theme holds here");
  open(&app, vec![daemon.machine("mac")], options(&daemon.file("cards.json")));
  app.click(80, row(&app, "which theme ho"));
  shows(&app, "which theme holds here");
  assert!(!kept(&app).is_empty(), "{}", app.text());

  // The settings offer the theme of the kit after the one of furb.
  app.press("ctrl+x");
  app.press(",");
  shows(&app, "max_thinking_tokens");
  app.type_text("theme");
  app.press("enter");
  let text = Color::hex(0xe0_def4);
  let lit = || colors(&app, "Settings").is_some_and(|(fg, _)| fg == text);
  assert!(app.wait_until(PATIENCE, lit), "{:?}\n{}", colors(&app, "Settings"), app.text());
  while app.text().contains("Settings") {
    app.press("escape");
  }
  let message = colors(&app, MESSAGE);
  assert_eq!(message, Some((text, Color::hex(0x26_233a))), "{}", app.text());
  assert_eq!(kept(&app), [], "{}", app.text());

  // An edit of the file of the theme in use takes effect with no restart.
  let edit = |theme: &str| {
    fs::write(&look, theme).unwrap();
    app.advance(Duration::from_secs(1));
  };
  edit(&DUSK.replace("#e0def4", "#ffeedd"));
  let edited = Color::hex(0xff_eedd);
  let lit = || colors(&app, MESSAGE).is_some_and(|(fg, _)| fg == edited);
  assert!(app.wait_until(PATIENCE, lit), "{}", app.text());

  // A file that is no theme says why and leaves the window in its colors, until it is one again.
  edit(&DUSK.replace("night = \"#191724\"", "nigth = \"#191724\""));
  shows(&app, "Theme dusk: `vars` holds no night");
  assert!(lit(), "{}", app.text());
  edit(DUSK);
  let lit = || colors(&app, MESSAGE).is_some_and(|(fg, _)| fg == text);
  assert!(app.wait_until(PATIENCE, lit), "{}", app.text());
  assert!(!app.text().contains("Theme dusk"), "{}", app.text());
}
