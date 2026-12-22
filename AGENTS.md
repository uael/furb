# furb

The engine is `src/furb/engine.py`, one file, and the system prompt of each model. Its contract,
`src/furb/engine.pyi`, defines it, and the suite in `tests/` proves it. `src/furb/AGENTS.md` holds the names of the
engine and the laws that no test can hold. `DOCTRINE.md` tells a model how to work in furb. Claude Code reads each
`AGENTS.md` through a `CLAUDE.md` beside it, and the skills of `.agents/skills` through `.claude/skills`.

Read before you work on a part:

- [`docs/architecture.md`](docs/architecture.md): what each part is and what it holds, from the crate and the life to
  the daemon, the window and the doors.
- [`docs/develop.md`](docs/develop.md): the suite, the hygiene laws and every command.
- [`CONTRIBUTING.md`](CONTRIBUTING.md): the files of each part, and how a pull request lands.
- Before you design, write or review a design note or a diff, run `skill("expert")`. Before you change a Rust file,
  read the skill rust, and before you change the docs of a Rust crate, the skill rust-docs.

## The contract

The contract is a safeguard, not the source of truth: the owner is. A request of the owner changes the contract:
change each signature and each sentence that it makes wrong, in the same work, and name each change. When a request
breaks a law of the contract, name that law and ask before the work. Read the contract whole before you work. Do not
change it on your own initiative: say each hole or contradiction that you find, with its fix. Never refuse a request,
and never work around it, to keep a sentence as it is. The docstring of each definition holds its laws, one sentence
per line, in Simplified Technical English.

Keep what the contract can do apart from how it says it. Before you propose a change of the contract, compare small
alternatives that work, and get approval.

## The meanings

The owner says what a word means, and a name that does not serve its meaning changes.

- A fact is inert: information that each ear that waits for it hears in the order of the log. A fact has no answer:
  the answer belongs to the question.
- A question is an act: it takes a name, goes to the ears in turn until one owns it, and its answer holds under
  that name. An act is awaited for its answer. A started or a done claims it: its owner says done now, or started
  now and done later. The life refuses an act that no ear owns. A query is an act that no ear started.
- A view reads the life and makes and keeps nothing: get, peek, transcript and what derives from them.
- No hidden control flow and no magic: a model can rebuild the whole flow from the code that ran. Each change of the
  module of a chain comes from a word that its transcript shows as a turn, and nothing runs outside the transcript. Only
  the Kernel, the checkpointer and the World stand outside `engine.py`, and the setup of a chain, with each turn that
  furb crafts for it, lives in `engine.py` alone. furb hosts itself with its own verbs. The test
  `each_run_of_a_chain_of_the_replays_has_a_turn_that_shows_its_word` holds the first part.
- The record is the one truth of a life. A cache derives from it, and a reader drops a cache that does not agree:
  each later life writes the log again from the record. Each segment of a record replays on the texts that it holds,
  so a chain stays a function of its record.
- A model writes Python, never tool calls, and the minified engine alone is its system prompt. Automation, functions,
  control flow and background work are deterministic code around one nondeterminism, `prompt(shape, ...)`, which answers
  in any shape. Make a prompt code where code can do it: a review, for example, is a live function that a model can
  edit, with steps, loops, fan-out, commands as oracles and convergence, which prompts again on a failure.
  Nondeterminism stays inside a function, never in its arguments. Balance code with the model and its effort, since a
  model alone gives chaos and code alone gives rigidity, and read on a chain, or keep a chain that holds what a task
  needs, before you prompt.
- A chain is a context that only appends, which the prompts made on it share. A thread is a prompt and its replies in
  the feed. A life is a session of furb that runs on its record. An operator is the authenticated login of a person in a
  session. A worktree belongs to a project: the window, the protocol, the config and the docs say project, never
  workspace.

## The bar

The engine is a system prompt: each word and each control flow changes the odds of a good response. Reach perfection,
not a green gate. When two shapes pass every gate, take the one that serves the meaning of every word. Read the
whole engine and list each incoherence, such as a truth with two homes, a word with two meanings or a part held by the
wrong owner. Probe each, build its reshape, measure its size and the suite, keep what adds coherence, and read again.

A question about a state or a delay, such as why something is not built yet, most often points at a defect of your own
work. Fix the state, find the cause, make a durable fix in a pull request, verify, and only then answer with the fix and
its proof.

Words of a person in a session are private: never quote, translate or attribute them in code, docs, skills, commits,
pull requests or issues. State the rule that they carry.

Each part reaches durable perfection and elegance: the code, the speed, the architecture, the design, the UI, the UX and
the DX. Make code small by composition, never by golf. Rewrite from a blank page in a fork when the design needs it: a
life only appends, so it can go back.

Stability comes first: main stays stable, and a life never dies or drifts. Nothing prevents a replay, a kit such as
compaction or a word of a model included: when one can, fix furb so that it cannot. A life quits and resumes, also after
an update of the engine, and no defect forces a new session. When a fault of a life hides behind other events, such as a
stall that the timers of other ears mask, fix the invariant that let it happen, even when the design must change: a
watchdog or a check that only reports the symptom is no fix.

Refuse complexity that brings problems and no stability, such as a revert after one cycle. A large change to a
capability that stands, such as replay, suggests a design that was read wrong, and thousands of lines that change little
suggest code that nothing wires. Before you build an idea, search for the latest solutions on GitHub, the web, blogs and
X, and reuse what works, such as a library.

## The design

Humans and models get equal capabilities, and each difference of control has a reason. furb asks for no approval, by
design: recommend a container or a virtual machine for isolation, and leave fine permissions to optional kits of third
parties.

Place each behavior at the lowest layer that has its information and its authority: the engine, the host or the client.
Define each operation of a host once, in idiomatic async Rust near the Python contract, and hide the scheduling and the
suspension of the interpreter. Python and TypeScript give the same names and shapes, and a door gives public names, not
modules whose names start with an underscore. Native values and callbacks cross the boundary in the process, whatever
the format of the record.

Local and remote operators share one life, its journal, its World and one protocol, to read or to write, and a window
writes by default. No window disrupts, ends or takes over the session of another window or terminal, across all builds.
Only an authenticated login is an operator, never a window. The host lists each member that it lets in, and a model
hears a change of the members, not a connection. A host runs sessions, and a client shows them with no runtime of its
own; a phone never hosts. The logic of the application is shared async Rust, so each view, in a terminal, on a desktop,
on the web or in the cloud, stays thin.

A session changes its model with `stand()`, never by opening it again. No operator stays in a session that a host
disposed of. `furb host upgrade` never waits minutes with nothing to do, and the window repairs a fault when it starts.
When furb breaks a project, fix furb by a pull request, such as a migration, never the project.

A provider is added or removed through the window or the JSON of the config, and a life reloads it live: the standing
takes only the change. The Claude command line is a default provider, and one action of the window adds a subscription
of OpenAI. A valid model that is missing or that cannot be used is a defect, and each model sees images. The thinking
budget is a key of the config, 32k by default, which reaches Claude Code too as `MAX_THINKING_TOKENS`. Never turn
thinking off, for Qwen too, and keep the thinking that a provider marks apart from the text.

Tell a subscription from access to an API, mirror the windows and the defaults that a provider configures, and describe
each model of the roster, with a mark on each cheap one. The config gives the command of Claude with its wrapper and its
arguments. A life survives a replacement of that program during an update, and resumes a wait on a limit at once when
the command or the account changes. Named accounts with a policy of switch can replace a wrapper. The config gives an
ordered list of fallbacks for any provider: when the model or the account of an ask reaches its quota, the ask moves to
the next one, and an automatic task, such as the name of a session, takes the same list.

The command line `furb` is the one place where a user finds each argument and each option, and it shows no task of
development: such a task is a task of `cargo xtask`, with the help of clap. The README invites: it says what furb gives,
and it shows clearly that furb asks for no approval. Each addition gives tested steps to build and start it on Windows,
Linux and macOS. Monty can stay a fork: a change of Monty stays upstreamable, with a general API in Monty and the policy
in furb.

## Work

- `cargo xtask check` is the one entry point to test a change: it runs every gate that the changed files reach, each
  at once in a target of its own, and fails past its wall, so the whole verdict comes in seconds. Fast feedback is what
  lets each change land in minutes: each change keeps the check fast and current, adds the gate that it needs as a lane
  or a step of a lane, and makes the check faster when it can. `cargo xtask` lists each other task. Each task runs at the
  lowest priority: start any other build with `nice -n 19` and `-j 4`.
- Work in a worktree: `cargo xtask tree new <path> <branch>` makes one with a warm build, and `cargo xtask tree close`
  removes it.
- Before a commit, run `cargo xtask check`, which holds the tests of your change, its lint and its hooks.
- Search with `git grep`, never `rg` or `grep -r` on the root, which walk `target/` and `node_modules/`. Give each
  option of `git grep` before its pattern: an option after the pattern reads as a revision.
- End a process by its pid alone, never by a name or a pattern. Run no `git stash`: the worktrees share it.
- Set each timeout to about twice the time that the step should take, and make a long step print its progress.
- Keep the `CARGO_TARGET_DIR` of a parent tree out of `cargo xtask tree new`: its warm build takes that target, and can
  hold the lock of cargo against the builds of the parent.
- Remove a worktree and its target only after two hours with no use and no unpushed commit. Open a pull request for each
  branch that has none, or remove the branch. The checkout that the owner works in stays clean.
- On a branch that is weeks old, update each dependency to its latest version: the crates, the packages of bun and uv,
  the tools, the toolchain and each pinned fork.
- Run each Python of furb, such as `crates/xtask/python` or a parse of the word of a kit, through `cargo xtask` or
  `.venv/bin/python`: furb needs Python 3.14, and the `python3` of a system can be older and refuse `match` and type
  aliases.

## Prose

Write all prose in Simplified Technical English (ASD-STE100), for a general non-technical audience, with no em dash and
no en dash. This holds for chat, commits, pull requests, reviews, comments and docs.

## Pull requests

`.github/pull_request_template.md` holds every rule of a pull request: its scope, its title and its body. Read it
whole and apply it strictly. `crates/xtask/python/title.py`, which `cargo xtask title` runs, checks each title, with
the types of the `changelog-sections` of `release-please-config.json`.

The owner alone decides what ships, when and how: an agent neither plans nor discusses a release. Develop a design in an
issue, and update it when a decision changes. Fill the template deterministically.

Open a pull request only when it is complete and ready, proven locally on real use. Answer each comment, and read every
message of a pull request before you take it over. A pull request holds one whole refactor of one concern, and two never
overlap. Stack a pull request only on what it depends on, and merge a stack from the bottom up; never stack work that
can merge alone on a change that will not merge. Queue each finding that stays open after a merge. The owner can merge
the top of a stack first: it lands in the lower branch, whose squash carries both under the lower title, so the lower
title takes the mark of each break of the stack, such as `!`.

## Comments

A comment says what the code cannot say: a reader would assume otherwise, and one sentence spares a debugging
session. Documentation links each item to the others and states its invariants. Each public type of furb gets it: a
type of the contract and a type of a door, in `src/lib.rs`, `crates/python` or `crates/typescript`. A comment older
than your change is not yours to remove, and `TODO` and `FIXME` go only with the change that completes their work.
Write for the reader a year out: state what is true, never what changed. Fill each line to column 120, and keep one
sentence per line in a docstring of a contract.
