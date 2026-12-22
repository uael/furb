//! The stream-json that the claude command line writes to its stdout, one event on each line, as
//! the types that serde reads. A field that the protocol gives is required here, so an event that
//! lacks it fails the turn. A kind of event, of block or of delta that this does not read is
//! `Other`, and it is ignored. The reply of a turn is made of these events as they come.
use std::collections::{BTreeMap, HashMap};

use rig_core::{
  completion::{CompletionResponse, FinishReason, Usage},
  message::{AssistantContent, Reasoning},
  streaming::RawStreamingChoice,
};
use serde::Deserialize;
use serde_json::{Value, json};

use super::{CLAUDE, Deltas, conversation::Unpaid};
use crate::world::provider::answer::Bill;

/// One line of the stdout.
#[derive(Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub(super) enum Event {
  /// An event of the message that streams.
  #[serde(rename = "stream_event")]
  Stream { event: Streamed },
  /// A message whole, once the command line has it.
  Assistant { message: Said },
  /// The end of the turn.
  Result(Finished),
  /// What the command line says of its session. At the start of each turn it says where its key of
  /// the API comes from, `none` for a login or a token of a subscription, and whether Anthropic
  /// serves it, which a cloud or a gateway that bills its own turns denies.
  System {
    #[serde(rename = "apiKeySource")]
    key: Option<String>,
    served_by_anthropic: Option<bool>,
  },
  /// The answer of a control request, which the probe of the models sends.
  ControlResponse { response: Control },
  /// The limits of the account of the turn.
  #[serde(rename = "rate_limit_event")]
  Limits { rate_limit_info: Told },
  #[serde(other)]
  Other,
}

impl Event {
  /// The event that a JSON value is. A value with no type is none of the events, and reads as
  /// `Other`.
  pub(super) fn read(value: Value) -> Result<Self, serde_json::Error> {
    if value.get("type").is_none() {
      return Ok(Self::Other);
    }
    serde_json::from_value(value)
  }
}

/// The answer of a control request, by the id of the request: what it gave, or that it failed.
#[derive(Deserialize)]
#[serde(tag = "subtype", rename_all = "snake_case")]
pub(super) enum Control {
  Success {
    request_id: String,
    #[serde(default)]
    response: Value,
  },
  Error {
    request_id: String,
  },
  #[serde(other)]
  Other,
}

/// What claude tells of the limits of the account of a turn, at the start of each request and
/// whenever they change. Each field may be missing, since a limit that claude cannot read must
/// not fail the turn.
#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Told {
  pub(super) status: Status,
  /// The second of Unix time when the limit that refused the turn resets.
  pub(super) resets_at: Option<u64>,
  /// Whether claude charges the turn to usage credits beyond the plan.
  pub(super) is_using_overage: bool,
  /// Each window of the plan by its name, as `five_hour` or `seven_day`.
  pub(super) unified_windows: BTreeMap<String, Unified>,
}

/// One window of the plan of an account, as claude tells it.
#[derive(Default, Deserialize)]
#[serde(default, rename_all = "camelCase")]
pub(super) struct Unified {
  /// The share used: 1 is the whole window, and claude can go past it.
  pub(super) utilization: f64,
  /// The second of Unix time when the window resets.
  pub(super) resets_at: Option<u64>,
  pub(super) status: Status,
}

/// Whether a limit lets a turn run.
#[derive(Clone, Copy, Default, Deserialize, PartialEq, Eq)]
#[serde(rename_all = "snake_case")]
pub(super) enum Status {
  Allowed,
  AllowedWarning,
  Rejected,
  #[default]
  #[serde(other)]
  Other,
}

/// An event of the message that streams.
#[derive(Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub(super) enum Streamed {
  /// The start of a message, with the model that writes it and what its request read, which is all
  /// that a turn cut before its end says of what it read.
  MessageStart {
    #[serde(default)]
    message: Begun,
  },
  ContentBlockStart {
    index: u64,
    content_block: Start,
  },
  ContentBlockDelta {
    index: u64,
    delta: Delta,
  },
  ContentBlockStop {
    index: u64,
  },
  /// The end of a message, with what its request spent in all. The usage of the assistant events
  /// before it is the usage of the start of the message.
  MessageDelta {
    #[serde(default)]
    delta: Ended,
    usage: Spent,
  },
  #[serde(other)]
  Other,
}

/// Why a message ended, as its stream says it.
#[derive(Default, Deserialize)]
#[serde(default)]
pub(super) struct Ended {
  stop_reason: Option<Stop>,
  stop_details: Option<Check>,
}

/// The safety check that stopped a message, with the category of its policy when the API names one.
#[derive(Clone, Default, Deserialize)]
pub(super) struct Check {
  category: Option<String>,
}

/// The message that a stream starts, as far as it says the model that writes it and what its
/// request read.
#[derive(Default, Deserialize)]
#[serde(default)]
pub(super) struct Begun {
  model: Option<String>,
  usage: Option<Spent>,
}

/// The block that a stream opens.
#[derive(Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub(super) enum Start {
  Text {
    text: String,
  },
  Thinking {
    thinking: String,
  },
  RedactedThinking {
    data: String,
  },
  #[serde(other)]
  Other,
}

/// What a block gained.
#[derive(Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub(super) enum Delta {
  #[serde(rename = "text_delta")]
  Text { text: String },
  #[serde(rename = "thinking_delta")]
  Thinking { thinking: String },
  #[serde(rename = "signature_delta")]
  Signature { signature: String },
  #[serde(other)]
  Other,
}

/// The model that the command line names on a message of its own, which no model wrote, as the note
/// that it took an image out of the conversation, since the API refused it, and asks again.
const SYNTHETIC: &str = "<synthetic>";

/// A message whole: the model that wrote it, its blocks, and what its request spent when the
/// command line says it.
#[derive(Deserialize)]
pub(super) struct Said {
  model: Option<String>,
  pub(super) content: Vec<Whole>,
  pub(super) usage: Option<Spent>,
}

/// A block whole.
#[derive(Deserialize)]
#[serde(tag = "type", rename_all = "snake_case")]
pub(super) enum Whole {
  Text {
    text: String,
  },
  Thinking {
    thinking: String,
    signature: Option<String>,
  },
  RedactedThinking {
    data: String,
  },
  #[serde(other)]
  Other,
}

/// What a request read and wrote. A count that the command line leaves out is none, since it says
/// `{}` of a turn that spent nothing.
#[derive(Clone, Default, Deserialize, PartialEq)]
#[serde(default)]
pub(super) struct Spent {
  #[serde(rename = "input_tokens")]
  pub(super) input: u64,
  #[serde(rename = "output_tokens")]
  pub(super) output: u64,
  #[serde(rename = "cache_read_input_tokens")]
  pub(super) cache_read: u64,
  #[serde(rename = "cache_creation_input_tokens")]
  pub(super) cache_creation: u64,
}

impl Spent {
  /// The counts of a later usage of the same message, which only grow.
  fn grow(&mut self, later: &Self) {
    self.input = self.input.max(later.input);
    self.output = self.output.max(later.output);
    self.cache_read = self.cache_read.max(later.cache_read);
    self.cache_creation = self.cache_creation.max(later.cache_creation);
  }
}

/// The end of a turn. Only a turn that fails has an error, a subtype and a status, so the fields
/// of an error are optional.
#[derive(Deserialize)]
pub(super) struct Finished {
  pub(super) session_id: Option<String>,
  #[serde(default)]
  pub(super) is_error: bool,
  pub(super) result: Option<String>,
  pub(super) subtype: Option<String>,
  pub(super) api_error_status: Option<Value>,
  pub(super) errors: Option<Vec<Value>>,
  pub(super) usage: Option<Spent>,
  pub(super) total_cost_usd: Option<f64>,
  pub(super) stop_reason: Option<Stop>,
}

/// Why a turn stopped, when it stopped on a limit or on a refusal.
#[derive(Deserialize)]
#[serde(rename_all = "snake_case")]
pub(super) enum Stop {
  MaxTokens,
  Refusal,
  #[serde(other)]
  Other,
}

/// One block of a reply as the command line streams it: a text, a thought and its signature, or a
/// thought that the API redacted, as its opaque data, which the next turn gives back whole.
enum Block {
  Text(String),
  Thinking(String, Option<String>),
  Redacted(String),
}

impl Block {
  fn content(&self) -> AssistantContent {
    match self {
      Self::Text(text) => AssistantContent::text(text.clone()),
      Self::Thinking(text, signature) => {
        AssistantContent::Reasoning(Reasoning::new_with_signature(text, signature.clone()))
      }
      Self::Redacted(data) => AssistantContent::Reasoning(Reasoning::redacted(data.clone())),
    }
  }
}

/// The reply of a turn as it is written: its blocks, and where the stream puts each.
#[derive(Default)]
pub(super) struct Reply<'a> {
  blocks: Vec<Block>,
  /// The place in the reply of each block the current message streams, by its index in the stream.
  /// A block of a kind this does not read has none, and nothing streamed means the command line
  /// says each message whole.
  streamed: Option<HashMap<u64, usize>>,
  /// How many blocks of the current message the command line has settled, which is the index of the
  /// next one.
  settled: u64,
  /// The safety check that stopped the current message. A message that follows it, as when the
  /// command line asks another model, starts with none.
  refused: Option<Check>,
  /// The usage of the last message the command line settled, which is the one request of the turn
  /// whose answer the reply holds.
  pub(super) spent: Option<Spent>,
  /// Whether the stream counted the output of the current message, which it does at its end alone.
  counted: bool,
  /// The model that writes the current message, when its start names it.
  pub(super) model: Option<String>,
  /// The usage that the stream told last, as [`Reply::billed`] says.
  billed: Option<Spent>,
  deltas: Option<&'a Deltas>,
}

impl<'a> Reply<'a> {
  /// A reply with no block yet, whose parts go where the turn streams.
  pub(super) fn new(deltas: Option<&'a Deltas>) -> Self {
    Reply { deltas, ..Reply::default() }
  }

  /// One part of the stream, told to whoever streams the turn.
  fn told(&self, part: RawStreamingChoice) {
    if let Some(deltas) = self.deltas {
      drop(deltas.send(Ok(part)));
    }
  }

  /// A block that begins, which a stream opens.
  fn opened(&mut self, block: Block) {
    let id = self.blocks.len().to_string();
    self.told(match block {
      Block::Text(_) => RawStreamingChoice::TextStart { id: id.into(), additional_params: None },
      Block::Thinking(..) | Block::Redacted(_) => {
        RawStreamingChoice::ReasoningStart { id: id.into(), provider_id: None }
      }
    });
    self.blocks.push(block);
  }

  /// What the block at a place gained, which a stream tells as it comes.
  fn grew(&mut self, at: usize, text: &str) {
    let id = at.to_string();
    match self.blocks.get_mut(at) {
      Some(Block::Text(held)) => {
        held.push_str(text);
        // The reader may end the reply at this text, so the bill that counts it comes first.
        self.billed();
        self.told(RawStreamingChoice::Message(text.to_owned()));
      }
      Some(Block::Thinking(held, _)) => {
        held.push_str(text);
        let reasoning = text.to_owned();
        self.told(RawStreamingChoice::ReasoningDelta {
          id: id.into(),
          provider_id: None,
          reasoning,
        });
      }
      Some(Block::Redacted(_)) | None => {}
    }
  }

  /// The block at a place is whole, which a stream closes.
  fn closed(&self, at: usize) {
    let id = at.to_string().into();
    match self.blocks.get(at) {
      Some(Block::Text(_)) => self.told(RawStreamingChoice::TextEnd { id }),
      Some(block @ (Block::Thinking(..) | Block::Redacted(_))) => {
        let AssistantContent::Reasoning(reasoning) = block.content() else { return };
        let reasoning = Some(reasoning);
        self.told(RawStreamingChoice::ReasoningEnd {
          id,
          reasoning,
          signature: None,
          wire_sent: true,
        });
      }
      None => {}
    }
  }

  /// About how many tokens the current message wrote so far: 3 for 7 bytes of text, and one for 6
  /// bytes of the signature of a thought or of the data of a redacted one, since the API may stream
  /// a thought with no text.
  fn written(&self) -> u64 {
    let worth = |text: &str| text.len() * 3 / 7;
    let places = self.streamed.iter().flat_map(HashMap::values);
    let tokens = places.filter_map(|at| self.blocks.get(*at)).map(|block| match block {
      Block::Text(text) => worth(text),
      Block::Thinking(text, signature) => {
        worth(text).max(signature.as_ref().map_or(0, String::len) / 6)
      }
      Block::Redacted(data) => data.len() / 6,
    });
    u64::try_from(tokens.sum::<usize>()).unwrap_or(u64::MAX)
  }

  /// What the request of the reply read and wrote so far, told to whoever streams the turn each
  /// time it grows, as a [`Bill`] in the form of the usage of a turn, so the reader pays that
  /// request whatever the turn comes to. The start of a message counts almost none of its output,
  /// so until its end counts it, the bill says about how much the message wrote. A turn that no one
  /// streams gives it back, unpaid.
  pub(super) fn billed(&mut self) -> Option<Unpaid> {
    let mut spent = self.spent.clone()?;
    if !self.counted {
      spent.output = spent.output.max(self.written());
    }
    let unpaid = Unpaid { model: self.model.clone(), spent };
    if self.deltas.is_none() {
      return Some(unpaid);
    }
    if self.billed.as_ref() != Some(&unpaid.spent) {
      let Spent { input, output, cache_read: read, cache_creation: wrote } = unpaid.spent;
      let input = input + read + wrote;
      let dollars = unpaid.cost();
      let bill = Bill { input, output, read, wrote, dollars, ..Bill::default() };
      self.told(RawStreamingChoice::Unknown(bill.part()));
      self.billed = Some(unpaid.spent);
    }
    None
  }

  /// One event of a message as it streams.
  pub(super) fn streamed(&mut self, update: &Streamed) {
    if matches!(update, Streamed::MessageStart { .. }) {
      self.streamed = Some(HashMap::new());
      self.settled = 0;
      self.spent = None;
      self.counted = false;
    }
    let places = self.streamed.get_or_insert_default();
    match update {
      Streamed::ContentBlockStart { index, content_block } => {
        let block = match content_block {
          Start::Text { text } => Block::Text(text.clone()),
          Start::Thinking { thinking } => Block::Thinking(thinking.clone(), None),
          Start::RedactedThinking { data } => Block::Redacted(data.clone()),
          Start::Other => return,
        };
        places.insert(*index, self.blocks.len());
        self.opened(block);
      }
      Streamed::ContentBlockDelta { index, delta } => {
        let Some(at) = places.get(index).copied() else { return };
        match (delta, self.blocks.get(at)) {
          (Delta::Text { text }, Some(Block::Text(_))) => self.grew(at, text),
          (Delta::Thinking { thinking }, Some(Block::Thinking(..))) => {
            self.grew(at, thinking);
          }
          (Delta::Signature { signature }, _) => {
            if let Some(Block::Thinking(_, held)) = self.blocks.get_mut(at) {
              held.get_or_insert_default().push_str(signature);
            }
          }
          _ => {}
        }
      }
      Streamed::ContentBlockStop { index } => {
        if let Some(at) = places.get(index).copied() {
          self.closed(at);
        }
      }
      Streamed::MessageDelta { delta, usage } => {
        if matches!(delta.stop_reason, Some(Stop::Refusal)) {
          self.refused = Some(delta.stop_details.clone().unwrap_or_default());
        }
        self.spent.get_or_insert_default().grow(usage);
        self.counted = true;
      }
      Streamed::MessageStart { message } => {
        self.refused = None;
        self.model.clone_from(&message.model);
        if let Some(usage) = &message.usage {
          self.spent = Some(usage.clone());
        }
      }
      Streamed::Other => {}
    }
  }

  /// A message that the command line says whole: its blocks, and its usage, which grows what the
  /// reply holds, since the command line settles a message with the usage of its start, and may do
  /// so after the delta that says the whole usage. A message of the command line itself is no part
  /// of the reply: its text would stand before the word of the model, which then is no python.
  pub(super) fn said(&mut self, message: &Said) {
    if message.model.as_deref() == Some(SYNTHETIC) {
      return;
    }
    if let Some(usage) = &message.usage {
      self.spent.get_or_insert_default().grow(usage);
    }
    self.settled(&message.content);
  }

  /// The blocks of a message that the command line says whole. It says each block again, once it is
  /// whole, in the order it streamed them: the whole block stands over the one streamed at its
  /// place, and never twice. A message that did not stream is told as it comes.
  pub(super) fn settled(&mut self, content: &[Whole]) {
    for one in content {
      let block = match one {
        Whole::Text { text } => Some(Block::Text(text.clone())),
        Whole::Thinking { thinking, signature } => {
          Some(Block::Thinking(thinking.clone(), signature.clone()))
        }
        Whole::RedactedThinking { data } => Some(Block::Redacted(data.clone())),
        Whole::Other => None,
      };
      if let Some(streamed) = &self.streamed {
        let at = streamed.get(&self.settled).copied();
        self.settled += 1;
        if let (Some(at), Some(block)) = (at.and_then(|at| self.blocks.get_mut(at)), block) {
          *at = block;
        }
      } else {
        let Some(block) = block else { continue };
        let whole = match &block {
          Block::Text(text) | Block::Thinking(text, _) => text.clone(),
          Block::Redacted(_) => String::new(),
        };
        let at = self.blocks.len();
        self.opened(match block {
          Block::Text(_) => Block::Text(String::new()),
          Block::Thinking(_, signature) => Block::Thinking(String::new(), signature),
          redacted @ Block::Redacted(_) => redacted,
        });
        self.grew(at, &whole);
        self.closed(at);
      }
    }
  }

  /// The response the result of a turn ends the reply with: its blocks, or the text of the result
  /// when the reply holds none, what its last request read and wrote, and its part of the cost the
  /// process says of all its turns. The usage of the result is the sum of every request of the
  /// turn, and the command line makes many when the model calls a tool, which it refuses, or stops
  /// at its limit of output, so only the last request says what the answer read of the window. A
  /// result that no message with a usage came before gives its own usage.
  #[expect(
    clippy::too_many_arguments,
    reason = "the response takes the result, the name of the model and the id of the session that the conversation holds, and the cost paid so far that the process holds"
  )]
  pub(super) fn response(
    mut self,
    result: &Finished,
    name: &str,
    id: &str,
    paid: &mut f64,
  ) -> CompletionResponse {
    if self.blocks.is_empty()
      && let Some(text) = result.result.as_deref().filter(|one| !one.is_empty())
    {
      self.blocks.push(Block::Text(text.to_owned()));
    }
    let spent = self.spent.take().or_else(|| result.usage.clone()).unwrap_or_default();
    let mut usage = Usage::new();
    usage.input_tokens = spent.input;
    usage.output_tokens = spent.output;
    usage.cached_input_tokens = spent.cache_read;
    usage.cache_creation_input_tokens = spent.cache_creation;
    // The counts come from the command line, so their sum saturates.
    usage.total_tokens =
      [usage.output_tokens, usage.cached_input_tokens, usage.cache_creation_input_tokens]
        .into_iter()
        .fold(usage.input_tokens, u64::saturating_add);
    let total = result.total_cost_usd.unwrap_or(*paid);
    let cost = (total - *paid).max(0.0);
    *paid = total;
    let finish = match result.stop_reason {
      Some(Stop::MaxTokens) => FinishReason::Length,
      Some(Stop::Refusal) => FinishReason::ContentFilter,
      Some(Stop::Other) | None if self.refused.is_some() => FinishReason::ContentFilter,
      Some(Stop::Other) | None => FinishReason::Stop,
    };
    let raw = match self.refused.and_then(|one| one.category) {
      Some(category) => json!({"cost": cost, "category": category}),
      None => json!({"cost": cost}),
    };
    let choice = self.blocks.iter().map(Block::content).collect();
    CompletionResponse::new(choice, usage, CLAUDE)
      .with_finish_reason(finish)
      .with_model(name)
      .with_response_id(id)
      .with_raw(raw)
  }
}

/// What an error result tells when its text is empty: its subtype, its status and its errors, so
/// that a login error shows apart from a limit.
pub(super) fn unexplained(event: &Finished) -> String {
  let mut facts = Vec::new();
  if let Some(subtype) = event.subtype.as_deref().filter(|one| !one.is_empty()) {
    facts.push(format!("subtype {subtype}"));
  }
  if let Some(status) = &event.api_error_status {
    facts.push(format!("api_error_status {status}"));
  }
  let errors = event
    .errors
    .iter()
    .flatten()
    .map(|one| one.as_str().map_or_else(|| one.to_string(), str::to_owned))
    .collect::<Vec<_>>()
    .join("; ");
  let head = if facts.is_empty() { String::new() } else { format!(" ({})", facts.join(", ")) };
  let tail = if errors.is_empty() { String::new() } else { format!(": {errors}") };
  format!("Claude reported an error{head}{tail}.")
}
