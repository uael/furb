//! draw: a tree of widgets becomes a page of cells, which a face shows. Only this knows how wide a text is.
use crate::face::{BOLD, CARET, CLUSTERS, Cell, DIMMED, GAP, ITALIC, OPEN, Page, REVERSE, Room, Row, SPACE, STRIKE, Signs, Style, UNDER, blank, clip, put, span};
use super::solid::Solid;
use crate::{List, tree::{DEEP, Tree}};
use bumpalo::Bump;
use furb_machine::now;
use std::{array, collections::HashMap, f64::consts::{PI, TAU}, hash::{DefaultHasher, Hash as _, Hasher as _}, iter::{once, repeat, repeat_n}, mem, ops::{Range, RangeInclusive}};
use unicode_segmentation::UnicodeSegmentation as _;
use unicode_width::UnicodeWidthStr as _;

/// How long the feed rests before what came under a still pointer lights up, and the widgets hear by a step of its own how tall things are.
pub(super) const STILL: f64 = 0.06;
/// How long the hand of a person is on its way to a thing, which can move meanwhile.
const AIMS: f64 = 0.4;
/// In how long the page closes over the rows that an end which got shorter leaves empty, and after how long each picture of it is due.
const CLOSES: f64 = 0.2;
const FRAME: f64 = 0.016;
/// A mark beside a text, such as the number of its line. A copy leaves it out.
const ASIDE: u16 = 128;
/// The text of a row goes on in the next one: in the same word, or after a space.
const ON: u16 = 256;
const SPACED: u16 = 512;
/// The one light of the page goes over these cells, drawn from the clock with no step of the widgets.
const GLOW: u16 = 1024;
const TURNS: u16 = 4096;
/// A cell of the solid, whose glyph is its number there.
const SOLID: u16 = 2048;
/// What a person seeks begins there.
const SOUGHT: u16 = 8192;
const FIRST: u16 = 1 << 14;
/// Eight in a second.
const SPINNER: [char; 8] = ['⣇', '⡏', '⠟', '⠻', '⢹', '⣸', '⣴', '⣦'];
/// The columns that the light goes in a second, and less at both ends of its path.
const SPEED: f64 = 20.0;
/// The seconds in which it swells once. It keeps one form for three of them, and the next one comes in over the last half of the third.
const ROUND: f64 = 2.4;
const STAYS: f64 = 3.0 * ROUND;
const REACH: f64 = 14.0;
/// How much brighter or darker a cell gets in a second at most, so no word flashes as another comes or goes.
const CHANGE: f64 = 7.5;
/// How much of it a word has at most while it is elsewhere.
const QUIET: f64 = 0.3;
/// The steps of a light between dark and bright. Cells beside each other share one, and most keep theirs in the next picture.
const SHADES: f64 = 16.0;
/// For how long what was copied stays lit, in seconds.
const FLASH: f64 = 0.6;
const MARKS: [(&str, u16); 10] = [
  ("bold", BOLD), ("dimmed", DIMMED), ("italic", ITALIC), ("under", UNDER), ("strike", STRIKE), ("reverse", REVERSE), ("aside", ASIDE), ("caret", CARET),
  ("glow", GLOW), ("turns", TURNS),
];
const NEWLINE: u32 = 10;
/// The bar beside the feed. It stands beside empty rows of a text too, so it says nothing of what a row is.
const BAR: u32 = 0x2590;
/// The mark on a bar of shares, which takes the color of a press under the pointer.
const MARK: u32 = 0x253f;
/// Lines, blocks and squares: their color says what they stand for, so the pointer leaves it as it is.
const SIGNS: RangeInclusive<u32> = 0x2500..=0x25a1;
/// The half rows above and below a card.
const HIGH: u32 = 0x2580;
const LOW: u32 = 0x2584;
/// The least rows of the widget that takes the rest, unless it yields them too.
const LEAST: usize = 3;

type Line<'a> = List<'a, Cell>;
type Rows<'a> = List<'a, Line<'a>>;

/// What outlives a frame.
#[derive(Default)]
pub(crate) struct Painter {
  theme: HashMap<String, Style>,
  /// Each ink as it is on the row where he stands, which the theme calls `mark NAME`.
  stood: HashMap<u32, u32>,
  clusters: Signs,
  /// The names that a press can have. The number of each is its place here, which it keeps in the next frame, and 0 is no name.
  names: Signs,
  /// What the last frame says of itself, and the memory for the next.
  news: Vec<u8>,
  spare: Vec<u8>,
  /// When the widgets hear what is new in it, if no step comes before.
  pub(crate) tells: Option<f64>,
  new: Vec<Cell>,
  rows: Vec<Row>,
  /// The last frame without what the pointer adds to it.
  base: Vec<Cell>,
  room: Room,
  /// The rows of the feed on the screen, now and in the frame before, where its end stands, and where on the screen it begins.
  feed: Vec<Shown>,
  before: Vec<Shown>,
  end: End,
  top: usize,
  /// The columns of the feed. What stands beside it is no part of a mark that goes over it.
  across: Range<usize>,
  /// By how many rows the feed of the last frame stands lower than in the one before, or higher below 0.
  pub(crate) moved: isize,
  /// The item that a row over the feed repeats while nothing of it is seen.
  above: u64,
  /// The number of the name under the pointer, or 0.
  pub(crate) over: u32,
  /// The number of the name at each column of each row of the screen, since when it stands there, and the one before.
  stands: Vec<(u32, f64, u32)>,
  /// What a row has `over` it while the pointer is anywhere in it: each name that it holds, and what then lies on both of its ends.
  overs: Vec<(Vec<u32>, [Vec<Cell>; 2])>,
  /// Where the pointer is, where that lies now, and how many rows and cells the page has without it.
  point: Option<(usize, usize)>,
  brought: Option<(usize, usize, usize)>,
  bare: (usize, usize),
  drag: Option<Drag>,
  /// The cells of the last frame that change by themselves, the moment for which they are drawn, and their light.
  alive: Vec<Run>,
  pub(crate) time: f64,
  /// What stands since later he had not seen as he did what is heard now.
  pub(super) seen: f64,
  light: Light,
  solid: Option<Solid>,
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
  lit: Vec<(u32, f64)>,
}

/// The one light of all words that glow: its place on their path, the length of that, 1 down it or -1, and the moment of the last picture.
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

/// A row of the feed: which it is, and what it says, as one number, and 0 for an empty one.
#[derive(Clone, Copy, Default)]
struct Shown {
  id: Id,
  says: u64,
}

/// Where the end of the feed stands: so many of its rows are below the screen, or under 0 so many empty ones are below it.
#[derive(Clone, Copy, Default)]
struct End {
  below: isize,
  /// While empty rows stand there with nothing over them: since when, and how many they were then.
  falls: Option<(f64, isize)>,
  /// How many rows at its foot give way to what lies over the page, and the bar with them.
  clear: usize,
}

/// What a drag of the mouse went over. It holds each row that it met, since a text can be longer than the screen.
struct Drag {
  from: (Id, usize),
  to: (Id, usize),
  /// The place of the screen where it stands, or nothing for a word or a line that was taken whole.
  at: Option<(usize, usize)>,
  rows: Vec<(Id, Vec<Cell>)>,
  /// When it was copied, until its light is gone.
  copied: Option<f64>,
}

/// One frame while it is laid out. Its rows stand in the memory of the step.
struct Frame<'p, 'a> {
  painter: &'p mut Painter,
  arena: &'a Bump,
  laid: List<'a, (&'a str, usize)>,
  /// Where the end stood in the frame before.
  was: End,
  /// What a person seeks in the feed, in small letters, and how often the item where he is holds it.
  seek: List<'a, char>,
  hits: usize,
  rows: &'a [usize],
  /// The bar beside the feed: how many rows stand above the screen, how many on it, and how many there are.
  bar: &'a [Tree<'a>],
  /// What stands over the frame: a column, a row and its lines.
  floats: List<'a, (usize, usize, Rows<'a>)>,
  /// The column of the screen where the widget begins that is laid out now, of those side by side.
  left: usize,
}

impl Style {
  /// What stands over this one: its colors where it has some, and the marks of both.
  fn with(self, over: Self) -> Self {
    let or = |one, two| if one == 0 { two } else { one };
    Self { ink: or(over.ink, self.ink), paper: or(over.paper, self.paper), marks: self.marks | over.marks }
  }

  fn word(word: &str) -> Self {
    let color = |hex: &str| hex.strip_prefix('#').and_then(|n| u32::from_str_radix(n, 16).ok()).map_or(0, |rgb| 1 << 24 | rgb & 0xFF_FFFF);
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

/// How bright, from 0 to 1, the light makes a cell so many columns down the path from its middle, at a speed from -1 to 1. Its six forms
/// follow each other, each through the end of the one before, so nothing jumps.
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
  // how far the clock stands from the middle of the stay of a form says how much of the light it has, and all together have 1
  let share = |form: u32| soft((((time + ROUND / 4.0) / STAYS - f64::from(form) + 2.5).rem_euclid(6.0) - 3.0).abs().mul_add(2.0 * STAYS / ROUND, 0.5 - STAYS / ROUND));
  forms.iter().zip(0..).map(|(form, nth)| form * share(nth)).sum()
}

/// A color on its way to another one, `part` of 1 at the nearest step, so a cell keeps it through several pictures.
#[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, reason = "what lies between two bytes is a byte")]
pub(super) fn mix(from: u32, to: u32, part: f64, shades: f64) -> u32 {
  let part = (part * shades).round() / shades;
  let [_, a @ ..] = from.to_be_bytes().map(f64::from);
  let [_, b @ ..] = to.to_be_bytes().map(f64::from);
  let [red, green, blue] = array::from_fn(|at| a.get(at).zip(b.get(at)).map_or(0, |(a, b)| (a + (b - a) * part).round() as u8));
  u32::from_be_bytes([1, red, green, blue])
}

fn widest(lines: &[Line<'_>]) -> usize {
  lines.iter().map(|line| span(line)).max().unwrap_or(0)
}

fn empty() -> Cell { Cell { glyph: GAP, style: Style::default(), on: 0, wide: 1 } }
fn pad(line: &mut Line<'_>, wide: usize) { line.extend(repeat_n(empty(), wide.saturating_sub(span(line)))); }

/// Where a text breaks: after a cell at which a row `ends`, which hears whether its last third has begun, or anywhere with none. With `keep`, a space that no longer fits begins the next row.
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

/// The number of an item of a feed by its name, and 0 for one with none, which keeps no place.
fn item(key: &str) -> u64 {
  if key.is_empty() {
    return 0;
  }
  let mut hash = DefaultHasher::new();
  key.hash(&mut hash);
  hash.finish() | 1
}

/// What a row says, as one number, whatever its colors, and 0 with no letter, since empty rows and bars are alike in all texts.
fn said(line: &[Cell]) -> u64 {
  let letters = line.iter().map(|cell| cell.glyph).filter(|sign| char::from_u32(*sign).is_some_and(char::is_alphanumeric));
  letters.fold(0, |all, sign| (all ^ u64::from(sign)).wrapping_mul(0x0100_0000_01b3).rotate_left(23))
}

impl Painter {
  pub(crate) fn dress(&mut self, theme: Tree<'_>) {
    self.theme.clear();
    let looks: Vec<_> = theme.table().iter().map(|(name, said)| ((*name).to_owned(), self.look(said.text()))).collect();
    self.theme.extend(looks);
    self.stood = self.theme.iter().filter_map(|(name, look)| Some((self.theme.get(name.strip_prefix("mark ")?)?.ink, look.ink))).collect();
    self.news.clear();
  }

  fn line(&self, y: usize) -> Vec<Cell> {
    let mut line = Vec::new();
    Page { cells: &self.base, ..self.page() }.line(y, &mut line);
    line
  }

  pub(crate) fn named(&self, on: u32) -> &str {
    usize::try_from(on).ok().and_then(|on| self.names.get_index(on)).map_or("", |name| name)
  }

  pub(crate) fn at(&self, x: usize, y: usize) -> u32 { self.stands_at(x, y).0 }

  fn stands_at(&self, x: usize, y: usize) -> (u32, f64, u32) {
    self.stands.get(y * self.room.wide + x).filter(|_| x < self.room.wide).copied().unwrap_or_default()
  }

  /// What a press here means, and for how long it stood here: where he had not seen this page yet, what stood before, if it is still there.
  pub(crate) fn met(&self, x: usize, y: usize) -> (String, f64) {
    let (on, since, before) = self.stands_at(x, y);
    let stood = now() - since;
    let moved = before != 0 && (since > self.seen || on == 0 && stood < AIMS) && self.base.iter().any(|cell| cell.on == before);
    (self.named(if moved { before } else { on }).to_owned(), stood)
  }

  /// Keep since when each name stands where it does, now that the rows of a frame are in their places.
  fn stand(&mut self) {
    let wide = self.room.wide;
    let mut names = vec![0; wide * self.room.high];
    for row in &self.rows {
      let (mut x, line) = (row.x, row.y * wide);
      for cell in self.base.get(row.from..row.to).unwrap_or_default() {
        let to = x + usize::from(cell.wide);
        names.get_mut(line + x..line + to.min(wide)).unwrap_or_default().fill(cell.on);
        x = to;
      }
    }
    if names.len() != self.stands.len() {
      self.stands.clear();
    }
    self.stands.resize(names.len(), (u32::MAX, 0.0, 0));
    for (had, on) in self.stands.iter_mut().zip(names).filter(|(had, on)| had.0 != *on) {
      *had = (on, self.time, had.0);
    }
  }

  /// The pointer came to this place, or left. True when that changed what lies over a row.
  pub(super) fn points(&mut self, at: Option<(usize, usize)>) -> bool { mem::replace(&mut self.point, at) != at && self.brings() }

  /// Lays over a row what it has for a pointer anywhere in it, with no step of the widgets: it comes at once, and no name in the row takes it away.
  fn brings(&mut self) -> bool {
    self.rows.truncate(self.bare.0);
    self.base.truncate(self.bare.1);
    let found = self.point.and_then(|(x, y)| {
      let line = self.line(y);
      let names: Vec<u32> = line.iter().flat_map(|cell| repeat_n(cell.on, cell.wide.into())).collect();
      let (before, behind) = names.split_at_checked(x)?;
      let runs = self.overs.iter().map(|(all, ends)| {
        let own = |on: &&u32| all.contains(on);
        (x - before.iter().rev().take_while(own).count(), x + behind.iter().take_while(own).count(), ends)
      });
      let (from, to, [first, last]) = runs.filter(|(_, to, _)| *to > x).max_by_key(|(from, to, _)| to - from)?;
      let ground = Style { paper: line.get(clip(&line, x).len()).map_or(0, |cell| cell.style.paper), ..Style::default() }; // that of a list which holds the row
      let on = |end: &[Cell]| end.iter().map(|cell| Cell { style: ground.with(cell.style), ..*cell }).collect::<Vec<_>>();
      Some(((y, from, to.saturating_sub(span(last)).max(from)), on(first), on(last)))
    });
    let place = found.map(|((y, from, to), first, last)| {
      self.lay((from, y), first);
      self.lay((to, y), last);
      (y, from, to)
    });
    self.stand();
    mem::replace(&mut self.brought, place) != place
  }

  fn id(&self, y: usize) -> Id {
    y.checked_sub(self.top).and_then(|at| self.feed.get(at)).map(|row| row.id).filter(|id| id.0 > 0).unwrap_or((0, y))
  }

  /// What a place of the screen is to a drag: on an empty row of the feed, the end of the last row above that has an item.
  fn spot(&self, y: usize, x: usize) -> (Id, usize) {
    let above = y.checked_sub(self.top).and_then(|at| self.feed.get(..=at)).unwrap_or_default();
    above.iter().map(|row| row.id).rfind(|id| id.0 > 0).map_or((self.id(y), x), |id| (id, if id == self.id(y) { x } else { self.across.end }))
  }

  pub(crate) fn marked(&self) -> bool { self.drag.is_some() }

  /// What is marked was copied at this moment, and lights up once.
  pub(crate) fn copied(&mut self, at: f64) {
    if let Some(drag) = &mut self.drag {
      drag.copied = Some(at);
    }
  }

  /// Begin to mark at this place, a row and how far it is from the left, or mark nothing.
  pub(crate) fn mark(&mut self, from: Option<(usize, usize)>) {
    self.drag = from.filter(|(_, x)| self.across.contains(x)).map(|(y, x)| Drag { from: self.spot(y, x), to: self.spot(y, x), at: Some((y, x)), rows: Vec::new(), copied: None });
    self.meet();
  }

  /// Mark up to this place, and say how the feed must move when that is at an edge of it.
  pub(crate) fn drag(&mut self, y: usize, x: usize) -> i32 {
    let Some(drag) = &mut self.drag else { return 0 };
    drag.at = Some((y, x));
    let feed = drag.from.0.0 > 0;
    self.meet();
    if feed { i32::from(y <= self.top) - i32::from(y + 1 >= self.top + self.feed.len()) } else { 0 }
  }

  /// The next thing under or over a place that takes a press. With no place it is the first of the screen or the last of the room.
  pub(crate) fn beside(&self, from: Option<(usize, usize)>, down: bool) -> Option<(usize, usize)> {
    let (x, y) = from.unwrap_or((0, if down { 0 } else { self.top + self.feed.len() }));
    let here = self.at(x, y);
    // each run of cells with one name, by its row and where it begins
    let wide = self.room.wide.max(1);
    let begins = |at: &usize| at.is_multiple_of(wide) || self.at((at - 1) % wide, at / wide) != self.at(at % wide, at / wide);
    let takes = |at: &usize| { let (on, name) = (self.at(at % wide, at / wide), self.named(self.at(at % wide, at / wide))); !(still(name) || on == here || name == "bar") };
    let (at, all) = (y * wide + x, self.stands.len());
    let found = if down { (at + 1..all).filter(begins).find(takes) } else { (0..at.min(all)).filter(begins).rfind(takes) };
    found.map(|at| (at % wide, at / wide))
  }

  /// How far down the feed a row of the screen stands: so many rows, of so many.
  pub(crate) fn along(&self, y: usize) -> Option<(usize, usize)> {
    let tall = self.feed.len().checked_sub(1 + self.end.clear).filter(|tall| *tall > 0)?;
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
      from = (y - (0..y).rev().take_while(goes).count(), self.across.start);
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

  /// Give a drag the rows that the frame shows now too.
  fn meet(&mut self) {
    let Some(mut drag) = self.drag.take() else { return };
    let feed = drag.from.0.0 > 0;
    let shown = if feed { self.top..self.top + self.feed.len() } else { 0..self.room.high };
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
    (if here == from.0 { from.1 } else { self.across.start })..self.across.end.min(if here == to.0 { to.1 + 1 } else { usize::MAX })
  }

  /// Each marked row: its text without what is beside it, what joins it to the next when both are one line, and where words and mark begin.
  pub(crate) fn picked(&self) -> Vec<(String, Option<&'static str>, usize, usize)> {
    self.drag.iter().flat_map(|drag| &drag.rows).filter_map(|(id, line)| {
      let marks = self.marks(*id);
      let (mut text, mut on, mut aside) = (String::new(), 0, false);
      let mut at = 0;
      for cell in line.iter().filter(|cell| meets(&mut at, cell, &marks)) {
        let beside = cell.style.marks & ASIDE != 0;
        aside |= beside && !(blank(cell) || matches!(cell.glyph, BAR | 48..58)); // a number alone stands beside an empty line of code
        let many = if cell.glyph == GAP { usize::from(cell.wide) } else { 1 };
        (0..many).for_each(|_| put(&self.clusters, &mut text, if beside { SPACE } else { cell.glyph }));
        on |= cell.style.marks;
      }
      let page = line.get(clip(line, self.across.start).len()..).unwrap_or_default();
      let lead = self.across.start + page.iter().take_while(|cell| blank(cell) || cell.style.marks & ASIDE != 0).map(|cell| usize::from(cell.wide)).sum::<usize>();
      let joined = if on & SPACED != 0 { Some(" ") } else { (on & ON != 0).then_some("") };
      (!(marks.is_empty() || aside && text.trim().is_empty())).then(|| (text.trim_end().to_owned(), joined, lead, marks.start))
    }).collect()
  }

  /// When it changed: how tall each item of the feed is, its rows hidden below, where each row of the input begins, the rows found and all.
  pub(crate) fn news(&mut self) -> Option<&str> {
    self.tells.take().and_then(|_| str::from_utf8(&self.news).ok())
  }

  fn look(&self, words: &str) -> Style {
    words.split(' ').fold(Style::default(), |all, one| all.with(self.theme.get(one).copied().unwrap_or_else(|| Style::word(one))))
  }

  /// Another session comes: what stood here is none of its rows, though it can have the same words.
  pub(super) fn leaves(&mut self) {
    self.end = End { below: self.end.below.max(0), ..End::default() };
    self.feed.clear();
  }

  /// Lays a tree out in a room. Where the end or what stands `above` came into sight, or the end left it, it gives a page only by `again`:
  /// the widgets hear of it first, so what they say of it is right.
  pub(crate) fn frame(&mut self, tree: Tree<'_>, room: Room, again: bool, arena: &Bump) -> serde_json::Result<Option<Page<'_>>> {
    let other = Room { cell: room.cell, ..self.room } != room;
    (self.room, self.across) = (room, 0..room.wide);
    self.top = 0;
    place(&mut self.names, "");
    if other {
      self.leaves();
      // The widgets forgot the heights of another size, so they hear them also when they are the same.
      self.news.clear();
    }
    mem::swap(&mut self.before, &mut self.feed);
    self.feed.clear();
    self.overs.clear();
    self.moved = 0;
    let was = mem::take(&mut self.end); // a page with no feed has no end, and no list to close
    let mut frame = Frame { painter: self, arena, laid: List::new_in(arena), was, seek: List::new_in(arena), hits: 0, rows: &[], bar: &[], floats: List::new_in(arena), left: 0 };
    let lines = frame.block(tree, room.wide, Some(room.high));
    let Frame { laid, hits, rows, bar, floats, .. } = frame;
    let End { below, falls, .. } = self.end;
    let [skip, empty] = [below, -below].map(|many| many.max(0).unsigned_abs());
    self.spare.clear();
    // The empty rows under an end that got shorter hold none of the list, and `skip` counts them, so the way up is longer by them.
    serde_json::to_writer(&mut self.spare, &("laid", laid.as_slice(), skip, rows, hits, self.feed.len().saturating_sub(empty), falls.is_some()))?;
    self.tells = falls.map(|_| self.time + FRAME).or_else(|| (self.spare != self.news).then_some(self.time + STILL));
    mem::swap(&mut self.spare, &mut self.news);
    if self.moved != 0 {
      self.over = 0;
    }
    self.place(&lines, bar, &floats);
    self.bare = (self.rows.len(), self.base.len());
    self.brings();
    self.meet();
    let rolls = (self.top..self.top + self.feed.len(), self.across.clone(), self.moved);
    let turns = (skip > 0) != (was.below > 0) || self.feed.iter().any(|row| row.id.0 != 0 && row.id.0 == self.above);
    Ok((again || !turns).then(|| Page { rolls, ..self.again() }))
  }

  fn place(&mut self, lines: &[Line<'_>], bar: &[Tree<'_>], floats: &[(usize, usize, Rows<'_>)]) {
    let (Room { wide, high, .. }, gap) = (self.room, empty());
    self.base.clear();
    self.rows.clear();
    for y in 0..high {
      let line = lines.get(y).map_or(&[][..], |line| clip(line, wide));
      self.lay((0, y), line.iter().copied().chain(repeat_n(gap, wide - span(line))));
    }
    if let [from, size, of] = bar && of.size() > size.size() {
      let (style, on, tall, of) = (self.look("line aside"), place(&mut self.names, "bar"), self.feed.len().saturating_sub(self.end.clear), of.size());
      let long = size.size().saturating_mul(tall).div_ceil(of).max(2);
      let from = (from.size().saturating_mul(tall) / of).min(tall.saturating_sub(long));
      for at in 0..tall {
        let glyph = if (from..from + long).contains(&at) { BAR } else { GAP };
        self.lay((self.across.end.saturating_sub(1), self.top + at), [Cell { glyph, style, on, ..gap }]);
      }
    }
    for (x, y, lines) in floats {
      let (x, y) = ((*x).min(wide.saturating_sub(widest(lines))), (*y).min(high.saturating_sub(lines.len())));
      for (y, line) in (y..high).zip(lines) {
        let (line, bare) = (clip(line, wide - x), |cell: &Cell| Cell { glyph: GAP, wide: gap.wide, ..*cell } == gap && blank(cell));
        let before = line.iter().take_while(|cell| bare(cell)).count();
        let end = line.iter().rposition(|cell| !bare(cell)).map_or(before, |last| last + 1);
        let (before, line) = (span(line.get(..before).unwrap_or_default()), line.get(before..end).unwrap_or_default());
        self.lay((x + before, y), line.iter().copied());
      }
    }
    let was = mem::take(&mut self.alive);
    let kind = |cell: &Cell| cell.style.marks & (GLOW | TURNS | SOLID);
    for (row, nth) in self.rows.iter().zip(1..) {
      let (mut x, mut from) = (row.x, row.from);
      for run in self.base.get(row.from..row.to).unwrap_or_default().chunk_by(|one, two| kind(one) == kind(two)) {
        let (asks, end, to) = (run.first().map_or(0, kind), x + span(run), from + run.len());
        // one that a float hides takes the light from none that is seen
        let hides = |one: &Row| one.y == row.y && one.x <= x && one.x + span(self.base.get(one.from..one.to).unwrap_or_default()) >= end;
        if asks != 0 && !self.rows.iter().skip(nth).any(hides) {
          let lit = self.base.get(from..to).unwrap_or_default().iter().map(|cell| (cell.glyph, 0.0)).collect();
          self.alive.push(Run { kind: asks, x: x..end, y: row.y, cells: from..to, left: 0.0, way: 1.0, lit });
        }
        (x, from) = (end, to);
      }
    }
    self.joins(&was);
  }

  /// Join all words that glow into one path, to and fro from the top down. The light stays in its word, or begins anew above the first.
  #[expect(clippy::cast_precision_loss, reason = "the cells of one screen stand far inside of the type")]
  fn joins(&mut self, was: &[Run]) {
    let Light { at, way, .. } = self.light;
    let held = was.iter().rfind(|old| old.glows() && old.left.min(old.left + old.way * old.x.len() as f64) <= at);
    if held.is_some() {
      self.light.at = -REACH;
    }
    let (mut end, mut last) = (0.0, None::<(Range<usize>, f64)>);
    for run in self.alive.iter_mut().filter(|run| run.glows()) {
      if let Some((x, way)) = last {
        let apart = run.x.start.saturating_sub(x.end).max(x.start.saturating_sub(run.x.end)) as f64;
        run.way = if apart > 0.0 { way } else { -way };
        end += 5.0 + apart.sqrt();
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
    // a terminal dims the ink alone, and half a row of a card has to stay as its ground
    self.base.extend(line.into_iter().map(|cell| if let HIGH | LOW = cell.glyph { Cell { style: Style { marks: cell.style.marks & !DIMMED, ..cell.style }, ..cell } } else { cell }));
    self.rows.push(Row { x, y, from, to: self.base.len() });
  }

  /// The cell of a sign, or none for one that shows nothing.
  fn cell(&mut self, sign: &str, style: Style) -> Option<Cell> {
    let (mut signs, wide) = (sign.chars(), u16::try_from(sign.width().min(2)).unwrap_or(2));
    let (glyph, wide) = match signs.next()? {
      _ if sign.ends_with('\n') => (NEWLINE, 0),
      '\t' => (GAP, 2),
      first if first.is_control() || wide == 0 => return None,
      first if signs.next().is_none() => (u32::from(first), wide),
      _ => (CLUSTERS + place(&mut self.clusters, sign), wide),
    };
    Some(Cell { glyph, style, on: 0, wide })
  }

  /// Whether something moves with no word of the widgets.
  pub(crate) fn lives(&self) -> bool {
    self.alive.iter().any(|run| run.kind != SOLID || self.solid.as_ref().is_some_and(Solid::moves)) || self.drag.as_ref().is_some_and(|drag| drag.copied.is_some())
  }

  /// Draw what moves by itself as it stands now: one light over all words that glow, since many draw the eye, and a swell over the page.
  #[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, clippy::cast_precision_loss, reason = "a time after 1970 and the cells of one row stand far inside of each type")]
  fn moves(&mut self, new: &mut [Cell]) {
    let (time, Light { at, path, way, drawn }) = (self.time, self.light);
    let way = if at <= 0.0 { 1.0 } else if at >= path { -1.0 } else { way };
    let speed = way * (1.0 - 0.84 * soft(at.min(path - at).abs() / 5.0));
    let past = (time - drawn).clamp(0.0, 0.1);
    let at = at + speed * SPEED * past;
    self.light = Light { at, path, way, drawn: time };
    let [light, dim, accent] = ["lit", "dim", "accent"].map(|name| self.look(name).ink);
    let light = mix(light, if accent == 0 { light } else { accent }, 0.28 - 0.28 * (self.time / 11.0 * TAU).cos(), SHADES);
    let turned = SPINNER.get((self.time * 8.0) as usize % SPINNER.len()).copied().unwrap_or(' ');
    let solid = self.solid.as_ref().zip(self.alive.iter().find(|run| run.kind == SOLID)).map(|(one, run)| {
      let first = new.get(run.cells.start).map_or(0, |cell| cell.glyph as usize);
      (one, one.now(time), (run.x.start.wrapping_sub(first % one.wide), run.y.wrapping_sub(first / one.wide)))
    });
    for run in &mut self.alive {
      if let Some((_, (solid, _), _)) = solid.as_ref().filter(|_| run.kind == SOLID) {
        for cell in new.get_mut(run.cells.clone()).unwrap_or_default() {
          (cell.glyph, cell.style.ink) = solid.get(cell.glyph as usize).copied().unwrap_or((GAP, 0));
        }
        continue;
      }
      let (glows, mut end) = (run.glows(), run.x.start as f64);
      for (cell, (_, bright)) in new.get_mut(run.cells.clone()).unwrap_or_default().iter_mut().zip(&mut run.lit) {
        let middle = end + f64::from(cell.wide) / 2.0;
        end += f64::from(cell.wide);
        if run.kind & TURNS != 0 && SPINNER.iter().any(|one| u32::from(*one) == cell.glyph) {
          cell.glyph = u32::from(turned);
        }
        if glows {
          let ink = if cell.style.ink == 0 { dim } else { cell.style.ink };
          let (far, place) = (run.left + run.way * (middle - run.x.start as f64) - at, middle);
          let faint = QUIET * (0.5 + 0.5 * ((time / ROUND / 2.0 - place / 24.0 - run.y as f64 / 12.0) * TAU).sin());
          *bright += (faint + (1.0 - faint) * lit(far, speed, (place, time)) - *bright).clamp(-CHANGE * past, CHANGE * past);
          cell.style.ink = mix(ink, light, *bright, SHADES);
        }
      }
    }
    let Some((solid, (_, falls), (left, top))) = solid else { return };
    for row in &self.rows {
      let (mut cells, mut x, mut before) = (new.get_mut(row.from..row.to).unwrap_or_default().iter_mut().peekable(), row.x.wrapping_sub(left), GAP);
      while let Some(cell) = cells.next() {
        let (sign, next, bare) = (cell.glyph, cells.peek().map_or(GAP, |cell| cell.glyph), |sign: u32| sign == GAP || sign >> 8 == 0x28);
        if cell.style.paper == 0 {
          solid.lights(&falls, (x, row.y.wrapping_sub(top)), cell, sign == GAP && bare(before) && bare(next));
        }
        (x, before) = (x.wrapping_add(cell.wide.into()), sign);
      }
    }
  }

  /// The last page with what the pointer or the time changed alone, with no step of the widgets.
  pub(crate) fn again(&mut self) -> Page<'_> {
    let (mut mark, over, accent) = (self.look("mark"), self.look("over"), self.look("accent").ink);
    let mut new = mem::take(&mut self.new);
    new.clone_from(&self.base);
    self.moves(&mut new);
    let name = self.named(self.over);
    // the ground of a card or a row rises whole, with the half rows of its edge, also below a word within it that is a thing of its own
    let rises = |on: u32| Some((on, self.theme.get(&format!("over {}", self.named(on).split(' ').next()?))?.paper));
    let around = || {
      let (x, y) = self.point?;
      let names: Vec<u32> = self.line(y).iter().flat_map(|cell| repeat_n(cell.on, cell.wide.into())).collect();
      let (before, behind) = names.split_at_checked(x)?;
      before.iter().rev().find_map(|on| rises(*on)).filter(|(on, _)| behind.contains(on))
    };
    let grounded = new.iter().any(|cell| cell.on == self.over && ![0, OPEN].contains(&cell.style.paper));
    let plate = rises(self.over).filter(|_| grounded);
    if let Some((on, paper)) = plate.or_else(around) {
      let (mut from, mut to, mut y) = (0, 0, None);
      for (n, row) in self.rows.iter().enumerate() {
        let Some(cells) = new.get_mut(row.from..row.to) else { continue };
        // the cells of `over` can bear the name of their row, which says nothing of how wide that is
        if let Some(first) = cells.iter().position(|cell| n < self.bare.0 && cell.on == on) {
          let last = cells.iter().rposition(|cell| cell.on == on).unwrap_or(first);
          (from, to, y) = (row.x + span(cells.get(..first).unwrap_or_default()), row.x + span(cells.get(..=last).unwrap_or_default()), (self.brought.map(|(at, ..)| at) == Some(row.y)).then_some(row.y).or(y));
        } else if n < self.bare.0 || y != Some(row.y) {
          continue; // what lies over the row for the pointer has names of its own, and a float none of it
        }
        let mut at = row.x;
        for cell in cells {
          let inside = (from..to).contains(&at);
          at += usize::from(cell.wide);
          match cell.glyph {
            HIGH | LOW if inside => cell.style.ink = paper,
            _ if inside && ![0, OPEN].contains(&cell.style.paper) => cell.style.paper = paper,
            _ => {}
          }
        }
      }
    }
    if plate.is_none() && !still(name) {
      for cell in new.iter_mut().filter(|cell| cell.on == self.over && cell.style.marks & SOLID == 0) {
        cell.style = match cell.glyph {
          BAR if name == "bar" => Style { ink: accent, ..cell.style },
          MARK => Style { ink: accent, ..cell.style.with(over) },
          // the ink of a cell of an image is the number of that image
          sign if sign >= CLUSTERS || SIGNS.contains(&sign) => Style { ink: cell.style.ink, ..cell.style.with(over) },
          _ => cell.style.with(over),
        };
      }
    }
    if let Some(drag) = &mut self.drag {
      let left = drag.copied.map_or(0.0, |at| 1.0 - (self.time - at) / FLASH);
      if left <= 0.0 {
        drag.copied = None;
      } else if ![0, OPEN].contains(&mark.paper) && accent > 0 {
        // a theme that names `glow` lets nothing move
        mark.paper = mix(mark.paper, accent, if self.theme.contains_key("glow") { 0.5 } else { 0.5 * soft(1.0 - left) }, SHADES * 2.0);
      }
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

  pub(crate) fn page(&self) -> Page<'_> {
    Page { cells: &self.new, rows: &self.rows, wide: self.room.wide, high: self.room.high, rolls: (0..0, 0..0, 0), signs: &self.clusters, names: &self.names }
  }
}

impl<'a> Frame<'_, 'a> {
  fn list<T>(&self) -> List<'a, T> { List::new_in(self.arena) }

  fn all<T>(&self, items: impl IntoIterator<Item = T>) -> List<'a, T> {
    List::from_iter_in(items, self.arena)
  }

  fn blanks(&self, wide: usize) -> Line<'a> {
    self.all(repeat_n(empty(), wide))
  }

  /// Put cells before each row, and after it once it is as wide as the others may be.
  fn beside(lines: &mut Rows<'a>, (before, after): (&Line<'a>, &[Cell]), inner: usize) {
    for line in lines.iter_mut().filter(|_| !(before.is_empty() && after.is_empty())) {
      if !after.is_empty() {
        pad(line, inner);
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

  fn cells(&mut self, pieces: Tree<'a>) -> Line<'a> {
    let mut line = self.list();
    for piece in pieces.list() {
      let style = self.painter.look(piece.at(1).text());
      let (part, on) = (self.spelled(piece.at(0).text(), style), place(&mut self.painter.names, piece.at(2).text()));
      line.extend(part.into_iter().map(|cell| Cell { on, ..cell }));
    }
    line
  }

  /// Give each address that a text spells the name of a link, so a press opens it and no cut parts it.
  fn finds_links(&mut self, cells: &mut [Cell]) {
    let ends = |one: &Cell| one.on != 0 || one.glyph == GAP || char::from_u32(one.glyph).is_none_or(|sign| sign.is_whitespace() || "\"'`<>|\\^".contains(sign));
    let spells = |word: &&mut [Cell]| !word.iter().any(ends) && word.windows(3).any(|it| it.iter().map(|cell| cell.glyph).eq([58, 47, 47]));
    for word in cells.chunk_by_mut(|one, next| ends(one) == ends(next)).filter(spells) {
      let said: String = word.iter().filter_map(|cell| char::from_u32(cell.glyph)).collect();
      let (before, rest) = said.split_at(said.find("https://").or_else(|| said.find("http://")).unwrap_or(said.len()));
      // a bracket that opened within it belongs to it, and the dot behind it to the sentence
      let mut deep = 0;
      let mut whole = rest.split(|sign| {
        deep += i32::from("([".contains(sign)) - i32::from(")]".contains(sign));
        deep < 0
      });
      let url = whole.next().unwrap_or_default().trim_end_matches(['.', ',', ';', ':', '!', '?', '*', '_']);
      // one that goes on in `{name}`, or that somebody cut before, leads nowhere
      if !url.ends_with("//") && !rest.contains(['…', '{']) {
        let on = place(&mut self.painter.names, text!(self.arena, "link {url}"));
        word.iter_mut().skip(before.chars().count()).take(url.chars().count()).for_each(|cell| cell.on = on);
      }
    }
  }

  /// The rows of a widget. A widget that takes the rest gives exactly `high` rows when that is known.
  fn block(&mut self, node: Tree<'a>, wide: usize, high: Option<usize>) -> Rows<'a> {
    let (tag, opts) = (node.at(0).text(), node.at(1));
    let mut before = self.blanks(opts.get("left").size().min(wide / 2));
    before.extend(self.cells(opts.get("before")));
    let after = self.cells(opts.get("after"));
    let inner = wide.saturating_sub(span(&before) + span(&after) + opts.get("inset").size()).max(1);
    if tag == "f" && high.is_some() {
      self.painter.across = self.left..self.left + wide;
    }
    let mut lines = match tag {
      "t" => self.text(node, opts, inner),
      "c" => self.column(node.at(2).list(), inner, high),
      "r" => self.row(node.at(2).list(), inner, high),
      "b" => self.block(node.at(2), inner, None),
      "f" => self.feed(node, inner, high),
      "e" => self.edit(node, opts, inner),
      "s" => {
        let solid = Solid::shown(self.painter.solid.take(), node, |word| self.painter.look(word).ink);
        let (wide, high, style) = (solid.wide, solid.high, Style { marks: SOLID | ASIDE, ..Style::default() });
        self.painter.solid = Some(solid);
        self.all((0..high).map(|y| self.all((0..wide).map(|x| Cell { glyph: u32::try_from(y * wide + x).unwrap_or(0), style, ..empty() }))))
      }
      "o" => {
        let lines = self.block(node.at(2), opts.get("w").size().clamp(1, inner), None);
        self.floats.push((opts.get("x").size(), opts.get("y").size(), lines));
        self.list()
      }
      other => {
        let line = self.said(if other == DEEP { DEEP } else { text!(self.arena, "no widget has the kind {other:?}") }, "bad");
        self.all([line])
      }
    };
    let (most, named, whole) = (opts.get("most").size(), opts.get("named").text(), lines.len());
    if most > 0 && tag != "e" {
      lines = self.fit(lines, most, opts.get("from").size(), opts.get("tail").yes());
    }
    if !named.is_empty() {
      self.laid.extend([(named, whole), (text!(self.arena, "{named} high"), lines.len())]); // what it has, and what is seen
    }
    Self::beside(&mut lines, (&before, &after), inner);
    let framed = !before.is_empty();
    let (fill, on, stands) = (self.painter.look(opts.get("fill").text()), place(&mut self.painter.names, opts.get("on").text()), opts.get("fill").text().starts_with("mark"));
    if fill != Style::default() {
      lines.iter_mut().for_each(|line| pad(line, wide));
    }
    let mut ends = [0, 1].map(|at| self.cells(opts.get("over").at(at)));
    let (rows, margin) = (lines.len(), |cell: &Cell| framed && cell.style.paper == OPEN && cell.style.marks & ASIDE != 0 && blank(cell));
    for (n, line) in lines.iter_mut().chain(&mut ends).enumerate().filter(|_| fill != Style::default() || on > 0) {
      for cell in line {
        // the paper beside a plate belongs to what holds the plate
        (cell.style, cell.on) = (fill.with(cell.style), if cell.on == 0 && (n >= rows || !margin(cell)) { on } else { cell.on });
        if stands && let Some(ink) = self.painter.stood.get(&cell.style.ink) {
          cell.style.ink = *ink;
        }
      }
    }
    if ends.iter().any(|end| !end.is_empty()) {
      let mut all: Vec<_> = lines.iter().chain(&ends).flatten().map(|cell| cell.on).filter(|on| *on > 0).collect();
      all.dedup();
      self.painter.overs.push((all, ends.map(|end| end.to_vec())));
    }
    lines
  }

  /// At most so many rows, one of which says how many are hidden, and above them. Empty ones, as the air of a box, go with no word.
  fn fit(&mut self, mut lines: Rows<'a>, most: usize, from: usize, tail: bool) -> Rows<'a> {
    let most = most.max(1);
    if lines.len() <= most {
      return lines;
    }
    let above = from.min(lines.len() + 1 - most);
    lines.drain(..above);
    if tail {
      lines.reverse();
    }
    let hidden = |from| lines.iter().skip(from).filter(|row| row.iter().any(|cell| !blank(cell) && cell.style.marks & ASIDE == 0)).count();
    if above == 0 && hidden(most) == 0 {
      lines.truncate(most);
    } else {
      let hidden = hidden(most - 1);
      let mut told = self.all(lines.iter().find(|row| !row.iter().all(blank)).into_iter().flatten().copied().take_while(|cell| blank(cell) || cell.glyph == u32::from('›')).map(|cell| Cell { glyph: GAP, style: Style::default(), on: 0, ..cell }));
      let (sign, many) = if hidden == 0 { ('↑', above) } else { ('…', hidden) };
      let both = if many == above || above == 0 { "" } else { text!(self.arena, "   ↑ {above}") };
      told.extend(self.said(text!(self.arena, "{sign} {many} more row{}{both}", if many == 1 { "" } else { "s" }), "faint"));
      lines.truncate(most - 1);
      lines.push(told);
    }
    if tail {
      lines.reverse();
    }
    lines
  }

  fn text(&mut self, node: Tree<'a>, opts: Tree<'a>, wide: usize) -> Rows<'a> {
    let (mut lead, mut right, mut body) = (self.cells(opts.get("lead")), self.cells(opts.get("right")), self.cells(node.at(2)));
    let small = |cell: &Cell| char::from_u32(cell.glyph).filter(|_| !blank(cell)).and_then(|one| one.to_lowercase().next()).unwrap_or(' ');
    for cells in [&mut lead, &mut body, &mut right].into_iter().filter(|_| !self.seek.is_empty()) {
      let mark = self.painter.look("mark");
      for at in 0..cells.len() {
        if let Some(part) = cells.get_mut(at..at + self.seek.len()).filter(|part| part.iter().map(small).eq(self.seek.iter().copied())) {
          part.iter_mut().zip(once(FIRST).chain(repeat(0))).for_each(|(cell, first)| cell.style = cell.style.with(Style { marks: mark.marks | SOUGHT | first, ..mark }));
        }
      }
    }
    self.finds_links(&mut body);
    let rest = self.cells(opts.get("rest")).first().copied();
    let indent = span(&lead);
    let inner = wide.saturating_sub(indent).max(2);
    self.cut(&mut right, (wide * 2 / 3).max(wide.saturating_sub(indent + span(&body))));
    let apart = usize::from(!right.first().is_some_and(blank));
    let first = if right.is_empty() { inner } else { inner.min(wide.saturating_sub(indent + span(&right) + apart)).max(2) };
    let code = opts.get("role").text() == "code";
    let ends = |at, late| body.get(at).is_some_and(|cell: &Cell| blank(cell) && (late || !code) || late && code && matches!(char::from_u32(cell.glyph), Some(',' | '(' | '.')));
    let (cut, mut line, mut more, mut most) = (opts.get("cut").yes(), &body[..], self.list(), usize::MAX);
    if cut {
      line = line.split(|cell| cell.glyph == NEWLINE).next().unwrap_or_default();
      if span(line) > first {
        // blanks at its end say nothing, so they are no words to cut
        line = line.get(..line.iter().rposition(|cell| !blank(cell)).map_or(0, |last| last + 1)).unwrap_or_default();
      }
    }
    let mut found = breaks(self.arena, line, (first, inner), (false, ends));
    if cut && found.len() > 1 {
      // of code and output the hidden signs are counted, since 3 and 3,000 look alike
      let counts = code && first > 24;
      more = self.said(if counts { text!(self.arena, "…+{}", line.len()) } else { "…" }, "faint aside");
      let end = clip(line, first.saturating_sub(span(&more))).len();
      let on = line.get(..end).and_then(<[Cell]>::last).map_or(0, |cell| cell.on);
      let to = end + line.iter().skip(end).take_while(|cell| cell.on == on).count();
      let begins = line.iter().take(end).rposition(|cell| cell.on != on).map_or(0, |at| at + 1);
      let spelled = |url: &&str| to > end && url.chars().map(u32::from).eq(line.iter().take(to).skip(begins).map(|cell| cell.glyph));
      let start = self.painter.named(on).strip_prefix("link ").filter(spelled).map_or(end, |_| begins);
      // a part of an address opens another page, so it stands whole in code or alone, and any other row leaves it out
      if start < end && (code || start == 0) {
        more.clear();
        most = found.iter().position(|row| row.end >= to).map_or(1, |at| at + 2);
      } else {
        found = self.all(once(0..start));
        if counts {
          more = self.said(text!(self.arena, "…+{}", line.len() - start), "faint aside");
        } else {
          more.iter_mut().for_each(|cell| cell.style = line.get(..start).and_then(<[Cell]>::last).map_or_default(|cell| cell.style));
        }
      }
    }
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
          row.iter_mut().rev().take(part.len()).take_while(|cell| blank(cell)).for_each(|cell| cell.style.paper = 0);
        }
      }
      if at == 0 && (rest.is_some() || !right.is_empty()) {
        let gap = wide.saturating_sub(span(&row) + span(&right));
        row.extend(repeat_n(rest.unwrap_or(empty()), gap));
        row.extend_from_slice(&right);
      }
      rows.push(row);
    }
    self.fit(rows, most, 0, false)
  }

  /// Widgets in a column. A feed and each that grows share what the others leave. The tallest gives first, never the one with the caret.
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
      let free = nodes.iter().zip(&mut made).filter(|(_, lines)| lines.len() > 1 && !lines.iter().flatten().any(|cell| cell.style.marks & CARET != 0));
      let Some((node, tallest)) = free.max_by_key(|(_, lines)| lines.len()) else { break };
      let lines = mem::replace(tallest, self.list());
      let most = lines.len().saturating_sub(over).max(1);
      self.laid.push((text!(self.arena, "{} high", node.at(1).get("named").text()), most));
      *tallest = self.fit(lines, most, node.at(1).get("from").size(), false);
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
    for (n, (at, lines)) in lifted.into_iter().filter(|(_, lines)| !lines.is_empty()).enumerate() {
      self.floats.insert(n, (self.left, above(&made, at).saturating_sub(lines.len()), lines)); // under a menu on it
    }
    self.all(made.into_iter().flatten())
  }

  /// Widgets side by side. When those with a width of their own do not fit, the widest gives first, so the rows of a table stay in line.
  fn row(&mut self, nodes: &'a [Tree<'a>], wide: usize, high: Option<usize>) -> Rows<'a> {
    let grows = |node: &Tree<'a>| node.at(1).get("grow").yes();
    let mut widths = self.all(nodes.iter().map(|node| if node.at(0).text() == "o" { 0 } else { node.at(1).get("w").size() }));
    while widths.iter().sum::<usize>() > wide.max(4 * nodes.len()) {
      let Some(widest) = widths.iter_mut().max() else { break };
      *widest -= 1;
    }
    let (mut rest, mut made) = (wide, self.list());
    for (node, fixed) in nodes.iter().zip(widths) {
      if grows(node) {
        made.push((0, self.list()));
        continue;
      }
      let mut lines = self.block(*node, if fixed > 0 { fixed.min(rest) } else { rest }.max(1), high);
      if fixed > 0 {
        // the next row of a cell is no next row of its line
        lines.iter_mut().flatten().for_each(|cell| cell.style.marks &= !(ON | SPACED));
      }
      let used = if fixed > 0 { fixed } else { widest(&lines) }.min(rest);
      rest -= used;
      made.push((used, lines));
    }
    let many = nodes.iter().filter(|node| grows(node)).count().max(1);
    let left = self.left;
    for (node, part) in nodes.iter().zip(&mut made) {
      if grows(node) {
        *part = (rest / many, self.block(*node, (rest / many).max(1), high));
      }
      self.left += part.0;
    }
    self.left = left;
    let high = made.iter().map(|(_, lines)| lines.len()).max().unwrap_or(0);
    self.all((0..high).map(|at| {
      let (mut line, mut end) = (self.list(), 0);
      for (used, lines) in &made {
        line.extend_from_slice(lines.get(at).map_or(&[], |part| clip(part, *used)));
        end += used;
        pad(&mut line, end);
      }
      line
    }))
  }

  /// The end of a list of named widgets, without the rows that `skip` hides, and one more screen above for the next scroll. Rows move by
  /// the wheel or for what a person seeks. An end that gets shorter leaves empty ones, over which the page closes at once, by the clock, and in
  /// one step where it is `calm`. It gives way to `clear`, a widget over it. `first` begins at that
  /// widget, or at the end where all from there on fits, `into` so far into it, as a row and how many it had: a page left at another size.
  /// What is `far` stands below the screen and is only measured. `top` hides so many rows from the first.
  fn feed(&mut self, node: Tree<'a>, wide: usize, high: Option<usize>) -> Rows<'a> {
    let opts = node.at(1);
    let (skip, high) = (opts.get("skip").size(), high.unwrap_or(usize::MAX / 4));
    let (hit, to) = (opts.get("hit"), opts.get("to").yes());
    let top = if let top @ Tree::Number(_) = opts.get("top") { Some(top.size().cast_signed()) } else { None };
    self.painter.above = item(opts.get("above").text());
    self.seek = self.all(opts.get("seek").text().chars().flat_map(char::to_lowercase));
    for one in opts.get("far").list() {
      let lines = self.block(one.at(1), wide, None);
      self.laid.push((one.at(0).text(), lines.len()));
    }
    let clear = self.block(opts.get("clear"), wide, None).len().saturating_sub(1).cast_signed();
    let (first, into) = (Some(opts.get("first").text()).filter(|key| !key.is_empty()), opts.get("into"));
    let (mut parts, mut tall, mut met) = (self.list(), 0, false);
    // What he reads is laid out too, however tall what came below it is.
    let before = &self.painter.before;
    let reads = node.at(2).list().iter().position(|one| before.iter().any(|row| row.id.0 != 0 && row.id.0 == item(one.at(0).text()))).filter(|_| opts.get("stay").yes() && opts.get("still").yes());
    for (n, one) in node.at(2).list().iter().enumerate().rev() {
      let (key, lines) = (one.at(0).text(), self.block(one.at(1), wide, None));
      self.laid.push((key, lines.len()));
      let shown = top.is_some() || tall <= high + skip || reads.is_some_and(|at| n >= at) || (to || first.is_some()) && !met;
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
      self.painter.feed.extend(part.iter().enumerate().map(|(at, line)| Shown { id: (item, at), says: if item == 0 { 0 } else { said(line) } }));
      lines.extend(part);
    }
    let high = high.min(lines.len().max(if high < usize::MAX / 4 { high } else { 0 }));
    let held = Some(opts.get("hold").text()).filter(|key| !key.is_empty()).map(item);
    // What he reads from its beginning, where that is above the screen of the end.
    let begins = first.and_then(|key| {
      let own = || self.painter.feed.iter().enumerate().filter(move |(_, row)| row.id.0 == item(key)).map(|(at, _)| at);
      own().nth(into.at(0).size() * own().count() / into.at(1).size().max(1))
    }).map(usize::cast_signed);
    let sought = self.sought(&mut lines, hit).filter(|_| to).map(usize::cast_signed);
    let mut votes = self.list();
    votes.resize(lines.len() + self.painter.before.len() + 1, 0_usize);
    let Painter { feed, before, end, moved, time, .. } = &mut *self.painter;
    let (rest, falls) = ((-self.was.below).max(0), self.was.falls);
    // All that follows counts the rows below the screen. Under zero it is how many are empty, and `most` shows the first row at the top.
    let [most, hidden, rows] = [lines.len().cast_signed() - high.cast_signed(), skip.cast_signed(), high.cast_signed()];
    // Where the first row of the frame before that is still here and that this fits stays in its place.
    let stays = |fits: &dyn Fn(&Shown) -> bool| before.iter().zip(0..).filter(|(row, _)| fits(row)).find_map(|(row, y)| Some(most - feed.iter().position(|one| one.id == row.id)?.cast_signed() + y));
    // Where the end stands when a row keeps its place, for each that says what one of before says, and whether it is that very one.
    let pairs = || before.iter().zip(0..).filter(|(row, _)| row.says != 0).flat_map(|(row, y)| feed.iter().zip(0..).filter(|(one, _)| one.says == row.says).map(move |(one, at)| (most - at + y, one.id == row.id)));
    // As many rows as can keep their place do, by their words: an item can grow in its middle.
    let (nth, mut least) = (|place: isize| (place - most + lines.len().cast_signed()).unsigned_abs(), 0);
    for (place, same) in pairs() {
      votes.get_mut(nth(place)).into_iter().for_each(|many| *many += 1);
      least = if same { place.min(least) } else { least };
    }
    let best = votes.iter().max();
    let any = pairs().map(|(place, _)| place).find(|place| votes.get(nth(*place)) == best).or_else(|| stays(&|row| row.id.0 != 0));
    // Another page has none of the empty rows that stood under the one before.
    let free = any.map_or(0, |_| rest);
    // By the clock, fast at first: a page that comes late stands where it would have stood.
    #[expect(clippy::cast_possible_truncation, clippy::cast_precision_loss, reason = "a count of rows")]
    let closes = |(since, many): (f64, isize)| (many as f64 * (1.0 - (*time - since) / CLOSES).clamp(0.0, 1.0).powi(2)) as isize;
    // A turn up holds what he reads, so the empty rows below it stay until words fill them.
    let up = opts.get("up").yes();
    let empty = if opts.get("calm").yes() { 0 } else if up { rest } else { falls.map_or(rows / 3, closes) };
    let below = if let Some(top) = top {
      (most - top).max(0)
    } else if let Some(row) = begins.filter(|row| most > *row || skip > 0) {
      (most - row).max(0)
    } else if let Some(row) = sought {
      any.filter(|below| (most - below..most - below + rows).contains(&row)).unwrap_or((most - row + rows / 2).max(0))
    } else if let Some(held) = held {
      // What he opened is seen whole, or from its first row on when it is taller than the screen.
      let place = |row: &Shown| row.id.0 == held;
      let whole = feed.iter().rev().position(place).unwrap_or(0).cast_signed().max(most - feed.iter().position(place).unwrap_or(0).cast_signed());
      stays(&place).map_or(hidden, |below| below.min(whole))
    } else if skip == 0 && !opts.get("stay").yes() {
      // No row that stood comes down, whatever grows or shrinks between them.
      any.unwrap_or(0).min(least).clamp(-empty, 0).min(-clear)
    } else if opts.get("still").yes() {
      any.unwrap_or(hidden).max(-free.min(empty.max(clear)))
    } else {
      hidden - free
    }.min(most);
    *moved = any.map_or(0, |place| below - place);
    let rest = if below == most { 0 } else { (-below).max(0) }; // all of it is there, so no empty row is too many
    *end = End { below: below.max(-rest), falls: (rest > clear.max(0) && !up).then(|| falls.unwrap_or((*time, rest))), clear: clear.unsigned_abs() };
    self.bar = if most > 0 || skip > 0 { opts.get("bar").list() } else { &[] };
    let seen = (most - below).unsigned_abs().min(lines.len())..lines.len() - below.max(0).unsigned_abs();
    lines.truncate(seen.end);
    lines.drain(..seen.start);
    lines.resize(high, List::new_in(self.arena));
    feed.truncate(seen.end);
    feed.drain(..seen.start);
    feed.resize(high, Shown::default());
    lines
  }

  /// Light each place in an item where the text that he seeks stands, the so many-th from its end more, and give the row where that begins.
  fn sought(&mut self, lines: &mut [Line<'a>], hit: Tree<'a>) -> Option<usize> {
    let (own, found) = (item(hit.at(0).text()), self.painter.look("found"));
    let rows = lines.iter_mut().zip(&self.painter.feed).enumerate().filter(|(_, (_, one))| one.id.0 == own);
    let cells = self.all(rows.flat_map(|(y, (row, _))| row.iter_mut().filter(|one| one.style.marks & SOUGHT > 0).map(move |one| (y, one))));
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
    let (inner, most) = (wide.saturating_sub(edge).max(2), opts.get("most").size().max(1));
    let (mut cells, mut places, mut at) = (self.list(), self.list(), 0);
    let gap = empty();
    let inks = opts.get("inks").list();
    let ink = |at: usize| inks.iter().find(|one| (one.at(0).size()..one.at(1).size()).contains(&at));
    let picked = if let from @ Tree::Number(_) = opts.get("from") { from.size().min(caret)..from.size().max(caret) } else { 0..0 };
    // code has its inks piece by piece, each with how many characters it has, and is a text to write in as any other
    let (mut code, mut until, mut style) = (opts.get("code").list().iter(), 0, Style::default());
    for sign in value.graphemes(true) {
      let many = sign.chars().count();
      let here = (at..at + many).contains(&caret);
      while at >= until && let Some(piece) = code.next() {
        (until, style) = (until + piece.at(0).size(), self.painter.look(piece.at(1).text()));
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
      let mut hint = self.said(if value.is_empty() { opts.get("hint").text() } else { "" }, "faint");
      if most == 1 && span(&hint) > inner { hint.clear(); }  // whole or not at all
      cells.extend(if hint.is_empty() { bumpalo::vec![in self.arena; gap] } else { hint });
      if caret == at && let Some(cell) = cells.get_mut(places.len()) {
        cell.style.marks |= CARET;
      }
      places.push(at);
    }
    let rows = breaks(self.arena, &cells, (inner, inner), (true, |at, _| cells.get(at).is_some_and(blank)));
    self.rows = self.all(rows.iter().map(|row| places.get(row.start).copied().unwrap_or(at))).into_bump_slice();
    let stands = cells.iter().position(|cell| cell.style.marks & CARET != 0).and_then(|at| rows.iter().position(|row| row.contains(&at))).unwrap_or(rows.len().saturating_sub(1));
    let top = (stands + 1).saturating_sub(most);
    let mut lines = self.list();
    for (at_row, row) in rows.iter().enumerate().skip(top).take(most) {
      let mut line = if at_row == 0 { lead.clone() } else { self.blanks(edge) };
      let before = line.len();
      line.extend(cells.get(row.clone()).unwrap_or_default().iter().filter(|cell| cell.glyph != NEWLINE).copied());
      self.rest(&mut line, if at_row + 1 == rows.len() && !value.is_empty() { opts.get("rest").text() } else { "" }, wide);
      pad(&mut line, wide);
      // a press sets the caret where it falls, and past the end of a row at that end
      for (x, cell) in line.iter_mut().enumerate() {
        let to = places.get((row.start + x.saturating_sub(before)).min(row.end)).copied().unwrap_or(at);
        cell.on = place(&mut self.painter.names, text!(self.arena, "caret {}{}", ink(to).map_or(to, |one| one.at(0).size()), opts.get("of").text()));
      }
      lines.push(line);
    }
    self.beyond(&mut lines, (top, rows.len().saturating_sub(top + most)), wide);
    lines
  }

  /// What could follow a text, from the caret on, in free room alone, so it moves nothing.
  fn rest(&mut self, line: &mut Line<'a>, rest: &str, wide: usize) {
    let mut told = self.said(rest.split('\n').next().unwrap_or_default(), "faint aside");
    let room = (wide + 1).saturating_sub(span(line));
    self.cut(&mut told, room);
    if let Some(first) = told.first_mut().filter(|_| room > 1) {
      first.style.marks |= CARET;
      line.pop();
      line.extend(told);
    }
  }

  fn cut(&mut self, line: &mut Line<'a>, room: usize) {
    if span(line) > room {
      line.truncate(clip(line, room.saturating_sub(1)).len());
      line.extend(self.said("…", "faint aside"));
    }
  }

  /// Say at the ends of a text how many of its rows stand above and below what is seen.
  fn beyond(&mut self, lines: &mut [Line<'a>], (above, below): (usize, usize), wide: usize) {
    for (hidden, sign, line) in [(above, "↑", 0), (below, "↓", lines.len().saturating_sub(1))] {
      if hidden > 0 && let Some(line) = lines.get_mut(line) {
        let told = self.said(text!(self.arena, " {sign} {hidden}"), "dim");
        let room = wide.saturating_sub(span(&told));
        line.truncate(clip(line, room).len());
        pad(line, room);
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

  fn columns(wide: usize, high: usize) -> Room { Room { wide, high, cell: None } }

  fn framed(painter: &mut Painter, tree: &Value, wide: usize, high: usize) {
    let bump = Bump::new();
    painter.frame(Tree::of(&tree.to_string(), &bump).unwrap(), columns(wide, high), true, &bump).unwrap();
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
  fn what_is_cut_says_so() {
    assert_eq!(drawn(&json!(["t", {"cut": true, "right": [["12 of 40", ""]]}, [["words", ""]]]), 10, 1).1, ["wo… 12 of…"]);
    assert_eq!(drawn(&json!(["t", {"most": 2}, [["› one\n  two\n  three", ""]]]), 20, 2).1, ["› one", "  … 2 more rows"]);
  }

  /// The page of a sign-in was cut, and a tap on it opened an address that does not exist.
  #[test]
  fn an_address_stands_whole_or_not_at_all_and_each_of_its_cells_names_it() {
    let row = |role: &str, said: &str, wide| {
      let (painter, rows) = drawn(&json!(["t", {"cut": true, "role": role}, [[said, ""]]]), wide, 4);
      let named = painter.base.iter().map(|cell| painter.named(cell.on)).find(|name| !name.is_empty()).unwrap_or_default().to_owned();
      (rows.join("|").trim_end_matches('|').to_owned(), named)
    };
    let page = "Open https://a.b/c?d=(e)&f=0123456789\tnow, or never at all, as a page that he left";
    assert_eq!(row("code", page, 26), ("Open https://a.b/c?d=(|e)&f=0123456789 now, or|… 2 more rows".to_owned(), "link https://a.b/c?d=(e)&f=0123456789".to_owned()));
    assert_eq!(row("code", page, 18).0, "Open https://a.|b/c?d=(e)&f=012345|6789 now, or|… 2 more rows");
    assert_eq!(row("", page, 26).0, "Open …");
    assert_eq!(row("", "(https://a.b/c).", 26).1, "link https://a.b/c");
    assert_eq!(row("", "https://a.b/cdefgh", 12).0, "https://a.b/|cdefgh");
    assert_eq!(drawn(&json!(["t", {"cut": true}, [["a label", "", "link https://x"]]]), 5, 1).1, ["a la…"]);
    let (painter, _) = drawn(&json!(["t", {}, [["https://a.b", "", "open 1"], [" ", ""]]]), 26, 1);
    assert_eq!(painter.base.iter().map(|cell| painter.named(cell.on)).collect::<String>(), "open 1".repeat(11));
    assert_eq!(["https://a.b/{x}", "https://a.b/c…", "https://", "ftp://a.b"].map(|said| row("", said, 26).1), [""; 4]);
  }

  /// The way to begin a session went as the pointer came onto it, and then flickered.
  #[test]
  fn what_a_row_has_over_it_stands_while_the_pointer_is_on_any_cell_of_it() {
    let row = json!(["t", {"on": "project p", "right": [["  2 working", "", "near k"]], "over": [[["▾ ", ""]], [["  New session", "", "begins p"]]]}, [["shop", ""]]]);
    let (mut painter, _) = drawn(&row, 30, 2);
    for x in 0..30 {
      assert_eq!(painter.points(Some((x, 0))), x == 0, "at {x}");
      assert_eq!([0, 16, 17, 29].map(|x| painter.named(painter.at(x, 0))), ["project p", "project p", "begins p", "begins p"], "at {x}");
    }
    assert!(painter.points(Some((3, 1))));
    assert_eq!(painter.named(painter.at(29, 0)), "near k");
    let (mut painter, _) = drawn(&json!(["c", {"fill": "on:#222222"}, [row]]), 30, 2);
    assert!(painter.points(Some((3, 0))));
    let papers: Vec<_> = painter.line(0).iter().map(|cell| cell.style.paper).collect();
    assert!(papers.iter().all(|paper| *paper != 0 && *paper == papers[10]), "in a list it stood on the ground of the page: {papers:?}");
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
  fn code_that_a_person_writes_has_its_inks_and_breaks_as_words_do_and_a_chip_has_one_name() {
    let (painter, rows) = drawn(&json!(["e", {"most": 2, "inks": [[3, 5, ""]], "code": [[3, "#ff0000"], [3, ""], [5, "#ff0000"], [0, ""]]}, "def é 12 45!", 12]), 7, 2);
    assert_eq!(rows, ["def é", "12 45!"]);
    assert_eq!(painter.base.iter().map(|cell| if cell.style.ink == 0 { '.' } else { 'x' }).collect::<String>(), "xxx....xxxxx..");
    let row = painter.line(0);
    assert!(row[2].on != row[3].on && row[3].on == row[4].on && row[4].on != row[5].on);
  }

  #[test]
  fn a_hint_in_one_row_stands_whole_or_not_at_all() {
    let hinted = |wide| drawn(&json!(["e", {"hint": "type to find", "lead": [["  ", ""]]}, "", 0]), wide, 1).1;
    assert_eq!([hinted(14), hinted(13)], [["  type to find"], [""]]);
  }

  /// Each word had a light of its own, and one that came or went made another one flash.
  #[test]
  fn all_words_that_glow_share_one_light_that_stays_while_they_come_and_go() {
    let words = [(2, "payments"), (2, "searches"), (2, ""), (5, "running")];
    let pages = [&words[..], &[&[(2, "")][..], &words].concat(), &words[1..], &[&words[..2], &[(2, "new one")], &words[3..]].concat()].map(|words| {
      json!(["c", {}, words.iter().map(|(at, word)| json!(["t", {}, [[" ".repeat(*at), ""], [word, if word.is_empty() { "" } else { "#000000 glow" }]]])).collect::<Vec<_>>()])
    });
    let mut painter = Painter { theme: HashMap::from([("lit".to_owned(), Style::word("#ffffff"))]), ..Painter::default() };
    let pictures: Vec<HashMap<String, Vec<u32>>> = (0_u32..1800).map(|n| {
      painter.time = 600.0 * STAYS + f64::from(n) / 30.0;
      if n % 30 == 0 { framed(&mut painter, &pages[n as usize / 30 % 4], 40, 12); } else { painter.again(); }
      let word = |run: &Run| painter.new.get(run.cells.clone()).unwrap().iter().map(|cell| (char::from_u32(cell.glyph).unwrap(), cell.style.ink & 0xFF)).unzip();
      painter.alive.iter().map(word).collect()
    }).collect();
    let bright = |word: &str, at: usize| pictures.iter().position(|now| now[word][at] > 200).unwrap();
    let met = [bright("payments", 0), bright("payments", 7), bright("searches", 7), bright("searches", 0), bright("running", 0), bright("running", 6)];
    assert!(met.is_sorted() && met[5] < 90, "to and fro, and out where it came in: {met:?}");
    let many = |now: &HashMap<String, Vec<u32>>| now.values().filter(|word| word.iter().any(|ink| *ink > 200)).count();
    assert!(pictures.iter().all(|now| many(now) < 3), "three words are never bright at once");
    let far = |one: &Vec<u32>, two: &Vec<u32>| one.iter().zip(two).map(|(one, two)| one.abs_diff(*two)).max();
    let leap = pictures.windows(2).flat_map(|two| two[0].iter().filter_map(|(word, one)| far(one, two[1].get(word)?))).max().unwrap();
    assert!(leap < 65, "a cell changes by {leap} of 255 from one picture to the next");
  }

  #[test]
  fn a_spinner_turns_with_the_clock() {
    let mut painter = drawn(&json!(["t", {}, [["⣇ runs", "turns"], ["⣇", ""]]]), 14, 1).0;
    let [was, now] = [0.0, 0.3].map(|time| {
      painter.time = time;
      painter.again().cells.iter().map(|cell| cell.glyph).collect::<Vec<_>>()
    });
    assert!(was[0] != now[0] && was[1..] == now[1..]);
  }

  /// An image went away under the pointer, and the bar of a box stood black before a picture.
  #[test]
  fn a_pointer_lights_words_alone_and_a_sign_with_no_ground_stands_on_the_page() {
    let mut painter = Painter { theme: HashMap::from([("over".to_owned(), Style::word("#ffffff"))]), ..Painter::default() };
    framed(&mut painter, &json!(["t", {"on": "kind", "fill": "on:#112233"}, [["■ ", "#102030"], ["Kits", "#405060"], ["\u{10eeee}\u{305}", "#000007"], ["|", "on:none"]]]), 10, 1);
    assert_eq!([0, 7].map(|at| painter.new[at].style.paper), [0x0111_2233, OPEN]);
    let (square, image) = (painter.new[0].style.ink, painter.new[6].style.ink);
    painter.over = painter.at(3, 0);
    assert_eq!(painter.named(painter.over), "kind");
    painter.again();
    assert_eq!([0, 2, 6].map(|at| painter.new[at].style.ink), [square, Style::word("#ffffff").ink, image]);
  }

  /// The pointer on a word of a card left the card dark, and on the card its edges, which are half rows, stood as before.
  #[test]
  fn a_card_rises_whole_with_its_edges_also_below_a_word_of_its_own() {
    let mut painter = Painter { theme: HashMap::from([("over project".to_owned(), Style::word("on:#202020"))]), ..Painter::default() };
    let card = json!(["c", {}, [["t", {"on": "project p"}, [["▄▄▄▄▄", "#101010"]]], ["t", {"on": "project p", "fill": "on:#101010"}, [["ab", ""], ["c", "", "near x"], [" d", ""]]]]]);
    for x in [0, 2] {
      framed(&mut painter, &card, 5, 2);
      (painter.point, painter.over) = (Some((x, 1)), painter.at(x, 1));
      painter.again();
      assert_eq!(painter.new[0].style.ink, Style::word("#202020").ink, "the edge at {x}");
      assert!(painter.new[5..10].iter().all(|cell| cell.style.paper == 0x0120_2020), "the row at {x}");
    }
  }

  /// The end stood over empty rows for a second and more, and came down by a part in each frame, however late that came.
  #[test]
  fn the_page_closes_over_an_end_that_got_shorter_within_a_fifth_of_a_second_by_the_clock() {
    let mut painter = Painter::default();
    let mut free = |time: f64, opts: &Value, items: &[(&str, usize)]| {
      let items: Vec<_> = items.iter().map(|(key, many)| json!([key, ["t", {}, [[vec![*key; *many].join("\n"), ""]]]])).collect();
      painter.time = time;
      framed(&mut painter, &json!(["f", opts, items]), 9, 9);
      shown(&painter).iter().rev().take_while(|row| row.is_empty()).count()
    };
    let (nine, three, two, over) = ([("a", 9), ("b", 9)], [("a", 9), ("b", 3)], [("a", 9), ("b", 2)], json!(["t", {}, [["four\nrows\nlie\nthere", ""]]]));
    let [bare, calm, own] = [json!({}), json!({"calm": true}), json!({"hold": "b"})];
    assert_eq!([free(0.0, &bare, &nine), free(1.0, &bare, &three), free(1.05, &bare, &three), free(1.1, &bare, &two), free(1.21, &bare, &two)], [0, 3, 1, 0, 0]);
    assert_eq!([free(2.0, &bare, &nine), free(3.0, &own, &three), free(3.02, &bare, &three), free(3.3, &bare, &three)], [0, 6, 4, 0]);
    assert_eq!([free(4.0, &bare, &nine), free(4.1, &calm, &three)], [0, 0]);
    let clear = json!({"clear": over});
    let ways = [free(5.0, &bare, &nine), free(5.1, &clear, &nine), free(5.2, &json!({"clear": over, "skip": 1, "stay": true}), &nine), free(6.0, &clear, &nine), free(6.0, &bare, &nine), free(6.3, &bare, &nine), free(7.0, &clear, &nine)];
    assert_eq!(ways, [0, 3, 2, 3, 3, 0, 3], "a turn of the wheel moves by its own rows alone");
    let up = |skip: u8| json!({"skip": skip, "stay": true, "still": skip == 0, "up": true});
    free(7.5, &bare, &nine);
    let held = [free(7.8, &bare, &nine), free(8.0, &own, &three), free(8.01, &up(2), &three), free(8.1, &up(0), &three), free(9.0, &up(0), &three), free(9.1, &bare, &three), free(9.4, &bare, &three)];
    assert_eq!(held, [0, 6, 4, 4, 4, 3, 0], "a turn up holds until he goes on down");
    free(10.0, &clear, &nine);
    assert_eq!(free(10.0, &bare, &nine), 3);
    painter.take(8, 0, true);
    assert_eq!(painter.picked(), [], "an empty row has no line to take");
    framed(&mut painter, &json!(["f", {"clear": over, "bar": [0, 9, 18]}, [["b", ["t", {}, [["b\n".repeat(20), ""]]]]]]), 9, 9);
    assert_eq!([0, 5, 6, 8].map(|y| painter.named(painter.at(8, y))), ["bar", "bar", "", ""], "the bar went on beside what lies over the page");
    for _ in 0..2 {
      framed(&mut painter, &json!(["t", {}, [["another page", ""]]]), 9, 9);
    }
    assert!(painter.tells.is_none(), "a page with no list drew itself again and again");
    framed(&mut painter, &json!(["f", {"first": "b"}, [["b", ["t", {}, [["\nb".repeat(20), ""]]]]]]), 9, 9);
    assert_eq!(shown(&painter)[0], "");
  }

  /// A session to which he came opened with its last words lifted, since those of the one before had ended with the same ones higher up.
  #[test]
  fn a_session_that_comes_stands_at_its_end_whatever_words_stood_there_before() {
    let mut painter = Painter::default();
    let page = |rows: &str| json!(["f", {}, [["a", ["t", {}, [[format!("{}Done{rows}", "a\n".repeat(9)), ""]]]]]]);
    framed(&mut painter, &page("\nb\nb"), 9, 9);
    painter.leaves();
    framed(&mut painter, &page(""), 9, 9);
    assert_eq!(shown(&painter)[8], "Done");
  }

  #[test]
  fn a_path_goes_on_behind_a_sign_near_the_end_of_its_row_and_no_wide_sign_is_cut() {
    let rows = |text: &str, wide| drawn(&json!(["t", {}, [[text, ""]]]), wide, 2).1;
    assert_eq!(rows("日本語 👩‍💻", 5), ["日本", "語 👩‍💻"]);
    assert_eq!(rows("crates/furb-tui/src/term.rs", 22), ["crates/furb-tui/src/", "term.rs"]);
    assert_eq!(rows("a/bcdefghijklmnopqrstuvwxyz", 22), ["a/bcdefghijklmnopqrstu", "vwxyz"]);
  }

  /// A press that fell as an offer pushed the thing under the hand away met nothing or another thing, and no word said so.
  #[test]
  fn a_press_means_what_stood_there_until_just_now_unless_it_is_gone() {
    let met = |ago, seen| {
      let mut painter = Painter { time: now() - ago, seen, ..Painter::default() };
      for rows in [["one", "two", "six", ""], ["", "", "one", "six"]] {
        framed(&mut painter, &json!(["c", {}, rows.map(|row| json!(["t", {"on": row}, [[row, ""]]]))]), 3, 4);
      }
      [0, 1, 2].map(|y| painter.met(0, y).0)
    };
    assert_eq!([met(0.1, f64::MAX), met(0.5, f64::MAX), met(0.5, 0.0)], [["one", "", "one"], ["", "", "one"], ["one", "", "six"]]);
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

  /// A line that said what was copied moved the rows that he read.
  #[test]
  fn what_was_copied_lights_up_once_and_the_page_then_rests() {
    for still in [false, true] {
      let mut painter = drawn(&json!(["t", {}, [["one two", ""]]]), 10, 1).0;
      painter.theme = [("mark", "on:#202020"), ("accent", "#a0a0ff")].into_iter().chain(still.then_some(("glow", ""))).map(|(name, look)| (name.to_owned(), Style::word(look))).collect();
      painter.mark(Some((0, 0)));
      painter.drag(0, 2);
      painter.copied(9.0);
      let pictures = [9.0, 9.3, 9.7].map(|time| {
        painter.time = time;
        let papers = [0, 2, 4].map(|at| painter.again().cells[at].style.paper & 0xFF);
        (papers, painter.lives())
      });
      let middle = if still { 0x90 } else { 0x58 };
      assert_eq!(pictures, [([0x90, 0x90, 0], true), ([middle, middle, 0], true), ([0x20, 0x20, 0], false)]);
    }
  }

  #[test]
  fn no_text_can_send_a_command_to_the_terminal() {
    let mut painter = Painter::default();
    framed(&mut painter, &json!(["t", {}, [["a\u{1b}]52;c;aGk=\u{7}\u{9b}2Jb", ""]]]), 30, 1);
    assert_eq!(shown(&painter), ["a]52;c;aGk=2Jb"]);
  }
}
