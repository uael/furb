# Rewind

Takes you back to an earlier message, files included, or undoes a single change.

<img src="window.webp" width="760" alt="Three requests, then /rewind. What would go is dimmed, and enter brings back the conversation and the files of before the second request.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

## Go back

Type `/rewind`, or press `esc` twice while nothing is running and the input is empty. You see every message, and below the selected one which files would change. Press `enter` to go back to before that message. It is in the input again, to change and resend.

What you left stays in the list as a branch: select it to return.

| Key in the list | What it does |
| --- | --- |
| `enter` | goes back, conversation and files |
| `t` | goes back and keeps files |
| `f` | restores files only |
| `c` | opens a copy of the session at that point, beside this one |
| `s` | shows the agent's steps after that message, so you can go back into the middle of its work. It then waits for you |

Sent your last message too soon? `/undo` takes you back to just before it, with the files, and puts it into the input again.

## Undo one change

Open a change in the conversation and click `undo this change` below it. Later changes to the same file stay, and `redo this change` brings it back. At the end of a longer piece of work, one click undoes all of its changes.

## What it leaves alone

- **Your own edits.** If you and the agent changed the same file, only the agent's lines are undone. If you both changed the same line, the file stays as it is, and the list tells you before you go back.
- **What commands did elsewhere**, such as a push, a database or an installed package. The list says how many commands ran.
- **Files that commands changed but git ignores**, and new files over 20 MB. The agent's own edits to them are still undone.

In a folder without git it makes copies only if there are at most 2,000 files and 50 MB. Copies are kept for the last four weeks in which you worked in the project. For anything older, only the agent's own edits can be undone.

The copies stay in furb's own folder on your machine. Your repository gets no commit or stash, and its index stays as it is.


