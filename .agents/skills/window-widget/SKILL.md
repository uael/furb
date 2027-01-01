---
name: window-widget
description: Use before you write or change code of the window of furb, such as crates/furb-client/widgets/*.py or the window.py of a kit, for a widget, a view, a row, a key, a press, a menu, a tip, a command, a dialog or a state that outlives a restart.
---

# A widget of the window

Read `window` first for what it should look like, and see each change by `window-judge`.
Begin a view from a copy of `ran/window.py` in the folder of this skill, a whole one in some 60 lines with each door that a view needs. `kits/README.md` lists every door, part and event. Read the function that you call in `crates/furb-client/widgets/window.py`.

## Where it goes

Put a fact into a row that exists before you add a row, and a row beside a part before you make a view. A view of its own is one class. What he chooses or does something in is a `Sheet`, what is read for long is a `Page`, and rows over the input are a `View`. For these a door alone does not say how:

- What he types behind a command goes to its last argument with all its spaces, since `key=value` takes one word.
- While `me.width < me.wide` the side stands and tells the accounts, so your foot says nothing of them.
- What he can bring back goes into his past by `keeps(whole())`, with `/run ` before it for Python: the `text` of `state("draft")` alone holds one sign for each paste, picture and file, and its `things` what it stands for. A message that comes back names the session for which it was.
- To move the page to a thing: `place = state("place")`, then `place.key, place.skip = KEY, rows below the screen`, and once more after `laid`, since a height that was never drawn is a guess.
- A list to find in by a word is a `Sheet` with `said=` in each `item()`, as /kits: it stands in place of the input and says the lit row whole below its rows, so none moves. `me.width` is its own while it draws, and its rows and its foot have `me.width - 4`, never `within()`, which is the room of the page. With `room = False` the input stays, as in /rewind, which dims in the talk what would go. Its lit row is held by the name of its `item()`, also in another group.
- What a press opens below its row: `on=f"more {KEY}"`, with the key of the row on the page, keeps that row in place, and `folds.get(f"more {KEY}")` says whether it is open. Without it, at the end of the page, what opened lies below the screen.
- The first page draws `welcome` and no row of the talk until his first message, since a command or a press of his keeps it (`talked()`): what such a one says stands there by `Answer` alone, and behind that message in one quiet line that a press opens (`first_said()`). So a law about its row says something first. And what must show in both, such as how far a beginning is, goes into both, as the kit `setup` does.

## A widget is a function of what is known now

It gets `below` and its item, reads the session, and gives a node. It keeps no copy of the session, for the next frame asks again.

- The `value` of a `bash` in `view.talk.acts` is the text that it wrote, with `exit` beside it, and `out` what came so far. A `read` has `lines`, and a `write` `lines` and `gone`. `commands()` holds each command of furb and its kits, with its words, their defaults and what it is about. What your kit tells a call by `tell()` stands in `printed` of that call, and in no row.
- `page()` is what the talk shows now, each row one thing or a list of several, so ask `in_row(row)`. `view.talk.log` is all of it that is here.
- The row of a call shows the last line that its command wrote, while it runs too, cut to the room that is there. So what a program of a kit must tell the person in that row is short and comes last.
- When `look.py` fails, a line says `KIT cannot look: ..`. What a press depends on is looked at when the thing that he can press is drawn, and not at the press.
- While the window draws it, a `look()` is asked again 10 seconds after its answer, or 2 once a command or a write of the session ended. Give `every=30` for a program that needs the network. One with no end in 10 seconds leaves what stood there and says nothing.
- To ask a `look()` again after a command, give its entry in `seen` `["at"] = 0`: once popped, a key before the answer finds `None`. Pop only one whose old answer misleads, as the list of what he sent, and draw `None` as not here yet.
- What a hook changes with no act of his shows within 0.2 s, and at once when it stands in `state()`.
- Name a thing by what it is, as `f"{a.talk.id} {a.name}"`, and never by its place in a list, also the lit row and an act: others come and go above it at any moment, and enter then takes another one.

## Nodes

```python
text("cargo test", lead=icon("done"), right=[("  ", ""), ("exit 1", "warn"), (f"{'6s':>8}", "faint")], cut=True, role="code", fill="mark", on="open bash12")
```

- `aside` in the style of a `lead` keeps it out of a copy. The text gives way to `right` and can touch it, so begin that with two spaces. Fill the text with blanks by `ljust` where the end matters more.
- One row can hold several things to press, each a piece of its own. Give code and the output of a command `role="code"`, so what he copies stays whole, and an address in it: any other row with `cut=True` leaves out one that has no room. All cells with one name light together, so give the whole row one name, and a second name only to a second act, as `■ stop`.
- Give a column of a table its `w`, and the first words of an `item()` their room by `cell(name, wide, look)`, or each row has other columns.
- `plate(x, "fill", edge="bar", style="you")` is a card, `plate(x, "float", soft=False)` a menu.
- What `markdown`, `python`, `inline` and `table` give is kept for the next frame, so make a changed copy of such a node. Text from a command goes through `plain()`, or it steers the terminal.
- A `Page` counts nothing: `me.room` is the rows that its place had in the last frame. `text("")` holds an empty piece, and `text()` holds none.
- Give `code()` the whole statement and cut the pieces after it, by `by_line()`: a text that was cut first colors all that follows it wrong.
- A sign can take two columns, so `len()` is no width: `measured()` is.

## A view that takes the keys

- The answer to a command of your view stands in the talk behind the sheet, so a refusal looks like a press that did nothing. Give `run()` or `send()` a `then=f`: `f(value, why)` hears it, and shows why at the row that he pressed. A verb that does several things raises `Refused` when none was done, or it counts as done.
- Beside a `Page` or a `Sheet` neither the input nor the card of a question shows. So what must stay in sight then is a `notice()` or a view with `floats = True`.
- What a `Page` does not know does nothing, and in a `Sheet` a letter seeks, so none falls into the draft behind it.
- A view comes back over a new version of its file, a restart and a kill, by its name, since `keys.on` is kept. What it shows must stand in `state()` too: its own attributes begin anew, also at each `show_view()`.
- `esc` takes one step back, by an `ends()` of yours that ends with `super().ends()`, and its word stands in `keys()`.
- In a list of your own keep the first row that shows as a state, and move it only when the chosen row would leave the screen. Else the second press meets another thing.
- What your kit adds by `hints` shows only while the input has the keys.
- The foot of a view comes from its `keys()`, so all its keys stand in that list, also one with no word in the foot. `esc` stands last, and is the one that always has room.
- `file PATH`, `link URL`, `clip TEXT`, `key NAME`, `view NAME`, `goes ID`, `orders /LINE` and `writes TEXT` as `on=` have an act already. `key NAME` presses that key where the keys go, so a sign on the page that acts gets a `@press` of its own.
- `wheel(self, rows)` of a view gets the rows, below zero upward. `on="tell ran"` takes the wheel and a tip, and no press, also as a piece of a row that takes one. A piece with a tip of its own there gives one more word to the press of the row, as `context mark`.
- One step can hold many keys and turns of the wheel, and nothing is drawn between them. So a function that moves by what the last frame measured writes the new place into that measure too.

## State

| It holds | Where | It lives |
|---|---|---|
| what he chose, folded, wrote in this session | `own = state("ran", on="", open=False)` | through a new version of the file, a restart and a kill |
| what he keeps for all his sessions | `note("ran.pins", [..])`, read from `me.notes` | in each window of his |
| what is computed again | `cache = types.SimpleNamespace(key=None, rows=[])`, and an attribute that you put on an `Act` or a `Said`, which lives as long as the window | until the file changes |

A window of a kit sets one of its settings by `send("set", name="kits.NAME.KEY", value=.., place="person")`. That takes a moment, so what he chose stands by your own state until then.
What the agent of your kit holds, such as a mode, reaches each window by its name in `held` alone: `"plan" in view.talk.state.get("held", [])`, as the kit `plan-mode` does. It stays after a compact, and `printed` keeps only the end of a long print.
In the first frames after a restart `view.talk.acts`, `me.who`, `commands()` and `me.settings` are still empty, also at a command typed right then, until `view.talk.come` says that the session is here. So empty no state there, and take them as you draw.
`state()` is kept once an attribute gets another value: `own.shut = [*own.shut, path]` is kept, and `own.shut.append(path)` is not.
A dict that `@on("row")` fills is empty after each save of the file, since no row comes twice. So take what was said from `view.talk.log` and `view.talk.acts`: a page of the past brings older rows again.

## What it says for him

A `send()` that speaks for him, and each `run()`, goes out only in the step of a key or a press of his, or in the `then=` of one. What he typed himself goes by `hands_on(python, words)`, which keeps its order while his session still opens.
Before you change words, look for each old one in all of the repository, in any case, since a menu begins it with a capital: a play waits for it, `window.py` compares it with what the daemon or a program of its kit said, and a short word in quotes can also be a key of `state()` or an attribute. Such a one stays, or what it is compared with changes in the same commit.
A command of your kit's `agent.py` does what the session must do. The widget runs the command and shows what comes back, by `then=`. What must follow the command, such as a new look at the changes after a commit, the verb of `agent.py` does before it returns.
A command of `window.py` hides the one of `agent.py` with the same name, and its signature gives the words that complete. So give it the same words, `def schedule(what="", every="", off="")`: with some it runs the verb, and with none it opens the view.
A view can open with no key of his. So one that asks the session for something shows then what stands already, and says which key looks. What a hook such as `@on("view")` has to send, keep in `state()` until the next `@on("strikes")`.

## What a frame costs

All widgets run again at each key, each move of the wheel, each second and each turn of a spinner, in a sandbox slower than your Python. All of them together have the time of `window-feel` for what follows the hand, in a session of some thousand calls. A window that computes for too long begins again without the views of the kits, and says so.

- Compute from all calls only when something came: put `@still` on a function that takes no words. What calls `look()` or `given()` takes none of it, or nobody asks again.
- With words, compare by a key of your own:

```python
key = len(view.talk.acts), len(running())
if key != cache.key: cache.key, cache.rows = key, sorted(...)
```

- **No frame reads the whole of a text that a call wrote, printed or gave.** What has ended changes no more, so work it out once, by `functools.lru_cache` on a function of that text or under the name of its call. `short()` cuts before it reads.
- The first draw of a thing counts too, for a turn of the wheel brings it. Do not seek a line within a long text, `line in text`, but its words in a set of the words of that text, and only for the lines that show.
- Slice a list to the rows that fit before you make nodes. A table that a file of furb works out as it loads costs a window nothing, since it stands in the snapshot of the widgets.
- `each_second()` draws at the next second, for seconds that show, and only while something runs. `again(wait)` holds for this step alone: in a hook keep the hour in your state, and let the widget call `again()` until then.

## A wrap meets other kits

- The menu of a person joins those of all kits, and a command or a key belongs to the one that came last.
- A `@draws` changes only what is asked by `show()`. `found()` and others are called by name, so no kit changes them. All kits share the names of `show()`: `git grep 'draws("NAME"'` before you take a new one.
- `below()` can be `None`, and another kit can have made it something else. Look at `below()[0]` before you go into it, and give it back untouched when it is not what you know.
- An offer that matters is short: where the foot has no room, what a kit added goes first. A word about work stands in `top` or in `standing`.
- To change a node inside, search it by its kind and its value, as the node `"e"` whose value is the draft, and never by its place: a new frame around the input hid the words of a kit that counted places.
- What you add to a row takes room from it: give each part to `in_room()`, what matters most first, as its forms or as `fitting(said, least=, most=)`, which is cut to its room. Named again it gets more. Never count widths of your own.

## Its check

A kit holds what a person must be able to do in its `check.py`: `play.prove(KIT, {name: (story, (old, new))})`, as `ran/check.py` beside `ran/window.py`. The name of a story behind the command plays that alone. What a key, a press or a draft does in it at an odd moment stands beside that as a law of `check/hands.py`, in a second: `@law((FILE, old, new), kits=[KIT])`.
After a change of what stands where on the page, play `kill window`, `kill daemon` and `kill all` in a long session, and see that the page stands that stood: no other story looks at that.
A function of a key that returns nothing took it, and `return False` hands it on to the one before, the newest first. So a new use of a named key goes into the function of that name, or that one returns False. Play each key of a pair, in each view that shows its hint. One that notes a first press and returns False asks itself what lies open.
