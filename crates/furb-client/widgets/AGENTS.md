# crates/furb-client/widgets/: the widgets of furb

Load `window-widget` before you write a widget, and `window`, `window-feel` and `window-judge` before you change what a person sees or does.

| File | It holds |
|---|---|
| `kernel.py` | the step of the sandbox, after `crates/furb-agent/interpreter/kernel.py` |
| `window.py` | the doors, the nodes, the state, what comes from the session and what goes out. It draws nothing |
| `widgets.py` | the widgets of the talk. `screen` puts them in their order, from `top` to `foot` |
| `work.py` | what an agent did, in the talk: a stretch of it as one row, a program with its lines, and what came of each call |
| `input.py` | the draft, the card of a question, the foot, what he seeks, and how a window closes |
| `news.py` | what came that he has not seen: where the page stops for it, the row that counts it, and the way there. `silent.py` tells of a daemon that gives no answer |
| `context.py` | what the model reads: its panel at the side, and the page with each part of it as the Python that the model gets. `text()` writes `~` for the home of a person, but for a piece that is a list |
| `settings.py` | `/config` with each value in one column, the form of a setting with parts, and `/kits`. Its `Values(Sheet)` is a list of names with a value behind each |
| `side.py` | what stands beside the talk, and over it in a narrow window: the sessions, what changed and the accounts |
| `tips.py`, `stops.py`, `rests.py`, `ways.py`, `ended.py` | tips of the foot, what stops several sessions, offers at rest, the way back, ends that he asked for |
| `views.py` | `/sessions`, `/model`, `/help`, what ctrl+p finds, and the menu of the right button |

- All files here but `kernel.py` run in one space, so a new name takes the place of an old one for all who call it: `check/hands.py` refuses a name that two files define, a def or a constant that stands twice in one, and a press of one name in two files, of kits too: a kit that takes `on="part 3"` hides the `part` of all others.
- Widgets see a copy of the names of `window.py`, without those that begin with `_`: change its lists in place, `notices[:] = ...`. A kit sees the names of `window.py` alone.
- No kit has a name here: give a door. `show("gave search", b)` of a widget that nothing defines gives `None`, and `@draws("gave search")` in a kit fills it.
- `hints()` puts `show("standing")` at the left of the foot and always keeps `esc`, the way out. At rest what the input takes stands before what a kit offers.
- `show("side")` runs first and sets `me.width`. Each screen shows `top` and `foot`, since kits wrap these, and all but a view in place of the talk show `input`.
- A list over the input lies over each `notice()`: what he must read while it is open stands in the list.
- A `@draws` that raises gives what stood below it and says so in one line. What shall not stand is left out before `show()`.
- `[words(x)] * bool(x)` works `words(x)` out also when nothing is there: write `[words(x)] if x else []`. `check/hands.py` refuses the form with `x[0]`.
- What has a name is drawn by `named()`, the one door for the sign and the ink of its kind, wherever it stands. The row where he stands has `fill="mark"`, the one warm ground, and a mode that is on has `tab`.
- A piece of a row has two parts or three: `for s, look_, *on_ in pieces(x)`. One with no press gives it to the row below it. `short()` takes the blanks in front away.
- `text(right=.., w=9)` with nothing at its left cut `effort` to `effo`. A word that ends at the right edge stands behind a text with `grow=True`, in the `w` that `measured()` gives it. A `column(grow=True)` that parts two things keeps three rows for itself: who fills the height of the window leaves it these.
- A row that is one choice gets a `fill`, and lights whole. A ground that takes a press and has named rows in it gives them `on="tell NAME"`.
- `room`, `over`, `floats`, `was` and `writes` of a view are words of `screen()`, which asks each view for them: a page that counted its own rows in `self.over` lay over the talk as soon as he scrolled. Give a value of your own another name.
- A `Sheet` keeps `tells` rows free under its field for what the lit row says, so no row of the list moves as he goes on: what is new at its foot is counted there. The field for a change stands at the bottom of the plate (80, in its row 60: the rows below it would move). A row stands under the heading of what it is now: one that a press, another window or a fault turned goes there at once, and he with it (90; in its old group until the list opens anew 40), and `Sheet.ground()` lights it for a moment. So give a list that a press divides its headings. `sets()` shows a value before the daemon answers, since a frame that no act of his brought comes up to 0.2 s later.
- A page of more than some hundred rows draws the parts near the screen alone, as `Context.draw()`, and of one tall row of the talk `afar()` gives what stands far away as empty rows: `top` of a feed lays out all that it is given, and what stands above the screen is laid out below it once, so the way up knows its height. Each turn of the wheel runs `draw()` anew, so what it makes of a part is kept, as `once()` there, and the texts at its end are asked for before he goes to them, or the page jumps as each one comes.
- A place that can be pressed may have no call behind it: ask first whether `view.talk.acts.get(name)` is there.
- What shuts a list that a press opened stands below its rows that scroll.
- Between two things of a row `me.rests` is empty for 0.2 s: what stands only under the pointer stays half a second longer.
- What he reads stays where it stands, whatever ends, opens or shrinks around it: the painter keeps as many rows in their place as it can, by their words, for as long as `room()` says `still`. `place.skip` counts the rows below the screen up to the end of the row `place.key`, which can stand a screen below it, and an end that got shorter leaves empty ones there. `place` outlives a restart, with `top`, the row at the top of the screen, from which a window of another size opens: set it to the end by `to_end()`, only at an act of his, or the page falls. The event `laid` tells of whatever page was drawn, so `news.live` says whether that was the talk, and it comes only when a height or a place changed: what a frame showed him is asked at the next draw, as `looked()` in `news.py`, and `settles()` takes the place that a silent painter kept before anything counts from `place`. A `Hand` of `check/hands.py` is always silent: a law that draws on behind a step says `laid` itself.
- What `do()` gets is written at the end of the step: give it a copy. What `state()` holds, and what a `Program` prints, comes back with its keys sorted as texts: sort by a value, or send a list.
- What he just sent stands by `unsent()` until its row comes with the log, in the words that it will have there, a stop and a pause too, and says nothing of its way for 0.3 s. While furb gives no answer `me.now` stands at its last word, so what waits for a time of his own act to pass waits for ever: ask whether that time lies behind `me.now`.
- `look()` asks again only when something draws, each ten seconds at most. Before its first answer a list has no rows: the keys that he strikes before a session stands wait in `early`.
- What the session has not told yet is unknown and never none: "ended" only once `view.talk.come` is set, and `a.value` only once it is there. Of other sessions `talks` holds only what came since this window followed them, and of one that asks him from elsewhere no row at all: say that nothing is there, or take something away, only once `talk.whole` is set.
- The state of a session comes before the rows of which it speaks, and its `row` counts calls that no face gets. So what is here before its row waits for that row, and what follows the end of a program hangs on `then=`, which the daemon answers from the log at that end. A fault that no fresh session shows can need a rewind before it.
- A window takes a newer furb by itself once he let it be for half a minute with nothing open, `takes_newer()` (86; once all his windows rest 75: one that is never at rest holds up all). The terminal keeps the old page over that, so the first one of the new window waits for its session, 0.6 s at most, `not_yet()`, and a link that is back within 2 s shows nothing.
- A call with no `by` is work of a kit for itself: what counts, stops or words the work of a person asks for `b.by`.
- A command that raised has no `value`: what it wrote stands in `error` behind the first line. Of the fault of a program only its last line comes, so a verb ends its refusal with what he shall read. A text over 8 kB comes cut, and `left` says by how much: `whole_of(row, "value")` puts the rest into the row, once a frame, a search or a menu asked for it before. A path in `words` stands from its agent: ask `file_of(b)`.
- `wrote` of a reply is the end of its writing, and `end` that of its program. The row of the reply that this end wakes comes a moment later: until then what shows goes by `seems_busy()`, and what a key does by `at_work()`.
- The rows of the page stand by `place`: what runs last, what ended by its last act, so one moves. `at` is when it began.
- `view.was` and `view.ahead` hold places, each by `stood()`: the side button of a mouse goes through all of them by `goes_back()`. `esc` never changes the session: it closes what he opened last, so what opens by a press, a key or a command beside the talk or in it says so by `opens(name, shut)`.
- A row of the talk that can draw nothing is left out in `settled()`, as those of the agent to itself and the `stop` that the engine sends behind each program that failed: one that stays parts the work around it into two rows, and a page can begin at it, so its end stood below the screen. A `Hand` sends no such stop, so only a play shows it.
- `drawn_row()` gives a row of the talk as the frame before had it, until `me.seq` moves or `folds` change. What no row shows, as an answer that is the same or the last word of another session, takes its step back: each step draws all rows anew. The letters of a reply that is written count as no word there, nor for `@still`: `last_rows()` takes them, and each text among them is a row with the key `REPLY~N`, which it keeps in the log. It stands there before it was said, while what comes before it in the program runs or is paused: a play asks `furb log` whether it was. A state that a kit brought steps `me.seq` itself. A row that depends on anything else asks for its frame by `again()`, or is changed behind `drawn_row()`, as `with_line()` and `lit_row()` do: else a press shows nothing until the next word comes, and a law sees it only with `h.deaf = True`.
- A row that stands for a call inside of a program folds under `PROGRAM|LINE`, or under `PROGRAM|CALL` where one line made several.
- What a word of a command can be stands by `@completes`, and the type of its argument names it.
- `kits/choose` is on by default and draws the card of a question over `question`, `asked` and `choices`: play these with it and without.
- What puts words into the input asks first whether a draft stands there.
- A file is read once, into an image that each window with the same texts begins from: no session, no size and no state stand then, and `me.now` is 0. So nothing at its top is worked out from `kept`, and what needs them waits for `@on("open")`.
- `keys.on` names the view that has the keys, and `holder()` gives it, or the input. One that stands without the keys, as the card of a question, is in `views()` too.
- What the widgets may hold stands in `check/bounds.py`, which tells your count too. What is new goes into a kit, and a function here that takes only names of `window.py` can go there.
- What is worked out from a text of the session has a bound by its size and is kept, as `differs()`. Lines go through `aligned()`, since `difflib` computes in the product of its input.

## The sessions of a person, in the side and in `/sessions`

- What the daemon does not know of a session stands in the notes of the person, which each window of his has: `pins`, `groups`, `seen.ID`, `side`.
- The project of a session is its repository, so all worktrees stand under one name (88). A group that he names takes its place, since a session stands at one place only (80). In the side a session of another project takes one row, its name and then its project (86; a heading above it 60: two rows for one thing, with no reason to see).
- A row keeps its place as others work, or a second press meets another one (90): those of this project stand by their birth. Those of his other projects stand by who asks and who works, so there a row can move.
- Archive ends what runs in a session and takes it out of the list. `/sessions` finds it, and a word to it opens it again, so it asks nothing first. To remove one asks (90).
- A session that an agent began takes the same acts, in the same order and words (90), and stands below the one that began it.
- What he keeps at the top bears `▴` behind its name (78; `⤒` 55 is missing in some fonts). Over a narrow window the list stays through each act that arranges it.
- `/sessions` groups by his groups and by project, those that ask first in each, and the archived last. Grouped by what he can do, as Waits for you, Working and Idle, with the archived as one row, it had 88, and below their projects 60: ten filled 21 rows of a phone. It names no command.
- One that asks him keeps its row and its heading when the side has no place for all (92).
- What he sent in the other sessions of the project comes by the line `sent` of the daemon (84), for the arrow up and the grey rest, and no key waits for it.
- A new talk is a session of its own (88, an agent in the same session 60). It carries his draft, `begins_in()`.
- A session that an agent of another project began has a row in the side only while it asks him (90; a row for each 20: 37 agents left no room).
- A dot says that something came since he last looked (82; only what ended while a window was open 60). `unread()` takes `said` and not `last`, which moves by what furb does by itself (90).
- ctrl+r opens the list of all that he sent, as each shell has it, so the key for Python is ctrl+y (84). A row is named by its hour, since two texts can begin with the same line.
- Several that he chose by `tab` take one act together, and its word says how many: `pause 3`.
- `esc` never leads to another session (90; to the one before 40: who pressed it to close a list gave his next command to another agent). `alt+left` does.

Decided before, and not here yet. Bring one back by its reason:

- The name of a project opens it and its sign folds it (82; the name folds 40).
- `f8` goes to the next session that asks him (75): first the one that the row above the input names, then by the ids, since an order with a memory would go to and fro.
- The logo of a project is a file of its repository, `.furb/logo.png` first (86; the picture of its owner at GitHub 50). It is kept for a day, since to seek them takes seconds. It is two images, for dark and for light paper. A file named for that paper is taken (`mark-dark.svg`), unless only another one of that name is seen there: some name the paper and some the ink. With none, a logo of one ink takes the ink of the paper (90; a light plate behind it 30: a white box on a dark window), and only one of several colors gets a plate. Each image has just the pixels of its two cells, or the terminal blurs it.

## See and prove it

- `FURB_ROOT=<your tree> target/debug/furb` shows the widgets of your tree with no build. An open window keeps the widgets with which it began until `f7`, which takes the changed ones and goes on where you were. Leave none open so on the session of a person: it would start the next daemon with that `FURB_ROOT`.
- `FURB_PLAYED` and `STILL` name a program and its texts that stand still, for a play that makes no copy of its own. Copy a program after an `rm`, as macOS kills one written over.
- `uv run -q --no-project -p 3.14 python -B check/hands.py` plays keys, presses and drafts on these widgets alone, in half a minute, and `check/lives.py` draws the real sessions of this home, which hold what no `Hand` does: both before each commit, since a row that raises there holds each newer furb back from him, and the first for a fault that needs an odd moment, as a key right as a question comes. It cuts no row, so whether all fits shows a real window alone, once at each height from 22 to 41. A law there holds with its planted fault, so one whose line you changed says so by `LookupError`. One that is BLIND never did what it says: print `h.page` with the fault in. A card takes back a press of its first 0.7 s, so `h.rests(3)` stands behind `h.asks()`, and a word that he answered with before stands in the talk too.
- After a change of `page()`, `news.py` or the feed of the painter run `check/motion.py ends reads streams`, with the environment of a play: it films each frame, and no play sees a row that jumps or a count that is gone for one.
- A law of `check/hands.py` on a widget goes to `dx` as a patch that was played, behind the commit of the widget, and `write()` refuses you that file: look first for one that it makes needless. Before a commit play your story and all of its table. A model whose program only said something is not asked again: each `model` behind it needs a `send` of its own. `\n` in it is a new line of the program, so a text takes `chr(10)`, and what a search shall find stands neither in its code nor at the end of the page, where each command leads. For each kit that you changed run `check/look.py` with its folder, a program that runs and a `look`, and read the notices: a widget that raises tells it there.
- A window that computes all the time: count first its steps by their events. What depends on nothing but what came is `@still`. A row of a list never goes through the whole list, and one step holds up to a dozen keys of a held one. When the fuel ends it, `faults` in the home names the kit whose code ran. With none named it is furb itself, at times one pattern of `re` in which two repeats can take the same signs. What a frame shows is never let go of, or it is asked for again without end: one row can stand for forty programs.

## How the draft of one window comes to stand in the next one

The draft is a note of the person, `What::Note`, which each of his windows hears by `Told::Notes`. The daemon keeps and never merges, so what happens to two drafts is decided in `input.py`.

- Each value is told whole (90, changes of letters that merge 45: he has one pair of hands, and a merge of two sentences is one that he never wrote).
- `State` counts each change of a `text`, and keeps when it began. Of two windows with the draft that began at one moment the higher count stands in both, sent and deleted too (88; to compare the texts 45).
- Two drafts that began apart: the one here stands, the other waits one key up from here, `draft.beside`, and one that begins with the other takes its place (88, a question to him 40, the newest alone 0, since words of his would go).
- A thing in the draft, as a picture, is a sign of its own with what it stands for beside it (`thing_at`). Older furbs wrote the draft out as its message would be sent (85, since another client would have to know what a chip of the terminal is).
- He rests for a moment, or types for some seconds, before it is told (80, each key 50, since each is a write to the disk).
- A message ends the draft that named it, also after a kill between the two (92, a second line behind the message 30).
