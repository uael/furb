//! page: what stands on the screen, a layer for each row, so that a row that only moves is not painted again.
use crate::{child::{CARET, Page, Row, Run, UNDER}, glide::Glide, text::{Drawn, Fonts, Look, Picture, Pictures, UNIT, color, points, rect}};
use objc2::{AnyThread as _, rc::Retained};
use objc2_core_foundation::{CGPoint, CGRect};
use objc2_foundation::{NSData, NSDataBase64DecodingOptions, NSString};
use objc2_quartz_core::{CALayer, CATransaction};
use serde::Deserialize;
use std::{mem, rc::Rc};

struct Shown { layer: Retained<CALayer>, x: f64, y: f64, drawn: Rc<Drawn>, feed: bool }

/// What a page shows of itself, and the letters and colors for it.
pub(crate) struct Face {
  pub(crate) fonts: Fonts,
  pub(crate) look: Look,
  scale: f64,
  whole: Retained<CALayer>,
  rows: Vec<Shown>,
  caret: Retained<CALayer>,
  ground: u32,
  /// What an input method composes, over the caret, until it is typed.
  composed: Option<(String, Retained<CALayer>)>,
  pictures: Pictures,
  /// The rows of the talk, cut off at its ends, and where it stands: its first row, how many it has and how wide it is.
  talk: Retained<CALayer>,
  feed: [f64; 4],
  glide: Glide,
}

/// A picture as the window gives it. With no bytes it lets go of it.
#[derive(Deserialize)]
struct Given { number: u32, wide: usize, high: usize, bytes: String, marks: String }

/// A part of the page as a reader of the screen says it.
pub(crate) struct Told {
  pub(crate) kind: Kind,
  pub(crate) text: String,
  pub(crate) place: CGRect,
}

#[derive(Clone, Copy, PartialEq, Eq)]
pub(crate) enum Kind { Text, Press, Input }

impl Face {
  pub(crate) fn new(fonts: Fonts, look: Look, scale: f64, whole: Retained<CALayer>) -> Self {
    let caret = CALayer::layer();
    caret.setZPosition(1e6);
    caret.setHidden(true);
    let talk = CALayer::layer();
    talk.setAnchorPoint(CGPoint::ZERO);
    talk.setMasksToBounds(true);
    for one in [&caret, &talk] { whole.addSublayer(one) }
    Self { fonts, look, scale, whole, rows: Vec::new(), caret, ground: look.paper, composed: None, pictures: Pictures::new(), talk, feed: [0.0; 4], glide: Glide::default() }
  }

  /// Takes other letters or colors. The window then says its page anew.
  pub(crate) fn dressed(&mut self, fonts: Fonts, look: Look, scale: f64) {
    (self.fonts, self.look, self.scale) = (fonts, look, scale);
    self.caret.setBackgroundColor(Some(&color(self.look.ink)));
    self.whole.setBackgroundColor(Some(&color(self.look.paper)));
  }

  /// Puts a page on the screen: a row that stands somewhere already only moves, and a new one is painted.
  pub(crate) fn shows(&mut self, page: Page) {
    CATransaction::begin();
    CATransaction::setDisableActions(true);
    let old = mem::take(&mut self.rows);
    let (mut taken, mut caret) = (vec![false; old.len()], None);
    for (at, row) in page.rows.into_iter().enumerate() {
      // Several rows can be the same one of the page before, as the empty ones, and each needs a layer.
      let was = row.was.and_then(|was| Some((old.get(was)?, taken.get_mut(was)?)));
      let y = row.y as f64 * self.fonts.row;
      let one = if let Some((one, taken @ false)) = was {
        *taken = true;
        Shown { layer: one.layer.clone(), y, drawn: Rc::clone(&one.drawn), ..*one }
      } else {
        let paints = || (self.fonts.whole(points(row.x)), Rc::new(self.fonts.draw(row.runs, self.look, &self.pictures)));
        let feed = was.as_ref().map_or(row.feed, |(one, _)| one.feed);
        let (x, drawn) = was.map_or_else(paints, |(one, _)| (one.x, Rc::clone(&one.drawn)));
        Shown { layer: self.layer(&drawn, feed), x, y, drawn, feed }
      };
      one.layer.setPosition(CGPoint { x: one.x, y });
      one.layer.setZPosition(at as f64);
      caret = one.drawn.caret.map(|(x, ground)| (one.x + x, y, ground)).or(caret);
      self.rows.push(one);
    }
    for (gone, _) in old.iter().zip(taken).filter(|(_, taken)| !taken) { gone.layer.removeFromSuperlayer() }
    self.feed = page.feed;
    self.glides(|glide, beside| glide.comes(page.feed[3], beside));
    self.caret.setHidden(caret.is_none());
    if let Some((x, y, ground)) = caret {
      self.ground = ground;
      self.caret.setFrame(rect([x - 1.5, y + 2.0, 1.5, self.fonts.row - 4.0]));
    }
    CATransaction::commit();
  }

  /// The place on the page of what he sees here, where the talk stands with nothing over it.
  pub(crate) fn talks(&self, at: CGPoint) -> Option<CGPoint> {
    let holds = |row: &&Shown| (row.y..row.y + self.fonts.row).contains(&at.y) && (row.x..row.x + row.drawn.wide).contains(&at.x);
    self.rows.iter().rfind(holds).filter(|row| row.feed).map(|_| CGPoint { y: at.y - self.lower(), ..at })
  }

  /// Moves the talk with what a hand does, for which it gets how many rows stand ready above it and below.
  pub(crate) fn glides<T>(&mut self, does: impl FnOnce(&mut Glide, [f64; 2]) -> T) -> T {
    let ([top, tall, wide, _], row) = (self.feed, self.fonts.row);
    let beside = self.rows.iter().filter(|one| one.feed).map(|one| one.y / row - top).fold([0.0, 0.0], |[above, below], at| [f64::max(above, -at), f64::max(below, at + 1.0 - tall)]);
    let done = does(&mut self.glide, beside);
    CATransaction::begin();
    CATransaction::setDisableActions(true);
    self.talk.setPosition(CGPoint { x: 0.0, y: top * row });
    self.talk.setBounds(rect([0.0, top * row - self.lower(), wide / UNIT, tall * row]));
    CATransaction::commit();
    done
  }
  fn lower(&self) -> f64 { self.fonts.whole(self.glide.wants * self.fonts.row) }

  /// Shows these words of its own in the place of a page, with no line longer than `wide`.
  pub(crate) fn says(&mut self, text: &str, wide: f64) {
    let (most, column) = ((wide / self.fonts.column) as usize, (self.fonts.column * UNIT) as usize);
    let mut lines = vec![String::new()];
    for word in text.split_inclusive([' ', '\n']) {
      let fits = |last: &&mut String| !last.ends_with('\n') && last.chars().count() + word.chars().count() + 5 < most;
      if let Some(last) = lines.last_mut().filter(fits) { *last += word } else { lines.push(word.to_owned()) }
    }
    let row = |(text, y): (String, _)| Row { y, x: 2 * column, runs: vec![Run { text: text.trim_end().to_owned(), ..Run::default() }], ..Row::default() };
    self.shows(Page { rows: lines.into_iter().zip(2..).map(row).collect(), feed: [0.0; 4] });
  }

  /// Takes a picture. Says whether a row waited for it, which has to come again.
  pub(crate) fn takes(&mut self, given: &serde_json::Value) -> bool {
    let Ok(Given { number, wide, high, bytes, marks }) = Given::deserialize(given) else { return false };
    self.pictures.remove(&number);
    let Some(picture) = decoded(&bytes).and_then(|bytes| Picture::new(&bytes, [wide, high], &marks)) else { return false };
    self.pictures.insert(number, picture);
    self.rows.iter().any(|row| row.drawn.misses)
  }

  /// Shows what is composed at the caret, in the place of what stood there.
  pub(crate) fn composes(&mut self, text: Option<String>) {
    if let Some((_, old)) = self.composed.take() { old.removeFromSuperlayer() }
    let Some(text) = text else { return };
    let wide = if text.chars().any(|sign| u32::from(sign) > 0x1100) { (2.0 * self.fonts.column * UNIT) as usize } else { 0 };
    let run = Run { text: text.clone(), wide, paper: self.ground, marks: UNDER, ..Run::default() };
    let layer = self.layer(&self.fonts.draw(vec![run], self.look, &self.pictures), false);
    let at = self.caret().origin;
    layer.setPosition(CGPoint { x: at.x + 1.5, y: at.y - 2.0 });
    layer.setZPosition(1e6);
    self.composed = Some((text, layer));
  }

  pub(crate) fn composed(&self) -> Option<&str> { self.composed.as_ref().map(|(text, _)| &**text) }
  pub(crate) fn caret(&self) -> CGRect { self.caret.frame() }

  fn layer(&self, drawn: &Drawn, feed: bool) -> Retained<CALayer> {
    let layer = CALayer::layer();
    layer.setAnchorPoint(CGPoint::ZERO);
    layer.setBounds(rect([0.0, 0.0, drawn.wide, self.fonts.row]));
    layer.setContentsScale(self.scale);
    layer.setOpaque(true);
    if let Some(image) = &drawn.image {
      // SAFETY: an image is one of the things that a layer shows.
      unsafe { layer.setContents(Some(image.as_ref())) };
    }
    if feed { &self.talk } else { &self.whole }.addSublayer(&layer);
    layer
  }

  /// What stands there in words, from the top, without what another row hides.
  pub(crate) fn told(&self) -> Vec<Told> {
    let mut told = Vec::new();
    for (at, row) in self.rows.iter().enumerate() {
      let hides = |over: &Shown| (over.y - row.y).abs() < 1.0 && over.x <= row.x && over.x + over.drawn.wide >= row.x + row.drawn.wide;
      let ([top, tall, ..], high) = (self.feed.map(|rows| rows * self.fonts.row), self.fonts.row);
      let (mut x, y) = (row.x, row.y + if row.feed { self.lower() } else { 0.0 });
      if self.rows.iter().skip(at + 1).any(hides) || row.feed && !(top..top + tall).contains(&(y + high / 2.0)) { continue }
      // In what he writes each letter has a place of its own.
      let writes = |one: &Run, next: &Run| one.on > 0 && one.text.chars().count() == 1 && (next.marks & CARET != 0 || next.on > 0 && next.text.chars().count() == 1);
      for part in row.drawn.runs.chunk_by(|one, next| one.on == next.on || writes(one, next)) {
        let wide = part.iter().map(|run| self.fonts.span(run)).sum();
        let text: String = part.iter().flat_map(|run| if run.text.is_empty() { " ".chars() } else { run.text.chars() }).filter(|sign| !matches!(sign, '\u{2500}'..='\u{25ff}' | '\u{10eeee}')).collect();
        let on = |run: Option<&Run>| run.map_or(0, |run| run.on);
        let kind = if part.iter().any(|run| run.marks & CARET != 0) || on(part.first()) != on(part.last()) { Kind::Input } else if on(part.first()) > 0 { Kind::Press } else { Kind::Text };
        if kind == Kind::Input || !text.trim().is_empty() { told.push(Told { kind, text: text.trim().to_owned(), place: rect([x, y, wide, high]) }) }
        x += wide;
      }
    }
    told.sort_by(|one, other| one.place.origin.y.total_cmp(&other.place.origin.y));
    told
  }
}

pub(crate) fn decoded(text: &str) -> Option<Vec<u8>> {
  NSData::initWithBase64EncodedString_options(NSData::alloc(), &NSString::from_str(text), NSDataBase64DecodingOptions::empty()).map(|bytes| bytes.to_vec())
}
