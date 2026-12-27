---
name: rust-state
description: Use before you design or change state in Rust, such as a new field, flag, enum, map, id or handle, a step that must survive a kill, or when the borrow checker refuses and a cell, a clone or a lock looks like the way out.
---

# State and its owner

Most faults of a session are faults of state: two values that must agree and do not, a change made by half, an event that comes late, a thing done twice after a kill. The shape of the state decides which of them can exist. So settle the shape first, on paper, in this order.

## 1. Where does it live?

| What is it | Its home |
|---|---|
| It must outlive a kill | A row of the log or a file, written before anything acts on it. The field in memory is a copy that a start makes again |
| It follows from something else | A function. A stored copy drifts from its source |
| It matters only while one piece of work runs | A local of the `async fn` that does the work: its awaits are its states. See `rust-futures` |
| All read it and nobody changes it | A borrow of a value that lives longer than all of them. When it is replaced while they live, as the settings, its owner sends the new one |
| One part changes it | A private field of that part, which lends `&mut` or offers one function for each change |

Before you add a field, look at the ones beside it. A struct with many fields that each method may change is one large variable: every method must know all of them, and nobody can say what holds between two calls. Then cut it by life: what is born together and ends together is one object with an owner of its own.

`Stand::rests` is a function and no field. And that a session steps is said once, by where its Python is, which `Phase` in `crates/furb-daemon/src/core.rs` holds:

```rust
pub(crate) fn rests(&self) -> bool { self.open.is_empty() && self.outbox.is_empty() }
```

## 2. Which values can it have?

Write the cases that can happen, then the type that has those and no other. Count: flags and `Option`s multiply, an enum adds.

```rust
// Bad: eight states, of which three can be. Each reader must know that gone means ended, and that a halt of one that ended says nothing.
struct Session { ended: bool, gone: bool, halted: bool }

// Good: the three that can be. They are in order, so "is over" is one comparison, and a fourth case does not compile until each match names it.
#[derive(Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Stand { Lives, Ended, Gone }
fn ended(&self) -> bool { self.stand > Stand::Lives }
```

- What belongs to one case stands in that case, as in `Phase::Halted { why, at }`: nobody can read why one stands that goes on.
- Two `Option`s that are both there or both not are one `Option` of a struct. `Body` holds all that a session at work needs, so `body: None` says at once that there is no Python, no open log and no clock.
- A fact stands at the thing that it tells of, and once. Two asks wait for one check, whose first run failed:

  ```rust
  struct Ask { key: u64, name: String, failed: bool }        // Bad: each ask has a copy, each reader asks `any`, and one that comes later has another answer
  enum Turn { First, Second }                                // Good: the run has its turn, and the asks only say who hears its end
  struct Run { name: String, turn: Turn, hears: Vec<u64> }
  ```
- An enum also names what a value means. `Whom::Face` and `Whom::Call` both say who wants an answer, and it reaches each by another way.
- An empty text, a 0 or a -1 that means "none" is an `Option` that nobody checks.
- Parse once where it enters, into the type that needs no second look: `serve` in `crates/furb-daemon/src/faces.rs` turns the JSON of a face into a `Line`, and nothing behind it reads JSON. A text that is built to be taken apart later, as `"done " + call` for a key or `"wrote "` before a number, is an enum that nobody declared.

## 3. Who may change it, and when?

Let the value itself be the permission. A sandbox takes one step at a time. A flag says so and is forgotten on one path. A value that is away cannot be used:

```rust
// Bad: each way out of a step must set it back, also the one that fails.
if !self.stepping { self.stepping = true; step(&mut self.sandbox, event) }

// Good: the step takes the body along, so no second one can begin. It comes home in `Happened::Stepped`, and a fault drops it there.
let body = if let Phase::Ready { body, .. } = mem::replace(&mut one.phase, Phase::Busy) { body } else { None };
self.acts.push(Act::Step { info: one.info.clone(), stand: one.stand.clone(), body, came: mem::take(&mut one.inbox), first });
```

- The change is one plain `fn` with no `await`, so no drop of a future leaves half of it. It takes what happened and the time as values, and gives what must follow as values, as `Core::happens` hears and `Core::acts` gives. So a test plays any order of events with no process and no clock.
- What can fail comes first, then the commit, then the fields, then the effects. `crates/furb-daemon/src/work.rs` checks the answer, records the event with its calls in one transaction, changes the session, and only then gives what the calls ask. In short:

```rust
let said = body.sandbox.step(now, row, &event)?;                 // refused: nothing has changed
body.log.record(steps, &serde_json::to_string(&stand)?, sync)?;  // the disk holds all of it, or none
gives.stand = stand;                                             // cannot fail
gives.todo.extend(calls);                                        // a kill here loses nothing: the next start finds them open
```

- A thread that must ask whether it may still go on gets no shared flag. The owner holds an `Arc<()>` as the right and lends a `Weak` of it: to drop the right is the stop, and `strong_count() == 0` hears it.
- A stop is two facts. The mark `stop` in the folder of a job says that it was asked, and the call stays open until nothing of it runs. With one fact, a stop that a kill meets half way is either lost or told too early.

### A token for an order that must not break

When a later step is right only after an earlier one, the earlier one gives a value that the later one takes, with the data that it permits. So the commit gives an `Open` for each call that the world must do, and who starts it takes that by value. Who has committed nothing has nothing to hand in, once nobody else can make or copy an `Open`. The daemon of now holds this order by the log itself: `Act::Start` names a row, and `Job::run` reads the call from there, so one that no commit holds is not found. This is the seal, and where you meet such a type without it, add it:

```rust
/// A call that the log holds. Only the commit makes one.
#[must_use]
#[non_exhaustive]                    // no other crate can write `Open { .. }`. Inside of one crate take a private field in a module of its own
pub struct Open { pub name: String, pub said: String }   // no Clone, no Default: each would make a second one

fn start(&mut self, open: Open) { let Open { name, said, .. } = open; }
```

A token proves "not before" and "not twice". It never proves "surely": a `?`, a drop or a path that forgets it loses it, and `#[must_use]` is silent once it has a name. So what must surely happen stands as a row that the next start finds.

Keep a proof that must stay as a `compile_fail` doc test, beside a twin that compiles and differs in that one place.

## 4. The borrow checker refuses

It tells you that two parts hold one value. Take the first way that fits. No step is a `RefCell`, a `Cell`, a `Mutex` or a `clone()` that only makes it quiet: each moves the fault to run time.

1. **Take less.** A method on `&mut self` borrows all fields. Give it the ones that it needs. A closure borrows only the fields that it names.
2. **End the borrow.** Bind the number or the name that you need before the change: `let row = one.stand.row;`.
3. **Take it out.** `for (event, cuts) in mem::take(&mut self.queue)` owns the list while its body calls `&mut self`, and puts back what stays. Look at each way out of the loop: a `?` in it drops the rest.
4. **Say it to its owner.** One agent cannot reach another one, so it sends to the one that knows both. Between two futures this is a queue, between two plain functions the return value. This ends most rings between two parts, and it is what makes each testable.
5. **Name it.** Store a key and let the owner look it up: a call holds `client: u64`, never a reference to a client.
6. **Two of one list** come from `split_at_mut` or `get_disjoint_mut`.

7. **When a graph must be shared and changed**, and none of the above fits, separate the right to look inside from the references: cells that open only with a token, of which there is one. Who has `&mut` of the token may change any cell, who has `&` may read, and the compiler checks it. The table says which one.

   | What you have | Take | What proves the token |
   |---|---|---|
   | One graph in one scope | `ghost-cell`, or `LCell` of `qcell` | A lifetime of its own. A wrong token does not compile |
   | One owner for each type, for the life of the thread | `TLCell` of `qcell` | The type. A second owner is refused when it is made |
   | Owners that come and go | `QCell` of `qcell` | An id that is compared at each access |
   | An index or a handle that belongs to one arena | `generativity` | A lifetime. It proves where the handle comes from, not that the place still lives |

   It costs each reader a type with a lifetime or an owner that goes through every call, so it stands after the six ways above. It does not reach across an `await`. Prove a new one with a `compile_fail` test for a wrong token and one for two writers.

An `Rc` says that nobody knows who ends the value, and a map of `Rc` says that two parts believe they own its entries. Look for the owner first: a future of the pool borrows from the root what never changes, as `&Interpreter`, and one object that reads and writes a stream borrows the stream from itself. What is left is a value that never changes and outlives the one that made it. Say so in one line where it is declared. `Arc` is for what goes to a thread that blocks.

## 5. Names that outlive the thing

A key can come back after the thing has gone: the end of a send for a client that left, the end of a command that was stopped.
- Never give a name twice. A call is named by its row in the log, and a face by a counter that only grows, so what comes late finds nothing and is passed over: `let Some(face) = self.faces.get_mut(&id) else { return };`.
- When places are used again, the key holds the place and how often it was given away, and a lookup compares both. A pool of which nobody outside holds a place needs no such key.
- A key from outside comes twice after a lost answer. `Log::holds` finds the event of a key that the log holds, so the second one gets the receipt of the first and changes nothing. Other words under that key are lost.
- What remembers each key that ever ended grows with the past. Ask the log, which holds them anyway, or say until when a key can come back and forget it then.

For a graph, one `Vec` owns the nodes and a typed index names one. A brand by lifetime comes only when an index of one graph could reach another one and both live in one function.

## 6. Walk each state against each event

Before you write the body, take each state in turn with: the same event again, two at once, a stop, a failure, a late end, the owner goes, a kill before and after the commit, a thousand of them. Each pair without an answer is a fault that somebody finds later. So it went for one that was saving the pages of an agent, in an older daemon:

| While a save runs | What holds |
|---|---|
| 32 more events come | `save` gives up at once, and the first step after the end of this one begins the next |
| It fails | The agent goes on. `prints` is cleared, so the next save takes each page and trusts nothing |
| The agent ends | Its memory must go, but this save would bring it back. So `finish` leaves it, and `Done::Saved` removes it |
| Its folder must go | `Host::follow` waits until no save runs |
| It wakes from an earlier moment | The snapshot is told `saves`, since soon another memory stands there than the one that it opens from |
| A kill | The save wrote a clone and gave it its name in one step, so the old one or the new one stands |

Four of the six answers are a line of code that nobody writes from the good case alone. Put the walk into the test: enumerate the orders up to a bound, as the skill `testing` says.

A start is an event too, and the past that it reads can be wrong: a damaged file, an older build, two writers. Hold each entry against the state that the ones before it made. The first that cannot follow ends the start and is named, as a session stands when its past gives other calls than its log holds. A start that takes what comes builds a state that never was, with no sign.

```rust
fn after(past: impl IntoIterator<Item = Entry>) -> Result<Queue, Entry> {
  let mut queue = Queue::default();
  for entry in past {
    if !queue.apply(&entry) { return Err(entry); }     // `apply` says no and changes nothing. The live loop asserts the same yes
  }
  Ok(queue)
}
```

One case cuts the life after each entry, not after one that you picked, and ends it from there:

```rust
let whole = life(&[], &asks, usize::MAX);              // each entry, with room for all
for room in 0..whole.len() {
  let mut kept = life(&[], &asks, room);               // the disk refuses entry `room`, and the loop ends there
  kept.extend(life(&kept, &[], usize::MAX));           // the next start gets no ask again
  assert_eq!(ends(&kept), taken(&kept), "cut before entry {room}");
}
```

## Before you call it done

- Name the classes that the shape leaves no place for, and those that stay possible with what holds each.
- Take each list, map and set: who takes out of it, and when? What only grows needs a bound.
- For each field: who changes it, and what goes wrong when it is stale? A field with two writers has none.
- For each value that is compared to see a change: does something in it change by itself, such as a path, a time or a number of a build? Take that out, or each look finds a change that is none.
- Take each `bool`, `Option` and pair of maps with the same keys once more: is it a case of an enum, or one map of a struct?
