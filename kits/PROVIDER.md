# Write a provider

A provider is a kit that asks models for every agent. Its `kit.toml` has a table `[provider]`, and its program does what this page says. `kits/providers` comes with furb, and `check/scripted`, the stand-in of the tests, is the smallest one. For a service with an API of its own you need much less: [one file](#a-maker-of-your-own).

```toml
[provider]
program = "ask.py"        # started as `python3 -BS <folder of the kit>/ask.py`: Python 3.9 or newer, standard library only
models = ["scripted/*"]   # the names that it answers. If two kits match, the longer pattern wins, so "*" takes the rest
```

## One reply

For each reply furb makes a folder, writes `ask.json` into it and starts the program there in a process group of its own, with stdout in `out` and stderr in `err`. So a reply survives a restart: the next daemon continues with the same `out`.

| `ask.json` | |
|---|---|
| `agent` | the id of the session, which never changes |
| `model` | all of `me.model`, such as `codex/gpt-6.3-astra/high`. Only your program knows what `high` means |
| `system` | the engine and the instructions |
| `history` | the whole context, `[[name, python], ..]`, whose last row is a `turn` |
| `settings` | the table `kits.<name>` of now, with the defaults of `kit.toml`, and as `machines`, unless the kit has a setting of that name, his other ones, whose models `kits/providers` lists |
| `images` | the folder with the file of each `[image NAME]` in a row |

The program keeps its files in `$FURB_HOME/<name of the kit>`. A kit that one session alone has writes there only once its person let that folder in by the setting `outside`, unless it is a copy of a provider that he has already. `$FURB_OWNER` says whose furb it is, such as `@ada`.

It prints one JSON object per line:

| Line | What it says | What furb does |
|---|---|---|
| `{"text": "x = 1\n"}` | the next words of the program | runs them |
| `{"thinks": "First"}` | the next words of a thought, or `""` for one without words | shows them to the user alone |
| `{"waits": "why", "until": 1766700000}` | why nothing comes, and when it goes on, or null. `""` ends the wait | shows the last one until another line comes |
| `{"used": {..}}` | the cost so far. The last one counts, also for a reply that was stopped | saves it |
| `{"done": ""}` | the program is whole | ends the reply |
| `{"done": "class: why"}` | it broke off. What came before stays | ends the reply with this error |

In `waits`:

- Give the reason alone. The window adds whether furb goes on by itself or waits for the user.
- If only the user can help, begin with the command for it, such as `/login codex a. `.
- A command at the end, such as ` /model`, can be clicked too. A click takes each word behind a command for its argument, up to a comma or full stop.
- Add `"turn": true` while nothing is wrong yet, so that a script waits on.

The class is `cut` when the service left in the middle: what ran stays, and the agent is asked again. It is `too long` for the context, `too much` for the reply, and `refused` after a safety check: furb asks once more, then the user decides. Nothing else ends a reply. **The program itself waits** for a limit, a busy server, a lost network or a missing sign-in.

`used` counts the tokens `read` from the cache, `written` into it, `new` (neither) and `out`, and `kept`, those that kept the cache warm meanwhile, counted as `new`. `lasts` is for how many seconds more the cache holds the context, or null. `usd` is the list price, or null, and `plan` whether a subscription covers it. `by` is the account that answered. `model` is the exact name of the model, and `was`, said once, the one that the short name meant before. `reads` is how many tokens it can read, or null. `limits` has each limit's used share and end, as in `{"5 h": [0.42, 1766700000]}`.

The process:

1. **`done` ends the reply, not the process.** It can go on for minutes to keep the cache warm, and ends by itself, at once when the agent's next reply begins. When the agent is paused, its context is cut or its session ends, furb stops it.
2. **If it exits without a `done`,** furb starts it again in the same folder while there was no `text`: three times, and on and on while it never wrote a line, with the last line of its `err` for the user to read. Else the reply ends with `the program stopped`, with `cut: ` in front after some `text`. So write a line, such as `{"waits": ""}`, before you send anything.
3. **If the model or a setting of the kit changes before the first `text`,** furb stops it and starts another in a new folder.
4. **To stop it,** furb sends SIGTERM to its group, and SIGKILL two seconds later.

## From rows to messages

To the model the whole context is one Python program: each row is Python, and you add no word. Between two `turn` rows, all `program ..` rows joined are what the model wrote, and all others are what it reads next, with a newline between them. An image goes right after the row that names it. All agents on a machine begin with the same rows, up to the last one of `first-machine`, and those in one folder share all up to the last one of `first-folder`: set a mark for the cache after both. furb never changes a row that it sent, and the same rows must always give the same bytes, or nothing comes from the cache.

## Which models there are

`ask.py models` reads `{"settings": {..}}` from stdin and prints one object, within seconds, also without a network:

```json
{"first": "codex/gpt-6.3-astra/high", "names": {"cheap": "codex/gpt-6-luna"},
 "models": {"codex/gpt-6.3-astra": {"efforts": ["low", "high"], "effort": "low", "takes": ["image"], "reads": 1000000, "price": [5, 30, 0.5, 6.25], "by": "second", "why": null}},
 "accounts": [{"name": "second", "of": "codex", "who": "ada@example.com", "why": "at its limit until 12:00", "said": "usage limit reached", "until": 1766700000, "limits": {"week": [1, 1766700000]}, "told": 1766690000, "twin": null}]}
```

`effort` is the one of `efforts` that is sent when the model's name has none, or null when nobody knows. `takes` is what the model reads besides text, such as `image`, or null when nobody knows. `price` is in dollars per million tokens that are new, written by it, read from its cache and written there, or null. `by` is the account that would answer now, or null with the reason in `why`. Accounts come in the order of their use. `told` is when the service last said `limits`, and `twin` names the account above it that is the same subscription and shows them for both. `first` is for a user who hasn't chosen a model, and `names` says what a short name means unless a setting does.

## Sign in

`ask.py login SERVICE [NAME]` reads the same object as the first line of stdin and then talks in lines: `{"open": "https://..", "says": "Sign in on this page"}`, `{"asks": "The code that the page shows"}`, whose answer comes on stdin and stands in no log, since it can be a key (an address in either becomes a link, and `Enter yes to update it` a press that answers `yes`), `{"set": {"accounts": [..]}}` for settings that furb writes (when another sign-in ended meanwhile only the rows that changed, each by its `name` and `of`), and at last `{"done": "", "says": "second is signed in"}` or `{"done": "why not"}`. `-NAME` signs out.

## A maker of your own

For a service with an API of its own a kit brings one file, its maker, which only translates. Accounts, limits, fallbacks, the cache, `/login` and `/usage` stay with `kits/providers`.

```toml
[provider]
with = "providers"        # the kit whose program asks
maker = "quill.py"        # the file, named after its service. A codex.py, chatgpt.py, openai.py or anthropic.py replaces the one here
models = ["quill-*"]      # the names that it answers. Without a `/` in any of them they are used as they are, else as `quill/<name>`
```

The top of `kits/providers/ask.py` lists the functions of a maker, and `check/maker` is the smallest one. Its settings, the table `[kits.<name>]`, are in its dict `OWN` before the first call, and it can import `common.py` of `kits/providers`. An error in it stops no other service: the reply shows it and waits until the file is fixed.

Its `check.py` adds a small model to `SMALL` and the maker to `BROUGHT` of `kits/providers/check.py`, whose tests then run on it, as https://github.com/uael/furb-claude-cli does.
