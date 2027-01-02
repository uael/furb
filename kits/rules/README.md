# Rules

Gives the agent the rules in AGENTS.md and CLAUDE.md. It also tells the agent when a file that it has read changes.

<img src="window.webp" width="760" alt="The agent adds a rule about prices to AGENTS.md when asked to do so from now on.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

Put what every agent should know into `AGENTS.md`, in your project, in a folder of it or in `~/.agents/`. `AGENTS.opus.md` is read by the models with opus in their name alone. Say `From now on, ...` and the agent writes the rule down itself. `/config` adds other rule files.
