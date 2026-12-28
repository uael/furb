---
name: rust-memory
description: Use before you write Rust that reads JSON or a row, builds a text or list, or runs again and again (key, frame, message, step), before a `clone`, `format!` or `collect`, and before you choose an arena, allocator, buffer or mapped file.
---

# Memory in Rust

The aim: while it runs, our own code asks the global allocator for nothing, since each value has the memory of the thing with which it ends.
This matters on a path that runs again and again: a key, a frame, a message, a step, a row. At a start, in an error or for a command of a person, write the clear form.

Ask in this order, and stop at the first yes:
1. **Did nothing change?** Then do nothing. Compare before you build.
2. **Does it stand somewhere already, for as long as you need it?** Lend it: `&str`, `Cow`, `&RawValue`, or a closure that gets the text while its owner holds something open.
3. **Did the last round fill the same buffer?** Keep that buffer, `clear` it and fill it again.
4. **Do many values end at one moment?** They stand in one arena, which is reset at that moment.
5. **Do values of one size come and go one by one?** They take places that are set again. Clear a place when it comes back, not when it goes out.
6. Else take an owned value once, with its size known.

## JSON

- Name only the fields that you need, and never read a hot line into a `Value`. What only goes on to another reader is a `&RawValue`.
- A field `&str` refuses each text with an escape. It passes every test in plain English and fails at the first name with an accent, since the `json` of Python escapes it.
- `#[serde(borrow)]` on a `Cow` borrows. On an `Option`, a `Vec` or a tuple of `Cow`, and for the keys of a map, it copies always, and only a count of allocations shows it. There take a wrapper:

  ```rust
  #[derive(Deserialize)]
  struct Word<'a>(#[serde(borrow)] Cow<'a, str>);      // then `#[serde(borrow)] say: Option<Word<'a>>`
  ```
- `flatten`, `untagged` and `tag = ".."` gather the fields in a buffer first. On a hot line read the word that decides, then the part as the type of that case.
- Write no reader of JSON strings of your own for the rare line with an escape: let it pay.
- When two finished pieces of JSON make a third, join the bytes. Join only what is JSON by its source, never a text of a person.

## The arena of a window step

All that `Window::step` builds dies when its frame is drawn. So it stands in one `Bump`, which the loop owns, lends as `&Bump` and resets before each turn. `crates/furb-client/src/tree.rs` shows how serde reads into it: it borrows each text, and copies only one with an escape.

- What `arena.alloc(..)` and `into_bump_slice()` give never runs `Drop`. A `String`, `Vec`, `Rc` or file in there leaks at each step: write `arena.alloc_str(&text)`.
- A list that grows while something stands behind it leaves its old memory there until the reset. So finish one list before you begin the next, or begin it with its size.
- Text goes through `text!(arena, "{name}: {n}")`.
- What must outlive a step is copied once, into buffers that the `Painter` keeps.
- Take no arena where no moment comes at which all values have ended, as in a session: it grows until the process ends.

## A kept buffer

Say how much it may keep, by `shrink_to`. Else one answer of 50 MB stays for the life of that client.

## An allocator of its own

`Allocator` is stable in Rust 1.100, for `Vec`, for `Box::new_in` and to write one yourself.

- Not yet on stable: `Rc`, `Arc`, `VecDeque`, the maps, `Box::pin_in`, and `drain`, `splice` and `extract_if` of such a `Vec`. `String` has no such form: hold a `Vec<u8, A>`, or a `&str` of the arena.
- The lists of `bumpalo` come first, since they need no `unsafe impl Allocator`. A `&Bump` is no `Allocator` on stable: a type that takes only an `A: Allocator` needs a wrapper of a few lines.
- SQLite, `serde_json` and wasmtime use the global one, whatever you write. So count first which calls are ours.
- furb takes no other global allocator: it makes each call cheaper, where the call itself should go.

## A file as memory

- What many readers need whole and nobody changes is mapped, as `Kept` of `furb_machine::files`. The rules of a map stand in `rust-unsafe`.
- A small file that only furb reads is a struct with `puns`, as `End` of `furb_machine::job`: numbers with a named order of bytes (`i32le`), and `#[repr(u8)]` with a number for each case.
- Another build reads that file. So keep the place of each field and the number of each case: a number that gets another meaning still compiles. `puns::pun_ref` reads an older shape as the new one, and does not compile where a value of the old one would not fit.
- What a person reads is JSON or a row of SQLite. So is what two builds read, or it has the number of its version in front.
- `nearest`, for data that points to other data, needs a nightly compiler, and this workspace builds on stable.

## Hold a path to its count

A copy that comes back breaks no test of behavior, and time hides it. So a test counts what a path asks from the global allocator, by `count.rs` beside this text. No crate has such a test now. The first one stands in a module `counts` of its crate, with `#[path = "../../../.agents/skills/rust-memory/count.rs"] mod count;`:

```rust
for _ in 0..32 { parts.step("x"); }            // fill what is kept: buffers, arena, statements
let before = count::begin(true);
for _ in 0..32 { size += parts.step("y"); }
let calls = before.told("key", 32);
assert!(size > 0, "a key drew nothing");       // the path did run
count::held("key", calls, KEY);                // fails over KEY, and far under it
```

- When the count is not the one that you expected, `FURB_TRACE=1` prints where each call comes from. Never write down the number that came as the number that is right.
- What is left once ours is gone belongs to the crates of others: say so beside the bound, with the reason, so that nobody looks there again.
