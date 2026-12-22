//! The probes of a frame of the window, which need no judge. Each finding names its row and its
//! column, counted from 0 as the cells of the JSON of a frame count them, and the rule of the whole
//! that it breaks: one set of colors and one scale of spacing, in the tokens of the window alone;
//! each box as wide inside on its left as on its right, and as high above as below; each slot of a
//! repeated row in one column; and each box the same at each size.

use std::{collections::BTreeMap, ops::RangeInclusive};

use furb_window::tokens::{HEAD, TEXT, Tokens};

use crate::frame::{Cell, Frame, Rgb};

/// A finding of a probe.
#[derive(Debug, Clone, PartialEq, Eq)]
pub(crate) struct Finding {
  pub(crate) row: usize,
  pub(crate) col: usize,
  pub(crate) says: String,
}

/// The insets of a box that the scale of spacing names: none, the column of a head, and the column
/// of a text under it.
fn scale() -> [usize; 3] {
  [0, usize::from(HEAD), usize::from(TEXT)]
}

/// An inset this small or smaller is a padding: on the right, it holds a part that the box aligns
/// on its right, so it answers the inset on its left. A larger one is free room.
const PAD: usize = 3;

/// The glyphs of a bar or a border, which stand on the edge of a box and are not its content.
const BARS: &str = "┃│▌▐▍▎▏█▕";

/// The half and the quarter blocks that carry a box by half a cell on a side, each by the side that
/// it carries: the left, the right, the top and the bottom. A quarter block is a corner, and the
/// bar of a card in half a column is its border, so their color may be another than the ground.
const HALVES: [&str; 4] = ["▐▗▝", "▌▖▘", "▄▗▖", "▀▝▘"];

/// The look of a cell: its color, its ground and its attributes.
type Look = (Rgb, Rgb, u8);

/// A piece of a row: its look, and its first and its last column.
type Piece = (Look, usize, usize);

/// The rows of one repeated part: each row, and the first and the last column of each of its
/// slots.
type Rows = Vec<(usize, Vec<(usize, usize)>)>;

/// The insets of a part at each size, by its ground, the start of its text and its rank among the
/// parts of that ground and that start.
type Ranks<'a> = BTreeMap<(Rgb, String, usize), Vec<(&'a str, [usize; 4], bool)>>;

/// The first row of the feed, under the one row of the head of the window: the scroll of the feed
/// cuts a part there, so the inset above a part that starts on it says nothing.
const FEED: usize = 1;

/// How many characters of its text name a part at each size: a narrow size wraps and cuts a text
/// after its start.
const NAMES: usize = 24;

/// The findings of a frame in one of some themes: its colors, its boxes and its repeated rows.
pub(crate) fn probe(frame: &Frame, themes: &[Tokens]) -> Vec<Finding> {
  let cells = frame.cells();
  let tokens = dressed(&cells, themes);
  let mut findings = colors(&cells, &palette(&tokens));
  for found in boxes(&cells, base(&tokens)) {
    findings.extend(found.findings());
  }
  findings.extend(slots(&cells));
  findings
}

/// The theme of a frame: the last of some themes whose ground a cell of it takes, or the one of
/// furb.
fn dressed(cells: &[Vec<Cell>], themes: &[Tokens]) -> Tokens {
  let worn = |one: &&Tokens| cells.iter().flatten().any(|cell| cell.bg == base(one));
  themes.iter().rev().find(worn).copied().unwrap_or_else(|| Tokens::on(None))
}

/// The ground of the window.
fn base(tokens: &Tokens) -> Rgb {
  Rgb([tokens.base.r, tokens.base.g, tokens.base.b])
}

/// Each color that the tokens give, and each of them under the veil of a list part.
fn palette(tokens: &Tokens) -> Vec<Rgb> {
  let named = [
    tokens.base,
    tokens.panel,
    tokens.raised,
    tokens.lifted,
    tokens.border,
    tokens.text,
    tokens.prose,
    tokens.hover,
    tokens.muted,
    tokens.accent,
    tokens.attention,
    tokens.danger,
    tokens.added,
    tokens.live,
    tokens.added_ground,
    tokens.removed_ground,
  ];
  let named = named
    .into_iter()
    .chain(tokens.hues)
    .chain(tokens.projects.iter().flat_map(|one| [one.letters, one.ground]))
    .chain(tokens.syntax.map(|(_, color)| color));
  let mut colors: Vec<Rgb> = named.map(|color| Rgb([color.r, color.g, color.b])).collect();
  let (veil, alpha) = ([tokens.veil.r, tokens.veil.g, tokens.veil.b], u16::from(tokens.veil.a));
  let veiled = colors.iter().map(|color| {
    let mut mixed = color.0;
    for (one, over) in mixed.iter_mut().zip(veil) {
      let both = (u16::from(*one) * (255 - alpha) + u16::from(over) * alpha) / 255;
      *one = u8::try_from(both).unwrap_or(u8::MAX);
    }
    Rgb(mixed)
  });
  colors.extend(veiled.collect::<Vec<_>>());
  colors
}

/// The block elements, by which a terminal with no protocol of images draws the pixels of one.
const PIXELS: RangeInclusive<char> = '\u{2580}'..='\u{259f}';

/// The fewest cells of block elements in a row of an image.
const IMAGE: usize = 4;

/// Whether a cell holds pixels of an image.
fn pixels(cell: &Cell) -> bool {
  cell.glyph.chars().next().is_some_and(|one| PIXELS.contains(&one))
}

/// Each color of a glyph or of a ground that no token gives, once, at its first cell, with how
/// many cells take it. A color one step from a token is that token, rounded by a blend. A cell of
/// a block element is pixels of an image, as a terminal with no protocol of images draws one,
/// whose colors are its own: the window draws no other block element in a color of no token.
fn colors(cells: &[Vec<Cell>], palette: &[Rgb]) -> Vec<Finding> {
  let near = |color: Rgb| {
    palette.iter().any(|token| token.0.iter().zip(color.0).all(|(a, b)| a.abs_diff(b) <= 1))
  };
  let mut seen: BTreeMap<(Rgb, &str), (usize, usize, usize)> = BTreeMap::new();
  for (row, line) in cells.iter().enumerate() {
    for (col, cell) in line.iter().enumerate().filter(|(_, cell)| !pixels(cell)) {
      let glyph = (!cell.glyph.trim().is_empty()).then_some(cell.fg);
      for (color, role) in [(glyph, "glyph"), (Some(cell.bg), "ground")] {
        let Some(color) = color.filter(|color| !near(*color)) else { continue };
        seen.entry((color, role)).and_modify(|found| found.2 += 1).or_insert((row, col, 1));
      }
    }
  }
  let finding =
    |((color, role), (row, col, count)): ((Rgb, &str), (usize, usize, usize))| Finding {
      row,
      col,
      says: format!("the color {} of a {role} is no token ({count} cells)", String::from(color)),
    };
  seen.into_iter().map(finding).collect()
}

/// A box: a rectangle of one ground other than the base, and the insets of its content, which is
/// each glyph and each cell of another ground in it. A bar on its edge is its border: the inset
/// holds it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) struct Boxed {
  pub(crate) ground: Rgb,
  pub(crate) top: usize,
  pub(crate) left: usize,
  pub(crate) bottom: usize,
  pub(crate) right: usize,
  /// The insets of its content: left, right, above and below. None for an empty box.
  pub(crate) insets: Option<[usize; 4]>,
}

impl Boxed {
  fn findings(&self) -> Vec<Finding> {
    let Some([left, right, above, below]) = self.insets else { return Vec::new() };
    let at = |says: String| Finding { row: self.top, col: self.left, says };
    let name = format!(
      "the box {} of rows {} to {} and columns {} to {}",
      String::from(self.ground),
      self.top,
      self.bottom,
      self.left,
      self.right
    );
    let mut findings = Vec::new();
    if right <= PAD && left != right {
      findings.push(at(format!(
        "{name} is {left} cells wide inside on its left and {right} on its right"
      )));
    }
    if self.bottom > self.top + 1 && above != below && above <= PAD && below <= PAD {
      findings.push(at(format!("{name} is {above} rows high inside above and {below} below")));
    }
    let outside = [left, above, below].into_iter().chain((right <= PAD).then_some(right));
    let scale = scale();
    for inset in outside.filter(|inset| *inset <= PAD && !scale.contains(inset)) {
      findings.push(at(format!(
        "{name} has an inset of {inset}, which the scale {scale:?} does not name"
      )));
    }
    findings
  }
}

/// The boxes of a frame, each as wide and as high as its ground: a ground that does not fill the
/// rectangle that holds it, or that is one or two cells wide, is no box.
pub(crate) fn boxes(cells: &[Vec<Cell>], base: Rgb) -> Vec<Boxed> {
  let (rows, cols) = (cells.len(), cells.first().map_or(0, Vec::len));
  let mut seen = vec![vec![false; cols]; rows];
  let at = |y: usize, x: usize| cells.get(y).and_then(|line| line.get(x));
  let mut found = Vec::new();
  for row in 0..rows {
    for col in 0..cols {
      let Some(ground) = at(row, col).map(|cell| cell.bg).filter(|bg| *bg != base) else {
        continue;
      };
      if !marked(&mut seen, row, col) {
        continue;
      }
      let (mut stack, mut area) = (vec![(row, col)], Vec::new());
      while let Some((y, x)) = stack.pop() {
        area.push((y, x));
        let next = [(y + 1, x), (y.wrapping_sub(1), x), (y, x + 1), (y, x.wrapping_sub(1))];
        for (y, x) in next {
          if at(y, x).is_some_and(|cell| cell.bg == ground) && marked(&mut seen, y, x) {
            stack.push((y, x));
          }
        }
      }
      let (top, bottom) = bounds(area.iter().map(|at| at.0));
      let (left, right) = bounds(area.iter().map(|at| at.1));
      if right - left >= 2 && area.len() * 10 >= (bottom - top + 1) * (right - left + 1) * 9 {
        let mut one = Boxed { ground, top, left, bottom, right, insets: None };
        one.halves(cells);
        one.insets = insets(cells, &one);
        found.push(one);
      }
    }
  }
  found
}

/// Whether a cell of a grid was not seen yet, which it now is; a cell outside the grid never is.
fn marked(seen: &mut [Vec<bool>], y: usize, x: usize) -> bool {
  match seen.get_mut(y).and_then(|line| line.get_mut(x)) {
    Some(one) if !*one => {
      *one = true;
      true
    }
    _ => false,
  }
}

impl Boxed {
  /// The box with each side that a row or a column of half blocks carries on: such a side, as the
  /// round edge or the bar of a card, stands in the cell of the half block. The sides of a column
  /// come first, so a row of half blocks reaches the corners of the box.
  fn halves(&mut self, cells: &[Vec<Cell>]) {
    let half = |row: usize, col: usize, side: usize| {
      let cell = cells.get(row).and_then(|line| line.get(col));
      cell.is_some_and(|cell| {
        !cell.glyph.is_empty() && HALVES.get(side).is_some_and(|one| one.contains(&cell.glyph))
      })
    };
    let Self { top, bottom, .. } = *self;
    let column = |col: usize, side| (top..=bottom).all(|row| half(row, col, side));
    if self.left > 0 && column(self.left - 1, 0) {
      self.left -= 1;
    }
    if column(self.right + 1, 1) {
      self.right += 1;
    }
    let Self { left, right, .. } = *self;
    let row = |at: usize, side| (left..=right).all(|col| half(at, col, side));
    if top > 0 && row(top - 1, 2) {
      self.top -= 1;
    }
    if row(bottom + 1, 3) {
      self.bottom += 1;
    }
  }
}

/// A half or a quarter block on the edge of a box, which is the box and not its content.
fn grounds(cell: &Cell) -> bool {
  !cell.glyph.is_empty() && HALVES.iter().any(|side| side.contains(&cell.glyph))
}

fn bounds(values: impl Iterator<Item = usize> + Clone) -> (usize, usize) {
  (values.clone().min().unwrap_or_default(), values.max().unwrap_or_default())
}

fn insets(cells: &[Vec<Cell>], one: &Boxed) -> Option<[usize; 4]> {
  let edge = |col: usize, cell: &Cell| {
    (col == one.left || col == one.right) && BARS.contains(cell.glyph.as_str())
  };
  let content = (one.top..=one.bottom).flat_map(|row| {
    (one.left..=one.right).filter_map(move |col| {
      let cell = cells.get(row)?.get(col)?;
      let shows = !cell.glyph.trim().is_empty() || cell.bg != one.ground;
      (shows && !edge(col, cell) && !grounds(cell)).then_some((row, col))
    })
  });
  let content: Vec<(usize, usize)> = content.collect();
  let (first, last) = bounds(content.iter().map(|at| at.0));
  let (start, end) = bounds(content.iter().map(|at| at.1));
  (!content.is_empty())
    .then(|| [start - one.left, one.right - end, first - one.top, one.bottom - last])
}

/// The rows that repeat one part: rows of the same looks in the same order, in the same box or on
/// the base. Each slot of such rows starts in one column or ends in one column, else it is a
/// finding, but a slot that follows the slot before it with no blank in each row. Two slots split
/// where the look changes, or at a blank that a glyph of another look follows. A bar is the border
/// of a part, and no slot. A row of the pixels of an image repeats no part: a row of `IMAGE` cells
/// of block elements or more, as the edge of a card of two holds fewer.
fn slots(cells: &[Vec<Cell>]) -> Vec<Finding> {
  let mut parts: BTreeMap<Vec<Look>, Rows> = BTreeMap::new();
  let image = |line: &&Vec<Cell>| line.iter().filter(|cell| pixels(cell)).count() >= IMAGE;
  for (row, line) in cells.iter().enumerate().filter(|(_, line)| !image(line)) {
    let pieces = pieces(line);
    if pieces.len() >= 2 {
      let looks = pieces.iter().map(|piece| piece.0).collect();
      parts
        .entry(looks)
        .or_default()
        .push((row, pieces.into_iter().map(|piece| (piece.1, piece.2)).collect()));
    }
  }
  let mut findings = Vec::new();
  for rows in parts.values().filter(|rows| rows.len() >= 2) {
    // Each row of one part holds as many pieces as its looks, so each holds each slot.
    let Some(&(first_row, ref first)) = rows.first() else { continue };
    for slot in 0..first.len() {
      // A slot that follows the slot before it with no blank flows with it, as code and prose do.
      let glued = |(_, pieces): &(usize, Vec<(usize, usize)>)| {
        let before = slot.checked_sub(1).and_then(|before| pieces.get(before));
        pieces.get(slot).zip(before).is_some_and(|(this, before)| this.0 == before.1 + 1)
      };
      if rows.iter().all(glued) {
        continue;
      }
      let taken = rows.iter().filter_map(|(row, pieces)| Some((row, *pieces.get(slot)?)));
      let starts: Vec<usize> = taken.clone().map(|(_, piece)| piece.0).collect();
      let ends: Vec<usize> = taken.clone().map(|(_, piece)| piece.1).collect();
      let one = |all: &[usize]| all.iter().all(|at| Some(at) == all.first());
      if one(&starts) || one(&ends) {
        continue;
      }
      let places: Vec<String> =
        taken.map(|(row, piece)| format!("row {row} {}-{}", piece.0, piece.1)).collect();
      let says = format!(
        "the slot {} of a repeated row neither starts nor ends in one column: {}",
        slot + 1,
        places.join(", ")
      );
      findings.push(Finding {
        row: first_row,
        col: starts.first().copied().unwrap_or_default(),
        says,
      });
    }
  }
  findings
}

/// The pieces of a row: the look of each, and its first and its last column.
fn pieces(line: &[Cell]) -> Vec<Piece> {
  let look = |cell: &Cell| (cell.fg, cell.bg, cell.attributes);
  let shows = |cell: &Cell| {
    (!cell.glyph.trim().is_empty() && !BARS.contains(cell.glyph.as_str())) || cell.glyph.is_empty()
  };
  let mut pieces: Vec<Piece> = Vec::new();
  let mut open = false;
  for (col, cell) in line.iter().enumerate() {
    if !shows(cell) {
      let next = line.get(col + 1).filter(|next| shows(next));
      open =
        open && next.is_some_and(|next| pieces.last().is_some_and(|piece| piece.0 == look(next)));
      continue;
    }
    match pieces.last_mut() {
      Some(piece) if open && piece.0 == look(cell) => piece.2 = col,
      _ => pieces.push((look(cell), col, col)),
    }
    open = true;
  }
  pieces
}

/// The parts of the same step at each size whose insets differ. A part is a box of two rows or more
/// and ten columns or more, and a part at one size is the part of the same ground and the same
/// start of its text at another, so a feed that scrolls otherwise at each size compares each part
/// with itself. A side counts only where it is a padding at both sizes, and the side above only
/// where the part does not start on the first row of the feed at either size.
pub(crate) fn sizes(frames: &[(String, Frame)], themes: &[Tokens]) -> Vec<String> {
  let mut ranks: Ranks = BTreeMap::new();
  for (size, frame) in frames {
    let cells = frame.cells();
    let parts = boxes(&cells, base(&dressed(&cells, themes)))
      .into_iter()
      .filter(|one| one.bottom > one.top && one.right - one.left >= 9);
    let mut seen: BTreeMap<(Rgb, String), usize> = BTreeMap::new();
    for one in parts {
      let named = (one.ground, start(&cells, &one));
      let rank = *seen.entry(named.clone()).and_modify(|rank| *rank += 1).or_insert(0);
      if let Some(insets) = one.insets {
        ranks.entry((named.0, named.1, rank)).or_default().push((size, insets, one.top == FEED));
      }
    }
  }
  let same = |(_, one, cut): &(&str, [usize; 4], bool),
              (_, other, first): &(&str, [usize; 4], bool)| {
    let above = |side: usize| side == 2 && (*cut || *first);
    one
      .iter()
      .zip(other)
      .enumerate()
      .all(|(side, (a, b))| above(side) || a == b || *a > PAD || *b > PAD)
  };
  let differ = ranks
    .into_iter()
    .filter(|(_, seen)| seen.first().is_some_and(|first| seen.iter().any(|one| !same(one, first))));
  differ
    .map(|((ground, start, _), seen)| {
      let each: Vec<String> = seen
        .iter()
        .map(|(size, [left, right, above, below], _)| {
          format!("{size} left {left} right {right} above {above} below {below}")
        })
        .collect();
      format!(
        "the part {} that starts `{start}` has other insets at another size: {}",
        String::from(ground),
        each.join(", ")
      )
    })
    .collect()
}

/// The start of the text of a part: its content, row by row, with one space for each run of
/// blanks.
fn start(cells: &[Vec<Cell>], one: &Boxed) -> String {
  let rows = (one.top..=one.bottom).map(|row| {
    let line = cells.get(row).and_then(|line| line.get(one.left..=one.right)).unwrap_or_default();
    line
      .iter()
      .filter(|cell| !grounds(cell) && !BARS.contains(cell.glyph.as_str()))
      .map(|cell| cell.glyph.as_str())
      .collect::<String>()
  });
  let text = rows.collect::<Vec<_>>().join(" ");
  text.split_whitespace().collect::<Vec<_>>().join(" ").chars().take(NAMES).collect()
}
