# Turn a recurring task into a function

Every few weeks you want to update the dependencies of a project. To be safe you do it one at a time: update, run the tests, and go back if they break. An agent can do that for you, but next month it has to work out all the steps again, and you have to check that it didn't skip any.

In furb you can turn it into a function that updates the packages, runs the tests and asks the model when something breaks. To follow along you need [furb with a model](start.md) and an npm project with a lockfile and tests. Open a shell in its folder. The output below is from a small blog.

## Write down the steps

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

You don't need to type this. If you ask furb to "make a skill called `upgrade` that updates our dependencies one at a time and keeps what passes the tests", you should get something close to it. Note that it takes the latest version of each package, even if that's a new major one, and pins it.

You don't have to import anything, because `bash`, `Refused` and modules like `json` and `re` are already there in a session. If a command fails, `bash` stops the function, unless you allow the exit code with `ok`: `npm outdated` returns 1 when it finds something, and `ok=None` allows any code because some of the tests are going to fail. The function also commits everything it finds and deletes what a failed update left behind, so it first checks that none of that is yours.

To try it, commit the new file too, or `upgrade` will refuse to start because of itself. Then begin a session, load the file into it and call the function. The session is called `blog` here, but you can pick any name:

```
$ furb begin blog
$ furb run blog "$(cat .agents/skills/upgrade/upgrade.py)"
$ furb run blog 'broken = await upgrade()'
5 updated, held back: express, js-yaml, marked
```

That took about 20 seconds and didn't need a model. `git log` should now show a commit for every package that moved.

## Find out why three were held back

Variables stay in the session, so `broken` still has the full output of the failed attempts and you don't need to run anything again to look at it. `show` prints a part of a text, here the lines in which `grep` finds the error, and `@11` means that line 11 comes next:

```
$ furb run blog 'print(broken["js-yaml"].show(grep("is not a function")))'
$ npm install --save-exact js-yaml@latest 2>&1 && npm test 2>&1, exit 1, 4 of 88 lines
@11
TypeError: yaml.safeLoad is not a function
...
```

js-yaml dropped a function that the blog calls in `posts.js`. If you put in the new name, `load`, the tests still fail, because dates now arrive as text. The next package will probably break in some other way.

## Let the model fix what broke

Inside a function, `ask` gives the model something to do and waits until it's done. The model can edit files and run commands meanwhile, as in any session. In the loop it goes between the first test run and `if r.code == 0`:

```python
    for name in old:
        update = f"npm install --save-exact {name}@latest 2>&1 && npm test 2>&1"
        r = await bash(update, ok=None)
        if r.code != 0:  # new: the model repairs our code
            await ask(str, f"The update of {name} fails. Change our code until "
                f"it's in and the tests pass. Leave the tests alone and "
                f"commit nothing:\n{r}")
            r = await bash("git reset -q && git checkout -q -- test && "
                f"git clean -fdq test && {update}", ok=None)
        if r.code == 0:
            await bash(f"git add -A && git commit -qm 'Update {name}'")
        else:
            await bash("git reset -q --hard && git clean -fdq && npm ci")
            broken[name] = r
```

`str` is the type of the answer, and the function throws the answer away. The model may say that everything works now, but the function puts your own tests back (they're in `test` here) and does the update again to find out. If that fails, the package goes back to its old version, along with whatever the model tried. Only the folder `test` is protected this way, so have a look at the commit if the model also touched the `scripts` in `package.json`.

Commit your change to `upgrade.py`, run the line with `cat` again to load it, and call `upgrade` once more. Five packages of the blog are up to date by now, so the model gets three jobs, one for each that broke. Next month, whatever passes the tests still goes through without a model.

## Make it a skill

So far only this session knows the function. For the agent to find it by itself, add a `SKILL.md` to the folder:

```markdown
---
name: upgrade
description: Use when the dependencies of this project should be updated.
metadata:
  furb: upgrade.py
---
Call `await upgrade()` and report what was held back, and why.
```

Commit this file too, since `upgrade` refuses to start otherwise. Next time, ask it to update your dependencies and it should call the function. If you want to be sure, press Ctrl+Y, which turns the message box into Python, and type `await upgrade()`.

furb does this by itself too. When it has called a function of its own in four replies or more, it waits until the work rests and then decides whether a later session could use it. What it keeps becomes a skill of the project, in a new folder in `.agents/skills` that you can commit or not, or a kit when it helps in all your projects. You see a line for each one with `undo` below it. If one isn't called for 30 days it goes away again, unless you committed it. The setting `kits.skills.rest` says how long furb waits, and 0 turns it off.

Commit the folder and your team gets the skill as well. The first time furb uses it for them, it asks in the window if the code may run. To have a skill in all your projects, put it into `~/.agents/skills` instead.

## Run it on a schedule

Type `/install schedule` in furb, then tell it when:

> Use the upgrade skill every Monday at 9 and tell me what was held back.

The answer comes in the same session, and you can close the window meanwhile. If the computer was off on Monday at 9, the job runs once when it's back.

You can also call it in CI. A new session doesn't know the function yet, so turn the skill on first. The job needs a name and an email for git, and the right to push. Here each run gets its own session:

```sh
set -e  # a refusal fails the job
id=$(furb begin nightly | cut -d ' ' -f 2)
trap 'furb end "$id"' EXIT
furb run "$id" 'await skill("upgrade"); broken = await upgrade()'
git push
```

It prints which packages were updated and which were held back. A package that was held back doesn't fail the job, but if you want that, you can add `if broken: raise Refused("held back")` to the function.

When the function refuses to start, you get the reason on stderr and exit code 1:

```
$ furb run "$id" 'await skill("upgrade"); broken = await upgrade()'
furb: Traceback (most recent call last):
...
furb.Refused: Commit your own changes first
```

[Scripts and CI](drive.md#github-actions) shows how to give a GitHub job the key for a model.

## What other agents can do here

Claude Code can save a job as a workflow, and Pi has a code mode. This is what the program of such a job can do:

| Inside the job | furb, a function | Claude Code, a workflow | Pi, codemode |
|---|---|---|---|
| Ask a model and branch on its answer | Yes | Yes, in a subagent | Decision models only |
| Run a command or call an MCP tool | Yes | Through a subagent | Yes |
| Ask you a question and go on with your answer | Yes | No | With an extension |

This comes from the docs of [Claude Code](https://code.claude.com/docs/en/workflows) and [Pi](https://pi.dev/docs/latest/codemode), read on 1 January 2027. There's also an extension, pi-extensible-workflows, with which a Pi script can ask any model and wait for your approval.

## Where to go from here

For a longer function, look at [the `tdd` that furb wrote for humanize](https://github.com/uael/furb/blob/main/docs/site/tdd.py). It has the model write the test too, and puts it back if the model changes it later to get it to pass.
