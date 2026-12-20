//! The box of the context of the open thread: its bar, in the colors of the parts of what the last
//! answer read.

#![cfg(test)]

use opentui::style::Color;

use crate::{
  cards::shows,
  daemon::READS,
  question::opened,
  thread::{LEFT, at, clicked},
};

#[test]
fn the_bar_fills_its_row_and_a_part_that_holds_tokens_takes_a_cell() {
  // The parts read 98k, 8.4k and 17k of 1M: the bar gives each a run of its color, the 8.4k too,
  // which holds less than a cell, and the free room the rest.
  let runs = cache_runs("read the trace of the open", "12%");
  assert_eq!(runs, [3, 1, 1, 30]);
}

#[test]
fn the_bar_keeps_each_part_visible_when_the_read_exceeds_the_model_window() {
  let runs = cache_runs("above the model window", "138%");
  assert_eq!(runs, [34, 1]);
}

fn cache_runs(message: &str, percent: &str) -> Vec<usize> {
  let (app, _daemon, ..) = opened(&format!("{message}\n{READS}"), "each chain.");
  shows(&app, percent);
  clicked(&app, "Context", LEFT, 0);
  shows(&app, "Engine");
  let bar = "━".repeat(35);
  let (x, y) = at(&app, &bar, LEFT);
  // The tab of the cache at the head of the open box shows its other view.
  clicked(&app, "Cache", LEFT, 0);
  shows(&app, "From the cache");
  let frame = app.render();
  let cells = &frame.cells[usize::from(y) * frame.width as usize..][usize::from(x)..][..35];
  let mut runs: Vec<(Color, usize)> = Vec::new();
  for cell in cells {
    match runs.last_mut() {
      Some((color, count)) if *color == cell.fg => *count += 1,
      _ => runs.push((cell.fg, 1)),
    }
  }
  runs.into_iter().map(|one| one.1).collect()
}
