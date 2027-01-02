# Compact

Shortens the context when it gets too long. The agent chooses what to keep.

<img src="window.webp" width="760" alt="After /compact one row says that the context went from 71k to 7.9k tokens, and the agent still answers from what it knew.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

It starts by itself when the context reaches 250,000 tokens, or 60% of what the model can read if that is less. An idle context of over 150,000 tokens is compacted too, right before the provider drops it from its cache, because the next reply would have to pay for all of it again. `/config` changes both numbers.

To do it now, type `/compact`, and add what it has to keep if you like, such as `/compact keep the list of open bugs`. The agent can still look up what was said before.
