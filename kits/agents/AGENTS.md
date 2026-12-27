# The kit agents: all of how agents work together

No part of how agents work together leaks into the Rust: a session is one agent and knows no other. The daemon alone maps a name to an open file: it brings a line there, copies the file and ends it. This kit stands on one call, `call("furb", {"do": .., "in": name})`, which says the lines that any client says.

## Who begins, rests and ends

| Decision | Weight, and the strongest other |
|---|---|
| A verb for each intent: `start_agent` fresh, `fork` a copy, `consult` one answer. In the furb before also `handover`: my work goes on without me | 90. One `start_agent(label, source, model, keep, first_programs)` (64): half of the words fit only half of the calls |
| Many at once is asyncio alone: a pipeline, a panel and a race are `gather`, `as_completed` and a loop over `consult()`, `start_agent()` and `fork()` | 90. A verb for each form (35): Sonnet wrote each right from the text. |
| One that another agent began ends after the seconds of `rest` in which nothing of it ran and it owed nothing. A word or an ask opens it as it was. One that a person began stays | 91. To end it (30): a judge that is asked again is gone |
| `most` bounds how many agents that one began stand at once, and one more is refused with their names. One that ended by itself or by a person leaves the count there, by the list of the daemon, which is asked at the bound alone | 84. A place for the whole session (72): the daemon must then know what an agent is for |
| `deep` bounds how many stand one below the other. What a person begins stands at the top | 88. `most` alone (0): a chain came to 428 agents in 16 minutes |
| An agent for which nobody named a model takes each new one of the settings from its next reply on, and never the effort max | 88. Each agent (40): a judge on a cheap model becomes a dear one |
| One that only judges begins by `first="del transcript[:-2]"`, with the engine, its name and its question: some 5,000 tokens where 19,000 stood. After a compact the start is whole again | 82. Each new agent so (55): of 22 that worked on, 12 used a skill, and the rules say what no command may print. A word of its own, `bare()` (70): code for one line. The kits off in its settings (45): a skill that its brief names is then gone |

A `consult` that is stopped while its agent begins leaves that agent here. In the furb before it ended it, since nobody else knows its name.

## A pause is a state and no question

| Decision | Weight, and the strongest other |
|---|---|
| It holds all that this agent began, and `/resume` goes the same way | 84. Only what came with it goes on (70): one act must wake all that he paused |
| `pause_others()` takes each other agent of each project, and `pause_others(False)` wakes only those that it held itself | 86. `pause("others")` (55): a word beside the names of calls, which can say of none that it was not reached. To wake all (0): what a person paused by hand went on |
| A command goes on through a pause of its agent, and no statement and no reply begins | 86. To stop it and begin it again at the end (30): a command that sends or deletes would do so twice, and only its agent knows which may. `stop()` ends one |
| Who asks a paused one reads so at once. Its end is told to nobody | 86. Each at once (50): the key of a person cost a reply of each one that waited. Silence (0) |
| `step()` lets one reply go, and the pause stands again a second later | 85. After its end (60): no window says meanwhile that it is paused |

## What a person asks

| Decision | Weight, and the strongest other |
|---|---|
| `/recap` asks no model: his last wish with the last word of this session as what came of it, each session with what it does, also one at work with nothing new, what is paused, what still runs, and what is not committed or pushed. Without a moment it begins at the last time that he asked | 88. A model that reads what each did (40): it is asked most often when a limit is reached |
| Its last row says whether the session can be closed, or what is still open | 86. A command of its own (62): he has to know one more |
| `/recap red door`: words that are no moment seek who has that work, in each session | 86. A word `about=` (60) |
| `/btw`: a copy answers and ends, the agent goes on, and nothing of it stays in the past | 88. The agent answers between two steps (40): it can turn the work |

- `btw()` and `give()` have no docstring, so no start holds them (88): agents called them 5 times in 30,000 replies. `/btw` is of people, and the skill `programs` tells `give()`. Of `rename()`, `recap()` and `pause_others()` the docstring of the kit alone says the call: in three days 4, 4 and 1 of 61 sessions used them.
- What reads logs is asked while a machine is busy, so no query goes over all rows of one: a `min(at)` took a minute on a long session.
- After a change of a verb here play the `check.py` of each kit that calls it, by `grep -l 'kits\["agents"\]' kits/*/*.py ../furb-*/*.py`, never with `-r`, which reads the builds of each clone beside it: `agents()` broke on the stand-in of another one. Play the kit crew too, which reads the name in each `begin`: an owner begins with no bound, so a copy asks for `NAME-copy` and never for the name of its source.
- A look at all agents brings 1 kB for each that ever was, into the log too: one before each try to rest made 28 MB.

## A long wait

- `_late` is the one timer of this kit, for a command that runs long and for an agent that nobody needs. One more reason to wake is one more line there, since a second timer asks a second time.
