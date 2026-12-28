# Use furb from a script or a CI job

Everything that the window does goes through a session, and your shell reaches the same sessions. You can start something in a script and open it in the window later.

## From a shell

```sh
furb begin review          # a session of this name in this folder, with no window
git diff | furb ask review "Find the worst problem in this change." -
furb ask review "Which test is the slowest?" --type "list[str]"
furb say review "Look at the failing build when you're done"
furb run review "stop()"   # Python that runs in the session without asking the model. This line stops everything in it
furb end review
```

`furb ask` waits for the answer and prints nothing else. The `-` stands for what comes in on stdin. With `--type` the answer has the form that you name, so your script can rely on it. `furb say` doesn't wait: it returns once the session has your message. All of them exit with 0 if it worked, and otherwise say on stderr why it didn't.

`furb sessions --json` lists the sessions on this machine. `furb log review --json` prints the last 200 rows of one, each on a line, and `--last 5000` goes further back. With `--at my-server` each command runs on another machine over SSH, where furb has to be installed too. `furb --help` shows the rest.

## In a CI job

Put the key for your model into the environment, under the name that its provider uses, such as `OPENROUTER_API_KEY` or `OPENAI_API_KEY`. You don't have to sign in. Name the model when you begin the session. For GitHub Actions a step looks like this:

```yaml
- env:
    OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
  run: |
    curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
    furb begin review --model openrouter/anthropic/claude-sonnet-5.6
    git diff origin/main | furb ask review "Find the worst problem in this change." -
```

If no model can answer, for example because the key is wrong, you see the reason on stderr right away, and `furb ask` gives up after five minutes.

> [!WARNING]
> furb runs commands without asking, with everything that the job may do. Don't run it on pull requests from strangers: a change can contain instructions for the model, and your key is in the same environment.

## From a program

[furb-clients](https://github.com/uael/furb-clients) has one file each for Python, TypeScript and Rust. Copy the one you need next to your code, which keeps its own license:

```python
from furb import Session

session = Session.of()  # the last one of this folder, or a new one
for test in session.ask("Which tests take over a second?", "list[str]"):
    print(test)
```

In another language, start `furb link`. It takes a line of JSON for each thing you want and prints one for each thing that happens. [The protocol](../crates/furb-protocol/src/lib.rs) describes them all, and the Python client is the shortest example.

## If you are an agent

- You need nothing but your shell. Give `furb ask` the whole task, with the paths, what counts as done and the form of the answer.
- furb runs commands without asking, with the rights of the user. Don't hand on anything that you may not do yourself.
- The session knows what was said in it before, and a person can open it and read along.
- An answer can take minutes. Give the call a long timeout, or use `furb say` and read the result later with `furb log`.
