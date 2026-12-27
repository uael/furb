# furb-macos: the app for the Mac

`furb page` beside it is the window, and its form stands at the top of `crates/furb/src/page.rs`. This crate draws rows and says what a hand did. What it would have to know of a session, a widget or a kit belongs into the window, where a terminal and a phone get it too. What this crate would have to guess, such as where the talk ends, the page says. And it asks for each new thing in its `room`: this app stays open while a newer furb comes, and rows that it had not asked for were drawn under the foot.
`child`, `text`, `page` and `glide` name nothing of AppKit, so an iPhone takes them as they stand. `view` and `app` are the Mac.

- `python3 -B crates/furb-macos/tests/hands/play.py` plays what a person does, on the real app. The head of `tests/hands/main.rs` names single steps to try, with `FURB` for a furb of its own behind `check/door.py` and `FURB_QUIET=1`: then no window comes before those of the person, his settings stay as they are, and `shot` takes an image of one behind all others. Without both it opens his own sessions in front of his work.
- A window that is only tried is never the key one: the system brings it no action of a menu, and gives a wheel the place of the real mouse. So `tests/hands` sends both to the view itself. Its `press` takes the first part that holds its words, so give enough, and its `until` sees no sign of a frame.
- `text` measures its letters once for each size, and `furb page` breaks the rows by these numbers: so a letter is drawn where they say, with no kerning, and each digit in the middle of the room of a `0`. Each edge of a ground lies on a whole pixel (`whole`), or what is behind shines through as a line.
- A block of the main queue holds up all others until it ends. So nothing in one may wait for a window: `terminate:` there never comes back, since the ends of the windows come over that queue. A timer holds up none.
- Each of the 16 marks of a style has its meaning, so no new one is free. A look that only letters for words have comes from the widgets, which ask `me.letters`, as the round plates do.
- `define_class!` gives each method of Objective-C one argument more in Rust, so a helper that Rust calls too stands in an `impl` outside of it.
- `furb.png` is `docs/mark-dark.svg` on a dark ground, 34 points of 1024 for each of its cells. `release/make.py` makes the icon from it.
