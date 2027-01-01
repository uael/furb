# furb, a coding agent without tools

*Abel Lucas, 2 January 2027*

In May I had a bash script that ran Claude Code in a `while true`. I sat next to it and pressed Ctrl-C when the code looked good enough to me.

I wanted the agent to write scripts like that for me, and to come up with something better than `true`. So in June I started working on my own agent. It's called [furb](https://github.com/uael/furb), it's open source and you can install it from today. It works with a ChatGPT or Claude subscription, or with an API key.

Other agents give the model a list of tools, one for reading files, one for editing, one for bash and a few more. In furb there's no list. The model can only write Python, and furb runs that. To read a file it has to write something like `print(await read("app.js"))`, which is a bit silly for a single file. But it can also write this:

```python
while (r := await bash("npm test", ok=None)).code:
    await ask(str, f"Fix this:\n{r}")
```

That's my script from May, except that it stops when the tests pass. `ask` gives the model some work in your project and waits until it's done. You can type this yourself too, if you press Ctrl+Y in the message box.

There was [a paper](https://arxiv.org/abs/2402.01030) about this in 2024, and [Pi](https://pi.dev/docs/latest/codemode), Codex and [Claude Code](https://code.claude.com/docs/en/code-mode) have a code mode by now, next to their tools. In furb there's nothing next to it, and what one program defines is still there for the next one. (Pi is also part of why I started. When I saw how Mario Zechner had done it, I thought that I could try to make my own.)

## Eight old packages

To have something longer to show, I took a small blog with eight outdated npm packages. I wanted them updated one at a time, with the tests after each one.

The first version of the function didn't use a model. It ran `npm outdated`, and for each package it installed the new version, ran the tests and then either committed the update or threw it away. After about 20 seconds five packages were done. express, js-yaml and marked weren't, because they broke the tests. For js-yaml I got this:

```
TypeError: yaml.safeLoad is not a function
```

js-yaml has removed `safeLoad`, it's just `load` now. You rename it, run the tests again and they still fail, because a date in a post is now a string. I don't know how you would put that into a script, so for this part I want a model:

```python
if r.code != 0:
    await ask(str, f"The update of {name} fails. Change our code until "
        f"it's in and the tests pass. Leave the tests alone and "
        f"commit nothing:\n{r}")
    r = await bash("git reset -q && git checkout -q -- test && "
        f"git clean -fdq test && {update}", ok=None)
```

`r` is the output of the failed update. The model gets that and changes the code of the blog. When it says that it's done, the function puts the old tests back and tries the update once more, because a model that wants green tests sometimes changes the tests.

There's so much git in that line because of something that we only noticed yesterday. `git checkout` brings back a test that the model has changed, but a new test file that it wrote just stays there.

With these lines all eight packages went through in 70 seconds:

![furb updates the eight dependencies of a blog with a saved function. Three updates break the tests, and the model changes the code until they pass. Then await upgrade() runs the same function again: five packages updated, with no model.](https://raw.githubusercontent.com/uael/furb/main/docs/window.webp)

*The first run is shown at 4 times its speed.*

Before the second run in the video five of the packages were put back to their old versions. Nothing broke this time, so it took 7 seconds and didn't ask a model at all.

Normally this would be a skill in Markdown. Update one package, run the tests, if they're red fix the code but not the tests, if that doesn't work go back, next package. Most skills are a list like that, and you never really know if the model still follows it at the sixth package. In furb a skill can be a function, so the order is just Python and the model only gets the part that needs a model. (The ones in Markdown still work.)

You don't have to write the 22 lines of this one yourself. If you ask furb to make a skill, this is the kind of thing you get. I have [a guide](https://uael.github.io/furb/functions.html) that builds it from the start and then runs it in CI.

You can also ask furb to change its own window. I asked for Snake above the message box because I wanted to play while it works, and 95 seconds later I could. (You can play it [on the website](https://uael.github.io/furb/) too.)

## After a crash

When furb crashes there might be a loop in its third round, with variables and all, and you don't want to lose that. So furb runs the programs in CPython compiled to WebAssembly, where the whole memory is one big array. It writes a copy of that to the disk from time to time, plus a log of everything that comes in. When you start it again, it loads the copy and goes through the log, and then the loop is back in its third round. The tests that it was waiting for run in a process of their own and don't notice any of this.

## My home folder

furb runs what the model writes as your user, and it doesn't ask you first.

On 29 December an agent tried to delete an old copy of a folder. It had put the path together from two parts and the first one ended in a newline, so this ran:

```
rm -rf /Users/me
/smooth_was; cp -Rc ...
```

Yes, that first line is my home folder. `rm` had more than three minutes before a timeout stopped it. I noticed because furb's login files were gone. I still had my code, but most of my configuration was deleted.

furb now refuses to delete your home folder, and on a Mac commands run in a sandbox where they can only write to the project and to some caches. They can still read everything and use the network. There's no sandbox on Linux. Please try it in a container first, with a fresh clone of something:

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

With `/demo` you can watch it fix a small bug, that works without an account. If you have a Claude subscription, [read this](https://github.com/uael/furb#claude) before you connect it, because Anthropic hasn't approved it.

I've always loved writing code, Rust most of all, and I didn't type any of furb. Models did. They also rewrote all of it on 22 December, so there are going to be bugs, and you can report them [here](https://github.com/uael/furb/issues).
