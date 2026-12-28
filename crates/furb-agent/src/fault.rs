//! fault: what the interpreter says when it fails.
use crate::Stopped;
use furb_machine::Fault;
use std::fmt;

/// A fault of the interpreter itself, with all that led to it.
pub(crate) fn interpreter(why: impl fmt::Debug) -> Fault {
  Fault(format!("the interpreter: {why:?}"))
}

impl fmt::Display for Stopped {
  fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
    match self {
      Self::Cut(why) => write!(f, "its step was cut: {why}"),
      // Where it fell and why come first, since a row shows no more. The way there comes behind.
      Self::Raised(why) => {
        let row = |begins: &str| why.lines().rfind(|row| row.starts_with(begins)).unwrap_or_default().trim();
        write!(f, "{}: {}\n{why}", row("  File "), row(""))
      }
    }
  }
}
