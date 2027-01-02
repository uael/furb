<p align="center"><img src="docs/fur.webp" width="150" alt="The furb logo, in violet fur"></p>

<h1 align="center">furb</h1>

<p align="center">An open-source coding agent that survives kill -9 and goes on with the same line of its program</p>

<p align="center"><a href="https://uael.github.io/furb/">Website</a> · <a href="docs/start.md">Getting started</a> · <a href="docs/kits.md">Kits</a> · <a href="#benchmark">Benchmark</a></p>

furb does its work by writing Python programs and running them, and such a program can ask a model in the middle of a loop. Kill furb in round 4, and round 4 goes on, with every variable where it was and no command run twice.

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="A person types a loop into furb that asks a model for a line on each of six commits. In round 4 the loop kills furb itself with kill -9, prints that furb is back, and goes on with lines 4, 5 and 6. Then furb fixes a bug, writes the function tdd for fixing bugs, and after /clear calls it on the next bug without being told. A pull request whose check failed is repaired and merged, Snake appears above the message box on a wish, and five agents fix five bugs at the same time."></picture>

<p align="center"><sub>Real sessions with Claude Sonnet 5.6, with the waiting cut out. Only GitHub is simulated.</sub></p>

## What's different about it

Most coding agents are a chat that calls tools. furb is a Python program that keeps running, and the model is something that this program calls.

- **It goes on where it was.** If furb crashes, or you kill it, it comes back by itself and its program continues in the line it was in. A command that was running has kept running in the meantime, so nothing is started or paid for twice. [One of the tests](check/stories.toml) kills furb twelve times while a loop runs commands, and then checks that each command ran exactly once.
- **Your code decides when a model is asked.** `if await ask(bool, "Is this safe to merge?")` can stand in the middle of a loop, and if the model says that it's done but your test fails, the loop doesn't end.
- **What you teach it becomes code.** When you like how it fixed a bug, it writes a function that fixes [the next one the same way](#how-a-bug-fix-turns-into-a-function).
- **You can type into the same program.** Ctrl+Y turns the message box into Python, and there you use the variables and functions of the agent, as it can use yours.
- **It costs less.** On [26 feature requests](#benchmark) with Claude Sonnet it solved as many as Pi, for 22% less.

You can check the first one in a minute, without an account. This loop prints the number of the process that it runs in, and in round 4 it kills that process. Press Ctrl+Y in furb and paste it:

```python
for n in range(1, 9):
    if n == 4:
        await bash("kill -9 $(ps -o ppid= $PPID)")
        print("furb was killed, and is back")
    print(n, await bash("sleep 1; ps -o ppid= $PPID"))
```

From round 4 on it prints another number, and no round is missing or there twice.

It works with your **Claude or ChatGPT subscription**, with OpenRouter or an API key, and with a model that runs on your own machine. Before you connect Claude, please read [what that could mean for your account](#claude), because Anthropic hasn't approved furb.

## Install

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

This is for Linux, WSL 2 and Macs with Apple silicon. It installs into your home folder, so you don't need root, and when you run it again later it updates furb.

> [!WARNING]
> furb runs commands without asking you first. Commit your work before you try it on a project that you care about, or give it [a container](#safety) to work in. If it goes wrong, pressing Esc twice stops everything.

Now open it in a project:

```sh
cd my-project
furb
```

The first time, the window offers to sign you in and to set up the rest. If you'd rather see it work before you connect anything, type `/demo`, and it fixes a small bug in a project of its own. The model's answers are recorded for that, so you don't need an account.

You can also leave the installation to the agent that you use now:

```
Install furb: https://uael.github.io/furb/setup.md
```

## Models and accounts

| You have | Connect it with |
|---|---|
| Claude Pro or Max | `/login claude`, after reading [this](#claude) |
| ChatGPT | `/login codex` |
| An API key | `/login anthropic`, `/login openai` or [another service](docs/start.md#connect-a-model) |
| OpenRouter | `/login openrouter` |
| Ollama, LM Studio, llama.cpp | No sign-in needed. F2 lists their models, including those on your other machines. Little tested so far |

You can connect several of these and choose a model for each session.

### Claude

Your Claude subscription works through a kit called [furb-claude-cli](https://github.com/uael/furb-claude-cli), which runs the official `claude` program on your computer, unmodified and signed in as you.

> [!IMPORTANT]
> Anthropic hasn't approved furb, and it isn't clear whether [its terms](https://code.claude.com/docs/en/legal-and-compliance) allow this, so it could restrict your account. If you'd rather not risk that, use an API key with `/login anthropic`.

Anthropic says that third-party apps [draw from the limits of your plan](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan). To see exactly what the kit starts and sends, read [its own page](https://github.com/uael/furb-claude-cli).

## How a bug fix turns into a function

[humanize](https://github.com/python-humanize/humanize) is a Python library that turns numbers and dates into text, and it had a rounding bug:

```
naturalsize(999_999) gives "1000.0 kB". It should be "1.0 MB".
Write a failing test first, then fix it.
```

Any coding agent can do that, and furb went about it as you'd expect, with a test that failed, a fix, and another run of the tests. You'd probably like the next bug to be fixed in the same order, though. If you write that into `AGENTS.md`, the model has to think of it again at every step. So the next request was this one:

```
I want every bug in this project fixed this way. Save it as a skill of this
project with a short function tdd(bug): the new test has to fail first, and
nobody may change it until it passes. Give up after five tries.
```

52 seconds later there were [39 lines of Python](docs/site/tdd.py) in the project's `.agents/skills`, which furb had already tried on a throwaway project, and a line in `AGENTS.md` that says when to use them. Then the conversation was cleared with `/clear`, and furb got another bug without a word about how to fix it:

```
For a time in Los Angeles where it is still today, naturalday() says "yesterday".
```

The model called `tdd`, and from there on the function was in charge. It asked the model for a test and ran that test, which failed as it should. Then it asked for a fix, checked that the test file was still the same, and ran the new test and all the others. 28 seconds after the request the bug was fixed, and the 652 tests in `tests/` passed.

So the model wrote the test and the fix, and everything around them was code that it can't argue with. If it edits the test to get it to pass, the function puts the old one back and counts the try as failed. If a new test passes before there's a fix, the function stops, because that test doesn't show the bug. It allows five tries in all. When the fifth one fails too, it gives up and tells you what the tests said last, and since the test and the latest attempt are still in your files, you can take over from there.

The one thing that's still up to the model is whether it calls the function at all. It did in both recorded sessions, but it can miss that line in `AGENTS.md` like any other. When it matters, call it yourself: Ctrl+Y turns the message box into Python, and there you type `await tdd("...")`.

## Skills as functions

furb saved `tdd` as a skill. Usually a skill is a page of text, and furb reads those too, but when such a page says "run the check, fix what it finds, go back to step one", you depend on the model to keep track of where it is. In a function the loop is really there. This one is a whole goal mode:

```python
async def goal(want: str):
    """Work on a goal until a fresh agent finds nothing missing."""
    missing = [want]
    for _ in range(20):
        await ask(str, f"Goal: {want}\nStill missing: {missing}\nDo it.")
        missing = await consult(list[str], "Try this project yourself and "
            f"change nothing. What is missing to reach this goal? {want}")
        if not missing:
            return "Reached"
    raise Refused(f"Not reached after 20 rounds: {missing}")
```

`ask` gives the job to the agent that you're talking to, and it can take as many steps as it needs. `consult` starts a new agent that knows nothing of your conversation, and waits until it has answered with a list of strings. That's on purpose. The agent that did the work knows what it meant to do and easily overlooks what's missing, while the new one only has what's really in the folder. As long as its list has something in it, the loop goes on. When a command can decide, like your tests, put that in place of `consult`, because it costs nothing.

Press Ctrl+Y, paste the function, and then give it a goal that no single command could check. Here it is on humanize:

```python
await goal("Somebody who has never seen humanize can copy every "
    "example from README.md, run it, and get exactly what the page says.")
```

It took eight minutes and four of those checks. The first new agent cloned humanize as the README told it to and found that three examples failed there, because nobody had compiled the translations. The next two still found smaller things, and the fourth one found nothing. By then the README had the missing steps for the installation, and examples that print what it says they do. All these agents work in your folder, so commit your work before you start a goal.

You can save such a function for all your projects, run it from a shell or in CI, or have it run every Monday. [This guide](docs/functions.md) shows each of these on a job that most projects have, which is updating the dependencies.

## Change furb while you use it

When you miss something in furb itself, you can ask for that too:

```
Show this repository's open pull requests in a list beside the chat.
```

The list was there after 30 seconds, and a click on a pull request opens it in the browser. furb spent another two minutes on trying it out in a second window, to be sure that it works. You can get a new command in the same way, or that one feature you'd miss from your old agent:

```
Show my test results in the top row, and run them again after every change.
```

What furb makes for you is called a kit, which is a folder with some Python in it. You can read it, change it, turn it off in `/kits`, or tell furb to keep it for your other sessions. Nearly everything that furb comes with is a kit too, from the model providers to the store where you get more of them, so you can also change how those work and don't have to wait for somebody to do it for you. In `/kits` you'll find [a browser](https://github.com/uael/furb-browser), [MCP servers](https://github.com/uael/furb-mcp), scheduled jobs and many others, and if you'd rather write one by hand, start [here](kits/README.md).

After a while furb also collects tools of its own. The model writes small helper functions all the time, and it uses most of them only once. But when it has come back to one of them in at least four replies, furb waits for a quiet moment and has the model decide if a later session could use it. If so, the function is saved for this project or for all of yours, and you see a line about it with an undo. This is brand new, so there are no measurements yet of how much it helps.

## Features

- Give five bugs to five agents at once. Each of them works in a session of its own, which you can open, read and talk to, and when one changes a file that another has read, the other one hears about it
- Close the terminal while they work, and they go on. Test runs and builds even survive a crash or an update of furb, because each of them is a process of its own. To get back, type `furb` in the same folder
- Connect as many accounts as you have. One session can use Claude, another one ChatGPT and a third a model in Ollama, and F2 switches the model. When your plan reaches its limit, an API key or another provider can go on with the same request
- `/fleet` shows the sessions of all your computers in one list, on your phone as well, and lets your laptop use the local models of the PC at home. It works over Tailscale, and [this page](docs/computers.md) tells you how
- Talk instead of typing. With `/install dictation` you hold the space bar, and with `/install voice` you can go for a run and talk with your agents through your phone
- Open the context and read everything that the model has in front of it, message by message
- Go back to an earlier message with `/rewind`, which also takes your files back
- Keep your setup: `/import` brings along your instructions and skills [from Claude Code, Codex or Pi](#coming-from-another-agent), and your old agent can still read them
- Pay about a fifth less than with Pi, if [26 feature requests](#benchmark) with Claude Sonnet are anything to go by

## Benchmark

<picture>
<source media="(max-width: 767px) and (prefers-color-scheme: dark)" srcset="docs/cost-narrow-dark.svg">
<source media="(max-width: 767px)" srcset="docs/cost-narrow.svg">
<source media="(prefers-color-scheme: dark)" srcset="docs/cost-dark.svg">
<img src="docs/cost.svg" width="840" alt="What each try cost, on 26 feature requests, two tries each. Claude Sonnet 5.6: furb $0.46 a try, Pi $0.59, both solved 41 of 52. GPT-6.2 Sol: furb $0.31 a try and 35 of 52 solved, Pi $0.38 and 37 of 52.">
</picture>

furb and [Pi](https://pi.dev) got the same 26 feature requests from 26 open-source projects, with the same models at medium effort. Each of them tried every request twice, and hidden tests decided which tries count as solved. With Claude Sonnet both solved the same number, and furb cost 22% less. With GPT-6.2 Sol furb cost 17% less but solved two fewer, and with so few tries that could be chance.

| Model | Agent | Solved | Cost |
|---|---|---|---|
| Claude Sonnet 5.6 | furb | 41 of 52 | $0.46 |
|  | Pi | 41 of 52 | $0.59 |
| GPT-6.2 Sol | furb | 35 of 52 | $0.31 |
|  | Pi | 37 of 52 | $0.38 |

You should know that earlier builds of furb were tried on the same requests and that what went wrong there was fixed, which may give it an advantage. The numbers come from two trial builds of furb 0.6.0, one for each round.

Claude Code and Codex haven't run against this version. Each of them was compared with an older furb on ten of the requests, and both sides solved 8 of the 10. At list prices, furb was 43% cheaper than Codex with GPT-6.3 Astra, and about 19% cheaper than Claude Code with Claude Sonnet and an API key.

<details><summary>More about these numbers</summary>

- All costs are list prices, averaged over the 52 tries before rounding. Nobody measured how much of a subscription's limit each agent uses up.
- furb stops some replies early, and since no provider tells what such a reply costs, that part is an estimate. If it were twice as high, furb would still cost 18% less with Sonnet and 11% less with Sol. If nothing were in the provider's cache when a task starts, it would be 20% and 14%.
- There's one request, kombu, on which furb is weaker. Counting all runs with Sonnet, those of earlier builds too, furb solved it in 8 of 19 tries and Pi in 8 of 8. Another try of furb was ended by a safety check of Claude and counts as not solved.
- The older furb was 0.5.0. Claude Code ran on a subscription, where its cache lives for an hour and is more expensive to write, and there furb cost 34% less. The 19% are what it would have been with an API key, where the cache lives for five minutes, as it does for furb.

</details>

You can find every run, the versions and the commands to repeat them in [furb-bench](https://github.com/uael/furb-bench).

## Safety

Whatever the model writes, furb runs it as your user and doesn't ask. That's on purpose, but you should know what it means on your system. On a Mac, commands can read your files and use the network, but they can only write to your project, the temporary folders and a few caches, which `/config` lists under "Where agents may write". If you start furb in your home folder itself, that limit is off. On Linux there is no such limit, so a command can change every file that you can change.

If that's more than you want to allow, there's a way to shut it in.

In a container it gets a single folder of your disk, and still has the network:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

Install furb in there with the command from above, then run `. ~/.profile` and `furb`. Your sign-in and your sessions stay in that container, and `docker start -ai furb-try` gets you back to them.

Outside of a container you can install [Guard](https://github.com/uael/furb-guard) with `/install guard`, so that furb asks you before commands like `git push` or `sudo`. Esc twice stops everything, but files that have been changed by then stay changed until you take them back with git or `/rewind`.

There's no telemetry. Your model provider does see everything that a program prints, though, and when a long session gets shortened it can also receive the values of variables that are still in memory, as long as they're under 300 characters. So don't leave secrets where furb can read them.

## Coming from another agent

Type `/import`, and furb takes over what it can use from your old setup. Some things it can't, so look at the last column before you switch:

| From | Brought along | Not supported |
|---|---|---|
| Claude Code | CLAUDE.md, rules, skills, commands | hooks, permission rules |
| Codex | AGENTS.md, skills, prompts, sign-in | approvals, sandbox |
| Pi | AGENTS.md, .agents/skills | extensions |

## Scripts and CI

You can also ask furb something from a script, and `furb ask` then prints only the answer:

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

If your script needs JSON, or if you want to do this from GitHub Actions, Python, TypeScript or Rust, read [Scripts and CI](docs/drive.md).

## Updating and uninstalling

furb is new, and there are [new releases](https://github.com/uael/furb/releases) all the time, sometimes several on one day. You get the latest one with the install command from above. What that command runs is [the installer](release/install.sh) of the release, which you can read first, or [have GitHub confirm](docs/start.md#check-the-install-script) that it was built from this repository.

To uninstall furb but keep your sessions:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh -s -- --remove
```

With `--remove-all` your sessions, settings and sign-ins go as well, but it first lists everything and asks you.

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
