---
name: model-text
description: Use before you write or change a text that a model reads, such as the engine, the instructions, a docstring, a name, a refusal, an error, a note in a turn, a description of a skill, a question to an agent or a brief.
---

# A text that a model reads

A model acts on what stands in front of it, and on nothing that you meant. When it acts wrongly, the text is wrong: find what it read, and change that. Each word of the engine and of a kit is paid again at each reply of everybody.

Before you write, answer these in this order.

## 1. Does it have to be a text?

1. Can the code make the mistake impossible, or do the step itself? Then write no line about it.
2. Can the code see the moment? Then say it there, in the refusal or in the turn, and not at the start. A rule that comes at its moment is followed more than the same rule at the start: Anthropic measured 15% less time against 8% for one such rule ([source](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5-6)).
3. Does the code that runs say it already? A model reads `crates/furb-agent/text/engine.py`, and that is what runs. A sentence that says it again is read at each reply and grows old.
4. Do only some tasks need it? Then it is a skill, or a word in the one refusal that they meet.

What is left stands at the start: what each task needs, and what no code shows, such as a habit.

## 2. The name

A name is read before its text, and often alone. Take the word that an engineer knows from elsewhere for the same thing: `answer`, `ask`, `history`. A name of your own reads well to you alone: `heir` was taken for a successor, and `craft` for a tool.
- One thing has one name, in the code, the text, the refusal and the window.
- Names of one kind, such as commands or skills, have one form: shape a new one as those beside it.
- A name says the whole effect. `shrink()` hides what `compact()` tells each model at once.
- Ask fresh models, one set of names at a time, since who sees two names guesses from the difference:

```python
async def guesses(lines, models=("haiku", "sonnet")):
  """What fresh models take each of these lines for."""
  asked = "These lines are from the source of one program, and you know nothing else of it. For each number say in one plain sentence what the name most likely does. Give one best guess.\n" + "\n".join(f"{n}. {line}" for n, line in enumerate(lines, 1))
  return dict(zip(models, await asyncio.gather(*[consult(dict[str, str], asked, start_agent("reader", model)) for model in models])))

print(await guesses(["forget(keep, text)", "tell(who, what)"]))
print(await guesses(["replay(text)", "say(who, text)"]))
```

Take the name that each model reads rightly. When two are close, take the more common word. An agent of furb knows the words of today, so for a name that stands in the engine ask a model outside of furb too.

## 3. The docstring of a verb

It is all the teaching that the verb gets. In one to three sentences: what comes of it, the moment to call it, what happens later by itself, and what the agent then need not do.

A power that no moment names is not used, and one whose text leaves a gap is built again by hand. A verb that wrote a kit was used in 0 of 26 runs, also where the instructions listed what each kit is for, and in 26 of 26 once the note that is at hand when a person wants something held showed the call. `consult()` once said only that a fresh agent answers. A model that had to let three models race found no way there to name one, made its agents by hand and left all three alive. One example in the docstring changed that:

```python
async def consult(answer_type, message, who=""):
  """The answer of one agent that ends then: a new one, fork() or start_agent("judge", "cheap")."""
```

- Show the form that is hard to guess as a call with real words in it. One example does more than three sentences, and a model copies it to the letter, so it must be right to the letter.
- Leave out how it works, what the signature says and what cannot go wrong.
- Before you remove a power that no model uses, look whether its text names the moment. Cut the words first, and the power last.

## 4. The refusal and the error

A model does next what the error names. So name the call that repairs it, with the real names, and only a step that this reader can take. On a rate limit, an error that named the call to repeat raised the recovery from 6% to 88% ([source](https://arxiv.org/html/2609.35381v1)).

```python
raise Refused("invalid id")                                                   # bad: what now?
raise Refused(f"{id} is not open. Open: {', '.join(asks)}")                    # good: the next call is in it
raise Refused("open() does not work here. Use await read(path), or write(path, text)")
```

What failed, is empty or was cut says so in its own text. Agents told a marked failure wrongly in 1.2% of the cases at most, and one that nothing marked in up to 46.5% ([source](https://arxiv.org/abs/2609.14758v1)). So a cut says how much is hidden and where all of it stands, and it says so at its head, since models overlooked a mark in the middle. A text that only ends is taken for whole. An empty result says where it looked too: on haiku 17 of 22 runs in which `me.cwd` had moved took an empty list for an empty project.
Say what is, and let who reads it judge: "is refused" when it was refused, and not "seems to have a problem".

## 5. The note in a turn

All that a model reads is Python that ran, so furb writes a text as `history.append([who, text])` and a value of a kit under its name, as `known_skills = ..`: give the value, and no prose around it. A note says what happened, to what, since when, and what can be done now:

> ask9 has waited 15 minutes on bash12 (15 min: cargo test). Is that right? Do now what needs none of it, stop what will not come, or write pass to wait on.

- Tell each thing once.
- Decide apart whether it wakes: a note that waits for the next turn costs its words, and one that wakes costs a whole reply.
- A past is only added to. A text that changes at the start, such as a clock, a count or a list in another order, makes the provider read all of it anew at the full price. What changes comes at the end.
- A note goes with a compaction. When it must stay known, tell it again from what is true then.
- A model knows the programs that it wrote and what they printed. A value that a program worked out and nobody printed is known to nobody.

## 6. What no text asks for

Ask no model to write down what it thinks, in a comment, a field or a plan. With such a line in its instructions Claude refused 13 of 15 asks on Haiku, and none of 45 without it. Ask for the result and for what showed it.
Say what to do and what comes of it. "Run code of the project with bash" tells a model where to go. "Do not import the project here" leaves it with nothing to do, and makes it think of the import. A "never" stands only where the wrong form is what a model does by itself, with the right form in the same sentence.
One text serves all models. For a line that only one of them needs, find what misled it, and say that better for all.
Shouting, such as MUST in capitals, and a rule for one incident make a model do too much of it elsewhere. Give the trigger and the reason instead: "When X, Y, since Z". A reason lets it judge the case that you did not foresee.

## 7. A description of a skill, a brief, and a question to a person

A description is a trigger and no summary: "Use before you …", in the words that a task has. It must match before the first edit. Try it with ten real tasks, five of which it must not match: ask a bare agent for each, three times, whether it loads the skill first, with the old words and with the new. Read only the difference. Asked so, a model took one for 15 of 15 larger tasks, and in real runs it loaded it in half.
A brief for another agent holds what the best person of that craft would want in hand: what is wanted and why, what was said about it, what stands already and is liked, the skills by name, what it may change, each limit of the task that it serves, above all what must not be read or done, what proves the end, and what form the answer has. It knows nothing of your past, so a name that you made up needs its meaning.

A question to a person stands alone: the work, what is unclear, and what each answer leads to and costs. He saw nothing of the last hours, so it has no `ask9`, no word that you made up and no "as above". On a design it shows each way by the few lines that he would write or see. Who must ask what is meant answers late or wrongly. The kit `choose` gives it its form.

## 8. What it costs, and what may be cut

What every agent reads is paid at each reply, and each word, each sign and their order moves what a model does. So go over such a text word by word until none can be better, and keep no word that you can give no reason for. `check/bounds.py` counts them, and `/context` says which part is heavy.
Cut in this order: what stands twice, what the code says, what changes no act, then what only some tasks need, which moves to a skill. When one new text takes the place of several, cut the others in the same commit and count the words of all before it: such a one first made the whole longer by a tenth, since it also told what none had told. A useful power is never cut to meet a count.

A text fits the models that it was tried on. When a new version of one comes, read ours again, and look for what it needs no more or takes too literally: shouting, steps for what is a matter of judgment, "be thorough" and "check again" with no check named, a repair for a fault that this model does not make, a sentence that speaks of how it was before, and two files that say two things on one point. Take each away by itself, with a run before and after. What stays, however long: facts that only we know, the reason of a rule, what a verb takes and gives, and a rule whose fault still shows ([source](https://github.com/anthropics/skills/blob/main/skills/claude-api/shared/prompt-audit.md)).

## 9. See it read

You cannot read your own text as new. So:
1. Write down what a right reader does with it, before you see one.
2. Give a small real task, in the words that a person would use, to a fresh model with the text and to one without it. Two runs of each at least, since one run differs from the next by chance. To repair a text that an agent took wrong, play the very message that showed it, from the log of that session and in a copy of its folder: the same words behind a small task of ours broke in 0 of 6 runs, the real message in 2 of 4. Then play the new text until chance cannot explain it, such as 10 runs, with the text of now beside it in the same batch: that one held 6 of 6 in one batch and 4 of 8 in the next.
3. Judge what they did, by the log and the files, and not what they say that they did. Let each file that the task names stand there: twenty tries of a note ended in a search for files that were not there, and only the first program of each told something. When each of them passes over a sentence, write no louder one: let the code do what it asked for, as `write()` takes a file that `cat` printed for read.
4. Tell the one with the text the result, and ask it at a high effort what held it up, what it found late or not at all, and what one change would have spared it. Look at the log and the code before you believe an answer: three agents said that an output was hidden, and it stood one line above. The text had misled them, so its words were the fault, and not what they named. Then repair each, or refuse it with the reason.
5. Try the last form on a second model.

A sentence that should bring an act is played a second time on a task in which nobody asked for that act: `What was asked for is committed before you wait` brought a commit in 9 of 12 replies, and in 8 of 9 where the person had named none. `A commit that was asked for comes before the wait` brought 7, and none unasked. Play the real past of a run at the row where it went wrong, three times each with the two words, as one request each: 15 of them take two minutes, and a whole run half an hour.
A sentence on how to speak, or when to be silent, needs no session at all: give bare readers the old text and the new one with one situation, and ask for the exact `say()` or NOTHING. Two models, three situations and both texts took a minute and showed a fifth fewer words and the silence. Whole tasks took 34 minutes for the same change, and two runs for each text showed no difference.

For the text of furb a story of the way `model` in `check/stories.toml` does this: a task with a proof that fails before the work and holds after it. `FURB_ACCOUNTS=<a furb.toml with an account and a model>` with `check/play.py NAME` plays it on the open text, and in a copy of the repository with the older text it plays that one beside it: play both, some runs each. `check/better.py OTHER STORY` plays both texts in turn and says how much of the difference chance explains. `check/better.py OTHER gets-better.aware` asks it 20 questions on what runs it. Name the power in the task itself first, since no line of a text will do better than that. Add a story for a new power. Each costs replies of a real model, so name the one that you need. `check/kit.py KIT` shows for nothing what an agent reads of a kit.
