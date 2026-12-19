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

## Work

- `cargo xtask` lists each task. `cargo xtask check` runs the checks that the changed files reach, and `cargo xtask
  test [suite]` the suites. Each task runs at the lowest priority: start any other build with `nice -n 19` and `-j 4`.
- Work in a worktree: `cargo xtask tree new <path> <branch>` makes one with a warm build, and `cargo xtask tree close`
  removes it.
- Before a commit, run the tests of your change. Before a push, run `sh script/hooks/pre-commit run --all-files` and
  `cargo clippy -p <each changed crate> --all-targets -- -D warnings`.
- Search with `git grep`, never `rg` or `grep -r` on the root, which walk `target/` and `node_modules/`.
- End a process by its pid alone, never by a name or a pattern. Run no `git stash`: the worktrees share it.
- Set each timeout to about twice the time that the step should take, and make a long step print its progress.

## Prose

Write all prose in Simplified Technical English (ASD-STE100), for a general non-technical audience, with no em dash and
no en dash. This holds for chat, commits, pull requests, reviews, comments and docs.

## Pull requests

`.github/pull_request_template.md` holds every rule of a pull request: its scope, its title and its body. Read it
whole and apply it strictly. `crates/xtask/python/title.py`, which `cargo xtask title` runs, checks each title, with
the types of the `changelog-sections` of `release-please-config.json`.

## Comments

A comment says what the code cannot say: a reader would assume otherwise, and one sentence spares a debugging
session. Documentation links each item to the others and states its invariants. Each public type of furb gets it: a
type of the contract and a type of a door, in `src/lib.rs`, `crates/python` or `crates/typescript`. A comment older
than your change is not yours to remove, and `TODO` and `FIXME` go only with the change that completes their work.
Write for the reader a year out: state what is true, never what changed. Fill each line to column 120, and keep one
sentence per line in a docstring of a contract.
