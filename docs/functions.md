# Turn a recurring task into a function

```text
5 updated, held back: express, js-yaml, marked
```

That was the result of `furb run blog 'broken = await upgrade()'` on a small blog, where the tests decided which updates to keep without calling a model. After about 20 seconds, five updates had commits and the other three had been rolled back.

You'll run `upgrade` on an npm project with a lockfile and tests. The first run only needs [furb](start.md); for the repair step, [connect a model](start.md#connect-a-model).

- **Build it:** [Without a model](#try-it-without-a-model) · [With a repair step](#ask-the-model-only-when-an-update-fails)
- **Run it again:** [In another session](#use-it-in-another-session) · [Every Monday](#run-it-every-monday) · [In CI](#run-it-in-ci)
- **Further examples:** [Functions furb keeps](#functions-that-furb-keeps-by-itself) · [Other agents](#what-other-agents-can-do-here) · [A longer example](#a-longer-example)

<a id="ask-for-it"></a>

## Save the steps as code

Start furb in your project and ask:

> Make a skill called `upgrade` that updates this project's dependencies one at a time and keeps what passes the tests.

Check the result against this version, or save it as `upgrade.py` in the upgrade skill folder:

```python
# .agents/skills/upgrade/upgrade.py
async def upgrade():
    """Update each dependency on its own, and keep it if the tests pass."""
    if await bash("git status --porcelain"):
        raise Refused("Commit your own changes first")
    broken = {}
    old = json.loads(await bash("npm outdated --json", ok=(0, 1)))
    for name in old:
        update = f"npm install --save-exact {name}@latest 2>&1 && npm test 2>&1"
        r = await bash(update, ok=None)
        if r.code == 0:
            await bash(f"git add -A && git commit -qm 'Update {name}'")
        else:
            await bash("git reset -q --hard && git clean -fdq && npm ci")
            broken[name] = r
    print(f"{len(old) - len(broken)} updated, held back: {', '.join(broken) or 'none'}")
    return broken
```

For each package, `upgrade` pins the latest release, even if that's a new major version. Because it runs the tests after each update, every passing change gets a separate commit.

In a furb session, `bash`, `Refused` and modules such as `json` and `re` are already available. A failed command normally stops the function, so `npm outdated` needs `ok=(0, 1)` to accept the 1 it returns when it finds updates. The install-and-test line uses `ok=None` so the function can check the exit code itself and roll back on failure.

> [!WARNING]
> Try this in a clean clone. On failure it runs `git reset --hard` and `git clean`, which also discard unrelated changes and remove untracked files. Commit the skill and any other changes first. Don't edit the checkout or let another agent work in it while the function runs.

## Try it without a model

From your shell, start a session, load the file and call `upgrade`. The example session is named `blog`; use a name that isn't already taken.

```sh
furb begin blog
furb run blog "$(cat .agents/skills/upgrade/upgrade.py)"
furb run blog 'broken = await upgrade()'
```

The last line prints the count and names the packages held back.

`broken` still holds the failed commands' output. Use `show` with `grep` to see the lines about the `js-yaml` error without running the update again:

```
$ furb run blog 'print(broken["js-yaml"].show(grep("is not a function")))'
$ npm install --save-exact js-yaml@latest 2>&1 && npm test 2>&1, exit 1, 4 of 88 lines
@11
TypeError: yaml.safeLoad is not a function
...
```

`@11` marks the next line's place in the full output. In `posts.js`, the blog calls `safeLoad`, which is gone. Switching to `load` still leaves a failing test because dates come back as text. That's the part to hand to the model.

<a id="let-the-model-repair-the-rest"></a>

## Ask the model only when an update fails

In `upgrade.py`, add the `+` lines inside the loop, between the first test run and the check that commits a passing update. Use your project's test path in place of `test` if it differs.

```diff
         r = await bash(update, ok=None)
+        if r.code != 0:
+            # new: the model repairs our code
+            await ask(str, f"The update of {name} fails. Change our code until "
+                f"it's in and the tests pass. Leave the tests alone and "
+                f"commit nothing:\n{r}")
+            # new: our own tests come back, and then the update has to pass them
+            await bash("git reset -q && git checkout -q -- test && git clean -fdq test")
+            r = await bash(update, ok=None)
         if r.code == 0:
```

<details>
<summary>Complete upgrade.py with the repair step</summary>

```python
# .agents/skills/upgrade/upgrade.py
async def upgrade():
    """Update each dependency on its own, and keep it if the tests pass."""
    if await bash("git status --porcelain"):
        raise Refused("Commit your own changes first")
    broken = {}
    old = json.loads(await bash("npm outdated --json", ok=(0, 1)))
    for name in old:
        update = f"npm install --save-exact {name}@latest 2>&1 && npm test 2>&1"
        r = await bash(update, ok=None)
        if r.code != 0:
            # new: the model repairs our code
            await ask(str, f"The update of {name} fails. Change our code until "
                f"it's in and the tests pass. Leave the tests alone and "
                f"commit nothing:\n{r}")
            # new: our own tests come back, and then the update has to pass them
            await bash("git reset -q && git checkout -q -- test && git clean -fdq test")
            r = await bash(update, ok=None)
        if r.code == 0:
            await bash(f"git add -A && git commit -qm 'Update {name}'")
        else:
            await bash("git reset -q --hard && git clean -fdq && npm ci")
            broken[name] = r
    print(f"{len(old) - len(broken)} updated, held back: {', '.join(broken) or 'none'}")
    return broken
```

</details>

The model can change the code after seeing the failed command's output, but what it says about the repair doesn't decide whether the update stays. The function restores the tests before trying the update again so a pass commits both changes and a failure rolls both back.

Review the commits before pushing: restoring `test` doesn't stop the model from changing the `scripts` in `package.json`, including the command that `npm test` runs.

Once you've committed `upgrade.py` again, repeat the `furb run blog` line with `cat` to load it, then the line that calls `upgrade()`. The five successful packages are already up to date, so only the three held-back updates are left to try.

On a later run, six of seven updates went through without a model. Only `js-yaml` needed Claude Sonnet; this was the line that reported the repair:

```text
js-yaml 4.2.0 -> 5.7.0, fixed: js-yaml 5 no longer reads dates by default,
  so posts.js now passes CORE_SCHEMA.withTags(yaml.timestampTag) to
  yaml.load; all 6 tests pass.
```

<a id="let-the-agent-find-it"></a>

## Use it in another session

Since `furb run` loads the function only into the session you named, put a `SKILL.md` beside `upgrade.py` so an agent in another session can find it. If furb made the skill for you, check that the file contains the equivalent of this:

```markdown
---
name: upgrade
description: Use when the dependencies of this project should be updated.
metadata:
  furb: upgrade.py
---
Call `await upgrade()` and report what was held back, and why.
```

Commit both files so the clean-checkout check lets the function start. In a new session, you can ask for dependency updates and let the agent choose the skill. If you want to make that choice yourself, press Ctrl+Y to switch the message box to Python and enter `await upgrade()`.

Teammates get the skill with the repository, though furb asks before running its code for the first time on their machine. To use a skill across your own projects, put its folder under `~/.agents/skills` instead.

<a id="run-it-on-a-schedule"></a>

## Run it every Monday

Type `/install schedule` in furb, then tell it when to run the job:

> Use the upgrade skill every Monday at 9 and tell me what was held back.

You can close the window because the report goes to the same session; if the computer was off at the appointed time, the job runs once when it comes back. Monthly schedules aren't supported, so run the skill when you need it instead.

## Run it in CI

Use a fresh session per job so concurrent jobs don't share a session, then address it by ID when you load the skill and call the function.

Since this job pushes without a review step, give it push access to a branch you review before merging, plus a Git name and email. For repairs, [give the job a model API key](drive.md#github-actions), but don't run it on pull requests from forks since their files can contain instructions for a model that can access your key.

```sh
set -e  # a refusal fails the job
id=$(furb begin nightly | cut -d ' ' -f 2)
trap 'furb end "$id"' EXIT
furb run "$id" 'await skill("upgrade"); broken = await upgrade()'
git push
```

The output lists the packages updated and held back, but holding one back doesn't fail the job unless you add `if broken: raise Refused("held back")` before `return broken`. A refusal exits with status 1 and prints the reason on stderr:

```
$ furb run "$id" 'await skill("upgrade"); broken = await upgrade()'
furb: Traceback (most recent call last):
...
furb.Refused: Commit your own changes first
```

## Functions that furb keeps by itself

When the model has used a helper it wrote in at least four replies, furb waits for the work to finish and asks the model whether the helper would be useful in another session. If it keeps the helper, you'll see an `undo` beneath the notice. It saves project helpers in `.agents/skills` and helpers for all your projects as kits.

If a helper saved this way goes unused for 30 days, furb removes it unless you've committed it. Skills you wrote or requested aren't affected. To disable automatic saving, set “Keep useful functions after a rest of” to `0` in `/config`.

## What other agents can do here

If you already use Claude Code workflows or Pi's code mode, you can script parts of this job there too. The difference is which steps your code can take directly.

| Step | furb | Claude Code workflow | Pi code mode |
|---|---|---|---|
| Ask a model and branch on the answer | Directly | Through a subagent | Decision models only |
| Run a shell command or call an MCP tool | Directly | Through a subagent | Directly |
| Ask you a question and continue with your answer | Directly | Not supported | With an extension |

See the [Claude Code](https://code.claude.com/docs/en/workflows) and [Pi](https://pi.dev/docs/latest/codemode) docs as checked on 1 January 2027. Pi's `pi-extensible-workflows` extension also lets a script ask any model and wait for your approval.

## A longer example

Sometimes you know how to check the work but don't know how many tries it will take. This function keeps asking for fixes until its check, `oracle`, comes back empty:

```python
async def until(oracle, work: str):
    while faults := await oracle():
        await ask(str, f"{work}\n\nStill wrong:\n{faults}")

audit = lambda: consult(list[str], "Audit src/humanize/filesize.py of this project and change "
    "nothing. Name each input for which naturalsize() gives a wrong or misleading text.")
await until(audit, "Fix the faults that an audit of src/humanize/filesize.py finds, each with a test in tests/.")
```

The oracle can be any function that reports what's still wrong, such as one that runs the tests and returns a list of failures. Here `consult` starts a fresh agent for each audit, so it sees the project as it stands without knowing what the last agent tried.

On humanize, Claude Sonnet 5.6 ran seven audits in 7 minutes and 17 seconds. The audits found 8, 4, 10, 6, 6, 7 and then 0 faults, from `1000.0 kB` for 999,999 bytes to `+1 Bytes` with the format `%+.0f`.

There's no limit on rounds, so add a counter to the `while` condition if you want it to stop on its own, or press Esc twice to stop it while it runs.

For a function that fixes one bug at a time, see [the `tdd` function furb wrote for humanize](https://github.com/uael/furb/blob/main/docs/site/tdd.py). It asks the model for a failing test, then restores that test if the model changes it while trying to fix the bug.
