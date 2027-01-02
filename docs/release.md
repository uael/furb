furb is an open-source coding agent, like Claude Code, Codex or Pi. When you like how it fixed a bug, tell it to do every bug this way, and it writes a function for that and uses it from then on. When you miss something in furb itself, ask for that too. The [README](https://github.com/uael/furb#readme) shows both, and compares furb with Pi on 26 feature requests.

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

This is for Linux, Macs with Apple silicon and WSL 2, and the same command updates furb. With `sh -s -- --remove` at the end it uninstalls furb but leaves your sessions, which are in `~/.furb`. `--remove-all` takes those too, after a question. What it runs is the installer of the latest release, and you can [check that GitHub built it](https://github.com/uael/furb/blob/main/docs/start.md#check-the-install-script).

> [!WARNING]
> **furb runs commands without asking you first**, as your user. [Read this before you install it](https://github.com/uael/furb#install).

## If you have 0.5.0

Run `/update` in furb, or the command above. Work that's running goes on.

- **On a Mac, agents can no longer write everywhere.** They and every command they run write only to the project folder and a few caches, and for any other place furb asks you once. If a build of yours writes somewhere else, add that folder to "Where agents may write" in `/config`. `/` there lifts the limit, and a list that you made yourself stays as it is.
- **If a provider's safety check stops the same reply twice, furb hands it to another model**, which then reads the whole session. You can switch this off in `/config`.
- **Some commands moved.** `/store`, `/uninstall` and `/publish` are part of `/kits` now, `/upgrade` and `/reload` are part of `/update`, and `/remote` is `/fleet`. The old names still work.
- **Four kits have new names.** Comments is now [Threads](https://github.com/uael/furb-threads), and Charts, Inspect and Claude are `furb-charts`, `furb-inspect` and `furb-claude-cli`. `/update` renames them and keeps your settings.

## Your phone and your other computers

`/fleet` opens your sessions on your phone. Run it on a second computer too, and the sessions of both are in one list. You can start work over there with the account that you signed in to here, use its local models in a session on your laptop, and your agents can build or test on it. It goes through Tailscale, without SSH. [How to set it up](https://github.com/uael/furb/blob/main/docs/computers.md)

## Several agents at once

The sidebar has a card for each folder, with its branch, what changed since the last commit and who needs you. Open one to see its agents. It can be on the left, on the right or hidden.

A question from an agent no longer interrupts what you're typing. It waits in one row, and your draft comes back after the answer.

## Functions that furb keeps

The model writes small functions for its own work all the time. When it has called one in four replies or more, furb looks in the next break whether a later session could use it. If so, it saves the function for this project or for all of yours and shows you a line with an undo. This is brand new, so how much it helps hasn't been measured.

## Also new

- `/onboard`, a guided setup: account, model, sidebar, kits, your phone and your other computers
- `/login` with API keys for Anthropic, Azure and Amazon Bedrock, or with a command that prints the key, for example from your password manager. `/logout` signs out
- `/import` can have the agent read how you work in a project, and write skills and kits for it
- rules for one model go into a file with its name, such as `AGENTS.opus.md` next to your `AGENTS.md`
- rules and skills that you wrote for Pi or OpenCode are read, like those for Claude Code and Codex
- Ctrl+F with nothing typed lists everything you wrote in the session
- a new default theme, Lilac. `/theme` has the others

Changed and fixed:

- `/update` also updates furb itself, and `furb update` does the same in a shell
- big sessions open faster. One of 1.2 GB took 2.3 s and takes 0.3 s now
- sessions survive when you rename or move the project folder
- agents with the same name in two worktrees of a repository no longer get mixed up
- `furb ask` no longer hangs when no model can answer

## Known problems

- furb is young, and so far it has been used with ChatGPT, OpenRouter and Claude Code. API keys from Anthropic, OpenAI, Azure and Bedrock are untested against the real services. If you use one, please [say how it went](https://github.com/uael/furb/issues).
- A Claude subscription works through [a kit](https://github.com/uael/furb-claude-cli) that Anthropic hasn't approved. [Read this first](https://github.com/uael/furb#claude).
- `pip install furb` and `npm install @uael/furb` don't install this program. Use the line at the top of this page.
- If furb doesn't start, try `furb repair`. It says what's wrong and fixes what it can.
