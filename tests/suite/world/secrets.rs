//! The secrets of the configs of a life, which the World masks before the life holds a fact.

use std::{fs, process};

use crate::{
  opened::{closed, opening},
  yard::Yard,
};

/// The key of a provider of the user config, which no word of the test holds whole.
const KEY: &str = "sk-test-0f6e3b1a9c";

#[test]
fn a_command_that_prints_the_key_of_a_provider_leaves_no_key_in_the_record() {
  let at = Yard::new(format!("furb-secrets-printed-{}", process::id()));
  let config = at.join("config");
  let provider = format!(
    r#"{{"providers": {{"probe": {{"protocol": "chat", "url": "http://127.0.0.1:9/v1", "key": "{KEY}",
    "models": {{"one": {{"window": 8192}}}}}}}}}}"#
  );
  let written =
    fs::create_dir_all(&config).and_then(|()| fs::write(config.join("config.json"), provider));
  written.unwrap_or_else(|no| panic!("{no}"));
  let mut life = opening(&at, true).boot::<String>([]).unwrap_or_else(|no| panic!("{no}")).0;
  // The command joins two halves of the key, so the word and the command hold no whole key.
  let (head, tail) = KEY.split_at(8);
  let word = format!("close((await bash('echo \"{head}\"\"{tail}\"')).stdout.content.strip())");
  let read = closed(&mut life, &word);
  drop(life);
  let read = read.as_ref().as_str().unwrap_or_default().to_owned();
  assert!(
    !read.is_empty() && !read.contains(KEY),
    "the word reads a mark in place of the key: {read:?}"
  );
  let record = fs::read_to_string(at.join("record.jsonl")).unwrap_or_else(|no| panic!("{no}"));
  assert!(!record.contains(KEY), "the record holds no key of a provider");
}
