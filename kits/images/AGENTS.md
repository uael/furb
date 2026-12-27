# The kit images

`look.py` does the work on the machine of the session, `window.py` carries a paste there, and `agent.py` holds the reply while the image of a message is on that way. A clipboard of another machine than that of the session is not reached.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How an image stands in his message | `![image-1.png](path)` at its place between his words, and `[image <64 hex>.jpeg]` right behind them, which `kits/providers/ask.py` sends as an image | 88. A row of its own (60): "make this one like that one" loses which is which. That line alone (60): the window then needs a second form |
| When he sends it | At once, whatever is still under way: the reply waits until the image stands there, three times 8 s, and then the agent reads that it is not there | 88. The window keeps his message until then (60): what he says next goes before it, and a window that he closes takes his words along |
| What he names behind `@` | An image too. A path with no sign stays words, and the agent looks when it needs to | 82. A plain path too (45): "put logo.png into docs" costs 1,500 tokens at each reply |
| A model that takes no images | One row over his words, with the way to another model, while an image stands in them. Where its provider does not know, no row | 86. A word after the send (45): he then waits for an answer about nothing. Refuse to send (20): his words may do without it |
| Who names the kind | The bytes, since the name is older than the image | 85. Always a jpeg (55): the letters of a screenshot get soft |
| What an agent looked at | Small below its program while that one is open, as many as fit in one row | 80. Also below a folded one (55): forty screenshots fill the room. Its path alone (20): he judges its words without what it saw |
| A film | At most 64 frames as PNG. It plays twice, and again below the pointer | 86. The animation of the terminal (60): not each one has it. For ever (30): each frame draws the whole page |

- A paste is what the clipboard held at that moment, so `clip()` runs once for it. Whoever asks it again for the same picture takes that of a later paste: one came 211 s after its message, and the agent told that it was lost.
- The pattern of an image in his words is `_IMAGE` in `agent.py`, and that of the line behind them `IMAGE` in `kits/providers/ask.py`: a change of the line changes both kits, and `_IMAGE` in `kits/compact/agent.py`.
- The daemon runs four looks at once, of all kits together, and the next ones wait. A window that refused the next one lost pictures of 24 dropped at once. So only a `why` of `look.py` ends a picture, and any other answer, as none when the kits of a session change, is asked again.
- A wait counts the seconds of the clock, for all images of a message together. One that counted its rounds took four minutes for half a one at a load of 200.
- What bounds a list of pictures leaves out what is on its way: of thirty dropped at once the first nine were never taken, and nothing said so.
- A play sees a picture only in a terminal that draws: `open 120x40 kitty(0.41.1)`, and then `raw \x1b_Ga=T`. It never touches the clipboard of the person: `clip(path, "furb-play")` reads one of another name, by a stand-in for `osascript`, and one for `wl-paste` on Linux.
- In `osascript -l JavaScript` `$.AVURLAsset` and `$.AVAssetImageGenerator` are undefined also after their import: `$.NSClassFromString('AVURLAsset')` gives them, and a `CGSize` is `{width, height}`.
- Not proven by a check: the real clipboard of Linux, and a terminal that sends nothing for a paste with an image alone, for which `ctrl+v` is there.
