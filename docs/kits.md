# Kits

Nearly everything you can do in furb comes from a kit, which is a folder with some Python in it. [Nineteen of them](#come-with-furb) are there from the start, for example the one that connects your models and the one that shows your pull request. This page shows how to add more, what a kit from a stranger is allowed to do, and how to make your own with a dozen lines of code.

## Install your first one

Until you change it, furb runs every command that the model comes up with and doesn't ask you. If you'd like to be asked before something like `git push` or `sudo`, type this in furb:

```
/install guard
```

```
The kit guard is on. /kits turns it off or uninstalls it.
```

When an agent wants to push from now on, it has to wait for you, and you get a card like this one. The second line is the agent's own explanation:

```
May git push run in ~/blog?
This sends your two new commits to GitHub, where your team sees them.

● A command that ran cannot be undone

  1  Run it                    this once
  2  Always run `git push *`   for the rest of this session
  3  Refuse it                 or write why, or what to do in its place
```

[Guard](https://github.com/uael/furb-guard) also moves what an agent deletes outside of your project to the trash. You can name files in `/config` that no agent may open, like `.env`, and if an agent should only look at something and change nothing, type `/read_only`, which holds until you type `/read_only no`. Protecting files and `/read_only` only work on a Mac so far. All of this is meant to catch mistakes, so a program that deletes files by itself still gets through. If you want to be safe from that, use [a container](start.md#run-it-in-a-container).

## Install one from somebody else

A kit runs as you, so it can do everything on your machine that you can do. The kits on this page come from the furb project, and furb installs them as soon as you ask for them. There is one exception, the one for Claude, where it asks first because Anthropic could restrict your account.

Kits from other people have the name of their GitHub repository. Say Ada has one that counts TODOs, and you type `/install ada/furb-todos`. Then furb looks through the code first and tells you what it found there:

```
Todos from ada/furb-todos, version f605f96 of 2027-01-02 by ada

Counts the TODOs of the project in the top row

It runs commands, draws in the window. It runs on this machine with your rights.

If you install it, it works in all your sessions, and /kits turns it off or uninstalls it. If you don't, nothing changes.

  1  Install it
  2  Not now
```

Read the line that begins with "It" before you say yes. It only describes the code, and once the kit is installed, nothing stops it from doing something else. An agent can find a kit for you as well, but it can't install one without your yes.

## Make your own

Most kits begin with somebody asking for one, so try that first:

```
Make a kit that counts the TODOs of this project in the top row.
```

The agent knows how kits are made, and it tries out what it wrote before it tells you that it's done. What you get can be very small. This is all of Ada's kit, three files in the folder `~/.furb/home/kits/todos`. The first says what it is:

```toml
# kit.toml
title = "Todos"
about = "Counts the TODOs of the project in the top row"
default = true
```

The second one runs on your machine and does the counting:

```python
# look.py
import subprocess

def count(folder):
  found = subprocess.run(["git", "-C", folder, "grep", "-I", "TODO"], capture_output=True, text=True)
  return len(found.stdout.splitlines())
```

And the third one draws. `below()` is the top row as it was, and the kit puts its number behind it:

```python
# window.py
@draws("top")
def top(below):
  n = look(__name__, "count", view.talk.state.get("cwd", me.folder))
  return row(column(below(), grow=True), text(f"{n} TODOs")) if n else below()
```

Save these files, open furb in a repository that has a TODO in it, and the top row looks like this. While the window is open, furb counts again every ten seconds:

```
~/blog   main  +2  −2                                  2 TODOs
```

In the same way a kit can add a command, a page of its own or a new function for the agent, and [kits/README.md](../kits/README.md) explains all of that.

When you have a kit that others could use, select it in `/kits` and press Ctrl+G. furb shows you which files would go out and searches them for keys and private paths. If you then say yes, it puts them into a public repository in your GitHub account, where others find the kit through their own `/kits`.

## Turn off, update, remove

`/kits` lists everything that you have and what else there is. `/update` gets you the latest version of furb and of all your kits.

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
