//! The editor of a setting, as each client drives it: what the machine gives and what stands
//! beside a new part say what the part can be.

use furb_client::{Asked, Client, Edit, Link, Target, Told};
use furb_wire::protocol::{Answer, Frame, Model};
use serde_json::{Value, json};

/// A client that reads the settings that a machine gave, whose catalog offers one model.
fn reading(settings: Value) -> Result<Client, String> {
  let model = Model {
    name: "claude-cli:opus".to_owned(),
    efforts: vec!["low".to_owned(), "high".to_owned()],
    effort: None,
    window: 200_000,
    images: true,
  };
  let told = Told {
    name: "mac".to_owned(),
    link: Link::Listed,
    models: Some(vec![model]),
    ..Told::default()
  };
  let mut client = Client::new(vec![told], "/w".to_owned());
  client.aim = Some(Target::Session(0, "/w/.furb/sessions/one.jsonl".to_owned()));
  client.read_settings(false)?;
  let values = serde_json::from_value(settings).map_err(|why| why.to_string())?;
  let answer = Answer::Values(values);
  client.configured(&Asked::Settings, Some(Frame::Reply { id: 1, answer }));
  Ok(client)
}

#[test]
fn a_new_object_offers_the_names_of_those_beside_it_and_takes_the_kind_of_their_values() {
  let accounts = json!({"accounts": [{"name": "home", "token_file": "~/home"}]});
  let mut client = reading(json!([
    {"key": ["providers"], "value": {"claude-cli": accounts}, "property": {"type": "object"}},
    {"key": ["providers", "claude-cli"], "value": accounts, "layer": "user"},
  ]))
  .unwrap();
  client.open_setting(1);
  client.edit(Edit::Open("/accounts".to_owned()), "");
  client.edit(Edit::Add, "");
  client.edit(Edit::Add, "");
  assert_eq!(client.edit_offers(), [json!("name"), json!("token_file")]);
  // The name of an account is a text beside the others, also when it reads as a number.
  client.edit(Edit::Take(json!("name")), "");
  client.edit(Edit::Write, "7");
  assert_eq!(client.part(), Some(&json!({"name": "7"})));
  client.edit(Edit::Add, "");
  assert_eq!(client.edit_offers(), [json!("token_file")]);
  // A new provider begins as names with values, as the one beside it.
  client.open_setting(0);
  client.edit(Edit::Write, "office");
  assert_eq!(client.part(), Some(&json!({})));
  client.edit(Edit::Add, "");
  assert_eq!(client.edit_offers(), [json!("accounts")]);
  client.edit(Edit::Take(json!("accounts")), "");
  assert_eq!(client.part(), Some(&json!([])));
}

#[test]
fn a_list_of_actors_offers_each_actor_of_the_machine_that_it_does_not_hold() {
  let actors = json!({"type": "array", "items": {"type": "string", "format": "actor"}});
  let held = json!(["claude-cli:opus/low"]);
  let mut client =
    reading(json!([{"key": ["fallbacks"], "value": held, "property": actors}])).unwrap();
  client.open_setting(0);
  client.edit(Edit::Add, "");
  assert_eq!(client.edit_offers(), [json!("claude-cli:opus"), json!("claude-cli:opus/high")]);
  // The value that he changes stays among what it can be.
  client.edit(Edit::Open("/0".to_owned()), "");
  assert_eq!(client.edit_offers().len(), 3);
}
