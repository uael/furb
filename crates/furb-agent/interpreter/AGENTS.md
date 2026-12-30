# The interpreter

How the kernel runs an agent stands in the skill `design-agent`, and what a step keeps in `design-log`.

## Which interpreter

Durability comes first: a program that waits goes on after a KILL, and a resume gives back the same bytes. Speed and size only choose between ways that hold it.

| Option | Weight | Why |
|---|---|---|
| **Stock CPython as a WebAssembly interpreter in the daemon** | 84 | All that an agent is stands in one array of bytes, so a save, a copy and an undo of a step need nothing from the interpreter. No clock, chance, file or address enters but by a recorded event. An endless loop and a memory without end stop at the same place each time. The engine is real Python, and 4,582 of 4,583 programs that models wrote ran. |
| A fork of Monty, a Python written in Rust, that keeps programs that wait | 58 | Smaller, faster with text, and it survives a KILL as well. But 56 of the 127 names of the library that furb uses are missing and 14 of 16 shapes of the language, a loop stops at another place each time, and 8,491 lines of our own over 257,000 of others would be ours to keep. |
| One native CPython process for each agent | 52 | Native speed and each package. But 16 MB for each agent at rest, a value of a new process differs in 21 of 27 plain reads, so it needs a guard that has holes, and a lost process runs each past program again. Its code reaches the machine. |

The price is speed, 3.5 to 4 times what a native Python takes for text, JSON and regular expressions, and no compiled package such as numpy. The saved memory is mapped and not read,
so one of 100 agents at rest takes 0.07 MB, and the story `never-lost.opens` holds what a large session may take. Weigh it again when many agents must run where no file can be mapped.
A sandbox loads only in the interpreter that made it, so a session names its interpreter by digest and keeps it until its past is cut. Where that one is gone it moves by a
replay from its first event, when each call comes out equal. A past that was lived before `turn` stood in `kernel.py` also needs the very first memory with which
the agent began: a set gave its calls by where they lie in the memory, so `for t in done` behind `asyncio.wait` gave other calls at row 25,083 of a real past. What can be
awaited has its turn as its hash since then, in each memory the same. A function, a class or an object of a program still goes by its place, so a loop over a set
of these begins other calls in a memory made anew. The call `reply` holds the turns, and in them each traceback and repr in the words of
Python. So before the interpreter moves, play real sessions that met errors on the new one: a fault that it words otherwise stops them.
CPython 3.15 keeps WASI 0.1 for its whole life, and its main branch targets WASI 0.3 ([PEP 816](https://peps.python.org/pep-0816/)), so a Python after
it writes the shut imports of `crates/furb-agent/interpreter/interpreter.c` anew: a port, and not a new version.

`crates/furb-agent/interpreter/build.sh` makes it from the source of CPython, and `interpreter.lock` beside it names the digest of all that goes in and comes out, so two builds give the same bytes. The story `never-lost.same` proves that the
same events give the same agent.

## What one Python takes

- The snapshot is mapped, so an agent pays for the pages that are written, 16 KB each on macOS. `vmmap <pid>` shows them for each file of `~/.cache/furb/made` under DIRTY, and `footprint <pid>` tells the sum. Its size and RSS say nothing.
- Furbs of two versions run side by side for hours and share these files. A new `version` of `SNAPSHOT` let each set the file of the other aside at each start, 19 MB a time, and would make anew the memory on which living agents play their past. So a new form of the note is taken beside the old one, and what is shared bears the version in its name.
- What stands in the snapshot and dies or is run for the first time writes its page: each kit had left a list of all commands there, whose end at the first event wrote 2.5 MB of pages. So make at the start only what stays, and ask which objects changed by comparing the memory before and after one event, word for word: `uv run --with wasmtime` plays interpreter.wasm with the imports of `exports.rs` and the events of a log, with no build.
- A sandbox holds 1 GB at most, and an emoji anywhere in a text makes each letter of it 4 bytes, an arrow or a sign such as ⌃ 2: 146 MB of logs of agents stood there as 556 MB, and a read needs its text some three times over for a moment. A full one raises `MemoryError`, mostly in `json.loads` of `step`, or ends with the trap `unreachable` once Python cannot raise: `Stopped::Cut` holds both, and the agent is told to do more in a command.
- Python packs small objects by an allocator of its own, which its build for WASI leaves out: with `--with-pymalloc` a living agent writes 7 to 12 MB of pages in place of 9 to 16 (92; objects of the snapshot that count no references 70: an eighth less for 150 tokens of C).
- A large file that is read with `fs::read` stays with the process on macOS after it is freed, as `MALLOC_LARGE (empty)`: 44 MB for each daemon. Map it.
- Of the 12 MB that a young agent has for itself after its start 1.4 MB differ from the snapshot in pieces of 64 bytes, 6.6 MB in pieces of 4 KB and 11.1 in pages of 16 KB: the rest is counts of references, spread over all pages. So an agent is small, and only its pages are large. When one that rests has to take less than a replay costs, keep these pieces with the name of the snapshot, and no copy of the memory.
