# furb

The engine is `src/furb/engine.py`, one file, and the system prompt of each model. Its contract, `src/furb/engine.pyi`,
defines it, and the suite in `tests/` proves it. `DOCTRINE.md` tells a model how to work in furb. Claude Code reads each
`AGENTS.md` through a `CLAUDE.md` beside it, and the skills of `.agents/skills` through `.claude/skills`.

Read before you work on a part:

- [`docs/architecture.md`](docs/architecture.md): what each part is and what it holds.
- [`docs/develop.md`](docs/develop.md): the suite, the hygiene laws and every command.
- [`CONTRIBUTING.md`](CONTRIBUTING.md): the files of each part, and how a pull request lands.
- `src/furb/AGENTS.md` for the engine, `crates/window/AGENTS.md` for the window, the clients and the host, and
  `.agents/skills/AGENTS.md` for the skills, the kits and the providers.
- The skill expert before you design, write or review a design note or a diff, the skill rust before you change a Rust
  file, and the skill rust-docs before you change the docs of a crate.

## The contract

The contract is a safeguard, not the source of truth: the owner is. A request of the owner changes the contract: change
each signature and each sentence that it makes wrong in the same work, and name each change. When a request breaks a law
of the contract, name that law and ask before the work. Never refuse a request, and never work around it, to keep a
sentence as it is.

Read the contract whole before you work. Do not change it on your own initiative: say each hole or contradiction that
you find, with its fix, compare small alternatives that work, and get approval. The docstring of each definition holds
its laws, one sentence per line, in Simplified Technical English.

## The meanings

The owner says what a word means, and a name that does not serve its meaning changes.

- A fact is inert: each ear that waits for it hears it in the order of the log, and it has no answer.
- A question is an act: it takes a name and goes to the ears in turn until one owns it with a started or a done, and its
  answer holds under that name. The life refuses an act that no ear owns. A query is an act that no ear started.
- A view, such as get, peek or transcript, reads the life and makes and keeps nothing.
- No hidden control flow and no magic: a model can rebuild the whole flow from the code that ran. Each change of the
  module of a chain comes from a word that its transcript shows as a turn. Only the Kernel, the checkpointer and the
  World stand outside `engine.py`, which alone crafts the setup and the turns of a chain. furb hosts itself with its own
  verbs.
- The record is the one truth of a life. A cache derives from it, and a reader drops a cache that does not agree. Each
  segment replays on the texts that it holds, so a chain stays a function of its record.
- A model writes Python, never tool calls, and the minified engine alone is its system prompt. The code is deterministic
  around one nondeterminism, `prompt(shape, ...)`, which stays inside a function, never in its arguments. Make a prompt
  code where code can do it: a review is a live function with steps, loops, fan-out, commands as oracles and
  convergence. Balance code with the model and its effort, since a model alone gives chaos and code alone gives
  rigidity, and read, or keep a chain that holds what a task needs, before you prompt.
- A chain is a context that only appends, which its prompts share. A thread is a prompt and its replies in the feed. A
  life is a session of furb that runs on its record. An operator is the authenticated login of a person in a session,
  never a window. A worktree belongs to a project: say project, never workspace.

## The bar

The engine is a system prompt: each word and each control flow changes the odds of a good response. Reach perfection,
not a green gate. When two shapes pass every gate, take the one that serves the meaning of every word. Read the whole
engine, list each incoherence, such as a truth with two homes or a part held by the wrong owner, build its reshape,
measure its size and the suite, keep what adds coherence, and read again.

Each part reaches durable perfection and elegance: the code, the speed, the architecture, the design, the UI, the UX and
the DX. Make code small by composition, never by golf. Rewrite from a blank page in a fork when the design needs it.

A question about a state or a delay most often points at a defect of your own work: fix the state, find the cause, land
a durable fix, verify, and only then answer with the proof.

Words of a person in a session are private: never quote, translate or attribute them in code, docs, skills, commits,
pull requests or issues. State the rule that they carry.

Stability comes first: main stays stable, and a life never dies or drifts. A life quits and resumes, also after an
update of the engine, and no defect forces a new session. When a kit or a word of a model can prevent a replay, fix furb
so that it cannot. When a fault of a life hides behind other events, fix the invariant that let it happen, even when the
design must change: a watchdog that only reports the symptom is no fix.

Refuse complexity that brings problems and no stability. A large change to a capability that stands suggests a design
that was read wrong, and thousands of lines that change little suggest code that nothing wires. Before you build an
idea, search GitHub, the web, blogs and X for the latest solutions, and reuse what works.

## The design

Humans and models get equal capabilities, and each difference of control has a reason. furb asks for no approval, by
design: recommend a container or a virtual machine for isolation, and leave fine permissions to optional kits of third
parties.

Place each behavior at the lowest layer that has its information and its authority: the engine, the host or the client.
Define each operation of a host once, in idiomatic async Rust near the Python contract, and hide the scheduling and the
suspension of the interpreter. Python and TypeScript give the same names and shapes, and a door gives public names only.
Native values and callbacks cross the boundary in the process, whatever the format of the record.

The command line `furb` is the one place where a user finds each argument and each option. A task of development is a
task of `cargo xtask`, with the help of clap. The README invites: it says what furb gives, and it shows clearly that
furb asks for no approval. Each addition gives tested steps to build and start it on Windows, Linux and macOS. When furb
breaks a project, fix furb, never the project. Monty can stay a fork: a change of it stays upstreamable, with a general
API in Monty and the policy in furb.

## Work

- Before a commit, run `cargo xtask check`, the one entry point to test a change: it runs every gate that the changed
  files reach at once and fails past its wall. Each change keeps it fast and current: add the gate that a change needs
  as a lane or a step of a lane. Start any other build with `nice -n 19` and `-j 4`.
- Work in a worktree: `cargo xtask tree new <path> <branch>`, with `CARGO_TARGET_DIR` unset, makes one with a warm
  build, and `cargo xtask tree close` removes it. Remove one only after two hours with no use and no unpushed commit.
  Open a pull request for each branch that has none, or remove the branch. The checkout that the owner works in stays
  clean.
- Search with `git grep`, its options before the pattern, never `rg` or `grep -r` on the root, which walk `target/` and
  `node_modules/`.
- End a process by its pid alone, never by a name or a pattern. Run no `git stash`: the worktrees share it.
- Set each timeout to about twice the time that the step should take, and make a long step print its progress.
- On a branch that is weeks old, update each dependency to its latest version: the crates, the packages of bun and uv,
  the tools, the toolchain and each pinned fork.
- Run each Python of furb through `cargo xtask` or `.venv/bin/python`: furb needs Python 3.14.

## Prose

Write all prose in Simplified Technical English (ASD-STE100), for a general non-technical audience, with no em dash and
no en dash. This holds for chat, commits, pull requests, reviews, comments and docs.

## Pull requests

`.github/pull_request_template.md` holds every rule of a pull request: read it whole and apply it strictly. `cargo xtask
title` checks a title, with the types of `release-please-config.json`.

The owner alone decides what ships, when and how: an agent neither plans nor discusses a release. Develop a design in an
issue, and update it when a decision changes.

Open a pull request only when it is complete and ready, proven locally on real use. It holds one whole refactor of one
concern, and two never overlap. Answer each comment, and read every message of a pull request before you take it over.
Stack a pull request only on what it depends on, and merge a stack from the bottom up. Queue each finding that stays
open after a merge. The owner can merge the top of a stack first: its squash carries both under the lower title, so the
lower title takes the mark of each break of the stack, such as `!`.

## Comments

A comment says what the code cannot say: a reader would assume otherwise, and one sentence spares a debugging session.
Write for the reader a year out: state what is true, never what changed. Documentation links each item to the others and
states its invariants. Each public type of furb gets it: a type of the contract and a type of a door, in `src/lib.rs`,
`crates/python` or `crates/typescript`. A comment older than your change is not yours to remove, and `TODO` and `FIXME`
go only with the change that completes their work. Fill each line to column 120, and keep one sentence per line in a
docstring of a contract.
