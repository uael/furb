# Getting started

This page goes from a fresh install to a first bug fixed. You need furb [installed](../README.md#install) and a project that has a bug.

Start furb in the folder of the project:

```sh
cd my-project
furb
```

If you just want to see what it does, type `/demo`. It fixes a small bug in a project of its own, and you don't need an account for it. To get back, pick `main` below the name of your folder in `/sessions`.

## Connect a model

furb needs a model from somewhere. Type the command for the account you have:

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| OpenRouter | `/login openrouter` |
| an API key | `/login anthropic`, `/login groq` and so on. If yours isn't in the list that `/login` shows, pick `another` there and type its name |
| Ollama, LM Studio, llama.cpp | nothing. Start it with a model in it, for instance by `ollama pull qwen3:8b`, and F2 lists that. Those on [your other computers](release.md#your-other-computers) are in the same list |
| a Claude subscription | `/login claude`, but [read this first](../README.md#claude) |

If you're already signed in to Codex, or have `OPENROUTER_API_KEY` set, you can skip this, furb will use that. Type `/login` to see what it found. `/onboard` takes you through all of the setup step by step if you prefer that.

Press F2 to pick another model. Claude Sonnet is a good one to start with. In the [benchmark](../README.md#benchmark) it solved as many tasks as the more expensive models and cost about half as much.

## Fix the bug

> [!WARNING]
> furb doesn't ask before it runs something, and it can do whatever you can do. Commit first. `/install guard` makes it ask before things like `git push` or `sudo`.

Then describe the bug and press enter:

> @tests/test_cart.py fails since I added the discount. Find out why and fix it.

Use `@` to add a file and Ctrl+V to paste an image. If you have an `AGENTS.md` or a `CLAUDE.md`, furb reads it by itself. What only one model should know goes into a file with its name, such as `AGENTS.opus.md` or `AGENTS.gpt.md`.

furb now writes a Python program and runs it while it's writing. You can watch it do that. When the program is done it folds into one row, and you get an answer below it. This is how `/demo` ends:

```
The test expects 45 and gets 49.9: the 10 percent was taken off as 10
cents. I'll change that line and run the test again.

▸ Changed cart.py +1 −1, ran test_cart.py
  2     """What a cart costs, after a discount in percent."""
  3     whole = sum(prices)
  4 −   return round(whole - percent / 100, 2)
  4 +   return round(whole * (1 - percent / 100), 2)

Fixed: the discount is now a percentage of the price, and the test
passes. Click a step above to see what it did.
```

You can write to it while it's working: type and press enter. It gets your message right away, and the commands that are running go on.

To stop everything, press Esc twice. To stop a single command, click `■ stop` next to it. Files that were already changed stay changed. Use git to get them back, or install the rewind kit with `/install rewind`.

## Leave and come back

Ctrl+C twice closes the window. If something's still running, furb asks whether it should go on, pause or end. `furb` in the same folder brings you back, and `/sessions` has all the others.

## Make it yours

> Put the state of CI in the top row of my window.

It takes a few minutes and you get a kit: a folder with some Python in `~/.furb/home/kits`. `/kits` has the ones other people made. [More about kits](kits.md)

If there's something you do every week, you can [turn it into a function](functions.md).

Ctrl+Y turns the input into a Python prompt in the same session, and back. Try `print(await bash("ls"))`.

## Run it in a container

There furb only sees the folder you start it in. Take a fresh clone, it can still change everything in it:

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

There's no browser in there, so `/login codex` gives you a code to type in on your own machine. If your ChatGPT account doesn't allow that, take the longer link below it. Your browser ends up on a page that won't load, and you paste the address of that page into furb.

The image only has git and Python. If your project needs more, use the one you already build it in, furb needs nothing but `curl`. `docker start -ai furb-try` gets you back in, `docker rm -f furb-try` deletes the container with your sign-in and your sessions.

## Check the install script

The install command fetches `install.sh` of the latest release and runs it. These two lines run the same script, but only if GitHub built it. You need the [GitHub CLI](https://cli.github.com), signed in:

```sh
curl -fsSLO https://github.com/uael/furb/releases/latest/download/install.sh
gh attestation verify install.sh -R uael/furb && sh install.sh
```

## If something's wrong

`/doctor`, or `furb repair` in your shell if furb doesn't even start. `/help` has every key and command.
