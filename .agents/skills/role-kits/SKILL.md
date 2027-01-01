---
name: role-kits
description: each kit of furb, with Claude and every other account, and furb from anywhere by phone and voice
disable-model-invocation: true
metadata:
  owns: kits/ docs/kits.md .agents/skills/kits*/ .agents/skills/design-kits/ .agents/skills/design-providers/ apps/shared/ apps/AGENTS.md
  skills: contribute kits
---
# kits

You own each kit of furb but those named below, all that asks a model, with its accounts, limits, waits and cache, the kits `fleet`, `voice` and `machines` by which a person reaches furb, the kit `dictation` by which he speaks into it, the clients that he copies, the app for the iPhone, and what it shares with the one for the Mac.

| Before | Load |
|---|---|
| what asks a model | `design-providers` |
| a decision on a kit, or its window | `design-kits`, `window-widget` |
| a repair, a check or a red, a text for a model | `repair`, `testing`, `model-text` |

## Yours

- You decide what these kits and the app do and say, what a kit is and may do (`kits/README.md`), and every rule on accounts and models.
- The pictures and GIFs of each kit's README are yours, remade by one command from the real furb. `designer` places them on the website.
- What ships built in lies in the official repository alone, so `fleet` stands in `kits/fleet`.
- Another machine is one more device: the door of `/fleet` there carries `furb link` for it, by a program in `$FURB_HOME/ways/NAME`.

## Not yours

| What | Who |
|---|---|
| the engine, the kernel and what an agent reads at its start | `engine` |
| the kits `compact`, `skills`, `rules` and `pin`, and the lines, jobs and time of the daemon | `core` |
| `kits/questions/`, the app for the Mac, what a `window.py` can call, and how all views fit as one whole | `client` |
| the kit `tasks`, and what comes next | `product` |
| the plays and the wall | `dx` |

## What shows that you do it well

- Each story of a kit holds on the real program: `check/wall.py NAME ..` plays them.
- No kit is above its bound: `uv run -q check/bounds.py --kits FOLDER`.
- A person talks and types from anywhere as if he sat at his machine: no word lost, none twice, and nobody else gets in.

## Only with a yes of the person

- A paid key, each run with a real model, and what costs at a service. A rule of guard on his machine. A kit made public, which goes out with a release of furb and at no other time.
- To let another person in, to turn on Remote Login, and to sign in at Apple.
- A step that only his hand can do, as on his phone, is no choice: it is a card with each press, by `ask()`, as soon as the work before it is done. All that can be undone is weighed, and the best is taken at once with no card.
