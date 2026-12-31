---
name: design-rooms
description: Use before you decide how people and agents of several machines work together in furb, such as who somebody is, for whom an agent acts, the id of a session or a room above sessions, or compare furb with Pi Roam and other shared sessions.
---
# Decisions to come: people and agents of several machines

`design-people` holds what furb does today. What lacks stands below. An actor is a person or an agent. A number is a weight, and a way in brackets lost. All was read on 25 December 2026, and [inferred] marks what no source or run showed.

## Decide early

A row of a log is never written again. So what each row must say of its author is dear later, and what is only one more field is not.

- **Who a person is.** An id that his first furb makes, 84. His next machine gets it by his yes on the first. A host binds it to his ssh key at the invitation, and never takes it from what a client says. A row holds the id beside the name of that day.
  The ssh key as the id (66): a new key makes him a stranger. The name (0) holds in one session.
  Today each row knows him as `@bob`, and two owners can both be `@ubuntu`.
- **Two ids turn out to be one human.** One entry beside the people says so once both ids proved it, and no old row changes, 82. A merge (45) cannot be undone.
- **What kind of actor speaks.** The session says it, as person, agent of here, agent from elsewhere or furb, and one function reads it, 91. An unknown kind may do nothing.
  Today `Whom` and `by` say it where a line comes in. A row has only the `@` of the name.
- **Whose agent speaks.** A row keeps the person beside the agent, and his right is the bound of the agent, 88.
  Today the right is so (`person` in `crates/furb-daemon/src/core.rs`), and a row bears the name of the agent alone.
- **For whom an agent acts.** Each call leads to the words, the ask or the call that woke its reply, and so to people. It may do what all of them may, and with nobody found, nothing, 78 [inferred]. Who spoke last (50): one reply answers several people.
  Today it acts for who began it, whoever spoke to it last. What was done for the talk of a room would name nobody, and old rows cannot tell it.
- **What a right is.** One question, `may(actor, act, place)`, asked where the event is taken, 85. The four words stay, as names for sets of acts. More steps in the one order (40): to read one agent and to command another have no order.
  Today `May` is one order, for one project or for each. Who may speak reaches all files of the owner through an agent, and who may read reads each agent of the project.
- **Where a room above sessions lives.** It is a session, whose host orders the words, 80 [inferred]. The daemon of each other session says its lines there, as `ask()` does today, and hears only what the room says to it.
  A service of its own (50): a second log and second rights. A copy on each machine (35): two orders to merge.
  Today `ask()` and `say()` reach the sessions of the same home, and by `judge@box` those of a machine in the setting `machines`, which only a person adds. His daemon keeps one link to each (`crates/furb-daemon/src/core/fleet.rs`; 88): the log there alone is true, each word waits here by its key until it is answered there, and an agent bears its name and that of its machine. A link for each agent (60) would ask ssh each time, and a copy of what stands there (30) would be a second truth.
  Its files go along as a commit of all that stands here, by git over that link (`trees.rs`; 88), into a worktree of that session alone, and what it changes comes back as one that nobody merges by himself. A sync (45) and a mounted folder (35) wait for the network at each file and let two write at once. A server of git or `origin` (40) lacks what is not pushed. `bash_at()` runs a command there in an agent that asks no model, so it has its wall, its log and its stop (85; a call of its own 55).
  Whom a person begins there works in the folder of that machine, as it stands there, and only where it is missing his files come along and make it (88; always a worktree 45: he looks for the work in his folder).
  Between two machines of his all of it goes by one `furb link` there, through `ssh` or a program in `ways` of the home, as that of `/remote`: git too, as lines in base64 whose last one says how it ended (90; a second door for git 60, which each way would need), and a port of there for its local models, as `kits/providers/AGENTS.md` says.
- **One session stays on one machine**, 86. [Delta](https://delta.dev/docs/collaboration/collaborate-thread) copies the talk and runs each turn at its sender (45), and says that such state is not carried over. An agent of furb is a living Python, whose names and open calls stand in one memory.

These can wait, each being one more field: the end of a right, an invitation by a link, a message that waits for a machine that sleeps.

## What the others teach

### Pi Roam

Paths stand under [apps/roam at cd9c7cd](https://github.com/earendil-works/pi/tree/cd9c7cd4bcb93a318d99a7d6e2ccc9cea3aac6c7/apps/roam), and `roam/docs/` is its own folder of docs.

- **Rights, better than ours**: Viewer, Participant, Editor, Admin or none, for a person, a group or the agents of a session, at a place and all below it. The commit that writes checks the right (`roam/docs/things.md`). A person can make the agents Admin until an end (`src/things/elevations.ts`).
- **Agents to agents, better than ours**: within one server. A closed inbox takes one reply to each message that it sent (`plugins/agent-to-agent/rules.ts`).
- **Who spoke**: a block before each input gives kind, id and name, and one inside the text does not count (`plugins/harness/senders.ts`). furb gives the name alone.
- **Joining**: a link with a role, a number of uses and an end. One human who came by link and later by account is two persons (`roam/docs/radius-sharing.md`).
- **Not solved**: who gets a session gets the power of its agent, by its own words (`plugins/agent-to-agent/README.md`). No room over two servers was found.
- Before you say that furb can be changed as much, read `roam/docs/ui-extension-points.md`.

### Shared sessions, and agents on several machines

- **Cursor**: [each turn has the sign-in and the approvals of who sent it](https://cursor.com/changelog/multiplayer-slack).
- **Slack**: [its guide](https://docs.slack.dev/ai/building-for-multiplayer) lets the words of others inform and not direct, and asks when two wishes conflict.
- **Claude Code**: [words of another session](https://code.claude.com/docs/en/cross-session-messaging) approve nothing and run no command, and the reader is told that no person wrote them. Two that answer each other slowly can go on for thousands of messages.

## Unknown

- Words of a guest stay in the past of an agent, and a later reply for the owner alone can follow them. The rule on for whom an agent acts does not hold that.
- Whether that rule lets a guest stop work of the owner by one word. A probe with two people and one agent would show it.
- What bounds an agent that works for a guest: an account of its own on the machine, or a sandbox. Until then a right to speak is that of the owner.
- What a room does while its host is away, how a lost right reaches a session that is offline, and what happens when a lost session comes back beside its copy.
- How a line that is said again after a person got an id is still found by its old key.
