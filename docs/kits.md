# Kits

A kit is an extension of furb. Most of what you see in furb is one: thirteen of them [come with it](#come-with-furb) and are already on, and you can turn those off as well. The others you install by name:

```
/install web
```

If you add three, take Web so that it can look things up, [Guard](https://github.com/uael/furb-guard) so that it asks before `git push` or `sudo`, and [Rewind](https://github.com/uael/furb-rewind) so that you can take back what it did. If the name has two words, put a dash between them: `/install plan-mode`. `/kits` is where you turn them on and off, remove them, and find the ones other people made. `/update` updates furb and your kits.

A kit can do everything you can do on your machine. The ones on this page come from the furb project and install without a question, except for Claude, because Anthropic could restrict your account for it. If you install one from somebody else, for example `/install ada/furb-weather`, furb lists what it finds in its code, such as running commands or writing files, and then asks. The list is for you to judge by: nothing holds an installed kit to it. An agent that wants to install a kit always has to ask you.

## Your code

| Kit | What it does |
| --- | --- |
| [Branch](https://github.com/uael/furb-branch) | The branch, its pull request and its checks, at the top of the window |
| [Rewind](https://github.com/uael/furb-rewind) | Back to an earlier message with `/rewind`, files included. `/revert` undoes a single change |
| [Guard](https://github.com/uael/furb-guard) | Asks before risky commands, which nothing does until you install it. You can also name files that no agent may open, like `.env`. What gets deleted outside the project goes to the trash. `/read_only` stops all changes |

## What your agents can do

| Kit | What it does |
| --- | --- |
| [Web](https://github.com/uael/furb-web) | Web search, pages, PDFs and YouTube transcripts. No key needed |
| [Browser](https://github.com/uael/furb-browser) | A real browser that agents can click through and look at. Needs Google Chrome and Node |
| [MCP](https://github.com/uael/furb-mcp) | MCP servers, including the ones you've already set up in Claude Code, Codex, Pi or OpenCode |
| [Schedule](https://github.com/uael/furb-schedule) | Work at a set time: once, every 20 minutes, every weekday at nine |
| [Rex](https://github.com/uael/furb-rex) | Only for the terminal [Rex](https://www.superlogical.com/rex). Agents, servers and editors in panes beside your window, Ctrl+O opens one |

## Plans, lessons and costs

| Kit | What it does |
| --- | --- |
| [Tasks](https://github.com/uael/furb-tasks) | One list of everything you asked for. With `/goal` the agent keeps working until a command succeeds |
| [Plan mode](https://github.com/uael/furb-plan-mode) | Ctrl+T or `/plan`, and the agent only reads and thinks until you press Ctrl+T again |
| [Lessons](https://github.com/uael/furb-lessons) | Writes what an agent learned into your rules and skills |
| [Spending](https://github.com/uael/furb-spending) | What each session, model and account costs. `/budget` stops an agent at a sum you choose |

## How you talk with furb

| Kit | What it does |
| --- | --- |
| [Dictation](https://github.com/uael/furb-dictation) | Hold the space bar and talk. Needs an OpenRouter account or a Mac with Apple silicon |
| [Voice](https://github.com/uael/furb-voice) | Talk with a session from your phone, out loud, while it works |
| [Shortcuts](https://github.com/uael/furb-shortcuts) | `!` runs a command, `:` inserts an emoji, `/quote` quotes an answer, and a few more |
| [Charts](https://github.com/uael/furb-charts) | Charts, sortable tables and buttons in the answers |
| [Inspect](https://github.com/uael/furb-inspect) | Shows what the model was thinking, and what was in its variables |
| [Threads](https://github.com/uael/furb-threads) | Comments on lines, files and commands, for everyone in the project and for the agents |

## Models and editors

| Kit | What it does |
| --- | --- |
| [Claude](https://github.com/uael/furb-claude-cli) | Claude with your subscription, through Claude Code: `/install claude-cli`. Anthropic hasn't approved this and could restrict your account |
| [Editors](https://github.com/uael/furb-acp) | `/install acp` puts furb inside Zed and other editors that speak ACP. It also works the other way round, with Codex answering in furb |

## How the window looks

| Kit | What it does |
| --- | --- |
| [Theme](https://github.com/uael/furb-theme) | `/theme`, or your own colors |

## Come with furb

| Kit | What it does |
| --- | --- |
| [Providers](../kits/providers) | Your models: a ChatGPT plan, OpenRouter, any OpenAI-compatible API, or Ollama, LM Studio and llama.cpp on this machine |
| [Skills](../kits/skills) | Loads skills from your project, your home folder and plugins |
| [Rules](../kits/rules) | Reads AGENTS.md and CLAUDE.md, an AGENTS.opus.md for Opus alone, and tells the agent when a file it has read changes |
| [Agents](../kits/agents) | Lets agents start other agents. Each one is a session you can open |
| [Questions](../kits/questions) | Decisions come to you on a card. The agent scores each answer, and a clear winner is taken for you. `/decisions` shows those, and the setting that stops it is under Ctrl+P |
| [Compact](../kits/compact) | Shortens the context when it gets too long |
| [Images](../kits/images) | Screenshots, photos and drawings in your messages |
| [Import](../kits/import) | `/import` takes over your rules, MCP servers and sessions from Claude Code, Cursor and others, and suggests skills and kits for the project |
| [Setup](../kits/setup) | `/onboard`, `/doctor` when something's broken, and `/demo` |
| [Kit store](../kits/store) | `/kits` and `/install`. Changes you made to a kit survive its updates. Where you and its author changed the same lines, yours stays |
| [Fleet](../kits/fleet) | `/fleet` opens your sessions on your phone or another computer, over Tailscale |
| [Logos](../kits/logos) | Each project's logo in the list of sessions, and each service's before its account |
| [Git](../kits/git) | `/changes` shows everything that changed in your repository on one page. You can comment on lines there and have the agent commit or open a pull request |

## Make your own

Ask for it: `Make a kit that shows the weather in the window`. The agent knows how to write one and try it. If you'd rather write it yourself, start with [kits/README.md](../kits/README.md).

To share a kit, select it in `/kits` and press Ctrl+G. furb lists the files, searches them for keys and private paths, and once you say yes publishes them as a public repository in your GitHub account, and others find it with `/kits`.
