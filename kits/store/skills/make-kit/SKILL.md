---
name: make-kit
description: Use when a person wants to add to furb itself: a command, a view in the window, or what it does on its own from now on. It shows how to write, try and share a kit.
metadata:
  furb: make_kit.py
---
# A kit of his own

A kit is a folder. He tries it within minutes of his words, and all your checks come after that: a small wish gets a small effort.

1. Look whether it is there: a setting in `/config`, or a kit of others in `/kits`. Else say in one sentence what he will do and what he then sees.
2. Take a name that no folder in `$FURB_HOME/kits` and `$FURB_ROOT/kits` has, and for each verb, command and class of a window one that `git grep -w` or `grep -rw` finds in neither: two that share a name break each other.
3. Give it to him in the reply that writes it: `await give_kit("errands", {"kit.toml": .., "window.py": ..})` turns it on in this session and asks for no permission. Then `say()` what he can press now, and that `/kits` turns it off.
4. Look at it yourself only then, as below, once at each thing that he can do, and mend what you see. Write a `check.py` only when others get it.
5. When he wants it everywhere, move the folder to `$FURB_HOME/kits/NAME`: each session of his has it as soon as its `kit.toml` stands there. For one project, the table `For` of `$FURB_ROOT/kits/README.md` says how.

## One that has all sides

`/errand Call Ann` keeps a line for this project, the foot counts them, and a press on it lists them. Leave out each file that yours does not need: only `kit.toml` must be there.

`kit.toml`, where a person reads what it is:

```toml
title = "Errands"
about = "Keeps what you still have to do for a project, and counts it in the foot"
```

`agent.py` runs inside each agent, beside its programs. Each def is a verb of the agent. At its start it reads only the line behind `errands:`, so say there when it wants this kit, and in each docstring how to call the verb. One that begins with `_` is unshown. `COMMANDS` makes a def a command of people too:

```python
"""errands: keeps what the person still has to do for this project, when he says so."""
COMMANDS = {"errand": "Keep something that you have to do"}

async def errand(text: str):
  """Keep a line in his list for this project."""
  return f"{await call('look', 'errands', 'add', [text])} in the list"
```

`look.py` holds functions that run on the machine, on Python 3.9 with nothing installed, and give JSON within 10 seconds. The folder `$FURB_PROJECT` is for what a kit keeps of a project:

```python
import os
AT = os.path.join(os.environ["FURB_PROJECT"], "errands.txt")

def lines():
  if not os.path.exists(AT): return []
  with open(AT) as file: return file.read().splitlines()

def add(text):
  os.makedirs(os.path.dirname(AT), exist_ok=True)
  with open(AT, "a") as file: file.write(text + "\n")
  return len(lines())
```

`window.py` runs in each open window and has no files. It asks `look.py`, whose answer is None at first and then anew each 10 seconds:

```python
def known(): return look(__name__, "lines") or []

@draws("standing")
def foot(below): return [*below(), (f"  {len(known())} to do", "dim", "errands")] if known() else below()

class Errands(Sheet):
  empty = "Nothing to do"
  def rows(self): return [item(line, line) for line in known()]

press("errands", tip="click to see them")(lambda _: show_view("Errands"))
```

## What else he may want

| He wants | Write |
|---|---|
| something after each command, message or call | `@on("done")`, `@on("say")` or `@on("call")` over a def in `agent.py`, which ends its words with `*_` |
| something by the clock | a job, `start(_go)`, which sleeps by `asyncio.sleep()`. Begin it anew in an `@on("begin")` too, since a compact ends it |
| that each agent knows something from its start | `async def FIRST(): yield "(known := await what_is_known())"` in `agent.py`: each agent begins with that program, and reads the value under that name |
| that something stays after a compact | a plain value on `me`, as `me.errands`. A name of the module is gone then |
| a row above or below, or a text beside a session | another part for `@draws`: `top`, `foot`, `work`, `session` |
| a value that he can change | `[settings.every]` in `kit.toml` with `title` and `default`, and `settings["every"]` in the code |

A name of a branch or a file can hold code: in a window give it as a word, `run("await errand({text})", text=name)`, and in a shell by `shlex.quote`.
All doors, parts and events stand in `$FURB_ROOT/kits/README.md`: read it before you use one that is not here.

## Try it

- Call the verb, in the reply behind `give_kit`, and each def of `look.py` by `await call("look", "errands", "lines", [])`.
- See the window as he does, and look at the image: `uv run -q --no-project -p 3.14 --with pyte --with pillow python -B $FURB_ROOT/check/look.py $TMPDIR/../kits/errands 'open 120x40' 'wait 1' 'type /errand Call Ann' 'key enter' 'wait 12' 'png /tmp/errands.png'`. It opens a furb of its own that costs nothing, and prints what stands there.
- `ctrl+g` on it in `/kits` gives it to everyone at GitHub, once he read what goes out and said yes.
