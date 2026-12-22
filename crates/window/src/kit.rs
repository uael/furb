//! The views of the kits as the window draws them, of its window parts and of the life of the open
//! thread: each tree that a skill serves, in the slot that the tree names and in the closed set of
//! nodes of the protocol. The footer stands under the dock of the agents and over the input, the
//! sidebar at the foot of the list, a screen in place of the feed and an overlay over its last
//! rows. A button and the label of a hold take a press, and an input takes the input of the
//! window, whose next send goes to that node.

use std::{mem, rc::Rc};

use crate::cells::Cells;
use furb_client::{View, ViewControl};
use furb_host::protocol::{Axis, Node, Run, Shape, Slot, Tone};
use opentui::style::{Color, Span, Style};

use crate::{
  keys::Does,
  line::{Line, blank, run, spread},
  model::Model,
  pick::Pick,
  thread::{Click, Row, columns},
  tokens::{Loader, Role},
};

/// The cells of the bar of a progress.
const BAR: u32 = 20;

/// The fewest cells of the buttons and the inputs of a column of a view.
const FIELD: usize = 40;

/// What Enter does in an input of a view: it gives its text to the view.
const SUBMIT: &str = "send";

impl Model {
  /// The settings on the group of the keys of a kit, as a view of the kit asks by an open of
  /// `settings://<kit>`, which open first when they do not show.
  pub(crate) fn configure(&mut self, kit: String) {
    if self.picker.as_ref().is_none_or(|one| one.of != Pick::Settings) {
      self.pick(Pick::Settings);
    }
    self.tabbed(kit);
  }

  /// The rows of the views of the footer, which takes each view whose slot the window gives no
  /// place of its own: each tree that draws a row after a blank row of its own, and a blank row
  /// under the last, so no view touches the input; none while no view shows there.
  pub(crate) fn kit_rows(&self) -> Vec<Row> {
    // A view stands in the margins of the feed, from the column of the bars of the messages and
    // of the input to the edge of their boxes.
    let room = self.wide().saturating_sub(2 * MARGIN);
    let mut rows = Vec::new();
    let apart = |one: &View| matches!(one.slot, Slot::Sidebar | Slot::Screen | Slot::Overlay);
    for view in self.client.shown_views().iter().filter(|one| !apart(one)) {
      let drawn = self.view_rows(view, room);
      if !drawn.is_empty() {
        rows.push(Row::default());
        rows.extend(drawn.into_iter().map(inset));
      }
    }
    // While the keys reach a control, the row under the views says which keys move and use it,
    // in the column of the text of the views.
    if self.client.view_over().is_none() && self.client.aimed_control().is_some() {
      if rows.is_empty() {
        rows.push(Row::default());
      }
      rows.push(inset(self.keys_row(false, "back to the input")));
    }
    if !rows.is_empty() {
      rows.push(Row::default());
    }
    rows
  }

  /// The rows of the tree of a view in a count of columns.
  fn view_rows(&self, view: &View, room: usize) -> Vec<Row> {
    view.tree.as_ref().map(|tree| self.node_rows(view, tree, room)).unwrap_or_default()
  }

  /// Whether a mark of a view that shows moves.
  pub(crate) fn views_move(&self) -> bool {
    let moves =
      |one: &View| self.view_rows(one, self.wide()).iter().any(|row| !row.loaders.is_empty());
    self.client.shown_views().iter().any(moves)
  }

  /// The keys that a control of a view takes while they reach one, that scroll a view with more
  /// rows than its place, and that closes it or goes back, which a click does too.
  fn keys_row(&self, scrolls: bool, close: &str) -> Row {
    let pair = |keys: [Does; 2]| keys.map(|one| self.key(one)).concat();
    let mut said = String::new();
    if self.client.aimed_control().is_some() {
      let (moves, send) = (pair([Does::Up, Does::Down]), self.key(Does::Send));
      said = format!("{moves} move · {send} use · ");
    }
    if scrolls {
      said = format!("{said}{} scroll · ", pair([Does::PageUp, Does::PageDown]));
    }
    let (muted, start) = (self.tokens.style(Role::Muted), said.width());
    let close = format!("{} {close}", self.key(Does::Close));
    let hot = vec![(start..start + close.width(), Some(Click::Key(Does::Close)))];
    Row { hot, ..Row::of(vec![run(said, muted), run(close, muted)]) }
  }

  /// The views of the sidebar, each a section over a blank row, in the columns of the box of the
  /// context: none while the list hides, and at most half of the rows of the window, so the cards
  /// keep theirs.
  pub(crate) fn side_rows(&self) -> Vec<Row> {
    let mut rows = Vec::new();
    let inner = usize::from(self.list_width()) - 3;
    let views = self.client.shown_views();
    for view in views.iter().filter(|one| self.listed() && one.slot == Slot::Sidebar) {
      let drawn = self.view_rows(view, inner);
      if drawn.is_empty() {
        continue;
      }
      rows.extend(drawn.into_iter().map(|mut row| {
        // The list draws no loader of its own, so its row shows the mark as it stands now.
        for (x, loader) in mem::take(&mut row.loaders) {
          let at = columns(&row.line).iter().position(|one| one.start == x);
          if let Some(one) = at.and_then(|at| row.line.get_mut(at)) {
            one.content = loader.frame(self.client.moved).into();
          }
        }
        row.line = spread(row.line, Vec::new(), inner, Style::new());
        row.shifted(1).with_head(vec![run(" ", Style::new())])
      }));
      rows.push(Row::default());
    }
    rows.truncate(usize::from(self.size.1) / 2);
    // The box of the context stands under the last section while a thread is open, and the edge of
    // the window while none is.
    if self.client.thread.is_none() {
      rows.pop();
    }
    rows
  }

  /// A click on a row of the views of the sidebar, where the pointer stands.
  pub(crate) fn side_clicked(&mut self, at: usize) {
    let column = self.pointer.and_then(|(x, _)| self.list_column(x));
    let click = column.and_then(|x| self.side_rows().get(at)?.click(x));
    if let Some(click) = click {
      self.clicked_on(click);
    }
  }

  /// The views over the feed laid on its rows, from a row on: a screen in place of them all, then
  /// an overlay over the last of them. An image that a view would cover in part does not draw.
  pub(crate) fn lay_views(&self, rows: &mut Vec<Rc<Row>>, from: usize) {
    for slot in [Slot::Screen, Slot::Overlay] {
      let Some(view) = self.client.view_in(&slot) else { continue };
      let over = self.over_rows(&view, rows.len().saturating_sub(from));
      let at = rows.len().saturating_sub(over.len()).max(from);
      rows.truncate(at);
      cut_pictures(rows, at);
      rows.extend(over.into_iter().map(Rc::new));
    }
  }

  /// The rows of a view over the feed, those that show of its tree between the edges of its place,
  /// with its keys at its foot: a screen fills a count of rows on the ground of the feed, and an
  /// overlay takes those that it needs on the raised ground of a box.
  fn over_rows(&self, view: &View, room: usize) -> Vec<Row> {
    let (all, top, fits) = self.over_shown(view, room);
    let scrolls = all.len() > fits;
    let close = if self.client.filled.is_some() { "back to the view" } else { "close" };
    let mut rows = vec![Row::default()];
    rows.extend(all.into_iter().skip(top).take(fits));
    if view.slot == Slot::Screen {
      rows.resize(fits + 1, Row::default());
    }
    rows.extend([Row::default(), self.keys_row(scrolls, close), Row::default()]);
    if view.slot == Slot::Screen {
      return rows.into_iter().map(inset).collect();
    }
    let room = self.wide().saturating_sub(4 * MARGIN);
    let boxed = rows.into_iter().map(|row| grounded(row, room, self.tokens.raised));
    [Row::default()].into_iter().chain(boxed).chain([Row::default()]).collect()
  }

  /// Each row of a view over the feed, the first that shows, and how many show in a count of rows.
  fn over_shown(&self, view: &View, room: usize) -> (Vec<Row>, usize, usize) {
    let (margins, edges) = if view.slot == Slot::Screen { (2, 4) } else { (4, 6) };
    let rows = self.view_rows(view, self.wide().saturating_sub(margins * MARGIN));
    let fits = room.saturating_sub(edges);
    let top = if self.view_top.0 == view.viewer { self.view_top.1 } else { 0 };
    let top = top.min(rows.len().saturating_sub(fits));
    (rows, top, fits)
  }

  /// The view over the feed moved by a count of rows: whether one takes the scroll, as a screen
  /// does, and an overlay with more rows than its place.
  pub(crate) fn scroll_view(&mut self, by: isize) -> bool {
    self.view_moved(|top, _, _| top.saturating_add_signed(by))
  }

  /// The view over the feed moved to the row that `to` gives from its first row that shows, how
  /// many show and each of its rows.
  fn view_moved(&mut self, to: impl FnOnce(usize, usize, &[Row]) -> usize) -> bool {
    let Some(view) = self.client.view_over() else { return false };
    let dock = self.laying(|model, kept| model.feed(kept).map_or(0, |mut feed| feed.dock().len()));
    // The home keeps one blank row under its rows, which the feed does not.
    let home = usize::from(self.client.thread.is_none());
    let (rows, top, fits) = self.over_shown(&view, self.feed_room(dock).saturating_sub(home));
    let most = rows.len().saturating_sub(fits);
    self.view_top = (view.viewer, to(top, fits, &rows).min(most));
    most > 0 || view.slot == Slot::Screen
  }

  /// The keys moved among the controls of the views, with the row of the one that they reach in
  /// sight.
  pub(crate) fn step_view(&mut self, by: isize) {
    self.client.step_control(by);
    self.show_aimed();
  }

  /// The row of the control that the keys reach in sight: a view over the feed scrolls to it, and
  /// the list shows for a view of the sidebar.
  fn show_aimed(&mut self) {
    let Some(aimed) = self.client.aimed_control() else { return };
    let side = |one: &View| one.viewer == aimed.viewer && one.slot == Slot::Sidebar;
    if !self.listed() && self.client.shown_views().iter().any(side) {
      self.toggle();
    }
    self.view_moved(|top, fits, rows| {
      let at = rows.iter().position(|row| row.holds(&aimed)).unwrap_or(top);
      top.max((at + 1).saturating_sub(fits)).min(at)
    });
  }

  /// Whether the keys reach a node of a view.
  fn reached(&self, view: &View, node: &Node) -> bool {
    let aimed = self.client.aimed_control();
    aimed.is_some_and(|one| one.viewer == view.viewer && one.node == node.id)
  }

  /// The views that he closed shown again, or the keys turned to the controls of the views, or
  /// back to the input, and said when no view shows.
  pub(crate) fn reach_views(&mut self) {
    if self.client.aim_controls() {
      self.show_aimed();
    } else if self.client.controls().is_empty() {
      self.client.notice = Some("No view shows here.".to_owned());
    }
  }

  /// The rows of one node of a view in a count of columns.
  fn node_rows(&self, view: &View, node: &Node, room: usize) -> Vec<Row> {
    let t = &self.tokens;
    let (prose, muted) = (t.style(Role::Prose), t.style(Role::Muted));
    match &node.shape {
      Shape::Box { axis, gap, border, children } => {
        let inner = if *border { room.saturating_sub(2) } else { room };
        let rows = match axis {
          Axis::Column => under(self.column(view, children, inner), usize::from(*gap)),
          Axis::Row => {
            let parts: Vec<Vec<Row>> =
              children.iter().map(|child| self.node_rows(view, child, inner)).collect();
            beside(&parts, usize::from(*gap))
          }
        };
        if *border { self.bordered(rows) } else { rows }
      }
      Shape::Text { runs } => vec![Row::of(runs.iter().map(|one| self.toned(one)).collect())],
      Shape::List { items } => items
        .iter()
        .flat_map(|item| {
          let rows = self.node_rows(view, item, room.saturating_sub(2));
          rows.into_iter().enumerate().map(|(at, row)| {
            let mark = if at == 0 { "• " } else { "  " };
            row.shifted(2).with_head(vec![run(mark, muted)])
          })
        })
        .collect(),
      Shape::Table { header, rows } => self.table(view, (header, rows), room),
      Shape::Input { value, hint, inert } => {
        vec![self.view_input((view, node), (value, hint, *inert), 0)]
      }
      Shape::Button { label, inert } => vec![self.button((view, node), (label, *inert), 0)],
      // The node shows the key that it takes before its label, and the label takes the click.
      Shape::Hold { label, inert } => {
        let style = if *inert { muted } else { prose };
        let key = "hold ␣ ";
        let line = vec![run(key, muted), run(label.clone(), style)];
        let press = Click::Press { viewer: view.viewer.clone(), node: node.id.clone() };
        let hot = (!inert).then(|| (key.width()..key.width() + label.width(), Some(press)));
        vec![Row { hot: hot.into_iter().collect(), ..Row::of(line) }]
      }
      // A slash offers the command, so it takes no row.
      Shape::Command { .. } => Vec::new(),
      // A share that is not known moves as a model that writes does, while its work runs.
      Shape::Progress { done: None } => {
        let (accent, muted) = (Style::new().fg(self.tokens.accent), self.tokens.style(Role::Muted));
        let line = vec![
          run(Loader::Model.frames().first().copied().unwrap_or_default(), accent),
          run(" working", muted),
        ];
        vec![Row { loaders: vec![(0, Loader::Model)], ..Row::of(line) }]
      }
      Shape::Progress { done } => vec![Row::of(self.progress(*done))],
      Shape::Code { text, .. } | Shape::Markdown { text } => {
        text.lines().map(|line| Row::of(vec![run(line.to_owned(), prose)])).collect()
      }
      Shape::Diff { text } => text.lines().map(|line| Row::of(vec![self.diffed(line)])).collect(),
    }
  }

  /// The rows of the children of a column, whose buttons and inputs take one width: the widest
  /// row of the column, at least [`FIELD`] cells, within its room, as the rows of a list do.
  fn column(&self, view: &View, children: &[Node], room: usize) -> Vec<Vec<Row>> {
    let parts: Vec<Vec<Row>> =
      children.iter().map(|child| self.node_rows(view, child, room)).collect();
    let widest = parts.iter().flatten().map(Row::width).max().unwrap_or_default();
    let wide = widest.max(FIELD).min(room);
    let one = |(child, part): (&Node, Vec<Row>)| match &child.shape {
      Shape::Button { label, inert } => vec![self.button((view, child), (label, *inert), wide)],
      Shape::Input { value, hint, inert } => {
        vec![self.view_input((view, child), (value, hint, *inert), wide)]
      }
      _ => part,
    };
    children.iter().zip(parts).map(one).collect()
  }

  /// The row of a button of a view, as wide as its label or as a width that it fills. A click
  /// presses it.
  fn button(&self, (view, node): (&View, &Node), (label, inert): (&str, bool), wide: usize) -> Row {
    let t = &self.tokens;
    let style = match (inert, self.reached(view, node)) {
      (true, _) => t.style(Role::Muted),
      (false, true) => t.style(Role::Button).fg(t.accent).bold(),
      (false, false) => t.style(Role::Button),
    };
    let text = format!(" {label} ");
    let pad = wide.saturating_sub(text.width());
    let line = vec![run(format!("{text}{}", " ".repeat(pad)), style)];
    let press = Click::Press { viewer: view.viewer.clone(), node: node.id.clone() };
    // The label takes the click, and not the row that a column pads it to.
    let hot = (!inert).then(|| (0..text.width(), Some(press)));
    Row { hot: hot.into_iter().collect(), ..Row::of(line) }
  }

  /// The row of an input of a view: its value, or its hint while it holds none, then what Enter
  /// does there, on the ground of a field as wide as its text or as a width that it fills, in the
  /// accent while the input of the window fills it. A click there turns the input of the window
  /// to it.
  fn view_input(
    &self,
    (view, node): (&View, &Node),
    (value, hint, inert): (&str, &Option<String>, bool),
    wide: usize,
  ) -> Row {
    let t = &self.tokens;
    let filled = self.client.filled.as_ref();
    let filled = filled.is_some_and(|one| one.viewer == view.viewer && one.node == node.id)
      || self.reached(view, node);
    let ground = Style::new().bg(t.panel);
    let (text, style) = match hint {
      Some(hint) if value.is_empty() => (hint.clone(), t.style(Role::Muted)),
      _ => (value.to_owned(), t.style(Role::Prose)),
    };
    let enter = if inert { String::new() } else { format!("{} {SUBMIT}", self.key(Does::Send)) };
    let pad = wide.saturating_sub(text.width() + enter.width() + 3);
    let edge = Style::new().fg(if filled { t.accent } else { t.border }).bg(t.panel);
    let line = vec![
      run("▎", edge),
      run(format!("{text}{}", " ".repeat(pad + 1)), style.bg(t.panel)),
      run(enter, t.style(Role::Muted).bg(t.panel)),
      run(" ", ground),
    ];
    let (viewer, node, value) = (view.viewer.clone(), node.id.clone(), value.to_owned());
    if inert { Row::of(line) } else { Row::clicked(line, Click::Fill { viewer, node, value }) }
  }

  /// The bar of a progress: the share done in the accent, the rest faint, and the percent; or the
  /// whole bar faint while the share is not known.
  fn progress(&self, done: Option<f64>) -> Line {
    let t = &self.tokens;
    let muted = t.style(Role::Muted);
    let all = usize::try_from(BAR).unwrap_or_default();
    let Some(done) = done else {
      return vec![run("━".repeat(all), Style::new().fg(t.border)), run(" …", muted)];
    };
    let cells = (0..BAR).filter(|cell| f64::from(*cell) + 0.5 <= done * f64::from(BAR)).count();
    let rest = all.saturating_sub(cells);
    vec![
      run("━".repeat(cells), Style::new().fg(t.accent)),
      run("━".repeat(rest), Style::new().fg(t.border)),
      run(format!(" {:.0}%", done.clamp(0.0, 1.0) * 100.0), muted),
    ]
  }

  /// A line of a diff of a view, in the color of what it does.
  fn diffed(&self, line: &str) -> Span<'static> {
    let t = &self.tokens;
    let color = match line.as_bytes().first() {
      Some(b'+') => t.added,
      Some(b'-') => t.danger,
      _ => t.muted,
    };
    run(line.to_owned(), Style::new().fg(color))
  }

  /// A run of a text of a view in the color of its tone.
  fn toned(&self, one: &Run) -> Span<'static> {
    let t = &self.tokens;
    let color = match one.tone {
      Tone::Text => t.text,
      Tone::Muted => t.muted,
      Tone::Faint => t.border,
      Tone::Accent => t.accent,
      Tone::Success => t.added,
      Tone::Warning => t.attention,
      Tone::Danger => t.danger,
    };
    run(one.text.clone(), Style::new().fg(color))
  }

  /// The rows of a box with a border: a bar at the left of each of its rows.
  fn bordered(&self, rows: Vec<Row>) -> Vec<Row> {
    let edge = Style::new().fg(self.tokens.border);
    rows.into_iter().map(|row| row.shifted(2).with_head(vec![run("│ ", edge)])).collect()
  }

  /// The rows of a table: its header, muted, then each row with its cells in columns as wide as
  /// the widest cell of each, each cell its first row.
  fn table(&self, view: &View, (header, rows): (&[String], &[Vec<Node>]), room: usize) -> Vec<Row> {
    let muted = self.tokens.style(Role::Muted);
    let cells: Vec<Vec<Row>> = rows
      .iter()
      .map(|cells| {
        let first = |cell: &Node| self.node_rows(view, cell, room).into_iter().next();
        cells.iter().map(|cell| first(cell).unwrap_or_default()).collect()
      })
      .collect();
    let head: Vec<Row> = header.iter().map(|one| Row::of(vec![run(one.clone(), muted)])).collect();
    let all = [head].into_iter().chain(cells).filter(|row| !row.is_empty());
    let all: Vec<Vec<Row>> = all.collect();
    let columns = all.iter().map(Vec::len).max().unwrap_or_default();
    let widths: Vec<usize> = (0..columns)
      .map(|at| all.iter().filter_map(|row| row.get(at)).map(Row::width).max().unwrap_or_default())
      .collect();
    all
      .into_iter()
      .map(|cells| {
        let (mut row, mut column) = (Row::default(), 0);
        for (at, cell) in cells.into_iter().enumerate() {
          row = row.at(column, cell);
          column += widths.get(at).copied().unwrap_or_default() + 2;
        }
        row
      })
      .collect()
  }
}

/// Parts laid out one under the other, with a gap of blank rows between.
fn under(parts: Vec<Vec<Row>>, gap: usize) -> Vec<Row> {
  let mut rows = Vec::new();
  for (at, part) in parts.into_iter().enumerate() {
    if at > 0 {
      rows.extend((0..gap).map(|_| Row::default()));
    }
    rows.extend(part);
  }
  rows
}

/// Parts laid out side by side, each in a column as wide as its widest row, with a gap between.
fn beside(parts: &[Vec<Row>], gap: usize) -> Vec<Row> {
  let height = parts.iter().map(Vec::len).max().unwrap_or_default();
  let widths: Vec<usize> =
    parts.iter().map(|rows| rows.iter().map(Row::width).max().unwrap_or_default()).collect();
  (0..height)
    .map(|y| {
      let (mut row, mut column) = (Row::default(), 0);
      for (part, width) in parts.iter().zip(&widths) {
        row = row.at(column, part.get(y).cloned().unwrap_or_default());
        column += width + gap;
      }
      row
    })
    .collect()
}

/// The columns of a line.
fn wide(line: &Line) -> usize {
  line.iter().map(|span| span.content.width()).sum()
}

/// The images among some rows that would draw past a row, each left blank, since an image cannot
/// draw a part of itself.
pub(crate) fn cut_pictures(rows: &mut [Rc<Row>], bottom: usize) {
  for (y, row) in rows.iter_mut().enumerate() {
    if row.picture.as_ref().is_some_and(|one| y + usize::from(one.high) > bottom) {
      Rc::make_mut(row).picture = None;
    }
  }
}

/// A row of an overlay, cut and filled to a count of columns on the ground of its box, which
/// stands in the margins of the feed with as many columns of the ground at each side.
fn grounded(mut row: Row, room: usize, ground: Color) -> Row {
  row.line = spread(row.line, Vec::new(), room, Style::new());
  let mut row = inset(row);
  row.line.push(run(blank(MARGIN), Style::new()));
  for one in &mut row.line {
    if one.style.bg.is_none() {
      one.style = one.style.bg(ground);
    }
  }
  inset(row)
}

impl Row {
  /// Whether the row draws a control of a view.
  fn holds(&self, control: &ViewControl) -> bool {
    self.hot.iter().any(|hot| match &hot.1 {
      Some(Click::Press { viewer, node } | Click::Fill { viewer, node, .. }) => {
        (viewer, node) == (&control.viewer, &control.node)
      }
      _ => false,
    })
  }

  /// The columns of the row.
  pub(crate) fn width(&self) -> usize {
    wide(&self.line)
  }

  /// The row with its hot columns moved right by a count of columns, as a head of that width
  /// will stand before it.
  pub(crate) fn shifted(mut self, by: usize) -> Self {
    for hot in &mut self.hot {
      hot.0 = hot.0.start + by..hot.0.end + by;
    }
    for loader in &mut self.loaders {
      loader.0 += by;
    }
    self
  }

  /// The row after a head of runs, whose columns the hot columns already count.
  fn with_head(mut self, head: Line) -> Self {
    let mut line = head;
    line.append(&mut self.line);
    self.line = line;
    self
  }

  /// The row with another row placed at a column, after blanks up to it.
  fn at(mut self, column: usize, next: Self) -> Self {
    let pad = column.saturating_sub(self.width());
    self.line.push(run(" ".repeat(pad), Style::new()));
    let next = next.shifted(self.width());
    self.line.extend(next.line);
    self.hot.extend(next.hot);
    self.loaders.extend(next.loaders);
    self
  }
}

/// The columns of each margin of the feed, left and right of its boxes.
const MARGIN: usize = 2;

/// A row of a view moved into the left margin of the feed, with the columns that take a click.
fn inset(row: Row) -> Row {
  row.shifted(MARGIN).with_head(vec![run(" ".repeat(MARGIN), Style::new())])
}
