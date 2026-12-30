---
name: contribute
description: Use before you commit, build or play a long check in the folder of furb, where others edit too, when another has open lines in your file, and before a change that stays half done, goes through many files, or renames or moves some.
---

# A change of furb beside the open work of others

All owners edit one folder on `main`, so a half edit of yours stops their builds. The root `AGENTS.md` says the way of a change, the pages of the owners who has what, `testing` which check answers what, `where-it-stands` what to tell a person.

## Commit

- Never stash, `reset --hard`, check out or format: it takes the edits of others.
- `git commit -m '<title>' -- <path>..` commits these paths alone, as they stand at that moment, with the open lines of others in them. Read `git diff HEAD -- <path>` first: he may build the very same thing.
- **When another has open lines in your file**, commit yours alone: `python3 -B .agents/skills/contribute/commit.py '<title>' <path>:<from>-<to> <path>:<name> <path>`, where a name is a definition of a Python file, or a story as `sessions.folds`. It has an index of its own and tries again when somebody was first. Put a new row three unchanged lines away from his, leave out each cut that you do not need, and look for the other half of his change: a key that he renamed in a list broke the program that reads it. When both changed the same lines, he commits first and leaves the file closed until he sees your commit.
- What no build reads is committed apart from Rust, but both sides of a contract go in one commit. A story of `check/stories.toml` goes right after the Rust that it speaks of.
- Above a bound, where a row counts once for each 140 signs, the hook refuses a commit that adds, and never one that takes away. Ask before a long proof: `uv run -q check/bounds.py`, or for some paths `export GIT_INDEX_FILE=$TMPDIR/idx; git read-tree HEAD; git add -- <paths>; sh check/hooks/pre-commit`. Free lines are gone within minutes, so let one program play the proof, ask the hook and commit.
- Write what others write too by `write()` right after a read, and never by a script that holds an older text.
- A new file needs `git add` first. While another commit holds `.git/index.lock`, or git says `cannot lock ref`, try again after some seconds, and never take that file away, though git says to. A file that is there and that `git status` calls deleted was committed by an index of its own: `git reset -q -- <it>`, or the next commit deletes it.

## Try it

- Make no clone, branch or worktree to work in. `python3 -B .agents/skills/testing/trial.py PATH .. -- COMMAND` plays your files alone on the last commit, with `--build` when the open edit of another does not build.
- **A program that all run**, such as `check/play.py` or `check/bounds.py`, is changed and tried in a copy and written here whole, in one step.
- One build of Rust runs at a time, in the one `target`, and a second waits for its lock. Keep a program to play with by `rm -f KEPT/furb; cp target/debug/furb KEPT/furb`, since macOS kills one that was written over, and name it in `FURB_PLAYED`. Its file bears the name `furb`.
- All walls share nine places of the machine: play here what needs only your change, by the names of its stories, and one job of several GB at a time. End what you started by the pid that you noted: `pkill furb` also ends the daemon of the person.
- When others need a signature of yours, commit it first with its text and a `todo!()` or the old behavior behind it. Prove your crate by `python3 -B check/door.py cargo test -p <crate>`, then build the whole once.

## After the push

- Go on at once, and wait for no run: `dx` tells each owner what is red in his part within minutes of its end. Repair that before all else, by what `python3 -B check/reds.py COMMIT` shows.
- A fault in the folder of another: read `git log -5 -- <file>` and say one word to its owner, both before the first edit. Else two repair the same line.
- One that raises in each agent costs all of them until its repair is in the furb that they run in. A kit `$FURB_HOME/kits/mend-x`, whose `agent.py` binds the broken name anew, reaches each open session within seconds. Take its folder away once the repair came.
- What is green comes into the furb in use by itself, once a copy of each open session went on in it: a red push of yours holds the work of all back until its repair. What blocks a person while `main` is red comes alone: name that commit to `dx`.

## What stays half done for long

- Keep it in `$TMPDIR` as pairs of an old and a new text, and not open in the tree.
- When both changed the same lines: `git merge-file -p MINE BASE THEIRS`, with the text at the commit from which yours came as BASE. Commit nothing before `git grep -nE '^(<<<<<<<|>>>>>>>) '` finds nothing.
- **Many lines of one file in which others have open lines**: one program changes the text of `HEAD` and that of the tree. The first goes by an index of its own, once both hooks held on it, through `git commit-tree` and `git update-ref refs/heads/main NEW OLD`, which refuses when somebody was first. Then `git reset -q -- FILE`.
- **One change in many files** is a program of such pairs. Commit the function first, then a few kits at a time, and look for the old word after each part, by `git grep WORD` and in the kits outside: an option that nobody knows does nothing and says nothing.
- **A rename or a move** is a program too, alone in its commit, and comes last. Ask each owner first for what no search shows, such as a path that a program builds or a file that git ignores. Play it by `trial.py` with no path, then ask those with open lines there to commit them or to wait for your word, so that they wait for seconds. List what moved by `git diff --no-renames --name-status`: a kit was once committed without its code. `check/bounds.py` counts a file where it lands.
