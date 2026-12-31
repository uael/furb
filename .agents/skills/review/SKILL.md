---
name: review
description: Use before you review a change, a branch, a merge, a kit, a design or a skill of this repository, and before you call a change of your own ready to commit.
---
# Review

A review finds what every green check leaves out. You hand over findings, each with the input that shows it, run by you.

## What to read, in this order

1. **The request**, as one line: what does a person or an agent see afterwards that he did not see before? A change that is right and does not give that line is a finding.
2. **The decision that it touches**, by the skill `design`. A change that takes one back names the case that the old one did not know. Else the old fault comes back.
3. **Who else holds what changed**: `git grep -n` the name over `crates kits check`, and over the kits beside the repository, `../furb-*`. A kit reaches into the engine by name, and no compiler tells you.
4. **The check that came with it, last.** Write your own list of cases before you open it.

## Walk each state against each event

Take each piece of state that the change writes, and ask at each event what stands there afterwards. Do it on paper, for all of them: the one that you skip as clear is where the fault is.

| Event | Ask |
| --- | --- |
| A kill between two writes of one act | Which of the two stands, and what does the next start make of it? |
| The same request again, since its answer was lost | Does it act twice? Does the second one get the first answer? |
| A stop: before it began, while it runs, while it waits | What did it leave running, and whom does the end of that wake? A woken model is paid |
| An answer that comes late | Is who asked still there? Is the kit still on? |
| A kit goes off or on with its work under way | Who owns its open call? Is "off at first" told apart from "turned off"? |
| A copy of the agent | What did it take along that belongs to one alone: a name, a count, a claim, an open question? |
| The whole opens from an older copy of it | What ended since: does it run twice, or live again? What was made there and stands in no log? Does the agent hear that it went back? |
| An older part beside the newer one: an open window, a kit, a daemon on another machine | Does it understand what this one sends? Does it wait for a word that comes no more? |
| Something slow or gone: disk, provider, git, network | Who waits behind it, and for how long? |
| A word that nobody knows, from a newer client or an older log | Does somebody say no, or does it hang? |

## The looks that found what the checks did not

- Ask where a thing counts as read: when it is queued, or when its reader has it. An agent wrote over an edit that it had not seen yet.
- Ask in how large a place a name is the only one. `command13` of one agent was taken for `command13` of another.
- Give each verb the thing that must never end. `/stop room` ended the room.
- End a thing through another door than the usual one. `furb ask` after a stop took another way.
- List the states that the simulated world does not have, and play each kit in the daemon too. Its calls had no answer there.
- Take each sentence of the text that a model reads as a claim, and run it against a slow provider.

Write one probe for each place in the change where one of these applies: `check/play.py` plays steps on the real program, and `check/kit.py` a kit with no build. Its control is the revision before: what broke there too is no fault of this change.
When you found a fault, say in one sentence what was believed and is false. Search for each other place that believes it, and report them as one finding with a list.

## What a merge hides

A merge with no conflict is a text that nobody has read. Read `git show --remerge-diff <merge>`, then each function that both sides touched:

- Of two definitions of one name Python takes the later one in silence, and the repair in the first is gone.
- `_ =>` in Rust and `case _` in Python take a new kind of the other side, and say nothing.
- An argument that went leaves the default of what is called: a bound of 5 s became one of 120 s.
- A parameter or a local of a kit that has the name of a verb hides that verb.

## Larger than its idea

Say the idea of the change in one sentence. When the diff is larger, the finding is the smaller diff that does the same, written out.
When a small wish needs a large change of a part that stands, read the decision behind that part before you review the lines.

## A finding

Order them by what a person loses: work that is gone or done twice, then a wrong answer, then a wait, then words. Leave out what the checks say by themselves, and what is only your taste. Each one says:

1. what goes wrong, for whom, as the title, with its file and function;
2. the input that shows it, small enough to run;
3. what came and what should have come, from your run and not from your reading;
4. why no check saw it, since that is the second thing to repair;
5. the smallest repair, the other places of its class, and who repairs it, so that no two do.

A finding that is refuted as it was told is not done: look once more at its place for another cause. What you could not show is a suspect. It stands apart, with what you tried.
At the end say what you did not read or run.

## Work that was made without its craft

What an expert of that craft would not take is shown to nobody as a change or a pull request. Judge it file by file, with the skill of that craft in hand, and one verdict for each: it stands, it needs a repair, it is written again. That its checks pass keeps nothing: they prove what it does, and never its form.
After some twenty changes of `crates/furb-agent/text/engine.py`, read it whole once, as a model does. List each truth with two homes, each word with two meanings and each part that the wrong owner holds. Single repairs never show what the whole has lost.

## A design, a skill, or your own change

- A design is a list of claims. Give each one the event above that would break it, and play it by hand to the end. "It goes on after a restart" is no claim before you know what stands on disk at each line.
- What does it promise that no mechanism in it gives? What does it hold that no person asked for?
- What is the smallest thing that gives the same to a person? If that was not weighed, it is the first finding.
- Of a skill run each command. `docs/check.py` sees that a name is there, and never that a sentence is right.
- Of your own change ask for each case of your list: did I see this one fail before?
- When a person will see the change, when others build on it, such as a contract, or when no check can judge it, such as a design or a text that a model reads, let an agent that knows nothing else judge it too. Give it the request and the diff without your reasons: they would lead it past the fault as they led you.
