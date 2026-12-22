---
name: furb-kit
description: Use when you make or use a kit, or a word must outlive its chain, such as a helper, view or tool door.
---

# Make a kit

A kit is a folder whose manifest, `furb.toml`, names a word of python, which each chain where it
plays runs before any other word, so the functions that it defines are there for the model. Extend furb in the smallest
of three ways that serves.

- A def in a word lives with its chain: a chain with a source and a later life run it again. Take it for the work of
  this chain.
- `extend(name, *rungs)` makes a kit: it writes the words of those rungs as the word of the kit `name`. With
  `session=True` the kit lives in the record alone, and plays on each chain of this session and of each later life on
  its record. Without it, the kit lives in `.furb/skills/name` of the project and `.furb/config.json` turns it on, so
  every later session of the project plays it. Give it only rungs that define.
- An official kit lives in furb: a word, a contract, a suite and a process in `.agents/skills`. Take it for what every
  project needs, and ask the operator first.

`enabled()` gives the kits that the life runs. `bound_by()` gives each name that a word of the chain bound, with the
rung of that word. `dump(*names)` gives python that defines each name, which a word of another life runs to define it
again: a function or a class by its definition alone, and a plain value by its repr. Their contract is `furb-kit.pyi`.

## A kit of the session with a view

A request such as a list of tasks with a view is a kit of the session. Define its state and its functions in one word,
then give the rung that bound them, which `bound_by()` names, to `extend`, with `view` naming the value of the root that
holds the tree of the view:

```python
todo_view = {"id": "todo", "node": "list", "items": []}


def todo(*tasks: str) -> dict:
  view = module(scope(ROOT))["todo_view"]
  view["items"] += [{"id": f"task{len(view['items'])}", "node": "text", "runs": [{"text": one}]} for one in tasks]
  return view
```

```python
kit = extend("todo", bound_by()["todo"], session=True, view="todo_view")
todo("write the tests")
```

Each window that mounts the view of the kit draws the tree that the value holds, and draws it again each time that the
value changes. A key `slot` beside the `id` of the root says where the view stands: `"footer"`, over the input, by
default, `"sidebar"`, `"overlay"`, a box over the feed, or `"screen"`, in place of the feed. A node is one of `box`,
`text`, `list`, `table`, `input`, `button`, `hold`, `command`, `progress`, `code`, `diff` and `markdown`, each with an
`id`, as `docs/protocol.md` says under Views: a `hold` node takes the hold of the space bar, and a `command` node takes
each message `/<name> <text>` of its name. A call of `extend` with the same name adds the words of its rungs to the word
of the kit, and each chain plays the new definitions.

## A def in a word

A name that a word binds stays bound in the module of its chain. The word of a kit runs in the module of the kits
of the chain, which holds the names of the engine, and each name that it defines is bound in the module of the chain
too: a name that a word of the chain binds never reaches a function of a kit, so a kit holds each name that it uses. A
word can also rebind a verb of the engine, and it can make an act whose ear answers the reads of a scheme of its own,
which is a door:

```python
def notes(id: str):
  yield "started", id
  while True:
    match (yield):
      case ("read", qid, _, _, path) if path.startswith("notes://"):
        yield "done", qid, Text(path, "kept")


act("notes", "", notes)
```

## The parts of a kit

```text
notes/
  furb.toml   the manifest, which declares the kit
  notes.py    the word: a python module that imports from furb.engine what it uses, and only defines
  notes.pyi   the contract, which it can have: the laws of the kit, one sentence on each line
  SKILL.md    the skill, which it can have: a text that teaches a model the kit, which a load of the kit tells
  test/       the suite, which it can have: one test for each sentence of the contract
  process.py  the World part, which it can have: a process that answers the acts of the kinds that it names
  window.py   the window part, which it can have: a program that each window of a machine that turns the kit on
              starts, and that serves a view of that window, as the microphone of a dictation needs
  themes/     the themes of the window that it gives, which it can have: each a TOML file of colors
  models.json the models that it provides, which it can have: the process answers each turn of them
```

```toml
name = "notes"
description = "Keeps the notes of a chain."
word = "notes.py"
interface = "notes.pyi"
life = "act('notes', '', notes)"
process = "process.py"
acts = ["notes_add"]
window = "window.py"
themes = "themes"
models = "models.json"
```

The words of all kits run in one module, so a word binds no name that another kit binds: a load refuses it with both
kits. A kit that takes the place of such a name, as a default of `compaction`, gives it in its manifest, as
`replaces = ["SHARE"]`.

The life word starts the work of the kit on each chain. The word runs in the sandbox of the engine, which reaches the
disk, the network and each tool only through acts. What it cannot do there, as a call of a server or of a library, is
the World part: a process in any language that the life starts at the first act of a kind that `acts` names, and
speaks to with one frame of JSON on each line of its stdin and its stdout. The file `.furb/config.json` of a project
turns a kit on, or `.furb/config.local.json` beside it, which git ignores, for a kit of this machine alone:

```json
{ "skills": { "notes": "path/to/notes" } }
```

A kit provides models with `models`, a JSON file of each model by its id, with the `window` that it reads, its `efforts`
from least to most and whether it reads `images`, as `{"say": {"window": 200000}}`. Each is the model `notes:say` of the
roster once a config turns the kit on by its folder, and a `stand()` picks it as any other. The life gives the process
each turn of such a model as a frame `ask`, with the actor, the chain, the system prompt, the messages and the settings,
which hold the `session` of the chain and the `max_thinking_tokens` of the turn; the process tells what the model writes
with the verb `wrote`, which runs as the word of a model runs, and gives the turn with `answered`.
The clients of a kit in Python and TypeScript answer them with `asks`, whose function raises `Failed(why, {"kind":
...})` for a usage limit (`limit`, with `until`), a cause that passes (`transient`), a failed sign in (`signed_out`) or
a request past the window (`overflow`), so the life waits as each one asks. Give each `write` the `bill` of the request
so far, as `{"usage": [3000, 7, 0, 2000, 0.25], "account": "work"}`, since the life can end a reply before its turn and
then pays the last bill. At that end the client of Python cancels the task of the function, and the one of TypeScript
aborts the `signal` that the function takes after `write`, so end the request to your model there.

[The page of themes](https://github.com/uael/furb/blob/main/docs/themes.md) says each color of a theme, and
[the guide of the kits](https://github.com/uael/furb/blob/main/docs/skills.md) says each field and the rest.
