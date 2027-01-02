<p align="center"><img src="docs/fur.webp" width="150" alt="The furb logo, in violet fur"></p>

<h1 align="center">furb</h1>

<p align="center">An open-source coding agent that follows your steps, because they are code</p>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a></p>

Like how it fixed a bug? furb saves that as a Python function, which runs your tests, asks the model for the fix, and isn't done until they pass.

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="A person types a loop into furb that asks a model for a line on each of six commits. In round 4 the loop kills furb itself with kill -9, prints that furb is back, and goes on with lines 4, 5 and 6. Then furb fixes a bug, writes the function tdd for fixing bugs, and after /clear calls it on the next bug without being told. A pull request whose check failed is repaired and merged, Snake appears above the message box on a wish, and five agents fix five bugs at the same time."></picture>

<p align="center"><sub>Real sessions with Claude Sonnet 5.6, with the waiting cut out. Only GitHub is simulated.</sub></p>

- Works with your Claude or ChatGPT subscription, an API key, OpenRouter, or a model on your own machine
- Solved as many of [26 feature requests](#benchmark) as Pi with Claude Sonnet, for 22% less
- Adds what you miss to itself, like a list of your pull requests beside the chat
- Goes on after a crash in the middle of a loop, with every variable in place
- Runs agents side by side, on [your other computers](docs/computers.md) too, and opens on your phone

## Install

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
cd my-project
furb
```

For Linux, WSL 2 and Macs with Apple silicon. `/login` connects your account. Then say what's wrong, like "The date in the footer is a day behind". Or type `/demo` and watch a bug being fixed without an account.

> [!WARNING]
> furb runs commands without asking you first. On a Mac they can only write to your project, the temporary folders and a few caches, on Linux wherever you can. Commit before you start, or use [a container](docs/start.md#run-it-in-a-container). Esc twice stops everything.

### Claude

> [!IMPORTANT]
> Claude subscriptions work through [furb-claude-cli](https://github.com/uael/furb-claude-cli), which runs the official `claude` program. Anthropic hasn't approved furb and could restrict your account. With an API key you don't have that risk.

## Turn a good fix into a function

In [humanize](https://github.com/python-humanize/humanize), furb fixed a bug with a failing test first. Then:

```
I want every bug in this project fixed this way. Save it as a skill of this
project with a short function tdd(bug): the new test has to fail first, and
nobody may change it until it passes. Give up after five tries.
```

Here's the loop that furb wrote, 52 seconds later ([the whole file](docs/site/tdd.py)):

```python
for n in range(1, 6):
    note = await ask(str, f"Try {n} of 5. Fix this bug in the code: {bug}\n"
        f"Do not change {file}. The last run said:\n{said}\n"
        "Answer with what you changed.", me.name)
    if await bash(f"cat {shlex.quote(file)}", ok=None) != kept:
        await bash(f"cat > {shlex.quote(file)}", stdin=kept)
        said = f"You changed {file}. It is restored, and this try is lost."
        continue
    run = await bash(one, ok=None)
    if not run.code:
        run = await bash(f"{_RUN} tests", ok=None)
    if not run.code:
        return f"fixed in try {n}: {note}"
    said = shorten(run, 3000)
```

`ask` gives the model a job. `one` runs the new test, and `kept` is that test before the first try, so a model that changes the test only loses a try. After five tries `tdd` gives up with the last output and leaves your files as they are then.

Then the chat was cleared. On the next bug, furb called `tdd` by itself, and 28 seconds later all 652 tests passed. [This guide](docs/functions.md) builds such a function with you.

## Give it a goal

```python
async def goal(want: str):
    """Work on a goal until a fresh agent finds nothing missing."""
    missing = [want]
    for _ in range(20):
        done = await ask(bool, f"Goal: {want}\nStill missing: {missing}\n"
            "Work on it. Is the goal reached now?")
        if done:
            missing = await consult(list[str], "Try this project yourself and "
                f"change nothing. What is missing to reach this goal? {want}")
            if not missing:
                return "Reached"
    raise Refused(f"Not reached after 20 rounds: {missing}")
```

Your agent does the work. When it says that it's done, `consult` asks a new one, which knows nothing of it, what's missing. On humanize the goal was this:

```python
await goal("Somebody who has never seen humanize can copy every "
    "example from README.md, run it, and get exactly what the page says.")
```

Three new agents each still found something, such as a script that a fresh clone doesn't have. The fourth found nothing, after twelve minutes.

## Change furb itself

```
Show this repository's open pull requests in a list beside the chat.
```

<img src="docs/pulls.webp" width="760" alt="The window of furb, 31 seconds after the request. A list of 93 open pull requests stands in the sidebar, beside the chat.">

What furb adds to itself is called a [kit](docs/kits.md), and nearly all of furb is made of them. You can change each one, turn it off, or add [a browser](https://github.com/uael/furb-browser) and [MCP servers](https://github.com/uael/furb-mcp).

## Benchmark

<picture>
<source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="docs/cost-narrow-dark.svg">
<source media="(max-width: 767px)" srcset="docs/cost-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="docs/cost-dark.svg">
<img src="docs/cost.svg" width="840" alt="What each try cost, on 26 feature requests, two tries each. Claude Sonnet 5.6: furb $0.46 a try, Pi $0.59, both solved 41 of 52. GPT-6.2 Sol: furb $0.31 a try and 35 of 52 solved, Pi $0.38 and 37 of 52.">
</picture>


Two tries at requests from 26 open-source projects, judged by hidden tests. Earlier builds of furb had tried the same requests, which may help it. [furb-bench](https://github.com/uael/furb-bench) has every run and its limits.

## Documentation

- [Getting started](docs/start.md)
- [Turn a recurring task into a function](docs/functions.md)
- [Kits](docs/kits.md) and [how to write one](kits/README.md)
- [Your phone and your other computers](docs/computers.md)
- [Scripts and CI](docs/drive.md)
- [Why furb is built this way](docs/design.md)
- [Contributing](CONTRIBUTING.md) and [issues](https://github.com/uael/furb/issues)

## License

[AGPL-3.0](LICENSE) for furb, not for the code you write with it. Kits can have [any license](KITS-EXCEPTION).
