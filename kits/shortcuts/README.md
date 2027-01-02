# Shortcuts

Adds keys for what you do often. Send a message when the work is done, open the last output, run a command with ! or /sh, insert an emoji with : and quote an answer with /quote.

<img src="window.webp" width="760" alt="A message waits above the input while the tests run, and is sent when they are done.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

While the agent works, write your next message and press `alt+enter`. It waits above the input and is sent when the work is done.

| Key | What it does |
| --- | --- |
| `alt+enter` | sends what you wrote when the work is done, also a command such as `/compact` |
| `alt+pageup` `alt+pagedown` | goes to the previous or the next message of a person |
| `ctrl+l` | opens everything that the last command wrote, and folds it again |
| `!ls` | runs a command at once, and the agent reads its output |
| `:rocket` | inserts an emoji. Two letters are enough to search |
| `/quote` | lists the points of the last answers. `space` selects one, and `enter` puts them into your message with room for your reply below each |

Click a waiting message to edit it, `send now` to send it, or `✕` to drop it.

## Limits

- If you stop the agent, a waiting message stays where it is until you write again.
- While a question to you is open, `ctrl+l` sets that question aside, and a second press brings it back.
- `!` is only for those who may run commands in the session.
