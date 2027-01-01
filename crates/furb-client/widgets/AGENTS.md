# crates/furb-client/widgets/: the widgets of furb

Load `window-widget` before you write a widget, and `window`, `window-feel` and `window-judge` before you change what a person sees or does. A docstring says what its function does: here stands what no function shows.

| File | It holds |
|---|---|
| `kernel.py` | the step of the sandbox, after `crates/furb-agent/interpreter/kernel.py` |
| `window.py` | the doors, the nodes, the state, what comes from the session and what goes out. It draws nothing |
| `widgets.py` | the widgets of the talk. `screen` puts them in their order, from `top` to `foot` |
| `work.py` | what an agent did, in the talk: a stretch of it as one row, a program with its lines, and what came of each call |
| `input.py` | the draft, the card of a question, the foot, what he seeks, and how a window closes |
| `news.py`, `silent.py` | what came that he has not seen and the way there, and a daemon that gives no answer |
| `context.py` | what the model reads, as the Python that it gets: at the side, and as a page. `text()` writes `~` for the home of a person, but for a piece that is a list |
| `settings.py` | `/config`, the form of a setting with parts, `/kits` |
| `side.py` | the sessions, what changed and the accounts, beside the talk or over it in a narrow window |
| `tips.py`, `stops.py`, `rests.py`, `ways.py` | tips of the foot, what stops several sessions, offers at rest, the way back |
| `views.py` | `/sessions`, `/model`, `/help`, what ctrl+p finds, and the menu of the right button |
| `parts.py` | the same window for an app: each thing by its name, only what changed, and what a hand did there. `me.parts` says that one draws |

- All files here but `kernel.py` run in one space. `check/hands.py` refuses a name or a press that two of them take, also one of a kit in `kits/`, but no `state()` of one name in two places: `git grep 'state("NAME"'` first.
- Widgets see a copy of the names of `window.py`, without those that begin with `_`, and it sees none of theirs: change its lists in place, `notices[:] = ...`, and what a `Sheet` needs of the talk `screen()` sets in `me`.
- `@draws("usable")` of a command gives False where it does nothing now, and None where it is nothing for this window, as the colors of a terminal in an app.
- No kit has a name here: give a door. `show("gave search", b)` that nothing defines gives `None`, and `@draws("gave search")` in a kit fills it. A word more to a `show()` raises in each kit that wraps that widget.
- What enter does with his draft, and for whom, says `aims()` alone: enter, the card, the row under the input and the foot ask it (88; each by itself 0: his words went to another session).
- A question that came while he wrote or spoke waits in one row until he is through (92; its card at once 0: what he was saying became the answer): ask `held(q)` before a card takes a key or a place. A kit that hears him draws `speaks`.
- `show("side")` runs first and sets `me.width`. Each screen shows `top` and `foot`, since kits wrap these, and all but a view in place of the talk show `input`.
- What answers his act stands below an open list, and what stood there before above it, half as bright.
- Of `me.faults`, which the daemon tells whole at each change, one that stops work and has a `why` is the card, each other is a row, and one of a setting draws nothing, since `ignored()` has it. A play waits for `it failed no net`, since `whys()` parts a line at its first colon or sentence.
- The row where he stands has `fill="mark"`, the one ground of the accent, on which the painter takes each ink from `mark NAME` of `theme()`, where `dim` and `faint` are plain ink. So a row says `dim` there as elsewhere, and what must stand out among its own words is `bold accent`. A mode that is on has `tab`.
- A piece of a row has two parts or three: `for s, look_, *on_ in pieces(x)`, a word by `shine()` is several, and `pieces("")` is one that is empty: an index into them counts it. `short()` takes the blanks in front away.
- `right` gets what the text of its row leaves, or two thirds of the row beside a long one: what can be long is text. What ends at the right edge is `text(.., end="right", grow=True)`. A `column(grow=True)` that parts two things keeps three rows, and so does the talk: the painter cuts them off the tallest part with no caret, so a field of choices lost its keys. What fills the height leaves them, or it says `yields`, as the gap of the side and a feed do. A row in a row takes all of the width.
- A row that is one choice gets a `fill`, and lights whole. A ground that takes a press and has named rows in it gives them `on="tell NAME"`. A wheel over such a row reaches it only where a cell of it stands left of the row.
- `room`, `over`, `floats`, `was`, `writes` and `since` of a view are words that `screen()` reads: a page that counted its rows in `self.over` lay over the talk.
- In a `Sheet` a field or a notice takes its rows from the list. The field for a change stands at the bottom of the plate (80, in its row 60: the rows below it would move). A row stands under the heading of what it is now: one that a press, another window or a fault turned goes there at once, and he with it (90; in its old group until the list opens anew 40). So give a list that a press divides its headings. `sets()` shows a value before the daemon answers, since a frame that no act of his brought comes up to 0.2 s later.
- A page of more than some hundred rows draws the parts near the screen alone, as `Context.draw()`, and of one tall row of the talk `afar()` does: `top` of a feed lays out all that it is given, and what stands above the screen is laid out below it once, so the way up knows its height. Each turn of the wheel runs `draw()` anew, so keep what it makes of a part, as `once()` there, and ask for the texts at its end before he goes to them, or the page jumps as each one comes.
- A place that can be pressed may have no call behind it: ask first whether `view.talk.acts.get(name)` is there. What can be pressed only sometimes bears its press always, or its 0.4 s begin anew there and his press is refused.
- What stands in a row only while the pointer is anywhere on it is `over=[[at its begin], [at its end]]`, which the painter lays there with no step: `me.rests` comes 0.35 s late, is empty between two things of a row, and serves for a tip alone.
- What he reads stays where it stands, whatever ends, opens or shrinks around it: the painter keeps as many rows in their place as it can, by their words, for as long as `room()` says `still`. `place.skip` counts the rows below the screen up to the end of the row `place.key`, which can stand a screen below it, and what an end that got shorter leaves empty the painter alone closes within 0.2 s, by the clock. Set `place` to the end by `to_end()`, only at an act of his, or the page falls.
- The event `laid` tells of whatever page was drawn, so `news.live` says whether that was the talk, and it comes 0.06 s behind it, only when a height or a place changed. So a row beside the talk that says what is in sight is wrong for some frames: name its item in `above` of the feed, and the painter asks before it shows. What a frame showed him is asked at the next draw, as by `looked()`, and `settles()` comes before anything counts from `place`. A `Hand` of `check/hands.py` is always silent: a law that draws on behind a step says `laid` itself.
- What `do()` gets is written at the end of the step: give it a copy. What `state()` holds, and what a `Program` prints, comes back with its keys sorted as texts: sort by a value, or send a list.
- What he just sent, `unsent()`, says nothing of its way for 0.3 s. A stop shows as `stopping` at what it ends, and has a row of its own only where no row of the work says who stopped it. While furb gives no answer `me.now` stands at its last word, so what waits for a time of his own act to pass waits for ever: ask whether that time lies behind `me.now`.
- His last act stands in `me.touched`, and `looks()` says whether a person looks. `me.near` says only that something shows at once, as the first answer to a question of the window, and moves with no hand of his. Ten minutes after his last act a frame waits the longer the more it takes, by `me.spent`: what must show at once there sets `me.spent = 0`, and never `me.drawn`, since a frame between a state and its rows sees an end with nobody behind it. No time that must be kept hangs on a frame.
- Before its first answer a list has no rows: it says so by `looks_for()`, and a view that asks furb has `seeks()`, so an enter waits there for the answer, and each key behind it. What he strikes before a session stands waits in `early`.
- What the session has not told yet is unknown and never none: "ended" only once `view.talk.come` is set, and `a.value` only once it is there. `last` of a session that has just begun is 0. Of other sessions `talks` holds only what came since this window followed them, as their list names no `runs`, and of one that asks him from elsewhere no row at all: say that nothing is there, or take something away, only once `talk.whole` is set.
- The state of a session comes before the rows of which it speaks, right after a kill as it was before that, and its `row` counts calls that no face gets. So what is here before its row waits for that row, and what follows the end of a program hangs on `then=`, which the daemon answers from the log at that end.
- What a line of the daemon has nothing for comes as an empty text or not at all, and both are one. A row of the log alone has each of its keys.
- A call with no `by` is work of a kit for itself: what counts, stops or words the work of a person asks for `b.by`.
- A command that raised has no `value`: what it wrote stands in `error` behind the first line. Of the fault of a program only its last line comes, so a verb ends its refusal with what he shall read. A text over 8 kB comes cut, `left` says by how much, and `lines` counts all that a command wrote: `whole_of(row, "value")` puts the rest into the row, once a frame, a search or a menu asked for it before.
- `wrote` and `last` of a reply are the end of its writing, and `end` that of its program. How a session stands and since when says `now_of(s)` alone, to the foot, each row and each count: the daemon never says `rests` between two replies, so nothing waits for the next one.
- `rows_in()` alone orders the page, so no end moves a text. A message of a person stands right above the first thing that came of the next reply behind it (82; a late answer moved up below its message 45: what is new would be out of sight), and never below a later message or a cut of the past, whenever its program ends.
- What opens by a press, a key or a command, beside the talk or in it, says so by `opens(name, shut)`, so that `esc` closes it.
- A row of the talk that can draw nothing yet or ever is left out in `settled()`, or in `spread()` while its program runs, as the `stop` that the engine sends behind each program that failed: one that stays parts the work around it into two rows, and a page can begin at it.
- `drawn_row()` gives a row of the talk as the frame before had it, until `me.seq` moves or `folds` change. What no row shows, as an answer that is the same, takes its step back: each step draws all rows anew. A state that a kit brought steps `me.seq` itself. A row that depends on anything else asks for its frame by `again()`, or is changed behind `drawn_row()`, as `with_line()` and `lit_row()` do: else a press shows nothing until the next word comes, and a law sees it only with `h.deaf = True`.
- The letters of a reply that is written step no `me.seq`, nor what has `@still`: `last_rows()` takes them, and each text among them is a row with the key `REPLY~N`, which it keeps in the log, also once its answer was cut. They come by whole lines of the program: a play that waits for a word ends its line before the pause. It stands there before it was said, while what comes before it in the program runs or is paused: a play asks `furb log` whether it was.
- What each row asks as it comes is asked hundreds of times in one step: ask once behind the page, in `pages()`.
- A row that stands for a call inside of a program folds under `PROGRAM|LINE`, or under `PROGRAM|CALL` where one line made several.
- `kits/questions` is on by default and draws the card of a question over `question`, `asked` and `choices`: play these with it and without.
- What puts words into the input asks first whether a draft stands there.
- A file is read once, into an image that each window with the same texts begins from, with no session, no size, no state and `me.now` 0: what needs them waits for `@on("open")`.
- What is worked out from a text of the session has a bound by its size and is kept, as `differs()`. That of each call stays on the call, as `ways_of()`: a session has more of them than a list of the last thousand holds, which then works out all anew at each frame, and a step that computes too long ends the window. Lines go through `aligned()`, since `difflib` computes in the product of its input.
- What a past held is what the last reply before its cut read, `read_around()`. Where no reply of it is here none stands: a size worked out from its letters can be wrong by a third.

## The sessions of a person, in the side and in `/sessions`

- What the daemon does not know of a session stands in the notes of the person, which each window of his has: `pins`, `groups`, `seen.ID`, `side`.
- Each folder and each worktree has a heading of its own, and those of one repository stand beside each other (88; one for the whole repository 62). A group that he names takes its place, since a session stands at one place only (80). No row stands below another: who began it says its tip.
- A new talk is a session of its own (88, an agent in the same session 60). It begins on the machine in view, `begins_in()`. Until it is there all that he writes and sends stands in the note of the one from which he asked, by `later.waits`, whose own draft waits in `later.own`: so a start that fails, a kill and the next window have one way back (90; told apart by its text at the end 40: each case was one more repair).
- A dot says that something came since he last looked (82). `unread()` takes `said` and not `last`, which moves by what furb does by itself (90), so no key, guard or wait hangs on `last`.

## See and prove it

- `check/hands.py` plays keys, presses and drafts on these widgets alone. It reads each file anew for each fault, so an edit of another ends it with `stands 0 times`, and a plant whose text you changed is `BLIND`: play it in a clone. `check/lives.py` draws the real sessions of this home, which hold what no `Hand` does, and `No real session was judged` is no green: both before each commit, since a row that raises there holds each newer furb back from him. It cuts and wraps no row, so a height is `h.own["tall"](node, 82)`, and only a real window shows whether all fits. `--once` names in 5 s each law whose line you changed. A card takes back a press of its first 0.7 s: `h.rest(3)` behind `h.asks()`.
- After a change of a row that stands while work runs, of `page()` or of the feed of the painter run `check/motion.py ends reads streams`: no play sees a row that jumps or is gone for one frame.
- For each kit that you changed run `check/look.py` with its folder, a program that runs and a `look`, and read the notices: a widget that raises tells it there.
- A window that computes all the time: count first its steps by their events. When the fuel ends it, `faults` in the home names the kit whose code ran, or none when it is furb itself, at times one pattern of `re` in which two repeats can take the same signs.

## How the draft of one window comes to stand in the next one

The draft is a note of the person, `What::Note`, which each of his windows hears by `Told::Notes`. The daemon keeps and never merges, so what happens to two drafts is decided in `input.py`.

- Each value is told whole (90, letters that merge 45: two merged sentences are one that he never wrote).
- A draft is one piece that moves whole between the input, its other mode and aside: `born` names it, and `by` holds the last change of each window that is in it. So of two states one is older, or both went on apart (95; one count for all windows 0: words were lost; joined from what both had last 62: a phone with an older text wins).
- `over` holds the `by` with which a draft ended. What holds a change that its end did not know goes on (92; taking it away lost words).
- One place holds one piece. In the input that is the one that he began after his last act in the window, else the newest. Who loses waits one key up, last in `past.said` and named by `draft.beside`, and one that begins with the other takes its place.
- A message ends the draft that named it, also after a kill between the two (92, a second line behind the message 30).
