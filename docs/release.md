The biggest change in this release is that your computers now work together. You can open your sessions on your phone, start work on another machine from your laptop, and use the local models that run over there. Several agents at once are easier to follow, and on a Mac they can no longer write wherever they like. That last one can affect you, so if you already use furb, begin with the next part.

## If you have 0.5.0

Run the install command at the end of this page. If your furb already has `/update`, that does the same, and anything that's running goes on meanwhile. Then check these:

- **On a Mac, agents only write to your project, the temporary folders and a few caches.** That includes the commands they start, so a build that puts its output somewhere else will fail at first. furb then asks you, and you can allow the place for this project or everywhere. If you know the folder already, add it to "Where agents may write" in `/config`. To get the old behavior back, add `/` there. A list that you made yourself stays as it is.
- **When a provider's safety check stops the same reply twice, furb asks another model for it.** That model then reads the whole session, and it can belong to another provider that you're signed in to. furb tries the fallback models that you set in `/config`, or else one that isn't more expensive, and your own model goes on after that reply. If you don't want this, turn off "Switch models if a reply is blocked" there.
- **Some commands have moved.** `/store`, `/uninstall` and `/publish` are now part of `/kits`, `/upgrade` and `/reload` are part of `/update`, and `/remote` is called `/fleet`. The old names still work.
- **Four kits have new names.** Comments is called [Threads](https://github.com/uael/furb-threads) now, and Charts, Inspect and Claude are `furb-charts`, `furb-inspect` and `furb-claude-cli`. `/update` renames them for you and keeps your settings.

## Your phone and your other computers

Type `/fleet` and scan the code with your phone, and your sessions open in its browser. Type `/fleet` on a second computer as well, and each of the two shows the sessions of both. You can begin a session over there with the account that you're signed in to here, have an agent run your tests on it, or talk to a model in its Ollama from your laptop. All of it goes through Tailscale, which you need on each device, and [this page](https://github.com/uael/furb/blob/main/docs/computers.md) shows how to set everything up.

## Several agents at once

The sidebar now has a card for each folder, with the branch, what changed since the last commit, and who's waiting for you. Open a card to see the agents in it. You can have the sidebar on the left or on the right, or hide it.

When an agent has a question while you're typing, it no longer takes the message box away from you. The question waits in a row above, and when you've answered it, you're back in your draft.

## Functions that furb keeps

The model writes small functions for its own work, and most of them are gone when the session ends. Now, when it has used the same function in at least four replies, furb waits for a quiet moment and has the model decide whether a later session could use it. If so, the model saves it for this project or for all of yours, and you see a line about it with an undo. This is brand new, so there are no measurements yet of how much it helps.

## Fixed

- big sessions open faster. One of 1.2 GB took 2.3 s and takes 0.3 s now
- a session survives when you rename or move the folder of its project
- agents with the same name in two worktrees of a repository no longer get mixed up
- `furb ask` no longer hangs when no model can answer

## Also new

- `/onboard` takes you through the whole setup: account, model, sidebar, kits, your phone and your other computers
- `/login` takes API keys for Anthropic, OpenAI, Azure and Amazon Bedrock, or a command that prints the key, for example from your password manager. None of these four has been tested against the real service yet, so please [say how it went](https://github.com/uael/furb/issues). `/logout` is new as well
- `/import` can have the agent read how you work in a project, and write skills and kits for it
- rules for a single model go into a file with its name, such as `AGENTS.opus.md` next to your `AGENTS.md`
- rules and skills that you wrote for Pi or OpenCode are read, as those for Claude Code and Codex already were
- Ctrl+F without a word lists everything that you wrote in the session
- `furb update` in a shell does the same as `/update`
- there's a new default theme, Lilac, and `/theme` has the others

## Known problems

- A Claude subscription works through [a kit](https://github.com/uael/furb-claude-cli) that Anthropic hasn't approved, and it could restrict your account. [Read this first](https://github.com/uael/furb#claude).
- If furb doesn't start, try `furb repair`, which says what's wrong and fixes what it can.
- `pip install furb` and `npm install @uael/furb` don't install this program.

## If you're new here

furb is an open-source coding agent. When you like how it did something, it can write a Python function that does it that way from then on, and when you miss something in furb itself, it can add that too. The [README](https://github.com/uael/furb#readme) shows both on real bugs.

> [!WARNING]
> **furb runs commands without asking you first**, as your user. [Read this before you install it](https://github.com/uael/furb#install).

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

That's for Linux, WSL 2 and Macs with Apple silicon. The command runs the installer of the latest release, and you can [check first that GitHub built it](https://github.com/uael/furb/blob/main/docs/start.md#check-the-install-script). To remove furb again, put `-s -- --remove` behind the `sh`. Your sessions stay in `~/.furb` then, unless you say `--remove-all`, which asks you first.
