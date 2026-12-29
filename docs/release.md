furb is a coding agent that replies in Python. Every reply is a program, and furb starts running it while the model is still writing. The README shows [how that differs from Pi, Claude Code and code modes](https://github.com/uael/furb#how-it-differs-from-pi-claude-code-and-code-modes).

> [!WARNING]
> **furb runs commands without asking you first**, as your user. [Read this before you install it](https://github.com/uael/furb#install).

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

This works on Macs with Apple silicon, on Linux with x86-64 or ARM, and on Windows with WSL 2. [Getting started](https://github.com/uael/furb/blob/main/docs/start.md) takes you through a first task. The same line updates furb. To uninstall furb, end the line with `sh -s -- --remove`, which keeps your sessions and settings in `~/.furb`.

New since 0.5.0:

- `/remote` opens your sessions on your phone or on another computer, over your own Tailscale network. Both devices need [Tailscale](https://tailscale.com/download), signed in to the same account. You can send photos and files from there too.
- `/onboard` sets up furb with you: your accounts, the model, the sidebar and your kits, which are furb's extensions. You can leave it and go on later.
- `/import` makes a project ready for furb. The agent reads how you work there, and makes the skills and kits that you pick. It still brings over rules, MCP servers and sessions from Claude Code, Cursor and others.
- `/login` takes API keys from Anthropic, Azure and Amazon Bedrock. A key can also be a command that prints it, so it can stay in your password manager. `/logout` signs you out.
- furb tells you when there is a newer release. `/update` installs it together with newer versions of your kits, and your running work continues.
- There are fewer commands to learn. `/kits` now does what `/store`, `/uninstall` and `/publish` did, and `/update` does what `/upgrade` and `/reload` did. If you type an old name, you get the new command.
- Kits from the makers of furb are now official. `/kits` lists them first, and they install at once. Only the one for Claude first tells you what Anthropic's terms leave open. A kit from anyone else still shows you what it can do and asks.
- `/model` shows what each model costs. The sidebar can stand on the left: you choose that in `/config`.
- `furb ask` ends with an error when no model can answer. Before, a script waited until something stopped it.
- Four kits have new names, so that each has the same one everywhere. Comments is now Threads (furb-threads). Charts, Inspect and Claude are now at furb-charts, furb-inspect and furb-claude-cli. If you have one of them, it keeps working, and your next `/update` gives it the new name and keeps your settings.

Before you try it:

- furb is young. Its developer uses it every day, but few others have tried it yet.
- With an API key from Anthropic, `/login anthropic` is enough. A Claude subscription needs [a kit](https://github.com/uael/furb-claude-cli), and it's unclear whether Anthropic's terms allow that.
- We use furb with ChatGPT, OpenRouter and Claude Code. We haven't tried it with a real API key from Anthropic, OpenAI, Azure or Amazon Bedrock yet.
- `pip install furb` and `npm install @uael/furb` give you an older program of the same name. furb doesn't need it and doesn't read its files.
- If furb doesn't start, run `furb repair`. It says what is wrong and fixes what it can. If that doesn't help, please [open an issue](https://github.com/uael/furb/issues).
