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
  /// It moved here once, or keys move it. A finger does neither, and what a row has over it would stay behind it.
  points: bool,
  /// Until when its last move with no button down can begin a rest. A tap and a wheel begin none, or a tip would stand for ever on a phone.
  moves: f64,
  /// The number of the thing on which it rests, as the widgets heard it, or 0. They hear too when it leaves.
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
  pub(super) fn due(&self) -> Option<f64> { self.still.into_iter().chain(self.later.as_ref().map(|(_, at)| *at)).reduce(f64::min) }

  /// It stands where the button went down, or a cell beside it.
  fn slips(&self, (x, y): (usize, usize)) -> bool { self.presses.1.0 == y && self.presses.1.1.abs_diff(x) < 2 }

  /// Where it brings what a row has over it: no drag does, wherever it began.
  fn brings(&self, marked: bool) -> Option<(usize, usize)> {
    self.at.filter(|at| self.points && (self.held.is_none() || !marked && self.slips(*at)))
  }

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
          (self.at, self.moves, self.points) = (found, now() + MOVED, true);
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
    self.points |= what == "move";
    let lost = what == "move" && self.held.is_some(); // it came up outside of a terminal that tells no such end, so it pressed nothing
    let what = if lost { "up" } else { what };
    let (name, stood) = painter.met(x, y);
    let caret = name.strip_prefix("caret ").map(str::to_owned);
    let held = if what == "up" { self.held.take() } else { self.held.clone() };
    let slips = self.slips((x, y));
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
          painter.copied(now());
          return events.add(&("marked", rows));
        }
        painter.mark(None);
        if slips && !lost {
          events.add(&("click", from, x, y, held.as_ref().map_or(0.0, |(_, stood)| *stood)))?;
        }
      }
      ("up", Some(from)) if from == name && self.presses.0 == 1 && !lost => events.add(&("caret", caret, "press"))?,
      ("menu", _) => events.add(&("menu", name, x, y))?,
      ("wheelup" | "wheeldown", _) => {
        // what holds the thing under it begins further left, as the list around a card with a link
        let mut around: Vec<u32> = (0..=x).rev().map(|x| painter.at(x, y)).take_while(|on| *on > 0).collect();
        around.dedup();
        let around: Vec<&str> = around.iter().skip(1).map(|on| painter.named(*on)).collect();
        events.add(&("wheel", what, name, text.parse::<u16>().unwrap_or(3), around))?;
      }
      _ => {}
    }
    Ok(())
  }

  pub(super) fn moved(&mut self, painter: &mut Painter, face: &mut dyn Face, events: &mut Events) -> Result<()> {
    self.still.take_if(|until| *until <= now());
    self.redraw |= painter.points(self.brings(painter.marked()));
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
      self.later = Some((json!(["rest", name, x, y]), now() + REST));
    }
    if self.rests != 0 && self.rests != over {
      self.rests = 0;
      events.add(&("rest", "", 0, 0))?;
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
      (self.rests, self.moves) = (painter.over, 0.0);
    }
    Ok(())
  }
}

#[cfg(test)]
mod tests {
  use super::{Events, Hand, Painter};

  /// A drag in the draft that went on over the heading of a folder brought New session there.
  #[test]
  fn no_drag_brings_what_a_row_has_for_the_pointer() {
    let hand = |held: Option<&str>, at| Hand { at: Some(at), points: true, held: held.map(|name| (name.to_owned(), 0.0)), presses: (1, (35, 12), 0.0), ..Hand::default() };
    assert_eq!(hand(None, (90, 2)).brings(false), Some((90, 2)));
    assert_eq!(hand(Some("caret 3"), (90, 2)).brings(false), None);
    assert_eq!(hand(Some("begins p"), (13, 35)).brings(false), Some((13, 35)), "the way that he presses went from under his hand");
    assert_eq!(hand(Some("begins p"), (13, 35)).brings(true), None);
  }

  /// Where a terminal tells of no button that comes up outside of it, no row answered the pointer until the next press.
  #[test]
  fn a_move_with_no_button_down_ends_the_press_before_it() {
    let (mut hand, mut painter, mut events) = (Hand::default(), Painter::default(), Events::default());
    for (what, at) in [("down", (9, 3)), ("drag", (9, 8)), ("move", (9, 6))] {
      assert!(hand.moused(what, "", at, &mut painter, &mut events).is_ok());
    }
    assert_eq!(hand.brings(false), Some((9, 6)));
    for (end, pressed) in [("move", false), ("up", true)] {
      let mut events = Events::default();
      assert!(["down", end].iter().all(|what| hand.moused(what, "", (4, 2), &mut painter, &mut events).is_ok()));
      assert_eq!(!events.0.is_empty(), pressed, "back on the row where he had pressed, a pointer with no button pressed it");
    }
  }
}
