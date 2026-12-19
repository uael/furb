---
name: rust
description: The bar of the Rust of furb. The rules that each Rust file meets, each with a sample, and the lints that hold them. Read it before you write, change or review a Rust file.
---

# The Rust of furb

Rust here is written as an expert writes it: small, typed, and with one owner for each thing. Simple code is short
code. Do not add a layer, a trait or a type that the code does not need.

The code is indestructible, fast, memory efficient and simple. When speed and readability conflict, readability and simplicity come first. Code that
you write or change does not panic: no
`unwrap`, `expect`, `panic!`, `unreachable!` or index that can fail, but a value that the caller handles or a type
that makes the panic impossible. Each allocation counts: borrow, reuse and move before you clone or collect. Where
many values live and die together and a measure shows the gain, they take an arena on the `Allocator` of the
standard library, stable since Rust 1.100, which the pin of the toolchain holds. Bytes that several holders share or
slice live in `bytes::Bytes`, not in a `Vec<u8>` that each holder copies.

The lints in `[workspace.lints]` of `Cargo.toml`, with `clippy.toml`, hold each
rule that a machine can hold. The rules below that no lint holds are for you and for the review. The skill `rust-docs`
holds the docs that people read.

## The debt

A module that does not meet the lints yet says so at its top, one line for each lint that it breaks:

```rust
#![expect(clippy::let_underscore_must_use, reason = "debt: a let _ drops a value that must be used")]
```

- An `expect` fails when its lint no longer fires. When your change removes the last hit of a lint in a module,
  delete its `expect` in the same change. So the list only gets shorter, and a clean module stays clean.
- Never add a debt `expect` for new code. Write new code to the bar.
- A true exception is an `#[expect(<lint>, reason = "<why>")]` on the item, never an `allow`. An exception that holds
  only for a cfg is a `cfg_attr`, as `#[cfg_attr(not(test), expect(dead_code, reason = "only the tests call it"))]`.
- The gates run clippy on more than one set of features and systems: the hooks on the workspace, and the jobs of the
  crate on macOS, Windows and Linux with the bindings of TypeScript. Run both, then `cargo xtask targets`, which lints
  the code of Linux and of Windows on this machine, all but the addon of N-API on Windows.

  ```sh
  cargo clippy --workspace --all-targets -- -D warnings
  cargo clippy --workspace --all-targets --features furb/typescript -- -D warnings
  ```

## The rules

An example names real items of furb where one fits. An example that shows a shape which furb does not hold starts with
the comment `// Invented:`.

1. An error is an enum of the concern that fails, which `thiserror` derives, never a `String`. `?` converts it. Its
   text is made once, by `Display`, where a person reads it. An operation that can fail returns `Result`: `Option` only
   says that a value can be absent.

   ```rust
   // Not this:
   fn load(path: &Path) -> Result<Catalog, String>
   // This:
   #[derive(Debug, thiserror::Error)]
   pub(crate) enum Error {
     #[error("{} cannot be read", path.display())]
     Read { path: PathBuf, source: io::Error },
     #[error("the catalog is not JSON")]
     Parse(#[from] serde_json::Error),
   }
   fn load(path: &Path) -> Result<Catalog, catalog::Error>
   ```

2. A value from a closed set is an enum, also inside an error. A protocol of JSON is an enum that serde tags, never a
   `Value` that the code matches by its `"type"`.

   ```rust
   // Invented:
   // Not this:
   Err(format!("usage limit reached|{until}"))
   // This:
   Err(Retry::UsageLimit { until })

   #[derive(Deserialize)]
   #[serde(tag = "type", rename_all = "snake_case")]
   enum Event { Delta { text: String }, Stop { reason: String } }
   ```

3. A state is one enum, not parallel `Option`s or flags that must agree. A transition that ends a resource drops its
   handle, so a stale job stops when its stop sender drops.

   ```rust
   // Not this:
   struct Call { repl: Option<Repl>, answer: Option<Answer>, fault: Option<Fault> }
   // This:
   enum State { Idle(Repl), Answering(Answer), Ended(Fault) }
   ```

4. No `unwrap` and no `expect` outside a test. Make a type hold the invariant, or give the caller a value that it
   handles. A site that truly cannot fail says why in an `#[expect(clippy::expect_used, reason = "...")]`.

   ```rust
   let Some(first) = parts.first() else { return Err(Error::Empty) };
   ```

5. No error is dropped. No `let _ =` of a `Result`, and no `.ok()` that hides a failure that the caller must see.
   When an error can be ignored, say what happens to it. A value from a caller that is not valid, such as an unknown
   act, is an error too, never a silent skip.

   ```rust
   // Not this:
   let _ = fs::remove_file(&stale);
   // This:
   if let Err(no) = fs::remove_file(&stale) {
     log::warn!("{} stays: {no}", stale.display());
   }

   // Invented: an unknown act is skipped.
   if let Some(act) = acts.get(&id) {
     act.cancel();
   }
   // This:
   acts.get(&id).ok_or(Error::Unknown(id))?.cancel();
   ```

6. The thread of the life and the reactor never block: no `std::thread::sleep`, no `block_on`, and no loop that polls
   `try_wait`. Await the child under a timeout. Sync file work on the thread of the life is only for a small file that
   the life must have before its next fact.

   ```rust
   match tokio::time::timeout(limit, child.wait()).await {
     Ok(status) => status?,
     Err(_) => child.kill().await?,
   }
   ```

7. A function holds one concern and fits on a screen, 60 lines at most. A loop that dispatches events calls one
   function for each event. A sequence that is written twice is a function.

   ```rust
   match heard {
     Heard::Stand(stand) => self.stand(stand),
     Heard::Reply(reply) => self.reply(reply),
     Heard::Done(done) => self.done(done),
   }
   ```

8. A function of more than 4 parameters takes a struct. A tuple of more than 2 fields that leaves its function is a
   struct with named fields.

   ```rust
   // Not this:
   fn call(model: &str, prompt: &str, tools: &[Tool], effort: Effort, window: u32, stream: bool)
   // This:
   fn call(request: &Request)
   ```

9. One owner for each state, and no `RefCell`. A state that two parts seem to share has
   one owner, and the other part sends it a message, or the value moves between them, or the owner lends `&mut`.
   No `Rc<Cell<_>>`, no `Mutex` on one thread, and no other cell in its place. A callback of a library that takes no
   context sends a message to the one owner, as each callback of the window sends an input that its one handler
   of the app drains. `clippy.toml` refuses `RefCell`. Two places stand apart, each for a reason that its code says:
   `Shared` of `src/binding.rs`, the one value that code of a host reaches again while the engine runs it, which
   N-API checks nowhere; and a thread-local `Cell` of a `Copy` setting that one place sets and each reader reads, as
   the method by which the terminal of the window measures a character. A cell that stays wraps one inner value, never
   one cell on each field, and lends it to a closure that calls no foreign code and polls no future, so a lend cannot
   re-enter. Where code of a host decides the reach, no type rules out a second one, so the lend refuses it, as
   `Shared::lend` does. A shared pointer, `Rc` or `Arc`, to a value that no part changes hides an owner that nobody
   chose: lend it with `&` first, and keep the pointer only where the value outlives each borrow. When a borrow rule
   needs a check, a cell that the compiler checks, as `qcell` or `ghost-cell`, comes before one that checks at run
   time.

   ```rust
   // Not this: the window shared by each callback, which a nested callback borrowed twice.
   let window = Rc::new(RefCell::new(window));
   // This: each callback sends, and the one handler of the app owns the window.
   area.on_change(move |cx, text| hand.send(cx.app(), Input::Edited(text.to_owned())));
   app.on_message(move |cx, _: &Due| window.drain(cx.app()));
   ```

10. Borrow before clone. Take `&str` and `&T`, look up with a borrowed key, and clone only to give ownership away.
    `&` reads and `&mut` writes, so a borrow shows who changes what.

    ```rust
    // Not this:
    fn named(names: &HashMap<String, Id>, name: String) -> Option<Id> { names.get(&name).copied() }
    // This:
    fn named(names: &HashMap<String, Id>, name: &str) -> Option<Id> { names.get(name).copied() }
    ```

11. An enum before `dyn` when the set of cases is closed. A generic or an associated type before `dyn` when the build
    chooses one type. A
    trait with the types that implement it when the cases grow apart, as `Ear` does. `dyn` is only for a value that
    must be stored with no name for its type. Name the type or return `impl Trait`: a `Box` that only hides a type
    costs an allocation and hides no complexity.

    ```rust
    enum Transport { Stdio(Child), Sse(Client), Streamable(Client) }
    ```

12. Visibility is as small as it can be. `pub` is only for the API of the crate, which `src/lib.rs` gives.
    `pub(crate)` or smaller is for the rest. An item lives in the deepest scope that uses it: a struct that one function
    uses is declared in that function.

    ```rust
    pub(crate) async fn listen(folder: &Path) -> Result<Listener, TransportError>
    ```

13. A comment says what the code cannot say, as the section Comments of `AGENTS.md` says. The laws of an ear stand on
    its public type, not on a private closure. No comment says again what a name says.

    ```rust
    // Not this:
    /// Reads the file.
    fn read(path: &Path) -> io::Result<String>
    // This: no comment, or the one fact that a reader would not assume.
    /// A missing file reads as empty, since a new record holds no log.
    fn read(path: &Path) -> io::Result<String>
    ```

14. A rule that a lint can hold is a lint, not a sentence. Add it to `[workspace.lints]` of `Cargo.toml`, the one
    workspace, and give each module that breaks it a debt `expect`, as the section above says.

    ```toml
    [workspace.lints.clippy]
    unwrap_used = "deny"
    ```

15. A block gives its value by its tail: `if` and `match` are expressions, and a long chain of `else if` is one
    expression. An early `return` is only for a guard at the top of a function. `needless_return` holds the tail, and
    the review holds the rest.

    ```rust
    // Not this:
    fn kind(code: i32) -> Kind {
      if code == 0 {
        return Kind::Done;
      }
      if code < 0 {
        return Kind::Killed;
      }
      Kind::Failed
    }
    // This:
    fn kind(code: i32) -> Kind {
      match code {
        0 => Kind::Done,
        code if code < 0 => Kind::Killed,
        _ => Kind::Failed,
      }
    }
    ```

16. A generic parameter that only types one argument is `impl Trait` in that argument. A named generic is for a type
    that two places share, a return type, or a turbofish that a caller writes. A lifetime bound stays.

    ```rust
    // Not this:
    async fn heard<R: AsyncRead + Unpin>(reader: R) -> io::Result<Frame>
    // This:
    async fn heard(reader: impl AsyncRead + Unpin) -> io::Result<Frame>
    ```

17. Each item is imported at the top of its file, never in a function, and is called through a path of 2 segments at
    most. `clippy::absolute_paths`, with
    `absolute-paths-max-segments = 2` in `clippy.toml`, denies a longer path in `src/world.rs`,
    `src/binding.rs` and their modules. The review holds it in the other modules, until they pay it.

    ```rust
    // Not this:
    let name = std::borrow::Cow::Owned(text);
    // This:
    use std::borrow::Cow;
    let name = Cow::Owned(text);
    ```

18. Inside an `impl`, the type is `Self`. `clippy::use_self` denies the name of the type in
    `src/world.rs`, `src/binding.rs` and their modules. The review holds it in the other modules, until
    they pay it.

    ```rust
    // Not this:
    impl Listener {
      fn new(next: Server) -> Listener { Listener { next } }
    }
    // This:
    impl Listener {
      fn new(next: Server) -> Self { Self { next } }
    }
    ```

19. No `dbg!` stays in a change. `clippy::dbg_macro` denies it. Tell a person through the log, and a test through its
    assert.

    ```rust
    // Not this:
    dbg!(&frame);
    // This:
    log::debug!("heard {frame:?}");
    ```

20. No `unsafe` unless safe Rust cannot do it: a call of a C API, of N-API or of Windows, or a type that a host gives
    that only a check at run time keeps on its thread. First look for a safe call in `std` or in a crate that
    `Cargo.lock` holds, as `rustix::process::geteuid` for `libc::geteuid`. The lint `unsafe_code` denies the rest. A
    true site is the smallest item that holds it, with an `#[expect(unsafe_code, reason = "...")]` that says why safe
    Rust cannot do it, and a `// SAFETY:` comment just above each `unsafe`, which `undocumented_unsafe_blocks`
    requires. The comment proves each precondition of the operation, one at a time, and says nothing of the purpose of
    the code. A function is `unsafe` only when its body does something whose soundness its caller must ensure, never
    because its result matters to safety.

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

21. A file reads as a newspaper: its public and primary items first, then each helper below the first function that
    calls it. A function that grows past rule 7, or that two places repeat, moves to a method of the type that it
    works on, or to a file of its concern, not to the bottom of the file that it came from.

    ```rust
    pub(crate) async fn listen(folder: &Path) -> Result<Listener, TransportError> {
      guarded(folder)?;
      let socket = folder.join(SOCKET);
      bounded(&socket)?;
      // ...
    }

    pub(crate) fn guarded(folder: &Path) -> Result<(), TransportError> { /* ... */ }

    fn bounded(socket: &Path) -> Result<(), TransportError> { /* ... */ }
    ```

22. A test compares the whole value with `assert_eq!` where the value is the same at each run: a struct, an enum, a
    list, a whole message. `contains` is for membership in a collection, and for a text that a process makes with
    parts that change, as a path or a time. A test that runs on more than one system calls a helper for an API of one
    system, as a symlink or a signal, and a helper that two suites share stands in `tests/common`, since each file of
    `tests/` is a crate of its own.

    ```rust
    // Not this:
    assert!(fault.to_string().contains("cannot be read"));
    // This:
    assert_eq!(fault.to_string(), "/tmp/yard/catalog.json cannot be read");
    ```

23. A shape that furb writes and reads back, as a record, a dump or a cache, keeps its names: they are the contract
    with each file that a life wrote before. A field that comes later takes `#[serde(default)]`, a field or a variant
    that changes its name takes `#[serde(alias = "old")]`, and `#[serde(deny_unknown_fields)]` never stands on such a
    shape, since a field that a newer build wrote must not fail an older one. A tuple and a tuple variant are
    positional, so a persisted one never changes its length: a shape that can grow is a struct. A change of what a
    stored value means, with the same names, bumps the version of the shape, and a test loads a file of the version
    before. A config that a person writes is not such a shape: it may deny an unknown field, so a typo fails where
    the person reads it.

    ```rust
    #[derive(Serialize, Deserialize)]
    struct Spend {
      dollars: f64,
      #[serde(default, alias = "count")]
      answers: u32,
    }
    ```

24. A feature works on each system that furb ships for. A `#[cfg(unix)]` or `#[cfg(windows)]` holds only the call of
    an API of that system, beside its twin for the other systems, never a feature that one system lacks. The trait of
    one system that such a block needs, as `std::os::unix::fs::PermissionsExt`, is imported in that block, which is
    the one exception to rule 17, since its path does not exist on the other systems.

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

25. A public module is a contract, as `src/furb/engine.pyi` is for the engine: its own file holds its whole public
    API and nothing else, as the header of a library does, and `src/lib.rs` is the contract of the crate. The contract
    declares each public item itself, in reading order, never by a `pub use` of an item of a submodule. The
    implementation lives in a private module, a child of the contract, which reaches the private fields of its types. A
    public function of the contract only calls a `pub(crate)` or `pub(super)` function of that module, so the file
    stays a header. A body that is one field read or one constructor call stays in the contract. The contract holds all
    its docs and all its laws, and links each item to the others, so that a reader needs no other file. A module that
    re-exports the items of a submodule takes this shape when a change reshapes it.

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
    pub fn lines(wrap: &Wrap) -> Result<Vec<Line>, Error> {
      split::of(wrap)
    }

    /// Why a text does not wrap.
    #[derive(Debug, thiserror::Error)]
    pub enum Error {
      #[error("the word at byte {0} is wider than the line")]
      TooWide(usize),
    }

    // src/wrap/split.rs, the implementation.
    use crate::wrap::{Error, Line, Wrap};

    pub(super) fn of(wrap: &Wrap) -> Result<Vec<Line>, Error> {
      // ...
    }
    ```

26. The doc comment of a contract states its laws, one statement on each line, and links each item that it names with
    `[...]`. Mark the kind of a statement where that helps: rule, fact, error or open question. Keep only what the
    signature and the names do not say, since an agent reads a contract often and each word costs. A name or a variant
    that can mean two things gets the sentence that says which one it means.

27. The type holds each invariant that it can, so that an invalid state does not compile. An invariant that stays at run
    time is a comment and a check, and the contract says it. A rule of equality or of hashing, such as one for a float,
    goes on a newtype that implements `PartialEq`, `Eq` and `Hash` by that rule, so each type that holds the newtype
    derives them.
    The newtype lives in the lowest crate that can own it.

28. Identity is structural: key a map by the value itself, with a derived `Eq` and `Hash`. A fingerprint replaces a key
    only at 128 bits or more, with the bound on a collision stated.

    ```rust
    // Not this: two acts with the same 64-bit hash share an entry.
    let seen: HashMap<u64, Act> = HashMap::new();
    // This:
    let seen: HashMap<Name, Act> = HashMap::new();
    ```

29. Write a state machine as an async function: its state is its local variables, its states are its await points, and
    the order of its awaits is the protocol. A host writes an ear so, with `ear`. A protocol that no function holds is a
    type whose methods take only the messages that the protocol allows at that point, in that order. A channel that
    carries many messages lets any message arrive at any time, so no type holds the order of the protocol: use one only
    where neither form fits.

    ```rust
    // Not this: flags say where the exchange stands.
    struct Handshake { greeted: bool, welcomed: bool }
    // This: the order of the awaits is the order of the protocol.
    async fn handshake(peer: &mut Peer) -> Result<Welcome, Error> {
      peer.say(Greeting).await?;
      peer.hear::<Welcome>().await
    }
    ```

30. Write async code as free functions and `async fn`, also in a trait. A boxed future (`LocalBoxFuture`,
    `Pin<Box<dyn Future>>`) is a last resort, for a future that is stored where no type parameter can name it. A future
    that one thread polls needs no `Send` and no `Sync`. A new API is async functions, not an enum of events with a
    function that updates a state by each event: an enum of events is data that crosses a protocol, as a `Frame` of
    the daemon, or the input that a callback of the window sends to its one handler. A life runs on one thread, since its engine is not `Send`, so
    it takes the primitives of the crate `unsync` (`oneshot`, `spsc`, `OnceCell`), which are `!Send` and allocate less,
    and those of tokio only where a value crosses threads. Hold a result that several tasks wait for in a channel or an
    `unsync::OnceCell`, never in a `futures::future::Shared`.

31. Each operation can stop when its future drops, and it leaves a consistent state. Name each step that cannot stop,
    such as work that `spawn_blocking` began, which runs to its end when its future drops.

32. Keep the code that changes state apart from the code that reads it. A pure function takes its inputs, gives its
    outputs and changes nothing else, as a view of the life does: it reads the facts and makes nothing.

33. Each concept has one home and the fewest entry points. A function that has one caller is inlined into that caller,
    but the private function behind an item of a contract (rule 25) and the function that rule 7 asks for stay.

34. A crate has one purpose, and it holds only what that purpose needs. A lower crate knows nothing of the crate above
    it: `furb-host` reads the public API of `furb` alone, and `furb-wire` holds what a client links with no engine and
    no daemon. A crate of shared code holds only what more than one crate uses. A program, as `furb-cli` and
    `furb-window`, keeps only the code that wires the crates below it to its shell.

35. Before you write a utility, look for a `std` item or a crate that does it. Before you add a dependency, measure
    what it brings, its build time, its size and its own dependencies, and read the code of a small or young crate
    before you pin it. A dependency that stands on git stops the publish of the crate to crates.io.

36. A name says what varies in its scope. A term that every item of a module shares belongs in the path, not in the
    name. A binding of type `module::Thing` is named `module`, unless the code stands inside `module`, where it is named
    `thing`. One concept keeps one type name across the crates, and the path tells the copies apart, never a prefix on
    each copy. No lint holds this, since clippy sees the name or the type, never both. A name that stands keeps its
    name: a rename that the change does not need adds noise to the review and to `git blame`.

    ```rust
    // Not this: the name says twice what the type says, and each copy of the type has its own prefix.
    // Invented:
    fn told(protocol_frame: &protocol::ProtocolFrame) -> act::WireAct
    // This: the binding takes the name of the module, and the path tells the copies of a type apart.
    fn told(protocol: &protocol::Frame) -> act::Act
    ```

## Where furb keeps its own rule

The rules 15 to 24 come from the guidelines of Monty, the interpreter that the engine runs in. Furb keeps its own rule
in three places:

- A docstring is not on each struct, enum and function. The section Comments of `AGENTS.md` rules: a comment says
  only what the code cannot say, and a public type always gets one (rule 13).
- The tests of a package stand in its `tests/suite` and reach it through its public API, as a host does. A test that
  no door reaches stands beside its module as `<module>.test.rs`, and the doc of that module says why.
- An `allow` is never written, with one true exception: `#![allow(dead_code, reason = ...)]` at
  `tests/common/yard.rs:5`. Each suite of `tests/` takes the part of the yard that it needs, so an `expect` there
  fails in the suite that uses each part.

The width of a line of Rust is 100, as `rustfmt.toml` says. `cargo fmt --all` writes it for code and wraps no
comment, so wrap each comment that you write to 100 by hand. `cargo xtask comment-width`, which the hooks run, fails on
a comment line that your change adds past it.
