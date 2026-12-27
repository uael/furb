---
name: design-providers
description: Use before you change or judge what asks a model, as kits/providers: the past that is sent, the cache, a cut reply, a limit, an account, a sign-in, the effort, or what a reply costs.
---
# Decisions: who answers for a model

What a kit is stands in `design-kits`, how a decision is taken in `design`. What a provider reads and writes stands in `kits/PROVIDER.md`, and `kits/providers/ask.py` is the one program that asks every maker.

## Providers of models

A provider is a kit with a program, and an ask is a job: the turns come in as a file and the reply goes out as one. Claude has no
privilege. A reply survives a new daemon as a command does. The bytes sent are kept, and the next request must start with them, but
after a compaction.

Where the effort of a model stands, such as `high` in `opus/high`:

| Option | Weight | Why |
|---|---|---|
| **At the end of the name, with the efforts of each model in what `ask.py models` tells, and `named` of `kits/providers/ask.py` splits both for every maker** | 88 | One truth for `/model`, `/effort`, a task and a setting. A wrong one is refused before the ask, with those that fit, and the window offers them. |
| A state of its own beside the model | 64 | Each place that names a model, such as a copy, a task and a record, needs a second word. |
| Each program parses the name, as before | 40 | Three programs held three rules, no window could offer an effort, and a wrong one failed only at the provider. |

What fails begins with its class. The program itself waits for a reset, a busy host, a lost network, a hung reply, a login or a Claude Code
that updates itself, so a kill of the daemon cuts no wait, and another model ends it. `too long`, `too much` and `refused` end the ask. What only a person can end, the class `person` in `kits/providers/common.py`, is a wait too: its line says what is missing and what ends that, such as `/login`, and it goes on once that is there or another model is taken. Refused: a question to a person (20), as `design-agent` says.
A silent link and a host that is gone end their reason in `/ask_again`. That press writes one file, at which each ask of the machine looks while it waits (86). That the agent cancels its reply (60) loses the half that came, and that only a new word of his ends the wait (50) makes him say something. A network that comes back or another address of the machine does the same with no press. For its first sign a link has 4 times `quiet`: of 754 replies none took over 43 s. A thought has the time of `stall`, and once words came the link has twice `quiet`: of 11,206 replies none was silent there for over 30 s. A server of his own can think with no sign, so `openai.py` gives an empty line before it asks.
A reply that was cut before its first line is asked again by the program too. One that was cut after it ends with the class `cut`: what ran, ran, and the agent is asked again with that in its past, and with the half that never ran as a comment, so no text is taken back and no statement runs twice. Three cuts in a row once stopped a task and asked a person, so a change here is played with three.
A wait because a host gives no answer at all says `down` in its line, the moment since when, one and the same for all asks of this machine (88): by it one row can stand for all agents, with the next try. The program keeps that moment in `$FURB_HOME/providers/down` until an answer comes, and names it in the words of the line, which is what the window shows now. A reply that was cut says none, since the host did answer. A limit says its end there, rounded to ten minutes (85), since two answers of one host name it a second apart and made two rows.
When the accounts, their order, the credits or the fallback change, a reply that waits is asked again with them (80), since an ask holds the settings of its start.
**One program holds these rules, and a maker beside it only translates** (84, against a whole program for each maker, 40): of eight faults that a reader found in the three programs of before, six stood repaired in one and not in another. `kits/providers/check.py` plays each of its cases with a stand-in for each maker that can meet it.

**A model at its limit gives way by the list `kits.providers.fallback`**, in which several stand in a row over all makers. The program that waits reads it, takes the first one that can answer, and comes back by itself, since each reply looks anew (`pick`). The furb before had a setting for each provider and one hook that went and came back for all of them, those of a stranger too (88). One list for all in one kit (55) was refused then because the programs that wait inside knew nothing of it, and the program that waits holds the list now. A host that is down ends no work and changes no model by itself (80): it is back in minutes, each try costs nothing, and a move writes the whole past anew. The line of the wait says which try comes and when, and `/model` asks at once.

**A reply that a safety check stopped is given once by another model**, the next one of `kits.providers.fallback`, and then the model before goes on (86). Claude itself stopped the same words 8 times of 8. To move for good (55) pays for the whole past at the other maker for one sentence, and to ask a person each time (40) stops the work of a night. It stays off until he names a model.
A sign-out stops no other ask, since one process that cannot reach the login would stop them all, and a limit stops each. What a sign-out does is to put that account behind the others for half an hour, for each past that lies in no cache there (84, against an ask that finds it out anew, 40: each message began with a refusal and a row in the talk). While nobody is signed in to any, the last word in the talk stays the command that he has to press, and no word comes between two tries. A person can lift a limit early, so a full account is tried again each half hour, and each minute by one ask alone while no other one serves (90): what Claude refuses costs no token. By each ask that waits (30), ten agents are refused at once.
While every account is full the requests wait in the program, with no model asked, and go on by themselves (92). An agent that plans by what is left (0) holds back work that a reset, one press of a person, sets free.

How a person knows which models there are, how much each reads and which one answered:

| Option | Weight | Why |
|---|---|---|
| **`ask.py models` gives each model by its name, with `reads`, the tokens that it reads, and `used` of a reply gives `model`, its exact name, and once `was`, when the name stands for another version now** | 88 | The program alone knows its service, and keeps the list, for a day where it has to ask a service for it. With no network the last list stands. |
| A row of its own for each model in `models()` | 45 | An agent that calls it reads hundreds of rows of OpenRouter. |

A program that knows what a person had set elsewhere says it as `first` of what `ask.py models` gives: `design-settings` says when furb asks.

A program says `done` before its own upkeep, so no slow disk or list of models holds back a reply.

**A start has two borders for the cache, behind what the machine has alike and behind what the folder has** (86). Played over 413 starts of 26 hours, 5.9 million tokens are written with both marked at each reply, 6.3 with that of the folder alone, and 8.1 with one border and no such order. A maker takes four marks, and three are for the system text, the end and the turn before, so a later reply marks the border that was renewed longest ago.

The thinking of a reply is bound to each byte before it, the system text too, and to the thought before it. After a changed byte, or with one left out between two, Claude answers 400
([prefix checks](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking/prefix-checks)), and Claude Code asks again at once with no thought at all, so a past loses them all and nobody hears it.
What another model or [another account](https://platform.claude.com/docs/en/build-with-claude/preserved-thinking) cannot read the service leaves out by itself, unpaid and with no error, so the past goes along whole. Open models solved 6 to 23
points fewer tasks without theirs. So after a change of a provider send two asks of one agent to its stand-in and compare the bytes: the second begins
with the first. `python3 -B kits/providers/check.py cache` does that for each maker, and for the real Claude Code `wire.py` of https://github.com/uael/furb-subscription, in seconds and for nothing. Once it is in use, look at the cache reads in three real logs: right answers can miss the whole cache.
A stand-in takes what the server refuses: a mark for the cache held in each try, and then stopped real agents within two minutes. A real try costs, so who pays says yes to it first: start the program of your tree in an empty folder with an `ask.json`
of `agent`, `model`, `system`, `history`, `images` and `settings`, the table of the kit in the `furb.toml` of the person with its defaults, and with a `FURB_HOME` of its own. Its texts are real ones, such as skills, with a new number in the system text: Claude stops random words as unsafe, and a text that was sent before is read from the cache.

The thinking of a model is bounded by its effort and never turned off to save tokens (85): a model that must act without it writes the whole answer blind.

A task that cannot be done ends with `answer(Refused(why))`:

| Option | Weight | Why |
|---|---|---|
| **The call `answer` holds the reason in place of a value** | 85 | Who asked raises it, as each call that fails. An older engine sends none, and nothing changes. |
| A call of its own | 60 | Each reader of `answer` would need a second one. |
| The reason inside the value | 0 | A value can look like it. |

A past that Claude had to hold and did not find is told beside the reply, with its tokens, when furb knows no cause (82). 20 of 72,000 replies had that, so it is no noise, and bytes that a change of furb broke show at the first reply. In the view of the context alone (50) nobody would look.
Words above a program are a comment, also when no line ends between them, and words alone are said to the person (86): of 66,000 replies 80 told him something that he never read, and 40 were lost by the missing line end. To ask anew (30) is paid twice.
A model that writes on past its program makes up the results that it waits for. The provider ends the reply there, says so in a comment of
the program, `# furb ended this reply here: ..`, and stops the model, so nothing is paid for the rest (86). A reply that begins with a result or with a call of a tool becomes a program that raises why. In the furb before `done` held a field for it, by which the window showed it to a person (90, against the words of the comment, 50, since another provider said it in its own): one program says these words for every maker now. A line inside a text of the program is none of it (`MADE_UP` in `kits/providers/ask.py`). Refused: a line of
the instructions alone (45), since models do it all the same. To run what follows (0), since it rests on a result that never was.

A provider says what a reply read as soon as the model tells it, so a reply that a fault or a person stops counts too, in the transaction that
ends it (88). What it had put out by then stays at what the provider last said: Claude tells it at the end alone. Refused: to guess it from the
length of the text (45), since the thinking stands in no text.

- A reply that its provider lost after a statement ran ends there, and the model hears that what stands above did run (92). To run the new text too (0) made one program of two. To hold back each statement until the reply is whole (35)
  gives up streaming for a rare fault.
- A play of `kits/providers/check.py` cuts a path from its end: `path.replace("_a", "_d")` also changed the random name of the folder, and one of some 200 runs was red for nothing.
- Where a reply is the call of a tool, only what the program gave is its result. What a person says and what somebody asks follow as a message of the user (95): a model takes a result as data, and gpt-6-luna went on as before in 8 of 8 tries when a person changed the plan there, and followed him in 7 of 8 behind it.
