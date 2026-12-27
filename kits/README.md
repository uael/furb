# Write a kit

A kit is a folder with a little Python that adds one power. It gives the agents verbs, people commands, and the window parts.

| File | What it is |
|---|---|
| `kit.toml` | `title`, `about` and its settings. Only this file must be there. `shown = true` is for the few kits whose verbs an agent needs unasked: see below |
| `agent.py` | runs inside each agent, beside its programs |
| `look.py` | functions that run on the machine, outside of any agent |
| `window.py` | runs in each open window |
| `bin/` | programs that stand first in `PATH` of each command, such as a `rm` of your own. `FURB_CALL` there is the name of the call, and `FURB_TOP` the folder of the project |

One of your own stands in `$FURB_HOME/kits/<name>`, for all projects. It is on as soon as it stands there, an open session takes each change within seconds, and `/kits` turns it off.

# The side of the agent

First read all of [`engine.py`](../crates/furb-agent/text/engine.py): each name there is yours too, as is each module that it imports.

## A whole kit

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

`/config` shows the value with its unit, so the title names none: `seconds` says `1 minute` by itself. For a number write `words = { "0" = "no bound", "*" = "* tokens" }`: the words for a value, with `*` for each other one, and he can type them too.

`kits/watch/agent.py`

```python
"""watch: runs a command again and again, and wakes you when it says something else."""
COMMANDS = {"watch": "Hear when a command says something else"}
vars(me).update({"watch": {}, "watches": 0} | vars(me))

def watch(command: str, every: int = 0):
  """Run a command each so many seconds, or as often as the person set, for a name such as watch1, which stop() and pause() take."""
  me.watches += 1
  name = f"watch{me.watches}"
  me.watch[name] = command, every
  start(_go, name)
  return name

def watched():
  """What you watch now."""
  return me.watch or None
FIRST = {"watched_now": watched}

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

## What the agent reads of it

The docstring of the module, and the head and docstring of each def and class that has one. A def without one works unshown, and one that begins with `_` is yours alone. Say what it gives and what its name does not, in 100 tokens, 1,000 at most.

An agent reads that at its start only of a kit with `shown = true`, or where a person set `kits.watch.shown`. Of each other one with a verb it reads one entry of a dict, `more_kits = {'watch': 'runs a command again and again, and wakes you when it says something else.'}`, and `await kit("watch")` shows it the verbs, also after each compact. They work before that too. So the words behind the name in the docstring of the module say in one line when an agent wants the kit, and how a verb is called stands in its own docstring. A kit with no verb for an agent stands nowhere.

## What `agent.py` may bind

| Name | What it does |
|---|---|
| a def | a verb of the agent and of every other kit |
| `COMMANDS = {"watch": "Run a command .."}` | these defs, `async` or not, are commands of people too, with the words that they read. `/watch ls` runs `watch("ls")` as a program of that person, and he sees its value or what it prints. One that only changes the window stands in `window.py`, where no agent pays for it |
| `FIRST = {"watched_now": watched}` | plain values that open the past at each birth and after each compact, each by the def that gives it: furb binds the name for every program by a line that the agent reads. Give the data that it is: names as a list, names with what each is as a dict, and a text only where somebody wrote one. A dict is one row with an entry in each line, and one that holds texts of some lines, as files, has a row for each key. What is empty stands nowhere. The defs run side by side with those of other kits, before a model is asked |
| `BEFORE` | a def with no argument, whose text stands in the question of the kit compact on what stays. `""` asks nothing |
| a def with a name of `engine.py`, as `write` | takes its place for programs. `return below["write"](path, text)` goes on to the one before it, and `raise Refused(why)` forbids. A def `call(kind, *words, **k)` stands before all that begins, `bash()` and a reply too. A name of another kit is refused |

The words of a person fill the arguments in order, the last one with all that is left: `/remind 20 Call Ann` is `remind(20, 'Call Ann')`. A number is a number unless the argument says `str`, yes and no are True and False, and `every=5` at the end goes by its name.

An argument with few values says them, `on: typing.Literal["on", "off"] = "on"`, and the window offers them. A type in quotes is a thing that the window completes: `"session"`, `"run"` for what runs, `"path"`, `"folder"`, `"model"`, `"kit"`, or one that your own `window.py` completes.

You get `settings`, the values of now, and `folder`, a copy of all your files as the session loaded them, so keep nothing there. When your text or a setting changes, `agent.py` runs anew from its top, and its hooks, tasks and names of before are gone.

## What you can do

| Do | For |
|---|---|
| `await bash(..)`, `read`, `write`, `ask` | as in a program. What a kit does wakes no agent, and its program does not see it |
| `await call("look", "watch", "sizes", ["src"])` | the JSON that `sizes("src")` in your `look.py` returns, within 10 seconds. It runs on the `python3` of the person, 3.9 or newer, with nothing installed. A def that gives such a call back can hand on `made=Text` and `show=show`, as `read()` does. There and in each `bash()` `$FURB_PROJECT` is the folder, made by `mkdir -p`, for what a kit keeps of a project outside of git. A project is the git repository around `me.cwd`, else that folder |
| `await call("furb", {"do": "begin", "name": "judge", "folder": "."})` | what a window can ask of furb, an agent can: `What` in [`furb-protocol`](../crates/furb-protocol/src/lib.rs) has each line, and `in` names another session |
| `await call("ask", "@people", "str", "Which door?", {"options": ["red", "blue"]})` | asks a person with a card of your own: your `window.py` has that dict as `q.form` |
| `tell("watch1", text)` | a text in the past under that name, for the agent alone: no window shows it but by a `draws("told")` of yours. `"reply"` behind it wakes the agent |
| `await ask(str, "Repair it", me.name)` | gives the agent work that it owes you until it answers |
| `running["first watch"] = asyncio.current_task()` in an `@on("say")` | no model is asked until you `del` it in a `finally`: for what must stand there before the agent answers these words |
| `start(f, *words)` | a job of yours, beside all else. `asyncio.sleep()` in it wakes only you, and opens the memory of a session at rest: sleep only while something can come |
| `kits["web"]["page"]`, `"web" in kits` | another kit, if it is on |
| `loop.time()` | the time. The clock, chance and files of Python give nothing real |

`@on("say")` runs a def after each event of that kind, with its words. Each such def ends its words with `*_`, since an event can get more:

| Event | Words |
|---|---|
| `"begin"` | the agent has begun, and what crossed is there |
| `"say"` | `who, text`, and a type when it is an ask. A name with @ is a person |
| `"call"` | `kind, *words` of each call that a program makes, also `say`, `answer`, `stop`, `pause` and `resume` |
| `"done"` | `id, value, error` of each call that ended |
| `"went"` | `to, row`: the talk went back from `row` to `to` |

## Stop, pause and resume

People and agents use the name of a job: `/pause watch1`, `stop("watch1")`. What is paused stands in `held`, with `""` for the agent itself, so a job looks there before each step. A stop comes to you by `"call"`, with `""` for all that works now. What only waits for its hour, as a reminder, ends by its name alone.

## What stays after a compact

A compact, `/clear` and a new furb are one thing: the agent goes on in a new memory. `agent.py` runs there from its top, then comes what crossed, then `"begin"`. Agents share what stands before that, so the top calls nothing and reads no `me.name`, `me.model`, `me.cwd` or `loop.time()`.

- A plain value on `me`, as `me.watch`, crosses. Read it from `me` each time, from `"begin"` on.
- A job ends, so begin it again, as `_again` above.
- A command or a question that is open goes on, and `calls["ask12"]` is it. Keep its name on `me` to await it again. Else the agent reads its end.

## Try it

```sh
uv run -q --no-project -p 3.14 python -B check/kit.py kits/watch 'watch("date", 5)' +60 '/watch("ls")' '@Is it on?'
```

It runs your kit, its commands and its `look.py` in a new folder, and prints what the agent reads. Its head says each kind of step, and `"forget()"` is a compact. With no clone: `python3.14 -B $FURB_ROOT/check/kit.py $FURB_HOME/kits/watch ..`.

Each law in your `check.py` must hold on the kit, and break with the fault, (old, new), that `prove` plants in `agent.py` or `look.py`:

```python
from kit import prove

def wakes(w):
  """A watch says what changed"""
  w.go("_ = watch('cat a.txt', 5)")
  w.go("await bash('echo one > a.txt')")
  assert "says now" in w.go("+10")

prove("kits/watch", {wakes: ("last not in (None, out)", "not last")})
```

`PYTHONPATH=check uv run -q --no-project -p 3.14 python -B kits/watch/check.py` runs it, for one in `$FURB_HOME/kits` with `PYTHONPATH=$FURB_ROOT/check`. While the kit has open changes it plays the laws that these touch and names the others: `--all` plays all, and `wakes` that one. `w.go(step)` gives what the agent reads of it, `w.past()` its past, `w.said` what it said, `w.asked` what it asked, `w.folder` where it works. `prove(.., files={"a.txt": "one"})` lays files there first. `w.furb = f` answers the calls `furb`.

# The side of the window

`window.py` runs in each open window, in a Python of its own with no files, no commands and no network. It runs anew from its top at each change of your kit, so hold nothing in it that must stay.

## A whole kit for a window

A folder `branch` with a `kit.toml` as above, and this `look.py`:

```python
"""branch: what git says of a folder."""
import subprocess

def branches(folder):
  got = subprocess.run(["git", "-C", folder, "for-each-ref", "refs/heads", "--sort=-committerdate", "--format=%(HEAD)\t%(refname:short)\t%(subject)"], capture_output=True, text=True)
  return [line.split("\t", 2) for line in got.stdout.splitlines()]
```

And with `window.py`:

```python
"""branch: the branch of the folder, and a way to another one."""

def known():
  """Each branch as [a star for the one in use, its name, its last title]."""
  return look("branch", "branches", view.talk.state.get("cwd", me.folder)) or []

@draws("top")
def top(below):
  used = next((name for star, name, _ in known() if star == "*"), "")
  return row(column(below(), grow=True), text(("  " + used, "dim"), w=len(used) + 2, on="branch")) if used else below()

class Branches(Sheet):
  empty = "This folder has no branch"
  def rows(self):
    return [item(name, name, (said, "dim"), [("enter", "go there", lambda name=name: goes(name)), ("c", "copy its name", lambda name=name: copy(name))]) for _, name, said in known()]

def goes(name):
  keys.on = ""
  run("await bash({line}, show=span())", line=("git", "switch", name), says=f"/branches {name}")

@command
def branches(name: "branch" = ""):
  """Show each branch of this folder, or go to one."""
  goes(name) if name else show_view("Branches")

completes("branch")(lambda word: [[name, said] for _, name, said in known()])
press("branch", tip="click to see each branch")(lambda _: show_view("Branches"))
key("f6")(lambda: show_view("Branches"))
```

## The doors

| Door | What the function below it does |
|---|---|
| `@draws("top")` | `f(below, *x)` gives what stands in that part, and `below()` is what stands there without you |
| `class Mine(Sheet)` | a list in the place of the talk: `rows()` gives each `item()`. Arrows, esc and a search by typing are there. `show_view("Mine")` opens it. `item(name, left, right, does, below=.., find=..)` has rows that show while he stands on it, and more words by which he finds it. A press on it does what enter does. With `reads = True` it only opens `below`, where there is one: for each list whose first act changes something. `over = True` lays it over the talk, and `hint` is what its search says before he types. `self.asks("New name?", then, text=name)` asks a text there, `those=[(value, words)]` one of some, `hidden=True` a key |
| `class Mine(Page)` | one long thing that scrolls: `body()` gives its widgets from the top |
| `class Mine(View)` | rows over the input that stand as long as `stands()` says so. `draw()` gives them, `keys()` its keys while it has them, by `keys.on = "Mine"` |
| `@command` | `def name(words)` is `/name`, and its docstring the line in the list. A kind in quotes as its type completes a word, as in `agent.py` |
| `@completes("branch")` | `f(word)` gives what a word of that kind can be, each as `[name, what it is]`. The last word is all that is left, with its blanks, and enter on a choice of it runs the command: so none is an example, and one that he writes on ends with `:` or `/` |
| `@press("branch", tip="..")` | `f(rest)` takes a press on each thing whose `on=` is `branch`, maybe with more words. `tip`, a text or a function of `rest`, stands in the foot under the pointer. With `acts=True`, for what sends or stops, a press just as it comes does nothing. `is_sure(name)` is true at the second press |
| `@menu("session")` | `f(rest)` gives what the right button offers there, each as `[words, function]` |
| `@key("f6")` | a key that nothing else takes at that moment. `/help` shows its docstring |
| `@on("row")` | `f(talk, row)` hears each row of a session. Also `"view"` when he goes to another session, `"says"` with his words, where True takes them from the agent, `"strikes"` with each key as `f(name, said)`, where True takes it from the view and `said` can hold several signs that he typed fast, and each kind of `Told` in [`furb-protocol`](../crates/furb-protocol/src/lib.rs), as `"notes"` or `"state"` |

A function that raises shows as one line with its place in your file, and what stood below it stands in. A name that the window has already, as `changed`, comes to yours first for every place that bears it: take one of your own, or give `False` for what is not yours. Each thing has a press and a key, by one function.

## The parts

| Part, with its words | It is |
|---|---|
| `top`, `foot`, `input`, `welcome` | the first row, the last row, his draft, and the page of a session with no word yet |
| `hints` | the keys in the foot, each as `(key, what it does)`: `[*below(), ("f6", "branches")]`. Where there is no room, yours are left out first |
| `standing` | the pieces at the left of the foot, which say how the session stands: `[*below(), ("  3 open", "dim")]` |
| `work, wide` | rows of the side below the sessions, for what goes on, as a list of tasks. With nothing to tell give `below()` |
| `session, s` | the pieces behind the name of a session in each list |
| `marks, s` | the pieces at the right end of his message `s`, as what became of it: `[("done", "dim", "branch"), *below()]` |
| `elsewhere` | sessions that another daemon has, for the list of all: `[*below(), {"machine": "box", "why": "away", "sessions": []}]`, each session as in `stands`. Enter opens one by `furb --at box ID` |
| `context, wide` | rows in `/context` under the bar |
| `model` | the pieces behind the name of the model under his input |
| `question, q, n` | the card of a question that waits. What your agent gave as `form` is in `q.form`. Its parts are `asked, q`, the text, and `choices, q`, the answers |
| `questions` | the questions to him, in their order: the first is on the card, and one that you leave out waits elsewhere |
| `gave search, b` | what came of a call of your kind `search`, at the right end of its row: `("3 found", "dim")`, or several such pieces |
| `call search, b` | all that such a call gave, once he opens it |
| `line, a, n, pieces` | line `n` of an open program: `[pieces, *widgets that stand below it]` |
| `accounts, wide` | rows of the side above its bar, for what is left of something |
| `skills` | what `$` offers, each as `[name, what it is]` |
| `fence chart, text, wide` | a fence of that name in any Markdown |
| `inks, dark` | the colors, a dict by name: change some of `below()` |

## What a widget is made of

`text("plain", ("bold one", "bold"), ("press me", "accent", "branch"))` is a row of pieces: words, look, and what a press on it does. `text(.., lead=, right=, cut=True, fill="mark", on="branch")` has a sign before it, something at its right end, one line only, a paper, and a press for the whole row. `column(..)` puts widgets below each other and `row(..)` beside each other, where `w=20` is a width and `grow=True` takes the rest. `markdown(text)`, `code(text, "rust")`, `table(rows)`, `plate(x)` for a paper of its own, `icon("done")`, `seconds(75)`, `clock(at)`, `many(3, "file")`, `size(12_000)` for tokens and `short(text, 60)` do the rest.

A look is one or more of these words: `bold`, `dim`, `faint`, `accent`, `good`, `bad`, `warn`, `you`, `link`, `keyword`, `number`, `string`, `call`. Give no color of your own, so it can be read on each paper. Never build a text wider than its `wide`: a phone has 70 columns.

## What you know and what you can do

Your names are those of [`window.py`](../crates/furb-client/widgets/window.py), most of them here, and none of the other widgets.

| Name | It is |
|---|---|
| `view.talk` | the session that he sees: `.name`, `.state` as `State` of the protocol, `.acts` by name, and `.log`, all that was said and each program in its order. An act has `kind`, `words`, `code`, `value`, `error`, `at`, `end` |
| `stands` | each session by its id, as `Stands` |
| `me` | `who` he is, `now`, `width`, `height`, `folder`, `notes`, `kits` |
| `settings` | the values of your kit |
| `look("branch", "branches", folder)` | what that function in your `look.py` gives, asked anew each 10 seconds while it shows. `None` before the first answer |
| `given("paths", word="src")` | the same for each line of the protocol that reads |
| `run("stop({name})", name=x)` | a program in the session in his name, only from a key or a press. Each value stands there as Python writes it, and a tuple as a command line with each word quoted. Build none from a text yourself: the name of a branch can hold code. `says="Stop the build"` stands in the talk for the code, which he never wrote |
| `send("begin", "", folder=.., name=..)` | each other line. With `then=f`, `f(value, why)` gets the answer, and may speak for him when a press of his began it |
| `Program("hear.py", heard, "word")` | a program of your kit where he sits, for what only that machine has, as a microphone. Each side writes one JSON to a line: `.say(at=1)`, `.end()`, and `heard(line)`, with `None` at its end and the reason in `.why` |
| `emit("finished", talk, row, at, "branch red", title, result, sign)` | what he asked for ended, or stands open again, as `row` says: his talk tells it in place of its older row, with `result` as what he can try now and the press `branch red`. `sign` is `done`, `asks` for his look, `drop` or `todo` |
| `note("branch.pins", [..])` | what your kit keeps for him: each window of his has it in `me.notes`, also after a restart |
| `state("mine", open=False)` | an object that stays with the view of this session, also after a restart |
| `notice("copied")`, `copy(text)`, `again(1)` | a line for some seconds, his clipboard, and one more frame in a second |

## See it

```sh
uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/look.py kits/branch 'open 120x24' 'wait 1' look 'type /branches' 'key enter' 'wait 1' 'png /tmp/a.png'
```

It opens the real window with your kit on, does each step of [`check/play.py`](../check/play.py), and prints the screen at each `look` and at the end. `png` draws it as a person sees it: look at that image before you call a view good, and at `open 70x28` too.

The same steps are a law of your window in `check.py`, with a fault for which it must break:

```python
import play

play.prove("kits/branch", {"lists": ("""branch window 2 | The branches of the folder stand in a list, and enter goes to one
$ git init -qb main . && git -c user.name=a -c user.email=a@b commit -qm One --allow-empty && git branch red
open 120x24
type /branches
key enter
see red
type red
key enter
holds grep heads/red .git/HEAD""", ("goes(name))", "copy(name))"))})
```

`PYTHONPATH=check uv run -q --no-project -p 3.14 --with pyte python -B kits/branch/check.py` plays it, and with `lists` behind it that one alone.
