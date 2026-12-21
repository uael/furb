---
name: testing
description: Use to choose the checks of a furb change, read a failure, or route a proof that needs a real model or system.
license: Adapted from the skill openclaw-testing of openclaw at 9a75b9b, under the terms in LICENSE.txt
---

# Testing furb

Prove the changed contract with the smallest check that means something, run the gates the change needs, and stop.
Run more, or run again, only for a new change, a failure, or a risk that stays open. Do not add a test that only
mirrors a change of the implementation that can be undone at low cost; use the `test-audit` skill when you write or
review a test.

No unit test: a test proves one intent end to end, through the public API, and stays true across refactors. The skill
rust says where a test that no door reaches stands.

`docs/develop.md` gives every command, and says what each one runs. Read it first. `.github/workflows/gates.yml` says what
CI runs, and on which systems.

## Select the proof

Each gate runs locally. `uv run` builds the crate again after a change of it, as `docs/develop.md` says under Commands.

| Change | Start with |
| --- | --- |
| A defect of the runtime | Reproduce it narrowly; run that proof again after the repair, and the tests beside it |
| `src/furb/engine.py` | `uv run pytest -q`, which runs the suite on both engines and the hygiene laws, whose wall of tokens the engine must stay under |
| `src/furb/engine.pyi` | The test of each sentence you changed, then `uv run pytest -q tests/test_hygiene.py --no-cov` and `uv run ty check --error-on-warning` |
| A kit | `uv run pytest -q .agents/skills/<name> --no-cov`, and the hygiene laws |
| The crate, `src/*.rs` | `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`, and again with `--features typescript`, then `uv run pytest -q` |
| A door | The gates of the crate, then `uv run pytest -q tests/outside` for python, and `bun run build && bun run check && bun run lint && bun run test` for TypeScript |
| The command line, `crates/cli/` | `cargo test -p furb-cli`, which runs `furb` as a process on a claude command line that answers from a script |
| The window, `crates/window/` | `cargo test -p furb-window` and `cargo clippy -p furb-window --all-targets -- -D warnings`; after a change that a screen shows, `INSTA_UPDATE=always cargo test -p furb-window` and read each capture in `crates/window/tests/screens` |
| The contract of a value that crosses a door | The gates of both doors, since each door gives the same host API |
| The workflow, or a script of `script/` or `crates/xtask/python/` | `git diff --check` and `cargo xtask paths`, then read the run of the workflow on the pull request |
| The documents alone | Their links and their format, `cargo xtask links` for a README of a package, and `git diff --check`; no test of the runtime |

## Boundaries of source and state

Never open a life on a real record, and never run the engine against the record, the config or the files of the
owner. A replay of a record is a live run: its ears write files and run commands. Give a test a directory of its
own, as `Sand` and `tmp_path` do.

Give a test that reads the catalog or the settings a project directory of its own: the `.furb/config.json` of a
checkout, or the `.furb/config.local.json` that its worktrees share, can choose a real Claude command or add calls of a
model, such as for the name of a session, even when the test gives the model callback.

`cargo xtask smoke`, `cargo xtask play`, `cargo xtask compaction` and `cargo xtask deepswe run` ask a real model. Each spends prompts, so
run one only when the owner asks, or when the change touches the provider and no scripted model can prove it.
`cargo xtask deepswe --help` says how to run the rig of DeepSWE.

The suite and the gates of TypeScript run on Linux, on macOS and on Windows. A proof on one system does not
prove the others. When CI fails on a system you do not have, read its log before you change anything.

## Proofs that hold

- A fix of the prompt cache is proven by the bytes that the next request holds, such as the turns that a restart seeds
  against the lines that the command line heard, never by an id or a count alone.
- When a kit delivers a text, such as the memory of the user, prove that the text stands in `turns()` of a chain: a
  refused read tells the chain nothing.
- For each stop of a life, add a test that fails on that revision, and a guard that names the fault.
- To run one Python test with no build, call `.venv/bin/python -m pytest -q <file> -k <words> --no-cov -n 0`: `-n 0`
  overrides the `-n auto` of `addopts`, which `-p no:xdist` breaks. The installed build holds the minified engine and
  the words of the official kits: after a change of either, run `cargo xtask test python -- <paths> --no-cov` before you
  judge a Python result. `cargo check -p furb` writes the minified engine and links no program.
- The warm suites of CPython, Monty and Rust run together in less than one minute, and a test fails past its hard limit
  of time. A build of more than 30 minutes is a defect.
- A test starts each program that it writes through `program` of `tests/common/yard.rs` or of `tests/conftest.py`, a
  hard link to one file for each text: macOS examines each new program at its first start, about 200 ms for a script on
  an idle machine and seconds when many tests start new programs at once, and its verdict holds for the file.
- A test leaves no folder in the cache of furb and no process behind it, and it never takes the focus of the keyboard or
  the mouse.

## CI failures

```bash
gh run list --branch <branch> --limit 10 --json databaseId,headSha,status,conclusion,url
gh run view <run-id> --json status,conclusion,headSha,url,jobs
gh run view <run-id> --job <failed-job-id> --log
```

Bind the diagnosis to the exact sha and job. A run that was cancelled may be one that a newer run of the same branch
replaced. Fetch the failed log once and use it again. Tell a failure of the product from a failure of the harness,
of the runner, or of a cache before you run a job again. A branch that is behind `main` fails for reasons that come
before its own change: bring it up to `main` before you verify it.

Fix the failures that belong to the change, and run the proof they touch again. Report a failure that does not
belong to the change with its evidence, rather than make the task wider.

Bind a proof to the revision of the head of the pull request, never to the name of a folder. A schedule runs on `main`
alone: prove a workflow that only a branch holds by a dispatch on that branch. `gh` takes the repository from the remote
of its folder: outside a clone, pass `-R uael/furb`.
