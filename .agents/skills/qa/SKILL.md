---
name: qa
description: Use when you test a change of the window or the daemon on the real programs, judge captures or motion, compare the window with its rivals, or report what QA found.
---

# QA of the window and the daemon

QA tests what a change can break, and stops when each claim has a run that could fail. `furb-develop` says how to build,
reload, check and render the window, and `testing` how to choose the checks of a change: this skill holds only the
method of QA beyond them.

## Captures

- `furb-frames capture` runs the real window and `furb`, with fake providers, through the scenarios of
  `crates/frames/src/scenario.rs` at each size of `SIZES`. It writes recordings, key frames, probes and the comparison
  with the rival frames that `FURB_RIVALS` names. A comparison with no `BEST.md` in that folder holds no rival frames:
  read its report.
- A capture stops the clocks of the window, so each run gives the same frames: pass `--moving` to judge a motion. It
  runs the `furb-window` and `furb` of its own folder, or of `--bin`: check that both come from the build under test.
  Never run two captures of one scenario at one size at once, since each start deletes the scratch folder that they
  share.
- When a step of a capture waits for a marker that never shows, compare it with the test of the same gesture in
  `crates/window/tests/suite`: a step goes stale when the window changes a key, a marker or a target. A pointer step
  clicks the first match of its text from the top of the screen, and a step fails when its marker shows before its
  input: give each step a text that only its target holds, such as `↶ Revert` for the change in `x-revert`.
- `furb-frames render --seen` takes the size, the thread, the place of the feed and the draft that the window saved at
  the last send, but the current tip of the record: check the age, the build, the record and the thread of the file
  before you judge a redraw. For the feed at a moment, use `--at`.
- A render copies the record to a path that holds its process id, and the color of a thread comes from that path and its
  title (`hued` in `crates/window/src/thread.rs`). Check the cells that changed before you call a mismatch of a PNG a
  regression.
- A terminal that Python emulates, such as `pyte`, drops sequences that real terminals obey: judge frames that a real
  terminal drew.

## Lives, hosts and windows

- Before you judge a window, check which build and which daemon it runs: a window can serve an older build than the tree
  that you edit. A rebuild of `furb-window` in the tree of a running window reloads it in place: the same pid maps the
  new program, which the `txt` line of `lsof -p <pid>` shows by its inode. On a restart, compare the program and its
  inode, not only the pid.
- Test in a home, a record, a socket and a terminal of your own, and change nothing that other sessions see. Before you
  test a running daemon or window, check by its pid and its working folder that it serves the tree that you mean. A
  second window can open the same life again: before a heavy test, check each client of that terminal and the records
  that each daemon holds. Leave no process, pane or file behind: end what you started by its pid, and never take the
  keyboard or the mouse.
- `presence` counts the windows of each operator that attach, and gives their greatest role. A peer that only sent
  `hello` adds no window, even with the role `write` (`crates/host/src/holders.rs`).
- In a new `XDG_CACHE_HOME`, `furb-window` starts the `furb` beside it on a socket of its own. To test a record on a
  fixed build, rehearse a copy there with its companions and its scratch folder, which stays reachable under the new
  cache: only one host may write a record. To open the same thread there, copy `furb/window/cards.json` for the path of
  the project, put the `stood` of `seen-<pid>.json` in `furb/window/reload-<pid>.json`, and start with
  `FURB_RELOADED=pid:<pid>`. Check the draft against the record, since the window saves it before it sends: a draft that
  you restore gives no right to send it.
- After `open`, wait for `cwd` or `get` before you check the page of the new engine: during a crossing, `thread` can
  still answer from the engine before it (`crossing` in `crates/host/src/life.rs`). Give a short probe after a restore
  its own timeout. When `ended` waits, match its act to the log and to `peek` of the engine: the daemon waits for that
  act in the fold (`awaited`), not for the done of its run. In a test with no network, look for a pause of the provider.
- When a prefix of a record grows with each fork or jump, look for globals of a module that hold earlier transcripts.
- When you test a copy of an image, match its flag `scratch`: `Scratch::of` derives the folder from the path of the
  copy, and `Scratch::holds` looks for any entry other than `.furb-scratch`. Restore the scratch writes of the record
  without following links into other builds.
- To check a folder across builds, `cd` into a subfolder and read the same relative path before and after the crossing.
  Give that file different contents in the subfolder and in the root of the project: with an empty `cwd`, the World
  reads the path from the directory of the standing.
- When you test a fork, bind the values that it inherits in a rung that ended: the child replays the words that ended,
  not the word that makes it (`chain` in `engine.py`).
- For a test of a synthetic kit on Unix, count the `/bin/sh` that starts before the interpreter of the kit
  (`src/world/child.rs`). On macOS, allow its `/bin/bash` and put a standalone Python first on `PATH`, since
  `/usr/bin/python3` can start the helpers of Xcode. Keep the rehearsals of real records away from commands and the
  network.
- For a test of Context, give the scripted replies a usage, and first check the count of tokens of the thread that
  receives the reply: an input of zero keeps the read before it (`Spend::add` in `crates/wire/src/act.rs`). When you
  cross builds, meter the replies on both sides. Check the last read before the next reply and the total cost after it.
  Include a crossing with no jump and an open again on the same build.
- On macOS, check the part of a replay that must not change with `set -o pipefail` and `head -c "$(stat -f %z "$saved")"
  "$reopened" | cmp - "$saved"`: BSD `cmp -n` can report EOF on equal prefixes of files of different lengths.
- For a long `AF_UNIX` path on macOS, bind and connect with a short path relative to the working folder of each test
  process. Use `os.path.relpath(path)`, since even `TemporaryDirectory(dir=".")` can give an absolute path.

## Method

Read the range and the claims of each commit first. Prove that a commit is internal before you skip it, such as by the
program that links it. Run the riskiest check first, prefer the most end-to-end check that can fail, and read what a
test fakes before you count it.

Test on the real window, with a real daemon and a life as large as a real one: many chains, threads and projects, long
rungs with control flow, long input and large code blocks. A demo that is smaller than a real life proves nothing.

From each state, ask what a person can do, in what order, and what can break. Keep a checklist of interactions, explore
beyond the scripts, and combine features: single actions that pass never prove a combination. Vary one, several and all
targets, such as threads, chains and sessions. After each change of state, such as a reload, a rewind or an edit, ask
the model to act on the changed state.

For each change, also leave the planned flow at each step, such as Esc, Ctrl+C, Undo, a click elsewhere, the keyboard
instead of the mouse, a second window, a reload or a resize. Each action gives the right result and the feedback that a
person expects.

Type or click again at once after each action, with no wait, and repeat it on five fresh starts: a lost key or focus
shows in some runs only. Test each key from the focus that the real flow leaves, and each shortcut with an empty and a
full prompt.

A script first checks that what it tests is on screen, and logs the path that it took: a check that nothing wrong shows
passes when nothing shows.

A fault must reach the claim: a retry absorbs one failure, so fail each request of the step. Interrupt work at partial
progress, never at 0. A change of a record or a format needs data that the earlier build wrote. A step that cuts the
network goes last, or gives it back also when it fails.

Wait for a visible result, never a fixed delay. Record numbers for each step, such as the time to the first frame, the
latency of a key, the memory and the errors. A pass that is too easy did not reach the code.

For a reply, match the answer outside the code of `close` that already holds it. For a reconnection, check that the
machine is online: a frame with no network can already show the draft and the feed.

When you test turns in sequence, wait for each to end, done or refused, before the next input. Keep its lines of the
record, and each refusal of a provider with its status, its body and `Retry-After`: a message of a limit alone proves no
limit.

Check undo, rewind, reload and resume by the identities of threads, chains and entries, never by a count.

Switch threads while an earlier page still waits. Release it last, change both threads and check which updates the
window shows.

Reload two window processes that share one cache, and make one finish its reload between the save and the restore of the
other. Check both drafts, the identities of the threads and the live updates. Test the first upgrade from the running
program too: the old windows still write in the old format.

Test the first open after a close or a reload, cold and warm: check first what work was pending, and tell a new attach
from a new send. Cancel and reconnect at partial progress, and check that no effect runs twice.

Judge still states on screenshots, and interactions and motion on recordings or sequences of frames from before the
input until the result settles. Prefer one recording of many interactions to one for each gesture, and review it in
depth.

Inspect the original frames around each transition, and bound it by the last old frame and the first new one: a sample
is not playback. A time read from frames lies between those two: judge a pass with the upper bound of the new build
against the lower bound of the base, a fail with the opposite, and call anything between undecided.

Draw each component complete from its first frame, with no frame that corrects it. Track closing menus and tooltips
until they are gone, and hold the pointer still through changes of layout.

Click without moving, then drag. Identify the receiver before and after hover, and check the targets of clicks during
resize, scroll and live updates.

Time the first feedback, the first and the last result, and compare work in parallel with its slowest part alone. Check
each cell that must not change too.

Reject friction even on success, such as one wrong frame, a cell out of line, a misleading word or a missed key. Give
separate verdicts for correctness and for experience, and name what looks odd, is missing or could go.

Look at each loader, bar and word in each theme and over each background where it can show. Test a report again in the
theme where it was made.

Calibrate a check of cells or pixels on a known pass and a known failure first.

Run a control on the base for each claim that the new version differs. Run each failure twice: a failure that does not
repeat is filed as flaky, with both runs. A defect that the reference shares is no regression.

On each new build that fixes a report, first follow the journey of that report, in its words, and time it whole from the
first action to the result: a test of the findings alone is not enough.

An inspection of design follows the same rules.

## Rivals

The window has 30 references to beat in every aspect. First define at least 15 situations for each terminal rival, rich
enough to cover the config, the pickers, images, the prompt box, the extensions of the window, history, the completion
of prompts, a remote machine and the diff, each with several frames.

Capture the terminal rivals, such as Claude Code, Codex, OpenCode, Pi and the DeepSeek harness, and the old TypeScript
window drawn again from its branch. Capture the graphical rivals too, such as T3 Code, Codex, Qoder, Conductor and the
Claude Code desktop app.

Keep each frame in the form that a model reads best: text frames with their terminal sequences, asciinema recordings or
images. Test which form a judge reads best, and assume none.

A judge keeps the best two frames of all rivals for each situation, and scores with numbers how the window compares with
each, in every aspect. The rival frames stay out of the repository.

Test a tool of the window side by side with the rival that does it best, on the same task and gestures: a tool that you
build again can pass its own criteria and still feel wrong.

## Reports

Report each check with its result and its build, each defect with its steps, its expected and actual result and a
capture, and what QA did not cover. A defect stays a suspect until a run shows its cause.

Keep one ledger file for each finding. Add each new test of it in a new section, headed by its time and its build, and
never write a line that says it was fixed at a time. Track the coverage by branch in one file, and keep the regressions
that you can use again. Open again the branches of coverage that a change affects, and use again the evidence of the
others.

On a new head during QA, diff it, and run again only the checks whose code changed and the new claims.

For motion in a pull request, show the same steps on both builds at one size and from the same setup: the base shows the
defect and the head does not. Compare matching contact sheets, crop to the change, name each difference that stays, and
link each full recording with its build and its steps.
