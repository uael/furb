//! The box of the context of the open thread, under the list and in line with the input: how full
//! the window of its chain is at its last answer, a bar in a segment for each part of what that
//! answer read, and its counts, which stand in the row of the hints. A click on the folded box
//! opens one row for each part, with its size and its share. The open box holds no one button: its
//! head holds the fold and two tabs, the kinds of content that the answer read, by default, and the
//! cache, which says what came from the cache, what it wrote there and what was new, and each row
//! of the kinds is a target of its own, which lights alone under the pointer.

use std::ops::Range;

use furb::view::{Context, Portion, Read, percent, share, tokens};
use opentui::style::{Color, Span, Style};

use furb_client::{Content, Fold, Split};

use crate::cells::Cells;
use crate::{
  line::{Line, run, spread},
  model::Model,
  tokens::Role,
};

/// The names of the tabs of the open box, and the columns between the fold and them.
const KINDS: &str = "Kinds";
const CACHE: &str = "Cache";
const GAP: usize = 3;

/// What the box says while no answer read the chain that it stands as now.
const NONE: &str = "No answer yet";

/// The mark of a count that the client made while no answer told one.
const ABOUT: &str = "≈ ";

/// What a click on a target of the box does: it folds or opens the box, it shows the kinds or the
/// cache, or it takes a part of the kinds, by its place.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) enum Boxing {
  Fold,
  Kinds(bool),
  Part(usize),
}

/// What the box counts of a chain: what its last answer read, or the tokens of its turns that the
/// client counted while no answer read it, which the box marks with `≈`.
#[derive(Clone, Copy)]
enum Reading {
  Told(Read),
  Estimated(u64),
}

/// A part of what an answer read, or the room that it left: its name, its tokens and its color.
struct Kind {
  name: &'static str,
  tokens: u64,
  color: Color,
}

impl Model {
  /// The rows of the box of the context: none while no thread is open, else its head, its bar,
  /// each part while it is open, and its counts.
  pub(crate) fn context_rows(&self) -> Vec<Line> {
    let Some(opened) = self.client.thread.as_ref().filter(|_| self.listed()) else {
      return Vec::new();
    };
    let t = &self.tokens;
    // The text of the box stands two columns in from each edge of the list, as the head of the
    // resolved threads stands.
    let inner = usize::from(self.list_width()) - 3;
    let (prose, muted) = (t.style(Role::Prose), t.style(Role::Muted));
    // The box keeps its rows before the first answer, so nothing moves when it comes: the counts
    // row says that none came, where the counts of the first answer will stand. Before the first
    // page of a thread that he did not start it says nothing: its chain may have answered, which
    // the page tells. After a jump it says that the client counts the turns of the new chain.
    let waits = |said: Option<&'static str>| {
      let free = [Kind { name: "Free", tokens: 1, color: t.border }];
      let said = said.map(|said| run(said, muted));
      let head = row(inner, vec![run("Context", prose)], Vec::new());
      vec![head, bar(inner, &free), row(inner, said.into_iter().collect(), Vec::new())]
    };
    let Some(context) = &opened.thread.context else {
      let known = opened.thread.above.is_some() || opened.thread.started;
      return waits(known.then_some(NONE));
    };
    let Some(reading) = self.counted(context) else { return waits(Some("Counting the turns…")) };
    let open = opened.unfolded.contains(&Fold::Context);
    let fold = if open { " ▾" } else { " ▸" };
    let mut head = vec![run("Context", prose), run(fold, muted)];
    if open {
      let kinds = self.client.split == Split::Kinds;
      let tab =
        |name: &'static str, on: bool| run(name, if on { prose.underline() } else { muted });
      let gap = run(" ".repeat(GAP), Style::new());
      head.extend([gap, tab(KINDS, kinds), run(" · ", muted), tab(CACHE, !kinds)]);
    }
    let (read, mark) = match reading {
      Reading::Told(read) => (read.tokens, ""),
      Reading::Estimated(read) => (read, ABOUT),
    };
    let whole = context.whole(read);
    let used = context.window.map_or_else(|| tokens(read), |_| share(read, whole));
    let mut rows = vec![row(inner, head, vec![run(format!("{mark}{used}"), prose)])];
    let kinds = self.kinds(context, reading);
    rows.push(bar(inner, &kinds));
    if open {
      rows.extend(kinds.iter().map(|kind| {
        let share = share(kind.tokens, whole);
        let left = vec![run("■ ", Style::new().fg(kind.color)), run(kind.name, muted)];
        row(inner, left, vec![run(format!("{}  {share:>4}", tokens(kind.tokens)), muted)])
      }));
    }
    rows.push(self.context_counts(inner, context, reading));
    rows
  }

  /// The row of the counts of the box: what the last answer read of its window, and what the chain
  /// cost, with a mark when no one bills it.
  fn context_counts(&self, inner: usize, context: &Context, reading: Reading) -> Line {
    let t = &self.tokens;
    let (prose, muted) = (t.style(Role::Prose), t.style(Role::Muted));
    let of = context.window.map(|window| format!(" of {}", tokens(window))).unwrap_or_default();
    let (mut numbers, more) = match reading {
      Reading::Told(read) => {
        (format!("{}{of}", tokens(read.tokens)), format!(" · {} cached", tokens(read.cached)))
      }
      Reading::Estimated(read) => (format!("{ABOUT}{}{of}", tokens(read)), format!(" · {NONE}")),
    };
    let dollars = format!("${:.2}", context.dollars);
    let bill = if context.subscription() { " subscription" } else { "" };
    // The mark of the cost takes the room of the second count where the box is narrow: the tab of
    // the cache says what came from it, and `≈` says that no answer came.
    let texts = [numbers.as_str(), &more, &dollars, bill];
    let taken = texts.iter().map(|one| one.chars().count()).sum::<usize>();
    if taken + 2 <= inner {
      numbers.push_str(&more);
    }
    // A compaction takes minutes: the counts row says that it runs, in place of the counts that it
    // changes.
    let counts = if context.compacting {
      run("Compacting…", Style::new().fg(t.accent))
    } else {
      run(numbers, muted)
    };
    row(inner, vec![counts], vec![run(dollars, prose), run(bill, muted)])
  }

  /// The targets of a row of the box, by their columns in the list: the folded box is one target
  /// that opens it; the open box has its fold and its two tabs on its head, and each row of the
  /// kinds. A box that no answer told takes no click.
  pub(crate) fn context_hot(&self, at: usize) -> Vec<(Range<usize>, Boxing)> {
    let Some(opened) = self.client.thread.as_ref() else { return Vec::new() };
    let Some(context) = &opened.thread.context else { return Vec::new() };
    let Some(reading) = self.counted(context) else { return Vec::new() };
    let inner = usize::from(self.list_width()) - 3;
    if !opened.unfolded.contains(&Fold::Context) {
      return vec![(1..1 + inner, Boxing::Fold)];
    }
    match at {
      0 => {
        let fold = 1..1 + "Context ▾".width();
        let kinds = fold.end + GAP..fold.end + GAP + KINDS.width();
        let cache = kinds.end + 3..kinds.end + 3 + CACHE.width();
        vec![(fold, Boxing::Fold), (kinds, Boxing::Kinds(true)), (cache, Boxing::Kinds(false))]
      }
      _ if self.parted() => match at.checked_sub(2) {
        Some(part) if part < self.kinds(context, reading).len() => {
          vec![(1..1 + inner, Boxing::Part(part))]
        }
        _ => Vec::new(),
      },
      _ => Vec::new(),
    }
  }

  /// A row of the box as the list draws it: the folded box lights whole under the pointer, as the
  /// one thing that takes a click, and in the open box only the target under the pointer lights.
  /// The colored cells keep their colors.
  pub(crate) fn context_line(&self, line: Line, at: usize, (on_box, here): (bool, bool)) -> Line {
    let hot = self.context_hot(at);
    let open = self.client.thread.as_ref().is_some_and(|one| one.unfolded.contains(&Fold::Context));
    let lit = if open {
      let column = self.pointer.and_then(|(x, _)| self.list_column(x)).filter(|_| here);
      column.and_then(|x| hot.into_iter().find(|one| one.0.contains(&x)).map(|one| one.0))
    } else {
      (on_box && !hot.is_empty()).then_some(0..usize::MAX)
    };
    let Some(lit) = lit else { return line };
    let mut x = 0;
    let light = |one: Span<'static>| {
      let start = x;
      x += one.content.width();
      let cells = one.content.starts_with(['━', '■']);
      if lit.contains(&start) && !cells {
        run(one.content, one.style.fg(self.tokens.hover))
      } else {
        one
      }
    };
    line.into_iter().map(light).collect()
  }

  /// A click on a row of the box, where the pointer stands.
  pub(crate) fn context_clicked(&mut self, at: usize) {
    let Some(column) = self.pointer.and_then(|(x, _)| self.list_column(x)) else { return };
    let Some(does) = self.context_hot(at).into_iter().find(|one| one.0.contains(&column)) else {
      return;
    };
    match does.1 {
      Boxing::Fold => self.fold_context(),
      Boxing::Kinds(kinds) => self.client.split = if kinds { Split::Kinds } else { Split::Cache },
      Boxing::Part(part) => self.open_part(part),
    }
  }

  /// The transcript of the chain of the thread opened on a part of the kinds that he took, that
  /// part alone; the free room has no turn, so the status row says what it is.
  fn open_part(&mut self, part: usize) {
    let parts = self.client.thread.as_ref().and_then(|one| one.thread.parts.as_ref());
    match parts.and_then(|one| one.kinds.get(part)).map(|one| one.0) {
      Some(content) => self.client.transcript(Some(content)),
      None => self.client.notice = Some("The free room of the window holds no turn.".to_owned()),
    }
  }

  /// The color of a kind of content, in the bar of the box and in the transcript.
  pub(crate) fn kind_color(&self, content: Content) -> Color {
    let t = &self.tokens;
    let [purple, rose, gold] = t.hues;
    match content {
      Content::Turns => t.accent,
      Content::Kits => purple,
      Content::Skills => gold,
      Content::Mcp => t.projects[0].letters,
      Content::Memory => rose,
      Content::Doctrine => t.text,
      Content::Engine => t.muted,
    }
  }

  /// Whether the open box shows the kinds of content, once the client parted the turns.
  fn parted(&self) -> bool {
    let parts = self.client.thread.as_ref().and_then(|one| one.thread.parts.as_ref());
    self.client.split == Split::Kinds && parts.is_some_and(|one| !one.kinds.is_empty())
  }

  /// The ring of the context in the launcher, while the list and its box hide: how full the window
  /// of the chain of the open thread is, or what its last answer read when no window is known.
  pub(crate) fn ring(&self) -> Option<String> {
    let context =
      self.client.thread.as_ref().filter(|_| !self.listed())?.thread.context.as_ref()?;
    let (read, mark) = match self.counted(context)? {
      Reading::Told(read) => (read.tokens, ""),
      Reading::Estimated(read) => (read, ABOUT),
    };
    let Some(window) = context.window else { return Some(format!("{mark}{}", tokens(read))) };
    let share = percent(read, window);
    // The glyph of the quarter nearest to the share: the default faces of the terminals hold no
    // ring that is half full.
    let ring = match share {
      0..13 => '○',
      13..50 => '◔',
      50..88 => '◕',
      _ => '●',
    };
    Some(format!("{ring} {mark}{share}%"))
  }

  /// The ring taken: the list shows, with each part of the box of the context.
  fn ringed(&mut self) {
    self.toggle();
    if let Some(opened) = self.client.thread.as_mut() {
      opened.unfolded.insert(Fold::Context);
    }
    self.client.split = Split::Kinds;
  }

  /// The key of the context, the command `/context` and the ring step the box: it opens on the
  /// kinds of content, then shows the cache, then folds.
  pub(crate) fn context_step(&mut self) {
    if !self.listed() {
      return self.ringed();
    }
    let open = self.client.thread.as_ref().is_some_and(|one| one.unfolded.contains(&Fold::Context));
    if open && self.client.split == Split::Kinds {
      self.client.split = Split::Cache;
    } else {
      self.fold_context();
    }
  }

  /// The box folded when it was open, and open on the kinds of content when it was folded.
  pub(crate) fn fold_context(&mut self) {
    if let Some(opened) = self.client.thread.as_mut() {
      opened.fold(Fold::Context);
    }
    self.client.split = Split::Kinds;
  }

  /// What the box counts of the chain of the open thread: what its last answer read, or, while no
  /// answer read the chain that it stands as now, its turns that the client counted, and none
  /// until it counted them.
  fn counted(&self, context: &Context) -> Option<Reading> {
    if let Some(read) = context.read {
      return Some(Reading::Told(read));
    }
    let parts =
      self.client.thread.as_ref()?.thread.parts.as_ref().filter(|one| one.read.is_none())?;
    Some(Reading::Estimated(parts.kinds.iter().map(|one| one.1).sum()))
  }

  /// The parts of what the chain reads, in the order of the bar, each with its name and its color:
  /// its kinds of content once the client parted its turns, else what came from the cache.
  fn kinds(&self, context: &Context, reading: Reading) -> Vec<Kind> {
    let t = &self.tokens;
    let parts = self.client.thread.as_ref().and_then(|one| one.thread.parts.as_ref());
    let tokens = match reading {
      Reading::Told(read) => read.tokens,
      Reading::Estimated(read) => read,
    };
    let free = context.window.map(|window| Kind {
      name: "Free",
      tokens: window.saturating_sub(tokens),
      color: t.border,
    });
    if let Some(parts) =
      parts.filter(|one| self.client.split == Split::Kinds && !one.kinds.is_empty())
    {
      let kind = |&(content, tokens): &(Content, u64)| Kind {
        name: content.name(),
        tokens,
        color: self.kind_color(content),
      };
      return parts.kinds.iter().map(kind).chain(free).collect();
    }
    // The view of the kinds shows kinds alone: until the machine parts the turns, the read stands
    // as one part that says so, and never as the parts of the cache under the tab of the kinds.
    // No answer read a chain that the client counts, so its cache holds nothing to show.
    let name = match (reading, self.client.split, parts) {
      (Reading::Estimated(_), ..) => NONE,
      (Reading::Told(_), Split::Kinds, Some(_)) => "Turns (not parted)",
      (Reading::Told(_), Split::Kinds, None) => "Reading the parts…",
      (Reading::Told(read), Split::Cache, _) => {
        return context.portions(&read).into_iter().map(|one| self.portion(one)).collect();
      }
    };
    [Kind { name, tokens, color: t.muted }].into_iter().chain(free).collect()
  }

  /// A part of what an answer read, as the tab of the cache shows it.
  fn portion(&self, (portion, tokens): (Portion, u64)) -> Kind {
    let t = &self.tokens;
    let [purple, rose, gold] = t.hues;
    let (name, color) = match portion {
      Portion::Cached => ("From the cache", gold),
      Portion::Written => ("Written to the cache", purple),
      Portion::New => ("New", rose),
      Portion::Free => ("Free", t.border),
    };
    Kind { name, tokens, color }
  }
}

/// The bar: one cell for each share of the whole, in the color of the part that it counts. A part
/// that holds tokens takes one cell at least, and the last part takes the cells that the rounding
/// left, so the bar fills its row.
fn bar(inner: usize, kinds: &[Kind]) -> Line {
  let parts = kinds.iter().filter(|kind| kind.tokens > 0);
  let mut left = parts.clone().count();
  // A provider can report a read larger than its advertised window. The numbers still say
  // what it reported, but the colors share the available cells, including the free room.
  let whole: u128 = parts.clone().map(|kind| u128::from(kind.tokens)).sum();
  let mut line = vec![run(" ", Style::new())];
  let (mut used, mut tokens) = (0_usize, 0_u128);
  for kind in parts {
    left -= 1;
    tokens += u128::from(kind.tokens);
    let end =
      shared(tokens, whole, inner).max(used.saturating_add(1)).min(inner.saturating_sub(left));
    line.push(run("━".repeat(end.saturating_sub(used)), Style::new().fg(kind.color)));
    used = end;
  }
  line
}

/// A count of tokens as a share of a whole, in a number of steps, rounded to the nearest.
fn shared(tokens: u128, whole: u128, steps: usize) -> usize {
  usize::try_from((tokens * steps as u128 + whole / 2) / whole.max(1)).unwrap_or(steps)
}

/// A row of the box, or of the panel of the accounts over it: its text at its left and its value
/// at its right.
pub(crate) fn row(inner: usize, left: Line, right: Line) -> Line {
  let mut line = vec![run(" ", Style::new())];
  line.extend(spread(left, right, inner, Style::new()));
  line
}
