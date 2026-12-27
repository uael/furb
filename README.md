<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg"><img src="docs/mark.svg" width="72" alt="The mark of furb"></picture>

# furb

**A coding agent with no tool calls. Each reply of the model is a Python program, which runs while the model is still writing it. The same programs can change furb itself: ask for a new command or a new row in its window, and it is there in the session that you have open.**

It works without asking for approval: [read this before you install it](#install).

[Install](#install) · [The first hour](docs/start.md) · [Write a kit](kits/README.md) · [Why it is so](docs/design.md) · [AGPL-3.0](LICENSE)

<img src="docs/window.webp" width="900" alt="A film of the window of furb. A person asks for vouchers in a small shop, with three edge cases and two agents as reviewers. The model writes a program, and its lines run while more of them come: two files change, the tests pass, both agents work at the right, and the answer says what they found.">

*One real run with Claude Sonnet, at its real speed: 29 seconds from the question to the answer, for $0.04. One reply changes both files, runs the tests, begins the two reviewers and waits for them.*

</div>

You say:

> Give each changed file an agent of its own to review and fix, until every test passes.

Claude Sonnet wrote this once it knew which files had changed. Its words to the agents are cut short here, and nothing else is changed:

```python
async def own(file):
    name = await start_agent(file.removesuffix(".py"))
    return await ask(str, f"""Review and fix {file} [...]
Answer with a short report: what was wrong, what you changed, and anything doubtful you left alone.""", name)

files_changed = ["cart.py", "invoice.py", "stock.py"]
reports = await asyncio.gather(*map(own, files_changed))
for f, rep in zip(files_changed, reports): print(f"== {f}\n{rep}")
print(await bash("python3 -m unittest test_shop 2>&1; git status --short; git diff", ok=None))
```

That is one reply. The program waits for three agents, collects what they say and runs the tests, and only then does the model read anything: the reports and the result together.

## What is different

| | What the model writes | When it runs |
|---|---|---|
| Tool calls, as in Claude Code, Codex and Pi | the name of a tool and its arguments | after the call is complete, and each result goes back to the model |
| A code mode | a script, as the input of one tool | after the script is complete |
| **furb** | **only the program, with no text around it** | **each statement as soon as it is written, in a Python that stays** |

- **Work begins before the reply ends.** The tests run while the model still writes what to do with their result.
- **Everything is a value in one language**: the output of a command, the answer of another agent as a `bool` or a list, what you chose when it asked you. The model puts an `if` or a loop around them where others need another round. It helps most when a job has many similar parts.
- **Variables and functions stay.** The memory of its Python lies in a file. So what the model bound an hour ago is there tomorrow, and a program that waits for a command goes on after a restart of furb. A check kills furb at random moments in the middle of such work, and fails when a command ran twice or a result is lost.
- **You can read all of it.** What a model reads at its start is [the source of the engine](crates/furb-agent/text/engine.py) that runs its replies, without its comments, and a few lines for each kit. The first request of a new session has some 6,000 tokens, counted with `o200k_base`. Your own `AGENTS.md` and skills come on top, and the window shows what each part takes.

That a model acts better in code than in JSON is not our idea: [CodeAct](https://arxiv.org/abs/2402.01030) showed it in 2024.

## It extends itself

> Keep the result of the tests in the top row of my window, and run them again by yourself after each file that you change.

No setting does that. The model writes a *kit*: a folder with a little Python that adds a command, a part of the window, or something that the agent does by itself from then on. Claude Sonnet did it in two and a half minutes, the first time that it saw furb, and the open window showed `tests: 4 passed` with no restart. This is all that draws it:

```python
@draws("top")
def top(below):
  said = look("testrow", "result", view.talk.state.get("cwd", me.folder)) or ""
  if not said: return below()
  wide = min(len(said) + 2, me.width // 2)
  ink = "bad" if "FAIL" in said else "good" if "passed" in said else "warn"
  return row(column(below(), grow=True), text(("  " + said, ink), w=wide, cut=True))
```

A kit is there in all your projects, and `/kits` turns each one on or off. More kits stand in repositories of their own, such as a browser, your voice and git: `/store` lists them, and Enter installs one. A kit runs as your user too, so install only what you trust. The models, the agents and the skills of furb are kits too, which you can read or replace. When one fails, a line in the window says so, and all else goes on.

## Measured

Ten feature requests in ten open source repositories, from [DeepSWE](https://github.com/datacurve-ai/deep-swe), chosen before the first run and judged by tests that the agent never saw. One try each at medium effort, with averages per task at list price:

| Model | Agent | Solved | Cost | Replies | Minutes |
|---|---|---|---|---|---|
| Claude Sonnet 5.6 | furb | 9 of 10 | $0.49 | 10 | 7.1 |
| | Claude Code | 8 of 10 | $0.80 | 13 | 8.1 |
| Claude Opus 5.6 | furb | 7 of 10 | $1.31 | 12 | 18.3 |
| | Claude Code | 8 of 10 | $1.99 | 14 | 20.0 |
| GPT-6.3 Astra | furb 0.5.0 | 8 of 10 | $0.88 | 27 | 4.3 |
| | Codex | 8 of 10 | $1.55 | 43 | 8.4 |

Ten tasks are too few to say which one solves more, and the logs of these runs are not public. The row of furb 0.5.0 is what you install. The two rows of furb above it are builds of December 2026 from before its core was written anew and made smaller, and were not played again yet.

## What a session survives

| When | What happens |
|---|---|
| You change your mind | Write while it works, and it goes on with your words. `■ stop` ends one command with the program that waits for it, Esc twice ends all. A file that it changed stays changed, so `git diff` is your way back |
| A program fails half way | What ran stays done, as in any script. The model reads the error with all that came before it, and goes on from there |
| You close the window | It asks whether the work goes on, ends, or pauses, where a command that runs still comes to its end. `furb` in the same folder shows it again |
| furb is killed, or updated while it works | Commands keep running, and the session takes them up again |
| The machine goes down | What was said, the variables and each finished result are kept. The agent hears which command was cut, and none begins again by itself |
| The log of a session is damaged | It goes on from a second copy, about a minute old at most, and says what it no longer knows. The damaged one stays beside it |
| The context fills up | The agent chooses what of it stays, and the rest goes. Its variables stay |

## Install

> [!WARNING]
> **furb runs every command as your user, and asks for no approval.** So it goes on while you are away. Nothing in it can stop a program that means harm. For code that you do not trust, or to be sure, run furb in a container or a virtual machine that holds only what it may touch.

```sh
curl -fsSL https://github.com/uael/furb2/releases/latest/download/install.sh | sh
```

It runs on Macs with Apple silicon, on Linux, and on Windows through WSL 2. The same line updates it. To uninstall it, put `-s -- --remove` behind `sh`. Your sessions stay in `~/.furb` until you delete them.

Then, in a new terminal:

```sh
cd my-project
furb
```

`/login` connects a model: ChatGPT, OpenRouter or any service that speaks the format of OpenAI, by a subscription or by a key. A model of Ollama, LM Studio or llama.cpp on this machine is in the list by itself.

> [!NOTE]
> Claude comes by a kit of its own, [furb-subscription](https://github.com/uael/furb-subscription), which uses the official `claude` program. Where that is on your machine, the first screen and `/login` offer the kit: press it, read what it does, and say yes. We do not know whether [the terms of Anthropic](https://code.claude.com/docs/en/legal-and-compliance) allow that for a subscription, and they could restrict your account.

Without a window, in a script or in CI:

```sh
furb begin review   # a session with no window, by a name that you choose
git diff | furb ask review "Review this change. Reply with only the worst problem." -
```

`furb ask` waits for the answer and prints only that to stdout, `--type bool` or `--type 'list[str]'` gives it a form, and `furb --help` has the rest.

`furb --at my-server` opens your sessions on another machine over `ssh`, where furb has to be installed too.

**You come from Claude Code?** Your `CLAUDE.md`, `AGENTS.md`, `.claude/rules`, `.claude/skills` and `.claude/commands` are read from where they stand. What is not read: hooks and permission rules. So your deny rules do not hold here.

## Read on

| You want to | |
|---|---|
| find your way around | [The first hour](docs/start.md). In furb `/help` has each key and command, and `/config` each setting |
| drive it from a script, or from Python, TypeScript or Rust | [Drive furb](docs/drive.md) |
| teach furb something new | [Write a kit](kits/README.md) |
| know why it is made so | [The decisions](docs/design.md) |
| work on furb itself | [AGENTS.md](AGENTS.md), for people and for models |

furb sends no telemetry. What leaves your machine goes to the model that you chose, such as your `AGENTS.md`, files that it reads and what commands print, or is sent by a command or a kit that you use.

It is open source under [AGPL-3.0](LICENSE): use it at work, change it, host it for yourself, and what you write with it is yours. If you give a changed furb to others, or let them use it over a network, you publish your changes. A kit that you write can have [any license](LICENSE-KITS).
