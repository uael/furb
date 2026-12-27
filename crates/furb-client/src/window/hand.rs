//! hand: what the mouse and the keys mean on the page that stands. It gives the widgets a press by the name of the thing, and moves the light and the mark by
//! itself, with no step of the widgets.
use super::{Events, draw::{Painter, STILL, still}};
use crate::{Result, face::{Act, Face, Input, Room}};
use furb_machine::now;
use serde_json::{Value, json};
use std::mem;

/// How long the pointer rests on a thing before its widgets hear of it.
const REST: f64 = 0.35;
/// How long after its move the pointer can still begin a rest, on what comes to stand there.
const MOVED: f64 = 5.0;
/// How long two presses in one place count as one of two.
const TWICE: f64 = 0.4;
/// How often the feed moves by a row while a drag stands at its edge.
const PULL: f64 = 0.04;

#[derive(Default)]
pub(super) struct Hand {
  /// The place of the pointer, once it stands anywhere.
  at: Option<(usize, usize)>,
  /// It goes by keys: alt with up and down take it to each thing that takes a press.
  by_key: bool,
  /// The shape that the pointer has.
  shape: &'static str,
  /// Until when its last move with no button down can begin a rest. A tap and a wheel begin none: a phone sends no more than a press, and there a tip would stand for ever.
  moves: f64,
  /// The number of the thing on which it rests, as the widgets heard it, or 0. They hear too when it leaves, whatever a press or a drag did meanwhile.
  rests: u32,
  /// It stood still since the feed moved under it, and stands on nothing until this moment.
  still: Option<f64>,
  /// The name that stands where a button of the mouse went down, and for how long it stood there by then.
  held: Option<(String, f64)>,
  /// The presses that came one after another in one place: how many, where and when.
  presses: (usize, (usize, usize), f64),
  /// What time alone brings, and when: the pointer rests on a thing, or a drag at an edge pulls the feed on.
  later: Option<(Value, f64)>,
  /// It changed what the page shows, and no widget has to run for it.
  pub(super) redraw: bool,
}

impl Hand {
  /// When time alone brings something.
  pub(super) fn due(&self) -> Option<f64> { self.still.into_iter().chain(self.later.as_ref().map(|(_, at)| *at)).reduce(f64::min) }

  /// The feed moved under a pointer that did not.
  pub(super) fn slides(&mut self) { self.still = Some(now() + STILL); }

  /// What the widgets hear of an input.
  pub(super) fn said(&mut self, Input { what, text, at }: Input<'_>, room: Room, painter: &mut Painter, events: &mut Events) -> Result<()> {
    if matches!(what, "key" | "type" | "paste") {
      painter.mark(None);
      let (by, at) = (mem::take(&mut self.by_key), self.at);
      match (what, text) {
        ("key", "alt+up" | "alt+down") => {
          let down = text == "alt+down";
          let found = painter.beside(at.filter(|_| by), down);
          self.by_key = by || found.is_some();
          if found.is_none() {
            return events.add(&("pull", if down { -3 } else { 3 }));
          }
          (self.at, self.moves) = (found, now() + MOVED);
          return Ok(());
        }
        ("key", "enter" | "tab") if by && let Some((x, y)) = at => {
          let name = painter.named(painter.at(x, y));
          return if text == "enter" { events.add(&("click", name, x / room.column, y, now() - painter.since(x, y))) } else { events.add(&("menu", name, x / room.column, y)) };
        }
        // The hand is at the keys, so nothing stays lit under a pointer that rests where it was left.
        _ => self.at = None,
      }
      if by && text == "esc" {
        return Ok(());
      }
    }
    match what {
      "key" | "type" | "paste" | "release" | "releases" | "focused" | "paper" => events.add(&(what, text)),
      _ => self.moused(what, text, (at.0, at.1 / room.row), room, painter, events),
    }
  }

  /// A press that goes nowhere is a click on what it met, also when a hand slips by one cell. One that moves marks a text, and its end
  /// gives that text. The text that a person types is the exception: there a press sets the caret as the button goes down, and its widgets mark
  /// what a drag went over. A thing in it is one place, whose press ends where it began.
  fn moused(&mut self, what: &str, text: &str, (x, y): (usize, usize), room: Room, painter: &mut Painter, events: &mut Events) -> Result<()> {
    if what != "wheelup" && what != "wheeldown" {
      self.still = None;
    }
    (self.at, self.moves) = (Some((x, y)), if what == "move" { now() + MOVED } else { 0.0 });
    let name = painter.named(painter.at(x, y)).to_owned();
    let caret = name.strip_prefix("caret ").and_then(|at| at.parse::<usize>().ok());
    let held = if what == "up" { self.held.take() } else { self.held.clone() };
    let slips = self.presses.1.0 == y && self.presses.1.1.abs_diff(x) < 2 * room.column;
    match (what, held.as_ref().map(|(name, _)| name.as_str())) {
      ("down", _) => {
        let (many, place, at) = self.presses;
        let many = if place.0 == y && place.1.abs_diff(x) < room.column && now() - at < TWICE { many % 3 + 1 } else { 1 };
        self.presses = (many, (y, x), now());
        painter.mark(None);
        if many > 1 && still(&name) {
          painter.take(y, x, many == 3);
        }
        (self.held, self.redraw) = (Some((name, now() - painter.since(x, y))), true);
        if let Some(at) = caret {
          events.add(&("caret", at, ["down", "word", "line"].get(many - 1)))?;
        }
      }
      ("drag", Some(from)) if from.starts_with("caret ") => {
        if let Some(at) = caret {
          events.add(&("caret", at, "drag"))?;
        }
      }
      ("drag" | "up", Some("bar")) if let Some((at, of)) = painter.along(y) => events.add(&("bar", at, of))?,
      ("drag", Some(_)) if !slips || painter.marked() => {
        if !painter.marked() {
          painter.mark(Some(self.presses.1));
        }
        let pull = painter.drag(y, x);
        self.later = (pull != 0).then(|| (json!(["pull", pull]), self.later.as_ref().map_or_else(now, |(_, at)| at.min(now() + PULL))));
        self.redraw = true;
      }
      ("up", Some(from)) if !from.starts_with("caret ") => {
        let rows = painter.picked();
        (self.later, self.redraw) = (None, true);
        if rows.iter().any(|(row, ..)| !row.is_empty()) {
          return events.add(&("marked", rows));
        }
        painter.mark(None);
        if slips {
          events.add(&("click", from, x / room.column, y, held.as_ref().map_or(0.0, |(_, stood)| *stood)))?;
        }
      }
      ("up", Some(from)) if from == name && self.presses.0 == 1 => events.add(&("caret", caret, "press"))?,
      ("menu", _) => events.add(&("menu", name, x / room.column, y))?,
      ("wheelup" | "wheeldown", _) => events.add(&("wheel", what, name, text.parse::<u16>().unwrap_or(3)))?,
      _ => {}
    }
    Ok(())
  }

  /// What follows from where the pointer is now: how it looks, what it stands on, and what the widgets hear of it.
  pub(super) fn moved(&mut self, room: Room, painter: &mut Painter, face: &mut dyn Face, events: &mut Events) -> Result<()> {
    self.still.take_if(|until| *until <= now());
    let over = self.at.filter(|_| self.held.is_none() && self.still.is_none()).map_or(0, |(x, y)| painter.at(x, y));
    let new = mem::replace(&mut painter.over, over) != over;
    let name = painter.named(over);
    let caret = name.starts_with("caret ");
    let shape = if caret { "text" } else if still(name) { "default" } else { "pointer" };
    if self.held.is_none() && shape != self.shape {
      self.shape = shape;
      face.does(Act::Pointer(shape.to_owned()))?;
    }
    if new {
      (self.redraw, self.later) = (true, None);
    }
    if now() < self.moves && self.later.is_none() && self.rests != over && !name.is_empty() && let Some((x, y)) = self.at {
      self.later = Some((json!(["rest", name, x / room.column, y]), now() + REST));
    }
    if self.rests != 0 && self.rests != over {
      self.rests = 0;
      events.add(&("rest", "", 0, 0))?;
    }
    Ok(())
  }

  /// What time alone brings: the pointer rests on something, or a drag at an edge pulls the feed on.
  pub(super) fn passed(&mut self, painter: &Painter, events: &mut Events) -> Result<()> {
    let now = now();
    let Some((said, at)) = self.later.take_if(|(_, at)| *at <= now) else { return Ok(()) };
    if said.get(0) == Some(&json!("pull")) {
      events.add(&said)?;
      self.later = Some((said, at.max(now - PULL) + PULL));
    } else if painter.over != 0 {
      events.add(&said)?;
      (self.rests, self.moves) = (painter.over, 0.0);
    }
    Ok(())
  }
}
