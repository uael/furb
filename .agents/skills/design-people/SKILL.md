---
name: design-people
description: Use before you change or judge the socket and its lines, who may do what, an invitation, a login, who is here, a message between people, or a command that a person types and an agent calls.
---
# Decisions: people, the socket and what each can do

What a line may hold stands at the head of `crates/furb-protocol/src/lib.rs`. How a decision is taken stands in `design`.

## The room

Each message says who said it, to whom it goes, and what it is about: a call, a place in a file, or nothing. The daemon writes the
author from the connection. The sender names the reader, so people can talk without waking a model, and an agent hears that talk later as
one block. For people and agents of several machines, and what Pi Roam and others teach, load `design-rooms`. A thread is no part of the core: the kit `discussions` groups messages by what they are about (89 for the room, 38 for threads in the core).

## The socket

One socket for a person on a machine. A face asks for the rows of a session from one on, and says what it wants. Fields are only added, an unknown one is ignored, and an
unknown request is refused alone by its name. No version ends a connection. The socket carries entries and never a layout.

## One action, two doors

What a person can do, an agent can do, and the other way round. furb-land had verbs for the model, slash commands for the person, keys and
clicks for the window, and each list lacked something of the others.

| Option | Weight | Why |
|---|---|---|
| **An action is one Python function, and a command is another way to call it** | 92 | `reload()` and `/reload` are the same code. Its signature gives the arguments, and `COMMANDS` of its kit the name and the help. |
| Two lists, and a check that compares them | 55 | Each action is written twice, and the check comes after the fault. |
| Commands for people alone | 0 | An agent then lacks a power that a person has. |

- `/stop reply12` calls `stop("reply12")`, and `/fork reader model=opus` calls `fork("reader", model="opus")`. A word takes the type that the
  signature gives, and the last text takes the rest of the line, so `/bash cargo test` needs no quotes. `/run` takes any Python.
- A command is an event of the log with its author, and the answer goes to him. The model is told in its next turn what he ran, and is not
  woken by it.
- A kit adds one by naming it in `COMMANDS`. A key, a button and an entry of a menu name that function too, so the window can do nothing
  that has no name.
- What belongs to furb as a whole, such as `reload`, a model, an account, a setting, a session or an update, is a function as well.
- An agent can open, arrange and change a window as a person can. One thing stays apart: nobody speaks in the name of another, so what an agent
  does is signed by the agent.
- What a command left to run belongs to its person to the end: he is told each end under the name of the command, and it wakes no model, which reads it in its next turn. 93, against the room as its owner (10): each background command of a person then paid for a reply.
- What a person types after a name reaches the argument that it means. Each argument takes one word, and the last one all that is left (`words` in `crates/furb-client/widgets/window.py`). A mark in each signature (70): a kit that forgets it loses words and says nothing. Only the arguments that must be there (0): `/drop_wish wish3 not blue` lost the reason. The `check.py` of a kit plays what its lines mean, as `/watch("ls")` in `check/kit.py`.
- The rights of a person hold for a command as for a message.

One check took each function that an agent can call, ran it once as a function and once as a command, and compared the events, and none does so
now. A function with no first line is a fault, since a person could not be offered it. A word with no type takes the type of its default, else a text.

- The window refuses an unknown command with the nearest name. The socket does not, so a model reads it.
- A command has one name, with no kit in front of it, and the list behind `/` shows the kit beside it, 88. `/git:commit` finds it too, and is needed only when two kits give one name. The kit as a part of each name (45): ten kits have a verb of their own name, a program of Python takes no colon, and who searches knows the act and not its kit. An older name goes on as a way to the new one and stands in no list (90, against its end at once, 30: what a person has in his fingers and in his scripts then fails).
- A word that no text can be, such as the show of `read`, can be given through `/run` alone.

## People

| Decision | Weight | Why, and what lost |
|---|---|---|
| **The rights of people stand in the index of the home beside the sessions, and who is here in the daemon** | 90 | They act with no sandbox and no model, for each line of each face, and each agent has a log of its own that knows no other. A log of the people (45) is a second reader and writer of rows for ten names. The log of `main` (45) mixes what no agent hears into what one heard. A state of an agent (20) waits for its step |
| **Each face reaches the daemon by `join` of `furb-protocol`: at home by the socket, on another machine by `furb link` behind ssh, with the same lines** | 88 | One way to a session, so the start of a daemon, a login and a lost link are written once. Two ways that differ (55) are each mended alone |
| **ssh lets a person in, and his key runs `furb link` alone, with his name in `FURB_AS`** | 80 | The line in `authorized_keys` has `restrict,command=`, so the machine proves who he is and furb holds no secret. A phone has no ssh, so the next row stands beside it. A login of furb (10) and a port of furb (0) are one more thing to keep safe |
| **For a phone and with no ssh `tailscale serve` of the machine leads to a page that draws the window** | 88 | The page stands on 127.0.0.1, where each program could say who comes, so a device also brings a secret of its own, which a code from the screen gives it once. The `AGENTS.md` of the kit `remote`, in a repository of its own, has the rest. The page is for the owner alone: its inside runs on the machine at home with all that he may do there, so a guest gets none |
| **Four rights in one order: nothing, read, speak, command** | 86 | Each holds those before it, so a person can say what a guest may do in one word. A right for each call (40) is a table that nobody reads |
| **An agent takes rights and gives none** | 90 | It does what each speaker asks, so a guest would get more than he has by asking for it. Only a command that a person typed gives a right, so the verb of the kit `invite` stands below the line of what a model reads. The daemon tells them apart by the line: one of an agent is refused, and a program that a person ran in it counts as his (`his` in `crates/furb-daemon/src/core.rs`) |
| **First programs and a type that calls something need the right to command** | 93 | Both run as they stand, with no model between. To refuse them to everybody (35) takes a power from the owner |
| **A lost right ends at once what rests on it** | 89 | His windows, his commands, his asks and the questions that wait for him. To let them run out (40) leaves a guest at work who is out |
| **An agent reads with its next turn that a right was given, changed or ended, and never who opens or closes a window. None of it wakes a model. `What::Allow` tells it nobody yet** | 87 | It speaks to people whose rights decide what it may do for them, and `/allow` goes past its sandbox, so nothing else tells it. To tell each coming and going too (30): each window that opens is a line that changes no step. To tell nothing (45): it goes on with who is out |
| **Who comes and goes stands in the list of people, and no line of the past says it** | 80 | A link that breaks and comes back says nothing to anybody. Before, who closed his window counted as gone after 10 seconds (80), since with no such time (45) each break was two lines |
| **The row of an ask names who asked, and the host writes him into the text that the agent hears** | 88 | An engine of any build takes it, and the model reads no code for it. A sixth word for the engine (0) stopped each agent that an older build began |
| **The kit `invite` writes the key, and the core knows no `authorized_keys`** | 88 | It looks at the key, gives the right by `allow()`, and only then writes the line, so a key never opens before its right stands. The same in Rust (55) was a file of its own for a thing that one kit does |
| **The daemon itself takes `/allow <name> <may>`** | 90 | It acts also while an agent computes for a minute. Through the sandbox of an agent (40) a lost right waits for the end of its step |
| **A key of somebody who is out stays until the next invitation** | 82 | It opens nothing, since the daemon asks for his right at each line. To take it out at once (60) lets the daemon write in `~/.ssh` |
| **A draft is kept by the daemon for each person, for all his faces, and a line that has no answer by the face that said it** | 88 | One file for each person (40): two windows of one person write over each other, and after a restart the host refuses what he did send. A line that is said again after a cut bears its key, so it counts once |
| **Whose face says nothing for 35 seconds counts as gone (`HERE`)** | 85 | A machine that sleeps closes no link, so the others would read that its person is here. The keepalive of ssh (50) is a setting of the machine of the owner |
| **An answer stands in the turn of the agent under the name of who gave it** | 88 | Several people can answer the same question, and what a person said stays through a compaction. His name in the value (30) changes the type. A note with his name alone (70) loses his words at the next compaction |

## An agent that speaks to another session

Each agent is a session. It reaches another one by its name, as `ask(str, "..", "kits")` or `say("..", "kits")`, or by `furb ask NAME` in a command, and both belong to one person. When several bear the name, that of its own project is meant. The one that hears it has to read who spoke.

| Question | Taken | Weight, and the strongest other |
|---|---|---|
| How the session knows that an agent speaks | Each command of an agent has the id of its session in `FURB_SESSION`, and `furb` says it as `by` beside the line | 88. The words of the person (0): the other agent took them for his, and `furb say /allow` gave a right that no agent may give. The process above the client (40): each system tells it in another way, and a command can outlive it |
| What right such a line has | It is taken only by a link of the owner, and then has the rights of the person for whom that agent works (`person` in `crates/furb-daemon/src/core.rs`). It gives no right, says no yes to what a project brings, and answers no question to people | 90. The right that the name has (0): each name without `@` in front may command, so a guest would by saying `by` |
| Whether this is a border | No. An agent that takes the variable away speaks as the person, since it runs with his account. It keeps honest work signed | 85. A secret for each agent (30): the same account reads it |
| Where the answer goes | To `furb ask`, which waits. What it asks goes to the people of its session | 86. A line back into the other session (55): it is asked while it waits for this very answer |
| Where the words go that an agent says to the name of another one | There, inside the daemon, from the row of its log that holds them (`others` in `crates/furb-daemon/src/core.rs`). It is told when nobody has that name | 90. In its own log alone (0): nobody waited any more, so six messages were lost with no word. Refused with the way that works (60): each asker is shown by that name, and the instructions say to speak to who asked |
| How a question gets there | Inside the daemon, with the id of the asker and the name of the call as its key, so a start says it again and it counts once. A stop goes the same way and stops it there (`begins` and `holds`) | 88. A job of `furb ask` (40): its stop reaches nobody, so the other one worked on for nobody. A client in a thread (30): it reads each row of all agents there for hours. A second socket between daemons (35): one more door with rights of its own |
| A `by` whose session does not stand in this home | It means nothing, and the person of the link speaks, so a check that an agent starts in a home of its own plays a person | 85. To take each variable away in each check (50): the next one forgets it |

## Whom a message reaches

The daemon alone decides it, where each line of a person comes in (90). Before, the window read a name in front by itself and no other door did, so `furb say "@kits words"` went to main and nobody heard of it. A second reading in `furb say` (45) leaves out each client to come.

| A message begins with | It goes | Weight, and the strongest other |
|---|---|---|
| `@` and the name of an agent of this project | To him, with the name | 90. Only when the line names no agent (74): the window then needs a rule of its own |
| A name of an agent and a person | To the person | 78. To the person (50): the words wake nobody |
| The name of an agent that ended | Whole to where he stands, as a name that nobody has | 85. Whole to main (40): who wrote them believes that the other one read them |
| No name | To the session that the line names, in which he stands | 90. The client keeps it and sends it with each word (60): two windows of one person then differ, and an older client sends none. The agent that began last (25): his words follow whoever was begun, and he did not say so |
| Two readers, as `@kits @window` | To the first one | 80. To both (45): one key and two receipts. To the first (40): the second never hears of it |
| A file, a word such as `@media`, or a name that nobody has | Whole to where he stands, and the receipt says where | 88. Refused (30): people write such words |

- What an agent says by `say(text, to)` is never looked at: he names his reader, and one that nobody has is told to him.
- A line that comes again is looked for by its key in the log of its session alone. An agent that began or ended between would else give it a second reader. A deleted agent took his log along, so such a line counts as new.
- `furb say` and `furb ask` do not say where words went that begin with `@`.

A right to speak is worth the account of the owner, since an agent does what it is asked with his files and commands. The invitation says so.

## The list of all sessions

What is asked and what comes back stands in `What::Sessions` and `Stands` of `crates/furb-protocol/src/lib.rs`. One daemon holds all sessions now. The weights are of the time when each folder had its own.

| Question | Taken | Weight, and the strongest other |
|---|---|---|
| Where the state comes from | The daemon has it at hand, from the index and the log of what was at work at its start | The logs, read only, had 90: 321 agents took 0.09 to 0.18 s. The look `agents` at each socket (45): it took 1.5 to 4.5 s in a session of 321 agents, and held its loop as long. A file with the state that each daemon writes (60): a second truth, which an older build does not write and a kill leaves wrong |
| Who answers a window | The socket, and each change comes by itself (`Told::Sessions`). A script takes `furb sessions --json` | `furb sessions --json` for the window too had 92, and the socket 76: a session that hung answered for none. A thread of its own for each step took that reason away |
| Where the name of a session stands | In the index, and beside its past in the log (`Log::name`), so that a log alone brings it back. Its older names stand in `Stand` | Two files in its folder, one name to a line, had 92. One file of fields, `label.json`, written whole under a lock (45): eight renames at once needed the lock, its wait and its fault, and who gave a name was a field that each writer had to keep. In the log (40): a session at rest would need a daemon to be renamed. One file for all sessions (55): it names what is gone, and does not go to the trash along |
| What it means to put a session away | `ended` in the index, which a word to it takes away. Its work ends, and who asked it hears so (`What::End`) | 88. To end it first (45): who tidies his list loses work that still runs |
| Who makes a name | The first one of a folder is `main` and stays so. For a further one the kit `naming` lets the agent itself name it, as soon as the words of a person name some work. Until then it is called `main2` or the next number, and his first words stand apart in `first` | A cheap model beside the first reply had 88. The first words as a name (30): the list then held a greeting, a notice of furb and sentences cut in the middle. The agent itself (50): one more rule in the text that each agent reads at each reply |
| How a folder that moved finds its sessions | The index notes the number of the folder of each project on the disk (`mark` in `crates/furb-daemon/src/site.rs`), and a project whose folder is gone goes on where that number stands now | 82. The path alone (30): the session stands under a name that nobody asks for. A file in the folder of the project (45): furb writes nothing there unasked |
| What a removed session leaves | Nothing: one rename to a name that no start takes for a session, and from there the trash of the system | 92. Copy and delete (35): a kill leaves two halves |
| Whether an open window brings back what was ended | No. An ended session opens again by a word to it alone | 90. As after a crash (0): nothing with an open window could be ended or removed |

| What happens | What holds |
|---|---|
| Two windows act at once | One daemon takes one line after the other |
| A kill in the middle of a removal | The folder stands whole, or it has the name that ends with `.gone`, which the next start brings into the trash (`sweep` in `crates/furb-daemon/src/site.rs`) |
| Somebody opens it while it is removed | It is taken away once no thread has it (`leaves` in `crates/furb-daemon/src/core.rs`), and each face hears `Told::Removed`. For a lock on a file that can go: who takes it compares its number on the disk with that of its path, and tries anew when they differ |
| A new one begins in the folder of a removed one | It has an id of its own, since none comes from the path |
| A worktree or a folder is deleted | `stands` is `gone`, with the project and the branch of its last start |
| `pause` of an ended or silent one | It is refused: its work would go on at the next opening, and he believes that it is paused |
| A daemon hangs | `furb repair` ends it by its process, since that asks no socket (`takes` of `furb-machine`), and commands and replies go on |
| A log that cannot be read | It comes back from its second copy or begins anew, and one that still does not open stands as halted with its reason. All others work |
| A name that two sessions have | In one project the second gets a number. In two projects it is allowed, and the list and the window show the project behind it |

## What proved false

- **Who may only speak runs no code.** The first programs of an ask and a type that calls something ran with no model between. Both need the right to command now.
- **One more word at the end of an event hurts nobody.** An agent keeps the engine of the build that began it until it changes, and that engine passed over an ask with a sixth word, so nobody was ever answered.
- **A key of a client is enough.** Two people could use the same one, and one key answered two questions. The log now holds it with the name of the person, and other words under that key are lost.
