# The design of furb

What holds, its weight out of 100, and the strongest other way with what spoke against it. To take a decision back, bring a fact that is not here, weigh both ways once more, and change the line. What a contract says (`needs.md`, `lib.rs`, `kits/README.md`, `kits/PROVIDER.md`) is not said again here.

## The agent

| Question | What holds | The strongest other |
|---|---|---|
| What is a reply? | A Python program that runs statement by statement while the model writes it (88) | Calls of tools in JSON (45): ten steps are ten replies, and nothing that an agent makes stays |
| What runs it? | CPython in WebAssembly, whose memory is a file (84) | A native process for each agent (52): a program that waits is lost at a kill, and its code reaches the machine |
| What is a session? | One agent: one past, one line of turns, one log, one name, one state. Another agent, a person and another session are one kind of address (90) | Several agents and a talk for each ask in one session (40): 21 functions said who is asked next, and work was read in the turn of another ask |
| What is an ask? | A message that wants a value, by its name in `asks`. A stop of it ends the debt, and the agent ends what served it (70) | An owner for each call (40): wrong as soon as one program served two asks |
| When is a model asked? | When something new came, or when an answer is owed or a program runs and nothing outside can wake it. The names in `news` say so (86) | Flags on each ask (40) |
| What says what the agent has read? | The past alone. It is plain rows and grows only at its end, so the beginning that it shares with the last request says what the model has (83) | A second list beside it: nearly all faults after a compact, a copy and a way back came from one |
| What stands in the past? | Programs and what they showed. A kit, a skill's code or a def shows its face: heads and docstrings, as code (88) | A list of signatures in prose (55): a second form beside the engine. The whole source (30) |
| What does an agent read of a kit at its start? | The verbs of the few that it needs unasked, and of each other one an entry of `more_kits`. `kit(name)` shows its verbs (88) | The verbs of all: 5,700 tokens at each start of a home with 28 kits, two thirds of them for a moment that most sessions never have. Shorter docstrings alone (50). Kits off until he turns them on (40): his own commands would be gone too, and nothing would say that there is more |
| How does a program pass on what somebody said? | By a name that counts, bound in the line that shows the words, `said41 := '..'` (90) | A helper `message(-1)` (45) and one name for the latest (35): both mean another message once he writes while a program runs |
| How does an agent name a reply of its own? | The turn says which one it begins (82) | A comment above the program (40): a model takes its past programs for examples, and writes that line itself |
| When does a body stand there? | Where the agent wrote it or asked for it. `read` and `write` take a def as they take a file (88) | getsource and exec (62), which work too |
| What is a compact? | A new beginning: the first programs run again and show what is so now, then words of people and what is owed, then the text of the agent (87) | Texts that stay and are patched (50): some 2,600 tokens of the engine, for five kits with a way each |
| When does a newer engine reach an agent? | At a compact, in a new memory. Names, values and functions by their source cross, and what cannot is named (88) | A new memory plays the whole log (20): one line more renames each later call |
| How is a file changed? | A `Text` holds what the file had. What others changed at other lines stays, and only a write at the same lines is refused, with their numbers (88) | Refused at each change (45): where several write in one tree it came each day |
| How is something held up? | `stop`, `pause` and `resume` for any name: a command, a program, an ask, a job of a kit, the agent (88) | A pause for each kind (35) |
| What does a wrong program get? | A refusal of one line with the form that works (85) | Code that corrects it: it needs many real sessions that show the mistake |

## The daemon

| Question | What holds | The strongest other |
|---|---|---|
| What is true? | The log since the last new beginning of the agent. What stood before is text to read and search (88) | The log from the birth on (45): one agent had 915 MB after 51 hours |
| What form has it? | SQLite, one file for each agent (90) | Lines of JSON (45): a page of an old talk took 53 ms and not 0.4, and a cut file kept a broken last line |
| Who holds the sessions? | One daemon for a person on a machine. The Python of each runs on a pool of threads, and one that fails is set aside by name (88) | A process for each session (74): 21 MB at rest, and a socket between two agents. One loop that also runs all Python (40): others waited |
| How is it written? | One function takes the state and what happened, and gives what to do (86) | A loop over shared structures (35): 23 of 53 repairs that were read came from it |
| How does a newer furb arrive? | The daemon ends and begins anew. Commands and replies run on in processes of their own (90) | The open session moves into the newer program (40): some 30 repairs |
| And a bad one? | The build before stays. A new one first opens copies of real sessions, and a small starter begins the older one when it does not serve (88) | Only the kill (40): one bad build stops every session, also of those who would repair it |
| What holds a team together? | The project: a folder with an id and a private file beside the logs. Each session belongs to one, and no agent stands above another (88) | Sessions alone (45): rights, settings and a word to all have no home |
| Who may do what? | The daemon asks one question for each line: may this one do this here. With no list the owner alone may. The kit `invite` only writes that list (88) | Rights in a kit (45): it runs in the memory of an agent, which can change it |
| Where do settings stand? | Four files that join key by key: the person, the project, what is private of the project, the session. The type of a value is checked there, and what else it must be by its kit (84) | All that a kit asks of its values in Rust (55): 35,000 tokens |
| What goes, and when? | Each kind has a bound, and all have one. Words of people and the past as text stay for ever (86) | Nothing goes by itself (15): the sessions filled a disk with 229 GB |

## The window

| Question | What holds | The strongest other |
|---|---|---|
| What is it made of? | Widgets in Python in a sandbox of their own, laid out and drawn by Rust (88) | All in Rust (48): no kit and no agent could change it |
| How is a view written? | One class for each view, in a stack. The top one has the keys, and the painter holds the place where a person reads (86) | Functions that wrap others (35): 41 of 248 faults that were read |
| Who says how an agent stands? | The session. The window shows it (88) | The window works it out from the log once more (30): 19 faults |
| Where do other faces begin? | A terminal gets cells. An app gets each thing by its name, and draws it with the parts of its system (88) | One page of cells for all (40): the app then looks and feels like a terminal |
| What may a change of it cost? | No user story. A detail may go when it costs much code (92) | Equal pictures of each view (45): they bring the old code back |

## Kits and models

| Question | What holds | The strongest other |
|---|---|---|
| What is a kit? | A program for the agent and one for the window. The core names none, and what the core holds the core shows, with a part from each kit (90) | Named places in the core (48) |
| Where does it live? | What a first start needs stands here and counts. Each other one has a repository and a bound of its own (88) | All in one repository (60): 39 kits took 1,228,000 tokens |
| How is a model asked? | One program holds waits, limits, cuts, accounts and the network. A provider is a small translator (84) | A whole program for each maker (40): of eight faults six were repaired in one and not in the others |

## The work on it

| Question | What holds | The strongest other |
|---|---|---|
| How is it proved? | Four ways alone: random orders of events, the real program with a scripted model, the stories in the window, and a long life of one agent in one run. No check is larger than what it checks (88) | A check for each fault (25): 1,338,000 tokens of checks |
| How does a change land? | A commit of named paths on `main`, checks of ten seconds, a push. GitHub plays the rest (84) | Trials, places and copies (35) |
| How large may it get? | A number for each part before its first line, in `check/bounds.py`, which counts all that git holds. No owner moves his own (90) | One bound on the part that a model reads (30): in three days the same file grew by 20,000 tokens below the line where the count stopped |
| What do agents read about the code? | One map, this page, a skill for each craft, and an `AGENTS.md` where a folder has a trap (84) | Notes for each lesson (30): 273,000 tokens, and the same faults came back |
| How does it get better? | A lesson first changes the design or the way of working, and takes out what it replaces. The kit `lessons` counts what came back and gives it to one owner (86) | A test and a line of text for each fault (30): everything grew, and repairs did not fall |
