---
name: rust-unsafe
description: Use before you write or change `unsafe` or a `SAFETY` comment, call C or a system call, run code between fork and exec, map a file, load a compiled module, or change what the interpreter in its wasm sandbox may import, read, spend or be given.
---

# Unsafe, and the border of wasm

`unsafe_code` warns in each crate, and a warning fails the build. So each place with `unsafe` carries `#[expect(unsafe_code, reason = "..")]` on the smallest item, and a `// SAFETY:` comment. The two say different things: the reason says **why no safe way does**, and the comment proves **why it is sound**.

## Is it the last way

Ask in this order, and stop at the first yes:
1. **Does a safe call do it?** Look in `std`, then in `rustix`, then in the crates that the tree has. `Command::process_group(0)` needs no `pre_exec` with `setpgid`. `File::try_lock` needs no `flock`. `rustix` takes a `BorrowedFd`, so nothing needs a raw number of a file. `puns` reads a struct from bytes with no `transmute`. `get_disjoint_mut` lends two places of one slice.
2. **Can the thing be done where it is safe?** A child inherits its folder, environment, limits, signals and open files. What may hold for the parent too is set there by a safe call before `spawn`. What must hold for the child alone can be a word of its command line, or a small program that sets it and then runs the command.
3. **Does another shape need none?** An allocator under `Vec` is `unsafe`, and a list of `bumpalo` is not. An index into a `Vec` needs no pointer.
4. **What does it buy, as a number?** Write that into the reason, as furb does: "a memory of 19 MB for each agent is too much, and no safe call maps a file into one". When you have no number, you have no reason.

## How small

One operation stands in one block. All that can be computed, checked or refused is done by safe code before it.

```rust
// Good: safe code cuts the range and refuses a wrong one. The block holds the one call.
let memory = sandbox.memory.data_mut(&mut sandbox.store).get_mut(..from.size).ok_or_else(|| interpreter("a saved memory has no room"))?;
let (at, size) = (memory.as_mut_ptr().cast(), memory.len());
// SAFETY: ..
let mapped = unsafe { mmap(at, size, ProtFlags::READ | ProtFlags::WRITE, MapFlags::PRIVATE | MapFlags::FIXED, &from.file, from.from) };

// Bad: the block hides an index that panics and a sum of pointers that nobody checked, and nobody knows which of the calls is the unsafe one.
unsafe {
  let base = sandbox.memory.data_ptr(&sandbox.store);
  mmap(base.add(from.at).cast(), from.size, .., &files[0], from.from)?;
}
```

- The function around it has a safe signature that no caller can use wrongly, and is private. When a caller could break it, it is an `unsafe fn` with a section `# Safety`, and each caller proves the rules again. A safe function whose comment says "the caller must" is a hole.
- A type carries the rule better than a comment: `Kept` of `furb_machine::files` stands for a file whose bytes never change. With private fields and one function that makes the value, the compiler holds the rule too.

No soundness rests on a destructor. Safe code can forget a value, so `Drop` may give something back, and never be the reason why an access is allowed. And `pub(crate)` relaxes nothing: a function with a precondition is an `unsafe fn` for its neighbors too.

## Prove each precondition

Open the section `# Safety` of the function in the version that the tree has (`api.py` of the skill `rust` finds it), and in the page of the manual for a system call. Write down each condition. Then the comment answers each one with a fact that a reader can check, and names who keeps it true tomorrow.

```rust
// Good. Four conditions, four facts: the range is ours alone, it begins at a page, who gives it back, and why the file stays as it is.
// SAFETY: These bytes are the memory of this sandbox alone, which nothing else holds now, and they begin at a page. Wasmtime gives its whole
// memory back at once, with what is mapped in it. No byte of a file that furb keeps changes, so none changes here but by the sandbox.

// Bad: a purpose. It would stand unchanged above a wrong call.
// SAFETY: maps the saved memory into the sandbox, so that an agent starts fast.
// Bad: a claim with no reason.
// SAFETY: the pointer is valid and the length is right.
```

When a fact is kept by other code, say so there too, at the line that somebody would change. When you cannot prove one condition, the call is wrong, and no comment repairs it.
`unsafe impl` has a comment of its own for the promise of the trait, and each call within it one for the call.

## Between fork and exec

After `fork` the child has one thread, and each lock that another thread held stays locked there for ever: that of the allocator, of `stdout`, of the environment. So the closure of `Command::pre_exec` makes plain system calls and nothing else.

```rust
// Good: the file is open before the fork, and the closure asks for its id and writes four bytes.
let own = move || claim.write_all_at(&process::id().to_le_bytes(), GROUP);
// SAFETY: it asks for its id and writes four bytes, two system calls that take no lock and no memory.
unsafe { command.pre_exec(own) };

// Bad: `format!` and `join` take memory. Some allocators repair their lock at a fork and others do not, so it works in each test and hangs one day.
unsafe { command.pre_exec(move || fs::write(folder.join("pid"), format!("{}", process::id()))) };
```

- No `format!`, `String`, `Vec`, path that is joined, `println!`, log, look at the environment, or anything that can panic. Compute each number, path and struct before, and `move` it in.
- **An error crosses as a number only.** `io::Error::other("no such limit")` takes memory, and arrives in the parent as "Invalid argument". Give `io::Error::from_raw_os_error(..)`, or let `?` turn an `Errno` of `rustix` into one. What the number means, the parent says when `spawn` fails.
- It runs after `std` has set the files, the folder, the user and the group, once for each `spawn` of that `Command`.
- What it sets outlives `exec`: limits, the mask of signals, and each file that was opened without `O_CLOEXEC`. So say what the program of a person inherits, and let a lock pass on only by intention, as the supervisor does with `fcntl_setfd(&alive, FdFlags::empty())`.
- Prove it by a real job that asks the system what it got, such as `ulimit -n`, beside one with no such word, and one whose value the system refuses.

## A file in memory

- `MAP_PRIVATE` keeps your writes to yourself. It does not keep the writes of others from you: POSIX leaves open whether a page shows the file of now or of then. Linux shows the new bytes, and ends the process with `SIGBUS` on a page that was cut off. A Mac went on with the old bytes in both cases, so a test there proves nothing.
- So a file that is mapped is never written in place and never cut. Write a new one, `sync_all`, then `rename` over the old name: the map keeps the old file for as long as it lives. `files::keep` does so for each saved memory.
- The disk is read at the touch of a page, so a disk that fails is a `SIGBUS` too, and no `io::Error`. Copy what must not end the daemon.
- `MAP_FIXED` replaces what stands there and asks nothing. The range must be yours to its last page, so take it from the slice that you hold as `&mut`, never from two numbers.
- Address, length and place in the file are multiples of a page, and a page is larger on some machines than on yours. `files::FRONT` is a multiple of each, so use it and compute none.

## A compiled module

`Module::deserialize_file` runs what stands in the file as code of this process. wasmtime refuses the file of another version, target or setting. It does **not** see whether somebody changed the code in it. So the proof names who can write that file, and that nobody writes it while the module lives, since pages are read when they are touched. When it is refused, compile again. Load one only from a folder whose writers could change furb itself.

## A global allocator

Only a test may have one, as the counter of `rust-memory`. It passes each call on with the words that it got. Whatever it does for itself must not take memory without a guard against its own call, must not panic, and must hold also while a thread ends: a `thread_local!` with a `const` start, read by `try_with`.

## The border of wasm

Take each number and text from the guest as if an enemy wrote it. The interpreter runs programs that a model wrote, and a defect in C gives wrong numbers with no enemy at all. An error in a function of the host is a trap that ends one step of one agent. A panic there is caught with that step, and the session is set aside.

**What it may import.** The linker of `exports.rs` is the whole world of an agent: the texts of the library, the time of the event, and numbers drawn from its row. `interpreter.c` shuts each other door of WASI in C, so the module has no name for a file, a socket or a process. Before you add an import, ask:
1. Does it give the same answer for the same event? If not, it is no import: it is a call, whose end comes back through the log.
2. Can the text do it? Python code in `crates/furb-agent/text/` needs no new border.
3. How much work of the host can one call cause, and how often can a loop call it?

**A pointer and a length.** They arrive as `i32`. `part` checks both, and is the only way in:

```rust
// Good
let at = usize::try_from(at)?;                                   // a negative number is refused
memory.get_mut(at..at + usize::try_from(size)?).ok_or_else(|| wasmtime::Error::msg("no such place"))?

// Bad: -1 becomes a huge number, and the index panics in the daemon.
&mut memory[at as usize..(at + size) as usize]
```

- Two ranges, one to read and one to write, are each checked before the first byte is written, also when they overlap. Read into a value of the host, then take `part` again for the place of the answer.
- A text is `str::from_utf8(bytes)?`, never `from_utf8_unchecked`.
- A length is compared with a bound before the host takes memory for it.
- **After each call into the guest, take `part` again.** `room` can grow the memory and move it. The borrow of `caller` makes the compiler refuse the old slice, so never go around it with a pointer or `data_ptr`. In C the same holds for `lent`.
- What `said()` lends stands in the memory of the guest, and the next step writes over it. Copy what must live longer.

**Who bounds what.**

| What | Who bounds it |
|---|---|
| Work of the guest | the fuel that `pass` sets for each step. The end of it is `Stopped::Cut`, with the reason alone |
| Memory of the guest | `StoreLimits` |
| The time of the others | a thread of its own for each step, by the `Pool` of `crates/furb-daemon/src/pool.rs` |
| Work and memory of the host in an import | **nobody, but you** |

Fuel counts the instructions of the guest alone. A loop that calls an import with a large range pays some instructions for each call, and the host does all the work. So let the guest pay:

```rust
/// Take from the fuel of the step what the host does for it, as if the interpreter had done it.
fn paid(caller: &mut Caller<'_, Host>, size: i32) -> wasmtime::Result<()> {
  let left = caller.get_fuel()?.checked_sub(u64::try_from(size)?).ok_or(Trap::OutOfFuel)?;
  caller.set_fuel(left)
}
```

In a try with 100,000 units, a loop called a host function 33,333 times without it, and 100 times with it. The end is the same as for any loop, so nothing new must be handled.

**After a trap the sandbox is dead.** The memory stopped in the middle of a change. Never call it again, not even to ask what was wrong: `Stopped::Raised` and `Stopped::Cut` hold what is known. The session takes the last snapshot and plays the events after it. The same holds for a step whose future was dropped before its end.

**The same events give the same memory.** The log is the truth, and an agent after a restart is its snapshot with the events since. If one run differs from the other, that agent has asked for calls that the log does not know. So nothing that differs between two runs or two machines may enter: no clock, chance, address, environment, order of a hash, or fuel that is left. `config()` holds what the processor would decide: one form of NaN, and no relaxed SIMD. For each new option of wasmtime ask whether two machines can differ in it.

## Prove it

- Call an import from the guest with a place of -1, a length of -1, the last byte and one behind it, a length of 0 at the very end, and a range that overlaps the answer. Each wrong one ends the step with its name, and the next agent still answers.
- Call it in a loop with the largest range, and see `Stopped::Cut` after about the time that a plain loop takes.
- No test compares two memories after the same events now. A new import brings one into `crates/furb-agent/tests/suite/main.rs`, which must fail with another time.
- Miri runs no system call of this kind and no wasm. It helps only for code of pointers alone, which furb should not have.

