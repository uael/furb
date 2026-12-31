//! hand: what the mouse and the keys mean on the page that stands. The widgets hear a press by the name of the thing, not the light.
use super::{Events, draw::{Painter, STILL, still}};
use crate::{Result, face::{Act, Face, Input}};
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
  at: Option<(usize, usize)>,
  /// It goes by keys: alt with up and down take it to each thing that takes a press.
  by_key: bool,
  shape: &'static str,
  /// Until when its last move with no button down can begin a rest. A tap and a wheel begin none, or a tip would stand for ever on a phone.
  moves: f64,
  /// The number of the thing on which it rests, as the widgets heard it, or 0, and its row. They hear too when it leaves.
  rests: (u32, usize),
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
  pub(super) fn due(&self) -> Option<f64> { self.still.into_iter().chain(self.later.as_ref().map(|(_, at)| *at)).reduce(f64::min) }

  pub(super) fn slides(&mut self) { self.still = Some(now() + STILL); }

  pub(super) fn said(&mut self, Input { what, text, at }: Input<'_>, painter: &mut Painter, events: &mut Events) -> Result<()> {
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
          let (name, stood) = painter.met(x, y);
          return if text == "enter" { events.add(&("click", name, x, y, stood)) } else { events.add(&("menu", name, x, y)) };
        }
        // The hand is at the keys, so nothing stays lit under a pointer that rests where it was left.
        _ => self.at = None,
      }
      if by && text == "esc" {
        return Ok(());
      }
    }
    match what {
      "key" | "type" | "paste" | "release" | "releases" | "focused" | "paper" | "few" | "beside" => events.add(&(what, text)),
      _ => self.moused(what, text, at, painter, events),
    }
  }

  /// A press that slips by a cell at most is a click on what it met. One that moves marks a text, and its end gives that text. In the text
  /// that he types it sets the caret at once, and the widgets mark a drag. A thing in it is one place, whose press ends where it began.
  fn moused(&mut self, what: &str, text: &str, (x, y): (usize, usize), painter: &mut Painter, events: &mut Events) -> Result<()> {
    if what != "wheelup" && what != "wheeldown" {
      self.still = None;
    }
    (self.at, self.moves) = (Some((x, y)), if what == "move" { now() + MOVED } else { 0.0 });
    let (name, stood) = painter.met(x, y);
    let caret = name.strip_prefix("caret ").map(str::to_owned);
    let held = if what == "up" { self.held.take() } else { self.held.clone() };
    let slips = self.presses.1.0 == y && self.presses.1.1.abs_diff(x) < 2;
    match (what, held.as_ref().map(|(name, _)| name.as_str())) {
      ("down", _) => {
        let (many, place, at) = self.presses;
        let many = if place == (y, x) && now() - at < TWICE { many % 3 + 1 } else { 1 };
        self.presses = (many, (y, x), now());
        painter.mark(None);
        if many > 1 && still(&name) {
          painter.take(y, x, many == 3);
        }
        (self.held, self.redraw) = (Some((name, stood)), true);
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
          events.add(&("click", from, x, y, held.as_ref().map_or(0.0, |(_, stood)| *stood)))?;
        }
      }
      ("up", Some(from)) if from == name && self.presses.0 == 1 => events.add(&("caret", caret, "press"))?,
      ("menu", _) => events.add(&("menu", name, x, y))?,
      ("wheelup" | "wheeldown", _) => {
        let own = painter.at(x, y);
        // a link in a text that turns
        let around = (0..x).rev().map(|x| painter.at(x, y)).find(|on| *on != own).filter(|_| own > 0).unwrap_or(0);
        events.add(&("wheel", what, name, text.parse::<u16>().unwrap_or(3), painter.named(around)))?;
      }
      _ => {}
    }
    Ok(())
  }

  pub(super) fn moved(&mut self, painter: &mut Painter, face: &mut dyn Face, events: &mut Events) -> Result<()> {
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
    if self.rests.0 != 0 && self.rests.0 != over {
      // In the same row it rests on: what a line brings to its end would go away on his way there, or as soon as it comes under his hand.
      let on = if self.at.is_some_and(|(_, y)| y == self.rests.1) && !name.is_empty() { name } else { "" };
      self.rests.0 = if on.is_empty() { 0 } else { over };
      events.add(&("rest", on, 0, 0))?;
    }
    if now() < self.moves && self.later.is_none() && self.rests.0 != over && !name.is_empty() && self.at.is_some() {
      self.later = Some((json!(["rest", name]), now() + REST));
    }
    Ok(())
  }

  pub(super) fn passed(&mut self, painter: &Painter, events: &mut Events) -> Result<()> {
    let now = now();
    let Some((said, at)) = self.later.take_if(|(_, at)| *at <= now) else { return Ok(()) };
    if said.get(0) == Some(&json!("pull")) {
      events.add(&said)?;
      self.later = Some((said, at.max(now - PULL) + PULL));
    } else if painter.over != 0 {
      events.add(&said)?;
      (self.rests, self.moves) = ((painter.over, self.at.map_or(0, |(_, y)| y)), 0.0);
    }
    Ok(())
  }
}
