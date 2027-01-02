<p align="center"><img src="docs/fur.webp" width="200" alt="The furb logo, in violet fur"></p>

<h1 align="center">furb</h1>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a></p>

An open-source coding agent, like Claude Code or Pi. If you want every bug fixed with a failing test first, or your open pull requests in a list beside the chat, say so. furb writes that as Python, adds it to itself, and still has it in your next session. Some of its tools it makes without being asked: it writes functions for its own work, and saves the ones it expects to need again.

It runs on your **Claude or ChatGPT subscription**, an API key, OpenRouter, or whatever you have in Ollama. Anthropic hasn't approved furb, though, so please read [the part about Claude](#claude) before you connect that one.

## Install

For Linux, Macs with Apple silicon, and WSL 2:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

No root needed, everything goes into your home folder. The same command updates furb later. Or ask the agent you have now:

```
Install furb: https://uael.github.io/furb/setup.md
```

```sh
cd my-project
furb
```

The first start asks you to connect an account. To choose models and extensions as well, type `/onboard`. If you'd rather see something first, `/demo` plays a session without one. By default furb runs commands without asking you first, so commit before you try it on something you care about, or use [a container](#safety).

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="furb saves a way of fixing bugs as the function tdd, and after /clear uses it on the next bug in humanize without being told. In a separate session it starts five agents, and each of them fixes another bug."></picture>

<p align="center"><sub>First the session described below, then a separate one whose five agents don't use `tdd`, both with Claude Sonnet 5.6. Waits are cut, and some steps are slower or faster than they were.</sub></p>

## Example: a bug in humanize

This happened in [humanize](https://github.com/python-humanize/humanize), a Python library. The first request could go to any agent:

```
naturalsize(999_999) gives "1000.0 kB". It should be "1.0 MB".
Write a failing test first, then fix it.
```

furb added tests, saw them fail, fixed the rounding and ran them again. A rule in `AGENTS.md` would remind the model of the test next time. A function can also check that it happened, so the second request was:

```
I want every bug in this project fixed this way. Save it as a skill of this
project with a short function tdd(bug): the new test has to fail first, and
nobody may change it until it passes. Give up after five tries.
```

That took 52 seconds. furb wrote the function, tried it on a small throwaway project, and added a line to the project's `AGENTS.md` that says to use it. Then came `/clear`. For the next bug, this was all that was typed:

```
For a time in Los Angeles where it is still today, naturalday() says "yesterday".
```

There's no word about tests in there. The model called `tdd`, and the function did the rest in order. It asked the model for a test and ran it. Once the test had failed it asked for the fix, checked that the test file was still the same, and ran first the new test and then the whole suite. 28 seconds after the request the bug was fixed, and the 652 tests in `tests/` passed.

- If the model changes the test file, the function puts it back, and that try is lost. If the new test passes before the fix, the function stops, because such a test proves nothing. It asks for a fix five times at most, then it gives up and shows what the tests said last. The new test and the last attempt stay in your files.
- `AGENTS.md` only tells the model to call `tdd`, and a model can miss that. It did call it in both recorded sessions. To be sure, [call it yourself](#skills-as-functions).

## Features

- furb can change its own window while you use it: ask for your open pull requests beside the chat, and it writes that list and shows it. Commands and whole workflows work the same way
- Skills can be [Python functions](#skills-as-functions), next to the usual Markdown ones
- furb can keep [functions of its own](docs/functions.md#make-it-a-skill) without being asked. Once it has called one in four replies or more, it looks in the next break whether a later session could use it. If so, it saves it for this project or for all of yours, and you see a line with an undo. They're plain files, so you or furb can improve them later. This is new, and how much it helps hasn't been measured
- Agents can start other agents. Each one is a session in the sidebar that you can open and talk to
- `/fleet` opens your sessions on your phone or another computer, over Tailscale
- A test run or a build is a process of its own. It goes on if furb is closed, updated or crashes, and the session has its output when you're back. Only a restart of the computer ends it
- Each session can use another model, and when your plan reaches its limit, an API key can continue the same request
- [Kits](docs/kits.md) for MCP servers, plan mode, a browser, scheduled work, voice and more, installed by name
- `/import` if you're coming from Claude Code, Codex or Pi (hooks and permission rules don't come along)
- On [26 tasks](#benchmark), each played twice, it cost 22% less than Pi with Claude Sonnet, and 17% less with GPT-6.2 Sol. Which of them solves more, so few tasks can't show

## Why Python

Most agents give the model a set of tools, one call at a time. In furb the model writes a program, and the program can call the model back. A goal mode, for example, is a loop around a command. Asked for one, furb wrote this:

```python
async def goal(check: str, task: str, most: int = 5):
    """Work on task until the shell command check passes, at most `most`
    tries. Says and raises when it gives up."""
    for tried in range(most + 1):
        try:
            await bash(check)
            return f"Goal reached after {tried} tries: `{check}` passes"
        except Refused as failed:
            output = str(failed)
        if tried < most:
            await ask(str, f"{task}\n\nTry {tried + 1} of {most}. Answer with "
                f"what you changed.\n{output}", me.name)
    gave_up = f"I gave up: after {most} tries `{check}` still fails."
    say(gave_up)
    raise Refused(f"{gave_up}\n{output}")
```

`bash` runs a command and raises `Refused` if it fails. `ask` gives the model something to do and waits for its answer. Everything else is ordinary Python, so the loop ends when the command passes or the tries are used up, whatever the model thinks of its work.

Its first job was the README of humanize, where some of the examples no longer printed what the page said. With `python -m doctest README.md` as the check, it got there on the second of five tries, and all 62 examples are still in.

The model also reads files, edits them and runs commands with such programs. Each statement runs as soon as it's complete, variables stay for the rest of the session, and when a statement fails, the model gets the error and goes on from there.

## Skills as functions

A skill is usually a page of text: write a failing test, then the code, go back if it's still red. That's a loop in English, and whether the model sticks to it is up to the model. furb reads such skills too, but you can also write one as a function, or let furb write it. This `tdd` is shorter than the one from humanize. If the test file changes, it stops instead of putting the file back, and when it gives up, the attempted fix stays in your files. It goes by the exit code alone, so a test that fails for another reason, such as a typo, counts as failing too:

```python
async def tdd(want, test="", most=5):
    """Test first: the test has to fail before the code is written,
    and stays as it was until it passes."""
    test = test or await ask(str, "Which test file fits this request? Create "
        f"one if none does. Answer with its path alone: {want}")
    check = await ask(str, f"Write one test in {test} that fails because this "
        "is missing, and change nothing else. Answer with the command that "
        f"runs that file: {want}")
    red = await bash(check, ok=None)
    if red.code == 0:
        raise Refused("The new test passes already, so it proves nothing")
    kept = str(await read(test))
    for _ in range(most):
        await ask(str, f"Make it pass, and leave {test} as it is:\n{red}")
        if str(await read(test)) != kept:
            raise Refused(f"{test} was changed to make it pass")
        red = await bash(check, ok=None)
        if red.code == 0:
            return f"Done: {want}"
    raise Refused(f"Still red after {most} tries:\n{red}")
```

The model calls it like any other function:

```python
await tdd("A discount never brings a price below zero")
```

To have it in every project, save the function as `~/.agents/skills/tdd/tdd.py` and put this beside it as `SKILL.md`:

```markdown
---
name: tdd
description: Use before you fix a bug or add a feature.
metadata:
  furb: tdd.py
---
Call `await tdd(...)` with what the person wants.
```

[This guide](docs/functions.md) builds such a skill from the first line to a weekly run.

You can also run it yourself or in CI, so that it doesn't depend on the model's choice. `shop` is the name of the session here, and the last command exits with 1 if `tdd` refuses:

```sh
furb begin shop
furb run shop "$(cat ~/.agents/skills/tdd/tdd.py)"
furb run shop 'await tdd("A discount never brings a price below zero")'
```

## Safety

> [!WARNING]
> furb runs what the model writes and doesn't ask first. Commit your work before you start.

In a container it gets a single folder of your disk, and still has the network:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

Install furb in there with the same command, then run `. ~/.profile` and `furb`. `docker start -ai furb-try` brings you back to it, with your sign-in and your sessions.

- On a Mac, agents and their commands write only to your project, the temporary folders and a few caches, listed under "Where agents may write" in `/config`. They can still read your files and use the network. If you start furb in your home folder itself, that limit is off.
- On Linux there is no such limit: a command can change every file that you can. Use the container.
- The [furb-guard](https://github.com/uael/furb-guard) kit asks you before commands such as `git push` or `sudo`.
- There is no telemetry. Your model provider receives what a program prints, and it can receive the value of any variable under 300 characters, so don't leave secrets where furb can read them.

## Models and accounts

| You have | Connect it with |
|---|---|
| Claude Pro or Max | `/login claude`, after reading [this](#claude) |
| ChatGPT | `/login codex` |
| An API key | `/login anthropic`, `/login openai` or [another service](docs/start.md#connect-a-model) |
| OpenRouter | `/login openrouter` |
| Ollama, LM Studio, llama.cpp | No sign-in, F2 lists their models, also those on your other machines. Little tested so far |

You can connect several of them and choose the model for each session. When your plan reaches its limit, an API key or another provider can continue the same request.

### Claude

Your Claude subscription works through a kit, [furb-claude-cli](https://github.com/uael/furb-claude-cli). It runs the official `claude` program on your computer, unmodified and under your own sign-in.

> [!IMPORTANT]
> Anthropic hasn't approved furb, and it's unclear whether [its terms](https://code.claude.com/docs/en/legal-and-compliance) allow this. It could restrict your account. If you don't want to take that risk, use an API key with `/login anthropic`.

Anthropic says that third-party apps [draw from the limits of your plan](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan). The [kit's page](https://github.com/uael/furb-claude-cli) explains what it starts and what it sends.

## Coming from another agent

`/import` brings over what the second column lists.

| From | Brought along | Not supported |
|---|---|---|
| Claude Code | CLAUDE.md, rules, skills, commands | hooks, permission rules |
| Codex | AGENTS.md, skills, prompts, sign-in | approvals, sandbox |
| Pi | AGENTS.md, .agents/skills | extensions |

MCP servers work with the [furb-mcp](https://github.com/uael/furb-mcp) kit.

## Extending furb

An extension of furb is called a kit: a folder with a little Python in it. You can write one, or describe what you want:

```
Show my test results in the top row, and run them again after every change.
```

furb writes the kit and turns it on in the window you have open. `/kits` lists those you can install, such as [a browser](https://github.com/uael/furb-browser) or [rewind](https://github.com/uael/furb-rewind), which takes the conversation and your files back to an earlier message. [How to write a kit](kits/README.md) explains the rest.

## Scripts and CI

`furb ask` prints the answer and nothing else:

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

[Scripts and servers](docs/drive.md) covers Python, TypeScript and Rust as well.

## Benchmark

Twenty-six feature requests in 26 open-source repositories, two tries each. Both agents used the same models at medium effort, and the tests that judged them were hidden. The cost is the average per request at list prices.

| Model | Agent | Solved | Cost |
|---|---|---|---|
| Claude Sonnet 5.6 | furb | 41 of 52 | $0.46 |
|  | Pi | 41 of 52 | $0.59 |
| GPT-6.2 Sol | furb | 35 of 52 | $0.31 |
|  | Pi | 37 of 52 | $0.38 |

- With Sol, Pi solved two more. So few tries don't show who solves more.
- A safety check of Claude ended one try of furb after three calls. It counts as not solved.
- furb is weaker on one of them, kombu. Over all runs with Sonnet, earlier builds included, it solved that one in 8 of 19 tries, and Pi in 8 of 8.
- Over all 52 tries, before rounding, furb cost 22% less than Pi with Sonnet and 17% less with Sol.
- furb stops some replies early, and no provider says what those cost, so they're an estimate. At twice that estimate furb would cost 18% less with Sonnet and 11% less with Sol.
- With nothing in the provider's cache when a task starts, it's 20% and 14% less.
- Earlier builds of furb were tried on the same requests, and what went wrong there was fixed. That may favor it.
- These are list prices. How much of a plan's limit each agent uses wasn't measured.
- Claude Code and Codex were last compared with furb 0.5.0, on ten of these requests. At list prices furb cost 43% less than Codex with GPT-6.3 Astra. With Claude Sonnet it cost 34% less than Claude Code, which on a subscription keeps its cache for an hour and pays more to write it. With an API key it keeps it for five minutes, as furb does, and furb would have cost about 19% less. Each pair solved 8 of 10.

[furb-bench](https://github.com/uael/furb-bench) has every run, the versions and the commands to repeat them.

## Updating and uninstalling

furb is new and changes often, sometimes [several times a day](https://github.com/uael/furb/releases). Run the install command again to get the latest version. What it runs is [the installer](release/install.sh) of the latest release. You can read that first, or [verify that GitHub built it](docs/start.md#check-the-install-script).

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh -s -- --remove
```

This removes furb and leaves your sessions. `--remove-all` takes those too, along with your settings and sign-ins. It lists everything and asks first.

If something doesn't work, please [open an issue](https://github.com/uael/furb/issues).

## Documentation

- [Getting started](docs/start.md)
- [Turn a recurring task into a function](docs/functions.md)
- [Kits](docs/kits.md) and [how to write one](kits/README.md)
- [Scripts and servers](docs/drive.md)
- [Why furb is built this way](docs/design.md)
- [Contributing](CONTRIBUTING.md)

## License

[AGPL-3.0](LICENSE). It covers furb, not the code you write with it. If you distribute a changed furb or offer it over a network, you have to give its users the source. Kits can have [any license](KITS-EXCEPTION).
