# The names and the laws of the engine

## Technical names

`engine.pyi` defines each name of the engine, and `AGENTS.md` at the root gives the meanings of fact, question, act,
query and view. This section holds only the names that stand outside the contract.

- outside: a host that makes acts under a site of its own, which is neither the operator nor an act.
- checkpointer: the module of the outside, `checkpoint.py`, that gathers the data of a carry and seeds the next engine
  from it, on the names of the engine; the sandbox loads it as it loads the Kernel, and the fact made holds its text.
- doctrine: prose that says how a model works in furb, and holds no law: `DOCTRINE.md` at the root. The standing names
  the file that a chain reads: `.furb/DOCTRINE.md` of the directory when it holds one; in dev mode, the `DOCTRINE.md` of
  the checkout that holds the directory when it is a worktree of the repository that furb was built from, else of the
  checkout of the build; else the official copy, `~/.furb/DOCTRINE.md`, which furb writes from the doctrine that it
  carries.
- setup: the turns that the engine crafts on the root of a new record, in `setup()` of `chain` in `engine.py`, which the
  contract of `chain` describes. The World gives each kit in the standing as `[name, file, life word, root alone,
  interface]`: the file is `skills://<name>`, which the ear of the skills serves from the word that the life enabled
  last, and the interface is the path that shows the kit, `skills://<name>/<name>.pyi`, or its file when its manifest
  names none. The rung of a kit runs the code of the file in the module of the kits and tells none of it, so the turn
  after it shows the interface alone. The order is measured: the turns before the stand are the same text in each
  directory and for each roster and actor, so a provider can cache them across records, and the life words, as the
  memory of a folder, run after the cd that names their folder. The provider ends the prefix that every chain shares
  with a block that it marks for the cache. No ear makes a rung of the setup. The ear of the kits reads the bare
  paragraph `chain()` of the root at the first stand to know that the engine seeds it, and says the fact teach,
  `("teach", "chain1", "kits", actor, doctrine, count)`, so it plays the kits on no chain. A standing that names no
  doctrine, as that of the World of the suite, seeds no setup, and the kits play as rungs of the ear.
- kit: python that extends the engine from a rung of a text: its word, which defines its names, and, for one that a host
  gives a life, its life word, which starts its work; an official one may have an ear of the World that answers the
  questions that its word defines.
- life word: the python of a kit that its rung runs after its word. A chain that holds the setup of the root, or that
  has a source, runs the words of its kits again, which makes no ear. So the engine runs on it once more, in a rung that
  tells nothing, each life word under which an ear listens, or, in a life whose standing names no doctrine, the World
  plays each one there. In a setup, the life word of each kit runs as a turn of the default actor, after the turn of the
  stand.
- enable: the fact by which the World turns a kit on in a life, with its name, its word, its life word and, for a kit
  that plays on the root alone, root, and, for a skill that a chain plays, the program of the process of the folder that
  it played the skill from, by which the life starts that process and no other of the same name. The World says it at
  the tip, and when a write of the config of the project lands that turns on a kit by its path. A kit plays on every
  chain, or on the root alone and on each chain whose source had it, and on a new chain before the call that made it
  returns. Its rung there tells the word `rung(read('skills://<name>', HIDDEN))` and none of the code, so the turns of a
  chain name each kit that it holds, and a load by `skill()` shows its interface. A kit of a session has no file, so its
  rung tells its code. The World says the fact again when the word of a kit that the life runs changed: each chain that
  has the kit then plays the definitions that the new word changed, each definition that reads a changed name as it
  runs, as a default or a base does, and each name of state that only the new word assigns, as `name =
  globals().setdefault("name", value)`, so a name that the chain holds keeps its value, and the life word does not run
  again. Each chain then plays again, of each kit that the life enabled after it, in that order, the definitions that
  bind or read one of those names. A word that changed no definition plays nothing, so a crossing tells a chain only
  what the new build changed. A kit whose word is blank plays no word.
- made: the fact by which the store names in the record the build that made it, the digest of the engine and of the
  Kernel, the schema of the record, the release, and the texts of the engine and of the Kernel. A crossing, of the open
  of a life that ran another engine and keeps its record, writes the fact made of its build alone, which starts a
  segment.
- digest: the fact by which the provider names in the record what the model of a reply read, one for each request,
  which no chain reads; an audit renders the request again from it.
- carry: the entry `checkpoint` by which an open carries the state of a segment, at its end, to the engine of the next
  segment, which no record keeps: plain data with a version of its own shape, `schema`, apart from the version of the
  record. `gathered` of the checkpointer that the next fact made names holds its shape and gives it, and its `seed`
  makes
  from that data the entries that the next engine boots on. Each name of the past stays taken, an act that a value names
  stands known with its answer and runs nothing, and each chain with an open prompt opens paused while its seed binds
  it,
  then wakes unless a pause stood over it at the tip. A name of the module whose value the record cannot hold is lost,
  and the chain is told. Its `systems`, which the crate writes, holds each chain whose model reads as its system prompt
  an engine that the next life does not run; a crossing ends the turns of each with one tell, `#chainN crossed`, which
  binds the lines of the minified engine that differ as `chainN_diff`, so a chain only grows.
- pending: what the record shows started and not done when boot returns. The opening of a life that does work, in
  `src/life.rs`, says a wake at the tip for each such act that no pause holds and no crash loop parked, so a resume goes
  on from the state of the tip.

## Laws no test holds

- A model does everything with the python that it writes, and knows from the source alone what the engine does with it.
- The engine hosts itself: what it does to the word of a rung it does to itself.
- The system prompt a model reads is the engine, minified with its program kept as it is, and nothing else.
- The engine phrases everything that a model reads, as python, and the World renders nothing.
- Everything that the file defines is public, and what is in engine.py is the API, the same for the model and for the
  operator.
- The defaults of every verb are public names in the file.
- The prompt is the one prose channel of the engine: every exchange of prose between the operator, the models and a
  chain is a prompt.
- A model extends the engine from a step: a kit writes verbs and ears, shows and filters as callables, and
  rebinds names, and it tells notes of its own, from a door or from a rebound verb.
- The engine has no registry, no plugin surface, no permission and no REPL: the record shows who made each act.
- Within a chain, a rung binds, passes and returns any python value, plain or not.
- When its share of the window is high, a model opens a chain with a source, which keeps its whole prefix.
- Compaction is not in the core.
- engine.pyi is the specification of engine.py: it says what the engine is, what is always true of it and what its
  surface is, and never how it is made; it names the ears and the facts as python reads them, and holds every law, so
  engine.py holds no sentence and no comment.
- engine.py depends only on the python interpreter, on the journal and on the ears of the outside that boot is given,
  the World and the Kernel among them, which are held by no verb and bound to no name of the engine.
- A fact is a tuple, its kind first, deconstructed only by match, and nothing of the engine is a class but a text, an
  exit, the name of an act, and the two exceptions.
- The verbs and Text carry their signatures, typed, since a model reads them, but a parameter whose default says its
  type, as on="", carries no annotation; nothing else in engine.py has a type annotation but what ty and a dataclass
  need.
- engine.py has no private names, and a name one thing alone uses lives inside it.
- ty check passes on engine.py.
- There is one root per record, and one process at a time owns a record.
- A chain is a function of the record, and a later boot must offer the same interpreter and the same outside, since a
  record is made again by running its words. A record holds the engine and the Kernel that made each segment, and a
  life of any build of the major replays each segment word by word on them, to the exact state of its tip, and goes on
  with those of its last segment.
- A list that can hold a whole segment, as the entries that boot replays, pops at its end: a pop(0) of monty moves
  each item, so a replay that pops at the head takes a time that grows with the square of the segment.
- A chain is one conversation, and the transcript that a provider caches grows at one end.
- Nothing is told twice, and nothing tells what it does not know: an act tells of itself, and a chain of the rungs it
  asks a model for, with the message of the prompt each advances, of the prompts that it refuses, and of the done of
  an act that one of its rungs made on another chain, or of the pause of the chain of such a prompt.
- A recoverable error is one that a model can correct on another turn: a cut turn, a transient failure of the provider
  or a refusal of its word. The provider gives the next turn the cause and never pauses the chain for it, and it
  retries a transient failure within its backoff first. A failed setting, a missing model, an unsupported input or a
  fault of the host is not recoverable; never retry it as an error of the model. A prompt too long for the context of
  the model is not recoverable either, since the next turn holds the same turns and more. Its refusal is an
  `Overflow`, a `Refused` of its own kind, so `fitted()`, in the life word of the kit compaction, compacts the chain
  to its open prompts before the next reply, and only a second such refusal in a row pauses the chain with its why.
- A change that makes room under the wall and rewrites the code of a fix names that fix, and shows that the test
  of the fix fails on the old form of its cause, since a test that does not hold the failure lets a later change undo
  the fix.
- The engine owns the order of every run, and nothing of a model runs on the loop of the outside.
- A chain with a source reads the transcript of its origin as it stands, where the record is what a later life should
  make it from.
- A kit enters a life as rungs that the World plays, and never enters the module of the engine or the system
  prompt, so a chain that takes one grows at its end.
- A life runs every kit that its record enables, whatever the configs say then, since a record is made again by
  running its words; the World enables at the tip each kit that the host gives it and the record does not hold
  as the host gives it, so a new word of a kit that the life runs reloads it there.
- An ear that makes acts makes each one while it hears the fact that causes it, from what it heard alone and never
  from the disk, so a later life makes it again at the same place; what the disk holds reaches a chain through a
  question that the World answers and that the journal answers again.
- The word of a kit only defines, holds no comment, and binds no name of the engine and none of another kit but those
  that its manifest gives under `replaces`, since the words of all kits run in one module, and it holds no sentence but
  one doctrine of its own, a quote that holds no law, as furb holds its own in DOCTRINE.md; its contract holds its laws.

## The engine

- The engine is the smallest source that runs the core, and it is the system prompt. A model with no training learns how
  its runtime works when it reads it, and links each part of its transcript to the code that put it there, with no hole
  but the World.
- Keep in the engine what a model must know to understand its runtime, such as how to read and edit a text, also when a
  model knows it already. Move a peripheral verb, such as grant, to a kit. A capability that one load of a kit gives
  stays a capability of furb.
- Each capability of the engine is unique, each part has one reason, and the parts compose with no duplication.
- Before you change how furb works, read the whole engine, each line of the system prompt, until you can answer each
  question on it. Examine each habit that comes from another harness before you keep it.
- Explicit execution wins over size: never move the control flow of python into Rust to meet the wall.
- The wall of the engine, `BUDGET` in `crates/xtask/python/tokens.py`, is a decision of the owner, and no agent raises
  it. The hygiene test requires a cost strictly below it, and a smaller engine is better.
- When ruff asks `engine.py` for code that serves only a lint, such as an explicit `return None`, measure its cost in
  the minified engine: a `# noqa: <rule>` costs no token, since `src/minify.rs` removes each comment.
- Room under the wall comes from a new derivation from the meaning of the engine, never from a higher wall: the same
  capabilities and semantics, with more coherence and more meaning in each line. Make it at the end, once the items are
  done, in one reading of the whole engine with every change in it.
- A fix of correctness, consistency or soundness, and a fix that a life needs to resume, lands at once, also over the
  wall or against a law of the contract, which it names. A derivation then brings the engine back under the wall.
- Keep replay in the engine.
- Keep each control policy in the generator that owns its state. The bus delivers events. Each verb assembles its result
  from events and decides what it tells the transcript. The World cancels the run of a command and of a model.
- A second caller of a name that one function holds is a reason to examine the boundary again, not to add a verb.
- Only a value that the record keeps needs a form on the wire: a replay can make a richer value again. Keep the blocks
  of a provider for the next request, not for display.
- Never tell, debug or return a value whose repr shows a heap address or an `id()`, such as a coroutine that nothing
  awaits, a function or a default object: the record keeps the text, and the address follows the state of the allocator,
  which a whole replay may not give again.
- The Kernel runs each complete statement while the model streams the word, with no gate on the whole word. An
  unfinished quote while the model streams is no error, and a regression test holds it. Fix the parse in the REPL of
  Monty when you can.
- Find a coroutine that nothing awaits by a check at runtime after each line in Monty, never from the syntax. furb
  raises an error that suggests `asyncio.create_task(<name>(...))`. Monty raises nothing, so it stays compatible with
  CPython.
- The fork of Monty has no access to the system: it keeps the pure operations on paths and leaves out `os`, `open` and
  each operation on the disk, with no list in furb.
- Use paths of `scratch://`, so a resume can move the scratch directory with no change to the program.

## Teach the model

- The doctrine holds only what code cannot teach: the invariants of the World and of the Kernel that no code shows, and
  how furb differs from a harness of tool calls. The rules of a project go in its `AGENTS.md`.
- It insists most on control flow and parallel work: loops that converge, fan-out, conditions, defs, functions that
  later words call, and oracles as code around `prompt(shape, ...)`.
- It teaches that a model calls itself with `prompt` on the same chain, on another chain or on a new chain, so one rung
  holds a whole task and gives the thinking of its steps to prompts.
- It says to ask the operator through `prompt` from the start, that feedback comes only after a complete response, so
  the model ends its response to get it, and that the whole code of its runtime stands above, as written.
- For a model of tool calls, it says: this harness reads only python, so each tool call is a verb; one word chains many
  calls; each response runs in a sandbox, then the chain asks the model again, as if it had one tool, furb.
- Give positive instructions: say what to do, and do not list what not to do. Weigh each word and each punctuation mark
  of the doctrine, as of the engine: each changes the odds.
- The wall of the doctrine is `DOCTRINE` in `crates/xtask/python/tokens.py`, 1,000 tokens, counted as the quote of its
  read.
- A model writes only python: no fence, no markup of a tool and no narration. A status or a reason goes in a `#`
  comment, and no comment says what the code does. A model that holds the doctrine and still breaks it shows what the
  doctrine lacks. The head of the doctrine may say to apply it strictly from start to end.
- Explain the limits of the sandbox, and the access to the outside through verbs. The doctrine may list the modules of
  the standard library that the sandbox supports.
- A model awaits `bash` directly, as `await bash(...)`, and does not bind each act to a name first. It gathers
  independent acts, and it calls `cd` instead of a `cd` in each command. The doctrine does not ask for an await at the
  top level everywhere.
- When work remains, a model waits for the next event or asks for what is missing, else it closes. A bare `pass` does
  neither.
- Teach to wait for an act or an event, never a plain timed wait. `wait` takes an act as its second argument, and a word
  stops a running wait or command before a `close`.
- The doctrine never tells a model to move to a new chain past a share of its window.
- A model uses again the names that the engine binds in the transcript, as the entry binding says.
- Keep one doctrine for each actor. A change for one model is a hack: remove it once the general doctrine makes that
  model work.

## The setup of a chain

- The setup is crafted assistant turns, which carry intent where user turns carry none. They set habits and can replace
  much of the doctrine, so they are one of the strongest levers. Seed them with real calls, such as a read of a file and
  a run of its text as two calls.
- A setup with an empty turn is broken.
- The doctrine, each kit and each memory file is a read. The tell of a kit never joins the user turn of the read of
  another file.
- The directory, the actor and the roster come from explicit crafted calls, such as `cd('<path>')` and `stand()`. Read
  each memory file only after the `cd` that sets its folder.
- The names of one chain show only at the end of the setup, so new chains, forks and new standings share the longest
  prefix. Choose the order of the setup by measures and coherence: the longest cached prefix on a fork, with filters and
  on a new standing, the cost in tokens, the habits that it sets, and self-hosting.
- A function that makes a chain with the same reads and skills, then prompts it, hits the cache of the prefix, since a
  new chain reads the doctrine, the kits and the memory before its first prompt. Such a helper asks the model of the
  current chain, since a cache belongs to one model.
- CI gates the setup, and the transcript shows each part of it.
- A change of the setup of a chain shows in its pull request the real turns of the root, of a fork and of a filtered
  chain, with long strings and code made short.

## Chains, prompts and threads

- A chain only appends, and nothing breaks the cache of its prefix. An edit adds a version or a delta. A new standing,
  such as a change of model or of roster, appends only its differences, and the life does not open again. A claim that
  something loses the cache of the prefix is a defect or an error to settle at once.
- Tests block a build that lacks or breaks the cache of the prefix. After a change of a provider, test consecutive
  requests through the real client against a local HTTP server: stable routing, the prefix of the input, isolation
  between lives and the reads of the cache that the record keeps, as `tests/suite/world/codex.rs` does. When a life
  starts on a provider or changes to one, check the reuse on consecutive live replies after warmup: correct answers can
  miss the whole cache.
- An agent is a prompt on a chain. A worker is a chain that gathers the knowledge of a subject until its window fills,
  then a new one opens. A thread is a prompt, not a chain.
- Send work to the chain that knows its subject, whatever its model. `read(..., on=c)` prepares its context with no call
  to a model.
- Filters on a fork break the cache of the prefix: a fork that goes on with the same work needs a reason to take them.
  Compare the real shared prefix on new chains, on forks with and without filters and on a new standing, with the whole
  transcript and the identity of the model.
- The claude command line runs one process for each chain. Check forks against the four cache marks that the provider
  takes, and check that images reach the models that see them.
- A reground keeps only the reads of a chain, not its writes.
- Compact only when necessary: a context that grows is cheap with the cache of the prefix, and an early handoff pays
  again for its grounding. A compaction keeps the words of the operator and the instructions whole. A reground that
  fills the window must not start a compaction again in a loop.
- Before a compaction, check which reads the chosen ids keep: a chosen prompt keeps only itself, and each other chosen
  act keeps all that it made, so a chosen rung keeps each read under it. Leave out a large file that the chain can read
  again, since a reground can fill the next window with it.
- Hand off to a new chain before the window fills, with what it does not need filtered out. Do side work in a fork, so
  the chain stays clean.
- A compaction may drop or condense inherited turns as any others.
- Each message of the operator gets an answer, and nothing blocks it: no command and no async call. A test sends several
  messages during a wait: each gets its answer before the close, also when an earlier word ends first
  ([#1273](https://github.com/uael/furb/issues/1273)).
- The operator never wakes a chain by hand. A pause is only for what cannot recover. A failure of a provider is not a
  pause of the operator: the chain tells its root, goes on when the quota resets, and examines the wait again when the
  account changes.
- Give each recoverable error back to the model. The root stays recoverable after an error of the interpreter, such as a
  call to `os.environ`. A missing file does not pause a chain. A wait on an act that does not exist fails and does not
  hang. A model that writes the same statement again in a loop does not spend with no end.
- Waste that the conduct of a model causes and that the engine can prevent is a defect of furb: fix it in the engine,
  and not only in the conduct, as for a thread that the chain asks again at each end of an act that another word awaits.
- A reply of one thread reads the facts of another thread but answers no question of it: when such a reply clears a due,
  a prompt whose word does no other work, such as the choice of a compaction, stays unasked. A thread that the chain
  asks again while a word of another thread owns the act that its work needs costs replies, which a word that awaits
  that act, or that closes, ends.
- To start a missing life word again, run `rung(word, on=chain)` with the exact text from `standing()[4]`: `gathered` of
  `src/furb/checkpoint.py` finds a listening ear by a rung of its lineage whose word is that text.
- When you read a span across a jump, read the transcript of the source too, also when the new chain kept the first
  marker: a filter can keep the marker and drop the replies after it. Count each act once, by its id.
- A word that awaits across a jump ends in the module that it began in, so its own later lines read each name that it
  bound. A later word of the new chain reads none of the names that it bound after the jump: keep the result of an await
  and the steps that use it in one word.
- A long thinking may take hours: the window shows its progress.
- Send a control of the outside to its target. Do not tell a chain its own results again.
- Close a prompt only when its work on its own chain and its questions are settled: work on another chain goes on.
- Choose the form of a follow-up, a question or a note, so that it is easy to change, and measure it again later. Each
  form gets an answer.
- A model edits a rung while it works, a refused one too, and does not write a def again: an edit is a version that
  replay applies from the first difference, with a donor that keeps the parts that ran.

## Record and replay

- Replay is the one source of truth. A drift on the same engine is a hard failure: fix its root cause, with a test.
  Remove each cause of drift by construction: at a replay, each act that an ear of Rust made takes what the record
  holds, so a change of Rust never makes a record drift. An ear whose rule changes, such as which kits a chain takes at
  its birth, makes again at a replay only what the record holds.
- A cold replay changes the whole record into values of the sandbox before boot, so its heap never equals the heap of
  the live life: a repr that shows a heap address differs, and a match of the words of an act cannot bring back the old
  prefix, since the tell of the replayed word holds the new text. Remove the address at the source of the repr, as
  `src/furb/record.py` does for a callable. A replay test of a callable uses it again, also inside a container: a mark
  can compare equal to a callable and not be callable.
- When the address of an object differs at a replay, test a cold boot apart from the restore of an image:
  `Engine::booting` in `src/engine.rs` builds a new sandbox and loads the record before boot. Then change a literal in
  one recorded command alone, such as `echo at 0x1` to `echo at 0x2`: this must still drift.
- The depth of a replay does not grow with the record: frames that pile up are a defect.
- A resume reaches the exact tip with all the history and the controls, with or without a checkpoint, a snapshot or a
  window. A return to an earlier state is no resume. Never put a new life in the place of a resume that failed.
- Each segment replays with its recorded actor and roster, and the new standing applies only at the tip. This is code of
  compatibility, not a carry, and the gates prove it. `docs/promise.md` says what a life can do on each build of its
  major, and [#988](https://github.com/uael/furb/issues/988) tracks a tail that a build cannot replay. The schema of the
  record is not the major of the release. `docs/architecture.md` says how `src/checkpoint.rs` replays on the recorded
  engine and switches at the tip.
- To check a fix of replay, audit the exact record that failed as well as the current one. `furb audit` replays each
  segment but compares the hashes of words and answers only after the last crossing, as `docs/audit.md` says: check that
  its report holds the words that the fix touches.
- Words that agree do not prove that the next input of the model agrees, since `turns()` reads the tell facts. Go on
  with the replay with a scripted reply, and compare its input prefix with the original, as `relived` of
  `tests/conftest.py` does.
- A test that compares a replay with the life that wrote the record replays the record as the store writes and reads it,
  such as through `plain` of `tests/conftest.py`: a record in memory keeps values of the host, such as an exception,
  whose form on the wire differs.
- A checkpoint or a snapshot only saves time: a resume in the window takes at most 15 seconds, with a progress bar, and
  gives the same result without it. A resumed session shows exactly as if the operator never left it, with each
  capability.
- Prefer versioned snapshots of Monty to a checkpoint: one fast way is better than two. When a new format of Monty
  cannot read the image, a slower full replay is acceptable. Most speed comes from plain code, such as fewer
  allocations, better algorithms and some caches: do that part, and skip the last optimizations that add complexity.
- A replay uses the recorded answers, and the World changes after them: after a replay, tell each chain that a change
  touches, in one short paragraph, what changed outside the record. Such a change is no drift.
- One path of replay serves a resume, a fork and an edit: replay the donor up to the first difference, then run the
  edited version.
- Each entry of the record chains to the hash of the entry before it.
- A deleted session moves its record and the files beside it to the trash, and its `.lock` stays in place.
- A birth from a checkpoint makes each chain as the operator, so after a crossing the lineage of a chain stops at its
  own name: derive nothing that must outlive a crossing, such as what a jump keeps, from makers alone.
- A jump runs the program of its source again, so a fact that a word of it said stands again on the new chain. To test
  what a jump keeps of a carry, put a crossing between that word and the jump, and a jump of the root before that
  crossing, as a live life has them.
- To repair a damaged record, keep the original. Check the repaired copy against the original work, with the pending
  messages and answers.
- When a migration changes the names or the order of acts, match each act by kind, maker, chain and arguments. Stop at
  the first difference of content and report it.
- A rewind offers to restore the state of the disk, as Claude Code does. A secret is found and masked before it enters
  the record.
- A later life takes again a reply that an ear of the outside took in the life before it only at a wake of its chain: a
  test of a reply across two lives wakes the root of the second.
