---
name: rust-io
description: Use before you write or review Rust that starts, stops or waits for a process, or that reads, writes, replaces or locks a file, a folder or a socket, and wherever a kill, a full disk or a second process at the same moment matters.
---

# The edge of the process

Inside of the process a rule can be a type. Outside, all can fail, stand half done, happen twice, or belong to a stranger by the time that you look.
So ask three things of each effect: **what stands after a kill at this line, who does the same at the same moment, and how does the next process know that it happened?**
A kill is the only end that the daemon has, so there is no orderly end to rely on. `job::stop_all` ends the jobs of a folder. How a future waits for these things is in `rust-futures`.

## 1. An effect that a kill can cut

Write the kills down as a table before the code. This is the one of a job, a command that outlives the daemon that asked for it:

| A kill after | What stands | What the next one does |
|---|---|---|
| Half of the files of the folder | A folder with the ending `.new`, which nobody opens | Removes it, and makes it again |
| The rename of the folder | A job with no `claim` | Starts a supervisor. Nothing ran yet |
| The supervisor wrote its id into `claim` | Perhaps a command | Starts another one, which begins nothing and waits until the command that `claim` names is gone |
| The command wrote its id beside it | A command that runs | The same, and a stop finds its group by that id |
| The mark `stop` | A stop that nobody did yet | A supervisor reads the mark at its next look |
| The command ended, no `end` yet | A free lock with no `end` | One more supervisor, which finds nothing alive and writes `How::Lost` |
| `end` | The whole answer | Reads it, as often as it is asked |

What makes each row short:
- **A thing appears whole or not at all.** Make it under another name and rename it. For a file `files::replace` does this: a new file in the same folder, `sync_all`, `rename`, `sync_all` of the folder. The two `sync_all` are the cost, some 5 ms on a quiet Mac and 70 to 130 on a busy one, and the size is none of it: 63 KB and 145 KB took the same. So put what changes together into one file, and let no key wait for it.
- On macOS a write into a file that another thread syncs at that moment waits for the disk: 55 % of such writes, against 13 % with no sync. So a sync on another thread does not free a loop that goes on writing into that file: let what writes there wait for the end of the sync, and serve the others.
- **The intent stands before the act, the end after it**: the row with its calls before the job, `claim` before the command, `stop` before anything ends, `end` last. When an answer is lost, the effect can stand, so the next process looks for it under a name that it computes again, before it repeats anything.
- **Who acts writes who he is, himself.** The command writes its own id between its birth and its program. When its parent writes it after the start, a kill between the two leaves a command that nobody can find.
- **"I do not know" is an answer.** `How::Lost` says so. A guess of 0 would tell the model that its command worked.

**Effects that must all happen are each tried.** A `?` in a loop over stops, closes or removals leaves the rest undone, and one bad folder keeps every other command alive:

```rust
for folder in &folders { stop(folder)?; }                                  // Bad: the third is never asked when the second fails

let mut first = Ok(());                                                     // Good: each is asked, and the first fault is told at the end
for folder in &folders { first = first.and(stop(folder)); }
```

The same holds for `try_join!`, which drops the others at the first error.

## 2. Processes

```rust
// Bad: it ends the leader alone, its children go on and hold its output, and nobody hears that it failed.
child.kill().ok();

// Good: the group, first asked and then ended, and who is gone already is no fault.
signalled(leader, Signal::TERM)?;
let ended = timeout(GRACE, wait.as_mut()).await;
signalled(leader, Signal::KILL)?;
```

- A command leads a process group, and `rustix` signals the group. A leader that ends by itself leaves the rest of its group alive, so look at the group after its end too.
- The number of a group is its own while one of its processes lives or its leader is not reaped. After that it can go to a stranger. So signal before you reap, and signal a number out of a file only when the birth that stands beside it is that of the process with this number now. A lock proves less: a new holder has it before it writes its own number.
- On macOS a process that forks at that moment can escape one signal: signal again, up to a bound, until the system refuses. A group where only ended processes are left answers `EPERM` there, and one that is gone answers `ESRCH`.
- What must outlive the daemon is a job: a folder made whole, and a supervisor, `furb keep <folder>`, in a session of its own by `setsid`. The daemon waits for its lock and reads `end`, so a new daemon hears the end as well.
- Where a future waits for a child, use `compio::process::Command`. `wait` takes the `Child` by value, so take its `id` first. A `Child` that drops runs on, and one that nobody waits for stays as a zombie, also one whose end is asked for only minutes later: a thread waits for it from its start. `ps -axo pid,ppid,stat,lstart,ucomm` still gives the name and the birth of one: births at the minutes of landings showed a server that keeps its children over an `exec`.
- What a command writes goes to a file. A full pipe that nobody reads stops the child, one that a grandchild holds stays open after the child, and none outlives the daemon.
- When pipes it must be, both are read at once, and who stops at a bound on one ends the group before it waits for the other: a child that is stuck at a full stdout keeps its stderr open, so a program that floods took all of its 10 seconds.
- A command gets each part as a word of its own. A text that goes through a shell is a program that somebody else writes.
- A command can write until the disk is full. Bound it, and look at the room of the disk too, since others fill it as well.

## 3. Who else does it: locks

```rust
// Bad: two that start at once both find nothing. After a kill the file stays, and later its number is a stranger's.
if !path.exists() { replace(&path, &process::id().to_le_bytes())?; serve() }

// Good: the system gives it to one, and takes it back when that one dies, however he dies.
let Some(lock) = held(&path)? else { return Ok(()) };
```

- The lock is on the open file and not on its path. So nobody replaces or deletes a file that is locked, and who holds the lock keeps the `File`, not a flag.
- `replace` and `keep` lock the folder that they write into, and two opens of one file are two holders, also in one process. So who holds a folder and writes there waits for itself for ever: 17 daemons did. A new turn is held on a file that nobody replaces, and its first test runs under `timeout 60`, before a longer play.
- A child that inherits the file holds the lock too, and it is free once each holder is gone. So one that is held says that something of a command runs, also what left its group. A free one proves no death, since a program can close what it inherited: ask for its leader by number and birth. macOS frees the lock up to 50 ms after it told the end of the process, so look again before you say that something is left.
- Hand a lock over, never give it back and hope: `job::run` passes the lock to the supervisor as its stdin, so there is no moment when nobody holds it.
- A process that becomes another program by `exec` lets its lock go until the new one takes it. Who waits for that one asks whether its process still lives, by number and birth, which `exec` keeps, and counts no seconds: three were too few at a load of 100, so a client started the build of before beside it. A lock is free once nobody holds it, whoever signed its file: a copied home brings that file along.
- A child holds each file and socket of its parent until its own `exec`, those that close there too. So the listener of a daemon that was just killed can still let a client in, whom nobody hears, and his link closes with no word 50 ms later, or seconds later on a busy machine. Who meets a link that closes before its answer says the same word again with the same key.
- To delete a folder that others open by name, hold each of its locks until it is gone, as `clear` does.
- To look first and then act is a race, for a pid file, a socket and `exists()` alike. Do the act that fails when another one was first: `try_lock`, `create_new`, `rename`.
- A name that another one replaces by `rename` always stands, and yet a `link` of it can end with `NotFound` on Linux: 1,060 of 3,200 did with eight threads, and none once the first file stayed. So make a file that others link once, by a `link` of the new one that passes over `AlreadyExists`, and never put a later copy over it.

## 4. Files

- Read as bytes a file that still grows: its last character can be torn, as `Tail::more` allows for.
- A write at a fixed place is no whole write either: a reader of `claim` takes four bytes or none.
- `NotFound` is mostly a case and no fault, and so is `NotADirectory`, which a path below a file gives: a look for `<each name of a folder>/log` meets it at the first plain file. Each other error goes up with its path. A read that fails must never look like an empty file.
- What an agent wants to change was read before by somebody. Take what he saw as the base, and compare it when you write: `files::write` takes it as `before` and looks again up to the end of the write. What moved at other lines goes in beside the change, and it refuses only the same lines.
- The log is SQLite in WAL mode. What belongs together stands in one transaction, and nothing acts on an entry before a commit with a full sync holds it. `crates/furb-log/AGENTS.md` says how.
- A stored or sent shape only grows. A new field has a default, a reader passes over what it does not know, and no name changes its meaning. A test reads a file of each older shape.
- A stored time comes from the system clock, by the one function that reads it.
- Write whole pages of the machine, `page_size()`, 16 KB on macOS: a write of 4 KB into a file that is not in memory reads the rest of its page from the disk first. 5,000 of them read 61 MB in 1.1 s, and as whole pages 0.2 MB in 0.13 s, while the disk wrote 61 MB both times. A process that reads four times what it writes, by `proc_pid_rusage`, does this.
- `fs::copy` gives the copy the permissions of its source. A program without the right to write is copied so too, and an open for writing of that copy ends with `Permission denied`: set its time or sync it through a handle for reading.
- macOS gives a process that starts from the desktop 256 open files, and a shell many more: `opens_many` asks for 10,240.

## 5. Sockets

- The peer is a stranger, also when it is our own window: another version of it may run. One function takes the line apart into a type, here `serve` in `crates/furb-daemon/src/faces.rs` into a `Line`, and all behind it trusts the type.
- A message has a longest length, and its reader stops there, not after he took the memory. A line above it ends its connection. `faces.rs` still lacks that bound: its `read_until` takes a line of any length.
- A refusal carries the key of what it refuses, so the client knows which of his asks it was.
- A write that ends by its timeout can leave half a line on the link, and the next one then reads as its end. So such a link is cut, and what was to be said goes whole over a new one.
- To end a write that waits on a peer who reads nothing, shut both sides of the link down. `shutdown` of `compio` shuts the write side alone: that wakes the writer on macOS, and on Linux he waits for ever.
- Bound tries within a span of time, as `rust-futures` says. Counted over its whole life, a link of days ends at its fifth short fault.
- An answer can be lost, so a client sends the same key again. The log finds the event of that key, and gives the same receipt with no second effect. Other words under that key are lost.
- A read or a write of `compio` takes its buffer by value and gives it back in a `BufResult`, also when it fails. Take it back and use it again. `&UnixStream` reads and writes, so one piece of work can read while another one writes.
- Borrow from the line what you only read: `Word<'a>`, as `rust-memory` writes it, is a `Cow` that takes a copy only of a text with an escaped sign, and `&RawValue` passes JSON on unread.
- `compio` with `io_uring` alone does not start in a container that forbids it, so the feature `polling` is on.

## Before you call it done

- The table of kills has an answer in each row, and `check/play.py NAME --kills` kills at random moments what you wrote. An order that once broke it stays as a story in `check/stories.toml`.
- Two of it started at the same moment: which line decides who goes on?
- A full disk, a folder that is gone, a file that is not ours, a child that never ends: which words does the person get?
