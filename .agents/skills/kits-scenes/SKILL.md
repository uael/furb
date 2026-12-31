---
name: kits-scenes
metadata:
  furb: laws.py
description: Use before you write, play or repair the check.py of a kit of furb, a law of the engine with its scene, or a planted fault of either, and when one is BLIND.
---

# The scenes of a kit

What a check is for stands in the skill `testing`, and how the first `check.py` of a kit is written in `kits/README.md`.

A law is a function with one sentence in the present. `kit.prove` plays it on the kit as it stands, where it must hold, and on a copy in which `new` stands for `old`, where it must break:

```python
def waits(w):
  """The first write in a folder waits until the agent has read the rules of that folder"""
  got = w.go("await write('deep/b.txt', 'x')")
  assert "Deep rule" in got and not (w.folder / "deep/b.txt").exists(), got

prove(str(pathlib.Path(__file__).parent), {waits: ("old text", "new text")}, files={"deep/AGENTS.md": "Deep rule"})
```

## Play it with no wait

| What | How |
|---|---|
| The laws of a kit with their planted faults, in seconds, and its tokens | `print(await laws("kits/NAME"))`, or its folder outside, and the name of a story behind it plays that one alone |
| What an agent reads of a kit | `python3 -B check/kit.py kits/NAME 'await verb()' +60 '/command' '@words of a person' '=true'`. Several kits stand in the first word, with a space between them |
| One law of the engine, with its planted fault | `uv run -q --no-project -p 3.14 python -B .agents/skills/kits-scenes/one.py 'words of it'`, which plays no walk |
| All laws of the engine, then walks of chance | `uv run -q --no-project -p 3.14 --with python-minifier==3.4.0 python -B check/engine.py 300`. When `engine.py` changed it writes `engine.min.py` anew and ends as a fault: commit both |
| Any of these with your files alone, while others change the engine | `python3 -B .agents/skills/testing/trial.py PATH .. -- COMMAND` |
| Whether a planted fault was seen for its own reason | In a copy with the fault `assert 0, w.past()` shows what the law read, where a `print` shows nothing. A step waits 5 s, so at a high load a play breaks before the fault: `see/20 WORDS` |

- What a time limit ends behind `| tail` shows nothing at all, and `python` keeps what it printed: write to a file with `PYTHONUNBUFFERED=1`, and read the end of that file. A play that never ends says where it waits by `faulthandler.dump_traceback_later(100, exit=True)` in a script that imports `check` and plays its one law.
- Build a next step in a copy, so that the tree holds no half edit: `$TMPDIR/w/furb-NAME`, since `look()` asks for the kit by its NAME. `check/kit.py` and `prove` take that folder, so its `check.py` calls `prove` with its own, as above: with "kits/NAME" there a copy proves the tree.

## A law

- `w` is the agent under the real engine, with a clock and an outside that you hold. `w.go(step)` does one step and gives what the agent reads of it, with the words of the step itself, so seek one that only the run puts together: a program, `"/green('x')"` as a command, `"+60"` a minute. That command runs by the hand of `furb`: where a verb looks for `@`, take `w.step("run", "green('x')", "@ada")`. `w.say("Hi")` lets a person speak, `w.step(*event)` sends an event, `w.end(id, value, error)` ends a call of `w.open`, `w.replies()` counts the replies that a model is asked for, `w.past()` is all that it holds, `w.said` what it said, `w.asked` what it asked others. Commands, files and `look.py` are real, below `w.folder`, where `w.put(PATH, TEXT)` lays a file with no shell. A link leads there, so compare a path that git or `look.py` gave with `w.folder.resolve()`. `w.do_bash = lambda *_: None` leaves each command open, for two that meet. A line that a hook sends to furb is answered with the next step, `w.go("+1")`.
- What a `write()` shows wakes the model once more, awaited or not, and so does a printed value: end that reply by `pass` before you judge who wakes, as `_writes` of the kit `green` in the skill `kits`.
- A new memory begins with the kits of `engine.KITS` and no setting of `w.load`: a kit that a law turned off is on again behind `forget()`, so call the hook itself, as `kits['NAME']['MINE']()`. That of a newer furb begins by `me.anew = 1`, with commands of its own: `del w.do_bash` goes before.
- Give a law two of each thing that a name can mix up, and who asks a name of several words, as `Mend the shed.ask7`: a folder with one file hid that a change was noted for its neighbor. Judge what leaves the agent, such as a reply that is asked, and not the value that the call before it wrote.
- A line to furb ends at the function that you give as `w.furb`, so that a refused one did nothing shows only on the real program, in a play. A function with the wrong number of arguments raises, which counts as a refusal of furb: a law was green for that alone. Let it note what it got, and assert that.
- A hook that raises breaks no law by itself: it writes into the past of the agent. So a law also looks for `Error` in `w.past()`.
- A command that goes on for 10 s is ended and stays open, as a long one does: a law that begins something slow, such as a browser, npx or a server, says `w.most = 40` before it. Each law and each fault plays it again: begin none that the law does not need.
- A name that you bind on `w`, or on a class of `World` in `check/play.py`, can be one of its own, such as `said`, `open` or `held`: `git grep -n 'self.NAME' -- check`.
- `=value` ends the first ask that is open, whoever asked it and whom, and of two take `w.end(id, value)` with an id of `w.open`, where a reply stands behind the commands: seek the last that begins with `bash`. One that the agent owes himself stays in his `asks` by both, so let him give it: `w.go("answer('x', [*asks][0])")`.
- An ask that comes while a reply is open stands in the past with the next one: give one more reply before you judge what a copy or a compact keeps. The new start behind a cut comes only once each program is over: `if w.heap.furb.me.anew: w.go("later = 1")` goes before you judge it, or a law of chance looks at the start before and its fault is BLIND. A person who speaks then gets a reply of his own beside it, and the program that you give goes to the last of them.
- The clock begins at 0 and stands until you move it, so a law on a time begins with "+1". `+60` goes to each moment on the way at which something is due, and to no other. So hold a bound on time by both sides: nothing yet at `+89`, and there at `+2` more.
- What a kit does at rest comes after the agent has answered: give a program that ends with `say()`, then `+60`. While words of a person wait, nothing rests.
- A law on one kit knows nothing of the others. What an agent is told at a start or at a compact is played once with all: a play of the way `all` turns on each kit, those outside too.

## A play on the real program

`play.prove("kits/branch", {name: ("""branch window 2 | WORDS\nopen\nsee WORDS""", (old, new))})` plays a story of a kit as one of `check/stories.toml`, with that kit on. `check/play.py` says each step at its top. `play.prove` takes one fault for each law, and `prove` of `kit.py` a list. The words that a law seeks also stand in a traceback, so a law on a program `web.py` says that `web.py", line` stands nowhere.

- In a step `model` each `\n` begins a new row of the program, also inside a string: write `chr(10)` there.
- Wait for what is so and never for the hint of a key, since the foot names fewer keys once somebody makes it calmer. `state rests` is an agent at rest, in a play with no window: once one is open a play reads the screen, so wait for words there.
- `see` looks where the last step acted, so behind `$`, `do`, `begin` or `in` a step of the window comes first, as `window 1`: a red with no screen, only `exit 0`, is this. What another session read is seen by `holds/60 furb log NAME | grep -F WORDS`: a play waits by it before it ends that session, since a window shows what he did before the session has it. When the agent gets the same words by its rest too, leave that line out by `grep -v`, or the story is BLIND.
- `see` finds its words also in the code of the reply, which the window shows while it runs: wait for what the work left behind, `holds/30 grep NEW a.txt`, then `window 1` and `see Done`.
- `send /NAME` types behind what stands in the input, so the command goes out as words of a person: `key ctrl+k ctrl+u` goes before it.
- The first line of the window names the session by the first message, so `once` counts those words there too: say something else first.
- What moves by the clock, as a film or a notice, lasts longer than a slow machine takes to look: frames of 0.5 s held, those of 0.2 s did not, and a clock that counts is awaited from a second on, never at that one. A stand-in for something slow takes longer than the whole wait by its first step: with work beside it this Mac hides that, and GitHub shows it.
- A reply that raised is asked again, so give it a next one. A reply goes to whichever agent is asked first: before you queue those of a second session, give the first one a reply for its last wake, such as that of an open task, and see it.
- A stand-in that holds a look until a file `go` stands holds each try of it, since furb stops one after 10 s and asks again. That of a server ends by itself: `python3` with no argument reads its stdin for ever. What holds much, such as a model of 2 GB, ends when its play is killed too, where no `finally` runs: let it read a stdin that nobody writes to, and end with that. One that closes a socket on bytes that it never read takes away what it had sent: let it end its side by `shutdown(SHUT_WR)` and stay.
- A probe by hand in a new `FURB_HOME` with no `furb.toml` asks a real model by the login of this machine, as soon as its agent has something to answer: one word cost two replies. Set the model to a script there, as `World` of `check/play.py` does.

## A planted fault

- `BLIND` says that the law holds with the fault too. First ask whether the law comes to that code at all: put a `raise` there. When it was seen before, a word that the story waits for comes later now, and the moment that the fault needs is over: wait for a sign of that moment itself.
- A law that stands in no table is played by nobody, and its fault neither. A second `def` with the name of one further up replaces it: search `def NAME(` before you name one.
- One that plants by a text that was written anew plants nothing. `prove` and `one.py` say so. When you plant by `replace` yourself, look for the old words first.
- A second way that comes after some seconds, such as a timer, hides a planted fault: the law then has to bound the time. So does a helper that presses a key again for a busy machine: let it act at the words of that one state alone.
- Two ways that mend one fault hide the planted fault of each other: assert what a person sees in between too. A fault that begins a process takes no socket or port that the law itself opens, or the law waits for ever.
- The daemon finds programs by the shell of the person, and never by the `PATH` of a play: `echo "PATH=$P/..:\$PATH" > ~/.profile` before it begins lets it meet your stand-in for `curl`. What a step `$` exports ends with that step: `NAME=1 furb sessions` there begins the daemon with it.
- `gone` waits 20 s, up to 160 on a busy machine, and a window can go over to a newer furb meanwhile: at once is `gone/3`. It is green for what never came there, so let that very window show it first.
- A kit that a play writes beside an open window is read anew with each one behind it: its timers end, and by chance its key goes before or after that of another. Write all of them, then open the window.
