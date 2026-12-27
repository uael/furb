---
name: design-rooms
description: Use before you decide how people and agents of several machines work together in furb, such as who somebody is, for whom an agent acts, the id of a session or a room above sessions, or compare furb with Pi Roam and other shared sessions.
---
# Decisions to come: people and agents of several machines

furb has a part of this: a person joins a session of another machine through ssh, and agents of two sessions of one home ask each other. `design-people` holds that. What lacks stands below. An actor is a person or an agent. All was read on 25 December 2026, and [inferred] marks what no source or run showed.

## Decide early

A row of a log is never written again. So what each row must say of its author is dear later, and what is only one more field is not.

| Question | Take | Weight, and the strongest other | What stands today |
|---|---|---|---|
| Who a person is | An id that his first furb makes. His next machine gets it by his yes on the first. A host binds it to his ssh key at the invitation and never takes it from what a client says. A row holds the id beside the name of that day | 84. The ssh key as the id (66): it needs no step more, but a new key makes him a stranger. The name (0): it holds in one session | The index of the home and each row know him as `@bob`. The owner is `@` and the account of the machine, so two owners can both be `@ubuntu` |
| Two ids turn out to be one human | One entry beside the people says so, once both ids proved it. No old row changes | 82. A merge (45): that of Cloudfield cannot be undone | Nothing |
| Which session it is | A random id at its birth, beside the mark of its folder. A copy that lives beside its source gets its own and names it. One that takes the place of a lost session keeps the id | 90. The machine in front (55): its name changes, and others have it too | It is taken: the id is the digest of who begins it and the random key of his line, and a copy gets its own (`What::Begin` in `crates/furb-daemon/src/core.rs`). While it came from the path of the folder, two machines gave the same id and the same keys, and a room would have taken the word of one for that of the other |
| What kind of actor speaks | The session says it, as person, agent of here, agent from elsewhere or furb, and one function reads it. An unknown kind may do nothing | 91. The first sign of the name (20) | Where a line comes in, `Whom` and `by` say whether an agent speaks, and by a link only the owner lets one speak. In the rows and the texts it is the `@` of the name alone |
| Whose agent speaks | A row keeps the person beside the agent, and his right is the bound of the agent | 88. The agent alone (30) | An agent has the rights of the person who began it, or who began the agent that did (`person` in `crates/furb-daemon/src/core.rs`). A row bears the name of the agent alone |
| For whom an agent acts | Each call leads to the words, the ask or the call that woke its reply, and so to people. It may do what all of them may, and with nobody found, nothing | 78 [inferred]. Who spoke last (50): one reply answers several people | An agent acts for who began it, whoever spoke to it last |
| What a right is | One question, `may(actor, act, place)`, asked where the event is taken. The four words stay, as names for sets of acts | 85. More steps in the one order (40): to read one agent and to command another have no order | `May` is one order, for one project or for each, and a few acts are of the owner alone (`takes` in `crates/furb-protocol/src/lib.rs`). Who may speak reaches all files of the owner through an agent, and who may read reads each agent of the project |
| Where a room above sessions lives | It is a session, whose host orders the words. The daemon of each other session says its lines there, as `ask()` does today, and hears only what the room says to it | 80 [inferred]. A client that stays and reads each row (30). A service of its own (50): a second log and second rights. A copy on each machine (35): two orders to merge | `ask()` and `say()` go to each session of the same home inside the daemon, with a key that counts once. None goes to another machine |

**One session stays on one machine**: 86. The strongest other is Delta (45), where the talk is copied and each turn runs at its sender. An agent of furb is a living Python, whose names and open calls stand in one memory. Delta says that such state is not carried over.

**More levels of rights are not the dear part.** They are words that can be added. Dear is to know for whom an act was done. What was done for an ask leads to its person through the logs of the agents that passed it on. What was done for the talk of the room names nobody, and old rows cannot tell it.

**These can wait**, each being one more field: the end of a right, the machine on which a command runs, an invitation by a link, a message that waits for a machine that sleeps.

## What the others teach

### Pi Roam

Paths stand under [apps/roam at cd9c7cd](https://github.com/earendil-works/pi/tree/cd9c7cd4bcb93a318d99a7d6e2ccc9cea3aac6c7/apps/roam). Its own folder of docs is written `roam/docs/` here. A path that ends with `.ts` was read as code, the rest is what its docs say.

- **Host and wire**: each owner runs one server, and others come by a browser through a WebSocket. A session is one process there. Commands run on that machine, on one reached by ssh or on another one of the owner (`roam/docs/base.md`, `plugins/environments/README.md`).
- **Joining**: a link with a role, a number of uses and an end. One human who came by link and later by account is two persons, and that is open there (`roam/docs/radius-sharing.md`).
- **Rights**: Viewer, Participant, Editor, Admin or none, for a person, a group or the agents of a session, at a place and all below it. The right is checked in the commit that writes (`roam/docs/things.md`). A person can make the agents Admin until an end (`src/things/elevations.ts`). **Better than ours.**
- **Who spoke**: a block before each input gives kind, id and name, and one inside the text does not count (`plugins/harness/senders.ts`). furb gives the name alone.
- **Agents to agents**: within one server. To begin, both sessions stand in one network and the inbox is open, or the agent is Admin there. A closed inbox takes one reply to each message that it sent (`plugins/agent-to-agent/rules.ts`). **Better than ours.**
- **A lost link**: the page keeps what it shows, and its calls wait (`roam/docs/page.md`).
- **Not solved**: who gets a session gets the power of its agent, by its own words (`plugins/agent-to-agent/README.md`). No room over two servers was found.
- Before you say that furb can be changed as much, read `roam/docs/ui-extension-points.md`.

### Shared sessions

- **Cursor**: [since 7 December 2026](https://cursor.com/changelog/multiplayer-slack) the machine is the team's, and each turn has the sign-in and the approvals of who sent it. Before, [a second person acted as the first one](https://forum.cursor.com/t/cursor-cloud-agent-sessions-are-shared-across-users-act-on-behalf/158866), and the maker called it intended (April 2026).
- **GitHub Copilot**: [in a channel](https://docs.github.com/en/copilot/how-tos/copilot-integrations/integrate-cloud-agent-with-teams) it acts as itself, anyone adds words, and only who may write steers. Its [SDK](https://docs.github.com/en/copilot/how-tos/copilot-sdk/setup/scaling) locks no shared session, so each builder must put the words in order himself.
- **Slack**: [its guide](https://docs.slack.dev/ai/building-for-multiplayer) lets the words of others inform and not direct, and asks when two wishes conflict. Anyone in a channel can press a button, so the agent must check who did.
- **Amp**: [sharing](https://ampcode.com/docs/collaborate/multiplayer) ends by itself after 7 days at most. Everyone who takes part reaches the secrets, and tools far away are called as the owner.
- **Delta**: [a turn runs at its sender](https://delta.dev/docs/collaboration/collaborate-thread), with his rights and never on the machine of another. What an agent can reach changes from turn to turn.
- **Warp**: [the right to edit](https://docs.warp.dev/agents/local-agents/session-sharing) is asked for and granted. Secrets that it hides elsewhere are shown to guests.
- **Cloudfield**: [one person controls a session](https://github.com/3xDevOps/cloudfield/blob/a70c789456e792372c9d6fa3b8028fc2ed63ff73/docs/coordination.md), and only he gets its questions. Two members who are one human [can be merged](https://github.com/3xDevOps/cloudfield/blob/a70c789456e792372c9d6fa3b8028fc2ed63ff73/docs/teams.md), and nothing undoes it.

### Agents on several machines

- **Claude Code**: [words of another session](https://code.claude.com/docs/en/cross-session-messaging) approve nothing and run no command, and the reader is told that no person wrote them. It joins the sessions of one account alone, and two that answer each other slowly can go on for thousands of messages.
- **Peerspan**: [a person is an ssh key](https://github.com/peerspan/peerspan/blob/main/docs/decentralized-spec.md), and each machine checks signed rights that end soon, with no server between. The price is a join in seven steps, and a network that stops when its root stays away.
- **A2A**: [no identity in the message](https://a2a-protocol.org/latest/topics/enterprise-ready): the link proves it. furb does so for people. For an agent it believes `by`.

## Unknown

- Words of a guest stay in the past of an agent, and a later reply for the owner alone can follow them. The rule above does not hold that.
- Whether that rule lets a guest stop work of the owner by one word. A probe with two people and one agent would show it.
- What bounds an agent that works for a guest: an account of its own on the machine, or a sandbox. Until then a right to speak is that of the owner.
- What a room does while its host is away, how a lost right reaches a session that is offline, and what happens when a lost session comes back beside its copy.
- How a line that is said again after a person got an id is still found by its old key.
- How well the shared sessions above hold up in use: their pages were read, and none was run.
