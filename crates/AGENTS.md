# The crates and their memory

In the texts of these folders `(92; a signal 60)` is a weight: what won, then the strongest other way.

Load the skill `rust` before the first edit of any Rust.

## The crates

A crate is for a person who reads: each is one subject, and there are few.

**One for each subject that a reader looks for** (90): the name says the subject, and a crate reaches only what the contract of another one offers. One for each job (68) parts files from commands, which are one subject to a reader. Four by layer (60) have names that say nothing, and one crate with modules (42) stops none from reaching into another.

In the order in which to read them. Each one uses only those above it. A crate with two parts has a public module for each, with a contract
of its own.

| Crate | Its subject |
|---|---|
| `furb-machine` | What furb does on the machine: files that a kill leaves whole, and commands that go on without furb |
| `furb-log` | The one truth of a session, on the disk |
| `furb-agent` | What runs an agent: its Python in a closed box, and how it goes on from a snapshot or its saved memory |
| `furb-protocol` | What a client and a session say to each other, and how a person gets in |
| `furb-daemon` | All sessions of a person on this machine: who may do what in them, what follows from each thing that happens, and each setting and kit |
| `furb-client` | What each window shares, whatever draws it: the layout of a page, the pointer over it, the link to its session, and the trait `Face` |
| `furb-tui` | The terminal as a face |
| `furb` | The commands of the program, and the window as lines for an app, in `crates/furb/src/page.rs` |
| `furb-macos` | That window as an app on the Mac: it draws the lines of `furb page`, and says what a hand did |

- Where two crates would need each other, the lower one takes a value: a job gets the program of its supervisor, and the window the place of its daemon (84 to 88). One more crate for the words that both use (50 to 66) has no subject of its own.
- One `Fault` of `furb-machine` serves each crate: words for a person, with the name of the crate that failed. Where a caller reacts, the case has a
  type of its own, as `Stopped` of `furb-agent`. A small error of its own for each crate (82) takes
  seven files more, and one type for all errors at the bottom (58) brings SQLite into each crate.
- `.agents/skills/rust-contracts/contracts.py` reads the code with tree-sitter (85). The JSON of rustdoc (55) knows each type, but only a nightly compiler writes it.

- Others have open edits in the same tree, and a warning in one of their crates ends your build. `CARGO_BUILD_WARNINGS=warn cargo build -q -p furb` builds all the same, for a try alone. Play clippy on your own crates by `--no-deps -p`: without the first word a warning of another one in a crate below yours ends it too.
- A change over several crates: `CARGO_BUILD_WARNINGS=warn cargo clippy -p <each>` names the faults of all in one run. With warnings refused it stops at the first crate that has one, and each further run waited two minutes for its place. Once it is silent, play it with them refused.
- `Cargo.lock` holds some 90 tokens for each crate: before a new one look at `cargo tree -d`, and at how many it brings for one act. The defaults of a crate can bring some for the web alone, and those of `sha2` come with `wasmtime` anyway. A feature written `x?/y` puts x into the lock though nothing builds it: `async` of `wasmtime` holds 7 crates so, and it stays (70), since it gives the Python a stack of its own.
- A Mac says whether it compiles for Linux too, with no C compiler for it, since a check links nothing: `CC_x86_64_unknown_linux_gnu=/usr/bin/true CXX_x86_64_unknown_linux_gnu=/usr/bin/true AR_x86_64_unknown_linux_gnu=/usr/bin/true cargo clippy --workspace --all-targets --target x86_64-unknown-linux-gnu`. Ask it after each change of a dependency: one that stands under a `cfg(target_os)`, or whose default features are off, can miss there alone.
- A `target` copied from another clone holds that one's program, and cargo calls it fresh: `touch` each `.rs` and `Cargo.toml` before the first build. With none, `CARGO_TARGET_DIR=<a clone that built>/target cargo check -p CRATE --tests` finds the faults of the compiler first, and all else plays then as one command.
- One test program for each crate, `tests/suite/main.rs`, with `#![cfg(test)]` at its top so that its helpers can `unwrap`. Each file directly in `tests/` links a program of its own.

## The words of a contract

The words count in the bound on the lines, and have one of their own too, by item. `check/bounds.py` says what each part holds with your open files in it, and what a commit may add.

- **Each item has a length by its kind, in `contracts.py`, and a fresh reader at the review** (86). One total for all crates (62) says not what is too long, a share of each crate (40) is wrong for `furb-protocol`, which is nearly all contract, and a reader with no number (58) reads not all of it at each commit.
- The bounds stand just over what stands today, so they stop growth and ask for no rewrite. When the longest one gets shorter, lower its bound.
- `# Errors` at each function that gives a `Result` (30) would add 87 sections, and most would say that the disk can fail. The skill `rust-contracts` says when a failure needs words.

## Memory

Every allocation counts: arenas and allocators fit to each need. `rust-memory` says what we aim at, and how far stable Rust lets it.

- **Borrow first, then memory that fits the work** (88). The global allocator stays under what lives as long as a session, and under the crates of others. An allocator for each value (35) needs a copy of `String`, `HashMap` and `Rc` in our code, since on stable they take none.
- What ends with a step of the window stands in an arena that the next step finds again. Nothing in it is freed alone.
- Its lists are those of `bumpalo` itself (86). An allocator of our own under the `Vec` of std (50) needs `unsafe`, and gives nothing more here.
- The answer of an agent is read where it stands in its memory, and
  a file that holds a memory is mapped into it.
- A test counts each call of the global allocator, also those of the crates, and holds it to a bound from both sides (90): more than three
  calls under the bound fail too, since a needless copy would pass there. A bound from above alone (55) lets the count grow back.

No path has a scene by now: `rust-memory` brings the counter and says how one is written. When they were counted, two in
three calls of a message, and nearly each one of a key, are in the crates of others, so our own code has the smaller part to win.

- An open is told and has no bound (74): its tens of thousands of calls move with each setting, so a bound (52) would fail for changes that waste nothing.
- The count begins once the start has ended, with no look at the files in it: each takes 25 calls. A red one runs again with `FURB_TRACE=1`, which says where each call comes from.
