//! face: the one border between what each window shares and what draws it.
//!
//! A window gives its face whole pages and acts, and hears inputs. It knows
//! no byte of a terminal, no pixel and no font. All that crosses is numbers and texts, so a page can also go to another process or machine.
mod cells;

pub(crate) use cells::{blank, clip, span};
use crate::{List, Result};
use bumpalo::Bump;
use indexmap::IndexSet;
use serde::{Deserialize, Serialize};
use std::{collections::HashMap, ops::Range, os::fd::BorrowedFd, path::PathBuf};

/// The marks of a [`Style`], which add up.
pub const BOLD: u16 = 1;
/// Its ink is weaker.
pub const DIMMED: u16 = 2;
/// Its letters lean.
pub const ITALIC: u16 = 4;
/// A line stands under it.
pub const UNDER: u16 = 8;
/// A line goes through it.
pub const STRIKE: u16 = 16;
/// Ink and ground change places.
pub const REVERSE: u16 = 32;
/// The caret stands on this cell.
pub const CARET: u16 = 64;
/// Its letters have one width, as those of code. A face with one font has no other ones, and gets no such mark.
pub const MONO: u16 = 1 << 11;
/// Its letters are large, as those of a heading.
pub const LARGE: u16 = 1 << 15;
/// Set in a process that takes a face over from the window before it, which left it as it stands.
pub const HANDED: &str = "FURB_LEFT";
/// Where a terminal that opens its windows again after its own end gives the secret by which it knows their word. Who has it says what begins there, so nothing that a window begins gets it.
pub const SECRET: &str = "OSC7577_TOKEN";
/// No ground at all, also inside of a box that has one: what the face has there shows, which can be a picture or a color that nobody told.
pub const OPEN: u32 = 1 << 25;
/// The glyph of an empty cell.
pub const SPACE: u32 = 32;
/// A gap, as wide as its cell. No letter has this number.
pub const GAP: u32 = 0x10_FFFF;
/// A glyph from here on is a sign of several characters, by its number.
pub const CLUSTERS: u32 = 0x11_0000;

/// A color is 0 for that of the face, else red, green and blue under a bit that says so.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Style {
  /// The color of the letters.
  pub ink: u32,
  /// The color of the ground, or [`OPEN`].
  pub paper: u32,
  /// Any of [`BOLD`] to [`CARET`].
  pub marks: u16,
}

/// One sign of the page, with its look.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Cell {
  /// A letter by its number, a [`GAP`], or from [`CLUSTERS`] on one of [`Signs`].
  pub glyph: u32,
  /// How it looks.
  pub style: Style,
  /// Where the name stands that a press here has, or 0.
  pub on: u32,
  /// In the unit of the face.
  pub wide: u16,
}

/// Cells beside each other, from this place on. What stands over others is a row of its own: a face that scrolls by less than a row shows what comes from below it.
#[derive(Clone, Copy, Debug)]
pub struct Row {
  /// Its left end, in the unit of the face.
  pub x: usize,
  /// The number of the row of the screen.
  pub y: usize,
  /// Where its cells stand in those of the page.
  pub from: usize,
  /// Behind the last one.
  pub to: usize,
}

/// How wide each letter is in the font for words of a face, plain, bold and large, in its unit. Any other sign takes columns.
pub type Letters = HashMap<char, [u16; 3]>;

/// The signs of several characters.
pub type Signs = IndexSet<Box<str>>;

/// What stands on the screen now, whole and with its last colors: hover, a selection and what moves by itself are in it.
pub struct Page<'a> {
  /// The cells of all rows.
  pub cells: &'a [Cell],
  /// A later one lies over those before it.
  pub rows: &'a [Row],
  /// Its width, in the unit of the face.
  pub wide: usize,
  /// So many rows.
  pub high: usize,
  /// These rows, from the left end up to this width, stood so many rows higher on the last page, or lower below 0: a face can move them before it seeks what changed.
  pub rolls: (Range<usize>, usize, isize),
  /// What a glyph from [`CLUSTERS`] on stands for.
  pub signs: &'a Signs,
}

/// How much a face can show. Its unit is its own: a column of a terminal, or a part of a point.
#[derive(Clone, Copy, Default, Deserialize, PartialEq, Eq)]
pub struct Room {
  /// In its unit.
  pub wide: usize,
  /// So many rows.
  pub high: usize,
  /// How wide a column is, in which the widgets count. A sign takes one or two of them, whatever its marks.
  pub column: usize,
  /// How high a row is.
  pub row: usize,
  /// The width and the height of a cell in pixels, for a face that draws images.
  pub cell: Option<(u16, u16)>,
  /// So many rows of the feed above the screen, and as many below, come last on a page, for a face that scrolls by less than a row.
  /// Among them the first one that is seen would have the number `high + beyond`.
  #[serde(default)]
  pub beyond: usize,
}

/// What came from the person or from the face itself.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Input<'a> {
  /// `key`, `release` of a key where the face tells it, `type`, `paste`, `focused`, `paper` for its color, `draws` when it draws images, `releases` when it tells each `release`, `turned` when it went light or dark,
  /// `resized`, or of the mouse `down`, `up`, `drag`, `move`, `menu`, `wheelup` or `wheeldown`. What says nothing to a window gives no word.
  pub what: &'static str,
  /// What was typed or pasted, the color, or the name of the key: a letter, `space`, `enter`, `tab`, `esc`, `backspace`, `delete`, `up`, `down`, `left`, `right`, `home`, `end`,
  /// `pageup`, `pagedown` or `f1` to `f12`, behind what is held with it in this order: `ctrl+`, `alt+`, `super+`, `shift+`.
  /// Of a wheel how many rows it turns, or nothing for three.
  pub text: &'a str,
  /// The place of the mouse, in the unit of the face.
  pub at: (usize, usize),
}

/// What a window asks of its face beside a page.
///
/// A widget names those that are read from JSON, as `{"title": "furb"}`. The others are for the window alone.
#[derive(Deserialize, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Act {
  /// Tell again what each new sandbox must hear, which comes as inputs: `releases` and `paper`.
  #[serde(skip_deserializing)] Asks,
  /// Say this until the first page, where nothing else would say why none comes.
  #[serde(skip_deserializing)] Waits(String),
  /// The shape of the pointer.
  #[serde(skip_deserializing)] Pointer(String),
  /// Put this into the clipboard. It comes in base64.
  Copy(String),
  /// The name of the window.
  Title(String),
  /// The session that stands in the window, by its id: what comes back where a face can open the window again.
  Opens(String),
  /// Call a person who looks elsewhere.
  Notify(String),
  /// What he wrote and nobody could keep. Once the window is gone it stands where he looks.
  Leaves(String),
  /// The state of the agents in one word, and more of it in base64.
  Status(String, String),
  /// Draw this PNG in base64 where the signs with its number stand, over so many columns and rows. With no bytes the face lets go of it.
  Image {
    /// The ink of its cells.
    number: usize,
    /// In columns.
    wide: usize,
    /// In rows.
    high: usize,
    /// In base64.
    bytes: String,
    /// The marks of its columns and rows, in their order. Each of its signs is U+10EEEE with the mark of its row, then that of its column.
    marks: String,
  },
  /// Give the face to this program with its words, as `ssh -t` to another machine, and return once it ended.
  #[serde(skip_deserializing)] Becomes(Vec<String>),
  /// Let the person write this file in his own editor, and return once he closed it.
  #[serde(skip_deserializing)] Edit(PathBuf),
  /// Another process goes on with this face: leave it as it stands.
  #[serde(skip_deserializing)] Over,
}

/// What shows a window and hears its person. It stays with one window at a time.
pub trait Face: Send {
  /// Its size now.
  fn room(&self) -> Room;
  /// How wide its letters are, where they do not all take a column.
  fn letters(&self) -> Option<&Letters> { None }
  /// Show this page. A face keeps the last one, and finds what changed.
  fn shows(&mut self, page: &Page<'_>) -> Result<()>;
  /// What the window waits for: its inputs, and what ends it.
  fn waits(&self) -> [BorrowedFd<'_>; 2];
  /// When `read` has something to say though nothing more came.
  fn due(&self) -> Option<f64>;
  /// What came, where `came` says that there is more to read. Nothing says that the face is gone or that the window shall end.
  fn read<'a>(&mut self, came: bool, arena: &'a Bump) -> Option<List<'a, Input<'a>>>;
  /// Do this, or nothing where this face knows no such thing.
  fn does(&mut self, act: Act) -> Result<()>;
}

impl Page<'_> {
  /// What is seen of a row of the screen, from its left end on. A sign that another one covers in part is a gap.
  pub fn line(&self, y: usize, to: &mut Vec<Cell>) { cells::line(self, y, to) }
}

/// Write what a cell shows.
pub fn put(signs: &Signs, to: &mut String, glyph: u32) { cells::put(signs, to, glyph) }
