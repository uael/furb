# Getting started

By the end of this page furb has fixed a bug in one of your own projects, and you know how to step in while it works, leave, and come back to it. If you don't have furb yet, [install it](../README.md#install) first.

## Open a project

```sh
cd my-project
furb
```

You can watch a session before you sign in: click **Watch furb repair a program, with no account** on the first screen, or type `/demo`. The model's words in it were recorded, but the commands, the change and the test run for real, in a small project of its own.

## Connect a model

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| an OpenRouter account | `/login openrouter` |
| an API key | `/login` and the name of the service, such as `/login groq` |
| Ollama, LM Studio or llama.cpp | nothing, their models are listed |
| a Claude subscription | `/login`, then Enter on `claude`, which installs a separate kit, an add-on for furb. [Read first](../README.md#claude) why Anthropic could restrict your account |

furb also finds a sign-in of Codex and a key such as `OPENROUTER_API_KEY` by itself. Type `/login` again to see whether it worked: it lists your accounts, in the order furb uses them.

Then press F2 or type `/model`. ↑ and ↓ pick a model, ← and → set how much it thinks, and Enter takes it.

## Give it a task

> [!WARNING]
> furb runs any command without asking you first, with all your rights, also outside this folder. Start in a git repository with nothing uncommitted, so `git status` and `git diff` show what changed in it and you can take it back. Git sees nothing outside the repository, and it can't undo a push, a changed database or the loss of a file that it doesn't track. If you want to be asked before commands such as `git push` and `sudo`, add [furb-guard](https://github.com/uael/furb-guard). To keep furb away from the rest of your machine, [run it in a container](#run-it-in-a-container).

For a first task, take a bug or a small change that a test can check, and describe it as you would to a colleague:

> @tests/test_cart.py fails about one run in five. Find out why and fix it.

furb knows the rules in your `AGENTS.md` or `CLAUDE.md` already. `@` adds a file or a folder to your message, and Ctrl+V pastes an image.

The model answers with a Python program. You see it grow, and each statement runs as soon as it's written and shows its result, such as how a file changed or whether the tests passed. When the work is done, the program folds into one row, such as `Changed cart.py +1 −1, ran test_cart.py`, and the answer stands below it. Click the row to see its steps, and a step to see its code and output. A step that changed a file shows the diff. The changed files are also listed in the sidebar, and a click opens one in your usual program.

If the agent starts other agents, they appear in the sidebar too. Click one to see its work or to talk to it.

## Step in

You don't have to wait until it's done. Write another message and press Enter. The agent reads it right away, while its commands keep running. To stop one command, click `■ stop` beside it, then click again to confirm. Esc twice stops everything. Files that it already changed stay changed. To restore them from inside furb, install [Rewind](https://github.com/uael/furb-rewind) with `/store`.

## Leave and come back

Close the window with Ctrl+C twice. If something is still running, furb asks what should happen to it: keep working without a window (and keep using tokens), pause, or end. Its history stays in each case. Type `furb` in the same folder, tomorrow or in a month, and it opens the last session there, with everything that happened in between.

Ctrl+N starts a new session beside this one, and `/sessions` lists them all.

## Extend furb

Tell furb what you want it to do, for example:

> Put the state of CI in the top row of my window.

The model writes an extension for it, which takes a few minutes. When it's done, it appears in the window you have open. furb calls its extensions [kits](../kits/README.md), and each one is a folder with a little Python in `~/.furb/home/kits`. `/store` lists kits that already exist, such as a browser, voice or git, and Enter installs one.

## Run it in a container

A container keeps furb away from the rest of your machine. It sees one folder, so take a fresh clone of your project. With Docker, run this in the clone:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

Then in the container, whose prompt may say `I have no name!`, which does no harm:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
. ~/.profile
furb
```

No browser opens from in there. `/login codex` and `/login openrouter` show a link instead. Open it on your machine and allow furb. Your browser then ends on a page that it can't load: copy the whole address from the address bar and paste it below the link in furb. An API key needs no browser. To look around first, `/demo` needs no account at all.

furb runs there as your own user, so the files that it writes in the clone belong to you. That user has no home folder in the image, which is why the command sets `HOME`.

furb can change everything in the clone and use the network, but it can't read your other files, your SSH keys or the sign-ins of your other tools. This image has git and Python. If your project needs more, use an image that you already build it in, as long as it has `curl`.

Your sign-in and your sessions stay in the container. `docker start -ai furb-try` takes you back into it, and `docker rm -f furb-try` deletes it with everything except the clone.

## More to try

- `/help` finds every key and command, `/config` every setting, and `/history` everything you've ever sent.
- `$` adds a skill to your message, which is a set of instructions for one kind of task. furb finds those in your home folder and in your project, also in `.claude/skills`.
- Ctrl+Y switches the input to Python. Your line runs where the agent's programs run and can use their variables. Try `print(await bash("ls"))`.
- `/pause`, `/resume` and `/stop` act on the agent, or on one thing that's running when you add its name. Type `/stop bash`, and furb offers the commands that are running.

If something doesn't work, `/doctor` checks your setup and helps you fix it. If furb doesn't even start, run `furb repair` in your shell.

When you miss something in furb, look through [the kits](kits.md) next: somebody may have made it already.
