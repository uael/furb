//! The app itself: `furb_macos::begins`.
#[cfg(target_os = "macos")]
use std::env;

fn main() {
  #[cfg(target_os = "macos")]
  furb_macos::begins(env::args().skip(1).collect());
}
