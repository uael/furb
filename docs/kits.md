# Kits

Nearly everything you can do in furb comes from a kit, which is a folder with some Python in it. [Nineteen of them](#come-with-furb) are there from the start, for example the one that connects your models and the one that shows your pull request. This page is about those you can add, and about what you allow a kit to do when you install it.

## Start with this one

Until you change it, furb runs every command that the model comes up with and doesn't ask you. If you'd like to be asked before something like `git push` or `sudo`, type `/install guard`.

| Kit | What it does |
| --- | --- |
| [Guard](https://github.com/uael/furb-guard) | Asks you before risky commands, and moves what an agent deletes outside of your project to the trash. You can also name files in `/config` that no agent may open, like `.env` |

If an agent should only look at something and change nothing, type `/read_only`, and it can't write to any file until you type `/read_only no`. Protecting files and `/read_only` only work on a Mac so far. All of Guard is meant to catch mistakes, so a program that deletes files by itself still gets through. If you want to be safe from that, use [a container](start.md#run-it-in-a-container).

## Before you install others

A kit runs as you, so it can do everything on your machine that you can do. The kits on this page come from the furb project, and furb installs them as soon as you ask for them. There is one exception, the one for Claude, where it asks first because Anthropic could restrict your account.

For a kit from somebody else, such as `/install ada/furb-weather`, furb looks through the code first and tells you what it found there, like running commands or writing files. It only installs the kit when you say yes, so read that list before you do. The list only describes the code. Once the kit is installed, nothing stops it from doing something else. An agent can find a kit for you as well, but it can't install one without your yes.

In `/kits` you find more of them, turn them on and off, and remove them again. `/update` gets you the latest version of furb and of all your kits, and if you've changed a kit yourself, it keeps your changes.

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

## Make your own

Most kits begin with somebody asking for one, so try that first: `Make a kit that shows the weather in the window`. The agent knows how kits are made, and it tries out what it wrote before it tells you that it's done. If you'd rather write one by hand, read [kits/README.md](../kits/README.md).

When you have a kit that others could use, select it in `/kits` and press Ctrl+G. furb shows you which files would go out and searches them for keys and private paths. If you then say yes, it puts them into a public repository in your GitHub account, where others find the kit through their own `/kits`.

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
| [Kit store](../kits/store) | `/kits` and `/install`. Changes you made to a kit survive its updates. Where you and its author changed the same lines, yours stays |
| [Fleet](../kits/fleet) | `/fleet` opens your sessions on your phone or another computer, over Tailscale |
| [Logos](../kits/logos) | Each project's logo in the list of sessions, and each service's before its account |
| [Git](../kits/git) | `/changes` shows everything that changed in your repository on one page. You can comment on lines there and have the agent commit or open a pull request |
| [Theme](../kits/theme) | `/theme` changes the colors of the window, and you can make your own |
| [Shortcuts](../kits/shortcuts) | Send a message when the work is done, `!` runs a command, `:` inserts an emoji, `/quote` quotes an answer |
| [Rewind](../kits/rewind) | Back to an earlier message with `/rewind`, files included. `/revert` undoes a single change |
| [Branch](../kits/branch) | Shows your branch with its pull request and checks at the top of the window. When a check fails on a pull request that the agent opened, the agent repairs it |
| [Web](../kits/web) | Web search, pages, PDFs and YouTube transcripts. No key needed |
| [Charts](../kits/charts) | Charts, sortable tables and buttons in the answers |
