furb is a coding agent that replies in Python. Every reply is a program, and furb starts running it while the model is still writing. The README shows [how that differs from Pi, Claude Code and code modes](https://github.com/uael/furb#how-it-differs-from-pi-claude-code-and-code-modes).

> [!WARNING]
> **furb runs commands without asking you first**, as your user. [Read this before you install it](https://github.com/uael/furb#install).

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

This works on Macs with Apple silicon, on Linux with x86-64 or ARM, and on Windows with WSL 2. [Getting started](https://github.com/uael/furb/blob/main/docs/start.md) takes you through a first task. The same line updates furb, and with `-s -- --remove` after `sh` it uninstalls it.

Before you try it:

- furb is young. Its developer works in it every day, but few others have tried it yet.
- With an API key from Anthropic, `/login anthropic` is enough. A Claude subscription needs [a separate kit](https://github.com/uael/furb-claude-cli), and it's unclear whether Anthropic's terms allow that.
- `pip install furb` and `npm install @uael/furb` give you an older program of the same name. furb doesn't need it and doesn't read its files.
- If furb doesn't start, run `furb repair`. It says what is wrong and fixes what it can. If that doesn't help, please [open an issue](https://github.com/uael/furb/issues).
