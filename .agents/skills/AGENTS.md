# The kits of furb

These are the rules of the kits of furb: what a kit is, how a kit loads, how to test a kit, the official kits, and how a
kit extends a session. [`README.md`](README.md) lists the official kits and their parts, [`furb-kit`](furb-kit/SKILL.md)
says how to make and use a kit, and [`docs/skills.md`](../../docs/skills.md) says each field of a manifest and how a
life runs a kit.

## What a kit is

- A skill keeps its usual meaning: instructions that a chain loads when it needs them, with the files that they name. A
  kit is the unit that a person installs, from a folder, git or npm, as a package of Pi or a plugin of Claude Code or
  OpenCode does: it holds code, such as words, processes, providers, window views and themes, and any number of skills.
  The docs name the unit that a person installs a kit, never a skill.
- A kit declares itself in `furb.toml` at its root: its name, its word, its doors and its config. A `SKILL.md` never
  configures a kit: a kit holds one only when its text changes what a model does.
- A kit has two parts that never mix: a word that runs in Monty in the runtime, and a World part, a process that answers
  the acts that the life gives it, as a tool of Pi does.
- The World part is a separate process in any language, Rust where Rust serves best, on a defined protocol with a
  version. furb gives a small client of that protocol for Rust, Python and TypeScript. World acts can come often:
  measure the overhead and choose the fastest transport that serves.
- A process of TypeScript takes `@uael/furb` from npm, whose release comes after the tree. A kit that needs a door newer
  than the last release is written in Python, whose process imports the `furb.skill` of the build that hosts it.
- Python is the one scripting language of the engine, the kits and the window parts. In a word or a kit, write the code
  directly, and never `exec` a source string.
- Keep the kit API a small set of functions that does everything. Take the solution that other projects proved, and
  invent nothing new.
- A kit is complete at 100% and works on every client: most users start with a kit that writes a skill or improves the
  window.
- A value of the engine goes through the protocol through `outward` of `src/wire.rs`: a tuple becomes a JSON list, so a
  turn comes to a client as `[role, text, usage, blocks]`. A test that fakes a frame of the daemon gives it the shape of
  this path, never a guessed one.

## Loading

- Kits load as skills do: an index, progressive disclosure, some by default and the others only when a chain needs them.
  A load shows the interface of a kit, its `.pyi`, when the kit has one, else its source. A verb gives the source of a
  definition as text to edit, and a copy in the project wins over the official kit.
- The setup shows each default kit to each chain, so the default kits together tell at most `KITS` tokens, a wall of
  `crates/xtask/python/tokens.py`, and no long line of the setup stands in two places.
- A chain reads the memory files of a folder when it enters, reads or writes in that folder: a file comes whole the
  first time, and again only when it changed.
- A chain loads each skill that it needs and drops it when it needs it no more. A compaction keeps each skill that the
  chain loaded, whole.
- The catch-up is automatic: at each tip it tells each chain, in one short paragraph, only what changed: the files that
  the chain read or wrote, the time since the last life when it is more than one hour, and the head of git.
- After a crossing, a chain that jumped holds no transcript: a kit that reads the transcript of the source of a chain
  reads it in the life that made the jump.
- A new word of a kit binds the definitions that changed again on each chain, but a name that the new word drops stays
  bound, and a jump plays it again: while a definition uses a name of the module of the kits, bind it again and never
  remove it.
- A life plays the word of each kit as it loaded it at its open or at its last `await reload()`, whatever the build
  serves after. After a change of a kit lands, reload the life that needs it, then check `read("skills://<name>")`
  there.
- `skill(name)` enables the word of a kit only the first time on a life. To play the whole word of a kit again on a
  chain, run `await rung(read("skills://<name>", HIDDEN))`, whose text runs in the module of the kits.
- A life runs the words of the build that it opened on, so a name that the tree adds is missing until the life moves to
  a newer build, and a reload of the calling kit alone breaks it. Before a word of a kit calls a name that another kit
  defines, check `callable(module().get(name))`, and load the other kit from the tree first with `skill(name)`.

## Test a kit

- Prove a door of the kit API from a kit as a person installs it, a folder that a config turns on, and not only from a
  peer that a test attaches by hand, which can reach a path that no kit reaches.
- The suite of a kit with a window part builds the client of that part as a folder that holds `furb/skill.py` and
  `furb/protocol.py` alone, since `import furb` from `src` of a checkout loads the native engine.
- `uv run --script` can give two copies of one program at different paths two cached environments: check the path of the
  program under the config folder of the test and `UV_CACHE_DIR` before you think that a run uses an environment again.
  Fill the cache with the Python of the entry point of the test: wheels for one interpreter can leave another with no
  offline resolve.

## The official kits

- No official kit compiles into the Rust core, which compiles once. MCP commands, the UI and the access to the World use
  the public kit API, so the kit `mcp` proves that a kit can do a complete thing. ACP, when furb adds it, is a kit too.
- An official kit has no privilege.
- A kit that `pins.toml` names lives in a repository of its own, and its folder here is a copy, its suite too, so each
  change of the engine still proves the kit. Edit the copy to try a change on the suites of furb, then land it in the
  repository of the kit and move the pin: the hook `pins` fails until the two agree.
- When a kit needs a door that the kit API does not have, add that door to furb with a test in the same work.
- Learn from the extensions of Pi, of its TUI too, and do better in furb.
- Specify the subscriptions to acts, their order and the synchronization of replies. A World part can advertise the acts
  that it answers, and the order of the advertisements decides which part takes an act, so a kit of permissions can
  refuse a command or a read before another ear does it.
- Keep the configuration of each kit apart. When the limits of spend get a control, the kit `grant` gives it, on until a
  user turns it off, with a small part of the window of its own.
- The skill `furb` teaches the command line and introduces kits, `furb-kit` teaches how to make and use a kit, and each
  other skill `furb-<part>` teaches its part. Each user starts with a request such as a task list or a review interface,
  so this teaching is necessary.
- Find other skills that serve the bar on skills.sh.

## Extend a session

- A model or a user extends a running session at once, at runtime, on every client. A task list is an example of this,
  not a built-in feature: no kit takes a prompt of an operator as a task.
- To prove it, have a model make a control in one running session, and check that it works, that no other project
  changes, and that no ordinary prompt becomes a task.
- A kit can add a rich UI to the window for one session, not only for a project. The components of a session show on
  every client, a later web, desktop or mobile client too, so each has a version.
- The components that a model composes into an interface follow what [Intelligent UI in
  ChatGPT](https://openai.com/index/how-we-built-intelligent-ui/) proved:
  - Primitive components of low level, with state and callbacks, in a syntax that models know from pretraining, here
    Markdown and Python. Prebuilt cards fail at a small change of the request and add the choice of a card, and a new
    syntax spends training on syntax in place of judgment.
  - Defaults that look right with no property set, alone and together, so a model that writes an interface in one
    streamed pass has fewer decisions to make and fewer tokens to write.
  - An interface that works while it streams: an open component closes implicitly, the code of a control comes just
    before the control, and each component keeps its identity and its state across updates, so a control that the
    operator moved stays where it is.
  - Native views on each client from one description. Embedded HTML in the shared styles is only for what the components
    cannot do: an embedded web page looks foreign in a conversation, and many WebViews crashed the mobile app of
    ChatGPT.
- The kit interface and its schema have a version. Older kits work through mappings of compatibility when necessary. A
  breaking change comes only for a serious defect, and only in the parts that it touches.

## Providers and accounts

A provider is added or removed through the window or the JSON of the config, and a life reloads it live: the standing
takes only the change. The Claude command line is a default provider, and one action of the window adds a subscription
of OpenAI. A valid model that is missing or that cannot be used is a defect, and each model sees images. The thinking
budget is a key of the config, 32k by default, which reaches Claude Code too as `MAX_THINKING_TOKENS`. Never turn
thinking off, for Qwen too, and keep the thinking that a provider marks apart from the text.

Tell a subscription from access to an API, mirror the windows and the defaults that a provider configures, and describe
each model of the roster, with a mark on each cheap one. The config gives the command of Claude with its wrapper and its
arguments. A life survives a replacement of that program during an update, and resumes a wait on a limit at once when
the command or the account changes. Named accounts with a policy of switch can replace a wrapper. The config gives an
ordered list of fallbacks for any provider: when the model or the account of an ask reaches its quota, the ask moves to
the next one, and an automatic task, such as the name of a session, takes the same list.
