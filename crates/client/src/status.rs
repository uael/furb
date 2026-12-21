//! What a terminal that shows the state of programs is told, as the Program Status Protocol of
//! such terminals gives it: one record for the client, which says the most urgent state of all,
//! and one for each thread of the operator that is not idle, so a terminal marks its tab, its
//! badge and its notices from them.

use std::{cmp::Reverse, collections::HashMap, iter};

use furb_wire::{Standing, protocol::Card};

use crate::{Client, Key};

/// The name of the program in each record.
pub const APP: &str = "furb";

/// The most records of threads that the client tells: a terminal keeps 256 records in all.
const MOST: usize = 200;

/// The most bytes of the title of a record, under what the protocol takes.
const TITLE: usize = 190;

/// What a thread asks of the operator, from the least urgent to the most.
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum Light {
  Idle,
  Working,
  /// The thread ended while the operator did not look.
  Done,
  Paused,
  Failed,
  Asks,
}

impl Light {
  const fn says(self) -> &'static str {
    match self {
      Self::Idle => "",
      Self::Working => "Working",
      Self::Done => "Done",
      Self::Paused => "Paused",
      Self::Failed => "Failed",
      Self::Asks => "Asks you",
    }
  }
}

/// One record for a terminal: the client when its id is empty, else one thread. No light removes
/// the record. The title and the message are one line, which a terminal takes.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Report {
  pub id: String,
  pub light: Option<Light>,
  pub title: String,
  pub message: String,
}

/// The records that the terminal last took, by id.
#[derive(Debug, Default)]
pub(crate) struct Lit(HashMap<String, Report>);

impl Client {
  /// The records that the terminal lacks: the client first, then each thread, the most urgent
  /// first, then the removal of each thread that left. A report that the terminal took is told to
  /// [`Client::reported`], so the next call gives only what changed since.
  pub fn status(&self) -> Vec<Report> {
    let mut lit: Vec<(Light, Report)> = self
      .settled
      .iter()
      .filter_map(|(_, key, card)| {
        let light = light(card, &self.machines.get(key.0)?.login);
        let (title, message) = (line(&card.thread.title), light.says().to_owned());
        (light > Light::Idle)
          .then(|| (light, Report { id: id(key), light: Some(light), title, message }))
      })
      .collect();
    lit.sort_by_key(|(light, _)| Reverse(*light));
    lit.truncate(MOST);
    let root = match lit.first() {
      Some((light, first)) => Report {
        id: String::new(),
        light: Some(*light),
        title: first.title.clone(),
        message: match lit.len() {
          1 => first.message.clone(),
          more => format!("{} +{}", first.message, more.saturating_sub(1)),
        },
      },
      None => Report { id: String::new(), light: Some(Light::Idle), ..Report::none("") },
    };
    let now: Vec<Report> = iter::once(root).chain(lit.into_iter().map(|(_, one)| one)).collect();
    let mut left: Vec<&String> = self
      .lit
      .0
      .keys()
      .filter(|id| !id.is_empty() && now.iter().all(|one| one.id != **id))
      .collect();
    left.sort();
    let gone: Vec<Report> = left.into_iter().map(|id| Report::none(id)).collect();
    let new = |one: &Report| self.lit.0.get(&one.id) != Some(one);
    now.into_iter().filter(new).chain(gone).collect()
  }

  /// The terminal took the record, so [`Client::status`] gives it no more until it changes.
  pub fn reported(&mut self, report: &Report) {
    if report.light.is_some() {
      self.lit.0.insert(report.id.clone(), report.clone());
    } else {
      self.lit.0.remove(&report.id);
    }
  }
}

impl Report {
  /// The removal of the record of an id.
  fn none(id: &str) -> Self {
    Self { id: id.to_owned(), light: None, title: String::new(), message: String::new() }
  }
}

/// What the thread of a card asks of the login: a question, a failure or a pause that waits for
/// him, an end that he did not read, or work.
fn light(card: &Card, login: &str) -> Light {
  let needs = card.needs(login);
  match card.thread.standing {
    Standing::Asks { .. } if needs => Light::Asks,
    Standing::Failed if needs => Light::Failed,
    Standing::Paused { .. } if needs => Light::Paused,
    Standing::Resolved if card.thread.unread(login) => Light::Done,
    _ if card.thread.works() => Light::Working,
    _ => Light::Idle,
  }
}

/// The id of the record of a thread: a protocol id takes 32 bytes of letters, digits and `_.+-`,
/// so the machine and the life stand as their hash, and the prompt after it.
fn id(key: &Key) -> String {
  let hash =
    key.0.to_string().bytes().chain(key.1.bytes()).fold(0xcbf2_9ce4_8422_2325_u64, |hash, byte| {
      (hash ^ u64::from(byte)).wrapping_mul(0x0100_0000_01b3)
    });
  let prompt: String = key
    .2
    .chars()
    .filter(|one| one.is_ascii_alphanumeric() || "_.+-".contains(*one))
    .take(15)
    .collect();
  format!("{:08x}.{prompt}", hash >> 32)
}

/// The text as one line that a terminal takes: no control character, and at most [`TITLE`] bytes.
fn line(text: &str) -> String {
  let flat: String = text.chars().map(|one| if one.is_control() { ' ' } else { one }).collect();
  let flat = flat.trim();
  let end = flat
    .char_indices()
    .find(|(at, one)| at.saturating_add(one.len_utf8()) > TITLE)
    .map_or(flat.len(), |(at, _)| at);
  flat.get(..end).unwrap_or_default().to_owned()
}
