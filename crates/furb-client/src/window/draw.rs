//! draw: a tree of widgets becomes a page of cells, which a face shows.
//! Only this knows how wide a text is, and `fit` and `feed` alone hide rows. `fit` says how many.
use crate::face::{BOLD, CARET, CLUSTERS, Cell, DIMMED, GAP, ITALIC, LARGE, Letters, MONO, OPEN, Page, REVERSE, Room, Row, SPACE, STRIKE, Signs, Style, UNDER, blank, clip, put, span};
use crate::{List, tree::{DEEP, Tree}};
use bumpalo::Bump;
use std::{array, collections::HashMap, f64::consts::{PI, TAU}, hash::{DefaultHasher, Hash as _, Hasher as _}, iter::{once, repeat, repeat_n}, mem, ops::{Range, RangeInclusive}};
use unicode_segmentation::UnicodeSegmentation as _;
use unicode_width::UnicodeWidthStr as _;

/// How long the text of the feed must rest before what it brought under a pointer that did not move lights up, and before the widgets hear alone
/// how tall things are. While a hand goes on, its next input brings that along, so no step runs that changes nothing.
pub(super) const STILL: f64 = 0.06;
/// A mark beside a text, such as the number of its line. A copy leaves it out.
const ASIDE: u16 = 128;
/// The text of a row goes on in the next one: in the same word, or after a space.
const ON: u16 = 256;
const SPACED: u16 = 512;
/// The one light of the page goes over these cells, drawn from the clock with no step of the widgets.
const GLOW: u16 = 1024;
/// A spinner turns there.
const TURNS: u16 = 4096;
/// What a person seeks stands there, and begins there.
const SOUGHT: u16 = 8192;
const FIRST: u16 = 1 << 14;
/// What a spinner shows, one after the other, eight in a second.
const SPINNER: [char; 8] = ['⣇', '⡏', '⠟', '⠻', '⢹', '⣸', '⣴', '⣦'];
/// The columns that the light goes in a second, and less at both ends of its path.
const SPEED: f64 = 20.0;
/// The seconds in which it swells once. It keeps one form for three of them, and the next one comes in over the last half of the third.
const ROUND: f64 = 2.4;
const STAYS: f64 = 3.0 * ROUND;
/// The columns to which it reaches at most.
const REACH: f64 = 14.0;
/// How much brighter or darker a cell gets in a second at most, so that a word that comes or goes lets no other one flash.
const CHANGE: f64 = 7.5;
/// How much of it a word has at most while it is elsewhere.
const QUIET: f64 = 0.3;
/// The steps of a light between dark and bright. Cells beside each other share one, and most keep theirs from one picture to the next.
const SHADES: f64 = 16.0;
/// Each word of a style with its mark.
const MARKS: [(&str, u16); 12] = [
  ("bold", BOLD), ("dimmed", DIMMED), ("italic", ITALIC), ("under", UNDER), ("strike", STRIKE), ("reverse", REVERSE), ("aside", ASIDE), ("caret", CARET),
  ("glow", GLOW), ("turns", TURNS), ("mono", MONO), ("large", LARGE),
];
const NEWLINE: u32 = 10;
/// The bar beside the feed. It stands beside empty rows of a text too, so it says nothing of what a row is.
const BAR: u32 = 0x2590;
/// Lines, blocks and squares: their color says what they stand for, so the pointer leaves it as it is.
const SIGNS: RangeInclusive<u32> = 0x2500..=0x25a1;
/// The least rows of the widget that takes the rest, unless it yields them too.
const LEAST: usize = 3;

type Line<'a> = List<'a, Cell>;
type Rows<'a> = List<'a, Line<'a>>;

/// What outlives a frame. Each list keeps its memory from one frame to the next.
#[derive(Default)]
pub(crate) struct Painter {
  theme: HashMap<String, Style>,
  /// Each ink as it is on the row where he stands, which the theme calls `mark NAME`.
  stood: HashMap<u32, u32>,
  pub(crate) letters: Letters,
  clusters: Signs,
  /// The names that a press can have. The number of each is its place here, which it keeps in the next frame, and no name is the first, by 0.
  names: Signs,
  /// What the last frame says of itself, and the memory for what the next one says.
  news: Vec<u8>,
  spare: Vec<u8>,
  /// When the widgets hear what is new in it, if no step comes before.
  pub(crate) tells: Option<f64>,
  /// The cells that stand on the screen, and which of them each row has.
  new: Vec<Cell>,
  rows: Vec<Row>,
  /// The last frame without what the pointer adds to it.
  base: Vec<Cell>,
  room: Room,
  /// Which row of which item each row of the feed shows, now and in the frame before, and the row of the screen where the feed begins.
  ids: Vec<Id>,
  before: Vec<Id>,
  /// What each of these rows says, as one number, and 0 for an empty one.
  words: Vec<u64>,
  were: Vec<u64>,
  rest: Rest,
  top: usize,
  /// How wide the feed is. What stands beside it is no part of a mark that goes over the feed.
  across: usize,
  /// By how many rows the feed of the last frame stands lower than in the one before, or higher below 0.
  pub(crate) moved: isize,
  /// The number of the name under the pointer, or 0.
  pub(crate) over: u32,
  /// The number of the name at each column of each row of the screen, and since when it stands there.
  stands: Vec<(u32, f64)>,
  drag: Option<Drag>,
  /// The cells of the last frame that change by themselves, the moment for which they are drawn, and the light that goes over them.
  alive: Vec<Run>,
  pub(crate) time: f64,
  light: Light,
}

/// Cells beside each other that change by themselves: what they ask for, where they stand, and which they are.
struct Run {
  kind: u16,
  x: Range<usize>,
  y: usize,
  cells: Range<usize>,
  /// Where their left end lies on the path of the light, and 1 when that goes on to the right in them, or -1.
  left: f64,
  way: f64,
  /// The sign of each cell, and how bright it is.
  lit: Vec<(u32, f64)>,
}

/// The one light of all words that glow: its place on their path, how long that is, 1 on the way down it or -1, and the moment of the last picture.
#[derive(Clone, Copy, Default)]
struct Light {
  at: f64,
  path: f64,
  way: f64,
  drawn: f64,
}

impl Run {
  fn glows(&self) -> bool { self.kind & GLOW != 0 }

  /// How far another run is from being this one: it has other words, so many rows between them, and columns.
  fn far(&self, of: &Self) -> (bool, usize, usize) {
    (self.lit.iter().map(|one| one.0).ne(of.lit.iter().map(|one| one.0)), self.y.abs_diff(of.y), self.x.start.abs_diff(of.x.start))
  }
}

/// A row of an item by the number of the item, or a row of the screen by 0.
type Id = (u64, usize);

/// How the feed stood in the frame before.
#[derive(Default)]
struct Rest {
  /// How many empty rows stood under the end of a list that is taller than the screen.
  free: isize,
  /// How many of them are there because he closed something.
  own: isize,
}

/// What a drag of the mouse went over. It holds each row that it met, so a text can be longer than the screen.
struct Drag {
  from: (Id, usize),
  to: (Id, usize),
  /// The place of the screen where it stands, or nothing for a word or a line that was taken whole.
  at: Option<(usize, usize)>,
  rows: Vec<(Id, Vec<Cell>)>,
}

/// One frame while it is laid out. Its rows stand in the memory of the step.
struct Frame<'p, 'a> {
  painter: &'p mut Painter,
  arena: &'a Bump,
  /// How tall each item of the feed is, by its name.
  laid: List<'a, (&'a str, usize)>,
  skip: usize,
  /// What a person seeks in the feed, in small letters, and how often the item that he is at holds it.
  seek: List<'a, char>,
  hits: usize,
  rows: &'a [usize],
  /// The bar beside the feed: how many rows stand above the screen, how many on it, and how many there are.
  bar: &'a [Tree<'a>],
  /// What stands over the frame: a column, a row and its lines.
  floats: List<'a, (usize, usize, Rows<'a>)>,
  /// The rows of `Room::beyond`.
  beyond: List<'a, (usize, List<'a, Cell>)>,
}

impl Style {
  /// What stands over this one: its colors where it has some, and the marks of both.
  fn with(self, over: Self) -> Self {
    let or = |one, two| if one == 0 { two } else { one };
    Self { ink: or(over.ink, self.ink), paper: or(over.paper, self.paper), marks: self.marks | over.marks }
  }

  fn word(word: &str) -> Self {
    let color = |hex: &str| hex.strip_prefix('#').and_then(|hex| u32::from_str_radix(hex, 16).ok()).map_or(0, |rgb| 1 << 24 | rgb & 0xFF_FFFF);
    if let Some(paper) = word.strip_prefix("on:") {
      return Self { paper: if paper == "none" { OPEN } else { color(paper) }, ..Self::default() };
    }
    Self { ink: color(word), paper: 0, marks: MARKS.iter().find(|(name, ..)| *name == word).map_or(0, |(_, bit)| *bit) }
  }
}

/// From 1 at 0 to nothing at 1, with no edge at either end.
fn soft(far: f64) -> f64 {
  0.5 + 0.5 * (far.clamp(0.0, 1.0) * PI).cos()
}

/// How bright the light makes a cell, from 0 to 1, that stands so many columns down the path from its middle, while it goes at a speed from -1 to 1.
///
/// It has six forms, one after the other: a round light, a breath, a light with a tail that grows with its speed, a swell that rolls through it, two that part and meet,
/// and two swells that pass through each other. The swells read the column of the cell and one clock, and each form comes in through the end of the one before, so nothing jumps.
fn lit(far: f64, speed: f64, (column, time): (f64, f64)) -> f64 {
  let (swell, two) = (|turns: f64| (turns * TAU).sin(), |one: f64, two: f64| 1.0 - (1.0 - one) * (1.0 - two));
  let (round, part, near, body) = (time / ROUND, column / 12.0, 3.6 + 1.8 * speed.abs(), soft(far.abs() / REACH));
  let open = 3.0 - 3.0 * swell(round / 1.5 + 0.25);
  let forms = [
    soft(far.abs() / near),
    (0.52 - 0.3 * swell(round - part / 6.0 + 0.25)) * body,
    soft(far.abs() / if far * speed > 0.0 { near } else { near + 4.6 * speed.abs() }),
    (0.54 + 0.4 * swell(round - part)) * body,
    0.92 * two(soft((far - open).abs() / 5.0), soft((far + open).abs() / 5.0)),
    (0.52 + 0.27 * swell(round - 0.9 * part) + 0.2 * swell(round / 1.5 + 1.3 * part)) * body,
  ];
  // how far the clock stands from the middle of the stay of a form says how much of the light that form has, and all of them together have 1
  let share = |form: u32| soft((((time + ROUND / 4.0) / STAYS - f64::from(form) + 2.5).rem_euclid(6.0) - 3.0).abs().mul_add(2.0 * STAYS / ROUND, 0.5 - STAYS / ROUND));
  forms.iter().zip(0..).map(|(form, nth)| form * share(nth)).sum()
}

/// A color on its way to another one, `part` of 1 at the nearest of the steps, so that a cell keeps its color through several pictures.
#[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, reason = "what lies between two bytes is a byte")]
fn mix(from: u32, to: u32, part: f64) -> u32 {
  let part = (part * SHADES).round() / SHADES;
  let [_, a @ ..] = from.to_be_bytes().map(f64::from);
  let [_, b @ ..] = to.to_be_bytes().map(f64::from);
  let [red, green, blue] = array::from_fn(|at| a.get(at).zip(b.get(at)).map_or(0, |(a, b)| (a + (b - a) * part).round() as u8));
  u32::from_be_bytes([1, red, green, blue])
}

fn widest(lines: &[Line<'_>]) -> usize {
  lines.iter().map(|line| span(line)).max().unwrap_or(0)
}

/// So much of one sign, which begins anew in each column: a gap, or a line that fills a row.
fn fills(cell: Cell, wide: usize) -> impl Iterator<Item = Cell> {
  let one = usize::from(cell.wide).max(1);
  repeat_n(cell, wide / one).chain(u16::try_from(wide % one).ok().filter(|rest| *rest > 0).map(|wide| Cell { wide, ..cell }))
}

/// Where a text breaks: after a cell at which a row `ends`, which hears whether the last third of the row has begun, or anywhere in a row with none. With `keep`, a space that no longer fits begins the next row.
fn breaks<'a>(arena: &'a Bump, cells: &[Cell], (first, rest): (usize, usize), (keep, ends): (bool, impl Fn(usize, bool) -> bool)) -> List<'a, Range<usize>> {
  let (mut found, mut room) = (List::new_in(arena), first);
  let (mut start, mut used, mut space) = (0, 0, 0);
  for (at, cell) in cells.iter().enumerate() {
    let wide = usize::from(cell.wide);
    if cell.glyph == NEWLINE || used + wide > room && blank(cell) && !keep {
      found.push(start..at);
      (start, used, space, room) = (at + 1, 0, 0, rest);
      continue;
    }
    if used + wide > room {
      // A word longer than its row, such as a path, goes on behind a sign near the end of that row.
      let sign = (at - (at - start) / 3..at).rfind(|at| cells.get(*at).is_some_and(|cell| matches!(char::from_u32(cell.glyph), Some('/' | '-' | '_'))));
      let cut = if space > start { space } else { sign.map_or(at, |sign| sign + 1) };
      found.push(start..cut);
      (start, used, room) = (cut, span(cells.get(cut..at).unwrap_or_default()), rest);
    }
    used += wide;
    if ends(at, used * 3 > room * 2) {
      space = at + 1;
    }
  }
  found.push(start..cells.len());
  found
}

/// Whether a name takes no press: there is none, a text to type in, or a thing that only tells or takes the wheel.
pub(super) fn still(name: &str) -> bool {
  name.is_empty() || name.starts_with("caret ") || name.starts_with("tell ")
}

/// Whether a part of the next cell of a line stands between these two places. `at` is where that cell begins, and goes on to its end.
fn meets(at: &mut usize, cell: &Cell, marks: &Range<usize>) -> bool {
  let from = *at;
  *at += usize::from(cell.wide);
  from < marks.end && *at > marks.start
}

/// Where a text stands among these, which it joins when it is new.
fn place(all: &mut Signs, text: &str) -> u32 {
  let at = all.get_index_of(text).unwrap_or_else(|| all.insert_full(text.into()).0);
  u32::try_from(at).unwrap_or(0)
}

/// The number of an item of a feed by its name.
fn item(key: &str) -> u64 {
  let mut hash = DefaultHasher::new();
  key.hash(&mut hash);
  hash.finish() | 1
}

/// What a row says, as one number, whatever its colors are, and 0 when it is empty.
fn said(line: &[Cell]) -> u64 {
  let signs = line.iter().map(|cell| u64::from(cell.glyph)).filter(|sign| *sign != u64::from(b' '));
  signs.fold(0, |all, sign| (all ^ sign).wrapping_mul(0x0100_0000_01b3).rotate_left(23))
}

impl Painter {
  pub(crate) fn dress(&mut self, theme: Tree<'_>) {
    self.theme.clear();
    let looks: Vec<_> = theme.table().iter().map(|(name, said)| ((*name).to_owned(), self.look(said.text()))).collect();
    self.theme.extend(looks);
    self.stood = self.theme.iter().filter_map(|(name, look)| Some((self.theme.get(name.strip_prefix("mark ")?)?.ink, look.ink))).collect();
    self.news.clear();
  }

  /// What is seen of a row of the last frame.
  fn line(&self, y: usize) -> Vec<Cell> {
    let mut line = Vec::new();
    Page { cells: &self.base, ..self.page() }.line(y, &mut line);
    line
  }

  pub(crate) fn named(&self, on: u32) -> &str {
    usize::try_from(on).ok().and_then(|on| self.names.get_index(on)).map_or("", |name| name)
  }

  /// The number of the name that a press at this place has.
  pub(crate) fn at(&self, x: usize, y: usize) -> u32 {
    let part = |row: &Row| self.base.get(row.from..row.to).unwrap_or_default();
    let found = self.rows.iter().rev().filter(|row| row.y == y && row.x <= x).find_map(|row| part(row).get(clip(part(row), x - row.x).len()));
    found.map_or(0, |cell| cell.on)
  }

  /// Since when the name at this place stands there.
  pub(crate) fn since(&self, x: usize, y: usize) -> f64 {
    let column = self.room.column.max(1);
    self.stands.get(y * (self.room.wide / column) + x / column).map_or(0.0, |(_, since)| *since)
  }

  /// Keep since when each name stands where it does, now that the rows of a frame are in their places.
  fn stand(&mut self) {
    let column = self.room.column.max(1);
    let wide = self.room.wide / column;
    let mut names = vec![0; wide * self.room.high];
    for row in &self.rows {
      let (mut x, line) = (row.x, row.y * wide);
      for cell in self.base.get(row.from..row.to).unwrap_or_default() {
        let to = x + usize::from(cell.wide);
        names.get_mut(line + x / column..line + (to / column).min(wide)).unwrap_or_default().fill(cell.on);
        x = to;
      }
    }
    if names.len() != self.stands.len() {
      self.stands.clear();
    }
    self.stands.resize(names.len(), (u32::MAX, 0.0));
    for (had, on) in self.stands.iter_mut().zip(names).filter(|(had, on)| had.0 != *on) {
      *had = (on, self.time);
    }
  }

  fn id(&self, y: usize) -> Id {
    y.checked_sub(self.top).and_then(|at| self.ids.get(at)).copied().filter(|id| id.0 > 0).unwrap_or((0, y))
  }

  /// What a place of the screen is to a drag: on an empty row of the feed, the end of the last row above that has an item.
  fn spot(&self, y: usize, x: usize) -> (Id, usize) {
    let above = y.checked_sub(self.top).and_then(|at| self.ids.get(..=at)).unwrap_or_default();
    above.iter().rfind(|id| id.0 > 0).map_or((self.id(y), x), |id| (*id, if *id == self.id(y) { x } else { self.across }))
  }

  pub(crate) fn marked(&self) -> bool {
    self.drag.is_some()
  }

  /// Begin to mark at this place, a row and how far it is from the left, or mark nothing.
  pub(crate) fn mark(&mut self, from: Option<(usize, usize)>) {
    self.drag = from.filter(|(_, x)| *x < self.across).map(|(y, x)| Drag { from: self.spot(y, x), to: self.spot(y, x), at: Some((y, x)), rows: Vec::new() });
    self.meet();
  }

  /// Mark up to this place. It says how the feed must move when the place is at an edge of it.
  pub(crate) fn drag(&mut self, y: usize, x: usize) -> i32 {
    let Some(drag) = &mut self.drag else { return 0 };
    drag.at = Some((y, x));
    let feed = drag.from.0.0 > 0;
    self.meet();
    if feed { i32::from(y <= self.top) - i32::from(y + 1 >= self.top + self.ids.len()) } else { 0 }
  }

  /// The next thing under or over a place that takes a press, by where it begins and its row. With no place it is the first of the screen or the last of the room.
  pub(crate) fn beside(&self, from: Option<(usize, usize)>, down: bool) -> Option<(usize, usize)> {
    let (x, y) = from.unwrap_or((0, if down { 0 } else { self.top + self.ids.len() }));
    let here = self.at(x, y);
    // each run of cells with one name, by its row and where it begins
    let mut runs: Vec<(usize, usize, u32)> = Vec::new();
    for y in 0..self.room.high {
      let mut x = 0;
      for run in self.line(y).chunk_by(|one, two| one.on == two.on) {
        runs.extend(run.first().map(|cell| (y, x, cell.on)));
        x += span(run);
      }
    }
    let takes = |(_, _, on): &&(usize, usize, u32)| { let name = self.named(*on); !(still(name) || *on == here || name == "bar") };
    let found = if down { runs.iter().filter(takes).find(|run| (run.0, run.1) > (y, x)) } else { runs.iter().filter(takes).rfind(|run| (run.0, run.1) < (y, x)) };
    found.map(|(y, x, _)| (*x, *y))
  }

  /// How far down the feed a row of the screen stands: so many rows, of so many.
  pub(crate) fn along(&self, y: usize) -> Option<(usize, usize)> {
    let tall = self.ids.len().checked_sub(1).filter(|tall| *tall > 0)?;
    Some((y.saturating_sub(self.top).min(tall), tall))
  }

  /// Mark the word at this place, or the whole line that stands there.
  pub(crate) fn take(&mut self, y: usize, x: usize, line: bool) {
    self.mark(Some((y, x)));
    if self.spot(y, x) != (self.id(y), x) {
      return;
    }
    let part = |cell: &Cell| cell.glyph > 127 && cell.glyph != GAP || char::from_u32(cell.glyph).is_some_and(|sign| sign.is_alphanumeric() || "_-./".contains(sign));
    let goes = |y: &usize| self.line(*y).iter().any(|cell| cell.style.marks & (ON | SPACED) != 0);
    let row = self.line(y);
    let at = clip(&row, x).len();
    let place = |at: usize| span(row.get(..at).unwrap_or(&row));
    let (mut from, mut to) = ((y, x), (y, x));
    if line {
      from = (y - (0..y).rev().take_while(goes).count(), 0);
      to = (y + (y..self.room.high).take_while(goes).count(), self.room.wide);
    } else if row.get(at).is_some_and(part) {
      from.1 = place(at - row.iter().take(at).rev().take_while(|cell| part(cell)).count());
      to.1 = place(at + row.iter().skip(at).take_while(|cell| part(cell)).count()) - 1;
    }
    let (from, to) = ((self.id(from.0), from.1), (self.id(to.0), to.1));
    if let Some(drag) = &mut self.drag {
      (drag.from, drag.to, drag.at) = (from, to, None);
    }
  }

  /// Give a drag the rows that the frame shows now, beside those that it met before.
  fn meet(&mut self) {
    let Some(mut drag) = self.drag.take() else { return };
    let feed = drag.from.0.0 > 0;
    let shown = if feed { self.top..self.top + self.ids.len() } else { 0..self.room.high };
    let new: Vec<_> = shown.clone().map(|y| (self.id(y), self.line(y))).filter(|(id, _)| !feed || id.0 > 0).collect();
    let seen = |(id, _): &(Id, Vec<Cell>)| new.iter().any(|(one, _)| one == id);
    let (from, last) = (drag.rows.iter().position(seen), drag.rows.iter().rposition(seen));
    if from.is_some() || drag.rows.is_empty() {
      drag.rows.splice(from.unwrap_or(0)..last.map_or(0, |last| last + 1), new);
    }
    if let Some((y, x)) = drag.at {
      drag.to = self.spot(y.clamp(shown.start, shown.end.saturating_sub(1).max(shown.start)), x);
    }
    self.drag = Some(drag);
  }

  /// From where to where a drag marks the row with this name.
  fn marks(&self, id: Id) -> Range<usize> {
    let place = |id: Id| self.drag.as_ref()?.rows.iter().position(|(one, _)| *one == id);
    let ends = self.drag.as_ref().and_then(|drag| Some([(place(drag.from.0)?, drag.from.1), (place(drag.to.0)?, drag.to.1)]));
    let (Some(mut ends), Some(here)) = (ends, place(id)) else { return 0..0 };
    ends.sort_unstable();
    let [from, to] = ends;
    if from == to && self.drag.as_ref().is_some_and(|drag| drag.at.is_some()) || here < from.0 || here > to.0 {
      return 0..0;
    }
    (if here == from.0 { from.1 } else { 0 })..(if here == to.0 { (to.1 + 1).min(self.across) } else { self.across })
  }

  /// Each row that is marked: its text without what stands beside it, what joins it to the next one when both are one line, how far in its
  /// words begin, and where the mark does, both in columns.
  pub(crate) fn picked(&self) -> Vec<(String, Option<&'static str>, usize, usize)> {
    self.drag.iter().flat_map(|drag| &drag.rows).filter_map(|(id, line)| {
      let marks = self.marks(*id);
      let (mut text, mut on, mut aside) = (String::new(), 0, false);
      let mut at = 0;
      for cell in line.iter().filter(|cell| meets(&mut at, cell, &marks)) {
        let beside = cell.style.marks & ASIDE != 0;
        aside |= beside && !(blank(cell) || matches!(cell.glyph, BAR | 48..58)); // a number alone stands beside an empty line of code
        let many = if cell.glyph == GAP { usize::from(cell.wide) / self.room.column.max(1) } else { 1 };
        (0..many).for_each(|_| put(&self.clusters, &mut text, if beside { SPACE } else { cell.glyph }));
        on |= cell.style.marks;
      }
      let lead = line.iter().take_while(|cell| blank(cell) || cell.style.marks & ASIDE != 0).map(|cell| usize::from(cell.wide)).sum::<usize>();
      let joined = if on & SPACED != 0 { Some(" ") } else { (on & ON != 0).then_some("") };
      (!(marks.is_empty() || aside && text.trim().is_empty())).then(|| (text.trim_end().to_owned(), joined, lead / self.room.column.max(1), marks.start / self.room.column.max(1)))
    }).collect()
  }

  /// How tall each item of the feed is, how many of its rows are hidden below, where each row of the input begins, how many rows a search found and how
  /// many the feed has, when it changed.
  pub(crate) fn news(&mut self) -> Option<&str> {
    self.tells.take().and_then(|_| str::from_utf8(&self.news).ok())
  }

  fn look(&self, words: &str) -> Style {
    let mut look = words.split(' ').fold(Style::default(), |all, one| all.with(self.theme.get(one).copied().unwrap_or_else(|| Style::word(one))));
    if self.letters.is_empty() {
      look.marks &= !(MONO | LARGE);
    }
    look
  }

  /// Lays a tree out in a room, and keeps for `tells` how tall each part of it is.
  pub(crate) fn frame(&mut self, tree: Tree<'_>, room: Room, arena: &Bump) -> serde_json::Result<Page<'_>> {
    let other = Room { cell: room.cell, ..self.room } != room;
    (self.room, self.across) = (room, room.wide);
    self.top = 0;
    place(&mut self.names, "");
    mem::swap(&mut self.before, &mut self.ids);
    mem::swap(&mut self.were, &mut self.words);
    self.ids.clear();
    self.words.clear();
    self.moved = 0;
    if other {
      self.rest = Rest::default();
      self.before.clear();
      self.were.clear();
      // The widgets guess what a new size does to the last news, so they hear it again also when it is the same.
      self.news.clear();
    }
    let mut frame = Frame { painter: self, arena, laid: List::new_in(arena), skip: 0, seek: List::new_in(arena), hits: 0, rows: &[], bar: &[], floats: List::new_in(arena), beyond: List::new_in(arena) };
    let lines = frame.block(tree, room.wide, Some(room.high));
    let Frame { laid, skip, hits, rows, bar, floats, beyond, .. } = frame;
    self.spare.clear();
    // The empty rows under an end that got shorter hold none of the list, and `skip` counts them, so the way up to its first row is longer by them.
    serde_json::to_writer(&mut self.spare, &("laid", laid.as_slice(), skip, rows, hits, self.ids.len().saturating_sub(self.rest.free.unsigned_abs())))?;
    self.tells = (self.spare != self.news).then_some(self.time + STILL);
    mem::swap(&mut self.spare, &mut self.news);
    if self.moved != 0 {
      self.over = 0;
    }
    self.place(&lines, bar, &floats);
    for (y, line) in &beyond {
      self.lay((0, room.high + y), clip(line, self.across).iter().copied());
    }
    self.stand();
    self.meet();
    let rolls = (self.top..self.top + self.ids.len(), self.across, self.moved);
    Ok(Page { rolls, ..self.again() })
  }

  /// Put the lines of a frame into its rows, then the bar beside the feed, then what stands over them.
  fn place(&mut self, lines: &[Line<'_>], bar: &[Tree<'_>], floats: &[(usize, usize, Rows<'_>)]) {
    let (Room { wide, high, column, .. }, gap) = (self.room, self.gap());
    self.base.clear();
    self.rows.clear();
    for y in 0..high {
      let line = lines.get(y).map_or(&[][..], |line| clip(line, wide));
      self.lay((0, y), line.iter().copied().chain(fills(gap, wide - span(line))));
    }
    if let [from, size, of] = bar && of.size() > 0 {
      let (style, on, tall, of) = (self.look("line aside"), place(&mut self.names, "bar"), self.ids.len(), of.size());
      let long = size.size().saturating_mul(tall).div_ceil(of).max(2);
      let from = (from.size().saturating_mul(tall) / of).min(tall.saturating_sub(long));
      for at in 0..tall {
        let glyph = if (from..from + long).contains(&at) { BAR } else { GAP };
        self.lay((self.across.saturating_sub(column), self.top + at), [Cell { glyph, style, on, ..gap }]);
      }
    }
    for (x, y, lines) in floats {
      let (x, y) = ((*x).min(wide.saturating_sub(widest(lines))), (*y).min(high.saturating_sub(lines.len())));
      for (y, line) in (y..high).zip(lines) {
        // what is under the blanks before its words and behind them stays
        let (line, bare) = (clip(line, wide - x), |cell: &Cell| Cell { glyph: GAP, wide: gap.wide, ..*cell } == gap && blank(cell));
        let before = line.iter().take_while(|cell| bare(cell)).count();
        let end = line.iter().rposition(|cell| !bare(cell)).map_or(before, |last| last + 1);
        let (before, line) = (span(line.get(..before).unwrap_or_default()), line.get(before..end).unwrap_or_default());
        self.lay((x + before, y), line.iter().copied());
      }
    }
    let was = mem::take(&mut self.alive);
    let kind = |cell: &Cell| cell.style.marks & (GLOW | TURNS);
    for (row, nth) in self.rows.iter().zip(1..) {
      let (mut x, mut from) = (row.x, row.from);
      for run in self.base.get(row.from..row.to).unwrap_or_default().chunk_by(|one, two| kind(one) == kind(two)) {
        let (asks, end, to) = (run.first().map_or(0, kind), x + span(run), from + run.len());
        // one that a float hides takes the light from none that is seen
        let hides = |over: &Row| over.y == row.y && over.x <= x && over.x + span(self.base.get(over.from..over.to).unwrap_or_default()) >= end;
        if asks != 0 && !self.rows.iter().skip(nth).any(hides) {
          let lit = self.base.get(from..to).unwrap_or_default().iter().map(|cell| (cell.glyph, 0.0)).collect();
          self.alive.push(Run { kind: asks, x: x..end, y: row.y, cells: from..to, left: 0.0, way: 1.0, lit });
        }
        (x, from) = (end, to);
      }
    }
    self.joins(&was);
  }

  /// Join all words that glow into one path, from the top to the bottom. The light goes to and fro through those below each other, so it comes in where it went out.
  /// It stays in the word where it was, wherever that stands now. Once that is gone it begins anew from above the first one.
  #[expect(clippy::cast_precision_loss, reason = "the cells of one screen stand far inside of the type")]
  fn joins(&mut self, was: &[Run]) {
    let (column, Light { at, way, .. }) = (self.room.column as f64, self.light);
    let held = was.iter().rfind(|old| old.glows() && old.left.min(old.left + old.way * old.x.len() as f64) <= at);
    if held.is_some() {
      self.light.at = -REACH * column;
    }
    let (mut end, mut last) = (0.0, None::<(Range<usize>, f64)>);
    for run in self.alive.iter_mut().filter(|run| run.glows()) {
      if let Some((x, way)) = last {
        let apart = run.x.start.saturating_sub(x.end).max(x.start.saturating_sub(run.x.end)) as f64;
        run.way = if apart > 0.0 { way } else { -way };
        end += (5.0 + (apart / column).sqrt()) * column;
      }
      let wide = run.x.len() as f64;
      run.left = if run.way > 0.0 { end } else { end + wide };
      (end, last) = (end + wide, Some((run.x.clone(), run.way)));
      let Some(old) = was.iter().filter(|old| old.glows() && matches!(run.far(old), (false, ..) | (_, 0, 0))).min_by_key(|old| run.far(old)) else { continue };
      run.lit.iter_mut().zip(&old.lit).for_each(|(new, old)| new.1 = old.1);
      if held.is_some_and(|held| (held.y, &held.x) == (old.y, &old.x)) {
        (self.light.at, self.light.way) = (run.left + run.way * old.way * (at - old.left), way * run.way * old.way);
      }
    }
    self.light.path = end;
  }

  fn lay(&mut self, (x, y): (usize, usize), line: impl IntoIterator<Item = Cell>) {
    let from = self.base.len();
    self.base.extend(line);
    self.rows.push(Row { x, y, from, to: self.base.len() });
  }

  /// One column with nothing in it.
  fn gap(&self) -> Cell {
    Cell { glyph: GAP, style: Style::default(), on: 0, wide: u16::try_from(self.room.column).unwrap_or(u16::MAX) }
  }

  /// How wide this is as a letter among words.
  fn letter(&self, glyph: u32, style: Style) -> Option<u16> {
    let [plain, bold, large] = self.letters.get(&char::from_u32(glyph)?).filter(|_| style.marks & MONO == 0)?;
    Some(*if style.marks & LARGE != 0 { large } else if style.marks & BOLD != 0 { bold } else { plain })
  }

  /// The cell of a sign, or none for one that shows nothing.
  fn cell(&mut self, sign: &str, style: Style) -> Option<Cell> {
    let (mut signs, wide) = (sign.chars(), u16::try_from(sign.width().min(2) * self.room.column).unwrap_or(u16::MAX));
    let (glyph, wide) = match signs.next()? {
      _ if sign.ends_with('\n') => (NEWLINE, 0),
      '\t' => (GAP, self.gap().wide.saturating_mul(2)),
      first if first.is_control() || wide == 0 => return None,
      first if signs.next().is_none() => (u32::from(first), self.letter(u32::from(first), style).unwrap_or(wide)),
      _ => (CLUSTERS + place(&mut self.clusters, sign), wide),
    };
    Some(Cell { glyph, style, on: 0, wide })
  }

  /// Whether the last frame holds something that moves with no word of the widgets.
  pub(crate) fn lives(&self) -> bool {
    !self.alive.is_empty()
  }

  /// Draw what moves by itself as it stands at this moment. One light goes over all words that glow: many that move draw the eye away from what is read. Where it is not, a faint swell rolls over the page.
  /// The light wanders into the accent and back, so the same form never looks the same.
  #[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, clippy::cast_precision_loss, reason = "a time after 1970 and the cells of one row stand far inside of each type")]
  fn moves(&mut self, new: &mut [Cell]) {
    let (time, column, Light { at, path, way, drawn }) = (self.time, self.room.column as f64, self.light);
    let way = if at <= 0.0 { 1.0 } else if at >= path { -1.0 } else { way };
    let speed = way * (1.0 - 0.84 * soft(at.min(path - at).abs() / column / 5.0));
    let past = (time - drawn).clamp(0.0, 0.1);
    let at = at + speed * SPEED * column * past;
    self.light = Light { at, path, way, drawn: time };
    let [light, dim, accent] = ["lit", "dim", "accent"].map(|name| self.look(name).ink);
    let light = mix(light, if accent == 0 { light } else { accent }, 0.28 - 0.28 * (self.time / 11.0 * TAU).cos());
    let turned = SPINNER.get((self.time * 8.0) as usize % SPINNER.len()).copied().unwrap_or(' ');
    for run in &mut self.alive {
      let (glows, mut end) = (run.glows(), run.x.start as f64);
      for (cell, (_, bright)) in new.get_mut(run.cells.clone()).unwrap_or_default().iter_mut().zip(&mut run.lit) {
        let middle = end + f64::from(cell.wide) / 2.0;
        end += f64::from(cell.wide);
        if run.kind & TURNS != 0 && SPINNER.iter().any(|one| u32::from(*one) == cell.glyph) {
          cell.glyph = u32::from(turned);
        }
        if glows {
          let ink = if cell.style.ink == 0 { dim } else { cell.style.ink };
          let (far, place) = ((run.left + run.way * (middle - run.x.start as f64) - at) / column, middle / column);
          let faint = QUIET * (0.5 + 0.5 * ((time / ROUND / 2.0 - place / 24.0 - run.y as f64 / 12.0) * TAU).sin());
          *bright += (faint + (1.0 - faint) * lit(far, speed, (place, time)) - *bright).clamp(-CHANGE * past, CHANGE * past);
          cell.style.ink = mix(ink, light, *bright);
        }
      }
    }
  }

  /// The last page with what the pointer or the time changed alone. No widget of the window runs for it.
  pub(crate) fn again(&mut self) -> Page<'_> {
    let (mark, over, accent) = (self.look("mark"), self.look("over"), self.look("accent").ink);
    let mut new = mem::take(&mut self.new);
    new.clone_from(&self.base);
    self.moves(&mut new);
    let name = self.named(self.over);
    if !still(name) {
      for cell in new.iter_mut().filter(|cell| cell.on == self.over) {
        cell.style = match cell.glyph {
          BAR if name == "bar" => Style { ink: accent, ..cell.style },
          // the ink of a cell of an image is the number of that image
          sign if sign >= CLUSTERS || SIGNS.contains(&sign) => Style { ink: cell.style.ink, ..cell.style.with(over) },
          _ => cell.style.with(over),
        };
      }
    }
    if self.drag.is_some() {
      for row in &self.rows {
        let (marks, mut at) = (self.marks(self.id(row.y)), row.x);
        for cell in new.get_mut(row.from..row.to).unwrap_or_default().iter_mut().filter(|cell| meets(&mut at, cell, &marks) && cell.style.marks & ASIDE == 0) {
          cell.style = cell.style.with(mark);
        }
      }
    }
    self.new = new;
    self.page()
  }

  /// The page as it stands.
  pub(crate) fn page(&self) -> Page<'_> {
    Page { cells: &self.new, rows: &self.rows, wide: self.room.wide, high: self.room.high, rolls: (0..0, 0, 0), signs: &self.clusters }
  }
}

impl<'a> Frame<'_, 'a> {
  fn list<T>(&self) -> List<'a, T> {
    List::new_in(self.arena)
  }

  fn all<T>(&self, items: impl IntoIterator<Item = T>) -> List<'a, T> {
    List::from_iter_in(items, self.arena)
  }

  /// So many columns, in the unit of the face.
  fn columns(&self, many: Tree<'_>) -> usize {
    many.size().saturating_mul(self.painter.room.column)
  }

  fn blanks(&self, wide: usize) -> Line<'a> {
    self.all(fills(self.painter.gap(), wide))
  }

  fn pad(&self, line: &mut Line<'a>, wide: usize) {
    line.extend(fills(self.painter.gap(), wide.saturating_sub(span(line))));
  }

  /// Put cells before each row, and after it once it is as wide as the others may be.
  fn beside(&self, lines: &mut Rows<'a>, (before, after): (&Line<'a>, &[Cell]), inner: usize) {
    for line in lines.iter_mut().filter(|_| !(before.is_empty() && after.is_empty())) {
      if !after.is_empty() {
        self.pad(line, inner);
      }
      let own = mem::replace(line, before.clone());
      line.extend(own.into_iter().chain(after.iter().copied()));
    }
  }

  fn said(&mut self, text: &str, look: &str) -> Line<'a> {
    let style = self.painter.look(look);
    self.spelled(text, style)
  }

  fn spelled(&mut self, text: &str, style: Style) -> Line<'a> {
    let mut line = List::with_capacity_in(text.len(), self.arena);
    line.extend(text.graphemes(true).filter_map(|sign| self.painter.cell(sign, style)));
    line
  }

  fn cells(&mut self, pieces: Tree<'a>) -> Line<'a> { self.signs(pieces, 0) }

  /// The cells of these pieces, each with these marks too.
  fn signs(&mut self, pieces: Tree<'a>, marks: u16) -> Line<'a> {
    let (mut line, mut filled, mut grid) = (self.list(), self.list(), 0);
    for piece in pieces.list() {
      let (text, look) = (piece.at(0).text(), piece.at(1).text());
      let style = self.painter.look(look);
      let (mut part, on) = (self.spelled(text, Style { marks: style.marks | marks, ..style }), place(&mut self.painter.names, piece.at(2).text()));
      if !self.painter.letters.is_empty() && look.contains("icon-") && let Some((last, signs)) = part.split_last_mut().filter(|(last, _)| blank(last)) {
        // some signs are letters, and what stands behind each begins at one column
        (last.glyph, last.wide) = (GAP, u16::try_from((text.width() * self.painter.room.column).saturating_sub(span(signs))).unwrap_or(last.wide));
      }
      line.extend(part.into_iter().map(|cell| Cell { on, ..cell }));
      grid += text.width() * self.painter.room.column;
      if look.split(' ').any(|word| word == "fills") {
        filled.push((line.len(), grid));
      }
    }
    if self.painter.letters.is_empty() {
      return line;
    }
    // A blank behind a letter and before a sign is one of theirs. Each other one is a column, so that what stands under each other stays so.
    let wide = self.painter.gap().wide;
    for at in 0..line.len() {
      let sign = |at: usize| line.get(at).filter(|cell| !blank(cell));
      let alone = at.checked_sub(1).and_then(sign).is_some_and(|cell| self.painter.letter(cell.glyph, Style::default()).is_some()) && sign(at + 1).is_some();
      if let Some(cell) = line.get_mut(at).filter(|cell| blank(cell) && !alone) {
        (cell.glyph, cell.wide) = (GAP, cell.wide.max(wide));
      }
    }
    for (end, grid) in filled {
      let from = end - line.iter().take(end).rev().take_while(|cell| blank(cell)).count();
      let room = u16::try_from(grid.saturating_sub(span(line.get(..from).unwrap_or_default()))).unwrap_or(0).max(wide);
      line.iter_mut().take(end).skip(from).zip(once(room).chain(repeat(0))).for_each(|(cell, wide)| (cell.glyph, cell.wide) = (GAP, wide));
    }
    line
  }

  /// The rows of a widget. A widget that takes the rest gives exactly `high` rows when that is known.
  fn block(&mut self, node: Tree<'a>, wide: usize, high: Option<usize>) -> Rows<'a> {
    let (tag, opts) = (node.at(0).text(), node.at(1));
    let (column, mut before) = (self.painter.room.column, self.blanks(self.columns(opts.get("left")).min(wide / 2)));
    before.extend(self.cells(opts.get("before")));
    let after = self.cells(opts.get("after"));
    let inner = wide.saturating_sub(span(&before) + span(&after) + self.columns(opts.get("inset"))).max(column);
    if tag == "f" && high.is_some() {
      self.painter.across = wide;
    }
    let mut lines = match tag {
      "t" => self.text(node, opts, inner),
      "c" => self.column(node.at(2).list(), inner, high),
      "r" => self.row(node.at(2).list(), inner, high),
      "b" => self.block(node.at(2), inner, None),
      "f" => self.feed(node, inner, high),
      "e" => self.edit(node, opts, inner),
      "o" => {
        let lines = self.block(node.at(2), self.columns(opts.get("w")).clamp(column, inner), None);
        self.floats.push((self.columns(opts.get("x")), opts.get("y").size(), lines));
        self.list()
      }
      other => {
        let line = self.said(if other == DEEP { DEEP } else { text!(self.arena, "no widget has the kind {other:?}") }, "bad");
        self.all([line])
      }
    };
    let (most, named) = (opts.get("most").size(), opts.get("named").text());
    if !named.is_empty() {
      self.laid.push((named, lines.len()));
    }
    lines.drain(..opts.get("from").size().min(lines.len().saturating_sub(most)));
    if most > 0 && tag != "e" {
      lines = self.fit(lines, most, opts.get("tail").yes());
    }
    self.beside(&mut lines, (&before, &after), inner);
    let (fill, on, stands) = (self.painter.look(opts.get("fill").text()), place(&mut self.painter.names, opts.get("on").text()), opts.get("fill").text().starts_with("mark"));
    for line in lines.iter_mut().filter(|_| fill != Style::default() || on > 0) {
      if fill != Style::default() {
        self.pad(line, wide);
      }
      for cell in line {
        (cell.style, cell.on) = (fill.with(cell.style), if cell.on == 0 { on } else { cell.on });
        if stands && let Some(ink) = self.painter.stood.get(&cell.style.ink) {
          cell.style.ink = *ink;
        }
      }
    }
    lines
  }

  /// At most so many rows, of which one says how many are hidden. Those that hold nothing, as the air of a box, go with no word.
  fn fit(&mut self, mut lines: Rows<'a>, most: usize, tail: bool) -> Rows<'a> {
    let most = most.max(1);
    if lines.len() <= most {
      return lines;
    }
    if tail {
      lines.reverse();
    }
    let hidden = |from| lines.iter().skip(from).filter(|line| line.iter().any(|cell| !blank(cell) && cell.style.marks & ASIDE == 0)).count();
    if hidden(most) == 0 {
      lines.truncate(most);
    } else {
      let hidden = hidden(most - 1);
      let mut told = self.all(lines.iter().next().into_iter().flatten().copied().take_while(blank).map(|cell| Cell { style: Style::default(), on: 0, ..cell }));
      told.extend(self.said(text!(self.arena, "… {hidden} more row{}", if hidden == 1 { "" } else { "s" }), "faint"));
      lines.truncate(most - 1);
      lines.push(told);
    }
    if tail {
      lines.reverse();
    }
    lines
  }

  fn text(&mut self, node: Tree<'a>, opts: Tree<'a>, wide: usize) -> Rows<'a> {
    let mono = if opts.get("role").text() == "code" || opts.get("mono").yes() { self.painter.look("mono").marks } else { 0 };
    let (mut lead, mut right, mut body) = (self.signs(opts.get("lead"), mono), self.cells(opts.get("right")), self.signs(node.at(2), mono));
    let small = |cell: &Cell| char::from_u32(cell.glyph).filter(|_| !blank(cell)).and_then(|sign| sign.to_lowercase().next()).unwrap_or(' ');
    for cells in [&mut lead, &mut body, &mut right].into_iter().filter(|_| !self.seek.is_empty()) {
      let mark = self.painter.look("mark");
      for at in 0..cells.len() {
        if let Some(part) = cells.get_mut(at..at + self.seek.len()).filter(|part| part.iter().map(small).eq(self.seek.iter().copied())) {
          part.iter_mut().zip(once(FIRST).chain(repeat(0))).for_each(|(cell, first)| cell.style = cell.style.with(Style { marks: mark.marks | SOUGHT | first, ..mark }));
        }
      }
    }
    let rest = self.cells(opts.get("rest")).first().copied();
    let indent = span(&lead);
    let column = self.painter.room.column;
    let measure = Some(self.columns(opts.get("measure"))).filter(|most| *most > 0).map_or(wide, |most| most.min(wide));
    let inner = measure.saturating_sub(indent).max(2 * column);
    let right = clip(&right, wide * 2 / 3);
    let apart = if right.first().is_some_and(blank) { 0 } else { column };
    let first = if right.is_empty() { inner } else { inner.min(wide.saturating_sub(indent + span(right) + apart)).max(2 * column) };
    let mut more = self.list();
    let found = if opts.get("cut").yes() {
      let mut line = body.split(|cell| cell.glyph == NEWLINE).next().unwrap_or_default();
      if span(line) > first {
        // blanks at its end say nothing, so they are no words to cut
        line = line.get(..line.iter().rposition(|cell| !blank(cell)).map_or(0, |last| last + 1)).unwrap_or_default();
      }
      if span(line) > first {
        // of code and output the hidden signs are counted, since 3 and 3,000 look alike
        let (whole, counts) = (line.len(), opts.get("role").text() == "code" && first > 24 * column);
        more = self.said(if counts { text!(self.arena, "…+{whole}") } else { "…" }, "faint aside");
        line = clip(line, first.saturating_sub(span(&more)));
        if counts {
          more = self.said(text!(self.arena, "…+{}", whole - line.len()), "faint aside");
        } else {
          more.iter_mut().for_each(|cell| cell.style = line.last().map_or_default(|cell| cell.style));
        }
      }
      self.all(once(0..line.len()))
    } else {
      let code = opts.get("role").text() == "code";
      let ends = |at, late| body.get(at).is_some_and(|cell: &Cell| blank(cell) && (late || !code) || late && code && matches!(char::from_u32(cell.glyph), Some(',' | '(' | '.')));
      breaks(self.arena, &body, (first, inner), (false, ends))
    };
    let mut rows = self.list();
    for (at, part) in found.iter().enumerate() {
      let mut row = if at == 0 { lead.clone() } else { self.blanks(indent) };
      let free = inner.saturating_sub(span(body.get(part.clone()).unwrap_or_default()));
      row.extend(self.blanks(match opts.get("end").text() { "right" => free, "middle" => free / 2, _ => 0 }));
      row.extend_from_slice(body.get(part.clone()).unwrap_or_default());
      row.extend_from_slice(&more);
      // the last cell says how its text goes on in the next row
      if let (false, Some(next), Some(last)) = (part.is_empty(), found.get(at + 1), row.last_mut()) {
        let gap = body.get(part.end..next.start).unwrap_or_default();
        if gap.iter().all(blank) {
          last.style.marks |= if gap.is_empty() && !blank(last) { ON } else { SPACED };
          // a ground ends with the last word of its row
          row.iter_mut().rev().take(part.len()).take_while(|cell| blank(cell)).for_each(|cell| cell.style.paper = 0);
        }
      }
      if at == 0 && (rest.is_some() || !right.is_empty()) {
        let gap = wide.saturating_sub(span(&row) + span(right));
        row.extend(fills(rest.unwrap_or(self.painter.gap()), gap));
        row.extend_from_slice(right);
      }
      rows.push(row);
    }
    rows
  }

  /// One widget under the other. A feed and each one that grows share the rows that the others leave. When all do not fit, the tallest one gives rows first, and never the one with the caret.
  fn column(&mut self, nodes: &'a [Tree<'a>], wide: usize, high: Option<usize>) -> Rows<'a> {
    let grows = |node: &Tree<'a>| high.is_some() && (node.at(0).text() == "f" || node.at(1).get("grow").yes());
    let mut made = self.list();
    for node in nodes {
      made.push(if grows(node) { self.list() } else { self.block(*node, wide, None) });
    }
    let Some(high) = high else { return self.all(made.into_iter().flatten()) };
    // a widget that is lifted stands over the rows before it, so it moves none of them
    let mut lifted = self.list();
    for (at, (_, lines)) in nodes.iter().zip(&mut made).enumerate().filter(|(_, (node, _))| node.at(1).get("lift").yes()) {
      lifted.push((at, mem::replace(lines, self.list())));
    }
    let least = if nodes.iter().any(|node| grows(node) && !node.at(1).get("yields").yes()) { LEAST } else { 0 };
    let above = |made: &[Rows<'a>], at: usize| made.iter().take(at).map(List::len).sum::<usize>();
    while let over @ 1.. = (above(&made, nodes.len()) + least).saturating_sub(high) {
      let free = made.iter_mut().filter(|lines| lines.len() > 1 && !lines.iter().flatten().any(|cell| cell.style.marks & CARET != 0));
      let Some(tallest) = free.max_by_key(|lines| lines.len()) else { break };
      let lines = mem::replace(tallest, self.list());
      let most = lines.len().saturating_sub(over).max(1);
      *tallest = self.fit(lines, most, false);
    }
    let part = high.saturating_sub(above(&made, nodes.len())) / nodes.iter().filter(|node| grows(node)).count().max(1);
    for (node, lines) in nodes.iter().zip(&mut made).filter(|(node, _)| grows(node)) {
      *lines = self.block(*node, wide, Some(part));
      if part < LEAST && node.at(1).get("yields").yes() {
        lines.clear(); // a strip of one or two rows says nothing
      }
      lines.resize(part, self.list());
    }
    if let Some(at) = nodes.iter().position(|node| node.at(0).text() == "f") {
      self.painter.top = above(&made, at);
    }
    for (at, lines) in lifted.into_iter().filter(|(_, lines)| !lines.is_empty()) {
      self.floats.push((0, above(&made, at).saturating_sub(lines.len()), lines));
    }
    self.all(made.into_iter().flatten())
  }

  /// Widgets side by side. When those with a width of their own do not fit, the widest gives first, so the rows of a table stay in line.
  fn row(&mut self, nodes: &'a [Tree<'a>], wide: usize, high: Option<usize>) -> Rows<'a> {
    let grows = |node: &Tree<'a>| node.at(1).get("grow").yes();
    let column = self.painter.room.column;
    let mut widths = self.all(nodes.iter().map(|node| if node.at(0).text() == "o" { 0 } else { self.columns(node.at(1).get("w")) }));
    while widths.iter().sum::<usize>() > wide.max(4 * column * nodes.len()) {
      let Some(widest) = widths.iter_mut().max() else { break };
      *widest -= column;
    }
    let (mut rest, mut made) = (wide, self.list());
    for (node, fixed) in nodes.iter().zip(widths) {
      if grows(node) {
        made.push((0, self.list()));
        continue;
      }
      let mut lines = self.block(*node, if fixed > 0 { fixed.min(rest) } else { rest }.max(column), high);
      if fixed > 0 {
        // the next row of a cell is no next row of its line
        lines.iter_mut().flatten().for_each(|cell| cell.style.marks &= !(ON | SPACED));
      }
      let used = if fixed > 0 { fixed } else { widest(&lines) }.min(rest);
      rest -= used;
      made.push((used, lines));
    }
    let many = nodes.iter().filter(|node| grows(node)).count().max(1);
    for (node, part) in nodes.iter().zip(&mut made).filter(|(node, _)| grows(node)) {
      *part = (rest / many, self.block(*node, (rest / many).max(column), high));
    }
    let high = made.iter().map(|(_, lines)| lines.len()).max().unwrap_or(0);
    self.all((0..high).map(|at| {
      let (mut line, mut end) = (self.list(), 0);
      for (used, lines) in &made {
        line.extend_from_slice(lines.get(at).map_or(&[], |part| clip(part, *used)));
        end += used;
        self.pad(&mut line, end);
      }
      line
    }))
  }

  /// The end of a list of named widgets, without the rows that `skip` hides. One more screen above is laid out too, so the next scroll knows it.
  ///
  /// The rows of the frame before stay where they stood, whatever grows or shrinks around them. Only what a person does moves them: a turn of the wheel by so
  /// many rows, or what he seeks. Who reads the end sees rows go up alone: what gets shorter there leaves empty rows under it, and what comes next fills them.
  /// Once it is `calm` nothing comes to fill them, so two are left at most, or those that he made himself when he closed something there. `clear` is the
  /// widget that lies over the end, with its last row on the one below the page: the end gives way to its other rows.
  ///
  /// With `first` it begins at the first row of that widget, or at the end where all from there on fits. `into`, a row and how many it had then, begins as far
  /// into it as that row was: a page that was left at another size. What is `far` stands below the screen, and is only measured.
  ///
  /// With `top` it is a page that is read from its first row on, and hides so many above.
  fn feed(&mut self, node: Tree<'a>, wide: usize, high: Option<usize>) -> Rows<'a> {
    let opts = node.at(1);
    let (skip, high) = (opts.get("skip").size(), high.unwrap_or(usize::MAX / 4));
    let (hit, to) = (opts.get("hit"), opts.get("to").yes());
    let top = if let top @ Tree::Number(_) = opts.get("top") { Some(top.size().cast_signed()) } else { None };
    self.seek = self.all(opts.get("seek").text().chars().flat_map(char::to_lowercase));
    for one in opts.get("far").list() {
      let lines = self.block(one.at(1), wide, None);
      self.laid.push((one.at(0).text(), lines.len()));
    }
    let more = self.painter.room.beyond;
    let clear = self.block(opts.get("clear"), wide, None).len().saturating_sub(1).cast_signed();
    let (first, into) = (Some(opts.get("first").text()).filter(|key| !key.is_empty()), opts.get("into"));
    let (mut parts, mut tall, mut met) = (self.list(), 0, false);
    // What he reads is laid out too, however tall what came below it is.
    let before = &self.painter.before;
    let reads = node.at(2).list().iter().position(|one| before.iter().any(|id| id.0 == item(one.at(0).text()))).filter(|_| opts.get("stay").yes() && opts.get("still").yes());
    for (n, one) in node.at(2).list().iter().enumerate().rev() {
      let (key, lines) = (one.at(0).text(), self.block(one.at(1), wide, None));
      self.laid.push((key, lines.len()));
      let shown = top.is_some() || tall < high + skip + more || reads.is_some_and(|at| n >= at) || (to || first.is_some()) && !met;
      met |= key == first.unwrap_or(hit.at(0).text());
      tall += lines.len();
      if shown {
        parts.push((item(key), lines));
      } else if tall > 2 * high + skip {
        break;
      }
    }
    let mut lines = self.list();
    for (item, part) in parts.into_iter().rev() {
      self.painter.ids.extend((0..part.len()).map(|at| (item, at)));
      lines.extend(part);
    }
    let high = high.min(lines.len().max(if high < usize::MAX / 4 { high } else { 0 }));
    let held = Some(opts.get("hold").text()).filter(|key| !key.is_empty()).map(item);
    // What he reads from its beginning, where that is above the screen of the end.
    let begins = first.and_then(|key| {
      let own = || self.painter.ids.iter().enumerate().filter(move |(_, id)| id.0 == item(key)).map(|(row, _)| row);
      let filled = || own().position(|row| lines.get(row).is_some_and(|line| !line.is_empty()));
      own().nth((into.at(0).size() * own().count()).checked_div(into.at(1).size()).or_else(filled)?)
    }).map(usize::cast_signed);
    let sought = self.sought(&mut lines, hit).filter(|_| to).map(usize::cast_signed);
    self.painter.words.extend(lines.iter().map(|line| said(line)));
    let mut votes = self.list();
    votes.resize(lines.len() + self.painter.were.len() + 1, 0_usize);
    let Painter { ids, before, words, were, rest, moved, .. } = &mut *self.painter;
    // All that follows counts the rows that stand below the screen. Under zero it is how many are empty, and `most` shows the first row at the top.
    let [most, hidden, rows] = [lines.len().cast_signed() - high.cast_signed(), skip.cast_signed(), high.cast_signed()];
    // Where the first row of the frame before that is still here and that this fits stays in its place.
    let stays = |fits: &dyn Fn(&Id) -> bool| before.iter().enumerate().filter(|(_, id)| fits(id)).find_map(|(y, id)| Some(most - ids.iter().position(|one| one == id)?.cast_signed() + y.cast_signed()));
    // As many rows as can keep their place do, by their words: an item can grow in its middle, and what an agent wrote goes on as an item of the log.
    let pairs = || were.iter().enumerate().filter(|(_, one)| **one != 0).flat_map(|(y, one)| words.iter().enumerate().filter(move |(_, two)| one == *two).map(move |(row, _)| (y, row)));
    for (y, row) in pairs() {
      if let Some(many) = votes.get_mut(row + were.len() - y) {
        *many += 1;
      }
    }
    let best = votes.iter().max();
    let place = |(y, row): (usize, usize)| most - row.cast_signed() + y.cast_signed();
    let kept = pairs().find(|(y, row)| votes.get(row + were.len() - y) == best).map(place);
    let any = kept.or_else(|| stays(&|id| id.0 != 0));
    // Another page has none of the empty rows that stood under the one before.
    let free = any.map_or(0, |_| rest.free);
    let below = if let Some(top) = top {
      (most - top).max(0)
    } else if let Some(row) = begins.filter(|row| most > *row || skip > 0) {
      (most - row).max(0)
    } else if let Some(row) = sought {
      // In the middle, or where it is in sight already.
      any.filter(|below| (most - below..most - below + rows).contains(&row)).unwrap_or((most - row + rows / 2).max(0))
    } else if let Some(held) = held {
      // What he opened is seen whole, or from its first row on when it is taller than the screen.
      let place = |id: &Id| id.0 == held;
      let whole = ids.iter().rposition(place).map_or(0, |end| ids.len() - end - 1).cast_signed().max(most - ids.iter().position(place).unwrap_or(0).cast_signed());
      stays(&place).map_or(hidden, |below| below.min(whole))
    } else if skip == 0 && !opts.get("stay").yes() {
      // Where a block got shorter above a tall answer, that answer goes up, and no row above the block comes down.
      let top = pairs().find(|(y, row)| before.get(*y) == ids.get(*row)).map_or(0, place);
      any.unwrap_or(0).min(top).clamp(-if opts.get("calm").yes() { rest.own.max(2) } else { free.max(rows / 3) }, 0).min(-clear)
    } else if opts.get("still").yes() {
      any.unwrap_or(hidden).max(-free)
    } else {
      hidden - free
    }.min(most);
    let [over, under] = [below.max(0), (-below).max(0)].map(isize::unsigned_abs);
    self.skip = over;
    *moved = any.map_or(0, |place| below - place);
    rest.free = if most < 0 { 0 } else { under.cast_signed() };
    rest.own = if held.is_some() { rest.free } else { rest.own.min(rest.free) };
    self.bar = if most > 0 || skip > 0 { opts.get("bar").list() } else { &[] };
    let below = lines.split_off(lines.len() - over);
    let above = lines.len().saturating_sub(high - under.min(high));
    let near = lines.drain(..above).enumerate().filter_map(|(at, line)| Some(((at + more).checked_sub(above)?, line)));
    self.beyond = List::from_iter_in(near.chain((more + high..).zip(below.into_iter().take(more))), self.arena);
    ids.drain(..above);
    words.drain(..above);
    lines.resize(high, List::new_in(self.arena));
    ids.resize(high, (0, 0));
    words.resize(high, 0);
    lines
  }

  /// Of the places in an item where the text that a person seeks stands, light one more than the others: the so many-th from its end. It gives the row where that one begins.
  fn sought(&mut self, lines: &mut [Line<'a>], hit: Tree<'a>) -> Option<usize> {
    let (own, found) = (item(hit.at(0).text()), self.painter.look("found"));
    let rows = lines.iter_mut().zip(&self.painter.ids).enumerate().filter(|(_, (_, id))| id.0 == own);
    let cells = self.all(rows.flat_map(|(y, (line, _))| line.iter_mut().filter(|cell| cell.style.marks & SOUGHT != 0).map(move |cell| (y, cell))));
    self.hits = cells.iter().filter(|(_, cell)| cell.style.marks & FIRST != 0).count();
    let (one, mut nth, mut place) = (self.hits.saturating_sub(hit.at(1).size()).max(1), 0, None);
    for (y, cell) in cells {
      nth += usize::from(cell.style.marks & FIRST != 0);
      if nth == one {
        place.get_or_insert(y);
        cell.style = cell.style.with(found);
      }
    }
    place
  }

  fn edit(&mut self, node: Tree<'a>, opts: Tree<'a>, wide: usize) -> Rows<'a> {
    let (value, caret, lead) = (node.at(2).text(), node.at(3).size(), self.cells(opts.get("lead")));
    let edge = span(&lead);
    let inner = wide.saturating_sub(edge).max(2 * self.painter.room.column);
    let (mut cells, mut places, mut at) = (self.list(), self.list(), 0);
    let gap = self.painter.gap();
    let inks = opts.get("inks").list();
    let ink = |at: usize| inks.iter().find(|one| (one.at(0).size()..one.at(1).size()).contains(&at));
    let picked = if let from @ Tree::Number(_) = opts.get("from") { from.size().min(caret)..from.size().max(caret) } else { 0..0 };
    // code has its inks piece by piece, each with how many characters it has, and is a text to write in as any other
    let (mut code, mut until, mut style) = (opts.get("code").list().iter(), 0, Style::default());
    for sign in value.graphemes(true) {
      let many = sign.chars().count();
      let here = (at..at + many).contains(&caret);
      while at >= until && let Some(piece) = code.next() {
        (until, style) = (until + piece.at(0).size(), self.painter.look(text!(self.arena, "{} mono", piece.at(1).text())));
      }
      let over = [ink(at).map(|one| one.at(2).text()), picked.contains(&at).then_some("mark"), here.then_some("caret")];
      let look = over.into_iter().flatten().fold(style, |all, one| all.with(self.painter.look(one)));
      cells.extend((here && sign.ends_with('\n')).then_some(Cell { style: look, ..gap }));
      cells.extend(self.painter.cell(sign, look));
      places.resize(cells.len(), at);
      at += many;
    }
    if caret >= at {
      // the hint begins where the first letter will stand, so the caret stands on it, and one behind the end nowhere
      let hint = self.said(if value.is_empty() { opts.get("hint").text() } else { "" }, "faint");
      cells.extend(if hint.is_empty() { bumpalo::vec![in self.arena; gap] } else { hint });
      if caret == at && let Some(cell) = cells.get_mut(places.len()) {
        cell.style.marks |= CARET;
      }
      places.push(at);
    }
    let rows = breaks(self.arena, &cells, (inner, inner), (true, |at, _| cells.get(at).is_some_and(blank) && places.get(at).is_none_or(|at| ink(*at).is_none())));
    self.rows = self.all(rows.iter().map(|row| places.get(row.start).copied().unwrap_or(at))).into_bump_slice();
    let most = opts.get("most").size().max(1);
    let stands = cells.iter().position(|cell| cell.style.marks & CARET != 0).and_then(|at| rows.iter().position(|row| row.contains(&at))).unwrap_or(rows.len().saturating_sub(1));
    let top = (stands + 1).saturating_sub(most);
    let mut lines = self.list();
    for (at_row, row) in rows.iter().enumerate().skip(top).take(most) {
      let mut line = if at_row == 0 { lead.clone() } else { self.blanks(edge) };
      let before = line.len();
      line.extend(cells.get(row.clone()).unwrap_or_default().iter().filter(|cell| cell.glyph != NEWLINE).copied());
      self.rest(&mut line, if at_row + 1 == rows.len() && caret >= at && !value.is_empty() { opts.get("rest").text() } else { "" }, wide);
      self.pad(&mut line, wide);
      // a press sets the caret where it falls, and past the end of a row at that end
      for (x, cell) in line.iter_mut().enumerate() {
        let to = places.get((row.start + x.saturating_sub(before)).min(row.end)).copied().unwrap_or(at);
        cell.on = place(&mut self.painter.names, text!(self.arena, "caret {}", ink(to).map_or(to, |one| one.at(0).size())));
      }
      lines.push(line);
    }
    self.beyond(&mut lines, (top, rows.len().saturating_sub(top + most)), wide);
    lines
  }

  /// Put what could follow a text behind it, from the cell of the caret on. It takes free room alone, so it moves nothing.
  fn rest(&mut self, line: &mut Line<'a>, rest: &str, wide: usize) {
    let mut told = self.said(rest.split('\n').next().unwrap_or_default(), "faint aside");
    let column = self.painter.room.column;
    let room = (wide + column).saturating_sub(span(line));
    if room < 2 * column || told.is_empty() {
      return;
    }
    if span(&told) > room {
      let more = self.said("…", "faint aside");
      told.truncate(clip(&told, room.saturating_sub(span(&more))).len());
      told.extend(more);
    }
    if let Some(first) = told.first_mut() {
      first.style.marks |= CARET;
    }
    line.pop();
    line.extend(told);
  }

  /// Say at the ends of a text how many of its rows stand above and below what is seen.
  fn beyond(&mut self, lines: &mut [Line<'a>], (above, below): (usize, usize), wide: usize) {
    for (hidden, sign, line) in [(above, "↑", 0), (below, "↓", lines.len().saturating_sub(1))] {
      if hidden > 0 && let Some(line) = lines.get_mut(line) {
        let told = self.said(text!(self.arena, " {sign} {hidden}"), "dim");
        let room = wide.saturating_sub(span(&told));
        line.truncate(clip(line, room).len());
        self.pad(line, room);
        line.extend_from_slice(&told);
      }
    }
  }
}

#[cfg(test)]
#[expect(clippy::unwrap_used, clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::*;
  use serde_json::{Value, json};

  /// A room whose unit is a column, as a terminal has it.
  fn columns(wide: usize, high: usize) -> Room { Room { wide, high, column: 1, row: 1, cell: None, beyond: 0 } }

  fn framed(painter: &mut Painter, tree: &Value, wide: usize, high: usize) {
    let bump = Bump::new();
    painter.frame(Tree::of(&tree.to_string(), &bump).unwrap(), columns(wide, high), &bump).unwrap();
  }

  fn drawn(tree: &Value, wide: usize, high: usize) -> (Painter, Vec<String>) {
    let mut painter = Painter::default();
    framed(&mut painter, tree, wide, high);
    let rows = shown(&painter);
    (painter, rows)
  }

  fn shown(painter: &Painter) -> Vec<String> {
    (0..painter.room.high).map(|y| {
      let mut signs = String::new();
      painter.line(y).iter().for_each(|cell| put(&painter.clusters, &mut signs, cell.glyph));
      signs.trim_end().to_owned()
    }).collect()
  }

  #[test]
  fn a_wide_sign_takes_two_columns_and_never_half_a_place() {
    let (_, rows) = drawn(&json!(["t", {}, [["日本語 ok 👩‍💻!", ""]]]), 5, 4);
    assert_eq!(rows, ["日本", "語 ok", "👩‍💻!", ""]);
  }

  /// Names in a font whose letters differ in width left what stood behind them at no common column.
  #[test]
  fn a_padded_text_ends_at_its_column_whatever_its_letters_take() {
    let bump = Bump::new();
    let mut painter = Painter { letters: [(' ', 4), ('i', 3), ('m', 12)].map(|(sign, wide)| (sign, [wide; 3])).into(), ..Painter::default() };
    let mut before = |pieces: Value| -> usize {
      painter.frame(Tree::of(&json!(["t", {}, pieces]).to_string(), &bump).unwrap(), Room { wide: 300, column: 10, ..columns(0, 1) }, &bump).unwrap();
      painter.line(0).iter().take_while(|cell| cell.glyph != u32::from('|')).map(|cell| usize::from(cell.wide)).sum()
    };
    assert_eq!([before(json!([["ii    ", "fills"], ["|", ""]])), before(json!([["mm    ", "fills"], ["|", ""]]))], [60, 60]);
    // A blank between two words is one of the font, two are columns, and so is each sign of code.
    assert_eq!([before(json!([["i i|", ""]])), before(json!([["i  i|", ""]])), before(json!([["i i|", "mono"]]))], [10, 26, 30]);
  }

  /// A press met a row that had just moved under the hand, and stopped an agent.
  #[test]
  fn what_moves_under_the_hand_stands_there_since_then() {
    let mut painter = Painter::default();
    let mut step = |time: f64, words: &str, above: usize| {
      painter.time = time;
      let rows: Vec<_> = repeat_n(json!(["t", {}, [["new", "", "open a"]]]), above).chain([json!(["t", {}, [[words, "", "stop b"]]])]).collect();
      framed(&mut painter, &json!(["c", {}, rows]), 10, 4);
      [0, 1, 2].map(|y| (painter.named(painter.at(0, y)).to_owned(), painter.since(0, y)))
    };
    let said = |name: &str, since: f64| (name.to_owned(), since);
    assert_eq!(step(1.0, "stop", 1), [said("open a", 1.0), said("stop b", 1.0), said("", 1.0)]);
    assert_eq!(step(2.0, "stop it?", 1), [said("open a", 1.0), said("stop b", 1.0), said("", 1.0)], "its words change, and it stands still");
    assert_eq!(step(3.0, "stop", 2), [said("open a", 1.0), said("open a", 3.0), said("stop b", 3.0)]);
  }

  /// Words on a ground that broke over two rows painted the blank at the end of the first one too.
  #[test]
  fn the_ground_of_broken_words_ends_with_the_last_word_of_the_row() {
    let (painter, rows) = drawn(&json!(["t", {}, [["aa bb cc", "on:#112233"]]]), 6, 2);
    assert_eq!(rows, ["aa bb", "cc"]);
    let ground: Vec<String> = (0..painter.room.high).map(|y| painter.line(y).iter().map(|cell| if cell.style.paper == 0 { '.' } else { '#' }).collect()).collect();
    assert_eq!(ground, ["#####.", "##...."]);
  }

  /// A menu that opened over half of a wide sign left a piece of itself there once it closed.
  #[test]
  fn a_wide_sign_that_is_half_covered_is_a_space_and_comes_back_whole() {
    let mut painter = Painter::default();
    let mut step = |over: Option<usize>| {
      let page = json!(["t", {}, [["日本語ab", ""]]]);
      let page = over.map_or_else(|| page.clone(), |x| json!(["c", {}, [page, ["o", {"x": x, "w": 1}, ["t", {}, [["X", ""]]]]]]));
      framed(&mut painter, &page, 10, 1);
      shown(&painter).join("")
    };
    assert_eq!([Some(1), None, Some(2), None].map(&mut step), [" X本語ab", "日本語ab", "日X 語ab", "日本語ab"]);
  }

  /// A notice in the plain ink stood over the page, and a letter from below it stood between two of its words.
  #[test]
  fn between_the_words_of_a_float_nothing_of_the_page_shows() {
    let (_, rows) = drawn(&json!(["c", {}, [["t", {}, [["abcdefgh", ""]]], ["o", {"x": 0, "w": 7}, ["t", {}, [["  X Y  ", ""]]]]]]), 8, 1);
    assert_eq!(rows, ["abX Yfgh"]);
  }

  #[test]
  fn code_that_a_person_writes_has_its_inks_and_breaks_as_words_do() {
    let (painter, rows) = drawn(&json!(["e", {"most": 2, "code": [[3, "#ff0000"], [3, ""], [5, "#ff0000"], [0, ""]]}, "def é 12 45!", 12]), 7, 2);
    assert_eq!(rows, ["def é", "12 45!"]);
    assert_eq!(painter.base.iter().map(|cell| if cell.style.ink == 0 { '.' } else { 'x' }).collect::<String>(), "xxx....xxxxx..");
  }

  /// One picture after the other, 30 in a second, with a page before each second: how bright each word of it is, cell by cell, by the word.
  fn played(pages: &[Value], many: u32) -> Vec<HashMap<String, Vec<u32>>> {
    let mut painter = Painter { theme: HashMap::from([("lit".to_owned(), Style::word("#ffffff"))]), ..Painter::default() };
    (0..many).map(|n| {
      painter.time = 600.0 * STAYS + f64::from(n) / 30.0;
      match pages.get(n as usize / 30) {
        Some(page) if n % 30 == 0 => framed(&mut painter, page, 40, 12),
        _ => drop(painter.again()),
      }
      assert!(painter.lives());
      let word = |run: &Run| painter.new.get(run.cells.clone()).unwrap().iter().map(|cell| (char::from_u32(cell.glyph).unwrap(), cell.style.ink & 0xFF)).unzip();
      painter.alive.iter().map(word).collect()
    }).collect()
  }

  /// The most that a cell of a word changes from one picture to the next, of 255.
  fn leap(pictures: &[HashMap<String, Vec<u32>>]) -> u32 {
    let far = |one: &Vec<u32>, two: &Vec<u32>| one.iter().zip(two).map(|(one, two)| one.abs_diff(*two)).max();
    pictures.windows(2).flat_map(|two| two[0].iter().filter_map(|(word, one)| far(one, two[1].get(word)?))).max().unwrap()
  }

  fn glows(words: &[(usize, &str)]) -> Value {
    json!(["c", {}, words.iter().map(|(at, word)| json!(["t", {}, [[" ".repeat(*at), ""], [word, if word.is_empty() { "" } else { "#000000 glow" }]]])).collect::<Vec<_>>()])
  }

  #[test]
  fn a_light_goes_to_and_fro_over_one_word_in_six_forms_and_no_cell_leaps() {
    let pictures = played(&[glows(&[(2, "works on")])], 1500);
    let brightest = |n: usize| pictures[n]["works on"].iter().enumerate().max_by_key(|(_, ink)| **ink).unwrap().0;
    assert_eq!([36, 71, 107].map(brightest), [7, 0, 7], "to its end and back in {ROUND} s");
    let ways = [0, 1, 2, 3, 4, 5].map(|form| [10, 20, 50].map(|n| pictures[form * 216 + n]["works on"].clone()));
    assert!((1..6).all(|form| !ways[..form].contains(&ways[form])), "{ways:?}");
    assert!(leap(&pictures) < 65, "{}", leap(&pictures));
  }

  /// Each word had a light of its own, so nothing on the page belonged together. One light for all goes out of a word and into the next one at the end that is near.
  #[test]
  fn all_words_that_glow_share_one_light_that_goes_from_one_to_the_next() {
    let pictures = played(&[glows(&[(2, "payments"), (2, "searches"), (2, ""), (5, "running")])], 400);
    let bright = |word: &str, at: usize| pictures.iter().position(|now| now[word][at] > 200).unwrap();
    let met = [bright("payments", 0), bright("payments", 7), bright("searches", 7), bright("searches", 0), bright("running", 0), bright("running", 6)];
    assert!(met.is_sorted() && met[5] < 90, "to and fro, and out where it came in: {met:?}");
    let many = |now: &HashMap<String, Vec<u32>>| now.values().filter(|word| word.iter().any(|ink| *ink > 200)).count();
    assert!(pictures.iter().all(|now| many(now) < 3), "three words are never bright at once");
    assert!(leap(&pictures) < 65, "{}", leap(&pictures));
  }

  /// A word that came or went changed which one had the light, so another one flashed.
  #[test]
  fn the_light_stays_where_it_is_while_words_come_and_go_and_a_theme_can_stop_it() {
    let pages = [
      &[(2, "payments"), (2, "searches"), (2, "running")][..], &[(2, "new one"), (2, "payments"), (2, "searches"), (2, "running")], &[(2, "payments"), (2, "searches"), (2, "running"), (9, "deep in it")],
      &[(2, "payments"), (2, "running"), (9, "deep in it")], &[(2, ""), (2, "payments"), (2, "running")], &[(20, "far"), (2, "payments"), (2, "running")],
    ].map(glows);
    let pages: Vec<Value> = pages.iter().cycle().take(60).cloned().collect();
    let pictures = played(&pages, 1800);
    assert!(leap(&pictures) < 65, "{}", leap(&pictures));
    let mut painter = Painter { theme: ["glow", "turns"].map(|word| (word.to_owned(), Style::word(""))).into(), ..Painter::default() };
    framed(&mut painter, &json!(["t", {}, [["⣇ ", "accent turns"], ["works on", "dim glow"]]]), 14, 1);
    assert!(!painter.lives());
  }

  #[test]
  fn a_spinner_turns_with_the_clock() {
    let mut painter = drawn(&json!(["t", {}, [["⣇ runs", "turns"], [" ⣇", ""]]]), 14, 1).0;
    painter.time = 0.3;
    painter.again();
    assert_eq!(shown_now(&painter), "⠟ runs ⣇");
    assert!(!drawn(&json!(["t", {}, [["it rests", ""]]]), 14, 1).0.lives());
  }

  /// An image went away while the pointer was on it, since the light took the number from its cells.
  #[test]
  fn a_pointer_lights_words_and_leaves_the_color_of_a_square_and_the_number_of_an_image() {
    let mut painter = Painter { theme: HashMap::from([("over".to_owned(), Style::word("#ffffff"))]), ..Painter::default() };
    framed(&mut painter, &json!(["t", {"on": "kind"}, [["■ ", "#102030"], ["Kits", "#405060"], ["\u{10eeee}\u{305}", "#000007"]]]), 10, 1);
    let (square, image) = (painter.new[0].style.ink, painter.new[6].style.ink);
    painter.over = painter.at(3, 0);
    assert_eq!(painter.named(painter.over), "kind");
    painter.again();
    assert_eq!([0, 2, 6].map(|at| painter.new[at].style.ink), [square, Style::word("#ffffff").ink, image]);
  }

  fn shown_now(painter: &Painter) -> String {
    let mut signs = String::new();
    painter.new.iter().for_each(|cell| put(&painter.clusters, &mut signs, cell.glyph));
    signs.trim_end().to_owned()
  }

  #[test]
  fn what_could_follow_a_text_stands_behind_its_caret_and_adds_no_row() {
    let rows = |value: &str, caret: usize, rest: &str| drawn(&json!(["e", {"most": 3, "rest": rest}, value, caret]), 8, 3).1;
    assert_eq!(rows("sit", 3, " push now"), ["sit pus…", "", ""]);
    assert_eq!(rows("sit", 3, " log\nmore"), ["sit log", "", ""]);
    assert_eq!(rows("sit", 2, " log"), ["sit", "", ""], "the caret is not at its end");
    assert_eq!(rows("", 0, "sit"), ["", "", ""]);
    assert_eq!(rows("one\ntwo", 7, " more"), ["one", "two more", ""]);
    assert_eq!(rows("1234567", 7, "89"), ["1234567", "", ""], "no cell is free behind the caret");
    assert!(drawn(&json!(["e", {}, "", 9]), 8, 1).0.line(0).iter().all(|cell| cell.style.marks & CARET == 0), "one behind the end is none");
  }

  /// The bar of a box was painted with the color that the terminal had told, and stood in a black cell on a page with a picture behind it.
  #[test]
  fn a_sign_with_no_ground_stands_on_the_page_also_inside_of_a_box() {
    let mut painter = Painter::default();
    let page = json!(["t", {"fill": "on:#112233"}, [["|", "#445566 on:none"], ["a", ""]]]);
    framed(&mut painter, &page, 4, 1);
    assert_eq!(painter.line(0)[..2].iter().map(|cell| cell.style.paper).collect::<Vec<_>>(), [OPEN, 0x0111_2233]);
  }

  #[test]
  fn a_part_with_a_height_of_its_own_shows_from_the_row_that_it_names() {
    let part = |from: usize| drawn(&json!(["c", {}, [["c", {"named": "part", "from": from, "most": 3}, [["t", {}, [["1\n2\n3\n4\n5\n6", ""]]]]]]]), 20, 3);
    assert_eq!(part(0).1, ["1", "2", "… 4 more rows"]);
    assert_eq!(part(2).1, ["3", "4", "… 2 more rows"]);
    assert_eq!(drawn(&json!(["c", {"most": 2}, [["t", {}, [["1\n2\n ", ""]]]]]), 20, 2).1, ["1", "2"], "a row that holds nothing goes with no word");
    let (mut painter, rows) = part(9);
    assert_eq!(rows, ["4", "5", "6"], "the end is the last that he can reach");
    assert!(painter.news().is_some_and(|said| said.starts_with(r#"["laid",[["part",6]]"#)));
  }

  #[test]
  fn a_chip_in_a_text_has_one_name_and_stands_on_one_row() {
    let (painter, rows) = drawn(&json!(["e", {"most": 3, "inks": [[4, 9, "on:#112233"]]}, "see [a b] o", 11]), 8, 3);
    assert_eq!(rows, ["see", "[a b] o", ""]);
    let row = painter.line(1);
    assert!(row[..5].iter().all(|cell| cell.on == row[0].on && cell.style.paper == 0x0111_2233));
    assert!(row[5].on != row[0].on && row[5].style.paper == 0);
  }

  #[test]
  fn an_end_that_gets_much_shorter_leaves_a_third_empty_at_most() {
    let feed = |page: bool, many: usize| json!(["f", if page { json!({"top": 1}) } else { json!({}) }, [["a", ["t", {}, [["a1\na2\na3\na4\na5\na6\na7\na8\na9", ""]]]], ["b", ["t", {}, [[vec!["b"; many].join("\n"), ""]]]]]]);
    let mut painter = Painter::default();
    let mut free = |page, many| {
      framed(&mut painter, &feed(page, many), 9, 9);
      let news: Value = serde_json::from_slice(&painter.news).unwrap();
      (shown(&painter).iter().rev().take_while(|row| row.is_empty()).count(), news[5].clone())
    };
    let stands = |empty, room| (empty, json!(room));
    let ways = [free(false, 9), free(false, 7), free(false, 1), free(false, 1), free(true, 1)];
    assert_eq!(ways, [stands(0, 9), stands(2, 7), stands(3, 6), stands(3, 6), stands(0, 9)], "the room for the list is told without its empty rows");
  }

  #[test]
  fn a_calm_end_leaves_two_rows_empty_at_most_or_those_that_he_made() {
    let mut painter = Painter::default();
    let mut free = |opts: Value, many: usize| {
      let items = json!([["a", ["t", {}, [["a1\na2\na3\na4\na5\na6\na7\na8\na9", ""]]]], ["b", ["t", {}, [[vec!["b"; many].join("\n"), ""]]]]]);
      framed(&mut painter, &json!(["f", opts, items]), 9, 9);
      shown(&painter).iter().rev().take_while(|row| row.is_empty()).count()
    };
    let calm = || json!({"calm": true});
    let ways = [free(json!({}), 9), free(json!({}), 3), free(calm(), 3), free(calm(), 9), free(json!({"calm": true, "hold": "b"}), 3), free(calm(), 3)];
    assert_eq!(ways, [0, 3, 2, 0, 6, 6]);
  }

  /// The first frame after a tall block shrank has too few items, since their number was chosen by the heights of the frame before.
  #[test]
  fn a_list_that_was_short_for_one_frame_leaves_a_third_empty_at_most() {
    let item = |key: &str, many: usize| json!([key, ["t", {}, [[vec![key; many].join("\n"), ""]]]]);
    let mut painter = Painter::default();
    let mut free = |items: Vec<Value>| {
      framed(&mut painter, &json!(["f", {}, items]), 9, 9);
      shown(&painter).iter().rev().take_while(|row| row.is_empty()).count()
    };
    let ways = [free(vec![item("a", 9), item("b", 9)]), free(vec![item("b", 2)]), free(vec![item("a", 9), item("b", 2)])];
    assert_eq!(ways, [0, 7, 3]);
  }

  #[test]
  fn rows_that_do_not_fit_are_counted_and_the_caret_stays() {
    let ten = json!(["t", {}, [["1\n2\n3\n4\n5\n6\n7\n8\n9\n10", ""]]]);
    let (_, rows) = drawn(&json!(["c", {}, [["f", {}, [["a", ["t", {}, [["said", ""]]]]]], ten, ["e", {"most": 3}, "me", 2]]]), 20, 8);
    assert_eq!(rows, ["said", "", "", "1", "2", "3", "… 7 more rows", "me"]);
    let (_, rows) = drawn(&json!(["c", {}, [["f", {"yields": true}, [["a", ["t", {}, [["said", ""]]]]]], ten, ["e", {"most": 3}, "me", 2]]]), 20, 8);
    assert_eq!(rows, ["1", "2", "3", "4", "5", "6", "… 4 more rows", "me"]);
  }

  #[test]
  fn a_path_longer_than_its_row_goes_on_behind_a_sign_near_the_end_of_it() {
    let rows = |text: &str| drawn(&json!(["t", {}, [[text, ""]]]), 22, 2).1;
    assert_eq!(rows("crates/furb-tui/src/term.rs"), ["crates/furb-tui/src/", "term.rs"]);
    assert_eq!(rows("a/bcdefghijklmnopqrstuvwxyz"), ["a/bcdefghijklmnopqrstu", "vwxyz"]);
  }

  /// In a cut line of code or output 3 hidden signs and 3,000 looked alike.
  #[test]
  fn a_cut_line_of_code_says_how_many_signs_it_hides() {
    let row = |opts: Value, wide: usize| drawn(&json!(["t", opts, [["ab日cdefghij".repeat(10), ""]]]), wide, 1).1.remove(0);
    let (code, name) = (row(json!({"cut": true, "role": "code", "right": [["9 s", ""]]}), 40), row(json!({"cut": true}), 40));
    let (stands, hidden) = code.split_once("…+").unwrap();
    let hidden: usize = hidden.split_whitespace().next().unwrap().parse().unwrap();
    assert_eq!(stands.chars().count() + hidden, 110, "{code}");
    assert!(code.ends_with(" 9 s") && name.ends_with('…'), "{code} {name}");
    assert!(row(json!({"cut": true, "role": "code"}), 12).ends_with('…'), "a narrow cell keeps its words");
  }

  /// The bar of each account ended in `…` with a free column behind it.
  #[test]
  fn what_stands_at_the_right_behind_a_blank_of_its_own_takes_no_more_room() {
    let row = |right: &str| drawn(&json!(["t", {"cut": true, "right": [[right, ""]]}, [["not signed in", ""]]]), 21, 1).1.remove(0);
    assert_eq!([row("  /login"), row("  /logins")], ["not signed in  /login", "not signed …  /logins"]);
  }

  /// A drag that went past the end of a short talk marked nothing, and one that began there marked what stood above the pointer.
  #[test]
  fn a_drag_over_the_empty_rows_under_a_talk_marks_up_to_its_end() {
    let talk = json!(["c", {}, [["t", {}, [["top", ""]]], ["f", {}, [["a", ["t", {}, [["said 0\nsaid 1\nsaid 2", ""]]]]]], ["e", {"most": 3}, "me", 2]]]);
    let (mut painter, rows) = drawn(&talk, 20, 8);
    assert_eq!(rows, ["top", "said 0", "said 1", "said 2", "", "", "", "me"]);
    let mut went = |from: (usize, usize), to: (usize, usize)| {
      painter.mark(Some(from));
      painter.drag(to.0, to.1);
      painter.picked().into_iter().map(|(row, ..)| row).collect::<Vec<_>>()
    };
    assert_eq!(went((2, 0), (5, 5)), ["said 1", "said 2"]);
    assert_eq!(went((5, 5), (3, 0)), ["said 2"]);
    assert_eq!(went((5, 5), (6, 1)), Vec::<String>::new());
    painter.take(5, 5, true);
    assert_eq!(painter.picked(), [], "an empty row has no line to take");
  }

  /// The empty lines of a block of code went out of each copy once their numbers showed.
  #[test]
  fn an_empty_line_of_code_stays_in_what_is_taken_and_a_frame_does_not() {
    let line = |lead: &str, said: &str| json!(["t", {"lead": [[lead, "aside"]]}, [[said, ""]]]);
    let (mut painter, _) = drawn(&json!(["c", {}, [line("1  ", "one"), line("2  ", ""), line("3  ", "two"), line("└  ", ""), line("4  ", "three")]]), 20, 5);
    painter.mark(Some((0, 0)));
    painter.drag(4, 19);
    assert_eq!(painter.picked().iter().map(|(row, ..)| row.trim()).collect::<Vec<_>>(), ["one", "", "two", "three"]);
  }

  #[test]
  fn a_feed_shows_its_end_and_tells_how_tall_each_item_is() {
    let items: Vec<Value> = (0..50).map(|n| json!([format!("i{n}"), ["t", {}, [[format!("{n}\n-"), ""]]]])).collect();
    let (mut painter, rows) = drawn(&json!(["f", {"skip": 1}, items]), 9, 4);
    assert_eq!(rows, ["-", "48", "-", "49"]);
    let news: Value = serde_json::from_str(painter.news().unwrap()).unwrap();
    assert_eq!((&news[1][0], news[1].as_array().unwrap().len()), (&json!(["i49", 2]), 5));
    assert_eq!(painter.news(), None);
  }

  #[test]
  fn a_page_is_read_from_its_first_row_on() {
    let page = |top: usize| drawn(&json!(["f", {"top": top}, [["page", ["t", {}, [["1\n2\n3\n4\n5", ""]]]]]]), 9, 3).1;
    assert_eq!([page(0), page(1), page(9)], [["1", "2", "3"], ["2", "3", "4"], ["3", "4", "5"]]);
  }

  #[test]
  fn the_end_of_a_page_gives_way_to_what_lies_over_it() {
    let text = (0..9).map(|n| n.to_string()).collect::<Vec<_>>().join("\n");
    let mut painter = Painter::default();
    let mut step = |over: &str, skip: usize| {
      framed(&mut painter, &json!(["f", {"clear": ["t", {}, [[over, ""]]], "skip": skip, "stay": skip > 0, "calm": true}, [["a", ["t", {}, [[text, ""]]]]]]), 9, 5);
      shown(&painter).join(" ")
    };
    assert_eq!(step("one row", 0), "4 5 6 7 8");
    assert_eq!(step("one\ntwo\nthree", 0).trim_end(), "6 7 8");
    assert_eq!(step("one\ntwo\nthree", 1).trim_end(), "5 6 7 8", "a turn of the wheel moves by its own rows alone");
    assert_eq!(step("one\ntwo\nthree\nfour", 0).trim_end(), "7 8");
    assert_eq!(step("", 0).trim_end(), "6 7 8", "what comes next fills the rest");
  }

  #[test]
  fn a_page_that_was_left_at_another_size_begins_at_the_row_where_it_was() {
    let text = |rows: usize| json!(["t", {}, [[(0..rows).map(|n| n.to_string()).collect::<Vec<_>>().join("\n"), ""]]]);
    let from = |into: Value, rows: usize| drawn(&json!(["f", {"first": "b", "into": into, "skip": 2, "stay": true}, [["a", text(4)], ["b", text(rows)]]]), 9, 5).1[0].clone();
    assert_eq!(from(json!([]), 20), "0");
    assert_eq!(from(json!([3, 20]), 20), "3");
    assert_eq!(from(json!([3, 20]), 40), "6", "half as wide, its text has twice the rows");
    assert_eq!(from(json!([18, 20]), 20), "15", "where all from there on fits it is the end");
  }

  /// Each place of a tall item in turn, from its end back and one step more, then one that is in sight already.
  #[test]
  fn what_is_sought_comes_into_sight_also_where_its_words_stand_on_two_rows() {
    let said = (0..60).map(|n| if n % 20 == 7 { format!("{n} the Old\nHarbor") } else { n.to_string() }).collect::<Vec<_>>().join("\n").replace("Old\n", "Old ");
    let seek = |painter: &mut Painter, nth: usize| {
      framed(painter, &json!(["f", {"seek": "old harbor", "hit": ["one", nth], "to": true}, [["one", ["t", {}, [[said, ""]]]], ["two", ["t", {}, [["end", ""]]]]]]), 12, 9);
      let (rows, news) = (shown(painter), serde_json::from_str::<Value>(str::from_utf8(&painter.news).unwrap()).unwrap());
      (rows.iter().position(|row| row.ends_with("the Old")).map(|at| (at, rows[at + 1].clone())), rows[8].clone(), news[4].clone())
    };
    let mut painter = Painter::default();
    let found = |last: &str| (Some((4, "Harbor".to_owned())), last.to_owned(), json!(3));
    assert_eq!(seek(&mut painter, 0), found("50"));
    assert_eq!(seek(&mut painter, 1), found("30"));
    assert_eq!(seek(&mut painter, 2), found("10"));
    assert_eq!(seek(&mut painter, 9), found("10"), "past the first one it stays there");
  }

  #[test]
  fn what_gets_shorter_at_the_end_moves_no_row_down() {
    let feed = |skip: usize, items: &[(&str, &str)]| json!(["f", {"skip": skip}, items.iter().map(|(key, text)| json!([key, ["t", {}, [[text, ""]]]])).collect::<Vec<_>>()]);
    let mut painter = Painter::default();
    let mut step = |skip, items: &[(&str, &str)]| {
      framed(&mut painter, &feed(skip, items), 9, 9);
      shown(&painter).join(" ")
    };
    let said = "a1\na2\na3\na4\na5\na6\na7";
    assert_eq!(step(0, &[("a", said), ("b", "b1\nb2\nb3\nb4")]), "a3 a4 a5 a6 a7 b1 b2 b3 b4");
    assert_eq!(step(0, &[("a", said), ("b", "b1")]).trim_end(), "a3 a4 a5 a6 a7 b1", "the rest of it is gone, and nothing moved");
    assert_eq!(step(0, &[("a", said), ("b", "b1"), ("c", "c1\nc2")]).trim_end(), "a3 a4 a5 a6 a7 b1 c1 c2", "what comes next fills the rows");
    assert_eq!(step(1, &[("a", said), ("b", "b1"), ("c", "c1\nc2")]), "a2 a3 a4 a5 a6 a7 b1 c1 c2", "a turn of the wheel moves by its own rows alone");
    assert_eq!(step(0, &[("a", said), ("b", "b1"), ("c", "c1\nc2\nc3\nc4")]), "a4 a5 a6 a7 b1 c1 c2 c3 c4");
  }

  #[test]
  fn no_text_can_send_a_command_to_the_terminal() {
    let mut painter = Painter::default();
    framed(&mut painter, &json!(["t", {}, [["a\u{1b}]52;c;aGk=\u{7}\u{9b}2Jb", ""]]]), 30, 1);
    assert_eq!(shown(&painter), ["a]52;c;aGk=2Jb"]);
  }
}
