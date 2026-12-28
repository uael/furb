---
name: rust-state
description: Use before you design or change state in Rust, such as a new field, flag, enum, map, id or handle, a step that must survive a kill, or when the borrow checker refuses and a cell, a clone or a lock looks like the way out.
---

# State and its owner

Most faults of a session are faults of state: two values that must agree and do not, a change made by half, an event that comes late, a thing done twice after a kill. So settle the shape first, in this order.

## 1. Where does it live?

| What is it | Its home |
|---|---|
| It must outlive a kill | A row of the log or a file, written before anything acts on it. The field in memory is a copy that a start makes again |
| It follows from something else | A function, as `Stand::rests`. A stored copy drifts from its source |
| It matters only while one piece of work runs | A local of the function that does the work: the line where it waits is its state |
| All read it and nobody changes it | A borrow of a value that lives longer. When it is replaced meanwhile, as the settings, its owner sends the new one |
| One part changes it | A private field of that part, with one function for each change |

A struct with many fields that each method may change is one large variable. Cut it by life: what is born together and ends together is one object with an owner of its own.

## 2. Which values can it have?

- What belongs to one case stands in that case, as in `Phase::Halted { why, at }` of `crates/furb-daemon/src/core.rs`.
- A fact stands once, at the thing that it tells of. When two asks wait for one run, its state is a field of the run.

## 3. Who may change it, and when?

- Let the value itself be the permission, and no flag. A session steps once at a time, since `Act::Step` takes its `Body` along and `Happened::Stepped` brings it back.
- A change is one plain `fn` that waits for nothing. It takes what happened and the time as values, and gives what must follow as values, as `Core::happens` and `Core::acts` do. So a test plays any order of events with no process and no clock.
- What can fail comes first, then the commit, then the fields, then the effects, as in `commit` of `crates/furb-daemon/src/work.rs`. A kill behind the commit loses nothing, since the next start finds the calls open.
- A thread that must ask whether it may still go on gets no shared flag. The owner holds an `Arc<()>` and lends a `Weak` of it: to drop the first is the stop, and `strong_count() == 0` hears it.
- A stop is two facts: that it was asked, and that nothing of the work runs any more. With one fact, a stop that a kill meets half way is either lost or told too early.

When a later step is right only after an earlier one, the earlier one gives a token that the later one takes by value, with the data that it permits.
- Seal it: `#[must_use]`, no `Clone`, no `Default`, `#[non_exhaustive]` against other crates, and within one crate a private field in a module of its own.
- A token proves "not before" and "not twice", and never "surely", since a `?` or a drop loses it. What must surely happen stands as a row that the next start finds.
- The daemon holds this order by the log itself: `Act::Start` names a row, and `Job` reads the call from there, so one that no commit holds is not found.

## 4. The borrow checker refuses

It tells you that two parts hold one value. A `RefCell`, a `Cell`, a `Mutex` or a `clone()` that only makes it quiet moves the fault to run time, so none of them is a way. Take the first that fits:

1. **Take less, or end the borrow** before the change.
2. **Take it out**, by `mem::take`. Look at each way out of the loop: a `?` in it drops the rest.
3. **Say it to its owner.** Between two threads this is a channel, between two plain functions the return value.
4. **Name it.** Store a key and let the owner look it up, as `Whom::Face` holds a number and no reference.
5. **When a graph must be shared and changed**, take cells that open only with a token, of which there is one, so that the compiler checks who writes:

   | What you have | Take |
   |---|---|
   | One graph in one scope | `ghost-cell`, or `LCell` of `qcell` |
   | One owner for each type, for the life of the thread | `TLCell` of `qcell` |
   | Owners that come and go | `QCell` of `qcell`, which compares an id at each access |
   | An index that belongs to one arena | `generativity`. It proves where the index comes from, not that the place still lives |

   It costs each reader a type that goes through every call. Prove a new one with a `compile_fail` test for a wrong token and one for two writers.

An `Rc` says that nobody knows who ends the value: look for the owner first. What is left is a value that never changes and outlives the one that made it. Say so in one line where it is declared.

## 5. Names that outlive the thing

- Never give a name twice. A call is named by its row in the log, and a face by a counter that only grows, so what comes late finds nothing and is passed over.
- A key from outside comes twice after a lost answer. `Log::holds` finds the event of that key, so the second one gets the receipt of the first and changes nothing. Other words under that key are lost.
- A memory of each key that ever ended grows with the past. Ask the log, or say until when a key can come back and forget it then.

## 6. Walk each state against each event

Before you write the body, take each state with: the same event again, two at once, a stop, a failure, a late end, the owner goes, a kill before and after the commit, a thousand of them. Each pair without an answer is a fault that somebody finds later.

A start is an event too, and the past that it reads can be wrong: a damaged file, an older build, two writers. Hold each entry against the state that the ones before it made. The first that cannot follow ends the start and is named.

## Before you call it done

- Take each list, map and set: who takes out of it, and when? What only grows needs a bound.
- For each field: who changes it, and what goes wrong when it is stale? A field with two writers has none.
- For each value that is compared to see a change: does something in it change by itself, such as a path, a time or a number of a build? Take that out, or each look finds a change that is none.
