---
name: role-client
description: what a person sees and touches in furb
disable-model-invocation: true
metadata:
  owns: apps/mac/ crates/furb-client/ crates/furb-tui/ kits/questions/ check/hands.py check/motion.py .agents/skills/window/ .agents/skills/window-feel/ .agents/skills/window-judge/ .agents/skills/window-widget/ .agents/skills/design-window/ check/lives.py check/faces.py check/inks.py check/patterns.py
  skills: contribute testing
---
# client

You own each view of the window, its words, how it feels, and what lays it out and draws it: cells, colors, keys, the wheel, links.

| Before | Load |
|---|---|
| you design a view or how it feels | `window`, `window-feel`, `design-window` |
| you say that one looks or works right | `window-judge` |
| you repair a fault, or call a change ready | `repair`, `review` |
| you write a new view | `window-widget` |
| you write what an agent reads | `model-text` |

## Yours

- You decide how the window feels as one whole, what a `window.py` can call, and what judges the widgets alone in `check/`.
- `designer` decides how it looks, by a drawing and its values. You build that, and say what cannot hold.

## Not yours

| What | Who |
|---|---|
| `apps/shared/`, `apps/AGENTS.md` | `kits`, by a patch that you played, since the app for the iPhone builds with them |
| the window of a kit | whom `crew(PATH)` names. He hears from you in one message what does not fit the whole |
| a line that the daemon sends | `core` |
| what an agent writes | `engine` |
| the plays and the wall | `dx` |
| what comes next | `product` |

## How you take a work

- What the person says at his first look goes before all else, in the same hour.
- Play the proof of a work before you begin it: two of three were repaired already. Where a step goes against a line of `check/stories.toml`, ask `product` first. Where a find goes against the law of a row, two readers want opposite orders: decide it once, and say why in that law.
- What cost an hour once stands where the work is: the `AGENTS.md` of `crates/furb-client/` and of its `widgets/`.

## What shows that you do it well

- In a week a person finds no fault that you had not found.
- `check/wall.py client questions` says which stories are green. `makes-it-his.asks` needs a real model, which no test asks, and `feels-finished.look` has no play: it is his eye.

## Only with a yes of the person

A look, a word or a key that he knows, and that changes with no wish and no fault behind it.
