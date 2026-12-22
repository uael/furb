//! The list of cards: its rows, and the runs of each row. It is a function of the model, and only
//! the rows that show are written.

use std::{iter, path::Path, rc::Rc, time::Duration};

use furb::view::{Part, Standing};
use furb_host::protocol::Card;
use opentui::style::{Color, Span, Style};

use crate::{
  input::named,
  keys::Does,
  line::{Line, run, spread},
  model::{Foot, Key, Link, Model},
  picture,
  pull::Piece,
  thread,
  tokens::{CALL, Loader, Role, WORKS, called, mixed, turn},
};

/// A row of the list.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) enum Row {
  /// What the list shows, and how the machines stand.
  Scope,
  Blank,
  /// A text of the list with no card.
  Says(&'static str, Role),
  /// The key that does a thing, and what it does, as a hint.
  Key(Does, &'static str),
  Head(Part),
  /// The head of a project, by the place of its first card in the settled list.
  Project(usize),
  /// The one line of a card, by its place in the settled list.
  Card(usize),
  /// A row of the views of the sidebar, over the part of the changes, by its place.
  View(usize),
  /// A row of the part of the changes of the open thread, over the box of the context, by its
  /// place.
  Changes(usize),
  /// A row of the panel of the accounts, over the box of the context, by its place.
  Limits(usize),
  /// A row of the box of the context of the open thread, at the foot of the list, by its place.
  Context(usize),
}

impl Model {
  /// Each row of the list, from its top: the threads that need the operator, then each project with
  /// its threads that work and that rest, then the resolved threads, one line each. The open thread
  /// keeps its line while the resolved threads fold, so the list and the feed always show the same
  /// thread.
  pub(crate) fn rows(&self) -> Vec<Row> {
    let mut rows = vec![Row::Scope, Row::Blank];
    if self.client.settled.is_empty() && self.known() {
      rows.extend([Row::Says("No thread yet in this project.", Role::Prose), Row::Blank]);
      rows.push(Row::Key(Does::GoTo, "other projects and sessions"));
    }
    let mut above = None;
    for (at, (part, key, card)) in self.client.settled.iter().enumerate() {
      // What needs him and what is over take one head for every project.
      let mixes = matches!(part, Part::NeedsYou | Part::Resolved);
      let under = if mixes { (Some(*part), None) } else { (None, Some((key.0, &card.project))) };
      if above != Some(under) {
        rows.extend(above.map(|_| Row::Blank));
        rows.push(if mixes { Row::Head(*part) } else { Row::Project(at) });
        above = Some(under);
      }
      if *part != Part::Resolved || self.open || self.chosen(at) {
        rows.push(Row::Card(at));
      }
    }
    rows
  }

  /// The runs of each row of the list that shows, which the parts that show them share. The list
  /// is laid out again only when a change that it can show, the moment while a mark of it moves or
  /// else the second, its scroll, the size of the window or the row under the pointer changed, so a
  /// move of the pointer that stays on one row, or a key typed in the input, lays out nothing. The
  /// pointer on the line of the list where it stood asks no row again, since the row of a line lays
  /// out the box of the context to find where the box starts.
  pub(crate) fn list(&mut self) -> Rc<[Line]> {
    let on = self.pointer.filter(|(x, _)| self.on_list(*x)).map(|(_, y)| y);
    // A loader, an open or a pulse of a card moves with each moment, and an age with each second.
    let clock = if self.moves() { self.client.moved } else { Duration::from_secs(self.second()) };
    let shows = (self.shows, clock, self.scroll, self.size);
    let kept = self.kept_list.as_ref().filter(|(was, _)| was.0 == shows);
    if let Some((_, lines)) = kept.filter(|(was, _)| was.1 == on) {
      return Rc::clone(lines);
    }
    let pointed = on.and_then(|y| self.row(usize::from(y)));
    if let Some((was, lines)) = &mut self.kept_list
      && (was.0, was.2) == (shows, pointed)
    {
      was.1 = on;
      return Rc::clone(lines);
    }
    // The foot of the list, laid out once for its count and its rows.
    let (views, changes) = (self.side_rows(), self.changes_rows());
    let (limits, context) = (self.limits_rows(), self.context_rows());
    let foot = Foot {
      views: views.len(),
      changes: changes.len(),
      limits: limits.len(),
      context: context.len(),
    };
    // No row of the accounts takes a click, so they read with the rows of the box of the context.
    let mut foot_rows = (views.into_iter(), changes.into_iter(), limits.into_iter().chain(context));
    let lines: Rc<[Line]> =
      self.shown(foot).map(|row| self.line(row, pointed, &mut foot_rows)).collect();
    self.kept_list = Some(((shows, on, pointed), Rc::clone(&lines)));
    lines
  }

  /// The runs of a row of the list, which takes the row of a view, of the part of the changes or of
  /// the box of the context that it shows from the rows of its foot, in their order.
  fn line(
    &self,
    row: Row,
    pointed: Option<Row>,
    (views, changes, context): &mut (
      impl Iterator<Item = thread::Row>,
      impl Iterator<Item = Piece>,
      impl Iterator<Item = Line>,
    ),
  ) -> Line {
    let t = &self.tokens;
    let at = |row: Option<Row>| match row {
      Some(Row::Card(at)) => Some(at),
      _ => None,
    };
    match row {
      Row::Scope => self.scope(pointed == Some(row)),
      Row::Blank => Vec::new(),
      Row::Says(text, role) => vec![run(format!("  {text}"), t.style(role))],
      Row::Key(does, says) => {
        let lit = |style: Style| if pointed == Some(row) { style.fg(t.hover) } else { style };
        let key = run(self.key(does), lit(t.style(Role::Prose)));
        vec![run("  ", Style::new()), key, run(format!("  {says}"), lit(t.style(Role::Muted)))]
      }
      Row::Head(part) => self.head(part, pointed == Some(row)),
      Row::Project(card) => self.project_head(card),
      Row::Card(card) => self.card(card, self.ground(card, at(pointed))),
      Row::View(_) => {
        let here = pointed == Some(row);
        let row = views.next().unwrap_or_default();
        let on = self.pointer.and_then(|(x, _)| self.list_column(x));
        match on.filter(|_| here) {
          Some(x) => row.lit(x, t.hover).line,
          None => row.line,
        }
      }
      Row::Changes(_) => self.changes_line(changes.next(), pointed == Some(row)),
      Row::Limits(_) => context.next().unwrap_or_default(),
      Row::Context(at) => {
        let line = context.next().unwrap_or_default();
        self.context_line(
          line,
          at,
          (matches!(pointed, Some(Row::Context(_))), pointed == Some(row)),
        )
      }
    }
  }

  fn chosen(&self, at: usize) -> bool {
    self.client.settled.get(at).is_some_and(|one| self.client.selected.as_ref() == Some(&one.1))
  }

  /// The hue of the thread of the card at a place of the list, or the accent when the list holds
  /// no card there.
  fn hue_at(&self, at: usize) -> Color {
    self.client.settled.get(at).map_or(self.tokens.accent, |one| self.hue(&one.1))
  }

  /// The ground of a card: the selected card is lifted, and the text of the card under the
  /// pointer goes bright, with no other change.
  fn ground(&self, at: usize, pointed: Option<usize>) -> Ground {
    let hue = || self.hue_at(at);
    let pulse = self.pulse(at).map(|share| mixed(self.tokens.panel, hue(), share / 5));
    let bg = self.chosen(at).then_some(self.tokens.lifted).or(pulse);
    Ground { bg, hover: (pointed == Some(at)).then_some(self.tokens.hover) }
  }

  /// The first row of the list: what it shows, which takes a click and lights under the pointer,
  /// and how the machines stand.
  fn scope(&self, pointed: bool) -> Line {
    let t = &self.tokens;
    let project =
      Path::new(&self.client.folder).file_name().map(|name| name.to_string_lossy().into_owned());
    let scope = if self.client.settled.is_empty() {
      project.unwrap_or_default()
    } else {
      "All projects".to_owned()
    };
    let lost = || self.client.machines.iter().filter(|one| matches!(one.link, Link::Lost(_)));
    let dials =
      self.client.machines.iter().position(|one| one.link == Link::Dialing).filter(|_| self.slow);
    let machines = match (lost().count(), dials, self.client.machines.len()) {
      (1, ..) => format!("{} offline", lost().next().map_or("", |one| &one.name)),
      (2.., ..) => format!("{} machines offline", lost().count()),
      (0, Some(0), _) => format!("{} Dialing", Loader::Model.frame(self.client.moved)),
      (0, Some(at), _) => {
        format!(
          "{} Dialing {}",
          Loader::Model.frame(self.client.moved),
          self.client.machines.get(at).map_or("", |one| one.name.as_str())
        )
      }
      (0, None, 1) => "This computer".to_owned(),
      (0, None, count) => format!("{count} machines"),
    };
    let style = if pointed { t.style(Role::Prose).fg(t.hover) } else { t.style(Role::Prose) };
    let left = vec![run(" ", Style::new()), run(format!("{scope} ▾"), style)];
    spread(
      left,
      vec![run(machines, t.style(Role::Muted))],
      usize::from(self.list_width()) - 2,
      Style::new(),
    )
  }

  /// The head of a part: its name and its count. The head of the resolved threads takes a click,
  /// so it rises under the pointer.
  fn head(&self, part: Part, pointed: bool) -> Line {
    let t = &self.tokens;
    let fold = match part {
      Part::Resolved if self.open => " ▾",
      Part::Resolved => " ▸",
      _ => "",
    };
    let name = heading(part);
    // Only the head of the resolved threads takes a click, which folds them.
    let lit = pointed && part == Part::Resolved;
    let on = |style: Style| if lit { style.fg(t.hover) } else { style };
    let count = self.client.settled.iter().filter(|one| one.0 == part).count();
    let head = vec![
      run(name, on(t.style(Role::Prose))),
      run(format!(" {count}{fold}"), on(t.style(Role::Muted))),
    ];
    let mut line = vec![run(" ", Style::new())];
    line.extend(spread(head, Vec::new(), usize::from(self.list_width()) - 2, on(Style::new())));
    line
  }

  /// The head of a project: its badge and its name, and its machine when it is not this one.
  fn project_head(&self, at: usize) -> Line {
    let t = &self.tokens;
    let Some((_, key, card)) = self.client.settled.get(at) else { return Vec::new() };
    let project = project(card);
    let machine = self.client.machines.get(key.0).filter(|_| key.0 > 0);
    let machine = machine.map(|one| run(one.name.clone(), t.style(Role::Muted)));
    let name = run(format!(" {project}"), t.style(Role::Prose));
    let mut line = vec![run(" ", Style::new())];
    let left = vec![self.badge(&project), name];
    line.extend(spread(left, machine.into_iter().collect(), self.card_width(), Style::new()));
    line
  }

  /// The line of a card between the edges of the list. The selected card stands on its ground, with
  /// the bar in the hue of its thread at its left.
  fn edged(&self, at: usize, ground: Option<Color>, line: Line) -> Line {
    let Some(ground) = ground else { return [vec![run(" ", Style::new())], line].concat() };
    let hue = self.hue_at(at);
    let bar = match self.pulse(at) {
      Some(share) if !self.chosen(at) => mixed(self.tokens.panel, hue, share),
      _ => hue,
    };
    let end = [run(" ", Style::new().bg(ground)), run("▌", Style::new().fg(ground))];
    [vec![run("▐", Style::new().fg(bar))], line, end.to_vec()].concat()
  }

  /// How far the pulse of a card stands while it runs: a card that began to call its operator
  /// rises in the hue of its thread and settles back, unless he reads it.
  fn pulse(&self, at: usize) -> Option<u16> {
    let since = self.client.called.get(&self.client.settled.get(at)?.1)?;
    let after = self.client.moved.saturating_sub(*since);
    // A pulse at its first instant, as on a still clock, shows nothing.
    (after < CALL && !self.chosen(at)).then(|| called(after)).filter(|share| *share > 0)
  }

  /// The one line of a card: what leads it, its title and its state. A card under the head of its
  /// project leads with the mark of a life that runs, which no view holds or which one holds, and a
  /// card among those of every project leads with the badge of its own.
  fn card(&self, at: usize, ground: Ground) -> Line {
    let t = &self.tokens;
    let Some((part, key, card)) = self.client.settled.get(at) else { return Vec::new() };
    let on = |style: Style| ground.on(style);
    let (muted, live) = (on(t.style(Role::Muted)), self.live(key, card));
    let lead = match part {
      Part::NeedsYou | Part::Resolved => self.badge(&project(card)),
      _ if self.unheld(key.0, card) => run(" ◌", muted),
      _ if live => run(" ●", on(Style::new().fg(t.live))),
      _ => run("  ", on(Style::new())),
    };
    let style = match part {
      _ if live && *part != Part::Resolved => t.style(Role::Title),
      _ if self.chosen(at) || *part == Part::NeedsYou => t.style(Role::Prose),
      Part::Resolved => t.style(Role::Muted),
      _ => Style::new().fg(t.prose),
    };
    let title = picture::marked(&card.thread.title, on(style), on(style.fg(t.accent)));
    let left = [vec![lead, run(" ", on(Style::new()))], title].concat();
    // The other operators who view the session, by two letters each.
    let login = self.client.machines.get(key.0).map(|one| &one.login);
    let others = card.viewers.iter().filter(|one| Some(*one) != login);
    let others: String =
      others.map(|one| one.chars().take(2).collect::<String>().to_lowercase() + "  ").collect();
    let others = (!others.is_empty()).then(|| run(others, muted));
    let right = others.into_iter().chain(self.state(key, card, ground)).collect();
    self.edged(at, ground.bg, spread(left, right, self.card_width(), on(Style::new())))
  }

  /// The state of a card: its mark and its word in the color of the state, then its time. A thread
  /// at work says it by its loader alone, and one that no life opens that it only reads. A card
  /// that its machine did not confirm keeps its word, muted and with no mark, since the mark says
  /// how it stands now, and says the hour at which the window last heard of it.
  fn state(&self, key: &Key, card: &Card, ground: Ground) -> Line {
    let t = &self.tokens;
    let on = |style: Style| ground.on(style);
    let (muted, colored) = (on(t.style(Role::Muted)), |color| on(Style::new().fg(color)));
    if card.refused.is_some() {
      return vec![run("read only", muted)];
    }
    let confirmed = self.confirmed(key);
    if let Some(hold) = self.shown_open(key.0, &card.life).filter(|_| confirmed) {
      let share = hold.share().map(|share| format!(" {share}%")).unwrap_or_default();
      let opens = format!("{} Opening{share}", Loader::Model.frame(self.client.moved));
      return vec![run(opens, colored(t.accent))];
    }
    // A life that a fault ended works no more, whatever the record left at work.
    if card.thread.works() && self.client.fault_of(key.0, &card.life).is_some() {
      return vec![run("Ended", muted)];
    }
    let (needs, age) = (self.needs(key, card), self.age(card.since));
    let since = || Some(age.clone().unwrap_or_else(|| "now".to_owned()));
    let working =
      |loader: Loader| (loader.frame(self.client.moved), WORKS.into(), Some(t.accent), age.clone());
    // The mark, the word, the color of both, and the time of the state.
    let standing = &card.thread.standing;
    let (mark, word, color, time) = match standing {
      _ if let Some(loader) = loader(standing) => working(loader),
      Standing::Asks { .. } if needs => ("◆", "Input".into(), Some(t.attention), None),
      Standing::Asks { of } => {
        ("", format!("Waits for {}", of.as_deref().unwrap_or_default()), None, None)
      }
      Standing::Failed => ("✗", "Failed".into(), Some(t.danger), None),
      Standing::Paused { .. } if needs => ("‖", "Paused".into(), Some(t.attention), None),
      Standing::Paused { .. } => ("‖", "Paused".into(), None, age.clone()),
      Standing::Stopped => ("", "Stopped".into(), None, age.clone()),
      // A thread that waits for a timed wait says it, apart from the threads that rest beside it.
      Standing::Waits => ("◷", "Waits".into(), None, since()),
      // A new answer takes the small dot of an unread mail, apart from the dot of a live session.
      Standing::Resolved
        if self.client.machines.get(key.0).is_some_and(|one| card.thread.unread(&one.login)) =>
      {
        ("•", String::new(), Some(t.attention), since())
      }
      // A thread that works took its loader above.
      Standing::Thinks
      | Standing::Runs
      | Standing::Delegates
      | Standing::Rests
      | Standing::Resolved => ("", String::new(), None, since()),
    };
    if !confirmed {
      let heard = self.client.machines.get(key.0).map_or(0, |one| one.heard);
      let heard = format!("as of {}", self.hour(heard));
      return vec![run([word, heard].join(" ").trim_start().to_owned(), muted)];
    }
    let style = color.map_or(muted, colored);
    if word.is_empty() {
      let mark = (!mark.is_empty()).then(|| run(format!("{mark} "), style));
      return mark.into_iter().chain(time.map(|time| run(time, muted))).collect();
    }
    if loader(standing).is_some() {
      let time = time.map(|time| run(format!(" {time}"), muted));
      return iter::once(run(mark, style)).chain(time).collect();
    }
    let parts = [mark.to_owned(), word].into_iter().chain(time);
    vec![run(parts.filter(|one| !one.is_empty()).collect::<Vec<_>>().join(" "), style)]
  }
}

impl Model {
  /// The columns of the line of a card, after the column of its bar: it ends as far from the end of
  /// the list as the ground of the selected card needs for its own edge.
  fn card_width(&self) -> usize {
    usize::from(self.list_width()) - 4
  }

  /// The badge of a project, as each row that stands in it draws it: its two letters, bold, or a
  /// muted slot of the same width for a session with no project.
  pub(crate) fn badge(&self, project: &str) -> Span<'static> {
    if project == NO_PROJECT {
      return run("··", self.tokens.style(Role::Muted).bg(self.tokens.base));
    }
    let projects = &self.tokens.projects;
    let Some(one) = turn(projects, hash(&[project])) else {
      return run("··", self.tokens.style(Role::Muted).bg(self.tokens.base));
    };
    run(badge(project), Style::new().fg(one.letters).bg(one.ground).bold())
  }

  /// Whether a life runs the session of a card: the life that the window opens, or the one that its
  /// machine holds as it told in this connection, since a card kept from before says no more.
  pub(crate) fn live(&self, key: &Key, card: &Card) -> bool {
    self.client.holds.contains_key(&(key.0, card.life.clone())) || card.held && self.confirmed(key)
  }

  /// Whether a life holds the record of a card and no view holds that life. The window is a view of
  /// each life that it holds, before its machine says so.
  pub(crate) fn unheld(&self, at: usize, card: &Card) -> bool {
    let held = self.client.holds.contains_key(&(at, card.life.clone()));
    card.held && card.viewers.is_empty() && !held
  }
}

/// The look of a card: its ground, and the color of its text under the pointer.
#[derive(Clone, Copy)]
struct Ground {
  bg: Option<Color>,
  hover: Option<Color>,
}

impl Ground {
  fn on(self, style: Style) -> Style {
    let style = self.bg.map_or(style, |bg| style.bg(bg));
    self.hover.map_or(style, |hover| style.fg(hover))
  }
}

/// What a session that stands in no project names as its project.
pub(crate) const NO_PROJECT: &str = "No project";

/// The name of the project of a card: the last part of its main checkout, or that it has none.
/// The name of a part of the list, as its head and the list of the threads say it.
pub(crate) const fn heading(part: Part) -> &'static str {
  match part {
    Part::NeedsYou => "Needs you",
    Part::Working => "Working",
    Part::Resting => "Resting",
    Part::Resolved => "Resolved",
  }
}

pub(crate) fn project(card: &Card) -> String {
  card.project.as_deref().map_or_else(|| NO_PROJECT.to_owned(), named)
}

/// The two letters of a project: the first letter of its two first words, or its two first
/// letters.
fn badge(project: &str) -> String {
  let mut words = project.split(|one: char| !one.is_alphanumeric()).filter(|word| !word.is_empty());
  let letters: String = match (words.next(), words.next()) {
    (Some(one), Some(other)) => one.chars().take(1).chain(other.chars().take(1)).collect(),
    (Some(one), None) => one.chars().take(2).collect(),
    _ => String::new(),
  };
  format!("{:<2}", letters.to_uppercase())
}

/// A number from a text, given in parts that it reads one after the other, the same in each build,
/// which picks a hue.
pub(crate) fn hash(parts: &[&str]) -> usize {
  let bytes = parts.iter().flat_map(|one| one.bytes());
  bytes.fold(0x811c_9dc5_u32, |hash, byte| (hash ^ u32::from(byte)).wrapping_mul(0x0100_0193))
    as usize
}

/// The loader of a thread that works, by its work: a model, a command or agents.
pub(crate) fn loader(standing: &Standing) -> Option<Loader> {
  match standing {
    Standing::Thinks => Some(Loader::Model),
    Standing::Runs => Some(Loader::Command),
    Standing::Delegates => Some(Loader::Agent),
    _ => None,
  }
}
