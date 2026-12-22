//! The memory that a life holds as it grows: a life that keeps a record of its own draws numbers
//! and answers prompts whose model writes its reply in many small parts, and the heap of the
//! process is read at the sizes of `SMALL`, with the events and the bytes that a reader who
//! attaches at the start of the log reads. The ignored test `bench` is the measure of the bench, at
//! the sizes of `LARGE`, with the budget of its heap, `memory_heap_mib` of
//! `crates/xtask/budgets.toml`. From each size to the next, both runs bound the allocations that
//! each fact costs as the life grows, `memory_allocs_per_fact` of the table of the system in the
//! same file, and `memory_allocs_per_fact_large` for the bench, whose life writes its image as it
//! goes. The suite also bounds the allocations of one part of a reply that comes alone, as a model
//! streams each part over the network, `memory_allocs_per_part`, and the bytes of a long text that
//! many acts hold. The test counts each byte and each allocation of the process, so a child of the
//! suite runs it alone, as `apart` says.
#![expect(clippy::indexing_slicing, reason = "a panic is how a test fails")]
#![expect(clippy::panic, reason = "a panic is how a test fails")]
#![expect(
  clippy::disallowed_methods,
  reason = "the test blocks on the runtime that it starts for itself"
)]
#![expect(clippy::expect_used, reason = "a helper of the test fails it by a panic")]

use crate::{apart, yard};

use std::{
  collections::{BTreeMap, HashSet},
  path::Path,
  sync::{
    Arc,
    atomic::{AtomicUsize, Ordering},
  },
  time::{Duration, Instant},
};

use furb::{
  Object,
  life::{Answer as Answered, Opening},
  view::{Fold, Held, Phase},
  world::Told,
};
use furb_host::{
  Command, Event, GRACE, Life, LifeHandle, Reply, STALL, STARTING, Seq, Settings,
  protocol::{Answer, Frame, Hello, Kind, PROTOCOL, Request, Verb},
  run,
  transport::{Dialer, Local},
};
use futures::{SinkExt, Stream, StreamExt};
use serde_json::{Value, json};
use std::{cmp::Reverse, env, fs, process};
use tokio::{
  process::Command as Tool,
  runtime::{Builder, Runtime},
  time,
};
use tokio_util::codec::{Framed, LinesCodec};

/// The events of a life, each under its place in the log.
type Logged = (Seq, Arc<Event>);

/// The sizes of a life, in facts, at which the suite reads the heap: two sizes that run in a few
/// seconds, which show what a reader reads. `FURB_MEMORY_SIZES` may name others, as numbers apart
/// by commas.
const SMALL: [usize; 2] = [2_000, 6_000];

/// The sizes of the measure of the bench, which the ignored test `bench` runs. The suite reads the
/// budget of that run as well, so a key that is gone from `crates/xtask/budgets.toml` fails each
/// run.
const LARGE: [usize; 3] = [10_000, 40_000, 160_000];

/// The limits of the benches, whose home is `crates/xtask/budgets.toml`.
const LIMITS: &str = include_str!("../../../xtask/budgets.toml");

/// The value of `key` in the table `table` of `crates/xtask/budgets.toml`, if the table holds it.
fn limit(table: &str, key: &str) -> Option<usize> {
  let mut at = "";
  for line in LIMITS.lines().map(str::trim) {
    if let Some(name) = line.strip_prefix('[').and_then(|rest| rest.strip_suffix(']')) {
      at = name;
    } else if let Some((named, value)) = line.split_once('=')
      && at == table
      && named.trim() == key
    {
      return Some(
        value.split('#').next().unwrap_or("").trim().parse().expect("a limit is a number"),
      );
    }
  }
  None
}

/// Whether a measure of allocations holds under its bound in the table of this system,
/// `[bench.<system>]` of `crates/xtask/budgets.toml`. A system with no bound there yet prints the
/// measure to set.
fn bounded(key: &str, allocs: usize, what: &str) {
  match limit(&format!("bench.{}", env::consts::OS), key) {
    Some(most) => {
      assert!(allocs <= most, "{what} cost {allocs} allocations, past the {most} of {key}");
    }
    None => println!("{what} cost {allocs} allocations; {} has no {key} yet", env::consts::OS),
  }
}

/// How many events a reader may stand behind the life and still hear each of them, as the life
/// says.
const BEHIND: usize = 256;

/// The most bytes that the test lets the process hold, past which it stops with what it measured:
/// a life that grows with no bound would take the memory of the machine.
const MOST: usize = 3 << 30;

/// How many numbers one word of the operator draws.
const DRAWS: usize = 500;

/// How many parts the model writes for each reply: the command line of a model streams a part for
/// each few tokens, so a reply of a thousand words comes in about a thousand parts.
const PARTS: usize = 1_000;

/// How many parts the model streams alone, each after a pause, after the parts of [`PARTS`]: a
/// part that comes alone wakes the life alone. The measure of a part sets it for each prompt.
static ALONE: AtomicUsize = AtomicUsize::new(0);

/// How many parts the measure of a part streams alone in one reply.
const STREAMED: usize = 200;

/// How many times one word of the operator reads a file, and the size of the file: each read tells
/// its text to the chain, as a real life reads its sources and the output of its commands.
const READS: usize = 10;
const FILE: usize = 8_000;

/// A life that keeps its record, with no skill, whose model writes each reply in parts and
/// closes it with a word.
fn opening(at: &Path) -> Opening {
  let answer = Answered(Arc::new(move |_, told: Told, _| {
    let part = "a word ".to_owned();
    for _ in 0..PARTS {
      told(&part, "");
    }
    let turn = Object::tuple([
      Object::string("assistant"),
      Object::string("close('ok')"),
      Object::none(),
      Object::none(),
    ]);
    let alone = ALONE.load(Ordering::Relaxed);
    Box::pin(async move {
      for _ in 0..alone {
        told(&part, "");
        time::sleep(Duration::from_micros(200)).await;
      }
      Ok(turn)
    })
  }));
  Opening {
    claude: Some(at.join("no-claude").display().to_string()),
    directory: at.display().to_string(),
    record: Some(at.join("record.jsonl").display().to_string()),
    config: Some(at.join("config").display().to_string()),
    roster: Some(vec!["claude-cli:opus".to_owned()].into()),
    skills: Some(false),
    answer: Some(answer),
    ..Opening::default()
  }
}

/// The events of a stream up to the first that the test waits for, with the facts among them.
async fn until(
  events: &mut (impl Stream<Item = Logged> + Unpin),
  wanted: impl Fn(&Event) -> bool,
) -> (Seq, usize) {
  let mut facts = 0;
  loop {
    let next = time::timeout(Duration::from_secs(300), events.next()).await;
    let Ok(Some((seq, event))) = next else { panic!("the life told no event in time") };
    facts += usize::from(matches!(&*event, Event::Fact(_)));
    if wanted(&event) {
      return (seq, facts);
    }
  }
}

/// Whether an event is the act of a name, done.
fn done(id: String) -> impl Fn(&Event) -> bool {
  move |event| matches!(event, Event::Act(act) if *act.id == *id && matches!(act.phase, Phase::Done(_)))
}

/// The act that a command made.
async fn made(life: &LifeHandle, command: Command) -> String {
  match life.send(command).await {
    Ok(Reply::Act(id)) => id,
    other => panic!("the command made no act: {other:?}"),
  }
}

/// What a reader that attaches at the start of the log reads, up to a place: its events, their
/// bytes as JSON, its parts that a model wrote, its events of acts, and the acts that they name.
async fn attached(life: &LifeHandle, last: Seq) -> (usize, usize, usize, usize, usize) {
  let mut events = Box::pin(life.events(0));
  let (mut count, mut bytes) = (0, 0);
  let mut kinds: BTreeMap<String, (usize, usize)> = BTreeMap::new();
  let mut acts = HashSet::new();
  while let Some((seq, event)) = events.next().await {
    if let Event::Act(act) = &*event {
      acts.insert(Arc::clone(&act.id));
    }
    count += 1;
    let json = serde_json::to_vec(&*event).expect("an event is JSON");
    bytes += json.len();
    let kind = match &*event {
      Event::Fact(fact) if fact[0] == "keep" => {
        format!("keep {}", fact[3][0][0].as_str().unwrap_or("?"))
      }
      Event::Fact(fact) => format!("fact {}", fact[0].as_str().unwrap_or("?")),
      _ => format!("{event:?}").split(['(', ' ']).next().unwrap_or_default().to_owned(),
    };
    let tally = kinds.entry(kind).or_default();
    (tally.0, tally.1) = (tally.0 + 1, tally.1 + json.len());
    if seq >= last {
      break;
    }
  }
  eprintln!("kinds {kinds:?}");
  let mut heavy: Vec<_> =
    kinds.iter().filter(|one| one.0.starts_with("fact") || one.0.starts_with("keep")).collect();
  heavy.sort_by_key(|one| Reverse(one.1.1));
  eprintln!("heaviest facts {:?}", &heavy[..heavy.len().min(8)]);
  let facts: usize = heavy.iter().map(|one| one.1.0).sum();
  let of =
    |kind: &str| if kind == "Fact" { facts } else { kinds.get(kind).map_or(0, |tally| tally.0) };
  (count, bytes, of("Text"), of("Act"), acts.len())
}

/// The footprint of this process, as the footprint tool of the system reads it, or `?`. The tool
/// can hang on macOS, so it has 5 seconds and ends with its future.
async fn footprint() -> String {
  let id = process::id().to_string();
  let mut command = Tool::new("footprint");
  command.arg(id).kill_on_drop(true);
  let read = time::timeout(Duration::from_secs(5), command.output()).await;
  let text = read
    .ok()
    .and_then(Result::ok)
    .map(|one| String::from_utf8_lossy(&one.stdout).into_owned())
    .unwrap_or_default();
  let line = text.lines().find(|one| one.contains("Footprint:")).unwrap_or_default();
  line.split("Footprint: ").nth(1).and_then(|one| one.split(" (").next()).unwrap_or("?").to_owned()
}

/// The measure of the bench, at the sizes of [`LARGE`], with the budget of its heap.
#[test]
#[ignore = "the measure of the bench, which takes minutes"]
fn bench() {
  apart::run(&["memory::bench_alone"], &[]);
}

#[test]
#[ignore = "a child of the suite runs it alone"]
fn heap_alone() {
  if apart::alone("memory::heap_alone") {
    a_text_that_many_acts_hold_costs_its_bytes_once();
    grown(false);
    runtime().block_on(a_part_that_comes_alone_costs_a_bounded_count_of_allocations());
  }
}

#[test]
#[ignore = "a child of the suite runs it alone"]
fn window_alone() {
  if apart::alone("memory::window_alone") {
    windowed(false);
  }
}

#[test]
#[ignore = "a child of the suite runs it alone"]
fn bench_alone() {
  if apart::alone("memory::bench_alone") {
    grown(true);
    windowed(true);
  }
}

/// How many bytes the long text has that many acts hold, and how many times a life says it.
const TEXT: usize = 1 << 18;
const TIMES: usize = 16;

/// A chain runs a word of its source again, and a model reads a file again, so one text stands in
/// the words of a rung and of its run, in the word of the rung, and in what each read came to. The
/// fold of a life and the acts that it keeps for its windows hold such a value once between them,
/// and once each after an image gave them back.
fn a_text_that_many_acts_hold_costs_its_bytes_once() {
  let (kept, bytes) = costing(|| {
    let mut kept = (Fold::default(), Held::default());
    hear(&mut kept, &json!(["chain", "chain1", "operator", "", "root", ""]));
    (1..=TIMES).for_each(|n| repeated(&mut kept, n));
    kept
  });
  assert!(bytes < 3 * TEXT, "{TIMES} acts of each kind hold {bytes} bytes of a text of {TEXT}");
  let image = serde_json::to_vec(&kept).expect("the acts are JSON");
  drop(kept);
  let (_kept, bytes) = costing(|| {
    let mut kept: (Fold, Held) =
      serde_json::from_slice(&image).expect("the image gives the acts back");
    repeated(&mut kept, TIMES + 1);
    kept
  });
  assert!(bytes < 5 * TEXT, "after the image they hold {bytes} bytes of a text of {TEXT}");
}

/// A fact that the fold hears, with each act that it moved kept for the windows, as a host does.
fn hear((fold, held): &mut (Fold, Held), fact: &Value) {
  for act in fold.hear(fact, &[], None) {
    held.took(act);
  }
}

/// The long text said once more: by a rung, by its run and by a read.
fn repeated(kept: &mut (Fold, Held), n: usize) {
  let text = "z".repeat(TEXT);
  let [rung, ran, file] = ["rung", "run", "read"].map(|kind| format!("{kind}{n}"));
  hear(kept, &json!(["rung", rung, "operator", "chain1", text, "", ""]));
  hear(kept, &json!(["run", ran, "chain1", "chain1", rung, text, ""]));
  hear(kept, &json!(["read", file, rung, "chain1", "big.txt"]));
  hear(kept, &json!(["done", file, "world", { "path": "big.txt", "content": text }]));
}

/// What a step makes, and the bytes by which it grew the heap.
fn costing<T>(step: impl FnOnce() -> T) -> (T, usize) {
  let before = furb_heap::live();
  let made = step();
  (made, furb_heap::live().saturating_sub(before))
}

/// The runtime of one part of the test, on the thread of the test.
fn runtime() -> Runtime {
  Builder::new_current_thread().enable_all().build().expect("the test has a runtime")
}

/// The heap of a life at the sizes of [`SMALL`], or of [`LARGE`] with the budget of the bench.
fn grown(large: bool) {
  let budget = limit("bench", "memory_heap_mib")
    .expect("the table [bench] of crates/xtask/budgets.toml gives memory_heap_mib");
  let sizes: Vec<usize> = env::var("FURB_MEMORY_SIZES").map_or_else(
    |_| if large { LARGE.to_vec() } else { SMALL.to_vec() },
    |named| named.split(',').map(|one| one.trim().parse().expect("a size is a number")).collect(),
  );
  runtime()
    .block_on(the_heap_of_a_life_grows_with_its_facts_and_no_more(&sizes, large.then_some(budget)));
}

/// The window of the slow reader, as its facts, its most bytes and its seconds of wait.
fn windowed(large: bool) {
  let window = if large { (40_000, 16 << 20, 3) } else { (10_000, 6 << 20, 1) };
  runtime().block_on(a_window_that_reads_slowly_holds_no_copy_of_the_log(window));
}

/// The heap of a life at each size, and what a reader that attaches reads, printed as a table.
async fn the_heap_of_a_life_grows_with_its_facts_and_no_more(
  sizes: &[usize],
  budget: Option<usize>,
) {
  let at = yard::Yard::new(format!("furb-host-memory-{}", process::id()));
  let base = furb_heap::live();
  fs::write(at.join("big.txt"), "y".repeat(FILE - 1) + "\n").expect("the file is written");
  let life = Life::spawn(opening(&at)).expect("the life has a thread");
  let mut events = Box::pin(life.events(0));
  let (mut facts, mut last) = (0, 0);
  println!("facts\theap MiB\tbytes/fact\tallocs/fact\tattach events\tattach MiB");
  let mut rows = Vec::new();
  let started = Instant::now();
  let mut biggest = (0, 0);
  for &size in sizes {
    let (from, calls) = (facts, furb_heap::calls());
    while facts < size {
      let heap = furb_heap::live();
      assert!(heap < MOST, "the process holds {heap} bytes at {facts} facts, past {MOST}");
      eprintln!("{:?}\t{facts} facts\t{} MB", started.elapsed(), heap >> 20);
      let word = format!(
        "for i in range({DRAWS}):\n  chance()\nfor i in range({READS}):\n  read('big.txt')"
      );
      let rung = made(&life, Command::Rung { word, on: None }).await;
      let (seq, more) = until(&mut events, done(rung)).await;
      let prompt = Command::Prompt {
        shape: "str".to_owned(),
        message: "Say ok.".to_owned(),
        to: None,
        on: None,
      };
      let asked = made(&life, prompt).await;
      let (end, after) = until(&mut events, done(asked)).await;
      (facts, last) = (facts + more + after, seq.max(end));
    }
    let allocs = (furb_heap::calls() - calls) / (facts - from).max(1);
    time::sleep(Duration::from_millis(200)).await;
    let heap = furb_heap::live().saturating_sub(base);
    let (count, bytes, parts, events, acts) = attached(&life, last).await;
    println!(
      "{facts}\t{}\t{}\t{allocs}\t{count}\t{}\t{}",
      heap >> 20,
      heap / facts,
      bytes >> 20,
      footprint().await
    );
    rows.push((facts, allocs, parts, events, acts));
    biggest = (facts, heap);
  }
  life.send(Command::End).await.ok();
  checked(&rows, biggest, budget);
}

/// The allocations of one part of a reply that comes alone, from two replies of the same life
/// that differ by [`STREAMED`] such parts.
async fn a_part_that_comes_alone_costs_a_bounded_count_of_allocations() {
  let at = yard::Yard::new(format!("furb-host-part-{}", process::id()));
  let life = Life::spawn(opening(&at)).expect("the life has a thread");
  let mut events = Box::pin(life.events(0));
  let mut replied = async |parts: usize| {
    ALONE.store(parts, Ordering::Relaxed);
    let calls = furb_heap::calls();
    let prompt = Command::Prompt {
      shape: "str".to_owned(),
      message: "Say ok.".to_owned(),
      to: None,
      on: None,
    };
    let asked = made(&life, prompt).await;
    until(&mut events, done(asked)).await;
    furb_heap::calls() - calls
  };
  // The first reply opens what each later reply finds open.
  replied(0).await;
  let (none, some) = (replied(0).await, replied(STREAMED).await);
  ALONE.store(0, Ordering::Relaxed);
  life.send(Command::End).await.ok();
  let each = some.saturating_sub(none) / STREAMED;
  println!("a part of a reply that comes alone: {each} allocations");
  bounded("memory_allocs_per_part", each, "a part of a reply that comes alone");
}

/// What each size showed: the allocations of each fact as the life grew to it, what a reader that
/// attaches read and, for the bench, the budget in MiB of the heap of the last size, as its facts
/// and its bytes.
fn checked(
  rows: &[(usize, usize, usize, usize, usize)],
  last: (usize, usize),
  budget: Option<usize>,
) {
  if let Some(most) = budget {
    let (facts, heap) = last;
    assert!(
      heap >> 20 <= most,
      "a life of {facts} facts holds {} MiB of heap, past the budget of {most} MiB",
      heap >> 20
    );
  }
  // The growth to the first size holds the open of the life, so the bound holds from it on.
  let key =
    if budget.is_some() { "memory_allocs_per_fact_large" } else { "memory_allocs_per_fact" };
  for &(facts, allocs, ..) in rows.iter().skip(1) {
    bounded(key, allocs, &format!("each fact, as the life grew to {facts} facts,"));
  }
  for &(facts, _, parts, events, acts) in rows {
    assert!(
      parts <= PARTS,
      "at {facts} facts, a reader who attaches reads {parts} parts that a model wrote, past the {PARTS} of the last reply: the log keeps each part of each reply that is done"
    );
    assert!(
      events <= acts + BEHIND,
      "at {facts} facts, a reader who attaches reads {events} events of {acts} acts: the log keeps each state of each act"
    );
  }
}

/// A peer of the daemon: its stream and the id of its next request.
struct Peer {
  lines: Framed<<Local as Dialer>::Stream, LinesCodec>,
  next: u64,
}

impl Peer {
  /// A window that dialed the daemon and said its hello.
  async fn dialed(local: &Local) -> Self {
    let lines = Framed::new(local.dial().await.expect("the daemon listens"), LinesCodec::new());
    let mut peer = Self { lines, next: 0 };
    let hello =
      Verb::Hello(Hello { protocol: PROTOCOL, kind: Kind::Window, name: None, role: None });
    let welcome = peer.ask(hello).await;
    assert!(matches!(welcome, Answer::Welcome { .. }), "{welcome:?}");
    peer
  }

  /// A request said, whose answer the peer reads later or never.
  async fn said(&mut self, verb: Verb) -> u64 {
    let id = self.next;
    self.next += 1;
    let line = serde_json::to_string(&Request { id, verb }).expect("a request is JSON");
    self.lines.send(line).await.expect("the daemon hears");
    id
  }

  /// The next frame of the daemon.
  async fn read(&mut self) -> Frame {
    let line = time::timeout(Duration::from_secs(300), self.lines.next()).await;
    let line = line.expect("the daemon says a frame in time").expect("the daemon is up");
    serde_json::from_str(&line.expect("a line")).expect("a frame is JSON")
  }

  /// The answer of the daemon to a verb, past each frame that it pushed before it.
  async fn ask(&mut self, verb: Verb) -> Answer {
    let id = self.said(verb).await;
    loop {
      match self.read().await {
        Frame::Reply { id: got, answer } if got == id => return answer,
        Frame::Refused { id: Some(got), error, .. } if got == id => panic!("refused: {error:?}"),
        _ => {}
      }
    }
  }

  /// The facts and the frames that the daemon pushed until an act is done.
  async fn until_done(&mut self, id: &str) -> (usize, usize) {
    let (mut facts, mut frames) = (0, 0);
    loop {
      frames += 1;
      let Frame::Event { event, .. } = self.read().await else { continue };
      match &*event {
        Event::Fact(_) => facts += 1,
        Event::Act(act) if *act.id == *id && matches!(act.phase, Phase::Done(_)) => {
          return (facts, frames);
        }
        _ => {}
      }
    }
  }
}

/// A daemon whose life told many facts, and a window that attaches at the start of its log and
/// reads nothing: the daemon pushes it the events of the life no faster than it reads them, so it
/// holds no copy of the log for it.
async fn a_window_that_reads_slowly_holds_no_copy_of_the_log(window: (usize, usize, u64)) {
  let (attached, most, wait) = window;
  let at = yard::Yard::new(format!("furb-host-slow-{}", process::id()));
  fs::write(at.join("big.txt"), "y".repeat(FILE - 1) + "\n").expect("the file is written");
  let local = Local::new(at.join("sock"));
  let listener = local.listen().await.expect("the daemon listens");
  let settings = Settings {
    opening: opening(&at),
    grace: GRACE,
    first: STARTING,
    stall: STALL,
    tailnet: None,
    cloud: None,
    door: None,
    data: None,
  };
  let served = local.clone();
  tokio::spawn(async move { run(&served, listener, settings).await });
  let mut driver = Peer::dialed(&local).await;
  let life = at.join("slow.jsonl").display().to_string();
  let open = Verb::Open {
    life: life.clone(),
    cwd: Some(at.display().to_string()),
    actor: None,
    roster: None,
    skills: None,
    config: None,
    claude: None,
    answers: false,
    attach: None,
  };
  assert_eq!(driver.ask(open).await, Answer::Done);
  assert_eq!(driver.ask(Verb::Attach { life: life.clone(), from: 0 }).await, Answer::Done);
  let (mut facts, mut last) = (0, String::new());
  while facts < attached {
    let word =
      format!("for i in range({DRAWS}):\n  chance()\nfor i in range({READS}):\n  read('big.txt')");
    let Answer::Act(rung) = driver.ask(Verb::Run { life: life.clone(), word, on: None }).await
    else {
      panic!("the word made no rung")
    };
    facts += driver.until_done(&rung).await.0;
    last = rung;
  }
  time::sleep(Duration::from_millis(500)).await;
  let before = furb_heap::live();
  let mut slow = Peer::dialed(&local).await;
  slow.said(Verb::Attach { life: life.clone(), from: 0 }).await;
  time::sleep(Duration::from_secs(wait)).await;
  let taken = furb_heap::live().saturating_sub(before);
  println!("a slow window on a life of {facts} facts: the daemon took {} KiB", taken >> 10);
  assert!(
    taken < most,
    "a window that reads nothing on a life of {facts} facts took {taken} bytes of the daemon, past {most}: the daemon copies the log for it"
  );
  drop(slow);
  read_at_once(&local, life, &last).await;
}

/// A window that attaches at the start of the log of a life and reads at once, up to the end of its
/// last rung: the allocations of the daemon and of the window for each frame that it reads stay
/// under `memory_allocs_per_frame` of `crates/xtask/budgets.toml`.
async fn read_at_once(local: &Local, life: String, last: &str) {
  let mut fast = Peer::dialed(local).await;
  let calls = furb_heap::calls();
  fast.said(Verb::Attach { life, from: 0 }).await;
  let frames = fast.until_done(last).await.1;
  let allocs = (furb_heap::calls() - calls) / frames.max(1);
  println!("a window that reads {frames} frames at once: {allocs} allocations for each frame");
  bounded("memory_allocs_per_frame", allocs, "each frame of a window that attaches");
}
