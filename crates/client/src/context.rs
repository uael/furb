//! The kinds of what the last answer of the chain of a thread read: the engine, which is its system
//! prompt, the doctrine, the code of the kits, the skills, the tools of MCP, the memory files
//! and the turns of the work, which the client parts from the turns of the chain while the box of
//! the context shows them.

use std::mem;

use furb_wire::protocol::{Answer, Verb};
use serde_json::Value;

use crate::{Asked, Client, Key};

/// A kind of content of what an answer read.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Content {
  Engine,
  Doctrine,
  Kits,
  Skills,
  Mcp,
  Memory,
  Turns,
}

impl Content {
  /// Each kind, in the order of the bar, which is the order in which the chain reads them: its
  /// system prompt first, then its setup, then the turns of the work at its end.
  pub const ALL: [Self; 7] =
    [Self::Engine, Self::Doctrine, Self::Kits, Self::Skills, Self::Mcp, Self::Memory, Self::Turns];

  /// The name of the kind, as the box writes it.
  pub const fn name(self) -> &'static str {
    match self {
      Self::Engine => "Engine (System Prompt)",
      Self::Doctrine => "Doctrine",
      Self::Kits => "Kits",
      Self::Skills => "Skills",
      Self::Mcp => "MCP",
      Self::Memory => "Memory files",
      Self::Turns => "Turns",
    }
  }
}

/// How the box of the context splits what the last answer read: by its kinds, or by what came
/// from the cache, what the answer wrote to it and what was new.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
pub enum Split {
  #[default]
  Kinds,
  Cache,
}

/// The kinds of what an answer read, each with its tokens in the order of the bar, and the tokens
/// of that answer, so the client asks them again once a later answer reads more. No kind stands
/// when the turns held no answer. While no answer read the chain that it stands as now, they are
/// the kinds of its turns, counted from their characters, and no answer gives their tokens.
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct Parts {
  pub read: Option<u64>,
  pub kinds: Vec<(Content, u64)>,
}

impl Client {
  /// The ask of the turns of the chain of the open thread, while its box holds no parts of its last
  /// answer: the bar of the box shows the kinds in their colors, folded or not. The view of the
  /// cache needs none, but while no answer read the chain that it stands as now, the box counts its
  /// turns.
  pub(crate) fn parts_due(&self) -> Option<(usize, Verb, Asked)> {
    let opened = self.thread.as_ref()?;
    let thread = &opened.thread;
    let read = thread.context.as_ref()?.read.map(|one| one.tokens);
    let shown = self.split == Split::Kinds;
    let held = thread.parts.as_ref().is_some_and(|one| one.read == read);
    let asked = Asked::Parts(thread.key.clone(), read);
    let asking = self.asked.values().any(|one| *one == asked);
    let (life, on) = (thread.key.1.clone(), Some(thread.key.2.clone()));
    ((shown || read.is_none()) && !held && !asking).then_some((
      thread.key.0,
      Verb::Turns { life, on },
      asked,
    ))
  }

  /// The turns that a machine gave for the box of a thread, parted by kind with its system
  /// prompt; a refusal parts nothing, so the client does not ask again until a later answer.
  pub fn parted(&mut self, key: &Key, read: Option<u64>, answer: Option<Answer>) {
    let system = self.system;
    let Some(opened) = self.thread.as_mut().filter(|one| one.thread.key == *key) else { return };
    let kinds = match answer {
      Some(Answer::Values(turns)) => kinds(&turns, system, read),
      _ => Vec::new(),
    };
    opened.thread.parts = Some(Parts { read, kinds });
  }

  /// The box shows the kinds when it showed the cache, and the cache when it showed the kinds.
  pub fn split_again(&mut self) {
    self.split = match self.split {
      Split::Kinds => Split::Cache,
      Split::Cache => Split::Kinds,
    };
  }
}

/// How many characters a token holds where no answer measures it: about what the tokenizers of
/// the models read in code and in English.
const CHARACTERS: f64 = 3.5;

/// The kinds of what the last answer of turns read, which sum to the tokens that it read. Its
/// usage counts the system prompt and the turns before it, but no kind: so the characters of each
/// kind are counted, and that answer gives the tokens of a character of all. Only the last answer
/// surely read this chain, since a compaction keeps turns of the model with the usage of the chain
/// before it. An answer that read 0 tokens told no usage, since each request reads its system
/// prompt, so it counts as no answer. With no read, no answer read the chain as it stands, so each
/// turn counts at the tokens of a character of [`CHARACTERS`].
fn kinds(turns: &[Value], system: &str, read: Option<u64>) -> Vec<(Content, u64)> {
  let last = turns.iter().enumerate().rev().find_map(|(at, turn)| {
    let read = turn.get(2)?.get(0)?.as_f64()?;
    (turn.get(0)?.as_str()? == "assistant" && read > 0.0).then_some((at, read))
  });
  let (counted, told) = match (read, last) {
    (None, _) => (turns, None),
    (Some(_), Some((at, read))) => (turns.get(..at).unwrap_or_default(), Some(read)),
    (Some(_), None) => return Vec::new(),
  };
  let characters = characters(counted, system);
  let all: f64 = characters.iter().map(|one| one.1).sum();
  let rate = told.map_or(1.0 / CHARACTERS, |read| read / all);
  let mut kinds = characters.map(|(kind, characters)| (kind, tokens(characters * rate)));
  // The turns take what the rounding left, so the kinds sum to what the answer read.
  let others: u64 = kinds.iter().filter(|one| one.0 != Content::Turns).map(|one| one.1).sum();
  for one in kinds.iter_mut().filter(|one| one.0 == Content::Turns) {
    one.1 = told.map_or(one.1, |read| tokens(read).saturating_sub(others));
  }
  kinds.into_iter().filter(|one| one.1 > 0).collect()
}

/// The characters of each kind of the system prompt and of turns, in the order of the bar.
fn characters(turns: &[Value], system: &str) -> [(Content, f64); 7] {
  let mut characters =
    Content::ALL.map(|kind| (kind, if kind == Content::Engine { count(system) } else { 0.0 }));
  for (_, _, kind, text) in pieces(turns) {
    for one in characters.iter_mut().filter(|one| one.0 == kind) {
      one.1 += count(text);
    }
  }
  characters
}

/// Each piece of turns with its kind, in their order: the place of its turn, whether the model
/// wrote it, its kind and its text. A turn of the model is one piece of the work; a turn that shows
/// a kit is one piece of the kits; any other turn is a piece for each paragraph.
pub(crate) fn pieces(turns: &[Value]) -> Vec<(usize, bool, Content, &str)> {
  let mut pieces = Vec::new();
  let mut kit = false;
  for (at, turn) in turns.iter().enumerate() {
    let python = turn[1].as_str().unwrap_or_default();
    if turn[0] == "assistant" {
      // The setup plays the code of each kit in a rung of its own and reads its interface after it.
      // A setup of a former build tells the code whole, and one of a build before the module of the
      // kits gives the rung the content of the text.
      let mut lines = python.lines();
      kit = lines.next().is_some_and(|first| {
        first.starts_with("rung(read(")
          && (first.ends_with(", HIDDEN))") || first.ends_with(", HIDDEN).content)"))
      }) && lines.all(|line| line.starts_with("read("));
      pieces.push((at, true, Content::Turns, python));
    } else if mem::take(&mut kit) {
      pieces.push((at, false, Content::Kits, python));
    } else {
      pieces.extend(paragraphs(python).into_iter().map(|one| (at, false, kind(one), one)));
    }
  }
  pieces
}

/// The kind of a paragraph of a user turn, by the path that it tells or by its act.
fn kind(paragraph: &str) -> Content {
  if paragraph.starts_with("#mcp") {
    return Content::Mcp;
  }
  let path = paragraph
    .lines()
    .take(3)
    .find_map(|line| line.split_once("_path = '").map(|(_, path)| path.trim_end_matches('\'')));
  let name = path.map(|path| path.rsplit(['/', '\\']).next().unwrap_or(path));
  match (path, name) {
    (Some("skills://"), _) => Content::Skills,
    (_, Some("DOCTRINE.md")) => Content::Doctrine,
    (_, Some("AGENTS.md" | "CLAUDE.md" | "AGENTS.local.md" | "CLAUDE.local.md")) => Content::Memory,
    _ => Content::Turns,
  }
}

/// The paragraphs of a user turn, each from the line of its head, as `#read4`. A heading of
/// markdown in a text that a paragraph quotes, as `# Title`, starts none.
fn paragraphs(python: &str) -> Vec<&str> {
  let heads = python.match_indices("\n\n#").map(|(at, _)| at + 2).filter(|at| {
    python.get(at + 1..).is_some_and(|rest| {
      rest.starts_with(|next: char| next.is_ascii_alphanumeric() || next == '_')
    })
  });
  let starts: Vec<usize> = [0].into_iter().chain(heads).chain([python.len()]).collect();
  starts.windows(2).filter_map(|pair| python.get(*pair.first()?..*pair.last()?)).collect()
}

/// The characters of a text.
#[expect(clippy::cast_precision_loss, reason = "a turn holds far fewer characters than 2^52")]
fn count(text: &str) -> f64 {
  text.chars().count() as f64
}

/// A count of tokens, rounded to the nearest whole token.
#[expect(
  clippy::cast_possible_truncation,
  clippy::cast_sign_loss,
  reason = "the count is a share of what an answer read, a whole number of at least 0"
)]
fn tokens(count: f64) -> u64 {
  count.max(0.0).round() as u64
}

#[cfg(test)]
#[path = "context.test.rs"]
mod tests;
