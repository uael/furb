# furb-daemon: the loop over all sessions

Its `lib.rs` says how a session goes on. The decisions behind it stand in the skills `design-log` and `design-people`, for commands and a full disk in `crates/furb-machine/AGENTS.md`. `src/AGENTS.md` finds faults.

## What must hold

- One thread decides here, `Core` in `src/core.rs`, and it touches no disk, no process and no clock. What waits for the disk, a lock or a process goes to a thread of a `Pool` or to a supervisor. A mapped file is the disk too. Any folder can hang for ever, and a program that stands in it outlives its kill: what reads there goes by `there` of `Shell` or asks `away`, with no lock held, as that of the index, which the loop takes. `Act::Watch` takes along what the loop holds of the index, so what is old there is right at the next look.
- Between what the log keeps and what acts on it a kill can come. For each new effect name what stands then and what the next start makes of it, and play it by `check/play.py NAME --kills`. A restart cuts the threads as a kill does. What stands in memory alone, such as `inbox`, a start has to find again: a `Stand` keeps what its agent knows, as `zone` and `top`, and `loads` compares it. The index says nothing before the log does, or who asks again finds no old name. What a session knows before its first row, as whether its model was given to it, goes into the row that the index gets at its birth.
- What writes below the home at a time of its own, as `keeps` in `src/before.rs`, fails where the home is gone, and never makes it by `create_dir_all`: a home that somebody deleted came back, and a window began a daemon in it.
- A line of a face can come again hours late. What it changes outside of a log is the same when it is done twice, or notes its key in the same file and step, also when it changed nothing.
- A command outlives the daemon that began it, so what has not begun in this one can run all the same: a stop always marks the folder of the job. `tidies` is the net, ten seconds after a start and each hour, once anything happens: it stops what the log holds as ended and makes second copies. A session that has not woken by then waits for that hour, so what must hold at once, as the bound of what a command left, goes by the folders alone.
- A program waits until the birth of its session is whole, a `set` does not. So what must hold from its row on, as an end that takes back each question, is a `set`.
- `begins` in `src/core.rs` and `run` in `src/jobs.rs` answer each kind of call, so a start does an open one again. What a failed step left unheard and nobody says again, as what `follows` in `src/work.rs` answers at once, stands in `unheard` of its `Stand`. Play each new kind once on the real program: `check/kit.py` plays a kit well with one that nobody answers.
- A call that is open over a restart begins again as it was asked: what it needs beside its words, as the kit whose text asked it, stands with it in `Open`, and is never taken from what the session has by then.
- An agent keeps the text of furb with which it began until its past is cut or, after a release, until nothing runs (`renews`), and a value is told once: the case in the engine lands before an event gets a new word.
- Each folder in `sessions` of the home is one session, by its id, so nothing else stands there. `bash41` is a name in every session: name what stands outside by the path of its job.
- A session whose files came from another machine works in a worktree of its own, `tree` in its folder (`src/trees.rs`), and the names `refs/furb/{to,in,out}` in both repositories hold what went and what came back. Behind its end the worktree goes, and what stood there stays as the commit under `out`, without what git ignores. Who a person began there works in the folder there itself.
- A question to the log at each event, and a look at a file for each job and client in each round, cost with all of them. `offers()` waits up to 20 s for each provider, once after each changed setting, so no look and no turn of the loop calls it. What a session tells of itself stands in `Stand`, which `hears` in `src/stand.rs` moves on with each step. A new field there has a default, and none goes or changes its type, since the furb of before reads it too. A cut of the past holds from its row on: the `begin` waits until no program runs, so replies and a second cut can come before it.
- An error that goes up by `?` out of a look or a help for later ends the daemon, and each next one: `note` it and go on.
- A face has 16 MB unread at most (`UNREAD` in `src/faces.rs`, and no line that it says is longer), where a line counts as 1 MB at most, and is then cut off, and what `furb run` began ends with its link. So what grows by itself, as the output of a command, goes to it by its last bytes alone (`SHOWN` in `src/jobs.rs`), and what a call gave has one room for all its parts (`short` in `src/view.rs`), but not the words of a call: a card reads its options there. A page of the past is a look on another thread.
- A session has no Python until something comes to it, and none again after `STAYS`, also while its reply or command is open, but while somebody looks at it (`What::Here`), so who must know what it has wakes it. A changed setting or kit reaches it as it wakes, or within a second while it is at work or looked at (`watched` in `src/core.rs`). A kit of furb that changed together with the engine waits as that does, with all files that the agent loaded.
- What the loop lets go before the disk did it comes back when the disk refuses: a removed session was gone from the list while its files stood.
- The step that gives a row names what bears it, as an ask of a person: a name guessed before stood in the past of a copy. Two calls that change one thing end in the order in which they were said.
- While a session begins, its engine holds back what came: `owes` is empty and no reply runs, which looks like rest. So `idle` in `src/stand.rs` counts the words that no reply read.
- `clock` of a `Stand` says nothing of a person's work, since a kit sets one too: `sleeps` is that of a program. What his words began and only sleeps has no open call either.
- What comes due for a session by itself stands in `next` of `Session` in `src/core.rs`: the loop sleeps by it and `tick` acts by it, so both change together. One that comes due and on which `tick` may not act makes the loop turn for ever and hear nothing. One that cannot go on tries again, each time 15 s later: its log alone knows whether it has work, since behind a kill the index says how it stood as it opened.
- The ask of a person is no open call: it stands in `asked` of its `Stand`, so a stop and an end look there too.

## What was decided

- An agent works with a copy of each kit as it loaded it, in `kits-1` of the cache by the digest of all its files (`keeps` in `src/site.rs`; 90; the folder of the older install 64: the next one deletes it). Its path is one for all homes, so all that begin with the same kits share one first snapshot.
- The daemon asks the login shell for its PATH on a thread of its own at its start, since that can take a second, and again until one comes whole (`paths` in `src/site.rs`; 88; the first answer for good 0: one with a NUL let no command begin).
- A furb is one folder, program and texts. A newer one begins once the daemon ended, and commands and replies run on meanwhile in processes of their own (90). When it does not serve, `join` of `furb-protocol` begins the one of before, whole, and people read why once.
- The one to go back to served for an hour, or for 10 s while none of today stands there (`PROVED` and `GOOD` in `src/lib.rs`, `src/before.rs`).
- The first link to another machine comes before the window takes the terminal, where `ssh` asks, and one that fails ends there with all that it says.
- The lock of a home says whether somebody serves there, and its file only whom `takes` ends while it is held: a copied home brings along that of the first one.
- While the system begins no program a command waits as a reply does, and `programs` says why. `watch` in `src/jobs.rs` tries again.
- A command finds the `rm` of furb first, in `bin` (88; in a kit 60), which puts a folder right in a home into the trash.
- Where an agent writes stands in the setting `outside`, and `src/wall.rs` holds it: `write()` everywhere, and each command on a Mac by a wall of the system (88; more names beside `rm` 55). A refusal says how to ask, and only the owner's answer to that very question lets places in (`lent`), and the first ends the `/`. With `/` in the list only the home as a whole is held.
- What the wall held back says the log of macOS, asked behind a command that names or shows a refusal. So one that hides it, as BSD `find -delete` with its exit 0, goes on unwarned.
- By its name alone nothing gets out of the wall: a browser does from `/Applications`, and a wall of Xcode from where the system keeps it, since no agent writes there. Nobody moves a folder above what says where he may write.
- The wall does not hold a server on a port, one at a socket in `/tmp` that is no terminal, a simulator, a program that was let out, a session in another folder, or a program that a kit names in its call. That and a look for an agent find it as `FURB_WALL`, since none begins in another (88; `sandbox-exec` let out 30: that of the kit stood alone). What a kit runs that one session alone has stays in it, its maker too, and no program out of it finds one of that kit (`behind`; 86; each kit that the agent can write 30: he makes his own there). It gets `$FURB_HOME/<kit>` only where his own kit of that name asks models. So one turned on for all is free. Nothing in it begins a program outside: by `open`, an event, launchd or a socket not let in.
- A damaged log comes back from its copy at whichever step or reply meets the damage, and a damaged index is made anew as the daemon starts. An open reads few of the pages, so no success of it says that a file is whole: `damage` of `furb-log` does, which reads all of it.
- Who computes too long at an event says the kernel, before each turn (`runs` in `furb-agent`; 90). A `set` stops that program, or the kit of its hook (84), and the event comes again.
- A kit that fails as it is loaded is off for that session, and its agent reads why (`blame` in `src/work.rs`), so one bad text stops no other session.
- Of a new text an agent reads the lines that changed, as a turn, so the cache holds (90). A new field of what stays needs a value on its class, since `__init__` runs no second time (82).
- What a start asks of each session stands in the index. `stands` in `src/site.rs` writes it as a session's Python goes. A new question of a start goes there.
- `MOST` sessions keep their Python though they have nothing to do, and an idle one lets it go after 10 s (`STAYS`). Steps have half of the cores, with `MOST` threads more for a session that a person looks at or spoke to last (`first` in `src/core.rs`, `src/pool.rs`): `furb run` and `furb ask` follow theirs too, so it counts as looked at. What waits goes by turns of the sessions.
- The memory of a session never shrinks, so one that grew past `LARGE`, or past twice what it began with, begins anew with no cut once no program runs (`renews` in `src/work.rs`; 84).
- What is large in a `$TMPDIR`, or in a folder there, is told at once, and goes after three days with no use (82; after hours 40): on a Mac no read leaves a mark, so what only runs looks unused. Of an agent that ended its saved memory goes after an hour (84; after a day 50: 400 of a day held 10 GB), and its log alone stays after a day.
- The words of a person open an agent that ended, and it plays its past, and those of an agent one that an agent put away (`his` of `Info`; 90). What he put away himself works for who asks it, stands in each list until it rests, and is away again. A command opens nothing.
- The owner of a home has one name for good, that of the first start that knew it (`owner` in `src/site.rs`; 92; by the system 55: who worked as `@owner` in a container would lose his right).
- Who takes back a question ends all that the other agent does only where that one works for him alone (`alone` in `src/stand.rs`; 88; the question alone 70). A guest who loses his right ends all, since who took it looks on.
- What was at work goes on by itself after each end, or with `goes_on` off is paused once nobody asked for that end: an asked one stands as `asked` in the notes of the index, and the next start takes it out. A paused agent begins no call of its replies again before it goes on.

## Settings and trust

`src/settings.rs` reads and writes them, `src/site.rs` joins them for a session, and `kits/README.md` says what a kit may declare. The decisions stand in the skill `design-settings`: load it before you change one.

One table, `OWN`, holds the settings of furb itself, as a kit names its own. The defaults, `/config`, the form and the messages come from it, so none can differ. One function, `Site::counts`, reads the files and gives a value.

- `Site::changed` looks at the files only while somebody looks on or work runs, since that was nearly all that furb did at rest.
- **A setting that cannot be read must not fall back to its default when a rule can stand there: the default lets go what the rule holds.** `said` in `src/site.rs` does so: the last whole text of each file stands in the index of the home, and counts until the file can be read again or is deleted.
- A change of a file that is no TOML is refused, so he mends it by hand.
- A secret reaches the program of a kit as its place, and only that program reads it. One spelled out stays in the log: give its place.
- A kit whose `agent.py` cannot be read is left out until it can, and is named: who judges a file reads it as the one who uses it does. One that lacks it is named once its folder rested for a minute, since who makes a kit writes one file after the other.
- When the files of furb go away under an open session, all goes on with the copy that stands in `before` of the home (`Site::root`), and one line says so. A deletion takes a folder entry by entry, so once the program beside them is gone, all that stood before stays (92).
- `off` acts on what runs: a reply whose kit was turned off is cut, and a kit that an agent loaded goes also when `off` changes no value. The name of the kit that answers stands in the file `kit` beside `ask.json`. So a reply is cut too when another kit that is on has the same model, and that one answers then (88).

What a cloned folder brings is as if it were absent until the person said yes to it.

- While a change of the settings to which he said yes waits, none of them counts, so a pull of one line takes each setting of the project away until his yes (30). That those go on counting, as the last whole text of that file, has 88.
- What a yes holds stands in `design-settings`: `trusted` in `src/site.rs` makes its digest and the copy that runs. What begins with a dot and `__pycache__` are in neither. Before a yes nothing of a kit is read, since a link there can lead to a device that never ends.
- It stops what a folder does by itself, and is no wall against an agent. He cannot say the yes himself, and a write into the project is refused while something there waits: `no-agent` and `only-that` of `strangers` play it.

## The second copy of a session

`spare` names a folder, as on another disk, and `spares` in `src/site.rs` brings the copy of each log there up to it, by `Log::follow`. With none it stands in `spares` of `$FURB_HOME`. A session whose log is gone or damaged goes on from it, and says so.

- Only the new rows go there, into a log that stands there (the files as they lie 20: a copy beside a writer can be torn), at once when it rests and each minute while it works.
- No folder is made for a disk that is away: under `/Volumes` that would fill the first disk. The copy goes to `$FURB_HOME` then, which nobody reads, and furb says so.
- The saved memory, the output of commands, the scratch folders and the copies for a way back stay out.
- From the copy it goes on as after a loss: no command begins again that was under way (92; as if it were the log itself 0: each open command ran a second time, a deploy too).
- That of a deleted session goes by the act of the person.
