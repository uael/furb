---
name: design-kits
description: Use before you change or judge what a kit is or may do, how kits meet, turn on or off, or what of another harness furb should have.
---
# Decisions: the core and its kits

How a decision is taken stands in `design`. What was decided for a kit and is not built stands in `docs/not-built.md`: read its part before you build more of that kit.

## The core and its kits

The core holds programs, calls, asks, the talk and who speaks next, and answers an ask with no kit loaded. Agents, compaction, memory, skills, each
provider and each view are kits, by the same doors as the kit of a stranger. The core names none of them.

**All doors of a kit stand in one text, `kits/README.md`**, for the agent and for the window, and `check/bounds.py` counts it with the engine (88). It is in each furb as `$FURB_ROOT/kits/README.md`, since only `kits` and `crates` stand beside the program: a pointer to `docs` leads nowhere. In `docs` (74): two more places to copy. In the head of `window.py` (25): it named an event that nothing gives. Who adds, changes or ends a door changes that text with it.

No door of the core is made for one kit. A kit that needs files asks for files, and one that needs another agent asks for an agent.

A skill that brings code runs it on the agent that reads it (86, against 60 for a skill that may only name a kit, which a person must install first). The list of skills marks such a skill, so nobody loads code without seeing it.

## Kits that know each other

A kit can do something else while another kit runs, and that one can be turned off at any moment.

| Option | Weight | Why |
|---|---|---|
| **A kit asks at the moment of use, as `if "mcp" in kits:`, and reaches the other as `kits["mcp"].verb`** | 90 | Nothing is stored, so nothing is stale when the other goes, comes back or changes. |
| A kit hears when another one comes or goes | 74 | Needed only for what stands for long, such as a widget of the window. In the window it comes by itself: each frame asks what is there. |
| `kit.toml` names what a kit needs, and both go together | 45 | One kit of 40 used it, for some 70 lines of Rust. Who needs another takes it at the moment of use, by `await kit("agents")`, which says who turned it off. |
| A kit takes a verb of the other when it loads | 12 | It goes on calling a kit that is off. |

What turning a kit off does, in one step:

- Its hooks, its verbs and its widgets of the window go. Its programs and its calls are stopped by name, as `stop()` does.
- What it kept in `me` stays under its name, so it finds that again when it comes back.
- Each agent is told in its next turn that it is off. What it read stays in its past.
- A kit that uses it stays on, and what of it needs the other is refused with that reason.
- Two kits with a verb of one name do not stand beside each other: that of furb stays, else the first by its name, and the settings say why the other is left out. A verb of the engine, as `write` or `call`, may stand in several, and each goes on by `below` to the next.

The random orders of `check/engine.py` turn kits on and off in the middle of each walk: every law of the engine still holds.

`kits.<name>.on` is a setting like any other, so the file, `/config`, `/kits` and an agent turn a kit on and off by one way. Both commands open a page, where he presses: words behind them only search. A kit in
`kits/` is on for everybody, and one of elsewhere for who installed it (90). A field of
the kit that says so once more (40) was a second answer to where it stands. A kit that a
person turned off stays off, also when another one asks for it. A provider of models
answers only while its kit is on.

**A kit of a release goes on working** (85). A version of the interface that a kit names (40): the old one then lives beside the new one for ever. Kits of nine hours and 500 commits before lost 3 of 115 scenes, each by what the scene itself took from the inside of another kit. Nothing plays the kits of an older release on the engine of now yet: once there is a release, that check is wanted again. `release/ready.py` brings a kit outside into the furb of a person only once its own `check.py` holds.

## What comes from elsewhere

Each kit here reaches out by a command of its own program, so the core got no door for any of them, and its folder shows all of it.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| The web and images | `page()` and `search_web()` give a `Text` with its shows, and `view_image()` an image in the next turn. `web` is a kit outside. `images` ships with furb, since a person pastes one with no word before | 85. `web` in the core (30): each agent reads it at its start |
| Other agents | `acp/<agent>` is a model, and `editor.py` of the kit `acp` lets an editor drive a session | 86 |

What other harnesses have, by the lists of pages of Claude Code and Codex, and what stands here. The weight is of building what lacks.

| They have | Here | Weight |
|---|---|---|
| Work on a schedule, such as `/loop` | The kit `schedule`. What needs no model is a def, which costs none | done |
| A goal, which goes on until a judge says that it is met | The kit `tasks`: `/goal cargo test` goes on until that command ends well, and no model judges it | done |
| A plan mode, in which nothing is changed before a person agrees | The kit `plan-mode`: ctrl+t or `/plan`, and the agent thinks and answers alone until he takes it back | done |
| Errors of a language server after an edit | A command of the project, which the agent runs | 45 |
| A library | `furb ask` and `furb say` in a script, the socket whose lines `crates/furb-protocol` holds, or ACP from any other language through `editor.py` of the kit `acp`. `clients/` has one file for each of Python, TypeScript and Rust, which runs `furb` and links nothing | done |
| Bots on pull requests, and machines in a cloud | Nothing: they are services of a company | 15 |

No check shows a finished sign-in, since only a person can sign in: the `check.py` of the kit `mcp` and `kits/providers/check.py` play it on stand-ins.

## What proved false

- **A kit can remember what the model has read.** Random orders broke it after a copy, after a compaction, and when a change was told whose base was gone. `FIRST` gives what is so now into each new memory, and a kit that asks whether something was read looks into `transcript` itself, which has each line that the model reads.
- **Each look of a kit at files is two rows, a commit and a step.** In one hour 8,441 of them, 4.5 for each reply, were 27% of all that a session wrote, and 85 of 100 had the same answer as before. Take names and texts in one look, and look at the event that can change them. To remember an answer for 60 s saves a quarter alone.
- **A script can stand in the command of a kit.** Each run then writes all of it into the log of its agent, and each window that opens reads it again: 9 kB of the kit `rewind` stood in some 50 of the last 400 rows. A script of more than a line is a file beside `agent.py`, best a def of `look.py`, else run by `folder`.
- **A verb of the engine can go into a kit to save its lines.** `members()` and `allow()` went for an hour: the session took a command by itself and the window named it, so the core spelled a verb of a kit, and with the kit off the window called the command unknown. Seek the word in `crates/` first.
- **A copy can cancel the programs that it took from its source.** A cancel runs their `finally`, so the cleanup ran twice.
- **A kit that is off ends when its hooks are gone.** Its programs still ran and its calls came home to nobody. Each of them is ended by name.
- **No text of a kit is longer than a turn takes.** A turn was cut at 40,000 characters, and a skill of 85,000 lost more than half. A text that stays is whole.
- **A path of an agent counts from where it works.** Once `me.cwd` was another folder, no agent file was found. These kits hand `me.cwd` to their `look.py`, which gives whole paths.
- **A task that a kit runs outlives a step back of its agent.** A skill that a message named was lost so. A kit keeps what it still owes in `me`, and takes it up on `went`.
- **A write waits until its agent has read each change of an agent file.** An owner that kept a ledger in its folder was refused each later write. Only a file of which it read nothing holds one.
- **The words of `consult()` were enough for a race of models.** Sonnet found no way there to name a model and left three agents alive. The text of the kit `agents` gives a call with a model as who answers.
