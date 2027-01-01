---
name: contribute
metadata:
  furb: contribute.py
description: Use before you commit, build or play a long check in the folder of furb, where others edit too, when another has open lines in your file, and before a change that stays half done, goes through many files, or renames or moves some.
---

# A change of furb beside the open work of others

All owners edit one folder on `main`, so a half edit of yours stops their builds. The root `AGENTS.md` says the way of a change, the skills `role-NAME` who has what, `testing` which check answers what, `where-it-stands` what to tell a person.

## Commit

- Never stash, `reset --hard`, check out or format: it takes the edits of others.
- `await land(title, *paths)` commits these paths alone and pushes. Read `git diff HEAD -- <path>` first: another may have open lines there, which you leave out by naming yours, or build the very same thing.
- **In a file where another has open lines** put a new row three unchanged lines away from his, leave out each cut that you do not need, and look for the other half of his change: a key that he renamed in a list broke the program that reads it. When both changed the same lines, he commits first and leaves the file closed until he sees your commit.
- What no build reads is committed apart from Rust, but both sides of a contract go in one commit. A story of `check/stories.toml` goes right after the Rust that it speaks of.
- Above a bound, where a row counts once for each 140 signs, the hook refuses a commit that adds, and never one that takes away: ask `uv run -q check/bounds.py` on the newest `main` before a long proof.
- Write what others write too by `write()` right after a read, and never by a script that holds an older text.
- Never take `.git/index.lock` away, though git says to.

## Try it

- `python3 -B .agents/skills/testing/trial.py PATH .. -- COMMAND` plays your files alone on the last commit, with `--build` when the open edit of another does not build.
- **A program that all run**, such as `check/play.py` or `check/bounds.py`, is changed and tried in a copy and written here whole, in one step.
- One build of Rust runs at a time, in the one `target`, and a second waits for its lock. Keep a program to play with by `rm -f KEPT/furb; cp target/debug/furb KEPT/furb`, since macOS kills one that was written over, and name it in `FURB_PLAYED`. Its file bears the name `furb`.
- All walls share nine places of the machine: play here what needs only your change, by the names of its stories, and one job of several GB at a time. End what you started by the pid that you noted: `pkill furb` also ends the daemon of the person.
- When others need a signature of yours, commit it first with its text and a `todo!()` or the old behavior behind it. Prove your crate by `python3 -B check/door.py cargo test -p <crate>`, then build the whole once.

## After the push

- **A commit waits for checks of seconds alone**: the bounds, the pages, that Rust compiles and that a window loads. All plays, and twelve times each story that you changed, begin behind the push. So go on at once and watch no run: you hear what is red within minutes of its end, and `python3 -B check/reds.py COMMIT` shows what stood there. Repair it before all else, or take the commit back when that is quicker.
- A fault in the folder of another: read `git log -5 -- <file>` and say one word to its owner, both before the first edit. Else two repair the same line.
- One that raises in each agent costs all of them until its repair is in the furb that they run in. A kit `$FURB_HOME/kits/mend-x`, whose `agent.py` binds the broken name anew, reaches each open session within seconds. Take its folder away once the repair came.
- The newest commit comes into the furb in use and to the install line by itself, though something is red, but for what `HOLDS` in `check/reds.py` names: a red that can cost somebody his work, which holds the work of all back until its repair.

## What stays half done for long

- Keep it in `$TMPDIR` as pairs of an old and a new text, and not open in the tree.
- When both changed the same lines: `git merge-file -p MINE BASE THEIRS`, with the text at the commit from which yours came as BASE. Commit nothing before `git grep -nE '^(<<<<<<<|>>>>>>>) '` finds nothing.
- **One change in many files** is a program of such pairs. Commit the function first, then a few kits at a time, and look for the old word after each part, by `git grep WORD` and in the kits outside: an option that nobody knows does nothing and says nothing.
- **A rename or a move** is a program too, alone in its commit, and comes last. Ask each owner first for what no search shows, such as a path that a program builds or a file that git ignores. Play it by `trial.py` with no path, then ask those with open lines there to commit them or to wait for your word, so that they wait for seconds. List what moved by `git diff --no-renames --name-status`: a kit was once committed without its code. `check/bounds.py` counts a file where it lands.
