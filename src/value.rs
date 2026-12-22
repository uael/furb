//! What crosses between the engine and a host, which is what monty carries, and the engine's own classes as a
//! host holds them.
//!
//! Monty carries a value of the sandbox out as itself: a number, a text, a list, a tuple, a map, an instance of
//! a class with its fields, an exception with what it was made with. That is [`Object`], monty's own, and the
//! crate adds no value model beside it. What it adds is the reading of three classes the engine defines, since a
//! host wants a `Text` as a text and not as an instance named `Text`: [`Text`], [`Exit`], and [`Fault`], which is
//! any exception by its name and what it was made with.
//!
//! The way in is narrower than the way out: monty makes no instance of a class of the sandbox on a host's behalf.
//! So an instance of a class of the engine goes in as its name and its fields, in a map marked `is`, and the
//! engine makes the instance in the sandbox. That is the one rule of the crossing that is not monty's own.
use monty_types::unstable::{self, MontyGraph, MontyNode, NodeId};
pub use monty_types::{MontyObject as Object, ObjectRef};
use serde_json::Value;
use std::{borrow::Cow, error, fmt, fmt::Write as _, mem};

/// The key of the one mark: a map whose `is` names a class of the engine is an instance of it, by its fields.
pub const IS: &str = "is";

/// What the crate reads of a value that monty gives.
pub(crate) trait Given {
  /// Whether the value is `None`.
  fn is_none(&self) -> bool;
  /// The seconds that a float or an int counts.
  fn seconds(&self) -> Option<f64>;
}

impl Given for ObjectRef<'_> {
  fn is_none(&self) -> bool {
    self.type_name() == "NoneType"
  }

  #[expect(
    clippy::cast_precision_loss,
    reason = "a count of seconds past 2^53 is no count to wait for"
  )]
  fn seconds(&self) -> Option<f64> {
    self.as_float().or_else(|| self.as_int().map(|n| n as f64))
  }
}

/// A value of JSON as python writes it: a text as its repr, `True`, `False` and `None`, a list and
/// a dict of such values, and an instance of a class of the engine as the call that makes it with
/// its fields.
pub(crate) fn literal(value: &Value) -> String {
  let all = |items: Vec<String>| items.join(", ");
  match value {
    Value::Object(map) if let Some(Value::String(class)) = map.get(IS) => {
      let fields = map.iter().filter(|(key, _)| *key != IS);
      format!(
        "{class}({})",
        all(fields.map(|(key, one)| format!("{key}={}", literal(one))).collect())
      )
    }
    Value::String(text) => repr(text),
    Value::Bool(true) => "True".to_owned(),
    Value::Bool(false) => "False".to_owned(),
    Value::Null => "None".to_owned(),
    Value::Number(number) => number.to_string(),
    Value::Array(items) => format!("[{}]", all(items.iter().map(literal).collect())),
    Value::Object(map) => {
      let pairs = map.iter().map(|(key, one)| format!("{}: {}", repr(key), literal(one)));
      format!("{{{}}}", all(pairs.collect()))
    }
  }
}

/// A text as python writes a string, as its repr: in single marks, or in double marks for a text
/// that holds a single mark and no double mark, with each character that python does not print as
/// itself escaped, so the string stays on one line and a word that holds it reads as python.
pub fn repr(text: &str) -> String {
  let mark = if text.contains('\'') && !text.contains('"') { '"' } else { '\'' };
  let mut out = String::with_capacity(text.len() + 2);
  out.push(mark);
  for one in text.chars() {
    match one {
      '\\' => out.push_str("\\\\"),
      '\n' => out.push_str("\\n"),
      '\r' => out.push_str("\\r"),
      '\t' => out.push_str("\\t"),
      one if one == mark => {
        out.push('\\');
        out.push(one);
      }
      one if u32::from(one) < 0x100 && one.is_control() => {
        write!(out, "\\x{:02x}", u32::from(one)).ok();
      }
      one if one.is_control() || matches!(one, '\u{2028}' | '\u{2029}' | '\u{feff}') => {
        write!(out, "\\u{:04x}", u32::from(one)).ok();
      }
      one => out.push(one),
    }
  }
  out.push(mark);
  out
}

/// A text of the engine: the content at a path.
#[derive(Debug, Clone, PartialEq, Default)]
pub struct Text {
  pub path: String,
  pub content: String,
}

impl Text {
  pub fn new(path: impl Into<String>, content: impl Into<String>) -> Self {
    Self { path: path.into(), content: content.into() }
  }

  /// The text an object is, when it is an instance of `Text`, or a map that names it, as a text of the engine of
  /// python goes in.
  pub fn of(said: ObjectRef<'_>) -> Option<Self> {
    if said.type_name() != "Text" && field(&said, IS).and_then(|one| one.as_str()) != Some("Text") {
      return None;
    }
    Some(Self {
      path: field(&said, "path")?.as_str()?.to_owned(),
      content: field(&said, "content")?.as_str()?.to_owned(),
    })
  }

  /// The text as it goes in: its name and its fields.
  pub fn object(&self) -> Object {
    marked(
      "Text",
      [
        ("path", Object::string(self.path.clone())),
        ("content", Object::string(self.content.clone())),
      ],
    )
  }
}

/// What a command came to: its code, which is nothing for one ended at its timeout, and its two streams.
#[derive(Debug, Clone, PartialEq)]
pub struct Exit {
  pub code: Option<i64>,
  pub stdout: Text,
  pub stderr: Text,
}

impl Exit {
  /// The exit an object is, when it is an instance of `Exit`.
  pub fn of(said: ObjectRef<'_>) -> Option<Self> {
    if said.type_name() != "Exit" {
      return None;
    }
    Some(Self {
      code: field(&said, "code").and_then(|one| one.as_int()),
      stdout: Text::of(field(&said, "stdout")?)?,
      stderr: Text::of(field(&said, "stderr")?)?,
    })
  }

  /// The exit as it goes in: its name and its fields.
  pub fn object(&self) -> Object {
    marked(
      "Exit",
      [
        ("code", self.code.map_or_else(Object::none, Object::int)),
        ("stdout", self.stdout.object()),
        ("stderr", self.stderr.object()),
      ],
    )
  }
}

/// An exception, by its name and what it was made with, which is how one is read across the boundary and made
/// again on the other side.
#[derive(Debug, Clone)]
pub struct Fault {
  pub name: String,
  pub args: Vec<Object>,
}

impl Fault {
  pub fn new(name: impl Into<String>, args: Vec<Object>) -> Self {
    Self { name: name.into(), args }
  }

  /// A refusal of the engine, with why.
  pub fn refused(why: impl Into<String>) -> Self {
    Self::new("Refused", vec![Object::string(why.into())])
  }

  /// A refusal that says no why.
  pub fn refusal() -> Self {
    Self::new("Refused", vec![])
  }

  /// The end of a generator of a host that is over.
  pub fn stop_iteration() -> Self {
    Self::new("StopIteration", vec![])
  }

  /// A key that no object of the host holds.
  pub fn key_error(key: i64) -> Self {
    Self::new("KeyError", vec![Object::int(key)])
  }

  /// A text that is no value of its kind.
  pub fn value_error(text: impl Into<String>) -> Self {
    Self::new("ValueError", vec![Object::string(text.into())])
  }

  /// A value of the wrong type, with why.
  pub fn type_error(why: impl Into<String>) -> Self {
    Self::new("TypeError", vec![Object::string(why.into())])
  }

  /// A cancel, with the reason that it was given, if any.
  pub fn cancelled(why: Option<Object>) -> Self {
    Self::new("CancelledError", why.into_iter().collect())
  }

  /// The fault an object is: an instance of an exception class of the sandbox, which carries its `args`, or a
  /// builtin exception, which monty carries by its type and its one message.
  pub fn of(said: ObjectRef<'_>) -> Option<Self> {
    if said.type_name() == "Exception" {
      let owned = said.to_owned();
      let (graph, root) = unstable::graph_parts(&owned);
      let MontyNode::Exception { exc_type, arg } = graph.node(root) else {
        return None;
      };
      let name: &str = (*exc_type).into();
      // Monty names some exceptions under their module, `asyncio.exceptions.CancelledError`, and a
      // name is bare on both sides of the boundary.
      let name = name.rsplit('.').next().unwrap_or(name);
      return Some(Self::new(name, arg.iter().map(Object::string).collect()));
    }
    if matches!(said.type_name(), "dict" | "list" | "tuple") {
      return None;
    }
    let args = items(field(&said, "args")?)?.map(|one| one.to_owned()).collect();
    Some(Self::new(said.type_name(), args))
  }

  /// The fault as it goes in: its name and what it was made with.
  pub fn object(&self) -> Object {
    marked(&self.name, [("args", Object::list(self.args.iter().cloned()))])
  }

  /// What it says: its arguments, as text.
  pub fn message(&self) -> String {
    self
      .args
      .iter()
      .map(|one| one.as_ref().as_str().map_or_else(|| one.py_repr(), str::to_owned))
      .collect::<Vec<_>>()
      .join(" ")
  }
}

impl fmt::Display for Fault {
  fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
    write!(f, "{}: {}", self.name, self.message())
  }
}

impl error::Error for Fault {}

/// One field of an instance or a map, by its name.
pub fn field<'a>(said: &ObjectRef<'a>, name: &str) -> Option<ObjectRef<'a>> {
  pairs(*said)?.find(|(key, _)| key.as_str() == Some(name)).map(|(_, one)| one)
}

/// One entry of a list or a tuple, by its place.
pub fn entry<'a>(said: &ObjectRef<'a>, at: usize) -> Option<ObjectRef<'a>> {
  held(*said)?.get(at).map(|id| unstable::child(*said, *id))
}

/// The items of a list, a tuple, a set or a namedtuple, each where it stands in the arena of the
/// value, with no list of them, which `items` of monty allocates at each call.
pub fn items(said: ObjectRef<'_>) -> Option<impl ExactSizeIterator<Item = ObjectRef<'_>> + Clone> {
  Some(held(said)?.iter().map(move |id| unstable::child(said, *id)))
}

/// The places of the items of a list, a tuple, a set or a namedtuple in the arena of the value.
fn held(said: ObjectRef<'_>) -> Option<&[NodeId]> {
  match unstable::node(said) {
    MontyNode::List(ids)
    | MontyNode::Tuple(ids)
    | MontyNode::Set(ids)
    | MontyNode::FrozenSet(ids)
    | MontyNode::NamedTuple { values: ids, .. } => Some(ids),
    _ => None,
  }
}

/// The pairs of a dict, or the fields of an instance, a class or a module, each where it stands in
/// the arena of the value, with no list of them, which `pairs` of monty allocates at each call.
pub fn pairs(
  said: ObjectRef<'_>,
) -> Option<impl ExactSizeIterator<Item = (ObjectRef<'_>, ObjectRef<'_>)> + Clone> {
  let held = match unstable::node(said) {
    MontyNode::Dict(held)
    | MontyNode::ClassInstance { attrs: held, .. }
    | MontyNode::Module { attrs: held, .. } => held,
    MontyNode::ClassType(class) => &class.attrs,
    _ => return None,
  };
  Some(
    held.iter().map(move |(key, one)| (unstable::child(said, *key), unstable::child(said, *one))),
  )
}

/// A value as it goes in: every instance of a class of a sandbox in it, wherever it came from, as its name and
/// its fields, since an instance that left a sandbox names a class by an id that no other sandbox holds, and
/// monty makes no instance on a host's behalf. An object of the host, which monty made for the host, and plain
/// data go in as they are. This is the one rule, applied to everything the crate hands in, so a record a World
/// kept of one life opens the next.
/// A value with no such instance goes in as it stands, with no copy.
pub(crate) fn inward(said: &Object) -> Cow<'_, Object> {
  let (graph, root) = unstable::graph_parts(said);
  let sandboxed = |node: &MontyNode| match node {
    MontyNode::ClassInstance { class_type, .. } => {
      matches!(graph.node(*class_type), MontyNode::ClassType(class) if !class.host_defined)
    }
    _ => false,
  };
  if graph.nodes().iter().any(sandboxed) {
    Cow::Owned(walk(graph, root))
  } else {
    Cow::Borrowed(said)
  }
}

/// The most levels of a value that a host is given. Each door walks a value one level at a time on the stack of its
/// thread, so a deeper value can end the process of the host, and monty itself gives a value at most as deep as its
/// recursion lets it. No fact, transcript, turn or standing of the engine comes near this depth.
pub(crate) const DEEPEST: usize = 64;

/// How many times its own parts a value that a host is given may hold at most. Monty gives a part that a value holds
/// more than once as one part, and a host is given each of its places, so a value of few parts can stand for more
/// parts than a host can walk: thirty lists, each of which holds the one before it twice, stand for a billion. A value
/// that holds each of its parts once holds them once, so it is always under this bound.
pub(crate) const REPEATS: usize = 64;

/// What monty gives in the place of a part deeper than its recursion lets it go, which a part deeper than `DEEPEST`
/// is given as too.
pub(crate) const NESTED: &str = "<deeply nested>";

/// What a part is given as in the place of a part past the bound of `REPEATS`.
pub(crate) const REPEATED: &str = "<repeated too often>";

/// A value as a host is given it: whole when it is at most `DEEPEST` levels deep and stands for at most `REPEATS`
/// times its parts, and else cut, each part at the last level a host is given in the place of `NESTED`, and each
/// part past the bound in the place of `REPEATED`, from the first place in the order of a walk. So every walk of a
/// host over the value is bounded by its depth and by its size in the sandbox.
pub(crate) fn carried(value: Object) -> Object {
  let (graph, root) = unstable::graph_parts(&value);
  let mut measured: Vec<(usize, usize)> = Vec::with_capacity(graph.len());
  // The arena holds each part after the parts it holds, so one pass gives each part its height and its size.
  for node in graph.nodes() {
    let (mut high, mut many) = (0usize, 1usize);
    node.for_each_child(|one| {
      if let Some((held_high, held_many)) = measured.get(one.index()) {
        high = high.max(held_high.saturating_add(1));
        many = many.saturating_add(*held_many);
      }
    });
    measured.push((high, many));
  }
  let limit = graph.len().saturating_mul(REPEATS);
  if measured.get(root.index()).is_some_and(|(high, many)| *high < DEEPEST && *many <= limit) {
    return value;
  }
  let mut cut = Cut { graph, into: MontyGraph::new(), left: limit };
  let root = cut.part(root, 0, false);
  unstable::object_from_graph(cut.into, root).unwrap_or_else(|_| Object::repr(NESTED))
}

/// A value with each secret of its texts in the place of its mark, by pairs of a secret and its
/// mark, the longest secret first. A value that holds no secret stays as it stands, with no copy.
pub(crate) fn masked<'a>(said: &'a Object, secrets: &[(String, String)]) -> Cow<'a, Object> {
  let (graph, root) = unstable::graph_parts(said);
  let hides = |text: &str| secrets.iter().any(|(one, _)| text.contains(one.as_str()));
  if !graph.nodes().iter().any(|node| matches!(node, MontyNode::String(text) if hides(text))) {
    return Cow::Borrowed(said);
  }
  let mut into = MontyGraph::new();
  // The arena holds each part after the parts it holds, so each part pushed in its turn keeps its
  // id.
  for node in graph.nodes() {
    into.push(match node {
      MontyNode::String(text) if hides(text) => MontyNode::String(
        secrets.iter().fold(text.clone(), |text, (one, mark)| text.replace(one.as_str(), mark)),
      ),
      node => node.clone(),
    });
  }
  Cow::Owned(unstable::object_from_graph(into, root).unwrap_or_else(|_| Object::repr(MASKED)))
}

/// What a value is given as when its mask cannot be made again from its parts, so no secret goes
/// through.
pub(crate) const MASKED: &str = "<masked>";

/// The cut that `carried` makes of a value: the arena of the value, the arena of the cut, and what
/// is left of the bound of its parts.
struct Cut<'a> {
  graph: &'a MontyGraph,
  into: MontyGraph,
  left: usize,
}

impl Cut<'_> {
  /// One part of the value, cut into the arena of the cut at a level, after the parts that it
  /// holds. The class of an instance stays a class, since an instance names a class, and only what
  /// the class holds is cut.
  fn part(&mut self, id: NodeId, level: usize, class: bool) -> NodeId {
    let graph = self.graph;
    let node = graph.node(id);
    if !node.is_leaf() && !class {
      if level + 1 >= DEEPEST {
        return self.into.push(MontyNode::Repr(NESTED.to_owned()));
      }
      if self.left == 0 {
        return self.into.push(MontyNode::Repr(REPEATED.to_owned()));
      }
    }
    self.left = self.left.saturating_sub(1);
    let instance = matches!(node, MontyNode::ClassInstance { .. });
    let mut node = node.clone();
    let mut first = instance;
    node.for_each_child_mut(|one| *one = self.part(*one, level + 1, mem::take(&mut first)));
    self.into.push(node)
  }
}

fn walk(graph: &MontyGraph, id: NodeId) -> Object {
  match graph.node(id) {
    MontyNode::List(held) => Object::list(held.iter().map(|one| walk(graph, *one))),
    MontyNode::Tuple(held) => Object::tuple(held.iter().map(|one| walk(graph, *one))),
    MontyNode::Dict(held) => {
      Object::dict(held.iter().map(|(key, one)| (walk(graph, *key), walk(graph, *one))))
    }
    MontyNode::ClassInstance { class_type, attrs, .. } => match graph.node(*class_type) {
      MontyNode::ClassType(class) if !class.host_defined => {
        let mut held = vec![(Object::string(IS), Object::string(class.name.clone()))];
        held.extend(attrs.iter().map(|(key, one)| (walk(graph, *key), walk(graph, *one))));
        Object::dict(held)
      }
      _ => graph.value(id).to_owned(),
    },
    _ => graph.value(id).to_owned(),
  }
}

/// An instance of a class of the engine, as it goes in: a map marked with the name of its class.
pub fn marked<'a>(name: &str, fields: impl IntoIterator<Item = (&'a str, Object)>) -> Object {
  let mut held = vec![(Object::string(IS), Object::string(name))];
  held.extend(fields.into_iter().map(|(key, one)| (Object::string(key), one)));
  Object::dict(held)
}

/// A template string as the engine reads it: its parts in order, as python iterates one, each string as it is and
/// each interpolation as its value, its expression, its conversion and its format spec.
pub(crate) fn templated(parts: impl IntoIterator<Item = Object>) -> Object {
  marked("Templated", [("parts", Object::list(parts))])
}

/// A template string as a host says one that writes each expression beside its value: each pair as the f-string
/// {expression=} makes it, the expression, an equals sign and the repr of the value, with a space between two.
pub(crate) fn paired(pairs: impl IntoIterator<Item = (String, Object)>) -> Object {
  templated(pairs.into_iter().enumerate().flat_map(|(at, (expression, value))| {
    let lead = if at == 0 { "" } else { " " };
    [
      Object::string(format!("{lead}{expression}=")),
      Object::list([value, Object::string(expression), Object::string("r"), Object::string("")]),
    ]
  }))
}

#[cfg(test)]
mod tests {
  use super::*;

  #[test]
  fn a_string_of_python_escapes_as_repr_does() {
    assert_eq!(repr("it's"), "\"it's\"");
    assert_eq!(repr("a\tb\\\x01'\""), "'a\\tb\\\\\\x01\\'\"'");
    assert_eq!(repr("line\u{2028}next\u{85}"), "'line\\u2028next\\x85'");
  }

  /// A list that holds a list, and so on, as many lists deep as asked, around an empty list.
  fn nested(lists: usize) -> Object {
    let mut graph = MontyGraph::new();
    let mut at = graph.push(MontyNode::List(vec![]));
    for _ in 0..lists {
      at = graph.push(MontyNode::List(vec![at]));
    }
    unstable::object_from_graph(graph, at).unwrap()
  }

  #[test]
  fn a_value_under_both_bounds_is_given_whole() {
    let pairs = [(Object::string("a"), nested(DEEPEST - 3)), (Object::string("b"), Object::int(1))];
    let value = Object::list([Object::dict(pairs), Object::string("c")]);
    assert_eq!(carried(value.clone()), value);
    assert_eq!(carried(nested(DEEPEST - 1)), nested(DEEPEST - 1));
  }

  #[test]
  fn a_value_deeper_than_deepest_is_given_its_first_levels_and_the_mark_of_monty_at_the_last() {
    let mut cut = Object::repr(NESTED);
    for _ in 0..DEEPEST - 1 {
      cut = Object::list([cut]);
    }
    assert_eq!(carried(nested(DEEPEST)), cut);
    assert_eq!(carried(nested(990)), cut);
  }

  #[test]
  fn a_value_that_holds_its_parts_too_often_is_given_within_its_bound() {
    let mut graph = MontyGraph::new();
    let mut at = graph.push(MontyNode::List(vec![]));
    for _ in 0..30 {
      at = graph.push(MontyNode::List(vec![at, at]));
    }
    let room = graph.len() * REPEATS;
    let cut = carried(unstable::object_from_graph(graph, at).unwrap());
    let (graph, _) = unstable::graph_parts(&cut);
    assert!(graph.len() <= 2 * room, "{} parts", graph.len());
    let marks =
      graph.nodes().iter().filter(|one| matches!(one, MontyNode::Repr(t) if t == REPEATED));
    assert!(marks.count() > 0);
  }

  #[test]
  fn a_builtin_exception_is_read_by_its_type_and_its_message() {
    let held = Object::exception(monty_types::ExcType::ValueError, Some("bad".to_owned()));
    let fault = Fault::of(held.as_ref()).unwrap();
    assert_eq!(fault.name, "ValueError");
    assert_eq!(fault.message(), "bad");
  }

  #[test]
  fn a_builtin_exception_keeps_a_message_that_holds_quotes_and_brackets() {
    let said = "it's (not) 'ok')";
    let held = Object::exception(monty_types::ExcType::KeyError, Some(said.to_owned()));
    assert_eq!(Fault::of(held.as_ref()).unwrap().message(), said);
  }

  #[test]
  fn a_builtin_exception_that_monty_names_by_its_module_is_given_a_bare_name() {
    let held = Object::exception(monty_types::ExcType::CancelledError, None);
    let fault = Fault::of(held.as_ref()).unwrap();
    assert_eq!(fault.name, "CancelledError");
    assert_eq!(fault.args, Vec::<Object>::new());
  }
}
