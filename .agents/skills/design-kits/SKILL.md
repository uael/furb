---
name: design-kits
description: Use before you change or judge what a kit is or may do, how kits meet, turn on or off, or what of another harness furb should have.
---
# Decisions: the core and its kits


## The core and its kits

The core holds programs, calls, asks, the talk and who speaks next, and answers an ask with no kit loaded. Agents, compaction, memory, skills, each
provider and each view are kits, by the same doors as the kit of a stranger. The core names none of them.

**All doors of a kit stand in one text, `kits/README.md`**, for the agent and for the window (88). It counts in no bound, since people read it too, so each thought there has the words that a stranger needs. It is in each furb as `$FURB_ROOT/kits/README.md`, since only `kits` and `crates` stand beside the program: a pointer to `docs` leads nowhere. In `docs` (74): two more places to copy. In the head of `window.py` (25): it named an event that nothing gives. Who adds, changes or ends a door changes that text with it.

A skill that brings code runs it on the agent that reads it (86, against 60 for a skill that may only name a kit, which a person must install first). The list of skills marks such a skill, so nobody loads code without seeing it.

## Kits that know each other

A kit can do something else while another kit runs, and that one can be turned off at any moment.

| Option | Weight | Why |
|---|---|---|
| **A kit asks at the moment of use, as `if "mcp" in kits:`, and reaches the other as `kits["mcp"].verb`** | 90 | Nothing is stored, so nothing is stale when the other goes, comes back or changes. |
| A kit hears when another one comes or goes | 74 | Needed only for what stands for long, such as a widget of the window. In the window it comes by itself: each frame asks what is there. |
| `kit.toml` names what a kit needs, and both go together | 45 | One kit of 40 used it, for some 70 lines of Rust. Who needs another takes it at the moment of use, by `await kit("agents")`, which says who turned it off. |
| A kit takes a verb of the other when it loads | 12 | It goes on calling a kit that is off. |

Two kits with a verb of one name do not stand beside each other: that of furb stays, else the first by its name. A verb of the engine, as `write`, may stand in several, and each goes on by `below`.

`kits.<name>.on` is a setting like any other, so the file, `/config`, `/kits` and an agent turn a kit on and off by one way. Both commands open a page, where he presses: words behind them only search. A kit in
`kits/` is on for everybody, and one of elsewhere for who installed it (90). A field of
the kit that says so once more (40) was a second answer to where it stands. A kit that a
person turned off stays off, also when another one asks for it. A provider of models
answers only while its kit is on.

**A kit of a release goes on working** (85). A version of the interface that a kit names (40): the old one then lives beside the new one for ever. Nothing plays the kits of an older release on the engine of now yet: once there is a release, that check is wanted again.

## What proved false

- **A kit can remember what the model has read.** Random orders broke it after a copy, after a compaction, and when a change was told whose base was gone. The programs of its setup read what is so now into each new memory, and a kit that asks whether something was read looks into `transcript` itself, which has each line that the model reads.
- **A script can stand in the command of a kit.** Each run then writes all of it into the log of its agent, and each window that opens reads it again. A script of more than a line is a file beside `agent.py`, best a def of `look.py`, else run by `folder`.
- **No text of a kit is longer than a turn takes.** A turn was cut at 40,000 characters, and a skill of 85,000 lost more than half. A text that stays is whole.
- **A task that a kit runs outlives a step back of its agent.** A skill that a message named was lost so. A kit keeps what it still owes in `me`, and takes it up on `went`.
- **A write waits until its agent has read each change of an agent file.** An owner that kept a ledger in its folder was refused each later write. Only a file of which it read nothing holds one.
