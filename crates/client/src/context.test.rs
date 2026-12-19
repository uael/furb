//! The kinds of what an answer read are private to the client, and no door gives them but the box
//! of the context of a window, which reads them from a machine.

use serde_json::json;

use super::{Content, kinds};

#[test]
fn the_engine_counts_the_system_prompt_at_the_tokens_of_a_character_that_the_last_answer_read() {
  // The last answer read the system prompt and 800 characters of turns, 1100 characters for 2200
  // tokens. The first answer read fewer tokens for each character, which counts for nothing.
  let turns = [
    json!(["user", "x".repeat(700), null, null]),
    json!(["assistant", "", [500, 0, 0, 0, 0.0], null]),
    json!(["user", "y".repeat(100), null, null]),
    json!(["assistant", "", [2200, 0, 0, 0, 0.0], null]),
  ];
  let kinds = kinds(&turns, &"s".repeat(300), Some(2200));
  assert_eq!(kinds, vec![(Content::Engine, 600), (Content::Turns, 1600)]);
}

#[test]
fn a_turn_of_the_model_that_a_compaction_kept_gives_no_tokens_of_a_character() {
  // A compaction kept a turn of the model with the usage of the chain before it, which read far
  // more. The answer of this chain read 1100 tokens for 1100 characters.
  let turns = [
    json!(["user", "x".repeat(700), null, null]),
    json!(["assistant", "", [140_000, 0, 0, 0, 0.0], null]),
    json!(["user", "y".repeat(100), null, null]),
    json!(["assistant", "", [1100, 0, 0, 0, 0.0], null]),
  ];
  let kinds = kinds(&turns, &"s".repeat(300), Some(1100));
  assert_eq!(kinds, vec![(Content::Engine, 300), (Content::Turns, 800)]);
}

#[test]
fn an_answer_that_told_no_usage_gives_no_tokens_of_a_character() {
  // A reply cut before its stream told its usage says a read of 0 tokens. The last answer that
  // told one read 1100 tokens for 1100 characters.
  let turns = [
    json!(["user", "x".repeat(700), null, null]),
    json!(["assistant", "", [0, 0, 0, 0, 0.0], null]),
    json!(["user", "y".repeat(100), null, null]),
    json!(["assistant", "", [1100, 0, 0, 0, 0.0], null]),
    json!(["assistant", "", [0, 0, 0, 0, 0.0], null]),
  ];
  let kinds = kinds(&turns, &"s".repeat(300), Some(1100));
  assert_eq!(kinds, vec![(Content::Engine, 300), (Content::Turns, 800)]);
}

#[test]
fn turns_that_no_answer_read_count_their_characters_at_the_tokens_of_a_character_of_most_models() {
  // A compaction kept the doctrine and a turn of the model, with usage of the chain before it,
  // which counts for nothing: 350 characters of the system prompt, 70 of the doctrine and 700 of
  // turns, at 3.5 characters for each token.
  let doctrine = format!("#read1\nread1_path = '~/w/DOCTRINE.md'\n{}", "d".repeat(32));
  let turns = [
    json!(["user", doctrine, null, null]),
    json!(["assistant", "x".repeat(700), [140_000, 0, 0, 0, 0.0], null]),
  ];
  let kinds = kinds(&turns, &"s".repeat(350), None);
  assert_eq!(kinds, vec![(Content::Engine, 100), (Content::Doctrine, 20), (Content::Turns, 200)]);
}

#[test]
fn a_local_memory_file_counts_as_memory() {
  // The answer read a paragraph of the local memory file of a folder and a paragraph of a file,
  // one token for each character.
  let local = "#read1\nread1_path = '~/w/AGENTS.local.md'\nread1_text = 'x'\n\n";
  let told = format!("{local}#read2\nread2_path = '~/w/a.txt'\nread2_text = 'y'");
  let (local, all) = (u64::try_from(local.len()).unwrap(), u64::try_from(told.len()).unwrap());
  #[expect(clippy::cast_precision_loss, reason = "the turn holds far fewer characters than 2^52")]
  let turns =
    [json!(["user", told, null, null]), json!(["assistant", "", [all as f64, 0, 0, 0, 0.0], null])];
  assert_eq!(
    kinds(&turns, "", Some(all)),
    vec![(Content::Memory, local), (Content::Turns, all - local)]
  );
}
