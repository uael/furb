---
name: design-window
description: Use before you change or judge what the window is made of: its sandbox, its widgets and what a kit can change of them, what may speak for a person, the signs of the input, or its link to a session at home or far.
---
# Decisions: the window

How it looks stands in `window`, how it answers in `window-feel`, how a widget is written in `window-widget`, and how a change is seen and judged in `window-judge`. How a decision is taken stands in `design`.

## The window

| Option | Weight | Why |
|---|---|---|
| **The window is a sandbox of its own: its widgets are Python, and Rust lays out and draws** | 88 | The parts of furb and those of a kit are the same thing, so a kit can change all that a person sees. A fault ends one step and never the window. A new widget needs no build. |
| A view runs in a copy of the sandbox of the agent | 64 | It sees the names of the agent, but each key needs a copy and a way through the daemon. |
| Rust draws the window, and a kit fills named places | 48 | Safe and simple, but each new wish waits for a new place. |
| Code of the kit runs free in the client, as in Pi | 40 | The most freedom, but a fault stops the window, and a part can reach the whole machine. |

A node says what stands there, and never how a terminal draws it: a desktop app, a phone or a browser shall take the same widgets, state and acts, and add only how a text, a row, a column and an image are drawn there. What only a terminal can draw is a debt.

- Each window runs one sandbox in the interpreter that agents run in. Its events are the lines of the daemon, keys, clicks, the size and the time. It
  gives back a tree of widgets, and what the person sends.
- Each part has a public name, also each part of furb. A kit adds one beside it, wraps it, replaces it or hides it, by that name, with `@draws`. When two
  kits change the same part, the one that is loaded later stands over the other, and furb below both: `load` in `crates/furb-client/widgets/window.py`.
- A widget can hold keys and state, and it can be a command, a completion, an overlay, a dialog, a theme, the look of a call or a message,
  and the input itself.
- Rust keeps the layout, the width of a text, the terminal and images.
- Only a step that a key or a click began can send something in the name of the person.
- A kit has one file for the agent and one for the window, since they run in two sandboxes. They speak by events, and by nothing else.

In the input, one sign opens each kind of name, and completes it as it is typed:

| Sign | What it names |
|---|---|
| `/` | A command, of furb or of a kit. It acts at once, and no model reads it |
| `$` | A skill. The agent reads it, with its code, before it answers the message |
| `@` | A person, an agent, or a file with its lines |

`$` counts only before the name of a skill that the agent can load, so a text such as `$HOME` stays a text.

A widget can start a program of its kit beside the window, where the person sits, since his microphone is there and the session can run
elsewhere (88). Refused: a job of the session (50), which runs on the machine of the session. Both speak in lines of JSON, and the end of what
it reads ends it. While it says that it is busy, no newer furb cuts it. A kit that came with a folder starts one only once the person turned
it on for that folder (86), since a folder that he only opened would else hear him.

Measured on the sketch, on a Mac at work: a step that draws 40 rows of 5 pieces took 0.19 ms at the median, 0.2 ms at the 95th
percentile and 0.37 ms at most, over 350 steps. If a key at a real size ever needs more than `window-feel` gives to what follows the hand, this decision opens again.
Only a key or a click of a person speaks in his name. The furb before let the host judge that, which alone knows which step holds one (90): a file of Rust let a line out in such a step, or
when that very line began in one before. Now `receive` in `crates/furb-client/widgets/window.py` sets `me.acting` for such a step, `send` refuses each line of `SPEAKS` in any other, and `his` gives it back to what follows an answer. That is the state of the widgets as the proof (30), which any widget can write, so it holds off a mistake and no bad kit. Words that come after
the key, as from a voice, went by a promise: one event, its reader fixed, for 10 seconds, until he does something else (85). A pointer that
moves, a wheel, a focus or a key that goes up is no act of his.

A terminal that shows what its programs do, as Rex, gets the state by `OSC 7501`, as `../furb-rex/AGENTS.md` says. Not built yet: how to resume by `OSC 7577`
([its pages](https://www.superlogical.com/rex/docs/llms.txt)). `rex block call -s <session> -b <block> program_status` reads it back, so prove it so.

What a person sees of an agent. These are choices of the makers, and each may go. Only one that the owner accepted on images is settled, and says so with its day:

| Question | Taken | Weight, and what lost |
|---|---|---|
| What a program shows | While it works its own lines, as `window` says. At rest one row for all its acts, in plain words. A press brings each act, with what came of it, and its code | 90. The source with each output under it (45): it filled 40 rows, and the answer stood below them. One row for each act (70): a long program pushed the answer away |
| Where an answer is typed | Always in the input, which turns amber while a question has the keys. A question of another session stands as the same card and takes no key until he presses on it or `tab`, and `esc` gives the keys back. The card never changes its height | 88. In the card, with the input gone (40): the card moved under the pointer, so a second press missed. For another session a press that only leads there (60, the same card 85): he works from one session above all projects |
| When a question has the keys | The one of the page, one second after it came, while the input is empty: enter takes the lit choice, the arrows and a number move, a first letter begins a message, and `esc` puts it aside | 86. None before tab or a click (62): two judges who saw it beside another harness found no way to answer. Always (0): a key of a draft answered |
| What draws the cells and reads the keys | Code of furb, `crates/furb-client/src/window/draw.rs` and `crates/furb-tui/src/term.rs`: a box, a wrap, a mark under the pointer and the light over a word are more than a library gives, and what one would replace is some 60 lines. libghostty is the other end of the wire: it reads what a program writes and draws nothing, so it serves a check and no window | 86. termina (60): a true reader of keys, but the side buttons of a mouse and a new size give nothing, and an answer about an image comes out as typed letters. OpenTUI (45, not tried): a native library with a layout of its own beside furb. ratatui (55): 11 packages, 106 µs for the comparison of 198x66, and the layout stays ours. crossterm (40): its reader of keys is private and reads the terminal alone. termwiz (30): it knows no release of a key, no focus, no size and no answer of a terminal, for 52 packages |
| Where a notice stands | In the empty row under the room, also while work runs: the foot goes on saying what works, and no row of the talk moves. Several at once end on that row, and a page at its end moves up by the rows above it | 85. A row of its own (50): the room moved for `copied 1 line`. All of them over the end of the talk (40): one of three rows hid a whole answer |
| What gets shorter at the end of the room | It leaves empty rows, which what comes next fills | 88. The rows above move down (30). A block that keeps its greatest height (60): empty plates stay for good |
| What stands at the right | From 110 columns on a column from the top to the foot, on a ground of its own, until ctrl+b shuts it: the sessions, what this one changed, the accounts, and the context on the rows of the input | 88. Only once a second one works (60): the page then changes its width in the middle of the work, and the context has another place before and after |
| Where the model and the effort stand | Below his words in the input, since he changes them where he writes | 90. In the top row (50): far from where he acts |
| What comes to an agent from another one, a kit or a command | One folded row that says in plain words from whom it is and what it is about, and a press opens it | 86. Whole (30): on a real session most of the page was words that were for no person |
| A word of an answer that streams | It shows once it is whole | 84. Letter by letter (60): the part stands on a row that the whole does not fit, then leaves it |

How a window begins anew, after a build, another text, a fault or a kill, on a real session of days:

| Option | Weight | Why |
|---|---|---|
| **A snapshot of its widgets, one for all sessions with the same texts, and the last page as the window before left it in the terminal. The past is read anew, and what he typed and opened comes from the daemon** | 90 | The page stands in the first frame, and what he types goes to the widgets as soon as the sandbox is there, some 0.1 s later. A snapshot is 25 MB for all windows together, the last three stay, and nothing of a session stands in it, so an old one cannot be wrong. One that is missing is made first, which takes seconds: `fresh` in `crates/furb-client/src/window.rs`. The kits are not in it: they come with the first lines of the daemon. |
| The memory of its sandbox beside its slot, from which the next window goes on | 60 | It stood here until 24 December 2026: 1,130 million instructions until the last page, and 5,540 without it. Its texts had to be the same, so after most landings and most kills nothing fitted, all kits were compiled again for 3 s, and each window took 27 to 96 MB of the disk. |
| The entries of the session in a file of the window | 50 | A second truth, and the widgets read all of it again. |

Frames, plates and tables are Python in `crates/furb-client/widgets/`, and Rust knows only texts, rows and columns (85). As shapes in Rust (55) each new look
needs a build, and a kit cannot change one. A setting that says which kit stands over which, in the window as for the agents, had 88 in the furb before, and is not built now.

### What stands beside the room

| Question | Decision | Weight |
|---|---|---|
| When the list of the sessions stands | In the column at the right, also with one. Under 110 columns `ctrl+b` opens it over the room, and closes it | 88. Only once there are two (20 against it while a list held the agents of one session alone): a person goes between all his sessions from it, those of other projects too |
| Which sessions stand there, and in which order | Those that people began, under the name of their project, which a press folds: the project in view first, then the newest. Each keeps its place while it works, asks or is read, and those paused elsewhere are one row: `places` in `crates/furb-client/widgets/side.py` | 86. Who asks or works first (60, so it was until 26 December 2026): a row moved under the pointer with each reply. All of them (30): 19 that sleep fill the side |
| Which of many agents have a row | Up to five each. From six on who needs him, then a few that work, and one row counts the rest, `93 more, 3 at a limit, 5 working`, which a press opens in place: `few` and `rest_row` | 85. The first ones and a row that opens another list (50): he sees neither who asks nor how many work |
| Where the branch of a session stands | In its row, and only where it is not the first branch of the repository: the kit branch | 80. In each row (45): eight times the word `main` |
| What a row says | One row for each: its sign, its name, then what it does, which begins in one column for all, and at the end since when. Only the sign of the one in view turns. The pointer brings its model, who began it and what for into the foot, and two signs into the row: another name, and away | 88. Two rows while an agent asks or works (70): twelve agents filled the side, and twelve times the same model |
| When a session works | While its model answers or something runs for it, so from the moment when its request to the model is open, and one second more, so that its row does not flap between two replies. With an open request alone it has no sign and says what it waits for, and the count of who works leaves it out | 92. While an ask of it is open (60): `main` seemed at work for hours while it only waited for others. While a reply runs (50): the row flaps |
| What a press on a session does | The room shows its work alone, messages go to it, and `alt+left` or the arrow at the top goes back. `esc` does not: who pressed it to close a list sent his next command to another session | 84. The work of all in one room (62) |
| Who waits for several others | Its row names each of them with since when, and a press on a name opens that session. A name whose wait is as long as the time at the right shows none of its own, and `for` stands in the place of `waiting for` where the names need the room | 80. A row below for each name (50): the list moves under the pointer |
| How many lists of the sessions there are | One. Each way to it, by a press, a key or a sign in the input, opens the same list and goes to a session alike. `doing` and `sign` in `crates/furb-client/widgets/side.py` give the words for each | 80. One for each place (40): three orders and three ways to say who works |
| Who measures the width of the room | `me.width` is what the list leaves of `me.wide`, so no other widget changes | 88. Each widget asks what stands beside it (40) |
| Where its code stands | `crates/furb-client/widgets/side.py`, a file of furb that Rust joins to the widgets. A fault names that file and its line | 80. A kit of its own (78): the messages and `esc` of the core would have to know it |

The context stands at the right of the input, on the last rows of the screen, and never moves: its share, its bar and what it cost (88). What fills
it opens above these rows (84, below them 62), so the second press at one place folds it again. Under 110 columns it stands
in the row under the input. The daemon says how many bytes each part has, by `given("context")`, and the window scales them to the
tokens that the provider counted (86): `filling` in `crates/furb-client/widgets/context.py`. A tokenizer for each model (40) is a table of its own that no provider keeps for us, and the size of the
turns alone, counted in the window (45), needs the whole past there. After a cut and before the first answer the number is an estimate, a third of the bytes.

The price is about 32 MB for each window.

The window reaches the daemon through one door, `join` of `furb-protocol`, which gives two ends of a socket: that of the daemon at home, and
that of `ssh <machine>` with `furb link` elsewhere, once `furb --at` names one. So one piece of code reads and ends both, and the window knows no machine and no path of a daemon. The furb before
took one command that speaks lines of JSON on its stdin and stdout for both (82 to 88, by the two who owned its sides). A thread that joins the socket at home, beside another way for what is far (60), is the same work twice.
A link that ends starts again after 0, 0.05, 0.1, 0.25 and 1 second, then each 5, `AGAIN` in `crates/furb-client/src/window/link.rs`. The first come soon, since a kill is over at once.

An open window has one way for a program and widgets that are newer than its own (86): the top says so, and by a press there, `f7` or `/reload` the window becomes the newest one by `exec`, with the page of before on the screen until the new one is whole. A kit or a setting that changed is taken in place, by `takes_kit`. The furb before first started the new program beside itself, which made the snapshot of its texts, drew one empty page and ended, so what failed at that never got the window. Now the job `packs` of `prove.yml` plays the first stories of a build before a person can have it. Refused:

- A second window that shows this very session, with a copy of what the widgets keep and no terminal, before each newer program (65): it cost seconds, cases of its own in the terminal, the link and each act, and a page that begins anew in a tenth of a second needs no such proof. It also saw no fault of a later event.
- A text taken in place, in the sandbox that runs (62): it showed a save after 0.3 s where a new start takes 2 s on a busy machine. But the next start was another way with faults of its own, since what a file does as it is read ran in one and not in the other. For seven landings in a row, each of which began every window, the answer is a start that costs nothing seen.
- It becomes the new build and comes back when that fails (62): a program that ends at once brings nothing back, and the folder of the build before can be gone.
- The window before stays as the parent of the new one (45): each landing would leave one more process with its 32 MB.
- It waits until the daemon went over (50): that a build opens the logs says nothing of its window.

A widget that fails with what this session holds is not seen before: `show()` draws the one below it, and one that never ends is left out in a new sandbox.
The first page of another session waits for what that session itself answers, up to a second, and for no program of a kit (88): one took 0.6 s to start at a load of 200, and a press then stood still for it. Its row comes later. Until the session has told its past the page of before stands there and knows less than it shows: a press on it waits up to ten seconds, and what he types behind it (88). To act at once (0) called a widget that found nothing, and it said nothing. The place where he read is taken over as it was kept: to count it anew (30) needs heights that a new sandbox does not know, and on a quick machine, where the past came before the first frame, that frame stood near the end.

### Other faces than the terminal

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| Where the border to another face goes | Below the layout: a page of cells whose widths count in units of the face, which measures a text, draws a page and passes on keys, presses and the clipboard. Layout, wraps, scrolling, hover, selection and motion stand once | 90. At the tree of the widgets (60): a web page of 60 lines drew it right, but each face would write all of these anew. Each client with its own views on the socket (20): `../furb-voice` did, and shows no widget and no kit |
| The next ones | A native window of macOS, then of iPhone and iPad, both on that border. A web page comes after them | 90. The web page first (60): it needs no border here, so it proves none |
| Names | `furb-client` holds all that is shared, in two layers: what each client needs, the command line too, and above it what a client with widgets needs. `furb-tui`, `furb-macos` and `furb-ios` are its faces | 88. This crate keeps its name beside `furb-tui` (60): a face of macOS would then stand on a window |
| What draws the one of macOS | AppKit with CoreText, by objc2: each row a layer that is painted once and then only moves | 84. gpui 0.3.0 (66): the same page, half of the processor time and of the lines, but six times the memory, 291 crates for 31, a fifth of its public functions changed in one release, a fall of the process at an allowed call of an input method, and no VoiceOver on an iPhone. Paint of new rows over 5 ms on a calm Mac opens this again |
| Where the loop of the Mac window runs | In a `furb` of its own, which the app starts as a terminal does. The app draws the pages that come over a socket and sends the inputs, one page under way at a time, in bytes with the number of their form at the start | 84. A thread beside AppKit (70): a newer build, another session or a fault would each begin the window anew, and an iPhone, which runs no code made at run time, would need another way |
| Whether a page keeps what lies over other parts apart | Yes, as rows over rows | 82. Laid in already (55), 46 lines less: a feed that scrolls by parts of a row under a list has nothing to show at the edge of that list |

### Several windows of one person on one session

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How a session gets one more window | `furb NAME`: a window whose first view is that session. In Rex `ctrl+o` opens one in a pane beside this one | 90. A view that follows the log alone (35): nobody can talk there. A copy of the agent (0): two of them then do its work |
| Who can open one | Any kit, as `../furb-rex` does with the id of the session, and the core names no terminal | 88. A verb of the core for each terminal (30) |
| What the words hold | The program by the path that a new build renews, and each name of the environment that furb reads, set by `/usr/bin/env`, since a pane has another environment | 88. The file behind the link (20): it is the old build after the next one |
| Which draft and view it finds | Those of that session, which the daemon keeps for each person as the note `window.<id>`: `keeps_state` in `crates/furb-client/widgets/window.py`. So no window has a file, and none has to find its own | 88. The newest closed one of all (30): it opened on an agent with the draft for another |
| A name that does not live | It ends at once and says why, once the daemon told who does | 86. An empty view (20): nothing says what is wrong |

### The settings

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How a table, such as an account, is filled in | As a form in its place: a row for each part, with what it is for until something stands there. Of a secret it takes the place alone, and what he left unsaved stays until he saves it: `Form` in `crates/furb-client/widgets/settings.py` | 90. The TOML of the table in one field (30): he has to know its names and signs. A view of its own (55): the list goes out of sight |

## What proved false

- **A window that joins again forgets what it knew, so nothing stale stands there.** Each agent then had no model until a busy session told it, and the top said so. What stands holds until the session told who lives.
- **What shows in an open window shows in the next one.** A window that opens loads the kits by name, so a kit before `furb` was laid under it, and its part was gone. furb now always comes first, and a case opens the window again.
- **A program stands before all that it said.** Beside three other programs in a real terminal, `I repair it now.` stood below the command that it announced, and each of them told it first. A program now stands where its first act began, and what it said before stands above it.
