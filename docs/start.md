# Getting started

All you need for this page is a project with something in it that needs fixing. If you don't want to let a new tool loose on your own machine yet, you can do the same [in a container](#run-it-in-a-container). And if you only want to see what it's like, install it and [watch the demo](#watch-the-demo) first.

## Install it

On Linux, in WSL 2 and on Macs with Apple silicon:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

It goes into your home folder, so you don't need root. If your shell doesn't find `furb` afterwards, open a new terminal. And if you'd rather check the script before you run it, [that's possible too](#check-the-install-script).

## Open your project

> [!WARNING]
> Commit before you start. furb doesn't ask before it edits a file or runs a command, and on Linux it can change everything that you can. On a Mac it can only write to the project, the temporary folders and a few caches, but it can read your other files and use the network.

```sh
cd my-project
furb
```

The message box at the bottom is where you type, both what you want done and the commands that start with a `/`. Above it furb suggests a few things to begin with, but before it can do any of them it needs a model.

## Connect a model

Type the command for whatever you have already:

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| a Claude subscription | `/login claude`, but read [what that could mean for your account](../README.md#claude) first |
| OpenRouter | `/login openrouter` |
| an API key | `/login anthropic`, `/login groq` and so on |
| Ollama, LM Studio, llama.cpp | nothing, as long as it's running |

If you've signed in to Codex on this machine before, or if `OPENROUTER_API_KEY` is set, furb has found that by itself and you can skip this step. To see what it found, type `/login` without a name. That's also where you look if your provider isn't in the table: pick `another` in the list and type its name. Most API keys haven't been tested as much as ChatGPT and OpenRouter, so please [open an issue](https://github.com/uael/furb/issues) if yours doesn't work.

The line under the message box shows which model you're about to ask, and F2 lets you choose another one. If your account gives you a choice, start with Claude Sonnet, which solved 41 of 52 tries in the [benchmark](../README.md#benchmark), for about $0.46 each at list prices. Local models are in the same list, even those on [your other computers](computers.md), and if you have Ollama but no model yet, `ollama pull qwen3:8b` gets you one to try.

## Fix your first bug

Describe the bug as you'd describe it to a colleague, and press enter:

> @tests/test_cart.py fails since I added the discount. Find out why and fix it.

With `@` you add a file to your message, and with Ctrl+V a screenshot. You don't need to add your `AGENTS.md` or `CLAUDE.md`, because furb reads those by itself.

To fix it, the model writes small Python programs that run your tests, search your files and change them. You see a row for each of these programs, with the lines that it changed below. Click a row if you want to know which commands it ran and what they printed. If you notice that it's on the wrong track, write to it. It gets your message right away, and you don't have to stop it for that. When a fix doesn't work, the model sees that in the output of the tests and tries something else. Nothing limits the number of tries here, so look in on it from time to time.

If you do want to stop it, press Esc twice, and everything that's running ends. For a single command, click the `■ stop` next to it twice. Stopping doesn't undo anything, so files that were changed by then stay changed until you take them back with git or with `/rewind`, which returns both your files and the conversation to an earlier message.

You can also have furb ask you before commands such as `git push` or `sudo`, by typing `/install guard`. It still won't ask about ordinary edits in your project.

## Leave and come back

You don't have to sit and wait. Press Ctrl+C twice to close the window, and if something's still running, furb asks whether it should go on, pause or end. It can go on without the window and even without the terminal, as long as the computer is awake. When you type `furb` in the same folder later, you're back in the same session. `/sessions` has all the others, and with `/fleet` you can [open them on your phone](computers.md).

## Change what you don't like

By now there's probably something that you'd want to be different, so ask for it:

> Put the state of CI in the top row of my window.

It takes a few minutes until furb has built that and tried it out. What you get is called a kit, which is a folder with some Python in `~/.furb/home/kits`. Before you ask for something bigger, look at [the kits that already exist](kits.md).

For a job that you do again and again, like updating your dependencies, you don't need a kit. Have furb [write a function](functions.md) for it, so that it goes the same way each time.

## If something's wrong

Most problems at the beginning are one of these:

| What you see | What to do |
|---|---|
| `furb: command not found` | open a new terminal, or run `export PATH="$HOME/.local/bin:$PATH"` in this one |
| `no model yet` below the message box | type `/login` and connect an account |
| your plan is at its limit | press F2 and take a model from another account |
| a command can't write outside of your project, on a Mac | add that folder to "Where agents may write" in `/config` |
| furb changed something that it shouldn't have | `/rewind` takes your files and the conversation back |

For everything else type `/doctor`, which looks for what's wrong and fixes what it can. If furb doesn't even start, `furb repair` does that from your shell, and `furb update` gets you the newest version, in which it may be fixed already. Every key and command is listed in `/help`.

## Watch the demo

The demo brings a small project of its own, so you can start furb in any folder and type `/demo`. You don't need an account either, because the model's answers were recorded beforehand. Everything else is real, the commands as well as the files and the tests, and it ends like this:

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

If you click the row with the `▸`, you see the program behind it, with every command and its output.

The demo runs in a session of its own. To get back to where you were, open `/sessions` and pick `main` below the name of your folder.

## Run it in a container

In a container furb sees a single folder of your disk. It can still change everything in there, so give it a fresh clone:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

That puts you in a shell inside the container, where you install furb and start it:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
. ~/.profile
furb
```

Since there's no browser in the container, `/login codex` shows you a code to type in on your own machine. Some ChatGPT accounts don't allow that, and for those there's a longer link below the code. Open it and sign in, and your browser ends up on a page that doesn't load. That's expected: copy the address of that page and paste it into furb.

Your sign-in and your sessions stay in the container when you leave it, and `docker start -ai furb-try` brings you back to them, until you delete all of it with `docker rm -f furb-try`. The image in the command above has git, `curl` and Python. If your project needs more than that, use the image that you already build it in, because furb itself only needs `curl`.

## Check the install script

The install command downloads `install.sh` from the latest release and runs it. If you want to be sure that GitHub built this script from the repository of furb, use these two lines, which only run it once GitHub has confirmed that. You need the [GitHub CLI](https://cli.github.com) for it, signed in:

```sh
curl -fsSLO https://github.com/uael/furb/releases/latest/download/install.sh
gh attestation verify install.sh -R uael/furb && sh install.sh
```
