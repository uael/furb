//! glide: how many rows below its place on the page the talk stands. The window turns it by whole rows alone, so this holds what a hand turned and no page shows yet.

#[derive(Default)]
pub(crate) struct Glide {
  pub(crate) wants: f64,
  /// So many rows were asked for and did not come yet.
  asked: f64,
}

impl Glide {
  /// The hand turns it by so much, where so many rows stand ready above it and below. Says how many to ask for.
  pub(crate) fn turns(&mut self, by: f64, [above, below]: [f64; 2]) -> f64 {
    self.wants = (self.wants + by).clamp(-below, above);
    let more = self.wants.round() - self.asked;
    // Rows the other way wait for those that are under way, or a page would not tell whose move it shows.
    if more * self.asked < 0.0 { return 0.0 }
    self.asked += more;
    more
  }

  /// A page came on which it stands so many rows lower.
  pub(crate) fn comes(&mut self, moved: f64, [above, below]: [f64; 2]) {
    // What nobody asked for is a move of the window, as when an answer grows.
    let own = moved.clamp(self.asked.min(0.0), self.asked.max(0.0));
    [self.wants, self.asked] = [self.wants, self.asked].map(|rows| (rows - own).clamp(-below, above));
  }

  /// The hand let go so many frames ago, and it goes to the nearest whole row. Says whether it moves still.
  pub(crate) fn rests(&mut self, frames: u8) -> bool {
    // What did not come for a second never does, as when another session took the place of this one.
    if self.asked == 0.0 || frames > 60 { (self.wants, self.asked) = (if self.wants.abs() < 0.05 { 0.0 } else { self.wants / 2.0 }, 0.0) }
    self.wants != 0.0 || self.asked != 0.0
  }
}

#[cfg(test)]
mod tests {
  use super::Glide;
  use std::{collections::VecDeque, iter::repeat_n};

  /// The talk jumped by whole rows. Now each point of the fingers moves it by a point, however late the rows come, also at an end and back, and it rests on the nearest
  /// row. An answer that grows under it goes on.
  #[test]
  fn the_talk_follows_the_fingers() {
    for late in 0..4 {
      let (mut glide, mut hand, mut row, mut asks) = (Glide::default(), 50.0, 50.0, VecDeque::from(vec![0.0; late]));
      let beside = |row: f64| [(100.0 - row).min(16.0), row.min(16.0)];
      let turns = [(30, 0.3), (40, -0.2), (12, 2.5), (50, 0.7), (20, -0.6), (6, 1.6), (20, 0.0)];
      for by in turns.into_iter().flat_map(|(times, by)| repeat_n(by, times)) {
        hand = f64::clamp(hand + by, 0.0, 100.0);
        asks.push_back(if by == 0.0 { glide.rests(0); 0.0 } else { glide.turns(by, beside(row)) });
        let moved = asks.pop_front().unwrap_or_default();
        row += moved;
        glide.comes(moved, beside(row));
        let off = (row + glide.wants - hand).abs();
        assert!(off < if by == 0.0 { 0.51 } else { 1e-6 } && row <= 100.0, "{off} rows off his fingers at row {row}, with rows {late} turns late");
      }
      assert!(!glide.rests(0), "it never rests");
    }
    let mut end = Glide::default();
    end.turns(0.3, [16.0, 0.0]);
    end.comes(-1.0, [16.0, 0.0]);
    assert!(end.wants < 0.5, "an answer that grows stands still under his hand");
  }
}
