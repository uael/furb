# Use furb from a script or a CI job

With the `furb` command a script can use the same sessions as the window in your terminal, so you can let it start something and open that there later. On your own machine, install furb first:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

Then open a new terminal and sign in once, for example with `furb login codex` if you have a ChatGPT plan. [Connect a model](start.md#connect-a-model) lists the other services.

## From a shell

With a ChatGPT plan you can run this as it stands. Otherwise name a model in the first line, such as `furb begin review --model openrouter/anthropic/claude-sonnet-5.6`, or first set one for all new sessions with `/config` in the window:

```sh
# begin prints a line such as: review 8c3163964c66e152
id=$(furb begin review | cut -d ' ' -f 2)

git diff | furb ask "$id" "Find the worst problem in this change." -
furb ask "$id" "Which tests take over a second?" --type "list[str]"
furb say "$id" "Look at the failing build when you're done"

# Python that runs in the session without asking the model. This line stops what it is doing right now
furb run "$id" "stop()"

# stops the session and keeps its history
furb end "$id"
```

`furb ask` waits for the answer and prints only that on stdout. The `-` stands for what comes in on stdin. If you want to go on working with the answer in your script, say with `--type` what it should be, and you get it as JSON:

```
$ furb ask "$id" "Which tests take over a second?" --type "list[str]"
["test_total","test_tax"]
```

`furb say` doesn't wait, it returns once the session has your message. All of them exit with 0 if it worked. If there's no such session, if no model answers or if the agent says that it can't do what you asked, they exit with 1 and you find the reason on stderr:

```
$ furb ask nobody "Are you there?"
furb: no session is named "nobody"
```

To see the names that `--model` takes, run `furb run "$id" "print(await models('sonnet'))"`. That asks no model, so you can use any session for it.

The script above uses the id, because a name belongs to one session of the project, even after you end it. If there is a `review` already, `furb begin review` starts `review2`, while `furb ask review` still goes to the first. When you type by hand, the name is usually enough.

`furb sessions --json` lists the sessions on this machine. `furb log review --json` prints the last 200 events of one, a JSON object on each line, and with `--last 5000` you get more of them.

Every command also works on another machine over SSH, if furb is installed there: `furb --at my-server begin review --in my-project`. The folder is then looked for in your home folder on that machine. `furb --help` shows the rest.

## In a CI job

> [!WARNING]
> furb runs commands without asking, with everything that the job may do. Only run it on changes from people you trust. A pull request from a fork can contain instructions for the model, and your key is in the same environment.

You don't have to sign in here. Put the key for your model into the environment, under the name that its provider uses, such as `OPENROUTER_API_KEY` or `OPENAI_API_KEY`, and name the model when you begin the session. This workflow for GitHub Actions reviews the pull requests that come from the repository itself:

```yaml
on: pull_request

jobs:
  review:
    # not for pull requests from forks
    if: github.event.pull_request.head.repo.full_name == github.repository
    runs-on: ubuntu-latest
    timeout-minutes: 15
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0  # otherwise the base branch is missing
          persist-credentials: false  # keeps the job's token out of the checkout
      - env:
          OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
        run: |
          curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
          export PATH="$HOME/.local/bin:$PATH"
          furb begin review --model openrouter/anthropic/claude-sonnet-5.6
          git diff "origin/$GITHUB_BASE_REF" | furb ask review "Find the worst problem in this change." -
```

You find the answer in the log of the job.

Limit the job with `timeout-minutes`, because furb lets a model work on your question as long as it needs, and set a spending limit for the key at your provider. If the provider is down, `furb ask` gives up after five minutes, and with a wrong key within seconds.

`latest` installs the newest release. If you want to stay on one, put its number into the address, such as `https://github.com/uael/furb/releases/download/v0.5.0/install.sh`. That script installs only this release, and refuses an archive if its SHA-256 isn't the one written in the script.

## From a program

There is a client for Python, TypeScript and Rust in [furb-clients](https://github.com/uael/furb-clients), and each is a single file that you copy next to your code: `furb.py`, `furb.ts` or `furb.rs`. It starts the `furb` on your machine, so you have to install that too.

```python
from furb import Session

session = Session.of()  # the last one of this folder, or a new one
for test in session.ask("Which tests take over a second?", "list[str]"):
    print(test)
```

furb is under the AGPL, but your program keeps its own license, because [an exception](../KITS-EXCEPTION) covers these three files.

In another language, start `furb link`. You write a line of JSON for each thing you want, and it prints one for each thing that happens. The first line here sends a message, and the second comes back once the session has it:

```
{"key": "1", "do": "say", "in": "review", "text": "Run the tests"}
{"kept":{"key":"1","row":36}}
```

[The protocol](../crates/furb-protocol/src/lib.rs) describes them all, and the Python client is the shortest example.

## From another agent

Claude Code, Codex and other agents that have a shell can use these commands too. An answer can take minutes, so their call needs a long timeout. The session only knows what was said in it, so the question has to name the files. And furb doesn't ask before it runs a command, even where the other agent would have asked you.

## What to read next

[Getting started](start.md) goes through the same sessions in the window, where you can see what your script began and step in. If your script should start at a certain time, look at Schedule in [the kits](kits.md).
