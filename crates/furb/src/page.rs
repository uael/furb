//! A window for a program that is no terminal, such as an app: `furb page NAME`.
//!
//! Both sides say lines of JSON. This one begins with `{"form": 1}`, and waits for `{"room": {"wide": 390, "high": 40, "column": 10, "row": 20}}`, a
//! [`Room`]. From then on `{"page": {wide, high, rows}}` is all that stands on the screen, and `{"act": ..}` an [`Act`]. A row is `{y, x, runs}`, or `{y, was}`
//! when it is the one with this number of the page before. A run is `{text, wide, ink, paper, marks, on}`: `wide` is that of each sign, a gap has no text and is so wide in all, a
//! sign of several characters stands alone as `one`, `marks` add up as those of a style, `on` counts the places of this row where a press does something, and what is 0 is left out.
//!
//! The program says an [`Input`], `{"what": "key", "text": "enter", "at": [0, 0]}`, where `at` counts as `column` and `row` do, from the left and the top, and
//! `{"shown": true}` once it drew a page, which lets the next one out. A `room` brings the page whole, so who lost a line says it again.
//! It passes over each word that it does not know, and so does this side. The end of its lines closes the window.

use crate::link::{Link, tells};
use bumpalo::Bump;
use furb_client::{Fault, Here, List, Result, face::{Act, CARET, CLUSTERS, Face, GAP, Input, Page, Room, put}};
use furb_protocol::{Place, Stands, What};
use serde::Deserialize;
use serde_json::{Value, json};
use std::{fs::File, io::{self, BufRead as _, BufReader, PipeReader, PipeWriter, Write as _}, mem, os::fd::{AsFd as _, BorrowedFd}};

const WHAT: [&str; 17] = ["key", "release", "type", "paste", "focused", "paper", "draws", "releases", "turned", "down", "up", "drag", "move", "menu", "wheelup", "wheeldown", "resized"];

#[derive(Default, Deserialize)]
#[serde(default)]
struct Said {
  room: Option<Room>,
  shown: bool,
  what: String,
  text: String,
  at: (usize, usize),
}

struct Lines {
  from: BufReader<File>,
  /// Nothing ever comes here. macOS tells of a handle that stands twice in one poll at its last place alone.
  still: (PipeReader, PipeWriter),
  room: Room,
  /// What came and no step heard yet.
  said: Vec<Said>,
  /// The width and the height of the page of now, and each row with its place.
  page: (usize, usize, Vec<(usize, String)>),
  /// The rows of the last page that went out.
  sent: Vec<(usize, String)>,
  /// That one was not shown yet, so a newer page takes the place of the one that waits.
  full: bool,
}

/// Opens it, and returns once its program lets go of it. With no name it is the session in which somebody spoke last, since an app stands in no folder of his.
pub(crate) fn open(place: &Place, mut name: String) -> Result<()> {
  if name.is_empty() {
    let all: Vec<Stands> = serde_json::from_value(Link::new()?.asks("", What::Sessions { folder: None, ended: false })?)?;
    let at = |one: &Stands| one.said.as_ref().map_or(0.0, |said| said.at);
    name = all.into_iter().max_by(|one, other| at(one).total_cmp(&at(other))).map_or_else(String::new, |one| one.id);
  }
  furb_machine::goes_first();
  furb_client::open(&Here { place, session: &name, words: &["page"], face: &|| Ok(Box::new(Lines::begin()?)) })
}

fn says(line: &Value) -> Result<()> { Ok(writeln!(io::stdout(), "{line}")?) }

impl Lines {
  fn begin() -> Result<Self> {
    let from = BufReader::new(File::from(io::stdin().as_fd().try_clone_to_owned()?));
    let mut all = Self { from, still: io::pipe()?, room: Room::default(), said: Vec::new(), page: <_>::default(), sent: Vec::new(), full: false };
    says(&json!({"form": 1}))?;
    while all.room.column == 0 {
      if !all.hears()? {
        return Err(Fault("the program that shows this window said no `room`".to_owned()));
      }
    }
    Ok(all)
  }

  /// Takes one line, or says that none comes any more.
  fn hears(&mut self) -> Result<bool> {
    let mut line = String::new();
    let more = self.from.read_line(&mut line)? > 0;
    let mut said: Said = serde_json::from_str(&line).inspect_err(|why| if more { tells(format!("a line of the program that shows this window is lost: {why}")) }).unwrap_or_default();
    if let Some(room) = said.room.take().filter(|room| room.column > 0) {
      // The page of another size shows nothing any more: the window brings a new one.
      if (Room { cell: room.cell, ..self.room }) != room {
        self.page.2.clear();
      }
      (self.room, self.full, said.what) = (room, false, "resized".to_owned());
      self.sent.clear();
    }
    self.full &= !said.shown;
    self.said.push(said);
    Ok(more)
  }

  fn goes(&mut self) -> Result<()> {
    let (wide, high, rows) = &self.page;
    if self.full || *rows == self.sent {
      return Ok(());
    }
    let row = |(y, row): &(usize, String)| match self.sent.iter().position(|(_, was)| was == row) {
      Some(was) => format!(r#"{{"y":{y},"was":{was}}}"#),
      None => format!(r#"{{"y":{y},{row}}}"#),
    };
    writeln!(io::stdout(), r#"{{"page":{{"wide":{wide},"high":{high},"rows":[{}]}}}}"#, rows.iter().map(row).collect::<Vec<_>>().join(","))?;
    (self.full, self.sent) = (true, rows.clone());
    Ok(())
  }
}

impl Face for Lines {
  fn room(&self) -> Room { self.room }

  fn shows(&mut self, page: &Page<'_>) -> Result<()> {
    let rows = page.rows.iter().map(|row| {
      let (cells, mut on) = (page.cells.get(row.from..row.to).unwrap_or_default(), (0, 0));
      let runs = cells.chunk_by(|one, next| (one.style, one.on) == (next.style, next.on) && if one.glyph == GAP { next.glyph == GAP } else { one.wide == next.wide && one.glyph.max(next.glyph) < GAP }).filter_map(|run| {
        let (one, mut text) = (run.first()?, String::new());
        on = (one.on, on.1 + usize::from(one.on != on.0 && one.on > 0));
        run.iter().filter(|cell| cell.glyph != GAP).for_each(|cell| put(page.signs, &mut text, cell.glyph));
        let mut said = json!({"text": text, "wide": if one.glyph == GAP { run.iter().map(|cell| usize::from(cell.wide)).sum() } else { usize::from(one.wide) }, "ink": one.style.ink, "paper": one.style.paper, "marks": one.style.marks % (2 * CARET), "on": if one.on > 0 { on.1 } else { 0 }, "one": one.glyph >= CLUSTERS});
        said.as_object_mut()?.retain(|_, value| *value != 0 && *value != "" && *value != false);
        Some(said)
      });
      (row.y, format!(r#""x":{},"runs":{}"#, row.x, Value::from_iter(runs)))
    });
    self.page = (page.wide, page.high, rows.collect());
    self.goes()
  }

  fn waits(&self) -> [BorrowedFd<'_>; 2] { [self.from.get_ref().as_fd(), self.still.0.as_fd()] }

  fn due(&self) -> Option<f64> { (!self.said.is_empty()).then_some(0.0) }

  fn read<'a>(&mut self, came: bool, arena: &'a Bump) -> Option<List<'a, Input<'a>>> {
    // It never ends within a line: what was read and not heard yet would be lost to the program that goes on in this face.
    while came && (self.hears().ok()? || return None) && !self.from.buffer().is_empty() {}
    self.goes().ok()?;
    let said = mem::take(&mut self.said).into_iter().filter_map(|one| Some(Input { what: WHAT.into_iter().find(|what| *what == one.what)?, text: arena.alloc_str(&one.text), at: one.at }));
    Some(List::from_iter_in(said, arena))
  }

  fn does(&mut self, act: Act) -> Result<()> {
    match act {
      Act::Over => Ok(()),
      Act::Becomes(_) | Act::Edit(_) => Err(Fault("only a terminal can do that: open this session there, by `furb`".to_owned())),
      act => says(&json!({"act": act})),
    }
  }
}
