# Write a kit

A kit is a folder with a little Python that adds one thing to furb: something the agent can do, a command, a page in the window, or a job that goes on by itself.

| File | What goes in it |
|---|---|
| `kit.toml` | a `title` of up to 10 letters, `about`, one line on what the kit does, and its settings. The only file that a kit needs. With a new `name`, `was = ["old"]` keeps what users set under the older one |
| `agent.py` | code inside each agent, next to its own programs |
| `look.py` | functions on the machine |
| `window.py` | code in each open window |
| `bin/` | programs that come first in the `PATH` of each command. They get the name of the call in `FURB_CALL` and the folder of the project in `FURB_TOP` |

Take the first that is enough:

| For | Folder | On by |
|---|---|---|
| this session | `$TMPDIR/../kits/<name>` | `await call("furb", {"do": "set", "name": "kits.<name>.from", "value": "kits/<name>", "place": "session"})` |
| this project | `.furb/kits/<name>` | the same with `".furb/kits/<name>"` and `"project"` |
| all sessions | `$FURB_HOME/kits/<name>`, in `~/.furb/home` | its `kit.toml` |

`/kits` turns it off.

# In the agent

Read [`engine.py`](../crates/furb-agent/text/engine.py) first, whole: your `agent.py` can use every name in it and every module that it imports.

## A complete kit

`kits/watch/kit.toml`

```toml
title = "Watch"
about = "Tells the agent when a command says something else"

[settings.every]
title = "Run it again after"
type = "seconds"
default = 60
about = "How long a watch waits before its next run"
```

For a number, `words = { "0" = "no limit", "*" = "* tokens" }` shows values as words, which the user can type too, and `*` is every other number. The other types are `text`, `number`, `yes or no`, `model`, `secret`, `table`, `list`, and a choice such as `left or right`.

`kits/watch/agent.py`

```python
"""watch: runs a command again and again, and wakes you when it says something else."""
COMMANDS = {"watch": "Hear when a command says something else"}
vars(me).update({"watch": {}, "watches": 0} | vars(me))

def watch(command: str, every: int = 0):
  """Run a command every so many seconds, or as often as the user set, for a name such as watch1, which stop() and pause() take."""
  me.watches += 1
  name = f"watch{me.watches}"
  me.watch[name] = command, every
  start(_go, name)
  return name

async def MINE():
  if me.watch: yield "me.watch"

async def _go(name):
  last = None
  while name in me.watch:
    command, every = me.watch[name]
    if not {"", name} & held:
      out = await bash(command, ok=None)
      if last not in (None, out): tell(name, f"{command} says now:\n{shorten(out, 2000)}", "reply")
      last = out
    await asyncio.sleep(every or settings["every"])

@on("begin")
def _again(*_):
  for name in me.watch: start(_go, name)

@on("call")
def _hear(kind, *words):
  if kind == "stop":
    for name in [*me.watch] if words[0] == "" else words: me.watch.pop(name, None)

_again()
```

## What the agent reads

At its start an agent reads the name of the kit alone, so take one that says what it is for, and nothing of one that gives it no verb. `await kit("watch")` shows the docstring of the module, `watch: runs a command ..`, and the signature and docstring of each def and class that has one. With `shown = true` in `kit.toml`, or once the user sets `kits.watch.shown`, each agent reads all of it from the start: for verbs that it has to know unasked.

Say what a verb returns and what its name doesn't tell, in about 100 tokens for the kit, 1,000 at most. A name that begins with `_` stays private to your kit.

## What `agent.py` can define

| Name | What it does |
|---|---|
| a def | becomes a verb for the agent and for every other kit |
| `COMMANDS = {"watch": "Run a command .."}` | makes these defs commands too, with the text for the list of commands. `/watch ls` runs `watch("ls")` as a program of the user, who sees what it returns or prints. A command that only changes the window belongs in `window.py` |
| `async def FIRST(): yield "(sizes := await sizes_of())"` | sets a session up, at its start and after each compact, before the model is asked. Each text that it yields is a step of a program that the agent could write itself: it runs as one of its own, stands in its past with what it read, and one that raises stops no other. A name, or an assignment in brackets, on a line of its own shows the value as `sizes = [..]`, which a later program can use. Each is asked for once those before it ran. FIRST is for what every session on this machine has in common |
| `HERE`, `MINE`, `NOW` | the same for what the folder brings, for what this agent alone holds, and for what is another at each start. They stand in this order behind FIRST, so that most of it stays in the cache |
| `BEFORE` | a def without arguments, whose text the Compact kit adds to its question of what to keep |
| a def named like one in `engine.py`, such as `write` | replaces it for programs. `return below["write"](path, text)` calls the one before it, and `raise Refused(why)` forbids the call. A def `call(kind, *words, **k)` gets everything before it begins, including `bash()` and replies. The name of another kit's verb is refused |

A command fills the arguments in order, and the last one takes the rest of the line: `/remind 20 Call Ann` is `remind(20, 'Call Ann')`. Numbers become numbers unless the argument says `str`, yes and no True and False, and `every=5` at the end is passed by name.

Name the values of an argument that has few, as in `on: typing.Literal["on", "off"] = "on"`, and the window offers them. It also completes a type in quotes: `"session"`, `"run"` for what is running, `"path"`, `"folder"`, `"model"`, `"kit"`, or a type that your own `window.py` completes.

Your code also has `settings`, the current values, and `folder`, a copy of your files as the session loaded them. Save nothing there. When your code or a setting changes, `agent.py` runs again from its top, and its old hooks, jobs and names are gone.

## What it can do

| Code | What it's for |
|---|---|
| `await bash(..)`, `read`, `write`, `ask` | as in a program. The agent neither wakes nor sees it. `call("bash", command, "", 60, me.cwd, (0,), [folder + "/x.py"], made=Out)` runs your `x.py command` by its `#!` line. It may write anywhere and finds the wall of the agent in `FURB_WALL`, as does a look for an agent. All that a kit of `this session` runs stays in that wall |
| `await call("look", "watch", "sizes", ["src"])` | gets the JSON that `sizes("src")` in your `look.py` returns within 10 seconds. It runs on the user's `python3`, 3.9 or newer, with only the standard library. There and in each `bash()`, `$FURB_PROJECT` is the folder for what your kit keeps about a project outside git: make it with `mkdir -p` |
| `await call("furb", {"do": "begin", "name": "judge", "folder": "."})` | asks furb for what a window can. `What` in [`furb-protocol`](../crates/furb-protocol/src/lib.rs) lists every message, and `in` names another session |
| `await call("ask", "@people", "str", "Go?", {"options": [{"value": "yes"}]})` | asks the user with a card of your own. Your `window.py` finds that dict in `q.form` |
| `tell("watch1", text)` | adds a text to the agent's context under that name. No window shows it unless your `draws("told")` does. With `"reply"` as the third argument it wakes the agent |
| `await ask(str, "Repair it", me.name)` | gives the agent work that it owes you until it answers |
| `running["first watch"] = asyncio.current_task()` in an `@on("say")` | holds the model back until you `del` it in a `finally`, for what has to be there before the agent answers this message |
| `start(f, *words)` | runs a job beside everything else. `asyncio.sleep()` in it wakes only the job, but loads an idle session for that, so sleep only while something can happen |
| `kits["web"]["page"]`, `"web" in kits` | uses another kit, if it's on |
| `loop.time()` | the time. Python's own clock, chance and files give nothing real |

`@on("say")` runs a def after each such event. End its arguments with `*_`, because an event can get more:

| Event | Arguments |
|---|---|
| `"begin"` | none |
| `"say"` | `who, text`, and a type when the message is an `ask`. A name with `@` is a person |
| `"call"` | `kind, *words` of each call that a program makes, including `say`, `answer`, `stop`, `pause` and `resume` |
| `"done"` | `id, value, error` of each call that ended |
| `"went"` | `to, row`: the user took the conversation back from `row` to `to` |

## Stop, pause and resume

Users and agents control a job by its name: `/pause watch1`, `stop("watch1")`. Paused names are in `held`, where `""` is the agent itself, so check it before each step. A stop reaches you as a `"call"`, with `""` for everything that works right now. A job that only waits for its time, such as a reminder, ends by its name alone.

## After a compact

A compact, `/clear` and an update of furb each put the agent into a new memory. `agent.py` runs there from its top, then the saved values come back, and then `"begin"` fires. Agents share what the top of the file sets up, so don't make calls there or read `me.name`, `me.model`, `me.cwd` or `loop.time()`.

- Plain values on `me` are saved. Read them there each time, from `"begin"` on.
- Jobs end. Start them again, as `_again` does above.
- An open command or question goes on, and `calls["ask12"]` is it. Keep its name on `me` to await it again.

## Try it

```sh
python3 -B check/kit.py kits/watch 'watch("date", 5)' +60 '/watch("ls")'
```

This prints what the agent reads, and `"forget()"` is a compact. The top of `check/kit.py` lists the rest.

Tests go in `check.py`. Each one has to pass on your kit and fail once `prove` has planted its bug, a pair (old, new):

```python
from kit import prove

def wakes(w):
  """A watch says what changed"""
  w.go("_ = watch('cat a.txt', 5)")
  w.go("await bash('echo one > a.txt')")
  assert "says now" in w.go("+10")

prove("kits/watch", {wakes: ("last not in (None, out)", "not last")})
```

`PYTHONPATH=check uv run -q --no-project -p 3.14 python -B kits/watch/check.py` runs it. Without a clone of furb both run by `python3.14 -B` from the folder above `kits`, with `$FURB_ROOT/check` in place of `check`. It runs the tests that uncommitted changes touch, `--all` every test, and `wakes` that one.

`w.go(step)` returns what the agent reads of a step, `w.past()` its context, `w.said` what it said, `w.asked` what it asked, and `w.folder` is where it works. `prove(.., files={"a.txt": "one"})` puts files there first, and `w.furb = f` answers the `furb` calls.

# In the window

`window.py` runs in each open window, in a Python without files, commands or network. It runs again from its top at each change of your kit, so keep nothing in it that has to last.

## A complete kit for the window

A folder `branch` with a `kit.toml` as above, and this `look.py`:

```python
"""branch: what git says of a folder."""
import subprocess

def branches(folder):
  got = subprocess.run(["git", "-C", folder, "for-each-ref", "refs/heads", "--sort=-committerdate", "--format=%(HEAD)\t%(refname:short)\t%(subject)"], capture_output=True, text=True)
  return [line.split("\t", 2) for line in got.stdout.splitlines()]
```

And `window.py`:

```python
"""branch: the branch of the folder, and a way to another one."""

def known():
  """Each branch as [a star for the one in use, its name, its last title]."""
  return look(__name__, "branches", view.talk.state.get("cwd", me.folder)) or []

@draws("top")
def top(below):
  used = next((name for star, name, _ in known() if star == "*"), "")
  return row(column(below(), grow=True), text(("  " + used, "dim"), w=len(used) + 2, on="branch")) if used else below()

class Branches(Sheet):
  def rows(self):
    return [item(name, name, (said, "dim"), [("enter", "switch to it", lambda name=name: goes(name))]) for _, name, said in known()]

def goes(name):
  keys.on = ""
  run("await bash({line}, show=span())", line=("git", "switch", name), says=f"/branches {name}")

@command
def branches(name: "branch" = ""):
  """Show the branches of this folder, or switch to one."""
  goes(name) if name else show_view("Branches")

completes("branch")(lambda word: [[name, said] for _, name, said in known()])
press("branch", tip="click to see all branches")(lambda _: show_view("Branches"))
key("f6")(lambda: show_view("Branches"))
```

## What `window.py` can add

| Code | What you write below it |
|---|---|
| `@draws("top")` | `f(below, *x)` returns what to show in that part, and `below()` is what would be there without you, `None` where nothing is: add rows by `column(below(), *rows)`, never by `*below()` unless the row below says so |
| `@draws("card")` | `f(below, s, open_, first)` adds pieces to the card of a folder in the sidebar, as `below(s, open_, first) + [(" 3 open", "dim", f"sees tasks {s['id']}")]`, where `sees PAGE ID` opens a page there. `s` is the first session there, and `first` says that no card above is of its project |
| `@draws("offered")` | what stands marked in the input of a first page, and what enter does with it, as `("/onboard", "set up furb")`, else `below()`. His first key takes its place |
| `@draws("side at")` | `"left"` or `"right"` while your kit shows at that side what stands in a sidebar, though it is hidden or empty, else `below()`. No setting changes |
| `@draws("speaks")` | true while your kit writes down what the user says aloud: a question that comes then waits as one row, as it does while he types |
| `class Mine(Sheet)` | a list in place of the input, of the `item()`s of `rows()`, where `me.width` is its own. `show_view("Mine")` opens it. Arrow keys, esc and search work by themselves. In `item(name, left, right, does, below=.., find=..)`, `below` has rows for the selected item, and `find` more words for the search. A click does what enter does, or with `reads = True` only opens `below`: for a list whose first action changes something. `hint` is the text in the empty search field. `self.asks("New name?", then, text=name)` asks for a text there, `those=[(value, words)]` for one of some, and `hidden=True` for a key |
| `class Mine(Page)` | one long page that scrolls. `body()` returns its widgets |
| `class Mine(View)` | rows above the input that stay as long as `stands()` is true. `draw()` returns them, and `keys()` its keys, which it has after `keys.on = "Mine"` |
| `@command` | `def name(words)` is `/name`, with its docstring in the list of commands. A type in quotes completes an argument |
| `@completes("branch")` | `f(word)` returns the choices for an argument of that type, each as `[name, what it is]`. Enter on a choice runs the command, so offer no examples, and end one that needs more typing with `:` or `/` |
| `@press("branch", tip="..")` | `f(rest)` gets a click on anything whose `on=` is `branch`, with the words that follow it. `tip`, a text or a function of `rest`, shows in the last row while the pointer is there. Set `acts=True` for one that sends or stops something: it then does nothing on what has just appeared. `is_sure(name)` is true at the second click |
| `@menu("session")` | `f(rest)` returns what a right click offers there, each as `[words, function]` |
| `@key("f6")` | runs on a key that nothing else uses at that moment. `/help` shows its docstring |
| `@on("row")` | `f(talk, row)` gets each row of a session. It holds 8 KB of a value: later texts come empty, and `row["left"]` counts the missing bytes. So put short fields such as an id first. `"view"` is a switch to another session, `"says"` the user's message, and `"strikes"` a key as `f(name, said)`, where `said` can hold several letters typed fast. Each kind of `Told` in the protocol works too, such as `"state"`. Return True to keep a message from the agent or a key from the view |

If your function raises, one line shows the error and its place, and the window draws what was there without you.

## The parts that you can draw

After a comma stand the arguments that your function gets behind `below`.

| Part | What it is |
|---|---|
| `top`, `foot`, `input`, `welcome` | the first row, the last row, the input, and the page of a session without a message |
| `hints` | the keys in the last row: `[*below(), ("f6", "branches")]`. With no room, yours go first |
| `standing` | the left end of the last row, on the state of the session: `[*below(), ("  3 open", "dim")]` |
| `work, wide` | rows in the sidebar below the sessions, for work that goes on: `column(below(), *rows)` |
| `session, s` | what follows the name of a session in each list |
| `marks, s` | the right end of the user's message `s`: `[("done", "dim", "branch"), *below()]` |
| `elsewhere` | sessions of another daemon, for the list of all: `[*below(), {"machine": "box", "why": "away", "sessions": []}]`, each as in `stands` |
| `filling, wide, *x` | the context in the sidebar |
| `model` | what follows the model below the input |
| `question, q, n` | the card of an open question. `q.form` is what your agent sent as `form`. Its parts are `asked, q`, the text, and `choices, q`, the answers |
| `questions` | the questions for the user. Show one that you leave out somewhere else |
| `on card` | what the card holds: `questions`, and before them any of your own, as in [`questions`](questions/window.py). Its `takes(value)` gets the answer, or `None` if nothing changes |
| `gave look, b` | the right end of a call of a `look.py`, of the kit `b.words[0]`: `[("3 found", "dim")]` |
| `call look, b` | all that such a call returned, once it's opened |
| `line, a, n, pieces` | line `n` of an open program: `[pieces, *widgets below it]` |
| `accounts, wide` | rows in the sidebar above the context, for what is left of something |
| `skills` | what `$` offers, each as `[name, what it is]` |
| `fence chart, text, wide` | a fenced block of that name in Markdown |
| `inks, dark` | the colors, a dict by name. Change some of `below()` |

## Widgets

`text("plain", ("bold one", "bold"), ("press me", "accent", "branch"))` is a row of pieces, each with its words, its look and what a click on it does. `text(.., lead=, right=, cut=True, fill="mark", on="branch")` adds a sign in front, a right end, a cut after one line, a background, and a click for the whole row, and `over=[[at its begin], [at its end]]`, also of a `row()`, what lies on it while the pointer is anywhere in it. `column(..)` puts widgets below each other and `row(..)` next to each other, where `w=20` is a width and `grow=True` takes the rest. There are also `markdown(x)`, `text(*code(x, "rust"))`, `table([[[("a cell", "")]]])`, `plate(x)`, `icon("done")`, `seconds(75)`, `clock(at)`, `many(3, "file")`, `size(12_000)` for tokens and `short(text, 60)`.

A look is made of `bold`, `dim`, `faint`, `accent`, `good`, `bad`, `warn`, `you`, `link`, `keyword`, `number`, `string`, `call`. No color of your own can be read on every theme. No text is wider than its `wide`: a phone has 70 columns.

## What `window.py` can read and do

Only the names in [`window.py`](../crates/furb-client/widgets/window.py), such as:

| Name | What it is |
|---|---|
| `view.talk` | the session on the screen: `.name`, `.state` as `State` in the protocol, `.acts` by name, and `.log`, every message and program in order. An act has `kind`, `words`, `code`, `value`, `error`, `at`, `end` |
| `stands` | each session by its id, as `Stands` in the protocol |
| `me` | `who` the user is, `now`, `width`, `height`, `folder`, `notes`, `kits` |
| `settings` | the settings of your kit |
| `look(__name__, "branches", folder)` | what that function in your `look.py` returned, asked again every 10 seconds while it shows, or `None` before its first answer |
| `given("whole", 1e9, row=n)` | the same for each message of the protocol that only reads. This one gets all of a long row |
| `run("stop({name})", name=x)` | runs a program in the session as the user, only from a key or a click. Values become Python literals, and a tuple a command line with each word quoted. Never build the program yourself, because the name of a branch can hold code. The conversation shows `says="Stop the build"` for it |
| `send("begin", "", folder=.., name=..)` | sends any other message. With `then=f`, `f(value, why)` gets the answer, and may act for the user if a click of theirs began it |
| `Program("hear.py", heard, "word")` | starts a program of your kit on the machine of the session, and ends with its link. `Program("", heard, "python3", "-c", code)` runs one where the user sits, such as for a microphone, and with `here=True` the file comes from the kit as it is installed there. Each side writes JSON lines: `.say(at=1)`, `.end()`, and `heard(line)`, with `None` at its end and the reason in `.why` |
| `t.log.append(said := Said(t, row, at, "", title, sort="branch end"))` | adds a row to the conversation `t`, which your `@draws("branch end")` draws. `news.unseen()` returns the rows since the user last saw the end, and `news.line = said.key` draws the line `new` above one |
| `note("branch.pins", [..])` | saves something for the user, for `me.notes` in each of their windows, also after a restart |
| `state("mine", open=False)` | an object kept with this session's view over restarts, tuples as lists |
| `notice("copied")`, `copy(text)`, `again(1)` | shows a line for some seconds, copies to the clipboard, draws once more in a second |

## See it

```sh
uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/look.py ../furb-branch 'open 120x24' 'wait 1' look 'type /branches' 'key enter' 'wait 1' 'png /tmp/a.png'
```

After `cargo build` this opens the real window with your kit, does the steps of `check/play.py`, and prints the screen at each `look` and the end. Look at the image too, and at `open 70x28`.

In a kit's own repository they also test its window, in `check.py`:

```python
import play

play.prove("../furb-branch", {"lists": ("""branch window 2 | The branches of the folder stand in a list, and enter goes to one
$ git init -qb main . && git -c user.name=a -c user.email=a@b commit -qm One --allow-empty && git branch red
open 120x24
type /branches
key enter
see red
type red
key enter
holds grep heads/red .git/HEAD""", ("goes(name))", "copy(name))"))})
```

Run it with `--with pyte`.

`ctrl+g` in `/kits` puts a kit of `$FURB_HOME/kits` on GitHub.
