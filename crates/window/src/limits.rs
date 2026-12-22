//! The panel of the accounts of the claude command line, over the box of the context: one row for
//! each account, in the order that a new conversation tries them, with how much it used of the
//! fullest window of its plan, a bar in the color of what is left, and when that window resets. An
//! account at its limit says when it serves again, and a machine that reads no account says why.

use furb_host::protocol::{Account, Used};
use jiff::Timestamp;
use opentui::style::{Color, Span, Style};

use crate::{
  cells::Cells,
  context::row,
  line::{Line, cut, run, wrapped},
  model::Model,
  tokens::Role,
};

/// The rows of a window from which the panel shows each account. A lower window shows the one
/// account that serves next, so the threads keep their room.
const TALL: u16 = 36;

/// The most rows that say why a machine read no account.
const WHY: usize = 3;

/// The most columns of the name of an account.
const NAME: usize = 12;

/// The hundredths of a window from which an account runs low, and from which it is all but out.
const LOW: u32 = 75;
const OUT: u32 = 95;

/// The seconds of a day: a window that resets later than that says its day in place of its hour.
const DAY: u64 = 24 * 60 * 60;

impl Model {
  /// The rows of the panel: none while no thread is open or while the machine names no account,
  /// else its head, a row for each account, or why the machine read none, and the blank row under
  /// them.
  pub(crate) fn limits_rows(&self) -> Vec<Line> {
    if self.client.thread.is_none() || !self.listed() {
      return Vec::new();
    }
    let t = &self.tokens;
    let inner = usize::from(self.list_width()) - 3;
    let head = row(inner, vec![run("Accounts", t.style(Role::Muted))], Vec::new());
    let accounts = match self.client.accounts() {
      Ok([]) => return Vec::new(),
      Ok(accounts) => accounts,
      Err(why) => {
        let most = if self.size.1 >= TALL { WHY } else { 1 };
        let mut says = wrapped(why, inner);
        if says.len() > most {
          let rest = says.split_off(most - 1).join(" ");
          says.push(cut(&rest, inner));
        }
        let says = says.into_iter().map(|one| vec![run(one, Style::new().fg(t.attention))]);
        let rows = says.map(|one| row(inner, one, Vec::new()));
        return [head].into_iter().chain(rows).chain([Vec::new()]).collect();
      }
    };
    let next = accounts.iter().position(|one| one.until.is_none()).unwrap_or_default();
    let shown = |at: usize| self.size.1 >= TALL || at == next;
    let says: Vec<String> = accounts.iter().map(|one| self.says_limit(one)).collect();
    let named = accounts.iter().map(|one| one.name.width()).max().unwrap_or_default().min(NAME);
    let wide = says.iter().map(|one| one.width()).max().unwrap_or_default();
    // The blank after the name, and the two that a row keeps before its right.
    let cells = inner.saturating_sub(named + wide + 3);
    let account = |(at, (one, says)): (usize, (&Account, String))| {
      let role = if at == next { Role::Prose } else { Role::Muted };
      let percent =
        if one.until.is_some() { 100 } else { fullest(one).map_or(0, |one| one.percent) };
      let color = match percent {
        OUT.. => t.danger,
        LOW.. => t.attention,
        _ => t.accent,
      };
      let name = cut(&one.name, named);
      let gap = " ".repeat(named + 1 - name.width());
      let [used, free] = bar(percent, cells, (color, t.border));
      let left = vec![run(name, t.style(role)), run(gap, Style::new()), used, free];
      row(inner, left, vec![run(says, t.style(role))])
    };
    let rows = accounts.iter().zip(says).enumerate().filter(|one| shown(one.0)).map(account);
    [head].into_iter().chain(rows).chain([Vec::new()]).collect()
  }

  /// What the row of an account says of its limits: the hundredths used of its fullest window and
  /// when that window resets, when it serves again once it is out, or that claude told nothing.
  fn says_limit(&self, account: &Account) -> String {
    if let Some(until) = account.until {
      return format!("out → {}", self.resets(until));
    }
    let Some(used) = fullest(account) else { return "not told yet".to_owned() };
    let resets = used.resets.map(|at| format!(" → {}", self.resets(at)));
    format!("{}%{}", used.percent, resets.unwrap_or_default())
  }

  /// When a second comes, in the zone of the window: its hour within a day, else its day.
  fn resets(&self, second: u64) -> String {
    if second.saturating_sub(self.second()) < DAY {
      return self.hour(second);
    }
    let at = Timestamp::from_second(i64::try_from(second).unwrap_or_default()).unwrap_or_default();
    at.to_zoned_datetime(self.zone.clone()).strftime("%a %d").to_string()
  }
}

/// The window of the plan of an account that it used the most of.
fn fullest(account: &Account) -> Option<&Used> {
  account.windows.iter().max_by_key(|one| one.percent)
}

/// The two runs of a bar of a count of cells: what is used, one cell at least once anything is,
/// and what is free, one cell at least until nothing is.
fn bar(percent: u32, cells: usize, (used, free): (Color, Color)) -> [Span<'static>; 2] {
  let share = usize::try_from(percent.min(100)).unwrap_or_default();
  let most = if share < 100 { cells.saturating_sub(1) } else { cells };
  let full = ((share * cells + 50) / 100).max(usize::from(share > 0)).min(most);
  let part = |count: usize, color| run("━".repeat(count), Style::new().fg(color));
  [part(full, used), part(cells - full, free)]
}
