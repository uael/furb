# Use furb from a script or a CI job

The `furb` command works on the same sessions as the window in your terminal, so you can start something in a script and open it there later. [Connect a model](start.md#connect-a-model) first. A new session takes the model that `/config` sets for new sessions, or the one that you name with `furb begin --model`.

## From a shell

```sh
# begin prints a line such as: review 8c3163964c66e152
id=$(furb begin review | cut -d ' ' -f 2)

git diff | furb ask "$id" "Find the worst problem in this change." -
furb ask "$id" "Which tests take over a second?" --type "list[str]"
furb say "$id" "Look at the failing build when you're done"

# Python that runs in the session without asking the model. This line stops everything in it
furb run "$id" "stop()"

# stops the session and keeps its history
furb end "$id"
```

`furb ask` waits for the answer and prints only that on stdout. The `-` stands for what comes in on stdin. With `--type` the answer comes as JSON in the form that you name, so the second question prints something like `["test_total","test_tax"]`. `furb say` doesn't wait, it returns once the session has your message. All of them exit with 0 if it worked. If there is no such session, if no model answers or if the agent says that it can't do what you asked, they exit with 1 and the reason is on stderr. `furb run "$id" "print(await models('sonnet'))"` finds the names that `--model` takes.

When you type by hand, the name is enough: `furb ask review "What did you change?"`. A script should use the id, because a name belongs to one session of the project, even after you end it. If there is a `review` already, `furb begin review` starts `review2`, while `furb ask review` still goes to the first.

`furb sessions --json` lists the sessions on this machine. `furb log review --json` prints the last 200 events of one, a JSON object on each line, and `--last 5000` goes further back. Every command also works on another machine over SSH, where furb has to be installed too: `furb --at my-server begin review --in my-project`. A relative folder there starts in your home folder on that machine. `furb --help` shows the rest.

## In a CI job

> [!WARNING]
> furb runs commands without asking, with everything that the job may do. Run it only on changes from people you trust, so not on pull requests from forks: a change can contain instructions for the model, and your key is in the same environment.

Put the key for your model into the environment, under the name that its provider uses, such as `OPENROUTER_API_KEY` or `OPENAI_API_KEY`. You don't have to sign in. Name the model when you begin the session. This workflow for GitHub Actions reviews the pull requests that come from the repository itself:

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

The answer is in the log of the job. A fresh runner has no older `review`, so the name is enough here.

If no model can answer, for example because the key is wrong, the reason appears on stderr right away, but furb keeps trying. It doesn't limit how long a model works on your question either. So limit the job with `timeout-minutes`, and set a spending limit for the key at your provider.

`latest` installs the newest release. To stay on one, put its number into the address, such as `https://github.com/uael/furb/releases/download/v0.5.0/install.sh`. That file installs this one release and refuses an archive whose SHA-256 isn't the one written in it.

## From a program

[furb-clients](https://github.com/uael/furb-clients) has one file each for Python, TypeScript and Rust: `furb.py`, `furb.ts` and `furb.rs`. Copy the one you need next to your code. It starts the `furb` on your machine, so install that too. Your program keeps its own license, because [an exception](../KITS-EXCEPTION) to furb's AGPL covers these three files:

```python
from furb import Session

session = Session.of()  # the last one of this folder, or a new one
for test in session.ask("Which tests take over a second?", "list[str]"):
    print(test)
```

In another language, start `furb link`. It takes a line of JSON for each thing you want and prints one for each thing that happens. For example, `{"key": "1", "do": "say", "in": "review", "text": "Run the tests"}` sends a message, and `{"kept":{"key":"1","row":36}}` comes back once the session has it. [The protocol](../crates/furb-protocol/src/lib.rs) describes them all, and the Python client is the shortest example.

## If you are an agent

- You need nothing but your shell. Give `furb ask` the whole task, with the paths, what counts as done and the form of the answer.
- furb runs commands without asking, with the rights of the user. Don't ask it to do what you may not do yourself.
- The session knows what was said in it before, and a person can open it and read along.
- An answer can take minutes. Give the call a long timeout. If you can't wait that long, send the task with `furb say`. Later, ask for the result, for example with `furb ask "$id" "Is the task done, and what came out?"`.

## What to read next

[Getting started](start.md) takes you through the same sessions in the window, where you see what your script began and can step in. [Kits](kits.md) lists what else furb can do, such as starting work at a time that you name.
