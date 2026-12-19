---
name: rust
description: Use before you write, change or review furb Rust.
---

# The Rust of furb

Write Rust as an expert does: small, typed, one owner for each thing, no layer, trait or type that the code does not
need. The code is indestructible, fast, memory efficient and simple; where speed and readability conflict, readability
and simplicity win. Code that you write or change does not panic: no `unwrap`, `expect`, `panic!`, `unreachable!` or
index that can fail, but a value that the caller handles or a type that makes the panic impossible. Each allocation
counts: borrow, reuse and move before you clone or collect. Values that live and die together take an arena on the std
`Allocator` (stable since Rust 1.100, which the toolchain pins) where a measure shows the gain. Bytes that several
holders share or slice live in `bytes::Bytes`, not a `Vec<u8>` that each copies.

`[workspace.lints]` of `Cargo.toml` and `clippy.toml` hold each rule that a machine can hold. The rules below are
for you and the review. The skill `rust-docs` holds the docs that people read.

## The debt

A module that does not meet a lint yet says so at its top, one line for each lint:

```rust
#![expect(clippy::let_underscore_must_use, reason = "debt: a let _ drops a value that must be used")]
```

- An `expect` fails once its lint no longer fires: delete it in the change that removes the last hit, so the list only
  shrinks. Never add a debt `expect` for new code.
- A true exception is an `#[expect(<lint>, reason = "<why>")]` on the item, never an `allow`; one for a cfg only is a
  `cfg_attr`, as `#[cfg_attr(not(test), expect(dead_code, reason = "only the tests call it"))]`.
- Run both clippy sets of the gates, then `cargo xtask targets`, which lints the code of Linux and Windows here, all but
  the N-API addon on Windows:

  ```sh
  cargo clippy --workspace --all-targets -- -D warnings
  cargo clippy --workspace --all-targets --features furb/typescript -- -D warnings
  ```

## The rules

An example names real items of furb where one fits; one that shows a shape furb does not hold starts with
`// Invented:`.

1. An error is an enum of the concern that fails, derived by `thiserror`, never a `String`; `?` converts it and
   `Display` makes its text once, where a person reads it. An operation that can fail returns `Result`; `Option` only
   says a value can be absent.

   ```rust
   #[derive(Debug, thiserror::Error)]
   pub(crate) enum Error {
     #[error("{} cannot be read", path.display())]
     Read { path: PathBuf, source: io::Error },
     #[error("the catalog is not JSON")]
     Parse(#[from] serde_json::Error),
   }
   fn load(path: &Path) -> Result<Catalog, catalog::Error> // not Result<Catalog, String>
   ```

2. A value from a closed set is an enum, also inside an error. A JSON protocol is an enum that serde tags, never a
   `Value` matched by its `"type"`.

   ```rust
   // Invented:
   Err(Retry::UsageLimit { until }) // not Err(format!("usage limit reached|{until}"))
   #[derive(Deserialize)]
   #[serde(tag = "type", rename_all = "snake_case")]
   enum Event { Delta { text: String }, Stop { reason: String } }
   ```

3. A state is one enum, not parallel `Option`s or flags that must agree. A transition that ends a resource drops its
   handle, so a stale job stops when its stop sender drops.

   ```rust
   enum State { Idle(Repl), Answering(Answer), Ended(Fault) }
   // not struct Call { repl: Option<Repl>, answer: Option<Answer>, fault: Option<Fault> }
   ```

4. No `unwrap` or `expect` outside a test: a type holds the invariant, or the caller gets a value to handle. A site
   that truly cannot fail says why in `#[expect(clippy::expect_used, reason = "...")]`.
   `let Some(first) = parts.first() else { return Err(Error::Empty) };`

5. No error is dropped: no `let _ =` of a `Result`, and no `.ok()` that hides a failure the caller must see. When
   an error can be ignored, say what happens to it. An invalid value from a caller, such as an unknown act, is an
   error too, never a silent skip.

   ```rust
   if let Err(no) = fs::remove_file(&stale) { log::warn!("{} stays: {no}", stale.display()); }
   // Invented:
   acts.get(&id).ok_or(Error::Unknown(id))?.cancel(); // not if let Some(act) = acts.get(&id) { act.cancel(); }
   ```

6. The thread of the life and the reactor never block: no `std::thread::sleep`, `block_on` or loop that polls
   `try_wait`; await the child under a timeout. Sync file work on the life's thread is only for a small file that the
   life needs before its next fact.

   ```rust
   match tokio::time::timeout(limit, child.wait()).await { Ok(status) => status?, Err(_) => child.kill().await? }
   ```

7. A function holds one concern and fits on a screen, 60 lines at most. An event loop calls one function per event.
   A sequence written twice is a function.
   `match heard { Heard::Stand(stand) => self.stand(stand), Heard::Reply(reply) => self.reply(reply), ... }`

8. A function of more than 4 parameters takes a struct, as `fn call(request: &Request)`. A tuple of more than 2
   fields that leaves its function is a struct with named fields.

9. One owner for each state, and no `RefCell` (`clippy.toml` refuses it): the other part sends the owner a message,
   or the value moves, or the owner lends `&mut`. No `Rc<Cell<_>>`, no `Mutex` on one thread, no other cell in its
   place. A library callback with no context sends a message to the one owner, as each callback of the window sends
   an input that its one handler drains. Two exceptions stand, each saying why in its code: `Shared` of
   `src/binding.rs`, the one value that host code reaches again while the engine runs it, which N-API checks
   nowhere; and a thread-local `Cell` of a `Copy` setting that one place sets and each reader reads, as the way the
   window's terminal measures a character. Such a cell wraps one inner value, never one cell per field, and lends it
   to a closure that calls no foreign code and polls no future, so a lend cannot re-enter; where host code decides
   the reach, the lend refuses a second one, as `Shared::lend` does. An `Rc` or `Arc` to a value that no part changes
   hides an owner: lend it with `&` first, and keep the pointer only where the value outlives each borrow. A cell that
   the compiler checks, as `qcell` or `ghost-cell`, comes before one checked at run time.

   ```rust
   // Not: let window = Rc::new(RefCell::new(window)); which a nested callback borrowed twice.
   area.on_change(move |cx, text| hand.send(cx.app(), Input::Edited(text.to_owned())));
   app.on_message(move |cx, _: &Due| window.drain(cx.app()));
   ```

10. Borrow before clone: take `&str` and `&T`, look up with a borrowed key, clone only to give ownership away. `&`
    reads and `&mut` writes, so a borrow shows who changes what.
    `fn named(names: &HashMap<String, Id>, name: &str) -> Option<Id> { names.get(name).copied() }`

11. An enum before `dyn` for a closed set of cases, as `enum Transport { Stdio(Child), Sse(Client),
    Streamable(Client) }`; a generic or an associated type where the build chooses one type; a trait with its types
    where the cases grow apart, as `Ear`. `dyn` is only for a value stored with no name for its type. Name the type
    or return `impl Trait`: a `Box` that only hides a type costs an allocation and hides no complexity.

12. Visibility is as small as it can be: `pub` only for the crate API that `src/lib.rs` gives, `pub(crate)` or
    smaller for the rest. An item lives in the deepest scope that uses it: a struct that one function uses is declared
    there.

13. A comment says what the code cannot, as the section Comments of `AGENTS.md` says, and never repeats a name. The
    laws of an ear stand on its public type, not a private closure. `/// A missing file reads as empty, since a new
    record holds no log.` is a comment; `/// Reads the file.` is not.

14. A rule that a lint can hold is a lint in `[workspace.lints]` of `Cargo.toml`, the one workspace, with a debt
    `expect` in each module that breaks it, not a sentence.

15. A block gives its value by its tail: `if` and `match` are expressions, and a long `else if` chain is one
    expression. An early `return` is only a guard at the top of a function. `needless_return` holds the tail.

    ```rust
    fn kind(code: i32) -> Kind {
      match code { 0 => Kind::Done, code if code < 0 => Kind::Killed, _ => Kind::Failed }
    }
    ```

16. A generic parameter that only types one argument is `impl Trait` there, as `async fn heard(reader: impl
    AsyncRead + Unpin)`. A named generic is for a type that two places share, a return type, or a turbofish that a
    caller writes. A lifetime bound stays.

17. Import each item at the top of its file, never in a function, and call it through a path of 2 segments at most
    (`use std::borrow::Cow; Cow::Owned(text)`). Inside an `impl` the type is `Self`. No `dbg!` stays: tell a person
    through the log and a test through its assert. `clippy::absolute_paths` (`absolute-paths-max-segments = 2`) and
    `clippy::use_self` deny the first two in `src/world.rs`, `src/binding.rs` and their modules, and the review holds
    them elsewhere until each module pays them; `clippy::dbg_macro` denies `dbg!`.

18. No `unsafe` unless safe Rust cannot do it: a call of a C, N-API or Windows API, or a host type that only a run
    time check keeps on its thread. First look for a safe call in `std` or in a crate that `Cargo.lock` holds, as
    `rustix::process::geteuid` for `libc::geteuid`. `unsafe_code` denies the rest. A true site is the smallest item
    that holds it, with `#[expect(unsafe_code, reason = "...")]` that says why safe Rust cannot do it, and a
    `// SAFETY:` comment just above each `unsafe`, as `undocumented_unsafe_blocks` requires, which proves each
    precondition of the operation in turn and says nothing of the purpose. A function is `unsafe` only when its body
    does something whose soundness its caller must ensure, never because its result matters to safety.

    ```rust
    #[expect(unsafe_code, reason = "the database of the users is read only through libc")]
    fn named(uid: u32) -> Result<String, TransportError> {
      let mut entry = MaybeUninit::<libc::passwd>::uninit();
      let mut buffer = vec![0 as libc::c_char; 4096];
      let mut found = ptr::null_mut();
      // SAFETY: `entry` and `found` are locals of this frame, so they are valid for writes for the whole call.
      // `buffer` points to `buffer.len()` bytes that the `Vec` owns until the end of this function, and the call
      // writes at most `buffer.len()` bytes there.
      let code = unsafe {
        libc::getpwuid_r(uid, entry.as_mut_ptr(), buffer.as_mut_ptr(), buffer.len(), &raw mut found)
      };
      // ...
    }
    ```

19. A file reads as a newspaper: public and primary items first, then each helper below the first function that
    calls it. A function that grows past rule 7, or that two places repeat, moves to a method of the type that it
    works on, or to a file of its concern, not to the bottom of its old file.

20. A test compares the whole value with `assert_eq!` where it is the same at each run: a struct, an enum, a list, a
    whole message, as `assert_eq!(fault.to_string(), "/tmp/yard/catalog.json cannot be read")`. `contains` is for
    membership in a collection, and for a text that a process makes with parts that change, as a path or a time. A test
    that runs on several systems calls a helper for an API of one system, as a symlink or a signal, and a helper that
    two suites share stands in `tests/common`, since each file of `tests/` is a crate.

21. A shape that furb writes and reads back, as a record, a dump or a cache, keeps its names: they are the contract with
    each file that an earlier life wrote. A later field takes `#[serde(default)]`, a renamed field or variant
    `#[serde(alias = "old")]`, and no such shape takes `#[serde(deny_unknown_fields)]`, since a field of a newer build
    must not fail an older one. A tuple and a tuple variant are positional, so a persisted one never changes its length:
    a shape that can grow is a struct. A change of what a stored value means, with the same names, bumps the version of
    the shape, and a test loads a file of the version before. A config that a person writes may deny an unknown field,
    so a typo fails where the person reads it.

    ```rust
    #[derive(Serialize, Deserialize)]
    struct Spend { dollars: f64, #[serde(default, alias = "count")] answers: u32 }
    ```

22. A feature works on each system that furb ships for. A `#[cfg(unix)]` or `#[cfg(windows)]` holds only the call of
    an API of that system, beside its twin for the others, never a feature that one system lacks. The trait of one
    system that such a block needs, as `std::os::unix::fs::PermissionsExt`, is imported in that block, the one
    exception to rule 17.

    ```rust
    fn runs(info: &Metadata) -> bool {
      #[cfg(unix)]
      {
        use std::os::unix::fs::PermissionsExt;
        info.is_file() && info.permissions().mode() & 0o111 != 0
      }
      #[cfg(not(unix))]
      info.is_file()
    }
    ```

23. A public module is a contract, as `src/furb/engine.pyi` is for the engine, and `src/lib.rs` is the contract of
    the crate. Its own file holds its whole public API and nothing else, as a library header does: it declares each
    public item itself, in reading order, never by a `pub use` of a submodule. The implementation lives in a private
    child module, which reaches the private fields of its types. A public function of the contract only calls a
    `pub(crate)` or `pub(super)` function of that module; a body of one field read or one constructor call stays.
    The contract holds all its docs and laws and links each item to the others, so a reader needs no other file. A
    module that re-exports the items of a submodule takes this shape when a change reshapes it.

    ```rust
    // src/wrap.rs, the contract.
    //! Wrapping: splits a text into lines of one width.
    mod split;
    /// A text to wrap.
    pub struct Wrap<'a> { pub text: &'a str, pub width: NonZeroU32 }
    /// One line of a wrapped text. Fact: its columns are at most the `width` of its [`Wrap`].
    pub struct Line { pub start: usize, pub end: usize }
    /// The lines of `wrap`, in order. Rule: they cover the text with no gap.
    /// Error: a word wider than `width`.
    pub fn lines(wrap: &Wrap) -> Result<Vec<Line>, Error> { split::of(wrap) }
    /// Why a text does not wrap.
    #[derive(Debug, thiserror::Error)]
    pub enum Error {
      #[error("the word at byte {0} is wider than the line")]
      TooWide(usize),
    }
    // src/wrap/split.rs, the implementation.
    use crate::wrap::{Error, Line, Wrap};
    pub(super) fn of(wrap: &Wrap) -> Result<Vec<Line>, Error> { /* ... */ }
    ```

24. The doc comment of a contract states its laws, one statement per line, and links each item that it names with
    `[...]`. Mark the kind of a statement where it helps: rule, fact, error or open question. Keep only what the
    signature and the names do not say, since an agent reads a contract often. A name or a variant that can mean two
    things gets the sentence that says which.

25. The type holds each invariant that it can, so an invalid state does not compile; one that stays at run time is a
    comment and a check, which the contract says. A rule of equality or hashing, such as one for a float, goes on a
    newtype that implements `PartialEq`, `Eq` and `Hash` by it, so each type that holds it derives them. The newtype
    lives in the lowest crate that can own it.

26. Identity is structural: key a map by the value itself, with a derived `Eq` and `Hash`, as
    `HashMap<Name, Act>`, not by a 64-bit hash that two acts can share. A fingerprint replaces a key only at 128 bits
    or more, with the bound on a collision stated.

27. Write a state machine as an async function: its locals are its state, its await points its states, and the order
    of its awaits the protocol, as a host writes an ear with `ear`. A protocol that no function holds is a type whose
    methods take only the messages that it allows at that point, in that order. A channel that carries many messages
    lets any arrive at any time, so use one only where neither form fits.

    ```rust
    async fn handshake(peer: &mut Peer) -> Result<Welcome, Error> { // not struct Handshake { greeted: bool, ... }
      peer.say(Greeting).await?;
      peer.hear::<Welcome>().await
    }
    ```

28. Write async code as free functions and `async fn`, also in a trait. A boxed future (`LocalBoxFuture`,
    `Pin<Box<dyn Future>>`) is a last resort, for a future stored where no type parameter can name it. A future that
    one thread polls needs no `Send` or `Sync`. A new API is async functions, not an enum of events with a function
    that updates a state per event: an event enum is data that crosses a protocol, as a `Frame` of the daemon or the
    input that a window callback sends to its one handler. A life runs on one thread, since its engine is not `Send`,
    so it takes the `!Send` primitives of the crate `unsync` (`oneshot`, `spsc`, `OnceCell`), which allocate less,
    and tokio's only where a value crosses threads. Hold a result that several tasks await in a channel or an
    `unsync::OnceCell`, never a `futures::future::Shared`.

29. Each operation can stop when its future drops, and leaves a consistent state. Name each step that cannot stop,
    such as work that `spawn_blocking` began, which runs to its end when its future drops.

30. Keep the code that changes state apart from the code that reads it. A pure function takes its inputs, gives its
    outputs and changes nothing else, as a view of the life does.

31. Each concept has one home and the fewest entry points. A function with one caller is inlined there, but the
    private function behind a contract item (rule 23) and the function that rule 7 asks for stay.

32. A crate has one purpose and holds only what it needs. A lower crate knows nothing of the crate above it:
    `furb-host` reads the public API of `furb` alone, and `furb-wire` holds what a client links with no engine and no
    daemon. A crate of shared code holds only what more than one crate uses. A program, as `furb-cli` and
    `furb-window`, keeps only the code that wires the crates below it to its shell.

33. Before you write a utility, look for a `std` item or a crate that does it. Before you add a dependency, measure
    what it brings, its build time, its size and its dependencies, and read the code of a small or young crate before
    you pin it. A dependency on git stops the publish of the crate to crates.io.

34. A name says what varies in its scope: a term that every item of a module shares belongs in the path. A binding of
    type `module::Thing` is named `module`, or `thing` inside `module`. One concept keeps one type name across the
    crates, and the path tells the copies apart, never a prefix on each, as the invented `fn told(protocol:
    &protocol::Frame) -> act::Act`, not `fn told(protocol_frame: &protocol::ProtocolFrame) -> act::WireAct`. No lint
    holds this. A name that stands keeps its name: a rename that the change does not need adds noise to the review and
    to `git blame`.

## Where furb keeps its own rule

The rules 15 to 22 come from the guidelines of Monty, the interpreter of the engine. furb keeps its own rule in three
places:

- No docstring on each struct, enum and function: a comment says only what the code cannot, and a public type always
  gets one (rule 13, and Comments in `AGENTS.md`).
- The tests of a package stand in its `tests/suite` and reach it through its public API, as a host does. A test that
  no door reaches stands beside its module as `<module>.test.rs`, and the doc of that module says why.
- No `allow`, with one exception: `#![allow(dead_code, reason = ...)]` at `tests/common/yard.rs:5`, since each suite
  takes the part of the yard that it needs, so an `expect` there fails in the suite that uses each part.

A line of Rust is 100 wide (`rustfmt.toml`). `cargo fmt --all` wraps code and no comment, so wrap each comment to 100
by hand; `cargo xtask comment-width`, which the hooks run, fails on an added comment line past it.
