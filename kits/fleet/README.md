# Fleet

Opens your sessions on your phone or another computer, over your own Tailscale network.

<img src="window.webp" width="760" alt="The view that /fleet opens: this computer and its address, two other computers with what works there, and a phone.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

Install [Tailscale](https://tailscale.com/download) on your computer and your phone, and sign in to the same account on both. Then type `/fleet`, pick `Add a phone` and point its camera at the code. [This page](../../docs/computers.md) has the rest, also for a second computer.

Nothing runs until you type `/fleet`, and only the devices of your own Tailscale account can reach it. Your settings and the kits that you made are the same on all your computers. Keys and accounts stay on each.
