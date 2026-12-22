use std::time::Duration;

use furb_client::{Attention, Client, LONG, Notice, Told};
use furb_wire::{Card as Thread, Part, Standing, protocol::Card};

/// A card of the machine of the client, whose thread stands so.
pub(crate) fn card(title: &str, standing: Standing) -> Card {
  let thread = Thread {
    prompt: "prompt1".into(),
    title: title.to_owned(),
    standing,
    model: None,
    agents: 0,
    readers: Vec::new(),
    awaits: Vec::new(),
  };
  Card {
    life: format!("/w/.furb/sessions/{title}.jsonl"),
    session: None,
    project: None,
    refused: None,
    held: true,
    viewers: Vec::new(),
    pins: Vec::new(),
    since: 0,
    thread,
  }
}

/// A client of one machine where the operator is ada, whose list holds the cards.
pub(crate) fn client(cards: &[Card]) -> Client {
  let told = Told { name: "mac".to_owned(), login: "ada".to_owned(), ..Told::default() };
  let mut client = Client::new(vec![told], "/w".to_owned());
  told_now(&mut client, cards);
  client
}

/// The cards as the machine tells them now.
pub(crate) fn told_now(client: &mut Client, cards: &[Card]) {
  client.settled = cards
    .iter()
    .map(|one| (Part::Working, (0, one.life.clone(), "prompt1".to_owned()), one.clone()))
    .collect();
}

fn notice(title: &str, why: &'static str) -> Notice {
  Notice { title: title.to_owned(), why }
}

#[test]
fn a_question_counts_and_goes_to_the_desktop_once_and_only_while_the_operator_is_away() {
  let asks = card("which list", Standing::Asks { of: None });
  let mut client = client(&[asks.clone(), card("rests", Standing::Rests)]);
  assert_eq!(client.attention(), Attention { count: 1, notices: Vec::new() });
  // He leaves the terminal, and a failure comes: it alone goes, since he saw the question.
  client.away = true;
  told_now(&mut client, &[asks, card("the build", Standing::Failed)]);
  let notices = vec![notice("the build", "Failed")];
  assert_eq!(client.attention(), Attention { count: 2, notices });
  assert_eq!(client.attention(), Attention { count: 2, notices: Vec::new() });
}

#[test]
fn a_thread_that_ends_after_a_minute_of_work_goes_to_the_desktop_and_a_short_one_does_not() {
  let mut client = client(&[card("long", Standing::Runs), card("short", Standing::Runs)]);
  client.away = true;
  assert_eq!(client.attention(), Attention::default());
  client.moved = LONG.saturating_sub(Duration::from_secs(1));
  told_now(&mut client, &[card("long", Standing::Runs), card("short", Standing::Rests)]);
  assert_eq!(client.attention(), Attention::default());
  client.moved = LONG;
  told_now(&mut client, &[card("long", Standing::Rests), card("short", Standing::Rests)]);
  assert_eq!(client.attention(), Attention { count: 0, notices: vec![notice("long", "Done")] });
}

#[test]
fn a_pause_that_an_operator_said_needs_nobody_and_one_of_the_machine_calls_him() {
  let by_him = card("held", Standing::Paused { by: "operator/ada".to_owned(), of: String::new() });
  let limit = card("limit", Standing::Paused { by: "world".to_owned(), of: String::new() });
  let mut client = client(&[by_him, limit]);
  client.away = true;
  assert_eq!(client.attention(), Attention { count: 1, notices: vec![notice("limit", "Paused")] });
}
