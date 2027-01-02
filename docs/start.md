# Getting started

This page assumes that furb is [installed](../README.md#install). You don't need an account for the first part, and you can wait with a project of your own until you get to [your own bug](#now-a-bug-of-your-own). If you'd rather do all of it in a container, [begin there](#run-it-in-a-container).

## Watch it fix a bug

Start furb in any folder:

```sh
furb
```

Then type:

```
/demo
```

It opens a small project with a bug in it and asks furb to fix that bug while you watch. You don't need an account because what the model says was recorded beforehand, but the commands, the files and the tests are real. This is how it ends:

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

The row with the `▸` was a Python program, which furb ran while it was still writing it and then folded into this one row. If you click the row, you see every command in it with its output. Under the row are the lines that changed, followed by the answer.

The demo is a session of its own, which is what furb calls a conversation. To get back to yours, open `/sessions` and pick `main` below the name of your folder.

## Connect a model

For your own code furb needs a model. Type the command for the account you have:

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| OpenRouter | `/login openrouter` |
| an API key | `/login anthropic`, `/login groq` and so on. If yours isn't in the list that `/login` shows, pick `another` there and type its name. So far these are less tested than the two above, so please [say so](https://github.com/uael/furb/issues) if one fails |
| Ollama, LM Studio, llama.cpp | nothing. While it runs, its models are in the list that F2 opens. If it has none yet, get one, for instance with `ollama pull qwen3:8b`. Those on [your other computers](computers.md) are in the same list |
| a Claude subscription | `/login claude`, but Anthropic hasn't approved furb and could restrict your account, so [read this first](../README.md#claude) |

If you're already signed in to Codex, or have `OPENROUTER_API_KEY` set, you can skip this, because furb will use that. Type `/login` to see what it found. If you'd rather go through the whole setup step by step, type `/onboard`.

Press F2 to pick another model. Claude Sonnet is a good one to start with: in the [benchmark](../README.md#benchmark) it solved 41 of 52 tries, for about $0.46 each at list prices.

## Now a bug of your own

Go to a project that has one, and start furb there:

```sh
cd my-project
furb
```

> [!WARNING]
> furb doesn't ask before it runs something, so commit first. On Linux it can change every file that you can. On a Mac it can only write to your project and a few caches, but it can read everything and use the network. With `/install guard` it asks before things like `git push` or `sudo`, and with `/rewind` you can take files and conversation back to an earlier message.

Describe the bug as you'd describe it to a colleague, and press enter:

> @tests/test_cart.py fails since I added the discount. Find out why and fix it.

Use `@` to add a file and Ctrl+V to paste an image. If you have an `AGENTS.md` or a `CLAUDE.md`, furb reads it by itself.

You can write to it while it's working. It gets your message as soon as you press enter, and the commands that are running go on meanwhile.

To stop everything, press Esc twice. To stop a single command, click `■ stop` next to it twice. Files that were already changed stay changed, but you can get them back with git or with `/rewind`.

## Leave and come back

Ctrl+C twice closes the window. If something's still running, furb asks whether it should go on, pause or end. As long as the computer is awake, it can go on without the window and the terminal. When you type `furb` in the same folder you're back in the session, and `/sessions` has all the others.

To open your sessions on your phone or on another computer, type `/fleet`. [This page](computers.md) says what you need for it.

## Change furb itself

When something is missing, ask for it:

> Put the state of CI in the top row of my window.

After a few minutes you get a kit, which is what furb calls an extension: a folder with some Python in `~/.furb/home/kits`. The ones that other people made are in `/kits`. [More about kits](kits.md)

If there's something you do every week, you can [turn it into a function](functions.md). You'll meet three words there: a function does a job, a skill tells the agent when to use it, and a kit changes furb itself. When furb keeps calling a function that it wrote for its own work, it can save it for your next sessions, which you can undo with a click.

## If something's wrong

Type `/doctor`, or if furb doesn't even start, run `furb repair` in your shell. It says what's wrong and fixes what it can. To get the newest furb and its kits, run `furb update` there. Every key and command is in `/help`.

## Run it in a container

In a container furb only sees the folder you start it in, but since it can still change everything in there, take a fresh clone:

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

There's no browser in there, so `/login codex` gives you a code to type in on your own machine. If your ChatGPT account doesn't allow that, take the longer link that furb shows below the code. Your browser will end up on a page that doesn't load. Copy the address of that page and paste it into furb.

The image has git, `curl` and Python. If your project needs more, use the image you already build it in, since furb needs nothing but `curl`. `docker start -ai furb-try` gets you back in. When you're done with it, `docker rm -f furb-try` deletes the container along with your sign-in and your sessions.

## Check the install script

The install command fetches `install.sh` of the latest release and runs it. These two lines run the same script, but only if GitHub confirms that it was built there from this repository. You need the [GitHub CLI](https://cli.github.com), signed in:

```sh
curl -fsSLO https://github.com/uael/furb/releases/latest/download/install.sh
gh attestation verify install.sh -R uael/furb && sh install.sh
```
