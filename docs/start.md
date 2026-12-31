# Getting started

You need furb [installed](../README.md#install) and a project with a bug in it.

```sh
cd my-project
furb
```

`/demo` shows you a session without an account, and `/onboard` walks you through the setup if you'd rather have that.

## Connect a model

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| OpenRouter | `/login openrouter` |
| an API key | `/login anthropic`, `/login groq` and so on. If yours isn't in the list that `/login` shows, pick `another` there and type its name |
| Ollama, LM Studio, llama.cpp | nothing, F2 lists their models |
| a Claude subscription | `/login claude`, but [read this first](../README.md#claude) |

If you already use Codex or have `OPENROUTER_API_KEY` set, furb finds that by itself. `/login` shows what it's using.

F2 changes the model. If your key can use several, start with Claude Sonnet, it was the cheapest one in the [benchmark](../README.md#benchmark).

## Fix the bug

> [!WARNING]
> furb doesn't ask before it runs something, and it can do whatever you can do. Commit first. `/install guard` makes it ask before things like `git push` or `sudo`.

Tell it what's wrong:

> @tests/test_cart.py fails about one run in five. Find out why and fix it.

`@` adds a file and Ctrl+V an image. Your `AGENTS.md` or `CLAUDE.md` is read anyway.

You'll see a Python program being written, with parts of it already running. Once it's through it folds into one row. This is the end of `/demo`:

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

You don't have to wait for the end. Type something and the agent gets it right away, its commands keep running. Esc twice stops everything, `■ stop` just the command next to it. That doesn't bring your files back, use git or `/install rewind` for that.

## Leave and come back

Ctrl+C twice closes the window. If something's still running you can let it. `furb` in the same folder brings you back, and `/sessions` has all the others.

## Make it yours

> Put the state of CI in the top row of my window.

It takes a few minutes and you get a kit: a folder with some Python in `~/.furb/home/kits`. `/kits` has the ones other people made. [More about kits](kits.md)

If there's something you do every week, you can [turn it into a function](functions.md).

Ctrl+Y turns the input into a Python prompt in the same session. Try `print(await bash("ls"))`.

## Run it in a container

There furb only sees the folder you start it in. Take a fresh clone, it can still change everything in it:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

And then in there:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
. ~/.profile
furb
```

There's no browser in there, so `/login codex` gives you a code to type in on your own machine. If your ChatGPT account doesn't allow that, take the longer link below it. Your browser ends up on a page that won't load, and you paste the address of that page into furb.

The image only has git and Python. If your project needs more, use the one you already build it in, furb needs nothing but `curl`. `docker start -ai furb-try` gets you back in, `docker rm -f furb-try` deletes the container with your sign-in and your sessions.

## Check the install script

With the [GitHub CLI](https://cli.github.com), signed in:

```sh
curl -fsSLO https://github.com/uael/furb/releases/latest/download/install.sh
gh attestation verify install.sh -R uael/furb && sh install.sh
```

## If something's wrong

`/doctor`, or `furb repair` in your shell if furb doesn't even start. `/help` has every key and command.
