<p align="center"><img src="docs/fur.webp" width="150" alt="The furb logo, in violet fur"></p>

<h1 align="center">furb</h1>

<p align="center">An open-source coding agent that turns your rules into code</p>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a> · <a href="#status">Status</a></p>

Ask it to save "write a failing test first", and furb writes a Python function into your repository. On the next bug, that function won't ask the model for a fix until the new test has failed.

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="A person reports a bug, and furb fixes it with a failing test first. Asked to fix every bug this way, it writes the function tdd, and after /clear it calls that on the next bug without being told. A pull request whose check failed is repaired and merged, Snake appears above the message box on a wish, and five agents fix five bugs at the same time."></picture>

<p align="center"><sub>Real sessions with Claude Sonnet 5.6, with the waiting cut out. Only GitHub is simulated.</sub></p>

## Install

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

Then type `furb` in a project. It works with your Claude or ChatGPT subscription ([about Claude](#claude)), OpenRouter or an API key, and `/demo` needs none of them. For Linux, WSL 2 and Macs with Apple silicon.

> [!WARNING]
> furb runs commands without asking you first. On Linux they can write wherever you can, on a Mac only to your project, the temporary folders and a few caches. Commit before you start, or use [a container](docs/start.md#run-it-in-a-container). Esc twice stops everything.

## Every bug, the same way

furb had just fixed a bug in [humanize](https://github.com/python-humanize/humanize) with a failing test first. Next came this:

```
I want every bug in this project fixed this way. Save it as a skill of this
project with a short function tdd(bug): the new test has to fail first, and
nobody may change it until it passes. Give up after five tries.
```

Now the project has [that function](docs/site/tdd.py). Once the new test has failed, it does this:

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

`ask` gives the model a job, `one` runs the new test. If the model bends that test, the old one comes back and the try is lost.

Then the chat was cleared, and the next bug came in like any other:

```
For a time in Los Angeles where it is still today, naturalday() says "yesterday".
```

furb called `tdd` by itself, and all 652 tests passed.

## When no test can tell

Is a README good enough for a newcomer? Let one try it until nothing is missing:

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

await goal("Somebody who has never seen humanize can copy every "
    "example from README.md, run it, and get exactly what the page says.")
```

`consult` asks a new agent each time. Three found something, such as a script that a fresh clone doesn't have, and the fourth found nothing.

## Change furb, too

```
Show this repository's open pull requests in a list beside the chat.
```

Half a minute later:

<img src="docs/pulls.webp" width="760" alt="The window of furb, 31 seconds after the request. A list of 93 open pull requests stands in the sidebar, beside the chat.">

Like nearly everything in furb, the list is a [kit](docs/kits.md): a folder of Python to edit or turn off.

## Kill it in round 4

Press Ctrl+Y and paste this loop. It needs no account, and it kills the furb that runs it:

```python
for n in range(1, 9):
    if n == 4:
        await bash("kill -9 $(ps -o ppid= $PPID)")
        print("furb was killed, and is back")
    print(n, await bash("sleep 1; ps -o ppid= $PPID"))
```

```
1  3882
2  3882
3  3882
furb was killed, and is back
4  4537
5  4537
6  4537
7  4537
8  4537
```

The long number is the process of furb. From round 4 on it's a new one, and no round is missing.

## Benchmark

<picture>
<source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="docs/cost-narrow-dark.svg">
<source media="(max-width: 767px)" srcset="docs/cost-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="docs/cost-dark.svg">
<img src="docs/cost.svg" width="840" alt="What each try cost, on 26 feature requests, two tries each. Claude Sonnet 5.6: furb $0.46 a try, Pi $0.59, both solved 41 of 52. GPT-6.2 Sol: furb $0.31 a try and 35 of 52 solved, Pi $0.38 and 37 of 52.">
</picture>

Each of 26 feature requests was tried twice and judged by hidden tests. Earlier builds of furb had tried them before, which may help it. Every run is in [furb-bench](https://github.com/uael/furb-bench).

## Status

furb is new, sometimes with several [releases](https://github.com/uael/furb/releases) a day. Before you switch:

- It has no permission prompts. The kit [Guard](https://github.com/uael/furb-guard) adds them for commands like `git push` and `sudo`.
- The model can forget to call your function. When it matters, press Ctrl+Y and type `await tdd("...")` yourself.
- You can have several agents at once, also on [your other computers](docs/computers.md) and from your phone, but no cloud that runs them.
- `/import` brings your instructions and skills from Claude Code, Codex or Pi, but no hooks, permission rules or extensions.
- Models on your own machine, in Ollama or LM Studio, have had little testing.
- This version hasn't been measured against Claude Code or Codex.

### Claude

> [!IMPORTANT]
> A Claude subscription works through [furb-claude-cli](https://github.com/uael/furb-claude-cli), which runs the official `claude` program. Anthropic hasn't approved furb and could restrict your account. If you don't want to risk that, use an API key.

## Documentation

- [Getting started](docs/start.md)
- [Turn a recurring task into a function](docs/functions.md)
- [Kits](docs/kits.md) and [how to write one](kits/README.md)
- [Your phone and your other computers](docs/computers.md)
- [Scripts and CI](docs/drive.md)
- [Why furb is built this way](docs/design.md)
- [Contributing](CONTRIBUTING.md) and [issues](https://github.com/uael/furb/issues)

## License

[AGPL-3.0](LICENSE) for furb, not for your code.
