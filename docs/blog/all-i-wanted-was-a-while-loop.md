# All I wanted was a while loop

*Abel Lucas, 2 January 2027*

*How a bash script turned into furb, a coding agent in which the model writes programs.*

On the morning of 21 December, a few minutes before eight, I typed this to my coding agent:

> why we keep stoping the work, why not `while not prompt(bool, "converged?"): prompt(None, "converge")` as I aksed at least 3 time ??????

It had a long list of things to fix, it was supposed to go on until nothing was left on that list, and it kept stopping in the middle. `prompt` was its function for asking a model something, so what I wanted was really just a loop: ask the model if everything is done, and for as long as the answer is no, send it back to work.

Six minutes later I had my loop. And at 08:47 I was typing again:

> why stoped even with the loop ???

The embarrassing part is that I couldn't even complain to anybody, because I had made this agent myself. I'd been working on it for six months, next to my day job, and the whole reason it existed was that I wanted an agent that writes its own loops.

It's called [furb](https://github.com/uael/furb), it's open source, and from today you can install it. It's a coding agent like Claude Code or Codex, but you can tell it once how you like your bugs to be fixed, and it turns that into a function, and the next bug goes through the same steps without you saying a word about them. It can do that because the model in furb doesn't pick from a list of tools. It writes a Python program for whatever it wants to do, and furb runs that program while the model is still writing the rest of it.

This is how I got there, and what went wrong on that morning, which I only found out yesterday.

## A script that never exits

It started in May, with a bash script.

I've always hated how a spec drifts. You write it, then you talk some more and change your mind about half of it, and from then on the agent believes the file and not you. So I stopped writing them. I let Claude ask me questions until we agreed on everything, and after that the conversation was the spec. Claude Code can fork a session, so for each piece of work I made a copy of that conversation and told the copy to get going, and when it was finished the next copy got the diff and had to find the places where it didn't match what I had said.

Doing that by hand gets old quickly, so I put it in a loop:

```bash
# Never exits. Ctrl-C to stop.
while true; do
  { echo "$PROMPT"; git diff HEAD; } |
    claude -p --resume "$SESSION_ID" --fork-session --dangerously-skip-permissions
done
```

(The real one has 132 lines, because I also wanted the output to be colorful. But the comment is real.)

The prompt began with "Above is authoritative, implementation is not", and it worked, as long as I sat next to it and pressed Ctrl-C once the code looked good enough to me. I had automated everything except the condition of the loop, and that was me.

It was also good for exactly one way of working. For the next idea I would have needed another script, and then another one. What I wanted was to tell the agent what I need and have it write the script, with something better in it than `true`. I had been reading the code of [Pi](https://mariozechner.at/posts/2025-11-30-pi-coding-agent/), Mario Zechner's agent, and it's what made me think that I could go further than a script and make a whole agent of my own. In Pi you can program nearly everything about how the agent works, and I wanted the model to be the one who does the programming. My first commit is from 14 June, when it was still called Brume, and it says "an agent harness where the model writes its own loop".

## The loop moves inside

With most agents the model gets a list of tools, one to read a file, one to edit it, one to run a command. It picks one, looks at what came back and picks the next one. If you tell it to keep going until the tests pass, it has to remember that by itself, every time around, while it's busy thinking about your code. And if you'd rather not rely on that, you end up where I was in May, with a script on the outside that starts the agent again and again and gets some text back.

In furb the loop is on the inside. Asking a model something is just another function, so a program can run a command, look at the result, ask the model about it and go on with the answer. This one runs the tests, and as long as they fail, it gives the output to the model and runs them again when the model says that it's done. That can take it a minute or an hour, and it writes as many programs of its own as it needs for it, while this one waits:

```python
while (tests := await bash("npm test", ok=None)).code:
    await ask(str, f"The tests fail. Fix the code:\n{tests}")
```

You could say that `bash()` is still a tool, and you'd be right, but now there can be a `while` around it, and an `if`, and a variable that the model doesn't have to read. Claude Code has a goal command for this kind of thing. Here it's two lines, you can put whatever you like in them, such as a counter if you don't want it to go on all night, and I still find that a bit extraordinary.

The models aren't quite there yet. They've been trained to call one tool and look what happens, so that's what they like to do, and a program that goes on for an hour is not what comes to their mind first. That's why I had to ask three times on 21 December. But once the loop is written, it doesn't matter anymore what they like, or so I thought.

(I didn't invent this. There's [a paper from 2024](https://arxiv.org/abs/2402.01030) that lets a model write code instead of calling tools. Pi, Codex and Claude Code can all do it by now, next to their tools, and Claude Code also has [workflows](https://code.claude.com/docs/en/workflows), which are scripts that start agents. I wanted the commands, the files, the model and me all in the same program.)

## What you can take out of a prompt

There's a hole in my two lines. If the model can't get a test to pass, it can also change the test, and then the loop is over and everybody is happy. I've typed "WTF" at Claude for that before. Of course you can add "and don't touch the test" to the prompt. I had plenty of sentences like that, and they work most of the time.

I don't like most of the time. I worked on [a Bluetooth stack in C](https://github.com/google/eiffel) for years and after that I wrote a lot of Rust, and I was never relaxed about it. These are messages to Claude from last February, where the second one corrects the first:

> **10 February, 07:46** Can [this file] use even more allocations now ?
>
> **07:47** use even **less** allocations now ?
>
> **11 February, 09:03** EVERY ALLOCATION COUNT.

I've always loved writing code, and I don't really do it anymore. Models wrote all of furb, I didn't type a line of it. For a long time AI was just one more tool for me, like for nearly everybody I knew, and when people began to let it write everything I had a hard time with that, for months. What got me over it was that I don't only like to write things. I like to make them smaller and more correct, and it turned out that you can do that with agents too, you just count tokens where I used to count allocations.

Compilers have a word for it, they *lower* your code. They take the nice abstract thing that you wrote and turn it into something a bit simpler, then into something simpler again, until they arrive at instructions that the machine can just run. In November I wrote this to my agent:

> cost optimization is then lowering a `prompt` call into code (adding determinism), until it cannot be lowered anymore

Take an instruction that half of us have in some `AGENTS.md`: for every bug, write a failing test first, then fix it. The model has to read that, remember it while it's deep in your code, and then really do it, and you only find out afterwards if it did. But if you look at it the way a compiler would, only two steps in there need a model at all, which are writing the test and writing the fix. Running the test to see that it really fails, checking that it's still the same test afterwards, running it again, giving up at some point: all of that is just code.

## The second bug needed no instructions

I tried that on [humanize](https://github.com/python-humanize/humanize), a Python library that turns numbers and dates into something you can read. It said `1000.0 kB` where it should have said `1.0 MB`. furb wrote a failing test for it and then the fix, like any other agent would, and after that it got this message:

> I want every bug in this project fixed this way. Save it as a skill of this project with a short function `tdd(bug)`: the new test has to fail first, and nobody may change it until it passes. Give up after five tries.

So that's the next script that I didn't want to write in May, and this time I only had to say what I liked about what it had just done. It wrote [the function](https://github.com/uael/furb/blob/main/docs/site/tdd.py) into a file in the project, where you can read it, change it and commit it. It asks the model for a test, runs it, and refuses to go on if that test doesn't fail. Then it asks for the fix, at most five times in all, and after each try it does this, where `kept` is its own copy of the test file:

```python
if await bash(f"cat {shlex.quote(file)}", ok=None) != kept:
    await bash(f"cat > {shlex.quote(file)}", stdin=kept)
    said = f"You changed {file}. It is restored, and this try is lost."
    continue
```

That closes this hole. (There are others. It only watches the one file, so a model could still change a fixture somewhere else.) If the test is still the same, the function runs it, and then all the others, and when everything passes it's done. After the fifth try it gives up and shows you what the tests said last.

Then the conversation got emptied with `/clear`, and the next bug was reported like this, without a word about tests:

> For a time in Los Angeles where it is still today, `naturalday()` says “yesterday”.

![A session of furb on humanize. The saved function tdd fixes the next bug after /clear: the new test fails first, then it passes, and all 652 tests in tests/ with it.](https://raw.githubusercontent.com/uael/furb/main/docs/blog/bugs.webp)

Recorded with Claude Sonnet 5.6. The film shows the waiting faster.

It's a different bug and an empty conversation, and the model still called `tdd` right away. The function asked it for a test, ran that and saw it fail, asked for the fix, and this time the first one was good, so it ran the 652 tests in `tests/` and was done. That took 28 seconds with Claude Sonnet 5.6, and 7 cents at API prices.

It knew about `tdd` because furb had added a line to `AGENTS.md`, and that's an instruction again, so a model can miss it. If you want to be sure, press Ctrl+Y. Then the message box takes Python, and what you type there runs in the same place as the programs of the model, with the same variables and the same functions, so you can just call `await tdd("...")` yourself. That's the only code I still write by hand. (You can get a part of this with hooks in other agents. What I like here is that it's one function, and you can read it from top to bottom.)

You can do this with anything that you catch yourself explaining for the second time. And since today furb also does it without being asked. The model writes little functions for its own work all the time, and when it has called one of them in four replies or more, furb asks it in the next break if a later session could use it too. That's brand new, and it hasn't kept one of mine so far, so I can't tell you how good it is at choosing. But if it works, it builds its own set of tools for your project while you work on other things. When it keeps one you get a line that says so, and an undo.

## It reads its own source

If you let a model write programs, it has to know which functions there are. So I had documentation written for it, and a long list of rules on top, and by July the model had to read some 35,000 tokens of code, docs and rules before I could say hello. They didn't even agree with each other anymore. I'd started all of this because I hate it when a spec drifts, and now my agent had one that did.

So I deleted the docs and the rules and only gave the model the source code of the program that it was running in. The first task that I tried it on went wrong. But I could ask it afterwards what had confused it, and that turned out to be worth a lot. Once it told me that everything was committed when `git commit` had failed, because `bash` had given it an exit code and it hadn't looked. You can write a rule about that, and I had a whole list of such rules. Or you can change `bash` so that it raises an exception when a command fails, like any programmer would expect. (That's why my two lines say `ok=None`, it means that a failure is fine.) After six days of changes like this one, the version without any docs solved its first task of the benchmark, with all of its 80 tests, and soon it did almost as well as the one with docs.

That was still almost 20,000 tokens of code, and you can imagine how I felt about that. Today it's [one Python file](https://github.com/uael/furb/blob/main/crates/furb-agent/text/engine.py) of a bit less than 6,000, which is the manual and the program at the same time.

The window is Python too, and the agent can add to it while you're looking. I asked for Snake above the message box, so that there's something to do while it works. It wrote a hundred lines, and 37 seconds after I had asked I could play it, in the window that was already open:

![Snake above the message box of furb, in the window where somebody had asked for it 37 seconds before.](https://raw.githubusercontent.com/uael/furb/main/docs/blog/snake.webp)

The moment in which it came in, recorded with Claude Sonnet 5.6.

You can ask for less silly things, like your open pull requests next to the chat or your test results in the top row. Tell it to keep them, and you have them in every project.

## How do you save a while loop?

All of this was still in TypeScript. I've never really liked Python, but in August I moved to it anyway, because it needs fewer tokens to say the same thing, and because its types are still there when the program runs, so I can write `ask(bool, ...)` and check that what comes back is a `bool`. And then I walked into the hardest part of all this.

Let's say your laptop restarts while the agent is working. With tools that's no problem, because a session is a list of messages, you load it and go on. In furb it's a program that is somewhere in the third round of a loop, with all its variables, in the middle of a line, waiting for an answer. If you just start it again it does the first two rounds again, and you pay for them again.

The normal Python has no way to write a running program to disk. A friend told me about [Monty](https://github.com/pydantic/monty), a small Python from the people behind Pydantic, which does, and I was convinced that this was the future of the project. It was also very young, and a lot of normal Python code didn't run in it yet. So I made a fork, and we taught it generators and decorators and a whole event loop, and since there was always just one more thing missing, that went on for four months and 595 commits.

And then I didn't even rely on it. I was changing furb every day, and a program that an old version had saved didn't open in the new one. So furb also wrote down everything that a program ever got from outside, in order to run it again from the top and hand it the old answers, and if it didn't come out the way it went in, it refused to open the session. On the morning of 4 November it refused to open mine, which had 169,463 entries in that list by then. I had a second session that was working on a fix for exactly this problem, and that one didn't open either. In the afternoon I finally got the first one back, and I typed:

> I'm back!! I lost you for a very long time.

That's how it went until December.

## Why it stopped

On 21 December the session did open, and it had a loop that couldn't stop, and it stopped anyway, the whole day. At 14:42 I typed "you stopped again. DO NOT CLOSE THIS PROMPT", at 16:40 "running ? if no do something now !!!!", and by 19:42 all I had left was "sad".

The next day there was a new Opus, and I asked it to have furb rewritten from scratch, not for the first time, and to challenge everything that I had done with Monty. It told me, more or less, to throw it away and take the normal Python. In August I had been running that one inside of WebAssembly, to keep it away from my files, and in there all of its memory is one single block. So Python doesn't have to know how to save anything. Whenever it's waiting for something, you can copy the block to a file, and your loop is in there somewhere, in its third round, in the middle of the line.

I don't know why I didn't see that in August.

What had stopped my loop I only found out yesterday, when I had another agent go through what's left of the logs. At 08:47 there was nothing wrong with it. It was waiting for the model to answer, and the model had answered, as it always does, with a program. But it was just upgrading furb and wanted to let that finish first, so its program did nothing, which in Python you write as `pass`. Now, furb only asked the model for its next step when something new had happened, and nothing ever happens in a `pass`. So the loop was waiting for the model and the model was waiting for furb, all of them very patiently, until I came back and typed something rude.

That one can't happen anymore. In the version that you can download now, a model that still owes an answer gets asked again, and if that doesn't help, furb comes and asks you. It's also the first version in which I've been able to keep my sessions. And this is my loop in it:

```python
while not await ask(bool, "Is everything on the list done?"):
    await ask(str, "Then go on with the next thing on it.")
```

(Here it's the model that decides when it's over, and it can be wrong about that. If there's a command that can tell, I take the command.)

## I don't sit next to it anymore

In May I sat next to a bash script and pressed Ctrl-C. Now I go running in the morning, with my phone in my pocket and my AirPods in, and talk to my agents. I tell one of them what I want, it passes that on to the others, and it tells me how things are going. They're on two MacBooks and a Windows PC that are all connected to each other. The PC also runs the model that turns my voice into text, so that part is free. And when I'm at my desk I hold the space bar and speak French, and English appears in the message box while I'm still talking.

None of that is built into furb. These are kits, which is what I call the extensions, a folder with some Python in it. Git is a kit. The list of agents is a kit, and so are the providers, which is why I can have Claude, ChatGPT and OpenRouter in there at the same time. Even the thing that installs kits is a kit, and if you take them all away there's nearly nothing left. So if something about furb annoys you, you don't have to wait for me to change it. Tell it what you want, like I did with Snake.

## Is it cheaper?

![What each try cost, on 26 feature requests, two tries each. Claude Sonnet 5.6: furb $0.46 a try, Pi $0.59, both solved 41 of 52. GPT-6.2 Sol: furb $0.31 a try and 35 of 52 solved, Pi $0.38 and 37 of 52.](https://raw.githubusercontent.com/uael/furb/main/docs/cost.svg)

I gave furb and Pi [the same 26 feature requests](https://github.com/uael/furb-bench) from real projects, twice each, with the same models. furb was about a fifth cheaper with Claude Sonnet 5.6 and about a sixth with GPT-6.2 Sol. With Sol I think I know why, because one program can do several steps, so furb asked the model 18 times per request where Pi asked it 33 times. With Sonnet they both asked about as often, and I don't know yet where the difference comes from.

Who solves more I can't tell you either. With Sonnet it was a tie, with Sol Pi was ahead by two, and 52 tries are too few for that anyway. I'm also the one who made furb, and I'd tried earlier versions of it on the same requests and fixed what went wrong. So please don't just take my word for it, all the runs are in there.

(I've only had the tokens for ten of them with Claude Code and Codex, and that was with an older furb. With Sonnet it cost $0.49 per request and Claude Code $0.74, or about $0.60 if you pay Claude Code by API key. With GPT-6.3 Astra it cost $0.89 and Codex $1.55. Each of them solved 8 of the 10.)

## Try it

furb doesn't ask before it runs something. It's YOLO by default, that's on purpose and it's going to stay like that. On a Mac its commands can only write to your project and a few caches, but they can read everything and use the network, and on Linux nothing holds them back at all. If that makes you nervous, which I'd understand, start a container first. Then furb has the network and the folder that you're in, and nothing else of yours:

```sh
docker run -it --name furb-try -u "$(id -u)" -e HOME=/tmp \
  -v "$PWD":/work -w /work buildpack-deps:scm bash -l
```

And in there, or directly on your machine:

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
. ~/.profile
furb
```

Type `/demo` first. It fixes a small bug while you watch, in a project of its own, and you don't need an account for that. After that it takes your ChatGPT plan, an API key or a local model. It also takes your Claude subscription, but Anthropic hasn't approved furb and could restrict your account for it, so [read this](https://github.com/uael/furb#claude) before you do that.

A few things to try once you're in:

- It can start other agents. Ask for five bugs to be fixed by five agents at the same time, and you see them next to the chat, where you can open each one and talk to it.
- You can close the terminal, and everything goes on. Type `furb` in the same folder to get back to it, or `/fleet` to have your sessions on your phone.
- `/import` brings your instructions and skills along from Claude Code, Codex or Pi.
- `/kits` has the ones that are ready to install, such as a browser, MCP servers, plan mode, or rewind, which takes you back to an earlier message with your files. The two for talking are `/install dictation` and `/install voice`.

It's new, and I'm sure that you'll find bugs that I haven't. Please [tell me about them](https://github.com/uael/furb/issues).
