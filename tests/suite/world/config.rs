use std::{fs, path, path::PathBuf, process};

use serde_json::{Value, json};

use crate::yard::Yard;
use furb::{
  ear,
  skill::{Places, load, themes},
  world::config::{Change, Error, Format, Kind, Layer, Layers, Property, Setting},
};

/// A project and a config directory of a user, each empty, in a folder of the test alone, checked
/// against no claude command line, since the one of this machine answers in seconds.
fn place(name: &str) -> (Yard, Layers) {
  let at = Yard::new(format!("furb-config-{name}-{}", process::id()));
  fs::create_dir_all(at.join("project/.furb")).unwrap_or_else(|no| panic!("{no}"));
  fs::create_dir_all(at.join("user")).unwrap_or_else(|no| panic!("{no}"));
  let layers =
    Layers::new(at.join("project"), Some(at.join("user"))).claude(Some(at.join("no-claude")));
  (at, layers)
}

fn custom(model: &str) -> Value {
  json!({"protocol": "chat", "url": "http://127.0.0.1:9/v1", "key": "k", "models": {model: {"window": 8192}}})
}

fn change(key: &[&str], value: Option<Value>, layer: Layer) -> Change {
  Change { key: key.iter().map(|one| (*one).to_owned()).collect(), value, layer: Some(layer) }
}

fn setting(key: &[&str], value: Value, layer: Layer) -> Setting {
  let key = key.iter().map(|one| (*one).to_owned()).collect();
  Setting { key, value, layer: Some(layer), property: None, skill: None }
}

/// The key, the value and the layer of each setting, which the tests of the order read.
fn won(layers: &Layers) -> Vec<(String, Value, Option<Layer>)> {
  let settings = layers.get().unwrap_or_else(|no| panic!("{no}")).into_iter();
  settings.map(|one| (one.key.join("."), one.value, one.layer)).collect()
}

/// A kit in a folder of the project, which the project config turns on, and whose manifest
/// names the file of its keys.
fn keyed(at: &path::Path, name: &str, keys: &Value) {
  let root = at.join("project/.furb").join(name);
  fs::create_dir_all(&root).unwrap_or_else(|no| panic!("{no}"));
  let manifest = format!(
    "name = \"{name}\"\ndescription = \"A test.\"\nword = \"{name}.py\"\nconfig = \"keys.json\"\n"
  );
  fs::write(root.join("furb.toml"), manifest).unwrap_or_else(|no| panic!("{no}"));
  fs::write(root.join(format!("{name}.py")), "").unwrap_or_else(|no| panic!("{no}"));
  fs::write(root.join("keys.json"), keys.to_string()).unwrap_or_else(|no| panic!("{no}"));
  let config = at.join("project/.furb/config.json");
  fs::write(config, json!({"skills": {name: name}}).to_string())
    .unwrap_or_else(|no| panic!("{no}"));
}

/// A change kept as a life keeps it, which a test of no runtime waits for.
#[expect(clippy::disallowed_methods, reason = "a test of no runtime waits for the change")]
fn set(layers: &Layers, change: Change) -> Result<(), Error> {
  ear::runtime().expect("the system gives the ears a runtime").block_on(layers.set(change))
}

fn text(file: &PathBuf) -> Value {
  serde_json::from_str(&fs::read_to_string(file).unwrap_or_else(|no| panic!("{no}")))
    .unwrap_or_else(|no| panic!("{no}"))
}

#[test]
fn the_configs_give_each_key_with_the_value_and_the_layer_that_win_for_it() {
  let (at, layers) = place("get");
  fs::write(
    at.join("user/config.json"),
    json!({"max_thinking_tokens": 1, "providers": {"a": true, "b": true}}).to_string(),
  )
  .unwrap();
  fs::write(
    at.join("project/.furb/config.json"),
    json!({"providers": {"b": false}, "skills": {"x": "x"}}).to_string(),
  )
  .unwrap();
  fs::write(
    at.join("project/.furb/config.local.json"),
    json!({"max_thinking_tokens": 2}).to_string(),
  )
  .unwrap();
  let got = layers.get().unwrap();
  assert!(got.contains(&setting(&["providers", "a"], json!(true), Layer::User)), "{got:?}");
  assert!(got.contains(&setting(&["providers", "b"], json!(false), Layer::Project)), "{got:?}");
  assert!(got.contains(&setting(&["skills", "x"], json!("x"), Layer::Project)), "{got:?}");
  let thinking = got.iter().find(|one| one.key == ["max_thinking_tokens"]).unwrap();
  assert_eq!((&thinking.value, thinking.layer), (&json!(2), Some(Layer::Local)));
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn the_keys_of_furb_come_first_with_their_defaults_and_each_object_with_its_names_after_it() {
  let (at, layers) = place("schema");
  fs::write(
    at.join("project/.furb/config.json"),
    json!({"other": 1, "providers": {"b": false}, "max_thinking_tokens": 2}).to_string(),
  )
  .unwrap();
  assert_eq!(
    won(&layers),
    vec![
      ("max_thinking_tokens".to_owned(), json!(2), Some(Layer::Project)),
      ("automatic".to_owned(), json!([]), None),
      ("fallbacks".to_owned(), json!([]), None),
      ("scratch_days".to_owned(), json!(7), None),
      ("classes".to_owned(), json!({}), None),
      ("program_status".to_owned(), json!(true), None),
      ("theme".to_owned(), json!("furb"), None),
      ("providers".to_owned(), json!({"b": false}), None),
      ("providers.b".to_owned(), json!(false), Some(Layer::Project)),
      ("skills".to_owned(), json!({}), None),
      // The keys of each official kit that plays come after those of furb.
      ("naming.actor".to_owned(), json!(""), None),
      ("other".to_owned(), json!(1), Some(Layer::Project)),
    ]
  );
  let first = layers.get().unwrap().into_iter().next().unwrap();
  assert_eq!(first.property.map(|one| one.kind), Some(Kind::Integer));
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_skill_adds_the_keys_of_its_schema_under_its_name() {
  let (at, layers) = place("kit");
  let keys = json!({"properties": {
    "folder": {"type": "string", "default": "notes", "description": "Where notes go."},
    "mode": {"type": "string", "enum": ["a", "b"]},
    "readers": {"type": "array", "items": {"type": "string", "format": "actor"}},
    "since": {"type": "string", "format": "date"},
  }});
  keyed(&at, "notes", &keys);
  set(&layers, change(&["notes", "mode"], Some(json!("b")), Layer::Local)).unwrap();
  let got = layers.get().unwrap();
  let folder = got.iter().find(|one| one.key == ["notes", "folder"]).unwrap();
  assert_eq!(
    (&folder.value, folder.layer, folder.skill.as_deref()),
    (&json!("notes"), None, Some("notes"))
  );
  let property = Property {
    kind: Kind::String,
    default: json!("notes"),
    description: "Where notes go.".to_owned(),
    ..Property::default()
  };
  assert_eq!(folder.property.as_ref(), Some(&property));
  // A list says what each of its values is, and a format that furb does not know says nothing.
  let property = |name: &str| {
    let one = got.iter().find(|one| one.key == ["notes", name]).unwrap();
    one.property.clone().unwrap()
  };
  let items = Property { format: Some(Format::Actor), ..Property::default() };
  assert_eq!(property("readers").items.as_deref(), Some(&items));
  assert_eq!(property("since"), Property::default());
  let mode = got.iter().find(|one| one.key == ["notes", "mode"]).unwrap();
  assert_eq!((&mode.value, mode.layer), (&json!("b"), Some(Layer::Local)));
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_value_that_the_property_of_its_key_does_not_take_is_refused_and_writes_nothing() {
  let (at, layers) = place("kind");
  keyed(&at, "notes", &json!({"properties": {"mode": {"type": "string", "enum": ["a", "b"]}}}));
  let before = fs::read_to_string(at.join("project/.furb/config.json")).unwrap();
  let refused = set(&layers, change(&["scratch_days"], Some(json!("no")), Layer::Project));
  assert!(
    matches!(&refused, Err(Error::Value { key, .. }) if key == "scratch_days"),
    "{refused:?}"
  );
  let refused = set(&layers, change(&["notes", "mode"], Some(json!("c")), Layer::Project));
  assert_eq!(
    refused.map_err(|no| no.to_string()),
    Err(r#"The key notes.mode takes one of "a", "b", and "c" is not"#.to_owned())
  );
  // Each value of a list and of an object of furb is of the kind that its key says.
  let refused = |key: &[&str], value: Value| {
    set(&layers, change(key, Some(value), Layer::Project)).map_err(|no| no.to_string())
  };
  let class = r#"The key classes.m takes one of "cheap", "dear", and "fast" is not"#;
  assert_eq!(refused(&["classes", "m"], json!("fast")), Err(class.to_owned()));
  let list = "The key fallbacks takes an array, each value an actor, and [3] is not";
  assert_eq!(refused(&["fallbacks"], json!([3])), Err(list.to_owned()));
  assert_eq!(fs::read_to_string(at.join("project/.furb/config.json")).unwrap(), before);
  set(&layers, change(&["scratch_days"], None, Layer::Project)).unwrap();
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_skill_that_takes_a_name_of_furb_does_not_load_and_names_no_key() {
  let (at, layers) = place("clash");
  keyed(&at, "providers", &json!({"properties": {"x": {"type": "string", "default": "y"}}}));
  let no = load("providers", &at.join("project/.furb/providers")).unwrap_err();
  assert!(no.message().contains("The name providers is a key of furb in the configs"));
  let got = layers.get().unwrap();
  assert!(
    got
      .iter()
      .all(|one| one.skill.as_deref() != Some("providers") && one.key != ["providers", "x"])
  );
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_change_lands_in_its_layer_and_a_flag_on_a_provider_keeps_its_settings() {
  let (at, layers) = place("set");
  let project = at.join("project/.furb/config.json");
  fs::write(&project, json!({"max_thinking_tokens": 0}).to_string()).unwrap();
  set(&layers, change(&["providers", "strata"], Some(custom("qwen")), Layer::Project)).unwrap();
  set(&layers, change(&["providers", "strata"], Some(json!(false)), Layer::Project)).unwrap();
  let mut off = custom("qwen");
  off["enabled"] = json!(false);
  assert_eq!(text(&project), json!({"max_thinking_tokens": 0, "providers": {"strata": off}}));
  assert!(fs::read_to_string(&project).unwrap().ends_with("}\n"), "the config ends its last line");
  set(&layers, change(&["providers", "other"], Some(custom("m")), Layer::Local)).unwrap();
  assert_eq!(
    text(&at.join("project/.furb/config.local.json")),
    json!({"providers": {"other": custom("m")}})
  );
  assert!(!at.join("user/config.json").exists(), "no change reaches another layer");
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_change_with_no_value_takes_its_key_out_of_its_layer() {
  let (at, layers) = place("out");
  let local = at.join("project/.furb/config.local.json");
  fs::write(
    &local,
    json!({"providers": {"strata": custom("qwen")}, "max_thinking_tokens": 0}).to_string(),
  )
  .unwrap();
  set(&layers, change(&["providers", "strata"], None, Layer::Local)).unwrap();
  set(&layers, change(&["max_thinking_tokens"], None, Layer::Local)).unwrap();
  assert_eq!(text(&local), json!({"providers": {}}));
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_change_that_the_catalog_refuses_puts_its_config_back_as_it_was() {
  let (at, layers) = place("back");
  let refused = set(&layers, change(&["providers", "nothing"], Some(json!(true)), Layer::Project));
  assert!(matches!(refused, Err(Error::Refused(_))), "{refused:?}");
  assert!(
    !at.join("project/.furb/config.json").exists(),
    "a config that was not there is not there"
  );
  let local = at.join("project/.furb/config.local.json");
  let before = "{\"max_thinking_tokens\":   0}\n";
  fs::write(&local, before).unwrap();
  let refused =
    set(&layers, change(&["providers", "bad name"], Some(custom("qwen")), Layer::Local));
  assert!(matches!(refused, Err(Error::Refused(_))), "{refused:?}");
  assert_eq!(fs::read_to_string(&local).unwrap(), before, "the config stands as its text was");
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_key_of_no_name_or_of_three_names_is_refused_and_writes_nothing() {
  let (at, layers) = place("key");
  for key in [&[][..], &["a", "b", "c"][..]] {
    let refused = set(&layers, change(key, Some(json!(1)), Layer::Project));
    assert!(matches!(refused, Err(Error::Key(_))), "{refused:?}");
  }
  assert!(!at.join("project/.furb/config.json").exists());
  fs::remove_dir_all(at).unwrap();
}
#[test]
fn a_flag_on_an_object_that_is_no_provider_is_written_as_it_is() {
  let (at, layers) = place("flag");
  let project = at.join("project/.furb/config.json");
  set(&layers, change(&["notes"], Some(json!({"folder": "journal"})), Layer::Project)).unwrap();
  set(&layers, change(&["notes"], Some(json!(true)), Layer::Project)).unwrap();
  assert_eq!(text(&project), json!({"notes": true}));
  fs::remove_dir_all(at).unwrap();
}

#[test]
fn a_skill_whose_file_of_keys_is_missing_or_no_schema_names_no_key_and_a_config_turns_it_off() {
  for (name, keys) in [("broken", Some("{not json")), ("missing", None)] {
    let (at, layers) = place(name);
    keyed(&at, name, &json!({"properties": {}}));
    let file = at.join("project/.furb").join(name).join("keys.json");
    match keys {
      Some(text) => fs::write(&file, text).unwrap(),
      None => fs::remove_file(&file).unwrap(),
    }
    assert!(layers.get().unwrap().iter().all(|one| one.skill.as_deref() != Some(name)));
    set(&layers, change(&["skills", name], Some(json!(false)), Layer::Project)).unwrap();
    let config = at.join("project/.furb/config.json");
    assert_eq!(text(&config), json!({"skills": {name: false}}));
    assert!(layers.get().is_ok());
  }
}

#[cfg(unix)]
#[test]
fn a_config_that_a_change_writes_is_the_users_alone_whatever_mode_it_had() {
  use std::os::unix::fs::PermissionsExt;
  let (at, layers) = place("owner");
  let (project, local) =
    (at.join("project/.furb/config.json"), at.join("project/.furb/config.local.json"));
  fs::write(&project, "{}\n").unwrap();
  fs::set_permissions(&project, fs::Permissions::from_mode(0o751)).unwrap();
  set(&layers, change(&["max_thinking_tokens"], Some(json!(0)), Layer::Project)).unwrap();
  set(&layers, change(&["max_thinking_tokens"], Some(json!(0)), Layer::Local)).unwrap();
  let mode = |file: &PathBuf| fs::metadata(file).unwrap().permissions().mode() & 0o7777;
  assert_eq!((mode(&project), mode(&local)), (0o600, 0o600));
}

/// A theme of a folder of themes, which is an empty file: a test of the names reads no color.
fn theme(folder: &path::Path, name: &str) -> PathBuf {
  fs::create_dir_all(folder).unwrap_or_else(|no| panic!("{no}"));
  let path = folder.join(format!("{name}.toml"));
  fs::write(&path, "").unwrap_or_else(|no| panic!("{no}"));
  path
}

#[test]
fn the_key_of_the_theme_takes_each_theme_of_a_kit_that_plays_of_the_user_and_of_the_project() {
  let (at, layers) = place("themes");
  let kit = at.join("kit");
  theme(&kit.join("looks"), "dusk");
  theme(&kit.join("looks"), "dawn");
  // No file takes the name of the theme that the window carries, and only a file of TOML is one.
  theme(&kit.join("looks"), "furb");
  fs::write(kit.join("looks/README.md"), "").unwrap();
  let manifest = "name = \"kit\"\ndescription = \"A test.\"\nthemes = \"looks\"\n";
  fs::write(kit.join("furb.toml"), manifest).unwrap();
  theme(&at.join("user/themes"), "dusk");
  theme(&at.join("user/themes"), "noon");
  let last = theme(&at.join("project/.furb/themes"), "noon");
  let takes = || {
    let own = layers.get().unwrap().into_iter().find(|one| one.key == ["theme"]).unwrap();
    own.property.unwrap().values
  };
  assert_eq!(takes(), [json!("furb"), json!("dusk"), json!("noon")]);
  fs::write(at.join("user/config.json"), json!({"skills": {"kit": kit}}).to_string()).unwrap();
  assert_eq!(takes(), [json!("furb"), json!("dawn"), json!("dusk"), json!("noon")]);
  // A theme of the user wins over one of a kit, and one of the project over both.
  let places = Places { config: at.join("user"), home: None };
  let found = themes(&places, &at.join("project")).unwrap();
  assert_eq!(found["dusk"], at.join("user/themes/dusk.toml"));
  assert_eq!(found["noon"], last);
  // A pick goes to the config of the user, and one of no theme is refused.
  let pick = |name: &str| {
    set(&layers, Change { key: vec!["theme".to_owned()], value: Some(json!(name)), layer: None })
  };
  assert!(pick("midnight").is_err());
  pick("dawn").unwrap();
  assert_eq!(text(&at.join("user/config.json"))["theme"], json!("dawn"));
  fs::remove_dir_all(at).unwrap();
}
