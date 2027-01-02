# I got out of bed to see if my coding agent was still alive

*Abel Lucas, 2 January 2027*

On the evening of 5 November I got up because furb, the coding agent that I'm building, was stuck. I told it to keep everything on track by itself this time, so that I'd wake up to the ten things that I wanted most, finished. An hour later I was up once more. Nothing had happened on GitHub for more than an hour, and the window of the session that was supposed to do the work said:

> The life is not open

A life is what I called a session at that time, so this one was dead. I had a second session that still worked, and I asked it to bring the dead one back. It could copy the whole thing and patch the copy if it had to, because I really needed the work to start again. At 23:47 I added:

> be careful because I guess that if you make a mistake you will die as well

In the morning only the second one was left. At five past seven I asked it:

> You mean that you're the only life ? you failed to resume the previous one ?

I've been making [furb](https://github.com/uael/furb) since June, next to my job, and you use it like Claude Code or Codex. (A furb is a sweater for dogs, and a program like this one is called a harness. I couldn't resist.) I used it to work on furb itself, so on a bad day the session that was repairing another session didn't open either. Today I'm putting it out for everybody, and what has changed since that night fits into a loop of five lines, which kills furb in the middle and goes on. To show you why that took me until December, I have to explain how a coding agent can die at all.

## A chat can't die

Everything that an ordinary agent does is a conversation. The model names a tool, the tool runs, the result goes below it, the model names the next tool. When you close your laptop you have a list of messages on your disk, and to open the session again you load that list.

In May I wanted more than that. I had Claude write me a bash script that reviewed a big change and fixed what it found, round after round, until Claude returned "OK". By the next morning it had returned "OK", and I read the diff.

> that's weird it saturated since I still see comments mentioning "generated C bindings" and I still see nits

It wasn't done, it had only said so. My script sat outside of the agent, and all that it got from Claude was text. I wanted to have the loop on the inside, with a real condition, where it can ask a question and get a list back, or a yes or a no. Then I saw [Pi](https://pi.dev), a whole coding agent that Mario Zechner had made and that you can extend in nearly every direction, and it showed me that I didn't have to stop at a script. On 14 June I made the first commit.

So in furb the model doesn't get a list of tools. It answers with a Python program, and that program reads the files, runs the tests, asks a model something in the middle with `await ask(bool, "Is this done?")`, looks at the answer and goes round once more if it has to. Pi and Claude Code have got something like it since, next to their tools. In furb there is nothing else, and that's why it could die.

## A program can

A program in the fourth round of a loop can't be saved like a chat. It has variables, and it's waiting in the middle of a line. What furb did was to keep a diary of everything that the program had ever been told from outside. To open the session again it ran the program from its first line, and each time the program asked for something, it read the old answer to it from the diary.

That only works if the program does exactly the same things in its second life. But if it puts an object into a question, for example, Python may write `<A object at 0x7f3a10>`, and that address can be a different one after the next start. Then it asks something that the diary has no answer to, and the session doesn't open.

One of my sessions had 169,463 entries in its diary. I had named it "the one", and it contained everything I wanted to achieve with furb. On 4 November it didn't open, and the session that was repairing exactly this bug didn't open either. Then my laptop ran out of memory and crashed. In the afternoon I had it back, and I typed this to it:

> I'm back!! I lost you for a very long time.

By the next evening it was gone. It had drifted, then become unusable, "then just died", as I wrote to another agent, and a new session that should have taken over had failed as well. The window that I got out of bed for was my next attempt to replace "the one".

## Round 4

On 22 December there was a new Claude Opus. I asked it to rewrite all of furb, and it told me to take the normal Python and run it inside WebAssembly, which browsers use to shut in the programs of a page. That solved both of my problems. All the memory of a program in there is one single block of bytes, with its variables, its functions and the line in which it's waiting, so furb can copy it into a file now and then. And a program in there has no clock, no random numbers and nobody beside it that could disturb it. When furb tells it the same things again, it does the same things again, down to the last byte, and even that address of an object is the same. So the diary finally works, and it only has to go back to the last copy.

This is the loop that I promised you. In each round it prints the number of the process that it's running in, and in round 4 it kills that process. Press Ctrl+Y in furb, so that the message box takes Python, and paste it. It doesn't need an account.

```python
for n in range(1, 9):
    if n == 4:
        await bash("kill -9 $(ps -o ppid= $PPID)")
        print("furb was killed, and is back")
    print(n, await bash("sleep 1; ps -o ppid= $PPID"))
```

`kill -9` leaves a process no time to save anything on the way out. This is what the loop printed on my Mac:

```
1 12256
2 12256
3 12256
furb was killed, and is back
4 12797
5 12797
6 12797
7 12797
8 12797
```

Process 12256 was gone, 12797 had taken over, and it was still round 4. This is what happened in between:

1. In rounds 1 to 3, furb wrote the result of each command into the diary, together with what the program did next, before it started the next command.
2. `kill -9` ended the process, and with it everything that was only in memory.
3. The new process loaded the last copy of that memory and ran the program again from there. Each time it asked for a command that furb had already started, furb started nothing and gave it the result from the diary, so nothing ran a second time.
4. When the diary had no more answers, the program stood in round 4, exactly where it had been, and from there on its commands were real again.

All of that took about a second. A command that's running at such a moment doesn't even notice, because it's a process of its own, and it leaves its result on the disk for when furb is back.

Since 22 December I've been able to keep my sessions, for the first time.

## Before you try it

```sh
curl -fsSL https://uael.github.io/furb/install.sh | sh
```

Then run `furb` in a project and tell it about a bug in plain words, like "The date in the footer is a day behind." When you like how it fixed that, ask for a function that fixes every bug this way, and furb saves it in your project and calls it on the next bug. Such a function can run the tests itself and ask the model only for the fix. When that has failed a few times, it gives up and leaves your files as they are then, so that you can take over. If you miss something in furb, like your open pull requests beside the chat, you ask for that too, and furb adds it to its own window.

furb runs commands without asking, and that's on purpose. On a Mac they can only write to your project, the temporary folders and some caches, but on Linux they can change whatever you can, so commit your work first or [use a container](https://uael.github.io/furb/start.html#run-it-in-a-container). Your Claude subscription works in it, which was important to me, because this much work would be too expensive for me at API prices, but Anthropic hasn't approved it and could restrict your account. [Read this](https://github.com/uael/furb#claude) before you connect it. A ChatGPT plan, an API key or a local model works too.

It doesn't make the models smarter. On [26 feature requests, each tried twice](https://github.com/uael/furb-bench), it solved as many as Pi with Claude Sonnet 5.6, 41 of 52, and two fewer with GPT-6.2 Sol. It did cost less than Pi, by 22% and by 17%, but I had tried earlier builds on some of the same tasks and changed furb after that, which may give it an advantage. And if one of your sessions ever doesn't open again, please [tell me](https://github.com/uael/furb/issues).

## Still alive

I started programming with plugins for Diablo III bots, and later I wrote most of [a Bluetooth stack](https://github.com/google/eiffel). In that kind of work you know where each allocation happens and how your data lies in memory, and I liked that. So it took me a while to accept that an AI would write my code, and by now I haven't typed a single line of this version of furb. But I still decide what it should be, and I still don't stop until it's as small and as correct as I can get it, which turned out to be the part that I enjoy.

On New Year's Eve somebody asked me what furb lets me do that I couldn't do in Claude Code. I had no single thing to name, because what has changed is that I can have whatever I think of. It feels like coming back to life.
