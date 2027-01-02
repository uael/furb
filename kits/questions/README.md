# Questions

Asks you on a card when an agent needs your decision. Each answer has a score, and if one is clearly the best, the agent takes it without asking.

<img src="window.webp" width="760" alt="A card asks what the cart does with an expired voucher, with three scored answers and the change of the first one.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

You can choose one of the answers or write your own. "Clearly the best" means that an answer has at least 70 points and that it is either the only one with 70 or leads the next one by 20. Agents are told to always ask you about what can't be undone. `/decisions` shows what was decided without you and why, and lets you choose another answer. `/config` sets the lead, or lets the agent never decide.
