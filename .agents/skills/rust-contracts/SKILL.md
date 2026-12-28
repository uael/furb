---
name: rust-contracts
description: Use before you write or change what a Rust crate or module offers, such as a lib.rs, a pub item, a signature or a name that others call, and before you write or review any doc comment, `//!` head or comment in Rust.
---

# Contracts and their words

A contract is the file from which a stranger uses a crate and never opens the rest. It holds each public item, its words, and each promise that ties them, in the order in which one reads.
It pays three times. A person learns eight crates from eight files. Two agents work on both sides of one contract and need no word between them. And who changes the inside knows what he must keep, since all of it stands in one place.
So write it first, and change it before the code behind it, never after.

## Where things stand

- `lib.rs` is the contract of its crate, and the file of a `pub mod` is one too. Each public type, function and trait stands there itself, as in a C header. No `pub use` brings one from a module of the crate, since the reader would have to follow it. A type of a lower crate that stands in a signature, as `Fault`, is passed on.
- A public function there only calls the private module that does the work. A body that reads one field or builds one value stays.
- The private module is a child of the contract, so it reaches the private fields of a contract type. Never widen a field for it.
- What only its maker must know stands in the private module. What no other crate uses is not public.
- A crate has one job, which its name says. Cut where a reader would need two subjects at once, never by size alone, and keep them few: each new one is a file more to know. They depend on each other in one direction. When two need each other, the type that they share belongs to the lower one.
- A module becomes a crate with its file as it stands, so that git follows it and an open branch still merges: the contract holds `pub struct Interpreter(host::Interpreter)`, and each of its methods calls the one of the same name in there. `contracts.py --uses <file>`, beside this text, tells what a module must offer.

## Which promise goes where

Take each promise to the first place that can hold it. Words are the last one, since nothing fails when they become false.
1. **The signature.** `Option<Pid>` says "there may be none", `self` by value says "once", `&mut self` says "alone", a private field says "only by us".
2. **A name.** Follow `std`, so that a reader knows the cost and the ending before he reads a word:

   | The name | What a reader expects of it |
   |---|---|
   | `as_x` | A borrow, for nothing |
   | `to_x` | A new value, for a copy |
   | `into_x` | It takes the value along |
   | `try_x` | It gives up at once, and says so |
   | `is_x`, `has_x` | A `bool` |
   | a noun, `name()` | A look at what stands there. It changes nothing |
   | a verb, `record()` | It does something |

   A function that does something is named by a verb that a stranger would search for. A participle leaves open whether it asks, waits or acts: `held`, which the examples below show as it stands, takes a lock or gives up, and `try_lock` would say so. One thing has one word in all crates, so search the contracts for the word that stands already.
3. **A check when it compiles**: `const _: () = assert!(size_of::<End>() == 8);`, or a `compile_fail` doc test beside its twin that compiles.
4. **The doc comment**, for all that is left.

## What a doc comment answers

What a caller asks, in his order. The first sentence stands alone, since lists show only that one. Then come the parts that this item has. Leave out each one that it has not:

| Part | Say it when | Example |
|---|---|---|
| What it is for | always | "Makes the folder of a job, with each of `files` in it by its name." |
| What must be true before, and what is true after | the types do not say it | "Hold the lock of the session first: two loops on one log would each do what is open." |
| What it leaves out | a reader would take it for granted | "It does not reach what a command left behind when it ended." |
| A failure | the caller can do something about it, or something is left half done | "It gives up when five supervisors in a row were killed, and a part of the command may then still run." |
| What goes on | it waits, and who waits can be gone before the end | "The job goes on when nobody waits for it, and the next call waits for it again." |
| A panic | it can | under `# Panics`, with the condition |
| The cost | it is not what the name lets one expect: a copy of all, a full sync, a wait for a lock | "It takes seconds on a fresh machine." |
| `# Safety` | it is `unsafe` | each condition as one that the caller can check |

An error that only says that the disk failed needs no word: `Result` says so. The head of a contract holds what no single item can: what the crate is for, the order in which one calls its parts, the promises that span several items, and the format of a file or a line that others read.

```rust
/// Takes a path and tries to lock the file. Returns Ok(Some(file)) if successful, None otherwise.   // Bad: the signature again
pub fn held(path: &Path) -> io::Result<Option<File>>

/// Takes the lock of the file at `path`, which is made when it is missing. It gives nothing while another process holds it.
///
/// The lock ends with the last copy of the file that this gives, so also with each process that got one.   // Good: the fact that bites
pub fn held(path: &Path) -> io::Result<Option<File>>
```

```rust
/// Runs the job in `folder` and waits for its end.                                             // Bad: and when furb ends before it?
pub fn run(folder: &Path, supervisor: &Supervisor) -> io::Result<End>

/// Runs the job in `folder` and waits for its end, or only waits when it runs already.
///
/// It goes on when nobody waits any more, as after a kill of furb, and the next call gives the same end.   // Good
pub fn run(folder: &Path, supervisor: &Supervisor) -> io::Result<End>
```

A type says what a value of it stands for and what is always true of it. A field says what its name and type leave open: the unit, who sets it, what none means. A case of an enum says when it comes about, not its name again. When a field has nothing left to say, its name is right, and no line stands over it.

## What is too much

Take away each sentence whose loss costs no reader anything:
- the signature, the name or the types in words;
- how it is done inside. The next change makes that false, and a caller who relies on it is a fault of the contract. The cost is no secret, the way is;
- the same promise in a second place: say it once where it belongs, and link there;
- history, a plan, a person, a number of a ticket, a comparison with how it was;
- a word of caution with no case behind it, a word such as "simply", "robust" or "efficiently", and "note that";
- an example that shows a call which the signature shows already. An example earns its place by an order of calls, by a refusal, or by a value that nobody guesses.

A comment inside a body gives a reason that the code cannot show: why this order, why not the way that looks simpler, which fact of the system forces it. When a comment says what the next line does, give the line a better name and take the comment out.

## How it reads

- Common words, one idea in a sentence, the subject first. Join two facts with "because", "so" or "but" where one explains the other. A row of short sentences of one shape reads as made by a machine, and a sentence of five clauses is read by nobody.
- The third person says what an item does: "Gives", "Waits", "Keeps". "You" is for a duty of the caller.
- Say the case that holds, before the exception.
- A first name for a concept, then the same word for ever. Define it once, at the item to which it belongs, and link to it.
- Link each item that you name. `cargo doc --no-deps` refuses a dead link, and `cargo test --doc` runs each example.

## What a machine holds, and what it cannot

The lints of `Cargo.toml` hold that the first sentence is short (`too_long_first_doc_paragraph`), and that nothing is public which nobody can reach or name (`unreachable_pub`, `unnameable_types`). `uv run -q --no-project .agents/skills/rust-contracts/contracts.py` holds the rules on `pub`, on `pub use`, on bodies and on unused items. No lint asks for words over each public item (84; `missing_docs` 40: it brought `/// When.` over `at` back), so look yourself whether a type or a function lacks them. It also reads the words, and refuses two things: a comment that adds no word to its item, and one longer than its place permits. The bounds stand in it as `LONGEST`. It is red by now, since `furb-log` and `furb-daemon` do work in their `lib.rs`: hold the lines of your own change against it. Words count in the bound on the lines as code does, and still never cut a promise to save a line. When a comment is too long, one of these is true: two items hide in one, the type should hold the promise, the inside leaks out, or the promise belongs to the head.
The length of an item goes by its kind and stands just over the longest of today (86; one total for all crates 62), so lower it when that one gets shorter. `# Errors` at each `Result` (30) would say 87 times that the disk can fail.

Whether the words are true and enough no machine will see. So before you call a contract done:
1. Read each sentence against the code, and name the line that makes it true.
2. Give a fresh agent the contract alone, and no other file. Ask it three things: write the call for a task that a real caller has, say what happens when it fails, when it is dropped and when it is called twice, and name each sentence that it did not need. A wrong answer is a missing promise. A question is one too.
