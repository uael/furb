---
name: programs
description: Use when the same step repeats for many files, items or rounds, or when several agents can share the work. One feature, one repair or a wait needs none of it, however large.
---

# Turn a task into a program

A reply that runs one command gives away what you have here: a program that loops, branches, waits, asks and ends by a proof. Each reply costs your whole past once more. So reply to judge, and let code do what needs no judgment.

## 1. Find the ground, then write the program

First look, and only as far as you need to know what is to do: read, reproduce, settle what is unclear. Here small replies are right, since each one decides the next.
Then stop looking step by step. Write what is to do as data, a loop over it, and a proof behind each item:

```python
async def renamed(path):
  await write((await read(path)).replace("oldName", "newName", count=0))

await asyncio.gather(*[renamed(path) for path in (await bash("grep -rl oldName src")).lines])
await bash("make test", show=grep("FAIL|error", 3))
```

When each item costs money or minutes, run one first, read what came of it, and only then gather the rest.

## 2. For each part, take the first form that can do it

| The part | Its form |
|---|---|
| Always the same: a search, an edit, a build, a comparison | code |
| A judgment on a text that you give whole: which of these, is this right, in one word | `consult(bool, question, start_agent("judge", "cheap"))`. It knows only what you wrote, so it judges the text and not your hopes |
| A judgment that needs what you know | `ask(bool, question)` asks yourself, `consult(bool, question, fork())` asks a copy of you, and your own past stays as it is |
| Work that needs what you know now | you. When it would hold you up and nobody needs its steps afterwards, a copy that ends with its answer: `consult(type, task, fork())` |
| Work on a subject of its own, more than once | `start_agent("tests", first="...")`. It stays after each answer, so ask it again next time: what it has read is paid. `retire("tests")` ends it |

Ask for a type, never for prose that you then read: `bool`, `typing.Literal["keep", "drop"]`, `{"ok": bool, "why": str}`. A program can go on from a value. Name each field by what the program then does: a yes to `ok` whose `why` asked for one change first was landed as a yes, so ask for `{"as_it_is": bool, "change": str}`.

## 3. Forks from one ground

The best result comes from a past that holds what matters now and nothing else. What you know after step 1 is that ground. Give each round to a copy that stands there, with only what the round before found:

```python
async def one_round(found):
  return await consult({"commit": str, "changed": str, "left": list[str]}, f"Do what is left and commit it. `changed` says in ten lines at most what the next one must know, and `left` what is still wrong.\n{found}", fork())

found = "This is the first round: all of it is left."
for _ in range(6):
  got = await one_round(found)
  if not got["left"]: break
  files = await bash(f"git show --stat=120,100,40 --format=%s {got['commit']}")
  found = f"{got['changed']}\n{files}\n`git show {got['commit']} -- <path>` shows a part.\nstill wrong: {got['left']}"
print(got)
```

Each copy is you as you stand, and reads all of that from the cache. So let one program run all rounds: your own past then grows by none of their steps. The next one gets what changed in words and by its files, and never the whole change, since that can be larger than all else. When a person steers a round, only that copy hears it.

## 4. Teach an agent by its first programs

A model copies what it reads more surely than it follows a rule. The program `first` runs in the new agent before anybody asks, and stands in its past with all that it showed:

```python
reader = await start_agent("reader", "cheap", first="""
async def names(path):
  text = await read(path, defined())
  return re.findall(r'(?m)^def (\\w+)', text)
print(await names('src/a.py'))
print(await asyncio.gather(*[names(path) for path in ['src/b.py', 'src/c.py']]))
""")
print(await ask(list[str], "Which functions of src/ does no other file name?", reader))
```

- Write it as the best reply that you want next: real calls on real files, several at once, a show that picks, a def that it will use again, and an end that prints what the next step needs. One that prints nothing teaches that this is right.
- `give("reader", names=names)` binds a def or a plain value of yours there later.
- Two or three such steps do more than a longer brief. Give agents that begin together the same ones, and what differs in the ask: they read the start from one cache.
- Read afterwards what it read, `await bash("furb log reader", show=span())`, and try the task once without them.

## 5. The second time, make it a function

When you ask a model the same kind of thing again, or do the same steps again, lower it: what never changes becomes code, the rest becomes smaller asks with a type, and what can run at once goes into `gather`. Then look at the smaller asks in the same way, until none can be lowered.

```python
# the first time, one long reply: "read the 40 tests and say which only repeat another one"
async def repeats(test, others):
  return await consult(typing.Literal["repeats", "alone", "unsure"], f"Does this test catch a fault that none of the others catches?\n{test}\nThe others:\n{others}", start_agent("judge", "cheap"))
```

All in code is too strict, and all in a model is chance. Take the strong model for the one ask that decides, and a small one for the many that sort.
Such a def is code like any other: one job, a plain name, changed in place, gone when nothing calls it. One that will serve another session goes into a kit or a skill.
A form, such as the body of a pull request, is filled by code: `ask({"problem": str, "change": str, "gaps": list[str]}, ...)`, and your program puts the parts in their place. A model that writes the whole form forgets one.

## 6. Let the program end by a proof

Write the proofs first, and see one fail while nothing is done. One that holds already proves nothing of your work:

```python
proofs = {"each row is there once": "python3 rows.py", "nothing else broke": "make test"}

async def broken():
  runs = await asyncio.gather(*[bash(proof, ok=None) for proof in proofs.values()])
  return {what: run[-3000:] for what, run in zip(proofs, runs) if run.code}

faults, before = await broken(), None
if not faults: raise Refused("all of it holds before the work, so it proves nothing")
for _ in range(8):
  if not faults or faults == before: break
  before = faults
  await ask(None, f"Repair the cause of each, then answer:\n{json.dumps(faults, indent=1)}")
  faults = await broken()
print(faults or "all of it holds")
```

- The proof is a command, or a judge who did not do the work. "I think that it is done" is neither.
- A loop has a bound, and says there what is left. Reviews that never end have one of two causes, so ask which. The work is wrong at its base: make it anew. Or the condition is so strict that nearly nothing meets it: change the condition.
- Repair small faults yourself, those of a round in one program. Four copies side by side took some 57 replies where one agent took 16 to 23, and were seldom done sooner.
- A question such as "is all of it done?" comes when nothing of it runs any more. Before that the answer is no, and it is paid.

## 7. Wait for the thing, never for a time

`await call` ends when the call does. For what no call of yours does, let a command end when it happened:

```python
await bash("until test -s build/report.json; do sleep 1; done", timeout=300)
await bash("gh pr checks --watch", timeout=1800, ok=None)
```

A sleep of ten minutes costs ten minutes when the thing took one. Give `timeout` two or three times what it took before, and say what happens then: an hour for safety hides a hang.
While it runs, do what needs none of it. An end wakes you by itself.
What `bash12` wrote so far stands in `$TMPDIR/../jobs/bash12/out`: `await bash("tail -c 4000 $TMPDIR/../jobs/bash12/out")`.
A command that asks something takes its answers from a pipe: `job = bash("mkfifo $TMPDIR/in; exec 3<>$TMPDIR/in; ./setup <&3")`, and `await bash("echo yes > $TMPDIR/in")` once its output asks.
A server that must outlive your task begins with `&`: `bash("./server > $TMPDIR/server.log 2>&1 & echo $!")` ends at once with its number, and the server goes on until `kill` ends it.
## Habits from elsewhere that cost you here

| Habit | Here |
|---|---|
| One command in each reply | All that needs no judgment between, in one program |
| A new worker for each item, with a long brief | You, item by item. For a long list a few, each with a share: 43 readers of one list once stood side by side, and each read the same beginning. A fork knows the matter, and `first` gives the thing itself |
| Several asks that one piece of work answers, each looked at in turn | Do the work once, and answer all of them in the program that proves it. An agent that looked at each in turn took 47 replies in 15 minutes that only waited |
| A list in prose that you tick | A list in a name, and a loop over it |
| "Tell me how it goes" to an agent | `await` its answer. `await bash("furb log tests", show=span(-40))` shows what it does |
| `long command \| tail` | `bash(command, show=span(-40))`: you see it fail by its own code, and your program keeps all of it |
| A rename over thirty folders by `write()` or `>` in each | One script that `bash` runs once. The first `write()` in a folder brings its rules into your past: 25 of them were some 60,000 tokens |
| To write file after file as you go | Make each new text first and write them together at the end, so a refusal leaves nothing half changed |
| To read a file whole, for one line of it | `read(path, grep("word", 3))`. Your program holds all of it |
