# Develop furb

The suite runs on both engines, but for the tests that `MONTY_SKIPS` in `tests/conftest.py` names: these boot on a
Kernel of this interpreter, and the engine of monty holds its own. The suite of each kit,
`.agents/skills/<name>/test/`, runs on both engines too, and its conftest, `.agents/skills/conftest.py`, hands it the
hooks of the harness and the helpers that only the suites of the kits need. `tests/outside/test_monty.py` proves
what the door carries that no sentence of the contract says.

`cargo xtask deepswe --help` says how to run the DeepSWE rig.

## The suite

The suite drives the engine through its public API alone, end to end, from the module the operator gives.

- `tests/conftest.py` is the harness. `Sand` is a World in memory: files by path, scripted words by chain id, the calls
  it performed, the entries it kept, and what it fed its commands. It stands on `STANDS`, and a World of one test
  overrides its `hear` for the facts it does otherwise. `Dead` refuses every question but the standing, and `Where`
  asks the chain where it stands at every path. `Py` is the Kernel of `furb.kernel` on the engine of this
  interpreter. `life` boots a life on them, `born` boots a life on the World of the suite, which holds one file,
  with the words its models answer the root with, `settle` gives the loop room, `plain` sends a record through the
  wire and back, `said` reads the facts, and `paragraphs` and `heads` read the turns, which are python.
- One test file per definition of the contract: `test_<name>.py` for a function, a global or a type alias,
  `test_<class>_<method>.py` for a method, in lower case, with dunder underscores stripped. A capitalized definition
  whose lower-case name is another definition's, `Bash` beside `bash`, has `test_<name>_shape.py`.
- One test per sentence. The docstring of a test is exactly one sentence of the contract, and nothing else.
- A test arranges the World, acts through `engine.<verb>(...)` with `from furb import engine`, and asserts exact
  values: names, entries of `sand.record`, results through `engine.peek`, turns through `engine.turns(on=root)`,
  and the calls of the doubles. It reads a fact by position, as the contract declares it, and never weakens an
  assertion to pass: a sentence the engine fails stays red until the engine, or the sentence, is right.
- A test of speed compares two times that it measures in one run, and takes the least of several runs of each, or
  better counts the work that the code does, which no load changes. A bound in seconds fails on a machine under load.
  A test of a process that a timeout ends gives it a limit that a loaded machine cannot cross.
- A helper that only one file needs lives in that file. A helper that several files need lives in
  `tests/conftest.py`, and one that only the suites of the kits need lives in `.agents/skills/conftest.py`.
  A test folder of a kit takes no `conftest.py`: it shadows the module `conftest` that `.agents/skills/conftest.py`
  imports by name, and breaks the main suite. `test_words.py` fails on it. Put its fixtures in
  `.furb/skills/conftest.py`.
- `tests/outside/` holds the tests of the World, the Kernel, the door, the switch of the package that
  `FURB_ENGINE` sets, and the harness. These tests stand outside the hygiene laws.

## The hygiene laws

`tests/test_hygiene.py` holds each contract and its suite to these laws, and it must stay green. The contracts are
`engine.pyi`, whose suite is `tests/`, the contract of each official kit, `.agents/skills/<name>/<name>.pyi`, and
the contract of each kit of the project, `.furb/skills/<name>/<name>.pyi`, each with the folder `test`
beside it as its suite.

1. Every sentence of a definition has exactly one test, in the file of that definition, whose docstring is that
   sentence. A constructor and a property are no definitions of their own: their sentences are the class's.
2. Every test carries a sentence of the contract.
3. Every definition has a file of its own and at least one sentence. Two definitions never share a file.
4. The module docstring of each contract is empty.
5. `engine.py`, minified with its program kept as it is, costs fewer tokens of `o200k_base`, the tokenizer of OpenAI,
   than `BUDGET` of `crates/xtask/python/tokens.py`, and the doctrine of furb, `DOCTRINE.md`, costs at most 1000. The test counts with `o200k_base`
   because it is local and the same on each machine: the tokenizer of Claude is not public, and only the network
   counts with it. The wall is a proxy for the cost to Claude, which reads about 1.5 tokens for each token of
   `o200k_base` in the engine.
6. The system prompt parses to the same program as `engine.py` on disk.
7. No name in `engine.py` is bound again beneath a scope that already binds it: a parameter, a local, a loop
   target or an import never takes the spelling of a name of an enclosing function or of the module. Every word
   keeps one meaning.
8. The word of an official kit parses to the program of its file less the imports of furb.
9. The word of an official kit binds no name of the engine, and, read after the engine as one module, binds
   no name again beneath a scope that already binds it.

## Commands

`cargo xtask` lists each task of a developer, and runs it from any folder of the tree: `check` runs the checks that the
changed files reach, `test <suite>` runs a suite, and `test` alone runs every suite at once, each into
`target/xtask/<suite>.log`, in about a minute; `frames` the frames of the window, `search <words>` finds a task or an
option, and each script of `crates/xtask/python/` and of `script/` that runs on its own is a task of its name, whose help is
its docstring. The commands below are the ones it routes to. Three agents share one machine with its owner, so each task runs at the
lowest priority, which each build and each runner of tests that it starts inherits, at the width of the machine; the
suite of Python (`pytest_configure` of `tests/conftest.py`) and the runner of the TypeScript tests lower their own
priority the same way. A plain `cargo nextest run` keeps the priority of its shell: start it with `nice -n 19`, or run
it as `cargo xtask test rust`.

Run every command from the root of the repository. Before it runs a command, `uv run` syncs the environment. The
sync builds a package of the workspace again when the environment does not hold it, as in a new checkout, or when a
file that its build reads changed, which the `cache-keys` of its `pyproject.toml` name: the crate, the engine and the
python that the crate carries, and the kits. So a change of `src/furb/engine.py` reaches the suite at the next
`uv run`, after a build of a few seconds, and a short command can take minutes. To run with no sync, which builds
nothing, use `uv run --no-sync`, or run the tools in `.venv/bin`.
Run a test file of python as `cargo xtask test python -- <file> -p no:cacheprovider --no-cov`: it syncs the `.venv` of
its tree first, which builds only after a change that the `cache-keys` name, so the test imports the engine and the
words of that tree. The `.venv` of another tree imports another engine, and a test that compares the engine with a word
fails there for that reason alone.

Set the timeout of each command, and the bound of each wait, to about twice the time that the step should take, never a
round 600 or 900 seconds in case: a ceiling that is too large hides a hang for as long. Make a step that can take
minutes print its progress, so that a hang shows at once.

Search the code with `git grep`, which reads the tracked files alone, and never with `grep -r` or `rg` on the root. A
worktree holds `target/` and `node_modules/`, and a walk of them takes minutes and ends at the timeout. To search an
ignored or an untracked file, give `grep -r` the path of a folder, as `src` or `docs`.

Never end a process by its name or by a pattern of its command line: not `pkill`, not `killall`, not `pkill -f`. A
pattern matches the windows of the owner, the processes of other workers and your own shell, whose command line holds
the pattern. Start a process that you may need to end with its pid written to `$TMPDIR`, or in a process group of its
own, and end that pid or that group alone.

The faults below come back on this machine:

- When git refuses a push over SSH, push over HTTPS with the credential helper of gh and a lease on the full sha of the
  remote branch: `git -c credential.helper= -c credential.helper='!gh auth git-credential' push
  --force-with-lease=<branch>:<sha> https://github.com/<owner>/<repo>.git HEAD:refs/heads/<branch>`. A push to a URL
  moves no tracking ref, so fetch the branch after it.
- `gh run view --log-failed` refuses while the run still runs. Take the id of a job from `gh run view <run> --json
  jobs`, then read `gh api repos/<owner>/<repo>/actions/jobs/<id>/logs`.
- macOS has no `timeout` and no `flock`, and its `sed` needs `sed -i ''` to edit in place.
- Every worktree of the clone shares one git stash and one set of ref locks. Run no `git stash`, since a pop can take
  the entry of another branch: to run a check on the old code, save your change with `git diff > $TMPDIR/p.patch`, run
  `git checkout -- <file>`, run the check, then `git apply $TMPDIR/p.patch`. A git command that fails with `cannot lock
  ref` met another worker: run it again after a few seconds.

Make a small change, run the checks that it touches, and compare a check that fails with the base before the change:
fix what your change broke, and report what was broken before.

- `uv sync`: install the environment, which builds the crate with its `python` feature into the package `furb-monty`,
  and the command line into the package `furb-cli`, and builds them again after a change that their `cache-keys` name.
  `uv sync --reinstall-package furb-monty --reinstall-package furb-cli` builds them again in any case. This build,
  `cargo test` and `bun run build` take the dev profile, which optimizes every dependency, the interpreter among them,
  so a word runs as fast as in a release while the crates of the workspace build quickly. A wheel for PyPI takes the
  release. The project sets `no-cache` for uv, so a sync that builds them keeps no copy of the wheel in `~/.cache/uv`,
  where each copy took 110 MB and uv never removed it. A build for development keeps no debug information
  (`Cargo.toml`), which holds a target to about a third of its bytes and keeps no object file beside each test
  program; a panic still names its file and line. A tree keeps the incremental state of its crates
  (`.cargo/config.toml`), which a job of CI does not keep.
- `cargo xtask tree new <path> <branch> [--base <ref>]`, `cargo xtask tree land <branch>` and `cargo xtask tree close
  <path> [--into <ref>] [--own]`: the life of a worktree. `new` checks out a branch that stands on origin or in this
  clone, and moves a local branch that lags behind origin up to it; a new branch starts from `--base`, `origin/main` by
  default. It copies on write the build directories of the tree of the clone whose build stands nearest to the new
  commit: the `target` of cargo, the `node_modules` of bun, the build of the TypeScript package and the configs of its
  tests, each folder in one call on macOS. Each tree builds in a target of its own: cargo gives a crate of the
  workspace the same name in each tree, so in a target that trees share, a build of one tree made each other tree
  build its crates again. A source whose `target` is a link gives a copy of the folder that the link names. Then it
  runs `bun install --offline` and `bun run build`, and makes the `.venv` of the tree with `uv sync --locked` on the
  warm target, so the python of its hooks imports its own tree. It sets `core.hooksPath` of the clone to
  `script/hooks` when no value stands, so that the hooks of each worktree print only what fails. Copy on write needs
  APFS, Btrfs or XFS; on another file system it makes a plain worktree, which builds from nothing. `land` rebases the
  head of this tree on a branch of the clone and moves that branch to it by a compare and swap of the ref, so two
  trees that land at once lose no commit. `close` removes a tree with its build, then its local branch, only when it
  holds no change and each of its commits stands on `--into` or on a remote, and, unless the caller closes its own
  tree with `--own`, when no process stands in it and git did nothing in it for two hours. The
  checkout at the root can stand behind `origin/main`, so read and change code in a worktree.
- `cargo xtask memwatch [--once]`: the one guard of memory, a watcher that runs beside the work. No step of the work waits on memory: a hook, a build, a test run and a capture start at once. While the memory is tight (on macOS the pressure level of the kernel is warn or critical, on Linux less than 20% of the memory is available), the watcher ends the largest test process (a test binary of cargo, pytest, bun test) only when the work can be the cause: that process holds `FURB_WATCH_MIN` KB (4 GB), or the work holds `FURB_WATCH_LANE` KB (8 GB). The work is each test process, and each process of the user whose command names a tree of the clone, as `git worktree list` gives the trees, less a daemon of furb, whose memory no end of a test process frees. The watcher prints the pid, the size and the command of the process that it ends, and says so when the work is not the cause. It ends no other process: not a daemon of furb, not a window, not a process of the owner. The desk of the conductor starts it, and `cargo xtask memwatch --once` looks one time.
- `uv run pytest -q`: the suite on both engines, with the coverage of `furb` and of `furb_monty`, which must be
  whole.
- `uv run pytest -q tests/test_hygiene.py`: the hygiene laws alone.
  `addopts` in `pyproject.toml` holds `-n auto`, so `-p no:xdist` fails with an unrecognized argument. Run the
  suite in one process with `-n0`, as `uv run pytest -q -n0 <path>`.
- `cargo xtask tokens`: the cost of the minified engine and of `DOCTRINE.md` in tokens of `o200k_base`,
  against their walls, from the code of law 5 and in seconds. It builds nothing: it counts the newest minified engine
  that is the program of `engine.py`, from the installed `furb_monty` or a `system.py` in `target`, and when none is, it
  names `cargo check` to make one. `--doctrine` or `--engine` prints that one count alone, and `--stdin` counts a draft
  of the doctrine from stdin, so `cargo xtask tokens --stdin < draft.md` checks it against the wall with no
  write. Each exits 1 over its wall.
- `uv run ruff format src tests script crates/xtask/python .agents/skills` then `uv run ruff check src tests script crates/xtask/python
  .agents/skills`: format
  and lint. Two spaces of indentation, 120 columns.
- `.furb` is outside the formatter, even for a path that you give it: its words keep the form of the engine. Ruff
  lints it for what breaks a word, which is a name that nothing binds, a bug of the family B and an error of the family
  PLE, and for no style. A word imports each name of the engine that it uses from `furb.engine`, which the crate leaves
  out of the word. A name of a word before it in `.furb/config.json` is in `builtins` of `[tool.ruff]`, which
  `.furb/skills/test_words.py` holds to a definition. Run the tests of a kit of the project alone with
  `cargo xtask test python -- <folder> -p no:cacheprovider --no-cov`, since the coverage of 100 applies to the whole
  suite only.
- `cargo xtask comment-width [--base <ref>] [files]`: fail on a comment line of a `.rs` file that the change adds
  past 100 characters, which rustfmt does not wrap. The lines that main holds are no debt of a change: wrap them when
  you change their file.
- `cargo xtask targets`: clippy of the workspace on Linux and on Windows, which a Mac does not build, so code under a
  `cfg` of those systems fails here and not first in the gates. It lints what the clippy of the gates lints, the tests
  and the window among them, but the addon of N-API on Windows, whose build needs the library of node there. zig
  compiles the C of the dependencies; it needs the targets `rustup target add x86_64-unknown-linux-gnu
  x86_64-pc-windows-gnu`. Its first run in a tree takes about a
  minute or more, and a run after a change takes seconds. The watch of a branch runs it at each new head.
- `uv run ty check --error-on-warning`: the type check. The tests are checked against `engine.pyi`, and the words of
  `.furb/skills` too, less their tests.
- `cargo fmt --all --check`, `cargo clippy --workspace --all-targets -- -D warnings` and `cargo nextest run
  --workspace`: the gates of the crate and of the command line. cargo-nextest runs each test in a process of its own,
  as `.config/nextest.toml` sets it, so a test that leans on what another left in its process fails alone, and one past
  60 s ends and fails. The tests of a package stand in its `tests/suite`, one binary, and reach it through its public
  API as a host does: `tests/suite/engine.rs` drives the real engine on ears in rust, and `crates/cli/tests/suite/furb.rs`
  runs `furb` as a process, on a claude command line that answers from a script. A test that no door reaches stands
  beside its module, as `src/engine.test.rs`, and its module doc says why.
- `cargo run -p furb-cli -- <words>`, or `uv run furb <words>`: the command line, as `furb --help` says.
- `git commit` verifies only the form of its files, and ends in about 2 seconds. Its hook, `script/hooks/pre-commit`,
  which `git config core.hooksPath script/hooks` turns on, runs only the hooks that read the staged files alone and end
  at once: the checks of the files, the format and the lint of Python, the width of the comments of Rust, the packs of
  the crates, the workflows, the corpus and the stray files. It names each other hook of the stage `pre-commit` in `SKIP`, and it prints only what fails. So no
  commit runs a test, a type check, a format of Rust or a check that reads the whole repository: run the one or two
  tests of your change while you work, as the skill `testing` says, and the two commands below run the rest outside the
  commit, on a period. No hook refuses a commit: each prints what to address, and the commit goes on. The hook
  `script/hooks/commit-msg` prints what in the title breaks the rules of `crates/xtask/python/title.py`, which CI
  checks on the pull request, so that the title is fixed before the push. A merge commit,
  which `git merge` makes or `git commit` ends after a conflict, runs the hooks of a commit only on each file whose
  content differs from its version in every parent: a file that it takes whole from one parent passed the hooks of that
  parent, and the gates check the whole tree. The hook `stray` names a `*.rej`, `*.orig` or `*-E` file.
- `git push` runs no hook of pre-commit and checks no commit. Its hook, `script/hooks/pre-push`, only refuses each push
  that moves or deletes `main` of a remote: `main` changes only through the merge of a pull request, `gh pr merge`,
  which runs no hook here. Run the push as its own command after the commit, so that its result stands in the tail of
  that command.
- `sh script/hooks/pre-commit run --all-files`: every check that needs no build, in one command, which takes seconds to
  a minute. It runs each hook of the stage `pre-commit` on every file, as the job of the hooks in the gates does: the
  hooks of a commit, and the type check, the lock of uv, the format of Rust, the links, the paths, the unused names, the
  features of furb in the programs and the workflows. It exits with 1 when a hook fails, and prints `Failed` beside the name of that hook, with its output.
  It takes the same pre-commit as the commit hook: the `.venv` of the checkout, else the `.venv` of the main checkout,
  else the `pre-commit` of PATH. In a new worktree, `uv run --no-sync pre-commit` makes an empty `.venv` and runs the
  old `pre-commit` of the system, which cannot read the config, so do not use it there. The type check runs through
  `uv run`, which syncs first: after a change of the crate or of the engine, it builds the wheels again unless a sync
  made them. The hook of the links runs only for a README or a manifest, and reads git alone. The hook `paths` runs
  whatever the files, since a move of a file leaves its old path in a script that the change does not touch.
- `sh script/hooks/pre-commit run --all-files --hook-stage manual`: every gate of this machine in one command, which
  takes minutes. The stage `manual` runs every hook of `.pre-commit-config.yaml`: those of the command above, and the
  four that stand at that stage alone, `pytest`, `clippy`, `cargo-test` and `biome`, which are the suite, the clippy
  and the tests of the crate and the lint of TypeScript. The gates run each of the four in a job of its own. It exits
  with 1 when a hook fails, and names that hook as the command above does. Name `--files <files>` in place of
  `--all-files` in each of the two commands to run some files: the hooks `pytest` and `cargo-test` then run the tests
  that those files reach, as `script/hooks/reach.py` says. Each run of `cargo nextest` on unix takes the cache of the
  tests of its tree, `/tmp/furb-cache-<the first 8 hex digits of the sha256 of the root>`, which the tests of
  TypeScript take too, as `.config/nextest.toml` says, so no Rust test writes the cache of the machine. The hook
  `cargo-test` fails when a run leaves a scratch directory there: a test whose life makes its scratch directory lets
  the life end before its own end. It runs only when a file that the crate or its tests read is among the files of
  the run.
- `cargo xtask smoke [--to <actor>]`: one real life through `furb prompt`, on the default actor of furb or on the actor
  that `--to` names, as `--to local:qwen3` on the local server that `FURB_LOCAL_URL` names, then a second life that
  its record answers. It is no test of the suite and spends one answer, under a grant of a dollar.
- `cargo xtask play [--to <actor>]`: one real life that uses every part of the runtime, a word on its record that
  holds it to what it did, and a second life that takes one prompt more. It spends a few dollars at most.
- `cargo xtask compaction <record> <chain> [--dry]`: the bench of compaction. On a copy of a record, a life plays the
  skill compaction and condenses the chain, and the task prints the share of the window that the chain read before
  the cut and after it. It asks the model of the chain for its choice, and for one answer after the cut unless `--dry`.
- `cargo xtask deepswe`: the DeepSWE rig, whose `--help` says its verbs and its one law, and whose module doc,
  `crates/xtask/src/deepswe.rs`, says where each thing stands. `run --kills <n>` is the bench of a crash: it kills the life
  at random points and opens it again on its record. `baseline <task>` puts the task to the claude command line, the
  baseline of a bench. A later life on the record of a run is `turns <task>`, a life that only inspects its record:
  it asks no model, and its ears that do work are silent.
- `furb audit <record> <sha256> [--report <path>]`: the audit of a record. It checks the sha256 of the record, replays
  it in a life that only inspects it, with no model and no network, and checks that each act, each word and each
  answer hashes as the record says. It is a command of furb, so an outsider runs it on `pip install furb`, as
  `docs/audit.md` says.
- `cargo xtask opens <furb> <out.tsv> [before.tsv] [--list FILE] [--bound SECONDS]`: open a copy of each record of `tests/corpus` and `tests/replay`,
  or of each path of the file that `--list` names, with `furb turns` of the given build, with no model and no
  network, one record at a time, and write one line for each to `out.tsv`. Given the table of a run before, it fails
  when a record that opened then opens no more.
- `cargo xtask inert <record>`: the proof that a replay is inert. It replays a copy of the record in a life that only
  inspects it, and fails when the life puts an act on to the World that the record answers, or an ear of the World
  says that it started one. The test of the corpus proves the same on each record of `tests/corpus`.
- `cargo xtask bench-loop make|furb|furb-own|furb-batch|claude|score <dir>`: the bench of a loop, which its
  help says how to run. It makes support tickets from a seed with a known label each, triages them on the same
  local server with a word of furb that asks one prompt per ticket, with a life of furb whose model writes its own
  words, with a word of furb that asks one prompt per batch, and with the claude command line, and scores each arm on
  the totals of the server and the share of right labels. It asks a model and spends what the server serves.
- `cargo xtask catalog`: make the snapshot of the catalog, `src/world/provider/catalog.json`, again from
  models.dev and from the data of pi-ai. A life updates its own copy of models.dev and of the providers of
  pi-ai in the cache of furb once a day, and the newer of the cache and the snapshot holds for each provider.
  `furb catalog [--update]` shows where the models came from and updates them at once; a source that fails leaves the
  last valid copy, and a life that stands again reads the caches again.
- `cargo xtask clean-caches [--scratch DIR] [--uv DIR]`: remove what earlier runs left in the caches of the machine,
  and nothing else: each scratch directory of a record that holds only its mark file and that no life holds, and, by
  `uv cache prune`, each copy of a wheel and each editable build of uv that no entry uses.
- `cargo xtask watch --tree DIR --table FILE --inbox FILE [--branch B] [--every MIN] [--owners FILE] [--pid FILE]`:
  check the head of a branch whole each time it moves, at most once in each interval, in a worktree of its own that it
  detaches at that head. It runs the hooks of a commit on the files that changed since the head that it checked
  before, then each suite, then `cargo xtask pack`, which fails on a file that the build of a published crate reads
  and its pack leaves out, then clippy and biome, then `cargo xtask targets`, one part after the other. A part starts
  only while the load of the machine is under its count of cores, which it reads each minute while it waits, and runs
  at the lowest priority, as each task does. A green writes one line in the table; a red writes one entry in the
  inbox, with each test or file that failed, its owner from the file of owners, and the commits since the last green,
  or since the head checked before. It blocks nothing, and it wakes on the write of the ref.
- `cargo xtask links [--fix]`: check that each link in a README that a package carries works on the page of the
  package on PyPI, npm or crates.io, which read no relative link. It lists each package and its README from the
  manifests, and fails on a relative link, which `--fix` writes as absolute, at `main` on GitHub. The hooks run it.
- `cargo xtask contract [--base TAG] [--since REF] [--title TITLE] [--wording]`: compare `src/furb/engine.pyi` and the
  interface of each official kit with the last tag, and name each break, each sentence that changes and each minor. It
  fails on a break, and on a sentence that changes, unless the title holds `!`, and unless `--wording` says that the
  pull request holds the label wording for the sentence. A change that stands already at the ref of `--since`, the base of
  the pull request, is known and fails nothing. `.github/workflows/contract.yml` runs its python,
  `crates/xtask/python/contract.py`, on each pull request, with no toolchain of Rust.
- `cargo xtask paths`: check that each path of the repository that a file of `script/`, of `crates/xtask/src/`, of
  `crates/xtask/python/` or of `.github/workflows/` names is a file or a folder that git holds, or a file that a build makes and git ignores. It
  names the file, the line and the path of each one that stands no more, and it reads git alone. The hooks run it.
- `cargo xtask unused [--tests]`: list each exported name of the TypeScript side and each public item of the
  crates that no file but a test names, its own file included. It fails on a name, and the hooks run it. A name that a
  source reads, that the README of the TypeScript package names, or that a host language calls through the door is
  used. `--tests` lists the helpers that only a test reaches past the public door of their file, which the check does
  not hold yet.
- `actionlint`: check each workflow of `.github/workflows/`, in a second, with no build: its syntax, a key that a
  mapping holds twice, a marker of a conflict, a job or a step with no body, a `needs` that names no job, the
  expressions, and the shell of each step through the `shellcheck` of the machine. The hooks run it on each workflow
  that a commit stages, and `--all-files` on each one.
- `bun install && bun run build`: install the TypeScript workspace, and build the N-API package.
- `bun run check`, `bun run lint` and `bun run test`: the type check, the lint and the tests of the TypeScript side.
  `crates/typescript/script/test.ts` deals the tests into runs, each a process that runs one test at a time with a limit of thirty
  seconds, and runs as many at once as the machine has cores, or as `FURB_TEST_JOBS` names when it names fewer. A
  word after `bun run test` filters the files by their path or by `typescript/file`, as `typescript/engine`, and a filter
  that matches no file fails. Use it, and not a plain
  `bun test <file>`, which keeps `claude` on the PATH and fails where a test names a model, and says so; a bunfig.toml
  in the root and in each package gives a plain run the limit of thirty seconds and the folders of the runner.
  `FURB_TEST_OUTPUT=1` shows all that each run wrote. The tests read the built package, so a build older than its
  sources, as after a switch of branch, fails them as they fail on main: the runner warns before the run and after a
  failure, and `bun run build` makes the build again. The tests read the configs of `.furb/tests` of the root, and
  their cache in `/tmp/furb-cache-<the first 8 hex digits of the sha256 of the root>`, or in the temporary folder on
  Windows, from any folder, not those of the machine. A plain `bun test` gives them those folders in process.env,
  which the native part, reading the environment that the process started with, never sees: so each test that writes
  a config gives it a config directory of its own, and the preload fails a test that changes a file
  of the config directory of the machine, and names the file. As root, the test of a folder that cannot be read fails,
  since root reads every folder.
  A script of bun in `$TMPDIR` cannot import the package `furb`, so write a quick check in the worktree, where
  `node_modules` stands.
- A change of the types of the N-API door runs `bun run build` before its commit: the CI fails when
  `crates/typescript/index.d.cts` is not what the build makes. No hook of pre-commit runs it, since the job of the hooks
  has no bun.
- `cargo test -p furb-host --test suite memory::bench -- --ignored`: the memory of a life, the measure of the bench. A
  scripted life grows to the sizes of `LARGE` in `crates/host/tests/suite/memory.rs`, and the test prints its heap, its
  footprint and what a window that attaches reads at each size. It fails when the log keeps each part of each reply or
  each state of each act, and over its budget, `memory_heap_mib` of `crates/xtask/budgets.toml`. It takes a few minutes
  and holds about 2 GB at its peak. The suite runs the same test at the sizes of `SMALL`, with no argument, and a slow
  window on a life of 10k facts, in seconds.
- `cargo xtask job-budgets [--runs <n>]`: set the budget of time of each job of the gates in `.github/budgets.json`, from its last
  green runs on `main`.

Every pull request and every push to `main` runs the gates in `.github/workflows/gates.yml`: the hooks, which
include the gates of the crate and the type check. The suite runs on Linux, on macOS and on Windows, and the gates
of the crate run on Windows and on macOS too. The gates of the TypeScript side run on Linux, on macOS, and on Windows.
A pull request and a push to `main` run the jobs on macOS and on Windows only when a path that they change can behave
in another way there, as `cargo xtask scope` says. A run by hand and the run of each night run every job.

A release is one version of every package: `@uael/furb` on npm, which a user installs as
`npm install furb@npm:@uael/furb`, with the engine of each system as `@uael/furb-<system>`, and `furb`, `furb-monty` and
`furb-cli` on PyPI. `release-please-config.json` names each file that holds the version. `.github/workflows/release.yml`
keeps the pull request of the next release open on `main`, with `CHANGELOG.md`, and its job `daily` merges it each day
when its gates and the gates of `main` passed. The merge tags the release, and `.github/workflows/publish.yml` publishes
it from the tag, once it proved each package from its artifacts in a clean environment. Below 1.0.0, a fix or a feat
raises the patch version and a breaking change the minor version, as `bump-patch-for-minor-pre-major` and
`bump-minor-pre-major` say. Only the owner raises the major version, with
`gh workflow run release.yml -f version=1.0.0`; from 1.0.0, release-please raises the minor version for a feat and the
major version for a breaking change. crates.io holds only the empty crates `furb` and `furb-cli` 0.0.0, which keep the
names: it takes no crate that stands on git, and `furb` stands on the fork of monty by git, so the job of crates.io
publishes nothing while a dependency stands on git, and says why.

- `cargo xtask prove-crate [folder]`: pack the crates of monty at the revision of the fork that `Cargo.toml` names,
  and `furb` and `furb-cli` on them by their version, as patches of crates.io, then add `furb` to a new crate that
  takes every other crate from crates.io with no lock of furb, run the example chains there, and install `furb-cli`.
  It proves that the crates pack and build as crates.io will give them once monty stands there. A crate that breaks
  the build in a fresh resolve takes a pin with `=` in `Cargo.toml`. It takes about 5 minutes. Its folder, one for each
  tree in the temporary folder by default, keeps its build, so only its first run builds every crate.
- `sh script/prove-npm.sh <packs>`: install the packs of `@uael/furb` and of `@uael/furb-<system>` for this system, as
  `npm pack` names them, in a new folder, and run the example chains there with node.
