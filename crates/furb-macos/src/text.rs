//! text: fonts and the drawing of a row, by CoreText and CoreGraphics alone.
use crate::child::{BOLD, CARET, DIMMED, ITALIC, LARGE, REVERSE, Run, STRIKE, UNDER};
use objc2_core_foundation::{CFAttributedString, CFData, CFDictionary, CFRetained, CFString, CFType, CGAffineTransform, CGPoint, CGRect, CGSize};
use objc2_core_graphics::{CGBitmapContextCreate, CGBitmapContextCreateImage, CGColor, CGColorRenderingIntent, CGColorSpace, CGContext, CGDataProvider, CGImage, CGPath, kCGColorSpaceSRGB};
use objc2_core_text::{CTFont, CTFontOrientation, CTFontSymbolicTraits, CTLine, kCTFontAttributeName, kCTForegroundColorAttributeName};
use std::{collections::HashMap, ops::RangeInclusive, ptr::{self, NonNull}};

/// The units of a point, in which the window counts.
pub(crate) const UNIT: f64 = 64.0;
/// No ground at all: what the face has there shows.
const OPEN: u32 = 1 << 25;
/// How high a row is beside its letters.
const AIR: f64 = 1.38;
/// The kind of memory that a screen has: blue, green, red, and a last byte that nothing reads.
const SCREEN: u32 = 8194;

/// The colors of the face, which stand where the window names none.
#[derive(Clone, Copy, PartialEq, Eq)]
pub(crate) struct Look {
  pub(crate) ink: u32,
  pub(crate) paper: u32,
}

pub(crate) struct Fonts {
  /// Plain, bold, leaning and both: with letters of one width, and for words.
  code: [CFRetained<CTFont>; 4],
  words: [CFRetained<CTFont>; 4],
  large: CFRetained<CTFont>,
  /// How wide each letter of words is, plain, bold and large, in the unit of the window.
  pub(crate) letters: HashMap<char, [u16; 3]>,
  /// The width of a sign, the height of a row and where its letters stand over its lower end, in points that are whole pixels.
  pub(crate) column: f64,
  pub(crate) row: f64,
  base: f64,
  pub(crate) scale: f64,
}

/// A row as it stands on a screen.
pub(crate) struct Drawn {
  pub(crate) image: Option<CFRetained<CGImage>>,
  pub(crate) runs: Vec<Run>,
  pub(crate) wide: f64,
  /// Where the caret stands in it, and on which ground.
  pub(crate) caret: Option<(f64, u32)>,
  /// It has the place of a picture that nobody gave yet.
  pub(crate) misses: bool,
}

/// The sign that stands for a part of a picture. Behind it stand the marks of its row and of its column there, and its ink is the number of the picture.
const SEAT: char = '\u{10eeee}';

pub(crate) type Pictures = HashMap<u32, Picture>;

/// A picture over so many columns and rows. `marks` has each mark at the place for which it stands.
pub(crate) struct Picture { image: CFRetained<CGImage>, wide: usize, high: usize, marks: String }

impl Picture {
  pub(crate) fn new(bytes: &[u8], [wide, high]: [usize; 2], marks: &str) -> Option<Self> {
    let data = CGDataProvider::with_cf_data(Some(&CFData::from_bytes(bytes)))?;
    // SAFETY: no list of colors is given, so none can be too short.
    let image = unsafe { CGImage::with_png_data_provider(Some(&data), ptr::null(), true, CGColorRenderingIntent::RenderingIntentDefault) }?;
    Some(Self { image, wide, high, marks: marks.to_owned() })
  }
}

impl Fonts {
  /// From a font with letters of one width and its bold one, those for words and the one for headings, for a screen with so many pixels in a point.
  pub(crate) fn new([plain, bold, words, strong, large]: [CFRetained<CTFont>; 5], scale: f64) -> Self {
    let whole = |points: f64| (points * scale).round() / scale;
    let leans = |font: &CFRetained<CTFont>| {
      let lean = CTFontSymbolicTraits::TraitItalic;
      // SAFETY: no matrix is given, so the font keeps its own.
      unsafe { font.copy_with_symbolic_traits(0.0, ptr::null(), lean, lean) }.unwrap_or_else(|| font.clone())
    };
    let column = advance(&plain, '0').unwrap_or(8.0);
    // Digits below each other stand so in every row.
    let units = |font, sign: char| advance(font, if sign.is_ascii_digit() { '0' } else { sign }).map(|points| (points * UNIT).round() as u16);
    let letters = LETTERS.into_iter().flatten().filter_map(|sign| Some((sign, [units(&words, sign)?, units(&strong, sign)?, units(&large, sign)?]))).collect();
    // SAFETY: the font is one.
    let [up, down] = [CTFont::ascent, CTFont::descent].map(|of| unsafe { of(&words) });
    let row = ((up + down) * AIR).round();
    Self { code: [plain.clone(), bold.clone(), leans(&plain), leans(&bold)], words: [words.clone(), strong.clone(), leans(&words), leans(&strong)], large, letters, column: whole(column), row, base: whole((row - up - down) / 2.0 + down), scale }
  }

  /// How wide a sign of a run is.
  fn wide(&self, run: &Run, sign: &str) -> f64 {
    let own = || self.letters.get(&sign.chars().next()?).map(|[plain, bold, large]| points(usize::from(*if run.marks & LARGE != 0 { large } else if run.marks & BOLD != 0 { bold } else { plain })));
    if run.reads() { own().unwrap_or(self.column) } else { points(run.wide) }
  }

  /// How wide a run is in all. A gap is so wide as it says.
  pub(crate) fn span(&self, run: &Run) -> f64 { if run.text.is_empty() { points(run.wide) } else { run.cut().map(|sign| self.wide(run, sign)).sum() } }

  fn font(&self, run: &Run) -> &CTFont {
    let marks = run.marks;
    if run.reads() && marks & LARGE != 0 { return &self.large }
    let [plain, bold, leans, both] = if run.reads() { &self.words } else { &self.code };
    match (marks & BOLD != 0, marks & ITALIC != 0) { (false, false) => plain, (true, false) => bold, (false, true) => leans, (true, true) => both }
  }

  /// Draws a row on a ground of its own, so that one that lies over others hides them.
  pub(crate) fn draw(&self, runs: Vec<Run>, look: Look, pictures: &Pictures) -> Drawn {
    let wide = self.whole(runs.iter().map(|run| self.span(run)).sum());
    let mut drawn = Drawn { image: None, runs, wide, caret: None, misses: false };
    let Some(to) = canvas(wide * self.scale, self.row * self.scale) else { return drawn };
    CGContext::scale_ctm(Some(&to), self.scale, self.scale);
    // Smoothed letters are as heavy as bold ones on a dark ground.
    CGContext::set_should_smooth_fonts(Some(&to), false);
    self.grounds(&to, &drawn.runs, look);
    let (mut x, mut rest) = (0.0, &*drawn.runs);
    while let [run, ..] = rest {
      if run.marks & CARET != 0 { drawn.caret = Some((x, own(run.paper, look.paper))) }
      let took = if run.text.starts_with(SEAT) {
        let part = self.picture(&to, rest, x, pictures);
        drawn.misses |= part.is_none();
        part.unwrap_or(1)
      } else {
        self.run(&to, run, x, look);
        1
      };
      let (done, after) = rest.split_at(took.min(rest.len()));
      x += done.iter().map(|run| self.span(run)).sum::<f64>();
      rest = after;
    }
    drawn.image = CGBitmapContextCreateImage(Some(&to));
    drawn
  }

  /// What lies under these runs. Under code in a sentence and a few words it is round and a little wider.
  fn grounds(&self, to: &CGContext, runs: &[Run], look: Look) {
    let paper = |run: &Run| inks(run, look).1;
    let (mut x, mut below, mut round) = (0.0, look.paper, Vec::new());
    for part in runs.chunk_by(|one, next| paper(one) == paper(next)) {
      let (left, ink) = (self.whole(x), part.first().map_or(below, paper));
      x += part.iter().map(|run| self.span(run)).sum::<f64>();
      let wide = self.whole(x) - left;
      let row = |run: &Run| if run.text.is_empty() { points(run.wide) >= 3.0 * self.column } else { run.reads() && wide > 30.0 * self.column };
      if ink != below && ink != look.paper && part.len() < runs.len() && part.iter().any(|run| !run.text.is_empty()) && !part.iter().any(row) { round.push((ink, [left - 1.5, 2.5, wide + 3.0, self.row - 5.0])) } else { below = ink }
      fills(to, below, [left, 0.0, wide, self.row]);
    }
    for (ink, place) in round { rounds(to, ink, place, 4.0) }
  }

  /// Draws what these signs hold of a picture, and says how many stand beside each other. None when nobody gave it yet.
  fn picture(&self, to: &CGContext, runs: &[Run], x: f64, pictures: &Pictures) -> Option<usize> {
    let first = runs.first()?;
    // Over the 24 bits of a color stands that there is one.
    let picture = pictures.get(&(first.ink & 0x00ff_ffff))?;
    let mut marks = first.text.chars().skip(1).map(|mark| picture.marks.chars().position(|one| one == mark));
    let (row, column) = (marks.next()??, marks.next()??);
    let (each, start) = (points(first.wide), |run: &Run| (run.ink, run.text.chars().nth(1)));
    let many = runs.iter().take_while(|one| start(one) == start(first)).count();
    let (wide, high) = (picture.wide as f64 * each, picture.high as f64 * self.row);
    let (across, down) = (CGImage::width(Some(&picture.image)) as f64, CGImage::height(Some(&picture.image)) as f64);
    let part = (wide / across).min(high / down);
    let (left, low) = (x - column as f64 * each + (wide - across * part) / 2.0, (row + 1) as f64 * self.row - high + (high - down * part) / 2.0);
    CGContext::save_g_state(Some(to));
    CGContext::clip_to_rect(Some(to), rect([x, 0.0, many as f64 * each, self.row]));
    CGContext::draw_image(Some(to), rect([left, low, across * part, down * part]), Some(&picture.image));
    CGContext::restore_g_state(Some(to));
    Some(many)
  }

  fn run(&self, to: &CGContext, run: &Run, x: f64, look: Look) {
    let (mut ink, paper) = inks(run, look);
    if run.marks & DIMMED != 0 { ink = between(ink, paper) }
    // A piece ends on a whole pixel, where the next one begins, or what is behind them shines through there.
    let left = self.whole(x);
    let wide = self.whole(x + self.span(run)) - left;
    // The air above a plate or below it is one half of a round ground.
    let half = self.whole(self.row / 2.0);
    for (sign, low) in [('▄', half - self.row), ('▀', half)] {
      if run.text.len() > 8 && run.text.chars().all(|one| one == sign) { return rounds(to, ink, [left, low, wide, self.row], 8.0) }
    }
    CGContext::set_fill_color_with_color(Some(to), Some(&color(ink)));
    let font = self.font(run);
    let (mut glyphs, mut places, mut end) = (Vec::new(), Vec::new(), x);
    for sign in run.cut() {
      let (x, each) = (end, self.wide(run, sign));
      end += each;
      let mut all = sign.chars();
      let one = all.next().filter(|_| all.next().is_none());
      if sign == " " || one.is_some_and(|one| self.shape(to, one, ink, [x, each])) { continue }
      match one.and_then(|one| glyph(font, one)) {
        Some(glyph) => {
          let short = one.filter(|one| run.reads() && one.is_ascii_digit()).and_then(|one| advance(font, one)).map_or(0.0, |own| (each - own) / 2.0);
          glyphs.push(glyph);
          places.push(CGPoint { x: x + short, y: self.base });
        }
        None => self.other(to, font, sign, ink, [x, each]),
      }
    }
    if let (Some(first), Some(place)) = (glyphs.first_mut(), places.first_mut()) {
      let (first, place) = (NonNull::from(first), NonNull::from(place));
      CGContext::set_text_matrix(Some(to), PLAIN);
      // SAFETY: both lists have as many entries as are counted here, since each step adds one to both.
      unsafe { font.draw_glyphs(first, place, glyphs.len(), to) };
    }
    if run.marks & UNDER != 0 { fills(to, ink, [left, (self.base - 3.0).max(0.0), wide, 1.0]) }
    if run.marks & STRIKE != 0 { fills(to, ink, [left, self.base + 4.0, wide, 1.0]) }
  }

  /// A sign that the font has not: that of another font, no wider than its place, and in its middle.
  fn other(&self, to: &CGContext, font: &CTFont, sign: &str, ink: u32, [x, each]: [f64; 2]) {
    let Some(line) = line(font, sign, ink) else { return };
    // SAFETY: no place is given for what is not asked.
    let wide = unsafe { line.typographic_bounds(ptr::null_mut(), ptr::null_mut(), ptr::null_mut()) };
    let fit = if wide > each { each / wide } else { 1.0 };
    CGContext::set_text_matrix(Some(to), CGAffineTransform { a: fit, d: fit, ..PLAIN });
    CGContext::set_text_position(Some(to), x + (each - wide * fit) / 2.0, self.base);
    // SAFETY: the line and the context are whole.
    unsafe { line.draw(to) };
  }

  pub(crate) fn whole(&self, at: f64) -> f64 { (at * self.scale).round() / self.scale }

  /// Blocks and lines are drawn, so that they meet whatever the font and the height of a row are.
  fn shape(&self, to: &CGContext, sign: char, ink: u32, [x, each]: [f64; 2]) -> bool {
    let code = u32::from(sign);
    // Its left, lower, right and upper edge, in eighths of its place.
    let [left, low, right, top] = match code {
      0x2580 => [0, 4, 8, 8],
      0x2581..=0x2588 => [0, 0, 8, code - 0x2580],
      0x2589..=0x258f => [0, 0, 0x2590 - code, 8],
      0x2590 => [4, 0, 8, 8],
      0x2594 => [0, 7, 8, 8],
      0x2595 => [7, 0, 8, 8],
      _ => return self.lines(to, sign, ink, [x, each]),
    };
    let [left, right] = [left, right].map(|edge| self.whole(x + each * f64::from(edge) / 8.0));
    let [low, top] = [low, top].map(|edge| self.whole(self.row * f64::from(edge) / 8.0));
    fills(to, ink, [left, low, (right - left).max(1.0 / self.scale), (top - low).max(1.0 / self.scale)]);
    true
  }

  /// A sign of a frame: how thick its arm is to the left, to the right, up and down.
  fn lines(&self, to: &CGContext, sign: char, ink: u32, [x, each]: [f64; 2]) -> bool {
    let arms = match sign {
      '─' => [1, 1, 0, 0], '━' => [2, 2, 0, 0], '│' => [0, 0, 1, 1], '┃' => [0, 0, 2, 2],
      '┌' | '╭' => [0, 1, 0, 1], '┐' | '╮' => [1, 0, 0, 1], '└' | '╰' => [0, 1, 1, 0], '┘' | '╯' => [1, 0, 1, 0],
      '├' => [0, 1, 1, 1], '┤' => [1, 0, 1, 1], '┬' => [1, 1, 0, 1], '┴' => [1, 1, 1, 0], '┼' => [1, 1, 1, 1], '┿' => [2, 2, 1, 1],
      _ => return false,
    };
    let (middle, center, row) = (self.whole(x + each / 2.0 - 0.5), self.whole(self.row / 2.0 - 0.5), self.row);
    let [left, right, up, down] = arms.map(f64::from);
    for arm in [[x, center, middle + 1.0 - x, left], [middle, center, x + each - middle, right], [middle, center, up, row - center], [middle, 0.0, down, center + 1.0]] { fills(to, ink, arm) }
    true
  }
}

const PLAIN: CGAffineTransform = CGAffineTransform { a: 1.0, b: 0.0, c: 0.0, d: 1.0, tx: 0.0, ty: 0.0 };

/// This color, or that of the face where the window names none.
fn own(color: u32, or: u32) -> u32 { if matches!(color, 0 | OPEN) { or } else { color } }

/// The ink of a run and what lies under it.
fn inks(run: &Run, look: Look) -> (u32, u32) {
  let (ink, paper) = (own(run.ink, look.ink), own(run.paper, look.paper));
  if run.marks & REVERSE != 0 { (paper, ink) } else { (ink, paper) }
}

pub(crate) fn rect([x, y, width, height]: [f64; 4]) -> CGRect { CGRect { origin: CGPoint { x, y }, size: CGSize { width, height } } }

pub(crate) fn points(units: usize) -> f64 { units as f64 / UNIT }

/// The letters that words are written with, and what stands between them. All else takes columns, as a dot in the middle.
const LETTERS: [RangeInclusive<char>; 6] = [' '..='~', '\u{a1}'..='\u{b6}', '\u{b8}'..='\u{17f}', '\u{370}'..='\u{4ff}', '\u{1e00}'..='\u{1fff}', '\u{2013}'..='\u{2021}'];

fn advance(font: &CTFont, sign: char) -> Option<f64> {
  let one = glyph(font, sign)?;
  // SAFETY: one glyph is given and counted, and no place for its width.
  Some(unsafe { font.advances_for_glyphs(CTFontOrientation::Horizontal, NonNull::from(&one), ptr::null_mut(), 1) })
}

/// The glyph of a sign in this font, where it has one.
fn glyph(font: &CTFont, sign: char) -> Option<u16> {
  let (mut units, mut glyphs) = ([0; 2], [0; 2]);
  let many = sign.encode_utf16(&mut units).len();
  // SAFETY: both lists have two places, and a sign takes one or two.
  let found = unsafe { font.glyphs_for_characters(NonNull::from(&mut units).cast(), NonNull::from(&mut glyphs).cast(), many.cast_signed()) };
  found.then_some(glyphs[0])
}

fn line(font: &CTFont, text: &str, ink: u32) -> Option<CFRetained<CTLine>> {
  let color = color(ink);
  // SAFETY: both names stand for as long as the program does.
  let names: [&CFType; 2] = unsafe { [kCTFontAttributeName.as_ref(), kCTForegroundColorAttributeName.as_ref()] };
  let looks = CFDictionary::<CFType, CFType>::from_slices(&names, &[font.as_ref(), color.as_ref()]);
  // SAFETY: the keys and values are those that CoreText knows.
  let said = unsafe { CFAttributedString::new(None, Some(&CFString::from_str(text)), Some(looks.as_opaque())) }?;
  // SAFETY: the text is whole.
  Some(unsafe { CTLine::with_attributed_string(&said) })
}

/// A color of 24 bits, whatever stands over them.
pub(crate) fn color(hex: u32) -> CFRetained<CGColor> {
  let [_, red, green, blue] = hex.to_be_bytes().map(|part| f64::from(part) / 255.0);
  CGColor::new_srgb(red, green, blue, 1.0)
}

fn between(one: u32, two: u32) -> u32 { (one & 0xfe_fefe) / 2 + (two & 0xfe_fefe) / 2 }

fn fills(to: &CGContext, ink: u32, place: [f64; 4]) {
  CGContext::set_fill_color_with_color(Some(to), Some(&color(ink)));
  CGContext::fill_rect(Some(to), rect(place));
}

/// A ground with round corners.
fn rounds(to: &CGContext, ink: u32, place: [f64; 4], round: f64) {
  let round = round.min(place[2] / 2.0);
  // SAFETY: no matrix is given, so none can be wrong.
  let path = unsafe { CGPath::with_rounded_rect(rect(place), round, round, ptr::null()) };
  CGContext::set_fill_color_with_color(Some(to), Some(&color(ink)));
  CGContext::add_path(Some(to), Some(&path));
  CGContext::fill_path(Some(to));
}

/// A place to draw in, of so many pixels, with none where nothing is to be seen.
fn canvas(wide: f64, high: f64) -> Option<CFRetained<CGContext>> {
  // SAFETY: the name stands for as long as the program does.
  let colors = CGColorSpace::with_name(Some(unsafe { kCGColorSpaceSRGB }))?;
  // SAFETY: with no memory given the context makes its own, of the size that these numbers ask.
  unsafe { CGBitmapContextCreate(ptr::null_mut(), wide.ceil() as usize, high.ceil() as usize, 8, 0, Some(&colors), SCREEN) }
}
