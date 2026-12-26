---
name: testing
description: Use before you write, change or delete a test, a story, a scene or a planted fault, when a check is red or fails only sometimes, and before you say that something holds.
---
# Testing

How each kind of check is written, played and fooled. The way from a fault to its cause stands in `repair`, numbers in `measure`. A story is green once its play ran on the real program, and no word of an agent makes one green.

A name behind `old:` is a file of the furb before this one, kept for its worked example: `git show 852188e4a:PATH` prints it.
A test that breaks one of these three is no good test, whatever it catches. Repair it, or take it away.

1. **It goes through the public surface**, so it stands when all behind it is written again: a word at the door, a function that others call, a file or a screen that a person sees.
   - Bad: a test of the names that an input completes wanted `src/look.rs` of its own crate. To move a file of the code broke it.
2. **It is deterministic.** No sleep, race, deadlock or time decides, nor does what its caller leaves in the environment. It waits for the event, such as a row of the log, a file or a word on the screen.
   - Good: `retired` in `old:xtask/check/breaks.py` stops a command that would last 600 s and wrote its number, and waits until that process is gone: `s.dies("begun")`.
   - Bad: it once ran `sleep 2; echo ran > late`, slept for 2.2 s and wanted no `late`. A slow machine has no such file either while the command still runs.
3. **It says exactly what it proves and why it exists**, in its first line, so the next one can throw all the rest away and keep that. Each law says what was wrong in words.
   - Good: "Half a character, as an emoji cut in two, ended the daemon at each start." Bad: "Tests unicode."

**Who may change one.** Whoever owns the folder says what its tests prove. How they prove it, anyone may change with no question, once its first line and its laws say the same as before and its planted fault is still seen. The plant stands beside the check: as the last words of a `law` in `check/engine.py`, or in `prove` of the `check.py` of a kit. For a story `check/wall.py --deaf NAME` is that plant: a furb with nobody in it, on which each play has to be red. A test with none gets one first.

A test protects a rule that a caller can see. It is worth what it catches, so you have a test only once you saw it fail for the fault that it names.
Take the decisions in this order.

## 1. Is there a rule that a caller sees?
Say in one sentence the rule, the fault that breaks it, and why no type, lint or other test holds it. With no fault to name there is no test to write.
- What leaves furb is a result as much as what stays in it. The walks held the past of an agent right, while a model was asked with one that the agent had forgotten.
- Follow a thing to the end of all that it started: a command woke no model at its event, and the end of what it had left to run did.
- Delete a test that breaks when behavior stays, or that proves a rule again. Name what still holds the rule.

A repair begins here too: first the case that fails as the person met it, then the change.

## 2. Which is the highest surface that shows the fault?
A test plays one intention of a person from end to end: what he does, and what he then sees. It stands at the highest surface that shows the fault, so all below may be written again and no test changes.
Write no unit test where such a test can see the fault, and take one away once such a test does. Where the person is an agent, the highest surface is what it reads.
Take the first row that can see it.

| Step | It sees | It never sees |
| --- | --- | --- |
| A type, with a `compile_fail` twin, which is no test | A use that is wrong each time | A value that is wrong |
| A story of `check/stories.toml` in the window, by `check/play.py` | What a person sees and presses | Why it is so |
| A story of the way `real`, by `check/play.py` | The real program at its door, with a script as its model: the log, jobs, kills | What a person sees |
| A scene in the `check.py` of a kit or in `check/engine.py` | What an agent reads, asks and waits for at each event | A real shell, a real provider, the window |
| The `try.py` of a kit | A script or a program of the kit against the real tool | How furb asks for it |
| A unit test in the crate | A pure rule on thousands of orders, or a failure at each place, which nobody can bring about from outside | Processes, the disk, Python |
| One long life of one agent with kills, `check/year.py` | What only grows: memory, log, start, the longest wait | A loss of power |
| Random kills, `check/wall.py --kills`, beside these | A moment that nobody thought of | A window of a millisecond, a loss of power |

- **When the test from outside is slow**, that is no reason for a unit test. Give it only what its intention needs, as part 5 says, since everyone waits for the wall.
- One intention is one test. What two of them pass on their way is proved by both, and needs none of its own.
- A program that raises breaks no law of the random walks: 200 walks held while each verb of a new kit raised. So give each verb a scene that asserts what it changed.
- A kit that holds in the simulated world can still have a call that the daemon does not answer. Play each new kind of call once on the real program.

## 3. Which command answers your question?
| You ask | Run |
| --- | --- |
| May this be committed? | Once the checks of your part hold: `check/wall.py OWNER`, the `check.py` of a kit as `kits/README.md` says, `python3 -B check/door.py cargo test -p furb-log` for Rust, `check/play.py PART.STORY` for one story. The hook of a commit judges the bounds alone, and `.github/workflows/prove.yml` plays the whole once it is pushed |
| What does the tree break as it stands? | `check/wall.py OWNER`, with the open edits of the others too. `--red` plays only what was red in the last one. All of it plays at GitHub, and `check/reds.py COMMIT` waits for that |
| Does this one hold? | `check/play.py PART.STORY`, several side by side. It plays `target/debug/furb` as it was built last: build first, and play nothing when the build fails |
| Does it hold with my files on main, whatever others have open? | `trial.py <path>.. -- <command>`, and `--and <command>` plays one more beside it. Without a word before `--` it takes all that is open. With Rust among these files: `--build` |
| Does my case fail without my repair? | `trial.py <path>.. --without <file> -- <command>`, with `--build` when the repair is in Rust |
| Does a check see this fault? | `trial.py <path>.. --plant <file> <old> <new> -- <command>` |
| What in this function does no check see? | `mutants.py <file> <function>... -- <command>` |
| Is this red mine or main's? | `trial.py HEAD -- <command>`. One play of each decides nothing: `standing` broke with a change and held without it, and the next pair said the opposite, so play each three times before you name a cause |
| Since when does this walk break? | `git clone -q . $TMPDIR/b && cd $TMPDIR/b && git bisect start HEAD <one that held> && git bisect run uv run -q --no-project -p 3.14 --with python-minifier==3.4.0 python -B check/engine.py` |
| What happens in this walk? | `walk(seed)` in `check/engine.py` plays one by its number, and `w.log` holds each event with its calls: print it there |
| What does the real program do when ...? | `check/look.py 'open' 'send Hello' look`: the steps of `check/play.py` on the real program, with no story. `'png /tmp/a.png'` keeps an image, and `past` prints what the model read |
| What did this session do, and what does it wait for? | `furb log NAME` |
| Does my change hold on the logs of a living session? | Copy `heap` first and then `log`, by `backup()` of sqlite3, into the folder of that session below `sessions/` of a `FURB_HOME` of its own. Start its daemon by `sandbox-exec` with no network, no signal and no write outside: else the open commands of these agents run a second time |

`trial.py` and `mutants.py` stand in `.agents/skills/testing/`, and each says its words when you call it with none. They work on a copy, so nobody who shares your tree is disturbed, and the copy goes with its command.
Let `check/wall.py` build, or join a build to its checks by `&&`: with `;` eight scenarios held on the program from before the change.

## 4. See it fail, for the right reason
- **Without the repair it fails.** Else it proves nothing of the repair, however right both look.
- **It fails by its own law.** A crash, or another law that breaks, proves nothing on this one: a planted fault names the law that must see it. Wait for any of the events that can come, and judge which came: a case that waited for the request at the right address never said that the wrong one had got the key.
- **The good case comes first.** A broken setup refuses each bad case too, so a check of a judge ends when the good one is refused. Play the act of the case once with nothing broken too.
- **What is judged is there first.** A check that nothing wrong shows also passes on an empty screen, an empty log and a refusal by another guard than the one that is meant.
- **A refusal quotes the command.** A law that seeks `moved` in what came of `git mv a b && echo moved` holds when the command failed too: say that no fault stands there, or make the word as it runs.
- **The guard of an act that harms is tried apart from that act.** Call the judgment alone, or give the act a stand-in, with each way to write the bad case, such as `.` for the folder. A guard that was tried by the true call let `.` through, and did to everybody what it was made to stop.
- **A retry eats a fault that is planted once.** Fail each request of the step, and cut the work in its middle.
- **A race says that it came.** End with a law such as "a stop stood in the log and no mark in the folder at the kill", whose fault reads "this proves nothing". A random run counts what each kind of fault met, and fails when it never met one, at the size that the check really runs.
- **A planted fault is judged by the first thing that it does**, never by the end of something slow.
- **Each planted fault has a scene.** The random walks change with each new kit, program or event, so a fault that they alone see is missed one day.
- **Play a new case, and a new planted fault of a race, eight times at once**, with `&` and `wait`, which costs as much as two: one that held in its first run broke in 10 of the next 16. Let a stand-in hold what several look at for longer than their round, so that two always meet. Give a file whose time matters one long ago, by `os.utime`, with what lies beside it, such as the `-wal` of an SQLite.
- `CARGO_BUILD_WARNINGS=warn` lets a fault that also warns reach the test.
- The faults that an author plants show what his check sees, never what it misses. `mutants.py` makes each single edit. For each one that survives, add the law that it lacks, or take the code away when no rule asks for it.

## 5. Keep it quick, and quiet on a busy machine
- Your shell is no measure of the machine of a person: one here allows 1,048,576 open files, and a program that he starts from his desktop 256, so nobody saw that a session ended at its 36th agent. Set such a bound for the child alone, as `crowds` of `old:xtask/check/breaks.py`.
- The bound of a wait is one that a busy machine never meets, such as 60 s for a session that begins. One close to the usual time breaks under load and says nothing of furb. A rest that has to outlast a time of the product, such as the 0.4 s after which a key counts as held, is clearly longer than that and shorter than the next one: two that were as long showed their planted fault on a busy machine and hid it at GitHub, where nothing was slow.
- To prove that something does not wait for a limit, set that limit to a minute in the check, and never count tenths of a second.
- Time is a value that the test gives, as `Sandbox::step` takes it. `compio` has no paused clock, so what waits for a process runs on the real one, in `Runtime::new().unwrap().block_on(...)`.
- A call that never ended has no exit code. Name the code that you expect: `if code` takes the `None` of a timeout for a good end.
- Each test has a folder, a server and a port of its own, and ends its processes and theirs: start it with `start_new_session=True` and send SIGKILL to the group until `ProcessLookupError`, as `kill` in `old:kits/rex/try.py` does. Wait for each, then remove its folder. Cases and planted faults of a `try.py` run at once.
- A planted fault plays only the part whose law it breaks, and ends at that law. A repository that a check makes holds only the files that the program under it reads, as `small` in `old:xtask/check/placed.py`.
- What a test starts has a limit of its own, such as 30 s, since a planted fault can let it go on. What it leaves at work gets no pipe of the test, `stdout` and `stderr` to `DEVNULL`: who reads the output of its parent waits for its end too.
- Play your own planted faults of `check/engine.py` before a commit: `uv run -q --no-project -p 3.14 python -B .agents/skills/kits-scenes/one.py <words of its law>`.

## 6. When it is red
A test that fails sometimes is a defect. Look for the race in the product first, then in the test.
1. **Is it yours?** `trial.py HEAD -- <command>`. Each new kit moves all walks: a kit with your name and no code shows at once whether yours is the cause. Look at `git log` first: twice in an hour the repair stood there already. To find the commit that broke it, play the one case on a copy of each build, by `FURB_PLAYED`: the last that holds and the first that fails name the commit. When only texts changed, a `git clone --shared` at each commit as `STILL` with the program of now does it, five side by side in three minutes. Then print the page of both beside each other: it named the cause at once, where three diffs that were read first had not. A share that is `too slow` can hold a red case: seek `FAULT` in its whole output, and play those names alone first. Red for one and green for another on the same commit is the folder: a law that seeks a common word in a whole past finds it in the path of who plays it, and a play that reads `check/` below `FURB_ROOT`, or takes `target/debug/furb` in place of `FURB_PLAYED`, finds nothing beside an installed furb.
2. In a tree that others write in, a case reads their open changes too, and a merge with conflict marks stops each session that starts. `trial.py <your paths> -- <command>` plays it without them.
3. **Make it small.** Take events out one at a time while the same law still breaks. Then read what is left.
4. A walk that held again is no repair, since any change draws another walk for the same number. The proof is a scene with that order in it. For two processes that race, let a copy of the check, before the repair and after it, delay for some seconds only the one step that you suspect, and only the time that counts: the copy before must fail with the very words of the red run. A delay at each start moved both sides alike and showed nothing, and 25 runs that held prove nothing for a fault seen once. A failure that comes once in many runs is not cleared by runs that hold either: put a sleep at the place that you suspect, in the code without your change.
5. After a change of the engine, the kernel or a kit, play new walks once: `check/engine.py 3000`. It plays the seeds from 0 on, so the wall plays the same ones each time.
6. **Before you raise the bound of a wait**, read what ran when it ended. A command that stood for eight seconds there is a stall to explain, and a longer bound hides it.
7. **Before you change what a check expects**, name the rule that says that the new behavior is right. In doubt the change broke it.
8. **Before you shorten code that a repair put there**, find its case (`git log -S'<the line>'`, `git grep '<word>' check/laws.toml`) and see it fail on the old fault.

## A unit test: what nobody can bring about from outside, on every order, with values from the rule
`sent.rs` in `crates/furb-client` is the model: it opens the file again in place of a restart, gives the time as a value, and each expected value is a literal from the rule. Bad: `sent.keys.len() == 1`, since the map can go while the rule stays, and `one["key"] == key`, which computes the answer as the code does.

- For a pure core, enumerate in place of examples: each order of calls up to a bound, with the store failing at each place, then a new process on what the store holds. Its law: at most once, nothing told is lost, the same state after a replay. Take the largest bound that runs in under a second.
- Compare whole values with `assert_eq!`.
- Fake only what is outside, such as a model, the network or a disk that fails, with the order and the errors of the real one.

## A `compile_fail` twin: when a refusal must stay
`Sandbox::memory` lends out of the memory of the agent, and a twin holds that nobody keeps it over the next step. None stands here yet. Always beside a twin that compiles, which differs in one place: stable Rust does not check why it failed, so alone it also holds after a typing error. `cargo test --doc` runs them, and nextest does not.

## A `try.py`: the script as furb runs it
furb runs a command with `bash -o pipefail -c`. A try that ran its script with `sh -c` held, and in furb the `grep` that found nothing ended it.
- Take each form from the file that writes it, as `old:kits/acp/try.py` takes the words of an ask from `crates/furb-agent/text/engine.py`.
- A program of a kit runs on the `python3` of the person, which is 3.9 on macOS. Play it with `/usr/bin/python3` too: that one refused a page that had moved for good.
- A sign that several things can cause counts only while the one thing that the case names runs. Hold that one until the case makes a file, as `works` in `old:kits/voice/try.py` does.
- To show what a program does when the other side is gone: `SIGSTOP`, send, close, `SIGCONT`, as `cut` there.

## A case on the real program
A fault that a session met becomes a story of the way `real`, as `check/AGENTS.md` says.
`slow` in `old:xtask/check/breaks.py` is the model: a slow disk under the save of an agent stops no command of its session. It makes the slowness by a named pipe in place of the file and does not wait for it, it acts through the door, and at the end it shows that the save did stand there. Bad: fill the disk with writes, sleep for three seconds, and assert that the command took less than one.

A script that installs, plays or deletes works in `$HOME`, takes nothing away and ends at once when `$DOOR` is not set, as `release/follows.sh`: `check/door.py` gives it that folder and deletes it. `at=$(cd "$(mktemp -d /tmp/x.XXXXXX)" && pwd)` stays in the tree when `mktemp` is refused, as it is behind the door in `/tmp`, and `rm -rf "$at"` at its end then took `target/`, which the door leaves open.
- When you change a limit, begin work under the old one that stands past the new one already, change it, kill and go on: a check that begins fresh under the new one never meets that.
- A stop can fail, since the system refuses the signal or the command left its group. Play that too: the log says no end while the command lives, and the person reads why.
- Ask for what a person sees, a word, a color or a place, and never for the tree that draws it. No law sees that it is ugly: `window-judge`.
- Say the fault in the first line, as it stood. A case that breaks prints the last rows of its log.
- A random kill seldom meets a short window. Name each place between a store and its effect, and stop the process there: `stops` kills once the stop stands in the log, and counts how often the mark was still missing.
- To hold a program at a read, make the file a named pipe with a second hard link. An open of the link with `O_NONBLOCK` holds once the reader waits, and what you write there is what it reads.
- To keep an agent busy while an event waits behind it, send it several commands as `/run sum(i * i for i in range(4_000_000))`. One loop of three times that runs out of the fuel of a step, which is then undone.
- To keep agents at work through a whole measure, let each reply say new words, as sixteen letters by chance. The same words with other numbers are no progress to furb: after six such replies the agent asks what now and works no more, which looked like a slow machine and was none.

## A run of kills
`kills 9` in a play, and `check/wall.py --kills` in each, end the daemon at random moments, and the next link starts it again. At the end each line of the work stands once.
- The moments come by chance alone. `old:xtask/check/kills.py <kills> <seed>` printed the line that plays the same ones again, which is worth more: keep the log of a play that broke.
- Few run before a commit, many in the background after it, also between two builds.
- A kill leaves what the kernel still holds, so it proves nothing on a loss of power. Name that gap, or drop the writes that were not synced.

## Sources
Facts in our own words, from the skills on tests of distributed systems of shenli and theimpostor (MIT) and of antithesishq (Apache-2.0). A copy of their text must keep their notice.
