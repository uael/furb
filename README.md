<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg"><img src="docs/mark.svg" width="72" alt="The furb logo"></picture>

# furb

**A coding agent that replies in Python**

[Install](#install) · [Getting started](docs/start.md) · [Kits](docs/kits.md) · [Design](docs/design.md)

</div>

Every reply from the model is a program, and furb starts running it while the model is still writing. One reply can read your files, change them, run the tests and act on the result.

On the same ten tasks it solved about as many as Pi, Claude Code and Codex, and cost 11 to 43% less, depending on the agent and the model. [How we measured](#numbers)

<img src="docs/window.webp" width="900" alt="A session in furb. The first request asks for the test results in the top row. The model writes an extension, and the row appears in the open window. The second request changes a price limit: the row turns red while the model is still writing, then green. At the end the window shows everything that the model reads.">

*Recorded with Claude Sonnet. Building the row with the test results took 2 minutes 25 seconds and is shown at 10x speed. The rest runs at its original speed, with the pauses between requests shortened. The session cost $0.20 at list price.*

## Install

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

> [!WARNING]
> **furb runs commands without asking you first**, so that it can keep working while you're away. Everything runs as your user, and nothing in furb stops a harmful command. If you're unsure, start it [in a container](docs/start.md#run-it-in-a-container) that sees only one folder. [furb-guard](https://github.com/uael/furb-guard) asks you before commands such as `git push` and `sudo`, but it can't see what a script does.

The install line works on Macs with Apple silicon, on Linux, and on Windows with WSL 2. The script checks the SHA-256 of what it downloads, installs into your home folder and needs no root. You can [read it](release/install.sh) first. Once it's installed, open a new terminal, go to your project and run `furb`.

To uninstall, end the same line with `sh -s -- --remove`. That keeps your sessions and settings in `~/.furb`. For a particular version, take the script from [its release](https://github.com/uael/furb/releases).

Use `/login` to connect a model through your ChatGPT plan, OpenRouter or any OpenAI-compatible API. Local models from Ollama, LM Studio and llama.cpp are already listed there. Claude needs an extension, which furb calls a kit, and [it's unclear whether Anthropic's terms allow that with a subscription](#claude).

## What a reply looks like

For the second request in the recording, "Ship for free from 50 euros instead of 60, and add a test for a mixed basket", Sonnet sent this program. It's shortened here, and [the website plays the whole one](https://uael.github.io/furb/) line by line:

```python
b, t = await asyncio.gather(read("shop/basket.py"), read("tests/test_basket.py"))
await write(b.replace("FREE_FROM = 6000", "FREE_FROM = 5000"))
await write(t.replace(...))  # the new tests
r = await bash("python3 -B -m unittest 2>&1")
if "Ran 5 tests" in r and "\nOK" in r:
    say("Orders now ship free from 50 euros, and I added a test for a mixed basket ...")
```

`shop/basket.py` had already changed while Sonnet was still writing the new test. That's why the row turns red for a moment: the old test still expected 60 euros. The tests had passed before Sonnet wrote the last line, which only runs if they pass. If they had failed, Sonnet would have read their output in its next request. Here one request was enough, and it took 4.4 seconds.

A program can also start other agents with `consult` and wait for their answers, for example two reviewers for the change it just made.

A model with tool calls can send several at once, or put several steps into one shell script. But what its other tools return, such as an edit or another agent's answer, goes back to the model before the next step. In furb the program itself gets that result, as a Python value. It can test it with an `if`, loop over it or pass it to another agent, and the model reads what gets printed. Variables and functions are saved too, so a later reply can use them, even after a restart.

## How it differs from Pi, Claude Code and code modes

| | The model sends | It runs |
|---|---|---|
| Claude Code, Codex, Pi | tool calls | when a call is complete |
| Code modes | a script, as the input of a tool | in most of them, when the script is complete |
| **furb** | **a program and nothing else** | **statement by statement, while it's being written** |

Related work: in [CodeAct](https://arxiv.org/abs/2402.01030) a model acts through code instead of JSON, and [Eager](https://arxiv.org/abs/2604.00491) runs that code while the model is generating it.

A new session starts with about 8,600 tokens of context as Claude counts them, or 6,000 by OpenAI's tokenizer. Most of that is [the source of the engine](crates/furb-agent/text/engine.py) that runs the replies, and the rest is a few lines for each extension.

If you depend on hooks, or you're on Windows without WSL, Claude Code is the better choice today.

## Numbers

<picture><source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/uael/furb-bench/56eecd4/measured-narrow-dark.svg"><source media="(max-width: 767px)" srcset="https://raw.githubusercontent.com/uael/furb-bench/56eecd4/measured-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/uael/furb-bench/56eecd4/measured-dark.svg"><img src="https://raw.githubusercontent.com/uael/furb-bench/56eecd4/measured.svg" alt="Claude Sonnet 5.6: furb solved 8 of 10 for $0.48 and 11 replies, Claude Code solved 8 of 10 for $0.74 and 11 replies, Pi solved 9 of 10 for $0.54 and 9 replies. Claude Opus 5.6: furb solved 7 of 10 for $1.16 and 8 replies, Claude Code solved 7 of 10 for $1.70 and 10 replies, Pi solved 8 of 10 for $1.31 and 8 replies. GPT-6.3 Astra: furb solved 8 of 10 for $0.88 and 27 replies, Codex solved 8 of 10 for $1.55 and 43 replies."></picture>

These are averages over ten feature requests from [DeepSWE](https://github.com/datacurve-ai/deep-swe), each in a different open source repository, solved or not. The runs used subscriptions, so costs are worked out from list prices. The tasks were chosen before the first run, every agent had one try per task at medium effort, and hidden tests decided whether a task was solved.

Ten tasks are too few to say which agent solves more, and the Mac they ran on was too busy with other work to say which is faster. Earlier builds of furb had played the same tasks during development, and we fixed what went wrong there. [furb-bench](https://github.com/uael/furb-bench) has the record of every run and the script to repeat them.

## Extending furb

> Show my test results in the top row, and run them again after every change.

That's the first request in the recording. furb has no setting for it, so Sonnet wrote an extension. It took 2 minutes 25 seconds, and the row appeared in the window that was already open. furb calls its extensions kits, and each one is a folder with a little Python in it.

A kit can add a command, change the window, or give the agent something to do on its own. `/store` installs more of them, for example [a browser](https://github.com/uael/furb-browser), [your MCP servers](https://github.com/uael/furb-mcp), [voice](https://github.com/uael/furb-voice) and [rewind](https://github.com/uael/furb-rewind), which restores the conversation and your files to how they were before any message you pick. You can also [write one yourself](kits/README.md).

## Restarts, crashes and long sessions

Every command runs in a process of its own, so it goes on when furb stops. You can close the window, update furb or even kill it, and the session picks up its running commands when you start furb again. If the whole machine crashes, you still have your messages, your variables and the results so far. furb tells the model which command was cut off and doesn't start it again on its own.

If a program fails halfway, what it did so far stays done, as with any script. The model reads the error and carries on from there.

When the context fills up, the model writes down what to keep. Its variables stay, and it can search the rest.

## Scripts and servers

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

`furb ask` prints only the answer, so it fits into a script or a CI job. There are [clients for Python, TypeScript and Rust](docs/drive.md) too, and `furb --at my-server` opens your sessions on another machine over SSH.

## Claude

Claude needs an extension, [furb-claude-cli](https://github.com/uael/furb-claude-cli), which uses the official `claude` program on your machine. If you have that program, furb offers it to you on its first screen. It's unclear whether [Anthropic's terms](https://code.claude.com/docs/en/legal-and-compliance) allow this with a subscription, and Anthropic could restrict your account.

furb reads your `CLAUDE.md` and `AGENTS.md`, and the rules, skills and commands in `.claude`. It ignores hooks and permission rules, so your deny rules don't apply here.

## Status

furb is young and changes often. If something doesn't work, please [open an issue](https://github.com/uael/furb/issues).

There's no telemetry. Your messages and whatever a program prints go to the model you chose, such as the output of a command or a part of a file. A file that a program reads without printing it isn't sent. Don't count on that to protect a secret, though: the model decides what gets printed, and furb also shows it the values of short variables.

> [AGPL-3.0](LICENSE). Use it at work, change it, host it for yourself. What you write with it is yours. If you give others a changed furb, or let them use it over a network, they have a right to its source code, with your changes. Kits can have [any license](KITS-EXCEPTION).
