//! The terminal as a face of a window.
//!
//! Pages become the bytes that change the screen, and the bytes of keys, the mouse and the terminal become inputs. It knows no session, no widget and no
//! layout: those stand in [`furb_client`].

use furb_client::{Here, Result};
use furb_protocol::Place;

mod back;
mod term;

/// Opens a window in the terminal of this process until the person closes it, and leaves the terminal as it was.
///
/// `session` is an id or a name, or empty for the one that the window chooses for this folder.
pub fn open(place: &Place, session: &str) -> Result<()> {
  // A window that begins in the place of another one can fail before it has the terminal, which that one left for it.
  furb_client::open(&Here { place, session, words: &[], face: &|| Ok(Box::new(term::Term::enter(place)?)) }).inspect_err(|_| term::gives_back())
}
