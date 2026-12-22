//! The kits of a life that a host opens, whose process is a module of Python that speaks the
//! frames of a kit on its stdin and its stdout.
#![expect(clippy::panic_in_result_fn, reason = "a panic is how a test fails")]

use std::{
  env, fs,
  path::{Path, PathBuf},
  process,
  sync::{Arc, mpsc},
  time::Duration,
};

#[cfg(unix)]
use crate::drive::pause;
use crate::{
  drive::block_on,
  opened::{crossing, opening},
  yard::Yard,
};
use furb::{
  Engine, Object, SYSTEM,
  life::{Opening, Retrying},
  verbs, world,
};
use serde_json::Value;

/// A project of its own for one test, whose config turns on the kit `note` of its folder
/// `.furb/skills/note`, and the folder of the kit.
fn place(name: &str) -> (Yard, PathBuf) {
  let at = Yard::new(format!("furb-kits-{name}-{}", process::id()));
  let folder = at.join(".furb").join("skills").join("note");
  fs::create_dir_all(&folder).unwrap_or_else(|no| panic!("{no}"));
  let config = r#"{"skills": {"note": "skills/note"}}"#;
  fs::write(at.join(".furb").join("config.json"), config).unwrap_or_else(|no| panic!("{no}"));
  (at, folder)
}

/// The kit `note` in a folder, which answers the acts `note_add`, with a word, whose process is
/// the module of Python given, and the path of that module.
fn noted(folder: &Path, module: &str) -> PathBuf {
  let manifest = "name = \"note\"\ndescription = \"Notes.\"\nword = \"note.py\"\n\
                  process = \"kit.py\"\nacts = [\"note_add\"]\n";
  let program = folder.join("kit.py");
  let written = fs::write(folder.join("furb.toml"), manifest)
    .and_then(|()| fs::write(folder.join("note.py"), "note_kit = 1\n"))
    .and_then(|()| fs::write(&program, module));
  written.unwrap_or_else(|no| panic!("the kit was not written: {no}"));
  program
}

/// A kit that says its hello and its attach, marks its start in the file `started` beside it, and
/// closes each act `note_add` with the text `added`, once it wrote in the file `heard` beside it
/// how many frames it read up to that act.
const ADDS: &str = r#"import json, os, subprocess, sys
child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
here = os.path.dirname(os.path.abspath(__file__))
open(os.path.join(here, "started"), "a").write(f"{os.getpid()} {child.pid}\n")
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
n = 2
for read, line in enumerate(sys.stdin, 1):
  frame = json.loads(line)
  fact = frame.get("event", {}).get("data") or [""]
  if fact[0] == "note_add":
    open(os.path.join(here, "heard"), "a").write(f"{read}\n")
    say({"id": n, "verb": "close", "life": "", "act": fact[1], "value": json.dumps("added")})
    n += 1
"#;

/// A life that a host opens on a project.
fn life(at: &Path) -> Engine {
  opening(at, true).boot::<String>([]).unwrap_or_else(|no| panic!("the life did not open: {no}")).0
}

/// The fact enable of the kit `note` whose process is a program.
#[cfg(unix)]
fn enable(engine: &mut Engine, program: &Path) {
  let words = ["note", "", "", "", "", "", &program.display().to_string()].map(Object::string);
  engine.say("enable", "chain1", words.into()).unwrap_or_else(|no| panic!("{no}"));
}

/// The pids that each process of the kit wrote in its file `started` as it started: its own and
/// the one of the process that it started.
fn started(folder: &Path) -> Vec<Vec<String>> {
  let read = fs::read_to_string(folder.join("started")).unwrap_or_default();
  read.lines().map(|line| line.split(' ').map(str::to_owned).collect()).collect()
}

/// Whether the process of a pid is gone, within a bound that a loaded machine does not reach.
#[cfg(unix)]
fn gone(pid: &str) -> bool {
  (0..200).any(|_| {
    let mut alive = process::Command::new("kill");
    let status = alive.args(["-0", pid]).stderr(process::Stdio::null()).status();
    let gone = !status.unwrap_or_else(|no| panic!("{no}")).success();
    if !gone {
      pause(Duration::from_millis(25));
    }
    gone
  })
}

/// What a word that a rung runs on the root closes with, or why it raised.
fn closed(engine: &mut Engine, word: &str) -> Result<Object, String> {
  let root = engine.root().to_owned();
  let rung = verbs::Rung { word: Some(word.to_owned()), on: Some(root), ..Default::default() };
  let run = engine.rung(rung).unwrap_or_else(|no| panic!("{no}"));
  block_on(run).map_err(|no| no.to_string())
}

/// The word that awaits one act `note_add` and closes with its value.
const ADD: &str = "close(await act('note_add', '', None, 'milk'))";

#[test]
fn a_kit_that_a_config_turns_on_answers_its_acts_after_a_crossing() {
  let (at, folder) = place("crossed");
  noted(&folder, ADDS);
  let mut engine = life(&at);
  let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(got.as_ref().as_str(), Some("added"));
  drop(engine);
  crossing(&at);
  let mut engine = life(&at);
  let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(
    got.as_ref().as_str(),
    Some("added"),
    "the kit answers its acts in the life after a crossing"
  );
}

#[test]
fn a_kit_starts_at_the_first_act_of_its_kinds_and_its_process_answers_each_one() {
  let (at, folder) = place("adds");
  noted(&folder, ADDS);
  let mut engine = life(&at);
  assert!(!folder.join("started").exists(), "a kit starts at its first act, not at its enable");
  for _ in 0..2 {
    let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
    assert_eq!(got.as_ref().as_str(), Some("added"));
  }
  assert_eq!(started(&folder).len(), 1);
}

/// The law of speed of the kits, in the work that the code does, which no load of the machine
/// changes where a time does: an act hops to the process of its kit, which stands, on its stdin,
/// and starts no program; and each act passes that process the same count of frames, however many
/// acts came before it.
#[test]
fn the_hop_to_the_process_of_a_kit_starts_no_program_and_passes_the_same_frames_at_each_act() {
  let (at, folder) = place("hop");
  noted(&folder, ADDS);
  let mut engine = life(&at);
  for _ in 0..5 {
    closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  }
  assert_eq!(started(&folder).len(), 1, "the acts hop to the one process of the kit");
  let heard = fs::read_to_string(folder.join("heard")).unwrap_or_else(|no| panic!("{no}"));
  let heard: Vec<usize> = heard.lines().map(|one| one.parse().unwrap_or_default()).collect();
  // The first act also passes the facts of the life before the process attached.
  let hops: Vec<usize> = heard.windows(2).map(|two| two[1] - two[0]).collect();
  assert!(hops.len() == 4 && hops.iter().all(|one| *one > 0 && *one == hops[0]), "{heard:?}");
}

#[test]
fn the_kit_of_a_fact_enable_is_the_process_that_it_names_with_the_acts_of_the_manifest_above_it() {
  let (at, folder) = place("named");
  let program = noted(&folder, ADDS);
  fs::write(at.join(".furb").join("config.json"), "{}").unwrap_or_else(|no| panic!("{no}"));
  let mut engine = life(&at);
  let words = ["other", "", "", "", "", "", &program.display().to_string()].map(Object::string);
  engine.say("enable", "chain1", words.into()).unwrap_or_else(|no| panic!("{no}"));
  let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(got.as_ref().as_str(), Some("added"));
}

#[test]
fn a_manifest_whose_process_leaves_its_folder_or_that_names_none_gives_no_kit() {
  for (name, process) in [("out", "process = \"../kit.py\"\n"), ("bare", "")] {
    let (at, folder) = place(name);
    noted(&folder, ADDS);
    let manifest = format!(
      "name = \"note\"\ndescription = \"Notes.\"\nword = \"note.py\"\n{process}acts = [\"note_add\"]\n"
    );
    fs::write(folder.join("furb.toml"), manifest).unwrap_or_else(|no| panic!("{no}"));
    fs::copy(folder.join("kit.py"), at.join(".furb").join("skills").join("kit.py"))
      .unwrap_or_else(|no| panic!("{no}"));
    let mut engine = life(&at);
    let no = closed(&mut engine, ADD).expect_err("no process answers the act");
    assert!(no.contains("note_add"), "{name}: {no}");
    let outside = at.join(".furb").join("skills");
    assert!(started(&folder).is_empty() && started(&outside).is_empty(), "{name}: no process ran");
  }
}

/// A kit whose process closes each act `note_add` with the value of its key `folder`, which it
/// reads by the verb config.
const READS: &str = r#"import json, sys
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
act = None
for line in sys.stdin:
  frame = json.loads(line)
  fact = frame.get("event", {}).get("data") or [""]
  if fact[0] == "note_add":
    act = fact[1]
    say({"id": 2, "verb": "config", "life": "", "config": {"action": "get"}})
  if frame.get("id") == 2 and frame.get("frame") == "reply":
    keys = {tuple(one["key"]): one["value"] for one in frame["answer"]["data"]}
    say({"id": 3, "verb": "close", "life": "", "act": act, "value": json.dumps(keys["note", "folder"])})
"#;

#[test]
fn a_kit_reads_the_value_of_each_of_its_keys_by_the_verb_config() {
  let (at, folder) = place("reads");
  noted(&folder, READS);
  let manifest = fs::read_to_string(folder.join("furb.toml")).unwrap_or_else(|no| panic!("{no}"));
  let keys = r#"{"properties": {"folder": {"type": "string", "default": "notes"}}}"#;
  let config = r#"{"skills": {"note": "skills/note"}, "note": {"folder": "journal"}}"#;
  let written = fs::write(
    folder.join("furb.toml"),
    manifest.replace("acts = ", "config = \"keys.json\"\nacts = "),
  )
  .and_then(|()| fs::write(folder.join("keys.json"), keys))
  .and_then(|()| fs::write(at.join(".furb").join("config.json"), config));
  written.unwrap_or_else(|no| panic!("{no}"));
  let mut engine = life(&at);
  let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(got.as_ref().as_str(), Some("journal"));
}

#[cfg(unix)]
#[test]
fn a_new_enable_ends_the_process_of_its_kit_and_the_end_of_the_life_ends_each_process() {
  let (at, folder) = place("ends-all");
  let program = noted(&folder, ADDS);
  let mut engine = life(&at);
  closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  enable(&mut engine, &program);
  closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  let pids = started(&folder);
  assert_eq!(pids.len(), 2);
  assert!(pids[0].iter().all(|pid| gone(pid)), "a new enable ends the process and its children");
  drop(engine);
  assert!(
    pids[1].iter().all(|pid| gone(pid)),
    "the end of the life ends the process and its children"
  );
}

#[test]
fn a_process_that_ends_before_its_life_refuses_the_act_that_it_held_with_why() {
  let (at, folder) = place("ends");
  let program = noted(&folder, "import sys\nsys.stderr.write('boom\\n')\nsys.exit(3)\n");
  let mut engine = life(&at);
  let no = closed(&mut engine, ADD).expect_err("the act is refused");
  let why = format!("The process {} of the kit note ended with ", program.display());
  assert!(no.contains(&why), "{no}");
  assert!(no.contains("The last lines of its stderr:\nboom"), "{no}");
}

/// A kit whose process speaks through the client `furb.skill`, from a module whose header names
/// what it needs, so uv runs it in an environment of its own that holds no furb: it closes each
/// act `note_add` with the text `added` and the first word of the act. It asks for the Python of
/// the client, 3.14 or later, whose annotations name classes that come after them.
const CLIENT: &str = r#"# /// script
# requires-python = ">=3.14"
# ///
import asyncio
from furb.skill import Skill
async def main():
  answers = {"note_add": lambda fact: f"added {fact[4]}"}
  skill = await Skill.attach(kinds=[], answering=lambda welcome: answers)
  await skill.closed
asyncio.run(main())
"#;

#[test]
fn a_process_of_python_imports_the_client_of_the_build_that_hosts_it_in_any_environment() {
  let (at, folder) = place("client");
  noted(&folder, CLIENT);
  let mut engine = life(&at);
  let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(got.as_ref().as_str(), Some("added milk"));
}

/// A kit that closes each act `note_add` with the key of `OpenRouter` that its environment gives.
const KEYED: &str = r#"import json, os, sys
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
n = 2
for line in sys.stdin:
  fact = json.loads(line).get("event", {}).get("data") or [""]
  if fact[0] == "note_add":
    key = os.environ.get("OPENROUTER_API_KEY", "none")
    say({"id": n, "verb": "close", "life": "", "act": fact[1], "value": json.dumps(key == "sk-or-kit")})
    n += 1
"#;

#[test]
fn a_process_of_a_kit_reads_the_key_of_a_sign_in_as_furb_does() {
  if env::var("OPENROUTER_API_KEY").is_ok_and(|one| !one.is_empty()) {
    return;
  }
  let (at, folder) = place("keyed");
  noted(&folder, KEYED);
  let auth = at.join("config").join("auth");
  let written = fs::create_dir_all(&auth)
    .and_then(|()| fs::write(auth.join("openrouter.json"), r#"{"key":"sk-or-kit"}"#));
  written.unwrap_or_else(|no| panic!("{no}"));
  let mut engine = life(&at);
  let got = closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  // The kit says whether it read the key, since the World masks a key in what a kit says.
  assert_eq!(got.as_ref().as_bool(), Some(true));
}

/// A kit that says its hello and its attach, and answers each ask of a model of its provider with
/// the word `close(7)`, which it writes first, once it wrote the actor of the request in the file
/// `asked` beside it.
const ANSWERS: &str = r#"import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
n = 2
for line in sys.stdin:
  frame = json.loads(line)
  if frame.get("frame") != "ask":
    continue
  ask = frame["ask"]
  open(os.path.join(here, "asked"), "a", newline="").write(frame["request"]["actor"] + "\n")
  say({"id": n, "verb": "wrote", "life": "", "ask": ask, "text": "close(7)", "thinking": ""})
  turn = ["assistant", "close(7)", None, None]
  say({"id": n + 1, "verb": "answered", "life": "", "ask": ask, "turn": turn})
  n += 2
"#;

/// The kit `note` in a folder, whose process is the module of Python given, with the models of its
/// provider.
fn provided(folder: &Path, module: &str, models: &str) {
  noted(folder, module);
  let manifest = fs::read_to_string(folder.join("furb.toml")).unwrap_or_else(|no| panic!("{no}"));
  let manifest = manifest
    .replace("acts = [\"note_add\"]\n", "acts = [\"note_add\"]\nmodels = \"models.json\"\n");
  let written = fs::write(folder.join("furb.toml"), manifest)
    .and_then(|()| fs::write(folder.join("models.json"), models));
  written.unwrap_or_else(|no| panic!("{no}"));
}

/// A life that a host opens on a project, whose roster is one model of its kit `note`.
fn modeled(at: &Path, model: &str) -> Engine {
  let roster = Some(vec![format!("note:{model}")].into());
  let booted = Opening { roster, ..opening(at, true) }.boot::<String>([]);
  booted.unwrap_or_else(|no| panic!("the life did not open: {no}")).0
}

#[test]
fn a_kit_that_provides_models_answers_each_turn_of_them_from_its_process() {
  let (at, folder) = place("models");
  provided(&folder, ANSWERS, r#"{"echo": {"window": 1000}}"#);
  let mut engine = modeled(&at, "echo");
  let on = Some(engine.root().to_owned());
  let to = Some("note:echo".to_owned());
  let with = verbs::Prompt { message: Some("seven".to_owned()), to, on };
  let asked = engine.prompt(world::Shape::object("int"), with).unwrap_or_else(|no| panic!("{no}"));
  let got = block_on(asked).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(got.as_ref().as_int(), Some(7));
  let actors = fs::read_to_string(folder.join("asked")).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(actors, "note:echo\n", "the process of the kit got the request of its model");
}

#[test]
fn a_kit_reads_the_system_prompt_the_session_and_the_most_of_thought_of_each_request_of_its_model()
{
  let (at, folder) = place("requests");
  // The kit writes each whole request in its file `asked`, in place of its actor alone.
  let whole = ANSWERS.replace(r#"frame["request"]["actor"]"#, r#"json.dumps(frame["request"])"#);
  provided(&folder, &whole, r#"{"echo": {"window": 1000}}"#);
  let config = r#"{"skills": {"note": "skills/note"}, "max_thinking_tokens": 5000}"#;
  fs::write(at.join(".furb").join("config.json"), config).unwrap_or_else(|no| panic!("{no}"));
  let mut engine = modeled(&at, "echo");
  let word = "on = chain('asked')\n\
              for _ in range(2):\n  \
                await prompt(int, 'seven', to='note:echo', on=on)\n\
              close(str(on))";
  let on = closed(&mut engine, word).unwrap_or_else(|no| panic!("{no}"));
  let chain = on.as_ref().as_str().unwrap_or_default().to_owned();
  let read = fs::read_to_string(folder.join("asked")).unwrap_or_else(|no| panic!("{no}"));
  let requests: Vec<Value> = read
    .lines()
    .map(|line| serde_json::from_str(line).unwrap_or_else(|no| panic!("{no}: {line}")))
    .collect();
  assert_eq!(requests.len(), 2);
  // The environment of the test wins over the config of the project, as it does for each model.
  let given = env::var("MAX_THINKING_TOKENS").ok().and_then(|most| most.trim().parse::<u64>().ok());
  for request in &requests {
    assert_eq!(request["chain"], chain.as_str());
    assert!(request["system"] == SYSTEM, "the kit reads the system prompt of the life");
    assert_eq!(request["settings"]["max_thinking_tokens"], given.unwrap_or(5000));
  }
  let sessions = [&requests[0], &requests[1]].map(|one| one["settings"]["session"].as_str());
  assert!(sessions[0].is_some_and(|one| one.ends_with(&format!("/{chain}"))), "{sessions:?}");
  assert_eq!(sessions[0], sessions[1], "each turn of a chain names the same session");
}

/// A kit that says its hello and its attach, writes at its first ask a word that is no python and
/// gives no turn for it, and answers each later ask with the number of each ask that ended early,
/// once it heard one end so.
const UNASKED: &str = r#"import json, sys
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 90, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
n, asks, waits, ended = 2, 0, [], []
for line in sys.stdin:
  frame = json.loads(line)
  if frame.get("frame") == "ask":
    asks += 1
    if asks == 1:
      text = "Here is the code:\nfoo()\n"
      say({"id": n, "verb": "wrote", "life": "", "ask": frame["ask"], "text": text, "thinking": ""})
      n += 1
    else:
      waits.append(frame["ask"])
  if frame.get("frame") == "unasked":
    ended.append(frame["ask"])
  while ended and waits:
    turn = ["assistant", f"close({str(ended)!r})", None, None]
    say({"id": n, "verb": "answered", "life": "", "ask": waits.pop(0), "turn": turn})
    n += 1
"#;

#[test]
fn a_kit_hears_that_a_reply_ended_before_its_turn_and_hears_no_end_of_a_request_that_it_answered() {
  let (at, folder) = place("unasked");
  provided(&folder, UNASKED, r#"{"cut": {"window": 1000}}"#);
  let mut engine = modeled(&at, "cut");
  let word = "on = chain('cut')\n\
              heard = [await prompt(str, 'which', to='note:cut', on=on)]\n\
              heard.append(await prompt(str, 'which', to='note:cut', on=on))\n\
              close(str(heard))";
  let got = closed(&mut engine, word).unwrap_or_else(|no| panic!("{no}"));
  assert_eq!(got.as_ref().as_str(), Some("['[1]', '[1]']"));
}

#[test]
fn a_kit_that_a_sign_in_made_stale_starts_again_at_its_next_act_and_reads_the_key() {
  let (at, folder) = place("signed");
  // Each start of the kit also marks whether its environment holds the variable of the key.
  let marks = ADDS.replace("{child.pid}\\n", "{child.pid} {'OPENROUTER_API_KEY' in os.environ}\\n");
  noted(&folder, &marks);
  let mut engine = life(&at);
  closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  // A sign-in keeps its key in the folder of the sign-ins of the config of the life.
  let auth = at.join("config").join("auth");
  let signed = fs::create_dir_all(&auth)
    .and_then(|()| fs::write(auth.join("openrouter.json"), r#"{"key": "a key of a test"}"#));
  signed.unwrap_or_else(|no| panic!("the sign-in was not written: {no}"));
  for _ in 0..2 {
    closed(&mut engine, ADD).unwrap_or_else(|no| panic!("{no}"));
  }
  let keyed: Vec<String> = started(&folder).iter().filter_map(|one| one.get(2).cloned()).collect();
  assert_eq!(keyed, ["False", "True"], "the sign-in starts the kit again once, with its key");
}

/// A kit that says its hello and its attach, and answers each ask of a model of its provider with
/// a failure of the kind that the model names, in words that name no cause.
const FAILS: &str = r#"import json, sys
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
n = 2
for line in sys.stdin:
  frame = json.loads(line)
  if frame.get("frame") != "ask":
    continue
  kind = frame["request"]["actor"].split(":")[1]
  failure = {"kind": kind, "until": 4102444800} if kind == "limit" else {"kind": kind}
  say({"id": n, "verb": "answered", "life": "", "ask": frame["ask"], "why": "no luck", "failure": failure})
  n += 1
"#;

#[test]
fn a_kit_says_the_kind_of_the_failure_of_its_model_and_the_life_waits_as_that_kind_asks() {
  let (at, folder) = place("failures");
  let kinds = ["limit", "signed_out", "transient", "overflow"];
  let models = kinds.map(|kind| format!(r#""{kind}": {{"window": 1000}}"#)).join(", ");
  provided(&folder, FAILS, &format!("{{{models}}}"));
  let (tell, told) = mpsc::channel();
  let opening = Opening {
    roster: Some(kinds.map(|kind| format!("note:{kind}")).to_vec().into()),
    retrying: Some(Retrying(Arc::new(move |_, chain, retry| {
      drop(tell.send((chain.to_owned(), retry.clone())));
    }))),
    ..opening(&at, true)
  };
  let booted = opening.boot::<String>([]);
  let mut engine = booted.unwrap_or_else(|no| panic!("the life did not open: {no}")).0;
  let mut said = |word: &str| {
    let got = closed(&mut engine, word).unwrap_or_else(|no| panic!("{no}"));
    got.as_ref().as_str().map(str::to_owned).unwrap_or_default()
  };
  let asks = |kind: &str| {
    format!("on = chain('{kind}')\nprompt(int, 'seven', to='note:{kind}', on=on)\nclose(str(on))")
  };
  let mut retried = |kind: &str| {
    let chain = said(&asks(kind));
    // The life runs while a word waits in it, so the test waits with one. A new chain stands, which
    // asks the calls of the others again, so each retry counts for its chain.
    let first = (0..400).find_map(|_| {
      said("await wait(0.05, __name__)\nclose('')");
      told.try_iter().find(|(on, _)| *on == chain)
    });
    first.unwrap_or_else(|| panic!("the call of {kind} is not made again")).1
  };
  let limit = retried("limit");
  assert!(limit.why.starts_with("usage limit until "), "{limit:?}");
  assert!(limit.wait > Duration::from_hours(24 * 365), "the call waits for the end: {limit:?}");
  let signed = retried("signed_out");
  assert_eq!(
    (signed.why.as_str(), signed.wait),
    ("signed out, sign in again", Duration::from_mins(1))
  );
  assert_eq!(retried("transient").why, "no luck", "the retry says the words of the kit");
  let chain = said(&asks("overflow"));
  let word = format!(
    "while not (done := [x[3] for x in transcript('{chain}') if x[0] == 'done' and 'answered nothing' in str(x[3])]):\n  \
     await wait(0.05, __name__)\nclose(type(done[0]).__name__)"
  );
  assert_eq!(said(&word), "Overflow");
}

/// A kit that says its hello and its attach, and writes each turn of its model with the bill of its
/// request: at its first ask a word that is no python, after which it gives no turn, and at each
/// later one the word `close(7)`, whose turn it gives.
const BILLS: &str = r#"import json, sys
def say(verb):
  sys.stdout.write(json.dumps(verb) + "\n")
  sys.stdout.flush()
say({"id": 0, "verb": "hello", "protocol": 44, "kind": "skill", "name": "note"})
say({"id": 1, "verb": "attach", "life": "", "from": 0})
n = 2
asks = 0
def wrote(ask, text, usage):
  global n
  bill = {"usage": usage, "account": "work", "subscription": True}
  say({"id": n, "verb": "wrote", "life": "", "ask": ask, "text": text, "thinking": "", "bill": bill})
  n += 1
for line in sys.stdin:
  frame = json.loads(line)
  if frame.get("frame") != "ask":
    continue
  asks += 1
  if asks == 1:
    wrote(frame["ask"], "", [3000, 0, 0, 2000, 0.2])
    wrote(frame["ask"], "Here is the code:\nfoo()\n", [3000, 7, 0, 2000, 0.25])
    continue
  usage = [10, 5, 0, 0, 0.5]
  wrote(frame["ask"], "close(7)", usage)
  turn = ["assistant", "close(7)", usage, None]
  say({"id": n, "verb": "answered", "life": "", "ask": frame["ask"], "turn": turn})
  n += 1
"#;

#[test]
fn a_reply_of_the_model_of_a_kit_pays_the_last_bill_of_its_process_and_names_who_pays_it() {
  let (at, folder) = place("bills");
  // Each reply stays under SHARE of the window, so the kit compaction asks the model nothing.
  provided(&folder, BILLS, r#"{"bills": {"window": 10000}}"#);
  let mut engine = modeled(&at, "bills");
  let word = "on = chain('billed')\n\
              await prompt(int, 'seven', to='note:bills', on=on)\n\
              facts = transcript(on)\n\
              served = [[x[0], *x[3:]] for x in facts if x[0] in ('account', 'subscription')]\n\
              paid = [[*x[3][2]] for x in facts if x[0] == 'done' and x[1].startswith('reply') and x[3][2]]\n\
              close(str([served, paid]))";
  let got = closed(&mut engine, word).unwrap_or_else(|no| panic!("{no}"));
  // The first reply ends at its first line with no turn of the process, and the second with one.
  let each = "['account', 'work'], ['subscription']";
  let paid = "[3000, 7, 0, 2000, 0.25], [10, 5, 0, 0, 0.5]";
  assert_eq!(got.as_ref().as_str(), Some(format!("[[{each}, {each}], [{paid}]]").as_str()));
}
