# What was decided and is not built

Read the part of a kit before you build more of it. Each decision was held by a furb of before, and most were measured. The number is its weight out of 100, with the strongest other way behind it. What a kit does today stands in its code. A decision that is built leaves this page.

## agents

| Decision | Weight, and the strongest other |
|---|---|
| An agent reads `start_agent`, `fork` and `consult` alone. The other verbs work unshown, and a start prints who can answer | 80. All seven in the text (50): 167 tokens of each reply for what few agents do |
| `fork()` takes what the copy keeps of the past, as one lambda over `history`, and there are no ready filters | 88. A name for each (45) |
| `bare=True` begins a judge with no instructions, no skills and no words of a kit, and each kit sees `me.given["bare"]` | 87. Each fresh agent so (35): one that works in a repository needs its rules |
| Agents that begin with the same `first_programs` are forks of the first, and read its past from the cache | 88. Each fresh (30): 69 in one day each wrote 47,000 tokens anew |
| Any kit can tell that an agent stands still, with who, why and until when, by an open ask to people that holds the next reply | 88. A flag in the engine (45): nobody is told |
| A pause by a person through another agent says for whom it stands. The first agent of a session is paused by a person alone | 85. A word that names the person (40): an agent could say it of one who did nothing |
| A word of a person ends the pause of that agent alone, which says that the others stay paused. A word of an agent ends none | 90. `/resume` alone (55): he had to know a command |
| A row says `no news 48m` after 20 minutes of work with no change, answer, word to a person or commit | 85. `no result` (40): it reads as a failure |
| A row says what an agent is for: the first sentence of its first task that no other agent was given too. An expert is there for the paths that it owns | 88. The first sentence alone (45): of 14 agents nine began with the same words. A word that who begins one must write (55) |
| A `consult` that is stopped while its agent begins ends that agent | Nobody else knows its name |
| An agent begins as a copy of one of another session | 35. The daemon can do it, and `fork()` copies only the agent that calls it |

## compact

| Decision | Weight, and the strongest other |
|---|---|
| One question with a type: `keep`, `know`, and a field for each kit that asks something, such as `skills_off` | 88. A sentence with no field (62): a model answers what the type asks. A question for each kit (60): each reads the whole past again |
| What a kit gives as work, such as lessons, is awaited first, while the past is whole. Then the question, then the cut | 90. The choice first (40): what is learned changes the texts that were chosen |
| Other work waits meanwhile, and only a person is answered | 92. In turns with it (30): a model read four more files, and the past that had to shrink doubled |
| Of the names that programs bound the newest that were kept stand with their use, 6,000 characters, older ones by name | 90. All with their use (45): one agent began with 17,700 characters of them |
| `start` binds the whole first request. When it is over: less stays word for word, then the heaviest skills go off by name, then of long asks the two ends stay. It is filled to 90 %, since a size is estimated until the model counts it. What kits say behind each cut took 3,000 to 10,000 tokens: measure it once, and leave it free the next time | 88. Only to tell it (40): nobody follows a notice. To drop its own agent files too (20) |

## memory

| Decision | Weight, and the strongest other |
|---|---|
| Of a folder below, a look names the files with rules in one line, and the first change there brings them. A change is a write, or a command that begins with `sed -i`, `mv`, `rm` and their like or sends its output there. Of another project all come | 86. At the first look (45): a third of a past was of folders where nothing changed. Those of the folders between too (70): 2,700 tokens for one line of a check |
| A step in a folder is a read, a write, or a command that names it by a path, by `cd` or `-C`, or as a package. A program that it runs by its path is none | 90. Read and write alone (40) |
| The setting `without` names files that no agent reads, since they speak to another program | 88. A CLAUDE.md that takes in AGENTS.md is always one (60): in one of three real projects it holds rules for all |
| The setting `also` names the rules that another program reads, some 20 tokens each, and `/import` proposes it | 86. A copy (55): two homes. Each name of other programs by itself (50): eight files more in each look |
| A copy of a project is known by the first line of its agent file, and a step there counts in the folder that it copies | 87. Tell each (20): 30,000 tokens in an hour. Nothing (55) |
| After a compaction only the rules of a folder stay in which the agent wrote since the last one and that no other agent owns | 90. Also those of others (60): six to ten files |
| Who owns a folder is an agent whose `me.cwd` it is, else the table of the kit for teams | 86. A list in a setting (45) |
| The `AGENTS.local.md` of a folder is the ledger of its owner, who alone reads it | 88. Read by each who works there (30): it stood in the past of seven others |
| An agent that began bare reads the files of the project at its first step in a folder, and never those of the person | 85. Nothing for good (40) |

## skills

| Decision | Weight, and the strongest other |
|---|---|
| The list keeps the order of the moment at which he opened it, since a second enter would meet another row. tab puts a skill into the message | 88. A view with a card below (70): a second list to learn |
| An open call to people says which skills are on, with their tokens, and the window reads that | 86. The names in the context (60): one that he turned off stands there until the next compaction |
| A look names the digest of each head that it holds and gets those alone that changed | 90. All (20): 287 kB for one skill that changed, 20 times in five minutes |
| What asks git or reads plugins runs only where something needs it | 90. At each start (30): 3 s on a busy machine, and each first reply waited |
| The places are looked at once as an agent begins, and a second after the last of several kits that come. A look holds a reply for two seconds at most, but to its end while a skill that a message names is on its way | 90. At each kit (15): sixteen looks in each of 36 agents held the word of a person for minutes |
| The code of a skill of a project runs once a person said yes to its very text, asked for all of them at the start of the first agent | 95. Only when one is turned on (70): he is asked in the middle of the work. To run it unasked (0): a cloned repository ran a command |
| The setting `without` leaves skills out by name, where `*` fits any part | 84. To lower them in the list (40): a model still loads one by its name |

## remote: a node of its own

The way in was a program in Go on `tsnet`, and an app drew the window. A page in the browser needs neither.

- **The node is a machine of its own in the tailnet** (86) and ends at the socket of the daemon, as `sshd` does. `tailscale serve` (55) needs a port on 127.0.0.1, where each program can write the header that names the login. The local API with a port on the tailnet (35): a wrong rule is an open port. `tailscale-rs` 0.8.1 (0) says of itself that it is not secure yet.
- Who comes is what Tailscale says of the peer, for each stream: the login that signed the node in is the owner, another one a guest by name, a device with a tag nobody. A device is known by its id, since its name can change. Its end is written down before its streams are cut.
- A refusal is the last line of a stream and has a kind: `invite`, `ended`, `tag` or `fault`. A client tries again after `fault` alone.
- The system starts the node at each login (85), since after a restart no daemon runs. What it starts lives on by `AbandonProcessGroup` and `KillMode=process`.
- It keeps no log, and Tailscale gets none (`SetNoLogsNoSupport`): an address of a sign-in would stand there.
- A release brings the node along (78). A file of its own (68) saves 6.5 MB of 25 in each archive, and needs an address and a digest.
- Two build tags are a border: without them the server `peerapi` of Tailscale listened at each network card of a Mac. A new release can bring another, and Linux showed none, so look by `lsof` on a Mac.
- A sign-in ends after 180 days: say it 30 days before, and give the page for a new one while the old one serves (`StartLoginInteractive`). One that ended says `NeedsLogin` with no address.
- A window on a phone has its inside in the node, and what a hand did goes there by a socket of its own: by one socket a long paste stopped both. The node counts the keys that it gave on, in a file, so each comes once however often the stream is cut.
- The newest stream of a window ends the one before it. An inside that crashed is followed by another, and two that end within 5 s end it with their reason.
- The control server with which Tailscale tests itself plays all of it with no login. It leaves unproven the real sign-in, a relay between two nets, and launchd and systemd.

## lessons: how the work and furb get better

| Decision | Weight, and the strongest other |
|---|---|
| An agent that worked for an hour with no compaction is asked which step cost the most, with what took the longest, and for a change and no report. It hears what its last change did to that command | 90. After each 15 minutes (45): 78 of 155 questions found nothing. A timer (45) asks who does nothing. A count of replies (60) knows no minutes |
| Five replies stand between two such questions. A wait that a kit makes and what took under a minute are not named, since the agent cannot change them | Of 120 questions in 14 hours 79 brought a change, for two replies each |
| An agent that is ended writes its lessons first, whoever ends it, for 900 seconds at most. The same command once more ends it at once. One with fewer than five replies since the last time, a bare and a paused one are not asked | 88. Only at a compaction (40): what it did since is lost |
| One row for each context of an agent: its commits, their tokens and minutes, and how many a fix followed within six hours. A fix takes away a line that the commit wrote | 88. By replies (45): fewer is no better work. A fix by the same path (0): 80 of 100 commits looked repaired |
| furb repairs itself by a program beside the session, with a judge that the agent of the repair cannot reach. A person turns it on | 90. The agent that met the fault (30): it judges its own repair. A kit in the session (70): it runs in what it repairs |
| The loop writes its steps into a file in the folder of the session, and holds it by a lock while it runs | 90. What its call wrote (55): it goes with its end |

What such a loop rests on:

- The judge works in a repository of its own at the commit from before the repair (92). Two runs with worktrees (0) broke each other.
- A fault is only a turn that begins as the engine or the kernel tells one, in a file that has not changed since (90). Any traceback (20) named 45 faults in one session, and some 38 were outputs of commands.
- A repair goes into main as each other change (90). When its end is a fault, ask git whether main has it. A check that also fails on the commit before blames no repair (87).
- `sys.monitoring` shows the kernel each fault that a program caught inside of furb or a kit (86).
- A log can hold 400 MB, so a look goes on from the last row that it saw.
- A repair that is refused three times goes to people alone, since an agent that read of it left its work to repair furb.

## starters: a word at the moment of use

| Decision | Weight, and the strongest other |
|---|---|
| One row above the input when a thing first matters, one at a time, and the next after another reply. The price comes only where no subscription covers it, and `/changes` only in a repository of git | 86. A tour at the start (42): he reads before he has a reason |
| It is for who met the first page as somebody new, or whose settings hold what he was told | 88. Each without that setting (30): who knows furb for weeks is taught it |
| What he was told is written at his next key or press | 90. As the row goes (0): only a key of his may speak for him |

## tasks: whether he has it, and how he tries it

| Decision | Weight, and the strongest other |
|---|---|
| A fresh model names from his words alone how he will try it, while the work begins, and who works on it reads that. A run that held before he said it again is refused once | 86. A look at the proof at its end (60): it named four of eight old faults in 2 min, this one five in 1 |
