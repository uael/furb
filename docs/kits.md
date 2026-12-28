# Kits

A kit adds one thing to furb: a command, a page in the window, or something that your agents can do. Eleven come with furb and are on from the start. Each of the others has a repository of its own, and the end of its address installs it. For https://github.com/uael/furb-git that is:

```
/install uael/furb-git
```

furb shows you what the kit can do and asks before it runs. Type `/store` to find these and the kits that others made, `/kits` to turn one on or off, and `/upgrade` to get newer versions.

## Come with furb

| Kit | What it does |
| --- | --- |
| Providers | Connects furb to models: your ChatGPT plan, OpenRouter, any OpenAI-compatible API, and Ollama, LM Studio or llama.cpp on this machine. Other kits can add more. |
| Skills | Finds the skills of your project, your home folder and your plugins, so that the agent turns one on when a task needs it. |
| Rules | Gives the agent the rules in AGENTS.md and CLAUDE.md, and tells it when a file that it has read changes. |
| Agents | Lets an agent start others that work at the same time, each in a session that you can open. |
| Questions | The agent asks you on a card that scores each answer. One that is clearly best is taken without asking, and /decisions lets you change it. |
| Compact | Shortens the context when it gets too long. The agent itself chooses what to keep. |
| Images | Lets the agent look at your screenshots, photos and drawings. |
| Import | Brings in what you have in Claude Code, Cursor and others: rules, MCP servers and whole sessions. Type /import. |
| Starters | Sets furb up with you by /onboard, suggests what to do next in a new session, fixes problems by /doctor, and shows furb at work without an account by /demo. |
| Kit store | Finds, installs and updates kits from GitHub. You read what a kit can do before you say yes, and an update keeps your own changes. |
| Your phone | Opens your sessions on your phone or another computer, over your own Tailscale network. Nothing runs until you type /remote. |

## Your code

| Kit | What it does |
| --- | --- |
| [Git](https://github.com/uael/furb-git) | Shows everything that changed in your repository on one page: type /changes. Ask about a line, leave comments, and have the agent commit or open a pull request. |
| [Branch](https://github.com/uael/furb-branch) | Shows the git branch, its changed lines, its pull request and whether the checks pass, at the top of the window. |
| [Rewind](https://github.com/uael/furb-rewind) | Go back to any earlier message and restore your files with /rewind, or undo a single change with /revert. |
| [Guard](https://github.com/uael/furb-guard) | Asks you before an agent runs a risky command, puts what it deletes outside of the project into the trash, and keeps the files that you name shut. After /read_only the agent changes no file at all. |

## What your agents can do

| Kit | What it does |
| --- | --- |
| [Web](https://github.com/uael/furb-web) | Lets agents search the web, and read pages, PDFs and what is said in YouTube videos. It needs no key. |
| [Browser](https://github.com/uael/furb-browser) | A real browser for your agents: they open a page, read, click and fill it, and look at it. It needs Chrome, Node and the kit mcp. |
| [MCP](https://github.com/uael/furb-mcp) | Lets your agents use the tools of other services, such as your issue tracker, through MCP servers. Those that you set up in Claude Code or Codex work at once, and /mcp shows each. |
| [Schedule](https://github.com/uael/furb-schedule) | Lets your agent start work at a time that you name: once, every 20 minutes, or each weekday at nine. |
| [Rex panes](https://github.com/uael/furb-rex) | For the terminal Rex: opens an agent beside your window with a key, and lets agents run a server, an editor or a session in a pane that you see and type in. |

## Plans, lessons and costs

| Kit | What it does |
| --- | --- |
| [Tasks](https://github.com/uael/furb-tasks) | Keeps everything you ask for on one list. A task is done when a command proves it or when you say so. With /goal the agent works until a command succeeds. |
| [Plan](https://github.com/uael/furb-plan-mode) | Press ctrl+t or type /plan, and the agent only reads, thinks and answers. It changes no file and runs no command until you press ctrl+t again. |
| [Lessons](https://github.com/uael/furb-lessons) | Before an agent forgets older work, it writes what that work taught into your rules and skills, so that the next one knows it. It also counts whether the work gets better. |
| [Spending](https://github.com/uael/furb-spending) | See what each session, model and account costs and who uses up your limits, and stop an agent with /budget at a sum that you name. |

## How you talk with furb

| Kit | What it does |
| --- | --- |
| [Dictation](https://github.com/uael/furb-dictation) | Hold the space bar, or type /dictate, and speak: your words appear in the message, in the language that you choose. It needs an OpenRouter account, or a Mac with Apple silicon. |
| [Voice](https://github.com/uael/furb-voice) | Talk with a session out loud from your phone, and hear its answers while the work goes on. |
| [Shortcuts](https://github.com/uael/furb-shortcuts) | Keys for what you do often: send a message when the work is done, open the last output, run a command with ! or /sh, insert an emoji with : and quote an answer with /quote. |
| [Charts](https://github.com/uael/furb-visuals) | Lets agents answer with charts, tables that you sort with a click, and buttons that send your answer. |
| [Inspect](https://github.com/uael/furb-reader) | See what the model thinks, what each name in its programs held, where it made something up, and the file behind a link. |
| [Comments](https://github.com/uael/furb-discussions) | Keeps comments on a line, a file or a command right there, for you, your agents and everyone else in the project. |

## Models and editors

| Kit | What it does |
| --- | --- |
| [Claude](https://github.com/uael/furb-claude-cli) | Lets Claude Opus, Sonnet, Haiku and Fable answer in furb, through the Claude Code on your machine and your subscription. We don't know whether Anthropic's terms allow that, and they could restrict your account. |
| [Editors](https://github.com/uael/furb-acp) | Use furb inside Zed and other editors that speak the Agent Client Protocol, and let another coding agent answer in furb, such as Codex. |

## How the window looks

| Kit | What it does |
| --- | --- |
| [Themes](https://github.com/uael/furb-theme) | Choose the colors of the window with /theme, or make a theme of your own. |
| [Naming](https://github.com/uael/furb-naming) | Names a new session after the work that you ask for, such as Repair the tracker login. A name that you give stays. |
| [Logos](https://github.com/uael/furb-logos) | Each project in the list of sessions shows its own logo before its name. |

## Make your own

Ask your agent for it, such as `Make a kit that shows the weather in the window`. It knows how to write and try one. [kits/README.md](../kits/README.md) describes each file and function that a kit can use. When yours is ready for others, type `/publish` and its name, and it shows up in `/store`.
