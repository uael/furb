---
name: expert
description: Use before you design, write or review furb code or a design note.
---

# Work as an expert

Write only code that an expert would write, and that an expert would pass in review.

## The skills of each task

- To write: `codebase-design`.
- To review a design note or a diff: `code-review`.
- For architecture and convergence: `improve-codebase-architecture` and the rules of Ousterhout,
  `a-philosophy-of-software-design`.
- For a refactor: the rules of Fowler, `refactoring`.
- For the front end: the commands `critique`, `distill`, `audit` and `polish` of `impeccable`, with `opentui` and
  `frontend-design`.
- To write a test: `tdd`, below the suite of `docs/develop.md` and the skills `testing` and `test-audit`.

The rules below win over each of these skills, and `AGENTS.md` wins where it says more. A review reads a design note as
the diff that it will make, and gives one report. Each finding has a concrete case, the smallest fix that works, and a
grade: **Must fix**, **Should fix** or **Nice to have**. A smell of `code-review` with a concrete case is a finding, not
a judgement call.

## 1. Read the mechanism of furb first

A new capability extends a mechanism that furb has. Before you write code, find the one that does the nearest thing: the
engine `src/furb/engine.py` and its contract `src/furb/engine.pyi`, the Kernel `src/furb/kernel.py`, the World in
`src/world/`, a kit or a skill. Read it whole, and name it in your design note or your pull request. When no mechanism
fits, say why.

## 2. No shortcut, no deferral

No hack and no workaround. Never defer the right solution because it is harder: build it now. An unfinished path stands
only for a real blocker that you report, and its error says what is missing and why. A comment that marks a shortcut,
such as `shortcut:`, is a finding of **Must fix**, not a decision.

A finding on a change is fixed in that change, whatever its grade. The refactor that a change needs is part of that
change, also in the loop of `tdd`.

## 3. Converge

Do one thing in one way. Two concepts that serve one purpose become one. Repair, move or delete the implementation that
stands; never build a parallel one to avoid fixing it. A change that adds a second way to do a thing deletes the first
way in the same change, or the review refuses it.

Get the explicit consent of the owner of the repository before a change removes a public capability, as a name of the
contract or of a door, adds a cost that crosses each part, or adds spend.

## 4. The size of a diff

A pattern that repeats becomes one function that each place reuses. Meet a limit of size by a better representation,
never by deleting a capability, obscuring a name or inlining a concept out of sight.

A diff that is larger than its idea is a finding of **Must fix**, and its case is the smaller diff that does the same
thing. A copy of code that furb holds already is one too: the fix uses that code and names its path.

These rules never cut validation at trust boundaries, the handling of errors that prevents data loss, security or
accessibility.

## 5. The texts of others

`codebase-design`, `improve-codebase-architecture`, `code-review` and `tdd` come from
[mattpocock/skills](https://github.com/mattpocock/skills), `a-philosophy-of-software-design` and `refactoring` from
[ciembor/agent-rules-books](https://github.com/ciembor/agent-rules-books), and `impeccable` from
[pbakaus/impeccable](https://github.com/pbakaus/impeccable). Do not edit these texts: to take a later tag than the one
that their `metadata` names, install them again with `gh skill install --pin` and keep the same files. furb holds the
texts alone, so these parts of them do not apply:

- Their scripts, plugins, hooks, commands and configs: run none. `impeccable` takes the path "Launcher unavailable" of
  its Setup, and the report says that no step of `scripts/impeccable` ran.
- The skills and the files that furb does not hold, as `grilling`, `domain-modeling`, `setup-matt-pocock-skills`,
  `HTML-REPORT.md` and the other commands of `impeccable`.
- A `GLOSSARY.md`, an ADR or an HTML report: write none. The design note and the pull request hold what they would hold.
- A question to the user: decide from the brief and the rules, and name each decision in the pull request. Ask only when
  a product decision that no one made, or a permission that you lack, blocks the correct action.

## 6. Private words

Words of a person in a session are private. Never quote them, translate them or attribute them in code, docs, skills,
commits, PRs or issues: state the rule they carry, in plain English.
