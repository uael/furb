//! The reads of a machine that the operator waits for, as its settings and its models: the client
//! asks each once the machine can answer, again after a loss, and never in a loop after a refusal,
//! whose reason it keeps.

use furb_client::{Asked, Client, Link, Listing, Opened, Target, Thread, Told};
use furb_wire::{
  ProtocolError,
  config::{Layer, Setting},
  protocol::{Config, Frame, Verb},
};
use serde_json::Value;

/// The record of the session that the input sends to.
const LIFE: &str = "/w/.furb/sessions/one.jsonl";

/// A client of one machine, whose connection stands at a link, with its input on [`LIFE`].
fn client(link: Link) -> Client {
  let told = Told { name: "mac".to_owned(), login: "ada".to_owned(), link, ..Told::default() };
  let mut client = Client::new(vec![told], "/w".to_owned());
  client.aim = Some(Target::Session(0, LIFE.to_owned()));
  client
}

/// How many requests of a kind the client asks now.
fn asks(client: &mut Client, asked: &Asked) -> usize {
  client.asks_due(false).iter().filter(|one| one.2 == *asked).count()
}

#[test]
fn the_settings_go_once_their_machine_answers_and_again_after_its_loss() {
  let mut client = client(Link::Lost("the stream ended".to_owned()));
  client.read_settings(false).unwrap();
  assert_eq!(asks(&mut client, &Asked::Settings), 0);
  client.machines[0].link = Link::Listed;
  assert_eq!(asks(&mut client, &Asked::Settings), 1);
  assert_eq!(asks(&mut client, &Asked::Settings), 0);
  client.configured(&Asked::Settings, None);
  assert_eq!(asks(&mut client, &Asked::Settings), 1);
}

#[test]
fn a_refused_read_of_the_settings_keeps_why_and_goes_again_when_the_operator_asks() {
  let mut client = client(Link::Listed);
  client.read_settings(false).unwrap();
  assert_eq!(asks(&mut client, &Asked::Settings), 1);
  let error = ProtocolError::Closed { life: LIFE.to_owned() };
  let refused = Frame::Refused { id: Some(2), why: error.to_string(), error };
  client.configured(&Asked::Settings, Some(refused));
  let why = "This session rests: a message to it opens it.".to_owned();
  assert_eq!(client.settings.as_ref().unwrap().read, Some(Err(why)));
  assert_eq!(asks(&mut client, &Asked::Settings), 0);
  client.read_again();
  assert_eq!(client.settings.as_ref().unwrap().read, None);
  assert_eq!(asks(&mut client, &Asked::Settings), 1);
}

#[test]
fn a_change_of_a_setting_for_a_machine_that_is_away_says_so_and_never_goes_later() {
  let mut client = client(Link::Listed);
  client.read_settings(false).unwrap();
  asks(&mut client, &Asked::Settings);
  let setting = Setting {
    key: vec!["automatic".to_owned()],
    value: Value::Bool(true),
    layer: None,
    property: None,
    skill: None,
  };
  client.settings.as_mut().unwrap().read = Some(Ok(vec![setting]));
  client.machines[0].link = Link::Lost("the stream ended".to_owned());
  assert!(client.step_setting(0));
  let notice = client.notice.clone().unwrap_or_default();
  assert!(notice.starts_with("mac is away, so nothing went."), "{notice}");
  client.machines[0].link = Link::Listed;
  assert_eq!(asks(&mut client, &Asked::Setting(vec!["automatic".to_owned()])), 0);
}

#[test]
fn a_change_of_a_setting_goes_to_the_layer_that_gives_it_when_the_scope_of_its_key_would_lose() {
  let mut client = client(Link::Listed);
  client.read_settings(false).unwrap();
  asks(&mut client, &Asked::Settings);
  let setting = |layer| Setting {
    key: vec!["program_status".to_owned()],
    value: Value::Bool(true),
    layer: Some(layer),
    property: None,
    skill: None,
  };
  for (gives, writes) in [(Layer::User, Layer::Project), (Layer::Local, Layer::Local)] {
    client.settings.as_mut().unwrap().read = Some(Ok(vec![setting(gives)]));
    assert!(client.step_setting(0));
    let due = client.asks_due(false).into_iter().map(|one| one.1);
    let sent: Vec<Config> = due
      .filter_map(|verb| if let Verb::Config { config, .. } = verb { Some(config) } else { None })
      .collect();
    let key = vec!["program_status".to_owned()];
    let value = Some(Value::Bool(false));
    assert_eq!(sent, [Config::Set { key, value, layer: Some(writes) }]);
  }
}

#[test]
fn a_catalog_that_gave_no_models_is_asked_again_only_when_the_operator_asks() {
  let mut client = client(Link::Listed);
  assert_eq!(client.models_due().len(), 1);
  client.machines[0].unlisted = Some("no key of a provider".to_owned());
  assert_eq!(client.models_due().len(), 0);
  client.machines[0].unlisted = None;
  assert_eq!(client.models_due().len(), 1);
}

#[test]
fn the_accounts_of_a_folder_of_the_home_are_asked_by_its_whole_path_and_a_refusal_keeps_why() {
  let mut client = client(Link::Listed);
  client.machines[0].home = Some("/home/ada".to_owned());
  let key = (0, LIFE.to_owned(), "prompt1".to_owned());
  let thread = Thread { key: key.clone(), folder: Some("~/w".to_owned()), ..Thread::default() };
  client.thread = Some(Opened { thread, ..Opened::default() });
  client.aim = Some(Target::Thread(key));
  let asked = |client: &mut Client| -> Vec<Verb> {
    let due = client.asks_due(false).into_iter().map(|one| one.1);
    due.filter(|one| matches!(one, Verb::Accounts { .. })).collect()
  };
  let whole = Verb::Accounts { cwd: Some("/home/ada/w".to_owned()), config: None };
  assert_eq!(asked(&mut client), [whole]);
  let error = ProtocolError::Refused { why: "no account is named old".to_owned() };
  let why = error.to_string();
  let refused = Frame::Refused { id: Some(2), why: why.clone(), error };
  client.answered(0, Asked::Accounts("~/w".to_owned()), Some(refused));
  assert_eq!(client.accounts(), Err(why.as_str()));
  assert!(asked(&mut client).is_empty(), "a refusal is asked again at once");
}

#[test]
fn a_refusal_of_a_request_that_the_client_forgot_leaves_the_connection_as_it_stands() {
  let mut client = client(Link::Listed);
  let refused = |id| {
    let error = ProtocolError::Closed { life: LIFE.to_owned() };
    Ok(Frame::Refused { id: Some(id), why: error.to_string(), error })
  };
  // The operator left the thread whose page the machine refuses.
  assert_eq!(client.listed(0, refused(7), 0), Listing::Same);
  assert_eq!(client.machines[0].link, Link::Listed);
  // The refusal of the hello ends the connection.
  assert!(matches!(client.listed(0, refused(0), 0), Listing::Lost(_)));
}
