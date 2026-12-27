//! What each face with a page shares, whatever draws it.
//!
//! A *window* shows sessions of the daemon on a [`face::Face`], such as a terminal. All that it draws and each key that it knows is Python, its *widgets*, which
//! run in a closed box of their own. This crate holds what the widgets cannot reach: how wide a sign is and where it stands, the clock, the mouse, and the
//! link to the daemon.
//!
//! A window waits for a key, for a line of the daemon or for the next moment at which something is due. The widgets then make one step and give the whole
//! page as a tree, and the face shows what changed. The light under the pointer, what a drag marks and what moves by itself need no step.
//!
//! The window keeps nothing but what the daemon has not answered yet, in `waits` of the home, which the next one says. All else that must outlive it, such as a
//! draft, the widgets give to the daemon, so a window that was killed stands there again as it was.

pub use furb_machine::{Fault, Result};

use bumpalo::collections;
use furb_protocol::Place;

/// A list that lives as long as one step of the window does. Nothing in it is freed alone, so a value in it costs an addition.
pub type List<'a, T> = collections::Vec<'a, T>;

/// A text in that memory, as `format!` makes one.
#[macro_export]
macro_rules! text {
  ($arena:expr, $($words:tt)*) => { bumpalo::format!(in $arena, "{}", format_args!($($words)*)).into_bump_str() };
}

pub mod face;
mod tree;
mod window;

/// Where all stands that a window needs.
pub struct Here<'a> {
  /// The folders of the person and of furb.
  pub place: &'a Place,
  /// The session that it shows, by its id or its name, or an empty text for the one that the widgets choose.
  pub session: &'a str,
  /// What stands before that session in the words of the program that opened this, so that a newer one begins with them too.
  pub words: &'a [&'a str],
  /// Makes what shows the window and hears the person.
  pub face: &'a dyn Fn() -> Result<Box<dyn face::Face>>,
}

/// Opens a window, and returns once the person closes it. Its face is gone then.
pub fn open(here: &Here<'_>) -> Result<()> { window::open(here) }
