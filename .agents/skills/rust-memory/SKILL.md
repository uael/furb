---
name: rust-memory
description: Use before you write or change Rust that reads JSON or a row, builds a text or a list, or runs again and again (a key, a frame, a message, a step), before you write `clone`, `to_owned`, `to_string`, `format!` or `collect` there, and before you choose an arena, an allocator, a buffer or a mapped file.
---

# Memory in Rust

The cheapest memory is the one that nobody asks for. So look for the borrow first, and only then for memory that fits the work.
This matters on a path that runs again and again: a key, a frame, a message, a step, a row. At a start, in an error or for a command of a person, write the clear form.

Ask in this order, and stop at the first yes:
1. **Did nothing change?** Then do nothing. Compare before you build, since a value that is built and thrown away costs as much as one that is used.
2. **Does it stand somewhere already, for as long as you need it?** Lend it: `&str`, `Cow`, `&RawValue`, a closure that gets the text.
3. **Did the last round fill the same buffer?** Keep that buffer, `clear` it and fill it again.
4. **Do many values end at one moment?** They stand in one arena, which is reset at that moment.
5. **Do values of one type come and go one by one?** They take places that are set again.
6. Else take an owned value once, with its size known: `with_capacity`, `Box<str>`, `Vec::from(..)`.

Who owns a value and when it ends is the subject of `rust-state`. What stands across an `await` is that of `rust-futures`.

## Lend

A function that changes its text in a few cases gives a `Cow`, so all other cases cost nothing. This one puts the number of a row into an ask, and only into an ask:

```rust
// Good: the text that stays is lent.
fn named(said: &str, row: i64) -> Cow<'_, str> {
  said.strip_prefix(r#"["ask",null"#).map_or(Cow::Borrowed(said), |rest| Cow::Owned(format!(r#"["ask","ask{row}"{rest}"#)))
}
// Bad: each row pays for the few that change.
fn named(said: &str, row: i64) -> String { .. said.to_owned() }
```

- When the owner can lend a text only while it holds something open, it takes a closure, and only what that makes of the text goes out. A `get` that returns a `String` would copy it for each caller, also for those that only compare.
- When the borrow of one field stands in the way of another, take the struct apart: `let Self { painter, bump, .. } = self`. Do not `clone` to please the compiler. A `clone` that only ends an error of the borrow checker means that two parts own one thing: see `rust-state`.
- `let mut base = mem::take(&mut self.base)` lends a buffer to a call that needs `&mut self` too, and `self.base = base` gives it back. A `?` or a dropped future between the two leaves an empty one behind. So take a buffer so, whose loss costs only its room, and never a state.
- Pass `&str` down, and let the one that keeps the text copy it. A `String` in the arguments makes each caller copy.

## Read JSON without a copy

```rust
/// A text of a line, which stands in it as it is unless a sign of it is escaped.
#[derive(Deserialize)]
struct Word<'a>(#[serde(borrow)] Cow<'a, str>);

// Good: it names what it needs. serde skips the rest, and a part that only goes on stays as it was written.
#[derive(Deserialize)]
struct Line<'a> {
  #[serde(borrow)]
  say: Option<Word<'a>>,
  #[serde(borrow)]
  value: Option<&'a RawValue>,
}

// Bad, and each line of it for another reason.
#[derive(Deserialize)]
struct Line<'a> {
  id: &'a str,                 // refuses a text with an escape: it passes each test in plain English
  #[serde(borrow)]
  say: Option<Cow<'a, str>>,   // compiles, and copies always
  value: Value,                // one allocation for each key, text and list in it
}
```

- A `&str` fails with "expected a borrowed string" at the first `\n`, `\"` or `\u00e9`. The `json` of Python escapes each sign that is not ASCII unless it is told not to, so it fails for the first name with an accent. This also holds for the keys of a map: `BTreeMap<Word, ..>`.
- serde borrows into a field that is a `Cow` with `#[serde(borrow)]`. Inside an `Option`, a `Vec` or a tuple the attribute does not reach the `Cow`, so it takes the wrapper `Word`. Without the attribute a `Cow` is always `Owned`. No compiler and no test of behavior tells you: only a count does.
- What serde skips or lends as `&RawValue` costs nothing while it is flat. Brackets inside brackets take one call, in which `serde_json` follows them.
- Hold the lines that come always to nothing, and let the rare one pay: a message of a person may take two calls for its escapes. Do not write a reader of JSON strings of your own to save them. It is some thirty lines with surrogate pairs in them, for a line that comes once a minute.
- `#[serde(flatten)]`, `untagged` and `tag = ".."` gather the fields in a buffer before they know the case. On a hot line, read the word that decides first, then the part as the type of that case: `let (kind, one, _): (&RawValue, &RawValue, IgnoredAny)`, as the window reads its asks.
- What only goes on to another reader is a `&RawValue`: no parse, no print, and the same bytes come out.
- Write with `serde_json::to_writer(&mut kept, &words)`. `to_string` asks for a new text each time.
- When two finished pieces of JSON make a third, join the bytes. SQLite can put the envelope around each row, and `row.get_ref(1)?.as_bytes()` goes straight behind the last one in the buffer of the client. A `Vec<Entry>` of owned texts, parsed and printed again, does the same for some allocations a row. Join only what is JSON by its source, never a text of a person.
- Find a row by its key or an index, and never read the JSON of many rows to find one. A question that comes at each event takes as many steps on a long log as on a short one: `StatementStatus::VmStep` counts them. One that grew with the log took 68 % of the main thread.

## Keep the buffer

- `clear()` keeps the room of a `Vec`, `String`, `VecDeque` and `HashMap`. A `BTreeMap` gives each node back.
- `kept.clone_from(&other)` fills the room that is there, also that of each text in a list. `kept = other.clone()` asks again.
- `write!(kept, "{a} {b}")?` and `extend_from_slice` write into it. `kept.push_str(&format!(..))` builds a second text for nothing.
- Two buffers that change places at each round, one to fill and one to read, take `mem::swap`, as the events of the window do.
- A write that owns its bytes while the kernel reads them takes the buffer by value and gives it back. Take it back: `bytes.clear(); bytes.shrink_to(KEPT); self.said = bytes`.
- Say how much a kept buffer may keep. Without `shrink_to`, one answer of 50 MB stays for the life of that client.

## One arena for one step

All that `Window::step` builds dies when its frame is drawn. So it stands in one `Bump`, which the loop owns, lends as `&Bump`, and resets before each turn. After a few rounds `reset` keeps one piece that holds a whole step, and a step asks the global allocator for nothing.

```rust
type List<'a, T> = bumpalo::collections::Vec<'a, T>;

fn visit_seq<A: SeqAccess<'a>>(self, mut from: A) -> Got<'a, A::Error> {
  let mut list = List::new_in(self.0);
  while let Some(one) = from.next_element_seed(self)? { list.push(one); }
  Ok(Tree::List(list.into_bump_slice()))
}
fn visit_borrowed_str<E: Error>(self, text: &'a str) -> Got<'a, E> { Ok(Tree::Text(text)) }
fn visit_str<E: Error>(self, text: &str) -> Got<'a, E> { Ok(Tree::Text(self.0.alloc_str(text))) }
```

`Within(&Bump)` of `tree.rs` is a `DeserializeSeed`, which is how a visitor of serde gets the arena. Even here the borrow comes first: only a text with an escape is copied.

- `arena.alloc(..)` and `into_bump_slice()` never run `Drop`. A `String`, `Vec`, `Rc` or file in there leaks at each step: write `arena.alloc_str(&text)`, and never `arena.alloc(text.to_owned())`. A `List` that ends by itself does drop what it holds.
- A list that grows moves its bytes. The last one of the arena takes its own memory again, and one with something behind it leaves its old memory there until the reset. So finish one list before you begin the next, or begin it with `List::with_capacity_in`.
- `reset` takes `&mut`, so the compiler proves that nothing of the last step is still held. What must outlive a step is copied once, into the `Painter`, in buffers that it keeps. Do not put a `Bump` and what stands in it into one struct: let the loop own it.
- Text goes through `text!(arena, "{name}: {n}")`. `bumpalo::format!` alone refuses a text whose words all stand inline.
- No arena where values end at different times, or where no moment comes at which all have ended: it would grow until the process ends. A session is such a place, and a window step is not.

## Places that are set again

A pool of futures holds the work that runs beside a loop. A future must not move, so each stands in a `Pin<Box<Option<F>>>`. When it ends, `place.set(None)` drops it where it stands, and the next work takes that place with `place.set(Some(work))`. So work that comes again takes no memory, and one `Box` stands for each piece that ever ran at the same time.

- All pieces have one type `F`: one `async fn` that matches on an enum of the work. A `Box<dyn Future>` for each would ask each time.
- `FuturesUnordered` asks for each future anew. In turn, such a pool asks each piece at each wake, which fits tens of them and not thousands.
- The same shape without the `Pin` fits any value with room of its own, such as the buffers of clients that come and go. Clear it when it comes back, not when it goes out, so that no old content waits in it.

## A file as memory, and a file of a fixed shape

- What many readers need whole and nobody changes, such as the saved memory of an agent, is mapped and not read: the kernel gives a page when it is touched, and copies one only when it is written. `furb_machine::files` holds such files (`Kept`). The map is `unsafe` and has rules of its own: `rust-unsafe`. Which pages the process wrote since is known to the system: `files::written` asks it, in 10 ms for 450 MB, where a hash of all reads each page from the disk again.
- A small file that only furb reads is a struct with `puns`: `puns::as_bytes(&end)` writes it and `puns::from_bytes::<End>(&bytes)` reads it, with an error for a wrong length or an unknown number of an enum. Take types with a named order of bytes, as `i32le`, and `#[repr(u8)]` with a number for each case, since another build reads that file. See `End` and `How` of `furb_machine::job`.
- Such a shape can grow. When each value of the old one is a valid value of the new one, as with one more case of an enum, `puns::pun_ref` reads the old bytes as the new type, with nothing moved and no check. A version that drops a case or narrows a field does not compile. Keep the place of all that both share, and the number of each case: one that gets another meaning still compiles.
- What a person reads is JSON or a row of SQLite. So is a file that two builds read, as when the furb of before serves again, or it has the number of its version in front: an older program cannot read what a newer one added.
- Data in an arena that points to other data, or that comes from a mapped file, is what `nearest` is for: one region with an offset of 4 bytes in place of each pointer, so a copy is a memcpy, and `trim()` takes away what is dead. It needs a nightly compiler (`offset_of_enum`), and this workspace builds on stable. Weigh it once that has changed.

## Memory for each need

The aim is that our own code asks the global allocator for nothing while it runs: each value has the memory of the thing with which it ends. So ask of each value with which one it ends, and take the memory of that one:

| It ends with | Its memory |
|---|---|
| a step, a frame, a line | the `Bump` of that step, which is reset |
| nothing earlier than the process | a value that is made once at the start, and lent |
| none of these: many of one size come and go in any order | places that are set again |

What stable Rust 1.100 lets you put there:

| With an allocator of its own | Without, on stable |
|---|---|
| `Vec`: `new_in`, `with_capacity_in`, `push`, `extend_from_slice`, `reserve_exact`, `retain`, `truncate`, `into_iter`, `into_boxed_slice`, and `write!` into it | `Vec::{drain, splice, extract_if}` |
| `Box<T>` and `Box<dyn Fn()>`: `new_in` | `Box::pin_in`, so no future in it |
| `Allocator::grow` and the rest of the trait, to write one | `Rc`, `Arc`, `VecDeque`, `BTreeMap`, `HashMap`. `String` has no such form: hold a `Vec<u8, A>`, or a `&str` of the arena |

- The lists and texts of `bumpalo` need no `unsafe impl Allocator`, so they come first. Its own feature for the trait does not compile on stable. A wrapper of `&Bump` of a few lines does, for a type that only takes an `A: Allocator`.
- A sorted `Vec` in the arena is the map of one step: `binary_search_by_key` finds, and it is one piece of memory.
- SQLite, `serde_json` and wasmtime use the global one, whatever you write. So first see how many of the calls are yours at all, by the count below.
- Another global allocator makes each call cheaper, where the call itself should go. furb takes none.

## What asks for memory where you do not see it

| This asks | This asks less |
|---|---|
| `format!("{a}{b}")` of two texts: it grows while it writes | `[a, b].concat()` or `join`: one call of the right size, or `write!` into a kept text: none |
| `iter.filter(..).collect::<Vec<_>>()`: it grows again and again, since no size is known | `with_capacity` and `extend`. After `map` alone one call is enough. `vec.into_iter().filter(..).collect()` stays in the memory of `vec` |
| `text.split(' ').collect::<Vec<_>>()` to look at a few parts | the iterator itself, `split_once`, or an array: `let (Some(a), Some(b)) = (parts.next(), parts.next())` |
| `sort()` of more than some KiB | `sort_unstable()`, never. Equal keys lose their order, so add what orders them to the key |
| `io::Error::other("..")` as an answer that is expected again and again, or a failed `from_str` to try whether a text is JSON | an enum, `Option`, or a look at the first byte |
| `Rc::<str>::from(string)`: it copies the text | `into_boxed_str()` of a text that has no spare room keeps it |
| `path.join(name)` in a loop | one `PathBuf` with `push` and `pop`, or a folder that is open and names below it |

## Hold a path to its count

A copy that comes back breaks no test of behavior, and time hides it. So a scene counts what a path asks from the global allocator, and holds that from both sides.

```rust
for _ in 0..32 { parts.step("x"); }            // fill what is kept: buffers, arena, statements
let before = count::begin(true);
for _ in 0..32 { size += parts.step("y"); }
let calls = before.told("key", 32);
assert!(size > 0, "a key drew nothing");       // the path did run
count::held("key", calls, KEY);                // over KEY fails, and so does a count far under it
```

- `count` is a global allocator for tests alone, which passes each call on and counts for each thread, since tests share a process. It stands in `count.rs` beside this text, and a test takes it with `#[path = "../../../.agents/skills/rust-memory/count.rs"] mod count;`. No crate has a scene now.
- Under a loose bound the next needless copy passes in silence. So `held` fails too when the count is far under it: set the bound to what stands now, plus the little that it tells. A path that must take nothing takes the bound 0, which holds exactly.
- When a count is not the one that you expected, let `FURB_TRACE=1` tell where each call comes from. Never write down the number that came as the number that is right.
- Let a round end at the answer that names its own request. When it ends at any answer, two rounds melt into one by chance, and the count moves from run to run.
- A count that is no whole number for a round means work that follows a clock and not the request. Make that work take nothing while nothing changed.
- Plant one `.to_owned()` on the path and see the scene fail before you trust it.

A scene stands in the module `counts` of its crate, so that `cargo test` plays it.

To find what to take away, run its scene with `FURB_TRACE=1`. It names each line of furb that leads to a call, and the crate that makes it. The skill `measure` says how to read it.
1. Take the lines that are ours and have the most first, and ask the six questions above of each.
2. Then the calls of a crate that we cause: a `prepare` in place of `prepare_cached`, an owned type given to serde, `call_async` twice where one call could carry both.
3. What is left belongs to the crates. Say so beside the bound, with the crate and the reason, so that nobody looks there again.

