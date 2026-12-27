---
name: where-it-stands
description: Use before you tell a person where the work on furb stands, whether something is in use, done or broken, or which commit turned a check red.
---

# Say where the work on furb stands

## Find what is true

- `check/wall.py` shows what a person can do and what is left, by owner, and `target/wall.json` keeps why each red one was red at the last wall. Only a run through what a person uses makes a line hold. An exit 0 proves nothing until you have read the output, and a check that fails can be wrong itself.
- What holds on one commit is told by GitHub: `python3 -B check/reds.py COMMIT`, with what stood there at each red. `gh workflow run prove.yml` plays all now.
- The counts of the last walls stand here too: `tail -5 target/wall.jsonl`, each with its hour.
- **What your commit turned red**: a run holds each commit of its push. Compare the first finished run that has yours with the last one that lacks it, by the names of what is red. Between the two stand the commits of others too.
- One that is red now and then plays in a copy of main, and again there with your files as they were before, four times each, before you call it yours.
- Something is in use only once the session that he looks at runs it. `readlink ~/.local/bin/furb` names the build that he has, its file `changes` beside the program each commit in it, and each commit that is green at GitHub comes by itself, by `release/ready.py`. `git merge-base --is-ancestor <commit> <the letters of that build>` ends with 0 once he has it, and for a kit in a repository of its own the same with `HEAD` in `$FURB_HOME/kits/<name>`. The window and the daemon are two programs: `ps -axo pid,lstart,command` says since when each runs. A new setting goes into his `furb.toml` only after that.
- When all agents fall silent at once, ask the machine before you name a cause. `sysctl -n kern.boottime` says whether it restarted. `log show --style compact --start '<day hour>' --end '<day hour>' --predicate 'process == "configd" AND eventMessage CONTAINS "network changed"'` says when its network was gone: a line that ends with `DNS-` is the loss, and one with an address the return.

## Tell it

- Answer first what he asked, then what is in work, then what is left, each in his own words for it, with who works on it, what it waits for or where its result is. What he wants now goes before all queued work.
- A condition comes with what it means for him, who brings it about, and what he can do meanwhile. When much is broken at once, say first what you repair and in which order.
- A cost or a bound that he knows is told again only when something can be made better. A bound that he set is told in the hour in which a check sees it passed, with the count and who brings it back.
- A count of crashes or faults stands beside the usual count for the same time, so that he sees whether it is much.
- Whether it gets better, drifts or ends: `uv run -q .agents/skills/measure/day.py --table`. Say in one sentence what got worse and who has it, then the table as it is.
- What an owner lists for him to undo is held, row by row, against what he was told and his own settings, before you call the work told.
- Before you stop, say unasked in two sentences whether the goal is reached and what is left.

## When he doubts it

- Take a doubt of his for a fault, also as a question, and play the thing in a copy of his session before you answer. To read the code is not enough.
- When he says that a look is wrong, hold the result against each of his sentences, in a picture of his own terminal, and measure what can be measured. An older picture that he called right can hold the same fault.
