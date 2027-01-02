# The kit git: changes as people read them

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| How a diff reaches a person | By `changed()` in `look.py`, which no agent reads | 86. In a message (40): the model pays for what only a person reads |
| A large diff | 100 KB of each file, and 1.5 MB of all | 86. All of it (40): it comes into the window at each look |
| New files | An index of its own, so nothing that he staged changes | 90. `git add -N` in his (20) |
| Many files | All open below each other, with a list beside them from 92 columns on | 86. One at a time (55): he goes through a change in its order |
| Two sides | From 120 columns of the page on, by themselves | 84. One column (50): a function written anew stands as ten red rows over ten green ones |
| What he says at lines | One key asks at once. Another leaves a comment, and all of these go together, each as a message at its place | 90. One message with all (55): the agent answers it in the talk |
| Lines that move under what he said | Each place keeps the text in which its number holds, and `git diff` from there to the text of now says where it went | 90. The window compares the rows that it shows (40): that was mended three times, and six more forms were found |
| The texts of before | `git hash-object -w` into the store of git, which takes them away after two weeks | 82. A folder of its own (70): one more thing that somebody has to empty |
| A commit, a pull request | The agent makes it, with his words | 84. The window (55): nobody is there who repairs what a hook refuses |
| A line that went | What he says stands there and quotes it, and its message goes to the line in its place | 82. No question there (30): he asks about these most |
