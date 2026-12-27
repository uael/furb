//! hands: plays what a person does on the real app, behind his other windows, and takes images of it.
//!
//! `FURB=PROGRAM cargo test --test hands -- one 'wait 1' 'type Hello' 'key enter' 'press send' 'glide 10' 'glide 0' 'size 700x600' 'look light' 'marks にほ' 'drop a.txt' 'until heard' 'shot a.png' 'tells'`
//! `press` takes what a reader of the screen would press. `until` waits 40 s for words on it. `glide` moves two fingers on the trackpad by so many points, and with 0 they let go. `tells` ends each part with its height.
#![cfg_attr(target_os = "macos", expect(unsafe_code, clippy::undocumented_unsafe_blocks, clippy::unwrap_used, clippy::print_stdout, clippy::exit, reason = "a play ends at the first thing that is not so"))]
#[cfg(target_os = "macos")]
mod mac;

fn main() {
  #[cfg(target_os = "macos")]
  mac::begin();
}
