---
name: import-project
description: Use when a person wants a whole project made ready for furb, as /import asks, or the hooks, agents or commands of Claude Code, Cursor or another tool to work in furb too.
---

Change nothing before he picked, and never a file of the other program.

1. **Read how the project works**: each document, the scripts that people call, the build, the tests, CI, and `.claude/`, `.cursor/` and `.github/`. `git log` shows which work comes back and which files change together. `await call("look", "import", "sessions", [me.cwd])` gives what he did here with Claude Code, each as [id, title, his last words, when]. Run the quickest of its checks, since a document can be old.
2. **Find what costs him time again and again**, five things at most, by the table. Leave out what furb or a skill does already. Rules and MCP servers stand in `/import` by themselves.
3. **Ask once**: `picked = await choose(question, options, many=True)`. The question says in three sentences how the project works and what comes back in it. Each option stands alone: its name says what he gets, its reason what it replaces, and its preview what he will type and then see.
4. **Make what he picked**, and nothing beside it. Copy no key into a file: name its variable.
5. **Try each one here, as he will use it**: call the function of the skill, do what the kit waits for and see it act. What does not work is repaired, or goes and is named.
6. Say what he has now, the words that start each, and that `/kits` and `/skills` turn it off.

| What comes back | Propose | How it is made |
|---|---|---|
| Commands in a fixed order, in a document, a script of steps or a command of another program | A skill with code | `.agents/skills/NAME/SKILL.md` with `metadata:` and below it `  furb: code.py` in its head, and in `code.py` beside it one `async def` that does the steps by `bash()` and raises where one fails. What needs judgment stays text |
| What a hook does, or a check that people forget after a change | A kit of this project | The folder `.furb/kits/NAME`, as the skill `make-kit` says, one for all hooks on a subject. For him alone it comes on by `await bash("""(echo '[kits.NAME]'; echo "from = '$PWD/.furb/kits/NAME'") >> "$FURB_PROJECT"/furb.toml""")`. None for the end of the work: furb tells that |
| A role in `.claude/agents/` that people call often | A kit with one verb | It asks a fresh agent with that brief |
| Pages of the web, issues, pull requests, a browser, a service with a server of MCP | A kit that exists | `await call("look", "store", "others", [])` lists them with what each does. `await install("owner/furb-name")` brings one |
| A model, an effort or a limit that fits the work here | A setting | `(await call("furb", {"do": "settings"}))["keys"]` lists them, and `{"do": "set", "name": .., "value": .., "place": "private"}` changes one for him alone |
| Rules for some files alone | A skill with no code | Its description names these files |

What he wants for everyone who works here goes into `.furb/furb.toml`, with a path from the project. Each of them says yes to it once, in `/doctor`.
