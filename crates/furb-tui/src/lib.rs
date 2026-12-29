//! The terminal as a face of a window: pages become the bytes that change the screen, and its own bytes become inputs. Sessions, widgets and
//! the layout stand in [`furb_client`].

use furb_client::{Here, Result};
use furb_protocol::Place;

mod back;
mod term;

/// Opens a window in this terminal until the person closes it, and leaves the terminal as it was. `session` is an id or a name, or empty for
/// the one that the window chooses for this folder.
pub fn open(place: &Place, session: &str) -> Result<()> {
  // A window that begins in the place of another one can fail before it has the terminal, which that one left for it.
  furb_client::open(&Here { place, session, words: &[], face: &|| Ok(Box::new(term::Term::enter(place)?)) }).inspect_err(|_| term::gives_back())
}
