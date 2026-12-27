//! A window for a program that is no terminal, such as an app: `furb page NAME`.
//!
//! Both sides say lines of JSON. This one begins with `{"form": 2}`, and then says each [`Act`] as `{"act": ..}`. Its `parts` are what changed in the window, as `widgets/parts.py` makes them.
//!
//! The program says events of the window, each as a list: `["click", NAME]` for a press on what bears that name, `["menu", NAME, 0, 0]`, `["key", "enter"]`, `["draft", TEXT, CARET, NUMBER]` for what stands in
//! its field, `["seeks", TEXT]` in that of a list and `["fills", TEXT]` in one that a list asks him to fill, `["holds", VIEW]` for which of them has his keys, `["spans", VIEW, FIRST, LAST]` for
//! the lines that he drew over, `["leaves", VIEW]` once he closed what stands beside the talk, `["sees", KEY]` for the last row that he sees, `["older"]` for more rows, or with how many the app shows already,
//! `["heard", NUMBER]`, which comes back as a part once all before it was heard, `["lacks"]` for all parts anew, and `["focused", "1"]`, or with `""` once he looks elsewhere.
//! A side passes over what it does not know. The end of the lines closes the window.

use crate::link::{Link, tells};
use bumpalo::Bump;
use furb_client::{Fault, Here, List, Result, face::{Act, Face, Input, Page, Room}};
use furb_protocol::{Place, Stands};
use serde_json::{json, value::RawValue};
use std::{fs::File, io::{self, BufRead as _, BufReader, PipeReader, PipeWriter, Write as _}, os::fd::{AsFd as _, BorrowedFd}, sync::atomic::{AtomicBool, Ordering::Relaxed}};

/// Whether it said a line of the form 1. An app of that one shows what this ends with.
static OLDER: AtomicBool = AtomicBool::new(false);

struct Lines {
  from: BufReader<File>,
  /// Nothing ever comes here. macOS tells of a handle that stands twice in one poll at its last place alone.
  still: (PipeReader, PipeWriter),
}

/// Opens it, and returns once its program lets go of it. With no name it is the session in which somebody spoke last, since an app stands in no folder of his.
pub(crate) fn open(place: &Place, mut name: String) -> Result<()> {
  if name.is_empty() {
    let at = |one: &Stands| one.said.as_ref().map_or(0.0, |said| said.at);
    name = Link::new()?.sessions(None)?.into_iter().max_by(|one, other| at(one).total_cmp(&at(other))).map_or_else(String::new, |one| one.id);
  }
  furb_machine::goes_first();
  writeln!(io::stdout(), "{}", json!({"form": 2}))?;
  furb_client::open(&Here { place, session: &name, words: &["page"], face: &|| Ok(Box::new(Lines { from: BufReader::new(File::from(io::stdin().as_fd().try_clone_to_owned()?)), still: io::pipe()? })) })?;
  if OLDER.load(Relaxed) { Err(Fault("The app of this window is older than furb. Quit it and open it again".to_owned())) } else { Ok(()) }
}

impl Face for Lines {
  /// So wide that no widget cuts a word for it: only the app knows its room. The cell says that it draws pictures.
  fn room(&self) -> Room { Room { wide: 400, high: 100, cell: Some((8, 16)) } }

  fn parts(&self) -> bool { true }

  fn shows(&mut self, _: &Page<'_>) -> Result<()> { Ok(()) }

  fn waits(&self) -> [BorrowedFd<'_>; 2] { [self.from.get_ref().as_fd(), self.still.0.as_fd()] }

  fn due(&self) -> Option<f64> { None }

  fn read<'a>(&mut self, came: bool, arena: &'a Bump) -> Option<List<'a, Input<'a>>> {
    let mut all = List::new_in(arena);
    // It never ends within a line: what was read and not heard yet would be lost to the program that goes on in this face.
    let mut more = came;
    while more {
      let mut line = String::new();
      if self.from.read_line(&mut line).ok()? == 0 {
        return None;
      }
      match serde_json::from_str::<Vec<&RawValue>>(&line) {
        Ok(_) => all.push(Input { what: "event", text: arena.alloc_str(line.trim_end()), at: (0, 0) }),
        Err(_) if line.starts_with('{') => { OLDER.store(true, Relaxed); return None }
        Err(why) => tells(format!("a line of the program that shows this window is lost: {why}")),
      }
      more = !self.from.buffer().is_empty();
    }
    Some(all)
  }

  fn does(&mut self, act: Act) -> Result<()> {
    match act {
      Act::Over => Ok(()),
      Act::Becomes(_) | Act::Edit(_) => Err(Fault("only a terminal can do that: open this session there, by `furb`".to_owned())),
      act => Ok(writeln!(io::stdout(), r#"{{"act":{}}}"#, serde_json::to_string(&act)?)?),
    }
  }
}
