---
name: rust
description: Use before you write, change or review any Rust here, also one function. It teaches the order of the work, the shape of a function, types and errors, and names the skill to load beside it for contracts and their words, state, waits, files, memory or unsafe.
---

# Rust

The bar: a stranger reads the code once, finds nothing to take away, and can name the faults that it cannot have.

| When you touch | Load also |
|---|---|
| A `pub` item, a signature, a `lib.rs`, a doc comment, a new crate or module | `rust-contracts` |
| A field, flag, enum, map, id, or a refusal of the borrow checker | `rust-state` |
| A thread, a channel, a wait, a limit, something that can be stopped | `rust-waits` |
| A process, file, folder, lock or socket | `rust-io` |
| A copy, a buffer, a large value, a hot loop | `rust-memory` |
| `unsafe`, a pointer, bytes as a type, the border to wasm | `rust-unsafe` |
| A test of any of it | `testing` |

`Cargo.toml`, `clippy.toml` and `.cargo/config.toml` hold each rule that a machine can hold, with its reason: a warning fails `cargo clippy --workspace --all-targets`.
When a lint is wrong in one place, put `#[expect(<lint>, reason = "<why it is safe here>")]` on the smallest item. Never pass it by another spelling: `drop(result)`, `_ = result` and `let _kept = result` hide an error as `let _ = result` does. That one needs both names, `#[expect(clippy::let_underscore_must_use, let_underscore_drop, reason = "..")]`, where its error owns memory.
Nothing formats this code. Write as its neighbors do: two spaces, and a line that ends where a thought does, at most 140 signs long, since `check/bounds.py` counts a longer one as often as it would fill 140.

## The order of the work

1. **Say what must hold**, in one sentence with no word of code: "a stop that was asked is never lost, also when the daemon dies". A change with no such sentence has no test either.
2. **Look for what stands.** Read the contract of each crate that you touch, `crates/*/src/lib.rs`, then `std`, then the crates that are here already. Half of what one wants to write exists.
3. **Settle the state**: which cases can be, who owns them, what must outlive a kill. This decides more than all code after it.
4. **Write the contract and the skeleton**: each signature with its doc comment, as the caller wants to read them, and each thread with what it waits for, since the waits are the shape. Every other body is `todo!()`. It compiles, and on one screen a reader sees who owns what and who waits for whom.
5. **Change the skeleton until nothing is left to take away.** Two or three rounds cost minutes here and days later. In each one ask: which value is there twice, which field exists only to remember where something stands, which branch exists only since a type permits too much? When a comment needs an "and", or a "must not", cut again.
6. **Write the bodies.** They should be dull by now. When one is not, go back to 3. The lint on `todo!` keeps an empty one out of a commit.
7. **Plant the fault** that step 1 forbids and see the test, the lint or the compiler refuse it for that reason.
8. **Read the diff as a stranger**, by the list at the end.

To judge a claim about the language, a crate or a lint, compile it. A case answers in seconds and waits for no lock of cargo:
```sh
uv run .agents/skills/rust/case.py run /tmp/case.rs rustix serde_json       # compiles it and runs its `main` or its tests
uv run .agents/skills/rust/case.py lints /tmp/case.rs                     # what clippy says by the rules of this workspace
uv run .agents/skills/rust/api.py rustix 'fn (kill|wait)'                  # what a crate offers, in the version of Cargo.lock
```
A commit checks Rust but plays no clippy, so play it first on each crate that you changed or that calls it: `cargo clippy --no-deps -p CRATE --all-targets`. `cargo clippy -p furb --all-targets` reads the tests of `furb` alone, and none on a Mac reads a line under `cfg(target_os = "linux")`: of furb-machine `python3 -B check/quick.py PATH` does. A test module that unwraps has the `#[expect(..)]` of its neighbors. Clippy refuses more than seven arguments, `self` among them, a function of more than 100 lines, and an index into an index of a `Value` of serde_json: `kit["a"]["b"]` is `kit.pointer("/a/b")?`, while `kit["a"]` alone passes. Look for the name of each new method by `git grep -nP 'fn NAME\b'` too: the `impl` of one type stands in several files.
A program of several files of your own, as for a measure, stands outside of this tree, where the default toolchain of the machine can lack `cargo`. Build it by `cargo +$(rustup show active-toolchain | cut -d' ' -f1)`, with the part in `$(..)` run here.

## Leave no place for a class of faults

Think in classes, not in single faults. For each class that the code can have, take the first step that can hold it.
1. **No place.** The code where it could stand does not exist: one truth in place of two, one thread in place of locks, a crate feature left off. So the interpreter has no name for a clock, a file or a socket, as `rust-unsafe` shows.
2. **A type.** The wrong state has no value: an enum of the cases, never flags and `Option`s that must agree. A private field and one constructor guard the rest, in a module of their own, since all code of a module reaches its private fields.
3. **Ownership.** The wrong order or author does not compile: a step returns a token that only it can make, and the next step consumes it. `rust-state` shows how to seal one.
4. **One door.** One function parses what enters, from a file, a peer or a person, into a type that needs no second check.
5. **A proof with no process, disk or clock**: many orders of events, as `check/engine.py` plays them on the text that an agent runs.
6. **A run of the real program** with real kills: `check/play.py NAME --kills` at random moments, and a story of `check/stories.toml` for each order that once broke it.

Say which classes stay possible. When two designs come close, take the one that leaves fewer.
Go one step down when the type costs its readers more than the fault: no brand by lifetime, no type parameter for a state that is stored or chosen at run time, no newtype for a value with no rule.

## One function, twice

Both ask a job to stop. The first compiles, passes a test of the good case, and can kill the daemon.

```rust
// Bad
pub fn stop_job(folder: &PathBuf, wait: bool, force: bool) -> Result<bool, Box<dyn Error>> {
  let pid: i32 = fs::read_to_string(folder.join("claim")).unwrap_or_default().trim().parse().unwrap_or(0);
  if force || pid > 1 {
    unsafe { libc::kill(pid, if force { 9 } else { 15 }) };
    fs::write(folder.join("stop"), "")?;
  }
  if wait { while !folder.join("end").exists() { thread::sleep(Duration::from_millis(50)) } }
  Ok(true)
}

// Good
/// Asks the job in `folder` to stop. It stays open until [`run`] gives its end.
pub fn stop(folder: &Path) -> io::Result<()> {
  if !folder.exists() || folder.join("end").exists() {
    return Ok(());
  }
  // The supervisor looks for this mark, also one that has not begun yet. No signal goes from here, so none can reach a stranger.
  replace(&folder.join("stop"), b"")
}
```

| In the bad one | What it does | In the good one |
|---|---|---|
| `unwrap_or(0)` | A claim that is missing or torn becomes 0, and a signal to 0 goes to the own process group: the daemon and all beside it | It reads no number |
| Signal, then mark | A supervisor that starts between the two sees no stop and runs on for ever | The mark is all, so there is no order |
| The number out of a file | Its process may be gone, and a stranger has the number | Only the supervisor signals, by the number and the birth of the command |
| `wait`, `force` | Four functions in one, and `stop_job(&f, true, false)` says nothing at its call | One job. Who waits calls `run`, and that one does the forcing, by its limit |
| `Ok(true)` | Always true, so each caller checks what tells nothing | `()`, since asking is all that it does |
| `Box<dyn Error>`, the ignored result of `kill` | Nobody can react, and one failure is silent | `io::Result`, and each failure goes up |

## Types

- `match` names each case, so a new case fails to compile where nobody handles it. An enum that another crate can grow, as `io::ErrorKind`, takes `if` or `matches!`. Destructure a struct whole where each field counts, as in an encoder or `PartialEq`.
- Two arguments of one type that can be swapped take types of their own, or one struct with named fields.
- An enum holds a closed set. A trait is for cases that others add. `dyn` is only for a value whose type has no name, or where a crate asks for it.
- Take `&str`, `&Path` and `&[T]` for what you read, and the value for what you keep. A generic needs two types that call it.
- What the numbers of a program must hold among each other is checked when it compiles: `const _: () = assert!(FRONT.is_multiple_of(1 << 16));`.
- `From` never fails and never guesses: a conversion with a fallback is `TryFrom`.
- A number from outside takes `checked_` or `saturating_` operations: an overflow panics in release too.
- Compare a length that an interpreter or a peer gives with a bound before you take memory for it. Fuel does not count the work of a host function, so bound that work too.

## Errors

Ask who reads the error and what he does then. That gives its type.

| Who reads it | Type | Example |
|---|---|---|
| A person, and the thing ends or cannot begin | `Fault`, a sentence. `?` takes any error into it | `fs::read(&path).at(&path)?`, by the trait `At` of `furb-machine` |
| The model that asked, and it goes on | `Outcome<T>`, words that say what to do instead | "it changed since you read it: read it again" |
| Code that reacts | An enum with one case for each reaction, holding what the reaction needs | `Stopped::Cut(why)` against `Stopped::Raised(why)` |
| Code that reacts to one kind | The error of the crate, asked for that kind | `Err(why) if why.kind() == ErrorKind::NotFound => Ok(None)` |

```rust
let text = fs::read_to_string(path)?;                             // Bad: "No such file or directory (os error 2)". Which one?
let text = fs::read_to_string(path).unwrap_or_default();          // Worse: a disk that fails looks like an empty file, and the next save makes it true
let text = fs::read_to_string(path).at(path)?;                    // Good
```

- What input, a file, a process or a peer can cause is an error value. A broken rule of this code is a bug: `assert!` it before the wrong state is stored or sent, and never put a default in its place. `debug_assert!` is gone in the program that ships, so it guards nothing.
- A panic in `spawn_blocking` comes back as an error, and one in a step of a session is caught and sets that session aside, so other work goes on. A panic on the loop ends the daemon, and the next one goes on from the log. A `Drop` never panics, since a second panic ends the whole process.
- When the code goes on after an error, it tells the error and what happens instead.
- The words name the thing, what happened to it, and what helps, with no word of the inside: not "invalid state 3".

## Shape

- The function that decides holds the branches. Its helpers compute and do not ask which mode the caller is in.
- Code beside yours can be of an older form, and "as the neighbors do" holds for spaces and words, never for a shape that a skill here calls wrong. Then write the good shape for your part, and say what stays old.
- Leave early what is not the subject: `let Some(one) = ... else { return ... };`, so the subject stands at the left.
- Inline a function with one caller, unless its name spares the reader its body or a contract calls it. No trait with one type, no builder for three fields, no parameter that each caller gives alike.
- A module reads from the top: public types, public functions, then each helper below its first caller. Each item is as private as it can be and has one path.
- A comment in a body says why, where the code looks free to be otherwise. It restates no code.
- When the code makes your change awkward, first change its shape in a commit that alters no behavior, then make the change.
- A program takes its words by `clap` with `derive`: the doc comments of the struct are its help, an enum its commands, and nothing else looks at `env::args`.
- Before you add a crate read its code, and look at what it brings: `cargo tree -e normal -i <crate>`, the seconds of a clean build and its size in the program.
- Look in `std` before you add a crate or a helper. Stable by now: `File::try_lock`, `io::pipe`, `mem::DropGuard`, `cfg_select!`, `fmt::from_fn` (it builds a text with `write!` and `?`), `assert_matches!`, `get_disjoint_mut` of slices and `HashMap`, `extract_if` of `Vec` and maps, `str::floor_char_boundary`, `Path::with_added_extension`, async closures, `let` chains, `if let` guards, and `Allocator`.

## Read the diff as a stranger

Stop at each of these, and say in one sentence why it stands, or take it out:
- `bool` and `Option` in a struct or a signature, `_ =>`, `pub`, `clone()`, `Rc`, `dyn`, `'static`, a text or a number that stands for a case, a type parameter, a new crate;
- a field that only says where one piece of work stands: is it the line of its function?
- `unwrap_or`, `unwrap_or_default`, `.ok()`, `let Ok(..) = .. else { return Ok(()) }`: which failure does it hide, and who hears of it?
- `as`, an index, a length from outside, a loop or a wait with no bound;
- two lines that must stand in this order: does the type or a comment say so?
- what the change made useless and did not take away: a function, a field, a word in a contract, a test.
