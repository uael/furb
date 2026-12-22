//! The watch over the word of a reply while its model writes it.
//!
//! A word is python, and a statement of it that cannot be python stays so whatever the model
//! writes after it. So the provider reads the statements that a model finished, each as it
//! finishes, and ends the reply at the first one that cannot be python, with the word as far as
//! that statement. The run of that word raises there, as the run of the whole one does, and the
//! model is not made to write the rest of a word that cannot run.
//!
//! Whether the statements that a model wrote so far are whole is the answer of the parser of
//! monty, the one judge of the grammar: a string, a bracket or a block that stands open makes them
//! incomplete, whatever line starts at the left edge inside it, as a paragraph of a triple quote
//! does. A line at the left edge after them only says that no block of theirs goes on.
//!
//! The statements that a model finished run as the model writes the rest: the provider says each
//! new part of the word as a writing of its rung, a fact that the Kernel hears and runs. A
//! statement that raised ends the word where it raised, which the Kernel says as the fact ran, so
//! the reply ends there. Once a part ran, the turn of the reply is never a word other than the one
//! that ran: it is the word as far as the parts that ran, whatever the model wrote after them that
//! cannot be python, since a later life runs the word of the rung and a statement of it must run
//! there as it ran.

use monty::{ReplContinuationMode, detect_repl_continuation_mode};
use ruff_python_parser::{ParseErrorType, parse_module};
use ruff_text_size::Ranged;

/// The mark that opens a quote in a word: `<s:name>` at the start of a line.
pub(super) const QUOTE: &str = "<s:";

/// The mark that opens the end of a quote in a word: `</s:name>` at the end of a line.
const UNQUOTE: &str = "</s:";

/// Whether the text after the end of a line starts a statement at the left edge. The mark of a
/// fence and the close of a tag of a tool call start none, since [`Bare`] drops them: so the last
/// statement of a word that a fence or a tool call wraps runs with the whole turn, and a close in
/// it does not end the reply before its model said what the reply read.
fn starts(mut rest: impl Iterator<Item = char>) -> bool {
  match (rest.next(), rest.next()) {
    (Some(one), next) => !(one.is_whitespace() || one == '`' || (one == '<' && next == Some('/'))),
    (None, _) => false,
  }
}

/// What a reply that is watched has of its word so far.
#[derive(Default)]
pub(super) struct Watch {
  text: String,
  /// Where the last statements to read ended: the start of a line at the left edge, or 0.
  seen: usize,
  /// The word, as python, that the parts given to the Kernel hold.
  sent: String,
  /// Where in the text the parts given to the Kernel end: the start of a line at the left edge, or 0.
  given: usize,
  /// Whether the word is given to the Kernel in no part, as when a pause held its first part.
  whole: bool,
  /// What the model wrote after the last end of a line, which the text takes once its line ends.
  tail: String,
  /// The marks of a fence or of a tool call that the text drops as each line ends.
  bare: Bare,
}

impl Watch {
  /// The word grown by a part the model wrote, and where the statements to read end if a new line
  /// at the left edge started after statements that monty does not call incomplete: the start of
  /// the last such line. A statement that starts there may not be whole, but every statement before
  /// it is, since no string or bracket of theirs stands open, and the line at the left edge goes on
  /// with no block of theirs. The text takes each line once it ends, less the marks that [`Bare`]
  /// drops, so a line that the text has not taken yet only says whether a line at the left edge
  /// starts.
  pub(super) fn wrote(&mut self, part: &str) -> Option<usize> {
    self.tail.push_str(part);
    while let Some(at) = self.tail.find('\n') {
      let line: String = self.tail.drain(..=at).collect();
      if let Some(kept) = self.bare.line(line.get(..at).unwrap_or_default(), &self.text) {
        self.text.push_str(&kept);
        self.text.push('\n');
      }
    }
    let (text, tail) = (&self.text, &self.tail);
    let end = text
      .get(self.seen..)?
      .match_indices('\n')
      .map(|(at, _)| self.seen + at + 1)
      .filter(|after| starts(text.get(*after..).unwrap_or_default().chars().chain(tail.chars())))
      .rfind(|after| complete(upto(text, *after)) != ReplContinuationMode::IncompleteImplicit)?;
    self.seen = end;
    Some(end)
  }

  /// The word up to where the statements to read end.
  pub(super) fn upto(&self, end: usize) -> &str {
    upto(&self.text, end)
  }

  /// The word as far as the end of a line of it, counted from 1, or as far as the close mark of a
  /// quote that stands open at that line: a quote is one statement, which the word as python holds
  /// on the line of its open mark, so a statement refused there ends where its quote ends.
  pub(super) fn through(&self, line: usize) -> &str {
    let line = closing(&self.text, line);
    let end = self.text.match_indices('\n').nth(line.saturating_sub(1));
    upto(&self.text, end.map_or(self.text.len(), |(at, _)| at))
  }

  /// The word forgotten, as when the model is asked again and writes it from its start.
  pub(super) fn forget(&mut self) {
    *self = Self::default();
  }

  /// The part of a word, as python, that is new since the parts given to the Kernel, and how many characters of the
  /// word stand before it, as python counts them; nothing when the word holds no new statement, or does not follow
  /// what was given.
  pub(super) fn part<'a>(&self, word: &'a str) -> Option<(&'a str, usize)> {
    let part = word.strip_prefix(self.sent.as_str()).filter(|_| !self.whole)?;
    (!part.trim().is_empty()).then(|| (part, self.sent.chars().count()))
  }

  /// The word, as python, given to the Kernel as far as where it ends in the text.
  pub(super) fn gave(&mut self, word: &str, end: usize) {
    word.clone_into(&mut self.sent);
    self.given = end;
  }

  /// The word given to the Kernel in no part from now on, since a pause held its first part.
  pub(super) fn untaken(&mut self) {
    self.whole = true;
  }

  /// Whether the line that starts at this place in the text opens a clause of the statement before it, as `else` does
  /// of an `if`, so that statement is not whole yet though a line at the left edge starts after it.
  pub(super) fn clause(&self, end: usize) -> bool {
    let rest = self.text.get(end..).filter(|rest| !rest.is_empty()).unwrap_or(&self.tail);
    let line = rest.lines().next().unwrap_or_default();
    let word =
      line.split(|one: char| !(one.is_alphanumeric() || one == '_')).next().unwrap_or_default();
    matches!(word, "else" | "elif" | "except" | "finally")
  }

  /// Where a line of the text starts, counted from 1.
  pub(super) fn start(&self, line: usize) -> usize {
    if line <= 1 {
      return 0;
    }
    self
      .text
      .match_indices('\n')
      .nth(line.saturating_sub(2))
      .map_or(self.text.len(), |(at, _)| at + 1)
  }

  /// The text of the word as far as the parts given to the Kernel, when a part was given.
  pub(super) fn ran(&self) -> Option<&str> {
    (self.given > 0).then(|| upto(&self.text, self.given))
  }

  /// What the chain is told of the marks that the text dropped, or of the name that it gave a binding of no name.
  pub(super) fn note(&self) -> Option<String> {
    self.bare.note()
  }

  /// Whether the word ended where its model wrote the head of the tell of an act, so no more of the
  /// reply counts.
  pub(super) fn forged(&self) -> bool {
    self.bare.forged
  }

  /// The word as far as the text took it.
  pub(super) fn word(&self) -> &str {
    &self.text
  }
}

/// The marks that a model writes around its word out of the habit of a fence or of a tool call,
/// which the word loses line by line: a fence, as `` ``` `` alone or with a language, a line that
/// is a tag of a tool call alone, as
/// `<invoke name="python">`, `<function=write>` or their close, or a line that is a break of HTML alone, as
/// `<br>`, while no line of the word stands before it; and once one went, each such line and each fence, a tag
/// of a tool call at the start of a line and its close at the end of one, outside a quote. A line that is the close
/// of a tag of a tool call alone goes too after the word that it ends, when that word is python, so the line stands in
/// no string. A word that no such mark opens keeps each line. A first line of the word that starts with a lone `=`, as
/// the binding of a model that left out its name, binds `_`. A line at the left edge, outside a
/// quote and a string, that is the head of the tell of an act, as `#bash12` or `#rung3 debugged`,
/// ends the word with each line after it: furb alone writes a tell, and a model that writes one
/// goes on with the turn of furb, as outputs that no act gave.
#[derive(Default)]
pub(super) struct Bare {
  /// Whether a mark went.
  dropped: bool,
  /// Whether the first line of the word bound `_` in place of no name.
  named: bool,
  /// Whether the head of the tell of an act ended the word.
  forged: bool,
}

/// The names of the tags of a tool call.
const TAGS: [&str; 5] = ["invoke", "parameter", "function_calls", "function", "tool_call"];

/// What the chain is told after the rung of a turn whose word lost the marks of a fence or of a tool call around it.
const WRAPPED: &str = "wrapped its word in a fence, in the markup of a tool call or in a break of HTML, and the \
  provider dropped that markup: a reply is python and quotes only, with no fence and no markup, and the text of a \
  file is a quote";

/// What the chain is told after the rung of a turn whose word started with a binding of no name.
const NAMED: &str = "started its word with =, a binding with no name, and the provider bound it to _: write the \
  name before =, as in got = 1";

/// What the chain is told after the rung of a turn whose word ended where its model wrote the head
/// of the tell of an act.
const FORGED: &str = "wrote the head of the tell of an act, which furb alone writes, so the provider ended its \
  reply before that line: a word ends at its last line of code, and the next turn tells what each act gave";

impl Bare {
  /// A line of the text as the word holds it, or none when it is a mark that goes. `before` is the word before it.
  pub(super) fn line(&mut self, line: &str, before: &str) -> Option<String> {
    self.forged |=
      head(line) && !open(before) && complete(before) != ReplContinuationMode::IncompleteImplicit;
    if self.forged {
      return None;
    }
    let started = !before.trim_start().is_empty();
    let mut line = line.to_owned();
    let trimmed = line.trim();
    if !open(before)
      && trimmed.starts_with("</")
      && tag(trimmed).is_some_and(str::is_empty)
      && started
      && parse_module(&unquoted(before)).is_ok()
    {
      self.dropped = true;
      return None;
    }
    if (!started || self.dropped) && !open(before) {
      if fence(trimmed) || (!started && broke(trimmed)) {
        self.dropped = true;
        return None;
      }
      if let Some(mut rest) = tag(trimmed) {
        while let Some(more) = tag(rest) {
          rest = more;
        }
        self.dropped = true;
        if rest.is_empty() {
          return None;
        }
        line = rest.to_owned();
      }
      if self.dropped {
        let end = line.trim_end();
        if let Some(kept) = ["</parameter>", "</invoke>", "</function>"]
          .into_iter()
          .find_map(|close| end.strip_suffix(close))
        {
          line = kept.to_owned();
        }
      }
    }
    if !started
      && let Some(rest) = line.trim_start().strip_prefix('=')
      && !rest.starts_with('=')
    {
      self.named = true;
      line = format!("_ ={rest}");
    }
    Some(line)
  }

  /// What the chain is told of what the word lost or gained, if it lost or gained anything.
  pub(super) fn note(&self) -> Option<String> {
    let said: Vec<&str> =
      [self.dropped.then_some(WRAPPED), self.named.then_some(NAMED), self.forged.then_some(FORGED)]
        .into_iter()
        .flatten()
        .collect();
    (!said.is_empty()).then(|| said.join(", and "))
  }
}

/// Whether a line is the head of the tell of an act, as `#bash12` or `#rung3 debugged`: the name of
/// an act, its kind then its number, after `#` at the left edge, alone or before a space.
fn head(line: &str) -> bool {
  let Some(name) = line.strip_prefix('#').and_then(|rest| rest.trim_end().split(' ').next()) else {
    return false;
  };
  let number = name.trim_start_matches(|one: char| one.is_ascii_lowercase() || one == '_');
  number.len() < name.len() && !number.is_empty() && number.bytes().all(|one| one.is_ascii_digit())
}

/// Whether a line, trimmed, is a break of HTML alone, as `<br>`, `<br/>` or `<br />`.
fn broke(line: &str) -> bool {
  matches!(line.to_ascii_lowercase().as_str(), "<br>" | "<br/>" | "<br />")
}

/// A text up to a place, or whole when the place stands past it or inside a character.
fn upto(text: &str, end: usize) -> &str {
  text.get(..end).unwrap_or(text)
}

/// A text from a place, or nothing when the place stands past it or inside a character.
fn after(text: &str, start: usize) -> &str {
  text.get(start..).unwrap_or_default()
}

/// Whether a line, trimmed, is a fence: `` ``` `` alone or with the name of a language.
fn fence(line: &str) -> bool {
  line
    .strip_prefix("```")
    .is_some_and(|name| name.chars().all(|one| one.is_ascii_alphanumeric() || "_+-.".contains(one)))
}

/// What follows a tag of a tool call that opens a line, trimmed: `<invoke ...>`, `<parameter ...>`, `<function=...>`,
/// `<tool_call>`, `<function_calls>` or the close of one; none when the line opens with no such tag.
fn tag(line: &str) -> Option<&str> {
  let inside = line.strip_prefix("</").or_else(|| line.strip_prefix('<'))?;
  let name = TAGS.into_iter().find(|name| inside.starts_with(name))?;
  let after = inside.get(name.len()..)?;
  if !after.starts_with([' ', '>', '=']) {
    return None;
  }
  Some(after.split_once('>')?.1.trim())
}

/// A whole text less the marks that [`Bare`] drops, with the name that it gives a binding of no name, and what the
/// chain is told of it; none when it changes nothing.
pub(super) fn bare(text: &str) -> Option<(String, String)> {
  let (mut bare, mut kept) = (Bare::default(), String::new());
  for line in text.split('\n') {
    if let Some(line) = bare.line(line, &kept) {
      kept.push_str(&line);
      kept.push('\n');
    }
  }
  bare.note().map(|note| (kept.trim_end().to_owned(), note))
}

/// The line, counted from 1, on which the last statement at the top of a word starts, if the word is python and holds
/// one.
pub(super) fn last(word: &str) -> Option<usize> {
  let parsed = parse_module(word).ok()?;
  let start = parsed.syntax().body.last()?.start().to_usize();
  Some(upto(word, start).matches('\n').count() + 1)
}

/// Each quote of a word, as the engine reads one: where it starts and, when it ends, where its close mark ends. A
/// quote opens at `<s:name>` at the start of a line and ends at the first `</s:name>` after it that ends a line, so a
/// close mark inside a line of its text ends nothing. The list ends with the first quote that does not end.
fn quotes(word: &str) -> Vec<(usize, &str, Option<usize>)> {
  let (mut from, mut found) = (0, Vec::new());
  while let Some(start) = after(word, from).find(QUOTE).map(|at| from + at) {
    from = start + QUOTE.len();
    let Some((name, _)) = after(word, from).split_once('>') else { continue };
    let named = !name.is_empty() && name.chars().all(|one| one.is_alphanumeric() || one == '_');
    if !named || !(start == 0 || upto(word, start).ends_with('\n')) {
      continue;
    }
    let text = from + name.len() + 1;
    let close = format!("{UNQUOTE}{name}>");
    let ends = after(word, text).match_indices(&close).find(|(at, _)| {
      matches!(after(word, text + at + close.len()).chars().next(), None | Some('\n'))
    });
    let Some((at, _)) = ends else {
      found.push((start, name, None));
      break;
    };
    from = text + at + close.len();
    found.push((start, name, Some(from)));
  }
  found
}

/// The line, counted from 1, of the close mark of the quote of a word that holds this line from its
/// open mark to before its close mark, or the line itself when no quote that ends holds it.
fn closing(word: &str, line: usize) -> usize {
  let at = |place: usize| upto(word, place).matches('\n').count() + 1;
  quotes(word)
    .into_iter()
    .find_map(|(start, _, end)| end.filter(|end| (at(start)..at(*end)).contains(&line)).map(at))
    .unwrap_or(line)
}

/// Whether a quote stands open in a word, since the text of a quote is no python until its end is written.
pub(super) fn open(word: &str) -> bool {
  quotes(word).last().is_some_and(|(_, _, end)| end.is_none())
}

/// A word with each quote that ends as a binding of its name, on as many lines, so the word parses as python.
fn unquoted(word: &str) -> String {
  let (mut made, mut at) = (String::new(), 0);
  for (start, name, end) in quotes(word) {
    let Some(end) = end else { break };
    made.push_str(word.get(at..start).unwrap_or_default());
    made.push_str(name);
    made.push_str(" = 0");
    made.push_str(&"\n".repeat(word.get(start..end).unwrap_or_default().matches('\n').count()));
    at = end;
  }
  made.push_str(after(word, at));
  made
}

/// What the parser of monty says of a word as python, each quote that ends bound as a name:
/// complete, incomplete as a string or a bracket that stands open (implicit) or a block with no
/// body yet, or invalid.
pub(super) fn complete(word: &str) -> ReplContinuationMode {
  detect_repl_continuation_mode(&unquoted(word))
}

/// The line, counted from 1, of the first fault of a word that more text cannot mend, if it has one: a fault at the
/// end of the word may be a statement that is not whole yet, and so may a string that has no end yet.
pub(super) fn broken(word: &str) -> Option<usize> {
  let no = parse_module(word).err()?;
  let (start, end) = (usize::from(no.location.start()), usize::from(no.location.end()));
  let last = word.trim_end().len();
  let lexical = matches!(no.error, ParseErrorType::Lexical(_));
  (start < last && !(lexical && end >= last)).then(|| upto(word, start).matches('\n').count() + 1)
}

/// The line, counted from 1, of the first fault of a word that is whole, if it is not python.
pub(super) fn fault(word: &str) -> Option<usize> {
  let no = parse_module(word).err()?;
  Some(upto(word, usize::from(no.location.start())).matches('\n').count() + 1)
}
