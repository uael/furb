---
name: design-files
description: Use before you change or judge how an agent of furb reads, shows or writes files: Text, a show, write() and what it refuses, exit codes, or how much one output holds.
---
# Decisions: how an agent reads and writes files

A wall never takes a power that models use: an engine of 6,000 tokens that empowers wins over a small one.

| Option | Weight | Why |
|---|---|---|
| **`Text` with its shows in the core** | 95 | The program holds the whole file, and the model reads the lines that it asked for. Each agent has it from its first line. |
| The same in a kit | 55 | An agent without that kit reads whole files again. |
| `print` of a file and `edit(path, pairs)` | 40 | Each look costs the whole file, and no change by lines is possible. |

- A show is a function from the lines to their numbers, so a model writes its own, and `bash(command, show=...)` takes the same ones.
- `write(text)` shows what changed since the read, and leaves out each line that the program spells or that stood there before (88): that echo was up to 9 % of all that an agent read. Numbers for each change (40): nobody has read what code made. Over 4,000 characters only its two ends come: 38 of 2,935 writes in two days were so long, and they made a third of that echo.
- It carries the text that it was made from, and is refused when the file holds another one that differs at the same lines, which the fault then shows with their numbers. A file that is gone is made anew. When the file changed at other lines alone, the change goes onto it as it stands, and the agent reads so (88). Refused at each change (45): five of eleven refused replies of small models were this. A look at a part of a file gives no right to write it.
- Each write takes a lock on the folder of the file while the new text takes its place (92), so two sessions never lose a change of each other. A file of locks in the home (65) is missed by another home.
- An editor of a person takes no lock. So the new file and the old one change places in one step, and a text that nobody expected there goes back.
- What `await bash(..)` alone wrote is told although nothing printed it: up to 4,000 characters, and of more the two ends (86). Silence (30): agents ran the command again to read it.
- `ok=None` takes each exit code, for a run whose failure is a result, as a test (88).
- **Exit 1 says that a search found nothing only when the last step is a search and nothing else in the line can have failed (88).** To forgive none (64) stopped 34 good programs of a day. A word of a search anywhere in the line (0) let a failed `npm test -w app` pass.
- A change of a text that is not there names the nearest line, so the next program can be right with no second read.
- One output holds 40,000 characters, and 2,000 when it brings what its program showed in this turn above 120,000, also by itself alone (88): nobody meant to read so much. Of a longer one both ends come, since the verdict of a command stands last, and between them stands how many are left out. A bound of 12,000 saves 2.0 % of what was read and costs 4.5 % in new looks. A default by the kind of a command (30): no kind but a search passes 3 % of 161 million letters.
- A low count of uses cuts no power: look in the logs of real sessions whether its moment came at all.

## Other ways that were weighed

Each begins with what furb does.

- `Text.show` says `0 of 44 lines` when the program spells each line that it changed, which was read as a write that did nothing (20). To say how many lines the file has and at which it changed has 88.
- Of a file of Python that is none nothing is said, and the next run tells it. To say so at once, with its fault and the lines around it, has 88, since that run can be minutes later. A new file or another language needs none: a part or a template is no fault.
- `write(path, text)` is refused over a file that the agent neither read by `read()` nor wrote since its last cut, also behind a `cat`. To count what a command printed, when all of the file stands in it, has 88: five of five Sonnet read by `cat`.
- A change whose `old` stands there more than once is refused with the count and the nearest lines. For one that begins with an indent, to take the one place where a line begins so has 84.
- A show is a function alone. A pattern, as `show="error"`, has 90.
- `$TMPDIR/../jobs/bash12/out` holds what a command wrote so far, and the kit agents names that path once one runs for 15 minutes. `await bash12.so_far()` has 88, and each new line in the turn 20: it is paid whether anybody wants it or not.
- A `Text` knows its path and what the file had. After a change of `me.cwd` the write is refused when a file of that name stands there with other lines, and makes one when none does. To know its folder too has 90.
- A change of a text that stays, such as an `AGENTS.md`, is told by its lines. By its words where a long line kept half of them has 86: a day cost 417,000 letters so, and 723,000 by lines.
- `defined` takes the definitions of any language that indents, and no heading: `grep("^#")` shows those. To guess Markdown from its lines (30) fails: `# word` is a comment in Python.
