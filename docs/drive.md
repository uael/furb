# Use furb from a script or a CI job

The `furb` command and the window work on the same sessions, so you can start something in a script and open it in the window later. [Connect a model](start.md#connect-a-model) first.

## From a shell

```sh
furb begin review          # a session of this name in this folder, with no window
git diff | furb ask review "Find the worst problem in this change." -
furb ask review "Which test is the slowest?" --type "list[str]"
furb say review "Look at the failing build when you're done"
furb run review "stop()"   # Python that runs in the session without asking the model. This line stops everything in it
furb end review            # stops it and keeps its history
```

`furb ask` waits for the answer and prints only that on stdout. The `-` stands for what comes in on stdin. With `--type` the answer comes as JSON in the form that you name, so the second question prints something like `["test_total","test_tax"]`. `furb say` doesn't wait, it returns once the session has your message. All of them exit with 0 if it worked. If there is no such session, if no model answers or if the agent says that it can't do what you asked, they exit with 1 and the reason is on stderr.

A name belongs to one session of the project, even after you end it. If there is a `review` already, `furb begin review` starts `review2`, while `furb ask review` still goes to the first. A script that runs more than once should use the id, which `begin` prints after the name:

```sh
# begin prints a line such as: review 8c3163964c66e152
id=$(furb begin review | cut -d ' ' -f 2)
furb ask "$id" "Which test is the slowest?"
```

`furb sessions --json` lists the sessions on this machine. `furb log review --json` prints the last 200 events of one, a JSON object on each line, and `--last 5000` goes further back. Every command also works on another machine over SSH, where furb has to be installed too: `furb --at my-server begin review --in my-project`. The folder counts from your home there. `furb --help` shows the rest.

## In a CI job

> [!WARNING]
> furb runs commands without asking, with everything that the job may do. Run it only on changes from people you trust, so not on pull requests from forks: a change can contain instructions for the model, and your key is in the same environment.

Put the key for your model into the environment, under the name that its provider uses, such as `OPENROUTER_API_KEY` or `OPENAI_API_KEY`. You don't have to sign in. Name the model when you begin the session. For GitHub Actions the steps look like this:

```yaml
- uses: actions/checkout@v7
  with:
    fetch-depth: 0  # otherwise origin/main is missing
    persist-credentials: false  # keeps the job's GitHub token out of the checkout
- env:
    OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
  timeout-minutes: 15
  run: |
    curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
    furb begin review --model openrouter/anthropic/claude-sonnet-5.6
    git diff origin/main | furb ask review "Find the worst problem in this change." -
```

A fresh runner has no older `review`, so the name is enough here. The job needs no more than `permissions: contents: read`.

If no model can answer, for example because the key is wrong, you see the reason on stderr right away, and `furb ask` gives up after five minutes. Once a model works on your question there is no limit, so set `timeout-minutes` for the time, and a spending limit for the key at your provider.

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
- An answer can take minutes. Give the call a long timeout. If you can't wait that long, send the task with `furb say` and ask for its result later with `furb ask`.
