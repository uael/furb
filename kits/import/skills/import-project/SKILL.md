---
name: import-project
description: Use when a project has hooks, agents or rules of another coding tool, such as Claude Code or Cursor, and furb should do the same, as /import asks.
---

You change no file of the project. This lays a change before the person in `/import`, where he takes it, leaves it or takes it back:

```python
await propose_import("Its title", "why", files={"path": "its whole text"}, sets={"kits.store.on": True})
```

A path stands below `.agents/skills/` or `.furb/kits/`, and a setting that is a list or a table gets yours added. Rules and servers stand there by themselves.

1. Read the instructions, the hooks in `.claude/settings.json` and `.cursor/hooks.json`, `.claude/agents/`, each skill with many commands, the scripts that people call and what CI runs.
2. Before you write a kit load the skill `make-kit`, else read `$FURB_ROOT/kits/README.md`, and try it as that says.
3. Propose what saves something each day, five things at most, the most useful first. Each stands alone.

| What you find | What you propose |
|---|---|
| A hook after an edit or a command | A small kit in `.furb/kits/NAME` that does the same by `@on("done")`, `@on("call")` or `@on("say")`, one for all hooks on a subject. None for the end of the work: furb tells that |
| A skill whose steps are commands in a fixed order | The same `SKILL.md` with `furb: code.py` in its metadata, and a function beside it that does the steps. Its text stays whole, since the other program reads it too |
| A role in `.claude/agents/` | A kit with one verb that asks a fresh agent with that brief, when people call it often. Else nothing |
| A habit, such as tests after each change | The setting or the kit that holds it: `(await call("furb", {"do": "settings"}))["keys"]` lists them |
| Rules for some files alone | A skill in `.agents/skills/`, whose description names those files |

A kit in `.furb/kits/NAME` runs once `.furb/furb.toml` names it, which no proposal writes: when he took it, add `[kits.NAME]` with `from = ".furb/kits/NAME"` there, and he says yes to that by the setting `trust`. Copy no key into a file: name its variable.
`why` says in one or two sentences what he has from it and what it replaces. Ask him by `choose()` only where two ways are both good for him.
