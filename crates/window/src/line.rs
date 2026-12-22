//! A row of text as its runs, and how a row fills its columns.

use std::{borrow::Cow, mem, ops::Range};

use crate::{
  cells::{Cells, characters},
  thread::columns,
};
use opentui::style::{Color, Span, Style};

/// A row of text, as its runs.
pub(crate) type Line = Vec<Span<'static>>;

/// One run of a row: a text that the program holds, as each mark and each blank of a row, takes no
/// copy. A run stays on its row: a control of a text of a life, as the end of a line or a tab,
/// would move the cursor of the terminal out of the block, so it is a blank here.
pub(crate) fn run(text: impl Into<Cow<'static, str>>, style: Style) -> Span<'static> {
  let text = text.into();
  let kept = !text.contains(char::is_control);
  Span::styled(if kept { text } else { text.replace(char::is_control, " ").into() }, style)
}

/// The newest words of a thought or a speech on one row, from the start of a word where one starts
/// in the room, and without splitting a grapheme.
pub(crate) fn latest(text: &str, room: usize) -> String {
  if room == 0 {
    return String::new();
  }
  let flat = text.split_whitespace().collect::<Vec<_>>().join(" ");
  let mut width = flat.width();
  if width <= room {
    return flat;
  }
  let mut start = 0;
  for (one, cells) in characters(&flat) {
    start += one.len();
    width = width.saturating_sub(cells);
    if width < room {
      break;
    }
  }
  let kept = flat.get(start..).unwrap_or_default();
  let whole = start > 0 && flat.get(..start).is_some_and(|before| before.ends_with(' '));
  let word = kept.split_once(' ').map(|one| one.1).filter(|one| !whole && !one.is_empty());
  format!("…{}", word.unwrap_or(kept).trim_start())
}

/// A text cut to a count of columns, with a mark that says so. The cut falls between two words
/// when a word stands before the one that it would split: the blank that pads the start of a text
/// stands before no word.
pub(crate) fn cut(text: &str, room: usize) -> String {
  if text.width() <= room {
    return text.to_owned();
  }
  let (mut kept, mut used) = (String::new(), 1);
  for (one, wide) in characters(text) {
    used += wide;
    if used > room {
      break;
    }
    kept.push_str(one);
  }
  let split = !text.get(kept.len()..).unwrap_or_default().starts_with(' ');
  let pad = kept.len() - kept.trim_start().len();
  let kept = match kept.get(pad..).unwrap_or_default().rfind(' ') {
    Some(at) if split => kept.get(..pad + at).unwrap_or(&kept),
    _ => kept.as_str(),
  };
  // A separator that the cut leaves at the end goes with the word after it.
  kept.trim_end_matches([' ', '·']).to_owned() + "…"
}

/// A row of a count of columns: the runs of its left, of which the one that crosses its room gives
/// way and those after it go, then the runs of its right at its end, two columns after the left at
/// least.
pub(crate) fn spread(mut left: Line, right: Line, room: usize, fill: Style) -> Line {
  let wide = |line: &Line| line.iter().map(|span| span.content.width()).sum::<usize>();
  let taken = match wide(&right) {
    0 => 0,
    wide => wide + 2,
  };
  let free = room.saturating_sub(taken);
  let (mut used, mut kept) = (0, 0);
  for one in &mut left {
    if used >= free && !one.content.is_empty() {
      break;
    }
    kept += 1;
    let width = one.content.width();
    if used + width <= free {
      used += width;
    } else {
      // The run that gave way ends the left.
      one.content = Cow::Owned(cut(&one.content, free - used));
      used = free;
    }
  }
  left.truncate(kept);
  let used = wide(&left) + wide(&right);
  left.push(run(blank(room.saturating_sub(used)), fill));
  left.extend(right);
  left
}

/// A text of blanks as wide as a count of columns: a part of one text that the program holds, as
/// wide as a row of the widest terminal, else a copy.
pub(crate) fn blank(columns: usize) -> Cow<'static, str> {
  const BLANKS: &str = match str::from_utf8(&[b' '; 512]) {
    Ok(blanks) => blanks,
    Err(_) => "",
  };
  BLANKS.get(..columns).map_or_else(|| Cow::Owned(" ".repeat(columns)), Cow::Borrowed)
}

/// The columns before the text of a box that a bar in a hue marks, a message of the operator or
/// the input: the margin of the feed, the bar, and one blank column of the ground of the box.
pub(crate) const BARRED: usize = 4;

/// The left of a row of a box that a bar in a hue marks: the margin of the feed, so the bar stands
/// in the column where each other box of the feed starts, the bar, and one blank column.
pub(crate) fn barred(hue: Color, ground: Color) -> Line {
  let ground = Style::new().bg(ground);
  vec![run("  ", Style::new()), run("┃", ground.fg(hue)), run(" ", ground)]
}

/// A line in a box of a count of columns on a ground: one column of the ground on each side, and
/// each run on the ground.
pub(crate) fn boxed(line: Line, room: usize, ground: Color) -> Line {
  let fill = Style::new().bg(ground);
  let inside = line.into_iter().map(|one| run(one.content, one.style.bg(ground))).collect();
  let mut boxed = vec![run(" ", fill)];
  boxed.extend(spread(inside, Vec::new(), room.saturating_sub(2), fill));
  boxed.push(run(" ", fill));
  boxed
}

/// A text as lines of a count of columns at most, broken between words and where the text breaks
/// its own lines. A word wider than a line, as a path, breaks where the line ends.
pub(crate) fn wrapped(text: &str, room: usize) -> Vec<String> {
  let mut lines = Vec::new();
  wrap(text, room, |line| lines.push(line.to_owned()));
  lines
}

/// How many lines [`wrapped`] gives, with no line made.
pub(crate) fn rows_of(text: &str, room: usize) -> usize {
  let mut rows = 0;
  wrap(text, room, |_| rows += 1);
  rows
}

/// A text wrapped to a count of columns at most, on as few rows as [`wrapped`] gives and each as
/// near the others as it can, so no word stands alone on its last row.
pub(crate) fn balanced(text: &str, room: usize) -> Vec<String> {
  let rows = rows_of(text, room);
  let least = (1..=room).rev().take_while(|one| rows_of(text, *one) == rows).last();
  wrapped(text, least.unwrap_or(room))
}

/// Each line of a text wrapped as [`wrapped`] says, in order, as the part of the text that it
/// holds: the words of a line and the one blank between each two stand in the text as they do in
/// the line. A word wider than a line breaks into parts of the room, each of one character at
/// least, and its last part goes on as the line that the next word may join.
fn wrap<'a>(text: &'a str, room: usize, mut line: impl FnMut(&'a str)) {
  for one in text.strip_suffix('\n').unwrap_or(text).split('\n') {
    wrap_one(one, room, &mut line);
  }
}

/// The one line of a text that [`wrap`] wraps.
fn wrap_one<'a>(text: &'a str, room: usize, line: &mut impl FnMut(&'a str)) {
  let part = |range: Range<usize>| text.get(range).unwrap_or_default();
  let (mut last, mut start): (Option<Range<usize>>, usize) = (None, 0);
  for word in text.split(' ') {
    let end = start + word.len();
    last = match last {
      Some(was) if part(was.clone()).width() + 1 + word.width() <= room => Some(was.start..end),
      Some(was) => {
        line(part(was));
        Some(start..end)
      }
      None => Some(start..end),
    };
    if let Some(wide) = last.clone().filter(|one| part(one.clone()).width() > room) {
      let (mut from, mut at, mut used) = (wide.start, wide.start, 0);
      for (one, cells) in characters(part(wide.clone())) {
        if at > from && used + cells > room {
          line(part(from..at));
          (from, used) = (at, 0);
        }
        (at, used) = (at + one.len(), used + cells);
      }
      last = Some(from..wide.end);
    }
    start = end + 1;
  }
  if let Some(was) = last {
    line(part(was));
  }
}

/// The runs of a line of code cut to a count of columns: a cut line ends with `…+` and the count of
/// the characters that it hides, in a muted look, at the last column where the count leaves it.
pub(crate) fn clipped(line: Line, room: usize, muted: Style) -> Line {
  if line.iter().map(|one| one.content.width()).sum::<usize>() <= room {
    return line;
  }
  let chars: usize = line.iter().map(|one| one.content.chars().count()).sum();
  // The mark takes the room of the count of all the characters first, then of the count that it
  // hides, which has as many digits or fewer, so the cut ends at the column of the room.
  let mut mark = format!("…+{chars}").width();
  loop {
    let (out, kept) = kept(&line, room.saturating_sub(mark));
    let hidden = format!("…+{}", chars - kept);
    if hidden.width() == mark {
      return out.into_iter().chain([run(hidden, muted)]).collect();
    }
    mark = hidden.width();
  }
}

/// The runs of a line that fit a count of columns, and how many characters they keep. A cut never
/// ends on blanks, so the mark after it stands right after what it kept.
fn kept(line: &Line, room: usize) -> (Line, usize) {
  let (mut out, mut kept, mut left) = (Vec::new(), 0, room);
  for one in line {
    let fits = |(_, wide): &(&str, usize)| {
      let fits = *wide <= left;
      left = if fits { left - wide } else { 0 };
      fits
    };
    let part: String = characters(&one.content).take_while(fits).map(|(one, _)| one).collect();
    let whole = part.len() == one.content.len();
    kept += part.chars().count();
    out.push(run(part, one.style));
    if !whole {
      break;
    }
  }
  if let Some(last) = out.pop() {
    let trimmed = last.content.trim_end();
    kept -= last.content.chars().count() - trimmed.chars().count();
    out.push(run(trimmed.to_owned(), last.style));
  }
  (out, kept)
}

/// A line whose columns of a range take a style of their own, as a link under the pointer: the
/// runs that the range cuts split at its edges.
pub(crate) fn styled(line: Line, range: &Range<usize>, style: impl Fn(Style) -> Style) -> Line {
  let mut out: Line = Vec::new();
  let mut column = 0;
  for one in line {
    let mut part = (String::new(), None);
    for (character, wide) in characters(&one.content) {
      let inside = range.contains(&column);
      if part.1.is_some_and(|was| was != inside) {
        let (text, was) = mem::take(&mut part);
        out.push(run(text, if was == Some(true) { style(one.style) } else { one.style }));
      }
      part.0.push_str(character);
      part.1 = Some(inside);
      column += wide;
    }
    if let (text, Some(inside)) = part {
      out.push(run(text, if inside { style(one.style) } else { one.style }));
    }
  }
  out
}

/// The column of the mark that says how many characters a cut line lost, as `clipped` writes it.
pub(crate) fn marked(line: &Line) -> Option<Range<usize>> {
  let mut marks = columns(line).into_iter().zip(line);
  marks.rfind(|(_, one)| one.content.starts_with("…+")).map(|(at, _)| at)
}

/// A line as rows of a count of columns at most, each run in its style and with its link. A row
/// breaks after the last blank that it holds, else where it is full, as a text wraps.
pub(crate) fn sliced(line: &[Span<'static>], room: usize) -> Vec<Line> {
  let cells = line
    .iter()
    .flat_map(|one| characters(&one.content).map(move |(character, wide)| (character, wide, one)));
  let wide = |row: &[(&str, usize, &Span<'static>)]| -> usize { row.iter().map(|one| one.1).sum() };
  let (mut rows, mut row) = (Vec::new(), Vec::new());
  for cell in cells {
    if wide(&row) + cell.1 > room && !row.is_empty() {
      let blank = row.iter().rposition(|one| one.0 == " ").filter(|at| *at + 1 < row.len());
      let rest = blank.map_or_else(Vec::new, |at| row.split_off(at + 1));
      rows.push(mem::replace(&mut row, rest));
    }
    row.push(cell);
  }
  rows.push(row);
  let runs = |row: Vec<(&str, usize, &Span<'static>)>| {
    let mut line: Line = Vec::new();
    for (character, _, one) in row {
      match line.last_mut() {
        Some(last) if last.style == one.style && last.link == one.link => {
          last.content.to_mut().push_str(character);
        }
        _ => {
          let content = Cow::Owned(character.to_owned());
          line.push(Span { content, style: one.style, link: one.link.clone() });
        }
      }
    }
    line
  };
  rows.into_iter().map(runs).collect()
}

/// A text with its first letter in upper case.
pub(crate) fn capital(text: &str) -> String {
  let mut chars = text.chars();
  chars.next().map(|first| first.to_uppercase().chain(chars).collect()).unwrap_or_default()
}

/// A row of a list between its two edges. The chosen row stands on a ground with a bar at its left,
/// in the right half of a column: the ground takes one column on each side of its text and the
/// left half of the column after it, so the row stands as far from each side of the list, and its
/// text as far from each side of the row. A row on no ground stands two columns in.
pub(crate) fn edged(bar: Color, ground: Option<Color>, line: Line) -> Line {
  let Some(ground) = ground else {
    let mut row = vec![run("  ", Style::new())];
    row.extend(line);
    return row;
  };
  let edge = || run(" ", Style::new().bg(ground));
  let mut row = vec![run("▐", Style::new().fg(bar)), edge()];
  row.extend(line);
  row.extend([edge(), run("▌", Style::new().fg(ground))]);
  row
}
