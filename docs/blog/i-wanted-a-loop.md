# I wanted a loop, so I wrote my own coding agent

*Abel Lucas, 2 January 2027*

This is how I came to write my own coding agent. It's called furb, it's open source, and you use it like Claude Code or Codex. But the model in it doesn't call tools. It writes Python programs, with loops in them, and I can type such programs into the same conversation. I started it because I needed one loop and couldn't get it right.

I was a heavy user of Claude Code. Before any code, I let Claude ask me questions until it understood what I wanted. From my answers it wrote a spec, and then I had other Claude sessions look for holes in that spec and fix them, round after round. The idea was to go on until they didn't find any. On a complex plan that could take more than twenty rounds, and after every one or two I had to clear the context by hand, because Claude gets worse when it fills up.

It was slow, and they always found something more, so I never knew when to stop. I also couldn't check what every round had changed. At the end the spec was long, it wasn't in my own words anymore, and sometimes it no longer said what I had said. When I noticed that, the code was already built on it, and I had lost days and millions of tokens.

But what I wanted was already written down, in the conversation with my answers. So I dropped the spec and kept the conversation. Claude Code can fork a session, which gives you a copy that knows everything up to that point. I forked it to do the work. Then I went back to the original, forked it again, gave that copy the complete diff, and had it fix whatever didn't match what I had said. I repeated that until there was nothing left to fix. I had to start each round myself, though, so I wanted a script for it.

One evening in May 2026 I had Claude write one in bash, for a big change that replaced C code with Rust. It didn't fork anything yet. It gave Claude the whole diff and told it to make that ready for production, or to answer "OK" if it already was. It went on until the answer was "OK", fifty rounds at most. The next morning the script had ended, and I still saw comments in the diff about C code that we didn't have anymore. Claude had said OK too early. So I had the prompt made stricter, and that made it worse. An hour later I killed the loop.

A week later I had the next one, for another project, and this one did fork the conversation. I left the condition out on purpose. It started one round after the other for as long as I let it, and I stopped it with Ctrl+C.

## From a script to an agent

I had other scripts before these two, and each of them knew exactly one way of working. When I wanted to work a little differently, I had to change the script. I wanted to have the loop inside the agent instead: a real loop, with a real condition, that can ask the model something and do something with the answer.

What made me start was [Pi](https://pi.dev), the coding agent of Mario Zechner. I was very impressed by how he made it, by its terminal interface and by how far you can extend it. It told me that I could go further than a script and make my own. On 14 June I made the first commit. The project was called Brume then, and the message says "an agent harness where the model writes its own loop".

Most coding agents work with tool calls. The model gets a list of tools, one that reads a file, one that runs a command and so on. It picks one, gets the result, and picks the next one. If you tell it to go on until everything is done, nothing but the model decides if it really does.

In furb there's no such list. The model answers with a Python program, and furb runs it while the model is still writing the rest. In that program, reading a file is a function, running a command is a function, and asking a model is a function too. Today I'd write the script from May like this. The model gets the diff by itself:

```python
for _ in range(20):
    findings = await consult(list[str], "Review the whole diff. What isn't ready yet?", fork())
    if not findings:
        break
    await consult(str, "Fix this:\n" + "\n".join(findings), fork())
else:
    raise Refused("20 rounds, and the last review still found something")
```

`fork()` makes a copy of this conversation, so each copy knows everything that I said, and its context isn't full of the rounds before. That's what I had done by hand. `consult` gives the copy a job, waits for its answer and closes it, and here the first answer has to be a list. When the list is empty, the loop is over, and after twenty rounds it ends with an error, so I know which of the two it was. The model can still be wrong about the list, like Claude was with its "OK". If I don't trust it, I run the tests there as well, or let a second model do the review.

In bash I could write that loop too, of course, and the second script even forked the conversation. But I had to leave the agent for it, and all that my scripts did with Claude's answer was to print it, or to look for an "OK" in it. Here the loop is in the same place as the work, and I get a real list back. When I want it differently I say so, and the model writes the loop again. And when a loop is good, furb can save it as a skill. It's a function then, and in any later session you call it by its name on the next change or the next bug, such as `await review()`.

I can also press Ctrl+Y and type such a program into the message box myself, and everything that the agent can do there I can do too. Claude Code has a command called /goal, which keeps the agent working until a goal is reached. In furb I don't need a command for that, because I can write it as a `while` loop. I still find that extraordinary.

I'm not the first one who lets a model write code instead of calling tools. There's [a paper from 2024](https://arxiv.org/abs/2402.01030) about it, and while I was working on mine, Pi and Claude Code both added something in that direction. I see furb as a proposal for what an agent could look like.

The models aren't trained for this yet. They're trained to call a tool and look at the result, and not to write a program that goes on for an hour.

## Only the code

At first I wrote documentation for the model, so that it knew which functions it had. By July that was about 35,000 tokens of code and documentation, before I had typed a word. And it was the same problem as with my specs: two descriptions of the same thing, and they drifted apart.

So I tried to give the model only the code that runs its programs, with no documentation at all, to see what happens. I was running a benchmark with the newest Claude models at the time. The first run without documentation failed. Six days and many small changes later one solved its task, and soon the results were almost as good as with the documentation.

Then I knew that this was the way to do it. These models are made to read and write code, and code does exactly what it says. When the model misunderstands something, the code has to become clearer first. What code can't say stands above it, in about 450 words.

Keeping it small was harder. I had it down to 7,000 tokens in September, by December it had grown to 26,000 again, and now it's [one file](https://github.com/uael/furb/blob/main/crates/furb-agent/text/engine.py) of less than 6,000. Every agent in furb reads that code first.

## I kept losing my sessions

The biggest problem was saving a session. When an agent only calls tools, its session is a list of messages, and you can load it again tomorrow. In furb it's a program in the middle of a loop, with variables and with functions that are still running. If I close furb there, or update it, the program has to go on from exactly that point.

The first version was in TypeScript, and I never got that right there. I even had to patch QuickJS, the JavaScript engine that ran the programs. And there was a second problem. I wanted to ask the model for a yes or no, or for a list, and get exactly that. In TypeScript the types are gone when the program runs. In Python they're still there, so I can write `ask(bool, ...)` and check that the answer is a `bool`. I had never really liked Python, but with TypeScript I was at a dead end. Then I came across [an article](https://ai.satyajit.si/articles/prime-agent) about an agent that works in a Python session, and in August I started again in Python.

Then a friend told me about [Monty](https://github.com/pydantic/monty), a small Python that Pydantic makes for running the code of models. I was convinced that this was the future of the project. But it was very young, so much was missing, and I put months of work into my own version of it.

And I still lost my sessions. I tried to use furb for my job in November, and it went very badly. They came back different from how I had left them, or they didn't open at all. The worst was a session about furb itself, which I had named "the one". It held everything I wanted to achieve with furb. It drifted, then it became unusable, then it died. I couldn't get it back. I started a new one that was supposed to make things stable and then take over, and that one failed as well.

On 22 December I asked a new Claude Opus to rewrite furb, and to question everything I had done with Monty. It told me, more or less, to stop. If you run the normal Python inside WebAssembly, all its memory is one block, with the variables and the place where the program is. You can save that block and load it again, and you don't need your own Python at all. It was right, and I don't know why I didn't go for that from the start. Since then I've been able to keep my sessions, for the first time.

## I didn't write a line of it

I've always loved writing code. I wrote most of [a Bluetooth stack in C](https://github.com/google/eiffel), and after that a lot of Rust. I could spend a long time on getting rid of one more allocation, or on types that don't let you do the wrong thing. When people began to let AI write their code I had a lot of trouble with that, and it took me months to get over it.

What helped is that I like creating things, and I like optimizing them, and I can still do both. I want the instructions for an agent to be as short and as correct as I wanted my code to be. I can't read everything anymore that the models write for me, so the hard part now is to know what I have to look at.

With furb I wanted to find out if I could build a whole project this way. It was rewritten many times. The models are very good at writing code, but I find them quite poor at changing it when the direction was wrong. So each new and stronger model was also a chance to start over, and to learn from the mistakes of the last version. I didn't write a single line of this one. The only code I type is Python in the message box, when I want a loop.

## What I use it for

I have a lot of things I want to build, and I was spending too many tokens. It's terrible to sit at the end of your limits and not be able to do anything. So whatever can be code should be code. It does the same thing every time, and I only need a model for the steps that take thinking.

Nearly everything in furb is a kit, which is a small folder of Python, and when something bothers me I ask for it to be different. When I hold the space bar and speak French, English appears in the message box. That's a kit. Another one lets me talk with my agents on the phone. When I go running in the morning I have my AirPods in and tell them what to do, and they work on two MacBooks and a PC that are connected to each other. I couldn't do any of this before.

furb can also keep a function that the model wrote. It writes small ones for its work all the time, and when it goes on using one, furb can save it so that later sessions have it too. There's a line about it then, with an undo. I want it to get better by itself like that. But this version is only a few days old, and I haven't had the time yet to really use everything that it can do.

## What isn't good yet

A lot can happen on the screen at the same time, and then it's hard to follow. And I'm bad at explaining what furb is.

I've compared two trial builds of furb 0.6.0 with Pi on 26 feature requests in open-source projects, one in each of two rounds. At list prices furb cost 22% less with Claude Sonnet 5.6 and 17% less with GPT-6.2 Sol. With Sonnet both solved 41 of 52. With Sol furb solved 35 and Pi 37, so I can't say that it solves more. I had tried earlier versions of furb on twelve of these tasks and changed it after what went wrong there, which may give it an advantage. [All the runs are here.](https://github.com/uael/furb-bench) I'd like to do many more, but I don't have the tokens.

It works with a Claude subscription, but Anthropic hasn't approved it and could restrict your account. I'd really like to ask them about that. Until then, [read this first](https://github.com/uael/furb#claude). It also works with ChatGPT, with an API key and with local models.

## Try it

furb doesn't ask you before it runs a command, and that's on purpose. On a Mac those commands can only write to your project, temporary folders and some caches, and on Linux they can change whatever you can. So commit your work first, or [start it in a container](https://uael.github.io/furb/start.html#run-it-in-a-container).

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

Then type `furb` in your project and say what you want in plain words, such as "The date in the footer is a day behind. Write a test that fails, then fix it." It writes a program for that, runs it, changes your files and tells you what it did. If you want to look at it first, type `/demo`. It fixes a bug in a small project of its own, and you don't need an account for that. The code is [on GitHub](https://github.com/uael/furb), and that's also where you can tell me what's broken.

I wanted a name with four letters that wasn't taken on crates.io, PyPI or npm. I found out that a furb is a kind of sweater for dogs. An agent like this is called a harness, so I found that very funny, and I kept it.
