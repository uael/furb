---
name: design-agent
description: Use before you change or judge crates/furb-agent/text/engine.py, the instructions or the kernel: who is asked next, when a reply runs, what a stop, an answer or a fault does, forget(), or a name that a model reads.
---
# Decisions: how an agent runs

## Who speaks next

An agent has one talk, and an ask is an item in it that is owed. After each event `ask_model()` alone decides whether the talk is due, its program runs, or it waits on named calls or a person.

## How an agent runs

One loop runs all of an agent, one piece at a time, so between two awaits no other program changes a name.

| Question | Rule | Weight, and the strongest other |
|---|---|---|
| A reply | It is a program with a task of its own. It can wait for hours while later replies run beside it | 90. One program at a time (45): the model could answer nobody while it waits |
| Work in the background | A call starts when it is made. When no program awaits it, its end is told once, as soon as the program that began it runs no more | 80. Told at once (58): a reply is paid for a result that the program was about to await |
| Who is asked | The agent, and not one of its asks: one turn reads all that is new, and names what it owes, whether a person waits for a word, and what runs. News of the work whose program still runs waits for its end. Other news waits for the newest program too, while each statement of it takes under 20 s, so that one reply reads both. A person, a question of the agent to himself and a held call wait for nobody. What a kit must do before the next reply holds it by a name in `running`, such as `first memory` | 90, and 20 s 78 against 10 (74). A turn for each ask (45): a helper was read where nobody acted on it |
| An answer of an ask | It ends no work. What still runs goes on, and the talk hears its end | 86. It ends what was started (40): work that was given away dies |
| A fault of a hook that comes at each event | It is told once, while it stands in the past | 90. Each time (0) |
| Words of a person that wait while the agent owes an ask | The turn says `a person a say()`, and a `say()` of the reply that read them answers all of them | 88. The turn names none (45): Haiku lost a question in 9 of 14 runs |

**The code of what an agent calls: `inspect.getsource` (92).** It needs no path, and gives what runs now. What `exec()` makes keeps its text too (84), and `await write((await read(f)).replace("a", "b"))` changes a function by its words (88).

**What Python cannot do here is refused with the form that works (88).** Each `[Errno ..` names the verbs that reach files. A question to the disk, as `os.path.exists()`, `glob.glob()` or `shutil.which()`, raises the same (90): its no would be wrong.

**Nothing happens to an agent in silence (90).** What furb or a kit adds to a turn, and each change of a name or of the past, is told under the name of who did it.

## When a reply runs

**Each statement runs as soon as it is complete, while the model still writes** (86, against the reply once it is whole, 64): commands start early, and a fault stops the rest.

The parser of the interpreter alone says that a statement is complete (95): furb brings the whole lines that came since. Each waits for the line that begins the next statement, since an `else` can follow. The event `wrote` carries its text, and is committed with the effects of its step, so no statement runs twice after a restart.

The statements of a reply are one program, so an `await` that waits holds back those after it. A fault stops the model at once (88). What a stop or a cut left of its last statement stands there as a comment, since people saw it. Once a reply is whole, its turn never changes: its provider holds it in the cache.

## How an agent begins

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| What a fresh agent begins with | Programs of its own, each run by the door of a reply, with what they gave behind them: first the rest of the engine with `set_up()`, then each program that this yields. The model reads the whole engine: its words may get better in place, and no summary or guide to its verbs replaces it | 93, by the owner: nothing comes from nowhere, and it shows how one works here. Python with no program before it (40): nobody saw who chose the setup |
| Who waits for it | A person too, for some milliseconds | 86. He is asked first (0): then his agent has another past than all others |
| A program by hand that comes before the start is over | It waits for it, whoever sent it. So nothing pauses a start: what would resume it waits for its end | 88. For `first` of `start_agent()` alone (40): a script behind `furb begin` or a cut found no name of the start |
| A kit that has a step for each beginning | It yields programs in `FIRST`, `HERE`, `MINE` or `NOW`, by how often they change, each asked for once the one before it ran | 82. All side by side (70): no faster, and none can rest on the one before |

## Compaction

**One door in the core, `forget(keep, text)`, and the policy in a kit** (90): what people said and what is open stays, whatever a kit asks. All of it in a kit (52) guards no open ask of another kit.

`forget()` ends no program, no call and no ask. Once no program runs, the agent begins anew in a new memory, with its open calls and all that it bound, and each kit hears `begin`. What cannot cross is lost, and the agent reads which. The past then has the setup in front, as it is now and once, behind it the text of the cut, and last what stays word for word. While a program still runs, the setup runs anew before the first reply behind the cut (88): a quarter of all cuts come so, and the old one beside the new (60) was 14,000 tokens in one session. What a reply has read since the cut stays word for word, with only what is new of a later start behind it (90), and the next cut brings that to the front. To write it all into the cache again cost $14 in an hour. The kit decides when, and asks the model what to keep.
Before you lower a limit of the kit `compact`, play real tasks: another harness cost 1.7 times as much with a compaction at 100,800 tokens as at 167,000 ([HarnessTax](https://arxiv.org/html/2612.05657v1), table 34).

## Other ways that were weighed

| Question | What the engine does | The other way |
|---|---|---|
| A message during work | A reply that has thought for under 10 s begins anew with the new word. One that writes already, or a longer thought, goes on beside a second reply that answers at once. The program of the longer one waits until the newer reply is written, so a `not yet` comes in time. Three replies at most, 88. The word of another agent waits for the thought. | Always beside (80): two seconds of thought are paid twice. Always anew (40): ten long thoughts that his words ended lost 24 minutes |
| `stop()` | It ends all else that programs began, for an ask or for none. The asks stay, 88 | It is refused (72): a person then stops each thing by its name |
| Several programs that await one call | The stop of one ends the call for all of them | Each has a wait of its own, and the call ends with the last (93) |
| A `Refused` for a task of a person | It goes out at once, and the opening asks what outside the agent blocks it, 88 | It is told once that size blocks nothing (78) |
| An ask to an agent that itself waits for an answer of this one | It counts as any other call. Each question wakes its agent once, and one that then answers nothing is not asked again while its own question is open | It never counts as something that will wake it (88): two that ask each other go on |
| A value takes the name of a verb | The text of the engine says that a name hides a verb until `del`. A setup runs in furb itself, so one that takes a name there is refused (85) | It is told at once, with the line that brings the verb back (80) |
| Replies that do nothing | A program that was never written before counts a quarter, one that was or a known fault a whole, a refusal two, and words alone or no answer four. At four the people are asked, with the refusal, the work and what they can say, and an agent or a script that gave the task gets the reason as the end of its ask, 90. By `stuck()` of the kernel, 86 | Each with nothing new a whole (30) ended one that tried other numbers. A refusal four (40) stops the 8 of 11 that go through at the next. In the engine (60): 230 tokens for each agent |

## The words

| Name | What decided |
|---|---|
| agent, `start_agent()` | 95. The function of the kit has a verb (90). `spawn` (74) was taken for a task of asyncio. |
| `answer_type` | A ruling, so it stays |

A session keeps the engine that wrote its log until its next compact. Old names beside the new ones (30) would teach a model both.

## What proved false

- **A mark in the middle tells that a text was cut.** An agent went past it. So the head says it, and a text made by hand does not replace such a file.
- **An agent that cannot go on asks who gave the whole task.** Its question names the ask of that part. Who has none either asks further up (90), or the people. What it misses outside, such as a login, is asked of nobody (90): it says so as its state and goes on once that is there.
- **A turn with nothing new is a reply for nothing.** But 328 of 527 did work on what another turn had brought, so to hold them all back is a standstill. Nor may `pass` of one ask wait for any program of another: two that ask each other then wait for ever.
