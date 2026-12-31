<picture><source media="(prefers-color-scheme: dark)" srcset="docs/mark-dark.svg"><img src="docs/mark.svg" width="72" alt="The furb logo"></picture>

# furb

furb is a coding agent for the terminal, like Claude Code or Codex. Its model writes Python programs to read your files and run your tests, and furb starts running them while the model is still writing. You can also write your skills as real functions instead of text ([why](#why)).

You can use it with your ChatGPT plan, an API key, OpenRouter or a local model. In my [benchmark](#benchmark) it needed 44% fewer ChatGPT credits than Codex for the same ten feature requests.

<picture><source media="(max-width: 767px)" srcset="docs/window-narrow.webp"><img src="docs/window.webp" width="900" alt="furb fixes a test that fails now and then, adds a row with the test results to its own window, and changes a price limit: the row turns red, then green."></picture>

*Recorded with Claude Sonnet and sped up.*

The first request in the film is "test_cart_total fails now and then. Find out why and fix it." The cart keeps its coupons in a set, and with 10% and €5 off a €45 teapot costs €35.50 or €36.00, depending on which one Python gets to first. The model reads the code and then writes this (long lines are cut):

```python
loop_cmd = "for s in $(seq 0 49); do PYTHONHASHSEED=$s python3 -m unittest ..."
before = await bash(loop_cmd)
cart = await read("shop/cart.py")
await write(cart.replace("for coupon in self.coupons:",
                         "for coupon in sorted(...):"))
test = await read("tests/test_cart.py")
await write(test.append(...))  # the same coupons in the other order
after = await bash(loop_cmd)
print("failing seeds of 50, before:", before.strip(), "after:", after.strip())
```

```
failing seeds of 50, before: 22 after: 0
```

The first 50 runs started while the model was still writing the fix. If a line fails, for example because `cart.replace` finds nothing to replace, the program stops there and the model gets the error. What ran before that isn't undone.

## Why?

I love being able to give an agent some structure. But there are a ton of skills that are only text, where step 1 tells the model to do this and step 2 to do that, and then you have to hope. In furb you can write such a skill as a function. Here's TDD:

```python
async def tdd(want, test, check, most=5):
    """Test first: the test has to fail before the code is written,
    and stays as it was until it passes."""
    await ask(str, f"Write one test in {test} that fails because this "
                   f"is missing, and change nothing else: {want}")
    red = await bash(check, ok=None)
    if red.code == 0:
        raise Refused("The new test passes already, so it proves nothing")
    kept = str(await read(test))
    for _ in range(most):
        await ask(str, f"Make it pass, and leave {test} as it is:\n{red}")
        if str(await read(test)) != kept:
            raise Refused(f"{test} was changed to make it pass")
        red = await bash(check, ok=None)
        if red.code == 0:
            return f"Done: {want}"
    raise Refused(f"Still red after {most} tries:\n{red}")
```

`ask` puts its question to the same agent, which still knows what you talked about. Whatever a program defines stays in the session, so the model can call `tdd` again next week, or look at `before` once more without running anything. If you want to be sure that it's used, start it yourself or in CI. Save it as `tdd.py` and give it to a session, here one called `shop`. The last command exits with 1 if `tdd` refuses:

```sh
furb begin shop
furb run shop "$(cat tdd.py)"
furb run shop 'await tdd("apply the coupons in a fixed order",
  "tests/test_cart.py", "python3 -m unittest")'
```

Claude Code has [workflows](https://code.claude.com/docs/en/workflows) for that by now, but their script can't run your tests itself and has to send an agent to do it.

## Install

> **Warning**: furb runs commands without asking you first. Everything the model writes runs as your user, and unless you [set a limit on your Mac](#good-to-know), an `rm` of your home folder is the only thing furb stops. A program that breaks in the middle has already done its first half, so commit your work before you try it.

I recommend running it in a container, where it only gets the folder you start it in:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

And then in there:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
. ~/.profile
furb
```

Your sign-in and your sessions stay in the container. Use `docker start -ai furb-try` to get back into it.

Without a container furb runs on Linux, on a Mac with Apple silicon and in WSL 2:

```sh
curl -fsSL https://github.com/uael/furb/releases/latest/download/install.sh | sh
```

It installs into your home folder and needs no root. You can [read the script](release/install.sh) first, or [check that GitHub built it](docs/start.md#check-the-install-script) from this repository. To uninstall, run the same line with `sh -s -- --remove` in place of the last `sh`.

## Usage

Start `furb` in your project and tell it what you want. These commands help you to get going:

```
/demo     watch furb at work, without an account
/login    use a ChatGPT plan, or a key for Anthropic, OpenRouter
          or a compatible service
/import   bring in your setup from Claude Code
/remote   open your sessions on your phone, over Tailscale
```

You can also ask furb to change itself:

```
Show my test results in the top row, and run them again after every change.
```

furb has no setting for this, so the model writes an extension, called a kit here, which is just a folder with a little Python in it. With Sonnet the row showed up after 38 seconds, in the window that was already open. `/kits` finds what others made, for example [a browser](https://github.com/uael/furb-browser), [your MCP servers](https://github.com/uael/furb-mcp) and [rewind](https://github.com/uael/furb-rewind), which takes the conversation and your files back to an earlier message.

If you close furb while something is still running, it asks whether to go on without the window. Should furb crash, your commands keep running, and the session picks them up when you start it again.

In a script you can ask it something and get only the answer:

```sh
furb begin review
git diff | furb ask review "Find the worst problem in this change." -
```

[Scripts and servers](docs/drive.md) has more on that, also for Python, TypeScript and Rust.

## Coming from another agent

| From | It reads your | You'll miss |
|---|---|---|
| Claude Code | CLAUDE.md, rules, skills, commands | hooks, permission rules |
| Codex | AGENTS.md, skills, prompts, sign-in | approvals, sandbox |
| Pi | AGENTS.md, .agents/skills | your extensions |

### Claude

With an API key, `/login anthropic` is all you need. A subscription works through a kit, [furb-claude-cli](https://github.com/uael/furb-claude-cli), which starts your own, unmodified `claude`. Anthropic hasn't approved that. It's unclear whether [its terms](https://code.claude.com/docs/en/legal-and-compliance) allow it, and Anthropic could restrict your account.

## Good to know

* There are no approvals. The [furb-guard](https://github.com/uael/furb-guard) kit can ask you before things like `git push` or `sudo`.
* On a Mac you can limit it to writing in your project, under "Where agents may write" in `/config`. It can still read your files and use the network.
* ChatGPT and OpenRouter send the Python inside a tool call, since their models write it better that way.
* I haven't tried it much with small or local models.
* There's no telemetry. The model you chose gets what a program prints and what it keeps in short variables, so don't leave secrets where it can read them.

furb is new, and it still changes often.

## Benchmark

Each agent got the same ten feature requests, and the cost is for one of them.

| Model | Agent | Solved | Cost |
|---|---|---|---|
| Claude Sonnet 5.6 | furb | 8 of 10 | $0.49 |
|  | Claude Code | 8 of 10 | $0.74 |
|  | Pi | 9 of 10 | $0.54 |
| Claude Opus 5.6 | furb | 7 of 10 | $1.22 |
|  | Claude Code | 7 of 10 | $1.70 |
|  | Pi | 8 of 10 | $1.31 |
| GPT-6.3 Astra | furb | 8 of 10 | $0.89 |
|  | Codex | 8 of 10 | $1.55 |

Ten tasks are too few to tell who solves more, and Pi costs about the same for each one it solved, so there's no reason to leave Pi for the money. In ChatGPT credits, at the rates that OpenAI publishes, furb used 44% less than Codex. Claude Code ran with a subscription here. With an API key it would have cost about $0.60 and $1.40, because its cache is cheaper then. Earlier builds of furb had already played the same ten tasks. All the runs are in [furb-bench](https://github.com/uael/furb-bench).

## Documentation

[Getting started](docs/start.md), [kits](docs/kits.md) and [how to write one](kits/README.md), [scripts and servers](docs/drive.md), [why furb is built like this](docs/design.md). If something doesn't work, [open an issue](https://github.com/uael/furb/issues).

## License

[AGPL-3.0](LICENSE). If you change furb and offer it to others, you have to publish your changes. Your kits can have [any license](KITS-EXCEPTION).
