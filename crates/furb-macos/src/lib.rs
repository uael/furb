//! furb on the Mac: a window of its own on the sessions of a person.
//!
//! What stands there comes from `furb page`, which runs beside it: `child`. `page` and `text` draw it, `glide` moves its talk by less than a row, and `view` says what a hand does. So nothing here knows a session, a widget or a kit.
#![cfg(target_os = "macos")]
#![expect(unsafe_code, reason = "each word to the system is one to C, and the line above it says why it holds")]
#![expect(clippy::cast_possible_truncation, clippy::cast_precision_loss, clippy::cast_sign_loss, reason = "a place on a screen is far below what each of these numbers can hold")]
mod app;
mod child;
mod glide;
mod page;
mod text;
mod view;

pub use {app::begins, view::{HELD, KEYS}};
