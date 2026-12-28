---
name: repair
description: Use before you repair a fault of furb, when one came back, or when something failed for a reason that nobody expected.
---

# Repair the cause, and end its class

A repair of the symptom ends one case. After a good one the same mistake cannot be made, or is seen before it reaches a person. A sentence that says "take care" is neither.

`check/laws.toml` holds each cause that was found, the laws that hold it off and the gaps. Ask it first, by the file or a word of what broke: `git grep -n -i forget -- check/laws.toml check/stories.toml`.

1. **See it again** by the smallest thing that shows each property that was told: a scene (`check/kit.py`, `check/engine.py`), a play (`check/play.py`), or the log of the session (`furb log NAME`). Until then you do not know the cause: say so, and rule nothing out. What stands still before a person stays as it is until you read its state, its processes and its log, since its end takes the only proof away.
2. **Find the first wrong decision.** Go back from the symptom and ask at each step "was all still right here?". You stopped too early when the cause is a line, a person, an agent, "a race" or "the load": ask what let that line be written, or that race happen.
3. **Name the class** in one sentence that names no file. Most faults are an old cause at a new place, and `check/laws.toml` then says what holds it off elsewhere.
4. **Take its place away** by the first step that can: no code where it could stand, a type, one door, a check of many orders of events, a run of the real program. A second repair for one cause means that the decision behind it is wrong: change that.
5. **See the case fail** on the code of now, by the law that you mean and not by a crash. Repair, see it hold, and plant the fault once more, so that the case is known to see it.
6. **Look for its brothers** by the cause and not by the words of the case, in the open edits and the kits outside too. Repair each, or write it down as a gap with its owner. What a person points at is a sample and no list.
7. **Write the law**, take out what the repair made useless, and commit with `fix: ` in front.
8. **Play it back**: could the same agent with the same task still do it? Does what you added stop somebody who does right?

Free a person first when the fault keeps him from his work, by a workaround if needed, and commit the repair of the cause in the same go. When furb broke his project, his settings or his kit, repair furb: a change of his files hides the fault from everyone else. Tell him what comes next, how sure the repair is and why it cannot come again, each with the run or the line that shows it.

## One fault, from the symptom to the law

After `forget()` an agent ran its last program a second time. Its past was right, and what the next reply was *asked with* was the old one. Each random walk had compared the past of the agent, and none had looked at what left furb.

```python
same = len(asked) if asked and asked[0] is history[0] else 0      # before: a count that was true until something changed the turns

def _same():                                                      # after: compared at each reply, so nothing can be old
  return next((n for n, (old, now) in enumerate(zip(sent, history)) if old is not now), min(len(sent), len(history)))
```

Not `forget()` was wrong, which one would repair first. The class is one truth in two places, `copies` in the list. The walks got a law, and the line from before is its planted fault. Its brother stood in the kit rules, which noted beside the turns what a model had read.

## The law

- A line of `check/laws.toml` below its cause, one sentence in the present with no date and no incident, and what holds it: `engine: ` or `kit: ` and the words of a law with its planted fault, `rust: ` and a test, `story: ` and a play, `year`, `bounds`, or `shape: ` and why the fault cannot be written. `check/wall.py` names a holder that is gone.
- `""` is a gap: what can still happen. An honest one is worth more than a law that nothing proves.
- What a story says in its own words stands in `check/stories.toml` alone.

## Before you say that no old mistake comes back

A check of the old symptom stays green while its cause comes back elsewhere. Give each area to one auditor with the whole list of causes, who shows each gap by a probe on the real program: six found about 90 in half an hour, while each check held.
