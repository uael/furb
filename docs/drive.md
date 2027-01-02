# Scripts and CI

`furb ask` sends a question to an agent, waits until it's done, and prints the answer. So you can use it in a script like any other command, for example to have your changes reviewed before you commit them:

```sh
id=$(furb begin review | cut -d ' ' -f 2)
trap 'furb end "$id"' EXIT
git diff | furb ask "$id" "Find the worst problem in this change." -
```

The first line begins a session, because every question needs one to go to. `furb begin` prints the name of the session and its id:

```
review 8c3163964c66e152
```

Use the id in a script and not the name. If you already have a session called `review`, the new one is called `review2`, and a question to `review` would go to the old one without any error. The second line ends the session when the script is done, even if something fails on the way, and its history stays. And the `-` at the very end makes `furb ask` read what you pipe into it.

The agent works in the folder in which you begin the session, unless you name another one with `--in path/to/project`. These are the same sessions as in the window, so you can begin one in a script and open it there later.

## On a machine without furb

Install it and sign in. `furb login codex` is for a ChatGPT plan, and the [other accounts](start.md#connect-a-model) work the same way, for example `furb login openrouter`:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"  # new terminals have this already
furb login codex
```

In CI you can't sign in like that, so you use an API key there, as shown under [GitHub Actions](#github-actions).

## Waiting for an answer

To try the examples below by hand, one session is enough. They use its name, which is easier to type than an id, so begin it first:

```sh
furb begin review
```

`furb ask` has no time limit of its own, and some questions take an agent many minutes:

```sh
furb ask review "Which tests take over a second?"
```

You can put `timeout 600` in front if your script can't wait that long (on a Mac it comes with `brew install coreutils`). The agent won't notice that your script has given up, though. It goes on with the question, which also costs money, until you run `furb end review`.

If you don't need an answer at all, use `furb say`, which returns right away. An agent that's in the middle of something gets the message with its next step:

```sh
furb say review "Look at the failing build when you're done"
```

## Getting JSON back

When the script has to work with the answer, say with `--type` what you need:

```sh
furb ask review "Which tests take over a second?" --type "list[str]"
```

```
["test_total","test_tax"]
```

The type is written as in Python. Names in quotes are the fields that you want, each with its own type behind it:

```sh
git diff | furb ask review "List every problem in this change." \
  --type 'list[{"file": str, "line": int, "problem": str}]' -
```

```
[{"file":"shop.py","line":1,"problem":"The price went from 5 to 50."}]
```

furb doesn't accept an answer of any other type. If the agent gives one, it's told what's wrong with it and has to answer again.

## When something goes wrong

If the question can't be answered, or if the agent says that it can't do what you asked, the exit code is 1 and the reason is on stderr:

```
$ furb ask nobody "Are you there?"
furb: no session is named "nobody"
```

An answer that you don't like is still an answer, so a review that finds ten problems ends with 0. To fail on what the agent found, ask for a `bool` and test it, as in the second example below.

## GitHub Actions

> [!WARNING]
> furb runs commands without asking, and in a job it can do everything that the job can. Don't let it run on pull requests from forks. They can contain instructions for the model, and your key is right there in the environment.

This workflow reviews the pull requests from your own repository and prints the answer into the log of the job. Save it in `.github/workflows`, for instance as review.yml, and add your key in the settings of the repository, under "Secrets and variables", then "Actions", with the name `OPENROUTER_API_KEY`. A new runner has no other sessions, so here the name is safe:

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

If the job should fail when the change isn't safe, replace the lines from `git diff` on with these:

```sh
ok=$(git diff "origin/$GITHUB_BASE_REF" |
  furb ask review "Is this change safe to merge?" --type bool -)
test "$ok" = true
```

Keep the `timeout-minutes`. furb doesn't give up on an answer by itself, but when GitHub ends the job, the agent ends with it.

Other CI systems work in the same way, since furb takes the key from the usual variables, such as `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`. If you want every job to use the same version of furb, put that version into the address of the installer: `https://github.com/uael/furb/releases/download/v0.5.2490/install.sh`.

## Other things you can do from a shell

**Choose the model** when you begin the session. After `furb login openrouter`, this one uses Claude Sonnet:

```sh
furb begin second --model openrouter/anthropic/claude-sonnet-5.6
```

If you don't know what a model is called, ask any session. This is a line of Python that runs in the session, and it lists the models of the accounts that you're signed in to:

```sh
furb run review "print(await models('sonnet'))"
```

**Run other Python** in the same way. Your program has the functions that the agent uses, such as `bash` and `read`, and as long as it doesn't ask a model, it costs nothing:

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

In these languages you don't have to call the command yourself. Copy `furb.py`, `furb.ts` or `furb.rs` from [furb-clients](https://github.com/uael/furb-clients) into your project, and it talks to the furb on your machine:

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

Claude Code, Codex and other agents can call `furb ask` from their shell. Tell them two things: the answer can take many minutes, and furb doesn't see their conversation, so the question has to name the files it's about.
