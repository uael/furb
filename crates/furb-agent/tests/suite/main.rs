//! The interpreter as it stands, with the engine and the kernel of this tree.
#![cfg(test)]
#![expect(clippy::unwrap_used, clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]

use furb_agent::{Interpreter, Said, Sandbox, Start, Stopped};
use serde_json::{Value, json};
use std::{env, fs, path::{Path, PathBuf}, process};

const ENGINE: &str = include_str!("../../text/engine.py");
const KERNEL: &str = include_str!("../../interpreter/kernel.py");

struct Agent(Sandbox, i64);

impl Agent {
  fn new(folder: &Path) -> Self {
    let built = env::var_os("FURB_INTERPRETER").map_or_else(|| env::home_dir().unwrap().join(".cache/furb/interpreter"), PathBuf::from);
    let interpreter = Interpreter::new(&built, &built.join("cache")).unwrap().with_fuel(20_000_000_000);
    let start = Start { memory: None, snapshot: &folder.join("snapshot"), kernel: KERNEL, engine: ENGINE, kits: &["load(\"web\", \"def page(url): return call('page', url)\")".to_owned()], chance: 7 };
    Self(interpreter.open(&start).unwrap(), 0)
  }

  fn step(&mut self, event: &Value) -> Result<Said, Stopped> {
    let said = self.0.step(1e9, self.1 + 1, event)?;
    self.1 += 1 + i64::try_from(said.calls.len()).unwrap();
    Ok(said)
  }

  /// The name of the first call of this kind, by its place behind the row of the event.
  fn named(&self, said: &Said, kind: &str) -> String {
    let at = said.calls.iter().position(|call| call[0] == kind).unwrap();
    format!("{kind}{}", self.1 - i64::try_from(said.calls.len()).unwrap() + 1 + i64::try_from(at).unwrap())
  }
}

fn born(name: &str) -> (Agent, PathBuf) {
  let folder = env::temp_dir().join(format!("furb-agent-{name}-{}", process::id()));
  fs::create_dir_all(&folder).unwrap();
  let mut agent = Agent::new(&folder);
  agent.step(&json!(["set", "me.name, me.model, me.cwd = 'main', 'scripted/echo', '.'"])).unwrap();
  agent.step(&json!(["begin"])).unwrap();
  (agent, folder)
}

#[test]
fn the_clock_is_that_of_the_person() {
  let (mut agent, folder) = born("clock");
  agent.step(&json!(["set", "me.zone = 3600"])).unwrap();
  let said = agent.step(&json!(["say", "@ada", "Hello"])).unwrap();
  assert!(json!(said.calls).to_string().contains("Sep  9 02:46:40 2001 +0100"), "the turn");
  let code = "import datetime, time\nprint(datetime.datetime.now().hour, time.mktime(time.localtime()))\n";
  let said = agent.step(&json!(["run", code])).unwrap();
  let run = agent.named(&said, "run");
  agent.step(&json!(["wrote", run, code])).unwrap();
  let said = agent.step(&json!(["wrote", run, ""])).unwrap();
  assert!(json!(said.calls).to_string().contains("2 1000000000.0"), "{:?}", said.calls);
  fs::remove_dir_all(folder).unwrap();
}

#[test]
fn a_program_with_no_end_is_cut_by_its_count() {
  let (mut agent, folder) = born("endless");
  let said = agent.step(&json!(["run", "while True: pass\n"])).unwrap();
  let run = agent.named(&said, "run");
  agent.step(&json!(["wrote", run, "while True: pass\n"])).unwrap();
  assert!(matches!(agent.step(&json!(["wrote", run, ""])), Err(Stopped::Cut(_))));
  fs::remove_dir_all(folder).unwrap();
}
