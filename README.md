<p align="center"><img src="docs/fur.webp" width="200" alt="The furb logo, in violet fur"></p>

<h1 align="center">furb</h1>

<p align="center">An open-source coding agent that turns the way you work into Python functions</p>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a></p>

furb is a coding agent like Claude Code, Codex or Pi. You can ask it to fix a bug, and if you like how it did that, you can ask it to fix every bug this way from now on. It then writes a function for it, a real one with a loop that ends when the tests pass, which it uses for the next bug without being told. When you miss something in furb itself, like a list of your open pull requests next to the chat, you can ask for that too. It adds the list to its own window while you have it open. It does the same for itself: when it keeps using a function that it wrote for its own work, it saves it so that your later sessions have it too.

It can do this because the model doesn't pick from a list of tools. It writes Python, where asking a model is a function like any other, so a program can run your tests, hand the output to the model in the middle and go on with what comes back. You can also type such programs yourself, in the same session.

furb works with your **Claude or ChatGPT subscription**, an API key, OpenRouter, or a model on your own machine. Anthropic hasn't approved furb though, and could restrict your account, so read [the part about Claude](#claude) before you connect that one.

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="A person asks furb for Snake above the message box and plays it while furb works. Five agents fix five bugs at the same time, and they go on while the terminal is closed. In a second session furb writes the function tdd for fixing bugs, and after /clear calls it on the next bug without being told. Then the context is opened and read, and a pull request whose check failed is repaired and merged."></picture>

<p align="center"><sub>Watch what is typed after <code>/clear</code>: only a different bug, and furb calls the function that it wrote for the one before. These are two real sessions with Claude Sonnet 5.6, with the waiting cut out. Only GitHub is simulated.</sub></p>

## Install

For Linux, Macs with Apple silicon, and WSL 2:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

You don't need root, because everything goes into your home folder. The same command updates furb later.

> [!WARNING]
> furb runs commands without asking you first. Commit your work before you start it in a project you care about, or use [a container](#safety). Esc twice stops everything that's running.

```sh
cd my-project
furb
```

It asks you to connect an account, and `/onboard` takes you through the rest of the setup. If you just want to look at it, type `/demo`, which fixes a small bug in a project of its own while you watch. You don't need an account for that.

You can also ask the agent that you use now to install it:

```
Install furb: https://uael.github.io/furb/setup.md
```

## Tell it once how you work

This happened in [humanize](https://github.com/python-humanize/humanize), a Python library that turns numbers and dates into text. The first request is one that any agent can handle. furb wrote a failing test, fixed the rounding and ran the tests again:

```
naturalsize(999_999) gives "1000.0 kB". It should be "1.0 MB".
Write a failing test first, then fix it.
```

Next week you'd have to say that again. You could put it in `AGENTS.md`, but then it's up to the model whether the test really fails first and whether it's still the same test at the end. So the second request was this one:

```
I want every bug in this project fixed this way. Save it as a skill of this
project with a short function tdd(bug): the new test has to fail first, and
nobody may change it until it passes. Give up after five tries.
```

52 seconds later there was [this function](docs/site/tdd.py) in the project, along with a line in `AGENTS.md` that says to use it, and furb had already tried it on a throwaway project. Then the conversation was emptied with `/clear`. This is all that was typed for the next bug:

```
For a time in Los Angeles where it is still today, naturalday() says "yesterday".
```

The model called `tdd` by itself. The function asked it for a test and ran that test, which failed as it should. Then it asked for the fix, made sure that the test file was still the same, and ran the new test and all the others. After 28 seconds the bug was fixed and the 652 tests in `tests/` passed.

Only two of those steps need a model: writing the test and writing the fix. The others are code that the model can't talk its way past:

- If it changes the test to get it to pass, the function puts the test back and that try is lost.
- If the new test passes before there's a fix, the function stops, because such a test proves nothing.
- After the fifth try it gives up and shows you what the tests said last. The new test and the last attempt stay in your files.

What a function can't do is make the model call it. The model did call it in both recorded sessions, but it can overlook a line in `AGENTS.md`. To be sure, press Ctrl+Y, which turns the message box into Python, and call it yourself: `await tdd("...")`.

## Ask for what's missing

```
Show this repository's open pull requests in a list beside the chat.
```

furb's window is a Python program too, so the agent can add to it while you have it open. This list was there after 30 seconds. furb then took a little over two more minutes to try it out in a second window. A click on a pull request opens it in the browser. It works the same way for a command, for Snake above the message box, or for the one thing that you liked about another agent:

```
Show my test results in the top row, and run them again after every change.
```

What you get is called a kit: a folder with a little Python in it, which you can read, change or turn off in `/kits`. If you tell furb to keep it, you have it in your other sessions too.

Nearly everything in furb is a kit, including what comes with it: the model providers, images, `AGENTS.md`, the agents that start other agents, and even the store from which you install kits. That means you can change any of it and don't have to wait for somebody to add what you need. `/kits` has those that are ready to install, such as [a browser](https://github.com/uael/furb-browser), [MCP servers](https://github.com/uael/furb-mcp), or scheduled work. [How to write a kit](kits/README.md) has the details.

furb also makes tools for itself. The model writes small functions for its own work all the time. When it has called one in four replies or more, furb looks in the next break whether a later session could use it. If so, it saves the function for this project or for all of yours and shows you a line with an undo. These functions are plain files that you or furb can improve later. This part is brand new, so how much it helps hasn't been measured.

## Features

- An agent can start others, for example five of them to fix five bugs at the same time. Each one is a session next to the chat that you can open, read and talk to. When one of them changes a file that another has read, furb tells that one what changed
- Close the terminal, and the agents go on. A test run or a build is a process of its own, so it also survives a crash or an update of furb. Type `furb` in the same folder to get back to the session
- Your accounts are all connected at the same time, so one session can use Claude, the next one ChatGPT, and another one a model in Ollama. F2 switches the model. When your plan is at its limit, an API key or another provider can go on with the same request
- Your computers work together over Tailscale. `/fleet` shows the sessions of all of them in one list, also on your phone, and a laptop can use the local models of the PC at home
- Hold the space bar and talk, after `/install dictation`. With `/install voice` you can go for a run with your phone in your pocket and talk with your agents
- You can look at everything that the model has in its context, message by message
- `/rewind` takes the conversation and your files back to an earlier message
- It makes its own tools. When the model keeps calling a small function that it wrote for its own work, furb can save it for later sessions and shows you a line with an undo
- Skills can be [Python functions](#skills-as-functions), next to the usual Markdown ones
- `/import` brings your instructions and skills along [from Claude Code, Codex or Pi](#coming-from-another-agent). They stay plain files that your old agent can still read
- It cost about a fifth less than Pi with Claude Sonnet, [on 26 feature requests](#benchmark)

## Skills as functions

A skill is usually a page of text, and furb reads those as well. But when that text says "run the check, fix what it finds, go back to step one", it's a loop in English, and the model decides whether to stick to it. When it was asked for a goal mode, furb wrote this loop in Python:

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

`bash` runs a command and raises `Refused` if it fails. `ask` gives the model something to do and waits for its answer, for which the model can take as many steps as it needs. Everything else is ordinary Python, so the loop ends when the command passes or the tries are used up, whatever the model thinks of its work.

Its first job was the README of humanize, where some of the examples no longer printed what the page said. With `python -m doctest README.md` as the check it got there on the second of five tries, with all 62 examples still in.

To have a function like this in every project, save it as `~/.agents/skills/goal/goal.py` and put this next to it as `SKILL.md`:

```markdown
---
name: goal
description: Use when the work is done once a shell command passes.
metadata:
  furb: goal.py
---
Call `await goal(check, task)`.
```

The model now finds it by itself. You can also run it from a shell or in CI, so that it doesn't depend on the model's choice. The session is called `docs` here, and the last command exits with 1 if `goal` gives up:

```sh
furb begin docs
furb run docs "$(cat ~/.agents/skills/goal/goal.py)"
furb run docs 'await goal("python3 -m doctest README.md", "Mend the examples in README.md")'
```

[This guide](docs/functions.md) builds another one step by step, from the first line to a job that runs every week.

## Benchmark

<picture>
<source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="docs/cost-narrow-dark.svg">
<source media="(max-width: 767px)" srcset="docs/cost-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="docs/cost-dark.svg">
<img src="docs/cost.svg" width="840" alt="What each try cost, on 26 feature requests, two tries each. Claude Sonnet 5.6: furb $0.46 a try, Pi $0.59, both solved 41 of 52. GPT-6.2 Sol: furb $0.31 a try and 35 of 52 solved, Pi $0.38 and 37 of 52.">
</picture>

furb and [Pi](https://pi.dev) each got the same 26 feature requests in 26 open-source projects, twice, with the same models at medium effort, and hidden tests decided what counts as solved. Two trial builds of furb 0.6.0, one in each round, cost 22% less with Claude Sonnet and 17% less with GPT-6.2 Sol. So few tries can't show which of the two solves more. Earlier builds of furb were tried on the same requests and what went wrong there was fixed, which may favor it.

| Model | Agent | Solved | Cost |
|---|---|---|---|
| Claude Sonnet 5.6 | furb | 41 of 52 | $0.46 |
|  | Pi | 41 of 52 | $0.59 |
| GPT-6.2 Sol | furb | 35 of 52 | $0.31 |
|  | Pi | 37 of 52 | $0.38 |

Claude Code and Codex last ran against an older furb, on ten of these requests, and each pair solved 8 of 10. At list prices furb cost 43% less than Codex with GPT-6.3 Astra, and about 19% less than Claude Code with Claude Sonnet and an API key.

<details><summary>More about these numbers</summary>

- They are list prices, the average of all 52 tries before rounding. How much of a plan's limit each agent uses wasn't measured.
- furb stops some replies early, and no provider says what those cost, so they're an estimate. At twice that estimate furb would cost 18% less with Sonnet and 11% less with Sol. With nothing in the provider's cache when a task starts, it's 20% and 14%.
- furb is weaker on one of the requests, kombu. Over all runs with Sonnet, earlier builds included, it solved that one in 8 of 19 tries, and Pi in 8 of 8. Another try of furb was ended by a safety check of Claude and counts as not solved.
- The older furb was 0.5.0. Claude Code ran on a subscription, where its cache lives for an hour and costs more to write, and there furb cost 34% less. The 19% are what it would have been with an API key, where the cache lives for five minutes, as it does for furb.

</details>

[furb-bench](https://github.com/uael/furb-bench) has every run, the versions, and the commands to repeat them.

## Safety

furb runs what the model writes as your user, and doesn't ask first. That's on purpose, it's YOLO by default. On a Mac its commands can only write to your project and a few caches, while on Linux they can write wherever you can. If you want walls that hold, use a container.

In a container it gets a single folder of your disk, and still has the network:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

Install furb in there with the same command, then run `. ~/.profile` and `furb`. `docker start -ai furb-try` brings you back to it, with your sign-in and your sessions.

- On a Mac, `/config` lists the places under "Where agents may write": your project, the temporary folders and a few caches. Commands can still read your files and use the network. If you start furb in your home folder itself, the limit is off.
- On Linux there's no such limit, and a command can change every file that you can.
- Esc twice stops everything. Files that were already changed stay changed, and git or `/rewind` brings them back.
- `/install guard` adds a [kit](https://github.com/uael/furb-guard) that asks you before commands such as `git push` or `sudo`.
- There's no telemetry. Your model provider receives what a program prints, and it can receive the value of any variable under 300 characters, so don't leave secrets where furb can read them.

## Models and accounts

| You have | Connect it with |
|---|---|
| Claude Pro or Max | `/login claude`, after reading [this](#claude) |
| ChatGPT | `/login codex` |
| An API key | `/login anthropic`, `/login openai` or [another service](docs/start.md#connect-a-model) |
| OpenRouter | `/login openrouter` |
| Ollama, LM Studio, llama.cpp | No sign-in needed. F2 lists their models, including those on your other machines. Little tested so far |

You can connect several of them and choose the model for each session.

### Claude

Your Claude subscription works through a kit, [furb-claude-cli](https://github.com/uael/furb-claude-cli), which runs the official `claude` program on your computer, unmodified and under your own sign-in.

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

## Scripts and CI

`furb ask` prints the answer and nothing else:

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

[Scripts and servers](docs/drive.md) shows how to get JSON back, and how to do this from GitHub Actions, Python, TypeScript or Rust.

## Updating and uninstalling

furb is new and changes often, sometimes [several times a day](https://github.com/uael/furb/releases). The install command gets you the latest version. What it runs is [the installer](release/install.sh) of that release, which you can read first, or [check that GitHub built it](docs/start.md#check-the-install-script).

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
