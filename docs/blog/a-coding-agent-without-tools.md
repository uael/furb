# furb, a coding agent without tools

*Abel Lucas, 2 January 2027*

Since June I've been working on a coding agent, and today I'm releasing it. It's called [furb](https://github.com/uael/furb). You can use it with your ChatGPT or Claude subscription or with an API key, and the code is open source.

Your current agent probably gives its model a list of tools. If the model wants to read a file, it picks the tool for reading, waits for the result and then picks the next tool. I took the tools away. In furb the model has to write a Python program for everything, even just to read a file, and furb runs that program. (`read` and `bash` are functions in there. You could still call them tools, but now the model can put them into a loop.)

Say you want to update the dependencies of a project every few weeks. The safe way is to do it one package at a time and run the tests after each, but that's boring. So you ask furb to make a skill for it. Here it runs twice on a small blog:

![furb updates the eight dependencies of a blog with a saved function. Three updates break the tests, and the model changes the code until they pass. Then await upgrade() runs the same function again: five packages updated, with no model.](https://raw.githubusercontent.com/uael/furb/main/docs/window.webp)

*The first run is shown at 4 times its speed.*

The blog had eight old packages. Three of the updates broke the tests (express, js-yaml and marked), and Claude Sonnet had to change the code of the blog. After 70 seconds all eight were updated. Then the other five packages were put back to their old versions and the skill ran again. Nothing broke this time, so it was done after 7 seconds and didn't need a model.

The skill is a Python function. You should get something close to this:

```python
async def upgrade():
    """Update each dependency on its own, and keep it if the tests pass."""
    if await bash("git status --porcelain"):
        raise Refused("Commit your own changes first")
    broken = {}
    old = json.loads(await bash("npm outdated --json", ok=(0, 1)))
    for name in old:
        update = f"npm install --save-exact {name}@latest 2>&1 && npm test 2>&1"
        r = await bash(update, ok=None)
        if r.code != 0:
            await ask(str, f"The update of {name} fails. Change our code until "
                f"it's in and the tests pass. Leave the tests alone and "
                f"commit nothing:\n{r}")
            r = await bash("git checkout -q HEAD -- test && git clean -fdq test"
                f" && {update}", ok=None)
        if r.code == 0:
            await bash(f"git add -A && git commit -qm 'Update {name}'")
        else:
            await bash("git reset -q --hard && git clean -fdq && npm ci")
            broken[name] = r
    print(f"{len(old) - len(broken)} updated, held back: {', '.join(broken) or 'none'}")
    return broken
```

If a command fails, `bash` stops the function, unless you allow the exit code with `ok`. `ask` gives some work to the model and waits until it's done (`str` is the type of the answer). So this function only needs a model if something breaks. Afterwards it puts your tests back and does the update again, because the model might have changed the tests to get them to pass. (They're in `test` here. Change that if yours are somewhere else.)

You can run it in CI too, in the folder of your project:

```sh
set -e  # a refusal fails the job
id=$(furb begin nightly | cut -d ' ' -f 2)
furb run "$id" 'await skill("upgrade"); await upgrade()'
furb end "$id"
```

Or type `/install schedule` in furb and then tell it "Use the upgrade skill every Monday at 9 and tell me what was held back". Some jobs don't need a model at all. There's a function [on the website](https://uael.github.io/furb/) that writes the merged pull requests of a week to a page in Notion, for example (so far it has only been tried with a stand-in for Notion).

I didn't come up with this. There's a [paper](https://arxiv.org/abs/2402.01030) from 2024 in which models write programs instead of calling tools. By now [Pi](https://pi.dev/docs/latest/codemode), Codex and [Claude Code](https://code.claude.com/docs/en/code-mode) have some kind of code mode too, next to their tools. I wanted to see what you get if you leave the tools out and build the whole agent around the programs.

## You can type Python too

The message box also takes Python. Switch it with Ctrl+Y and you can call the function yourself:

```python
await skill("upgrade")
broken = await upgrade()
```

The first line loads the skill. `broken` has the output of the failed update for every package that was held back, and it's still there when the function has ended. You can print it, or the model can use it in its next program, even tomorrow.

I started furb because I wanted to work like this. In May I had a bash script that ran Claude Code in a `while true`, and I had to sit there and press Ctrl-C when I thought that the code was good enough. I wanted to have the agent write such a script for me, with a real condition instead of `true`.

## Skills as functions

Most skills are a page of text. A skill for test-driven development, for example, tells the model to write a failing test, then the code, and to go back if the test is still red. Somebody had a loop with some conditions in mind and wrote it down in English. Now you have to hope that the model still thinks of it after an hour of work on your code.

In furb you can write the loop:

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

Save it as `tdd.py` in the folder of the skill, next to a `SKILL.md` that starts like this:

```yaml
---
name: tdd
description: Use when a feature should be built test first.
metadata:
  furb: tdd.py
---
```

Then the model can call `await tdd("A post marked as a draft is not listed")` like any other function. (On the blog that took Claude Sonnet 27 seconds.) It might forget to, of course. If you don't want to rely on that, call it yourself or in CI:

```sh
furb begin blog
furb run blog 'await skill("tdd")'
furb run blog 'await tdd("A post marked as a draft is not listed")'
```

(`blog` is just a name for the session.) I think a lot of what we write into skills should really be a function, for reviews or releases for example, with a model only where somebody has to think. There's [a guide](https://uael.github.io/furb/functions.html) that builds `upgrade` from the first line. If you already have skills in Markdown, furb can use them as they are.

## What if it crashes in the middle?

A normal agent has it easy here. Its work is a list of messages in a file, so after a crash it loads the file and goes on. But what do you do with a loop in its third round, with some variables and a test suite that's still running?

furb uses the normal CPython, compiled to WebAssembly. A program in WebAssembly has all of its memory in a single block. From time to time furb copies the block to your disk, and it writes down everything that comes in after that. When it starts again after a crash it loads the block and reads the rest, so the loop is still in its third round, waiting in the middle of the same line. Your test suite is a normal process outside of that block. It goes on without furb and writes its output to a file.

If the power goes out during a `git push`, though, furb can't know how far it got. In that case it doesn't push again, it asks the model to have a look.

## Ask for what's missing

If you'd like to have something in furb, ask furb for it:

> Put Snake above my message box, I want to play while you work.

The model wrote the game, and 95 seconds later it was there in the open window. (You can [play it on the website](https://uael.github.io/furb/).) A row with your test results is probably more useful and works the same way. Extensions like this are called kits. There are [some that you can install](https://uael.github.io/furb/kits.html), for MCP servers or a browser for example.

To do this, the model has to know how furb works. In July I still had more than 35,000 tokens of docs and rules for that, and they didn't even agree with the code. Now it gets to read [the engine of furb](https://github.com/uael/furb/blob/main/crates/furb-agent/text/engine.py) itself, a Python file with less than 6,000 tokens.

## Before you install it

furb runs what the model writes as your user, without asking you first. I should probably tell you what happened to me on 29 December. An agent wanted to delete an old copy of a folder. Its program put the path together from two parts, and after the first part there was a newline that the agent hadn't thought of:

```
rm -rf /Users/me
/smooth_was; cp -Rc ...
```

The first line is my home folder. `rm` was busy for more than three minutes, until it ran into a timeout. I still had my code, but most of my configuration was gone.

Now there's another `rm` in front of the real one, which refuses to delete your home folder. By now the commands on a Mac also run in a sandbox. They can only write to your project and to some caches there, but they can still read your files and use the network. On Linux they can do whatever you can do. So please try it in a container first, with a fresh clone of a project, because furb can change and delete everything in that folder:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

And then in there:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
. ~/.profile
furb
```

Type `/demo` if you want to watch it fix a small bug first, you don't need an account for that. Before you connect a Claude subscription, please [read this](https://github.com/uael/furb#claude). furb starts your own `claude` for it, which Anthropic hasn't approved.

It won't make your model any smarter. In [a test with ten feature requests](https://github.com/uael/furb-bench), furb and Codex both solved eight with GPT-6.3 Astra. furb was 43% cheaper there. With Claude Sonnet it solved eight too, for about the same money as Pi, which solved nine. Ten tasks are not a lot, and furb was debugged on the same ten, so please don't read too much into it.

I also didn't type any of this code, models did. On 22 December I had them rewrite furb from zero, so most of what you get is less than two weeks old and you're going to find bugs. If something goes wrong in the first five minutes, please [tell me](https://github.com/uael/furb/issues), I'd like to fix that first.
