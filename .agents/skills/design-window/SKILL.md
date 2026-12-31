---
name: design-window
description: Use before you change or judge what the window is made of: its sandbox, its widgets and what a kit can change of them, what may speak for a person, the signs of the input, or its link to a session at home or far.
---
# Decisions: the window

How the window has to be stands in `window`, which names the skills beside it. How a decision is taken stands in `design`.

## The window

| Option | Weight | Why |
|---|---|---|
| **The window is a sandbox of its own: its widgets are Python, and Rust lays out and draws** | 88 | The parts of furb and those of a kit are the same thing, so a kit can change all that a person sees. A fault ends one step and never the window. A new widget needs no build. |
| A view runs in a copy of the sandbox of the agent | 64 | It sees the names of the agent, but each key needs a copy and a way through the daemon. |

A node says what stands there, and never how a terminal draws it, since each other face takes the same widgets, state and acts.

- Each part has a public name, also each part of furb. A kit adds one beside it, wraps it, replaces it or hides it, by that name, with `@draws`. When two
  kits change the same part, the one that is loaded later stands over the other, and furb below both: `load` in `crates/furb-client/widgets/window.py`.

In the input `/` begins a command, which acts at once and no model reads, `@` a person, an agent or a file with its lines, and `$` a skill, only before the name of one that the agent can load, so `$HOME` stays a text.

A widget can start a program of its kit beside the window, where the person sits, since his microphone is there and the session can run
elsewhere (88). Refused: a job of the session (50), which runs on the machine of the session. While it says that it is busy, no newer furb cuts it. A kit that came with a folder starts one only once the person turned
it on for that folder (86), since a folder that he only opened would else hear him.

Only a key or a click of a person speaks in his name, as `window-widget` says. A pointer that moves, a wheel, a focus or a key that goes up is no act of his.

What a person sees of an agent. These are choices of the makers, and each may go. Only one that the owner accepted on images is settled, and says so with its day:

| Question | Taken | Weight, and what lost |
|---|---|---|
| What a program shows | Its own lines, then one row for all its acts, as `window` says | 90. One row for each act (70): a long program pushed the answer away |
| What draws the cells and reads the keys | Code of furb, `crates/furb-client/src/window/draw.rs` and `crates/furb-tui/src/term.rs`: a library would replace some 60 lines of it| 86. termina (60) loses the side buttons of a mouse, a new size and the answer about an image. ratatui (55) leaves the layout ours |
| Where a notice stands | In the empty row under the room, also while work runs: the foot goes on saying what works, and no row of the talk moves. Several at once end on that row, and a page at its end moves up by the rows above it | 85. A row of its own (50): the room moved for `copied 1 line` |
| What gets shorter at the end of the room | The page closes over the empty rows within 0.2 s, fast at first, also while work runs. Where he turns the wheel up meanwhile they stay until he goes down or words fill them, since what he reads would move | 90. They stay for a second or until something fills them (30): a third of the room stood empty, again and again while work ran |
| What stands at the right | From 110 columns on the side, also with one session, until `ctrl+b` shuts it. Below that `ctrl+b` opens it over the room | 88. Only once a second one works (60): the page then changes its width in the middle of the work |
| What comes to an agent from another one, a kit or a command | One folded row that says in plain words from whom it is and what it is about, and a press opens it | 86. Whole (30): on a real session most of the page was words that were for no person |
| A word of an answer that streams | It shows once it is whole | 84. Letter by letter (60): the part stands on a row that the whole does not fit, then leaves it |

How a window begins anew, after a build, another text, a fault or a kill, on a real session of days:

| Option | Weight | Why |
|---|---|---|
| **A snapshot of its widgets, one for all sessions with the same texts, and the last page as the window before left it in the terminal. The past is read anew, and what he typed and opened comes from the daemon** | 90 | The page stands in the first frame, and what he types goes to the widgets as soon as the sandbox is there, some 0.1 s later. A snapshot is 25 MB for all windows together, the last three stay, and nothing of a session stands in it, so an old one cannot be wrong. One that is missing is made first, which takes seconds: `fresh` in `crates/furb-client/src/window.rs`. |
| The memory of its sandbox beside its slot, from which the next window goes on | 60 | Its texts had to be the same, so after most landings nothing fitted, and each window took 27 to 96 MB of the disk. |

### What stands beside the room

| Question | Decision | Weight |
|---|---|---|
| Which sessions stand there, and in which order | As `window` says, and each keeps its place: `places` in `crates/furb-client/widgets/side.py` | 86. Who asks or works first (60): a row moved under the pointer with each reply |
| Which of many agents have a row | Up to five each. From six on who needs him, then a few that work, and one row counts the rest, `93 more, 3 at a limit, 5 working`, which a press opens in place: `few` and `rest_row` | 85. The first ones and a row that opens another list (50): he sees neither who asks nor how many work |
| Where the branch of a session stands | In its row, and only where it is not the first branch of the repository: the kit branch | 80. In each row (45): eight times the word `main` |
| What a row says | One row for each: its sign, its name, what it does or the first words that he has not read, and since when. The pointer brings its model, who began it and what for into the foot | 88. Two rows while an agent asks or works (70): twelve agents filled the side, and twelve times the same model |
| When a session works | While its model answers or something runs for it, and one second more, so that its row does not flap between two replies. With an open request alone it says what it waits for, and no count of who works has it | 92. While an ask of it is open (60): `main` seemed at work for hours while it only waited for others |
| What a press on a session does | The room shows its work alone, messages go to it, and `alt+left` or the arrow at the top goes back. `esc` does not: who pressed it to close a list sent his next command to another session | 84. The work of all in one room (62) |
| Who waits for several others | Its row names each of them with since when, and a press on a name opens that session. A name whose wait is as long as the time at the right shows none of its own, and `for` stands in the place of `waiting for` where the names need the room | 80. A row below for each name (50): the list moves under the pointer |
| How many lists of the sessions there are | One. Each way to it, by a press, a key or a sign in the input, opens the same list and goes to a session alike. | 80. One for each place (40): three orders and three ways to say who works |

What fills the context opens above its rows (84, below them 62), so the second press at one place folds it again. The daemon says how many bytes each part has, by `given("context")`, and the window scales them to the
tokens that the provider counted (86): `filling` in `crates/furb-client/widgets/context.py`. After a cut and before the first answer the number is an estimate, a third of the bytes.

An open window becomes the newest one by `exec`, once that one drew a page with no session (`TRIES`), by itself after half a minute with nothing open (`takes_newer()`, 86) or at once by a press at its top, `f7` or `/update`, with the page of before on the screen until the new one is whole. A kit or a setting that changed is taken in place, by `takes_kit`. Refused:

- The try shows this very session (65): it cost seconds and cases of its own, and saw no fault of a later event.
- A text taken in place, in the sandbox that runs (62): the next start was then another way with faults of its own, since what a file does as it is read ran in one and not in the other.

The first page of another session waits for what that session itself answers, up to a second, and for no program of a kit (88), since a press would stand still for it. Its row comes later. Until the session has told its past the page of before stands there and knows less than it shows: a press on it waits up to ten seconds, and what he types behind it (88).

### Other faces than the terminal

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| Where the border to another face goes | Below the layout for a terminal, which gets cells. Above it for an app: `parts.py` says what stands there, as a talk, a list, a card or the draft, each by its name and only what changed, and the app draws it with the parts of its system. What stands, what it says and what a press does is made once, in the widgets | 88. One page of cells for all (90 before an app was seen): it drew each row right, and was still a terminal, with no list, menu, trackpad or reader of the screen as the system has them |
| What draws the one of macOS | SwiftUI from macOS 26 on, and AppKit where words are marked or written | 88. AppKit by Rust with objc2 (55): each list, menu and sheet by hand, and nothing of it for the iPhone. A blank page or a stall over 100 ms in `watch` of `apps/mac/tests/Try.swift` opens this again |
| Where the loop of the Mac window runs | In a `furb` of its own, which the app starts as a terminal does. Both say lines of JSON on its stdin and stdout, and the first one has the number of their form | 84. A thread beside AppKit (70): a newer build, another session or a fault would each begin the window anew, and an iPhone, which runs no code made at run time, would need another way |
| Whether a page keeps what lies over other parts apart | Yes, as rows over rows | 82. Laid in already (55), 46 lines less: a feed that scrolls by parts of a row under a list has nothing to show at the edge of that list |

### Several windows of one person on one session

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How a session gets one more window | `furb NAME`: a window whose first view is that session. In Rex `ctrl+o` opens one in a pane beside this one | 90. A view that follows the log alone (35): nobody can talk there |
| What the words hold | The program by the path that a new build renews, and each name of the environment that furb reads, set by `/usr/bin/env`, since a pane has another environment | 88. The file behind the link (20): it is the old build after the next one |

### The settings

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How a table, such as an account, is filled in | As a form in its place: a row for each part, with what it is for until something stands there. Of a secret it takes the place alone, and what he left unsaved stays until he saves it: `Form` in `crates/furb-client/widgets/settings.py` | 90. A view of its own (55): the list goes out of sight |
