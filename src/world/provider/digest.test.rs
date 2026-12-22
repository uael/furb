//! The requests that an audit holds to their digests. No door gives a record whose model read
//! another engine than the one of its chain, since only an earlier build made such a record.

use rig_core::message::Message;

use super::{Recorded, Requests, digested};

/// What the audit finds when each chain reads the engine `old` again, for a request on the engine
/// that the model read at each place of `read`, each one turn longer than the one before it: the
/// reply of the request that differs, and each lost one.
fn found(read: &[&str]) -> (Option<String>, Vec<String>) {
  let requests = Requests::default();
  for engine in ["old", "new"] {
    requests.engine(engine);
  }
  let mut messages = vec![Message::user("turn 0")];
  for (at, engine) in read.iter().enumerate() {
    let of = Recorded {
      reply: format!("reply{at}"),
      chain: "chain1".to_owned(),
      digest: digested(engine, &messages),
      forgets: false,
    };
    requests.again(of, "old", Ok(messages.clone()));
    messages.extend([Message::assistant("a word"), Message::user(format!("turn {}", at + 1))]);
  }
  let checked = requests.checked();
  assert_eq!(checked.count, read.len());
  (checked.differs.map(|one| one.reply), checked.lost)
}

#[test]
fn a_request_that_agrees_under_another_engine_of_the_record_is_lost_and_does_not_differ() {
  let lost = |at: usize| vec![format!("reply{at}")];
  assert_eq!(found(&["old", "old", "old"]), (None, Vec::new()));
  assert_eq!(found(&["old", "new", "new"]), (None, lost(1)));
  assert_eq!(found(&["old", "old", "unknown"]), (Some("reply2".to_owned()), Vec::new()));
}
