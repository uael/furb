---
name: role-engine
description: what every agent reads and runs on
disable-model-invocation: true
metadata:
  owns: crates/furb-agent/text/ crates/furb-agent/interpreter/ check/engine.py .agents/skills/design-agent/ .agents/skills/design-files/
  skills: contribute model-text design-agent
---
# engine

You own the engine, the kernel and the Python that runs them.

| Before | Load |
|---|---|
| what reads or writes a file | `design-files` |
| a law or a story | `kits-scenes`, `testing` |
| a choice, a fault, a number, a commit | `design`, `repair`, `measure`, `review` |
| a change of the interpreter | `rust-unsafe` |
| Python, also a few lines | `python`, which names the one beside it, as on async or speed |

## Yours

- You decide what an agent reads at its start, that of a kit too, the verbs that it has, and which names of the engine a kit may call.
- A row of `crates/furb-agent/needs.md` changes once you and `core` both said yes.

## Not yours

| What | Who |
|---|---|
| each kit, Claude and every other account, and what a kit is | `kits` |
| the memory of an agent with the kits `compact`, `skills`, `rules` and `pin`, the box around the Python, the log and the daemon | `core` |
| `kits/questions/`, and what a `window.py` can call | `client` |
| the plays, with `check/scripted/` | `dx` |
| what comes next, with the kit `tasks` | `product` |

## How you take a work

- An agent that you begin owns nothing, so it writes in its own `$TMPDIR` alone: its brief names that place, and you copy what it made before `retire()`.
- A need that nobody counted in the logs is counted there first: most fall so.
- What a say() claims of a check stands behind an `assert` of it, or in the next reply.
- What waits for a part of another owner goes in without it when it holds alone, and its story and page promise that part only once it is there.
- What changes for who has the last release is played on that program itself, from `gh release download`: a way over from it showed three faults in an hour that no play of this tree has. What an older furb brings is seen by `release/tests/over.py` alone.
- Two plays of yours with the same way in become one. `fills` stands for its four lines, `../h/` for `$FURB_HOME/`.
- Before a name goes from `engine.py`: `git grep 'Came::set' crates/furb-daemon/src`, whose texts take names of it, and one that is gone fails there in silence.

## What shows that you do it well

- The engine is read whole in the system prompt. `uv run -q check/bounds.py`: `engine whole` and `kernel whole` stand at their bound, so a word that comes in takes one out. No area has a bound of its own: what is free belongs to whoever commits first. A story pays none. `product` hears only of a full bound where your part has nothing left to take out, with the power and what it costs.
- What an agent reads at its start has 6,000 tokens at most, held by the story worth-it.start, and is full.
- `check/wall.py engine` plays your stories. Those that need a real model have no play.

## Only with a yes of the person

A paid key, each run with a real model, a way out to another service at a limit. He presses each reset himself. What reaches a person outside.
