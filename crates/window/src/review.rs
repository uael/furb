//! The review of the changes of a project as the window draws it, in the frame of the thread: the
//! diff of the file that he reads where the feed stands, under a head that names the project, its
//! branch and that file, and the changed files in the part of the changes of the list, which stays
//! beside it, the chosen one on the ground of a selected card. The diff of OpenTUI draws its line
//! numbers, its grounds and the colors of its grammar. What the review holds stands in the client.

use std::{iter, mem, ops::Range};

use crate::cells::Cells;
use opentui::style::Style;

use furb::view::Agent;
use furb_client::{Anchor, Opened, Review, Where, rests};
use furb_host::protocol::{Change, Changed, Changes};

use crate::{
  input::named,
  keys::Does,
  line::{Line, cut, edged, run, spread},
  model::Model,
  pull::{Changing, Piece, grouped},
  tokens::Role,
};

/// The width of the column of the marks of the sub threads, at the left of the diff.
pub(crate) const MARKS: u16 = 1;

/// The review as the window draws it: the head of the diff, the foot, the diff of the file that he
/// reads with the kind of its text, whether its old and new lines stand side by side, and the marks
/// of its sub threads.
#[derive(Debug, Clone, PartialEq, Eq)]
pub(crate) struct Shown {
  pub(crate) head: Line,
  pub(crate) foot: Line,
  pub(crate) diff: String,
  pub(crate) kind: Option<&'static str>,
  pub(crate) split: bool,
  pub(crate) marks: Vec<Line>,
}

impl Model {
  /// The review, while one stands.
  pub(crate) fn reviewing(&self) -> Option<Shown> {
    let review = self.client.review.as_ref()?;
    let read = self.client.reviewed();
    let diff = review.diff.as_ref().filter(|one| Some(&one.0) == read.map(|one| &one.path));
    let diff = diff.map(|one| one.1.clone()).unwrap_or_default();
    let split = self.splits(&diff);
    Some(Shown {
      head: self.review_head(review),
      foot: self.review_foot(),
      marks: read.map(|one| self.review_marks(&one.path, &diff, split)).unwrap_or_default(),
      split,
      kind: read.and_then(|one| kind(&one.path)),
      diff,
    })
  }

  /// The column at the left of the diff: a mark on each row of a line that a sub thread of the
  /// open thread is about, in the accent while it lives and muted once it rests, and a `+` in the
  /// accent on the row whose numbers the pointer is on, as GitHub shows where a click comments.
  fn review_marks(&self, path: &str, diff: &str, split: bool) -> Vec<Line> {
    let t = &self.tokens;
    let pointed = self
      .pointer
      .filter(|(x, _)| !self.on_list(*x) && self.on_numbers(*x, diff, split))
      .and_then(|(_, y)| Some(usize::from(y.checked_sub(2)?) + self.review_top));
    let mark = |(row, sub): (usize, Option<&Agent>)| match sub {
      Some(agent) => {
        let hue = if rests(agent) { t.muted } else { t.accent };
        vec![run("◆", Style::new().fg(hue))]
      }
      None if pointed == Some(row) => vec![run("+", Style::new().fg(t.accent).bold())],
      None => vec![run(" ", Style::new())],
    };
    self.subs(path, diff, split).into_iter().enumerate().map(mark).collect()
  }

  /// The sub thread of the open thread that each row of the diff of a file is about, on either
  /// side, none for a row that no sub thread is about.
  fn subs(&self, path: &str, diff: &str, split: bool) -> Vec<Option<&Agent>> {
    let Some(opened) = self.client.thread.as_ref().map(Opened::root) else { return Vec::new() };
    let sides: Vec<Vec<Diffed>> = if split {
      vec![rows(diff, Some(false)), rows(diff, Some(true))]
    } else {
      vec![rows(diff, None)]
    };
    let about = |row: usize| {
      let lines: Vec<&(u64, bool, String)> =
        sides.iter().filter_map(|side| side.get(row)?.as_ref()).collect();
      let at = |agent: &&Agent| {
        let Some(Anchor { at: Where::Line { line, before, .. }, .. }) =
          agent.anchor.as_ref().filter(|one| one.path == path)
        else {
          return false;
        };
        lines.iter().any(|one| *line == one.0 && *before == one.1)
      };
      opened.thread.agents.iter().find(at)
    };
    (0..sides.first().map_or(0, Vec::len)).map(about).collect()
  }

  /// The sub thread that a row of the diff that the review reads is about, which a click opens.
  pub(crate) fn sub_on(&self, row: usize) -> Option<String> {
    let shown = self.reviewing()?;
    let path = &self.client.reviewed()?.path;
    let subs = self.subs(path, &shown.diff, shown.split);
    Some(subs.get(row).copied().flatten()?.card.prompt.to_string())
  }

  /// The head of the diff, as the head of a thread: the project and its branch muted, the file
  /// that he reads, and the lines that it adds and removes at the right. With no list, it says
  /// which file of how many he reads.
  fn review_head(&self, review: &Review) -> Line {
    let (changes, read) = (self.client.changes(review.at, &review.folder), self.client.reviewed());
    let muted = self.tokens.style(Role::Muted);
    let branch = changes.and_then(|one| one.branch.as_deref()).map(|one| format!(" · ⑂ {one}"));
    // The project stands over the numbers of the diff, as the project of a thread over its text.
    let project = format!("  {}{} · ", named(&review.folder), branch.unwrap_or_default());
    let mut left = vec![run(project, muted)];
    left.extend(read.map(|one| run(one.path.clone(), self.tokens.style(Role::Title))));
    let count = changes.map_or(0, |one| one.files.len());
    if !self.listed() && count > 1 {
      left.push(run(format!("  {} of {count}", review.chosen + 1), muted));
    }
    let counts = read.map(|one| self.counts(one.added, one.removed)).unwrap_or_default();
    // The head starts two columns before the diff, at the column of the band of a thread.
    spread(left, counts, self.diff_width() + 2, Style::new())
  }

  /// The head of the changed files in the part of the changes of the list: what it holds, and the
  /// lines that all the changes add and remove.
  fn review_sums(&self, changes: Option<&Changes>) -> Line {
    let files = changes.map(|one| &one.files[..]).unwrap_or_default();
    let (added, removed) =
      files.iter().fold((0, 0), |sum, one| (sum.0 + one.added, sum.1 + one.removed));
    let count = match files.len() {
      1 => "1 file".to_owned(),
      many => format!("{many} files"),
    };
    // The head stands in the columns of the first row of the list, whose panel this is.
    let left = vec![
      run(" ", Style::new()),
      run("Changes", self.tokens.style(Role::Title)),
      run(format!("  {count}"), self.tokens.style(Role::Muted)),
    ];
    spread(left, self.counts(added, removed), usize::from(self.list_width()) - 2, Style::new())
  }

  /// A row for each changed file, as a card of the list: how it differs, its name and its folder,
  /// and the lines that it adds and removes, with the columns of its name, which take a click. The
  /// chosen one stands on the lifted ground with a bar in the color of how it differs. With no
  /// file, one row says why.
  fn review_files(&self, chosen: usize, changes: Option<&Changes>) -> Vec<(Line, Range<usize>)> {
    let t = &self.tokens;
    let files = changes.map(|one| &one.files[..]).unwrap_or_default();
    let room = usize::from(self.list_width()) - 5;
    let row = |slot: Slot<'_>| {
      let at = match slot {
        // A folder takes a sub thread as a line does, and its row marks the one about it.
        Slot::Folder(folder) => {
          let path = folder_path(folder);
          let mark = self.sub_of(&path).map_or(run("  ", Style::new()), |agent| {
            run("◆ ", Style::new().fg(if rests(agent) { t.muted } else { t.accent }))
          });
          let name = cut(&format!("{path}/"), room);
          let line = vec![mark, run(name.clone(), t.style(Role::Muted))];
          let taken = columns(&line, &name);
          return (line, taken);
        }
        Slot::File(at) => at,
      };
      let Some(one) = files.get(at) else { return (Vec::new(), 0..0) };
      let ground = (at == chosen).then_some(t.lifted);
      let on = |style: Style| ground.map_or(style, |bg| style.bg(bg));
      let (mark, color) = match one.state {
        Change::Added => ("A", t.added),
        Change::Modified => ("M", t.accent),
        Change::Deleted => ("D", t.danger),
        Change::Renamed => ("R", t.accent),
        Change::Untracked => ("U", t.added),
      };
      let name = one.path.rsplit_once('/').map_or(one.path.as_str(), |(_, name)| name);
      let counts = self.counts(one.added, one.removed).into_iter();
      let counts: Line = counts.map(|one| run(one.content, on(one.style))).collect();
      let used = 6 + counts.iter().map(|one| one.content.width()).sum::<usize>();
      let name = cut(name, room.saturating_sub(used));
      let left = vec![
        run(format!("  {mark} "), on(Style::new().fg(color))),
        run(name.clone(), on(t.style(Role::Prose))),
      ];
      let line = edged(color, ground, spread(left, counts, room, on(Style::new())));
      let taken = columns(&line, &name);
      (line, taken)
    };
    let mut rows: Vec<(Line, Range<usize>)> = slots(files).into_iter().map(row).collect();
    if rows.is_empty() {
      let says = match changes {
        None => "Reading the changes…",
        Some(one) if one.branch.is_none() => "No change, or no checkout of git here.",
        Some(_) => "No change since the last commit.",
      };
      rows.push((vec![run(format!("  {says}"), t.style(Role::Muted))], 0..0));
    }
    rows
  }

  /// The foot, as the row of hints: the keys of the review, each that its room holds, the close
  /// and the comment first, so a narrow window cuts no hint in its middle.
  fn review_foot(&self) -> Line {
    let all = [
      format!("{}{} file", self.key(Does::Up), self.key(Does::Down)),
      format!("{PREVIOUS} {NEXT} change"),
      format!("{}{} scroll", self.key(Does::PageUp), self.key(Does::PageDown)),
      format!("{} close", self.key(Does::Close)),
      "click a number to comment".to_owned(),
    ];
    let room = self.diff_width().saturating_sub(2);
    let mut kept = vec![true; all.len()];
    // The scroll goes first, then the change, then the file, as each has another way.
    for drop in [2, 1, 0] {
      let used: usize =
        all.iter().zip(&kept).filter(|one| *one.1).map(|one| one.0.width() + 3).sum();
      if used <= room {
        break;
      }
      if let Some(one) = kept.get_mut(drop) {
        *one = false;
      }
    }
    let shown: Vec<&str> =
      all.iter().zip(&kept).filter(|one| *one.1).map(|one| one.0.as_str()).collect();
    vec![run(format!("  {}", shown.join(" · ")), self.tokens.style(Role::Muted))]
  }

  /// The comment that he writes on a line of the file that the review reads: the row of the diff
  /// under which it stands, and its rows, the draft of the input on a band with the bar of the
  /// input, and the keys that send it and drop it.
  pub(crate) fn commenting(&self) -> Option<(u16, Vec<Line>)> {
    let shown = self.reviewing()?;
    let anchor = self.client.draft.anchor.as_ref()?;
    let Anchor { path, at: Where::Line { line, before, .. } } = anchor else { return None };
    if Some(path) != self.client.reviewed().map(|one| &one.path) {
      return None;
    }
    let rows = rows(&shown.diff, shown.split.then_some(!*before));
    let at = |one: &Diffed| one.as_ref().is_some_and(|one| one.0 == *line && one.1 == *before);
    let row = rows.iter().position(at)?;
    let t = &self.tokens;
    let (raised, width) = (Style::new().bg(t.raised), self.diff_width());
    let caret = run("▏", Style::new().fg(t.accent).bg(t.raised));
    let band = |text: Line| {
      let used = 2 + text.iter().map(|one| one.content.width()).sum::<usize>();
      let mut band = vec![run("┃ ", Style::new().fg(self.bar()).bg(t.raised))];
      band.extend(text);
      band.push(run(" ".repeat(width.saturating_sub(used)), raised));
      band
    };
    let draft = &self.client.draft.text;
    let mut lines: Vec<Line> = if draft.is_empty() {
      let says = format!("Comment on {}", shown_at(anchor));
      vec![band(vec![run(says, t.style(Role::Muted).bg(t.raised)), caret])]
    } else {
      let count = draft.split('\n').count();
      let prose = t.style(Role::Prose).bg(t.raised);
      let row = |(at, text): (usize, &str)| {
        let end = (at + 1 == count).then(|| caret.clone());
        band(iter::once(run(text.to_owned(), prose)).chain(end).collect())
      };
      draft.split('\n').enumerate().map(row).collect()
    };
    let (send, drop) = (self.key(Does::Send), self.key(Does::Close));
    let keys = format!("{send} sends it as a thread on this line · {drop} drops it");
    lines.push(band(vec![run(keys, t.style(Role::Muted).bg(t.raised))]));
    Some((u16::try_from(row + 1).ok()?, lines))
  }

  /// Whether a column of the window stands on the numbers of a line of the diff, or on the column
  /// of the marks before them: the numbers of each side in the split view.
  pub(crate) fn gutter_at(&self, x: u16) -> bool {
    self.reviewing().is_some_and(|shown| self.on_numbers(x, &shown.diff, shown.split))
  }

  /// Whether a column of the window stands on the numbers of a line of a diff, or on the column
  /// of the marks before them.
  fn on_numbers(&self, x: u16, diff: &str, split: bool) -> bool {
    let Some(column) = usize::from(x).checked_sub(1) else { return false };
    // The numbers stand with one cell before them and the sign after them, as `splits` counts.
    let numbers = diff.lines().count().to_string().len() + 3;
    let Some(at) = column.checked_sub(usize::from(MARKS)) else { return true };
    let half = self.diff_width() / 2;
    at < numbers || split && (half..half + numbers).contains(&at)
  }

  /// The lines that a change adds and removes, each in its color, and none of a count of zero.
  pub(crate) fn counts(&self, added: u32, removed: u32) -> Line {
    let t = &self.tokens;
    let added = (added > 0).then(|| run(format!("+{}", grouped(added)), Style::new().fg(t.added)));
    let removed =
      (removed > 0).then(|| run(format!("−{}", grouped(removed)), Style::new().fg(t.danger)));
    let gap = (added.is_some() && removed.is_some()).then(|| run(" ", Style::new()));
    added.into_iter().chain(gap).chain(removed).collect()
  }

  /// The columns of the diff: those that the list leaves, less the column of the marks and one
  /// before it, and two after it, so its band ends where the band of a thread ends.
  pub(crate) fn diff_width(&self) -> usize {
    usize::from(self.size.0.saturating_sub(self.beside() + 3 + MARKS))
  }

  /// Whether a diff stands with its old lines beside its new ones: only when it removes and adds,
  /// and each side holds its longest line beside its numbers with no cut.
  fn splits(&self, diff: &str) -> bool {
    let body = || diff.lines().filter(|one| !one.starts_with("+++") && !one.starts_with("---"));
    let changed = |sign: char| body().any(|one| one.starts_with(sign));
    let longest = body().map(|one| one.get(1..).unwrap_or_default().width()).max();
    let numbers = diff.lines().count().to_string().len();
    // A side holds the numbers with one cell before them and the sign after them.
    let side = longest.unwrap_or_default() + numbers + 3;
    changed('-') && changed('+') && 2 * side <= self.diff_width()
  }

  /// The line of the file that the review reads at a row of its diff, from its first row, in the
  /// column of a pointer: in the split view, the old file stands at the left and the new one at the
  /// right.
  pub(crate) fn anchor_at(&self, x: u16, row: usize) -> Option<Anchor> {
    let shown = self.reviewing()?;
    let path = self.client.reviewed()?.path.clone();
    let right = usize::from(x.checked_sub(1 + MARKS)?) >= self.diff_width() / 2;
    let rows = rows(&shown.diff, shown.split.then_some(right));
    let (line, before, quote) = rows.get(row)?.clone()?;
    Some(Anchor { path, at: Where::Line { line, before, quote } })
  }

  /// The rows of the part of the changes of the list while the review stands: its head, with the
  /// count of the changed files and the lines that they add and remove, then the changed files and
  /// their folders, up to half of the rows of the window around the file that he reads, and a blank
  /// row. The name of each takes a click.
  pub(crate) fn review_rows(&self) -> Vec<Piece> {
    let Some(review) = self.client.review.as_ref() else { return Vec::new() };
    let changes = self.client.changes(review.at, &review.folder);
    let files = changes.map(|one| &one.files[..]).unwrap_or_default();
    let chosen = |one: &Slot<'_>| matches!(one, Slot::File(at) if *at == review.chosen);
    let read = slots(files).iter().position(chosen).unwrap_or_default();
    let rows = self.review_files(review.chosen, changes);
    let most = usize::from(self.size.1 / 2).max(4);
    let first = read.saturating_sub(most / 2).min(rows.len().saturating_sub(most));
    let piece = |(place, (line, taken)): (usize, (Line, Range<usize>))| {
      (line, vec![(taken, Changing::File(place))])
    };
    let mut pieces = vec![(self.review_sums(changes), Vec::new())];
    pieces.extend(rows.into_iter().enumerate().skip(first).take(most).map(piece));
    pieces.push((Vec::new(), Vec::new()));
    pieces
  }

  /// A click on a changed file or folder of the review, by its place among them: a file is read,
  /// and a folder opens the sub thread about it, or turns the input to a message about it.
  pub(crate) fn slot_clicked(&mut self, place: usize) {
    let Some(review) = self.client.review.as_ref() else { return };
    let files = self.client.changes(review.at, &review.folder).map(|one| &one.files[..]);
    let slot = slots(files.unwrap_or_default()).get(place).copied();
    let folder = match slot {
      Some(Slot::File(at)) => {
        if let Some(review) = self.client.review.as_mut() {
          review.chosen = at;
        }
        return;
      }
      Some(Slot::Folder(folder)) => folder_path(folder),
      None => return,
    };
    self.client.review = None;
    match self.sub_of(&folder).map(|one| one.card.prompt.to_string()) {
      Some(sub) => self.open_agent(sub),
      None => self.client.draft.anchor = Some(Anchor { path: folder, at: Where::Folder }),
    }
  }

  /// The sub thread of the open thread that is about a folder.
  pub(crate) fn sub_of(&self, folder: &str) -> Option<&Agent> {
    let opened = self.client.thread.as_ref().map(Opened::root)?;
    let about = |one: &Anchor| one.at == Where::Folder && one.path == folder;
    opened.thread.agents.iter().find(|agent| agent.anchor.as_ref().is_some_and(about))
  }
}

/// The columns of the first run of a line that holds a text.
fn columns(line: &Line, text: &str) -> Range<usize> {
  let mut at = 0;
  for one in line {
    let wide = one.content.width();
    if *one.content == *text {
      return at..at + wide;
    }
    at += wide;
  }
  0..0
}

/// Where an anchor stands, as a row names it: the name of its file and its line, as `engine.rs:12`,
/// and a line before the change says so, or its folder, as `src/world/`.
pub(crate) fn shown_at(anchor: &Anchor) -> String {
  match &anchor.at {
    Where::Line { line, before, .. } => {
      let side = if *before { " before" } else { "" };
      format!("{}:{line}{side}", named(&anchor.path))
    }
    Where::Folder => format!("{}/", anchor.path),
  }
}

/// A line of a diff as a row shows it: its number in its file, whether that file is the one before
/// the change, and its text; none for a row that pads a side.
type Diffed = Option<(u64, bool, String)>;

/// The rows of the first file of a unified diff, as the diff of OpenTUI lays them out: each line of
/// each hunk in one column, or, for one side of the split view, the old file at the left and the
/// new file at the right, where each run of removed lines stands beside the added lines that
/// replace it, padded to the longer run.
fn rows(diff: &str, side: Option<bool>) -> Vec<Diffed> {
  let mut rows = Vec::new();
  let (mut old, mut new, mut run): (u64, u64, (Vec<Diffed>, Vec<Diffed>)) =
    (0, 0, Default::default());
  let flush = |rows: &mut Vec<Diffed>, run: &mut (Vec<Diffed>, Vec<Diffed>)| {
    let (removed, added) = mem::take(run);
    let count = removed.len().max(added.len());
    let kept = if side == Some(true) { added } else { removed };
    rows.extend(kept.into_iter().chain(iter::repeat(None)).take(count));
  };
  let mut hunks = false;
  for line in diff.lines() {
    if let Some(header) = line.strip_prefix("@@ ") {
      flush(&mut rows, &mut run);
      let start = |sign: char| {
        let part = header.split(' ').find_map(|one| one.strip_prefix(sign))?;
        part.split(',').next()?.parse::<u64>().ok()
      };
      (old, new, hunks) = (start('-').unwrap_or(1), start('+').unwrap_or(1), true);
      continue;
    }
    if !hunks || line.starts_with("diff ") || line.starts_with("--- ") || line.starts_with("+++ ") {
      if hunks && line.starts_with("diff ") {
        break;
      }
      continue;
    }
    let (kind, text) = line.split_at(line.len().min(1));
    match (kind, side) {
      ("-", None) => rows.push(Some((old, true, text.to_owned()))),
      ("+", None) => rows.push(Some((new, false, text.to_owned()))),
      ("-", Some(_)) => run.0.push(Some((old, true, text.to_owned()))),
      ("+", Some(_)) => run.1.push(Some((new, false, text.to_owned()))),
      ("\\", _) => continue,
      (_, Some(false)) => {
        flush(&mut rows, &mut run);
        rows.push(Some((old, true, text.to_owned())));
      }
      _ => {
        flush(&mut rows, &mut run);
        rows.push(Some((new, false, text.to_owned())));
      }
    }
    match kind {
      "-" => old += 1,
      "+" => new += 1,
      _ => (old, new) = (old + 1, new + 1),
    }
  }
  flush(&mut rows, &mut run);
  rows
}

/// A row of the files of a review: the folder of the files under it, or a file by its place among
/// the files.
#[derive(Clone, Copy)]
enum Slot<'a> {
  Folder(&'a str),
  File(usize),
}

/// The rows of the files of a review: each file under its folder, and each folder once, where it
/// changes, as the tree of the files of a review of GitHub. A file at the top stands under `./`
/// once a folder stood before it.
fn slots(files: &[Changed]) -> Vec<Slot<'_>> {
  let mut slots = Vec::new();
  let mut last = "";
  for (at, one) in files.iter().enumerate() {
    let folder = one.path.rsplit_once('/').map_or("", |(folder, _)| folder);
    if folder != last {
      slots.push(Slot::Folder(folder));
    }
    last = folder;
    slots.push(Slot::File(at));
  }
  slots
}

/// The path of a folder of a review in its project, `.` for the top.
fn folder_path(folder: &str) -> String {
  if folder.is_empty() { ".".to_owned() } else { folder.to_owned() }
}

/// The keys that move the diff to the change before and after the one at its top.
pub(crate) const PREVIOUS: &str = "[";
pub(crate) const NEXT: &str = "]";

/// The kind of the text of a file, by its extension, as the diff colors it.
fn kind(path: &str) -> Option<&'static str> {
  let suffix = path.rsplit_once('.')?.1;
  let kind = match suffix {
    "rs" => "rust",
    "py" | "pyi" => "python",
    "ts" | "tsx" => "typescript",
    "js" | "mjs" | "cjs" => "javascript",
    "md" => "markdown",
    "json" => "json",
    "toml" => "toml",
    "sh" => "bash",
    "zig" => "zig",
    _ => return None,
  };
  Some(kind)
}
