# The design of furb

This page explains why furb is built the way it is. [AGENTS.md](../AGENTS.md) tells in four steps what happens to one message. Here are the decisions: what furb does, and the strongest alternative with the reason why it lost. The numbers are weights out of 100, given when both were compared.

To change a decision, bring a fact that isn't here, weigh both again and edit the row. The contracts (`needs.md`, `lib.rs`, `kits/README.md` and `kits/PROVIDER.md`) aren't repeated on this page.

## Where furb goes

furb is meant to be a room where people and models work on the same thing, and you open it wherever you are: in your terminal, as an app on your Mac and your phone, and in a browser, with the same sessions and the same widgets everywhere. Each of them draws with the controls of its own system, so an app feels at home there and shows nothing of a terminal. It's for people who build software in a terminal all day, then for their teams, then for those who make something of their own out of it.

One day you no longer look for another harness. A session lives for months. You say what you want, walk away, and check the finished work in a minute. What you miss, furb builds while you watch, and its agents find its faults before you do. It costs less than any other for the same work, with any model.

All of that rests on one bet: a model that writes programs and keeps them needs fewer replies. If real tasks show otherwise, the design moves. furb won't become a chat with tools beside it, a window with a switch for every taste, or something that needs a guide.

## The agent

A model that writes programs needs fewer round trips, and what one reply makes is still there for the next. Most of these decisions keep that memory alive and cheap.

| Question | What furb does | What lost, and why |
|---|---|---|
| What is a reply? | A Python program that runs statement by statement while the model is writing it (88) | Tool calls in JSON (45). Ten steps take ten replies, and nothing that the agent makes is kept |
| What runs it? | CPython in WebAssembly, with its memory in a file (84) | A native process for each agent (52). A program that waits is lost when it's killed, and its code can reach the machine |
| What is a session? | One agent with one history, one log, one name and one state. It addresses other agents, people and other sessions in the same way (90) | Several agents and a thread for each question in one session (40). 21 functions decided who is asked next, and work showed up in the wrong thread |
| How does an agent ask for something? | With a message that wants a value, by its name in `asks`. Once it's cancelled no answer is due, and the agent ends what it had started for it (70) | An owner for each call (40), which was wrong as soon as one program served two questions |
| When is the model asked again? | When something new came, or when an answer is due or a program runs and nothing outside can wake it. The names in `news` say so (86) | Flags on each question (40) |
| How does furb know what the model has read? | From the history alone. It only grows at its end, so the beginning that it shares with the last request is what the model has (83) | A second list beside it. Nearly all faults after a compaction, a copy or a step back came from one |
| What is in the history? | Programs and what they printed. A kit, the code of a skill or a function shows its signatures and docstrings, as code (88) | Signatures in prose (55), a second format beside the engine. The whole source (30) |
| What does an agent read about kits when it starts? | The functions of the few that it needs unasked, and one line for each other one. `kit(name)` shows the rest (88) | All functions: 5,700 tokens at each start with 28 kits, two thirds of them for things that most sessions never do. Shorter docstrings alone (50). Kits that are off until you turn them on (40): your own commands would be gone too, and nothing would tell you |
| How does a program pass on what you said? | By a numbered name, bound in the line that shows your words, `said41 := '..'` (90) | A helper `message(-1)` (45) or one name for the latest message (35). Both mean another message once you write while a program runs |
| How does an agent name its own reply? | furb tells it which one it's about to write (82) | A comment above the program (40). A model takes its past programs as examples, and then writes that line itself |
| When is the body of a function in the history? | When the agent wrote it or asked for it. `read` and `write` take a function as they take a file (88) | `getsource` and `exec` (62), which work too |
| What does a compaction do? | It starts afresh. The first programs run again and show what's true now, then come the messages of people and what's still due, then the agent's own text (87) | Texts that stay and get patched (50): some 2,600 tokens more in the engine, and five kits with a way each |
| When does a session get a newer engine? | At a compaction or, after a release, once nothing runs, in new memory. Names cross by their source, and what can't is named (88) | Replaying the whole log in the new one (20). One more line renames each later call |
| How is a file changed? | A `Text` remembers what the file held. What others changed on other lines stays, and only a write to the same lines is refused, with their numbers (88) | Refusing it whenever the file has changed (45). With several agents in one folder that happened every day |
| How do you hold something up? | With `stop`, `pause` and `resume` and any name: a command, a program, a question, a job of a kit, the agent (88) | A separate pause for each kind (35) |
| What does a wrong program get? | An error of one line, with the form that works (85) | Code that corrects it. Only many real sessions could show which mistakes are worth it |

## The daemon

One process holds all sessions, so nothing ends when you close a window or update furb.

| Question | What furb does | What lost, and why |
|---|---|---|
| What is the source of truth? | The log since the session's last compaction. Everything before it is text to read and search (88) | The log from the first day on (45). One agent had 915 MB after 51 hours |
| What is the log stored in? | SQLite, one file for each agent (90) | Lines of JSON (45). A page of an old conversation took 53 ms and not 0.4, and a file cut off by a crash kept a broken last line |
| What runs the sessions? | One daemon for each person on a machine. The Python of each session runs on a pool of threads, and one that fails is set aside by name (88) | A process for each session (74): 21 MB at rest, and a socket between every two agents. One loop that also runs all Python (40), in which sessions waited for each other |
| How is it written? | One function takes the state and what happened, and returns what to do (86) | A loop over shared structures (35). Of 53 repairs that were traced, 23 came from it |
| How does an update arrive? | The daemon ends and starts again. Commands and replies go on in processes of their own (90) | Moving the open sessions into the newer program (40), which took some 30 repairs |
| And a bad update? | The build before it stays. A new one first opens copies of real sessions, and a small launcher starts the older one when it doesn't serve (88) | Relying on a kill (40). One bad build stops every session, also those that could repair it |
| What holds a team together? | The project: a folder with an id, and a private file beside the logs. Each session belongs to one, and no agent stands above another (88) | Sessions alone (45). Rights, settings and a message to everyone have no home there |
| Who may do what? | The daemon asks the same question for each request: may this person do this here? Without a list only the owner may. The kit `invite` just writes that list (88) | Rights in a kit (45). It runs in the memory of an agent, which can change it |
| Where are the settings? | In four files that are joined key by key: yours, the project's, your private one for the project, and the session's. The daemon checks the type of a value, and its kit checks the rest (84) | Checking all that a kit asks of its values in Rust (55), for 35,000 tokens |
| What gets deleted, and when? | Each kind of data has a limit. The messages of people and the history as text stay for ever (86) | Deleting nothing (15). Sessions filled a disk with 229 GB |

## The window

The window shows what a session says about itself. It's made of Python that a kit can change.

| Question | What furb does | What lost, and why |
|---|---|---|
| What is it made of? | Widgets in Python, in a sandbox of their own. Rust lays them out and draws them (88) | All of it in Rust (48). No kit and no agent could change it |
| How is a view written? | One class for each view, in a stack. The top one gets the keys, and the renderer keeps the place where you're reading (86) | Functions that wrap others (35), which caused 41 of 248 faults that were traced |
| Who says what an agent is doing? | The session. The window shows it (88) | The window, which works it out from the log a second time (30). It caused 19 faults |
| Where do other clients begin? | A terminal gets cells. An app gets each thing by its name, and draws it with the controls of its system (88) | One page of cells for all (40). An app then looks and feels like a terminal |

## Kits and models

| Question | What furb does | What lost, and why |
|---|---|---|
| What is a kit? | A program for the agent and one for the window. The core knows none by name. It shows what belongs to it, with a part from each kit (90) | Named places in the core (48) |
| Where does it live? | What a first start needs is in this repository, and counts. Each other kit has a repository and a size limit of its own (88) | All in one repository (60): 39 kits took 1,228,000 tokens |
| How is a model asked? | One program handles waits, limits, cut replies, accounts and the network. A provider is a small translator (84) | A whole program for each provider (40). Of eight faults, six were repaired in one and not in the others |

## The work on it

| Question | What furb does | What lost, and why |
|---|---|---|
| How is it tested? | In four ways: random orders of events, the real program with a scripted model, the user stories in the window, and a long life of one agent in one run. No check is larger than what it checks (88) | A check for each fault (25): 1,338,000 tokens of checks |
| How does a change land? | A commit of named paths on `main`, checks of ten seconds, a push. GitHub runs the rest (84) | Trial builds and separate copies (35) |
| How large may it get? | The whole, the apps and the engine have one number each, in `check/bounds.py`, which counts all that git holds, and no owner moves it (90) | A number for each area (20): it took 48 commits and 77 messages in two days. A limit on the part that a model reads (30). In three days that file grew by 20,000 tokens below the line where the count stopped |
| What do agents read about the code? | One map, this page, a skill for each craft, and an `AGENTS.md` where a folder has a trap (84) | Notes for each lesson (30): 273,000 tokens, and the same faults came back |
| How does it get better? | A lesson first changes the design or the way of working, and takes out what it replaces. The kit `lessons` counts what came back and gives it to one owner (86) | A test and a line of text for each fault (30). Everything grew, and the repairs didn't get fewer |
| Under which license? | AGPL-3.0-only, with `KITS-EXCEPTION` so that a kit may have any license. `CONTRIBUTING.md` lets the owner offer other terms (84, chosen by the owner) | FSL-1.1 (74): it isn't open source. Apache-2.0 (62): it can't be taken back |

## What would overturn them

| Decision | It falls when | What would take its place |
|---|---|---|
| Python in a WebAssembly interpreter | A session of real size opens slowly after a new interpreter, many live agents take too much memory, or our own build can't be repeated | One native process for each agent |
| Each reply sends the whole past to the model | Less than 95% of the input comes from the cache | A provider that keeps its process open |
| The rules are Python that the model reads | A model does better on real tasks with a description of the functions | A shorter text, with the rules in the kernel |
| The window has a sandbox of its own | A key takes longer than the eye forgives, in a session of real size | Widgets in Rust, with places that kits fill |

## What stays out

Sessions of furb before 0.5, a second language, furb as a library that a program links, a wider wall around commands, MCP and web in the core, and a native build for Windows. No plan mode either, also not as an official kit: whoever wants to talk first says so, and the agent plans in its own program, with a loop where the plan has to hold, so a mode adds a switch and no power. Who wants one makes a kit of his own, and nobody proposes it here again. A program runs furb through the command `furb` or through its socket, as `crates/furb-protocol` says. Every stored format carries its version from the start, so a reader for an older one has a place to go.
