//! The long values of the acts of a life, each held once in memory, and each long text of them
//! once in its image.
//!
//! Each chain that takes a word from its source runs it again as acts of its own, and an act of a
//! rung, the act of its run and each read of a file hold the same text whole. In the image of a
//! large life 2.3 GB of such texts were 0.17 GB of different ones, and the write and the read of
//! the image cost by its bytes. So the first act that holds a long text writes it in place, and
//! each later one writes a mark that names its place among them. A null stands before the acts of
//! such a list, so a read tells it from the list of a build before, which holds each text in full.

use std::{
  collections::{HashMap, HashSet, hash_map::Entry},
  fmt,
  hash::{Hash, Hasher},
  iter,
  sync::Arc,
};

use serde::{
  Deserialize, Deserializer, Serializer,
  de::{self, MapAccess, SeqAccess, Visitor},
};
use serde_json::Value;

use furb_wire::{Act, Phase, Word};

/// How many bytes make a text long: a shorter one is written each time.
const LONG: usize = 64;

/// What begins a mark, before the place of its text among the long ones, counted from 0. A text
/// that begins so itself takes one more before it, so no text reads as a mark.
const MARK: char = '\0';

/// A long text as a key, equal by its bytes. Its hash reads its length and its end alone, since the
/// hash of each byte of each copy would cost as much as the write that the marks spare.
#[derive(PartialEq, Eq)]
struct Text<'a>(&'a str);

impl Hash for Text<'_> {
  fn hash<H: Hasher>(&self, state: &mut H) {
    (self.0.len(), self.0.as_bytes().last_chunk::<LONG>()).hash(state);
  }
}

/// The long values of the acts of one holder, each once: an act takes the value of an earlier act
/// in the place of its own when both are equal. A holder keeps each act for its whole life, so no
/// value stays here alone.
#[derive(Default)]
pub(super) struct Shares(HashSet<Long>);

/// A long value as a key, equal by its whole with its fields in their order, which a window shows.
struct Long(Arc<Value>);

impl PartialEq for Long {
  fn eq(&self, other: &Self) -> bool {
    Arc::ptr_eq(&self.0, &other.0) || same(&self.0, &other.0)
  }
}

impl Eq for Long {}

impl Hash for Long {
  fn hash<H: Hasher>(&self, state: &mut H) {
    hashed(&self.0, state);
  }
}

impl Shares {
  /// The long values of acts that share none yet, as an image gives them back.
  pub(super) fn of<'a>(acts: impl Iterator<Item = &'a mut Act>) -> Self {
    let mut shares = Self::default();
    acts.for_each(|act| shares.share(act));
    shares
  }

  pub(super) fn share(&mut self, act: &mut Act) {
    for value in act.values_mut().filter(|value| long(value)) {
      let own = Long(Arc::clone(value));
      if let Some(held) = self.0.get(&own) {
        *value = Arc::clone(&held.0);
      } else {
        self.0.insert(own);
      }
    }
  }
}

/// Whether a value holds a long text.
fn long(value: &Value) -> bool {
  match value {
    Value::String(text) => text.len() >= LONG,
    Value::Array(items) => items.iter().any(long),
    Value::Object(fields) => fields.values().any(long),
    Value::Null | Value::Bool(_) | Value::Number(_) => false,
  }
}

/// Whether two values are equal with their fields in one order: `serde_json` finds two objects
/// equal in any order.
fn same(one: &Value, other: &Value) -> bool {
  match (one, other) {
    (Value::Array(left), Value::Array(right)) => {
      left.len() == right.len() && left.iter().zip(right).all(|(item, twin)| same(item, twin))
    }
    (Value::Object(left), Value::Object(right)) => {
      left.len() == right.len()
        && left
          .iter()
          .zip(right)
          .all(|((key, value), (name, field))| key == name && same(value, field))
    }
    _ => one == other,
  }
}

/// Hashes each text of a value in order, as [`Text`] does.
fn hashed(value: &Value, state: &mut impl Hasher) {
  match value {
    Value::String(text) => Text(text).hash(state),
    Value::Array(items) => items.iter().for_each(|item| hashed(item, state)),
    Value::Object(fields) => fields.values().for_each(|field| hashed(field, state)),
    Value::Null | Value::Bool(_) | Value::Number(_) => {}
  }
}

/// The acts of a list, as [`written`] writes them.
pub(super) fn serialize<S: Serializer>(acts: &[Arc<Act>], to: S) -> Result<S::Ok, S::Error> {
  written(acts.iter().map(|act| &**act), to)
}

/// A null, and the acts in order, each long text in the first act that holds it.
fn written<'a, S: Serializer>(
  acts: impl Iterator<Item = &'a Act>,
  to: S,
) -> Result<S::Ok, S::Error> {
  let mut places = HashMap::new();
  let marked = acts.map(|act| {
    Some(mapped(act, &mut |text| {
      if text.starts_with(MARK) {
        return format!("{MARK}{text}");
      }
      if text.len() < LONG {
        return text.to_owned();
      }
      let next = places.len();
      match places.entry(Text(text)) {
        Entry::Occupied(place) => format!("{MARK}{}", place.get()),
        Entry::Vacant(place) => {
          place.insert(next);
          text.to_owned()
        }
      }
    }))
  });
  to.collect_seq(iter::once(None).chain(marked))
}

/// The acts of a list that [`serialize`] wrote, as [`read`] gives them.
pub(super) fn deserialize<'de, D: Deserializer<'de>>(from: D) -> Result<Vec<Arc<Act>>, D::Error> {
  Ok(read(from)?.into_iter().map(Arc::new).collect())
}

/// The acts that [`written`] wrote, each with its texts in full, or the acts of a list with no
/// null before them as they stand. The acts share their long values. A mark that names no text
/// before it is of no image that this build wrote, so the read fails.
fn read<'de, D: Deserializer<'de>>(from: D) -> Result<Vec<Act>, D::Error> {
  let (mut texts, mut torn) = (Vec::<String>::new(), false);
  let mut full = |text: &str| match text.strip_prefix(MARK) {
    None => {
      if text.len() >= LONG {
        texts.push(text.to_owned());
      }
      text.to_owned()
    }
    Some(rest) if rest.starts_with(MARK) => rest.to_owned(),
    Some(place) => {
      let held = place.parse::<usize>().ok().and_then(|at| texts.get(at)).cloned();
      torn |= held.is_none();
      held.unwrap_or_default()
    }
  };
  let held = Vec::<Option<Act>>::deserialize(from)?;
  let marked = held.first().is_some_and(Option::is_none);
  let mut shares = Shares::default();
  let whole = |act: Act| {
    let mut act = if marked { mapped(&act, &mut full) } else { act };
    shares.share(&mut act);
    act
  };
  let acts = held.into_iter().flatten().map(whole).collect();
  if torn {
    Err(de::Error::custom("an act names a text that no act before it holds"))
  } else {
    Ok(acts)
  }
}

/// The acts of a fold by their names, which an image holds as a list, each long text once. An image
/// of before holds them as a map of each name to its act, with each text in full.
pub(super) mod named {
  use super::{
    Act, Arc, Deserializer, HashMap, MapAccess, SeqAccess, Serializer, Visitor, de, fmt,
  };
  use de::value::SeqAccessDeserializer;
  use furb_wire::Name;

  pub(in super::super) fn serialize<S: Serializer>(
    acts: &HashMap<Name, Act>,
    to: S,
  ) -> Result<S::Ok, S::Error> {
    super::written(acts.values(), to)
  }

  pub(in super::super) fn deserialize<'de, D: Deserializer<'de>>(
    from: D,
  ) -> Result<HashMap<Name, Act>, D::Error> {
    from.deserialize_any(Acts)
  }

  /// The acts in either form.
  struct Acts;

  impl<'de> Visitor<'de> for Acts {
    type Value = HashMap<Name, Act>;

    fn expecting(&self, out: &mut fmt::Formatter<'_>) -> fmt::Result {
      out.write_str("the acts of a fold")
    }

    fn visit_seq<A: SeqAccess<'de>>(self, seq: A) -> Result<Self::Value, A::Error> {
      let acts = super::read(SeqAccessDeserializer::new(seq))?;
      Ok(acts.into_iter().map(|act| (Arc::clone(&act.id), act)).collect())
    }

    fn visit_map<A: MapAccess<'de>>(self, mut map: A) -> Result<Self::Value, A::Error> {
      let mut acts = HashMap::new();
      while let Some((name, act)) = map.next_entry()? {
        acts.insert(name, act);
      }
      Ok(acts)
    }
  }
}

/// The act with each text of its words, of its value and of its word as `text` gives it, in that
/// order, which the write and the read share.
fn mapped<'a>(act: &'a Act, text: &mut impl FnMut(&'a str) -> String) -> Act {
  Act {
    words: act.words.iter().map(|word| valued(word, text)).collect::<Vec<_>>().into(),
    phase: match &act.phase {
      Phase::Done(value) => Phase::Done(valued(value, text).into()),
      Phase::Asked => Phase::Asked,
      Phase::Started => Phase::Started,
    },
    word: act.word.as_deref().map(text).map(Word::from),
    kind: act.kind.clone(),
    id: Arc::clone(&act.id),
    by: Arc::clone(&act.by),
    maker: act.maker.clone(),
    on: Arc::clone(&act.on),
    chain: Arc::clone(&act.chain),
    operator: act.operator,
    pause: act.pause.clone(),
    run: act.run.clone(),
    asking: act.asking,
    taken: act.taken.clone(),
    began: act.began,
    ended: act.ended,
    spend: act.spend.clone(),
    closer: act.closer.clone(),
    state: act.state,
  }
}

/// The value with each of its texts as `text` gives it. The names of its fields stay.
fn valued<'a>(value: &'a Value, text: &mut impl FnMut(&'a str) -> String) -> Value {
  match value {
    Value::String(one) => Value::String(text(one)),
    Value::Array(items) => items.iter().map(|item| valued(item, text)).collect(),
    Value::Object(fields) => {
      fields.iter().map(|(name, field)| (name.clone(), valued(field, text))).collect()
    }
    Value::Null | Value::Bool(_) | Value::Number(_) => value.clone(),
  }
}
