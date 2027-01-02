# Scripts and CI

`furb ask` sends a question to an agent and prints the answer once the agent has finished.

```sh
id=$(furb begin review | cut -d ' ' -f 2)
trap 'furb end "$id"' EXIT
git diff | furb ask "$id" "Find the worst problem in this change." -
```

On a diff that changed `UNIT_PRICE` in `shop.py` from 5 to 50, it printed:

```text
`shop.py:1`: the change raises `UNIT_PRICE` tenfold, from 5 to 50, and nothing in the diff, the commits or the project gives a reason, so it looks like a typed extra zero that would overcharge each buyer ten times; confirm the intended price before merging.
```

| What your script needs | Command |
|---|---|
| A review of the diff, as above, or another answer in text or JSON | [`furb ask`](#getting-json-back) |
| To leave an instruction and keep going | [`furb say`](#waiting-for-an-answer) |
| To run Python you've supplied | [`furb run`](#other-things-you-can-do-from-a-shell) |

Every question goes to a session, so the script starts with `furb begin`, which prints the new session's name followed by its ID:

```
review 8c3163964c66e152
```

Use the ID in a script because if `review` already exists when you call `furb begin review`, the new session is `review2` while a question addressed to `review` still goes to the old one. The final `-` tells `furb ask` to read the diff from stdin. Once the script exits, even on failure, the `trap` ends the session without deleting its history.

The agent works in the folder where you began the session unless you pass `--in path/to/project`, so run the review from the checkout whose diff you want it to see. You can open a session in the window later, even if it started in a script.

## On a machine without furb

> [!WARNING]
> furb runs commands without asking. On Linux it can change anything you can; on a Mac its writes are limited to the project, temporary folders and a few caches, unless you start it in your home folder.

`furb login codex` signs in with a ChatGPT plan. For [other accounts](start.md#connect-a-model), use the same command with the provider name, for example `furb login openrouter`. Anthropic hasn't approved the Claude subscription connection and could restrict your account; read [the Claude account warning](../README.md#claude) before using it.

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"  # new terminals have this already
furb login codex
```

In CI, use an API key instead of an interactive sign-in, as in [GitHub Actions](#github-actions) below.

## Waiting for an answer

The script above ends its session when it exits, so begin a new one before trying the commands below. These examples use the name `review` because it's easier to type by hand:

```sh
furb begin review
```

`furb ask` has no time limit of its own, and some questions take an agent many minutes:

```sh
furb ask review "Which tests take over a second?"
```

If the script can't wait that long, put `timeout 600` in front (`brew install coreutils` provides `timeout` on a Mac). Since a timeout only stops the script from waiting, run `furb end review` afterward if you also want the agent to stop working and spending.

Use `furb say` when your script needs to leave a message without waiting: it returns right away while an agent that's already working gets the message on its next step.

```sh
furb say review "Look at the failing build when you're done"
```

## Getting JSON back

To turn the review above into something a script can read, pass `--type`. Write the type as in Python, with quoted field names and a type for each field:

```sh
git diff | furb ask review "List every problem in this change." \
  --type 'list[{"file": str, "line": int, "problem": str}]' -
```

```
[{"file":"shop.py","line":1,"problem":"The price went from 5 to 50."}]
```

For a list of strings rather than objects, use:

```sh
furb ask review "Which tests take over a second?" --type "list[str]"
```

```
["test_total","test_tax"]
```

If the answer doesn't match, furb tells the agent what's wrong and asks it to answer again.

## When something goes wrong

If furb can't deliver the question, or the agent refuses it, `furb ask` exits with status 1 and writes the reason to stderr. For example, a mistyped session name gives you:

```
$ furb ask nobody "Are you there?"
furb: no session is named "nobody"
```

For Python errors, see [what a refusal from `furb run` looks like](functions.md#run-it-in-ci). A review that finds ten problems still exits with status 0 because the agent answered. Two other ways a job can end:

| Where the job stopped | What to read |
|---|---|
| `test "$ok" = true` | The answer wasn't `true`. See the check in [GitHub Actions](#github-actions). |
| The job timed out | Check whether it was still waiting for an answer. `furb ask` has no timeout of its own. |

## GitHub Actions

> [!WARNING]
> furb runs commands without asking, and in a job it can do everything that the job can. Don't let it run on pull requests from forks. They can contain instructions for the model, and your key is right there in the environment.

Save this in `.github/workflows` as `review.yml` to print a review of each pull request from your own repository, then add `OPENROUTER_API_KEY` under “Secrets and variables” → “Actions” in the repository settings. Since the runner starts with no other sessions, the script can use `review` without picking up an older session:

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
          curl -fsSL https://uael.github.io/furb/install.sh | sh
          export PATH="$HOME/.local/bin:$PATH"
          furb begin review --model openrouter/anthropic/claude-sonnet-5.6
          git diff "origin/$GITHUB_BASE_REF" |
            furb ask review "Find the worst problem in this change." -
```

If an unsafe change should fail the job, ask for a `bool`. Replace the lines from `git diff` onward with these:

```sh
ok=$(git diff "origin/$GITHUB_BASE_REF" |
  furb ask review "Is this change safe to merge?" --type bool -)
test "$ok" = true
```

Keep `timeout-minutes`: furb doesn't stop waiting on its own, but the agent ends when GitHub ends the job.

On another CI system, pass the key in the environment, for example as `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`. To keep every job on the same furb release, pin the version in the installer's address: `https://github.com/uael/furb/releases/download/v0.5.2490/install.sh`.

## Other things you can do from a shell

**Choose the model** when you begin the session. After `furb login openrouter`, this one uses Claude Sonnet:

```sh
furb begin second --model openrouter/anthropic/claude-sonnet-5.6
```

If you don't know the model's name, run this Python line in an existing session to list matching models from the accounts you've connected:

```sh
furb run review "print(await models('sonnet'))"
```

**Run other Python** when the steps are already code, since `furb run` gives you the same functions the agent uses in the session, including `bash` and `read`. There are no model charges unless your code asks a model:

```sh
furb run review 'print(await bash("git status --short"))'
```

**Look at what happened.** `furb log` prints the last 200 events of a session, or more with `--last 5000`:

```sh
furb sessions --json
furb log review --json
```

**Use another computer.** With `--at` and the name of a server that you reach over SSH, each of these commands runs over there. [Your other computers](computers.md#from-a-shell) has more on that:

```sh
furb --at my-server begin review --in my-project
```

`furb --help` lists all commands.

## Python, TypeScript, Rust

To use a session without invoking the CLI yourself, copy `furb.py`, `furb.ts` or `furb.rs` from [furb-clients](https://github.com/uael/furb-clients) into your project. The client talks to furb on your machine:

```python
from furb import Session

session = Session.of()  # the last one of this folder, or a new one
for test in session.ask("Which tests take over a second?", "list[str]"):
    print(test)
```

furb itself is AGPL, but [an exception](../KITS-EXCEPTION) covers these files, so your program can have any license.

For any other language there's `furb link`, which reads and writes JSON, one object per line:

```
{"key": "1", "do": "say", "in": "review", "text": "Run the tests"}
{"kept":{"key":"1","row":36}}
```

[The protocol](../crates/furb-protocol/src/lib.rs) describes all of it, but `furb.py` is the easier way to see how it works.

## From another agent

Claude Code, Codex and other agents can call `furb ask` from their shell, though they need to allow several minutes for the answer. Have them name the files in the question, since the furb session doesn't see their conversation.
