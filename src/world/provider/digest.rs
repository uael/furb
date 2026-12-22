//! The digest of each request of a model, which the provider says beside the reply as a fact that
//! no model reads, and the check of each digest of a record in a life that an audit opens.
//!
//! The next request of a chain starts with the bytes of the one before it, which a cache of the
//! provider of the model holds. A build that renders an earlier turn otherwise loses that cache,
//! and no word and no answer of the record tells it, so an audit renders each request again.

use std::{
  borrow::Cow,
  collections::{HashMap, HashSet},
  iter,
  sync::{Arc, Mutex, MutexGuard, PoisonError},
};

use base16ct::lower;
use rig_core::{
  completion::CompletionError,
  message::{AssistantContent, Message, UserContent},
};
use serde::Serialize;
use sha2::{Digest, Sha256};

/// The kind of the fact that holds the digest of a request: about its reply, with the digest and
/// whether its model reads its earlier turns with no thought.
pub(super) const DIGEST: &str = "digest";

/// The byte that ends each part in a hash, which no text holds.
const END: [u8; 1] = [0xff];

/// The hash of the system prompt or of one message.
type Hash = [u8; 32];

/// The digest of a request, as hex: the sha256 of the hash of its system prompt and of the hash of
/// each of its messages.
pub(super) fn digested(system: &str, messages: &[Message]) -> String {
  hex(&hashes(system, messages))
}

fn hex(hashes: &[Hash]) -> String {
  lower::encode_string(&Sha256::digest(hashes.concat()))
}

fn hashes(system: &str, messages: &[Message]) -> Vec<Hash> {
  let said = messages.iter().map(|one| {
    let (role, blocks) = phrased(one);
    hashed(iter::once(role).chain(blocks.iter().map(|block| &**block)))
  });
  iter::once(hashed([system])).chain(said).collect()
}

fn hashed<'a>(parts: impl IntoIterator<Item = &'a str>) -> Hash {
  let mut hash = Sha256::new();
  for part in parts {
    hash.update(part);
    hash.update(END);
  }
  hash.finalize().into()
}

/// The role of a message and its blocks: each text as it is, and any other block as the JSON that
/// the record keeps it in. An image counts by the text that names it by the digest of its bytes,
/// and the text around it is one block, so a request renders the same where its file is gone.
fn phrased(message: &Message) -> (&'static str, Vec<Cow<'_, str>>) {
  match message {
    Message::System { content } => ("system", vec![Cow::Borrowed(content.as_str())]),
    Message::User { content } => {
      let mut blocks: Vec<Cow<'_, str>> = Vec::new();
      let mut image = false;
      for one in content {
        match one {
          UserContent::Image(_) => image = true,
          UserContent::Text(text) => {
            match blocks.last_mut().filter(|_| image) {
              Some(last) => last.to_mut().push_str(&text.text),
              None => blocks.push(Cow::Borrowed(text.text.as_str())),
            }
            image = false;
          }
          other => blocks.push(written(other)),
        }
      }
      ("user", blocks)
    }
    Message::Assistant { content, .. } => {
      let blocks = content.iter().map(|one| match one {
        AssistantContent::Text(text) => Cow::Borrowed(text.text.as_str()),
        other => written(other),
      });
      ("assistant", blocks.collect())
    }
  }
}

/// A block that is no text, as JSON after a byte that no text of a turn starts with.
fn written(block: &impl Serialize) -> Cow<'static, str> {
  Cow::Owned(format!("\0{}", serde_json::to_string(block).unwrap_or_default()))
}

/// The requests that an audit renders again, in one home that the life of each segment of the
/// record shares, so the first request after a crossing is held to the last one before it.
#[derive(Clone, Debug, Default)]
pub struct Requests(Arc<Mutex<Held>>);

/// What the audit of a record found of the requests that the record holds a digest of.
#[derive(Clone, Debug, Default)]
pub struct Checked {
  /// How many requests the audit rendered again.
  pub count: usize,
  /// The first request that renders otherwise than its digest says.
  pub differs: Option<Differs>,
  /// The reply of each request that does not start with the request before it on its chain, so its
  /// model read again what its cache held: a turn that renders otherwise, or another engine of the
  /// record as its system prompt.
  pub lost: Vec<String>,
}

/// A request that renders otherwise than the record says: its reply, its chain, the digest in the
/// record, and the digest of the replay, or why the replay renders none.
#[derive(Clone, Debug)]
pub struct Differs {
  pub reply: String,
  pub chain: String,
  pub record: String,
  pub replay: String,
}

#[derive(Debug, Default)]
struct Held {
  checked: Checked,
  /// The hash of the system prompt of each engine of the record.
  engines: HashSet<Hash>,
  /// The last request of each chain, apart for a model that reads its earlier turns with no
  /// thought, since a request of the one never starts with a request of the other.
  last: HashMap<(String, bool), Last>,
  /// The reply of the last request of each chain. A request that asks the same reply again, as at
  /// the end of a limit, reads each tell since the reply in its last message, and the answer puts
  /// those tells after it, so no later request starts with it.
  asked: HashMap<String, String>,
}

/// A request that the next one of its chain starts with: the hash of its system prompt and of each
/// message, and the text of the last message, which grows while no turn of the model answers it.
#[derive(Debug)]
struct Last {
  hashes: Vec<Hash>,
  text: String,
}

impl Last {
  fn starts(&self, hashes: &[Hash], messages: &[Message]) -> bool {
    let Some((_, before)) = self.hashes.split_last() else { return true };
    let grown = before.len().checked_sub(1).and_then(|at| messages.get(at)).map(text);
    hashes.starts_with(before) && grown.is_some_and(|one| one.starts_with(&self.text))
  }
}

fn text(message: &Message) -> String {
  phrased(message).1.concat()
}

/// A request that the record holds a digest of: its reply, its chain, the digest, and whether its
/// model reads its earlier turns with no thought.
pub(super) struct Recorded {
  pub(super) reply: String,
  pub(super) chain: String,
  pub(super) digest: String,
  pub(super) forgets: bool,
}

impl Requests {
  /// What the audit found so far.
  #[must_use]
  pub fn checked(&self) -> Checked {
    self.held().checked.clone()
  }

  fn held(&self) -> MutexGuard<'_, Held> {
    self.0.lock().unwrap_or_else(PoisonError::into_inner)
  }

  /// Holds the engine that the life of a segment of the record runs, by its system prompt.
  pub(super) fn engine(&self, system: &str) {
    self.held().engines.insert(hashed([system]));
  }

  /// Holds a request that a life renders again, its system prompt and its messages, to the digest
  /// of the record and to the request before it. A build whose image lost the engine that a chain
  /// read first gave the chain the engine that the life ran, so a request that agrees under another
  /// engine of the record is the one that the model read, and only its cache was lost.
  pub(super) fn again(
    &self,
    of: Recorded,
    system: &str,
    messages: Result<Vec<Message>, CompletionError>,
  ) {
    let Recorded { reply, chain, digest: record, forgets } = of;
    let (hashes, messages, replay) = match messages {
      Ok(messages) => {
        let hashes = hashes(system, &messages);
        let replay = hex(&hashes);
        (hashes, messages, replay)
      }
      Err(no) => (Vec::new(), Vec::new(), no.to_string()),
    };
    let mut held = self.held();
    let Held { checked, engines, last, asked } = &mut *held;
    checked.count += 1;
    let under = |engine: &Hash| -> Vec<Hash> {
      iter::once(*engine).chain(hashes.iter().skip(1).copied()).collect()
    };
    let read = if replay == record {
      None
    } else {
      let read = engines.iter().map(under).find(|one| hex(one) == record);
      if read.is_none() && checked.differs.is_none() {
        checked.differs =
          Some(Differs { reply: reply.clone(), chain: chain.clone(), record, replay });
      }
      read
    };
    let hashes = read.unwrap_or(hashes);
    if asked.insert(chain.clone(), reply.clone()).is_some_and(|before| before == reply) {
      return;
    }
    let key = (chain, forgets);
    if last.get(&key).is_some_and(|was| !was.starts(&hashes, &messages)) {
      checked.lost.push(reply);
    }
    let ends = messages.last().map(text).unwrap_or_default();
    last.insert(key, Last { hashes, text: ends });
  }
}

#[cfg(test)]
#[path = "digest.test.rs"]
mod test;
