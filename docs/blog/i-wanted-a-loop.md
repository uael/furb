# I got out of bed to see if my coding agent was still alive

*Abel Lucas, 2 January 2027*

On the evening of 5 November I got up because my coding agent was stuck. I steered it back to work and told it to keep everything on track by itself, so that I'd wake up to the ten things that I wanted most, finished. An hour later I was up once more. Nothing had happened on GitHub for more than an hour, and I wanted to see what was wrong this time. The window was alive, and there was one line in it:

> The life is not open

A life is what I called a session at that time. I asked another agent to bring this one back, and told it that it could copy the whole session and patch the copy if it had to, because I really needed the work to start again. At 23:47 I added:

> be careful because I guess that if you make a mistake you will die as well

And at five past seven in the morning:

> You mean that you're the only life ? you failed to resume the previous one ?

Both of them were running in [furb](https://github.com/uael/furb), a coding agent that I've been making since June, next to my job. You use it like Claude Code or Codex. I used it to work on furb itself, so on a bad day the session that was repairing another session didn't open either. Today I'm putting it out for everybody, and since 22 December I've been able to keep my sessions. I'll tell you what changed, but that only makes sense once you know why a coding agent can die at all.

## Why it isn't just a chat

Everything that an ordinary agent does is a conversation. The model names a tool, the tool runs, the result goes below it, the model names the next tool. When you close your laptop you have a list of messages on your disk, and to open the session again you load that list.

In furb there's no list of tools. The model answers with a Python program, and that program reads the files, runs the tests, asks a model something in the middle, looks at the answer and goes round once more if it has to. I wanted that because of something that I was doing by hand, again and again.

I was a heavy user of Claude Code in spring, and I've always hated the drift between what I say and what the spec says that I said. I had agents go over my specs for holes, sometimes for more than twenty rounds, and what came out was long and not in my words anymore. So I stopped writing specs and kept the conversation. Claude Code lets you fork it, and every fork has heard each of my answers. I gave one of them the work, gave the diff to the next one to compare it with what I had said, and did that again until there was nothing left to fix. It worked, and it was terribly tedious, because I had to start every round myself.

One evening in May I had Claude write me a bash script that would do the rounds for me, on a big change that replaced C code with Rust. It was a simple one. It handed the whole diff to Claude with the request to make it ready for production, or to return "OK" if it was. By the next morning it had returned "OK", and I read the diff.

> that's weird it saturated since I still see comments mentioning "generated C bindings" and I still see nits

It wasn't done, it had only said so. I had the prompt changed to make it pickier, that made it worse, and fifty-seven minutes later I typed "kill the loop." The script of the week after that had no condition at all, on purpose. It forked my conversation and fixed things for as long as I let it, and I ended it with Ctrl+C.

A script like that sits outside of the agent, and all that it gets from Claude is text. I wanted to have the loop on the inside, with a real condition, where it can ask a question and get a list back, or a yes or a no, and where I can change how it works by saying so.

## June

What made me begin was [Pi](https://pi.dev). Mario Zechner had made a whole coding agent, with a terminal interface that impressed me a lot and that you can extend in nearly every direction, and it told me: OK, I can go further than just a script.

On 14 June I made the first commit, "an agent harness where the model writes its own loop". One day later there was no other loop left in it, and the model had to write everything. I'm not the only one who had this idea, researchers [wrote about it](https://arxiv.org/abs/2402.01030) in 2024, and Pi and Claude Code have got something like it since, next to their tools. In furb there is nothing else.

I had chosen TypeScript, and with that I ended up in a dead end. When you ask a model "is this done?" you want a `bool`, but in TypeScript the types are gone by the time the program runs, so there were 166 lines that started the TypeScript compiler only to find out that I was waiting for a `bool`. In Python the types are still there, and `await ask(bool, "Is this done?")` is all you write. I've never really liked Python. In August I started again in Python.

So this is the script from May again, the way I can write it now:

```python
for _ in range(20):
    findings = await consult(list[str], "Review the whole diff. What isn't ready yet?", fork())
    if not findings:
        break
    await consult(str, "Fix this:\n" + "\n".join(findings), fork())
else:
    raise Refused("20 rounds, and the last review still found something")
```

`fork()` makes one of those copies that know what I said, and `consult` gives it a job and closes it when it has answered. The reviewer has to return a list of strings, and the loop is done when that list is empty. If the twentieth review still finds something, the whole thing fails and I hear about it. A reviewer can be wrong too, of course, like Claude was with its "OK", and when I don't trust it I have the loop run the tests as well.

I can let the model write a loop like this, or press Ctrl+Y and type it into the message box myself, where it runs in the same place as the programs of the agent. Claude Code has a command that keeps it working until a goal is reached. Here that can just be a `while` loop, and I find that extraordinary.

## July, or how I threw the documentation away

A model that programs with functions it has never seen has to be told about them. So there was documentation, and there were rules, and by July the model had to go through about 35,000 tokens of code and text before it got to my first word. And the text and the code didn't always say the same thing. It was the drift that I had hated in my specs, only this time I had made it myself.

What happens if it only gets the code? I tried it on a benchmark in which the agent builds something into a real project and is then checked by hidden tests. It failed. But now we could look at what had confused it. It had told me that everything was committed, for example, when `git commit` had actually failed: `bash` had returned an exit code, and the model hadn't looked at it. So we changed `bash`, and now a command that fails raises an exception. After six days of changes like that, a version that got no documentation at all solved its task and passed all 80 tests.

That's what really unlocked it for me. Code says exactly what it does, it can't say it any other way. The furb that you can download still starts like this: the model reads [the file that it runs in](https://github.com/uael/furb/blob/main/crates/furb-agent/text/engine.py), less than 6,000 tokens of Python, with about 450 words above it for what the code can't say.

## November

So, why did it die? A program in the fourth round of a loop can't be saved like a chat. It has variables, it has copies of itself at work, and it's waiting in the middle of a line. What furb did was to keep a diary of everything that the program had ever been told from outside. To open the session again it ran the program from its first line, and each time the program asked for something, it read the old answer to it from the diary. That only works if the program does exactly the same things in its second life. But if it puts an object into a question, Python may write `<A object at 0x7f3a10>`, and that address can be a different one after the next start. Then it asks something that the diary has no answer to, and the session doesn't open.

One of my sessions had 169,463 entries in its diary. I had named it "the one", and it contained everything I wanted to achieve with furb. On 4 November it didn't open, and the session that was repairing exactly this bug didn't open either. Then my laptop ran out of memory and crashed. In the afternoon I had it back, and I typed this to it:

> I'm back!! I lost you for a very long time.

The next evening I had to explain to another agent that "the one" had drifted, then become unusable, "then just died". I had started a new session that was supposed to get things stable and then take over, and that one had failed as well. The window that I got out of bed for was yet another attempt to take over from "the one".

There's another way, which is to save the running program itself. In August a friend had told me about [Monty](https://github.com/pydantic/monty), a small Python in Rust by the people who make Pydantic, which can write a paused program into a file. I was convinced that this was the future of the project. But it was young and a lot of Python was missing in it, so I had my own version, which has 595 commits by now, and I still didn't dare to do without the diary.

## December

On 21 December I finally had a loop that asked a model if everything was done and sent it back to work until it was. These are some of my messages to that session, all from the same day:

> **08:47** why stoped even with the loop ???
>
> **14:42** you stopped again. DO NOT CLOSE THIS PROMPT
>
> **16:51** running ? if no do something now !!!!
>
> **19:41** wesh
>
> **19:42** sad

("Wesh" is French for "yo".)

The first of these stops I can explain by now. The model wanted to wait for an upgrade, so it had answered with `pass`, which is Python for doing nothing. furb only asked it for a next step when something new had happened, and after a `pass` nothing had, so nobody asked it again until I typed. Today it's asked again while an answer is missing, and if nothing comes of that after a few times, furb asks me.

On the next day there was a new Claude Opus. I asked it to rewrite all of furb, and to challenge what we had done with Monty, and what it told me was, more or less, to stop. Take the normal Python and compile it to WebAssembly. In there all the memory of a program is one single block, so you can copy that block into a file, and when you load it the program is back in its fourth round, in the middle of its line. It doesn't have to go through its whole life again, only through what came after the last copy.

I'd already had that. In August my agent had run in the normal Python in WebAssembly for about a week, and then I had replaced it with Monty. I don't know exactly why I didn't go for it right from the start. But since that day I've been able to keep my sessions, for the first time.

## January

When I go running in the morning I have my phone in my pocket and my AirPods in, and I talk with an agent in French. It can talk to all the other agents that are at work, on my two MacBooks and on the PC, and have them do what I want.

That's a kit that I made for myself. A kit is a small folder of Python, and nearly everything in furb is one, so as soon as something doesn't suit me I can have it changed. You get mine with `/install voice`. With `/install dictation` I hold the space bar and speak French, and while I speak I see my words appear in the message box in English. `/fleet` connects the three computers, and I use all my accounts at the same time, those of Claude, the one of ChatGPT, and the models that run on the PC.

Something I've asked for many times is that furb makes its own tools and improves them. The model writes small functions while it works, and when it keeps using one, furb can keep it for later sessions and shows me a line where I can undo that. A loop like the one above can be saved as a skill, and then it's `await review()` in any later session, for the agent and for me. This version is only a few days old, so I haven't had the time yet to really use all of that.

On New Year's Eve I was asked what furb had done for me that I couldn't have had in Claude Code. I said that the question is badly put, because I can do everything now. In French I said "je me sens revivre", I feel like I'm coming back to life. I got into programming by writing plugins for Diablo III bots, later I wrote most of [a Bluetooth stack](https://github.com/google/eiffel) in C, and I've always hated allocations. When more and more people let AI write their code, I had a lot of trouble with that. I didn't type a single line of this version of furb. But what I like is creating things and making them as small and as correct as I can, and I still do that, and I have an enormous amount of fun with it.

## If you want to try it

Some things aren't good yet. When a lot happens at the same time, my screen is hard to follow. The models aren't trained for this, they've learned to call a tool and look at the result. And furb doesn't make them smarter. On 26 feature requests in open-source projects, each tried twice, it solved as many as Pi with Claude Sonnet 5.6, 41 of 52, and two fewer with GPT-6.2 Sol, 35 against 37. But it cost less than Pi, by 22% with Sonnet and by 17% with Sol, at list prices. Those were two trial builds, and I had tried earlier ones on some of the same tasks and changed furb after that, which may give it an advantage. [All the runs are here.](https://github.com/uael/furb-bench)

Your Claude subscription works in it. That was important to me, because I'm not rich enough for the API. Anthropic hasn't approved it, though, and could restrict your account, so [read this](https://github.com/uael/furb#claude) before you connect it. I'd really like to ask them. A ChatGPT plan, an API key or a local model works too.

furb doesn't ask before it runs a command, and that's on purpose. On a Mac its commands can only write to your project, the temporary folders and some caches. On Linux they can change whatever you can, so commit your work first or [use a container](https://uael.github.io/furb/start.html#run-it-in-a-container).

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

Run `furb` in a project and tell it about a bug in plain words, like "The date in the footer is a day behind. Write a test that fails, then fix it." You see the program that it writes for that, what it runs and what it changed. If you'd rather watch first, `/demo` repairs a small bug in front of you and needs no account. And if one of your sessions ever doesn't open again, please [tell me](https://github.com/uael/furb/issues).

I wanted a name with four letters that was still free on crates.io, PyPI and npm. A furb is a sweater for dogs, and a program like this is called a harness. I found that very, very funny.
