# furb-machine: what runs outside, and a machine that fails

How to write its Rust stands in the skill `rust-io`.

## What runs outside

A command, a reply of a model and a program of a kit are jobs. A job is a folder, and a supervisor runs it: a process of its own that no end of the daemon cuts. It holds the lock of the folder, counts the limits, hears a stop, and puts the end into place whole. When it is killed, the daemon starts another one, which takes over what runs and starts nothing again. The command writes its own id into `claim` between its fork and its exec (92), so no moment lies between its beginning and the word of it.

- **Whether a command lives**: by its number in `claim` with its birth (92). A lock that it inherits (0) it can close, and the number alone (50) can be a stranger's.
- **A stop** is an entry of the log before it is done, and the mark in the folder is its trace, heard at most 250 ms later (88). A signal (60) can reach the number of one that is gone. The call stays open until the job ended. A job with no folder yet never starts, and a start of the daemon writes the mark that a kill kept back. A stopped ask to another agent stays open until the step in which that one hears so.
- **What is born while a command ends**: its group gets KILL up to ten times (90), since on macOS a process that is born at that moment gets none (0 for one KILL). One of another user, as behind `sudo`, is told as left. What left the group and holds too much memory is halted first, until 20 looks in a row, 0.4 s, find nobody new (92): a STOP waits while its process is in `fork`. To seek each child by the parent that bore it (40) took 45 lines and missed some.
- **Memory**: half of the machine for one command and 60 % for all commands of a person together, a third of each while the system is short of it, then KILL (88). It counts all that the command started, by the footprint on macOS and the share of `smaps_rollup` on Linux (88; the resident size 40), once a second and up to fifty times near a bound (90): one program takes 11 GB in a second, and four together 15. What did not run since the last look began nothing and holds what it held, so a command that waits is asked for that alone, and the machine each time it waited twice as long (90; every 10 s 70, the machine at each look 20: a hundred that waited took two cores). For all together each supervisor writes what its command holds into one file below `~/.cache` and judges by what stands there, and the heaviest go until the rest has room (90; one guard for all 60: nobody watches while it is gone; the daemon 0: it begins anew). What holds much gets KILL before all else is halted, which takes half a second. Short is also half of the segments of the compressor of macOS (90; its level of pressure alone 40): it stops with a panic once they are used up, and says no pressure before. A limit by `taskpolicy -m` held nothing with no root. The most that a command held goes into the claim, so an agent reads it after the machine went down (88).
- **What a command leaves running**, as a server behind `&`, stays under the same bounds of memory and output by a second supervisor with no lock (86). The first one can not stay (0): whoever waits for the end waits for its process and its lock. To end what is left (30): a server is begun so on purpose. Each process bears `FURB_JOB` with the folder of its job from its beginning, so one that left its group and its parent is found too (88; by parent and group alone 50: a server that detaches itself was lost). macOS shows the variables of its own programs to nobody, and `/usr/bin/python3` is one until it begins the Python of Xcode: so who shows none is no stranger yet and is asked again, and right after the end one of the last second counts as left when it stands in the coalition of furb (90; each one with no parent 40: launchd begins some of its own each second).
- **Past its time** it gives what it wrote with the code 124 and a last line that names the limit (88; an error 45, since the program that set the limit foresaw it). What a stop, its memory, the disk or a lost supervisor ended is an error, also with `ok=None` (85; a code 55, since nobody reads why).
- **Its output** is one text of both streams (86; a field `err` 50: each agent pays for it at each reply, and the order of the lines is lost). Over 1 MB the program gets the two ends, and the agent reads in its next turn where all of it stands (88).
- **Input** goes by a pipe of the shell, `mkfifo "$TMPDIR/in"; tool <> "$TMPDIR/in"` (84; a verb 52). What wants a terminal runs in a pane.
- `pipefail` is on, and an end by SIGPIPE is no failure (86). `-e` is off (52): a `grep` that finds nothing would end the rest.
- Each agent has the folder `tmp` beside its log as `TMPDIR` (90; one for the session 55), which goes with it. `read()`, `write()`, `files()` and `me.cwd` take a path that begins with `$TMPDIR/` (88). A program that answers for a model keeps the folder of the machine (80).

## A write that something meets halfway

No text of someone else is ever removed: it goes back to its place, or gets the name `<name>.aside<n>` and is told.

- After a kill the name alone tells what lies beside a file (90; digests 0: a part was put over the whole file). `.<name>.<mark>.part` is ours and perhaps not whole, `.<name>.<mark>.new` is whole: ours, or the text whose place it took. `mark` names one write of this machine and is made only where nothing stands (88).
- After a kill the note of a write says how far it came (92): both digests from before the two texts change places, and nothing once its own stands. What stands in the file says nothing (0): all sessions begin again at once, and others write on before this write is heard of. One that judged by the text put the old one back over theirs. No test with states that somebody thought of met it, and four sessions that wrote on through 15 kills did in half of the runs: so prove a recovery by several that go on, as the story `never-lost.both` does.
- Whether a write was stopped is asked once, by the file `.stop` beside its note, under the lock and right before the text takes its place (88; before the write is sent off 0).
- A file that several furbs share, as below `~/.cache`, has the version of its form in its name (90). Else an older and a newer furb set the file of the other aside at each start, and of two at one moment one found nothing and was left (0).
- No look from outside meets a half written text on macOS, so a test that waits for one runs for ever: judge a fixed number of writes by what stands beside the file.

## What a session owes a machine that fails

- **The texts with which an agent began** stand in its log, and a snapshot is only a cache that is made again (92; 30).
- **A disk that is nearly full**: under 1 GiB people are told, and again only after it had twice that. Under 64 MiB nothing new begins, and all goes on by itself once there is room (`room` in `crates/furb-daemon/src/site.rs`; 88; to end the daemon 35). A supervisor waits for room to write the end of its command (85).
- **A command that fills it** ends past 1 GiB, or past 16 MiB with under 128 MiB left (86; no look at the disk 55).
- **Folders of ended jobs** go once the log holds their end, but the last 64 of a session with 256 MB together, the last 4 whatever they hold, and one of which a part still runs (`crates/furb-daemon/src/tidy.rs`; 85; none kept 30: nobody finds a fault afterwards).
- **A home that was moved or deleted** ends its daemon, and the next start serves what stands there (88; to write its log out again 40).
- **A face that does not read** is cut off past 16 MiB, and comes back after the last row that it has (`UNREAD` in `crates/furb-daemon/src/faces.rs`). To tell it nothing more past 1 MiB and to hear it all the same had 88, to cut its link 60, no bound 5, to hear nothing 0.
- **A path that is no regular file** is refused by name (90; a time limit 50: the thread of a pipe never comes back).
- **A line that asks for nothing known** is refused with what is wrong in it, and an unknown field beside a known one costs nothing (88; silence 10).
- **Who may read**: the home has the mode 0700. `sessions` alone had 90 and the whole home 55, since a person can name any folder as his home.
- **A log of another program** is refused by its `application_id` before anything is written into it (90).

## The children of a daemon that becomes another build

A new build comes as a new process now, and the supervisors get another parent. While it came by `exec` it kept them as children and held no handle of them: 550 dead ones stood after three hours. `job::reap` is the first thing that a daemon does: it takes what is dead, and one thread waits for each that lives (88; the id in the claim 65: it misses who ends between two looks). `waitpid(None, ..)` of rustix asks for the group of the caller alone, `wait` for any child.
