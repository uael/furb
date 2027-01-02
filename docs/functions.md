# Turn a recurring task into a function

Say you update the dependencies of a project every few weeks. The safe way is to take them one at a time, run the tests after each, and go back if they break. An agent can do that for you, but it has to work out the steps every time, and afterwards you still wonder whether it skipped one.

On this page that job becomes a function. It does the updates and runs the tests on its own, and the model only gets involved when a package breaks something. You'll build it in two rounds, the first without a model and the second with one, and at the end it runs every Monday.

To follow along you need [furb with a model](start.md) and an npm project with a lockfile and tests. The output on this page comes from a small blog.

## Ask for it

You don't have to write the function yourself. Start furb in your project and ask:

> Make a skill called `upgrade` that updates our dependencies one at a time and keeps what passes the tests.

What you get should look more or less like this:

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

There's nothing to import, because `bash`, `Refused` and modules such as `json` and `re` are already there in every session. When a command fails, `bash` stops the whole function, unless you allow the exit code with `ok`. That's necessary in two places here. `npm outdated` exits with 1 whenever it finds something to update, which is why 0 and 1 are both fine, and since some of the test runs are going to fail, `ok=None` lets any code pass there.

Before you run it, you should know two things about it. It takes the latest version of each package, even if that's a new major one, and pins it. And when an update fails, it cleans up with `git reset --hard` and `git clean`, which would delete your own work as well. That's why it refuses to start if anything isn't committed, and why you shouldn't edit files in that folder while it runs.

## Try it without a model

Commit the new file first, or `upgrade` refuses to start because of it. Then begin a session from your shell, load the file into it, and call the function. The session is called `blog` here, but any name will do:

```
$ furb begin blog
$ furb run blog "$(cat .agents/skills/upgrade/upgrade.py)"
$ furb run blog 'broken = await upgrade()'
5 updated, held back: express, js-yaml, marked
```

After about 20 seconds five packages were up to date, each in a commit of its own, and it didn't take a model to do that.

The other three broke the tests. To find out why, you don't have to run anything again, because variables stay in the session and `broken` still has the whole output. `show` prints a part of it, here the lines in which `grep` finds the error, and the `@11` tells you that the next one is line 11:

```
$ furb run blog 'print(broken["js-yaml"].show(grep("is not a function")))'
$ npm install --save-exact js-yaml@latest 2>&1 && npm test 2>&1, exit 1, 4 of 88 lines
@11
TypeError: yaml.safeLoad is not a function
...
```

It turns out that js-yaml has dropped a function that the blog calls in `posts.js`. There is a new one, `load`, but if you use that instead, the tests still fail, because dates now arrive as text. Express and marked have broken something else again, and since you can't know in advance what it will be, this is the part that you leave to a model.

## Let the model repair the rest

Inside a function, `ask` gives the model a job and waits until it's done. The model can edit files and run commands for that, just as in any session. Here it gets its turn after the first test run, if that failed. This is the whole file again, with two new steps in the middle:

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

The `str` is the type of the answer, which the function doesn't even look at, because a model can say that everything works now and be wrong. So the function puts your own tests back, which are in the folder `test` here, and does the update once more. If the tests pass this time, the model's changes are committed together with the new version. If they don't, the package goes back to its old version, and what the model changed is gone too.

Only the folder `test` is protected like that. A model could still make the tests pass by changing the `scripts` in `package.json`, so have a look at the commits before you push them.

Now commit `upgrade.py` again, load it with the same `cat` line and call it. Five packages are up to date already, so the model gets three jobs, and whatever it can't repair is held back as before.

Next month, the packages that don't break anything go through without a model again. Here's what such a later run returned on the same blog, with a version of `upgrade` that furb had written itself and that also tells what was repaired. Seven packages had an update, and Claude Sonnet only had to look at one of them:

```
compression 1.8.1 -> 1.8.2
dotenv 17.4.2 -> 18.0.10
express 5.2.1 -> 5.3.0
js-yaml 4.2.0 -> 5.7.0, fixed: js-yaml 5 no longer reads dates by default,
  so posts.js now passes CORE_SCHEMA.withTags(yaml.timestampTag) to
  yaml.load; all 6 tests pass.
marked 18.0.4 -> 18.4.5
marked-gfm-heading-id 4.1.4 -> 4.1.5
nanoid 5.1.11 -> 6.0.2
```

## Let the agent find it

You've loaded the function by hand so far, so only this one session knows it. What lets the agent find it in any other session is a `SKILL.md` in the same folder. If you asked furb for the skill at the beginning, it has written one already:

```markdown
---
name: upgrade
description: Use when the dependencies of this project should be updated.
metadata:
  furb: upgrade.py
---
Call `await upgrade()` and report what was held back, and why.
```

Commit that file too, if only because `upgrade` refuses to start otherwise. In your next session you can ask for newer dependencies in your own words, and the agent reads the description and should call the function. If you don't want to rely on that, press Ctrl+Y, which turns the message box into Python, and type `await upgrade()`.

Since the skill is part of the repository, your team gets it as well. The first time furb uses it on one of their machines, it asks whether this code may run. If you want a skill in all of your own projects instead, put its folder into `~/.agents/skills`.

## Run it on a schedule

Type `/install schedule` in furb, and then say when:

> Use the upgrade skill every Monday at 9 and tell me what was held back.

You can close the window, and the answer will be waiting in the same session. If the computer was off on Monday at 9, the job runs once as soon as it's back. Monthly jobs don't exist yet, so if every week is too much, ask for it when you need it.

In CI you call the function from the shell. Begin a new session for each job and use its id, so that two jobs at the same time don't get in each other's way, and turn the skill on in it before you call the function. Nobody looks at these commits before they're pushed, so let the job work on a branch that you review. It needs the right to push, and a name and an email for git:

```sh
set -e  # a refusal fails the job
id=$(furb begin nightly | cut -d ' ' -f 2)
trap 'furb end "$id"' EXIT
furb run "$id" 'await skill("upgrade"); broken = await upgrade()'
git push
```

This prints what was updated and what was held back. The job doesn't fail because of a package that was held back, but it will if you add `if broken: raise Refused("held back")` before the `return`. And when the function refuses to start, the exit code is 1 and the reason is on stderr:

```
$ furb run "$id" 'await skill("upgrade"); broken = await upgrade()'
furb: Traceback (most recent call last):
...
furb.Refused: Commit your own changes first
```

For the repairs the job needs a model, and [Scripts and CI](drive.md#github-actions) shows how to give it a key.

## Functions that furb keeps by itself

The model writes functions for its own work too, without being asked, and furb keeps the useful ones. When it has called one of them in at least four replies, furb waits until the work is done and has the model decide whether a later session could use it. If so, it becomes a skill of the project, in a new folder in `.agents/skills`, or a kit if it helps in all your projects. You see a line about it with an `undo` below.

What furb kept this way it also cleans up: a function that nobody has called for 30 days goes away again, unless you have committed it. Skills that you wrote or asked for stay. To turn all of this off, set "Keep useful functions after a rest of" in `/config` to 0.

## What other agents can do here

Claude Code can save a job as a workflow, and Pi has a code mode, and if you use one of them, that may be all you need. What differs is how much the program itself can do:

| Inside the job | furb, a function | Claude Code, a workflow | Pi, codemode |
|---|---|---|---|
| Ask a model and branch on its answer | Yes | Yes, in a subagent | Decision models only |
| Run a command or call an MCP tool | Yes | Through a subagent | Yes |
| Ask you a question and go on with your answer | Yes | No | With an extension |

That's what the docs of [Claude Code](https://code.claude.com/docs/en/workflows) and [Pi](https://pi.dev/docs/latest/codemode) said on 1 January 2027. For Pi there's also an extension, pi-extensible-workflows, with which a script can ask any model and wait for your approval.

## A longer example

[The `tdd` that furb wrote for humanize](https://github.com/uael/furb/blob/main/docs/site/tdd.py) fixes bugs instead of updating packages. It has the model write the test as well, and if the model changes that test later to make it pass, the function puts it back.
