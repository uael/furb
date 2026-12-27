//! app: the program as the system sees it: its menus, its windows and its end.
use crate::view::View;
use dispatch2::{DispatchQueue, DispatchTime};
use objc2::{AnyThread as _, DefinedClass as _, MainThreadMarker, MainThreadOnly, define_class, msg_send, rc::Retained, runtime::{AnyObject, NSObjectProtocol, ProtocolObject, Sel}};
use objc2_app_kit::{NSApplication, NSApplicationActivationPolicy, NSApplicationDelegate, NSApplicationTerminateReply, NSBackingStoreType, NSMenu, NSMenuItem, NSWindow, NSWindowStyleMask, NSWindowTabbingMode, NSWindowTitleVisibility};
use objc2_foundation::{NSArray, NSObject, NSPoint, NSRect, NSSize, NSString, NSUserDefaults};
use std::{cell::{Cell, RefCell}, env, ffi::CStr, path::PathBuf, time::Duration};

/// An entry of a menu: what it says, what it does, and its key with command, where a large letter wants shift. With no words it is a line.
type Entry = (&'static str, &'static CStr, &'static str);
/// What the view does by the key of the entry.
const OWN: &CStr = c"sends:";
const MENUS: [(&str, &[Entry]); 5] = [
  ("furb", &[("About furb", c"orderFrontStandardAboutPanel:", ""), ("", c"", ""), ("Hide furb", c"hide:", "h"), ("Hide Others", c"hideOtherApplications:", ""), ("", c"", ""), ("Quit furb", c"terminate:", "q")]),
  ("File", &[("New Window", c"newWindow:", "n"), ("Close Window", c"performClose:", "w")]),
  ("Edit", &[("Undo", OWN, "z"), ("Redo", OWN, "Z"), ("", c"", ""), ("Cut", OWN, "x"), ("Copy", OWN, "c"), ("Paste", OWN, "v"), ("Select All", OWN, "a")]),
  ("View", &[("Larger", OWN, "+"), ("Smaller", OWN, "-"), ("Usual Size", OWN, "0"), ("", c"", ""), ("Full Screen", c"toggleFullScreen:", "")]),
  ("Window", &[("Minimize", c"performMiniaturize:", "m"), ("Zoom", c"performZoom:", "")]),
];
/// How long a window may take to keep his draft once he closed it.
const ENDS: Duration = Duration::from_secs(3);

thread_local! {
  static WINDOWS: RefCell<Vec<(Retained<NSWindow>, Retained<View>)>> = const { RefCell::new(Vec::new()) };
  /// How many windows there were.
  static MANY: Cell<usize> = const { Cell::new(0) };
  /// The system waits for the end of each window, and then of the app.
  static QUITS: Cell<bool> = const { Cell::new(false) };
}

define_class!(
  // SAFETY: an NSObject asks nothing of those below it, and this one has no `Drop`.
  #[unsafe(super(NSObject))]
  #[thread_kind = MainThreadOnly]
  #[ivars = PathBuf]
  struct App;

  unsafe impl NSObjectProtocol for App {}

  impl App {
    /// One more window on the session in front.
    #[unsafe(method(newWindow:))]
    fn adds(&self, _from: Option<&AnyObject>) {
      let front = windows().into_iter().find(|view| view.window().is_some_and(|window| window.isKeyWindow()));
      opens(self.ivars().clone(), front.map_or_else(String::new, |view| view.session()), self.mtm());
    }
  }

  unsafe impl NSApplicationDelegate for App {
    #[unsafe(method(applicationShouldTerminateAfterLastWindowClosed:))]
    fn ends_with_last(&self, _app: &NSApplication) -> bool { !QUITS.get() }
    #[unsafe(method(applicationShouldTerminate:))]
    fn ends(&self, _app: &NSApplication) -> NSApplicationTerminateReply {
      let all = windows();
      if all.is_empty() { return NSApplicationTerminateReply::TerminateNow }
      QUITS.set(true);
      for view in &all { view.ends() }
      NSApplicationTerminateReply::TerminateLater
    }
  }
);

/// What the app keeps from one start to the next. One that somebody only tries has a place of its own.
pub(crate) fn kept() -> Retained<NSUserDefaults> {
  let tried = quiet().then(|| NSUserDefaults::initWithSuiteName(NSUserDefaults::alloc(), Some(&NSString::from_str("furb-tried")))).flatten();
  tried.unwrap_or_else(NSUserDefaults::standardUserDefaults)
}
fn quiet() -> bool { env::var_os("FURB_QUIET").is_some() }

/// Keeps which sessions stand in its windows, so that the next start opens them. While the app ends they stay as they were.
pub(crate) fn keeps() {
  let names: Vec<_> = windows().iter().map(|view| NSString::from_str(&view.session())).collect();
  // SAFETY: a list of texts is one of the things that this keeps.
  if !names.is_empty() && !QUITS.get() { unsafe { kept().setObject_forKey(Some(&NSArray::from_retained_slice(&names)), &NSString::from_str("sessions")) } }
}

pub(crate) fn windows() -> Vec<Retained<View>> { WINDOWS.with_borrow(|all| all.iter().map(|(_, view)| view.clone()).collect()) }
fn found(number: usize) -> Option<Retained<View>> { windows().into_iter().find(|view| view.number() == number) }

/// Runs this with that window, on the thread of the screen, from any other one.
pub(crate) fn on_screen(number: usize, does: impl FnOnce(&View) + Send + 'static) { DispatchQueue::main().exec_async(move || { if let Some(view) = found(number) { does(&view) } }) }

/// Runs this with that window once its time is over, if it still stands.
pub(crate) fn later(number: usize, does: fn(&View)) {
  // A clock that has no such time gives no wait at all.
  let at = DispatchTime::try_from(ENDS).unwrap_or(DispatchTime::NOW);
  DispatchQueue::main().after(at, move || { if let Some(view) = found(number) { does(&view) } }).unwrap_or_default();
}

/// Lets go of a window that closed, behind the step in which it did.
pub(crate) fn gone(number: usize) {
  DispatchQueue::main().exec_async(move || {
    WINDOWS.with_borrow_mut(|all| all.retain(|(_, view)| view.number() != number));
    keeps();
    if windows().is_empty() { replies(true) }
  });
}

/// Says whether the app ends, where the system waits for that. It stays when a window has something to tell him.
pub(crate) fn replies(ends: bool) { if let Some(main) = MainThreadMarker::new().filter(|_| QUITS.replace(false)) { NSApplication::sharedApplication(main).replyToApplicationShouldTerminate(ends) } }

fn menus(app: &NSApplication, main: MainThreadMarker) {
  let bar = NSMenu::new(main);
  for (name, entries) in MENUS {
    let menu = NSMenu::initWithTitle(NSMenu::alloc(main), &NSString::from_str(name));
    for (says, does, key) in entries {
      if says.is_empty() { menu.addItem(&NSMenuItem::separatorItem(main)); continue }
      // SAFETY: each of these is a method of the app, the window or the view, which takes who sent it.
      unsafe { menu.addItemWithTitle_action_keyEquivalent(&NSString::from_str(says), Some(Sel::register(does)), &NSString::from_str(key)) };
    }
    let item = NSMenuItem::new(main);
    item.setSubmenu(Some(&menu));
    bar.addItem(&item);
    if name == "Window" { app.setWindowsMenu(Some(&menu)) }
  }
  app.setMainMenu(Some(&bar));
}

/// Opens a window on this session, beside the one in front.
fn opens(program: PathBuf, session: String, main: MainThreadMarker) {
  let frame = NSRect { origin: NSPoint { x: 120.0, y: 120.0 }, size: NSSize { width: 1200.0, height: 820.0 } };
  let how = NSWindowStyleMask::Titled | NSWindowStyleMask::Closable | NSWindowStyleMask::Miniaturizable | NSWindowStyleMask::Resizable;
  // SAFETY: `WINDOWS` holds the window until it closed, and it frees itself at no other time.
  let window = unsafe { NSWindow::initWithContentRect_styleMask_backing_defer(NSWindow::alloc(main), frame, how, NSBackingStoreType::Buffered, false) };
  // SAFETY: as above.
  unsafe { window.setReleasedWhenClosed(false) };
  window.setTitlebarAppearsTransparent(true);
  // The first row of the page says it already.
  window.setTitleVisibility(NSWindowTitleVisibility::Hidden);
  window.setTabbingMode(NSWindowTabbingMode::Disallowed);
  let number = MANY.replace(MANY.get() + 1);
  let view = View::new(number, program, session, frame, main);
  window.setContentView(Some(&view));
  window.setDelegate(Some(ProtocolObject::from_ref(&*view)));
  window.makeFirstResponder(Some(&view));
  if quiet() { window.orderBack(None) } else {
    // Each place has one window, the first one that is free.
    let names = (1..100).map(|at| NSString::from_str(&format!("furb {at}")));
    let stood = names.into_iter().find(|name| window.setFrameAutosaveName(name)).is_some_and(|name| window.setFrameUsingName(&name));
    let front = NSApplication::sharedApplication(main).keyWindow().filter(|_| !stood);
    if let Some(front) = front { window.cascadeTopLeftFromPoint(front.cascadeTopLeftFromPoint(NSPoint::ZERO)); }
    window.makeKeyAndOrderFront(None);
  }
  WINDOWS.with_borrow_mut(|all| all.push((window, view)));
}

/// `furb-macos [NAME ..]` opens these sessions, and with no name those that stood open last. `FURB` names another furb than the installed one, and `FURB_QUIET`
/// keeps it behind all else, for who only tries it.
pub fn begins(names: Vec<String>) {
  let Some(main) = MainThreadMarker::new() else { return };
  let app = NSApplication::sharedApplication(main);
  let program = env::var_os("FURB").map_or_else(|| env::home_dir().unwrap_or_default().join(".local/bin/furb"), PathBuf::from);
  // SAFETY: this is how an object begins.
  let own: Retained<App> = unsafe { msg_send![super(App::alloc(main).set_ivars(program.clone())), init] };
  app.setDelegate(Some(ProtocolObject::from_ref(&*own)));
  app.setActivationPolicy(if quiet() { NSApplicationActivationPolicy::Accessory } else { NSApplicationActivationPolicy::Regular });
  menus(&app, main);
  let stood = || kept().stringArrayForKey(&NSString::from_str("sessions")).map_or_else(Vec::new, |all| all.iter().map(|name| name.to_string()).collect());
  let mut names = if names.is_empty() { stood() } else { names };
  if names.is_empty() { names.push(String::new()) }
  for name in names { opens(program.clone(), name, main) }
  if !quiet() { app.activate() }
  app.run();
}
