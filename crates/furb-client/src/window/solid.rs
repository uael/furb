//! solid: a mark of a few strokes as a round body in the dots of braille, which turns once, and then a light goes along its strokes without end.
//! It moves by the clock, with no step of the widgets. `logo()` in `crates/furb-client/widgets/widgets.py` says its form and its colors.
use super::draw::mix;
use crate::{face::{Cell, GAP}, tree::Tree};
use std::f64::consts::{PI, TAU};

/// The seconds of the turn, and those in which the light goes once along all strokes.
const TURN: f64 = 2.565;
const ROUND: f64 = 3.6;
/// How far the light falls, in halves of a cell: the second pass spreads the first, so it is strong at a stroke and soft at its end.
const FALLS: [(usize, f64); 2] = [(2, 0.6), (6, 0.4)];
const EDGE: usize = 8;

/// The mark on the page: balls as close as the dots, along each stroke.
#[derive(Default)]
pub(super) struct Solid {
  /// What the widget said of its form, of which its balls and its cells at rest are made.
  form: String,
  /// Of each ball its place, half of how wide it is, its part, and how far it lies on the way of the light.
  balls: Vec<([f64; 3], usize, f64)>,
  rest: Vec<(u32, Dot)>,
  /// How many times as high as wide a cell is.
  ratio: f64,
  pub(super) wide: usize,
  pub(super) high: usize,
  /// Of each part its color in the dark, in the light and under the light on its way.
  parts: Vec<[u32; 3]>,
  /// When it began to turn, or 0 when it stands still.
  since: f64,
  /// The ground of the page and the color of the light that falls on it, or 0 where nobody knows that ground.
  ground: [u32; 2],
}

/// How near it is, its part, how far it lies on the way of the light, and how light it is there.
type Dot = (f64, usize, f64, f64);

#[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, clippy::cast_precision_loss, reason = "a screen has few dots")]
impl Solid {
  /// The mark of `["s", {rows, ratio}, strokes, parts, since]`. Its balls stay while its form does. A stroke is its part, half of how wide
  /// it is, where on the way of the light it begins and ends, and its places between -1 and 1.
  pub(super) fn shown(had: Option<Self>, node: Tree<'_>, color: impl Fn(&str) -> u32) -> Self {
    let form = format!("{:?}", node.list().get(1..3));
    let mut made = had.filter(|one| one.form == form).unwrap_or_default();
    if made.form.is_empty() {
      (made.form, made.high, made.ratio) = (form, node.at(1).get("rows").size().max(1), node.at(1).get("ratio").number());
      made.wide = (made.high as f64 * made.ratio).ceil() as usize;
      for stroke in node.at(2).list() {
        let ([half, from, to], places) = ([1, 2, 3].map(|at| stroke.at(at).number()), stroke.at(4).list());
        made.balls.extend(places.iter().zip(0..).map(|(place, n)| {
          ([place.at(0).number(), place.at(1).number(), half], stroke.at(0).size(), from + (to - from) * f64::from(n) / places.len() as f64)
        }));
      }
      made.rest = made.picture(0.0, 0.0);
    }
    made.parts = node.at(3).list().iter().map(|one| [0, 1, 2].map(|at| color(one.at(at).text()))).collect();
    made.since = node.at(4).number();
    made.ground = [0, 1].map(|at| color(node.at(5).at(at).text()));
    made
  }

  /// The cells of the body turned so far around and to the front: the bits of each sign, and its nearest dot, as light as all of them.
  fn picture(&self, yaw: f64, pitch: f64) -> Vec<(u32, Dot)> {
    let (wide, high) = (self.wide * 2, self.high * 4);
    let ((sin, cos), (up, level)) = (yaw.sin_cos(), pitch.sin_cos());
    let mut front = vec![None::<Dot>; wide * high];
    for &([x, y, half], part, way) in &self.balls {
      let far = y * up - x * sin * level;
      let near = self.high as f64 * 1.84 * 4.4 / (4.4 - far);
      let scale = [near * self.ratio / 2.0, near];
      let (x, y) = (wide as f64 / 2.0 + x * cos * scale[0], high as f64 / 2.0 + (y * level + x * sin * up) * near);
      let reach = |at: f64, scale: f64, end: usize| (at - half * scale) as usize..((at + half * scale) as usize + 1).min(end);
      for (low, right) in reach(y, scale[1], high).flat_map(|low| reach(x, scale[0], wide).map(move |right| (low, right))) {
        let (right_, down) = ((right as f64 + 0.5 - x) / scale[0] / half, (low as f64 + 0.5 - y) / scale[1] / half);
        let faces = [right_, down, (1.0 - right_ * right_ - down * down).sqrt()]; // none where the ball is not
        let near = far + faces[2] * half;
        let Some(spot) = front.get_mut(low * wide + right).filter(|spot| near > spot.map_or(-9.0, |spot| spot.0)) else { continue };
        let toward = |light: [f64; 3]| faces.iter().zip(light).map(|(one, two)| one * two).sum::<f64>().max(0.0);
        let edge = (1.0 - faces[2]).powf(2.4) * toward([0.85, -0.38, 0.0]);
        let light = toward([-0.41, -0.564, 0.718]) + 0.5 * toward([-0.22, -0.302, 0.928]).powi(18) + 0.5 * edge;
        *spot = Some((near, part, way, light.min(1.0) * (0.92 + 0.18 * near).clamp(0.7, 1.0)));
      }
    }
    (0..self.wide * self.high).map(|nth| {
      // The dots of a cell, in the order of the bits of its sign.
      let seen = [(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 0), (3, 1)].into_iter().zip(0..)
        .filter_map(|((low, at), bit)| Some((1 << bit, (*front.get((nth / self.wide * 4 + low) * wide + nth % self.wide * 2 + at)?)?)));
      let (signs, light, most) = seen.fold((0_u32, 0.0, Dot::default()), |(signs, light, most), (bit, dot)| (signs | bit, light + dot.3, if signs == 0 || dot.0 > most.0 { dot } else { most }));
      (signs, (most.0, most.1, most.2, light / f64::from(signs.count_ones().max(1))))
    }).collect()
  }

  pub(super) fn moves(&self) -> bool {
    self.since > 0.0
  }

  /// The sign and the ink of each cell at that time, and how much light falls on each half of a cell of the page around it, for `lights`.
  pub(super) fn now(&self, time: f64) -> (Vec<(u32, u32)>, Vec<f64>) {
    let at = if self.moves() { time - self.since } else { TURN };
    let (turns, comes) = ((at / TURN).clamp(0.0, 1.0), ((at - TURN) / 0.7).clamp(0.0, 1.0));
    let eased = turns.powi(3) * (turns * (turns * 6.0 - 15.0) + 10.0);
    let dots = if turns < 1.0 { &self.picture(eased * TAU, -0.14 * (turns * PI).sin()) } else { &self.rest };
    let across = self.wide + 2 * EDGE;
    let mut falls = vec![0.0; across * (self.high * 2 + 2 * EDGE)];
    let cells = dots.iter().enumerate().map(|(nth, &(signs, (_, part, way, light)))| {
      let Some([dark, bright, hot]) = self.parts.get(part).filter(|_| signs > 0) else { return (GAP, 0) };
      let far = (way - (at - TURN) / ROUND + 0.62).rem_euclid(1.0) - 0.5;
      let near = comes * if far > 0.0 { (-0.5 * (far / 0.07).powi(2)).exp() } else { 1.0 / (far * 12.0).cosh() };
      let (rest, more) = if part == 0 { (0.05, 0.3) } else { (0.5, 0.65) }; // the letter shines by itself, and the ring under the light alone
      let rests = mix(*dark, *bright, light * (0.2 + 1.28 * turns).min(1.0), 24.0);
      for (low, half) in [0x1B, 0xE4].into_iter().enumerate() {
        if let Some(spot) = falls.get_mut((nth / self.wide * 2 + low + EDGE) * across + nth % self.wide + EDGE) {
          *spot = f64::from((signs & half).count_ones()) / 4.0 * (rest * turns + more * near);
        }
      }
      (0x2800 + signs, mix(rests, *hot, 0.95 * near.powf(1.2), 60.0))
    }).collect();
    let mut all = vec![0.0; falls.len()];
    for (far, share) in FALLS {
      for step in [1, across] {
        falls = (0..falls.len()).map(|at| (0..=2 * far).filter_map(|n| falls.get((at + n * step).checked_sub(far * step)?)).sum::<f64>() / (2 * far + 1) as f64).collect();
      }
      all.iter_mut().zip(&falls).for_each(|(all, one)| *all += one * share);
    }
    (cells, all)
  }

  /// Light a cell of the page that stands so far from the first one of the mark. Alone, an empty one shows the light of both its halves.
  pub(super) fn lights(&self, falls: &[f64], (right, low): (usize, usize), cell: &mut Cell, alone: bool) {
    let half = |nth| falls.chunks(self.wide + 2 * EDGE).nth(low.wrapping_mul(2).wrapping_add(EDGE + nth))?.get(right.wrapping_add(EDGE)).copied();
    let (Some(one), Some(two), [ground, light], true) = (half(0), half(1), self.ground, self.ground[0] > 0) else { return };
    let dots = if cell.glyph >> 8 == 0x28 { (cell.glyph & 0xFF).count_ones() } else { 0 };
    let falls = |share| Some(mix(ground, light, share * (0.35 + 0.65 * f64::from(dots) / 8.0), 128.0)).filter(|color| *color != ground);
    if alone && falls(one) != falls(two) {
      (cell.glyph, cell.style.ink, cell.style.paper) = (u32::from('▀'), falls(one).unwrap_or(ground), falls(two).unwrap_or(0));
    } else {
      cell.style.paper = falls(f64::midpoint(one, two)).unwrap_or(0);
    }
  }
}
