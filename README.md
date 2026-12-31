<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg"><img src="docs/mark.svg" width="72" alt="The furb logo"></picture>

# furb

**One reply reads, edits and tests your code**

[Install](#install) · [Getting started](docs/start.md) · [Kits](docs/kits.md) · [Design](docs/design.md)

</div>

furb is a coding agent. Every reply from the model is a Python program, and furb starts running it while the model is still writing. In the recording it fixes a flaky test in 29 seconds: two replies read the files, a third fixed and tested the code, and a fourth told the result. The test failed with 22 of 50 hash seeds before, and with none after.

We gave it ten feature requests, one try each. At list price it cost 28 to 34% less than Claude Code and 43% less than Codex, and solved as many. Against Pi it cost 8 to 10% less and solved one fewer. [How we measured](#numbers)

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="furb fixes a test that fails now and then, adds a row with the test results to its own window, and changes a price limit: the row turns red, then green."></picture>

*The whole session with Claude Sonnet, which cost $0.17 at list price. The bug is shown at 4x speed, the row with the test results, built in 2 minutes 15 seconds, at 10x, and the last change at 2x. A phone shows the bug alone, played again from its log.*

## Install

> [!WARNING]
> **furb runs commands without asking you first**, so that it can keep working while you're away. Everything runs as your user, and nothing in furb stops a harmful command. If you're unsure, try it in a container first, as shown below. [furb-guard](https://github.com/uael/furb-guard) asks you before commands such as `git push` and `sudo`, but it can't see what a script does.

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

To try it in a container, run this in a fresh clone with no secrets in it. furb can change that folder and use the network, and it can't read your other files. `/demo` shows it at work without an account. Your sign-in is gone when you leave, unless you [keep the container](docs/start.md#run-it-in-a-container).

```sh
docker run --rm -it -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm sh -c '
    curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh &&
    ~/.local/bin/furb'
```

The install line works on Macs with Apple silicon, on Linux, and on Windows with WSL 2. The script checks the SHA-256 of what it downloads, installs into your home folder and needs no root. You can [read it](release/install.sh) first. Once it's installed, open a new terminal, go to your project and run `furb`.

To uninstall, end the same line with `sh -s -- --remove`. That keeps your sessions and settings in `~/.furb`. For a particular version, take the script from [its release](https://github.com/uael/furb/releases).

Use `/login` to connect a model through your ChatGPT plan, OpenRouter or any OpenAI-compatible API. Local models from Ollama, LM Studio and llama.cpp are already listed there. Claude needs an extension, which furb calls a kit, and [it's unclear whether Anthropic's terms allow that with a subscription](#claude).

## What a reply looks like

This is Sonnet's third reply to "test_cart_total fails now and then. Find out why and fix it." It's shortened here, and [the website plays it](https://uael.github.io/furb/) at its original speed:

```python
loop_cmd = "for s in $(seq 0 49); do PYTHONHASHSEED=$s python3 -m unittest ..."
before = await bash(loop_cmd)
cart = await read("shop/cart.py")
await write(cart.replace("for coupon in self.coupons:", "for coupon in sorted(...):"))
test = await read("tests/test_cart.py")
await write(test.append(...))  # the same coupons in the other order
after = await bash(loop_cmd)
print("failing seeds of 50, before:", before.strip(), "after:", after.strip())
```

The first 50 runs had begun while Sonnet was still writing the fix. The test failed in 22 of them, and in none of the 50 after it. The reply took 11.5 seconds, and Sonnet read both results before the next one.

A model with tool calls can send several at once, or put several steps into one shell script. But to act on what another tool returns, such as a second agent that reviews the change, it needs a new reply. In furb the program starts that agent with `consult`, gets its answer as a Python value and can act on it at once. Variables and functions are saved, so a later reply can use them, even after a restart.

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

<picture><source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/uael/furb-bench/3b0748c/measured-narrow-dark.svg"><source media="(max-width: 767px)" srcset="https://raw.githubusercontent.com/uael/furb-bench/3b0748c/measured-narrow.svg"><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/uael/furb-bench/3b0748c/measured-dark.svg"><img src="https://raw.githubusercontent.com/uael/furb-bench/3b0748c/measured.svg" alt="Claude Sonnet 5.6: furb solved 8 of 10 for $0.49 and 11 replies, Claude Code solved 8 of 10 for $0.74 and 11 replies, Pi solved 9 of 10 for $0.54 and 9 replies. Claude Opus 5.6: furb solved 7 of 10 for $1.22 and 8 replies, Claude Code solved 7 of 10 for $1.70 and 10 replies, Pi solved 8 of 10 for $1.31 and 8 replies. GPT-6.3 Astra: furb solved 8 of 10 for $0.89 and 27 replies, Codex solved 8 of 10 for $1.55 and 43 replies."></picture>

Costs and replies are averages over ten feature requests from [DeepSWE](https://github.com/datacurve-ai/deep-swe), each in a different open source repository, solved or not. The runs used subscriptions, so costs are worked out from list prices. With an API key Claude Code keeps its cache for five minutes instead of an hour, and its runs would have cost about $0.60 and $1.40. Every agent had one try per task at medium effort, and hidden tests decided whether a task was solved. We had debugged furb on these tasks before we measured.

Ten tasks are too few to say which agent solves more, and the Mac they ran on was too busy with other work to say which is faster. [furb-bench](https://github.com/uael/furb-bench) has the record of every run and the script to repeat them.

In longer sessions Claude Sonnet 5.6 built 9 to 11 features of a real project one after the other. Over 31 features in three projects, furb cost 38% less per feature than Pi. Most of that comes from one default: furb shortens its history above 250k tokens, and Pi waits until the model's window of 1 million is nearly full. With Pi set to 250k as well, furb cost 20% less per feature and 12% less for whole sessions. Of 50 graded tries furb solved 22 and Pi 24, too close to say which is better. These sessions ran on a build one day newer than 0.5.0, with four of its kits. [All of the long sessions](https://github.com/uael/furb-bench#long-work-in-one-session)

## Extending furb

> Show my test results in the top row, and run them again after every change.

That's the second request of the session. furb has no setting for it, so Sonnet wrote an extension. It took 2 minutes 15 seconds, and the row appeared in the window that was already open. furb calls its extensions kits, and each one is a folder with a little Python in it.

A kit can add a command, change the window, or do something whenever a file changes. `/store` installs more of them, for example [a browser](https://github.com/uael/furb-browser), [your MCP servers](https://github.com/uael/furb-mcp), [voice](https://github.com/uael/furb-voice) and [rewind](https://github.com/uael/furb-rewind), which restores the conversation and your files to how they were before any message you pick. You can also [write one yourself](kits/README.md).

## Restarts, crashes and long sessions

Every command runs in a process of its own, so it goes on when furb stops. Esc twice ends them all. You can close the window, update furb or even kill it, and the session picks up its running commands when you start furb again. If the whole machine crashes, you still have your messages, your variables and the results so far. furb tells the model which command was cut off and doesn't start it again on its own.

If a program fails halfway, what it did so far stays done. The model reads the error and carries on from there.

When the context fills up, the model writes down what to keep. Its variables stay, and it can search the rest.

## Scripts and servers

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

`furb ask` prints only the answer, so it fits into a script or a CI job. There are [clients for Python, TypeScript and Rust](docs/drive.md), and `furb --at my-server` opens your sessions on another machine over SSH. If that machine is a Mac, turn on Remote Login in its settings first.

## Claude

Claude needs an extension, [furb-claude-cli](https://github.com/uael/furb-claude-cli), which uses the official `claude` program on your machine. It's unclear whether [Anthropic's terms](https://code.claude.com/docs/en/legal-and-compliance) allow this with a subscription, and Anthropic could restrict your account.

furb reads your `CLAUDE.md` and `AGENTS.md`, and the rules, skills and commands in `.claude`. It ignores hooks and permission rules, so your deny rules don't apply here.

## Status

furb is young and changes often. If something doesn't work, [open an issue](https://github.com/uael/furb/issues).

There's no telemetry. Your messages go to the model you chose, and so does what a program prints or keeps in a short variable. The model decides what that is, so keep secrets out of its reach.

> [AGPL-3.0](LICENSE). Use it at work, change it, host it for yourself. What you write with it is yours. If you give others a changed furb, or let them use it over a network, they have a right to its source code, with your changes. Kits can have [any license](KITS-EXCEPTION).
