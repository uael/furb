# Scripts and CI

You can also use furb from a shell script or a CI job, with the `furb` command. It works with the same sessions as the window, so you can start one from a script and open it in the window later.

If the machine doesn't have furb yet, install it and sign in:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"  # new terminals have this already
furb login codex
```

`furb login codex` is for a ChatGPT plan. The [other services](start.md#connect-a-model) work the same way, for example `furb login openrouter`. In CI you use an API key instead, see [GitHub Actions](#github-actions).

## Ask a question

Start a session first and give it a name:

```sh
furb begin review
```

This prints the name and an id:

```
review 8c3163964c66e152
```

Then ask it something:

```sh
furb ask review "Which tests take over a second?"
```

This waits until the agent is done and prints the answer.

To send a file or the output of another command along, add `-` and pipe it in:

```sh
git diff | furb ask review "Find the worst problem in this change." -
```

### Get the answer as JSON

If your script has to work with the answer, use `--type` to say what you want back:

```sh
furb ask review "Which tests take over a second?" --type "list[str]"
```

```
["test_total","test_tax"]
```

### Send a message without waiting

```sh
furb say review "Look at the failing build when you're done"
```

This returns right away, and the agent gets the message even if it's in the middle of something.

### Run Python in the session

You can run some code in the session yourself. The model isn't asked and you don't pay for anything:

```sh
furb run review 'print(await bash("git status --short"))'
```

### Use another model

Pass `--model` when you start the session. After `furb login openrouter` this one uses Claude Sonnet:

```sh
furb begin review --model openrouter/anthropic/claude-sonnet-5.6
```

To look up the name of a model, run this in any session:

```sh
furb run review "print(await models('sonnet'))"
```

### Use the id in scripts

If there's already a session called `review`, `furb begin review` starts a second one and calls it `review2`. `furb ask review` would then still go to the first one. Keep the id in a variable and this can't happen:

```sh
id=$(furb begin review | cut -d ' ' -f 2)
git diff | furb ask "$id" "Find the worst problem in this change." -
furb end "$id"
```

`furb end` ends the session but keeps its history.

### Errors

The exit code is 1 if something went wrong, or if the agent says that it can't do what you asked. The reason is printed to stderr:

```
$ furb ask nobody "Are you there?"
furb: no session is named "nobody"
```

### List sessions and read their history

```sh
furb sessions --json
furb log review --json
```

`furb log` prints the last 200 events. Add `--last 5000` if you need more.

### On another machine

If furb is installed on a server you can reach over SSH, put `--at` and the name of the server in front:

```sh
furb --at my-server begin review --in my-project
```

`furb --help` lists all the commands.

## GitHub Actions

> [!WARNING]
> furb runs commands without asking, with everything the job may do. Don't run it on pull requests from forks: they can contain instructions for the model, and your key is right there in the environment.

This one reviews the pull requests from your own repository. The answer is in the log of the job.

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
          git diff "origin/$GITHUB_BASE_REF" |
            furb ask review "Find the worst problem in this change." -
```

The machine is a new one each time, so the name `review` is always free there. Other CI systems work too, furb takes the key from the usual variable (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, ...). Keep the `timeout-minutes`, furb itself never gives up on an answer.

To pin a version, put it into the address: `https://github.com/uael/furb/releases/download/v0.5.0/install.sh`.

## Python, TypeScript, Rust

Copy `furb.py`, `furb.ts` or `furb.rs` from [furb-clients](https://github.com/uael/furb-clients) into your project. They start the `furb` on your machine.

```python
from furb import Session

session = Session.of()  # the last one of this folder, or a new one
for test in session.ask("Which tests take over a second?", "list[str]"):
    print(test)
```

furb is AGPL, but [there's an exception](../KITS-EXCEPTION) for these files, so your program can have any license.

For other languages there's `furb link`, which speaks JSON lines on stdin and stdout:

```
{"key": "1", "do": "say", "in": "review", "text": "Run the tests"}
{"kept":{"key":"1","row":36}}
```

It's all in [the protocol](../crates/furb-protocol/src/lib.rs), but `furb.py` is easier to read.

## Claude Code, Codex and others

They can call `furb ask` from their shell. Give it a long timeout. The session doesn't see their conversation, so the question has to name the files.
