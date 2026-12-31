---
name: design-settings
description: Use before you change or judge a setting of furb: its file, which file wins, its type, a mistake in it, a secret, a kit for one session, and the trust in what a cloned folder brings.
---
# Decisions: where a setting comes from, and what a folder may bring

What a kit declares stands in `kits/README.md`, what the code must hold in `crates/furb-daemon/AGENTS.md`, how a decision is taken in `design`.

## Settings

With several files that win over each other, others beside them that furb writes itself, and a layer for each key that a change goes to,
a person cannot say where a value comes from.

| Question | Decision | Weight, and the strongest other |
|---|---|---|
| Form | TOML. Comments stay when furb changes a file | 95 |
| Files | `$FURB_HOME/furb.toml` is yours, below `~/.furb/home` where nobody set that variable. `.furb/furb.toml` is what a project shares in git. What you alone want for one project stands in `$FURB_HOME/projects/<its id>/furb.toml`, and counts in the worktrees of that repository too | 84. As good is a part of your own file, `[project."~/code/name"]` (85). |
| Who wins | Your part for the project, then the project, then your file, then the default. Tables join key by key, and a list replaces a list | 88. Lists that join (45): nobody can take one value out |
| No file | It works with none: furb finds the login of Claude, and each key has a default | 95 |
| The model of the first start | That and the effort which he had set in Claude Code or Codex, `first` of what `ask.py models` gives. That of Claude counts where somebody is signed in to Claude, else that of Codex. The session holds it, and his file says nothing until he sets one | 88. A default that follows the other program for good (55): it changes furb behind his back |
| When it is asked | As a session begins while no setting names a model: `Site::begin` waits for it, 20 s at most for a program | Beside a session that begins (88): no frame waits, and what he says meanwhile waits for it, 5 s at most. |
| Which models are cheap, and which are for hard work | One setting, the table `names`: `cheap = ["haiku", "codex/gpt-6-luna"]`, and any other name that he makes up, as `strong`. Where a model is named, as for a new agent, in `/model` or in a setting of a kit, that name stands for the first of its list that answers now. `cheap` is that of the providers while nobody set it, by `names` of what `ask.py models` gives | 85. An alias in each provider (40): written five times, and it names nobody else when he has no login there. OpenRouter names none, since each such model costs him money |
| When that name is resolved | At each reply (`Site::provider`), so an agent takes a change of his list from its next reply on | Where it is named (82, against at each reply, 45): an agent always has a real model and keeps it while his list changes. As it is now its model, and with it its cache, changes when an account rests, so a long work takes a real model by its own name |
| How to change one | Say it to furb, use `/config`, or edit the file. All write the same line, by the line `set` of `crates/furb-protocol/src/lib.rs` | 90 |
| Why a value is so | `/config` lists each key with its value, the file and line that gives it, and what it does | 92 |
| A mistake | A line that cannot be counts as not there, and all others hold. furb names the file, the line and what it expects. A file that is no TOML counts as its last whole text (`said` in `site.rs`), since each edit by hand passes through such a moment, and the index of the home keeps that text, so a session that begins then has it too: the rules of the guard stand in that file | 90 for the last whole text. To leave out the torn line alone (55): below a torn `[head]` each line counts for the table above it |
| A value that cannot work | `set` refuses a value of another type, and a kit checks its own values. A model that nobody answers is taken, and then its wait says what it lacks. | 88. To fall back to another model (20): it can cost what he did not choose |
| A name that nobody knows in the file of a project | Told as each other line that counts as not there | 86 for `unknown` with no alarm, since a newer furb may know it, while it is a mistake in the file of the person. Told in the list of the settings alone (55): a typo there is silent |
| When it acts | At once, with no restart. The change is an event of the log, so a session that plays again never reads the file of today. A key or a value is refused only by the files as they are now, not by the last look at them: a kit that was made just now can be turned on | 90 |
| Kits | `kit.toml` gives each setting its type, default and meaning, and the window makes the form from it. Your values stand under `[kits.<name>]` | 90 |
| A kit that does another thing for some models | Its own setting names them, as `limits` of the kit `compact` | 85. A value for some models of any setting, `[models."opus*".kits.compact]` (60): some 170 lines and one more way in which a value can win, for what nobody had set |
| What stays a text in `crates/furb-daemon/src/settings.rs` | The type of a setting and its key | 75, as long as no fault comes from it. A type for each closes none that can be met today and takes more lines, counted by hand: some 23 and 8. The place of a value is a type, `Scope`, since that took fewer |
| For one session | `await call("furb", {"do": "set", "name": key, "value": value, "place": "session"})` writes the `furb.toml` in the folder of the session, which wins over all others | 88. In the log alone (60): a second way to read a value and to name its place |
| A kit for one session | It stands in the folder of the session, and `kits.<name>.from` in the `furb.toml` there names its place from that folder. A copy of the session gets both as its own, and both end with it | 90. In a folder of the project (40): two sessions of one folder wrote over each other |
| Secrets | Never a value: `{ file = "..." }`, `{ env = "..." }`, `{ keychain = "..." }` or `{ run = "..." }`, a command that prints it. From a project such a command runs only after his yes to that file, by the digest that stands below | 92 |
| What furb itself writes | State goes into files and folders of its own in `$FURB_HOME`. `furb.toml` and `kits` there hold only what a person wrote or said | 93 |

## Trust: what a folder brings

A folder that somebody cloned could hold a kit named `claude`, or a `command` for that kit in its file, and both ran at the first start. Now all of it waits until the person said yes, and what waits is as if it were absent: the next file gives the value, and the built-in kit of that name serves. `Site::trust`, `brought` and `counts` in `crates/furb-daemon/src/site.rs` hold this, and `strangers.yes` and `strangers.address` in `check/stories.toml` play it.

| Question | Taken | Weight, and the strongest other |
|---|---|---|
| What waits | `.furb/furb.toml` of the project and each kit that it names by `from`, as one thing. The list of what counts as not there names the file | 90. Each kit and each value by itself (75): four more ideas and over 200 lines of Rust, for a choice among parts of one folder that nobody made. |
| What a yes holds | One digest over that file and each file of these kits with its place, also below their folder and with no text in it, which the index of furb keeps. A kit runs from the copy with that digest alone, so what comes after the yes never runs. After a pull that changes one of them all of it waits again, and none of its values holds meanwhile | 92. Only the files right in the folder of a kit (88 before): a pull that changed a program in its `bin` ran with no yes. |
| Where it counts | In the index of this machine, for exactly this file, so each worktree is asked for by itself | 88 for his part alone. In a part for a folder above too (30): a yes for `~/src` would take each clone below it |
| A folder that he writes himself | Not held now: each edit by hand waits for another yes | 85 for a `*` that takes all that a folder brings, now and later. A yes for each edit (30): who works on kits of a project changes them each hour |
| Who says it | Who may run a program here, by the line `set` with the name `trust`. A line of an agent is refused, though else it has the right of its person (`does` in `crates/furb-daemon/src/core.rs`) | 85. The engine asks (0): it cannot tell the session who typed |
| What furb writes for him | A value that `set` writes into the file of the project counts at once, since that takes `.furb/furb.toml` as it is now, also from an agent. Such a write is refused while a part of a stranger waits there (`set` in `crates/furb-daemon/src/looks.rs`), since one digest would take it too | 78. A person alone (60): an agent has `bash` anyway, and a kit that it makes for a project would need him each time |
| A worktree | It says its yes for itself. Which project it belongs to is read from its own `.git` (`shared`), and that decides on your private settings of the project alone | 90. To believe the `.git` of the folder for a yes (0): anybody writes one that names a repository he trusts |
| What a kit finds in the folder and would start, such as a server of `.mcp.json` or the code of a skill | It waits too. The kit asks him by `ask(bool, .., "@people")` for the very text that is about to run, and keeps his yes, as `allow` in `kits/skills/look.py` | 88 for one place, a call `trusts` that keeps what waits in a file of the session. In the memory of the session (50): a restart between his look and his yes takes nothing. |
| A link in `.furb`, or very many or large files there | Not judged now | 85 for a `*` that alone takes it. A digest of what the link leads to (45): that changes with no change in the folder |
