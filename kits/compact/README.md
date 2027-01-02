# Compact

Shortens the context when it gets too long. The agent chooses what to keep.

<img src="window.webp" width="760" alt="After /compact one row says that the context went from 71k to 7.9k tokens, and the agent still answers from what it knew.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

It starts by itself near a limit, which is 250,000 tokens unless you set another one in `/config`, and before the provider drops an idle context from its cache. Type `/compact` to do it now, with what must stay behind it if you like. The agent can still read the words from before a compaction.
