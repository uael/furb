# Skills

Finds the skills of your project, home folder and plugins. The agent turns one on when a task needs it.

<img src="window.webp" width="760" alt="The list of skills shows the one that is on and those that are off until a task needs one.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

A skill is a `SKILL.md` in `.agents/skills/NAME/`, in your project or your home folder. `/skills` lists all of them, and `enter` turns one on or off.

The agent can also make one itself. Say it wrote a function that reruns only the failed tests, and it calls that function again and again. When the work rests, it can save that function as a skill, so that later sessions have it too. You see a line about it, with an undo.
