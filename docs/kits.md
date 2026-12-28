# Kits

A kit adds one thing to furb: a command, a page in the window, or something that your agents can do. Eleven come with furb and are on from the start. Each of the others has a repository of its own, and the end of its address installs it. For https://github.com/uael/furb-git that is:

```
/install uael/furb-git
```

The kits on this page are official: they come from the makers of furb, so they are installed without a question. Only Claude has you read something first. For a kit of anybody else, furb shows you what it can do and asks. Every kit runs with all your rights, official or not.

Type `/kits` to find, install or turn off a kit, and `/update` to get what is newer in furb and its kits.

## Come with furb

| Kit | What it does |
| --- | --- |
| Providers | Connects furb to your models. Use your ChatGPT plan, OpenRouter, any OpenAI-compatible API, or Ollama, LM Studio and llama.cpp on this machine. Other kits can add more. |
| Skills | Finds the skills of your project, home folder and plugins. The agent turns one on when a task needs it. |
| Rules | Gives the agent the rules in AGENTS.md and CLAUDE.md. It also tells the agent when a file that it has read changes. |
| Agents | Lets an agent start others that work at the same time. Each has a session that you can open. |
| Questions | Asks you on a card when an agent needs your decision. Each answer has a score. If one is clearly the best, the agent takes it, and /decisions lets you change that. |
| Compact | Shortens the context when it gets too long. The agent itself chooses what to keep. |
| Images | Lets the agent see your screenshots, photos and drawings. |
| Import | Makes a project ready for furb. The agent reads how you work there, and makes the skills and kits that you pick. Rules, MCP servers and sessions of Claude Code, Cursor and others come over too. Type /import. |
| Starters | Sets furb up with you and suggests what to do next. /onboard begins the setup, /doctor fixes problems, and /demo shows furb at work without an account. |
| Kit store | Finds, installs and updates kits from GitHub. The official ones go in at once. For any other, you read what it can do before you say yes. An update keeps your own changes. |
| Your phone | Opens your sessions on your phone or another computer. It goes over your own Tailscale network. Nothing runs until you type /remote. |

## Your code

| Kit | What it does |
| --- | --- |
| [Git](https://github.com/uael/furb-git) | Shows all changes in your repository on one page. Type /changes, ask about a line, leave comments, and have the agent commit or open a pull request. |
| [Branch](https://github.com/uael/furb-branch) | Shows the git branch and its pull request at the top. You see how many lines changed and whether the checks pass. |
| [Rewind](https://github.com/uael/furb-rewind) | Takes you back to an earlier message, files included. Type /rewind for that, or /revert to undo a single change. |
| [Guard](https://github.com/uael/furb-guard) | Asks you before an agent runs a risky command. It puts what an agent deletes outside of the project into the trash, and keeps the files that you name shut. After /read_only the agent changes no file at all. |

## What your agents can do

| Kit | What it does |
| --- | --- |
| [Web](https://github.com/uael/furb-web) | Lets agents search the web and read pages. They also read PDFs and what is said in YouTube videos. It needs no key. |
| [Browser](https://github.com/uael/furb-browser) | A real browser for your agents: they open a page, read, click and fill it, and look at it. It needs Chrome, Node and the kit mcp. |
| [MCP](https://github.com/uael/furb-mcp) | Lets your agents use the tools of other services. It connects to MCP servers, such as the one of your issue tracker. Those that you set up in Claude Code or Codex work at once, and /mcp shows each. |
| [Schedule](https://github.com/uael/furb-schedule) | Lets your agent start work at a time that you name. That can be once, every 20 minutes, or each weekday at nine. |
| [Rex panes](https://github.com/uael/furb-rex) | For the terminal Rex: opens an agent beside your window with a key, and lets agents run a server, an editor or a session in a pane that you see and type in. |

## Plans, lessons and costs

| Kit | What it does |
| --- | --- |
| [Tasks](https://github.com/uael/furb-tasks) | Keeps everything you ask for on one list. A task is done when a command proves it or when you say so. With /goal the agent works until a command succeeds. |
| [Plan](https://github.com/uael/furb-plan-mode) | Lets the agent plan before it changes anything. Press ctrl+t or type /plan, and it only reads, thinks and answers. It changes no file and runs no command until you press ctrl+t again. |
| [Lessons](https://github.com/uael/furb-lessons) | Writes what an agent learned into your rules and skills. It does so before the agent forgets older work, so that the next one knows it. It also counts whether the work gets better. |
| [Spending](https://github.com/uael/furb-spending) | Shows what each session, model and account costs. You see who uses up your limits, and stop an agent with /budget at a sum that you name. |

## How you talk with furb

| Kit | What it does |
| --- | --- |
| [Dictation](https://github.com/uael/furb-dictation) | Hold the space bar and speak your message. You can also type /dictate, and you choose the language. It needs an OpenRouter account, or a Mac with Apple silicon. |
| [Voice](https://github.com/uael/furb-voice) | Lets you talk with a session from your phone. You speak out loud and hear its answers while the work goes on. |
| [Shortcuts](https://github.com/uael/furb-shortcuts) | Adds keys for what you do often. Send a message when the work is done, open the last output, run a command with ! or /sh, insert an emoji with : and quote an answer with /quote. |
| [Charts](https://github.com/uael/furb-visuals) | Lets agents answer with charts, tables and buttons. You sort a table with a click, and a button sends your answer. |
| [Inspect](https://github.com/uael/furb-reader) | Shows what the model thinks and what its programs held. You also see where it made something up, and the file behind a link. |
| [Comments](https://github.com/uael/furb-discussions) | Keeps comments on a line, a file or a command. You, your agents and everyone else in the project see them right there. |

## Models and editors

| Kit | What it does |
| --- | --- |
| [Claude](https://github.com/uael/furb-claude-cli) | Lets Claude answer in furb with your subscription. Opus, Sonnet, Haiku and Fable run through the Claude Code on your machine. We don't know whether Anthropic's terms allow that, and they could restrict your account. |
| [Editors](https://github.com/uael/furb-acp) | Lets you use furb inside Zed and other editors. It speaks the Agent Client Protocol, and also lets another coding agent answer in furb, such as Codex. |

## How the window looks

| Kit | What it does |
| --- | --- |
| [Themes](https://github.com/uael/furb-theme) | Changes the colors of the window. Choose a theme with /theme, or make one of your own. |
| [Naming](https://github.com/uael/furb-naming) | Names a new session after the work that you ask for. A name that you give stays. |
| [Logos](https://github.com/uael/furb-logos) | Shows each project's own logo in the list of sessions. |

## Make your own

Ask your agent for it, such as `Make a kit that shows the weather in the window`. It knows how to write and try one. [kits/README.md](../kits/README.md) describes each file and function that a kit can use. When yours is ready for others, type `/publish` and its name, and it shows up in `/store`.
