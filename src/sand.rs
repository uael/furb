//! The sandbox: one session of monty, which is where the engine runs.
//!
//! Monty is a python interpreter written in rust that runs untrusted code, which is what the word of a model is.
//! One [`Sand`] holds one session, and that session holds one life: the engine, the sheet and the Kernel, each in a
//! namespace of its own, and the word of every rung in the module of its chain.
//!
//! Monty runs a piece of code until it is done or until it needs the host: a name it cannot resolve, a call of a
//! method of an object of the host or of a function of the host, a future only the host can settle. The host answers
//! each call with a [`Host`], and while it answers, it may call into the sandbox again through the same [`Sand`], to
//! any depth, since the session holds each call of the host that waits. A value of the sandbox with no data form, and
//! a class of the sandbox, crosses to the host as a handle, which the session holds until the host releases it.
use std::{mem, time::Duration};

use monty::{Dump, MontyRepl, ReplFunctionCall, ReplProgress, ReplStartError, Session, SessionRef};
use monty_types::{
  CallArgs, CompileOptions, ExcType, MontyException, MontyUuid, NameLookupResult, NamedValues,
  OsFunctionCall, PrintWriter, ResourceLimits, ResourceTracker, unstable,
};

use crate::value::{Fault, Object};
use std::{cell::Cell, time::Instant};

/// The file of the code that `exec` runs from a text, where the opening defines the engine.
const EXEC: &str = "<string>";

/// The function of the engine that makes each act and returns it.
const MADE: &str = "act";

/// How many allocations the collector of cycles lets pass between two of its runs. Monty runs it after 100000
/// allocations by default, and each run walks every candidate of a cycle and all that it reaches, which in a life
/// is most of the heap.
const GC_INTERVAL: usize = 10_000_000;

/// The most frames and levels of a value that a run on the engine of an earlier build stacks. Such
/// an engine nests two frames for each entry that its replay plays, and each part of a record
/// replays on the engine that made it, so a record of a few thousand entries passed the 1000 of
/// monty there. The engine of this build replays at a depth that no count of entries grows, so a
/// run on it holds the bound of monty.
pub(crate) const DEPTH: usize = 20_000;

/// The stack that a run takes. Monty walks a value one level at a time on the stack of the thread,
/// up to [`DEPTH`] levels: 1,054 bytes a level on Windows and 673 on macOS in a build for
/// development, so a run grows a stack of half again the most on a thread that holds less, and
/// never ends the process. The run touches only the part that its walk reaches.
const STACK: usize = DEPTH * 1600;

/// The longest stretch of a word of a rung between two round trips to the host. Past it, monty
/// raises a
/// `TimeoutError` where the code stands, which the code may catch, so its `finally` blocks run on a new stretch; a
/// second excess in the same stretch ends the run. So a word that never yields ends there with the exception, and the
/// life goes on. The bound holds while a word steps, live or run again by a replay, and in each
/// live entry of the host; the replay, the seed and the gather of a checkpoint around the words are
/// the engine's own work, which grows with the life, so they run unbounded and a life that ran
/// within its bounds always resumes. The live work of the ears outside any step of a word holds the
/// bound too: an act that asks the World past it ends, with its question refused.
pub(crate) const TURN: Duration = Duration::from_secs(30);

#[cfg(test)]
thread_local! {
  /// The bound of each sandbox that this thread makes, which a test sets short.
  pub(crate) static BOUND: Cell<Duration> = const { Cell::new(TURN) };
}

/// The name of the function of the host that an entry calls first, whose answer is the body of the entry.
const ENTER: &str = "__enter";

/// What answers the sandbox while its code runs.
pub(crate) trait Host {
  /// One call of the sandbox, answered: the object of the host it is on, by its id, the method or function it called,
  /// and what it handed over. The host may call into the sandbox with `sand` while it answers.
  #[expect(
    clippy::too_many_arguments,
    reason = "a call of the sandbox lends it to the host apart, with the object that the call is on, its name and its values"
  )]
  fn answer(
    &mut self,
    sand: &mut Sand,
    on: Option<MontyUuid>,
    name: &str,
    args: Vec<Object>,
  ) -> Answer;
}

/// What the host answers a call of the sandbox with.
pub(crate) enum Answer {
  /// What the call gave.
  Value(Object),
  /// An exception of the sandbox, by its class and its fields, raised where the call was made.
  Raise(Object),
  /// A fault, raised where the call was made as the builtin exception it names, or as a runtime error.
  Fault(Fault),
  /// A fault that ends the run as the builtin exception it names, or as a runtime error, which nothing in the
  /// sandbox catches.
  Abort(Fault),
}

/// Where the session of a [`Sand`] stands.
enum State {
  /// The session between two runs.
  Idle(MontyRepl),
  /// The call of the sandbox that the host answers now, while a run goes on. The session holds each
  /// call it waits on beneath it.
  Answering(Box<ReplFunctionCall>),
  /// The run ended while the host answered a call, which ended every call it answered with it. The
  /// fault says why. The session waits for the next run, as it does when idle.
  Ended(MontyRepl, Fault),
  /// No session here: a run holds it, or this sandbox stands in for one that is lent to code of a
  /// host.
  Lent,
}

/// One monty session, which is one life.
pub(crate) struct Sand {
  state: State,
  /// How many runs the session began. It holds a name for each one until the life ends.
  fed: usize,
  /// Whether the bound of the turn holds now: while a word of a rung steps, which the Kernel says,
  /// and in each live entry of the host. The replay, the seed and the gather of a checkpoint are
  /// the engine's own work over words that already ran within the bound, so they run unbounded,
  /// while each word that they run again keeps it.
  bounded: bool,
  /// The bound of a turn that the session holds, which a round trip brings to the bound that
  /// holds now: [`turn`] while `bounded`, and none else.
  applied: Duration,
  /// The line of the word that made each act while a word stood on the stack, by the name of the
  /// act, in the order the acts were made: a function of the record, since each open runs each
  /// word again, and none of a fact.
  lines: Vec<(String, u32)>,
  /// The stack that a run grows when its thread holds less: [`STACK`] for the engine of an earlier
  /// build, and none for the engine of this build, which holds the bound of monty.
  stack: usize,
}

impl Sand {
  /// A sandbox with the limits of monty, which holds handles, and nothing in it yet: with
  /// [`DEPTH`] frames for the engine of an earlier build, and else with the 1000 of monty.
  pub(crate) fn new(earlier: bool) -> Self {
    let mut limits = ResourceLimits::default().gc_interval(GC_INTERVAL).max_turn_duration(turn());
    if earlier {
      limits = limits.max_recursion_depth(DEPTH);
    }
    let limits = ResourceTracker::new(limits);
    let repl =
      MontyRepl::new("furb", limits, CompileOptions::default()).with_handles().without_addresses();
    let stack = if earlier { STACK } else { 0 };
    Self {
      state: State::Idle(repl),
      fed: 0,
      bounded: true,
      applied: turn(),
      lines: Vec::new(),
      stack,
    }
  }

  /// A sandbox of nothing, which holds no session, and stands in for one that is lent to code of a host.
  pub(crate) fn none() -> Self {
    Self { state: State::Lent, fed: 0, bounded: true, applied: turn(), lines: Vec::new(), stack: 0 }
  }

  /// Watches each return of `act` of the engine, which the opening defined, so the sandbox keeps
  /// the line of the word that made each act: monty gives the host each value that it returns,
  /// with the frames that stand at its call, and the caller takes that value as if no one watched.
  pub(crate) fn watch(&mut self) {
    if let State::Idle(repl) = &mut self.state {
      repl.watch(EXEC, MADE);
    }
  }

  /// The line of the word that made each act, in the order the acts were made.
  pub(crate) fn lines(&self) -> &[(String, u32)] {
    &self.lines
  }

  /// Takes the lines that an earlier life of the record kept, as an image or a carry holds them,
  /// before each line of this one.
  pub(crate) fn lined(&mut self, lines: Vec<(String, u32)>) {
    self.lines.splice(..0, lines);
  }

  /// How many runs the session began.
  pub(crate) fn fed(&self) -> usize {
    self.fed
  }

  /// The session between two runs, as the image that monty dumps of it.
  pub(crate) fn image(&self) -> Result<Vec<u8>, Fault> {
    let State::Idle(repl) = &self.state else {
      return Err(Fault::refused("a sandbox gives its image only between two runs"));
    };
    monty::dump("furb", None, &[], SessionRef::Idle(repl))
      .map_err(|no| Fault::refused(format!("monty dumps no image: {no}")))
  }

  /// A sandbox on the session that monty loads from an image, which began `fed` runs. The image
  /// holds the bound of a turn that the session held and no clock of the process, so the bound of
  /// this process is set again.
  pub(crate) fn of_image(image: &[u8], fed: usize) -> Result<Self, Fault> {
    let loaded = Dump::load(image).map_err(|no| Fault::refused(no.to_string()))?;
    let Session::Idle(mut repl) = loaded.state else {
      return Err(Fault::refused("the image holds no session between two runs"));
    };
    repl.tracker_mut().set_max_turn_duration(turn());
    // An image of a build before the watch holds none, and a second watch changes nothing.
    repl.watch(EXEC, MADE);
    // A dump keeps no choice of the reprs, so the session hides the address of each object again:
    // a repr shows the same text whatever the state of the heap, live, replayed or loaded.
    // An image holds the session of the engine of this build, whose key names its texts.
    Ok(Self {
      state: State::Idle((*repl).without_addresses()),
      fed,
      bounded: true,
      applied: turn(),
      lines: Vec::new(),
      stack: 0,
    })
  }

  /// One piece of code, run in the sandbox with these names bound, and what its last expression gave.
  ///
  /// The host answers every call the code makes while it runs. What the code raises is the fault.
  pub(crate) fn run<H: Host>(
    &mut self,
    code: &str,
    inputs: NamedValues,
    host: &mut H,
  ) -> Result<Object, Fault> {
    let repl = match self.take() {
      State::Idle(repl) | State::Ended(repl, _) => repl,
      held => {
        self.state = held;
        return Err(Fault::refused("a sandbox runs only between two runs"));
      }
    };
    self.fed += 1;
    let mut repl = repl;
    if let Some(limit) = self.changed() {
      repl.tracker_mut().set_max_turn_duration(limit);
    }
    let stack = self.stack;
    stacker::maybe_grow(stack, stack, || {
      let step = repl.feed_start(code, inputs, PrintWriter::Disabled);
      self.drive(step, host)
    })
  }

  /// One entry of the host into the sandbox, which is a run of its own: `body` runs as the answer of the one call
  /// the run makes, so every call it makes into the sandbox is a call before that one, and the session compiles one
  /// snippet for the whole entry. What `body` gave is the entry's, and the run gives nothing back.
  pub(crate) fn enter<H: Host, T>(
    &mut self,
    host: &mut H,
    body: impl FnOnce(&mut Self, &mut H) -> T,
  ) -> Result<T, Fault> {
    let mut entering = Entering { body: Some(body), host, got: None };
    let mut inputs = NamedValues::new();
    inputs.push(ENTER, Object::function(ENTER, None));
    self.run(&format!("{ENTER}()"), inputs, &mut entering)?;
    entering.got.ok_or_else(|| Fault::refused("an entry runs its body before its run is done"))
  }

  /// A callable of the sandbox, called with these words while the host answers a call, and what it gave.
  #[expect(
    clippy::too_many_arguments,
    reason = "the host is lent apart to answer each call back, and a call is its callee, its values and its keyword values"
  )]
  pub(crate) fn call<H: Host>(
    &mut self,
    host: &mut H,
    callable: &Object,
    args: Vec<Object>,
    kwargs: Vec<(&str, Object)>,
  ) -> Result<Object, Fault> {
    let call = self.taken()?;
    let call = self.limited(call);
    let kwargs = kwargs.into_iter().map(|(key, value)| (Object::string(key), value)).collect();
    let stack = self.stack;
    stacker::maybe_grow(stack, stack, || {
      let step =
        call.call_first(callable.clone(), CallArgs::from((args, kwargs)), PrintWriter::Disabled);
      self.drive(step, host)
    })
  }

  /// Whether the bound of the turn holds from the next round trip to the host on, and whether it
  /// held before.
  pub(crate) fn bound(&mut self, bounded: bool) -> bool {
    mem::replace(&mut self.bounded, bounded)
  }

  /// The bound of the turn that the session must hold from now, when it holds another.
  fn changed(&mut self) -> Option<Duration> {
    let bound = if self.bounded { turn() } else { Duration::MAX };
    (mem::replace(&mut self.applied, bound) != bound).then_some(bound)
  }

  /// A call that the session goes on with, under the bound that holds now, as a fresh turn when it
  /// changed.
  #[expect(
    clippy::unreachable,
    reason = "monty sets the bound of a turn on a progress alone, so the call goes in one and comes back out"
  )]
  fn limited(&mut self, call: ReplFunctionCall) -> ReplFunctionCall {
    let Some(limit) = self.changed() else { return call };
    let mut progress = ReplProgress::FunctionCall(call);
    progress.tracker_mut().set_max_turn_duration(limit);
    let ReplProgress::FunctionCall(call) = progress else { unreachable!("the call stays a call") };
    call
  }

  /// The host holds the handle `id` no more, so the session lets go of what it held under it.
  /// A sandbox that stands in for a lent one holds nothing, so it lets go of nothing.
  pub(crate) fn release(&mut self, id: &MontyUuid) {
    match &mut self.state {
      State::Answering(call) => {
        call.release(id);
      }
      State::Idle(repl) | State::Ended(repl, _) => {
        repl.release(id);
      }
      State::Lent => {}
    }
  }

  /// A run driven until it is done, or until the call the host made first returns: each call of the sandbox is
  /// answered by the host, with the call standing where the host reaches it.
  fn drive<H: Host>(
    &mut self,
    mut step: Result<ReplProgress, Box<ReplStartError>>,
    host: &mut H,
  ) -> Result<Object, Fault> {
    loop {
      let progress = match step {
        Ok(progress) => progress,
        Err(failed) => return Err(self.failed(*failed)),
      };
      step = match progress {
        ReplProgress::Complete { repl, value } => {
          self.state = State::Idle(repl);
          return Ok(value);
        }
        ReplProgress::Returned { result, call } => {
          self.state = State::Answering(Box::new(call));
          return result.map_err(|error| fault(&error));
        }
        ReplProgress::FunctionCall(call)
          if call.object_id.is_none() && call.function_name == MADE =>
        {
          self.made(&call);
          self.limited(call).resume(Object::none(), PrintWriter::Disabled)
        }
        ReplProgress::FunctionCall(mut call) => {
          let Some(args) = owned(mem::take(&mut call.args)) else {
            let fault = Fault::refused("a call of the sandbox names a value that its arena lacks");
            step = self.limited(call).abort(raised(&fault), PrintWriter::Disabled);
            continue;
          };
          let (on, name) = (call.object_id, call.function_name.clone());
          self.state = State::Answering(Box::new(call));
          let answer = host.answer(self, on, &name, args);
          // The call is gone when the run ended while the host answered it.
          let call = self.taken()?;
          let call = self.limited(call);
          match answer {
            Answer::Value(value) => call.resume(value, PrintWriter::Disabled),
            Answer::Raise(exception) => call.raise(exception, PrintWriter::Disabled),
            Answer::Fault(fault) => call.resume(raised(&fault), PrintWriter::Disabled),
            Answer::Abort(fault) => call.abort(raised(&fault), PrintWriter::Disabled),
          }
        }
        // A name the sandbox cannot resolve is undefined, and so is an attribute of an object of the host that the
        // sandbox does not hold.
        ReplProgress::NameLookup(asked) => {
          asked.resume(NameLookupResult::Undefined, PrintWriter::Disabled)
        }
        // A module that monty does not hold is one no life holds, so its import raises `ModuleNotFoundError`, as
        // monty raises it with no host.
        ReplProgress::OsCall(call) if matches!(call.function_call, OsFunctionCall::Import(_)) => {
          let missing = call.function_call.on_no_handler();
          call.resume(missing, PrintWriter::Disabled)
        }
        // A life asks nothing of the operating system, so the call raises where the word made it: an abort would
        // end every frame of the run, the bus among them, and the life would hear nothing more.
        ReplProgress::OsCall(call) => {
          let asked: &'static str = (&call.function_call).into();
          let why = format!("{asked} asks the operating system, and a life asks nothing of it");
          call.resume(refusal(&why), PrintWriter::Disabled)
        }
        // A life reaches none: what waits, waits on the host through a fact, which is the engine's way and not a
        // future of the interpreter, and the host makes no future in the sandbox.
        ReplProgress::ResolveFutures(waiting) => waiting.abort(
          refusal("a life waits by a fact and not by a future of the host"),
          PrintWriter::Disabled,
        ),
      };
    }
  }

  /// The act that `act` returned, kept with the line of the word that made it: the innermost frame
  /// of a word at the call, which the Kernel compiles under the name of its rung. An act that no
  /// word made, as one that a host made by a verb, has no such frame and no line.
  fn made(&mut self, call: &ReplFunctionCall) {
    let named = call.args.args().next().and_then(|one| one.as_str().map(str::to_owned));
    let worded = |name: &str| name.strip_prefix("rung").is_some_and(|n| n.parse::<u64>().is_ok());
    let stack = call.stack();
    let line =
      stack.iter().rev().find(|frame| worded(&frame.filename)).map(|frame| frame.start.line);
    if let (Some(name), Some(line)) = (named, line) {
      self.lines.push((name, line));
    }
  }

  /// What the sandbox raised, as the fault a host reads, with the session kept for the next run. Every call the host
  /// was answering ended with the run.
  fn failed(&mut self, failed: ReplStartError) -> Fault {
    let fault = fault(&failed.error);
    self.state = State::Ended(failed.repl, fault.clone());
    fault
  }

  /// The state of the session, which a run or a call takes out and puts back.
  fn take(&mut self) -> State {
    mem::replace(&mut self.state, State::Lent)
  }

  /// The call that the host answers now, taken out of the session, or why there is none. A run that
  /// ended says why, and the session keeps that for each later call of the same run.
  fn taken(&mut self) -> Result<ReplFunctionCall, Fault> {
    match self.take() {
      State::Answering(call) => Ok(*call),
      State::Ended(repl, why) => {
        self.state = State::Ended(repl, why.clone());
        Err(why)
      }
      held => {
        self.state = held;
        Err(Fault::refused("the host calls into the sandbox only while it answers a call"))
      }
    }
  }
}

thread_local! {
  /// When the step of a word that runs on this thread began, while one runs under the bound.
  static STEP: Cell<Option<Instant>> = const { Cell::new(None) };
}

/// A step of a word under the bound begins on this thread, or it ends when `on` is false.
pub(crate) fn step(on: bool) {
  STEP.set(on.then(Instant::now));
}

/// Whether the step of a word that runs on this thread has run for longer than the bound of a
/// turn. monty counts a turn again from each round trip to the host, so a word that loops on an
/// answer of the host, as a reading of the clock, never meets the bound of monty; the host refuses
/// such an answer once the step ran past it, and the refusal raises in the word.
pub(crate) fn past() -> Option<Duration> {
  STEP.get().filter(|at| at.elapsed() >= turn()).map(|_| turn())
}

/// The bound of the turn of a sandbox: [`TURN`], or what the test set.
pub(crate) fn turn() -> Duration {
  #[cfg(test)]
  let bound = BOUND.get();
  #[cfg(not(test))]
  let bound = TURN;
  bound
}

/// What the sandbox raised, as a fault: its name, the name of the class of the session it was raised from when it was
/// one, and what it says.
fn fault(error: &MontyException) -> Fault {
  Fault::new(error.type_name(), vec![Object::string(error.message().unwrap_or_default())])
}

/// What a life is refused for asking something no life asks.
fn refusal(why: &str) -> MontyException {
  MontyException::new(ExcType::RuntimeError, Some(why.to_owned()))
}

/// The values of a call of the sandbox, each one its own. A call of one value with no keyword
/// takes the arena of the call as it stands, as most calls do, and a call of more copies each value
/// out of it. None when the arena lacks a value that the call names.
fn owned(args: CallArgs) -> Option<Vec<Object>> {
  let (graph, ids, kwargs) = unstable::into_call_args_parts(args);
  match ids[..] {
    [one] if kwargs.is_empty() => unstable::object_from_graph(graph, one).ok().map(|one| vec![one]),
    _ => unstable::call_args_from_parts(graph, ids, kwargs)
      .ok()
      .map(|args| args.args().map(|one| one.to_owned()).collect()),
  }
}

/// A fault of the host, raised where the sandbox called: the builtin exception it names, with its message, or a
/// runtime error that names it, since a class of the host is no class the sandbox holds.
fn raised(fault: &Fault) -> MontyException {
  match fault.name.parse::<ExcType>() {
    Ok(kind) => {
      MontyException::new(kind, Some(fault.message()).filter(|message| !message.is_empty()))
    }
    Err(_) => MontyException::new(ExcType::RuntimeError, Some(fault.to_string())),
  }
}

/// An object of the host, as the sandbox holds one: an instance of a class the host defined, under this id, whose
/// methods the sandbox calls by name and the host answers.
pub(crate) fn object(class: &str, id: MontyUuid) -> Object {
  let class = Object::class_type(class, id, true, false, Vec::<(Object, Object)>::new());
  Object::class_instance(class, id, Vec::<(Object, Object)>::new())
}

/// An id of the host, from a number: each object of the host that the sandbox holds, and each value the host hands in
/// by its fields, stands under one of its own.
pub(crate) fn id(of: u128) -> MontyUuid {
  MontyUuid::from_u128(of)
}

/// The host of an entry: its body answers the first call, and the host answers every other.
struct Entering<'a, H, F, T> {
  body: Option<F>,
  host: &'a mut H,
  got: Option<T>,
}

impl<H: Host, F: FnOnce(&mut Sand, &mut H) -> T, T> Host for Entering<'_, H, F, T> {
  fn answer(
    &mut self,
    sand: &mut Sand,
    on: Option<MontyUuid>,
    name: &str,
    args: Vec<Object>,
  ) -> Answer {
    match self.body.take() {
      Some(body) if on.is_none() && name == ENTER => {
        self.got = Some(body(sand, self.host));
        Answer::Value(Object::none())
      }
      body => {
        self.body = body;
        self.host.answer(sand, on, name, args)
      }
    }
  }
}

/// A host that answers no call: a call of the sandbox ends the run with a refusal that names what called.
pub(crate) struct Nobody(pub &'static str);

impl Host for Nobody {
  fn answer(&mut self, _: &mut Sand, _: Option<MontyUuid>, name: &str, _: Vec<Object>) -> Answer {
    Answer::Abort(Fault::refused(format!("{} calls no host, and it called {name}", self.0)))
  }
}

#[cfg(test)]
#[path = "sand.test.rs"]
mod test;
