# furb-client: what widgets cannot reach

Load `rust` before you change a line here, and `rust-io` for `link.rs`, which holds the daemon and the programs beside the window. The head of each file says what it holds.

## Is it Rust at all?

A look, a word, a key, a color and an order are Python in `crates/furb-client/widgets/`, and need no build. Rust gets what a sandbox cannot do: cells and their width, the terminal, the clock, the disk, the session and programs beside the window. When a widget cannot say what it needs, give `draw.rs` one more option on a node that it has, never a shape with a name.

## The border to Python

Both sides of it change in one commit, since no type holds them together. So play widgets by `FURB_PLAYED` on the program built with them: an older or a newer one is red at a story that has nothing to do with the change:

| From | To | Where it is read |
|---|---|---|
| a node such as `["t", {options}, pieces]`, made in `crates/furb-client/widgets/window.py` | cells | `Painter` in `src/window/draw.rs`. An option that it does not know does nothing and says nothing |
| what a widget asks, by `do(kind, ...)` | an act of the window, or by the kind `act` one of its face: `Act` in `face.rs`, read from JSON (66: it says a third time what the widget and the face say; in the furb before the face took the words as they came, 80) | `Window::call`. An unknown kind shows as a line |
| what happened, by `Events::add` | the widgets | `receive` in `crates/furb-client/widgets/window.py`, then each `@on(kind)` |

## What must stay true

- **`face.rs` is the only way between a window and what draws it.** What draws, hides, scrolls or marks stands here once, and a backend paints and hears. So when two backends would need the same lines, they belong here.
- **A width is a number in the unit of the face**, and `Room::column` alone says how much a column is: each number of a widget and each sign turns into that unit by it, on its way in and on its way back in what a press says. No code here takes 1 for the width of a sign, and no count of letters is a width.
- A page is rows that can lie over each other, the later one on top, and `Painter::line` gives what is seen of one. A row knows its place in the unit, so a float can stand in the middle of a sign, which then shows as a gap.
- **A step that holds a key or a press holds no line of the daemon**: `Window::live` gives the widgets what he did first, and what the daemon said in a step of its own. Only such a step may speak for the person: `receive` in `crates/furb-client/widgets/window.py` says by `me.acting` which one does.
- **A kit of furb has its `window.py` from the furb of the window**, by `texts()`, and never from a daemon of another one, whose kit calls what only the widgets beside it have (90; to keep what was loaded 70: a new sandbox and a far machine have nothing loaded). A kit outside comes from the daemon. Once a newer furb is here the window keeps what it loaded of one, over a cut link too, until it takes that furb (85; the new code at once 40: it can call what only the newer widgets have). One that it had not loaded can still fail, so its fault names the newer furb as the way on.
- **Nothing in the loop waits** but its one `poll`. What takes long runs as a program beside the window.
- **What a face tells after its first frames moves nothing**, such as that it draws images. So `size` goes to the widgets only for another width or height, and `cell` by itself: while one compared the whole `Room`, each new window lost its place, and the page fell by some rows.
- **Hover and selection are drawn here with no step of the widgets**, by the names that the last frame gave to its cells. So they stay fast in any session, and a widget can only choose the colors `over` and `mark`.
- **What must outlive a window stands with the daemon before it goes**, by `keeps_state` in `crates/furb-client/widgets/window.py` alone: the state of the widgets is one note for each session and person, sent 0.3 s after it changed, before each line that speaks for him and once more at the end. So a kill loses what he typed in these 0.3 s, and no draft comes back that was sent. While the link is cut it waits as below. It tells once why a disk refuses it and tries again. An error of the disk that leaves by `?` ends the window, with the draft that stood in its memory. A newer build takes the place of this process by `exec`, and a fault begins a new sandbox: both ask the daemon. A change of the form of that note takes another name, and reads the one of before without a change of it: one form under two builds stopped each new window of a session for 14 minutes, and a session can go back to the furb of before. A snapshot of the widgets, one for all sessions, makes a start fast. It holds nothing of a session, and each way in must hold without it.
- A file that holds words of a person, such as the draft from his own editor, goes only once the next holder saved them: each step of an opening, such as a link of ssh or a terminal, can end the process, and what stood in memory alone is lost with it.
- Before you look in the code of now for why a window of a person computes or stands still, ask which build it runs: `lsof -p PID | grep -o 'share/furb/[^/]*' | sort -u`.
- **What waits to go out stands once**, in `sent` of `crates/furb-client/widgets/window.py`, until the daemon answered. Each new link says it again under the same key, which the daemon counts once. A copy lies in `waits/` of the home, a file for each window, written whole or not at all, from the moment in which he speaks until the answer (88; in memory alone 30: a killed window lost his message with no sign). A new window takes all of these files into its own and says the lines again, also those of a window that still lives, since the key counts once: so nobody asks who is dead. Those for another machine or person lie apart.
- One read of the terminal can hold a press, a drag and the way out, and `moved` runs once after all of them. So what must be told at an end hangs on what the widgets heard last, as `rests` of the pointer, and never on a timer that the next input replaces.
- Two layout functions alone hide rows, `fit` and `feed` of `draw.rs`, and `fit` says how many. At another size the painter forgets the frame before, so no row keeps its place there by itself.
- **A table, a gap and a column of names stay blanks and `w=` in the widgets, with no node of their own** (88; nodes with a grid that the painter measures 45, some 59 places in 12 kits). Each face so far, the terminal, the Mac app and a page for a phone, counts in columns of one width, so nothing is out of line. In a font whose letters differ in width a blank between two words is one of the font and each other blank a whole column, so what stands under each other stays so. A text that is padded to a column says `fills` in its look, code says `mono`, and a sign of `icon()` keeps its columns by itself.
- A key costs the same in a session of ten messages and of ten thousand.
- After eight hours of use a window answers a key and the wheel as fast as a new one on that session, with at most 1.5 times its memory.
- **What the session says goes to the widgets as it comes** (80). To gather it, for as long as the last step took, into one step (40) was built and measured: the same time to the whole page and the same processor time, since the link brings many lines at once already. One step takes 1 MB of them at most, `STEP` in `link.rs`, so a key never waits for all of a long talk.
- No sign of control in a text reaches a face: `draw.rs` makes no cell of it. A title, a copy and a status go as they are, so the face takes it out of them.
- A value of one step lives in the arena of that step.
