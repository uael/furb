# furb-macos: the app for the Mac

`furb page` beside it is the window, and its form stands at the top of `crates/furb/src/page.rs`. This crate draws rows and says what a hand did. What it would have to know of a session, a widget or a kit belongs into the window, where a terminal and a phone get it too.
`child`, `text` and `page` name nothing of AppKit, so an iPhone takes them as they stand. `view` and `app` are the Mac.

- `python3 -B crates/furb-macos/tests/hands/play.py` plays what a person does, on the real app. For more try single steps, which the head of `tests/hands/main.rs` names, with `FURB` for a furb of its own behind `check/door.py` and `FURB_QUIET=1`: then nothing comes before the windows of the person, it keeps nothing among his settings, and `shot` takes an image of a window that lies behind all others. A `cargo run` without both opens his own sessions in front of his work.
- A window that is only tried is never the key one: the system brings it no action of a menu, and gives a wheel the place of the real mouse. So `tests/hands` sends both to the view itself. Its `press` takes the first part whose words hold those, so give enough of them, and its `until` sees no sign of a frame.
- Several rows of a page can be the same row of the page before, as each empty one. Each needs a layer.
- `text` measures its letters once for each size, and `furb page` breaks the rows by these numbers: so a letter is drawn where they say, with no kerning, and each digit in the middle of the room of a `0`. Each edge of a ground lies on a whole pixel (`whole`), or what is behind shines through as a line.
- The number of a picture is the ink of its signs, and over its 24 bits stands one more: mask it.
- A block of the main queue holds up all others until it ends. So nothing in one may wait for a window: `terminate:` there never comes back, since the ends of the windows come over that queue. A timer holds up none.
- In what he writes each letter has a place of a press of its own: who takes each `on` for a button reads him letters.
- `define_class!` gives each method of Objective-C one argument more in Rust, so a helper that Rust calls too stands in an `impl` outside of it.
- Option with a letter writes a sign on many keyboards, so it is no key, and what an input method composes is typed only once it is whole.
- `furb.png` is `docs/mark-dark.svg` on a dark ground, 34 points of 1024 for each of its cells. `release/make.py` makes the icon from it.
