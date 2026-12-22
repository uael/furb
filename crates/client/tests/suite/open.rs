//! The folder where the life of a record opens, and the project that groups its card.

use furb_client::{Client, Told};
use furb_wire::{Card as Thread, Standing, protocol::Card};

/// The record that the worktree `/w/tree` holds.
const LIFE: &str = "/w/tree/.furb/sessions/one.jsonl";

/// The card of [`LIFE`], in the project of the main checkout `/w/main`, as a daemon lists it.
fn card() -> Card {
  let thread = Thread {
    prompt: "prompt1".into(),
    title: "one".to_owned(),
    standing: Standing::Failed,
    model: None,
    agents: 0,
    readers: Vec::new(),
    awaits: Vec::new(),
  };
  Card {
    life: LIFE.to_owned(),
    session: None,
    project: Some("/w/main".to_owned()),
    refused: None,
    held: true,
    viewers: Vec::new(),
    pins: Vec::new(),
    since: 0,
    thread,
  }
}

#[test]
fn a_record_of_a_worktree_opens_there_and_its_card_stays_in_the_project_of_the_main_checkout() {
  let told = Told {
    name: "mac".to_owned(),
    login: "ada".to_owned(),
    cards: vec![card()],
    ..Told::default()
  };
  let client = Client::new(vec![told], "/w/main".to_owned());
  assert_eq!(client.cwd(0, LIFE).as_deref(), Some("/w/tree"));
  assert_eq!(client.project(0, LIFE).as_deref(), Some("/w/main"));
}
