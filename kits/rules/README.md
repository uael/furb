# Rules

Gives the agent the rules in AGENTS.md and CLAUDE.md. It also tells the agent when a file that it has read changes.

<img src="window.webp" width="760" alt="The agent adds a rule about prices to AGENTS.md when asked to do so from now on.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

Put what every agent should know into `AGENTS.md`, in your project, in a folder of it or in `~/.agents/`. `AGENTS.opus.md` is only read by models with opus in their name. When you say `From now on, ...`, the agent writes the rule down itself. You can add other rule files in `/config`.
