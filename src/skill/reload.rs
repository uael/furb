//! What a chain plays of the word of a kit: its definitions, and, of a word that reloads, the ones
//! that changed alone, since each reply of a chain reads again all that its turns tell.

use std::collections::{BTreeMap, BTreeSet};

use ruff_python_ast::{
  Expr, ExprContext, Stmt,
  visitor::{self, Visitor},
};
use ruff_python_parser::parse_module;
use ruff_text_size::Ranged;

use super::{bound::binds, range};

/// The definitions of a word: each statement at its top that defines a function, a class, a type or
/// a constant, an import, and an assignment to names in capitals, in its order. A word that does
/// not parse is its own definitions, so its run says why it is not python.
pub fn definitions(word: &str) -> String {
  let Ok(parsed) = parse_module(word) else { return word.to_owned() };
  joined(parts(word, &parsed.syntax().body).into_iter().filter(|one| !one.state))
}

/// What a chain plays when the word `was` of a kit becomes `word`: each definition that changed, in
/// the order of the new word, and each name of state that only the new word assigns, as
/// `name = globals().setdefault("name", value)`, so a name that the module holds keeps its value.
/// A definition that binds a name of `moved`, or that reads one as it runs, as a default or a base
/// does, plays again too, since it holds the former value. `moved` holds the names that the kits
/// before this one bound again, and takes the ones that this one binds again. A word that does not
/// parse stays whole, so its run says why it is not python.
pub fn reloads(was: &str, word: &str, moved: &mut BTreeSet<String>) -> String {
  if was == word && moved.is_empty() {
    return String::new();
  }
  let Ok(parsed) = parse_module(word) else {
    return if was == word { String::new() } else { word.to_owned() };
  };
  let former = parse_module(was).ok();
  let former = former.as_ref().map(|one| parts(was, &one.syntax().body)).unwrap_or_default();
  let parts = parts(word, &parsed.syntax().body);
  let (before, after) = (bindings(&former), bindings(&parts));
  let changed =
    before.keys().chain(after.keys()).filter(|name| before.get(*name) != after.get(*name));
  let state = |name: &str| after.get(name).is_some_and(|all| all.iter().all(|one| one.state));
  moved.extend(changed.filter(|name| !state(name)).map(|name| (*name).to_owned()));
  let fresh = |one: &Part<'_>| one.state && one.binds.iter().all(|name| !before.contains_key(name));
  let mut plays: Vec<bool> = parts.iter().map(fresh).collect();
  // A definition that plays again binds its names again, so the ones that read them play too.
  loop {
    let mut more = false;
    for (one, plays) in parts.iter().zip(&mut plays) {
      let reached = || one.binds.iter().chain(&one.reads).any(|name| moved.contains(*name));
      if !*plays && !one.state && reached() {
        moved.extend(one.binds.iter().map(|name| (*name).to_owned()));
        (*plays, more) = (true, true);
      }
    }
    if !more {
      break;
    }
  }
  joined(parts.into_iter().zip(plays).filter(|one| one.1).map(|one| one.0))
}

/// One statement at the top of a word that a chain plays apart: its text, the names that it binds,
/// the ones that it reads as it runs, and whether it assigns a name of state.
#[derive(PartialEq, Eq)]
struct Part<'a> {
  text: String,
  binds: Vec<&'a str>,
  reads: Vec<&'a str>,
  state: bool,
}

/// The parts of a word, in its order.
fn parts<'a>(word: &'a str, body: &'a [Stmt]) -> Vec<Part<'a>> {
  let part = |one: &'a Stmt| {
    let (text, state) = if defines(one) {
      (word.get(range(one.range())).unwrap_or_default().to_owned(), false)
    } else {
      (stated(word, one)?, true)
    };
    let mut reads = Reads(vec![]);
    reads.visit_stmt(one);
    Some(Part { text, binds: binds(one), reads: reads.0, state })
  };
  body.iter().filter_map(part).collect()
}

/// The parts that bind each name, in their order, so a name whose parts differ changed.
fn bindings<'a, 'b>(parts: &'b [Part<'a>]) -> BTreeMap<&'a str, Vec<&'b Part<'a>>> {
  let mut out: BTreeMap<&str, Vec<&Part<'_>>> = BTreeMap::new();
  for one in parts {
    for name in &one.binds {
      out.entry(*name).or_default().push(one);
    }
  }
  out
}

/// The texts of parts with a blank line between two.
fn joined<'a>(parts: impl Iterator<Item = Part<'a>>) -> String {
  parts.map(|one| one.text).collect::<Vec<_>>().join("\n\n")
}

/// Whether a statement is a definition.
fn defines(one: &Stmt) -> bool {
  match one {
    Stmt::FunctionDef(_)
    | Stmt::ClassDef(_)
    | Stmt::TypeAlias(_)
    | Stmt::Import(_)
    | Stmt::ImportFrom(_) => true,
    Stmt::Assign(one) => one.targets.iter().all(capital),
    Stmt::AnnAssign(one) => one.value.is_some() && capital(&one.target),
    _ => false,
  }
}

/// Whether a target names constants alone: a name in capitals, or a tuple or a list of them, so
/// a definition that reads one of them as a default finds it bound before it.
fn capital(target: &Expr) -> bool {
  match target {
    Expr::Name(name) => {
      let id = name.id.as_str();
      id.chars().any(char::is_uppercase) && !id.chars().any(char::is_lowercase)
    }
    Expr::Tuple(many) => many.elts.iter().all(capital),
    Expr::List(many) => many.elts.iter().all(capital),
    _ => false,
  }
}

/// The assignment of a name of state, as one that keeps the value that the module holds, or none
/// for any other statement.
fn stated(word: &str, one: &Stmt) -> Option<String> {
  let text = |part: &dyn Ranged| word.get(range(part.range())).unwrap_or_default();
  let (name, annotation, value) = match one {
    Stmt::Assign(two) => match two.targets.as_slice() {
      [Expr::Name(name)] => (name, String::new(), &two.value),
      _ => return None,
    },
    Stmt::AnnAssign(two) => match (&*two.target, &two.value) {
      (Expr::Name(name), Some(value)) => (name, format!(": {}", text(&*two.annotation)), value),
      _ => return None,
    },
    _ => return None,
  };
  let (id, value) = (name.id.as_str(), text(&**value));
  if value.starts_with("globals().setdefault(") {
    return Some(text(one).to_owned());
  }
  Some(format!("{id}{annotation} = globals().setdefault({id:?}, {value})"))
}

/// The names that a statement reads as it runs: a def runs its decorators and the defaults of its
/// parameters, and a lambda those defaults, while a body reads its names at each call. An
/// annotation counts for nothing, since no value holds what it reads.
struct Reads<'a>(Vec<&'a str>);

impl<'a> Visitor<'a> for Reads<'a> {
  fn visit_stmt(&mut self, stmt: &'a Stmt) {
    if let Stmt::FunctionDef(one) = stmt {
      one.decorator_list.iter().for_each(|one| self.visit_decorator(one));
      self.visit_parameters(&one.parameters);
    } else {
      visitor::walk_stmt(self, stmt);
    }
  }

  fn visit_annotation(&mut self, _: &'a Expr) {}

  fn visit_expr(&mut self, expr: &'a Expr) {
    match expr {
      Expr::Name(one) if matches!(one.ctx, ExprContext::Load) => self.0.push(one.id.as_str()),
      Expr::Lambda(one) => one.parameters.iter().for_each(|one| self.visit_parameters(one)),
      _ => visitor::walk_expr(self, expr),
    }
  }
}
