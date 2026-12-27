//! view: a page in a window of the Mac, and what a hand, an input method and a reader of the screen do there.
use crate::{app, child::{Child, Says}, page::{Face, Kind, Told, decoded}, text::{Fonts, Look, UNIT, color}};
use objc2::{AnyThread as _, DefinedClass as _, Message as _, MainThreadMarker, MainThreadOnly, define_class, msg_send, rc::Retained, runtime::{AnyObject, NSObjectProtocol, ProtocolObject, Sel}};
use objc2_app_kit::{NSAccessibility as _, NSAccessibilityElement, NSAppearanceCustomization as _, NSAppearanceNameAqua, NSAppearanceNameDarkAqua, NSApplication, NSColor, NSCursor, NSDragOperation, NSDraggingDestination, NSDraggingInfo, NSEvent, NSEventModifierFlags as Held, NSEventPhase, NSFont, NSFontWeightRegular, NSFontWeightSemibold, NSMenuItem, NSPasteboard, NSPasteboardTypeFileURL, NSPasteboardTypeString, NSRequestUserAttentionType, NSTextInputClient, NSTrackingArea, NSTrackingAreaOptions, NSView, NSWindowDelegate};
use objc2_core_foundation::CFRetained;
use objc2_core_text::CTFont;
use objc2_foundation::{NSArray, NSAttributedString, NSNotFound, NSNotification, NSPoint, NSRange, NSRect, NSSize, NSString, NSURL};
use objc2_quartz_core::CALayer;
use serde_json::{Value, json};
use std::{cell::{Cell, RefCell, RefMut}, fmt::Write as _, path::PathBuf, ptr::NonNull, time::Duration};

/// The colors of the face when it is dark and when it is light.
const DARK: Look = Look { ink: 0x00e8_e6e3, paper: 0x001c_1b1a };
const LIGHT: Look = Look { ink: 0x0026_2420, paper: 0x00fb_faf8 };
/// The size of the letters in points until he sets another.
const SIZE: f64 = 12.0;
/// The keys that have a name, by their numbers.
pub const KEYS: [(u16, &str); 27] = [
  (36, "enter"), (76, "enter"), (48, "tab"), (53, "esc"), (51, "backspace"), (117, "delete"), (123, "left"), (124, "right"), (125, "down"), (126, "up"),
  (115, "home"), (119, "end"), (116, "pageup"), (121, "pagedown"), (49, "space"), (122, "f1"), (120, "f2"), (99, "f3"), (118, "f4"), (96, "f5"), (97, "f6"),
  (98, "f7"), (100, "f8"), (101, "f9"), (109, "f10"), (103, "f11"), (111, "f12"),
];

/// What can be held with a key, as its name says it.
pub const HELD: [(Held, &str); 4] = [(Held::Control, "ctrl+"), (Held::Option, "alt+"), (Held::Command, "super+"), (Held::Shift, "shift+")];

/// What his hand did that the next event goes on with.
struct Hand {
  /// What he typed since his last key that is no letter, so that the menu of accents can take a letter back. The system counts it in these units.
  typed: Vec<u16>,
  /// What the wheel turned of a row where nothing glides, and how often it turned.
  turned: (f64, usize),
  cursor: Retained<NSCursor>,
}

pub(crate) struct Ivars {
  number: usize,
  program: PathBuf,
  /// None once it is over, and this view says why. Enter begins another.
  child: RefCell<Option<Child>>,
  face: RefCell<Face>,
  hand: RefCell<Hand>,
  /// The session in it, by its id.
  session: RefCell<String>,
  /// How often it began and showed no page.
  tries: Cell<usize>,
  /// He closed it, and it goes once his draft is kept.
  ends: Cell<bool>,
}

define_class!(
  // SAFETY: an NSView asks nothing of those below it, and this one has no `Drop`.
  #[unsafe(super(NSView))]
  #[thread_kind = MainThreadOnly]
  #[ivars = Ivars]
  pub(crate) struct View;

  unsafe impl NSObjectProtocol for View {}

  impl View {
    #[unsafe(method(isFlipped))]
    fn flipped(&self) -> bool { true }
    #[unsafe(method(acceptsFirstResponder))]
    fn takes_keys(&self) -> bool { true }

    #[unsafe(method(setFrameSize:))]
    fn sized(&self, size: NSSize) {
      // SAFETY: the view above has this method, with this argument.
      let _: () = unsafe { msg_send![super(self), setFrameSize: size] };
      self.room();
    }

    #[unsafe(method(viewDidChangeBackingProperties))]
    fn scaled(&self) { self.dressed() }
    #[unsafe(method(viewDidChangeEffectiveAppearance))]
    fn turned(&self) { self.dressed() }

    #[unsafe(method(updateTrackingAreas))]
    fn tracks(&self) {
      for old in &self.trackingAreas() { self.removeTrackingArea(&old) }
      let how = NSTrackingAreaOptions::MouseMoved | NSTrackingAreaOptions::CursorUpdate | NSTrackingAreaOptions::ActiveInKeyWindow | NSTrackingAreaOptions::InVisibleRect;
      // SAFETY: the owner is this view, which outlives its area, and no other thing is given.
      let area = unsafe { NSTrackingArea::initWithRect_options_owner_userInfo(NSTrackingArea::alloc(), self.bounds(), how, Some(self), None) };
      self.addTrackingArea(&area);
    }

    #[unsafe(method(cursorUpdate:))]
    fn points_at(&self, _event: &NSEvent) { self.his().cursor.set() }
    #[unsafe(method(mouseMoved:))]
    fn moved(&self, event: &NSEvent) { self.hand("move", event) }
    #[unsafe(method(mouseDown:))]
    fn pressed(&self, event: &NSEvent) { if self.is_over() { self.begins() } else { self.hand(if event.modifierFlags().contains(Held::Control) { "menu" } else { "down" }, event) } }
    #[unsafe(method(mouseDragged:))]
    fn dragged(&self, event: &NSEvent) { self.hand("drag", event) }
    #[unsafe(method(mouseUp:))]
    fn left(&self, event: &NSEvent) { self.hand("up", event) }
    #[unsafe(method(rightMouseDown:))]
    fn asks(&self, event: &NSEvent) { self.hand("menu", event) }
    #[unsafe(method(otherMouseDown:))]
    fn side(&self, event: &NSEvent) { match event.buttonNumber() { 3 => self.says("key", "back"), 4 => self.says("key", "forward"), _ => {} } }

    #[unsafe(method(scrollWheel:))]
    fn scrolls(&self, event: &NSEvent) {
      let (at, mut face, mut hand) = (self.own(event), self.face(), self.his());
      // A wheel with steps goes three rows for each.
      let by = event.scrollingDeltaY() * if event.hasPreciseScrollingDeltas() { face.fonts.row.recip() } else { 3.0 };
      let all = hand.turned.0 + by;
      let rows = if face.talks(at).is_some() { face.glides(|glide, beside| glide.turns(by, beside)) } else { all.trunc() };
      hand.turned = (all.fract(), hand.turned.1 + 1);
      drop((face, hand));
      if rows != 0.0 { self.points(if rows > 0.0 { "wheelup" } else { "wheeldown" }, at, &rows.abs().to_string()) }
      if !event.phase().intersects(NSEventPhase::MayBegin | NSEventPhase::Began | NSEventPhase::Changed | NSEventPhase::Stationary) { self.rests(0) }
    }

    #[unsafe(method(keyDown:))]
    fn key(&self, event: &NSEvent) {
      let composes = self.face().composed().is_some();
      match named(event).filter(|_| !composes) {
        Some(name) => self.asks_by(&name),
        // What writes a sign goes through the input methods, which can compose it out of several keys.
        None => self.interpretKeyEvents(&NSArray::from_slice(&[event])),
      }
    }
    #[unsafe(method(keyUp:))]
    fn released(&self, event: &NSEvent) {
      let sign = || event.characters().map(|text| text.to_string());
      if let Some(name) = named(event).or_else(sign) { self.says("release", if name == " " { "space" } else { &name }) }
    }

    /// An entry of a menu goes the way of its key.
    #[unsafe(method(sends:))]
    fn sends(&self, from: &NSMenuItem) {
      let key = from.keyEquivalent().to_string();
      let low = key.to_lowercase();
      self.asks_by(&format!("super+{}{low}", if low == key { "" } else { "shift+" }));
    }

    #[unsafe(method_id(accessibilityChildren))]
    fn children(&self) -> Option<Retained<NSArray<Part>>> { Some(NSArray::from_retained_slice(&self.parts())) }
    #[unsafe(method_id(accessibilityFocusedUIElement))]
    fn focused(&self) -> Option<Retained<Part>> { self.parts().into_iter().find(|part| part.ivars().kind == Kind::Input) }
  }

  unsafe impl NSDraggingDestination for View {
    #[unsafe(method(draggingEntered:))]
    fn drags(&self, _from: &ProtocolObject<dyn NSDraggingInfo>) -> NSDragOperation { NSDragOperation::Copy }
    #[unsafe(method(performDragOperation:))]
    fn drops(&self, from: &ProtocolObject<dyn NSDraggingInfo>) -> bool { files(&from.draggingPasteboard()).is_some_and(|text| { self.says("paste", &text); true }) }
  }

  unsafe impl NSWindowDelegate for View {
    #[unsafe(method(windowDidBecomeKey:))]
    fn comes(&self, _said: &NSNotification) { self.says("focused", "yes"); self.badge("") }
    #[unsafe(method(windowDidResignKey:))]
    fn goes(&self, _said: &NSNotification) { self.says("focused", "") }
    #[unsafe(method(windowShouldClose:))]
    fn closes(&self, _window: &AnyObject) -> bool { self.is_over() || { self.ends(); false } }
    #[unsafe(method(windowWillClose:))]
    fn closed(&self, _said: &NSNotification) { app::gone(self.ivars().number) }
  }

  unsafe impl NSTextInputClient for View {
    #[unsafe(method(insertText:replacementRange:))]
    fn types(&self, text: &AnyObject, over: NSRange) {
      self.face().composes(None);
      let mut typed = self.his().typed.clone();
      let gone = typed.split_off(over.location.min(typed.len()));
      for _ in String::from_utf16_lossy(&gone).chars() { self.says("key", "backspace") }
      let text = words(text);
      self.says("type", &text);
      typed.extend(text.encode_utf16());
      self.his().typed = typed;
    }
    #[unsafe(method(doCommandBySelector:))]
    fn command(&self, _what: Sel) {}
    #[unsafe(method(setMarkedText:selectedRange:replacementRange:))]
    fn composes(&self, text: &AnyObject, _chosen: NSRange, _over: NSRange) { self.face().composes(Some(words(text)).filter(|text| !text.is_empty())) }
    #[unsafe(method(unmarkText))]
    fn takes_marked(&self) {
      let text = self.face().composed().map(str::to_owned);
      self.face().composes(None);
      if let Some(text) = text { self.says("type", &text) }
    }
    #[unsafe(method(selectedRange))]
    fn chosen(&self) -> NSRange { NSRange { location: self.typed(), length: 0 } }
    #[unsafe(method(markedRange))]
    fn marked(&self) -> NSRange { self.face().composed().map_or(NONE, |text| NSRange { location: self.typed(), length: text.encode_utf16().count() }) }
    #[unsafe(method(hasMarkedText))]
    fn has_marked(&self) -> bool { self.face().composed().is_some() }
    #[unsafe(method_id(attributedSubstringForProposedRange:actualRange:))]
    fn part(&self, asked: NSRange, _actual: *mut NSRange) -> Option<Retained<NSAttributedString>> {
      let hand = self.his();
      let part = hand.typed.get(asked.location..asked.location.saturating_add(asked.length));
      part.map(|part| NSAttributedString::from_nsstring(&NSString::from_str(&String::from_utf16_lossy(part))))
    }
    #[unsafe(method_id(validAttributesForMarkedText))]
    fn looks(&self) -> Retained<NSArray<NSString>> { NSArray::new() }
    #[unsafe(method(firstRectForCharacterRange:actualRange:))]
    fn seat(&self, _at: NSRange, _actual: *mut NSRange) -> NSRect { self.on_glass(self.face().caret()) }
    #[unsafe(method(characterIndexForPoint:))]
    fn letter(&self, _at: NSPoint) -> usize { NSNotFound as usize }
  }
);

pub(crate) struct Of { view: Retained<View>, kind: Kind, middle: NSPoint }

define_class!(
  // SAFETY: an element asks nothing of those below it, and this one has no `Drop`.
  #[unsafe(super(NSAccessibilityElement))]
  #[thread_kind = MainThreadOnly]
  #[ivars = Of]
  pub(crate) struct Part;

  impl Part {
    #[unsafe(method(accessibilityPerformPress))]
    fn press(&self) -> bool {
      for what in ["down", "up"] { self.ivars().view.points(what, self.ivars().middle, "") }
      true
    }
  }
);

const NONE: NSRange = NSRange { location: NSNotFound as usize, length: 0 };

/// The name of a key that writes no sign, behind what is held with it.
fn named(event: &NSEvent) -> Option<String> {
  let held = event.modifierFlags();
  let own = KEYS.iter().find(|(code, _)| *code == event.keyCode()).map(|(_, name)| (*name).to_owned());
  // Option with a letter writes a sign of its own on each keyboard, so it is no key.
  let writes = !held.intersects(Held::Control | Held::Command) && own.as_deref().is_none_or(|name| name == "space");
  if writes { return None }
  let name = own.or_else(|| Some(event.charactersIgnoringModifiers()?.to_string().to_lowercase()).filter(|name| !name.is_empty()))?;
  Some(HELD.into_iter().filter(|(flag, _)| held.contains(*flag)).map(|(_, word)| word).chain([&*name]).collect())
}

fn words(text: &AnyObject) -> String {
  text.downcast_ref::<NSString>().map(ToString::to_string).or_else(|| text.downcast_ref::<NSAttributedString>().map(|text| text.string().to_string())).unwrap_or_default()
}

/// A file and a text, as a clipboard names them.
fn kinds() -> [&'static NSString; 2] {
  // SAFETY: both names stand for as long as the program does.
  unsafe { [NSPasteboardTypeFileURL, NSPasteboardTypeString] }
}

/// The paths of files in this clipboard, as a terminal writes them. None when it holds none.
fn files(board: &NSPasteboard) -> Option<String> {
  let mut paths = String::new();
  for one in &board.pasteboardItems()? {
    let Some(path) = one.stringForType(kinds()[0]).and_then(|url| NSURL::URLWithString(&url)?.path()) else { continue };
    for sign in path.to_string().chars() { write!(paths, "{}{sign}", if sign.is_alphanumeric() || "/._-+,:@%".contains(sign) { "" } else { "\\" }).unwrap_or_default() }
    paths.push(' ');
  }
  Some(paths.trim_end_matches(' ').to_owned()).filter(|paths| !paths.is_empty())
}

fn size() -> f64 { Some(app::kept().doubleForKey(&NSString::from_str("letters"))).filter(|size| *size > 0.0).unwrap_or(SIZE) }
fn letters(size: f64) {
  app::kept().setDouble_forKey(size.clamp(8.0, 32.0), &NSString::from_str("letters"));
  for view in app::windows() { view.dressed() }
}

fn fonts(size: f64, scale: f64) -> Fonts {
  // SAFETY: both numbers stand for as long as the program does.
  let (plain, bold) = unsafe { (NSFontWeightRegular, NSFontWeightSemibold) };
  let words = |more, weight| NSFont::monospacedDigitSystemFontOfSize_weight(size + more, weight);
  Fonts::new([NSFont::monospacedSystemFontOfSize_weight(size, plain), NSFont::monospacedSystemFontOfSize_weight(size, bold), words(2.0, plain), words(2.0, bold), words(6.0, bold)].map(|font| {
    // SAFETY: an NSFont is a CTFont too: Apple calls the two toll-free bridged, and this one lives until it was counted again.
    unsafe { CFRetained::retain(NonNull::from(&*font).cast::<CTFont>()) }
  }), scale)
}

impl View {
  /// What shows this session by this furb. An empty name is the one in which he spoke last.
  pub(crate) fn new(number: usize, program: PathBuf, session: String, frame: NSRect, main: MainThreadMarker) -> Retained<Self> {
    let whole = CALayer::layer();
    whole.setGeometryFlipped(true);
    let hand = Hand { typed: Vec::new(), turned: (0.0, 0), cursor: NSCursor::arrowCursor() };
    let face = Face::new(fonts(size(), 2.0), DARK, 2.0, whole.clone());
    let ivars = Ivars { number, program, child: RefCell::new(None), face: RefCell::new(face), hand: RefCell::new(hand), session: RefCell::new(session), tries: Cell::new(0), ends: Cell::new(false) };
    // SAFETY: this is how a view begins.
    let own: Retained<Self> = unsafe { msg_send![super(Self::alloc(main).set_ivars(ivars)), initWithFrame: frame] };
    own.setLayer(Some(&whole));
    own.setWantsLayer(true);
    own.registerForDraggedTypes(&NSArray::from_slice(&kinds()[..1]));
    own.dressed();
    own.begins();
    own
  }

  fn face(&self) -> RefMut<'_, Face> { self.ivars().face.borrow_mut() }
  fn his(&self) -> RefMut<'_, Hand> { self.ivars().hand.borrow_mut() }
  fn is_over(&self) -> bool { self.ivars().child.borrow().is_none() }
  fn typed(&self) -> usize { self.his().typed.len() }
  pub(crate) fn number(&self) -> usize { self.ivars().number }
  pub(crate) fn session(&self) -> String { self.ivars().session.borrow().clone() }

  fn begins(&self) {
    let (number, tries) = (self.number(), self.ivars().tries.get());
    self.ivars().tries.set(tries + 1);
    let session = if tries == 0 { self.session() } else { String::new() };
    self.ivars().child.replace(Some(Child::begin(&self.ivars().program, &session, move |said| app::later(number, Duration::ZERO, move |view| view.hears(said)))));
  }

  /// Lets go of the window behind it, which keeps his draft. Then this one closes, or at once when nothing stands behind it.
  pub(crate) fn ends(&self) {
    self.ivars().ends.set(true);
    if self.is_over() { return self.shuts() }
    if let Some(child) = &mut *self.ivars().child.borrow_mut() { child.closes() }
    app::later(self.number(), app::ENDS, Self::shuts);
  }

  fn shuts(&self) { if let Some(window) = self.window().filter(|_| self.ivars().ends.get()) { window.close() } }

  /// Does what a key asks: a few are of this app, and the widgets take each other one.
  fn asks_by(&self, key: &str) {
    match key {
      // The menu has the sign of that key with shift.
      "super++" | "super+=" => letters(size() + 1.0),
      "super+-" => letters(size() - 1.0),
      "super+0" => letters(SIZE),
      _ if self.is_over() => if key == "enter" { self.begins() },
      "super+v" => {
        let board = NSPasteboard::generalPasteboard();
        let text = || board.stringForType(kinds()[1]).map(|text| text.to_string());
        // With no text in it there can be an image, which the widgets take by that key.
        match files(&board).or_else(text) { Some(text) => self.says("paste", &text), None => self.says("key", "ctrl+v") }
      }
      _ => self.says("key", key),
    }
  }

  fn say(&self, line: &Value) { if let Some(child) = &*self.ivars().child.borrow() { child.says(line) } }
  fn says(&self, what: &str, text: &str) {
    if what != "release" { self.his().typed.clear() }
    self.say(&json!({"what": what, "text": text}));
  }

  fn own(&self, event: &NSEvent) -> NSPoint { self.convertPoint_fromView(event.locationInWindow(), None) }
  fn hand(&self, what: &str, event: &NSEvent) { self.points(what, self.own(event), "") }
  fn points(&self, what: &str, at: NSPoint, text: &str) {
    if what == "down" { self.his().typed.clear() }
    let at = self.face().talks(at).unwrap_or(at);
    let [x, y] = [at.x, at.y].map(|one| (one.max(0.0) * UNIT) as usize);
    self.say(&json!({"what": what, "at": [x, y], "text": text}));
  }

  /// Lets go of the talk, a step for each frame, until he turns it again.
  fn rests(&self, frames: u8) {
    let turns = self.his().turned.1;
    app::later(self.number(), Duration::from_millis(16), move |view| {
      let goes = || view.face().glides(|glide, _| glide.rests(frames));
      // A push can follow the end of a touch, and a wheel its last step.
      if view.his().turned.1 == turns && (frames < 4 || goes()) { view.rests(frames + 1) }
    });
  }

  fn room(&self) {
    let (size, face) = (self.bounds().size, self.face());
    let Fonts { column, row, .. } = face.fonts;
    let units = |points: f64| (points * UNIT) as usize;
    let pixels = |points: f64| (points * 2.0) as u16;
    // Half a row stays free below the last one.
    self.say(&json!({"room": {"wide": units(size.width), "high": (size.height / row - 0.5) as usize, "column": units(column), "row": units(row), "cell": [pixels(column), pixels(row)], "beyond": 16}}));
  }

  pub(crate) fn dressed(&self) {
    // SAFETY: both names stand for as long as the program does.
    let names = unsafe { [NSAppearanceNameAqua, NSAppearanceNameDarkAqua] };
    let dark = self.effectiveAppearance().bestMatchFromAppearancesWithNames(&NSArray::from_slice(&names)).is_some_and(|name| &*name == names[1]);
    let (look, scale) = (if dark { DARK } else { LIGHT }, self.window().map_or(2.0, |window| window.backingScaleFactor()));
    self.face().dressed(fonts(size(), scale), look, scale);
    if let Some(window) = self.window() {
      window.setBackgroundColor(NSColor::colorWithCGColor(&color(look.paper)).as_deref());
    }
    self.paper();
    self.spells();
    self.room();
  }

  /// Says how wide its letters are.
  fn spells(&self) { self.say(&json!({"letters": self.face().fonts.letters})) }

  fn paper(&self) { let paper = self.face().look.paper; self.says("paper", &format!("#{paper:06x}")) }

  fn hears(&self, said: Says) {
    match said {
      Says::Begins => { self.spells(); self.room() }
      Says::Shows(page) => { self.ivars().tries.set(0); self.face().shows(page); self.say(&json!({"shown": true})) }
      Says::Does(Value::String(name)) => if name == "asks" { for one in ["releases", "draws"] { self.says(one, "") } self.paper() },
      Says::Does(act) => for (kind, what) in act.as_object().into_iter().flatten() { self.does(kind, what) },
      Says::Ended(_) if self.ivars().ends.get() => self.shuts(),
      Says::Ended(why) if why.is_empty() => { self.ivars().ends.set(true); self.shuts() }
      // Its session can be gone since the last start. Then he gets the one in which he spoke last.
      Says::Ended(_) if self.ivars().tries.get() == 1 && !self.session().is_empty() => self.begins(),
      Says::Ended(why) => self.over(&why),
    }
  }

  /// Says in its place why no window stands there.
  fn over(&self, why: &str) {
    self.ivars().child.replace(None);
    self.ivars().tries.set(0);
    self.tells(&format!("{why}\n\nPress enter or click to begin again."));
  }
  fn tells(&self, text: &str) { self.face().says(text, self.bounds().size.width) }

  fn does(&self, kind: &str, what: &Value) {
    let text = what.as_str().unwrap_or_default();
    match kind {
      "title" => if let Some(window) = self.window() { window.setTitle(&NSString::from_str(text)) },
      "opens" => { self.ivars().session.replace(text.to_owned()); app::keeps() }
      "waits" => self.tells(text),
      "image" => if self.face().takes(what) { self.room() },
      "pointer" => {
        let cursor = match text { "text" => NSCursor::IBeamCursor(), "pointer" => NSCursor::pointingHandCursor(), _ => NSCursor::arrowCursor() };
        cursor.set();
        self.his().cursor = cursor;
      }
      "copy" => if let Some(text) = decoded(text) { copies(&String::from_utf8_lossy(&text)) },
      "leaves" if !text.is_empty() => {
        copies(text);
        self.ivars().ends.set(false);
        app::replies(false);
        self.over("What you wrote here could not be kept. It is in your clipboard now, so paste it where you need it.");
      }
      "notify" => if !self.window().is_some_and(|window| window.isKeyWindow()) {
        NSApplication::sharedApplication(self.mtm()).requestUserAttention(NSRequestUserAttentionType::InformationalRequest);
      },
      "status" => self.badge(if what.get(0).and_then(Value::as_str) == Some("blocked") { "?" } else { "" }),
      _ => {}
    }
  }

  /// A sign at the icon of the app while an agent asks him something.
  fn badge(&self, sign: &str) { NSApplication::sharedApplication(self.mtm()).dockTile().setBadgeLabel((!sign.is_empty()).then(|| NSString::from_str(sign)).as_deref()) }

  /// A place of the page as one of the screen.
  fn on_glass(&self, own: NSRect) -> NSRect { self.window().map_or(own, |window| window.convertRectToScreen(self.convertRect_toView(own, None))) }

  fn parts(&self) -> Vec<Retained<Part>> {
    let part = |Told { kind, text, place }: Told| {
      let middle = NSPoint { x: place.origin.x + place.size.width.min(20.0) / 2.0, y: place.mid().y };
      let (role, text) = (match kind { Kind::Press => "AXButton", Kind::Input => "AXTextArea", Kind::Text => "AXStaticText" }, NSString::from_str(&text));
      // SAFETY: this is how an element begins.
      let own: Retained<Part> = unsafe { msg_send![super(Part::alloc(self.mtm()).set_ivars(Of { view: self.retain(), kind, middle })), init] };
      // SAFETY: a view is a parent of elements.
      unsafe { own.setAccessibilityParent(Some(self)) };
      own.setAccessibilityRole(Some(&NSString::from_str(role)));
      // SAFETY: a text is one of the values that an element has.
      if kind == Kind::Press { own.setAccessibilityLabel(Some(&text)) } else { unsafe { own.setAccessibilityValue(Some(&text)) } }
      own.setAccessibilityFrame(self.on_glass(place));
      own
    };
    self.face().told().into_iter().map(part).collect()
  }
}

fn copies(text: &str) {
  let board = NSPasteboard::generalPasteboard();
  board.clearContents();
  board.setString_forType(&NSString::from_str(text), kinds()[1]);
}
