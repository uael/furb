# Develop furb

The suite runs on both engines, but for the tests that `MONTY_SKIPS` in `tests/conftest.py` names, which boot on a
Kernel of this interpreter while the engine of monty holds its own. The suite of each kit,
`.agents/skills/<name>/test/`, runs on both engines too, with the hooks and helpers of `.agents/skills/conftest.py`.
`tests/outside/test_monty.py` proves what the door carries that no sentence of the contract says.
`cargo xtask deepswe --help` says how to run the DeepSWE rig.

## The suite

The suite drives the engine through its public API alone, end to end, from the module the operator gives.

- `tests/conftest.py` is the harness. `Sand` is a World in memory: files by path, scripted words by chain id, the
  calls it performed, the entries it kept, and what it fed its commands. It stands on `STANDS`, and a test's World
  overrides its `hear` for the facts it does otherwise. `Dead` refuses every question but the standing, and `Where`
  asks the chain where it stands at every path. `Py` is the Kernel of `furb.kernel` on this interpreter. `life` boots
  a life on them, `born` on the World of the suite with one file and the words its models answer the root with,
  `settle` gives the loop room, `plain` sends a record through the wire and back, `said` reads the facts, and
  `paragraphs` and `heads` read the turns, which are python.
- One test file per definition of the contract: `test_<name>.py` for a function, a global or a type alias,
  `test_<class>_<method>.py` for a method, in lower case with dunder underscores stripped. A capitalized definition
  whose lower-case name is another's, `Bash` beside `bash`, has `test_<name>_shape.py`.
- One test per sentence: its docstring is exactly one sentence of the contract.
- A test arranges the World, acts through `engine.<verb>(...)` with `from furb import engine`, and asserts exact
  values: names, entries of `sand.record`, results through `engine.peek`, turns through `engine.turns(on=root)`, and
  the calls of the doubles. It reads a fact by position, as the contract declares it, and never weakens an assertion
  to pass: a sentence the engine fails stays red until the engine, or the sentence, is right.
- A test of speed compares two times measured in one run and takes the least of several runs, or better counts the
  work, which no load changes. A bound in seconds fails on a loaded machine, so a timeout that ends a process takes a
  limit that a loaded machine cannot cross.
- A helper that one file needs lives in that file; one that several need lives in `tests/conftest.py`, or in
  `.agents/skills/conftest.py` when only the suites of the kits need it. A test folder of a kit takes no
  `conftest.py`: it shadows the module `conftest` that `.agents/skills/conftest.py` imports, which `test_words.py`
  fails on. Put its fixtures in `.furb/skills/conftest.py`.
- `tests/outside/` holds the tests of the World, the Kernel, the door, the switch that `FURB_ENGINE` sets, and the
  harness, outside the hygiene laws. The tests of the process of a kit stand outside them too, in `test/outside/` of the
  kit, as those of `web` and of `mcp` do: a change of the process then reaches them, and they go with the kit to its
  repository.

## The hygiene laws

`tests/test_hygiene.py` holds each contract and its suite to these laws: `engine.pyi` with `tests/`, and the
contract of each kit, official `.agents/skills/<name>/<name>.pyi` or of the project `.furb/skills/<name>/<name>.pyi`,
with the folder `test` beside it.

1. Every sentence of a definition has exactly one test, in the file of that definition, whose docstring is that
   sentence. A constructor and a property are no definitions of their own: their sentences are the class's.
2. Every test carries a sentence of the contract.
3. Every definition has a file of its own and at least one sentence; two definitions never share a file.
4. The module docstring of each contract is empty.
5. `engine.py`, minified with its program kept, costs fewer tokens of `o200k_base` than `BUDGET` of
   `crates/xtask/python/tokens.py`, `DOCTRINE.md` at most 1000, and the interfaces of the kits that play by default at
   most `KITS` together. No line of 80 characters or more stands twice in the doctrine and those interfaces, since each
   chain reads all of them in its setup. `o200k_base` is local and the same on each machine, while the tokenizer of
   Claude is not public; Claude reads about 1.5 tokens for each of the engine.
6. The system prompt parses to the same program as `engine.py` on disk.
7. No name in `engine.py` is bound again beneath a scope that already binds it: a parameter, a local, a loop target or
   an import never takes the spelling of a name of an enclosing function or of the module. Every word keeps one meaning.
8. The word of an official kit parses to the program of its file less the imports of furb.
9. The word of an official kit binds no name of the engine and, read after the engine as one module, binds no name
   again beneath a scope that already binds it.

## Commands

## The check

`cargo xtask check` is the one entry point to test a change. It runs every gate that the changed files reach, each in a
lane of its own at once, and fails past its wall, `check` of `crates/xtask/budgets.toml`. A check gives its whole
verdict in seconds, so an agent or a person waits on it and never moves on with a red: keep each lane fast, and make it
faster when a change can.

- The lanes: `form`, the hooks of a commit on the changed files; `lint`, clippy of each crate that the change reaches
  and of each crate that depends on one; `rust`, the tests of those crates with nextest; `python`, the suite of python
  that the change reaches, on the wheel of the crate of this tree, with no wheel of the command line, which no test of
  python runs; `typescript`, the build, the types, the lint and the tests of the
  bindings; `targets`, clippy for Linux and Windows. A line of prose reaches `form` alone.
- The lane `rust` runs three tests for each core, since most tests wait on a socket, a timer or a child: a run of 50 s
  at one test for each core took 38 s, at the same CPU time. Its cargo runs one job for each core, whatever
  `CARGO_BUILD_JOBS` the shell exports, since at a wide change this lane ends last and its tests wait for its build.
- Each lane builds the crates of the workspace at opt-level 0, by `CARGO_PROFILE_DEV_OPT_LEVEL`, since a change builds
  them again and runs them once. A build of the tree takes the level 2 of `Cargo.toml`, and each dependency stays at 3.
  `crates/heap`, the allocator of the suites, stays at 2, since each allocation of a test passes it and no change of
  furb builds it again.
- Each lane builds in `<target>/check/<lane>`, so no lane waits on the lock of cargo of another, and none writes the
  programs of `target/debug` that a window and a daemon follow. Its log stands there as `<lane>.log`. The task prints
  one line for each lane, and the lines of each failure. It starts nothing on a disk with less room than `room_gb` of
  `crates/xtask/budgets.toml`, and then names each tree of the clone that holds a build; `tree new` refuses there too.
- The files are those that differ from the commit where HEAD left its upstream, else `origin/main`, with each new file.
  `--base <ref>` takes another start, `--files <files>` names the files, and `--all` takes every file and every lane.
  `--lane <lane>` runs only that lane, `--tests <pattern>` only the tests whose names match, as a regex of nextest, an
  expression of `pytest -k` and a filter of `bun run test`, and `--plan` prints the commands and runs none.
  `--deselect <test>` leaves out one test of python by its id, for a test that stays red on purpose.
- The tests of the crates run with `TMPDIR=/tmp`, since a socket path takes 104 bytes at most, and on a cache of their
  own, `/tmp/furb-cache-<first 8 hex of the sha256 of the root>-<pid>`, which `.config/nextest.toml` takes by
  `FURB_TEST_CACHE`. A test ends each life that it starts, so the lane fails when a scratch directory stays in that
  cache, and keeps the cache for its reader.

`cargo xtask` lists each task and runs it from any folder of the tree: `check` the check above, `test <suite>` a suite
into `target/xtask/<suite>.log`, and `test` alone every suite at once, in about a minute and a half; `frames` the frames of the window, `search <words>` finds a task or an option, and each script of
`crates/xtask/python/` and `script/` that runs alone is a task of its name, whose help is its docstring. Three agents
share the machine with its owner, so each task, and each build and test runner it starts, runs at the lowest priority
at the width of the machine, as `pytest_configure` and the TypeScript runner do; start a plain `cargo nextest run`
with `nice -n 19`, or run `cargo xtask test rust`.

Run every command from the root. `uv run` syncs first: it builds a workspace package again when the environment lacks
it or a file of its `cache-keys` changed (the crate, the engine and its python, the kits), so a change of
`src/furb/engine.py` reaches the suite at the next `uv run` after a build of seconds, and a short command can take
minutes. `uv run --no-sync` or `.venv/bin` builds nothing. Run a python test file as `cargo xtask test python --
<file> -p no:cacheprovider --no-cov`: it syncs the `.venv` of its tree, so the test imports the engine and words of
that tree; another tree's `.venv` imports another engine.

Set each timeout and wait to about twice the expected time, never a round 600 or 900 seconds, and make a step of
minutes print its progress. Search with `git grep`, never `grep -r` or `rg` on the root, which walk `target/` and
`node_modules/` for minutes; for an ignored or untracked file, give `grep -r` a folder such as `src`. Never end a
process by name or pattern (`pkill`, `killall`, `pkill -f`), which matches the owner's windows, other workers and
your own shell: write its pid to `$TMPDIR` or give it a process group, and end that alone.

Faults that come back on this machine:

- When git refuses a push over SSH, push over HTTPS with gh's credential helper and a lease on the full sha of the
  remote branch: `git -c credential.helper= -c credential.helper='!gh auth git-credential' push
  --force-with-lease=<branch>:<sha> https://github.com/<owner>/<repo>.git HEAD:refs/heads/<branch>`, then fetch the
  branch, since a push to a URL moves no tracking ref.
- `gh run view --log-failed` refuses while the run runs: take a job id from `gh run view <run> --json jobs`, then
  `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs`.
- macOS scans each new program at its first start, one program at a time, about a second for each 100 MB. The lane
  `rust` makes about 18 programs of that size: it starts each test program to list its tests as soon as cargo ends it,
  so most of the scans pass while the others build, and each other lane that starts a new program waits in the same
  queue. To turn the scan off for the programs that a terminal starts, turn that terminal on in System Settings, Privacy
  & Security, Developer Tools, then start it again, as [nextest says](https://nexte.st/docs/installation/macos/).
- macOS has no `timeout` and no `flock`, and its `sed` needs `sed -i ''`.
- Every worktree shares one git stash and one set of ref locks. Run no `git stash`: to check the old code, run
  `git diff > $TMPDIR/p.patch`, `git checkout -- <file>`, the check, then `git apply $TMPDIR/p.patch`. A `cannot lock
  ref` met another worker: run it again after a few seconds.

Make a small change, run the checks that it touches, and compare a failure with the base: fix what you broke, and
report what was broken before.

- `uv sync`: install the environment, which builds the crate with its `python` feature into `furb-monty` and the
  command line into `furb-cli`; `--reinstall-package furb-monty --reinstall-package furb-cli` forces it. It,
  `cargo test` and `bun run build` take the dev profile, which optimizes every dependency, the interpreter among
  them, so a word runs as fast as in a release while the workspace crates build quickly; a PyPI wheel takes the
  release. `no-cache` keeps uv from copying each 110 MB wheel into `~/.cache/uv`. A dev build keeps no debug
  information (`Cargo.toml`), which cuts a target to about a third, while a panic still names its file and line; a
  tree keeps the incremental state of its crates (`.cargo/config.toml`), which a CI job does not.
- `cargo xtask tree new <path> <branch> [--base <ref>]`, `tree land <branch>` and `tree close <path> [--into <ref>]
  [--own]`: the life of a worktree. `new` checks out a branch of origin or of this clone, moving a local branch that
  lags origin up to it, or a new branch from `--base` (`origin/main`). It copies on write the build folders of the
  tree whose build stands nearest the new commit (the cargo `target`, bun's `node_modules`, the TypeScript build and
  test configs), each folder in one call on macOS, following a `target` link to its folder: each tree builds in its
  own target, since in a shared one each tree rebuilt the others' crates. It then runs `bun install --offline`, `bun
  run build` and `uv sync --locked` on the warm target, so the hooks import their own tree, and sets
  `core.hooksPath` to `script/hooks` when unset. Copy on write needs APFS, Btrfs or XFS; elsewhere the tree builds
  from nothing. `land` rebases the head on a branch of the clone and moves it by a compare and swap of the ref, so two
  trees that land at once lose no commit. `close` removes a tree with its build and local branch only when it holds
  no change, each commit stands on `--into` or a remote, and, unless `--own` closes the caller's tree, no process
  stands in it and git did nothing there for two hours. The checkout at the root can lag `origin/main`: work in a
  worktree.
- `cargo xtask memwatch [--once]`: the one guard of memory, beside the work, which never waits on memory. While memory
  is tight (macOS pressure warn or critical, Linux under 20% available), it ends the largest test process (cargo test
  binary, pytest, bun test) only when the work can be the cause: that process holds `FURB_WATCH_MIN` KB (4 GB), or the
  work holds `FURB_WATCH_LANE` KB (8 GB). The work is each test process and each process of the user whose command names
  a tree of the clone, less a daemon of furb. It prints the pid, size and command that it ends, says when the work is
  not the cause, and ends no other process. The desk of the conductor starts it, and `--once` looks one time.
- `uv run pytest -q`: the suite on both engines, with the coverage of `furb` and `furb_monty`, which must be whole.
  `uv run pytest -q tests/test_hygiene.py`: the hygiene laws, after a change of the engine, a contract or a suite.
  `addopts` holds `-n auto`, so run one process with `-n0`, not
  `-p no:xdist`.
- `cargo xtask tokens [--doctrine|--engine|--stdin]`: the cost of the minified engine and of `DOCTRINE.md` against
  their walls, from the code of law 5, in seconds and with no build: it counts the newest minified engine of the
  installed `furb_monty` or a `system.py` in `target`, else names `cargo check`. `--stdin` checks a draft of the
  doctrine. Each exits 1 over its wall.
- `uv run ruff format src tests script crates/xtask/python .agents/skills`, then `uv run ruff check` on the same
  paths: two spaces, 120 columns. `.furb` stays outside the formatter, even for a path you give it: ruff lints it
  only for an unbound name, the family B and the family PLE. A word imports each engine name it uses from
  `furb.engine`, which the crate leaves out of the word; a name of an earlier word of `.furb/config.json` stands in
  `builtins` of `[tool.ruff]`, which `.furb/skills/test_words.py` holds to a definition. Run a project kit's tests
  alone with `cargo xtask test python -- <folder> -p no:cacheprovider --no-cov`, since 100% coverage applies only to
  the whole suite.
- `cargo xtask comment-width [--base <ref>] [files]`: fail on a comment line of a `.rs` file that the change adds
  past 100 characters, which rustfmt does not wrap. Wrap the old lines of a file when you change it.
- `cargo xtask targets`: clippy of the workspace on Linux and Windows, tests and window included, all but the N-API
  addon on Windows, so a `cfg` of those systems fails here first. zig compiles the C of the dependencies; it needs
  `rustup target add x86_64-unknown-linux-gnu x86_64-pc-windows-gnu`. Its first run in a tree takes a minute or more,
  later ones seconds. The watch of a branch runs it at each head.
- `uv run ty check --error-on-warning`: the type check, with the tests against `engine.pyi`, and the words of
  `.furb/skills` less their tests.
- `cargo fmt --all --check`, `cargo clippy --workspace --all-targets -- -D warnings` and `cargo nextest run
  --workspace`: the gates of the crate. nextest runs each test in its own process (`.config/nextest.toml`), so a test
  that leans on another fails alone, and one past 60 s fails. A package's tests stand in its `tests/suite`, one
  binary, through its public API: `tests/suite/engine.rs` drives the real engine on Rust ears, and
  `crates/cli/tests/suite/furb.rs` runs `furb` on a claude command line that answers from a script. A test that no
  door reaches stands beside its module, as `src/engine.test.rs`, whose module doc says why.
- `cargo run -p furb-cli -- <words>` or `uv run furb <words>`: the command line, as `furb --help` says.
- `git commit` checks only the form of its files, in about 2 seconds: `script/hooks/pre-commit` (on with `git config
  core.hooksPath script/hooks`) runs the hooks that read the staged files alone and end at once (file checks, Python
  format and lint, Rust comment width, crate packs, workflows, corpus, stray `*.rej`, `*.orig` or `*-E` files),
  skips the rest, prints only what fails, and refuses no commit. `script/hooks/commit-msg` prints what in the title
  breaks `crates/xtask/python/title.py`, which CI checks on the PR. A merge commit runs the hooks only on each file
  that differs from every parent.
- `git push` runs no check: `script/hooks/pre-push` only refuses a push that moves or deletes a remote `main`, which
  changes only by `gh pr merge`. Push as its own command after the commit.
- `sh script/hooks/pre-commit run --all-files`: every check that needs no build, in seconds to a minute: the commit
  hooks, the type check, the uv lock, Rust format, links, paths, unused names, the features of furb in the programs,
  and the workflows. It exits 1 and prints `Failed` beside each failing hook. It takes the pre-commit of the
  checkout's `.venv`, else the main checkout's, else PATH; in a new worktree, `uv run --no-sync pre-commit` runs an
  old system pre-commit that cannot read the config. The type check syncs, so after a change of the crate or engine
  it builds the wheels again. The links hook reads git alone, for a README or a manifest; `paths` runs on any files.
- Each unix run of nextest and the TypeScript tests take the cache `/tmp/furb-cache-<first 8 hex of the sha256 of the
  root>` (`.config/nextest.toml`), so no test writes the machine's cache.
- `cargo xtask smoke [--to <actor>]`: one real life through `furb prompt` on the default actor or on `--to`, as
  `local:qwen3` on `FURB_LOCAL_URL`, then a second life that its record answers; one answer, under a grant of a
  dollar.
- `cargo xtask play [--to <actor>]`: one real life that uses every part of the runtime, a word that holds it to what
  it did, and a second life with one more prompt; a few dollars at most.
- `cargo xtask compaction <record> <chain> [--dry]`: the bench of compaction on a copy of a record: the share of the
  window that the chain read before and after the cut. It asks the model of the chain for its choice, also with `--dry`,
  which skips only the answer after the cut.
- `cargo xtask deepswe`: the DeepSWE rig (`--help`, and the module doc `crates/xtask/src/deepswe.rs`). `run --kills
  <n>` kills the life at random points and opens it again; `baseline <task>` puts the task to the claude command
  line; `turns <task>` inspects the record of a run with no model.
- `furb audit <record> <sha256> [--report <path>]`: check the sha256 of a record, replay it with no model and no
  network, and check that each act, word and answer hashes as recorded and that each request of a model renders again
  (`docs/audit.md`).
- `cargo xtask opens <furb> <out.tsv> [before.tsv] [--list FILE] [--bound SECONDS]`: open a copy of each record of
  `tests/corpus` and `tests/replay`, or of `--list`, with `furb turns` of that build, with no model and no network, one
  at a time, a line each; given an earlier table, fail when a record that opened then no longer opens.
- `cargo xtask inert <record>`: fail when a replay of a copy puts an act to the World that the record answers, or an
  ear says it started one. The corpus test proves the same on each record of `tests/corpus`.
- `cargo xtask bench-loop make|furb|furb-own|furb-batch|claude|score <dir>`: the bench of a loop (its help): support
  tickets with known labels from a seed, triaged on one local server by a furb word with one prompt per ticket, a furb
  life that writes its own words, a word with one prompt per batch, and the claude command line, each scored on the
  server totals and the share of right labels. It asks a model and spends what the server serves.
- `cargo xtask catalog`: make `src/world/provider/catalog.json` again from models.dev and pi-ai. A life updates its
  cached copy once a day, and the newer of cache and snapshot holds per provider. `furb catalog [--update]` shows the
  sources and updates at once; a failed source leaves the last valid copy.
- `cargo xtask clean-caches [--scratch DIR] [--uv DIR]`: remove each scratch directory that holds only its mark file
  and that no life holds, and, by `uv cache prune`, each unused wheel and editable build of uv.
- `cargo xtask watch --tree DIR --table FILE --inbox FILE [--branch B] [--every MIN] [--owners FILE] [--pid FILE]`:
  check a branch's head whole each time it moves, at most once per interval, in a detached worktree: the commit hooks on
  the files changed since the last checked head, each suite, `cargo xtask pack` (which fails on a file that a published
  crate's build reads and its pack leaves out), clippy and biome, then `cargo xtask targets`, one part at a time while
  the load is under the core count, at the lowest priority. A green writes a line in the table, a red an inbox entry
  with each failure, its owner and the commits since the last green, or since the head checked before when none was
  green. It blocks nothing and wakes on the write of the ref.
- `cargo xtask links [--fix]`: fail on a relative link in a README that a package carries, which PyPI, npm and
  crates.io cannot read; `--fix` makes it absolute at `main`. The hooks run it.
- `cargo xtask pins [--fetch]`: fail on each file of the copy of a kit in `.agents/skills` that is not as
  `.agents/skills/pins.toml` names it, with no network. That file names the repository of the kit, its commit and the
  sha256 of each file. `--fetch` takes each kit at its commit, as `git archive` gives it, writes it over each change of
  its copy, and writes the sums, so to move a pin, change its commit and fetch. The hooks run the check.
- `cargo xtask contract [--base TAG] [--since REF] [--title TITLE] [--wording]`: compare `src/furb/engine.pyi` and each
  official kit's interface with the last tag, and name each break, changed sentence and minor. It fails on a break
  unless the title holds `!`, and on a changed sentence unless the title holds `!` or `--wording` says the PR has the
  label wording; a change already at `--since` fails nothing. `.github/workflows/contract.yml` runs
  `crates/xtask/python/contract.py` on each PR.
- `cargo xtask paths`: fail on a path that a file of `script/`, `crates/xtask/src/`, `crates/xtask/python/` or
  `.github/workflows/` names and that is neither in git nor made by a build, with its file and line. The hooks run it.
- `cargo xtask unused [--tests]`: fail on an exported TypeScript name or public crate item that only tests name. A name
  that a source reads, the TypeScript README names or a host language calls through the door is used. `--tests` lists
  the helpers that only tests reach past their file's door, which the check does not hold yet.
- `actionlint`: check each workflow in a second: syntax, duplicate keys, conflict markers, empty jobs or steps, bad
  `needs`, expressions, and each step's shell through `shellcheck`. The hooks run it on staged workflows.
- `bun install && bun run build`: install the TypeScript workspace and build the N-API package. A change of the N-API
  types runs `bun run build` before its commit, since CI fails when `crates/typescript/index.d.cts` differs from the
  build and no hook runs bun.
- `bun run check`, `bun run lint` and `bun run test`: the TypeScript type check, lint and tests.
  `crates/typescript/script/test.ts` deals the tests into processes of one test at a time with a 30 s limit, as many at
  once as cores, or as `FURB_TEST_JOBS` when it names fewer; a word after `bun run test` filters files by path or
  `typescript/<file>`, and a filter that matches nothing fails. A plain `bun test <file>` keeps `claude` on PATH and
  fails where a test names a model. `FURB_TEST_OUTPUT=1` shows all output. The tests read the built package, so a stale
  build fails them; the runner warns, and `bun run build` fixes it. They read the configs of `.furb/tests` and the
  root's cache folder, not the machine's; since the native part reads the environment the process started with, each
  test that writes a config takes its own config directory, and the preload fails a test that changes the machine's
  config directory. As root, the test of an unreadable folder fails. A bun script in `$TMPDIR` cannot import `furb`:
  write a quick check in the worktree.
- `cargo test -p furb-host --test suite memory::bench -- --ignored`: the memory bench: a scripted life grows to the
  sizes of `LARGE` in `crates/host/tests/suite/memory.rs`, printing its heap, footprint and what an attaching window
  reads, and fails when the log keeps each part of each reply or each state of each act, or over
  `memory_heap_mib` of `crates/xtask/budgets.toml`. Minutes, about 2 GB at peak. The suite runs it at `SMALL`, with a
  slow window on a life of 10k facts, in seconds.
- `cargo xtask job-budgets [--runs <n>]`: set each gate job's time budget in `.github/budgets.json` from its last
  green runs on `main`.
- `cargo xtask prove-crate [folder]`: pack the monty crates at the fork revision of `Cargo.toml`, and `furb` and
  `furb-cli` on them, as crates.io patches; add `furb` to a new crate that takes every other crate from crates.io with
  no lock, run the example chains, and install `furb-cli`, as crates.io will give them once monty stands there. A
  crate that breaks a fresh resolve takes an `=` pin. About 5 minutes; its folder keeps the build.
- `sh script/prove-npm.sh <packs>`: install the packs of `@uael/furb` and `@uael/furb-<system>` in a new folder and
  run the example chains with node.

Every PR and push to `main` runs `.github/workflows/gates.yml`: the hooks, the crate gates and the type check. The
suite runs on Linux, macOS and Windows, as do the crate and TypeScript gates; a PR or push runs the macOS and Windows
jobs only when a changed path can behave otherwise there (`cargo xtask scope`), and a manual or nightly run runs every
job.

A release is one version of every package: `@uael/furb` on npm (`npm install furb@npm:@uael/furb`, with
`@uael/furb-<system>` per system), and `furb`, `furb-monty` and `furb-cli` on PyPI. `release-please-config.json`
names each file that holds the version. `.github/workflows/release.yml` keeps the next release's PR open on `main`
with `CHANGELOG.md`, and its job `daily` merges it each day once its gates and `main`'s passed; the merge tags the
release, and `.github/workflows/publish.yml` publishes from the tag after proving each package from its artifacts in a
clean environment. Below 1.0.0 a fix or feat raises the patch and a breaking change the minor
(`bump-patch-for-minor-pre-major`, `bump-minor-pre-major`). Only the owner raises the major, with
`gh workflow run release.yml -f version=1.0.0`; from then a feat raises the minor and a break the major. crates.io
holds only the empty crates `furb` and `furb-cli` 0.0.0, which keep the names: it takes no crate on git, and `furb`
stands on the monty fork by git, so the crates.io job publishes nothing and says why.
