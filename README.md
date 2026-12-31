<p align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg"><img src="docs/mark.svg" width="88" alt="The furb logo"></picture></p>

<h1 align="center">furb</h1>

<p align="center"><b>The coding agent that answers with a program.</b></p>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a></p>

furb is an open-source coding agent for the terminal. It works by writing Python: each answer is a program that reads your code, edits it and runs your tests, with a loop or a condition wherever the task needs one. What it finds out stays in variables for the next answer.

Use it with your **Claude or ChatGPT subscription**, an API key, OpenRouter or a local model. Anthropic hasn't approved the use with a Claude plan, so read [what that means](#claude) first.

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

To see it at work without an account, start `furb` and type `/demo`. furb runs commands without asking you first, so read [Safety](#safety) before you use it on a real project.

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="furb updates the eight dependencies of a blog one at a time and runs the tests after each. A table shows the old and the new version of each package, and why express 5, js-yaml 5 and marked 18 were left out."></picture>

<p align="center"><sub>One run with Claude Sonnet. It took 96 seconds, and the work is shown at 4 times its speed.</sub></p>

## Highlights

- **[Skills as functions](#skills-as-functions).** Write a review, a release or TDD as a Python function. Its steps run in the same order every time, and the model is asked only where judgment is needed.
- **Lower cost.** On ten feature requests, furb cost 43% less than Codex and also less than Claude Code, and solved as many. Pi cost about the same as furb and solved one more. See the [numbers and their limits](#benchmark).
- **Results stay in memory.** A log or a file that was read once is still there in the next answer. The model can search it again without sending it through the context a second time.
- **Sessions survive a crash.** Kill furb or update it in the middle of a test run. The tests keep running, and the session comes back with its variables.
- **An interface you change by asking.** Ask for a panel, a command or another layout, and it appears in the window you have open.
- **Your sessions on your phone.** `/remote` opens them in its browser. Both devices need Tailscale.

## How it works

In the recording above, furb is asked to update the dependencies of a small blog one at a time, and to leave out what breaks the tests. Most of the work is done by one program. This is how Claude Sonnet wrote it, with the long lines wrapped and without the two checks at its end:

```python
names_ = ["compression", "date-fns", "dotenv", "express", "js-yaml",
          "marked", "mime-types", "nanoid"]
results = {}

async def attempt(n, v):
    await bash('mkdir -p "$TMPDIR/keep" && '
               'cp package.json package-lock.json "$TMPDIR/keep/"')
    r = await bash(f"npm install --save-exact {n}@{v} 2>&1 && "
                   "npm test 2>&1", ok=None)
    if r.code:
        await bash('cp "$TMPDIR/keep/package.json" '
                   '"$TMPDIR/keep/package-lock.json" . && npm ci 2>&1')
    return r

for n in names_:
    old = json.loads(await bash("cat package.json"))["dependencies"][n]
    new = (await bash(f"npm view {n} version")).strip()
    r = await attempt(n, new)
    results[n] = [old, new, r.code]
    print(n, old, "->", new, "exit", r.code)
    if r.code:
        print("\n".join([l for l in r.lines
            if re.search(r"✖|Error|ERR|not ok|rror:", l)][:12]))
        major = old.split('.')[0]
        got = json.loads(await bash(f"npm view {n}@^{major} version --json"))
        best = max([got] if isinstance(got, str) else got,
            key=lambda s: [int(x) for x in re.findall(r"\d+", s)[:3]])
        if best != old:
            r2 = await attempt(n, best)
            results[n] += [best, r2.code]
            print("  within", major, "->", best, "exit", r2.code)
```

`bash` runs a command, and `ok=None` accepts any exit code. If an install or a test fails, the old files come back and the program tries the newest version with the same major. That way `express` and `js-yaml` still got an update, and only `marked` stayed where it was. All in all the program ran 44 commands, and the model didn't have to come back between them.

The same request was recorded six times. The updates were right each time, but one run ended without a summary and one summary miscounted.

Any agent with a shell can write such a loop as a script. In furb it's how every answer works, and two things come with it. The variables stay: ask for an issue for each package that was held back, and `results` is still there. And with `ask`, a program can put a question to the model in the middle of a loop.

Each statement runs as soon as it's complete, while the model writes the rest. If one fails, the program stops, the model gets the error, and what has already run stays done. With ChatGPT and OpenRouter the program travels inside a single tool call, because their models write it more reliably that way.

## Skills as functions

A skill tells an agent how to do a recurring task, and usually it's a text: do step one, then step two, and go back if the tests are still red. The model decides how closely it follows that. In furb a skill can also be a function. The order, the loop and the limit are code, and `ask` gives single steps to the model.

This is test-driven development:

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

The new test has to fail first, and if the test file is changed afterwards, `tdd` stops. The model calls `tdd` like any other function, and a request is all it takes:

```python
await tdd("A discount never brings a price below zero")
```

Save the function as `~/.agents/skills/tdd/tdd.py`, with a `SKILL.md` beside it that says when to use it, and the model finds it in every project. [This guide](docs/functions.md) builds such a skill from the first line to a weekly run.

You can also run it yourself or in CI, so that it doesn't depend on the model's choice. `shop` is the name of the session here, and the last command exits with 1 if `tdd` refuses:

```sh
furb begin shop
furb run shop "$(cat ~/.agents/skills/tdd/tdd.py)"
furb run shop 'await tdd("A discount never brings a price below zero")'
```

## Install

furb runs on Linux, on Macs with Apple silicon and in WSL 2. It installs into your home folder and doesn't need root:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

Then start it in your project:

```sh
cd my-project
furb
```

`/onboard` sets up your accounts, models and kits step by step. Run the install command again to update. You can [read the script](release/install.sh) first, or [verify that GitHub built it](docs/start.md#check-the-install-script).

To uninstall:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh -s -- --remove
```

Your sessions stay. To delete them as well, along with your settings and sign-ins, use `--remove-all` instead. It lists everything and asks first.

furb is new and changes often, sometimes [several times a day](https://github.com/uael/furb/releases). If something doesn't work, please [open an issue](https://github.com/uael/furb/issues).

## Safety

> [!WARNING]
> furb runs what the model writes with your permissions, and it doesn't ask first. Commit your work before you start.

A container gives it a single folder and nothing else of your computer:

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
| Ollama, LM Studio, llama.cpp | No sign-in, F2 lists their models. Little tested so far |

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

## Documentation

- [Getting started](docs/start.md)
- [Turn a recurring task into a function](docs/functions.md)
- [Kits](docs/kits.md) and [how to write one](kits/README.md)
- [Scripts and servers](docs/drive.md)
- [Why furb is built this way](docs/design.md)
- [Contributing](CONTRIBUTING.md)

## License

[AGPL-3.0](LICENSE). It covers furb, not the code you write with it. If you distribute a changed furb or offer it over a network, you have to give its users the source. Kits can have [any license](KITS-EXCEPTION).
