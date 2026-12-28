<div align="center">

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg"><img src="docs/mark.svg" width="72" alt="The furb logo"></picture>

# furb

**A coding agent that replies in Python**

[Install](#install) · [Getting started](docs/start.md) · [Kits](kits/README.md) · [Design](docs/design.md)

</div>

Every reply from the model is a program, and furb starts running it while the model is still writing. One reply can change your code, run the tests, send the change to two reviewers and wait for their answers.

<img src="docs/window.webp" width="900" alt="A session in furb. The request is to add vouchers to a small shop. The model answers with one program, whose first lines run while the rest is still coming: two files change, the tests pass, and two other agents review the change.">

*Recorded with Claude Sonnet and shown at its original speed. It took 38 seconds and cost $0.09 at list price, including the two reviewers.*

## Install

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

This works on Macs with Apple silicon, on Linux, and on Windows with WSL 2. The script checks the SHA-256 of what it downloads, installs into your home folder and needs no root. You can [read it](release/install.sh) first. Once it's installed, open a new terminal, go to your project and run `furb`.

Use `/login` to connect a model through your ChatGPT plan, OpenRouter or any OpenAI-compatible API. Local models from Ollama, LM Studio and llama.cpp are already listed there. Claude works through [a separate kit, with a catch](#claude).

> [!WARNING]
> **furb runs commands without asking you first.** It's built to keep working while you're away, which it couldn't do if it stopped to ask before every command. Everything runs as your user, and nothing in furb stops a harmful command. If you're unsure, start in a container or a VM. You can also add [furb-guard](https://github.com/uael/furb-guard), which waits for your yes before commands such as `git push` and `sudo`.

## What a reply looks like

The request in the recording was to add vouchers to a small shop, test three edge cases and have two agents review the code. Once Sonnet had read the files, it sent this program. The edits and the long strings are cut short here:

```python
t = await read("shop/basket.py")
t = t.replace("...", "...")
await write(t)
tt = await read("tests/test_basket.py")
await write(tt.append("..."))
print(await bash("python3 -m unittest -v 2>&1; git diff --stat"))
base = "Review the uncommitted change in {} ...".format(me.cwd)
money, readable = await asyncio.gather(
    consult(str, base + "Look only for money bugs: rounding, thresholds, ..."),
    consult(str, base + "Look only at readability: names, docstrings, tests. ..."))
print("MONEY:", money)
print("READABILITY:", readable)
```

Each `consult` starts another agent and returns its answer. The shop code had already changed while Sonnet was still writing the tests for it, and the tests had passed before Sonnet finished writing to the reviewers. The program then waited for both answers without another request to Sonnet. One reviewer suggested another case for a test, and Sonnet's next reply added it.

A model with tool calls can send several at once, or chain commands in one shell line. But when the next step depends on what a file holds or what another agent says, the result goes back to the model first. In furb that result is a Python value. The program can test it with an `if`, loop over it or pass it to another agent, and the model reads only what gets printed. Variables and functions are saved too, so a later reply can use them, even after a restart.

## How it differs from Pi, Claude Code and code modes

| | The model sends | It runs |
|---|---|---|
| Claude Code, Codex, Pi | tool calls | when a call is complete |
| Code modes | a script, as the input of a tool | in most of them, when the script is complete |
| **furb** | **a program and nothing else** | **statement by statement, while it's being written** |

Related work: in [CodeAct](https://arxiv.org/abs/2402.01030) a model acts through code instead of JSON, and [Eager](https://arxiv.org/abs/2604.00491) runs that code while the model is generating it.

A new session starts with about 6,000 tokens of context, and you can read all of it: [the source of the engine](crates/furb-agent/text/engine.py) that runs the replies, plus a few lines for each kit.

If you depend on hooks, or you're on Windows without WSL, Claude Code is the better choice today.

## Numbers

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/measured-dark.svg"><img src="docs/measured.svg" width="600" alt="Claude Sonnet 5.6: furb solved 9 of 10 for $0.49 a task, with 10 requests, Claude Code solved 8 of 10 for $0.80 a task, with 13 requests, Pi solved 9 of 10 for $0.60 a task, with 10 requests. Claude Opus 5.6: furb solved 7 of 10 for $1.31 a task, with 12 requests, Claude Code solved 8 of 10 for $1.99 a task, with 14 requests, Pi solved 4 of 10 for $1.68 a task, with 8 requests. GPT-6.3 Astra: furb solved 8 of 10 for $0.88 a task, with 27 requests, Codex solved 8 of 10 for $1.55 a task, with 43 requests."></picture>

These are averages over ten feature requests from [DeepSWE](https://github.com/datacurve-ai/deep-swe), each in a different open source repository. Costs are at list price. The tasks were chosen before the first run, every agent had one try per task at medium effort, and hidden tests decided whether a task was solved.

On these tasks furb cost 34 to 43% less than Claude Code and Codex, and 19 to 22% less than Pi. Ten tasks are too few to say which agent solves more. With Opus, five of Pi's runs hit the 30-minute limit. The Claude runs of furb used a build older than 0.5.0.

## Extending furb

> Keep the result of the tests in the top row of my window, and run them again by yourself after each file that you change.

There's no setting for that. Ask for it, and the model writes a kit, which is a folder with a little Python in it. The new row appears in the session you have open. This one took Sonnet two and a half minutes.

<details><summary>The code that draws the row</summary>

```python
@draws("top")
def top(below):
  said = look("testrow", "result", view.talk.state.get("cwd", me.folder)) or ""
  if not said: return below()
  wide = min(len(said) + 2, me.width // 2)
  ink = "bad" if "FAIL" in said else "good" if "passed" in said else "warn"
  return row(column(below(), grow=True), text(("  " + said, ink), w=wide, cut=True))
```

</details>

A kit can add a command, change the window, or give the agent something to do on its own. `/store` installs more of them, for example [a browser](https://github.com/uael/furb-browser), [your MCP servers](https://github.com/uael/furb-mcp), [voice](https://github.com/uael/furb-voice) and [rewind](https://github.com/uael/furb-rewind), which restores the conversation and your files to how they were before any message you pick. You can also [write one yourself](kits/README.md).

## Restarts, crashes and long sessions

Every command runs in a process of its own, so it goes on when furb stops. You can close the window, update furb or even kill it, and the session picks up its running commands when you start furb again. If the whole machine crashes, you still have your messages, your variables and every finished result. furb tells the model which command was cut off and doesn't start it again on its own.

If a program fails halfway, what it did so far stays done, as with any script. The model reads the error and carries on from there.

You can write while it works, and it takes your message into account. Esc twice stops everything. Files that it already changed stay changed, and `git diff` shows them.

When the context fills up, the agent picks what to keep. Its variables are kept either way.

## Scripts and servers

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

`furb ask` prints only the answer, so it fits into a script or a CI job. There are [clients for Python, TypeScript and Rust](docs/drive.md) too, and `furb --at my-server` opens your sessions on another machine over SSH.

## Claude

Claude needs a separate kit, [furb-subscription](https://github.com/uael/furb-subscription), which uses the official `claude` program on your machine. If you have that program, furb offers you the kit on its first screen. It's unclear whether [Anthropic's terms](https://code.claude.com/docs/en/legal-and-compliance) allow this with a subscription, and Anthropic could restrict your account.

furb reads your `CLAUDE.md` and `AGENTS.md`, and the rules, skills and commands in `.claude`. It ignores hooks and permission rules, so your deny rules don't apply here.

## Status

furb is young and changes often. If something doesn't work, please [open an issue](https://github.com/uael/furb/issues).

There's no telemetry. Your messages, the files that furb reads and the output of its commands go to the model you chose.

> [AGPL-3.0](LICENSE). Use it at work, change it, host it for yourself. What you write with it is yours. If you give others a changed furb, or let them use it over a network, you have to publish your changes. Kits can have [any license](KITS-EXCEPTION).
