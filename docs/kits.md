# Kits

Get a confirmation before `git push`, put a TODO count in the top row, or talk to an agent from your phone. A kit is a folder with a little Python that adds such things to furb.

[Make your own](#make-your-own) or browse kits for [agents](#what-your-agents-can-do), [plans and costs](#plans-lessons-and-costs), [talking](#how-you-talk-with-furb) and [models and editors](#models-and-editors), including the [nineteen that come with furb](#come-with-furb).

## Install your first one

To make furb stop and ask before commands such as `git push` or `sudo`, type:

```
/install guard
```

```
The kit guard is on. /kits turns it off or uninstalls it.
```

The next push waits at this card, where the second line tells you what it would send:

```
May git push run in ~/blog?
This sends your two new commits to GitHub, where your team sees them.

● A command that ran cannot be undone

  1  Run it                    this once
  2  Always run `git push *`   for the rest of this session
  3  Refuse it                 or write why, or what to do in its place
```

Without a check like this, furb runs commands without asking. On Linux they can change anything you can; on a Mac they can write to the project, temporary folders and a few caches, unless you start furb in your home folder.

[Guard](https://github.com/uael/furb-guard) also moves files an agent deletes outside the project to the trash. On a Mac, you can name files such as `.env` in `/config` that agents may not open. To let the agent look without changing anything, use `/read_only` until you're ready to turn it off with `/read_only no`. File protection and read-only mode only work on a Mac so far.

Guard catches mistakes; it doesn't contain a program that deletes files on its own. If you want to limit which folder furb can reach in the first place, use [a container](start.md#run-it-in-a-container).

## Install one from somebody else

A kit runs with your rights, even if it only adds a number to the window. furb installs the kits listed here as soon as you ask, with one exception: it asks first for the Claude kit, because Anthropic hasn't approved it and could restrict your account.

For a kit from someone else, use its GitHub repository name. If you type `/install ada/furb-todos` for Ada's TODO counter, furb reads the code first so you can see what it found before you decide:

```
Todos from ada/furb-todos, version f605f96 of 2027-01-02 by ada

Counts the TODOs of the project in the top row

It runs commands, draws in the window. It runs on this machine with your rights.

If you install it, it works in all your sessions, and /kits turns it off or uninstalls it. If you don't, nothing changes.

  1  Install it
  2  Not now
```

Before you choose `Install it`, read the line that begins with “It”, since it describes what furb found without limiting what the kit can do once installed. An agent can find a kit for you, but you decide whether to install it.

## Make your own

To get the same TODO count without installing Ada's kit, ask furb to make your own:

```
Make a kit that counts the TODOs of this project in the top row.
```

Or build it by hand with three files in `~/.furb/home/kits/todos`. `kit.toml` gives it a name and a description:

```toml
# kit.toml
title = "Todos"
about = "Counts the TODOs of the project in the top row"
default = true
```

`look.py` runs on your machine and counts matches from `git grep`:

```python
# look.py
import subprocess

def count(folder):
  found = subprocess.run(["git", "-C", folder, "grep", "-I", "TODO"], capture_output=True, text=True)
  return len(found.stdout.splitlines())
```

`window.py` adds the number to the top row. `below()` gives it the existing row, which it leaves alone if there are no TODOs:

```python
# window.py
@draws("top")
def top(below):
  n = look(__name__, "count", view.talk.state.get("cwd", me.folder))
  return row(column(below(), grow=True), text(f"{n} TODOs")) if n else below()
```

Once you've saved the files, open furb in a repository with a TODO to see the count on the right, where it refreshes every ten seconds:

```
~/blog   main  +2  −2                                  2 TODOs
```

For a kit that adds a command, a page or a function for the agent, see [kits/README.md](../kits/README.md).

To publish a kit, select it in `/kits` and press Ctrl+G. furb checks the files for keys and private paths, but read the list before confirming because the repository it creates in your GitHub account is public. Others can find it through `/kits`.

## Turn off, update, remove

Open `/kits` to find a kit or manage the ones you've installed. `/update` gets the latest version of furb and your kits together.

| What you see | What to do |
| --- | --- |
| a kit is in your way | turn it off in `/kits`. That works for those that came with furb, too |
| a line in the window names an error in a kit | the window goes on without that part. Ask the agent to repair the kit, or turn it off |
| `ada/blog is not a kit: it has no kit.toml` | check the name. Most of them begin with `furb-` |
| you've changed a kit, and now there's an update | nothing, your changes are kept |
| `you and its author changed the same lines` | your version keeps running without the update. Ask the agent to merge the two |

## What your agents can do

| Kit | What it does |
| --- | --- |
| [Browser](https://github.com/uael/furb-browser) | A real browser that agents can click through and look at. Needs Google Chrome and Node |
| [MCP](https://github.com/uael/furb-mcp) | MCP servers, including the ones you've already set up in Claude Code, Codex, Pi or OpenCode |
| [Schedule](https://github.com/uael/furb-schedule) | Work at a set time: once, every 20 minutes, every weekday at nine |
| [Rex](https://github.com/uael/furb-rex) | Only if you use the terminal [Rex](https://www.superlogical.com/rex). It opens agents, servers and editors in panes beside your window, and Ctrl+O opens an agent in one |

## Plans, lessons and costs

| Kit | What it does |
| --- | --- |
| [Tasks](https://github.com/uael/furb-tasks) | One list of everything you asked for. With `/goal` the agent keeps working until a command succeeds |
| [Lessons](https://github.com/uael/furb-lessons) | Writes what an agent learned into your rules and skills |
| [Spending](https://github.com/uael/furb-spending) | What each session, model and account costs. `/budget` stops an agent at a sum you choose |

## How you talk with furb

| Kit | What it does |
| --- | --- |
| [Dictation](https://github.com/uael/furb-dictation) | Hold the space bar and talk. Needs an OpenRouter account or a Mac with Apple silicon |
| [Voice](https://github.com/uael/furb-voice) | Talk with a session from your phone, out loud, while it works |
| [Inspect](https://github.com/uael/furb-inspect) | Shows what the model was thinking, and what was in its variables |
| [Threads](https://github.com/uael/furb-threads) | Comments on lines, files and commands, for everyone in the project and for the agents |
| [Naming](https://github.com/uael/furb-naming) | furb names your sessions after their work, except for the first one in each folder. This kit names that one too, once you turn it on in `/config` |

## Models and editors

| Kit | What it does |
| --- | --- |
| [Claude](https://github.com/uael/furb-claude-cli) | Claude with your subscription, through Claude Code: `/install claude-cli`. Anthropic hasn't approved this and could restrict your account |
| [Editors](https://github.com/uael/furb-acp) | `/install acp` lets you use furb inside Zed and other editors that speak ACP. It can also bring another agent into furb, such as Codex |

## Come with furb

These are on from the start. You can turn each of them off in `/kits` if it's in your way.

| Kit | What it does |
| --- | --- |
| [Providers](../kits/providers) | Your models: a ChatGPT plan, OpenRouter, any OpenAI-compatible API, or Ollama, LM Studio and llama.cpp on this machine |
| [Skills](../kits/skills) | Loads skills from your project, your home folder and plugins |
| [Rules](../kits/rules) | Reads AGENTS.md and CLAUDE.md, an AGENTS.opus.md for Opus alone, and tells the agent when a file it has read changes |
| [Agents](../kits/agents) | Lets agents start other agents. Each one is a session you can open |
| [Questions](../kits/questions) | When an agent needs a decision from you, a card shows the possible answers with a score for each. If one of them is clearly the best, the agent takes it without asking. You can see and change those in `/decisions`, and turn that off in `/config` |
| [Compact](../kits/compact) | Shortens the context when it gets too long |
| [Images](../kits/images) | Screenshots, photos and drawings in your messages |
| [Import](../kits/import) | `/import` takes over your rules, MCP servers and sessions from Claude Code, Cursor and others, and suggests skills and kits for the project |
| [Setup](../kits/setup) | `/onboard`, `/doctor` when something's broken, and `/demo` |
| [Kit store](../kits/store) | `/kits` and `/install`. Changes you made to a kit survive its updates |
| [Fleet](../kits/fleet) | `/fleet` opens your sessions on your phone or another computer, over Tailscale |
| [Logos](../kits/logos) | Each project's logo in the list of sessions, and each service's before its account |
| [Git](../kits/git) | `/changes` shows everything that changed in your repository on one page. You can comment on lines there and have the agent commit or open a pull request |
| [Theme](../kits/theme) | `/theme` changes the colors of the window, and you can make your own |
| [Shortcuts](../kits/shortcuts) | Send a message when the work is done, `!` runs a command, `:` inserts an emoji, `/quote` quotes an answer |
| [Rewind](../kits/rewind) | Back to an earlier message with `/rewind`, files included. `/revert` undoes a single change |
| [Branch](../kits/branch) | Shows your branch with its pull request and checks at the top of the window. When a check fails on a pull request that the agent opened, the agent repairs it |
| [Web](../kits/web) | Web search, pages, PDFs and YouTube transcripts. No key needed |
| [Charts](../kits/charts) | Charts, sortable tables and buttons in the answers |
