furb is a coding agent whose every reply is a Python program, which runs while the model is still writing it. Read [what that changes](https://github.com/uael/furb#how-it-differs-from-pi-claude-code-and-code-modes), then go through [the first hour](https://github.com/uael/furb/blob/main/docs/start.md).

> [!WARNING]
> **It runs every command as your user, and asks for no approval.** [Read this before you install it](https://github.com/uael/furb#install).

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

It runs on Macs with Apple silicon, on Linux with x86-64 or ARM, and on Windows through WSL 2. The same line updates it, and with `-s -- --remove` behind `sh` it uninstalls furb.

What to know before you try it:

- This is the first release. Its maker works in it every day, and few others have tried it yet.
- Claude comes by [a kit of its own](https://github.com/uael/furb-subscription). We do not know whether the terms of Anthropic allow that for a subscription.
- `pip install furb`, `npm:@uael/furb` and [uael/furb-older](https://github.com/uael/furb-older) are an older program of the same name. This one neither needs nor reads it.
- When it does not start, `furb repair` says why and mends what it can. [Say what went wrong here](https://github.com/uael/furb/issues).
