# Branch

Shows the git branch and its pull request at the top. Your agent repairs the pull request that it opened, and you merge it with one click.

<img src="window.webp" width="760" alt="The first row of the window shows the branch vouchers, its changed lines, pull request 12 and its failed tests. Below it the agent repairs the total.">

It comes with [furb](https://github.com/uael/furb), and `/kits` turns it off.

You don't have to type anything for it. The first row of the window shows the branch, how many lines changed since the last commit, and the pull request with a sign for its checks.

- Click the pull request, or a check that failed, to open its page.
- In the side, a folder's card shows the number of its pull request with the sign of its checks, and on an open card the name of the one that failed.
- Once the checks pass, **Merge** stands beside them: one click merges exactly that commit, with the merge method that GitHub has as your default there. Agents are told to leave merging to you.
- When a check fails on a pull request that your agent opened, the agent gets its name and log, repairs it and pushes. It does the same for a conflict with the main branch. After three repairs that end in the same failures it stops and says what it tried. **■ stop** in the first row, or `/repairs off`, stops it. Each repair costs tokens, but a pull request of somebody else never starts one.
- Click the branch to open `/changes`, which the kit [Git](../git) brings.

It also does two things for your agents. If nothing happened for half an hour, an agent first reads what changed in git before it answers you. And on a Mac, `git grep -E` understands `\b`, `\w`, `\s` and `\d` in their commands, which it doesn't by itself.

## Limits

- The pull request needs [`gh`](https://cli.github.com), signed in, and a branch that you have pushed. Only GitHub works.
- It asks GitHub once a minute at most, so a check that just ended can show up a little later. Until GitHub answers, you see what it said last.
- In a narrow window the path of the folder goes first, then the count of changed lines, then the ends of long names.
