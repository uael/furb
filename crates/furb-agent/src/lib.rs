//! Python in a closed box: the place where the programs of an agent run.
//!
//! An *agent* is one model with its living Python. That Python is a usual `CPython`, compiled to WebAssembly and named the *interpreter*. It has no files, no
//! network, no processes and no clock of its own. An event goes in as JSON, the calls that the agent asks for come out, and nothing else passes.
//!
//! 1. [`Interpreter::new`] compiles the interpreter once for the whole process.
//! 2. [`Interpreter::open`] makes a [`Sandbox`] from the file of a *snapshot*, which is the memory of an agent that has heard nothing yet. It makes that file
//!    when it is missing.
//! 3. [`Sandbox::step`] gives it one event after the other, and what it answers.
//! 4. [`Sandbox::memory`] is the whole state of the agent. Kept in a file, it is the [`Start::memory`] from which the agent goes on.
//!
//! The same events give the same memory: the time is a part of the event, random numbers come from its row, its time and a number of the agent, and a step that
//! computes too long is cut after a count of instructions and by no clock. So an agent comes back because its events are played again.
//!
//! A step holds the thread that asks for it until it ends. A sandbox can go to another thread between two steps.

pub use furb_machine::Fault;

/// What tells a memory that the disk spoiled from the one that was kept.
pub fn print(memory: &[u8]) -> String { host::print(memory) }

use furb_machine::files::Kept;
use serde::{Deserialize, Serialize};
use serde_json::Value;
use std::path::Path;

mod exports;
mod fault;
mod host;
mod sandbox;

/// The compiled interpreter, from which each sandbox is made.
pub struct Interpreter(host::Interpreter);

/// What [`Interpreter::open`] makes a sandbox from.
pub struct Start<'a> {
  /// The whole memory of the agent as it was saved last. With it nothing is read from the snapshot.
  pub memory: Option<&'a Kept>,
  /// The file of the snapshot. Its name must change with the texts and with [`Interpreter::name`].
  pub snapshot: &'a Path,
  /// The text of `kernel.py`.
  pub kernel: &'a str,
  /// The text of `engine.py`.
  pub engine: &'a str,
  /// What loads each kit, as `load("web", ..)`. One that calls something or reads `me` as it loads makes no snapshot: give it by a `set`.
  pub kits: &'a [String],
  /// The number of the agent from which its random numbers come.
  pub chance: i64,
}

/// The living Python of one agent.
pub struct Sandbox(sandbox::Sandbox);

/// What one step gives.
#[derive(Clone, Debug, Default, Deserialize)]
pub struct Said {
  /// The calls that the agent asks for: the kind of each, the program that made it, then its words. The first bears the row after that of the event.
  pub calls: Vec<Vec<Value>>,
  /// The line of its program for each call.
  #[serde(default)]
  pub lines: Vec<Option<u32>>,
  /// When its next timer is due, in seconds since 1970.
  pub clock: Option<f64>,
  /// When the first of its programs that sleep goes on. The timer of a kit is none.
  #[serde(default)]
  pub sleeps: Option<f64>,
  /// The programs that run.
  pub running: Vec<String>,
  /// The asks that it owes.
  pub asks: Vec<String>,
  /// What is paused, with an empty name for the agent itself.
  pub held: Vec<String>,
  /// What it has not read yet.
  pub news: Vec<String>,
  /// Its own values: `name`, `model`, `cwd`, `sent`.
  #[serde(default)]
  pub me: Value,
}

/// Why a step gave no answer. The sandbox is of no use after it.
#[derive(Clone, Debug)]
pub enum Stopped {
  /// The step computed too long, or its memory or its stack was full.
  Cut(String),
  /// The engine of the agent itself failed, with this traceback.
  Raised(String),
}

/// Compiles the interpreter in `folder` for the machine `target`, such as `aarch64-unknown-linux-gnu`, and puts the result beside it.
///
/// A release does this once, so that the first start on such a machine need not compile for seconds.
pub fn compile(folder: &Path, target: &str) -> Result<(), Fault> { host::compile(folder, target) }

impl Interpreter {
  /// Takes the interpreter in `folder`, already compiled when [`compile`] ran there. Else it compiles it, and keeps the result in `cache` for the next start.
  pub fn new(folder: &Path, cache: &Path) -> Result<Self, Fault> { host::Interpreter::new(folder, cache).map(Self) }

  /// The same interpreter with another limit for each step and each start of a sandbox, counted in its instructions.
  #[must_use]
  pub fn with_fuel(self, fuel: u64) -> Self { Self(self.0.with_fuel(fuel)) }

  /// A short name that changes with each build of the interpreter. A saved memory fits only the interpreter that made it.
  pub fn name(&self) -> &str { &self.0.name }

  /// A sandbox that goes on from the saved memory of an agent, or from the snapshot in a file. Either is mapped, so an agent has only those pages for itself
  /// that it changed.
  pub fn open(&self, from: &Start<'_>) -> Result<Sandbox, Fault> { sandbox::ready(self.0.open(from)).map(Sandbox) }
}

impl Sandbox {
  /// Lets the agent hear one event, with the time and the row that the log gives it, and gives its answer.
  pub fn step(&mut self, now: f64, row: i64, event: &(impl Serialize + ?Sized)) -> Result<Said, Stopped> {
    let event = serde_json::to_vec(event).map_err(|why| Stopped::Raised(why.to_string()))?;
    serde_json::from_str(self.hear(now, row, &event)?).map_err(|why| Stopped::Raised(why.to_string()))
  }

  /// As [`Self::step`], for an event that is JSON already, with the answer as the text that the kernel gave.
  pub fn hear(&mut self, now: f64, row: i64, event: &[u8]) -> Result<&str, Stopped> {
    sandbox::ready(self.0.hear(now, row, event))?;
    Ok(self.0.text())
  }

  /// What the last step took, counted in instructions of the interpreter, so it is the same at any load.
  pub fn spent(&self) -> u64 { self.0.spent() }

  /// The whole memory of the agent.
  pub fn memory(&self) -> &[u8] { self.0.memory() }
}
