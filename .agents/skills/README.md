# The official kits

Each folder here is a kit that comes with furb and that each life runs, unless a config turns it off.
[Kits](../docs/skills.md) says what a kit is, how a life runs one, how to turn one off, and how to
write your own.

| Kit | What it gives a chain |
| --- | --- |
| [`catchup`](catchup) | What changed in the files that the chain read or wrote, told at each stand. |
| [`memory`](memory) | The `AGENTS.md` or `CLAUDE.md` files of the project that apply to the files that the chain reads. |
| [`skills`](skills) | The skills of the project and of the user, which `skills()` lists and `skill(name)` loads. |
| [`compaction`](compaction) | `compact()`, `condense()` and `compacted()`, which jump a chain to a chain with the work that it still needs. |
| [`naming`](naming) | `name_session()`, which names the session from the first message of the operator, and `rename_session(name)`, which says the name that the operator chose, on the root alone. |
| [`furb-kit`](furb-kit) | How to make and use a kit, in the text of its skill, and `extend()`, which writes a kit of the project or of the session. |
| [`web`](web) | `web_search(query)` and `web_fetch(url)`. |
| [`mcp`](mcp) | The tools, resources and prompts of the servers of MCP, as `await github.create_issue(...)`. |
| [`grant`](grant) | `grant(usd, share)`, a ceiling on a chain in dollars or in a share of the window. |

Each folder holds these parts:

- `furb.toml`, the manifest: the name and the description of the kit, its word and its interface, and its life word
  and whether it plays by default when the kit has them. `furb-kit` holds a `SKILL.md` too, whose text teaches a model
  how to make a kit.
- `<name>.py`, the word: the Python that each chain runs.
- `<name>.pyi`, the contract: the laws of the kit, one sentence on each line.
-  `test/`, the suite, with one test for each sentence of the contract. `uv run pytest -q .agents/skills/<name> --no-cov`
  runs it.
- `process.py`, the World part of `web`, and `world/process.py`, the one of `mcp`: the process that reaches the network
  and the servers, whose tests stand in `test/outside/`. The other kits reach the disk through the ears of the crate, in
  `src/world/`.

The folder of each kit that [`pins.toml`](pins.toml) names is a copy of a repository of its own, at the commit that the
file gives: [uael/furb-catchup](https://github.com/uael/furb-catchup),
[uael/furb-compaction](https://github.com/uael/furb-compaction), [uael/furb-grant](https://github.com/uael/furb-grant),
[uael/furb-mcp](https://github.com/uael/furb-mcp), [uael/furb-memory](https://github.com/uael/furb-memory),
[uael/furb-naming](https://github.com/uael/furb-naming) and [uael/furb-web](https://github.com/uael/furb-web). To change
such a kit, change its repository, name the new commit in `pins.toml`, and run `cargo xtask pins --fetch`.
