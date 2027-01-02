# furb, a coding agent that saves the way you work as Python functions

*Abel Lucas, 2 January 2027*

In May I had a bash script that ran Claude Code in a `while true`. I sat next to it and pressed Ctrl-C when the code looked good enough to me.

I wanted the agent to write scripts like that for me, and to come up with something better than `true`. So in June I started working on my own agent, next to my day job. It’s called [furb](https://github.com/uael/furb), it’s open source and you can install it from today. It works with a ChatGPT or Claude subscription, an API key or a local model.

With furb you walk the agent through a bug once, the way you like it done, and then ask it to save that as a function. For the next bug you only describe the bug.

## Where the script came from

I hate it when a spec drifts away from what I asked for. So I’d let Claude ask me questions until we agreed on everything, and then that conversation was the spec. I forked it for each piece of work, and forked it again to check the diff. The script did the same in a loop, with a prompt that began “Above is authoritative, implementation is not.”

Then I read the code of Mario Zechner’s [Pi](https://mariozechner.at/posts/2025-11-30-pi-coding-agent/), and it made me want to try to build an agent myself. In Pi you can program how the agent works. I wanted the model to do that programming.

By July my agent had its own drifting spec. The model got some 35,000 tokens of code and documentation before I could say hello, and the two didn’t agree any more. I threw out the documentation. It reads the [source of the program that it runs in](https://github.com/uael/furb/blob/main/crates/furb-agent/text/engine.py) now, which is under 5,000 tokens, and there’s no second text that can drift away from it.

## What you type for the next bug

Other agents give the model a list of tools, one for reading files, one for bash and a few more. In furb the model answers with a Python program, and furb runs it while it’s still being written. To run a command it writes `await bash("npm test")`, and to give the model itself something to do it writes `await ask(str, "...")`. (Pi and Codex have a code mode for this that you can turn on, next to their tools.)

Here’s a session with Claude Sonnet 5.6 on `humanize`, a Python library that turns numbers and dates into text. `naturalsize(999_999)` gave `1000.0 kB` where it should be `1.0 MB`. The first request was to write a failing test for that and then fix it, and it did. Any agent can do this. Then came the second request:

> I want every bug in this project fixed this way. Save it as a skill of this project with a short function `tdd(bug)`: the new test has to fail first, and nobody may change it until it passes. Give up after five tries.

furb wrote the function and tried it on a throwaway project. It’s in a `tdd.py` in the project, so you can read it, change it and commit it like the rest of your code. This is [the function](https://github.com/uael/furb/blob/main/docs/site/tdd.py) without its first half, which asks for the test and checks that it fails:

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

`kept` is a copy of the test file and `one` runs the new test. So that’s my script from May, except that it stops when the new test and the rest of the suite pass, or after five tries. And a model that wants green tests sometimes changes the test, so that’s checked too. (It only watches that one file. A fixture somewhere else or the pytest config could still be changed.)

`me.name` sends the question back into the same session, so Sonnet still knows what it has read.

Then the conversation was emptied with `/clear`, and this is all that was typed for the next bug:

> For a time in Los Angeles where it is still today, `naturalday()` says “yesterday”.

![A session of furb on humanize. The saved function tdd fixes the next bug after /clear: the new test fails first, then it passes, and all 652 tests in tests/ with it.](https://raw.githubusercontent.com/uael/furb/main/docs/blog/bugs.webp)

Recorded with Claude Sonnet 5.6 in 28 seconds. The film shows the waiting faster.

Nobody mentioned a test, but Sonnet called `tdd`, and `tdd` called Sonnet back and asked it for one. The test sets the clock to 4 a.m. UTC on January 2, when it’s still January 1 in Los Angeles. It failed, so the loop started. The first fix was enough, and all 652 tests in `tests/` passed. At API prices this second bug cost 7 cents.

Sonnet knew about `tdd` because furb had added a line to `AGENTS.md`. A model can miss a line like that. If you want to be sure, press Ctrl+Y in the message box and call it yourself with `await tdd("...")`, or [run it in CI](https://uael.github.io/furb/functions.html).

## YOLO by default

furb runs what the model writes as your user, and it doesn’t ask you first. With `/install guard` it asks before things like `git push` or `sudo`, and you can add your own commands to that list. That catches mistakes, but not a script that deletes files by itself. On a Mac, commands can only write to the project and to some caches, but they can still read everything and use the network. On Linux nothing holds them back. If you don’t want that, run it in a container. It can still change the folder that you start it in and use the network, but it can’t get at the rest of your disk:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

And then in there, or without a container:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
. ~/.profile
furb
```

With `/demo` you can watch it fix a small bug, that works without an account. If you have a Claude subscription, [read this](https://github.com/uael/furb#claude) before you connect it, because Anthropic hasn’t approved furb.

I also had furb and Pi do [the same 26 feature requests](https://github.com/uael/furb-bench), once each. With Claude Sonnet 5.6 furb cost $0.45 per request and solved 20, Pi cost $0.61 and solved 21. With GPT-6.2 Sol it was $0.32 and 19 against $0.38 and 18. That’s too few to say who solves more, and I had already fixed problems that came up in twelve of them, which may help furb.

I’ve always loved writing code, Rust most of all, but I didn’t type any of furb. Models did. There are going to be bugs, and you can report them [here](https://github.com/uael/furb/issues).
