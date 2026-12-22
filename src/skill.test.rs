//! What a kit that the crate carries gives, on a kit that no build carries: each official kit is a
//! file of the build, and none gives models or a window part, so only a test of the module gives
//! one that does.

use std::{env, fs, process};

use super::{Files, Place, Places};

const CARRIED: Files = &[
  (
    "furb.toml",
    "name = \"say\"\nword = \"say.py\"\nconfig = \"keys.json\"\nmodels = \"models.json\"\nwindow = \"part.py\"\n",
  ),
  ("say.py", "said = 1\n"),
  ("keys.json", "{\"properties\": {}}"),
  ("models.json", "{\"say\": {\"window\": 200000}}"),
  ("part.py", "import terms\n"),
  ("terms.py", "TERMS = []\n"),
];

#[test]
fn a_carried_kit_gives_its_keys_its_models_and_a_window_part_that_stands_beside_each_of_its_files_but_its_word()
 {
  let kit = Place::Shipped(CARRIED);
  assert_eq!(kit.text(|kit| kit.config).as_deref(), Some("{\"properties\": {}}"));
  assert_eq!(kit.text(|kit| kit.models).as_deref(), Some("{\"say\": {\"window\": 200000}}"));
  assert_eq!(kit.text(|kit| kit.process), None, "a manifest that names no process gives none");
  let config = env::temp_dir().join(format!("furb-carried-{}", process::id()));
  let places = Places { config: config.clone(), home: None };
  let part = kit.path("say", &places, |kit| kit.window).expect("the window part stands");
  for (name, text) in CARRIED {
    let beside = fs::read_to_string(part.with_file_name(name)).ok();
    assert_eq!(beside.as_deref(), (*name != "say.py").then_some(*text), "{name}");
  }
  fs::remove_dir_all(config).expect("the copy goes");
}
