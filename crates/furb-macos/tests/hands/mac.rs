//! mac: the hand itself, by a timer for each step.
use block2::RcBlock;
use objc2::{ClassType as _, MainThreadMarker, MainThreadOnly as _, define_class, msg_send, rc::Retained, runtime::ProtocolObject};
use furb_macos::{KEYS, begins};
use objc2_app_kit::{NSAccessibility as _, NSAccessibilityElement, NSAppearance, NSAppearanceCustomization as _, NSAppearanceNameAqua, NSAppearanceNameDarkAqua, NSApplication, NSEvent, NSEventModifierFlags, NSEventType, NSPasteboard, NSWindow};
use objc2_core_graphics::{CGEvent, CGScrollEventUnit};
use objc2_foundation::{NSArray, NSNotFound, NSObject, NSPoint, NSRange, NSSize, NSString, NSTimer, NSURL};
use std::{cell::RefCell, collections::VecDeque, env, process::{self, Command}, time::Instant};

pub(crate) fn begin() {
  let mut words = env::args().skip(1);
  let Some(name) = words.next() else { return };
  then(1.0, Instant::now(), words.collect());
  begins(name.split(',').filter(|name| !name.is_empty()).map(str::to_owned).collect());
}

define_class!(
  /// What holds a file over the window.
  // SAFETY: an NSObject asks nothing of those below it, and this one has no `Drop`.
  #[unsafe(super(NSObject))]
  struct Held;

  impl Held {
    #[unsafe(method_id(draggingPasteboard))]
    fn held(&self) -> Retained<NSPasteboard> { board() }
  }
);

fn board() -> Retained<NSPasteboard> { NSPasteboard::pasteboardWithName(&NSString::from_str("furb-tried")) }

/// Plays the next step after so many seconds, the one before being done at `since`. A timer holds up no block of the main queue, by which the app waits for its windows.
fn then(after: f64, since: Instant, steps: VecDeque<String>) {
  let steps = RefCell::new(steps);
  let plays = RcBlock::new(move |_| {
    let mut rest = steps.take();
    let app = NSApplication::sharedApplication(MainThreadMarker::new().unwrap());
    let Some(step) = rest.pop_front() else { return app.terminate(None) };
    let (what, with) = step.split_once(' ').unwrap_or((&step, ""));
    let window = app.windows().firstObject().unwrap();
    let stands = told(&window);
    let waits = what == "until" && !stands.contains(with);
    if waits && since.elapsed().as_secs() > 40 { println!("{with} never came, and there stood\n{stands}"); process::exit(1) }
    if waits { rest.push_front(step.clone()) }
    then(if what == "wait" { with.parse().unwrap() } else { 0.15 }, if waits { since } else { Instant::now() }, rest);
    plays(&window, what, with);
  });
  unsafe { NSTimer::scheduledTimerWithTimeInterval_repeats_block(after, false, &plays) };
}

fn pair(with: &str) -> [f64; 2] { let (one, two) = with.split_once(',').unwrap(); [one, two].map(|one| one.parse().unwrap()) }

fn plays(window: &NSWindow, what: &str, with: &str) {
  let view = window.contentView().unwrap();
  let none = NSRange { location: NSNotFound.cast_unsigned(), length: 0 };
  match what {
    "wait" | "until" => {}
    "type" => { let _: () = unsafe { msg_send![&view, insertText: &*NSString::from_str(with), replacementRange: none] }; }
    "marks" => { let _: () = unsafe { msg_send![&view, setMarkedText: &*NSString::from_str(with), selectedRange: none, replacementRange: none] }; }
    "key" => view.keyDown(&key(window, with)),
    "menu" => {
      let app = NSApplication::sharedApplication(window.mtm());
      let item = app.mainMenu().unwrap().itemArray().iter().flat_map(|menu| menu.submenu().unwrap().itemArray()).find(|item| item.keyEquivalent().to_string() == with).unwrap();
      let does = |to| unsafe { app.sendAction_to_from(item.action().unwrap(), to, Some(&item)) };
      println!("menu {with}: {}", does(Some(&view)) || does(None));
    }
    "down" | "up" | "move" | "drag" => {
      let kind = match what { "down" => NSEventType::LeftMouseDown, "up" => NSEventType::LeftMouseUp, "drag" => NSEventType::LeftMouseDragged, _ => NSEventType::MouseMoved };
      let [x, y] = pair(with);
      let place = view.convertPoint_toView(NSPoint { x, y }, None);
      let event = NSEvent::mouseEventWithType_location_modifierFlags_timestamp_windowNumber_context_eventNumber_clickCount_pressure(kind, place, NSEventModifierFlags::empty(), 0.0, window.windowNumber(), None, 0, 1, 1.0).unwrap();
      match what { "down" => view.mouseDown(&event), "up" => view.mouseUp(&event), "drag" => view.mouseDragged(&event), _ => view.mouseMoved(&event) }
    }
    "wheel" => {
      let turn = CGEvent::new_scroll_wheel_event2(None, CGScrollEventUnit::Line, 1, with.parse().unwrap(), 0, 0);
      CGEvent::set_location(turn.as_deref(), NSPoint { x: 300.0, y: 900.0 });
      view.scrollWheel(&NSEvent::eventWithCGEvent(&turn.unwrap()).unwrap());
    }
    "drop" => {
      let held: Retained<Held> = unsafe { msg_send![Held::class(), new] };
      board().clearContents();
      board().writeObjects(&NSArray::from_retained_slice(&[ProtocolObject::from_retained(NSURL::fileURLWithPath(&NSString::from_str(with)))]));
      let done: bool = unsafe { msg_send![&view, performDragOperation: &*held] };
      println!("drop {with}: {done}");
    }
    "size" => { let [x, y] = pair(with); window.setContentSize(NSSize { width: x, height: y }) }
    "look" => { let name = unsafe { if with == "light" { NSAppearanceNameAqua } else { NSAppearanceNameDarkAqua } }; window.setAppearance(NSAppearance::appearanceNamed(name).as_deref()) }
    "shot" => println!("shot {with}: {}", Command::new("screencapture").args(["-x", "-o", "-l", &window.windowNumber().to_string(), with]).status().unwrap().success()),
    "tells" => print!("{}", told(window)),
    _ => { println!("no step {what}"); process::exit(2) }
  }
}

/// A key by its name, such as ctrl+b. A letter comes with no number of a place on the keyboard.
fn key(window: &NSWindow, name: &str) -> Retained<NSEvent> {
  let (held, last) = name.rsplit_once('+').unwrap_or(("", name));
  let held = [("ctrl", NSEventModifierFlags::Control), ("alt", NSEventModifierFlags::Option), ("super", NSEventModifierFlags::Command), ("shift", NSEventModifierFlags::Shift)].into_iter().filter(|(one, _)| held.contains(one)).map(|(_, flag)| flag).collect();
  let code = KEYS.iter().find(|(_, own)| *own == last).map(|(code, _)| *code);
  let text = NSString::from_str(if code.is_some() { "" } else { last });
  NSEvent::keyEventWithType_location_modifierFlags_timestamp_windowNumber_context_characters_charactersIgnoringModifiers_isARepeat_keyCode(NSEventType::KeyDown, NSPoint::ZERO, held, 0.0, window.windowNumber(), None, &text, &text, false, code.unwrap_or(0xff)).unwrap()
}

/// What a reader of the screen finds in the window below its own buttons, a line for each.
fn told(window: &NSWindow) -> String {
  let all: Retained<NSArray> = unsafe { msg_send![window, accessibilityChildren] };
  all.iter().filter_map(|one| one.downcast::<NSAccessibilityElement>().ok()).map(|one| {
    let value: Option<Retained<NSString>> = unsafe { msg_send![&one, accessibilityValue] };
    format!(" {:?} {:?}\n", one.accessibilityRole().unwrap().to_string(), one.accessibilityLabel().or(value).unwrap_or_default().to_string())
  }).collect::<Vec<_>>().concat()
}
