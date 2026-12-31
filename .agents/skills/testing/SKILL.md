---
name: testing
description: Use before you write, change or delete a test, a story, a scene or a planted fault, when a check is red or fails only sometimes, and before you say that something holds.
---
# Testing

How a check is written, played and fooled. The way from a fault to its cause stands in `repair`, numbers in `measure`, and what fools a play in `check/AGENTS.md`.

A test that breaks one of these three is no good test, whatever it catches. Repair it, or take it away.

1. **It goes through the public surface**, so it stands when all behind it is written again: a word at the door, a function that others call, a file or a screen that a person sees.
2. **It is deterministic.** No sleep, race or time decides, nor what its caller leaves in the environment. It waits for the event, such as a row of the log, a file or a word on the screen: "no file after 2 s" holds on a slow machine too, where the command still runs.
3. **It says exactly what it proves and why it exists**, in its first line, as "Half a character, as an emoji cut in two, ended the daemon at each start" and not as "Tests unicode".

**Who may change one.** Whoever owns the folder says what its tests prove. How they prove it, he takes as your patch, once its first line and its laws say the same as before and its planted fault is still seen. The plant stands beside the check: as the last words of a `law` in `check/engine.py`, or in `prove` of the `check.py` of a kit. For a story `check/wall.py --deaf NAME` is that plant: a furb with nobody in it, on which each play has to be red. A test with none gets one first.

Take the decisions in this order.

## 1. Is there a rule that a caller sees?
Say in one sentence the rule, the fault that breaks it, and why no type, lint or other test holds it. With no fault to name there is no test to write, and you have one only once you saw it fail for that fault.
A repair begins here too: first the case that fails as the person met it, then the change.
Delete a test that breaks when behavior stays, or that proves a rule again. Name what still holds the rule.

## 2. Which is the highest surface that shows the fault?
A test plays one intention of a person from end to end: what he does, and what he then sees. Where the person is an agent, the surface is what it reads.
Write no unit test where such a test can see the fault, also when it is slower, and take one away once such a test does. Take the first row that can see it.

| Step | It sees | It never sees |
| --- | --- | --- |
| A story of `check/stories.toml` in the window, by `check/play.py` | What a person sees and presses | Why it is so |
| A story of the way `real`, by `check/play.py` | The real program at its door, with a script as its model: the log, jobs, kills | What a person sees |
| A scene in the `check.py` of a kit or in `check/engine.py` | What an agent reads, asks and waits for at each event | A real shell, a real provider, the window |
| A unit test in the crate | A pure rule on thousands of orders, or a failure at each place, which nobody can bring about from outside | Processes, the disk, Python |
| One long life of one agent with kills, `check/year.py` | What only grows: memory, log, start, the longest wait | A loss of power |
| Random kills, `check/wall.py --kills`, beside these | A moment that nobody thought of | A window of a millisecond, a loss of power |

The random walks held while each verb of a new kit raised: so each verb has a scene that asserts what it changed, and each new kind of call plays once on the real program.

## 3. Which command answers your question?
`AGENTS.md` has those for a story, an open change, the window and a whole part. `trial.py` stands in `.agents/skills/testing/`, works on a copy that goes with its command, and says its words when you call it with none.

| You ask | Run |
| --- | --- |
| Does it hold with my files on main, whatever others have open? | `trial.py <path>.. -- <command>`, and `--and <command>` plays one more beside it. Without a word before `--` it takes all that is open. With Rust among these files: `--build` |
| Does my case fail without my repair? | `trial.py <path>.. --without <file> -- <command>` |
| Does a check see this fault? | `trial.py <path>.. --plant <file> <old> <new> -- <command>` |
| Is this red mine or main's? | `trial.py HEAD -- <command>`, three times each, since one play of each decides nothing |
| What happens in this walk? | `walk(seed)` in `check/engine.py` plays one by its number, and `w.log` holds each event with its calls |
| What did this session do, and what does it wait for? | `furb log NAME`, and with `--last 99999` more than its newest rows, of which a count proves nothing |
| Does my change hold on the logs of a living session? | Copy `heap` first and then `log`, by `backup()` of sqlite3, into its folder below `sessions/` of a `FURB_HOME` of its own, and `~/.cache/furb/kits-1` into its home. Start that daemon by `sandbox-exec` with no network, no signal and no write outside, and none to `sessions/*/jobs/`: else the open commands of these agents run a second time |

## 4. See it fail, for the right reason
- **Without the repair it fails, and by its own law.** A crash, or another law that breaks, proves nothing on this one, so a planted fault names the law that must see it.
- **The good case comes first.** A broken setup refuses each bad case too. A judge that compares first looks twice at what nobody touched.
- **What is judged is there first.** A check that nothing wrong shows also passes on an empty screen, an empty log and a refusal by another guard than the one that is meant.
- **A refusal quotes the command.** A law that seeks `moved` in what came of `git mv a b && echo moved` holds when the command failed too.
- **The guard of an act that harms is tried apart from that act.** Call the judgment alone, or give the act a stand-in, with each way to write the bad case, such as `.` for the folder. One that was tried by the true call let `.` through, and did to everybody what it was made to stop.
- **A retry eats a fault that is planted once.** Fail each request of the step.
- **A wait forgives a fault that only lasts**: give it the time of a person, `$ $WITHIN 20 COMMAND`.
- **A race says that it came**, by a law such as "a stop stood in the log and no mark in the folder at the kill". A random run counts what each kind of fault met, and fails when it never met one.
- **A planted fault is judged by the first thing that it does**, plays only the part whose law it breaks, and has a scene, since a random walk changes with each new kit.
- `CARGO_BUILD_WARNINGS=warn` lets a fault that also warns reach the test.
- The faults that an author plants show what his check sees, never what it misses: change single signs of the function and see which no check notices.

## 5. Keep it quick, and quiet on a busy machine
- Your shell is no measure of the machine of a person: one here allows 1,048,576 open files, and a program that he starts from his desktop 256. Set such a bound for the child alone.
- A rest that has to outlast a time of the product, such as the 0.4 s after which a key counts as held, is clearly longer than that and shorter than the next one.
- To prove that something does not wait for a limit, set that limit to a minute in the check, and never count tenths of a second.
- Name the exit code that you expect: `if code` takes the `None` of a timeout for a good end.
- What a test starts has a limit of its own, such as 30 s, and `DEVNULL` or a file in place of its pipes: what it leaves behind holds a pipe open, and macOS refuses `killpg` once all in that group have ended.

## 6. When it is red
A test that fails sometimes is a defect. Look for the race in the product first, then in the test.
1. **Is it yours?** Look at `git log` first. Red for one and green for another on the same commit is the folder: a law that seeks a common word in a whole past finds it in the path of who plays it. The first line of a play names its program, and one that is older than the story is red for sure.
2. **Make it small.** Take events out one at a time while the same law still breaks. Then read what is left.
3. **Runs that hold prove nothing for a fault seen once**, and a walk of the same number is another walk after any change. The proof is a scene with that order in it. For two processes that race, delay for some seconds only the one step that you suspect, in a copy before the repair and in one after it: the first must fail with the very words of the red run. One that stays green clears that step alone, so hold its brothers too.
4. **Before you raise the bound of a wait**, read what ran when it ended. A command that stood for eight seconds there is a stall to explain, and a longer bound hides it.
5. **Before you change what a check expects**, name the rule that says that the new behavior is right. In doubt the change broke it.
6. **Before you shorten code that a repair put there**, find its case and see it fail on the old fault.

## A unit test: what nobody can bring about from outside
`src/tidy.rs` in `crates/furb-daemon` is the model: it makes the files that the rule is about, gives the time as a value, and each expected value is a literal from the rule, never worked out as the code does.

- For a pure core, enumerate in place of examples: each order of calls up to a bound, with the store failing at each place, then a new process on what the store holds. Its law: at most once, nothing told is lost, the same state after a replay. Take the largest bound that runs in under a second.
- Fake only what is outside, such as a model, the network or a disk that fails, with the order and the errors of the real one.

## A case on the real program
- A script that installs, plays or deletes works in `$HOME`, takes nothing away and ends at once when `$DOOR` is not set, by `[ -n "${DOOR:-}" ] || exit 1`. Its folder is `at=$(mktemp -d "${TMPDIR:-/tmp}/x.XXXXXX") || exit 1`: with no `|| exit` one script took `target/` away by `rm -rf "$at"`.
- A script of a kit is tried as furb runs it, by `bash -o pipefail -c`, where a `grep` that finds nothing ends it, and with `/usr/bin/python3`.
- When you change a limit, begin work under the old one that stands past the new one already, change it, kill and go on: a check that begins fresh under the new one never meets that.
- A stop can fail, since the system refuses the signal or the command left its group: the log says no end while the command lives, and the person reads why.
- A random kill seldom meets a short window. Name each place between a store and its effect, and stop the process there.
- To hold a program at a read, make the file a named pipe with a second hard link. An open of the link with `O_NONBLOCK` holds once the reader waits, and what you write there is what it reads.
- To keep agents at work through a whole measure, let each reply say new words, as sixteen letters by chance: after three with the same words and other numbers the agent asks what now, which looked like a slow machine and was none.
- No law sees that it is ugly: `window-judge`.

Sources, in our own words: the skills on tests of distributed systems of shenli and theimpostor (MIT) and of antithesishq (Apache-2.0).
