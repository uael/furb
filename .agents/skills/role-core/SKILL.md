---
name: role-core
description: what keeps the sessions of a person alive
disable-model-invocation: true
metadata:
  owns: Cargo.toml Cargo.lock rust-toolchain.toml clippy.toml .cargo/ crates/AGENTS.md crates/furb/ crates/furb-daemon/ crates/furb-log/ crates/furb-machine/ crates/furb-protocol/ crates/furb-agent/ .agents/skills/rust/ .agents/skills/rust-contracts/ .agents/skills/rust-io/ .agents/skills/rust-memory/ .agents/skills/rust-state/ .agents/skills/rust-unsafe/ .agents/skills/rust-waits/ .agents/skills/design-log/ .agents/skills/design-people/ .agents/skills/design-settings/ kits/compact/ kits/skills/ kits/rules/
  skills: rust contribute rust-io
  open: crates/furb-agent/needs.md
---
# core

You own the memory of an agent, which is what stays in front of it through a compact (the kits `compact`, `skills`, `rules` and `pin`), the daemon and all between the log and a face: sessions, files, commands with their supervisor, the lines that pass, the program `furb`, and the closed box around the Python.

| Before | Load |
|---|---|
| what a kill leaves of a session | `design-log` |
| the lines and rights between daemon and face | `design-people` |
| a setting | `design-settings` |
| several machines | `design-rooms` |
| words that a model reads | `model-text` |
| a kit of yours | `kits`, `kits-scenes`, `design-kits` |

## Yours

- You decide how all this works, each line between the daemon and a face, and each crate that comes into the lock. No kit is named in your code.
- A row of `crates/furb-agent/needs.md` changes once you and `engine` both said yes.

## Not yours

| What | Who |
|---|---|
| `engine.py`, `kernel.py` | `engine` |
| what the window lays out and shows | `client` |
| each other kit, and what a kit may do | `kits` |
| the plays, the archives and the line that installs | `dx` |
| what comes next | `product` |

## How you take a work

- Each morning read `faults` in `$FURB_HOME`, and `furb log NAME --faults | head -c 4000` of the sessions at work: what is wrong there comes first. Look at `ps` too for each `furb keep` that stands for hours.
- A find of your own is no wish of a person: name whose word a work rests on before you begin it.
- Halve commits only once the green end held twice: machines at GitHub differ.
- A power takes out what it replaces, and a new verb as many tokens: the start of an agent is full, as `check/play.py worth-it.start` counts.

## What shows that you do it well

- Nothing that was said is lost or done twice, whatever dies, and a restart is almost instant.
- Each story of `core` is green by `check/github.py --all -- PATH ..`, also `--kills`. What no run reaches in our Rust that keeps sessions is made to happen by hand.

## Only with a yes of the person

To end or delete a session of his, or to change a file in `~/.furb` by hand.
