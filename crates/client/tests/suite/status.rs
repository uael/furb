use furb_client::{Client, Light, Report};
use furb_wire::Standing;

use crate::attention::{card, client, told_now};

/// What the terminal takes now, each record as its kind, light, title and message: the client as
/// `root`, a thread as `card`. The client tells the terminal took each.
fn heard(client: &mut Client) -> Vec<(&'static str, Option<Light>, String, String)> {
  let reports: Vec<Report> = client.status();
  reports.iter().for_each(|one| client.reported(one));
  let kind = |one: &Report| if one.id.is_empty() { "root" } else { "card" };
  reports.iter().map(|one| (kind(one), one.light, one.title.clone(), one.message.clone())).collect()
}

fn says(
  kind: &'static str,
  light: Option<Light>,
  title: &str,
  message: &str,
) -> (&'static str, Option<Light>, String, String) {
  (kind, light, title.to_owned(), message.to_owned())
}

#[test]
fn the_terminal_hears_the_root_and_each_thread_that_is_not_idle_and_only_what_changes() {
  let asks = card("which one", Standing::Asks { of: None });
  let builds = card("the build", Standing::Runs);
  let mut client = client(&[builds.clone(), asks.clone()]);
  assert_eq!(
    heard(&mut client),
    vec![
      says("root", Some(Light::Asks), "which one", "Asks you +1"),
      says("card", Some(Light::Asks), "which one", "Asks you"),
      says("card", Some(Light::Working), "the build", "Working"),
    ]
  );
  assert_eq!(heard(&mut client), vec![]);
  // A failure that he did not read changes its thread alone: the question still comes first.
  told_now(&mut client, &[card("the build", Standing::Failed), asks]);
  assert_eq!(heard(&mut client), vec![says("card", Some(Light::Failed), "the build", "Failed")]);
  // Once the list holds nothing, the root rests and each thread leaves.
  told_now(&mut client, &[]);
  assert_eq!(
    heard(&mut client),
    vec![
      says("root", Some(Light::Idle), "", ""),
      says("card", None, "", ""),
      says("card", None, "", ""),
    ]
  );
}

#[test]
fn a_thread_reports_only_what_waits_for_him_or_what_ended_while_he_looked_away() {
  let mut read = card("read", Standing::Resolved);
  read.thread.readers.push("operator".to_owned());
  let cards = [
    card("of bob", Standing::Asks { of: Some("bob".to_owned()) }),
    card("rests", Standing::Rests),
    card("stopped", Standing::Stopped),
    read,
    card("ended\nin\ttwo lines", Standing::Resolved),
  ];
  assert_eq!(
    heard(&mut client(&cards)),
    vec![
      says("root", Some(Light::Done), "ended in two lines", "Done"),
      says("card", Some(Light::Done), "ended in two lines", "Done"),
    ]
  );
}
