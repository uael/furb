//! hands: plays what a person does on the real app, behind his other windows, and takes images of it.
//!
//! `FURB=PROGRAM cargo test --test hands -- one 'wait 1' 'type Hello' 'key enter' 'down 200,300' 'wheel -3' 'size 700,500' 'look light' 'marks にほ' 'drop a.txt' 'until heard' 'shot a.png' 'tells'`
//! A place counts in points from the left and the top of the page. `until` waits 40 s for words on it.
#![cfg_attr(target_os = "macos", expect(unsafe_code, clippy::undocumented_unsafe_blocks, clippy::unwrap_used, clippy::print_stdout, clippy::exit, reason = "a play ends at the first thing that is not so"))]
#[cfg(target_os = "macos")]
mod mac;

fn main() {
  #[cfg(target_os = "macos")]
  mac::begin();
}
