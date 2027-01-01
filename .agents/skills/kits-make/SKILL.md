---
name: kits-make
description: Use before you make a kit of furb, or a verb, a command, a setting, a question or a program of one, and before you add to the core what only one feature needs.
---
# A new kit, or a new power of one

Read `.agents/skills/kits/green/agent.py` and its `check.py` whole now: that kit keeps a command true while the agent works. See it run before you write yours, in seconds, with no build, daemon or model:

```sh
export PYTHONPATH=check
uv run -q --no-project -p 3.14 python -B .agents/skills/kits/green/check.py      # its laws, each with its planted fault
KIT="python3 -B check/kit.py"
$KIT .agents/skills/kits/green "print(await green('test ! -e b')); say('kept')" "say('done'); await write('b', 'x')" 'forget()' '/green("ls", keep=False)'   # all that the agent reads, step by step
```

## 1. Is it a kit?

Ask: does furb still work without it? Then it is a kit, however useful it is.
When your kit needs something that the core does not give, look for the hook, the call or the `made` that gives it already. When there is none, add the general form to the core, one that a second kit would use in the same words, and never a door for yours.
Look at what stands in `kits/` and in `/kits` below `Official kits to install` first. A verb more on a kit that has the subject is better than a second kit about it.

## 2. The files

Begin from a copy of `green`: `kit.toml`, `agent.py` and `check.py`. A name has small letters, and is no word of the core, also without its last `s`: `git grep -i` names the places first. A repository is named `furb-NAME`, and the kit bears the name without `furb-`.

Read `kits/README.md` whole before you write one. This adds to it:

- `/kits` shows the first sentence of `about`, and of an installed kit two rows: what he must know before his yes stands in its first 130 letters.
- The `title` of a setting is one to seven plain words, which the window shows in place of the key.
- The daemon runs `look.py` itself, for who may command and outside of the wall of an agent: what a kit keeps in `$FURB_HOME` is written there, and nothing else of the person. Neither it nor a program that a window starts by `Program()` needs a `chmod`: each runs by `python3 -B`.

Beside what runs stand these files:

| File | What it is |
|---|---|
| `check.py` | laws and planted faults, with no model, and the stories of the kit on the real furb by `play.prove`. |
| `AGENTS.md` | what only who changes the kit needs: its decisions with their weights, and its traps |
| `README.md` | of a kit in a repository of its own, for a stranger: `kits-publish` says its order |

One in `kits/` with `shown = true` costs each agent its verbs at each start and after each compact, so only what most work uses stands there. What needs an account, a server or a habit stands in a repository of its own.
A setting is for what two people want differently. What one right value answers is a constant.

## 3. The verb and its docstring

What an agent reads of a kit says `kits/README.md`. Nothing that the agent needs stands in a comment beside it. `model-text` says how to write it, and `green` shows one.

- One verb does one thing that the agent wants. Turn off by an argument of the same verb, or by `stop(name)` when what runs is a call, and not by a second verb.
- Let a text stand last among the arguments of a command: one behind it, also with a default, takes all words of that text but the first. What it would say, as to end the thing, is a command of its own.
- The text in `COMMANDS` says in a few words what a verb does to people, since the docstring is for a model.
- A verb whose argument is code is no command of a person: one typed plain words behind `goal`, and they ran in the shell. Let a `@command` in `window.py` send them by `send("say", text=..)`, and the agent names the code, as `goal` in the kit `tasks`.
- A name says what the verb does to a person who read no guide, as `drop_wish` and `pr_threads`, since names of all kits stand in one list and one program: `drop` or `account` says neither of what nor whose. A command of the window with the same name goes first, in silence: `git grep -nE 'def NAME_?\(' crates/furb-client/widgets`. Who types an older word of furb itself is led by `OLDER` in `crates/furb-client/widgets/input.py`.
- `design-kits` says which of two verbs with one name stays. One that only another kit or a command calls has no docstring.
- A verb with nothing given is a look: it says what stands, what is used of it and the words that change or end it. People type the name alone to see where they are. Only a value that somebody wrote ends a thing, and `None` stands for what he left out.
- What a verb returns is told to the person who typed it, so a `say()` of the same words beside it tells him twice. Say it only when a hook ends the thing by itself.
- An agent seldom prints what a verb returned: what it needs later, such as the next call, goes by `tell(name, text)`.
- What cannot be done raises `Refused` before the verb has changed anything, with the call that works and the real names in it: `` `cargo tset` is not kept. Kept true, …: `cargo test` holds ``. `False` or "nothing found" is read as done. It is one line, since a person sees only the last one, and a command in it ends its sentence or stands before a comma: a press takes the words behind it along.
- First seek a way in which nobody has to be asked, such as one that can be taken back: the kit `guard` asked before a folder went and was turned off after one evening, so now the folder goes into the trash. A question that is left gives him the acts to press, `await ask(typing.Literal["Take it", "Not now"], said, to="@people") == "Take it"`: a `bool` shows `yes` and `no`, which say nothing by themselves. When nobody can undo the yes, `"final": "why"` in the form of `call("ask", "@people", "str", said, {"options": [..], "final": "why"})` lights no answer, as `_card` in the kit `guard`. What he must judge stands in facts of two columns, and of a long text only its first rows with the way to all of it.
- What the text says must be true at each moment. `green` awaits the first run before it says "holds".
- What a person sends can name a thing that is still being made, as a picture that gets small: name it at his key, and let a hook on `say` hold the reply until it is there, with an end of its own, as `_comes` in the kit `images`. Never hold his message or his `enter`.

## 4. A program of the kit

What `agent.py` cannot do, such as to open a connection, stands in a program beside it, as `web.py` in the kit `web`. It says why it failed on stderr in words that the agent can act on, and exits with 1. A program that answers for a model prints lines of JSON: read `kits/PROVIDER.md` and `kits/providers/openai.py` before you write one.
What takes a second or more to open, such as a browser or a login, or must outlive one call, is held by a process that the first call starts and that answers the others at a socket, as `hold.py` in the kit `mcp`: it pays from the second call on. No session ends that process: it ends itself after ten minutes with no request, and one that finds its socket dead starts the next.
A request that ran out of time may have been done there: before a verb tries again, let it ask the server for the thing, or send a key that makes the second try the same one.
`try.py` runs it against a stand-in server on this machine, with a planted fault for each case: it closes in the middle, answers late, answers nonsense. The head of `kits/providers/check.py` shows its words, and a step `try` of `check/play.py` runs it in a play.

- A program that stays with furb joins by `$FURB link`, again after each end, and never begins `furb serve`: the link gives whole lines alone, and a daemon that a job begins itself stays a part of that job, with its variables. Who asks once at the socket takes a line only with its `\n`.
- A program that lives on, as the server of the kit `voice`, reads nothing from the folder of its kit after its start, since a later release takes that folder away. It copies what it serves into the folder that the kit keeps under `$FURB_HOME` or `$FURB_PROJECT`, or goes, as one that begins at each login must, by a link there that it moves itself once a newer furb lies elsewhere: `points` in `kits/remote/look.py`.
- A program that a kit keeps running is found again by words of its command that never change. It runs `$FURB`, the program of the daemon that began it.
- A `Program` that ends by itself says so in its last line, and the window lets go of it at that line, since its end is told a moment later: what a person does between the two goes to a program that is gone.

## 5. Before you commit

- Read the verb with its docstring alone, as one who knows nothing else: when do you call it, and what do you get?
- An agent reads 1,000 tokens of a kit at most. A repository of its own holds 10,000, without its license and its `README.md`, or what its `kit.toml` says, as `size = { tokens = 12000, why = "it reads the sessions of five programs" }`. That number goes up by a word of the owner of furb alone, as each bound of furb.
- Write a skill into `skills/` when a verb needs more than its docstring: how to do the work well with it, and not what the verb does.
- Ask last what a person sees of it: nobody trusts a kit that works in silence, and one that tells each step is turned off.
