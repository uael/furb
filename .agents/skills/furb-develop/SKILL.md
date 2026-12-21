---
name: furb-develop
description: Use when a chain changes furb from furb, to build, reload and check its window, daemon and skills.
---

# Work on furb from furb

A chain that changes furb works in a worktree of the clone, never in the checkout that the window of the owner
runs. `docs/develop.md` of the tree says each command and each gate, and the skill `rust` holds before a change of a
Rust file.

## Build

Commit, then build the programs that the window and its daemon run, at the lowest priority and with few jobs, since
the window of the owner runs on the same machine:

```sh
cargo xtask window -j 4
```

The window takes each build at once, so the task refuses while git shows a change of a tracked file: a build of
half-done work would cut the owner off. A commit is instant, and no hook refuses it: a hook prints a refusal, such as of
a title, and the commit still lands, so read `git log` before you act on a refusal.

A change of the engine, of a kit or of the crate reaches the Python suite at the next `uv run`, which builds the
package again.

Never run `cargo clean -p furb`, `cargo clean -p furb-cli` or `cargo clean` in a tree whose window the owner uses:
it removes `target/debug/furb`, and the window can then neither reload nor start again. When a clean is needed,
build both programs again in the same command, as `cargo clean -p furb && nice -n 19 cargo build -j 4 -p furb-cli
-p furb-window`.

## Reload

The window and its daemon follow the build of their programs. To take a build at once, and the skills and the MCP
servers of a session again, press F5, or ⌘R where the terminal speaks the keys of Kitty, or send `/reload`. A model
does the same with one word on its chain:

```python
said = await reload()
```

`reload()` loads again each skill with code that the chain runs, so a word that changed on the disk plays at once
on each chain, awaits `mcp_servers()` when the chain runs the kit mcp, and then asks the host to move furb to its
newest build. Its answer says whether a new build takes the place of the daemon.

The daemon follows its own program: once a build replaced it, it starts that build in its place, and a window
starts none. The handover waits only for the commands that a life ran at the ask, and for none of the life that
asked the build; a command that starts later ends as interrupted, and its model runs it again. A program that asks
while one waits takes its place, so one handover runs at a time and the newest build alone moves in. A build that
changes the protocol takes the place of the daemon only once the `furb-window` beside its program speaks that
protocol, since the daemon before it keeps serving the window that runs until a build writes both. Each life opens again at its tip, then crosses to the engine of the new build before
any word runs, as `docs/architecture.md` says: each chain reads the lines of the engine that differ. The window keeps its
thread, its place and its draft, and a notice names the build that it runs.

A command that a handover ends dies by SIGKILL and runs no trap: never change a tracked file in a command that puts it
back after, and build a variant from a copy instead.

## Write a word

- Code each deterministic step as a `def` of a rung on the modules of the sandbox, never as a script. Improve each def
  at each use, and keep it simple and modular. Put each def that a step needs again in a kit at once, and commit it, so
  each later chain and life plays it.
- Lead in Python: implement, review, judge screenshots, fan out, loop and check in code, until a prompt holds only
  judgment. Hold a whole change in one word: a loop runs its check, and after each failure awaits a prompt on the chain
  itself in the shape that the code reads next, such as `list[str]` for the paths that a fix changed, `bool` for a
  verdict or a tuple for a choice. The model reads only the failures, and the code acts on its answer, then gates and
  lands. A model asks itself through `prompt`, with no agent.
- The engine and `DOCTRINE.md`, which each chain holds whole, are the one source of the behavior of a life: derive a
  behavior from their code before you act, and keep in a skill only what they cannot show, such as the World, Monty, a
  kit or the console. A line of a skill that says what the engine says goes.
- Each step of a chain reads the whole chain again: put the probes of one question in one word, never debug what a
  command told, and write no `#` comment in a word, since each line costs output tokens and each later step reads it
  again.
- Monty runs each word. It holds no `textwrap`, its `asyncio.gather` takes no keyword argument, and `print` reaches no
  chain: wrap a text with a small def, catch an expected exception inside each coroutine before you gather them, and
  show a value with `debug(t"{value}")`. Await each `async def` before you read its value.
- A word that awaits an act goes on once the act ends, also after a later word ran, so a later word never repeats the
  tail of a word that still awaits. Await an act by the name that its tell binds, as `got = await bash12`, never `await
  Act("bash12")`.
- The record keeps each part of a word that a model streams as a `writing` fact of its rung, also for a cancelled reply:
  read them before you say what a reply wrote.

## Check the window

Run the tests of the change alone, never the whole suite:

```sh
nice -n 19 cargo nextest run -j 4 -p furb-window --test suite <name>
```

A change of what a screen shows changes its capture in `crates/window/tests/screens`. Run the test again with
`INSTA_UPDATE=always`, read the diff of each `.snap`, and delete the line `assertion_line` that insta adds. To see
the real window in a terminal at each size, run `furb-frames capture` and read the frames in `target/frames`.

## See what the owner sees

At each message that the owner sends, the window writes what the owner saw beside its cards, in the cache of furb:
`~/Library/Caches/furb/window/seen-<pid>.json` on macOS, `~/.cache/furb/window/` on Linux, one file for each window.
It holds the size of the window and where it stood: the thread, the agent of it that the owner read, the place of the
feed and the draft. When the owner says that something does not work, draw it again as the owner saw it, on the build
of this tree:

```sh
target/debug/furb-frames render --seen ~/Library/Caches/furb/window/seen-<pid>.json --out "$TMPDIR/seen"
```

Read `frame.txt` of the folder that it prints, then `frame.json`, the cells with their colors, and `frame.png`
when the look matters. It opens a copy of the record that only inspects it, so nothing of the session moves.

## Render a session at a moment on a build

```sh
target/debug/furb-frames render <record> --at <act|millisecond|count of facts> [--thread <prompt>] [--size 200x60]
```

It copies the record up to the fact of that moment, opens the copy in a life that only inspects it, with no model
and no network, and draws the window of this build headless on the thread of that act, or on `--thread`. A record
of a long life replays for minutes, and the command says each ten seconds that it waits. To draw it on another
version, make a tree at that commit with `cargo xtask tree new <path> <branch> --base <commit>`, build its
`furb-frames`, and run that one.
