---
name: kits-scenes
metadata:
  furb: laws.py
description: Use before you write or repair a law of the check.py of a kit of furb, or of the engine, with its scene and its planted fault, and when one is BLIND.
---
# The laws of a kit

What a check is for stands in the skill `testing`, a story in the window in `kits-plays`, and how the first `check.py` of a kit is written in `kits/README.md`.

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
| Whether a planted fault was seen for its own reason | In a copy with the fault `assert 0, w.past()` shows what the law read, where a `print` shows nothing. A step waits 5 s, so at a high load a play breaks before the fault: `see/20 WORDS` |

- Build a next step in a copy, so that the tree holds no half edit: `$TMPDIR/w/furb-NAME`, since `look()` asks for the kit by its NAME. `check/kit.py` and `prove` take that folder, so its `check.py` calls `prove` with its own, as above: with "kits/NAME" there a copy proves the tree.

## A law

- What must never be, such as two runs of one command at once, is a law of its own, over the orders that you can think of.
- `w` is the agent under the real engine, with a clock and an outside that you hold. `w.go(step)` does one step and gives what the agent reads of it, with the words of the step itself, so seek one that only the run puts together: a program, `"/green('x')"` as a command, `"+60"` a minute. That command runs by the hand of `furb`: where a verb looks for `@`, take `w.step("run", "green('x')", "@ada")`. `w.say("Hi")` lets a person speak, `w.step(*event)` sends an event, `w.end(id, value, error)` ends a call of `w.open`, `w.replies()` counts the replies that a model is asked for, `w.past()` is all that it holds, `w.said` what it said, `w.asked` what it asked others. Commands, files and `look.py` are real, below `w.folder`, where `w.put(PATH, TEXT)` lays a file with no shell. A link leads there, so compare a path that git or `look.py` gave with `w.folder.resolve()`. `w.do_bash = lambda *_: None` leaves each command open, for two that meet. A line that a hook sends to furb is answered with the next step, `w.go("+1")`.
- What a `write()` shows wakes the model once more, awaited or not, and so does a printed value: end that reply by `pass` before you judge who wakes, as `_writes` of the kit `green` in the skill `kits`.
- A new memory begins with the kits of `engine.KITS` and no setting of `w.load`: a kit that a law turned off is on again behind `forget()`, so call the hook itself, as `kits['NAME']['MINE']()`. That of a newer furb begins by `me.anew = 1`, with commands of its own: `del w.do_bash` goes before.
- Give a law two of each thing that a name can mix up, and who asks a name of several words, as `Mend the shed.ask7`: a folder with one file hid that a change was noted for its neighbor. Judge what leaves the agent, such as a reply that is asked, and not the value that the call before it wrote.
- A line to furb ends at the function that you give as `w.furb`, so that a refused one did nothing shows only on the real program, in a play. A function with the wrong number of arguments raises, which counts as a refusal of furb: a law was green for that alone. Let it note what it got, and assert that.
- A hook that raises breaks no law by itself: it writes into the past of the agent. So a law also looks for `Error` in `w.past()`.
- A command that goes on for 10 s is ended and stays open, as a long one does: a law that begins something slow, such as a browser, npx or a server, says `w.most = 40` before it. Each law and each fault plays it again: begin none that the law does not need.
- `=value` ends the first ask that is open, whoever asked it and whom, and of two take `w.end(id, value)` with an id of `w.open`, where a reply stands behind the commands: seek the last that begins with `bash`. One that the agent owes himself stays in his `asks` by both, so let him give it: `w.go("answer('x', [*asks][0])")`.
- An ask that comes while a reply is open stands in the past with the next one: give one more reply before you judge what a copy or a compact keeps. The new start behind a cut comes only once each program is over: `if w.heap.furb.me.anew: w.go("later = 1")` goes before you judge it, or a law of chance looks at the start before and its fault is BLIND. A person who speaks then gets a reply of his own beside it, and the program that you give goes to the last of them.
- The clock begins at 0 and stands until you move it, so a law on a time begins with "+1". `+60` goes to each moment on the way at which something is due, and to no other. So hold a bound on time by both sides: nothing yet at `+89`, and there at `+2` more.
- What a kit does at rest comes after the agent has answered: give a program that ends with `say()`, then `+60`. While words of a person wait, nothing rests.
- A law on one kit knows nothing of the others. What an agent is told at a start or at a compact is played once with all: a play of the way `all` turns on each kit, those outside too.

## A planted fault

- Plant the mistakes that you could make next month: the check of the person dropped, the old run believed, the setting read once.
- `BLIND` says that the law holds with the fault too. First ask whether the law comes to that code at all: put a `raise` there. When it was seen before, a word that the story waits for comes later now, and the moment that the fault needs is over: wait for a sign of that moment itself.
- A law that stands in no table is played by nobody, and its fault neither. A second `def` with the name of one further up replaces it: search `def NAME(` before you name one.
- One that plants by a text that was written anew plants nothing. `prove` and `one.py` say so. When you plant by `replace` yourself, look for the old words first.
- A second way that comes after some seconds, such as a timer, hides a planted fault: the law then has to bound the time.
- Two ways that mend one fault hide the planted fault of each other: assert what a person sees in between too. A fault that begins a process takes no socket or port that the law itself opens, or the law waits for ever.
