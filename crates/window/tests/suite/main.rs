//! The tests of the window, in one program: a headless app of OpenTUI, with a clock that the test
//! moves, on a real daemon. The daemon serves a folder of the test on the runtime of the app, and
//! opens each life on a model that answers from a script.

#[path = "../../../../tests/common/tailscale.rs"]
mod tailscale;
#[path = "../../../../tests/common/yard.rs"]
mod yard;

mod cards;
mod commands;
mod context;
mod copy;
mod daemon;
mod extremes;
mod image;
mod input;
mod keys;
mod list;
mod loss;
mod memory;
mod mention;
mod motion;
mod open;
mod palette;
mod part;
mod prose;
mod question;
mod screens;
mod settings;
mod skills;
mod status;
mod system;
mod text;
mod theme;
mod thread;
mod views;
mod voice;
mod walk;
