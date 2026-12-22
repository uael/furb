//! What the operator sends to a machine: each thing goes once its machine takes it, or the client
//! says why it did not go.

use std::time::Duration;

use furb_client::{
  Ask, Asked, Client, Control, Hold, Link, Listing, Opened, Outgoing, Thread, Told,
};
use furb_wire::protocol::{Frame, Verb};

/// The record of the session of the open thread.
const LIFE: &str = "/w/.furb/sessions/one.jsonl";

/// A client of one machine, whose connection stands at a link, on a thread of [`LIFE`].
fn client(link: Link) -> Client {
  let told = Told { name: "mac".to_owned(), login: "ada".to_owned(), link, ..Told::default() };
  let mut client = Client::new(vec![told], "/w".to_owned());
  let key = (0, LIFE.to_owned(), "prompt1".to_owned());
  let thread = Thread { key, ..Thread::default() };
  client.thread = Some(Opened { thread, ..Opened::default() });
  client
}

#[test]
fn a_follow_up_goes_only_to_a_machine_that_answers_and_else_says_why() {
  for link in [Link::Dialing, Link::Lost("the stream ended".to_owned())] {
    let mut client = client(link);
    let why = client.queue("and then the seed").unwrap_err();
    assert!(why.starts_with("mac ") && why.contains("nothing went"), "{why}");
    assert!(client.asks_due(false).iter().all(|one| !matches!(one.2, Asked::Queue(_))));
  }
  let mut client = client(Link::Listed);
  client.queue("and then the seed").unwrap();
  let asked = Asked::Queue("and then the seed".to_owned());
  assert!(client.asks_due(false).iter().any(|one| one.2 == asked));
}

#[test]
fn a_pause_of_a_session_on_a_machine_that_is_away_says_that_nothing_went_and_never_goes_later() {
  let mut client = client(Link::Lost("the stream ended".to_owned()));
  client.control(0, LIFE, Control::Pause);
  assert!(client.asks_due(false).iter().all(|one| one.2 != Asked::Running));
  assert!(client.notice.take().is_some_and(|why| why.contains("nothing went")));
  client.machines[0].link = Link::Listed;
  assert!(client.asks_due(false).iter().all(|one| one.2 != Asked::Running));
}

#[test]
fn a_view_of_a_machine_that_was_lost_mounts_again_once_its_life_serves_it() {
  let mut client = client(Link::Listed);
  let served = || Ok(Frame::Served { life: LIFE.to_owned(), skills: vec!["todo".to_owned()] });
  let mounts = |client: &mut Client| {
    client.asks_due(false).iter().filter(|one| matches!(one.1, Verb::ViewMount(_))).count()
  };
  assert_eq!(client.listed(0, served(), 0), Listing::Changed);
  assert_eq!((mounts(&mut client), mounts(&mut client)), (1, 0));
  // The daemon ends each view of a connection with it, so the next connection mounts its own.
  client.unserved(0);
  assert_eq!(client.listed(0, served(), 0), Listing::Changed);
  assert_eq!((mounts(&mut client), mounts(&mut client)), (1, 0));
}

#[test]
fn a_life_that_opens_or_answers_nothing_holds_back_no_message_to_another_life() {
  const OTHER: &str = "/w/.furb/sessions/two.jsonl";
  let mut client = client(Link::Listed);
  let hold = |ask| {
    let (since, steps) = (Duration::ZERO, Vec::new());
    Hold { cwd: None, actor: None, ask, since, stood: true, steps, tries: 0 }
  };
  let waits = |life: &str, text: &str| {
    let (life, text) = (life.to_owned(), text.to_owned());
    Outgoing { at: 0, life, thread: None, text, python: false, images: Vec::new() }
  };
  let next = |client: &Client| match client.due() {
    Some((0, Verb::Prompt { message, .. }, asked)) => Some((message, asked)),
    _ => None,
  };
  client.holds.insert((0, LIFE.to_owned()), hold(Ask::Sent(2)));
  client.holds.insert((0, OTHER.to_owned()), hold(Ask::Answered));
  client.outgoing.extend([waits(LIFE, "one"), waits(OTHER, "two"), waits(OTHER, "three")]);
  // The first life opens still, so the first message to the other one goes.
  let second = Asked::Say(OTHER.to_owned());
  assert_eq!(next(&client), Some(("two".to_owned(), second.clone())));
  client.asked.insert((0, 3), second);
  assert_eq!(next(&client), None);
  assert!(client.flies(1) && !client.flies(0) && !client.flies(2));
  // The other life did not answer yet when the first one stands.
  client.holds.insert((0, LIFE.to_owned()), hold(Ask::Answered));
  assert_eq!(next(&client), Some(("one".to_owned(), Asked::Say(LIFE.to_owned()))));
}
