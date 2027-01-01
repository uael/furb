---
name: kits
description: Use before you change a kit of furb (a folder in kits/, or a repository of its own), such as a hook, a call, what it keeps or a row of its window. It names the skill beside it for a new kit, verb or program.
---
# Kits

`green` in this folder is a small one that runs: an example with no other name is its own.

| You | Load too |
|---|---|
| make a kit, a verb, a command, a setting or a program | `kits-make` |
| write or repair a law or its planted fault | `kits-scenes` |
| write or repair a story of it in the real window | `kits-plays` |
| rename, move or publish one | `kits-publish` |
| change its `window.py` | `window-widget`, and `window` for how it looks |

## State

```python
_kept = {}  # bad: empty after each compact, each new setting and in a copy of the session
vars(me).update({"green": {}} | vars(me))  # good
```

Keep there what is true of the agent, in plain values. What stands in `calls`, `asks` or `history` is read from there each time: a note beside them says something else after a copy or a compaction. In the window a press sets itself what it asked for: `draws()` runs once for each frame, and what `running()` shows there can begin and end between two.

## Calls: all that is outside

What is outside goes through a call, so the daemon does it, a stop reaches it, and a law can end it in any order. What must hold an ask open is a call or a timer of a program of the agent: while only a call of a kit runs, an ask that is open is asked again at once.

- A raise in `made` reaches the one who awaits, so check the value there.
- What a verb starts and nobody awaits is told at its end and wakes the model. What a hook starts and nobody awaits is told too, under a name that says nothing, and wakes nobody. So await each call where you know what its end means, as `_again` does.
- `bash()` takes exit 1 with no output for a search that found nothing, so `test -f a.txt` once proved a file that was not there. Where the code decides, take `ok=None` and read `out.code`.

## Hooks

A call that a hook makes belongs to no program, so its `program` is `""`. A fault in a hook goes into the past under `fault` and stops nothing: the agent reads it, and the same one once.

- A hook on the `done` of a call begins while the program that awaited it still goes on. Let that end first, by `while running: await asyncio.wait([*running.values()])`, and look at your state only then, as `_rests` in the kit `tasks`. Return above that loop when nothing of yours is open. A program of a person brings no `done` at its end, so one that sets something after its last call says it itself, by `start(_rests)`.

Ask three things at each hook:
1. **Whose event is it?** `calls[id].program` is `reply12` for a call of the agent, `run12` for one of a person and `""` for one of a kit. `_wrote` looks there, else each file that a kit writes for itself would run the tests.
2. **Who must know?** `tell(name, text)` tells it with the next request, and `"reply"` behind it wakes. Each wake is a paid request, so wake only for what changes the next step: `green` wakes when a command breaks, and says that it holds again without waking.
3. **Is it a person?** What a person starts by a command is his to the end, and no model may be paid for it, so wake by `tell(name, text, call.program)`, which wakes nobody for a `run12`. Only where to wake the agent is what he asks for, as with a reminder, give `"reply"`.

## What a kit lives through

| What happens | What it does to a kit | In `green` |
|---|---|---|
| Two at once | two events come before the first call ended, and the older answer comes last | `_wrote` stops the runs from before this write. Two commands of a person run side by side as well: a verb that awaits several calls takes an `asyncio.Lock` for each thing, or off and on within a second ends off |
| Off | hooks, verbs, jobs and the calls that they await go. `me` stays | nothing to do |
| On again | `agent.py` runs again, over the state that is there | the last line tells what is still kept |
| A copy of the session | state comes along, and jobs begin there too. What only one of both may do asks for `getattr(me, "of", "")`, which in a copy names its source: no event says it | what is kept runs again after the next write of each |
| A compaction | the agent goes on in a new memory: turns go, and with them all that you told. A value on `me` crosses, a job ends, and `"begin"` comes | `MINE` shows what is kept |
| A stop | the program and its calls end by `CancelledError` | `_again` catches `Refused` alone |
| A step back of the talk | what came after the moment goes from `me` too, and `"went"` comes | `_wrote` begins anew at the next event |

Judge what a compaction left by the lines of the past: `any(now in line for _, line in transcript)`. A flag such as `told = True` in `me` outlives the text that it speaks of, and the agent then loses its list in silence.
Never catch `BaseException` or a bare `except`: it eats the stop.

## Another kit

Reach it at the moment of use, by `if "web" in kits:`, and do without it when it is off. A name taken from it at the top is one of a kit that may be off by now, or was off when yours began. When a verb of yours is nothing without the other, begin it by `await kit("web")`, which gives it to this agent or raises why not.

## The check and the commit

- Write one law for each row of the table above that touches your kit, and for each refusal.
- In seconds: the laws that your change touches, by its `check.py`, and once by `check/kit.py` what is new, as the agent reads it: used, failed, off and on again, behind a compaction. What a person sees you look at in the real window. `check/look.py` writes below `/tmp` alone, and draws each image as an empty box: to see one, paste what `face.wrote` sent by `\x1b_G` onto its cells.
- Its `check.py` counts in its size. When `check/bounds.py --kits` says that it carries too much, redo the idea: what moves to where nothing counts it is no cut, and a power that would go waits for his yes, also one that no log shows in use.
