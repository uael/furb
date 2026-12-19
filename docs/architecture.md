# The parts of furb

The engine, `src/furb/engine.py`, depends only on the Python interpreter and on the ears of the outside that boot is
given: the ears of the World and the Kernel.

The crate at the root, `furb`, runs the same file in monty, a python interpreter written in rust, behind an async
API of its own:

- `src/lib.rs` says what the crate gives: `Engine`, whose methods are the verbs of the contract, which `build/verbs.rs`
  makes from the contract, and `Ear`, the one trait of an ear, which a host writes as a generator of rust with `ear`.
- `src/world/` holds the ears of the World that the crate writes, one file for each concern: the files, the commands,
  the host of the process of each kit, the time, the store of the record, the log of a life, the reader of a record with no life, the
  scratch directory, the rules by which a console reads the operator, and the provider of models, which asks each model
  through rig and streams what it writes. The doc comments of `src/world.rs` and of each module say what each does, the
  tables of [`CONTRIBUTING.md`](../CONTRIBUTING.md#the-world-and-the-life) list its files, and `docs/models.md` tells a
  user how furb finds a model and how to choose one.
- `src/skill.rs` says what a kit is and where a host finds the ones that a life runs. Its ear `extensions`
  enables each by a fact that the record keeps, plays its word as a rung on each chain where its manifest says, every
  chain or the root alone, and plays the setup of the root on a new record. `.agents/skills/` holds the official kits, `catchup`, `memory`, `skills`,
  `compaction`, `naming`, `furb-kit`, `web`, `mcp` and `grant`, each a word, a contract and a suite, and `src/world/` holds the ear of
  the World of the one that has one, `skills.rs`. `docs/skills.md` says how a kit works.
- `src/life.rs` opens a life as every host opens one, from one `Opening`: the record, the ears of the crate after the
  ears of the host, the default actor, the roster that the host names or every model of the catalog, and the kits.
  A host adds only its own ears, as the console of its operator. A life opens at the exact state of its tip, from its
  image or by its record, on the engine and the Kernel that the image or the last segment of its record holds, as
  `src/image.rs` and `src/checkpoint.rs` say. An image holds those of the build that wrote it, and a build of the same
  digest of what its session calls reads it. When those of the record are not the ones of this build and the life
  keeps its record, the life crosses: the carry of its tip, which tells each chain the lines of the engine that differ,
  then the fact made of this build, after which the life goes on with this build. `Opening::boot` crosses before the open, by a
  life that inspects; a host opens the life on those texts first, shows it, and then moves it as an open of its own,
  `Engine::cross`, before any word runs. A life that keeps nothing goes on with the engine that it opened on. A record from before the stable cut, the major 3
  of the schema of the record, opens in no life, which says why: the host tells each of its facts, and a window reads
  its threads, read only. Each chain reads as its system prompt the engine
  that it read first, and a new chain with no source the engine that the life runs. `tests/replay` holds records of
  builds before the stable cut, which no life opens. `tests/corpus` holds the records of each release, which each later build must open, as
  `tests/corpus/README.md` says. Each door gives it as `opened` and as `Engine.open`.
- `src/view.rs` and `src/view/` fold the facts of a life into its meaning, which every window shows the same way: the
  state of each act and of each chain, the desk of the operator, the threads of a chain, the spend, and the acts as
  they stood at a moment. It depends on the crate alone, so the host and each door read one fold. `Fold` hears each
  fact, and `Held` keeps the acts that a host told, from which it draws the desk, the threads and the moments.
  The plain shapes that it folds into, an act with its state, and the words in which a person reads a time, a size
  and a count, stand in `crates/wire`, the crate `furb-wire`, which a client links with no engine and no daemon.
- `src/checkpoint.rs` holds the carry of a life across builds: an entry with each chain that lives, its turns, its
  module and its open prompts, from which a life on another engine goes on, and which no record keeps, while
  `gathered` and `seed` of the checkpointer write and read its data. A record crosses where a fact made names texts
  that differ from those before it, which a crossing writes alone. An open by the record replays each segment on the
  texts that its fact made holds, in a life that inspects it, gathers the carry of its tip with the checkpointer that
  the next fact made names, and boots the next engine on that carry and the entries of the next segment, up to the
  last segment, which it replays word by word, so it opens at the exact state of its tip. A life that keeps its
  record keeps the carry of its last crossing beside it, `<record>.carry`, a cache as the image is: its key names each
  entry up to that crossing and what a replay takes from the build beside the texts of the record, and not the texts
  that the build runs, so each later open, of this build or of a later one, boots on it while it agrees and replays
  those segments again when it does not, and each segment before the last crossing replays on its old engine once. A
  life that crosses as `Engine::cross` keeps there the carry that it gathers at its own tip, so the open after it
  replays no segment. A
  tail that a build cannot replay with no drift is a defect, which #988 tracks: the record then opens to read only,
  and nothing forks it into a new life. An entry holds the count of the facts that waited for their ears as the life
  said it, by which a replay says each answer of the outside where the life said it; the texts of the major from
  before that count, which `src/engine/order.rs` lists by digest, replay with a dispatch and a checkpointer that it
  gives them.
- `src/image.rs` holds the image of a life, `<record>.image` beside its record: the session that monty dumps between
  two runs, and the half of the host, which `src/engine/image.rs` gives, with what each ear gives a fresh ear of its
  make, as `Ear::image` and `Ear::imaged` say, and the part of the host of the life, which that host gives and takes
  back before the life loads the image. It is a cache: its key names the tip of the record, the dump version of
  monty, the texts of the engine, of the Kernel and of the checkpointer of the build, the python of the record, the
  version of the meaning of what it holds, whether the scratch directory of the record holds a file, and the digest of
  its body, and the part of the host names the version of its own meaning. serde reads the half and the part by the
  names of their fields, so a build reads the image of another build as monty reads an older dump: a new field takes a
  default, and a change of meaning raises the version. A life that keeps its record drops the image once it stands on
  the record by the record, so a read and an open that fails leave it. Only a life that keeps its record writes an image,
  since each other life says a fact that its record does not hold. A life of the command line or of the host that
  keeps its record ends with its image. The next life of a build of the same texts
  and versions on the same ears opens from it: it runs no boot, reads no entry
  and says no stand, and each ear takes each act that the ear before it held in flight as an act that an earlier life
  took: it takes a reply, a wait or a prompt again, and closes a command as interrupted, which no view shows as a
  failure. A life that went on from the image and wrote
  no later one, as a life that crashed, kept entries after it: the next life opens from the image and says them again,
  as `Engine::feed` says, so a crash costs its tail alone. Each other open goes by the record, from its first entry.
- `src/engine.rs` opens a life in the sandbox, with each of its concerns in a file of `src/engine/`: it loads the
  engine and the Kernel, each in a namespace of its own, and carries each value between the sandbox and a
  host, whose ears the engine steps as generators. An ear that raises refuses the act that it heard, and starts again
  from a fresh ear when it can, as the Kernel and each ear that `lasting` in `src/ear.rs` made do; the life
  tells the operator once which ear raised and why. A Kernel that raises lost the word of each run it held, so each
  run that is not over then ends refused, with its open wants, and a rung that awaited through a wants is closed, so
  no chain holds a rung as running for ever. A fault that no code of the sandbox catches, as a second excess
  of the bound of a turn in `src/sand.rs`, cuts the run with no `finally`, so the life stops: it
  refuses each later entry with that fault, and gives it to a host as `stopped`.
- The Kernel is `src/furb/kernel.py`, one module that the sandbox loads and the python package imports, each on the
  names of its engine. The checkpointer is `src/furb/checkpoint.py`, which they load the same way, and whose contract
  is `src/furb/checkpoint.pyi`: its `gathered` gives the data of a carry, its `seed` the entries that the next engine
  boots on, and its `birth` the ear that binds a carried module, each on the names of its engine, and the fact made
  holds its text beside the texts of the engine and of the Kernel. The checkpointer that the next fact made names
  gathers each carry, so each later build carries a record the same. `boot` of the engine says a record again, at the
  place of each entry.
  `src/furb/record.py` holds what stands, in the record that boot is given, for a value that no later life makes again
  as it was, and they load it the same way. No gate reads a word before it runs.
- `src/binding.rs` holds the host API that both doors give, each function once: the ears of the crate, the store, the
  opening of a life, the catalog, the kits and the images. A door holds only how a value of its
  language crosses, its `Engine` and its `Act`, and the loop that drives them. The `Engine` of each door has the same
  methods, one for each verb of the contract, which the build makes from the contract.
- `src/binding/py.rs`, behind the `python` feature, is the door to python. `crates/python` is the package `furb-monty`,
  whose module `furb_monty.engine` gives every name of the contract over one life in the sandbox, and
  `FURB_ENGINE=monty` makes `from furb import engine` give it. On the engine of this interpreter,
  `src/furb/awaits.py` holds the await of an act from outside a run: the package binds its `Act` in the engine, so the
  engine says only the await of a word, which the Kernel steps.
- `crates/cli/` is `furb-cli`, the second package of the workspace of the crate, whose program is `furb`, on clap. With
  no command it hands the terminal to the window, `furb-window`, which it finds in `FURB_WINDOW`, beside itself, on
  PATH, or in the target of the checkout it was built from. A program that wants a life dials the daemon, as
  `docs/protocol.md` says. `prompt`, `turns`, `run` and `skills` each open one life on a record, but `prompt` says its
  message through the daemon, as a window says it, when the daemon holds the life of the record, and with `--hold
  <task>` first opens the life in the daemon, pinned by the name of the task, so an agent runs a life with no window and
  each window lists it with what holds it, which `end` ends, and `lives` lists each life that the daemon holds with what
  holds it; `facts` prints each fact of a record with no life,
  `catalog` shows where the models came from, and `host` serves the
  daemon of the machine of `furb-host`. The package `furb`
  depends on the wheel of `furb-cli`, so `pip install furb` gives the command `furb`.
- `crates/host/` is `furb-host`, the third package of the workspace of the crate, on the public API of `furb` alone. Its
  `Life::spawn` opens a life on a thread of its own, which owns the engine, and gives a `LifeHandle` that any thread
  holds: it says a command to the life and reads the events of the life in order, from any place of its log. The
  log of a life that opens by its record lets go of each fact of its past once it told it, since the record holds
  it, and of each fact that an open told, which the file of the log of the record holds. A life
  that told a tail of facts that no image of it holds writes its image and goes on, so an open after a crash feeds
  only what follows that image. At its end the thread writes the image of the life, with what the life keeps of the
  events that it told, so the next life of the record stands where this one stood: it reads no fact of the record,
  and its first screen is the last screen of the life before. A life with no image tells the past of its record
  first, then opens by the record. A fault that stops the sandbox ends the life, and its record keeps each fact up to the
  fault. The
  crate holds the one list of the ears of the host that each life hears: the console of the operator, and the ear
  that tells each fact as events, each act with the meaning that `furb::view` folds, which the verbs of the desk,
  the threads and the moments serve from the same fold. `protocol`, which the crate `furb-wire` holds and the host
  gives again, is the one protocol of the daemon, a `Verb` and a `Frame` of JSON lines with the version `PROTOCOL`,
  `transport` the socket or the pipe of the machine, TCP and WebSocket on the tailnet, behind a `Dialer` and an
  `Identity`, and the door of the windows, a WebSocket on loopback that lets in the
  peer that gives the token of `window.json`, `access` the role of each login of the network from `host.json`,
  `serve` the door to one peer, which checks the role of each verb, `stall` the watch of each life, which
  stands outside it and tells its windows and its root when it holds an open act and says no fact, or a rung with a word that no act lives beside, or a reply of a model that writes nothing, while a thread that rests waits on purpose, `opens` how far
  the open of each life stands, which each window of the life hears as frames while the life opens, and `daemon` the
  daemon of the machine, which holds each life by its record while a window or a pin of `holders` holds it, and gives its place to
  a new build at a handover. `furb host` serves it, and `furb host upgrade` hands it over. `docs/protocol.md` says the
  protocol, and `bun run protocol` writes `crates/host/protocol.schema.json` from the crate, then from it the types of
  each client of the daemon: `crates/typescript/src/protocol.ts`, and `src/furb/protocol.py`, the types of `furb.skill`,
  the client of the process of a skill in Python, which it makes through `cargo xtask protocol`.

- `crates/window/` is `furb-window`, the fourth package of the workspace of the crate: the window of furb, in Rust on
  the Rust package of OpenTUI. It maps `crates/client`, the crate `furb-client`, the client with no drawing that
  decides what each window shows, and speaks to the daemon of each machine on the protocol and the transport of
  `furb-host`, on this computer, on the tailnet or by TLS. It draws the cards of each machine, which the verb `cards`
  of the daemon gives and which it keeps in a file for its next first frame, the thread as Python, the bar of its
  time, the chains, the context, the review of the changes, the models and their efforts, and the views of the kits.
  Its input sends a message to the open thread, to a new thread of a session, or to a new session, as the line of
  the launcher under it says. Its title counts what waits for the operator, and the desktop tells him of it while
  the terminal has no focus.
  `cargo run -p furb-window` starts it, and so does `furb` with no command. The packages of PyPI and npm do not carry
  it yet.
  `crates/window/Cargo.toml` pins OpenTUI at one commit, and `crates/window/build.rs` makes its native library with Zig
  into `target/opentui`, once for each commit. So the first cargo command over the workspace in a tree needs `zig` on
  PATH at the version that the commit asks, 0.17.1, and takes about two minutes more. A tree whose `target/opentui`
  holds the library runs no Zig, as a tree of `cargo xtask tree new` does, and `uv sync` and `bun run build` need none.
  Its tests drive a headless app on a real daemon. `crates/window/tests/screens` holds each capture of a frame as text,
  a snapshot of insta, and `INSTA_UPDATE=always cargo test -p furb-window` draws each capture again.
  `FURB_CELLS=<folder>` writes the cells of each capture there as JSON, with the colors of the frame.
  [`CONTRIBUTING.md`](../CONTRIBUTING.md#the-window) lists its files.
- `crates/frames/` is `furb-frames`, the fifth package of the workspace: the frames of the window, in the one format
  that a model reads for the window and for any other program in a terminal. `furb-frames capture` runs the real
  `furb-window` in tmux at 120 by 40, 80 by 24 and 200 by 60, on a daemon whose claude command line answers each turn
  from the words of the walk, so it asks no model and no network, and walks each scenario of
  `crates/frames/src/scenario.rs` that the window has. It writes in `target/frames/<cols>x<rows>/` the recording of each
  walk in the format 3 of asciinema, and the key frames that its replay through the terminal of Ghostty that OpenTUI embeds gives: at each
  step a text, the cells as JSON and an image, and every 200 ms where the screen changed, a text and the cells. It then
  writes the findings of the probes, which hold each frame to the tokens of the window, and the compare of each scenario
  with the two winner frames of the other programs that `FURB_RIVALS` names, which stay out of the repository.
  `furb-frames replay <cast>` gives the key frames of any recording, `probe` the findings of each frame and across
  the sizes of a step, `motion` the measures of a span, and `compare` the compare of a scenario. Its tests run the
  program on recordings and frames that they write, in `crates/frames/tests/suite`.

The TypeScript side is a bun workspace at the root, whose packages are the door below and the examples of
`docs/examples`:

- `crates/typescript` is the crate through N-API. Its views, its queries and its controls are synchronous, and an
  act that is answered later can be awaited. It includes a `Session`: an engine on the ears of the crate, the
  provider among them, and on a console of the operator. `crates/typescript/README.md` says how to use it. Its
  model of a life, `furb/life` in `src/life`, gives the views of a life that every host draws, with no native
  code. `furb/skill`, in `src/skill.ts`, is the client of the process of a kit, which speaks to its life on its stdin
  and its stdout as the protocol says. `bun run build` makes its build in `crates/typescript/dist` again, which its
  tests read.

`docs/examples/` holds the examples of the framework: five short programs for each door, in `python/`,
`typescript/` and `rust/`, which a user runs as they stand, and which `docs/examples/README.md` shows. They stand on
a life as a program holds it, which each door gives with the same names: `src/furb/life.py`, which `furb.open`
gives, `crates/typescript/src/framework.ts`, and `src/life/host.rs`. `tests/outside/test_examples.py`,
`crates/typescript/test/examples.test.ts` and `tests/suite/examples.rs` run each example as a process, on a claude command
line that answers from a script.

`.github/ISSUE_TEMPLATE/` holds the forms of an issue: a defect and a request. `CHANGELOG.md` holds the releases,
which release-please writes above the history of furb before 0.2.0.
