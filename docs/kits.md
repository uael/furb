# Kits

Kits add things to furb, such as a page with all the changes in your repository, or a real browser for your agents. The eleven in the first table come with furb and are already on. The others you have to install:

```
/install git
```

After that you can type `/changes` to see what changed in your repository. A name of two words is written with a dash, as in `/install plan-mode`. You can also pick a kit in `/kits`, where you turn them on and off, remove them and find those that others made. `/update` brings newer versions of furb and of your kits.

A kit can do everything that you can do on your machine. The ones on this page come from the makers of furb, and furb installs them without asking you first, except for Claude, because Anthropic could restrict your account for it. You can also install a kit from somebody else by its repository, such as `/install ada/furb-weather`. In that case you first read what it can do, and then decide. When an agent wants to install a kit, it always has to ask you.

## Come with furb

| Kit | What it does |
| --- | --- |
| Providers | Connects furb to your models. Use your ChatGPT plan, OpenRouter, any OpenAI-compatible API, or Ollama, LM Studio and llama.cpp on this machine. Other kits can add more. |
| Skills | Finds the skills of your project, home folder and plugins. The agent turns one on when a task needs it. |
| Rules | Gives the agent the rules in AGENTS.md and CLAUDE.md. It also tells the agent when a file that it has read changes. |
| Agents | Lets an agent start others that work at the same time, each in a session that you can open. A new session gets its name from what you ask for there. |
| Questions | Asks you on a card when an agent needs your decision. Each answer has a score. If one is clearly the best, the agent takes it, and /decisions lets you change that. |
| Compact | Shortens the context when it gets too long. The agent chooses what to keep. |
| Images | Lets the agent see your screenshots, photos and drawings. |
| Import | Makes a project ready for furb. The agent reads how you work there, and makes the skills and kits that you pick. Rules, MCP servers and sessions of Claude Code, Cursor and others come over too. Type /import. |
| Setup | Sets furb up with you and suggests what to do next. /onboard begins the setup, /doctor fixes problems, and /demo shows furb at work without an account. |
| Kit store | Finds, installs and updates kits from GitHub. The official ones go in at once. For any other, you read what it can do before you say yes. An update keeps your own changes. |
| Remote | Opens your sessions on your phone or another computer. It goes over your own Tailscale network. Nothing runs until you type /remote. |

## Your code

| Kit | What it does |
| --- | --- |
| [Git](https://github.com/uael/furb-git) | Shows all changes in your repository on one page. Type /changes, ask about a line, leave comments, and have the agent commit or open a pull request. |
| [Branch](https://github.com/uael/furb-branch) | Shows the git branch and its pull request at the top. You see how many lines changed and whether the checks pass. |
| [Rewind](https://github.com/uael/furb-rewind) | Takes you back to an earlier message, files included. Type /rewind for that, or /revert to undo a single change. |
| [Guard](https://github.com/uael/furb-guard) | Asks you before an agent runs a risky command. What an agent deletes outside the project goes into the trash, and you can protect files such as .env from it. After /read_only the agent changes no file at all. |

## What your agents can do

| Kit | What it does |
| --- | --- |
| [Web](https://github.com/uael/furb-web) | Lets agents search the web and read pages. They also read PDFs and what is said in YouTube videos. It needs no key. |
| [Browser](https://github.com/uael/furb-browser) | Gives your agents a real browser. They open a page, read, click and fill it, and look at it. It needs Google Chrome and Node. |
| [MCP](https://github.com/uael/furb-mcp) | Lets your agents use the tools of other services. It connects to MCP servers, such as the one of your issue tracker. Those that you set up in Claude Code or Codex work at once, and /mcp shows each. |
| [Schedule](https://github.com/uael/furb-schedule) | Lets your agent start work at a time that you name. That can be once, every 20 minutes, or each weekday at nine. |
| [Rex](https://github.com/uael/furb-rex) | Opens your agents in panes of the terminal Rex. Ctrl+O puts one beside your window. Agents can also run a server, an editor or a session in a pane, where you see it and type. |

## Plans, lessons and costs

| Kit | What it does |
| --- | --- |
| [Tasks](https://github.com/uael/furb-tasks) | Keeps everything you ask for on one list. A task is done when a command proves it or when you say so. With /goal the agent works until a command succeeds. |
| [Plan mode](https://github.com/uael/furb-plan-mode) | Lets the agent plan before it changes anything. Press Ctrl+T or type /plan, and it only reads, thinks and answers. It changes no file and runs no command until you press Ctrl+T again. |
| [Lessons](https://github.com/uael/furb-lessons) | Writes what an agent learned into your rules and skills. It does so before the agent forgets older work, so that the next one knows it. Ask whether the work gets better, and it counts how many recent commits needed a fix. |
| [Spending](https://github.com/uael/furb-spending) | Shows what each session, model and account costs. You see who uses up your limits, and stop an agent with /budget at a sum that you name. |

## How you talk with furb

| Kit | What it does |
| --- | --- |
| [Dictation](https://github.com/uael/furb-dictation) | Hold the space bar and speak your message. You can also type /dictate, and you choose the language. It needs an OpenRouter account, or a Mac with Apple silicon. |
| [Voice](https://github.com/uael/furb-voice) | Lets you talk with a session from your phone. You speak out loud and hear its answers while the work goes on. |
| [Shortcuts](https://github.com/uael/furb-shortcuts) | Adds keys for what you do often. Send a message when the work is done, open the last output, run a command with ! or /sh, insert an emoji with : and quote an answer with /quote. |
| [Charts](https://github.com/uael/furb-charts) | Lets agents answer with charts, tables and buttons. You sort a table with a click, and a button sends your answer. |
| [Inspect](https://github.com/uael/furb-inspect) | Shows what the model thinks and what values its programs held. A row tells you when the model made up a result, and a link to a file opens in the window. |
| [Threads](https://github.com/uael/furb-threads) | Keeps comments on a line, a file or a command. You, your agents and everyone else in the project see them right there. |

## Models and editors

| Kit | What it does |
| --- | --- |
| [Claude](https://github.com/uael/furb-claude-cli) | Runs Claude with your subscription through Claude Code. Anthropic hasn't officially approved this and could restrict your account. You get Opus, Sonnet, Haiku and Fable. |
| [Editors](https://github.com/uael/furb-acp) | Lets you use furb inside Zed and other editors. It speaks the Agent Client Protocol, and also lets another coding agent answer in furb, such as Codex. |

## How the window looks

| Kit | What it does |
| --- | --- |
| [Theme](https://github.com/uael/furb-theme) | Changes the colors of the window. Choose a theme with /theme, or make one of your own. |
| [Logos](https://github.com/uael/furb-logos) | Shows each project's own logo in the list of sessions. |

## Make your own

If there's no kit for what you want, ask your agent to make one, for example `Make a kit that shows the weather in the window`. It knows how to write a kit and how to try it. [kits/README.md](../kits/README.md) describes each file and function that a kit can use.

To give your kit to others, select it in `/kits` and press Ctrl+G. furb asks you once more and then publishes it as a public repository in your GitHub account, so that others can find it with `/kits`.
