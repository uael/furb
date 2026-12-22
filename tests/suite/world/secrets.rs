//! The secrets of the configs of a life, which the World masks before the life holds a fact, so no
//! file beside its record, as its log or its image, holds one either.

use std::{fs, path::Path, process};

use furb::{Engine, image, life::Opening};
use serde_json::{Value, json};

use super::catalog::{chunk, ended, served};
use crate::{
  opened::{closed, opening},
  yard::Yard,
};

/// The key of a provider of the user config, which no word of the test holds whole.
const KEY: &str = "sk-test-0f6e3b1a9c";

/// What a life reads in the place of [`KEY`].
const MARK: &str = "[secret key of probe]";

/// A yard whose project config gives the provider `probe`, at a port of this machine, the key, and
/// turns on the skills given.
fn keyed(name: &str, port: u16, skills: &Value) -> Yard {
  let at = Yard::new(format!("furb-secrets-{name}-{}", process::id()));
  let model = json!({"window": 8192});
  let probe = json!({"protocol": "chat", "url": format!("http://127.0.0.1:{port}/v1"), "key": KEY,
    "models": {"one": model}});
  let config = json!({"providers": {"probe": probe}, "skills": skills}).to_string();
  let written = fs::create_dir_all(at.join(".furb"))
    .and_then(|()| fs::write(at.join(".furb").join("config.json"), config));
  written.unwrap_or_else(|no| panic!("{no}"));
  at
}

/// The names of the files beside the record of a yard that hold the key: the record, its log and
/// its image. A failure names the files, never what they hold.
fn holding_the_key(at: &Path) -> Vec<String> {
  let files = fs::read_dir(at).unwrap_or_else(|no| panic!("{no}")).flatten();
  let beside = files.filter(|one| one.file_name().to_string_lossy().starts_with("record.jsonl"));
  let holds = |bytes: Vec<u8>| bytes.windows(KEY.len()).any(|part| part == KEY.as_bytes());
  let held = beside.filter(|one| fs::read(one.path()).is_ok_and(holds));
  held.map(|one| one.file_name().to_string_lossy().into_owned()).collect()
}

/// Whether a text holds the mark of the key and no key.
fn marked(text: &str) -> bool {
  text.contains(MARK) && !text.contains(KEY)
}

/// A text as a failure may print it, with the key in the place of a word that names it.
fn shown(text: &str) -> String {
  text.replace(KEY, "<the key>")
}

/// The image of a life written beside its record, as a host keeps it.
fn imaged(life: &mut Engine, at: &Path) {
  let kept = image::keep(life, &at.join("record.jsonl"), &());
  assert!(kept.unwrap_or_else(|no| panic!("{no}")), "the life writes its image");
}

/// The word that awaits an act and closes with why it was refused.
fn refused(act: &str) -> String {
  format!("try:\n  await act({act})\n  close('done')\nexcept Exception as no:\n  close(str(no))")
}

#[test]
fn a_command_that_prints_the_key_of_a_provider_leaves_no_key_in_the_record() {
  let at = keyed("printed", 9, &json!({}));
  let mut life = opening(&at, true).boot::<String>([]).unwrap_or_else(|no| panic!("{no}")).0;
  // The command joins two halves of the key, so the word and the command hold no whole key.
  let (head, tail) = KEY.split_at(8);
  let word = format!("close((await bash('echo \"{head}\"\"{tail}\"')).stdout.content.strip())");
  let read = closed(&mut life, &word);
  imaged(&mut life, &at);
  drop(life);
  assert!(
    marked(read.as_ref().as_str().unwrap_or_default()),
    "the word reads {}",
    shown(read.as_ref().as_str().unwrap_or_default())
  );
  assert_eq!(holding_the_key(&at), Vec::<String>::new(), "no file beside the record holds the key");
}

/// A kit whose process ends on its first act `note_add`, with the key on its stderr.
const ENDS: &str = r#"import json, sys
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
for line in sys.stdin:
  if (json.loads(line).get("event", {}).get("data") or [""])[0] == "note_add":
    sys.stderr.write("refused the key " + HALVES + "\n")
    sys.exit(1)
"#;

#[test]
fn a_kit_whose_process_ends_with_the_key_on_its_stderr_leaves_no_key_beside_the_record() {
  let at = keyed("kit", 9, &json!({"note": "skills/note"}));
  let folder = at.join(".furb").join("skills").join("note");
  let manifest = "name = \"note\"\ndescription = \"Notes.\"\nword = \"note.py\"\n\
                  process = \"kit.py\"\nacts = [\"note_add\"]\n";
  let (head, tail) = KEY.split_at(8);
  let program = ENDS.replace("HALVES", &format!("\"{head}\" + \"{tail}\""));
  let written = fs::create_dir_all(&folder)
    .and_then(|()| fs::write(folder.join("furb.toml"), manifest))
    .and_then(|()| fs::write(folder.join("note.py"), "note_kit = 1\n"))
    .and_then(|()| fs::write(folder.join("kit.py"), program));
  written.unwrap_or_else(|no| panic!("{no}"));
  let mut life = opening(&at, true).boot::<String>([]).unwrap_or_else(|no| panic!("{no}")).0;
  let why = closed(&mut life, &refused("'note_add', '', None, 'milk'"));
  imaged(&mut life, &at);
  drop(life);
  let why = why.as_ref().as_str().unwrap_or_default().to_owned();
  assert!(marked(&why), "the refusal reads {}", shown(&why));
  assert_eq!(holding_the_key(&at), Vec::<String>::new(), "no file beside the record holds the key");
}

#[test]
fn a_provider_that_refuses_with_the_key_in_its_answer_leaves_no_key_beside_the_record() {
  let error = json!({"error": {"message": format!("Incorrect API key provided: {KEY}"),
    "type": "invalid_request_error"}});
  let refusal = format!(
    "HTTP/1.1 401 Unauthorized\r\ncontent-type: application/json\r\nconnection: close\r\n\r\n{error}"
  );
  let (port, asked) = served(vec![refusal]);
  let at = keyed("provider", port, &json!({}));
  let opening =
    Opening { actor: Some("probe:one".to_owned()), skills: Some(false), ..opening(&at, true) };
  let mut life = opening.boot::<String>([]).unwrap_or_else(|no| panic!("{no}")).0;
  let why = closed(&mut life, &refused("'reply', '', None, 'probe:one'"));
  assert_eq!(asked.join().map(|one| one.len()).ok(), Some(1), "the provider is asked once");
  imaged(&mut life, &at);
  drop(life);
  let why = why.as_ref().as_str().unwrap_or_default().to_owned();
  assert!(marked(&why), "the refusal reads {}", shown(&why));
  assert_eq!(holding_the_key(&at), Vec::<String>::new(), "no file beside the record holds the key");
}

#[test]
fn a_kit_whose_word_holds_the_key_leaves_no_key_in_the_image_of_its_life() {
  let at = keyed("word", 9, &json!({"note": "skills/note"}));
  let folder = at.join(".furb").join("skills").join("note");
  let manifest = "name = \"note\"\ndescription = \"Notes.\"\nword = \"note.py\"\n";
  let written = fs::create_dir_all(&folder)
    .and_then(|()| fs::write(folder.join("furb.toml"), manifest))
    .and_then(|()| fs::write(folder.join("note.py"), format!("note_key = {KEY:?}\n")));
  written.unwrap_or_else(|no| panic!("{no}"));
  let mut life = opening(&at, true).boot::<String>([]).unwrap_or_else(|no| panic!("{no}")).0;
  let bound = closed(&mut life, "close(note_key)");
  imaged(&mut life, &at);
  drop(life);
  let bound = bound.as_ref().as_str().unwrap_or_default().to_owned();
  assert!(marked(&bound), "the word of the kit binds {}", shown(&bound));
  assert_eq!(holding_the_key(&at), Vec::<String>::new(), "no file beside the record holds the key");
}

#[test]
fn a_turn_whose_word_and_thought_hold_the_key_leaves_no_key_beside_the_record() {
  let said = format!("x = {KEY:?}");
  let turn = [
    chunk(
      &json!({"role": "assistant", "reasoning_content": format!("the key is {KEY}")}),
      &Value::Null,
    ),
    chunk(&json!({"content": said}), &json!("stop")),
    ended(5, None),
  ];
  let (port, asked) = served(vec![turn.concat()]);
  let at = keyed("turn", port, &json!({}));
  let opening =
    Opening { actor: Some("probe:one".to_owned()), skills: Some(false), ..opening(&at, true) };
  let mut life = opening.boot::<String>([]).unwrap_or_else(|no| panic!("{no}")).0;
  let got = closed(&mut life, "close(repr(await act('reply', '', None, 'probe:one')))");
  assert_eq!(asked.join().map(|one| one.len()).ok(), Some(1), "the provider is asked once");
  imaged(&mut life, &at);
  drop(life);
  let got = got.as_ref().as_str().unwrap_or_default().to_owned();
  assert!(marked(&got) && got.matches(MARK).count() == 3, "the turn reads {}", shown(&got));
  assert_eq!(holding_the_key(&at), Vec::<String>::new(), "no file beside the record holds the key");
}
