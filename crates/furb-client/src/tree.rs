//! tree: JSON as values in the memory of one step. A text with no escape stays where it came in, and what is not there reads as nothing.
use crate::List;
use bumpalo::Bump;
use serde::de::{DeserializeSeed, Deserializer, Error, IgnoredAny, MapAccess, SeqAccess, Visitor};
use serde_json::Deserializer as Json;
use std::fmt;

/// How many levels of lists and tables are read. The parser refuses the whole text from 128 on.
const LEVELS: usize = 120;
pub(crate) const DEEP: &str = "nested too deep to show";

#[derive(Clone, Copy, Debug, Default)]
pub(crate) enum Tree<'a> {
  #[default]
  Nothing,
  Yes(bool),
  Number(f64),
  Text(&'a str),
  List(&'a [Self]),
  Table(&'a [(&'a str, Self)]),
  /// A value below the last level. It reads as a text, as a list of itself and as each part of itself, so it shows as [`DEEP`].
  Deep,
}

type Got<'a, E> = Result<Tree<'a>, E>;

impl<'a> Tree<'a> {
  pub(crate) fn of(json: &'a str, arena: &'a Bump) -> serde_json::Result<Self> {
    let mut from = Json::from_str(json);
    let tree = Within(arena, LEVELS).deserialize(&mut from)?;
    from.end().map(|()| tree)
  }

  pub(crate) fn at(self, at: usize) -> Self {
    if let Self::Deep = self { self } else { self.list().get(at).copied().unwrap_or_default() }
  }

  pub(crate) fn get(self, name: &str) -> Self {
    self.table().iter().find(|(key, _)| *key == name).map_or_default(|(_, value)| *value)
  }

  pub(crate) fn list(self) -> &'a [Self] {
    if let Self::List(list) = self { list } else if let Self::Deep = self { &[Self::Deep] } else { &[] }
  }

  pub(crate) fn table(self) -> &'a [(&'a str, Self)] {
    if let Self::Table(table) = self { table } else { &[] }
  }

  pub(crate) fn text(self) -> &'a str {
    if let Self::Text(text) = self { text } else if let Self::Deep = self { DEEP } else { "" }
  }

  pub(crate) fn yes(self) -> bool {
    matches!(self, Self::Yes(true))
  }

  pub(crate) fn number(self) -> f64 {
    if let Self::Number(number) = self { number } else { 0.0 }
  }

  #[expect(clippy::cast_possible_truncation, clippy::cast_sign_loss, reason = "a size is small, and one below zero is none")]
  pub(crate) fn size(self) -> usize {
    self.number() as usize
  }
}

/// The memory for what is read, and how many levels may still come.
#[derive(Clone, Copy)]
struct Within<'a>(&'a Bump, usize);

impl<'a> DeserializeSeed<'a> for Within<'a> {
  type Value = Tree<'a>;

  fn deserialize<D: Deserializer<'a>>(self, from: D) -> Got<'a, D::Error> {
    // The parser passes over what it need not give with no call into itself, however deep that is.
    if self.1 == 0 { from.deserialize_ignored_any(IgnoredAny).map(|_| Tree::Deep) } else { from.deserialize_any(self) }
  }
}

#[expect(clippy::cast_precision_loss, reason = "a number of a widget is far below 2^53")]
impl<'a> Visitor<'a> for Within<'a> {
  type Value = Tree<'a>;

  fn expecting(&self, to: &mut fmt::Formatter) -> fmt::Result { to.write_str("JSON") }
  fn visit_unit<E: Error>(self) -> Got<'a, E> { Ok(Tree::Nothing) }
  fn visit_bool<E: Error>(self, yes: bool) -> Got<'a, E> { Ok(Tree::Yes(yes)) }
  fn visit_f64<E: Error>(self, number: f64) -> Got<'a, E> { Ok(Tree::Number(number)) }
  fn visit_u64<E: Error>(self, number: u64) -> Got<'a, E> { Ok(Tree::Number(number as f64)) }
  fn visit_i64<E: Error>(self, number: i64) -> Got<'a, E> { Ok(Tree::Number(number as f64)) }
  fn visit_borrowed_str<E: Error>(self, text: &'a str) -> Got<'a, E> { Ok(Tree::Text(text)) }
  fn visit_str<E: Error>(self, text: &str) -> Got<'a, E> { Ok(Tree::Text(self.0.alloc_str(text))) }

  fn visit_seq<A: SeqAccess<'a>>(self, mut from: A) -> Got<'a, A::Error> {
    let mut list = List::new_in(self.0);
    while let Some(one) = from.next_element_seed(Self(self.0, self.1 - 1))? {
      list.push(one);
    }
    Ok(Tree::List(list.into_bump_slice()))
  }

  fn visit_map<A: MapAccess<'a>>(self, mut from: A) -> Got<'a, A::Error> {
    let mut table = List::new_in(self.0);
    while let Some(key) = from.next_key_seed(self)? {
      table.push((key.text(), from.next_value_seed(Self(self.0, self.1 - 1))?));
    }
    Ok(Tree::Table(table.into_bump_slice()))
  }
}
