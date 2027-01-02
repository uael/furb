# I wanted a loop, so I wrote my own coding agent

*Abel Lucas, 2 January 2027*

furb is an open-source coding agent. You use it like Claude Code or Codex, but the model in it doesn't call tools. It writes Python programs with loops and conditions in them, and I can type Python into the same conversation myself. I started it last June because I needed a loop for my own work that I couldn't get right with a script. Getting from there to something I can work with took me more than half a year, several rewrites and a lot of lost sessions.

Before that I was a heavy user of Claude Code. I let Claude ask me questions until it understood what I wanted, so that it could write a spec from my answers before there was any code. Then I had other Claude sessions look for holes in that spec and fix them, round after round, until they didn't find any. That was the idea, at least. On a complex plan it could take more than twenty rounds, and since Claude gets worse when its context fills up, I had to clear it by hand after every one or two of them.

It was slow, and because they always found something more, I never knew when to stop. I also couldn't check what every round had changed. By the end the spec was long, it was no longer in my own words, and sometimes it didn't even say what I had said anymore. When I noticed that, the code was already built on it, which had cost me days and millions of tokens.

But what I wanted was already written down, in the conversation where I had answered all those questions. So I dropped the spec and kept the conversation. Claude Code can fork a session, which gives you a copy that knows everything up to that point, so I forked the session and had the copy do the work. When it was done I went back to the original, forked it again and gave the new copy the complete diff, to fix whatever didn't match what I had said. I repeated that until there was nothing left to fix. I still had to start every round by hand, though, so I wanted a script for it.

One evening in May 2026 I had Claude write me one in bash, for a big change that replaced C code with Rust. It didn't fork anything yet but gave Claude the whole diff and told it to make the code ready for production, or to answer "OK" if it already was. That could go on for fifty rounds at most. The next morning the script had ended, but I could still see comments in the diff about C code that we didn't have anymore. Claude had said OK too early. I asked for a stricter prompt, which only made it worse, and an hour later I killed the loop.

A week later I had the next script, for another project. This one did fork the conversation. I had left the condition out on purpose, so it just started one round after the other until I stopped it with Ctrl+C.

## From a script to an agent

I had other scripts before these, and they all had the same problem: they knew exactly one way of working. Whenever I wanted to work a little differently, I had to change the script. What I really wanted was a loop inside the agent, with a real condition, that can ask the model something and then decide what to do with the answer.

What finally got me started was [Pi](https://pi.dev), Mario Zechner's coding agent. I was very impressed by how he made it, by its terminal interface and by how far you can extend it. Seeing Pi made me think that I could go further than a script and make an agent of my own. On 14 June I made the first commit, and its message says "an agent harness where the model writes its own loop". The project was called Brume then.

Most coding agents work with tool calls: the model gets a list of tools, say one for reading a file and one for running a command, then it picks a tool, waits for the result and picks the next. You can tell it to go on until everything is done, but then it's the model that decides if it really is.

In furb there's no such list. The model answers with a Python program, which furb starts to run while the model is still writing the rest. In that program, reading a file is just a function, like running a command or asking a model, so all of them can go into a loop or behind an `if`. Today I'd write my script from May like this, and the model gets the diff by itself:

```python
for _ in range(20):
    findings = await consult(list[str], "Review the whole diff. What isn't ready yet?", fork())
    if not findings:
        break
    await consult(str, "Fix this:\n" + "\n".join(findings), fork())
else:
    raise Refused("20 rounds, and the last review still found something")
```

`fork()` makes a copy of this conversation. The copy knows everything I said, but its context isn't full of the earlier rounds, which is what I had been doing by hand. `consult` gives the copy a job and closes it once it has answered. Because I ask for a `list[str]` here, I get a real list back, while my scripts only printed what Claude said or searched it for an "OK". When the list is empty the loop is over. If that doesn't happen within twenty rounds it stops with an error, so I know whether the review found nothing more or the rounds ran out. The model can still be wrong about the list, of course, like Claude was with its "OK". If I don't trust it, I can run the tests in the loop as well or let a second model do the review.

I could write this in bash too, and my second script already forked the conversation. But for that I had to leave the agent, while here the loop is in the same place as the work. When I want it to behave differently I say so, and the model writes it again. I can also press Ctrl+Y and type such a program into the message box myself, because whatever the agent can do there, I can do too. Claude Code has a command called /goal that keeps the agent working until a goal is reached. In furb I don't need a command for that, because I can write it as a `while` loop. I still find that extraordinary.

I'm not the first to have a model write code instead of calling tools. There's [a paper from 2024](https://arxiv.org/abs/2402.01030) about it, and Pi and Claude Code both added something in that direction while I was working on furb. I think everyone is slowly getting to the same idea. furb is my proposal for what an agent could look like without any tool calls.

## Code that stays

When a loop like this works well, I can ask furb to save it as a skill. Then it's a function with a name, such as `await review()`, which I or the agent can call in any later session. furb can also do that by itself. The model writes small functions for its work all the time, and if it keeps using one of them, furb can save it for later sessions. It tells me when it does, so I can undo it. For me that's one of the main arguments for furb, because it means that the agent can make its own tools and keep improving them. But this version is only a few days old, and I haven't had the time yet to really use everything it can do.

I can change furb itself too. Nearly everything in it is a kit, which is a small folder of Python, so when something bothers me I ask for it to be different. When I hold the space bar and speak French, for example, English appears in the message box. That's a kit, and so is the one that lets me talk with my agents on the phone. When I go running in the morning I have my AirPods in and tell them what to do, while they work on two MacBooks and a PC that are connected to each other. I couldn't do any of this before.

There's also a simpler reason why I want so much of this to be code. I have a lot of things I want to build, at work and for myself, and I was spending too many tokens. It's terrible to hit your limits and not be able to do anything anymore. Code does the same thing every time without asking a model, so I can keep the model for the steps that take some thinking.

## Only the code

The model has to know which functions it can use in its programs, so at first I wrote documentation for them. By July the code and the documentation came to about 35,000 tokens, before I had typed a word. It was the problem with my specs again, because I had two descriptions of the same thing and they drifted apart. So I tried to give the model only the code that runs its programs, with no documentation at all, to see what happens.

I was running a benchmark with the newest Claude models at the time, and the first run without documentation failed. Six days and many small changes later a run solved its task, and soon the results were almost as good as with the documentation. That's when I knew that this was the way to do it. These models are made to read and write code, and code does exactly what it says. When the model misunderstands something, the code has to become clearer first. I still need about 450 words above it, for the things that you can't tell from the code.

Keeping it small was harder. I had it down to 7,000 tokens in September, but by December it had grown to 26,000 again. Now it's [one file](https://github.com/uael/furb/blob/main/crates/furb-agent/text/engine.py) of less than 6,000, which every agent in furb reads before anything else.

## I kept losing my sessions

What gave me the most trouble was keeping a session. When an agent only calls tools, its session is a list of messages that you can load again tomorrow. In furb it's a program that may be in the middle of a loop, with variables and with functions that are still running. If I close furb at that moment, or update it, the program has to go on from exactly that point.

In the first version, which was in TypeScript, I never got this right, although I even patched QuickJS, the JavaScript engine that ran the programs. There was a second problem too. When I ask the model for a yes or no, or for a list, I want to get exactly that. In TypeScript the types are gone when the program runs, so I used JSON Schema for the answers. In Python they're still there. I can write `ask(bool, ...)` and check that the answer really is a `bool`. I had never really liked Python, but with TypeScript I was at a dead end. Then I came across [an article](https://ai.satyajit.si/articles/prime-agent) about an agent that works in a Python session, and in August I started again in Python.

A friend told me about [Monty](https://github.com/pydantic/monty), a small Python interpreter that Pydantic makes for running code written by models. I was convinced that this was the future of the project. But it was very young and a lot was missing, so I put months of work into my own version of it.

And I still lost my sessions. In November I tried to use furb for my job, which went very badly: my sessions came back different from how I had left them, or they didn't open at all. The worst was a session about furb itself, which I had named "the one" and which held everything I wanted to achieve with the project. First it drifted, then it became unusable, then it just died, and I couldn't get it back. I started a new session that was supposed to make things stable and then take over, but that one failed as well.

On 22 December I asked a new Claude Opus to rewrite furb and to question everything I had done with Monty. It told me, more or less, to stop. If you run the normal Python inside WebAssembly, all its memory is a single block that holds the variables as well as the point that the program has reached. You can save that block, load it again later and go on, without a Python of your own. It was right, and I don't know why I didn't go for that from the start. Since then I've been able to keep my sessions, for the first time.

## I didn't write a line of it

I've always loved writing code. I wrote most of [a Bluetooth stack in C](https://github.com/google/eiffel), then a lot of Rust, and I could spend a long time getting rid of one more allocation or finding types that don't let you do the wrong thing. When people began to let AI write their code I had a lot of trouble with that, and it took me months to get over it. I started to put what I know into files that the agents can use, which gave me better and better results. What I like is creating things and optimizing them, and I can still do both. It's just that now I want the instructions for an agent to be as short and as correct as I wanted my code to be. These days I actually have a lot of fun with it.

With furb I wanted to find out if I could build a whole project this way, and I didn't write a single line of this version. There were many before it. The models are very good at writing code, but I find them quite poor at changing it when the direction was wrong. So every new and stronger model was also a chance to start over and learn from the mistakes of the last version. I can't read everything that the models write for me anymore, so the hard part now is knowing what to look at. The only code I still type is Python in the message box, when I want a loop.

## What isn't good yet

A lot can happen on the screen at the same time, which makes it hard to follow. I'm also bad at explaining what furb is. And the models aren't trained for this yet: they've learned to call a tool and look at the result, not to write a program that goes on for an hour.

I've compared two trial builds of furb 0.6.0 with Pi on 26 feature requests in open-source projects, with one build in each of two rounds. At list prices furb cost 22% less with Claude Sonnet 5.6 and 17% less with GPT-6.2 Sol. I can't say that it solves more, because with Sonnet both solved 41 of 52, while with Sol furb solved 35 and Pi 37. I had also tried earlier versions of furb on some of these tasks and changed it after what went wrong there, which may give it an advantage. [All the runs are here.](https://github.com/uael/furb-bench) I'd like to do many more, but I don't have the tokens.

furb works with a Claude subscription, which was important to me because I'm not rich enough to use the API. But Anthropic hasn't approved it and could restrict your account, so [read this first](https://github.com/uael/furb#claude). I'd really like to ask them about that. It also works with ChatGPT, with an API key and with local models, and you can use all of them at the same time.

## Try it

furb doesn't ask you before it runs a command, and that's on purpose. On a Mac those commands can only write to your project, temporary folders and some caches. On Linux they can change whatever you can, so commit your work first or [start it in a container](https://uael.github.io/furb/start.html#run-it-in-a-container).

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

Then type `furb` in your project and say what you want in plain words, such as "The date in the footer is a day behind. Write a test that fails, then fix it." It writes a program for that, runs it, changes your files and tells you what it did. If you want to look at it first, type `/demo`, which fixes a bug in a small project of its own and doesn't need an account. The code is [on GitHub](https://github.com/uael/furb), where you can also tell me what's broken.

I wanted a name with four letters that wasn't taken on crates.io, PyPI or npm. Then I found out that a furb is a kind of sweater for dogs, and since an agent like this is called a harness, I found that very funny and kept it.
