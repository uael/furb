---
name: measure
description: Use before you measure, compare or speed up anything, before you build what must hold at a large size, and before you say that something is fast, small, cheap or unused.
---
# Measure

A name behind `old:` is a file of the furb before this one, kept for its worked example: `git show 852188e4a:PATH` prints it.
A number counts when it could have come out otherwise, when a person feels it, and when it leads to a decision. Take the steps in this order: most stop at the first two.

## 1. Multiply before you build
How many times, times how much: of the disk, the network, the memory, the processor and the tokens. The large gains are in the design, and no profile finds them later.
Take the largest real case and ten times that, not the case on your desk. A session here has had hundreds of agents, ten thousand commands and a gigabyte of results.

> Each agent reads a text of 1,000 tokens at its start. It stands in the cache for each later reply, at about a tenth of the price. An agent with 100 replies pays 11,000 tokens for it. If it saves one wrong reply of 20,000, it stays.

- **A key shows within the time that `window-feel` gives to what follows the hand.** One synced write took 24 ms on a busy machine. So nothing that syncs stands between a key and its frame, however fast it is on yours.
- **See the dear path taken before you make it cheap.** The first start of a copied program took 0.5 to 0.9 s, each session makes such a copy, and a link would take 0.02 s. But nobody ever starts that copy, as one look at the processes that run showed: the gain was zero.
- **What each act costs, times the acts.** 1 ms for each entry is nothing at 100, and at 50,000 entries it is the start that a person waits for.

## 2. Choose the number that a person feels
| He feels | Command |
| --- | --- |
| The start, a key, the memory and the disk while furb rests | `check/wall.py light never-lags`, as stories with a bound. `old:xtask/check/better.py --feel` gave the numbers themselves, and `--feel PROGRAM READY` those of another program in the same terminal |
| What one thread of a living program does with its time, and who asks for it | `python3 .agents/skills/measure/loop.py <pid> 20`. A wait for the disk counts too: 12% of the loop of a session was one `fstat`, asked again at each round |
| Which single calls held that thread, for how long and who asked | `python3 .agents/skills/measure/stands.py <pid> 30`, when somebody waits now and then and each share is small |
| How long the largest session takes to open | `check/year.py --disk 14` |
| Whether the work goes better than yesterday: the wait for a wish, what a person came back to, repairs, the time in which only a command ran, the areas with no room left, tokens of a commit, and the whole with each kit beside it | `uv run -q .agents/skills/measure/day.py` counts once and says only what got worse, `--show` each day |
| What a real task costs and how long it takes, against other harnesses | `../furb-bench/bench.py`, below |

| What guards it, since a count does not change with the load | Command |
| --- | --- |
| Tokens before the first turn, and lines of Rust | `uv run -q check/bounds.py` |

Then say before you measure what you will do with each result. When both lead to the same act, do not measure.

> Bad: "This kit makes each step 40 % slower", so it is written again.
> Good: it adds 40 µs to a step, and a step comes with a reply of seconds. A thousand of them are 40 ms. Change nothing.

A share alone says nothing. Give the seconds, and how often they come.

**End a wait at a sign that only this state shows, and look once at what the probe saw.** One waited until the word `loading` was gone from the screen and never ended, since the messages on that page held the word too. Four plays before it gave 3 to 7 s, and each had read the same 13,473 bytes for two different sessions: they had timed the empty first page, while the real one took over 40 s.
**A program that counts says when it could not count.** One gave an empty text once git had met its time limit, and each number built on it was a zero: `0 of 1224 commits repaired`, where 358 had been. Let the limit rise to who prints, and take one run with it met.

## 3. Compare two builds on a busy machine
The machine is never yours alone. At a load of 86 the same work took nine times as long by the clock.

`python3 .agents/skills/measure/pair.py '<command>' '<other>' '<slower>'` does what follows for two commands.
- **By the command that judges.** A shorter copy of a scene that started furb from another folder missed a helper of 42 MB, since the scene knows its processes by their folder: 59 MB were told for 109. Cut a copy in its waits alone, and hold it against the whole one once.
- **In turn, in pairs.** First the one, then the other, then the other way round. Ten of the one and then ten of the other measure who else worked.
- **When this machine is full, two commits on one machine of GitHub.** A command that does `git worktree add -q --detach /tmp/a <commit>` for both and plays them in turn, six times, took 100 s and told 6.2 from 6.3 ms, where one play of each on machines of their own had told 6.0 to 9.0 of the same commit, and 15 over one day 5.3 to 21.9: a bound in time there is red by the machine that it got. So a check divides its cost by that of one fixed work in the same moment, as `slower()` of `check/smooth.py`: 9 machines told 37 to 45 ms for one menu so, and its bound stands midway to the planted fault. Take Linux: macOS there counts no instructions, and `smooth` ends with `a cost of nothing was not measured`. A check that had held 4 of 4 without a change and failed 4 of 4 with it was so the load: played in turn here, it failed without the change too. Instructions on a Mac under a load of 150 are no steadier: one program told 4.8 to 9.9 ms for the same turn of the wheel. To know which part costs more, run `sample PID 8 1 -file F` on both programs while the wheel goes with no pause, and compare the shares: the widgets had 1,900 of 3,000 and our Rust 100 in both, so new Rust was not what turned `smooth` red.
- **On the same input, and to the same result.** For a change of a kit, the same events with it and without it. Compare first what both gave: an older `furb sessions` could not read the new file of 8 of 14 sessions, left them out, and so looked six times as fast.
- **Give the median, the spread, the count and the load.** A difference inside the spread is none.
- **One word, one count, and the same time to ripen for each.** "Repairs" was told as 34 % of landings, as 2 of 20 and as one in four on the same day: a title that begins with fix, a fix at the same path, and a line that a fix took away within 6 hours. Say which one beside the number, and compare only what had its whole 6 hours: a later stretch looks better since its faults are not found yet.
- **What a number holds, before you tell it.** The cost of a commit was told as half as much again, and without the other projects of this furb it was 29 %. Divide what one project spent by what that project committed.
- **Count for one piece of the work, and not for a stretch of time.** Processes in 40 s rose from 606 to 1,167 right after a repair, since the load had halved and the agents did more, and its bound acted only on a slow machine. Counted for one look, 25 programs against 9 said it at once. Then split the whole by who started each: of 881 such processes 33 were of the agents, and nearly all others of the first looks in sessions that checks opened, which the repair had not touched.
- **Have a control.** A version known to be slower must read slower. When it does not, throw the numbers away, as one try here did for its largest size and kept the rest.
- **Processor time for the work, the clock for the wait.** Processor time grew: it computes more. Only the clock grew: it waits, for the disk, a lock, a process or the machine. Which of them, the two numbers do not say: time each step, and when one that only computes is as slow as the others, it waits for a core. A check with 9 s of processor in 188 s was held for one that reads the disk, and three repairs of its queries gave nothing, while one pattern over long lines took most of both. A person feels the clock, and you compare builds by the processor. On a busy Mac both move, and the instructions that a process ran do not: `ri_instructions` of `proc_pid_rusage(pid, RUSAGE_INFO_V4)`, also for a process that is not your child. For a whole window they stayed within 2 % at a load of 20, while its clock went from 2.9 to 4.1 s. So a bound in a check counts them. `ri_runnable_time` there, less its processor time, is how long all its threads together waited for a core.
- **What a person waits for is timed where he waits.** The same program took 12 to 22 s as a command of an agent and 8 to 10 s in a pane beside his window, which `pane()` opens. At a load of 200 to 300 each 0.1 s of processor took some seconds by the clock there, also with all files in memory, so fewer rows to walk through gave more than caches, `mmap` or a longer bound.
- **A probe beside the load is the first to lose.** A recorder of the screen lost most frames of both programs, and 85 minutes of waiting for a quiet machine brought no better film: its queue had no priority, and it said that it had begun before its first frame came. So count what the probe itself got, on what you compare with too, and begin at its first sample. One inside the program keeps its times in memory: each open and write of a file of its own took 40 to 300 ms at a load of 190, so every part of the loop that it timed seemed to stand.
- **A cache in Python can cost what it saves.** A check that kept the parsed trees of 191 files took as long as before, since each look for garbage walked through all of them: 3.5 s of processor, and 1.2 with `gc.disable()`, for a program that ends soon.
- **The disk by its blocks, and one build for the whole measure.** On APFS `du`, `st_blocks` and the sum of the sizes count a clone in full, so a copy that takes nothing looked like 19 MB for each session. `size()` in `old:xtask/check/better.py` asks for the place of each part (`F_LOG2PHYS_EXT`) and counts each block once. Name the folder behind `target/ready`, by `readlink`: a landing moved the link within a measure, and the texts of the newer build made a second first memory of 22 MB that belonged to neither.
- **All the work of a span, divided by its acts**, where one process watches another. What you see of a frame or a key comes later than its work, so a cost taken act by act falls on the act beside it: the same window read 1 and 87 for a frame at rest, and 117 to 120 for a second.
- **A count before seconds**, whenever one exists: allocations, bytes, rows read, processes begun, requests. It says the same on each machine, and it can stand in a test.
- **A count that changes from run to run has no fixed end.** A round that waited for "any entry" gave 21 or 24 allocations. Wait for the one entry that ends the act.
- **The build that ships.** A debug build of Rust tells nothing. `check/engine.py` runs the engine in the Python of your machine and not in the sandbox: the same loop took 36 ms there and 82 ms in it. So it tells which of two texts is slower, and never how long a person waits.

## 4. Find where the time went
Do not read code for it. Cut the time at borders that something already wrote down, and look where it is.
1. **The log.** `furb log NAME` tells its rows, and `old:xtask/check/log.py` gave each the seconds since the row before.
2. **The files of a job.** Each command has a folder `jobs/<name>`, and its files are born one after the other: `job.json` when the daemon asked for it, `supervisor`, `claim` and `alive` while its keeper starts, `end` when it is over. Their births tell whether the wait was before the command, in it, or after it:

   ```sh
   stat -f '%FB %N' <jobs>/<name>/* | sort      # macOS
   stat -c '%.W %n' <jobs>/<name>/* | sort      # Linux
   ```
3. **The threads.** On macOS `sample <pid> 2` says where each one stands. Take it several times while it is slow: what stands there each time is the cause, and what stands there once is chance. Take `xctrace` for no process that somebody uses: to attach held a session of a person for 17 and 5 s, and `--toc` of its recording prints the environment, with each token in it. A small probe of two threads is written in C: in Python each waits up to 5 ms for the lock of the interpreter, so a write of 0.005 ms seemed to take 5.
4. **The parts add up to the whole.** When they do not, the part that you did not measure is the one that you look for.

Before you say that a lock or who waits slows the work, look twice, a minute apart, and at what uses the cores. Of three that stood idle at one look, two worked a minute later, and one check kept all 14 cores busy.
Take the speed of ordinary code first: a simpler path, fewer copies, a better algorithm. That is nearly all of it, and everyone who reads the code pays for the rest.
Work on speed begins with two numbers: the one of now for what people wait on, and the lower one that must come. A bound that only keeps it from getting slower is no such work.
Then change one cause, and measure again as before. Take the change out when the number stays: it is code with no reason.
When the processor is busy in the system and no program shows it, something starts processes: `python3 .agents/skills/measure/starts.py` names who, on macOS. Then time one run of what it names: a subshell bears the command of its parent, so the copies of the files that stood first there, 832 in 40 s, took 0.05 s of processor each. Multiply before you repair: 100 new ones a second were 1.5 of 14 cores, at 4 ms for `bash`, 17 for `git`, 21 for `python3` and 96 for `ps`, while the programs that lived on had ten. What a scene starts is counted whole at GitHub, by `strace -f -qq -e trace=execve` and `/proc/stat` before and after: 53 programs and 10 s of processor, nearly all of it in furb and in the reader of the screen.
When all is slow and nobody knows why, `python3 .agents/skills/measure/cores.py` says who has the processor: each window, each agent, and all that holds a place. Look there before you give out more places or make one check faster: the checks for which 32 commands waited half an hour had 1.2 of 14 cores. `disk.py` beside it says who has the disk: two daemons that read their logs anew at each step took 440 of 572 MB a second there, and each step of a landing took ten times as long. It sees only programs of yours that still live, and none of root. When the disk fills, `blocks.py` there says which folders hold it, and with `--since 60` which ones grew: ask it first, since a furb that writes into a cloned session grows in no `du`, and seven looks with `du` in 40 minutes found nothing. Then `sample PID 3` names the functions that wait, and not the one that reads the most: many small reads held 2.7 threads for 50 MB a second, while one thread that read a memory of 450 MB whole at each wake took 250. So divide the bytes by what one call reads.

When free space falls and no walk of the files finds what grows, look first at what the walk left out: a folder that met its bound of time held a cache of 37 GB, and it stood in the list of the unfinished. Then stop the suspects for three minutes, by `pause()` for the agents, and write down `df` each 20 s before, in and after it. That took ten minutes and named the writer, after three hours of walks, disk images and lists of open files. 
When the work of all is slow, begin with `await where_time_goes()` of the skill `improve-work`: in half a minute it says for which commands the agents waited with nothing else to do. A list of slow commands, the load and the disk had named three other causes before it named the largest, a line in which one large job held 13 others.
For memory, on macOS `footprint <pid>` and never RSS, which misses the compressed pages (it can stand still for minutes: `proc_pid_rusage`, as in `check/year.py`, gives the same number at once): take the peak of the process and its growth over many repeats. It also holds buffers that the program freed and that macOS takes back only when memory is short: the same work read 147, 203 and 248 MB. So judge a repair by the rows of `vmmap -summary <pid>`, where these stand as `MALLOC_LARGE (empty)`. For allocations, the skill `rust-memory` says how to take one away. When a merge raises a count, find its new line before you move the bound.

## 5. Tokens and the cache are a cost
| To know | Command, whose head says how it begins. `--plant` proves each with no model that costs |
| --- | --- |
| What the replies of a day cost by kind, how much came from the cache, and what was paid again and why | `check/tokens.py [HOURS] [FURB_HOME]..`, or for each reply of one session with its folder alone |
| Whether a changed text makes a model do better, or chance did | `check/better.py OTHER [STORY]..` plays the open tree and another commit in turns, and by the story `gets-better.aware` whether it understands the engine. Each run costs money |

- What a reply costs: what is new, what is written into the cache, what comes out, and a tenth or so of what comes from the cache. Give the four apart. The sum of all hides which one moved.
- The cache holds what stands before the first byte that changed. A time, a count or an order that changes near the front makes all behind it new, at each reply.
- Judge the cache by how much of the request before it a request reads again, and not by its share of its own input: with all of the past cached, 2,000 new tokens are 95% only from 40,000 on.
- What a model read stands in its requests, and not in `furb log NAME`: that shows each call of the log whole, such as a write of 230,000 letters of which the model got a line. Counted there, the largest part of a context was one that no model had read, and a person was told so. Count the last request, or leave out the parts that are named after a call, such as `write12`.
- Fewer tokens in one reply is no gain when it takes one reply more. Count to the end of the task.
- A rate that was measured over a mix is not that of a part. Characters in a token were 2.2 over all that agents read here, and 3.1 in their prose alone: with the one for both, a start of 64,000 tokens was told as 85,610. Before a number of yours decides, hold it against one real total that it did not come from.
- A text that is shorter and teaches less costs a wrong turn. Take away what changes no decision, and keep each fact that does.

### Where agents use furb badly
Begin with their short programs in the log of a real session, above all several in a row for one task: most often they are one longer program that nobody wrote. Let counts choose what you read, and judge from the programs with what they printed. It ends in a change of a text or of a verb.

### The bench against other harnesses
It is a repository of its own, `../furb-bench`, whose `AGENTS.md` says how a round is played and its room closed.
- A program that is kept shows its gain on the second task. So measure pairs of tasks in one session that share code too, beside those that begin fresh.
- Take tasks that are large enough to need a plan: many files, several rounds, a check that fails at first. A small one shows only the price of the start.
- When furb solves less than another harness on the same model, or a round solves nearly nothing, stop it and find the cause before you pay for more. Look at each task that failed, and first at what the model got back, such as its thinking, or a turn that was cut: a model is to blame only once the harness is not. Repair each cause with no longer standing text, and play those tasks again.
- Compare only on the same tasks, with several runs of each. One task alone moved by three times between two runs.
- A judge counts only when `prepare` says that it holds: the known solution passes, and no change fails. Judge by the hidden tests that failed before the work: a share of all tests stood at 0.97 for a run that passed 14 of the 24 that counted.
- **How many tasks.** Costs show soon and solved tasks late. To see a gap of 1.5 to 2 times in tokens, 30 tasks played once find it in 70 % of the draws and ten tasks played three times in 52 %. A gap of 10 points in solved tasks shows only half the time with 30 to 63 tasks ([HarnessTax](https://arxiv.org/abs/2612.05657v1), section 3). So say "solves no fewer by more than N", with N named before.
- Compare tokens by the mean over the tasks of the log of their ratio, and never by the sums: those named the wrong harness in a quarter of the draws of ten tasks. Count what a task that was solved cost with the failed runs in it, and name what a provider did not tell: a missing number is no zero. Price each write to the cache by its kind, since one kept for an hour costs more than one kept for five minutes.
- With few runs of your own, hold yours against a published count of many tries on the same tasks, model and effort, before you compare two harnesses: `../furb-bench/board.json` has 75 tries of each task of `flash`.
- What others published counts beside furb only when a harness of their board, played here on the same tasks, gets what the board says. The [Harness Leaderboard](https://huggingface.co/spaces/harness-hub/harness-leaderboard) holds the settings of each in its page of harness settings.
- The login of Claude goes only through the program of Claude, so furb, Claude Code and Pi are compared on `sonnet`, and all but Claude Code and Bionic on `luna-xhigh`, a model of a subscription of ChatGPT whose login the meter holds. On `luna`, the same at medium effort, nearly nobody solves a task.
- The count that furb shows leaves out what a stopped reply wrote. The bench estimates it.

## 6. Keep it
Guard the number with a count in a test, bounded from both sides: under a loose bound the next needless copy passes. `rust-memory` brings the counter.
Bad: `assert!(took < Duration::from_millis(5))`. It fails when somebody builds beside it, and then someone writes 50.
What no count can hold gets a case that makes the slowness itself, as `slow` in `old:xtask/check/breaks.py` does with a pipe in the place of a file.

## One measure, from the question to the change
**The question.** Some commands of a session began seconds after they were asked for. Why?
**The first answer was wrong.** The daemon saves the memory of an agent now and then. The search for the pages that changed had been measured, 8 ms, so "a save is cheap" stood in the design, and everybody looked for the time elsewhere: the start of a process, the shell, the load.
**What was wrong in it.** 8 ms was one part of the act. Nobody had measured the write behind it, and nobody had said so.
**Where the time was.** The births of the files of the slow jobs lay before the start of their keeper, so the daemon had not asked yet. Seven samples of it while it was slow: in five of them its one thread stood in that write. It wrote 6 to 9 MB, and on a busy disk that took up to 4.4 s. In that time it heard nobody.
**The multiplication that nobody had done.** 8 MB at each save, on a disk that others fill, on the thread that serves each agent.
**The change.** Not a faster write but another place for it: a thread of its own, while the daemon goes on.
**What holds it.** Not a time. `slow` puts a pipe that nobody reads in the place of the file, and a command must end while the save waits.

What to take from it: measure the whole act from outside first and then its parts, say which part you did not measure, and look at a slow thing while it is slow.

## Is it unused?
An empty search does not prove it. Start from each entry point and from records of real use, and say what neither covers. A kit reaches a name of the engine by its text, and a person types a command that no code calls.
