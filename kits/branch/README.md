# Branch

Shows the git branch and its pull request at the top. Your agent repairs the pull request that it opened, and you merge it by one press.

<img src="window.webp" width="760" alt="The first row of the window shows the branch vouchers, its changed lines, pull request 12 and its failed tests. Below it the agent repairs the total.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

There is nothing to type. In a repository, the first row of the window shows the branch after the folder, how many lines changed since the last commit, and the pull request with a sign for its checks.

- Click the pull request, or a check that failed, to open its page.
- In the side, a folder's card shows the number of its pull request with the sign of its checks, and on an open card the name of the one that failed.
- Once the checks pass, **Merge** stands beside them: one press merges that commit, by the method that the repository sets as yours. No agent merges.
- When a check fails on a pull request that your agent opened, the agent gets its name and log, repairs it and pushes. The same for a conflict with the main branch. It stops after three repairs that end in the same failures, and says what it tried. **■ stop** in the first row, or `/repairs off`, stops it. Each repair costs tokens. A pull request of somebody else starts nothing.
- Click the branch to open `/changes`, which the kit [Git](../git) brings.

It also does two things for your agents. After half an hour in which nothing happened, an agent first reads what changed in git and then answers you. And on a Mac, `git grep -E` understands `\b`, `\w`, `\s` and `\d` in their commands, as it does on Linux.

## Limits

- The pull request needs [`gh`](https://cli.github.com), signed in, and a branch that you have pushed. Only GitHub works.
- It asks GitHub once a minute at most, so a check that just ended can show up a little later. If GitHub is slow to answer, you see what it said last.
- In a narrow window the way to the folder goes first, then the ends of long names.
