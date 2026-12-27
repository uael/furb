# A program that asks a model

A kit whose `kit.toml` has a `[provider]` asks models for every agent. `kits/providers` is the one that furb brings, and `check/scripted` the smallest one: it costs nothing, and proofs alone use it, by `kits.scripted.from`.

```toml
[provider]
program = "ask.py"        # begun as `python3 -B <folder of the kit>/ask.py`: Python 3.9 or newer, nothing installed
models = ["scripted/*"]   # the names that it answers. Of two kits that fit, the longer pattern wins, so "*" takes the rest
```

## A reply

The host makes a folder for the reply, writes `ask.json` there, and begins the program in it as a process group of its own, with stdout to the file `out` and stderr to `err` beside it. So a daemon that ends cuts no reply: the next one reads `out` from where it stood.

| `ask.json` | |
|---|---|
| `agent` | the id of the session, the same for its whole life |
| `model` | what `me.model` holds, whole, as `codex/gpt-6.3-astra/high`: the program alone knows its efforts |
| `system` | the engine and the instructions |
| `history` | the whole past, `[[name, python], ..]`: the first `same` rows of the call `reply` before, then its new ones. The last row is a `turn` |
| `settings` | the table `kits.<name>` as it is now, with the defaults of `kit.toml` |
| `images` | the folder with the picture of each `[image NAME]` in a row |

`FURB_HOME` stands in its environment, and what it keeps is in `$FURB_HOME/<name of the kit>`.

`out` has one JSON object in each line:

| Line | What it says | What the host does |
|---|---|---|
| `{"text": "x = 1\n"}` | the next whole lines of the program | `["wrote", id, text]` |
| `{"thinks": "First"}` | the next words of a thought, or `""` for one with no words | shows them to people, and to no model |
| `{"waits": "why", "until": 1766700000}` | the reason alone, and when it goes on, or null. The window says before it that furb goes on by itself and when, or that it waits for him: then `why` begins with the command that he presses, as `/login codex a. `. A command at its end, as ` /ask_again`, is a press too, and he need not use it. `"turn": true` beside it says that nothing is wrong yet, as while a model thinks without a word: a script waits on. `""` says that the wait is over | shows the last one until another line comes |
| `{"used": {..}}` | what it cost so far. The last one counts, also of a reply that was stopped | keeps it |
| `{"done": ""}` | the program is whole | `["done", id, used, null]` |
| `{"done": "class: why"}` | it broke off, and what came stands | `["done", id, used, "class: why"]` |

The classes: `cut` (the maker left in the middle: what ran, ran, and the agent is asked again with that in its past), `too long` (the past), `too much` (the reply), `refused` (by a safety check). Nothing else ends a reply: **the program itself waits** for a limit, a busy host, a lost network and a missing sign-in, and goes on by itself. So text is never taken back, and no statement runs twice.

`used`: the tokens `read` (from the cache), `written` (into it), `new` (neither), `out`, and `kept` (to keep it warm meanwhile, counted as `new`). `lasts`, for how many seconds more the past stays in the cache with nobody at work, or null. `usd`, what that costs by the list, or null when nobody knows. `plan`, whether a subscription covers it. `by`, the account that answered. `model`, its exact name, which can be another one than was asked while that is at its limit, and `was` the one for which the name stood until now, said once. `reads`, how many tokens it can read, or null. `limits`, by the name of each limit its used share and its end, as `{"5 h": [0.42, 1766700000]}`.

What the host holds:

1. **`done` ends the reply, and not the end of the process.** It can live on for some minutes to keep the cache warm. Leave it and its folder alone: it ends by itself, and at once when the next reply of the agent begins. When the agent is paused, its past was cut or its session ends, stop it as in 4: nobody pays for a past that rests.
2. **A process that is gone with no `done`:** with no `text` in `out` begin it again in the same folder, else take it as `cut: the program stopped`.
3. **When the model or a setting of the kit changes before the first `text`,** stop it and begin another one in a new folder. So a person who takes another model or signs in ends each wait.
4. **A stop** is SIGTERM to its group, and SIGKILL two seconds later.

## Rows to messages

A model reads one Python program: each row is Python, and you add no word. Between two rows `turn` all rows `program ..` are the words of the model, joined, and all others are what it reads next, with a line end between them. A picture goes right behind the row that names it. Every agent of a folder begins with the same rows `first`: set a mark for the cache behind the last one. The same rows give the same bytes for ever, or nothing comes from the cache: the host changes no row that it sent.

## What there is

`ask.py models` reads `{"settings": {..}}` from stdin and prints one object, within seconds, also with no network:

```json
{"first": "codex/gpt-6.3-astra/high", "names": {"cheap": "codex/gpt-6-luna"},
 "models": {"codex/gpt-6.3-astra": {"efforts": ["low", "high"], "takes": ["image"], "reads": 1000000, "by": "second", "why": null}},
 "accounts": [{"name": "second", "of": "codex", "who": "ada@example.com", "why": "at its weekly limit", "until": 1766700000, "limits": {"week": [1, 1766700000]}}]}
```

`takes` says what it reads, as `image`, or null when nobody knows. `by` is the account that would answer now, else null and `why`. The accounts of a service stand in the order in which they serve. `first` is the model of a person who chose none, and `names` says which one a word means while no setting does.

## Sign in

`ask.py login SERVICE [NAME]` reads the same object as the first line of stdin and talks in lines: `{"open": "https://..", "says": "Sign in on this page"}`, `{"asks": "The code that the page shows"}`, whose answer it takes as a line on stdin and which no log may keep, since it can be a key, `{"set": {"accounts": [..]}}`, settings of the kit that the host writes for this person, and at last `{"done": "", "says": "second is signed in"}` or `{"done": "why not"}`.

## What `kits/providers` is told

`kits/providers/kit.toml` says what each setting does. With nothing set the sign-ins of this machine serve.

```toml
[kits.providers]
order = "reset"
fallback = ["codex/gpt-6.3-astra"]  # goes on at a limit of all accounts, and after a safety stop
accounts = [
  { name = "second", of = "codex", login = { file = "~/.config/furb/second.json" } },
  { name = "openrouter", of = "openrouter", key = { file = "~/.config/furb/openrouter.key" } },
]
```

## A maker of your own

For a service with an API of its own a kit brings one file, its maker, which only translates. `kits/providers` asks by it, so accounts, limits, fallback, the cache, `/login` and `/usage` are the same as for all others.

```toml
[provider]
with = "providers"           # the kit whose program asks
maker = "quill.py"        # the file. Its name is that of the service, as in `of = "quill"` and `/login quill`
models = ["quill-*"]      # the names that it answers. With no `/` in any of them they are called as they stand here, else `quill/<name>`
```

The head of `kits/providers/ask.py` says each def of a maker, and `check/maker` is the smallest one. Its settings, the table `[kits.<name>]`, stand in its dict `OWN` before the first call, and `common.py` of `kits/providers` is there to import. A fault in it stops no other service: the reply waits, says which kit does not begin and why, and goes on once the file is mended. While `providers` is off, yours is too.

The `check.py` of such a kit adds its small model to `SMALL` and itself to `BROUGHT` of `kits/providers/check.py`, and writes a stand-in for its service. Then each play there that is not of one maker is played on yours. https://github.com/uael/furb-subscription does so.
