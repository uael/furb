//! solid: the mark of `logo()` in widgets.py as a round body in braille. It turns, a light goes along its strokes, and it turns back.
use super::draw::mix;
use crate::{face::{Cell, GAP}, tree::Tree};
use std::{array, f64::consts::{PI, TAU}};

/// The seconds of a turn, of a round of the light along all strokes, and from one turn to the next, once this way and once back.
const TURN: f64 = 2.565;
const ROUND: f64 = 3.6;
const AGAIN: f64 = TURN + 2.0 * ROUND;
/// How far a ball looks for others, to take on their color: a cell has one ink, so a color that ends at once ends in whole cells.
const BLENDS: f64 = 0.17;
/// How far the light falls, in halves of a cell: each pass spreads the one before, so it is strong at a stroke, round and soft at its end.
const FALLS: [(usize, f64); 3] = [(4, 0.12), (5, 0.3), (6, 0.24)];
const EDGE: usize = 16;

/// The mark on the page: balls as close as the dots, along each stroke.
#[derive(Default)]
pub(super) struct Solid {
  /// What the widget said of its form, of which its balls and its cells at rest are made.
  form: String,
  /// Of each ball its place, half of how wide it is, how much it has of the color of the letter, and where on the way of the light it lies.
  balls: Vec<([f64; 3], f64, f64)>,
  rest: Vec<(u32, Dot)>,
  /// How many times as high as wide a cell is.
  ratio: f64,
  pub(super) wide: usize,
  pub(super) high: usize,
  /// Of the ring and of the letter the color in the dark, in the light and under the light on its way.
  parts: Vec<[u32; 3]>,
  /// When it began to turn, or 0 when it stands still.
  since: f64,
  /// The ground of the page and the color of the light that falls on it, or 0 where nobody knows that ground.
  ground: [u32; 2],
}

/// How near it is, how much it has of the color of the letter, how far it lies on the way of the light, and how light it is there.
type Dot = (f64, f64, f64, f64);

#[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, clippy::cast_precision_loss, reason = "a screen has few dots")]
impl Solid {
  /// `["s", {rows, ratio}, strokes, parts, since]`. A stroke: part, half its width, its span on the way of the light, places of -1 to 1.
  pub(super) fn shown(had: Option<Self>, node: Tree<'_>, color: impl Fn(&str) -> u32) -> Self {
    let form = format!("{:?}", node.list().get(1..3));
    let mut made = had.filter(|one| one.form == form).unwrap_or_default();
    if made.form.is_empty() {
      (made.form, made.high, made.ratio) = (form, node.at(1).get("rows").size().max(1), node.at(1).get("ratio").number());
      made.wide = (made.high as f64 * made.ratio).ceil() as usize;
      for stroke in node.at(2).list() {
        let ([half, from, to], places) = ([1, 2, 3].map(|at| stroke.at(at).number()), stroke.at(4).list());
        made.balls.extend(places.iter().zip(0..).map(|(spot, n)| {
          ([spot.at(0).number(), spot.at(1).number(), half], stroke.at(0).number(), from + (to - from) * f64::from(n) / places.len() as f64)
        }));
      }
      let hues: Vec<f64> = made.balls.iter().map(|([x, y, _], ..)| {
        let (some, all) = made.balls.iter().fold((0.0, 0.0), |(some, all), ([a, b, _], part, _)| {
          let near = (-0.5 * ((x - a).powi(2) + (y - b).powi(2)) / BLENDS.powi(2)).exp();
          (some + near * part, all + near)
        });
        let part = some / all;
        part * part * (3.0 - 2.0 * part)
      }).collect();
      made.balls.iter_mut().zip(hues).for_each(|(ball, hue)| ball.1 = hue);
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
      let (signs, light, hue, most) = seen.fold((0_u32, 0.0, 0.0, Dot::default()), |(signs, light, hue, most), (bit, dot)| (signs | bit, light + dot.3, hue + dot.1, if signs == 0 || dot.0 > most.0 { dot } else { most }));
      (signs, (most.0, hue / f64::from(signs.count_ones().max(1)), most.2, light / f64::from(signs.count_ones().max(1))))
    }).collect()
  }

  pub(super) fn moves(&self) -> bool { self.since > 0.0 }

  /// The sign and the ink of each cell at that time, and how much light falls on each half of a cell of the page around it, for `lights`.
  pub(super) fn now(&self, time: f64) -> (Vec<(u32, u32)>, Vec<f64>) {
    let at = if self.moves() { time - self.since } else { TURN };
    let (first, comes, nth) = ((at / TURN).clamp(0.0, 1.0), ((at - TURN) / 0.7).clamp(0.0, 1.0), (at / AGAIN).floor());
    let turns = ((at - nth * AGAIN) / TURN).clamp(0.0, 1.0);
    let eased = turns.powi(3) * (turns * (turns * 6.0 - 15.0) + 10.0);
    let dots = if turns < 1.0 { &self.picture(eased * TAU * (1.0 - nth % 2.0 * 2.0), -0.14 * (turns * PI).sin()) } else { &self.rest };
    let across = self.wide + 2 * EDGE;
    let mut falls = vec![0.0; across * (self.high * 2 + 2 * EDGE)];
    let cells = dots.iter().enumerate().map(|(nth, &(signs, (_, hue, way, light)))| {
      let ([ring, letter], true) = (self.parts.as_slice(), signs > 0) else { return (GAP, 0) };
      let far = ((way - (at - TURN) / ROUND + 0.62).rem_euclid(1.0) - 0.5) * (1.9 - 0.9 * hue); // the ring is longer
      let near = comes * if far > 0.0 { (-0.5 * (far / 0.07).powi(2)).exp() } else { 1.0 / (far * 12.0).cosh() };
      let (rest, more) = (0.05 + 0.3 * hue, 0.7 - 0.2 * hue); // the letter shines by itself, the ring under the light alone
      let takes = hue.max(0.95 * comes / (far * 5.0).cosh()); // around the light the ring has the color of the letter too
      let [dark, bright, hot] = array::from_fn(|at| ring.get(at).zip(letter.get(at)).map_or(0, |(one, two)| mix(*one, *two, takes, 32.0)));
      let rests = mix(dark, bright, light * (0.2 + 1.28 * first).min(1.0), 24.0);
      for (low, half) in [0x1B, 0xE4].into_iter().enumerate() {
        if let Some(spot) = falls.get_mut((nth / self.wide * 2 + low + EDGE) * across + nth % self.wide + EDGE) {
          *spot = f64::from((signs & half).count_ones()) / 4.0 * (rest * first + more * near);
        }
      }
      (0x2800 + signs, mix(rests, hot, 0.95 * near.powf(1.2), 60.0))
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
  pub(super) fn lights(&self, falls: &[f64], (x, low): (usize, usize), cell: &mut Cell, alone: bool) {
    let half = |n| falls.chunks(self.wide + 2 * EDGE).nth(low.wrapping_mul(2).wrapping_add(EDGE + n))?.get(x.wrapping_add(EDGE)).copied();
    let (Some(one), Some(two), [ground, light], true) = (half(0), half(1), self.ground, self.ground[0] > 0) else { return };
    let falls = |share| Some(mix(ground, light, share, 128.0)).filter(|color| *color != ground);
    if alone && falls(one) != falls(two) {
      (cell.glyph, cell.style.ink, cell.style.paper) = (u32::from('▀'), falls(one).unwrap_or(ground), falls(two).unwrap_or(0));
    } else {
      cell.style.paper = falls(f64::midpoint(one, two)).unwrap_or(0);
    }
  }
}
