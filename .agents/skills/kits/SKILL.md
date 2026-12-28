---
name: kits
description: Use before you write or change a kit of furb (a folder in kits/, or a repository of its own, with a verb, a hook, a setting, a command, a part of the window or a program), and before you add to the core what only one feature needs.
---

# Kits

A kit gives furb one power, and furb is whole without it. This folder holds a small one that runs, `green`: it keeps a command true while the agent works. Read `green/agent.py` and `green/check.py` whole now.

See it run before you write yours. This needs no build, no daemon and no model, and takes seconds:

```sh
export PYTHONPATH=check
uv run -q --no-project -p 3.14 python -B .agents/skills/kits/green/check.py      # its laws, each with its planted fault
KIT="uv run -q --no-project -p 3.14 python -B check/kit.py"
$KIT .agents/skills/kits/green "print(await green('test ! -e b')); say('kept')" "say('done'); await write('b', 'x')" 'forget()' '/green("ls", keep=False)'   # all that the agent reads, step by step
```

`check/kit.py` is the way to look at a kit as a model meets it. Play yours after each change, and read each line as an agent that knows nothing else.

## 1. Is it a kit?

Ask: does furb still work without it? Then it is a kit, however useful it is. The core names no kit.
When your kit needs something that the core does not give, look for the hook, the call or the `made` that gives it already. When there is none, add the general form to the core, one that a second kit would use in the same words, and never a door for yours.
Look at what stands in `kits/` and in the list of `/store` first. A verb more on a kit that has the subject is better than a second kit about it.

## 2. The files

Begin from a copy of `green`: `kit.toml`, `agent.py` and `check.py`. A name has small letters, and is no word of the core, also without its last `s`: `git grep -i` names the places first. A repository is named `furb-NAME`, and the kit bears the name without `furb-`.

`kits/README.md` lists each file, key, door, event and part that a kit can have. Read it whole before you write one: it takes ten minutes, and nothing of it stands again here. This is what the craft adds to it:

- The `title` of a setting is one to seven plain words, which the window shows in place of the key.
- `look.py` changes nothing of the person. The daemon runs it, so it works for a guest too. The kit `git` has one. Neither it nor a program that a window starts by `Program()` needs a `chmod`: each runs by `python3 -B`.
- Before a `window.py` load the skill `window-widget` for its code, and `window` for how it looks.

Beside what runs stand these files:

| File | What it is |
|---|---|
| `check.py` | laws and planted faults, with no model, and the stories of the kit on the real furb by `play.prove`. `check/wall.py` counts each line `holds: NAME` of it, when it is called with no word |
| `try.py` | the real program of the kit against a stand-in server |
| `AGENTS.md` | what only who changes the kit needs: its decisions with their weights, and its traps |
| `README.md` | of a kit in a repository of its own, for a stranger, 600 tokens at most, which count as code does. In this order: the `title`, the `about` word for word, a picture of the real window, `/install` with what it needs, what he does first, a table of keys and commands, then what it leaves alone, keeps and sends out. How it was built or is checked stands in `AGENTS.md` |

A kit is on as soon as it is there, until a person turns it off: no field says so. One in `kits/` with `shown = true` costs each agent its verbs at each start and after each compact, so only what most work uses stands there. What needs an account, a server or a habit stands in a repository of its own.
A setting is for what two people want differently. What one right value answers is a constant.

## 3. The verb and its docstring

What an agent reads of a kit says `kits/README.md`. It is all the teaching that your verb gets, and nothing that the agent needs stands in a comment beside it.

```python
# bad: it says what the code does, and no agent knows when to call it
async def green(command: str, keep: bool = True) -> str:
  """Runs the command, registers it in the kept commands and returns a status string."""

# good: what it gives, the moment, what comes back later, and what the agent then need not do
async def green(command: str, keep: bool = True) -> str:
  """Keep a command true, such as the tests of what you change: it must hold now, runs again after each write(), and wakes you when it breaks. So go on with your work and do not run it yourself. keep=False lets it go."""
```

- One verb does one thing that the agent wants. Turn off by an argument of the same verb, or by `stop(name)` when what runs is a call, and not by a second verb.
- The types of a command come from the annotation, else from the default, so give each argument one of them. They come in order, also one behind `*`, and the last one takes all that is left. So a text stands last. One behind it, also with a default, takes all words of that text but the first: what it would say, as to end the thing, is a command of its own. Who types can name a value, `/first_account work free=2026-12-31`, and so does a window.
- The text in `COMMANDS` puts a verb into the list of people, in a few words of what it does to them, `"Keep a text in front of this agent, through each compact"`, since the docstring is for a model.
- A verb whose argument is code is no command of a person, so `green` stands in no `COMMANDS`: one typed plain words behind the command `goal`, and they ran in the shell. Let a `@command` in `window.py` send them by `send("say", text=..)`, and the agent names the code, as `goal` in the kit `tasks`. Only `/sh` takes code, since to run it is all that it says.
- A name says what the verb does to a person who read no guide, as `drop_wish` and `pr_threads`, since names of all kits stand in one list and one program: `drop` or `account` says neither of what nor whose. A command of the window with the same name goes first, in silence: `git grep -nE 'def NAME_?\(' crates/furb-client/widgets`. When you change a name, look for the old word alone in quotes too, since a line can be put together, as `"/" + what`. Who types an older word of furb itself is led by `OLDER` in `crates/furb-client/widgets/input.py`.
- Each name with no `_` in front is a verb beside those of all kits, and `design-kits` says which of two with one name stays. So `def _runs(...)` for what is yours alone, and a verb without a docstring for what only another kit or a command calls.
- A verb with nothing given is a look: it says what stands, what is used of it and the words that change or end it. People type the name alone to see where they are. Only a value that somebody wrote ends a thing, and `None` stands for what he left out.
- What a verb returns is told to the person who typed it, so a `say()` of the same words beside it tells him twice. Say it only when a hook ends the thing by itself.
- An agent seldom prints what a verb returned. What it needs at a later step, such as the call that comes next, goes by `tell(name, text)`.
- What cannot be done raises `Refused` before the verb has changed anything, with the call that works and the real names in it: `` `cargo tset` is not kept. Kept true, …: `cargo test` holds ``. `False` or "nothing found" is read as done. It is one line, since a person sees only the last one.
- First seek a way in which nobody has to be asked, such as one that can be taken back: the kit `guard` asked before a folder went, its person turned all of it off after one evening, and now the folder goes into the trash. A question that is left gives him the acts to press, `await ask(typing.Literal["Take it", "Not now"], said, to="@people") == "Take it"`: a `bool` shows `yes` and `no`, which say nothing by themselves. When nobody can undo the yes, `"final": "why"` in the form of `call("ask", "@people", "str", said, {"options": [..], "final": "why"})` lights no answer, as `_card` in the kit `guard`. What he must judge stands in facts of two columns, and of a long text only its first rows with the way to all of it.
- What the text says must be true at each moment. `green` awaits the first run before it says "holds".

The words themselves are a craft of their own: the skill `model-text`.

## 4. State

```python
_kept = {}                                          # bad: empty after each compact, each new setting and in a copy of the session
vars(me).update({"green": {}} | vars(me))           # good
```

Keep there what is true of the agent, in plain values. What stands in `calls`, `asks` or `history` is read from there each time: a note beside them says something else after a copy or a compaction. In the window a press sets itself what it asked for: `draws()` runs once for each frame, and what `running()` shows there can begin and end between two.
A new value of a setting runs `agent.py` anew from its top, so `settings` is always that of now, and each job of yours ends by it: begin it again at the end of the file, as `_again()` in `kits/README.md`.

## 5. Calls: all that is outside

What is outside goes through a call, so the daemon does it, a stop reaches it, and a law can end it in any order. `open()`, `time.time()` and `random` in `agent.py` do none of that. What must hold an ask open is a call or a timer of a program of the agent: while only a call of a kit runs, an ask that is open is asked again at once.

- A raise in `made` reaches the one who awaits, so check the value there.
- `running["first NAME"] = asyncio.current_task()` holds each reply. It is only for what the model must have read before it goes on, and a `finally` takes it away.
- What a person sends can name a thing that is still being made, as a picture that gets small: name it at his key, and let a hook on `say` hold the reply until it is there, with an end of its own, as `_comes` in the kit `images`. Never hold his message or his `enter`.
- A `made` in a loop binds each name that the loop changes, as `def made(got, path=path)`, since it runs later.
- What a verb starts and nobody awaits is told at its end and wakes the model. What a hook starts and nobody awaits is told too, under a name that says nothing, and wakes nobody. So await each call where you know what its end means, as `_again` does.
- `bash()` raises for each code but 0, and takes exit 1 with no output for a search that found nothing. Where the code decides, take `ok=None` and read `out.code`: `test -f a.txt` once proved a file that was not there.
- A timer that nobody cancels opens the memory of a session at rest again and again. Let the job end when what it waits for ended, as `_go` in `kits/README.md` once its name is gone.

## 6. Hooks

A call that a hook makes belongs to no program, so its `program` is `""`. A fault in a hook goes into the past under `fault` and stops nothing: the agent reads it, and the same one once.

- A hook on the `done` of a call begins while the program that awaited it still goes on. Let that end first, by `while running: await asyncio.wait([*running.values()])`, and look at your state only then, as `_rests` in the kit `tasks`. Return above that loop when nothing of yours is open. A program of a person brings no `done` at its end, so one that sets something after its last call says it itself, by `start(_rests)`.

Ask three things at each hook:
1. **Whose event is it?** `calls[id].program` is `reply12` for a call of the agent, `run12` for one of a person and `""` for one of a kit. `_wrote` looks there, else each file that a kit writes for itself would run the tests.
2. **Who must know?** `tell(name, text)` tells it with the next request, and `"reply"` behind it wakes. Each wake is a paid request, so wake only for what changes the next step: `green` wakes when a command breaks, and says that it holds again without waking.
3. **Is it a person?** What a person starts by a command is his to the end, and no model may be paid for it, so wake by `tell(name, text, call.program)`, which wakes nobody for a `run12`. Only where to wake the agent is what he asks for, as with a reminder, give `"reply"`.

## 7. What a kit lives through

| What happens | What it does to a kit | In `green` |
|---|---|---|
| Two at once | two events come before the first call ended, and the older answer comes last | `_wrote` stops the runs from before this write. Two commands of a person run side by side as well: a verb that awaits several calls takes an `asyncio.Lock` for each thing, or off and on within a second ends off |
| Off | hooks, verbs, jobs and the calls that they await go. `me` stays | nothing to do |
| On again | `agent.py` runs again, over the state that is there | the last line tells what is still kept |
| A copy of the session | state comes along, and jobs begin there too. What only one of both may do asks for `getattr(me, "of", "")`, which in a copy names its source: no event says it | what is kept runs again after the next write of each |
| A compaction | the agent goes on in a new memory: turns go, and with them all that you told. A value on `me` crosses, a job ends, and `"begin"` comes | `FIRST` binds what is kept |
| A stop | the program and its calls end by `CancelledError` | `_again` catches `Refused` alone |
| A step back of the talk | what came after the moment goes from `me` too, and `"went"` comes | `_wrote` begins anew at the next event |
| Another setting | `agent.py` runs again from its top, and its jobs end | `_runs` reads it at each run |

Judge what a compaction left by the lines of the past: `any(now in line for _, line in transcript)`. A flag such as `told = True` in `me` outlives the text that it speaks of, and the agent then loses its list in silence.
Never catch `BaseException` or a bare `except`: it eats the stop.

## 8. Another kit

Reach it at the moment of use, by `if "web" in kits:`, and do without it when it is off. A name taken from it at the top is one of a kit that may be off by now, or was off when yours began. When a verb of yours is nothing without the other, begin it by `await kit("web")`, which gives it to this agent or raises why not.

When a kit takes in another one, gets another name or leaves:

- A kit that takes in another one keeps the names of its `state(..)` and of what stands in `me`. What it draws then stands where the larger kit stands among all by name, so look at each kit between the two that draws in the same part: a foot of a view that had come later was now changed too, and a budget that had stood first behind the model stood behind `7 kits` and was cut in a narrow row. An open `View` of the older name closes once. Rename by whole words, since `own.` also stands in `shown.`, and play once that the older kit goes before and after the new one comes, with what it kept: `w.step("set", "load('NAME')")` takes a kit away, and `w.step("set", w.loads("NAME", code))` brings it. Its laws meet the timers and the settings of the other, so name there what the other adds.
- While you draft a kit that takes in another one, others go on changing the folder that will go, and a merge of file with file brings none of it: a repaired list of models was missing so, and four laws were red for two hours. So tell its owner first, and compare that folder with the commit from which you began right before yours, `git diff COMMIT -- kits/OLD`. Look for the older name too, by `git grep kits/OLD -- check docs`: a law elsewhere can plant its fault there.
- A kit that gets a repository of its own is played there alone, by its own `check.py` with `PYTHONPATH=check` of furb. It takes nothing with `_` in front from furb: that needs another way in the kit, or a door that all may use. When its check needs another kit beside it, its README says so.
- Before such a kit leaves, seek what it takes from its place: `folder` is then the clone, with no other kit beside it and no id of a session in it. A program of a kit that comes with furb stands at `$FURB_ROOT/kits/NAME/`. `browser` found `../mcp/mcp.py` so, and by the id it told the cookies of two sessions apart, which would have shared them with no fault said. Give its repository a check each week with the newest furb, since a change of furb plays it no more.
- A kit gets another name by `mv` and never by `git mv`: the staged move takes the older folder out of the index that all share. Where sessions run, both folders and both tables of `furb.toml` stand beside each other first, then the `kit.toml` of the older one goes, and its rest half a minute later: 199 replies went through six such changes and none was lost. Change the key of a setting alone, `kits.OLD`, since a path of his can hold that word too. The check of a kit takes its name from its folder. A program that moves with it keeps its right to run, `100755` in `git ls-tree`: `git show` into a draft loses it. What it kept stands in `$FURB_PROJECT` under the name that its `look.py` gives, so keep that name.
- A line in a file that all share, such as that of a new story in `check/stories.toml`, goes along with the next commit of anybody by its path, there without your kit, and is red. While somebody has that file open, commit your story alone by `commit.py` of the skill `contribute`.
- `kits/README.md` counts for the bound of the engine, so a row more pays for itself by one that says it shorter. `check/bounds.py` says what is left.

## 9. A program of the kit

What `agent.py` cannot do, such as to open a connection, stands in a program beside it, as `web.py` in the kit `web`. It says why it failed on stderr in words that the agent can act on, and exits with 1. A program that answers for a model prints lines of JSON: read `kits/PROVIDER.md` and `kits/providers/openai.py` before you write one.
What takes a second or more to open, such as a browser or a login, or must outlive one call, is held by a process that the first call starts and that answers the others at a socket, as `hold.py` in the kit `mcp`: it pays from the second call on. No session ends that process: it ends itself after ten minutes with no request, and one that finds its socket dead starts the next.
A request that ran out of time may have been done there: before a verb tries again, let it ask the server for the thing, or send a key that makes the second try the same one.
`try.py` runs it against a stand-in server on this machine, with a planted fault for each case: it closes in the middle, answers late, answers nonsense. The head of `kits/providers/check.py` shows its words, and a step `try` of `check/play.py` runs it in a play.

- A program that stays with furb joins by `$FURB link`, again after each end, and never begins `furb serve`: the link gives whole lines alone, and a daemon that a job begins itself stays a part of that job, with its variables. Who asks once at the socket takes a line only with its `\n`.
- `while read -r one` of the shell leaves out a last row with no line break, as `json.dump` writes it: `read -r one || [ -n "$one" ]`.
- A program that lives on, as the server of the kit `voice`, reads nothing from the folder of its kit after its start, since a later release takes that folder away. It copies what it serves into the folder that the kit keeps under `$FURB_HOME` or `$FURB_PROJECT`, or goes, as one that begins at each login must, by a link there that it moves itself once a newer furb lies elsewhere: `points` in `kits/remote/look.py`.
- A program that a kit keeps running is found again by words of its command that never change. It runs `$FURB`, the program of the daemon that began it.
- A `Program` that ends by itself says so in its last line, and the window lets go of it at that line, since its end is told a moment later: what a person does between the two goes to a program that is gone.

## 10. The check

Load `kits-scenes` before you write it: it holds what a law can do and what fooled others.

- Write one law for each row of the table above that touches your kit, and for each refusal. What must never be, such as two runs of one command at once, is a law of its own, over the orders that you can think of.
- Plant the mistakes that you could make next month: the check of the person dropped, the old run believed, the setting read once.
- A story in the window is a play: `play.prove("kits/NAME", {"key": (steps, (old, new))})`, whose first line has its size, its worth and the words of the story. `check.py key` plays that one alone, where `check.py` hands on its words. The head of `check/play.py` says each step. An order that no play can force takes a law of `check/hands.py` with `kits=("NAME",)`, which `client` applies.
- `check/wall.py` calls `check.py` with no word and counts its lines `holds: NAME | WORDS`. All laws run before the stories, so one law that breaks makes each story behind it unseen.

## 11. Before you commit

1. Play the whole life once by `check/kit.py`: use it, let it fail, take it away and bring it back, a compaction. Read what the agent reads.
2. Read the verb with its docstring alone, as one who knows nothing else: when do you call it, and what do you get?
3. `check/wall.py NAME` proves what you touched, and `check/bounds.py` counts it. An agent reads 1,000 tokens of a kit at most. A repository of its own is counted by `uv run -q check/bounds.py --kits FOLDER`, without its license: 10,000 tokens, or what its `kit.toml` says, as `size = { tokens = 12000, why = "it reads the sessions of five programs" }`. That number goes up by a word of the owner of furb alone, as each bound of furb. `release/ready.py`, which brings each commit of a kit once its `check.py` holds, names one that is over. When it carries too much, redo its idea: what moves to where nothing counts it is no cut, and a power that would go waits for his yes, also one that no log shows in use. What an agent reads for one task is a skill of the kit.
4. Write a skill into `skills/` when a verb needs more than its docstring: how to do the work well with it, and not what the verb does.
5. Ask one last time what a person sees of it: a kit that works in silence is one that nobody trusts, and one that tells each step is one that is turned off.
