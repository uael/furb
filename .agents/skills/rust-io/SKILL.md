---
name: rust-io
description: Use before you write or review Rust that starts, stops or waits for a process, or that reads, writes, replaces or locks a file, a folder or a socket, and wherever a kill, a full disk or a second process at the same moment matters.
---

# The edge of the process

Ask three things of each effect: **what stands after a kill at this line, who does the same at the same moment, and how does the next process know that it happened?**

## 1. An effect that a kill can cut

Write the kills down as a table before the code: after each step, what stands, and what the next process does. A job of `furb_machine::job` is the model: after the rename of its folder and before its `claim` nothing ran yet, so the next process starts a supervisor.
- **A thing appears whole or not at all**, by `files::replace`, and a folder by a `sync` before its rename. Its two syncs take some 5 ms on a quiet Mac and 70 to 130 on a busy one, whatever the size. So put what changes together into one file, and let no key wait for it.
- On macOS a write into a file waits while another thread syncs it. So let what writes there wait for that, and serve the others.
- **The intent stands before the first part of the act, the end after the last.** Once the heaviest process was dead, nothing showed that the rest had to end too. An answer can be lost while its effect stands: look for it under a name that you compute again, before you repeat anything.
- **Who acts writes who he is, himself.** When its parent writes the id of a command, a kill between the two leaves one that nobody can find.
- **Effects that must all happen are each tried.** A `?` in a loop over stops, closes or removals leaves the rest undone. Keep the first fault for the end: `first = first.and(stop(folder))`.

## 2. Processes

- What must outlive the daemon is a job, and never `child.kill()`: a command leads a process group, and its children go on and hold its output. `signalled` in `crates/furb-machine/src/job/supervisor.rs` signals the group: TERM, `GRACE`, then KILL. A leader that ends by itself leaves the rest of its group alive, so look at the group after its end too. Where one of that rest stands halted, the system ends the whole group by HUP at that moment, and also when the supervisor of a command is killed: a play halts one behind the end of its shell.
- The number of a group can go to a stranger once its leader is reaped and none of it lives. So signal before you reap, and signal a number out of a file only when the birth beside it is that of the process with this number now. A lock proves less: a new holder has it before it writes its own number.
- A `Child` that nobody waits for stays as a zombie until its parent ends. So a thread owns it and waits from its start: take its `id` first.
- What a command writes goes to a file. A full pipe stops the child, one that a grandchild holds stays open after the child, and none outlives the daemon.
- When pipes it must be, read both at once. Who stops at a bound on one ends the group first, or a child that is stuck at it keeps the other open. On a Mac a program that another thread begins at that moment holds them too, 11 times in 400. So the end of the process is the end, and no end of a file: read behind it, without blocking, what the pipe still holds, as `ends` in `kits.rs`.

## 3. Locks

- `held` of `furb_machine` decides who goes on, and no pid file or `exists()`. Do the act that fails when another one was first, such as `create_new` or `rename`.
- The lock is on the open file and not on its path. So nobody replaces or deletes a file that is locked, and who holds the lock keeps the `File`.
- `files::replace` and `files::keep` lock the folder that they write into, and two opens of one file are two holders, also in one process. So who holds a folder and writes there waits for itself for ever. Hold a new turn on a file that nobody replaces, and run its first test under `timeout 60`.
- A child that inherits the file holds the lock too. So a lock that is held says that something of a command runs. A free one proves no death, since a program can close what it inherited: ask for its leader by number and birth. macOS frees the lock up to 50 ms after it told the end of the process, so look again.
- Hand a lock over, never give it back and hope: `job::run` passes it to the supervisor as its stdin, and `lays` in `trees.rs` to a git that can outlive the daemon.
- A process that becomes another program by `exec` lets its lock go until the new one takes it. Who waits for that one asks whether its process still lives, by number and birth, which `exec` keeps, and counts no seconds.
- A child holds each file, lock and socket of its parent until its own `exec`, and a folder on a disk that hangs keeps it before that for ever, so `clippy.toml` refuses `current_dir`. A process that is halted, or killed while a thread of it waits for such a disk, keeps its locks as long: so who also keeps a limit takes one by `try_lock`, and goes on without it. The listener of a daemon that was just killed can still let a client in, whom nobody hears. Who meets a link that closes before its answer says the same word again with the same key.
- To delete a folder that others open by name, hold each of its locks until it is gone, as `job::clear` does.

## 4. Files

- Read as bytes a file that still grows: its last character can be torn, as `Tail::more` allows for. What a shell writes by `>` is whole once its last line ends, and two that write one file at once leave zeros or a part in it: a name for each try.
- What several processes append to one file goes as one `write_all` of the whole line: `writeln!` on a file or on stderr writes each piece by itself.
- `NotFound` is mostly a case and no fault, and so is `NotADirectory`, which a path below a plain file gives. `files::there` takes the first out of an error.
- A stored or sent shape only grows. A new field has a default, a reader passes over what it does not know, and no name changes its meaning. A test reads a file of each older shape.
- Write whole pages of the machine, `page_size()`, 16 KB on macOS: a smaller write into a file that is not in memory reads the rest of its page from the disk first.
- `fs::copy` gives the copy the permissions of its source: set the time of a copied program, or sync it, through a handle for reading, since one for writing is denied.
- `join` with an empty rest, as `strip_prefix` of a path by itself gives, puts a `/` at its end: `is_file` then says no, and its text is another one.

## 5. Sockets

- The peer is a stranger, also when it is our own window: another version of it may run.
- A message has a longest length, and its reader stops there, not after he took the memory. The rest is read and forgotten, and the answer names its key, as `serve` in `crates/furb-daemon/src/faces.rs` does: a link that ends for it brings its writer back with the same line.
- A write that ends by its timeout can leave half a line on the link, and the next one then reads as its end. So cut the link, and say the whole over a new one. On macOS a socket whose other end is gone takes no timeout (`EINVAL`).
- What a cut ends between two parts looks whole to its reader, as a tar between two files. So a mark comes last, and what lacks it is taken away.
- To end a write that waits on a peer who reads nothing, shut both sides of the link down: the write side alone leaves him waiting on Linux.
- On macOS a read can sleep on past the end of its link, once in some thousand, and a second `shutdown` wakes nobody. With a read timeout it looks again and finds the end.

## Before you call it done

- A full disk, a folder that is gone, a file that is not ours, a child that never ends: which words does the person get?
