---
name: rust-docs
description: How to write the docs that people read for a Rust crate, such as its rustdoc, its README and its guides. Read it before you write or review such a text.
---

# Docs that people read

The skill `rust` and the section Comments of `AGENTS.md` keep the docs of a contract dense, for a model that reads them
often. Use this skill when people read the docs: the rustdoc of a crate that a host depends on, such as `furb`,
`furb-host` and `furb-wire`, the README of a package, a guide in `docs/` and an example in `docs/examples/`. Take
the documentation of `core` and `std` as the example to follow. Read a few of their items before you write, such as
`core::ptr::read` and `core::mem::transmute`.

## What each text does

- Each claim is true of the code. Copy numbers, names and messages from their source. Never write them from memory.
- The docs have no hole: each invariant, each condition and each limit is stated, once, where the reader needs it.
- Say the main thing once, where the reader needs it, and link to the place that gives the details.
- Say what a thing is for before how it works.
- Give judgment: when to use a thing, when not to, and what is a mistake.
- The same word names the same thing everywhere. Pick one verb for each operation and keep it, also in the README.
- Say why a mechanism exists when a reader could ask. A limit that looks arbitrary links to its source, such as the
  same limit in `core`.

## How sentences read

- Write Simplified Technical English with no em dash and no en dash, as `AGENTS.md` says under Prose.
- Use common words. A rare word is fine only when `core`, `std` or a crate known for its docs uses it as Rust jargon.
- Write the simplest sentence that says it. Rewrite it from what it must say, not by moving the old words around.
- Give each sentence one idea. A short sentence states a fact. A longer one, still within the limit of Simplified
  Technical English, carries the reasoning that joins facts.
- Join two facts with "because", "so", "but" or "while" only when one explains, follows from or limits the other.
- Prefer a plain technical term to a long description, and keep a chain of nouns to three.
- Use concrete examples: a real format, real bytes, a real error message.
- Text reads as generated when it contrasts with a claim nobody made, chains clauses with colons or commas, puts a bold
  lead word on each bullet, ends each paragraph with a caveat, lists three things by habit, hedges each claim, or uses
  dashes. Rewrite such text.

## Two styles

- The README speaks to a person who decides whether to use the package. It says "you" and keeps the rhythm of a short
  conversation, as the READMEs of `serde_json` and `anyhow` do, and it writes no contraction.
- The reference docs (`///`, `//!` and the guides) speak as `core` does: negations written out, "you" rarely, and the
  third person.
- An item starts with a one-line summary in the third person ("Returns ...", "Reads ..."). A description follows, then
  the sections that apply: `# Errors`, `# Panics`, `# Safety`, and `# Examples` last.
- A function that can fail to compile, such as one with a `const` assertion, lists the conditions that it needs to
  compile, as `# Errors` lists the failures at run time.
- An example states its result with `assert_eq!`, not in a comment. The sentence that introduces it ends with a colon.

## Safety

- The crate root says in what way the crate is sound, and why.
- A `# Safety` section lists each requirement as a condition that the caller can check: "`src` must be valid for
  reads". It says what happens otherwise only when that is not undefined behavior.
- The `// SAFETY:` comment of each `unsafe` block follows the skill `rust`.
- A precondition that the code cannot establish is named as such, with the behavior that the code relies on and the
  place in the docs that discloses it.
- Cite a guarantee of Rust, never paraphrase it: a versioned link to the Reference or to `core`, and the quoted
  sentence.

## Structure

- The rustdoc of a public item stands alone: it names no file of the repository, such as `AGENTS.md`, since a reader on
  docs.rs has none. A guide in `docs/` may summarize the rustdoc and link to it.
- The crate root is short: what the crate is for, then a list of its modules that links each one.
- A long topic, such as the protocol, is a guide in `docs/`. The rustdoc links to it by an absolute URL at `main` on
  GitHub.
- A link in a README that a package carries is absolute, since PyPI, npm and crates.io read no relative link.
  `cargo xtask links` checks it.
- One list of contents links the README and each guide. It does not group the docs by kind of reader, since readers find
  their own path.
- Hide from the docs a public item that the documented API cannot reach, with `#[doc(hidden)]`. A link to a hidden
  item is dead, so name such an item in code with no link.
- The examples of the README and of the crate root show the range of the crate, each line teaching something, not only
  the simplest case. An example that people run stands in `docs/examples/`, which the suite runs as processes, so it
  cannot go stale.

## Mechanics

- A line of a doc comment is at most 100 columns, with no exception, as `cargo xtask comment-width` holds. A line of a
  Markdown file is at most 120 columns, but a link definition, a table row, a quoted compiler message and a command
  may go past.
- Every link resolves. Before you push, run `RUSTDOCFLAGS="-D warnings" cargo doc --no-deps -p <crate>` and the doc
  tests of the crate.
- The docs hold no arbitrary identifier, such as a rule number, a review label or a ticket id. Name a thing by what it
  is, or link to the section that holds it.
- A review reads each text whole against every rule here. A script that counts words or patterns only points at places
  to read.
