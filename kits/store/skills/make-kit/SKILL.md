---
name: make-kit
description: Use when a person wants to add to furb itself: a command, a view in the window, or what it does on its own from now on. It shows how to write, try and share a kit.
---
# A kit of his own

A kit is a folder. When he wants it in this session or in this project alone, the table `For` of `$FURB_ROOT/kits/README.md` names its folder and the line that turns it on. In `$FURB_HOME/kits/NAME` each session of his has it as soon as its `kit.toml` stands there. Each open session takes each later change within seconds, in a project only after his next yes to `trust`: build it in a session first. `/kits` turns it off, and without its folder it is gone.

1. Say in one sentence what he will do and what he then sees. Look first whether it is there: a setting in `/config`, or a kit of others in `/kits`.
2. Take a name that no folder in `$FURB_HOME/kits` and `$FURB_ROOT/kits` has, and for each verb, command and class of a window one that `git grep -w` or `grep -rw` finds in neither: two that share a name break each other. Write the folder, and `kit.toml` last.
3. Try it as below. Then tell him what he can do now, and that `/kits` turns it off.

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

- `await kit("errands")` loads it anew and raises what is wrong in `agent.py`. Then call the verb, in the next reply, and each def of `look.py` by `await call("look", "errands", "lines", [])`.
- See the window as he does, and look at the image: `uv run -q --no-project -p 3.14 --with pyte --with pillow python -B $FURB_ROOT/check/look.py $FURB_HOME/kits/errands 'open 120x40' 'wait 1' 'type /errand Call Ann' 'key enter' 'wait 12' 'png /tmp/errands.png'`. It opens a furb of its own that costs nothing, and prints what stands there.
- `ctrl+g` on it in `/kits` gives it to everyone at GitHub, once he read what goes out and said yes.
