---
name: testing
description: Use to choose the checks of a furb change, read a failure, or route a proof that needs a real model or system.
license: Adapted from the skill openclaw-testing of openclaw at 9a75b9b, under the terms in LICENSE.txt
---

# Testing furb

Prove the changed contract with the smallest check that means something, run the gates the change needs, and stop. Run
more, or run again, only for a new change, a failure, or a risk that stays open. Do not add a test that only mirrors a
change of the implementation; use the skill `test-audit` when you write or review a test.

No unit test: a test proves one intent end to end, through the public API, and stays true across refactors. The skill
`rust` says where a test that no door reaches stands.

## Select the proof

`cargo xtask check` runs each gate that the changed files reach, and `docs/develop.md` says what each command runs: read
it first. These it does not decide for you:

| Change | Also |
| --- | --- |
| A defect of the runtime | Reproduce it narrowly; run that proof again after the repair, and the tests beside it |
| `src/furb/engine.pyi` | The test of each sentence you changed |
| A screen of the window | `INSTA_UPDATE=always cargo test -p furb-window`, then read each capture that changed in `crates/window/tests/screens` |
| A value that crosses a door | The gates of both doors, python and TypeScript, since each gives the same host API |
| The workflow, or a script of `script/` or `crates/xtask/python/` | The run of the workflow on the pull request |
| The documents alone | Their links and their format; no test of the runtime |

## Boundaries of source and state

Never open a life on a real record, and never run the engine against the record, the config or the files of the owner. A
replay of a record is a live run: its ears write files and run commands. Give a test a directory of its own, as `Sand`
and `tmp_path` do.

Give a test that reads the catalog or the settings a project directory of its own: the `.furb/config.json` of a
checkout, or the `.furb/config.local.json` that its worktrees share, can choose a real Claude command or add calls of a
model, even when the test gives the model callback.

`cargo xtask smoke`, `play`, `compaction`, `bench-loop` and `deepswe run` ask a real model. Each spends prompts, so run
one only when the owner asks, or when the change touches the provider and no scripted model can prove it.

A proof on one system does not prove the others: the suite runs on Linux, macOS and Windows in CI.

## Proofs that hold

- A fix of the prompt cache is proven by the bytes that the next request holds, such as the turns that a restart seeds
  against the lines that the command line heard, never by an id or a count alone.
- When a kit delivers a text, such as the memory of the user, prove that the text stands in `turns()` of a chain: a
  refused read tells the chain nothing.
- For each stop of a life, add a test that fails on that revision, and a guard that names the fault.
- To run one Python test with no build, call `.venv/bin/python -m pytest -q <file> -k <words> --no-cov -n 0`. The
  installed build holds the minified engine and the words of the official kits: after a change of either, run `cargo
  xtask test python -- <paths> --no-cov` before you judge a Python result.
- The warm suites of CPython, Monty and Rust run together in less than one minute, and a test fails past its hard limit
  of time. A build of more than 30 minutes is a defect.
- A test starts each program that it writes through `program` of `tests/common/yard.rs` or of `tests/conftest.py`, a
  hard link to one file for each text: macOS examines each new program at its first start, which takes seconds when many
  tests start new programs at once.
- A test leaves no folder in the cache of furb and no process behind it, and it never takes the focus of the keyboard or
  the mouse.

## CI failures

Bind the diagnosis to the exact sha and job, and read the log before you change anything. A run that was cancelled may
be one that a newer run of the same branch replaced. Tell a failure of the product from a failure of the harness, of the
runner, or of a cache before you run a job again. A branch that is behind `main` fails for reasons that come before its
own change: bring it up to `main` first.

Fix the failures that belong to the change, and run the proof they touch again. Report a failure that does not belong to
the change with its evidence, rather than make the task wider.

A schedule runs on `main` alone: prove a workflow that only a branch holds by a dispatch on that branch. Outside a
clone, pass `-R uael/furb` to `gh`.
