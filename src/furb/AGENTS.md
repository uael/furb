# The names and the laws of the engine

## Technical names

Each name has one meaning, which the contract's sentences use as given here.

`AGENTS.md` at the root gives the meanings of fact, question, act, owner, started, query and view, under The
meanings. The entry of such a name here gives only its form in the engine.

- engine: the program in engine.py, which is the system prompt of a model.
- operator: the person or program that calls the engine from outside a rung.
- outside: a host that makes acts under a site of its own, which is neither the operator nor an act; an act of the
  outside is one that neither the operator nor an act made.
- model: a language model that answers with python code.
- provider: the service that runs a model.
- actor: the operator, or a model at an effort, named model/effort; it answers prompts and makes acts.
- effort: one of the levels of reasoning the World offers, ordered from least to most.
- roster: the actors the World offers, each as its name, its efforts and its window.
- window: the context size of a model in tokens, as its roster entry says.
- share: the part of a window that one model response used.
- standing: what the chains stand on, which the World answers a stand with: the roster, the directory, the default actor
  and the path of the doctrine, each path with `~` in place of the home of the user, as every path that the World writes
  for a model; its one home is the transcript of the chain that the root goes on as, where the done of the last stand
  holds it. A chain tells no standing of its own: a stand that a word makes tells the roster and the actor, and a cd
  tells the directory; the root plays both on itself in its setup, and a chain whose standing names a doctrine plays both again when a later stand
  gives another standing, and at its birth when the stand of the setup that it holds gave another one. The engine reads the directory of the standing nowhere, and the World resolves against it the paths
  of a chain that ran no cd.
- stand: the act that asks the World for the standing, which boot makes on the root as a life opens and again at
  the tip of a later life, and which tells nothing then. A stand that a word makes tells its answer in a paragraph
  headed by its id, which binds the roster and the actor. When the standing at the tip of a later life differs from
  the one before it, each chain whose standing names a doctrine plays `stand()` on itself, as a rung with that word
  and its default actor, and `cd('<directory>')` after it in the same word when the directory changed and no rung
  with no actor, as a word of a model or of the operator, ran a cd on it: a cd that a stand of a chain made is no cd
  of its own. Such a cd that lands while that word waits to run, as the cd of the maker of a new chain before its
  first reply, still wins: once the word ran, the chain plays `cd('<that folder>')` on itself as a rung of its default
  actor, before the life words of its setup and its open. When the path of the doctrine changed, the same word reads
  the new doctrine after them.
- tip: the point of a later life where the journal has said the record again whole, at which boot stands the life
  again, and after which the life goes on past it.
- catch-up: what the official kit catchup does for each chain at each stand, which `.agents/skills/catchup/catchup.pyi`
  says.
- default actor: the actor a prompt goes to when the prompt leaves the actor unsaid, bound as `actor` in the chain.
- World: the ears of the outside that serve the machine, one or many, which reach the disk, the machine, the actors,
  the operator and the record; they answer what is theirs to answer, take what takes time, a command, a wait, a
  prompt to the operator and a reply, and say each done when it ends, and they keep what the journal says to keep.
- checkpointer: the module of the outside, `checkpoint.py`, that gathers the data of a carry and seeds the next engine
  from it, on the names of the engine; the sandbox loads it as it loads the Kernel, and the fact made holds its text.
- Kernel: the ear of the outside that runs rungs: it takes a run, makes a wants as the run while the word waits for
  an act that is not done, and says the run done with what the word gave. It is the loop of asyncio of each word
  while it steps it, so the tasks that asyncio.gather and asyncio.create_task make are its own: it steps them in the
  order that the facts come, each job of the run that waits for an act waits through a wants of the run, and the run is
  done once the word and each of its tasks are over. It refuses, where the word waited, an await that cannot settle:
  of what is neither an act nor a future of that loop, of a chain, of a name of no act, and of the rung or the run of
  the word itself.
- boot: the life, given the journal and the generators of the outside, which binds say, act, drive, get, peek,
  transcript, numbered, offers and lives, binds numbered, offers, drive and lives again to what the journal gives, and
  gives the root. It brings the ear of the journal to life last, so the journal says its record again before boot
  makes the root that the record does not hold and stands the life.
- bus: what boot binds for every verb to speak through: say for a fact, act for an act, and drive for a generator;
  it keeps what each ear waits for, and gives each fact to the ears that wait for it.
- fact: a tuple of its kind, the act it is about, who said it, and its words.
- site: who is speaking, which every fact is said from: the generator while it speaks, the run while it is
  stepped, the operator otherwise.
- kind: the first slot of a fact; for a question, the verb that made it.
- question: a fact that is asked, whose first word is the chain or the thread it is on.
- act: a question, which is over at its done.
- life: one run of the engine, which boot opens and a second boot ends; every act, name and outcome is of it.
- ear: a generator that hears the facts of the life and speaks by yielding one; the ear of an act is given the name
  of the act, and a verb makes it with controlled, so the controls over the act reach it. An ear hears each fact that
  it waits for, and every control; an ear of the engine hears each act that it waits for, and an ear of the outside,
  the World, the Kernel and every other generator that boot is given, hears an act only while no ear before it took
  it, but a chain, which it hears at its birth.
- wait: what an ear says it waits for when it yields no saying: a set of names, so it hears each fact that names one
  of them by its kind, its act, or the kind, the maker or the chain of that act, or the chain of the maker of that
  act; or nothing, so it hears every fact.
- done: the fact that settles the act it names with what the act came to.
- outcome: what an act came to, held under its name once its done lands: the value or the exception.
- id: the name of an act, as a string: its kind and its number among the acts of that kind, as bash1 or read3,
  which python can bind.
- maker: the one that made a question, which its fact says as who said it; for a rung that retells, the rung it
  retells.
- lineage: the act and its makers, one under the other, which the life holds and lineage(name) walks, up to the
  operator or an ear of the outside; under and covers read it, and chains form a tree by maker, from the operator.
- under: what an act is to its ancestors.
- scope: the chain an act is on, or the scope of the thread it is on, and itself for a chain.
- root: chain1, which boot opens.
- chain: an act, chainN, that holds the facts on it, with a module and a working directory of its own;
  with a source it holds, besides, the acts it inherited.
- origin: the chain that a chain with a source stands on.
- source: the chain a new chain retells, by its id, which means the transcript of that chain as it stands with the
  filter applied.
- filter: a callable that says which acts of the transcript up to the source the turns of the new chain keep; take
  makes the filter of the file.
- transcript: the facts on a chain, in the order of the log, which boot adds as they are said; it is the whole state
  of the chain, and its module, its program, its working directory and its turns are read off it. The view gives a
  new list of them at each call, and the view of a kind or of a speaker gives the facts on the chain of that kind
  or that it said, which boot keeps as they are said.
- module: the fact that carries the globals of a chain, which the chain says at its birth and at each replay.
- module of the kits: the dict that the module of a chain holds under `__kits__`, which `module` of the
  engine makes at its first use as a copy of the names of the engine, and in which the Kernel runs the word of a rung of
  a text, as the ear of the kits and the setup make one for each word of a kit. A name of the engine that
  a word of the chain binds, as `picked`, never reaches it, so no binding of a model breaks an ear of a kit. The
  Kernel binds in the module of the chain each other name that a step binds there, and the checkpointer carries it as
  the kits of the chain.
- prefix: the fact that carries what a chain with a source holds of the reading of its origin, which the chain says at
  its birth, before its open; the transcript of the chain holds those facts where the prefix stands.
- cut: the fact that names what the model of a chain reads from it on: the facts that it keeps, then each fact said on
  the chain after it. It takes nothing from the transcript, so a chain only grows; the seed of a carry says one.
- jump: the act by which a chain goes on as another chain, which the chain makes at rest with itself as its source,
  less the acts that each jump drops; a compaction is a jump.
- jumped: the table of the chains that jumped, each to the chain that it went on as. scope follows it, so each name
  of a chain that jumped names the chain that it went on as, except for its reading and its transcript.
- reading: what the model of a chain reads: the facts that its last cut kept, then each fact said on the chain after
  that cut, or the whole transcript of a chain that holds no cut; the turns, a fork and each scan at a fact read it.
  The reading of a chain that jumped is its own, as its model read it.
- carried turn: a fact on a chain about a name that no act of the life holds, as a turn that the chain took from
  another record or from a carry; a chain with a source holds it whole in its setup, and after it as its filter keeps
  its name, so a compaction drops it as any other turn.
- note: one thing a tell says: a paragraph, or the binding of an act.
- paragraph: what one fact that tells stands as in a turn: its notes, with a blank line between two paragraphs.
- header: the first line of a paragraph: # and, with no space, the id of the act it is of, then what happened to
  the act, or the maker of a rung whose word it tells, and no text that the act tells.
- advance: the paragraph the chain tells last before a reply, whose header names the rung it asks for and the prompt
  that rung advances, and which binds the share that the last reply read.
- binding: a statement that binds the name of an act to the act, or a value that the act tells to the id of the act
  and the word of the value, as bash1_command, which a turn shows and a rung the chain writes runs.
- tell: the one fact that carries notes, about the act it is of, which the turns are folded from; a control tells
  its header by one, and the journal keeps a tell only when no act said it.
- turn: one item of what a model reads of a transcript, folded from the tells: a role, python, a usage and blocks.
- prompt: the act that sends a message to an actor and wants a response of a shape.
- message: the text a prompt carries.
- shape: the python type of a response, which a prompt carries by its name.
- response: what a prompt completes with.
- end notice: the prompt of nothing that a chain makes on a prompt that is over when the word that closed it raises
  after that close, so its model reads the raise. An earlier build made one too when an act that a rung of a thread
  made failed after the thread was over; a thread now closes only once no command, wait or prompt under it runs on its chain, and
  the view of the crate still reads those prompts in an older record.
- due: the state of an open thread that a model answers once its step ended, or once a new fact for it came that no
  reply read, as a notice on it, the end of an act of it that no word awaits, or the answer of a question on it; the
  end of an act waits for the end of the step of the thread that runs, and a message of a person asks at once; the
  chain makes one rung of a due thread, and asks it one reply.
- barren: a step that makes nothing and changes no name of its module, also one that raises with no act, or that
  repeats a word of its thread; the third in a row rests its thread until a fact makes it due and asks the operator on
  it, and no other step rests a thread: a word that waits awaits its act.
- thread: a prompt and the prompts on it, in order, each of which names the one before it as its on; a prompt of
  None on a thread that is open is a notice of it, and any other prompt on it is a question, as a message of a
  person that waits for its answer: its own rung answers it in steps, the thread goes on after the answer, and no
  word closes the thread while it waits.
- rung: the run of one word on a chain, and the verb that makes it: with a word its caller wrote, or with no word,
  for a turn of a model.
- reply: the act a chain makes, under the site of a rung, to ask the model of that rung for its word, which the
  World takes and answers with the turn of the model.
- run: the act a chain makes to run the word of a rung, which the Kernel takes and says done with what the word
  gave.
- writing: the fact the World says of the part of the word of a rung that its model finished, while the model
  writes the rest, which the Kernel hears and runs as that rung. It is no act, since the World that awaited one would
  stand in its own call while the part prompts a chain that asks the World for a reply.
- ran: the fact the Kernel says, as a rung, once the part of a writing of that rung is over, with what the part
  raised, which the World hears to end a reply at a part that raised.
- wants: the act a run makes when its word or a task of it waits for an act that is not done, which takes itself as
  it is made, and which the Kernel says done, as that wants, with what that act came to once no pause covers the rung.
- step: one turn of a model and the run of its word, which is one rung.
- ladder: the rungs of one prompt, in order, which the name of that prompt is the door of.
- program: the words of rungs, in order, each under the name of its rung; the program of a ladder is the words of
  its rungs, which its door shows, and the program of a chain is the words of its runs since its last module, as
  python.
- replay: the making of the rungs of a chain again from a donor, which is how a chain with a source stands on its
  origin and how a write of a door edits the program of a ladder.
- donor: the rungs a replay retells, and, for one rung, the rung of the record it stands for, whose acts it shares
  and whose run a Kernel may answer from what it kept.
- globals: python's globals, the dict a rung runs in, which is the engine's module copied for the chain and carried
  by its module.
- command: what bash runs on the machine.
- merged: the state of a command whose stderr flows into its stdout, in the order the command wrote them.
- door: the name of an act, with a part after it or without; the name of a prompt is the door of its ladder, and the
  name of a command with /stdout, /stderr or /stdin after it is a door of that command: the chain of a read serves it
  while the command runs and after it, and the World serves a write of it; the word of a rung adds a door by making an
  act whose ear answers reads of a scheme, and the World serves the rest.
- text: what read gives, and what write is given and gives back as it landed; a Text, with a path and a content.
- show: a callable given the lines of a text, which gives the numbers of the lines the engine tells; span, grep and
  differs make the shows of the file.
- quote: a string between two marks, <s:name> and </s:name>, which binds its name when it runs; a word writes one,
  and the transcript tells each string of more than one line as one.
- doctrine: prose that says how a model works in furb, and holds no law: `DOCTRINE.md` at the root. The standing names
  the file that a chain reads: `.furb/DOCTRINE.md` of the directory when it holds one; in dev mode, the `DOCTRINE.md` of
  the checkout that holds the directory when it is a worktree of the repository that furb was built from, else of the
  checkout of the build; else the official copy, `~/.furb/DOCTRINE.md`, which furb writes from the doctrine that it
  carries. The World reads it in the first turn of the setup of the root.
- crafted rung: a rung with a word and an actor, a turn of that actor that its caller wrote; the crafted rungs of a
  chain take their turns one at a time, in the order they were made, a rung that one of them makes takes its turn
  within the turn of its maker, and every other word of the chain and every prompt to a model wait until none is open.
- setup: the turns that the engine crafts on the root of a new record at its first stand, after the bare turn `chain()`,
  from the standing alone, in `setup()` of `chain` in `engine.py`: the World gives in the standing, after the path of
  the doctrine, each kit that the life runs as `[name, file, life word, root alone]`, the file being
  `skills://<name>`, which the ear of the skills serves from the word that the life enabled last. The root makes crafted
  rungs of its default actor, in this order: the turn `debug(t"{standing()[4]=}")`, the read of the doctrine, the turn
  `rung(read('<file>', HIDDEN))` of each kit of every chain that has a file, whose rung tells the code of the file
  alone in the turn after it and runs that code in the module of the kits of the root, then one turn `stand()` and
  `cd('<the directory of the standing>')`, then the life word of each of those kits, then the fact setup,
  `("setup", "chain1", "chain1")`, which the root says once those rungs ran, then the files and the life words of the
  kits of the root alone, then its open, just before its first prompt. The order is measured: the turns before the
  stand are the same text in each directory and for each roster and actor, so a provider can cache them across records,
  and the life words, as the memory of a folder, run after the cd that names their folder. No ear makes a rung of the
  setup, so the transcript shows each word that ran, and the record holds only the standing that the World gave. Each
  chain with no source holds the facts of the root from `chain()` to the fact setup that are about the root or an act
  under it as its prefix, with the same names, and runs its words again, so every chain shares one prefix, which the
  provider ends with a block that it marks for the cache; a chain born on another standing than the one of that stand
  plays its own turn `stand()` before its open. The ear of the kits reads the bare paragraph `chain()` of the root
  at the first stand to know that the engine seeds it, and says the fact teach, `("teach", "chain1", "kits",
  actor, doctrine, count)`, before the count of enables, so it plays the kits on no chain. A standing that names
  no doctrine, as that of the World of the suite, seeds no setup: the root tells its open at its first stand, the
  kits play as rungs of the ear, and its chains run no cd, so the World resolves their paths against the directory
  of the standing. A later life replays the setup from the standing that the record holds. A life that goes on from a
  carry holds the fact teach and the enables in the turns of its root, where the ear of the kits reads them, so it
  teaches and enables nothing again. An enable that the journal says again plays no rung: the record holds each rung
  that it played, which the life plays again at its place.
- template: a python template string, each interpolation of which carries an expression and its value.
- debug: the verb that tells the interpolations of a template, a tell and no act.
- control: a pause, a wake, a cancel or a close; a close is a cancel with a value, and a cancel a close with
  CancelledError.
- paused: the state of an act while a pause over it stands with no wake after it.
- grant: the act of the official kit grant, which the engine does not hold, that puts a ceiling on a chain:
  dollars, a share of the window, or both.
- ledger: what the grant holds: the dollars of the answers since it was made and the share the last one filled.
- journal: the name under which boot says the record again and keeps each entry: `play` says each entry at its
  place, a fact under the site of its speaker, an act that an ear of the outside or the operator made through the verb
  that binds its kind, else through act, and each ear of the outside hears a fact said again under the name journal,
  as `lives` gives it; `dispatch` says the keep of each entry that the life says past its tip. `feed` gives boot the
  entries that follow the tip of a life that stands, as the entries after an image of the life, which it says again
  by the same code.
- record: the entries the journal keeps, in the order they were said.
- scratch directory: the directory of the machine that the World keeps for a record, which every chain of the record
  shares, which a path of scratch:// names and a command reads as TMPDIR; the opening of a life takes it, and makes
  its files again from the record when it is missing.
- entry: one line of the record: one fact, an act among them.
- plain: the form of a value on the wire, which the World may keep an entry as: nothing, a boolean, a number, a
  string, a list of plain, or a table from a string to plain.
- drift: an act that, made again, does not agree with the record.
- pending: what the record shows started and not done when boot returns: an act that the outside took, as a command, a
  wait, a prompt to the operator or a reply, which the life holds with no fact until a wake that the life says; the
  opening of a life that does work, in `src/life.rs`, says that wake at the tip for each act that no pause holds and no
  crash loop parked, so a resume goes on from the state of the tip.
- kit: python that extends the engine from a rung of a text, which runs in the module of the kits of its
  chain: its word, which defines its names, and, for one that a host gives a life, its life word, which starts its work;
  an official one may have an ear of the World that answers the questions that its word defines.
- enable: the fact by which the World turns a kit on in a life, with its name, its word, its life word and, for
  a kit that plays on the root alone, root, which the record keeps, and, for a skill that a chain plays, the
  program of the process of the folder that it played the skill from, by which the life starts that process and no
  other of the same name; the World says it at the tip, and when a
  write of the config of the project lands that turns on a kit by its path, and it plays the kit as a rung
  on every chain there is where it plays when it hears the fact, and after it on each chain at its birth where it plays,
  before the call that made the chain returns. A kit plays on every chain, or on the root alone and on each chain
  whose source had it. The World says it again for a kit that the life runs when its word changed: at the
  first stand that the life answers, for the word that the host gives, and when a write of the life lands in the folder of a kit that a config turns
  on. That fact reloads the kit: each chain that has the kit plays the definitions of the new word, its
  imports, functions, classes, types and names in capitals, and each name of state that it assigns, as
  `name = globals().setdefault("name", value)`, so a new name takes its value, each name that the chain holds keeps its
  value, and the life word does not run again. Each chain then plays again the
  definitions of each kit that the life enabled after it, in that order, so a later kit keeps each name that it binds
  again. A kit whose word is blank plays no word: no turn of its file in
  a setup, and no rung on a chain.
- made: the fact by which the store names in the record the build that made it, the digest of the engine and of the
  Kernel, the schema of the record, the release, and the texts of the engine and of the Kernel, which the store says
  as it hears the root of a new record at its birth. A crossing, of the open of a life that ran another engine and
  keeps its record, writes the fact made of its build alone, which starts a segment. A life of any build of the major
  replays each segment word by word on the texts that its fact made holds, and a drift is a defect.
- carry: the entry `checkpoint` by which an open carries the state of a segment, at its end, to the engine of the next
  segment, which no record keeps: plain data with a version of its own shape, `schema`, apart from the version of the
  record. It holds each
  chain that lives with its label, its source, its turns, the definitions of each word, its plain values and whether
  it is paused, each act that a value names with its answer, the last read or write of each path and the last cd that gave a
  folder on each chain, each open prompt, each chain that jumped with the chain that it went on as, and the names that each kind took,
  and no word of a verb by its place. `gathered` of the checkpointer that the next fact made names holds its shape and
  gives it. Its `seed` makes from that data the entries that the next engine boots on, before the next segment, so the
  engine that opens it, and not the one that ran the segment before, says how its own journal makes each chain again. Each name of the past
  stays taken, an act that a value names stands known with its answer and runs nothing, and each chain with an open
  prompt opens paused while its seed binds it, then wakes unless a pause stood over it at the tip, so an open prompt asks its model again
  at once. A name of the module whose value the record
  cannot hold is lost, and the chain is told. Its `systems`, which the crate writes, holds each chain whose model
  reads as its system prompt an engine that the next life does not run, under that engine, minified; a crossing adds
  each chain there and ends the turns of each with one tell, `#chainN crossed`, which binds the lines of the minified
  engine that differ as `chainN_diff`, so a chain only grows.
- life word: the python of a kit that its rung runs after its word, and that the World plays alone on a chain
  whose origin had the kit, since that chain made the rung of its origin again. In a setup, the life word of
  each kit runs as a turn of the default actor, after the turn of the stand.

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
- A drift is a hard error.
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
- The word of a kit only defines, holds no comment, and binds no name of the engine, and it holds no sentence but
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
- The World receives a list of turns and gives back one turn. `src/world/provider/messages.rs` changes the turns into
  the messages of a provider.
- Each user turn runs as written, in the same scope as the code of the model, with the imports of the engine. A string
  of one line binds as python, and a text of more lines as a named quote, `<s:name>`, with no line numbers. A named
  quote binds its name in the module of the chain, so give the text of a function a name other than the function, such
  as `render_source` and `render`.
- A second caller of a name that one function holds is a reason to examine the boundary again, not to add a verb.
- furb is python: a word holds no shell variable such as `$VAR`. A path that starts with `~` is in the home folder, and
  the transcript writes each path of the home folder that way.
- A command that fails gets a useful default with an explicit policy that a word can change, as `ok` and `accepts` do. A
  status with no exception is not always the correct result.
- `peek` reads a partial result, and it ends no act and adds no turn. A result stays available after its act ends.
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
- The limit of 512 KiB, `LARGEST`, applies to what the transcript tells the model, not to the file, and it cuts no line.
- Use paths of `scratch://`, so a resume can move the scratch directory with no change to the program.
- `Text.replace` refuses a missing text and never raises `AttributeError`. With no count, it replaces each match, so
  anchor each replace on a text that only its target holds, such as a field with the line of documentation above it.
- The actor parameter of `rung` is `to`, as in `prompt`. The engine binds `actor` at the level of the module and binds
  no name again.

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
- A chain owns its shared context, its transcript and its module. Any actor uses it, several actors at several efforts
  prompt it, and several prompts run on it at once.
- An agent is a prompt on a chain. A worker is a chain that gathers the knowledge of a subject until its window fills,
  then a new one opens. A thread is a prompt, not a chain.
- Send work to the chain that knows its subject, whatever its model. `read(..., on=c)` prepares its context with no call
  to a model.
- A new chain takes the default actor of the chain of its maker, and a fork the default of its source. A prompt takes
  the actor of its thread unless it names another. With neither, each rung takes the current default of its chain.
  Whether the operator answers a prompt is fixed when the prompt starts. A change of the actor of the standing changes
  each chain, and a change of the roster or of the directory alone keeps the actor.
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
- A compaction may drop or condense inherited turns as any others. A jump keeps the setup, the standings and the changes
  of directory, also when a filter drops them. It waits for running steps and replies of models, not for words that
  wait.
- Several prompts run on one chain at once. The chain sends its requests to its model one at a time, for the reuse of
  the prefix. New input reaches the chain at once, during loops, commands and waits, and a task in the background does
  not block the next reply.
- Each time a chain holds something that its model did not read, it asks the model again, one ask at a time: a message
  of the operator, an answer that wakes its asker, the end of a prompt that a word awaits, a question from another
  chain, an act that fails, or a command that a restart stopped. When such news stays after the model closed its prompt,
  the chain asks its own model a prompt of shape None with no message on that thread. Each message of the operator gets
  an answer, and nothing blocks it: no command and no async call. A test sends several messages during a wait: each gets
  its answer before the close, also when an earlier word ends first ([#1273](https://github.com/uael/furb/issues/1273)).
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
- A reply never holds only `pass`: end the word. The entry barren says when the chain rests a thread.
- When you read a span across a jump, read the transcript of the source too, also when the new chain kept the first
  marker: a filter can keep the marker and drop the replies after it. Count each act once, by its id.
- When work goes on across a jump, keep the result of an await and the steps that use it in one async function: a later
  statement at the top of the new chain cannot read a name that the old word bound after the jump.
- A long thinking may take hours: the window shows its progress.
- Send a control of the outside to its target. Do not tell a chain its own results again.
- `prompt(str, ...)` asks a question, `prompt(None, ...)` sends a notice, and `to=OPERATOR` reaches the operator. A
  closed prompt can open again, an agent may close its intermediate prompts, and cancelled work can resume.
- Close a prompt only when all its work and its questions are settled.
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
