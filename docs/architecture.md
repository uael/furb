# The parts of furb

The engine, `src/furb/engine.py`, depends only on the Python interpreter and on the ears of the outside that boot is
given: the ears of the World and the Kernel.

The crate at the root, `furb`, runs the same file in monty, a python interpreter in rust, behind an async API of its
own:

- `src/lib.rs` gives `Engine`, whose methods are the verbs of the contract, made from it by `build/verbs.rs`, and
  `Ear`, the one trait of an ear, which a host writes as a rust generator with `ear`.
- `src/world/` holds the ears of the World that the crate writes, one file per concern: files, commands, the host of
  each kit's process, time, the record store, the log of a life, the reader of a record with no life, the scratch
  directory, the rules by which a console reads the operator, and the model provider, which asks each model through
  rig and streams what it writes. The doc comments of `src/world.rs` and each module say what each does, the tables
  of [`CONTRIBUTING.md`](../CONTRIBUTING.md#the-world-and-the-life) list its files, and `docs/models.md` tells a user
  how furb finds and chooses a model.
- `src/skill.rs` says what a kit is and where a host finds the ones a life runs. Its ear `extensions` enables each by
  a fact of the record, plays its word as a rung on each chain where its manifest says (every chain or the root
  alone), and plays the setup of the root on a new record. `.agents/skills/` holds the official kits, `catchup`,
  `memory`, `skills`, `compaction`, `naming`, `furb-kit`, `web`, `mcp` and `grant`, each a word, a contract and a
  suite; `src/world/skills.rs` is the World's ear of `skills`. `docs/skills.md` says how a kit works.
- `src/life.rs` opens a life as every host does, from one `Opening`: the record, the crate's ears after the host's,
  the default actor, the roster the host names or every catalog model, and the kits. A host adds only its own ears,
  such as the operator's console. A life opens at the exact state of its tip, from its image or by its record, on the
  engine and Kernel of the image or of the record's last segment (`src/image.rs`, `src/checkpoint.rs`). An image holds
  those of the build that wrote it, and a build of the same digest of what its session calls reads it. When they
  differ from this build's and the life keeps its record, the life crosses: the carry of its tip tells each chain the
  lines of the engine that differ, then the fact made of this build, after which the life goes on with this build.
  `Opening::boot` crosses before the open, by a life that inspects; a host first opens the life on those texts, shows
  it, then moves it with an open of its own, `Engine::cross`, before any word runs. A life that keeps nothing goes on
  with the engine it opened on. A record from before the stable cut, schema major 3, opens in no life, which says
  why: the host tells each fact, and a window reads its threads read only. Each chain reads as its system prompt the
  engine that it read first, and a new chain with no source the engine that the life runs. `tests/replay` holds
  records of builds before the stable cut, which no life opens, and `tests/corpus` the records of each release, which
  each later build must open (`tests/corpus/README.md`). Each door gives it as `opened` and `Engine.open`.
- `src/view.rs` and `src/view/` fold the facts of a life into its meaning, which every window shows the same way:
  the state of each act and chain, the operator's desk, a chain's threads, the spend, and the acts at a moment. It
  depends on the crate alone, so the host and each door read one fold. `Fold` hears each fact, and `Held` keeps the
  acts a host told, from which it draws the desk, threads and moments. The plain shapes it folds into, an act with its
  state and the words for a time, a size and a count, stand in `crates/wire` (`furb-wire`), which a client links with
  no engine and no daemon.
- `src/checkpoint.rs` holds the carry of a life across builds: an entry with each living chain, its turns, its module
  and its open prompts, from which a life on another engine goes on, and which no record keeps; `gathered` and `seed` of
  the checkpointer write and read its data. A record crosses where a fact made names texts or a Monty that differ from
  those before it, which only a crossing writes. The name of a Monty is the revision that `Cargo.toml` pins. An open by
  the record replays each segment on the texts of its fact made, in a life that inspects, gathers the carry of its tip
  with the checkpointer that the next fact made names, and boots the next engine on that carry and the next segment's
  entries, up to the last segment, which it replays word by word, so it opens at the exact state of its tip. A life that
  keeps its record keeps the carry of its last crossing beside it, `<record>.carry`, a cache as the image is: its key
  names each entry up to that crossing and what a replay takes from the build besides the record's texts, not the texts
  the build runs, so each later open, of this or a later build, boots on it while it agrees and replays those segments
  again when not, and each segment before the last crossing replays on its old engine once. A life that crosses as
  `Engine::cross` keeps there the carry gathered at its own tip, so the next open replays no segment. A Monty can end a
  word otherwise than the one before it, so a life crosses to a new Monty on the old one: at a handover the daemon that
  runs asks `Engine::leave` of each life, which goes on with its own texts and the name of the new Monty. Past such a
  crossing no replay stands in for the carry, so it lands whole before the record names the crossing, and a build whose
  replay takes other texts reads it too. A tail that a build cannot replay with no drift is a defect, tracked by #988:
  the record then opens read only, and nothing forks it into a new life. An entry holds the count of the facts that
  waited for their ears as the life said it, by which a replay says each answer of the outside where the life said it;
  texts of the major from before that count, which `src/engine/order.rs` lists by digest, replay with a dispatch and a
  checkpointer that it gives them.
- `src/image.rs` holds the image of a life, `<record>.image` beside its record: the session that monty dumps between
  two runs, the host half from `src/engine/image.rs` with what each ear gives a fresh ear of its make (`Ear::image`,
  `Ear::imaged`), and the part of the life's host, which it gives and takes back before the life loads the image. It
  is a cache: its key names the record's tip, monty's dump version, the texts of the engine, Kernel and checkpointer
  of the build, the record's python, the version of the meaning of what it holds, whether the record's scratch
  directory holds a file, and the digest of its body; the host part names the version of its own meaning. serde reads
  the half and the part by field names, so a build reads another build's image as monty reads an older dump: a new
  field takes a default, and a change of meaning raises the version. A life that keeps its record drops the image
  once it stands on the record by the record, so a read and a failed open leave it. Only a life that keeps its record
  writes an image, since each other life says a fact that its record lacks. A life of the command line or of the host
  that keeps its record ends with its image. The next life of a build of the same texts and versions on the same ears
  opens from it: it runs no boot, reads no entry and says no stand, and each ear takes each act that its predecessor
  held in flight as an act of an earlier life: it takes a reply, a wait or a prompt again, and closes a command as
  interrupted, which no view shows as a failure. A life that went on from the image and wrote no later one, as one
  that crashed, kept entries after it: the next life opens from the image and says them again (`Engine::feed`), so a
  crash costs its tail alone. Each other open goes by the record from its first entry.
- `src/engine.rs` opens a life in the sandbox, each concern in a file of `src/engine/`: it loads the engine and the
  Kernel, each in a namespace of its own, and carries each value between the sandbox and a host, whose ears the
  engine steps as generators. An ear that raises refuses the act it heard and starts again from a fresh ear when it
  can, as the Kernel and each ear made by `lasting` in `src/ear.rs` do; the life tells the operator once which ear
  raised and why. A Kernel that raises lost the word of each run it held, so each unfinished run ends refused with its
  open wants, and a rung that awaited through a wants is closed, so no chain holds a rung as running forever. A fault
  that no sandbox code catches, as a second excess of a turn's bound in `src/sand.rs`, cuts the run with no
  `finally`, so the life stops: it refuses each later entry with that fault and gives it to a host as `stopped`.
- The Kernel is `src/furb/kernel.py`, one module that the sandbox loads and the python package imports, each on the
  names of its engine. The checkpointer is `src/furb/checkpoint.py`, loaded the same way, with its contract
  `src/furb/checkpoint.pyi`: `gathered` gives a carry's data, `seed` the entries the next engine boots on, and `birth`
  the ear that binds a carried module, each on the names of its engine; the fact made holds its text beside those of
  the engine and the Kernel. The checkpointer that the next fact made names gathers each carry, so each later build
  carries a record the same. `boot` of the engine says a record again at the place of each entry.
  `src/furb/record.py` holds what stands in the record for a value that no later life makes again as it was, loaded
  the same way. No gate reads a word before it runs.
- `src/binding.rs` holds the host API of both doors, each function once: the crate's ears, the store, the opening of
  a life, the catalog, the kits and the images. A door holds only how a value of its language crosses, its `Engine`
  and `Act`, and the loop that drives them. Each door's `Engine` has one method per verb of the contract, made from it.
- `src/binding/py.rs`, behind the `python` feature, is the door to python. `crates/python` is the package
  `furb-monty`, whose `furb_monty.engine` gives every name of the contract over one life in the sandbox;
  `FURB_ENGINE=monty` makes `from furb import engine` give it. On this interpreter's engine, `src/furb/awaits.py` holds
  the await of an act from outside a run: the package binds its `Act` in the engine, so the engine says only the await
  of a word, which the Kernel steps.
- `crates/cli/` is `furb-cli`, whose program `furb` is on clap. With no command it hands the terminal to
  `furb-window`, found in `FURB_WINDOW`, beside itself, on PATH, or in the target of the checkout it was built from. A
  program that wants a life dials the daemon (`docs/protocol.md`). `prompt`, `turns`, `run` and `skills` each open
  one life on a record, but `prompt` says its message through the daemon when the daemon holds the record's life, and
  with `--hold <task>` first opens the life in the daemon, pinned by the task's name, so an agent runs a life with no
  window that each window lists with its holder, which `end` ends; `lives` lists each life the daemon holds with its
  holder, `facts` prints each fact of a record with no life, `catalog` shows where the models came from, and `host`
  serves the daemon of `furb-host`. The package `furb` depends on the wheel of `furb-cli`, so `pip install furb` gives
  the command `furb`.
- `crates/host/` is `furb-host`, on the public API of `furb` alone. `Life::spawn` opens a life on its own thread, which
  owns the engine, and gives a `LifeHandle` that any thread holds: it says a command to the life and reads its events in
  order, from any place of its log. The log of a life that opens by its record lets go of each past fact once told,
  since the record holds it, and of each fact an open told, which the record's log file holds. A life that told a tail
  of facts that no image holds writes its image and goes on, so an open after a crash feeds only what follows. At its
  end the thread writes the image with what the life keeps of the events it told, so the next life reads no fact of the
  record and its first screen is the last screen before. A handover asks each life for its image first, so a life ends
  with no other when it said few facts after it. A handover to a build of another Monty, which reads no such image, asks
  each life to cross to that Monty in its place. The acts in the image hold each long text once. A life with no image
  tells its record's past first, then opens by the record. A fault that stops the sandbox ends the life, whose record
  keeps each fact up to it. The crate holds the one list of the host's ears that each life hears: the operator's
  console, and the ear that tells each fact as events, each act with the meaning that `furb::view` folds, which the
  verbs of the desk, threads and moments serve from one fold. `protocol`, held by `furb-wire` and given again here, is
  the daemon's one protocol: a `Verb` and a `Frame` of JSON lines with the version `PROTOCOL`. `transport` is the
  machine's socket or pipe, TCP and WebSocket on the tailnet, behind a `Dialer` and an `Identity`, and the windows'
  door, a loopback WebSocket that admits the peer giving the token of `window.json`. `access` gives the role of each
  network login from `host.json`, and `serve` the door to one peer, which checks the role of each verb. `stall` watches
  each life from outside and tells its windows and root when it holds an open act and says no fact, a rung with a word
  that no act lives beside, or a model reply that writes nothing, while a thread that rests waits on purpose. `opens`
  says how far each life's open stands, which each of its windows hears as frames. `daemon` holds each life by its
  record while a window or a pin of `holders` holds it, and gives its place to a new build at a handover; `furb host`
  serves it and `furb host upgrade` hands it over. `docs/protocol.md` says the protocol, and `bun run protocol` writes
  `crates/host/protocol.schema.json` from the crate, then from it the client types: `crates/typescript/src/protocol.ts`
  and `src/furb/protocol.py`, the types of `furb.skill`, the Python client of a skill process, through `cargo xtask
  protocol`.
- `crates/window/` is `furb-window`, the window of furb on the Rust package of OpenTUI. It maps `crates/client`
  (`furb-client`), the client with no drawing that decides what each window shows, and speaks to the daemon of each
  machine, here, on the tailnet or by TLS, on the protocol and transport of `furb-host`. Its parts draw only when the
  value they show changes. It draws the cards of each machine, the thread as Python, the bar of its time, the chains,
  the context, the review of the changes, the models with their efforts and the views of the kits. Its input sends a
  message to the open thread, to a new thread of a session or to a new session in the project of the chosen folder, as
  the launcher line under it says. Its title counts what waits for the operator, and the desktop tells him while the
  terminal has no focus. The verb `cards` gives each card with its state, part and order, which the window keeps in a
  file for its next first frame. `cargo run -p furb-window` starts it, and so does `furb` with no command; the PyPI and
  npm packages do not carry it yet. `crates/window/Cargo.toml` pins OpenTUI at one commit, and `crates/window/build.rs`
  builds its native library with Zig into `target/opentui` once per commit, so the first cargo command over the
  workspace in a tree needs `zig` 0.17.1 on PATH and about two minutes more; a tree whose `target/opentui` holds the
  library, as a copy of a built tree by `cargo xtask tree new`, runs no Zig, and `uv sync` and `bun run build` need no
  Zig. Its tests drive a headless app on a real daemon; `crates/window/tests/screens` holds each frame capture as an
  insta snapshot, which `INSTA_UPDATE=always cargo test -p furb-window` draws again, and `FURB_CELLS=<folder>` writes
  the cells of each capture there as JSON with their colors. [`CONTRIBUTING.md`](../CONTRIBUTING.md#the-window) lists
  its files.
- `crates/frames/` is `furb-frames`: the frames of the window, in the one format that a model reads for any terminal
  program. `furb-frames capture` runs the real `furb-window` in tmux at 120x40, 80x24 and 200x60, on a daemon whose
  claude command line answers each turn from the words of the walk, with no model or network, through each scenario
  of `crates/frames/src/scenario.rs`. It writes in `target/frames/<cols>x<rows>/` the asciinema v3 recording of each
  walk and the key frames that its replay through OpenTUI's embedded Ghostty terminal gives: at each step a text, the
  cells as JSON and an image, and every 200 ms where the screen changed, a text and the cells. Then it writes the
  probe findings, which hold each frame to the window's tokens, and each scenario's compare with the two winning
  frames of the programs that `FURB_RIVALS` names, which stay out of the repository. `replay <cast>` gives the key
  frames of any recording, `probe` the findings of each frame and across the sizes of a step, `motion` the measures
  of a span, and `compare` a scenario's compare. Its tests run the program on recordings and frames they write, in
  `crates/frames/tests/suite`.

The TypeScript side is a bun workspace at the root of the door below and the examples of `docs/examples`.
`crates/typescript` is the crate through N-API: its views, queries and controls are synchronous, and an act answered
later can be awaited. Its `Session` is an engine on the crate's ears, the provider among them, and an operator
console (`crates/typescript/README.md`). Its model of a life, `furb/life` in `src/life`, gives the views that every
host draws, with no native code, and `furb/skill` (`src/skill.ts`) is the client of a kit process, which speaks to its
life on stdin and stdout as the protocol says. `bun run build` makes its build in `crates/typescript/dist`, which its
tests read.

`docs/examples/` holds five short programs for each door, in `python/`, `typescript/` and `rust/`, which a user runs
as they stand (`docs/examples/README.md`), on a life as a program holds it, which each door gives with the same names:
`src/furb/life.py` (`furb.open`), `crates/typescript/src/framework.ts` and `src/life/host.rs`.
`tests/outside/test_examples.py`, `crates/typescript/test/examples.test.ts` and `tests/suite/examples.rs` run each as
a process, on a claude command line that answers from a script.

`.github/ISSUE_TEMPLATE/` holds the forms of an issue: a defect and a request. `CHANGELOG.md` holds the releases,
which release-please writes above the history of furb before 0.2.0.
