---
name: rust-unsafe
description: Use before you write or change `unsafe` or a `SAFETY` comment, call C or a system call, run code between fork and exec, map a file, load a compiled module, or change what the interpreter in its wasm sandbox may import, read, spend or be given.
---

# Unsafe, and the border of wasm

Each `unsafe` carries `#[expect(unsafe_code, reason = "..")]` and a `// SAFETY:` comment. The reason says **why no safe way does**, and the comment proves **why it is sound**.

## Is it the last way

Ask in this order, and stop at the first yes:
1. **Does a safe call do it?** Look in `std`, then in `rustix`, then in the crates that the tree has, such as `puns` for a struct out of bytes.
2. **Can it be done where it is safe?** A child inherits its folder, environment, limits, signals and open files. Set there before `spawn` what may hold for the parent too. What must hold for the child alone goes into its command line, or a small program sets it and then runs the command.
3. **What does it buy, as a number?** Write that into the reason, as furb does: "a memory of 19 MB for each agent is too much, and no safe call maps a file into one". When you have no number, you have no reason.

## Write and prove it

- Safe code computes, checks and refuses first, and the block holds the one call, as in `mapped` of `crates/furb-agent/src/host.rs`.
- A type carries the rule better than a comment: `Kept` of `furb_machine::files` stands for a file whose bytes never change, and only `kept` makes one.
- Open the section `# Safety` in the version that the tree has, by `api.py` of the skill `rust`, or the page of the manual for a system call. The comment answers each condition there with a fact that a reader can check, and names who keeps it true tomorrow. A purpose is no proof, and neither is "the pointer is valid".
- When other code keeps such a fact, say so there too, at the line that somebody would change.
- Only a test may have a global allocator: `count.rs` of `rust-memory`.

## Between fork and exec

After `fork` each lock that another thread held stays locked in the child for ever: that of the allocator, of `stdout`, of the environment. So the closure of `Command::pre_exec` makes plain system calls and nothing else, as in `spawned` of `crates/furb-machine/src/job/supervisor.rs`.

- Compute each number, path and struct before, and `move` it in. One that takes memory works in each test and hangs one day.
- An error crosses as a number only. `io::Error::other(..)` takes memory and arrives in the parent as "Invalid argument". Give `io::Error::from_raw_os_error(..)`, or let `?` turn an `Errno` of `rustix` into one.
- What it sets outlives `exec`: limits, the mask of signals, and each file without `O_CLOEXEC`. So say what the program of a person inherits, and let a lock pass on only by intention, as `fcntl_setfd(&alive, FdFlags::empty())` does.
- Prove it by a real job that asks the system what it got, such as `ulimit -n`.

## A file in memory

- `MAP_PRIVATE` does not keep the writes of others from you. Linux shows the new bytes, and ends the process with `SIGBUS` on a page that was cut off. A Mac went on with the old bytes in both cases, so a test there proves nothing.
- So a file that is mapped is never written in place and never cut: a new one takes its place whole, by `files::keep`.
- The disk is read at the touch of a page, so a disk that fails is a `SIGBUS` too, and no `io::Error`. Copy what must not end the daemon.

## A compiled module

`Module::deserialize_file` runs what stands in the file as code of this process, and wasmtime does **not** see whether somebody changed it. So load one only from a folder whose writers could change furb itself, and prove that nobody writes the file while the module lives. When it is refused, compile again.

## The border of wasm

Take each number and text from the guest as if an enemy wrote it: it runs programs that a model wrote. An error in a function of the host ends one step of one agent. A panic there is caught with that step, and sets the session aside.

**A new import.** The linker of `crates/furb-agent/src/exports.rs` is the whole world of an agent: the texts of the library, the time of the event, and numbers drawn from its row. `interpreter.c` shuts each other door of WASI. Before you add an import, ask:
1. Does it give the same answer for the same event? If not, it is a call, whose end comes back through the log.
2. Can Python code in `crates/furb-agent/text/` do it?
3. How much work of the host can one call cause, and how often can a loop call it?

**A pointer and a length.** `part` checks both, and is the only way in.
- Check two ranges before you write the first byte, also when they overlap. Read into a value of the host, then take `part` again for the place of the answer.
- After each call into the guest take `part` again, since `room` can grow the memory and move it. The compiler refuses the old slice, so never go around it with a pointer or `data_ptr`. In C the same holds for `lent`.

**Who bounds what.** The fuel that `pass` sets bounds the work of the guest, `StoreLimits` its memory, and a thread of a `Pool` keeps the others going. The work and the memory of the host in an import are bounded by **nobody but you**, since fuel counts the instructions of the guest alone. So let the guest pay for a range that it names: `get_fuel`, `checked_sub`, `Trap::OutOfFuel` when nothing is left, and `set_fuel`. No import does so now.

**After a trap the sandbox is dead**, since its memory stopped in the middle of a change. Never call it again, not even to ask what was wrong: `Stopped` holds what is known. The session takes the last saved memory and plays the events after it.

**The same events give the same memory**, or an agent has asked for calls that its log does not know. So nothing enters that differs between two runs or two machines: no clock, chance, address, environment, order of a hash, or fuel that is left. For each new option in `config()` ask whether two machines can differ in it.

## Prove it

- Call an import from the guest with a place of -1, a length of -1, the last byte and one behind it, a length of 0 at the very end, and a range that overlaps the answer. Each wrong one ends the step with its name, and the next agent still answers.
- Call it in a loop with the largest range, and see `Stopped::Cut` after about the time that a plain loop takes.
- No test compares two memories after the same events now. A new import brings one into `crates/furb-agent/tests/suite/main.rs`, which must fail with another time.
