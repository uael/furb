<p align="center"><img src="docs/fur.webp" width="200" alt="The furb logo, in violet fur"></p>

<h1 align="center">furb</h1>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a></p>

An open-source coding agent that does its work by writing Python.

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

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="furb updates the eight dependencies of a blog with a saved function. Three updates break the tests, and the model changes the code until they pass. Then await upgrade() runs the same function again: five packages updated, with no model."></picture>

<p align="center"><sub>A saved function, run twice. In the first run three updates broke the tests, and Claude Sonnet fixed the code, shown at 4 times its speed. Then five packages were set back to older versions, and the second run took a few seconds and no tokens.</sub></p>

## Features

- `/fleet` to follow a session from your phone, over Tailscale
- Tests and builds keep running if furb is closed, updated or crashes
- [Skills written in Python](#skills-as-functions), next to the usual Markdown ones
- 43% cheaper than Codex over the ten requests of [the benchmark](#benchmark), about level with Pi
- `/import` if you're coming from Claude Code, Codex or Pi (hooks and permission rules don't come along)
- [Kits](docs/kits.md) for MCP, a browser, voice input
- New panels and commands on request, written by furb and loaded into the open window

## Why Python

Say you ask it to update your dependencies one at a time and to skip whatever breaks the tests. In furb the model writes the loop. This is more or less what it sends back, and furb starts running it before the last line has arrived:

```python
held_back = {}
package = json.loads(await bash("cat package.json"))
for name, version in package["dependencies"].items():
    r = await bash(f"npm install {name}@latest && npm test", ok=None)
    if r.code:
        await bash(f"npm install {name}@{version}")
        held_back[name] = r
```

On the small blog from the recording above, this loop leaves out express 5, js-yaml 5 and marked 18. Close the laptop, come back tomorrow and ask for an issue about each of them: `held_back` still has the npm output of all three in it.

`ask` puts a question to a model and returns the type you pass in. With a changelog at hand, the loop above could also do this:

```python
    if await ask(bool, f"Does this affect how we use {name}?\n{changelog}"):
        held_back[name] = changelog
```

Each statement runs as soon as it's complete. If one fails, the rest of the program is dropped and the model gets the error.

## Skills as functions

A skill is usually a page of text: write a failing test, then the code, go back if it's still red. That's a loop in English, and whether the model sticks to it is up to the model. furb reads such skills too, but you can also write one as a function. Here is test-driven development:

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

Save the function as `~/.agents/skills/tdd/tdd.py`, with a `SKILL.md` beside it that says when to use it and has `metadata:` and `  furb: tdd.py` in its header, and the model finds it in every project. [This guide](docs/functions.md) builds such a skill from the first line to a weekly run.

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

- On a Mac, agents and their commands write only to your project and a few caches, listed under "Where agents may write" in `/config`. They can still read your files and use the network. On Linux, use the container.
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

`/import` brings your setup along.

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

Ten feature requests in ten open-source repositories, one try each. The agents used the same models, and the tests that judged them were hidden. The cost is the average per request at list prices.

| Model | Agent | Solved | Cost |
|---|---|---|---|
| Claude Sonnet 5.6 | furb | 8 of 10 | $0.49 |
|  | Pi | 9 of 10 | $0.54 |
|  | Claude Code, API key | 8 of 10 | about $0.60 |
|  | Claude Code, subscription | 8 of 10 | $0.74 |
| Claude Opus 5.6 | furb | 7 of 10 | $1.22 |
|  | Pi | 8 of 10 | $1.31 |
|  | Claude Code, API key | 7 of 10 | about $1.40 |
|  | Claude Code, subscription | 7 of 10 | $1.70 |
| GPT-6.3 Astra | furb | 8 of 10 | $0.89 |
|  | Codex | 8 of 10 | $1.55 |

- Ten requests are too few to rank the agents by what they solve. Per solved request, Pi cost slightly less than furb.
- These are list prices. How much of a plan's limit each agent uses wasn't measured.
- Claude Code ran on a subscription. The rows for an API key are calculated from the same runs, because its cache is cheaper there.
- Earlier builds of furb were tried on the same ten requests, and what went wrong there was fixed. That may favor it.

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
