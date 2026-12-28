# Getting started

This page takes you through a first session with furb: connect a model, give it a real task, step in while it works, leave and come back. [Install furb](../README.md#install) first.

## Open a project

```sh
cd my-project
furb
```

You can watch a session before you sign in. Click **Watch furb fix a program, no account needed**, or type `/demo`. The model's words in it were recorded, but the commands, the change and the test run for real, in a small project of its own.

## Connect a model

| You have | Type |
|---|---|
| a ChatGPT plan | `/login codex` |
| an OpenRouter account | `/login openrouter` |
| an API key | `/login` and the name of the service, such as `/login anthropic` or `/login groq` |
| Ollama, LM Studio or llama.cpp | nothing, their models are listed |
| a Claude subscription | `/login claude`, which first offers a separate kit, an add-on for furb. [Read first](../README.md#claude) why Anthropic could restrict your account |

furb also finds a sign-in of Codex and a key such as `OPENROUTER_API_KEY` by itself. `/login` lists your accounts in the order it uses them.

Then press F2 or type `/model`. ↑ and ↓ pick a model, ← and → set how much it thinks, and Enter takes it.

`/onboard` leads you through both, then through the side of the sidebar, the kits, and what other agents left in this project. Esc leaves it, and `/onboard` goes on where you stopped.

## Give it a task

> [!WARNING]
> furb runs any command without asking you first, with all your rights, also outside this folder. Start in a git repository with nothing uncommitted, so `git status` and `git diff` show what changed in it and you can take it back. Git sees nothing outside the repository, and it can't undo a push, a changed database or the loss of a file that it doesn't track.

For a first task, take a bug or a small change that a test can check, and describe it as you would to a colleague:

> @tests/test_cart.py fails about one run in five. Find out why and fix it.

furb knows the rules in your `AGENTS.md` or `CLAUDE.md` already. `@` adds a file or a folder to your message, and Ctrl+V pastes an image.

The model answers with a Python program. You see it grow, and each line runs as soon as it's written and shows its result, such as how a file changed or whether the tests passed. When the work is done, the program folds into one row, such as `Changed cart.py +1 −1, ran test_cart.py`, and the answer stands below it. Click the row to see its steps, and a step to see its code and output. A step that changed a file shows the diff. The changed files are also listed on the right, and a click opens one in your usual program.

If the agent starts other agents, they appear on the right too. Click one to see its work or to talk to it.

## Step in

You don't have to wait until it's done. Write another message and press Enter. The agent reads it right away, while its commands keep running. To stop one command, click `■ stop` beside it, then click again to confirm. Esc twice stops everything. Files that it already changed stay changed. To restore them from inside furb, install [Rewind](https://github.com/uael/furb-rewind) with `/store`.

## Leave and come back

Close the window with Ctrl+C twice. If something is still running, furb asks what should happen to it: keep working without a window (and keep using tokens), pause, or end. Its history stays in each case. Type `furb` in the same folder, tomorrow or in a month, and it opens the last session there, with everything that happened in between.

Ctrl+N starts a new session beside this one, and `/sessions` lists them all.

## Add what you miss

Tell furb what you miss, for example:

> Put the state of CI in the top row of my window.

The model writes a [kit](../kits/README.md) for it, a folder with a little Python in `~/.furb/home/kits`, and the window you have open shows it within seconds. `/store` lists kits that already exist, such as a browser, voice or git, and Enter installs one.

## More to try

- `/help` finds every key and command, `/config` every setting, and `/history` everything you've ever sent.
- `$` adds a skill to your message, which is a set of instructions for one kind of task. furb finds those in your home folder and in your project, also in `.claude/skills`.
- Ctrl+Y switches the input to Python. Your line runs where the agent's programs run and can use their variables. Try `print(await bash("ls"))`.
- `/pause`, `/resume` and `/stop` act on the agent, or on one thing that's running when you add its name. Type `/stop bash`, and furb offers the commands that are running.

If something doesn't work, `/doctor` says what's missing and how to fix it. If furb doesn't even start, run `furb repair` in your shell.
