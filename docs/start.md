# Getting started

Install furb and watch it take a cart bug from a failing test to a fix, without an account. Then give it a bug in your own project and make the failing test a rule the code checks. furb is an open-source coding agent; use [a container](#run-it-in-a-container) if you want to limit which folder it can reach.

## Install it

On Linux, WSL 2 or a Mac with Apple silicon:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

The installer doesn't need root because it writes to your home folder. If you'd rather verify the download before running it, [check the install script](#check-the-install-script).

## Open your project

> [!WARNING]
> Commit your work before starting furb: it edits files and runs commands without asking. On Linux it can change anything you can. On a Mac it can write to the project, temporary folders and a few caches, but it can read other files and use the network. The write limit is off if you start furb in your home folder.

```sh
cd my-project
furb
```

Use the box at the bottom for prompts and commands that start with `/`. You can [try `/demo`](#watch-the-demo) without connecting a model.

## Watch the demo

Type `/demo` in furb from any folder. The model's replies are recorded; the commands, edits and tests run on the demo's own cart.

> A cart of 20 and 30 with a discount of 10 percent costs 49.90. Find out why, and repair it.

The agent runs `python3 -B test_cart.py`, reads `cart.py`, then changes one line and runs the same test again:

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

Click the `▸` row to see the program, its commands and their output. To leave the demo, open `/sessions` and pick `main` under your folder.

## Connect a model

| You have | Type in furb |
|---|---|
| A ChatGPT plan | `/login codex` |
| A Claude subscription | `/login claude`, after you've read the account warning below |
| OpenRouter | `/login openrouter` |
| An API key | `/login anthropic`, `/login groq`, or `/login` to find your provider |
| Ollama, LM Studio or llama.cpp | Nothing, as long as it’s running |

Type `/login` on its own to see whether furb found an existing Codex sign-in on this machine or picked up `OPENROUTER_API_KEY` from your environment. If your provider isn't listed, pick `another` and type its name. Most API-key providers have had less testing than ChatGPT and OpenRouter, so [report a problem](https://github.com/uael/furb/issues) if yours doesn't work.

Look below the message box to see which model you're using, or press F2 to pick another. Claude Sonnet is a place to start if it's available, since it solved 41 of 52 tries in the [benchmark](../README.md#benchmark) at about $0.46 per try at list prices. F2 also lists local models, including ones on [your other computers](computers.md). If Ollama is running but has no model, run `ollama pull qwen3:8b` in your shell.

**Claude subscriptions:** the kit runs the official `claude` program unmodified, but Anthropic hasn't approved furb and could restrict your account. Third-party use [draws from your plan limits](https://support.claude.com/en/articles/15036540); see [the account warning](../README.md#claude) and [Anthropic's terms](https://code.claude.com/docs/en/legal-and-compliance). The API-key alternative is `/login anthropic`.

## Fix your first bug

In your project, give furb a report like the cart's: what went in, what came out, and what you expected. Type `@` to add the failing test, or Ctrl+V to paste a screenshot. furb reads `AGENTS.md` and `CLAUDE.md` without an attachment.

<a id="steer-or-stop-a-fix"></a>

Click a step to see the commands and what they printed. A plain prompt has no retry limit, so send a message if the agent goes off track. Press Esc twice to stop everything, or click `■ stop` twice beside one command.

Since stopping doesn't undo edits, use git to take them back or `/rewind` to return both your files and the conversation to an earlier message. Type `/install guard` if you'd like confirmation before commands such as `git push` or `sudo`; ordinary edits still don't prompt.

## Leave and come back

When you press Ctrl+C twice to close the window with work still running, furb asks whether to let it continue, pause it or end it. If you let it continue, you can close the terminal too, as long as the computer stays awake.

Run `furb` again in the same folder to return to your session, even after a crash: the Python program picks up where it left off without starting a running command again. Use `/sessions` for the other sessions, or `/fleet` to [open them on your phone](computers.md).

## Make the first test a rule

In the demo the model chose to run the test first. If you want that step every time, put it in a function. To try it on the cart, make a small project with the same bug and open furb there:

```sh
mkdir cart && cd cart
cat > cart.py <<'EOF'
def total(prices, percent=0):
  """What a cart costs, after a discount in percent."""
  whole = sum(prices)
  return round(whole - percent / 100, 2)
EOF
cat > test_cart.py <<'EOF'
from cart import total

assert total([20, 30], percent=10) == 45
EOF
furb
```

Press Ctrl+Y for Python mode and paste:

```python
async def fix_discount():
    test = "python3 -B test_cart.py"
    original = await read("test_cart.py")
    first = await bash(test, ok=None)
    if first.code != 1 or "AssertionError" not in first:
        raise Refused("The discount assertion has to fail before the fix.")
    await ask(str, f"Fix cart.py, not test_cart.py. The test says:\n{first}")
    if (await read("test_cart.py")) != original:
        raise Refused("The repair changed the test.")
    print(await bash(test))
```

Run `await fix_discount()` in Python mode. If the assertion fails, the model decides how to change `cart.py`, but the function only runs the test again once it has checked that `test_cart.py` hasn't changed. The test is silent when it passes. If it already passes before the repair, the function stops without asking the model.

[Save a job like this as a skill](functions.md) to use it from another session.

## Change what you don't like

If you want to see your checks without leaving the session, ask:

> Put the state of CI in the top row of my window.

furb can build and try that as a kit, a folder of Python code in `~/.furb/home/kits`. Check [the existing kits](kits.md) before asking for a new one. A function changes how a job gets done; a kit changes furb itself.

## If something's wrong

| What you see | What to do |
|---|---|
| `furb: command not found` | Open a new terminal or run `export PATH="$HOME/.local/bin:$PATH"` in this one. |
| `no model yet` | Type `/login` to connect an account. |
| Your plan is at its limit | Press F2 and pick a model you can use with an API key or another provider. |
| A command can't write outside the project on a Mac | Add the folder under “Where agents may write” in `/config`. |
| furb made a change you want to undo | Use `/rewind` to take the files and conversation back together. |

Use `/doctor` to check for other problems and fix what it can, or run `furb repair` in your shell if you can't open the window. `furb update` installs the latest release; `/help` lists the keys and commands.

## Run it in a container

Use a fresh clone and run this from its directory. furb can change anything in the mounted folder and still has network access.

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

From the shell inside the container, install furb and start it:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
. ~/.profile
furb
```

With no browser in the container, `/login codex` shows a code you can enter on your own machine. If your ChatGPT account doesn't allow that, use the longer link below the code. Once you've signed in, copy the address of the page the browser lands on and paste it into furb, even though the page itself doesn't load.

`docker start -ai furb-try` brings you back to your sign-in and sessions. `docker rm -f furb-try` deletes the container and the sign-in and sessions stored in it.

This image has git, `curl` and Python. If your project needs other tools, use the image you already build it in. The furb installer only needs `curl`.

## Check the install script

The normal install command downloads `install.sh` from the latest release and runs it. To run it only after GitHub confirms it was built from the furb repository, use the [GitHub CLI](https://cli.github.com), signed in:

```sh
curl -fsSLO https://github.com/uael/furb/releases/latest/download/install.sh
gh attestation verify install.sh -R uael/furb && sh install.sh
```
