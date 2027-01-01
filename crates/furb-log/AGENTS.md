# furb-log: SQLite as the log

Why one agent is one file, what a step keeps and how a call is named stands in the skill `design-log`.

## Commits

- A commit waits for the disk itself only when something follows from it: a call that reaches out, or a word with a key, whose receipt says that no kill loses it (`sync` of `Log::record`, by `commit` in `crates/furb-daemon/src/work.rs`). Any other takes `synchronous = normal`, which a loss of power can take and a kill not (88). `full` for each (20) held the loop for half of its time with 50 agents. One file for the commits of all (45) leaves no log whole by itself.
- After a kill a start can read a commit that no disk has, so nothing may act on one that was made with no sync.
- A checkpoint is a sync too, and SQLite makes it within a commit. So it holds the step of that one session on its thread. On a loop for all it belongs on another thread, with `wal_autocheckpoint = 0`.
- On macOS only `F_FULLFSYNC` reaches the disk: `File::sync_all` uses it, and SQLite with `pragma fullfsync = on`.
- What an open does, each start does for each agent: `max(at)` beside `max(row)` read the whole log, and a `pragma user_version` with the value that stands costs a full sync.
- The files of a job are not synced, so a command has no safety from a loss of power.

## Tables

- `create table if not exists` passes over a table that stands, so a new column never reaches an older log. A new table needs nothing. Any other change of a row, of the index or of what `crosses.py` gives takes the next `VERSION` of `src/lib.rs`, and a yes of a person first, since strangers have this one. A furb refuses each log and each home of another one: who had a furb that served for 10 s goes on in that one and gets nothing newer, and who had none is shut out. Nobody writes a step that brings one up, nor a branch that reads an older one (0, a person said so). Try a table more first (90). Those who make such rows go in the same commit as those who read them: `World` of `check/engine.py`, `Hand` of `check/hands.py`, `check/kit.py`, `check/year.py`, `check/windows.py`, and each `check.py` of a kit that ends a call by hand. No build finds who asks a log by SQL from outside: seek the name of each table and field that goes in `.agents/skills` and in the repository of each kit too, as `look.py` of spending, whose page then says that nothing was used.
- The version of a home is that of its index. A refused one never counts as damaged, which would set it aside: `begins` tells the two apart. What a kit keeps on `me` crosses as it is and no version shows it, so a new shape there takes a new name.
- A text that stands by its digest, as each long one does in the table `text`, holds no name of a call (92), or each equal one is another text.
- The texts of furb and of its kits stand in `text` by their digest, and a row `born` names them, so a past plays on the very texts with which it was lived.
- What only an earlier life of the agent names is packed, many texts as one, in `pack`, and `packed` says where each stands (88; each text by itself 40, since what crosses hardly differs from cut to cut). Its rows `begin` stand there too, as `the words`. The daemon does it each hour, and gives the disk the room once the session rested for one or two thirds of its log are empty, as those that never rest held 17 GB for nothing: who writes there meanwhile waits, 14 s at a log of 5.5 GB that keeps 0.7 (74; in steps by `incremental_vacuum` 60: each log needs one whole vacuum first). A kill or a full disk leaves each row as it was.
- What the session is and how it stands are the two items of the row of `stands`, written with each step. A copy keeps both until it opened, so ask whose state it is, count on from its row, and take out what speaks for its source, as its calls. One from an earlier row has none, and plays its rows (`as_it_was` in `crates/furb-daemon/src/work.rs`). To ask the rows each time had 85, a table with a place for each field 40, since each `back` and fork fills it anew.
- A table that is worked out from rows keeps the last row that it counts, and is filled anew when that differs: a copy takes the table along and then deletes rows, so later ones pass that row again (85).
- What a reply cost is what a provider says: from 0 to a trillion counts, all else is not told, since an error there comes again at each start.
- A question that sorts writes all words of its rows into a file on the disk that nobody sees: one `or` over two kinds did so at each look at the context, 27 MB each time and 1.3 GB in a minute. `asks` in `src/lib.rs` refuses one in each debug build. Walk by row with `not indexed`, or find the rows first and then the texts by `row in (..)`.
- The keys alone answer `key >= 'a' and key < 'b'` from their index. No index holds `at`, and it costs a seek for each row: find the first row of a time by halves.
- What is asked again and again asks after the last row that was looked at, and keeps the one number that it needs of a long text.
- To read the whole past is a seek for each long text: 950 MB took 137 s by reads of 4 KB, and 14 through `mmap_size`, as `Log::reads` sets it.
- A query of several lines stands in a `.sql` file, by `include_str!`, as `tables.sql` and `follow.sql`: play it on a real log with `mode=ro` before a build.
- What cannot be read is no empty value: only what is not there counts as none.
- A save writes the whole memory of an agent into `heap`: 40 of 180 MB took 14 s at GitHub. Before you call a check with large memories red, look at `Dirty` in `/proc/meminfo`.
- One changed byte in `heap` gives a wrong answer with no fault.
- No play near them saw a fault that was planted in `line`, `sent` or `find` of `src/lib.rs`: their tests alone hold them.

## From outside the daemon

- An agent is copied by `Log::copy`: a clone of `log` and then of `log-wal` is whole while a read is open there, and with none one in five was not.
- A copy has none of the keys of its source, or it takes a word to itself for one that the source heard. A call that was open in the source ends in the copy, with the word that it runs there alone.
- An open log takes 3 files and some 170 KB, which neither `pragma shrink_memory` nor a close gives back to macOS. The last link that closes moves the WAL in with a full sync, unless `SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE` is set: then the next open reads it as after a kill. So a session at rest lets go of its log with its Python, and the next word to it opens it again (88; for good 40, since people read on).
- Inside the daemon open the path of an open log only through SQLite: a `File` that closes takes its locks away.
- Who writes into the log of a living daemon from outside holds its lock under a minute, or a commit of the daemon fails. Take a step back after 0.8 s by `set_progress_handler`, and make one checkpoint, at the end: the commit after it waits for a full sync.
- A check opens it with `mode=ro`: a read-write link that closes last moves the WAL into the file. With `log-wal` and `log-shm` both gone the SQLite of macOS refuses that: use `immutable=1`. A second copy in `spares/` reads by `mode=ro`.
- What people said: `kind = 'say' and by is null` with `substr(said, 1, 150)`. What they ran: the same with `kind = 'run'`.

## When the log itself is lost

- An agent goes on from its second copy, in `spares/` of the home or in the folder that the setting `spare` names. `Log::follow` brings it up to the log as the session rests, each minute while it works, and at the first look of a new daemon (`spares` in `crates/furb-daemon/src/core.rs`), so a play that needs one ends the daemon first. Two whole clones, the last at most ten minutes old, had 92, `vacuum into` 60. It counts once it was read whole (92; untested 20).
- One function reads the log whole when something went wrong, at a start or as the loop ends, and gives a damaged one another name. From there it is a log that is gone (90; to repair where each reads 40). That is `lost` in `crates/furb-daemon/src/work.rs`.
- The agent hears it by an event with a key, so once. Its words stand in the file `lost` of its folder until the new log has it (90; a row in the spare 35: it plays again as no step).
- That event stands a million rows on (`JUMP`), so no name comes twice (92; to search the jobs 50). What is left of the damaged log lies in `damaged<time>` beside it.
- A command that the spare holds as open, with no folder, ends as one of which nobody knows whether it ran (85; to run it 10). Each program ends there too (90; to let it go on 10: one that slept, or waited for the end of a start, did all that followed a second time).
- What a person says is kept by his face until the receipt says that the log holds it, and is said again after a cut.
- A removed session gets a name that ends with `.gone` in one step, and goes into the trash of the system from there, also after a kill (90). Its words stand in the index too, and in `index-wal` when their row is gone: `secure_delete` and a checkpoint that cuts that file take them away. It is a move below HOME, as `~/.Trash`, which macOS allows also to a program that may not list it, or with a note beside it as freedesktop.org says (88; the crate `trash` 40: fifteen crates of Windows in the lock, and it asks the system and not HOME, so each play laid its sessions into the trash of the person).
