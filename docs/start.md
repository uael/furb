# Getting started

This page assumes that you've [installed furb](../README.md#install) and know of a small bug in one of your projects, ideally one that a test can show.

## Open a project

```sh
cd my-project
furb
```

If you'd rather watch first, type `/demo`. It needs no account.

## Connect a model

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| an OpenRouter account | `/login openrouter` |
| an API key | `/login` and the name of the service, such as `/login anthropic` or `/login groq`. furb then asks for the key. If yours isn't known, type `/login` and choose `another` |
| Ollama, LM Studio or llama.cpp | nothing, their models are listed |
| a Claude subscription | `/login claude`, which first offers you an extension for it. [Read first](../README.md#claude) why Anthropic could restrict your account |

furb also finds a sign-in of Codex and a key such as `OPENROUTER_API_KEY` by itself. To see whether it worked, type `/login` again. It lists your accounts in the order furb uses them.

Then press F2 or type `/model` to choose a model. With a ChatGPT plan or a local model one is marked `current` already, and you can stay with it for now. With a key for several models you have to pick one yourself. If Claude Sonnet is among them, begin with that: it was the cheapest of the three models in the [benchmark](../README.md#benchmark) and solved as many tasks. Use ↑ and ↓ to get to another one, ← and → to set how much it should think, and Enter to take it.

If you want to be asked instead, type `/onboard`. It goes through both steps with you, lets you choose where the sidebar should be, shows you the extensions and offers to bring in what you did in this project with other agents such as Claude Code. Esc leaves it, and the next `/onboard` goes on where you stopped.

## Give it a task

> [!WARNING]
> furb runs any command without asking you first, with all your rights, also outside this folder. Commit your work before you start, so that `git diff` shows what furb changed and you can take it back. If you want to be asked before commands such as `git push` and `sudo`, type `/install guard`. To keep furb away from the rest of your machine, [run it in a container](#run-it-in-a-container).

Now describe your bug, for example like this:

> @tests/test_cart.py fails about one run in five. Find out why and fix it.

With `@` you add a file or a folder to the message, and with Ctrl+V an image. You don't have to repeat the rules in your `AGENTS.md` or `CLAUDE.md`, because furb knows them already.

The model answers with a Python program, and you can watch it grow. furb runs each statement as soon as it's written, so a test can already be running while the model is still writing. At the end the program folds into one row with the answer below it. The `/demo` ends like this:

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

Click the row to see the steps, and a step to see its code and output. The files that changed are also listed in the sidebar, where a click opens one in your usual program.

If the agent starts other agents, they appear in the sidebar too. Click one to see its work or to talk to it.

## Step in

You don't have to wait until it's done. Write another message and press Enter, and the agent reads it right away while its commands keep running. To stop a command, click `■ stop` beside it and click again to confirm. Esc twice stops everything.

The files that it already changed stay changed. If you want to restore them from inside furb, install [Rewind](https://github.com/uael/furb-rewind) with `/kits`.

## Leave and come back

Close the window with Ctrl+C twice. If something is still running, furb asks you whether to pause it, to end it or to let it work without a window, which keeps using tokens. You don't lose the history. When you type `furb` in the same folder again, even in a month, it opens the last session with everything that happened in between.

Ctrl+N starts a new session beside this one, and `/sessions` lists them all.

## Extend furb

When you miss something, tell furb to add it:

> Put the state of CI in the top row of my window.

The model needs a few minutes to write an extension for that, which then appears in the window you have open. In furb these extensions are called [kits](../kits/README.md). Yours are folders with a little Python in `~/.furb/home/kits`. Below them `/kits` also lists the kits that others made, such as a browser, voice or git, and Enter installs one.

## Run it in a container

In a container furb only sees one folder, and none of your other files or keys. It can still change everything in that folder and use the network, so take a fresh clone of your project. With Docker, run this in the clone:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

The prompt in there may say `I have no name!`, which does no harm. Install furb and start it:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
. ~/.profile
furb
```

No browser opens from in there, so you have to sign in with the one on your machine. `/login codex` shows an address and a short code to enter on its page. `/login openrouter` shows an address whose page gives you a code to paste into furb. If your ChatGPT account doesn't allow the short code, open the longer link below it and allow furb. Your browser then ends on a page that it can't load. Copy the whole address from the address bar and paste it into furb. An API key needs no browser.

This image has git and Python. If your project needs more, use the image that you already build it in, as long as it has `curl`.

Your sign-in and your sessions stay in the container. Use `docker start -ai furb-try` to get back into it, or `docker rm -f furb-try` to delete it with everything except the clone.

## Check the install script

If you don't want to run a script straight from the web, download it and let GitHub tell you whether it was built from this repository. You need the [GitHub CLI](https://cli.github.com) for that, and you have to be signed in there:

```sh
curl -fsSLO https://github.com/uael/furb/releases/latest/download/install.sh
gh attestation verify install.sh -R uael/furb && sh install.sh
```

If GitHub doesn't know the file, you see `HTTP 404: Not Found` and the script isn't run. Otherwise it installs furb, and checks the SHA-256 of everything that it downloads.

## More to try

- `/help` finds every key and command, `/config` every setting, and `/history` everything you've ever sent.
- `$` adds a skill to your message, which is a set of instructions for one kind of task. furb finds those in your home folder and in your project, also in `.claude/skills`.
- Ctrl+Y switches the input to Python. Your line runs where the agent's programs run and can use their variables. Try `print(await bash("ls"))`.
- `/pause`, `/resume` and `/stop` act on the agent, or on one thing that's running when you add its name. Type `/stop bash`, and furb offers the commands that are running.

If something doesn't work, `/doctor` checks your setup and helps you fix it. If furb doesn't even start, run `furb repair` in your shell.

The next page is [Kits](kits.md), for example if you want to look through all the changes in your repository or give your agent a browser.
