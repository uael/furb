# Config

furb reads `config.json` in the config directory of the user (`~/.config/furb` by default), then `.furb/config.json`
and `.furb/config.local.json` of the project, which git ignores. A later config wins for each key that it gives. A
worktree with no `.furb/config.local.json` of its own reads and writes the one of its main checkout.
[`models.md`](models.md) says the keys of the models and the providers, and [`skills.md`](skills.md) the key
`skills`. The verb `config` of the daemon, as `docs/protocol.md` says, reads each key with its value and the layer
that gives it, and changes it.

## The schema

A schema names the keys, as the settings of VS Code do. Each key has a property: its `type` (`boolean`, `integer`,
`number`, `string`, `array` or `object`), its `default`, which holds when no config gives the key, its
`description`, under `enum` the values that it takes when it takes only some, and under `scope` the layer that a
change of it writes when the change names none: `user`, `project`, the default, or `local`. Under `items` it gives the
property of each value that a list or an object holds, as `{"type": "array", "items": {"type": "string"}}`, and a change
that holds a value of another kind is refused. Under `format` it says what a text names, and under `names` what the
names of an object are: `model`, a model that the machine offers, or `actor`, a model with or without an effort. A
client offers them as he writes, and the key takes a text that the machine does not offer now. A format that furb does
not know says nothing. A name in an object of furb takes the scope of its object, and `skills` takes `local`, so a
person turns a kit on or off for this machine, in the config that git ignores. furb names the keys that it reads:
`max_thinking_tokens`, `automatic`, `fallbacks`, `classes`, `providers`, `skills`, `program_status` and `theme`. A
change of a key through `/config` or the protocol refuses a value that its property does not take, and writes nothing. A
key that no schema names stays as the config gives it.

The key `program_status` is for the window: a terminal that shows the state of programs, as Rex does, answers
the query of the Program Status Protocol, and the window then tells it the state of the session and of each thread
that is not idle, and sends it no desktop notice. A config sets it to `false` to turn that off, and the window
reads it as it starts.

A terminal that starts its programs again after a restart, as Rex does, gives the window a token, and the window
then reports through the Program Resume Protocol (OSC 7577) the command that brings it back:
`furb-window --resume <file>`, with `--read` at its end for a window that only reads. The window keeps in that file,
in the folder `window` of the cache of furb, the thread that it shows, its place in the feed and the draft, and it
opens there again. When he leaves the window, it takes the command back and removes the file. Rex runs only a
command that a rule of its `init.lua` trusts, so it needs this one, with `~/.cache/furb/window` on Linux:

```lua
rex.set("resume.trust.furb", {
  command = { "furb-window", "--resume", rex.match.under("~/Library/Caches/furb/window") },
  flags = { ["--read"] = "keep" },
})
```

The key `theme` is for the window too: the name of its theme, `furb` by default, or one that [`themes.md`](themes.md)
says how to write. It takes the scope `user`, and the window takes a change of it at once.

A kit adds keys of its own: its manifest names a JSON file under `config`, whose `properties` give each
key by its name, as the `configuration` of an extension of VS Code does:

```json
{"properties": {"folder": {"type": "string", "default": "notes", "description": "The folder of the notes."}}}
```

The configs hold these keys under the name of the kit, as `{"notes": {"folder": "journal"}}`. An official
kit carries its file of keys in the crate, as `naming` does for its key `actor`, the actor that names the
session. `/config` in the window lists the keys of each kit under its name, each in words with what it does and its
value, and names the layer of a value that a config gives. The chosen row names its key as a config writes it. It flips a
boolean, takes the next of the values of a key that takes some values only, and takes any other value as he writes
it. A list or an object opens as a form: a row for each value of the list, or for each name of the object, one that
adds, and rows that move a value of a list, remove a part or write the part as JSON. Each part opens in turn, and the
changes stand in a draft that no config holds until he saves it, so a value that furb takes only whole, as an account
with its name and its token, is never written in part. A draft that a config refuses stays, and its row says that it is
not saved. `providers`, `classes` and `skills` ask for a name, then open the value of that name. Under the text that he
writes stands what it can be: the models or the actors of the machine, the values that the key takes, or the names that
the objects beside a new one hold. The text finds the best one, which enter takes, and the row over it takes the text as
it stands. A change in the window goes to the layer of the scope of the key, but to the layer that gives the value when
that layer wins over the scope, or when the value is a list or an object: the row that saves names that layer, and
another row takes the key out of it. A kit that takes a name of a key of furb does not load, and the root is told why,
so it names no key and no read of
the configs fails. Its word reads its keys as `read("settings://notes")`, a JSON object of each key
with the value that a config gives, else its default, as `{"folder": "journal"}`; it reads them where it runs, so a
change through `/config` holds from the next read. `read("settings://")` gives each key of the configs, and the name
of a key of furb its value, as `read("settings://automatic")`. The process of a kit reads its keys through the verb
`config` of the [protocol](protocol.md), which `settings()` of its client gives, as `await skill.settings()`, and
each change of a key through the protocol makes the life say the fact `configured`, with the key and the value that
wins for it after the change, which the process hears as each fact of its life. A file of keys that is missing or is no schema names no key, so
`/config` still reads and changes the configs and can turn that kit off, and `read("settings://notes")`
says why.
