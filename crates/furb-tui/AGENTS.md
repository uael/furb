# furb-tui: the terminal as a face

Load `rust` before you change a line here, and `rust-io`: a terminal is a file that others write too. The trait is `crates/furb-client/src/face.rs`.

Only what a terminal alone has stands here: bytes, signals, its modes and its size. A rule of layout, a word for a person or the name of a widget belongs to `crates/furb-client`. No check refuses one here, so look for it in your own diff.

- **A window that goes over leaves the terminal as it stands**, with its page, in the second screen and with no echo, so nothing blinks between two windows. Until the next one enters, no word would reach a person: `open` in `lib.rs` gives the terminal back first when it cannot enter, by `gives_back` of `term.rs`.
- **An image goes only to a terminal whose name stands in `DRAWS`** of `term.rs` (85). Another one can answer `a=q` with OK and still show the signs that stand in the place of the image, so that answer decides nothing (60). There the name of the image stands, and a press opens it.
- What only some terminals can do, such as an image or a light under the pointer, turns on by their name, and elsewhere words and keys give the same.
- A title, a copy and a status lose each sign of control in `plain`, or a text of a session would steer the terminal.
- **What rolled is moved by the terminal, between margins at its top, foot and side** (90; all rows anew 40). macOS gives a terminal 1,024 bytes at a time, and each time it waits for a core: at a load of 140 a page of 11 KB stood 90 to 216 ms, and what stays under 1 KB none. A higher speed of the terminal changes nothing. One that does not know mode 69, as kitty and tmux, gets the rows. So count the bytes of a frame before you look for time in the code: `written` in the tests of `term.rs` gives those of any page after another one.
- **The bytes of the terminal are read by `term.rs` itself** (80). `termina` 0.4 was read for it (30): it drops OSC 7501, the name of the terminal and the buttons at the side of a mouse, names ctrl with a sign otherwise, and has no bound for an end that never comes. `vtparse` tears a paste that holds an escape.
