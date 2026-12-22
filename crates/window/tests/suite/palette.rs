//! The palette of the window, which the probes of furb-frames hold each frame to: the contrast of
//! each text and the steps of its surfaces.

#![cfg(test)]

use furb_window::tokens::Tokens;
use opentui::style::Color;

/// The relative luminance of a color, as WCAG 2 defines it.
fn luminance(color: Color) -> f64 {
  let linear = |channel: u8| {
    let share = f64::from(channel) / 255.0;
    if share <= 0.03928 { share / 12.92 } else { ((share + 0.055) / 1.055).powf(2.4) }
  };
  0.2126 * linear(color.r) + 0.7152 * linear(color.g) + 0.0722 * linear(color.b)
}

fn contrast(one: Color, other: Color) -> f64 {
  let (light, dark) = (luminance(one).max(luminance(other)), luminance(one).min(luminance(other)));
  (light + 0.05) / (dark + 0.05)
}

#[test]
fn each_color_of_a_text_keeps_a_contrast_of_4_5_to_1_on_each_surface() {
  let tokens = Tokens::on(None);
  let texts = [tokens.text, tokens.muted, tokens.accent, tokens.attention, tokens.danger];
  for text in texts.into_iter().chain(tokens.hues) {
    for surface in [tokens.base, tokens.panel, tokens.raised, tokens.lifted] {
      let ratio = contrast(text, surface);
      assert!(ratio >= 4.5, "{text:?} on {surface:?} has a contrast of {ratio:.2}");
    }
  }
  for badge in tokens.projects {
    let ratio = contrast(badge.letters, badge.ground);
    assert!(ratio >= 4.5, "{badge:?} has a contrast of {ratio:.2}");
  }
}

#[test]
fn a_surface_is_the_background_of_the_terminal_mixed_toward_white_by_a_step_of_the_scale() {
  let tokens = Tokens::on(Some(Color::rgb(0, 0, 0)));
  assert_eq!(tokens.base, Color::default_with(0, 0, 0));
  assert_eq!(tokens.panel, Color::default_with(0, 0, 0));
  // 7, 13 and 26 parts of 100 of white.
  let steps = [tokens.raised, tokens.lifted, tokens.border];
  assert_eq!(steps, [17, 33, 66].map(|grey| Color::rgb(grey, grey, grey)));
}

#[test]
fn a_light_terminal_takes_the_dark_background_of_the_window() {
  let tokens = Tokens::on(Some(Color::rgb(250, 250, 250)));
  assert_eq!([tokens.base, tokens.panel], [Color::rgb(10, 10, 10); 2]);
}

#[test]
fn an_unreported_terminal_background_stays_transparent() {
  let tokens = Tokens::on(None);
  assert_eq!([tokens.base, tokens.panel], [Color::default_with(10, 10, 10); 2]);
}
