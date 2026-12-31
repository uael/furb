# Scripts and CI

The `furb` command works with the same sessions as the window, so you can start something from a script and open it there later.

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
furb login codex
```

`furb login codex` signs in with a ChatGPT plan. The [other services](start.md#connect-a-model) work the same way.

## Shell

```sh
# prints a line such as: review 8c3163964c66e152
id=$(furb begin review | cut -d ' ' -f 2)

git diff | furb ask "$id" "Find the worst problem in this change." -
furb ask "$id" "Which tests take over a second?" --type "list[str]"
furb say "$id" "Look at the failing build when you're done"

# Python in the session, without asking the model
furb run "$id" 'print(await bash("git status --short"))'

# the history stays
furb end "$id"
```

Without a ChatGPT plan, add a model to the first line: `furb begin review --model openrouter/anthropic/claude-sonnet-5.6`. `furb run "$id" "print(await models('sonnet'))"` prints the names it takes.

`furb ask` waits and prints the answer. `-` is stdin. With `--type` you get JSON:

```
$ furb ask "$id" "Which tests take over a second?" --type "list[str]"
["test_total","test_tax"]
```

`furb say` returns right away. The exit code is 1 if something went wrong or the agent says it can't do it, with the reason on stderr:

```
$ furb ask nobody "Are you there?"
furb: no session is named "nobody"
```

Use the id in scripts. If there's already a `review`, `furb begin review` makes a `review2`, and `furb ask review` still talks to the old one.

`furb sessions --json` lists the sessions, `furb log review --json` prints the last 200 events of one (`--last 5000` for more).

With furb on a server you can do all of this over SSH: `furb --at my-server begin review --in my-project`. See `furb --help` for the rest.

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
          git diff "origin/$GITHUB_BASE_REF" | furb ask review "Find the worst problem in this change." -
```

Other CI systems work too, furb takes the key from the usual variable (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, ...). Keep the `timeout-minutes`, furb itself never gives up on an answer.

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
