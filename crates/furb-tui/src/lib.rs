//! The terminal as a face of a window.
//!
//! It turns pages into the bytes that change what stands on the screen, and the bytes of keys, the mouse and the terminal itself into inputs. Its unit
//! is a column. It knows no session, no widget and no layout: those stand in [`furb_client`].

use furb_client::{Here, Result};
use furb_protocol::Place;

mod back;
mod term;

/// Opens a window in the terminal of this process, and returns once the person closes it. The terminal then stands as it stood before.
///
/// `session` is an id or a name, or an empty text for the one that the window chooses for the folder of this process.
pub fn open(place: &Place, session: &str) -> Result<()> {
  furb_machine::goes_first();
  // A window that begins in the place of another one can fail before it has the terminal, which that one left for it.
  furb_client::open(&Here { place, session, words: &[], face: &|| Ok(Box::new(term::Term::enter(place)?)) }).inspect_err(|_| term::gives_back())
}
