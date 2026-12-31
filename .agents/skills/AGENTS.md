# Skills: a craft or a procedure that several folders need

Load the skill `model-text` before you write one, and read `Where a rule goes` in the `AGENTS.md` of the root to find where a line belongs: what one folder alone needs goes into its `AGENTS.md`.

- One `SKILL.md` in each folder, with the programs that it names beside it. Of a second text only `SKILL.local.md` is loaded, with it: what is true of one machine alone, which git ignores.
- All descriptions together cost each agent at its start, so one has 60 tokens at most.
- `python3 -B docs/check.py` names each path, command, program, setting and skill in these texts that is gone. One that this machine alone has is named in a `SKILL.local.md`.
