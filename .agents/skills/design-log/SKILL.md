---
name: design-log
description: Use before you change or judge what furb keeps of an agent and how it goes on after a kill: its log, the saved memory, a step and its undo, the name of a call, time or chance, and before you repair a session that does not open.
---
# Decisions: the log and what plays it

One agent is one file, and all that it is comes from that file. The tables, a lost log and its spares stand in `crates/furb-log/AGENTS.md`, the choice of the interpreter in `crates/furb-agent/interpreter/AGENTS.md`, how a decision is taken in `design`.

## The one truth

One SQLite file for each agent. Its log holds each event that the agent heard, and each call that this event caused. The memory of its
sandbox stands in the file `heap` beside it as a cache: it can be thrown away, and the events then make it again. A text of furb, and
a long one that crosses into a new memory, stands once in the table `text`, by its digest. Everything else derives from the log.

One transcript for each agent simplifies more than any other choice: the core is one agent on one file, and the kit alone builds several.

| Option | Weight | Why |
|---|---|---|
| **One file for each agent. One daemon serves a person, and each session is one agent** | 92 | No row, table or function of the log names an agent. An agent that nobody uses goes with its folder. A fork is a copy of a file and owes its source nothing. |
| One file for a session, with three doors in the core: begin, deliver, end | 75 | The core still knows several agents, under other names, and what is unused stays in the file. |
| One file for a session, with facts named by agent and row | 55 | It frees the clients of a number over all agents, and simplifies nothing below them. |
| One daemon for each agent | 45 | Each one has a socket, a lock and a start of its own, and a list of agents has to ask all of them. |

| Question | Taken | The strongest other |
|---|---|---|
| How a word reaches another agent | As the line of a client, whose name is the agent, with the key of the call, inside the daemon: 88. The call stays open in the log of the sender until the receipt or the answer. A start says it again, and a known key gives the same receipt | `furb ask` through `bash`: 80. A judge gave it 90, since it takes each door out of the core. It costs a process for each open ask, of 1.5 to 3.7 MB, and the key does the same work in both |
| Where `ask(to=)` and `say(to=)` stand | In the engine, since `to` is an address, as `@people` is: 85 | The kit says both verbs again: 75. Two forms of one verb |
| How a fork is made | `cp` clones the file and then its `-wal` while a read holds both still, and each key goes out (`Log::copy`): 88. Its saved memory and how it stood come along, so only one from an earlier row plays the past again | `vacuum into`: 60, since it writes the whole past again. A clone by the system call: 80, with `unsafe` and none on Linux |
| A log of another version | It is refused by its number with what to do, and stays as it is: 90. Nobody writes code for older logs | A step that brings it up: 40. It is used once, and stays in the code for ever |
| What `agents()` lists | Those that live, and those that have ended when asked: 85 | All, with a mark: 60. The list of a long session grows for ever in the turns of who reads it |

The file carries the version of its tables (93). A furb refuses a log of any other one, which stays as it is (`VERSION` in `crates/furb-log/src/lib.rs`). Refused: to look at each start which column is missing (45), since an older furb then writes into a log that it does
not understand.

furb writes over no file that it did not make, and deletes none that it cannot read.

| What stands in the place of a file of furb | What furb does | Weight, and the strongest other |
|---|---|---|
| No log, an empty one, or a file of another program | With a second copy of the log it goes on from there, and what stood in the place goes into the folder `damaged<time>` beside it. With none it begins anew, as in the next row | 94. An empty file is a new log (0): a torn one would be, too |
| A log is gone, and its jobs or its last writes still stand | With no second copy the agent begins anew, past each row that was lost, and reads where what is left of its log lies. A new log is made beside its place and then takes its name, so furb never leaves a half one | 84. Refuse (60): what still holds the past helps nobody. Begin anew at the first row (0): new calls would take the names of old jobs |
| Something else than a file that furb can make again, such as a snapshot, or a part of one | It gets another name, `<name>.aside1`, and furb makes its own anew | 90. Refuse (55): nothing of the session is lost with it |
| Something in the place of the socket | It goes once this daemon holds the lock, since nobody else can serve then | To refuse what is no socket and name it had 90, and to delete it 0, so this is a gap |

The log carries `furb` as the `application_id` of SQLite. Each other file that furb keeps for itself has a first line with its kind, version
and length (90). A snapshot also carries a print of its text (`print` in `crates/furb-agent/src/host.rs`), since a wrong byte in the memory of an agent shows nowhere else (88). Without one (60), an open reads that memory once less.

## A session that does not open

It is repaired until that same session opens and goes on. It holds weeks of work that no summary brings back, so a new one is never the way out while a repair is left to try.
1. Copy its folder whole, with `log-wal`, and its second copy in `spares/` of the home, before anything else touches it, and work on the copy in a `FURB_HOME` of its own.
2. `furb log NAME --faults` names the event at which it stops, and `furb repair` says what is wrong with the file. When the text of furb or a kit is at fault, repair that, and play the copy on it.
3. When the log is, repair the copy by code, and compare it with the original by key: each message of a person, each open ask and each answer stands there.
4. Put it in place only once the copy went on with a real message. The case becomes a story of `check/stories.toml`.
5. Tell the person at the start how long the repair takes, and again when that changes. Run the very command with which he opens the session yourself, and only after it opened tell him once, unasked, with that command and no question before it. The same holds for a window that is repaired.

Before you say that a word is lost, read each place that can hold it, the messages of people first, and name them: `spares/`, the folders `damaged<time>`, the last requests to the model in `jobs/reply*/ask.json`, and what the program of the provider keeps.
Only when a run showed that no repair opens the session, a new one takes all of it from these places: each word of a person, those too that this session had taken over from earlier ones, the open asks, the agents and what they know, compared by key as in 3. Its first words to the person say which session is gone, and why.

## What a release will promise

That a past plays again with no difference goes before speed, also where a session that differs would still open.

Until the first stable release a log from before is refused, and no code for it is written. From then on a session that one version made opens, goes on
and plays again with no difference in each later one, and no major version ends that. The same holds for one that somebody got from another person and opens in his own furb. So each thing that a past rests on carries a version from the start. At a release a real
session of it is kept as a file. A check opens it twice on the build that made it, and then on each newer build, under another home and another user, and no call that the log holds differs. A change that it does not survive brings the step that lifts it.
One kind of change has no such step: another interpreter that gives another value for the same program. A past that differs there stays with the interpreter that made it, so furb goes on bringing each one that a release had.
No stable release goes out before that check opened, went on with and played again a kept session of the version before, with no difference. The command that makes a release refuses while the check is red or was not played on this build.

## A step

An event, the calls that it caused and the state of each open ask stand in one transaction, or none of them does. The memory
follows when the work since the last save passes a bound, or when the agent rests (88, against 60 for a save at each step).
What a program does between two awaits is thus one step. When a step runs past its limit or breaks a law of the door, it
leaves no row, and the agent hears why (`blame` in `crates/furb-daemon/src/work.rs`). The sandbox then opens again from its pages and the few events after
them, as at each start, so the undo has no path of its own. A replay meets no event that was cut, so no limit of time enters it.

A save goes to a file of its own, which is written whole beside the last one and then takes its place (92). The thread that
serves the session wrote it into the log before (0): 6 to 9 MB for each agent, during which no command began and no end was heard, for up
to 4.4 s on a busy machine. A second file of SQLite (70) also lets the thread go, but no sandbox can map it. A save that fails costs only
time, so the agent goes on and the next one takes each page (85, against 40 for the end of the daemon).

A sandbox maps that file, or the snapshot where nothing was saved yet (92). An agent then has for itself only the pages that it changed:
0.07 MB at rest and 5.5 MB after a step, where a copy takes 19.2 MB. So no file of furb is ever changed in place.

After a cut the same agent goes on: what the event was for is stopped, and the agent hears why. Only an agent that cannot hear that either
stands still, and the window says why (85). Refused: to let the programs go at once (60), since one
bad event would then cost all that runs. To halt after two tries (10), since one bad wait then ends a session.

An agent knows an entry once a step of it took the event that brings it (95). That step alone ends the delivery of a stop, and it alone gives the
right to write over a file whose text the event brought. What a write may replace is fixed at the step that made the write. Refused: the
moment when the daemon puts the event in the queue (10), since a kill or a long word then stands between the log and the agent.

Chance comes from the id of the session, which is drawn at its birth, with the row and the time (92), so a session plays again the same and no
two sessions draw the same. Refused: an event for each draw (70), since it costs a row and tells nothing more. The time alone (60), since
who knows the hour knows the number.

The collector of Python should run only while code of a program or of a kit does (88). Nothing holds that now: it runs at any line. It runs the
cleanup of lost programs at any line, and that can start a call in the middle of a loop over the calls. What a program calls copies its list first.
Refused: such copies alone (50), since the next loop forgets one. No collector (30), since the sandbox then only grows.

A program that waits for itself, or in a ring with others, is not refused: the agent is asked again, as at each wait for nothing.
Refused: `running` leaves out the program that reads it (55), since two programs that do so still wait for each other, and a list that
hides one of its parts lies to `stop()` and to a count. A stop of a program ends what it awaits too. To end it alone had 90. As asyncio
has it (35), one stop ended all that it waited for, and the program itself went on.

## A new memory

At a cut an agent gets a new memory, with the engine of now, and every name comes along, by `crosses.py` beside the kernel. No line of his runs a second time.

| Question | Taken | The strongest other |
|---|---|---|
| What brings them | A text of its own, which the host runs in both memories at that moment: 92. One that is repaired reaches each session, whatever its engine | A part of the kernel: 70. That is as old as its session, so the fault of one release stays in all that began with it |
| One name cannot come along, such as a generator half way | None does. The past is cut in the memory that stands, where no kit hears a `begin`, since its jobs run on there. The agent reads which it was, and the first cut after its `del` brings the newest furb: 88 | It goes, and its agent is told: 60. So each cut took all classes, closures and enums, and hardly an agent noticed |
| How a def crosses | As its compiled code, with the lines of its text beside it: 90. A default keeps its value, and two that share a variable still do | Its text runs again: 60. It has no closure, each decorator acts twice, and to seek it took half of the time |
| Another Python | Refused by its magic number, so the session stays in its memory with the interpreter that made it: 85 | From the lines beside each code: 70 once one comes, and nothing to do before |

A class is made with nothing in it and filled then, so no `__init_subclass__` and no decorator hears of it. Its keys go in first, or their order is lost. What an agent holds of furb itself, such as `calls` or a verb, becomes that of the new memory. Each name goes in a row with its line and its own part, as since 0.5.0: the kits of an old session are as old as it, and read these rows.

## The name of a call

The place of its row in the log of its agent (90). No counter exists, so two calls of one agent can never share a name. Outside its log a
call is named with its agent, as the key of a word to another agent is.
Refused: a counter in the sandbox (70), since a copy repeats it. The word, the task and the place (60), since it is long and only needed
where programs run again.

A call that makes an agent stays open until the creation of that agent stands in its log, and the creation is the first event that the agent hears.
A kill between the two says the call again at the next start, and its key finds the file that was made. So one call makes one agent, and no
copy ever takes itself for its source.

A living agent can take another name (92), and that changes nothing which has the old one: its folder and each key bear its id, which it keeps for ever. So a kill falls before the new name or after it. What people read, and only that, has the name of now. Each older name still finds it, and when several fit, the one that bears it now, that of the same project, then the newest (`named` in `crates/furb-daemon/src/core.rs`). While the name of its birth was the address, such a history of names lost (55): it took 130 lines, two agents with one name needed a third name, `window~1`, and each client had to be moved in order.
Refused: the folder moves too, by a swap with a link (60). It needs a repair for each step that a kill cuts, and each job, save and path that SQLite holds has to follow it.

## Time

| Option | Weight | Why |
|---|---|---|
| **Time is a value of each event, and a deadline is a call** | 91 | The core never reads a clock. A replay gets the same times, and a test moves time by a number. |
| Order alone, with no time in the core | 48 | The purest form. But `sleep`, a timeout and a retry at the reset of a limit then need a timer of their own in each part outside. |
| The core reads the clock where it needs it | 6 | A past program then reads the present, and a test must wait. |

Four rules follow:

- Order comes from the row of the log and never from a time, so a clock that moves back changes no order. The daemon gives no event an
  earlier time than the one before it.
- Only a deadline that a program or a person asked for can wake anything. No rule reads how old a thing is, so silence is never a signal.
- The limit of a command belongs to its job, which counts only while the machine is awake. A `sleep` names a moment, so it ends when that
  moment has passed, also after the machine slept.
- The limit of a step is fuel: a count of the instructions that the interpreter ran, never a time (87, against 62 for a clock of the daemon). A
  busy machine then never cuts a good step, the same step ends at the same instruction on each machine, and a test can bound the work of a
  step by a number. The computation on which the interpreter was weighed took 1.56 times as long with fuel, and 1.3 times with a clock. The log still says
  that a step was cut, since another version of the engine may count otherwise.

The price: time stands still inside a step. A program that times a loop of its own reads zero, and it measures with a command instead.

## What proved false

- **The last saved pages are what a copy begins from.** They were older when its source was computing. A copy now plays the events after them again, as each open does.
- **A word between two agents needs one transaction over both.** That was the reason for one file for all of them. The old store already took two: one for the sender, one for the reader. In a probe of two files with 500 kills, the key of the call lost no word and doubled none. The same run without a key doubled 132. Each agent now has a file of its own.
- **A copy of an agent may keep the keys of its source.** A question to a new copy, with a key that the source had seen, got the answer of the source from before the copy was born. A copy now begins with no key at all (`Log::copy`).
- **What stands in the queue of an agent is heard.** A word of one agent to another lay in a queue that nothing woke, and three plays stood still. The daemon now steps each agent until none of them wants more.
