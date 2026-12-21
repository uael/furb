//! The claude command line as a model of rig, while its program stays missing past the wait of a
//! process, against a command line that answers from a script, which `fake-claude.sh` says. That
//! wait is a minute, and no door shortens it, so these tests shorten it with `Claude::waiting`.
//! The rest of the command line stands in the suite of the crate.

#![expect(clippy::expect_used, reason = "a test blocks on its runtime and fails by a panic")]

use std::{fs, os::unix::fs::PermissionsExt, time::Duration};

use rig_core::{
  completion,
  completion::{CompletionError, CompletionModel, CompletionRequest},
  message::{Message, Text, UserContent},
};
use serde_json::{Value, json};

use super::{Account, Completion, Source, Switch};
use crate::testing::{Yard as Base, on_reactor, pause, program};

#[path = "../../../../tests/common/claude.rs"]
mod fake;

// The other tests of the provider beside their modules run the same fake.
pub(crate) use fake::{FAKE, Yard, after};

/// A message of the user.
fn user(text: &str) -> Message {
  Message::User { content: vec![UserContent::Text(Text::new(text))] }
}

/// One whole turn of a model.
fn asked(
  model: &Completion,
  messages: &[Message],
  settings: Value,
) -> Result<completion::CompletionResponse, CompletionError> {
  let request = CompletionRequest {
    model: None,
    preamble: Some("ENGINE ONLY".to_owned()),
    chat_history: messages.to_vec(),
    documents: Vec::new(),
    tools: Vec::new(),
    temperature: None,
    max_tokens: None,
    tool_choice: None,
    additional_params: Some(settings),
    output_schema: None,
    record_telemetry_content: false,
  };
  on_reactor(model.completion(request))
}

#[test]
fn a_turn_whose_program_stays_away_past_its_wait_names_the_program_that_it_did_not_find() {
  let yard = Yard::new("update");
  let settings = json!({"session": "chain"});
  let model = yard.claude(10_000).waiting(Duration::ZERO).completion_model("sonnet");
  yard.away();
  let no = asked(&model, &[user("first")], settings).unwrap_err();
  let bin = yard.at.join("claude");
  let said = format!("{} did not start: No such file or directory (os error 2)", bin.display());
  assert!(matches!(super::error(&no), Some(super::Error::Missing(why)) if *why == said), "{no}");
}

#[test]
fn a_message_that_the_command_line_did_not_hear_goes_whole_at_the_next_turn() {
  // The turn after the one that did not go gives the message grown again, or the same message
  // whole.
  let cases = [
    ("unheard", "second FAIL\n\nthird\n\nfourth", "third\n\nfourth"),
    ("unsent", "second FAIL\n\nthird", "third"),
  ];
  for (name, last, sent) in cases {
    let yard = Yard::new(name);
    let model = yard.claude(10_000).waiting(Duration::ZERO).completion_model("sonnet");
    let settings = json!({"session": "chain"});
    let one = asked(&model, &[user("first")], settings.clone()).unwrap();
    let answer = Message::Assistant { id: None, content: one.choice };
    let turn =
      |last: &str| asked(&model, &[user("first"), answer.clone(), user(last)], settings.clone());
    turn("second FAIL").unwrap_err();
    let bin = yard.at.join("claude");
    fs::remove_file(&bin).unwrap();
    turn("second FAIL\n\nthird").unwrap_err();
    fs::write(&bin, FAKE).unwrap();
    fs::set_permissions(&bin, fs::Permissions::from_mode(0o755)).unwrap();
    turn(last).unwrap();
    let pids = yard.pids();
    assert_eq!(pids.len(), 2, "{name}");
    let first = after(&yard.args(&pids[0]), "--session-id");
    assert_eq!(after(&yard.args(&pids[1]), "--resume"), first, "the same conversation goes on");
    let line: Value = serde_json::from_str(yard.heard().last().unwrap()).unwrap();
    assert_eq!(line["message"]["content"], json!([{"type": "text", "text": sent}]), "{name}");
  }
}

#[test]
fn a_command_line_that_starts_again_goes_on_with_the_conversation_that_its_last_turn_kept() {
  // A host that starts again, as an upgrade does, holds no conversation in memory: the command line
  // goes on with the conversation that it held, and hears only what follows, so the API reads the
  // turns before from its cache.
  let yard = Yard::new("kept");
  let kept =
    super::keeper::folder(&yard.at.join("claude"), &[]).expect("the system gives a folder");
  let settings = json!({"session": "chain"});
  let before = yard.claude(10_000).waiting(Duration::ZERO).completion_model("sonnet");
  let one = asked(&before, &[user("first")], settings.clone()).unwrap();
  drop(before);
  let answer = Message::Assistant { id: None, content: one.choice };
  let again = yard.claude(10_000).waiting(Duration::ZERO).completion_model("sonnet");
  asked(&again, &[user("first"), answer, user("second")], settings).unwrap();
  fs::remove_dir_all(&kept).ok();
  let pids = yard.pids();
  assert_eq!(pids.len(), 2);
  let first = after(&yard.args(&pids[0]), "--session-id");
  assert_eq!(after(&yard.args(&pids[1]), "--resume"), first, "the same conversation goes on");
  let line: Value = serde_json::from_str(yard.heard().last().unwrap()).unwrap();
  assert_eq!(line["message"]["content"], json!([{"type": "text", "text": "second"}]));
}

#[test]
fn a_conversation_renewed_after_a_restart_seeds_each_turn_as_the_command_line_held_it() {
  // The command line heard a framed line, which packs a turn that the request gave in place of the
  // reply that it held. A host that starts again then gets a request that does not grow out of what
  // the last turn kept, so it begins a new conversation: the turns that it seeds must stand as the
  // command line held them, or the API reads none of them from its cache.
  let yard = Yard::new("seeded");
  let dir = yard.at.join("dir");
  let accounts = vec![Account { name: "a".to_owned(), source: Source::ConfigDir(dir.clone()) }];
  let kept =
    super::keeper::folder(&yard.at.join("claude"), &[]).expect("the system gives a folder");
  let settings = json!({"session": "chain"});
  let before = yard.claude_as(accounts.clone(), Switch::default()).completion_model("sonnet");
  asked(&before, &[user("first")], settings.clone()).unwrap();
  let framed = [user("first"), Message::assistant("other"), user("second")];
  let two = asked(&before, &framed, settings.clone()).unwrap();
  drop(before);
  let again = yard.claude_as(accounts, Switch::default()).completion_model("sonnet");
  let mut renewed = framed.to_vec();
  renewed.extend([Message::assistant("changed"), user("third")]);
  asked(&again, &renewed, settings).unwrap();
  drop(two);
  fs::remove_dir_all(&kept).ok();
  let heard: Vec<Value> =
    yard.heard().iter().map(|line| serde_json::from_str(line).expect("a line is JSON")).collect();
  let pids = yard.pids();
  let id = after(&yard.args(pids.last().expect("a process ran")), "--resume").expect("it resumes");
  let projects = fs::read_dir(dir.join("projects")).expect("the seed wrote its project");
  let file =
    projects.flatten().map(|one| one.path().join(format!("{id}.jsonl"))).find(|one| one.is_file());
  let seeded = fs::read_to_string(file.expect("the seed wrote the conversation")).unwrap();
  let users: Vec<Value> = seeded
    .lines()
    .map(|line| serde_json::from_str::<Value>(line).expect("an entry is JSON"))
    .filter(|entry| entry["type"] == "user")
    .map(|entry| entry["message"]["content"].clone())
    .collect();
  let held: Vec<Value> = heard[..2].iter().map(|line| line["message"]["content"].clone()).collect();
  assert_eq!(users[..2], held[..], "the seed holds the lines that the command line heard");
}
