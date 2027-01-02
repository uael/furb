---
name: design-files
description: Use before you change or judge how an agent of furb reads, shows or writes files: Text, a show, write() and what it refuses, exit codes, or how much one output holds.
---
# Decisions: how an agent reads and writes files

- `Text` and its shows stand in the core (95; in a kit 55, `print` of a file and `edit(path, pairs)` 40): the program holds the whole file, and the model reads the lines that it asked for.
- A show is a function from the lines to their numbers, so a model writes its own, and `bash(command, show=...)` takes the same ones.
- `write(text)` shows what changed since the read, and leaves out each line that the program spells or that stood there before (88). Over 4,000 characters only its two ends come.
- It carries the text that it was made from, and is refused when the file holds another one that differs at the same lines, which the fault then shows with their numbers. A file that is gone is made anew. When the file changed at other lines alone, the change goes onto it as it stands, and the agent reads so (88). Refused at each change (45). A look at a part of a file gives no right to write it.
- Each write takes a lock on the folder of the file while the new text takes its place (92), so two sessions never lose a change of each other.
- An editor of a person takes no lock. So the new file and the old one change places in one step, and a text that nobody expected there goes back.
- Of a failed command both ends come, 12,000 characters in all, and its last line names the file that holds all, since a second cut keeps the ends (82). At 4,000 (60) new sessions asked for the same lines again.
- `x.show(how)` gives the text, whoever asks (88).
- **Exit 1 says that a search found nothing only when the last step is a search and nothing else in the line can have failed (88).**
- An output of one line has no line break, as `$(..)` gives it (88): `rm -rf {out}/x` was cut in two and took a home.
- One output holds 40,000 characters, and 2,000 when it brings what its program showed in this turn above 120,000, also by itself alone (88): nobody meant to read so much. Of a longer one both ends come, since the verdict of a command stands last, and between them stands how many are left out.

## Other ways that were weighed

- `write(path, text)` is refused over a file that the agent neither read by `read()` nor wrote since its last cut, also behind a `cat`.
- `defined` takes the definitions of any language that indents, and no heading: `grep("^#")` shows those.
