//! The turns of a chain as the messages that a model reads.

use std::collections::HashSet;

use rig_core::{
  completion::CompletionError,
  message::{AssistantContent, Message, Reasoning, UserContent},
};

use super::{
  images::{self, Images},
  model::Model,
  watch,
};
use crate::fact;
use crate::{
  value::{ObjectRef, entry, items},
  view::closes,
  wire,
};
use std::mem;

/// The id of a thought that the provider cut at the most of its turn, or that ended with no word,
/// and gave back to its model to write its word with no more thought.
pub(super) const CUT: &str = "cut";

/// The most characters of a thought that the provider cut that a model that forgets reads again in
/// each later turn.
pub(super) const TAIL: usize = 16_384;

/// The blocks of a turn of a model that forgets its thought, less that thought: but for the end of
/// a thought that the provider cut, [`TAIL`] characters at most, since the model wrote a word from
/// that thought alone, and with no thought of it in the next turn, it thinks again to the most of
/// that turn. Every later request phrases the turn the same, so it starts with the bytes of the
/// request before it, which a cache of the provider holds.
fn forgotten(blocks: Vec<AssistantContent>) -> Vec<AssistantContent> {
  blocks
    .into_iter()
    .filter_map(|one| match one {
      AssistantContent::Reasoning(thought) if thought.id.as_deref() == Some(CUT) => {
        let text = thought.display_text();
        Some(AssistantContent::Reasoning(Reasoning::new(tail(&text, TAIL)).with_id(CUT.to_owned())))
      }
      AssistantContent::Reasoning(_) => None,
      other => Some(other),
    })
    .collect()
}

/// The last characters of a text, this many at most.
pub(super) fn tail(text: &str, most: usize) -> &str {
  let skip = text.chars().count().saturating_sub(most);
  text.char_indices().nth(skip).and_then(|(at, _)| text.get(at..)).unwrap_or_default()
}

/// The turns of a chain as messages of rig. The engine phrases every turn as python and the
/// provider renders nothing: a user turn goes as its python and the images that the prompts it
/// opens name, each after the text that names it and once in the request, and one that holds
/// nothing goes not at all; an assistant turn goes as the blocks its provider gave, less its
/// thought for a model that forgets it, as [`forgotten`] says, or as its python when a provider of
/// another kind gave them. A record of an earlier build holds turns of a model whose word its gate
/// refused: such a turn goes on the user side, as a quote under the finding of its rung, so the
/// model reads it as a word that the chain refused and never as one that it would write again.
pub(super) fn rendered(
  turns: ObjectRef<'_>,
  forgets: bool,
  images: &mut Images,
) -> Result<Vec<Message>, CompletionError> {
  let mut messages = Vec::new();
  // Whether the last turn of the model held nothing but marks, so the next user turn joins the one
  // before it.
  let mut joins = false;
  // The images that an earlier turn gave, which no later turn gives again.
  let mut given = HashSet::new();
  // The word of the turn of the model that the gate of an earlier build refused, which the next
  // user turn holds under its finding.
  let mut quoted: Option<(String, usize)> = None;
  for (at, turn) in items(turns).into_iter().flatten().enumerate() {
    let Some(role) = entry(&turn, 0).and_then(|one| one.as_str()) else { continue };
    let python = entry(&turn, 1).and_then(|one| one.as_str()).unwrap_or_default();
    if role == "assistant" {
      let next = entry(&turns, at + 1).and_then(|one| entry(&one, 1)?.as_str().map(str::to_owned));
      if let Some(place) = next.as_deref().and_then(refusal) {
        // The quote holds the word less the marks of a fence or of a tool call, which the model
        // would write again.
        let word = watch::bare(python).map_or_else(|| python.to_owned(), |(word, _)| word);
        quoted = (!word.trim().is_empty()).then_some((word, place));
        joins = true;
        continue;
      }
      let blocks = entry(&turn, 3)
        .and_then(|one| serde_json::from_value::<Vec<AssistantContent>>(wire::record(one)).ok())
        .map(|blocks| if forgets { forgotten(blocks) } else { blocks })
        .filter(|blocks| !blocks.is_empty())
        .unwrap_or_else(|| vec![AssistantContent::text(python)]);
      let (blocks, bared) = unmarked(blocks);
      joins = bared && !blocks.iter().any(|one| matches!(one, AssistantContent::Text(_)));
      if !joins {
        messages.push(Message::Assistant { id: None, content: blocks });
      }
      continue;
    }
    let held = quoted.take().map(|(word, place)| refused(python, place, &word));
    let python = held.as_deref().unwrap_or(python);
    if python.is_empty() {
      continue;
    }
    let seen = images
      .named(python, &mut given)
      .map_err(|no| CompletionError::ProviderError(no.to_string()))?;
    spoken(&mut messages, python, seen, mem::take(&mut joins));
  }
  Ok(messages)
}

/// The turns of a chain as the messages that a model reads, as [`rendered`] gives them. A model
/// that takes no image refuses a turn that names one.
pub(super) fn messages(
  turns: ObjectRef<'_>,
  model: &Model,
  images: &mut Images,
) -> Result<Vec<Message>, CompletionError> {
  let messages = rendered(turns, model.forgets, images)?;
  let image = |one: &UserContent| matches!(one, UserContent::Image(_));
  let names = |one: &Message| matches!(one, Message::User { content } if content.iter().any(image));
  if !model.images && messages.iter().any(names) {
    return Err(CompletionError::ProviderError(format!("{} does not accept images.", model.name)));
  }
  Ok(messages)
}

/// A user turn as a message of rig, with the images that it names: its text and its images in the
/// order of the turn, each image after the text that names it, joined to the last user turn when
/// the turn of the model between them held nothing but marks, and else a message of its own.
pub(super) fn spoken(
  messages: &mut Vec<Message>,
  python: &str,
  seen: Vec<images::Seen>,
  joins: bool,
) {
  let joined = joins && matches!(messages.last(), Some(Message::User { .. }));
  // The open of a chain after the setup that it holds goes as a block of its own, so the setup
  // that every chain with no source shares ends a block, which a provider can keep in its cache.
  // A turn that joins the last one goes on after the text of it, as blocks with no such cut.
  let mut parts = images::sequence(python, seen, if joined { None } else { banner(python) });
  if joined && let Some(Message::User { content }) = messages.last_mut() {
    if let Some(UserContent::Text(was)) = content.iter_mut().next_back()
      && let Some(UserContent::Text(first)) = parts.first()
    {
      was.text = format!("{}\n\n{}", was.text, first.text);
      parts.remove(0);
    }
    content.extend(parts);
    return;
  }
  messages.push(Message::User { content: parts.into_iter().collect() });
}

/// Where the open of a chain starts in a user turn, as `#chain3` alone on the line that starts a
/// paragraph after another, which the setup of the chain stands before.
pub(crate) fn banner(python: &str) -> Option<usize> {
  python.match_indices("\n\n#chain").map(|(at, _)| at + 2).find(|&at| {
    let rest = python.get(at + "#chain".len()..).unwrap_or_default();
    let digits = rest.bytes().take_while(u8::is_ascii_digit).count();
    digits > 0 && rest.get(digits..).is_some_and(|rest| rest.starts_with('\n'))
  })
}

/// Where the finding of a refused rung ends in a user turn that holds one, `#rungN refused` at the
/// start of a paragraph with its findings after it: the end of the line of its findings, or of the
/// quote that holds them.
pub(super) fn refusal(python: &str) -> Option<usize> {
  let mut from = 0;
  let head = loop {
    let at = from + python.get(from..)?.find(" refused\n")?;
    let before = python.get(..at)?;
    let start = before.rfind('\n').map_or(0, |one| one + 1);
    let name = before.get(start..)?.strip_prefix('#').unwrap_or_default();
    if fact::named(name, "rung") && (start == 0 || before.get(..start)?.ends_with("\n\n")) {
      break (name, at + " refused\n".len());
    }
    from = at + 1;
  };
  let (name, body) = head;
  let rest = python.get(body..)?;
  let line = |from: usize| {
    rest.get(from..).and_then(|tail| tail.find('\n')).map_or(rest.len(), |one| from + one)
  };
  let end = if rest.starts_with(&format!("{name}_findings = ")) {
    line(0)
  } else {
    let tag = rest.strip_prefix("<s:")?.split_once('>')?.0;
    line(rest.find(&format!("</s:{tag}>"))?)
  };
  Some(body + end)
}

/// A user turn with the word that the gate of an earlier build refused quoted under the finding
/// that ends at this place, under the name `rungN_word` that a rung tells its word by, so the model
/// reads it as the word of that rung.
pub(super) fn refused(python: &str, place: usize, word: &str) -> String {
  let (head, tail) = python.split_at_checked(place).unwrap_or((python, ""));
  let start = head.rfind("\n\n").map_or(0, |one| one + 2);
  let rung = python.get(start + 1..).and_then(|rest| rest.split(' ').next()).unwrap_or_default();
  let mut name = format!("{rung}_word");
  while closes(word, &name) {
    name.push('_');
  }
  let word = word.trim_end_matches('\n');
  format!("{head}\n<s:{name}>\n{word}\n</s:{name}>{tail}")
}

/// The blocks of a turn of a model less the marks of a fence or of a tool call in each text, which
/// [`watch::bare`] drops, with each text that held only marks gone, and whether a mark went. A turn
/// of a record that an older provider made can hold them, as a word that its gate refused for them,
/// and the model reads the finding of that gate in the next turn, and never the marks, which it
/// would write again.
fn unmarked(blocks: Vec<AssistantContent>) -> (Vec<AssistantContent>, bool) {
  let mut bared = false;
  let blocks = blocks
    .into_iter()
    .filter_map(|one| match one {
      AssistantContent::Text(text) => match watch::bare(&text.text) {
        Some((word, _)) => {
          bared = true;
          (!word.trim().is_empty()).then(|| AssistantContent::text(word))
        }
        None => Some(AssistantContent::Text(text)),
      },
      other => Some(other),
    })
    .collect();
  (blocks, bared)
}
