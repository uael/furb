# furb-daemon: the loop over all sessions

Its `lib.rs` says how a session goes on. The decisions behind it stand in the skills `design-log` and `design-people`, for commands and a full disk in `crates/furb-machine/AGENTS.md`. `src/AGENTS.md` finds faults.

## What must hold

- One thread decides here, `Core` in `src/core.rs`, and it touches no disk, no process and no clock. What waits for the disk, a lock or a process goes to a thread of a `Pool` or to a supervisor. A mapped file is the disk too, so a saved memory is read on the thread of its step. The folder of a project can hang for ever, as on a network disk: what reads there goes by `there` of `Shell`, with no lock held, as that of the index, which the loop takes too. `Act::Watch` takes along what the loop holds of the index, so what is old there is right at the next look.
- Between what the log keeps and what acts on it a kill can come. For each new effect name what stands then and what the next start makes of it, and play it by `check/play.py NAME --kills`. A restart cuts the threads as a kill does. What stands in memory alone, such as `inbox`, a start has to find again: a `Stand` keeps what its agent knows, as `zone` and `top`, and `loads` compares it. The index says nothing before the log does, or who asks again finds no old name. What a session knows before its first row, as whether its model was given to it, goes into the row that the index gets at its birth.
- What writes below the home at a time of its own, as `keeps` in `src/before.rs`, fails where the home is gone, and never makes it by `create_dir_all`: a home that somebody deleted came back, and a window began a daemon in it.
- A line of a face can come again hours late. What it changes outside of a log is the same when it is done twice, or notes its key in the same file and step, also when it changed nothing.
- A command outlives the daemon that began it, so what has not begun in this one can run all the same: a stop always marks the folder of the job. `tidies` is the net, ten seconds after a start and each hour, once anything happens: it stops what the log holds as ended and makes second copies. A session that has not woken by then waits for that hour, so what must hold at once, as the bound of what a command left, goes by the folders alone.
- A program waits until the birth of its session is whole, a `set` does not. So what must hold from its row on, as an end that takes back each question, is a `set`.
- `begins` in `src/core.rs` and `run` in `src/jobs.rs` answer each kind of call, so a start does an open one again. What a failed step left unheard and nobody says again, as what `follows` in `src/work.rs` answers at once, stands in `unheard` of its `Stand`. Play each new kind once on the real program: `check/kit.py` plays a kit well with one that nobody answers.
- A call that is open over a restart begins again as it was asked: what it needs beside its words, as the kit whose text asked it, stands with it in `Open`, and is never taken from what the session has by then.
- An agent keeps the text of furb with which it began until its past is cut or, after a release, until nothing runs (`renews`), and a value is told once: the case in the engine lands before an event gets a new word.
- Each folder in `sessions` of the home is one session, by its id, so nothing else stands there. `bash41` is a name in every session: name what stands outside by the path of its job.
- A question to the log at each event, and a look at a file for each job and client in each round, cost with all of them. `offers()` waits up to 20 s for each provider, once after each changed setting, so no look and no turn of the loop calls it. Ask after the events that can change the answer, by an index. What a session tells of itself stands in `Stand`, which `hears` in `src/stand.rs` moves on with each step. A new field there has a default, and none goes or changes its type, since the furb of before reads it too. A cut of the past holds from its row on: the `begin` waits until no program runs, so replies and a second cut can come before it.
- An error that goes up by `?` out of a look or a help for later ends the daemon, and the next one at the next look: `note` it and go on.
- A face has 16 MB unread at most (`UNREAD` in `src/faces.rs`, and no line that it says is longer), where a line counts as 1 MB at most, and is then cut off, and what `furb run` began ends with its link. So what grows by itself, as the output of a command, goes to it by its last bytes alone (`SHOWN` in `src/jobs.rs`), and what a call gave has one room for all its parts (`short` in `src/view.rs`), but not the words of a call: a card reads its options there. A page of the past is a look on another thread.
- A session has no Python until something comes to it, and none again after `STAYS`, also while its reply or command is open, but while somebody looks at it (`What::Here`), so who must know what it has wakes it. A changed setting or kit reaches it as it wakes, or within a second while it is at work or looked at (`watched` in `src/core.rs`). A kit of furb that changed together with the engine waits as that does, with all files that the agent loaded.
- What the loop lets go before the disk did it comes back when the disk refuses: a removed session was gone from the list while its files stood.
- The step that gives a row names what bears it, as an ask of a person: a name guessed before stood in the past of a copy. Two calls that change one thing end in the order in which they were said.
- While a session begins, its engine holds back what came: `owes` is empty and no reply runs, which looks like rest. So `idle` in `src/stand.rs` counts the words that no reply read.
- `clock` of a `Stand` says nothing of a person's work, since a kit sets one too: `sleeps` is that of a program. What his words began and only sleeps has no open call either.
- What comes due for a session by itself stands in `next` of `Session` in `src/core.rs`: the loop sleeps by it and `tick` acts by it, so both change together. One that comes due and on which `tick` may not act makes the loop turn for ever and hear nothing. One that cannot go on tries again, each time 15 s later: its log alone knows whether it has work, since behind a kill the index says how it stood as it opened.
- The ask of a person is no open call of the agent. It stands in `asked` of its `Stand`, so a stop and an end look there too.

## What was decided

- An agent works with a copy of each kit as it loaded it, in `kits-1` of the cache by the digest of all its files (`keeps` in `src/site.rs`; 90; the newest kit at once on an older engine 55, the folder of the older install 64: the next one deletes it). Its path is one for all homes, so all that begin with the same kits share one first snapshot.
- What comes while a thread reads the last rows for a face waits in `faces` of that session, so none is lost or twice (92; read on the loop 60).
- The daemon asks the login shell for its PATH on a thread of its own at its start, since that can take a second, and again until one comes whole (`paths` in `src/site.rs`; 88; the first answer for good 0: one with a NUL let no command begin).
- A furb is one folder, program and texts. A newer one begins once the daemon ended, and commands and replies run on meanwhile in processes of their own (90). When it does not serve, `join` of `furb-protocol` begins the one of before, whole, and people read why once. By `exec` between two steps (93) took some 30 repairs.
- The one to go back to served for an hour, or for 10 s while none of today stands there (`PROVED` and `GOOD` in `src/lib.rs`, `src/before.rs`; 88; the last one 60).
- The lock of a home says whether somebody serves there, and its file only whom `takes` ends while it is held: a copied home brings that file along, and it names the daemon of the first one (90; the place of the file in the sign too 70: an older daemon has none).
- While the system begins no program a command waits as a reply does, and `programs` says why (90; it fails 40: its agent asks a person how to go on). `watch` in `src/jobs.rs` tries again.
- A command finds the `rm` of furb first, in `bin` (88; in a kit 60; a function of the shell 45), which puts a folder right in a home into the trash (80; refused 62). On a Mac it runs behind a wall, so that nothing else empties a home (84; more names beside `rm` 55).
- A damaged log comes back from its copy at whichever step or reply meets the damage, and a damaged index is made anew as the daemon starts (88; by `furb repair` alone 45). An open reads few of the pages, so no success of it says that a file is whole: `damage` of `furb-log` does, which reads all of it.
- Who computed for too long at an event says the kernel, before each turn, by the door for modules (`runs` in `furb-agent`; 90; who waited for that event 40: it stopped another one, the event was lost, and a birth hung for ever). That program alone is stopped, by a `set`, and the event comes again.
- An engine that hears nothing, since a program broke a module below it, gets its modules back (`mends` in `src/work.rs`; 92), then a new memory (82), and is halted only after both.
- A kit that fails as it is loaded is off for that session, and its agent reads why (`blame` in `src/work.rs`), so one bad text stops no other session.
- Of a new text an agent reads the lines that changed, as a turn, so the cache holds (90). A new field of what stays needs a value on its class, since `__init__` runs no second time (82).
- The daemon begins with the switch of macOS for a small heap, `MallocSpaceEfficient` (`near` in `furb-protocol`; 92: 14 MB at rest and not 120; an allocator as a crate 40). The programs of kits keep it, and no command of an agent gets it.
- What a start asks of each session stands in the index (92; to ask all logs on 16 threads 40, 7 to 15 s). `stands` in `src/site.rs` writes it as a session's Python goes. A new question of a start goes there.
- `MOST` sessions keep their Python though they have nothing to do, and an idle one lets it go after 10 s (`STAYS`). Steps have half of the cores, with `MOST` threads more for a session that a person looks at or spoke to last (`first` in `src/core.rs`, `src/pool.rs`): `furb run` and `furb ask` follow theirs too, so it counts as looked at. What waits goes by turns of the sessions. With two more (40) four long pasts held his word for 7 s on four cores.
- The memory of a session never shrinks, so one that grew past `LARGE`, or past twice what it began with, begins anew with no cut once no program runs (`renews` in `src/work.rs`; 84; free pages given back by the allocator 45: C and `unsafe`). Where a name would be lost it stays as it is.
- What is large in a `$TMPDIR`, or in a folder there, is told at once, and goes after three days with no use (82; after hours, with no word 40): on a Mac no read leaves a mark, so what only runs looks unused. Of an agent that ended its log alone stays after a day (86; a week 40: 110 ended on one day of work, with 4.5 GB).
- The words of a person open an agent that ended, and it plays its past (88, 72). An agent, a question and a command open nothing.
- The owner of a home has one name for good, that of the first start that knew it (`owner` in `src/site.rs`; 92; by `$USER` at each start 0: one begun with none shut him and each agent out; by the system 55: who worked as `@owner` in a container would lose his right).
- Each look of a kit has a Python of its own, without `site` (85; one that waits and forks 45: 11 MB more, and a fork breaks what loads frameworks).
- Who takes back a question ends all that the other agent does only where that one works for him alone (`alone` in `src/stand.rs`; 88; the question alone 70; the calls since it came 60: a later reply goes on with older work too). A guest who loses his right ends all, since who took it looks on.
- A way back opens the old moment first and stops what came later once that stands (92).
- What was at work goes on by itself after each end, or with `goes_on` off is paused once nobody asked for that end: an asked one stands as `asked` in the notes of the index, and the next start takes it out. A paused agent begins no call of its replies again before it goes on.

## Settings and trust

`src/settings.rs` reads and writes them, `src/site.rs` joins them for a session, and `kits/README.md` says what a kit may declare. The decisions stand in the skill `design-settings`: load it before you change one.

One table, `OWN`, holds the settings of furb itself, as a kit names its own. The defaults, `/config`, the form and the messages come from it, so none can differ. One function, `Site::counts`, reads the files and gives a value. Nothing else looks for a setting.

- `Site::changed` looks at the files only while somebody looks on or work runs, since that was nearly all that furb did at rest.
- **A setting that cannot be read must not fall back to its default when a rule can stand there: the default lets go what the rule holds.** `said` in `src/site.rs` does so: the last whole text of each file stands in the index of the home, and counts until the file can be read again or is deleted.
- A change of a file that is no TOML is refused, so he mends it by hand (72; written into the last whole text 88).
- A secret reaches the program of a kit as its place, and only that program reads it. A program or a message that spells a secret out stands in the log, since the log keeps each word: give the place.
- A kit whose `agent.py` cannot be read is left out until it can, and is named: who judges a file reads it as the one who uses it does. One that lacks it is named once its folder rested for a minute, since who makes a kit writes one file after the other (88; at once 0).
- When the files of furb go away under an open session, all goes on with the copy that stands in `before` of the home (`Site::root`), and one line says so. A deletion takes a folder entry by entry, so once the program beside them is gone, all that stood before stays (92; a second look for each kit 50, the texts in memory for good 60).
- `off` acts on what runs (90; a check at the start of a reply alone 30): a reply whose kit was turned off is cut, and a kit that an agent loaded goes also when `off` changes no value. The name of the kit that answers stands in the file `kit` beside `ask.json`. So a reply is cut too when another kit that is on has the same model, and that one answers then (88).
- Before you tighten what a kind of setting takes, read the `about` of each setting of that kind: a value with a meaning of its own, such as -1 for never, stands there in words alone.

What a cloned folder brings is as if it were absent until the person said yes to it.

- While a change of the settings to which he said yes waits, none of them counts, so a pull of one line takes each setting of the project away until his yes (30). That those go on counting, as the last whole text of that file, has 88.
- What a yes holds stands in `design-settings`: `trusted` in `src/site.rs` makes its digest and the copy that runs. What begins with a dot and `__pycache__` are in neither. Before a yes nothing of a kit is read, since a link there can lead to a device that never ends.
- It is no wall against an agent: one that has `bash` can write the file of the person. It stops what a folder does by itself, before anybody asked for anything. An agent cannot say the yes itself, and a write into the project is refused while something there waits: `no-agent` and `only-that` of `strangers` play it.
- Before a yes he has to read the settings of the project as they stand there (85; a sentence for each address that gets a key 70): the list of what counts as not there opens the file.

## The second copy of a session

`spare` names a folder, as on another disk, and `spares` in `src/site.rs` brings the copy of each log there up to it, by `Log::follow`. With none it stands in `spares` of `$FURB_HOME`. A session whose log is gone or damaged goes on from it, and says so.

- Only the new rows go there, into a log that stands there (the files as they lie 20: a copy beside a writer can be torn), at once when it rests and each minute while it works (88; each few minutes for ever 30: a session at rest never ends its process).
- No folder is made for a disk that is away: under `/Volumes` that would fill the first disk. The copy goes to `$FURB_HOME` then, and nobody reads it. It should be said once (78).
- The saved memory, the output of commands, the scratch folders and the copies for a way back stay out (80; all 25: one session held 132 GB).
- From the copy it goes on as after a loss: no command begins again that was under way (92; as if it were the log itself 0: each open command ran a second time, a deploy too).
- That of a deleted session goes by the act of the person (85; what is missing here goes there too 30: a folder lost by damage would go from the copy too).
