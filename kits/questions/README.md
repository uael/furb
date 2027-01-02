# Questions

Asks you on a card when an agent needs your decision. Each answer has a score. If one is clearly the best, the agent takes it.

<img src="window.webp" width="760" alt="A card asks what the cart does with an expired voucher, with three scored answers and the change of the first one.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

Choose an answer or write your own. An answer with 70 points or more is taken without asking, if no other has 70 or it leads by 20. Agents are told to always ask you about what can't be undone. `/decisions` shows what was decided without you and why, and lets you choose another answer. `/config` sets the lead, or lets the agent never decide.
