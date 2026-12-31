# Turn a recurring task into a function

Every few weeks you want to update the dependencies of a project. To be safe you do it one at a time: update, run the tests, and go back if they break. An agent can do that for you, but next month it has to work out all the steps again, and you have to check that it didn't skip any.

In furb you can turn it into a function that updates the packages, runs the tests and asks the model when something breaks. To follow along you need [furb with a model](start.md) and an npm project with tests. Open a shell in its folder. The output below is from a small blog.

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
        r = await bash(f"npm install --save-exact {name}@latest 2>&1 "
                       "&& npm test 2>&1", ok=None)
        if r.code == 0:
            await bash(f"git commit -qam 'Update {name}'")
        else:
            await bash("git checkout -q . && npm ci")
            broken[name] = r
    print(f"{len(old) - len(broken)} updated, held back: {', '.join(broken) or 'none'}")
    return broken
```

You don't need to type this. Ask furb to "make a skill called `upgrade` that updates our dependencies one at a time and keeps what passes the tests", and you should get something close to it.

You don't have to import anything, because `bash`, `Refused` and modules like `json` and `re` are already there in a session. If a command fails, `bash` stops the function, unless you allow the exit code with `ok`: `npm outdated` returns 1 when it finds something, and `ok=None` allows any code because some of the tests are going to fail. The function also commits and restores files, so it first checks that you have nothing uncommitted.

To try it, commit the file (or `upgrade` will refuse to start), begin a session, load the file into it and call the function. The session is called `blog` here, but you can pick any name:

```
$ furb begin blog
$ furb run blog "$(cat .agents/skills/upgrade/upgrade.py)"
$ furb run blog 'broken = await upgrade()'
5 updated, held back: express, js-yaml, marked
```

That took about 20 seconds and didn't need a model. `git log` should now show a commit for every package that moved.

## Find out why three were held back

Variables stay in the session, and `broken` has the full output of the failed attempts. You don't need to run anything again to look at it, for example at the lines with this error:

```
$ furb run blog 'print(broken["js-yaml"].show(grep("is not a function")))'
$ npm install --save-exact js-yaml@latest 2>&1 && npm test 2>&1, exit 1, 4 of 88 lines
@11
TypeError: yaml.safeLoad is not a function
...
```

js-yaml dropped a function that the blog calls in `posts.js`. If you put in the new name, `load`, the tests still fail, because dates now arrive as text. The next package will probably break in some other way.

## Let the model fix what broke

Inside a function, use `ask` to send the model a question and wait for the answer. It goes right after the first test run:

```python
        if r.code != 0:
            await ask(str, f"{name} was updated and the tests fail. Change "
                f"our code until they pass, and leave the tests alone:\n{r}")
            r = await bash("npm test 2>&1", ok=None)
```

Then the function runs the tests again. If they still fail, the package goes back to its old version. After a change to the file, commit it and run the line with `cat` again to load it.

For the blog furb has to ask three times. The other five packages still go through without a model.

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

Next time, ask it to update your dependencies and it should call the function. If you want to be sure, type `/upgrade`.

Commit the folder and your team gets the skill as well. The first time they use it, furb asks if the code may run. To have a skill in all your projects, put it into `~/.agents/skills` instead.

## Run it on a schedule

Type `/install schedule` in furb, then tell it when:

> Use the upgrade skill every Monday at 9 and tell me what was held back.

You can also call it with `furb run` from cron or CI, the same way as above. When the function refuses to start, you get the reason on stderr and exit code 1:

```
$ furb run blog 'await upgrade()'
furb: Traceback (most recent call last):
...
furb.Refused: Commit your own changes first
```

[Scripts and CI](drive.md) has a GitHub workflow to copy. If you want to see a longer function, look at [`tdd` in the README](../README.md#skills-as-functions). It stops when the model changes the test instead of the code.
