# The first hour

Each step takes a minute or two and works by itself.

1. **Open it.** `cd my-project`, then `furb`. Come back in a month, and `furb` in this folder opens the session that you used last. The first one is called `main`. Ctrl+N begins another one beside it, and until your first word the row under the input sets its folder, model, effort and kits.
2. **Say something real.** Take a task that you had to do today anyway, and say it as you would to a colleague. You see the program grow, and each line begins to run before the next is written. Beside a line stands what came of it. Once the work is done it folds into one row: press it for its steps, and a step for its lines and all that came of them.
3. **Interrupt.** Write while it works and press Enter: it goes on from there with your words. `■ stop` beside a command, pressed twice, ends it with the program that waits for it, and Esc twice ends all.
4. **Hand it things.** `@` brings a file, an image, a folder or an agent, `$` a skill and `/` a command. Ctrl+V pastes an image.
5. **Look at an agent.** When furb begins others, they stand in the side as long as they are needed. Press one: you see its work and can talk with it. `/sessions` still has those that ended, below Archived.
6. **Try its Python.** Ctrl+Y turns the input into a line of Python that runs where the agent runs, such as `print(await bash("ls"))`, with each name that a program of the agent has bound.
7. **Take another model.** F2 lists the models that answer here, and → sets how much one thinks. `/login` adds more.
8. **Hold it.** `/pause`, `/resume` and `/stop` take the name of anything that runs, such as `bash12` for a command, which they list behind a space, or none for the agent itself.
9. **Go away.** Close the window by Ctrl+C twice. While something runs it asks whether that goes on, pauses once its command has ended, or ends, and the next `furb` shows what happened since.
10. **Make it yours.** Say what you miss: "Put the state of CI at the top of furb's window." furb writes a kit for it. Your open window has it without a restart, and so has each of your projects. [Write a kit](../kits/README.md) says how that works. Others are made already, such as a browser, your voice and git: `/store` lists them, and Enter installs one.

When furb or a session does not start, `furb repair` in a shell mends what it can and says what was wrong.

`/help` finds each key and command by a few letters, `/config` each setting with what it does, and `/history` whatever you once sent.
