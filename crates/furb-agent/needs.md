# What the host does

## The image

The builder runs `kernel.py` as the module `kernel`, imports what each heap shall have at hand (`json`, `pathlib`, ..), and calls `kernel.begin(engine, kits)`, then `kernel.seal()`. `kits` has the text `load("web", ..)` of each kit that is on, so all with the same ones share an image. One that calls something or reads `me` as it loads raises: then the image has no kit, and each comes by a `set`. Its one door is `_furb.library(name) -> bytes`: `p` or `m`, then the text of a module that the image lacks, or nothing. Behind a space stands who goes on now: a program, or behind `@` whose hook or job it is: a kit, `__main__` for the agent, or the name of the job. Then `kernel.step(data) -> bytes` takes each event, and gives what `Said` in `lib.rs` names.

## Events, each as `[now, row, [kind, ..]]`

| Event | When |
|---|---|
| `["set", code]` | the host puts something in place: `me.name, me.model, me.cwd = "main", "opus/high", "/home/ada/shop"`, `me.zone = 3600`, his seconds ahead of UTC, `load("web", text, settings={..}, folder="/../kits/web")` for a kit that changed, `load("web")` for one that goes, and right before the `done` of a reply `me.used, me.window = 123456, 1000000`: the tokens that it read, and that its model can read or 0. A raise goes out of `step`, and the host takes the heap from before |
| `["begin"]`, `["begin", state, names]` | `names` as `{name: [its line, the length of its part]}`, each part by `_furb.library(" part NAME")` in this step alone, and `me.history` whole. It comes after the sets of a new heap, at birth with nothing, else right behind the `set` of `crosses.py`. When that step fails the heap of before goes on, and hears `me.cut, me.anew = loop.row, False` in place of a `begin` |
| `["say", who, text]` | words to this agent. `who` holds what they are about: `@ada about src/log.rs:12`. A name with @ is a person. What one says to another, `@ada to @bob`, wakes no agent and is read with its next reply |
| `["say", id, text, type]` | words that want a value of this type. The id is the name that the agent answers, one for each ask of all sessions: `ask12` of itself, `main.ask12` of another agent, `@ada.ask3` of a person. The text says who asks |
| `["run", code, who, did]` | a program that somebody else wrote. `who` is `@ada`, the name of a session or `furb`, and `did` what the press of a person did by it, in its words, or "". The engine calls `run` with the same words, and the host gives `code` as the text of a reply |
| `["wrote", id, text]` | the next part of a program, in order |
| `["done", id, value, error, stopped]` | the end of a call. `stopped` is there where somebody stopped it: `@ada`, the name of a session, or the program that did. Of a program it is the end of its text, and no agent reads its value. With an error what ran stands, and the agent reads it and is asked again |
| `["clock"]` | the time in `clock` of the last step has come |

## Calls, each as `[kind, by, ..]`

`by` is the program with its line, `reply3:12`, or nothing. The id of a call is its kind and its row: the first call of the event in row 7 is row 8.

| Call | Value that `done` gives |
|---|---|
| `["bash", by, command, stdin, timeout, cwd, ok, program]` | `[first line, output, code, fails]`, also where it was stopped, the first line as `$ cargo test, exit 1, its two ends: all of it stands in PATH`. `fails`: a fault for its program, which the host judges by `ok`, as the text of `bash()` says. One with no code of its own has null, and `error` says why. A kit's `program` gets the command last |
| `["read", by, path, cwd, code]` | `[path, text]`, for a folder its names. With `code` it is a def, and its text is that code |
| `["write", by, path, text, cwd, before]` | `[path, text]` as it stands then. With what somebody else changed at other lines since `before` it is `[path, both, null, text]`. The same lines are an error. For `furb://__main__/name` it sends `["set", "define(path, text, names)"]` first, for `furb://web/name` it writes the file of the kit and loads it, for `furb://furb/name` the file of the engine |
| `["ask", by, to, type, text]` | the value |
| `["kit", by, name]` | a line such as `web is on`, after its `load` |
| `["run", by, code, who, did]`, `["reply", by, model, same, rows]` | null, or what the reply used, after the text. A reply keeps the first `same` rows of the request before and adds `rows`, each a name and the Python that ran under it. What stands in the engine behind the line `# My setup` is its first program, `first-kits`, so no provider gets it as `system` too |
| `["answer", by, id, value]`, `["answer", by, id, null, why]` | none: who asked gets the value, or why as the error |
| `["say", by, to, about, text]` | none. With no `to` it goes to the project: the sessions whose agents work in one folder |
| `["stop", by, name]`, `["pause", ..]`, `["resume", ..]` | none. A name of the agent itself is done already. Of a call, the process and its clock end or stand. Of an ask, who owes it runs `stop(id)`, or who asked gets an error. No name is all |
| `["told", by, who, text]` | none: what came into the past, for the window at once. A name such as `first-folder` bears what a program of its setup read, and `past` the text that `forget()` left for all before, with `true` behind it by /clear. The row at which a program ended bears `raised` or `stopped` there |
| `["commands", by, kits]` | none: for each kit `{name: [parameters, about]}`, each parameter as Python writes it, with `=None` for any default. Under `""` stands what a person typed |
| `["begin", by, state, names, crosses]` | none: a new heap gets both, `names` as `{name: [its line, its part of the state]}`. When `crosses` names no `crosses.py` of now, the host sets that one and the call comes again |
| `["furb", by, line]` | `line` is one of `furb-protocol` without its key. It has the rights of the agent, whose session stands in for an empty `in`. The value is that of `Given`, or the row of `Kept`. `Refused` is the error, behind what was printed. An `ask` or a `run` of another session waits for its end |
| `["look", by, kit, function, words]` | the JSON that this function of its `look.py` gives. The error of one that is late has `it had no end after`: where a hook asked and no program awaits it, nobody is told |

## The host

- **A new heap** is birth, /clear, a compact and a release, which sets `me.anew` once `running` holds no `first`, as /clear does. It comes once nothing runs.
- **A copy, a way back, a restart** are a log that is opened at a row, in the engine that wrote it. In a copy the host ends each open call by `done` with an error that names the source, and says who the copy is, and in `me.of` of whom. After a way back comes `["went", to, row]`, from `row` to `to`.
- **A step without an end:** it takes the heap from before, stops the program that went on last, or its kit by `load(name)`, says why by `say`, and brings the event again. With none named, a `wrote` stops its program and a `done` comes as an error.
- **A call whose stop stands in the same step never starts**, and one that is paused there starts at its `resume`.
- **Rows to messages:** those named `program ..` are the words of the model, all others what it reads.
