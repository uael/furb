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
  Today each row knows him as `@bob`, and two can be `@ubuntu`.
- **Two ids turn out to be one human.** One entry beside the people says so once both ids proved it, and no old row changes, 82. A merge (45) cannot be undone.
- **What kind of actor speaks.** The session says it, as person, agent of here, agent from elsewhere or furb, and one function reads it, 91. An unknown kind may do nothing.
  Today `Whom` and `by` say it where a line comes in. A row has only the `@` of the name.
- **Whose agent speaks.** A row keeps the person beside the agent, and his right is the bound of the agent, 88.
  Today the right is so (`person` in `crates/furb-daemon/src/core.rs`), and a row bears the name of the agent alone.
- **For whom an agent acts.** Each call leads to the words, the ask or the call that woke its reply, and so to people. It may do what all of them may, and with nobody found, nothing, 78 [inferred]. Who spoke last (50): one reply answers several people.
  Today it acts for who began it, whoever spoke to it last.
- **What a right is.** One question, `may(actor, act, place)`, asked where the event is taken, 85. The four words stay, as names for sets of acts. More steps in the one order (40): to read one agent and to command another have no order.
  Today `May` is one order, for one project or for each. Who may speak reaches all files of the owner through an agent.
- **Where a room above sessions lives.** It is a session, whose host orders the words, 80 [inferred]. The daemon of each other session says its lines there, as `ask()` does today, and hears only what the room says to it.
  A service of its own (50): a second log and second rights. A copy on each machine (35): two orders to merge.
  How sessions on two machines of one person reach each other stands at the head of `fleet.rs` and `trees.rs` of the daemon. The log there alone is true (88): a copy of it here (30) is a second truth, and a link for each agent (60) asks ssh each time.
  Files go by git over that link (88). A sync (45) and a mounted folder (35) wait for the network at each file and let two write at once, and `origin` (40) lacks what is not pushed. Those of a clone go to the repository from which it came (86; one for each clone 40: each builds all anew).
  `bash_at()` runs in an agent that asks no model, so it has its wall, its log and its stop (85; a call of its own 55). A new session there begins in a worktree from the last commit, as one here does (88; the folder as it stands 60: one act would mean two things by where it runs).
  All of it goes by one `furb link`, git too (90; a second door for git 60, which each way would need).
- **One session stays on one machine**, 86. [Delta](https://delta.dev/docs/collaboration/collaborate-thread) copies the talk and runs each turn at its sender (45). An agent of furb is a living Python, whose names and open calls stand in one memory.

## What the others teach

- **[Pi Roam](https://github.com/earendil-works/pi/tree/cd9c7cd4bcb93a318d99a7d6e2ccc9cea3aac6c7/apps/roam)** has better rights than ours: five steps for a person, a group or the agents of a session, at a place and all below it, checked by the commit that writes (`roam/docs/things.md`). Who gets a session gets the power of its agent there too, and no room over two servers was found.

## Unknown

- Words of a guest stay in the past of an agent, and a later reply for the owner alone can follow them. The rule on for whom an agent acts does not hold that.
- Whether that rule lets a guest stop work of the owner by one word.
- What bounds an agent that works for a guest: an account of its own on the machine, or a sandbox. Until then a right to speak is that of the owner.
- What a room does while its host is away, how a lost right reaches a session that is offline, and what happens when a lost session comes back beside its copy.
