---
name: design
description: Use before you design, change or judge any part of furb, name something that others will read, weigh one way against another, or when a criterion fails. It says which skill holds the decisions on that part.
---
# The design of furb

**What it is for.** Elsewhere an agent is a text that hopes for the right next step. Here the harness is code: loops, tests, work side by side and
functions, with `ask()` as the one place where a model judges, for a value of a stated type. A habit becomes a function that is the same each time,
and judgment is paid only where code cannot decide. So when a choice is open, take the way that lets an agent turn more of its work into such code.
**A session lives for months**: one for the taxes of each year, one for reviews, one that runs a project. It keeps its functions, its knowledge and
its widgets, and each next task costs less. So nothing at a start, an event or a key grows with its past, and no text ever offers a new session as the way out.

This is the best answer so far to the criteria, and nothing more. They stand in `check/stories.toml`, with their bounds in `check/bounds.py`: read those that it touches, by `grep -i WORD check/stories.toml`, before you decide.
Each play of them goes through what a person or a program can reach from outside: the command `furb`, its socket and its files. So the same plays judge any other design.

1. When a criterion fails, find the cause before a repair. A second failure with the same cause sends the decision behind it back, not the code, however much was built on it.
2. Try the strongest other option on the criterion that failed and on each one that held. The one that holds more wins.
3. A probe that costs little comes before the code that rests on it, the most doubtful decision first.
4. What was believed and what showed it false goes into the text that held the decision, so that no later turn believes it again.

## Where each decision stands

What one folder alone needs stands in the `AGENTS.md` of that folder, with its decisions. furb gives it to an agent at the first `read()` or `write()` there. Elsewhere, and before you decide on a folder that you did not open yet, read it by its path.
What several folders share stands in a skill. Load it before you change that part. `docs/design.md` has the whole on one page, each decision with its weight and the strongest other: read it first, and change its line in the same commit when a decision falls.

| You change or judge | It stands in |
|---|---|
| The log and what plays it, the saved memory, a step and its undo, the name of a call, time, chance, a session that does not open | `design-log` |
| `crates/furb-agent/text/engine.py` and the kernel: who is asked next, when a reply runs, what a stop or an answer does, `forget()`, the words that a model reads | `design-agent` |
| How an agent reads, shows and writes files, exit codes, how much one output holds | `design-files` |
| What a kit is and may do, kits beside each other, what other harnesses have | `design-kits` |
| The socket, who may do what, an invitation, a message between people, a command that a person types | `design-people` |
| Any program that asks a model: its cache, its limits, the effort, what a reply costs | `design-providers` |
| What the window is made of, what a kit can do in it, its link to a session | `design-window` |
| A check, a bound, a commit, what proves that it is ready | `design-work`. How furb could repair itself: `docs/not-built.md` |
| The crates and their order, an error, where memory comes from | `crates/AGENTS.md` |
| The tables of the log, a spare, a lost log | `crates/furb-log/AGENTS.md` |
| A command, its supervisor, a stop, the scratch folder, a full disk | `crates/furb-machine/AGENTS.md` |
| A setting, its file, a secret, what a cloned folder brings | `design-settings` |
| Which Python runs the programs, and how it is built | `crates/furb-agent/interpreter/AGENTS.md` |
| One kit | `kits/<name>/AGENTS.md`, where it has one |

How to write the thing stands in the skill of its craft, such as `rust`, `window`, `kits`, `repair` or `testing`.

## How a decision is taken

1. Say the question in one line, and which criterion it serves.
2. Look for what stands: `git grep -n '<word>' -- '*AGENTS.md' .agents docs` finds the decision that answers it already or that it meets, and
   `grep -n '<word>' check/laws.toml` the mistakes that it could bring back, each with what holds it now. Read the code of the part too, also for faults that nobody told yet, since the best way ends those together with the one that you were given. When the two differ, the code says what is and the
   decision what was wanted: find out which one is late, and repair that one. What an older furb did
   well here stands in the history of the repository: a new part that does less is a fault, however clean.
   Then look outside before you build any idea, also one that a person gave: a crate that does it whole, how other harnesses do it, GitHub, the papers and issues of this year, and first the blog posts and the posts on X of the last weeks, where the newest ways stand before all else. What a model remembers is older
   than this field, and a way that runs elsewhere is a probe that somebody already paid for.
3. Take each thing in it against each event: made, changed, turned off, failed half way, copied, two at once, restarted, replayed, gone back,
   grown too big. Each case with no answer is one more question.
4. List every way, with doing nothing. Weigh each from 0 to 100 on the criteria, on what is simple, on how long it takes to run and to bring in each later
   change, and on how many classes of bugs it leaves possible. A way that breaks a criterion has 0. When two are close, the one that leaves fewer classes of bugs wins, and a probe of an hour goes before
   the code that rests on it.
   When two wishes pull against each other, such as "never stop" and "always the newest", look first for the design that gives both. When there is
   none, put both before who asked, with what each costs, before you build either.
   When something seems to block, name what exactly needs it, and look for the way that does not, before anybody waits or asks.
5. Write it into the skill or the `AGENTS.md` of its part, in the same commit as the code.

**A cut**, such as a crate, a kit, a function or a verb, is judged by what its caller must know, and not by its length. A good one hides much behind little: its format, its order of steps, its odd cases.
Take it away in your head: when its work comes back in many callers it earned its place, and when nothing comes back it only passed on. One user of an opening is a guess, so make it when a second one stands.
To find what to make simpler begin with the files that changed most, since a better cut pays there: `git log --since='1 month' --name-only --format= | sort | uniq -c | sort -rn | head`.
Then count ideas, and lines only after: what must a reader know here, as a state, a mode, a copy or a second way to one end? What would nobody build if this began today goes, and who holds a state says it, so that nobody works it out again from outside. A port to another language, or the same written tighter, keeps every idea, so it is no cut (0): 563 lines of Rust that became 520 of Python left as much to know. A sketch gives no number: one enum in place of 34 fields was told as 89 lines less and gave 23, and a run that ends itself was told as 26 less and needed 9 more, so build it before a person reads a count. In a table of 21 cuts ten were told as some 900 lines and gave 4: half of them stood already, or freed what something else needs. Who owns the code counts it before anybody plans on it.
For one that many will call let three agents design it at once, each under another bound: the fewest calls, the most uses, the commonest caller in one line. Each writes the calls as a user would. Then compare what a caller must know.

## When to write a part again

When a person asks for a fresh view or a rethink, whoever decides opens the sources again and reads them whole himself: the code, the decisions, what people said of it. A summary of an earlier turn, his own after a compaction too, and the report of another agent tell only where to look, since each holds the view that is in doubt.

A second repair for one cause, or a part that grew by a third since anyone read it whole, says that the decision behind it is wrong, and each change
built on it pays again. Let a reader who made none of it say what it must do, and compare that with what stands. Then write it again from nothing:
list each power, each law and each case that it has, write the contract, then the body, and play each old case on the new one before the old one goes.
No stand-in takes the place of what was asked: what cannot stand yet says so among the open lines and at its place in the window.
Two things are never traded for time: that each session opens again and goes on, and the window, by which people judge furb.
When poor code reached main, repair also what let it through: the brief, the skill that was not loaded, the model that was too weak for it.

## How a decision is written

A row holds the question, what was taken, its weight, and the strongest other with its weight and the reason why it lost. The reason is what a later
reader needs: it tells him when the decision no longer holds.

Good, since who doubts it knows what he must show:

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| Where a rule about commands acts | At the event `call`, in the step that made it, so the command never began | 90. A wrapper of `bash()` (48): `call("bash")` passes it |

Bad, since it can neither be checked nor taken back:

| Question | Decision | Weight |
|---|---|---|
| Where a rule about commands acts | In a robust hook | 90 |

- Keep the refused ways. One that is not named comes back as a new idea.
- Give the number that was measured, with what it was measured on. Say [inferred] where nobody measured.
- Name what holds it: a type, a check with the name of its case, or nothing.
- Write no count, line or state that the next commit changes. Name the constant or the function that says it.
- A decision that falls leaves its table. What was believed, what showed it false and what changed goes to `What proved false` of the same file, in
  three sentences.

## What could fall first

| Decision | It falls when | Then |
|---|---|---|
| Python in a WebAssembly interpreter | A session of real size opens slowly after a new interpreter, many live agents take too much memory, or our own build does not repeat | One native process for each agent |
| Each reply sends the whole past to the model | Less than 95% of the input comes from its cache | A provider that keeps its process open |
| The rules live in Python that the model reads | A model works better on real tasks with a description of the verbs | A shorter text, and the rules in the kernel |
| The window is a sandbox of its own | A key needs more than `window-feel` gives to what follows the hand, at a real size | A widget runs in Rust, and kits fill places |

## Where a rule lives

In the Python text that the model reads and that runs in its sandbox (82). An agent can read the rule that wakes it, and change it with no
build. `ask_model()` alone sees to it that each step leaves an agent that owes an answer either asked, or waiting for a call that is
still open after that step, or for a moment (92). What leaves it with neither is told as a wait for nothing.
Refused: all rules in Rust (68), since agents could then be no kit and each change would need a build. A judge process beside the
agent (55), since it is one more truth.

**The awareness rule** decides where each piece of code lives. Code that helps a model to understand itself, and that can run in the sandbox,
is Python in the text that the model reads. The kernel and Rust keep only what cannot run there, or what would teach a model nothing.
What code can say, no prose says again: the instructions hold only the habits that no code can hold.

## What stays out

Old sessions, a second language, furb as a library that a program links (a program runs furb through the command `furb`, or through its socket as `crates/furb-protocol` says), a sandbox for commands, MCP and web in the core, and Windows.
A shape carries its version from the start, so a reader for an older one has a place to stand later.

## The ladder of proof

A law is held at the first of these steps that can hold it:

1. No code exists where it could break.
2. A type, ownership or a token that a use consumes.
3. One check at the socket.
4. A check of each order of events up to a bound, with no process, disk or clock.
5. The real program with real kills, after the push.

| Law | Held by | Step |
|---|---|---|
| A past program reads nothing of the present | The interpreter links to no clock, chance or file | 1 |
| No call starts before it is committed | The daemon begins a call only once `Log::record` returned with `sync`. The test `a_step_stands_whole_and_an_open_call_ends_once` | 3 |
| An event and its calls stand whole or not at all | `Log::record` keeps both in one transaction, after the step and before any call | 3 |
| One daemon writes the logs of a session | It holds the file `lock` of its home as long as it lives. `furb-log` does not check it, so who opens a log to write elsewhere breaks this | 3 |
| Nobody speaks for another | The daemon writes the author from the login of the connection, and takes `by` of its owner alone | 3 |
| The past that a model read only grows | The law `The past grows only at its end` of `check/engine.py`: one function, `forget()`, cuts a past | 4 |
| An event counts once | A unique key of the log | 3 |
| No open ask rests in silence | The law `A wait for nothing is told` of `check/engine.py` | 4 |
| An agent is asked when it owes, and never twice for the same | The random walks of `check/engine.py`, and its law `Replies with nothing new end in a question` | 4 |
| A saved memory equals its events | `check/year.py --disk` kills an agent each ten days and plays it on from its log, and the law `The same events make the same agent` of `check/engine.py` | 4 |
| A newer engine reaches an agent at a compact, and names what could not cross | The law `What is bound and what is unread crosses into the next heap` of `check/engine.py` | 4 |
| A command runs once, and its stop reaches it | Kills at random moments by `check/wall.py --kills`, and each order that once broke it in the tests of `crates/furb-machine` | 5 |
| A loss of power loses no committed event | A full sync of each commit. No check cuts the power, so this rests on SQLite and the disk | none |

