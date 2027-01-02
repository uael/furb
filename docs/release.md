furb is an open-source coding agent, like Claude Code or Pi. If you want every bug fixed with a failing test first, or your open pull requests in a list beside the chat, say so. furb writes that as Python, adds it to itself, and still has it in your next session. The [README](https://github.com/uael/furb#readme) shows it on a real bug, and compares furb with Pi on 26 tasks.

> [!WARNING]
> **furb runs commands without asking you first**, as your user. [Read this before you install it](https://github.com/uael/furb#install).

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

Linux, Macs with Apple silicon, WSL 2. Run it again to update. `sh -s -- --remove` at the end uninstalls furb but not your sessions, which are in `~/.furb`. With `--remove-all` those go too, after a question. The command runs the installer of the latest release, which has a build attestation now. [Here's how to check it](https://github.com/uael/furb/blob/main/docs/start.md#check-the-install-script).

## Sessions on your phone

`/fleet` opens your sessions in a browser, on your phone or another computer. It goes through [Tailscale](https://tailscale.com/download), so you need that on both, with the same account. With the kit [Dictation](https://github.com/uael/furb-dictation) you can speak there too.

## Your other computers

Install furb on a second Mac or Linux machine, run `/fleet` on both, and each finds the other. This goes through Tailscale as well, and you don't need SSH. The sessions of both are then in one list. To start one over there, pick the machine next to the folder before you write your first message, or type `/new @NAME`. It can use the Claude or ChatGPT account that you signed in to here, so you don't have to sign in over there. The request goes through this machine, which has to stay on. Agents can use the other machine too: they send it the files as they are now, and what an agent changes there comes back as a commit. A model that runs there in Ollama, LM Studio or llama.cpp is in the list of F2, as `NAME/qwen3:8b`, and you can use it in a session here.

Your settings are the same on all of them, and kits that you made yourself come along with their files. If you change one setting on two computers, the newer change counts. Accounts, keys, memory and the folders where agents may write stay on each computer. If a setting should differ on one, name it there in `/config` under "Settings for this computer alone".

In `/config` of a computer, "Lend local models" and "Sessions from your other machines" turn off either one.

## Agents that stay in the project (Mac only)

Agents, and every command they run, write only to the project folder and a few caches. For any other place they ask you once. The list is "Where agents may write" in `/config`. Add `/` there to lift the limit. A list that you made yourself stays as it is.

## Fewer commands

`/store`, `/uninstall` and `/publish` are all part of `/kits` now, and `/upgrade` and `/reload` of `/update`. `/remote` is `/fleet`. The old names still work.

## Also new since 0.5.0

- `/login` with API keys for Anthropic, Azure and Amazon Bedrock, or with a command that prints the key (e.g. from your password manager)
- `/logout`
- `/onboard`, a guided setup: your phone and other computers, account, model, sidebar, and kits
- the sidebar has a card for each folder, with its branch, what changed since the last commit and who needs you. Open one to see its agents. It can be on the left, on the right or hidden
- a question from an agent no longer interrupts what you're typing. It waits in one row and your draft comes back after the answer
- there's a new default theme, Lilac. `/theme` has the others
- Ctrl+F with nothing typed lists everything you wrote in the session
- rules and skills you wrote for Pi or OpenCode are read, like those for Claude Code and Codex
- rules for one model go into a file with its name, e.g. `AGENTS.opus.md` next to your `AGENTS.md`. Only that model reads it
- agents with the same name in two worktrees of a repository no longer get mixed up
- `/import` can have the agent read how you work in a project and write skills and kits (= extensions) for it
- `/update` also updates furb itself, and running work keeps running. `furb update` does the same in a shell
- big sessions open faster (a session of 1.2 GB took 2.3 s and takes 0.3 s now)
- sessions survive when you rename or move the project folder
- fixed: `furb ask` hung when no model could answer
- if a provider's safety check stops the same reply twice, furb hands it to another model, which reads the whole session again (you can switch this off in `/config`)
- Comments is now [Threads](https://github.com/uael/furb-threads). `/update` renames it, and moves Charts, Inspect and Claude to `furb-charts`, `furb-inspect` and `furb-claude-cli`. Settings are kept.

## Known problems

- furb is young, and so far it has been used with ChatGPT, OpenRouter and Claude Code. API keys from Anthropic, OpenAI, Azure and Bedrock are untested against the real services. If you use one, please [say how it went](https://github.com/uael/furb/issues).
- A Claude subscription works through [a kit](https://github.com/uael/furb-claude-cli) that Anthropic hasn't approved. [Read this first](https://github.com/uael/furb#claude).
- `pip install furb` and `npm install @uael/furb` don't install this program. Use the line at the top of this page.
- If furb doesn't start, try `furb repair`. It says what's wrong and fixes what it can.
