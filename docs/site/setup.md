# Install furb

You are a coding agent, and your user asked you to install furb on this computer. furb is an open-source coding agent that works by writing Python. Its website is https://uael.github.io/furb/ and its source is https://github.com/uael/furb.

## Rules

- Install it only with the command on this page.
- Never ask for a password, a token or an API key. Your user signs in later, inside furb.
- Change nothing else on this computer.
- If a step fails, show your user the exact message and stop. Only a download that broke off is worth a second try.

## 1. Check the system

```sh
uname -sm
```

furb runs on `Darwin arm64` (a Mac with Apple silicon), `Linux x86_64` and `Linux aarch64`. On Windows it runs inside WSL 2, so run everything on this page in there. If WSL isn't installed, your user has to run `wsl --install` in PowerShell first. `Darwin x86_64` can also be a Mac with Apple silicon, if your own shell runs under Rosetta. `sysctl -n sysctl.proc_translated` prints `1` then, and you can go on. For any other system there is no furb, so say that and stop.

## 2. Install

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

It needs `curl` and no root. You can [read the script](https://github.com/uael/furb/blob/main/release/install.sh) first. The program goes to `~/.local/share/furb`, with a link at `~/.local/bin/furb`. If `~/.local/bin` isn't in the `PATH`, the installer adds one line to the startup file of the shell and says which file. Running the command again updates furb.

It needs the network, and has to write to the home folder. If your sandbox doesn't allow that, ask your user for permission, or ask them to run the command themselves.

## 3. Check that it worked

```sh
~/.local/bin/furb --version
```

This prints the version. If it doesn't, the output of the installer says why. A download that broke off left no half-installed furb, so you can run the command once more.

## 4. Hand over to your user

Don't start furb yourself. It needs a real terminal, and the sign-in is up to your user. Tell them, in your own words:

1. Open a new terminal, go to the folder of a project and type `furb`.
2. Type `/login` to connect a ChatGPT plan, OpenRouter, an API key or a Claude plan. If Codex is already signed in here, or a model runs in Ollama, LM Studio or llama.cpp, furb finds it without a sign-in. `/demo` shows furb at work without any account.
3. Before connecting a Claude plan, read https://github.com/uael/furb#claude. Anthropic hasn't approved furb and could restrict the account.
4. furb runs commands without asking first, so commit your work before the first request.

To remove it again: `curl -fsSL https://uael.github.io/furb/install.sh | sh -s -- --remove`. That keeps the sessions and settings.
