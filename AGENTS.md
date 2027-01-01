# furb

Each reply of a model is a Python program, which runs while the model still writes it, in a session that people and agents share. A session is one agent: one past, one log, one name.

## One word, all the way through

1. A person types in the window. A line of `furb-protocol` carries his words to the daemon.
2. The daemon asks whether he may do that here, and gives the words as an *event* to the agent: `engine.py` in its closed Python, which answers with *calls*.
3. The event and its calls go into the log in one step, onto the disk. Only then a call begins: a command, a file, or a reply by the program of a kit.
4. The end of a call is the next event. The window shows what the log and the state of the session say, and works nothing out for itself.

So the log is what is true. Every process may die between two steps, and the same events give the same agent again. Whatever else holds the state of something is a copy, and a fault to come.

| Folder | What it holds | Read first |
|---|---|---|
| `crates/furb-agent/text/` | `engine.py`: what a model reads at its start, and all the code that runs under it | itself, whole |
| `crates/furb-agent/interpreter/` | `kernel.py`, `crosses.py`, which brings the names of an agent into its next memory, and the Python in WebAssembly that runs them and the engine | `crates/furb-agent/needs.md` |
| `crates/furb-agent/src/` | the closed box around that Python | `src/lib.rs` |
| `crates/furb-log/`, `crates/furb-machine/` | the log of an agent, and files and commands that outlive a kill | `src/lib.rs` |
| `crates/furb-protocol/` | each line between the daemon and a face, with its right | `src/lib.rs` |
| `crates/furb-daemon/`, `crates/furb/` | the sessions of a person on this machine, and the program `furb` | `src/lib.rs` |
| `crates/furb-client/`, `crates/furb-tui/` | the views in `widgets/`, in Python, what lays them out, and the terminal that draws them | `src/lib.rs` |
| `apps/` | furb with the parts of each system, in Swift: what the Mac and the iPhone share, and the app for the Mac | `apps/AGENTS.md` |
| `kits/` | one power in each folder, a row for each in `docs/kits.md`. The core names none | `kits/README.md`, and `kits/PROVIDER.md` for a model |
| `check/`, `.github/` | the bounds, the stories, what plays them with the model `check/scripted/`, and the runs at GitHub | `check/stories.toml` |
| `release/` | the archives, the line that installs one, and what tries both | `.github/workflows/release.yml` |
| `docs/`, `.agents/skills/` | why furb is as it is, and how its parts are made | `docs/design.md` |

Each part has one owner, for good. The skills `role-NAME` alone say who has what, `print(await crew())` shows them, and the longest place counts. Such a skill holds what a role is for, what it decides and what shows that it is done well, and never a day or what is under way: that stands on the list.

A kit in `kits/` is on for everybody, until a person turns it off, and a release brings no kit from anywhere else. What is not of a first start is a kit in a repository of its own, on for who installs it, and its `check.py` holds its stories. All else, the website too, stays in this one. `product` says what comes next and who has it, and `dx` whether it holds.

## Make a change

1. Find its story in `check/stories.toml`, or write it there first with its play, as something that a person does and sees. A new promise needs `product` first. It is red until its play ran on the real program, and a play that never does what the story says is green for nothing.
2. Read the contract of the part, which is what the table says to read first, and `docs/design.md` when you decide something. A weight there is out of 100 and stands beside the strongest other way, so bring a new fact before you weigh again.
3. Change the files of the one owner. Those of another you change once you have begun a work of the list that names both them and you, and he reads it after. Else you ask him, `await ask(str, "..", "core")`, with your change as a patch that was played, and he applies and commits it. A contract changes once both sides said yes, and in one commit with both sides. One that others wait for comes before all else.
4. Do his case yourself in the real window by `check/look.py`, narrow and wide: that alone would have caught four of ten repairs. Once it is right there it goes in, and its other cases come after it in one commit. Play here only what no window shows: the story and all plays begin behind the push and hold no commit. Read `git diff HEAD -- <paths>`, since others leave lines in your files too, and by the skill `contribute` `await land('fix: What is so now', *paths)`. All work stands in this folder on `main`: no branch, no worktree, and a copy only to try something.

A title says what is so now, in one plain sentence. `fix: ` in front means that it repairs what had been committed, and only that: the count of repairs reads it.

| To | Do |
|---|---|
| have the bounds judge each commit, once in a new clone | `git config core.hooksPath check/hooks` |
| build, and see what the lints say | `cargo build`, then `cargo clippy --workspace --all-targets` |
| test one crate | `python3 -B check/door.py cargo test -p furb-log` |
| know in half a minute what your open change breaks: the bounds, the laws of its files and the stories nearest to it | `python3 -B check/quick.py PATH ..` |
| play one story, and see what stood there at its fault | `uv run -q --no-project -p 3.14 --with pyte python -B check/play.py work-day.beside` |
| play it at GitHub with your open files, in a minute and with no place of this machine, and a new or changed one twelve times, since it can be red by chance | `python3 -B check/github.py --times=12 work-day.beside -- PATH ..`. The law of a kit goes twelve times here: `check/times.py 12 COMMAND` |
| know what a push turned red at GitHub | nothing: its owner hears it within minutes of the end. `python3 -B check/reds.py COMMIT` shows what stood there, and only a release waits for it |
| know what is green in a part, what is red and why | by the line of a story, with `check/wall.py core` in place of the play |
| see the window as a person does | `uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/look.py 'open 120x40' 'wait 1' 'png /tmp/a.png'`, then look at that image. The folder of a kit as the first word turns it on |
| try a kit with no build, and play its laws | `check/kit.py kits/NAME` tries it. Its own `check.py`, begun as `kits/README.md` says, plays the laws that your open change touches, each with its fault, and with `--all` all |
| see whether each page names only what there is | `python3 -B docs/check.py` |
| see what each part holds, once staged, beside its bound | `uv run -q check/bounds.py` |
| try furb without touching the one that you work in, whatever you do there | `python3 -B check/door.py --furb 'furb run one "print(40 + 2)"'`: nothing outside can be changed, and all that began there ends with it. Never set a `HOME` by hand |

## What no check can hold for you

- **A second special case for one idea means that the idea is wrong.** Replace it, and let the cases go with it.
- **A repair and a text take out at least what they add**, and a new power takes out what it replaces. What nobody uses any more goes in the same commit: code, setting, test and text.
- **A bound says how large the whole may be, and no owner moves it.** That holds for its number, for what is counted and for where it stands. No area has one of its own: what is free is for all. What no story names is a detail and goes first. When a power does not fit, tell who holds the sizes which one and what it costs. Never drop it in silence, nor pay with a check, tighter code or the words that say why: what nobody can follow is no cut.
- **When you cannot do all of what was asked, say so at once**, with what does not fit. Several orders that exclude each other go back to who gave them.
- **It holds when the real program showed it**, and not a stand-in or a word of an agent. A check that never failed on a planted fault has proved nothing.
- **A failure says what is wrong and what one can do.** Nothing waits, drops or repairs in silence.
- **What costs money begins, and what people can do with furb goes, only by a yes of the person.**
- This repository is read by strangers: no name, account, private path, key or word of a person.

## Where a rule goes

Into the first of these that can hold it, and there once: a type, one door that all must take, a refusal of one line, a check, a comment at the code, the `AGENTS.md` of the folder, a skill, this file. Everyone who reads it pays its size, so keep a line short, and sharpen or replace the one that comes nearest. An `AGENTS.md` below this one is for what surprised somebody there twice and that no code can hold. Its story stands in the commit.
