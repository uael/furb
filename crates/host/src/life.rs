//! A life as the host holds it: a thread of its own, with a runtime of tokio and a set of local
//! tasks, since the engine is not `Send`. The thread owns the engine. It awaits the open, and
//! tells how far it stands as [`crate::opens`] says, then one local task pumps the engine while it
//! waits for the next command, and keeps the log of the events of the life. A command that a
//! handle says while the life opens waits, and the life answers it once it stands. A life that
//! keeps its record writes its image as it goes and at its end, as [`crate::rebirth`] says, which
//! holds what the life keeps of the events that it told, and the next life of the record opens
//! from it.
//! Once the life ends, the thread holds its log for the readers
//! until each handle of the life is gone.
use std::{
  collections::{BTreeMap, BTreeSet, HashMap, VecDeque},
  fs::File,
  future::{self, poll_fn},
  hash::{DefaultHasher, Hash, Hasher},
  io::{self, BufRead, BufReader},
  iter, mem,
  ops::{Range, RangeInclusive},
  path::{Path, PathBuf},
  pin::{Pin, pin},
  sync::{Arc, Mutex},
  task::Poll,
  thread,
  time::Duration,
};

use base64::{Engine as _, engine::general_purpose::STANDARD};
use furb::{
  Engine, Fault, Object, checkpoint,
  engine::ROOT,
  image,
  life::{Log, Opening, Progress, Retrying, Stage, Stream},
  skill::ENABLE,
  verbs,
  view::{
    self, Act, Asked, Desk, Fold, Held, Kind, Name, Named, Page, Phase, Reach, Rendered, Rung,
    SHOWN, Sent, Shown, Streamed, ThreadNode, Threads,
  },
  wire::{outward, parsed},
  world::{
    self, Shape, answered,
    config::{CONFIGURED, Change, Layers},
    images, skills,
  },
};
use furb_wire::{ChainTrack, FollowUp, card::Skill};
use futures::stream::{self, Stream as Streams};
use serde::{Deserialize, Serialize, de};
use serde_json::{Value, json, value::to_raw_value};
use tokio::{
  runtime,
  sync::{
    broadcast::{self, error::RecvError},
    mpsc::{self, UnboundedReceiver, UnboundedSender},
    oneshot, watch,
  },
  task::{LocalSet, spawn_blocking, spawn_local},
  time::{Instant, sleep, sleep_until},
};

use crate::{
  backlog::{self, Backlog},
  cards::{self, Session, Times},
  changes::{Journal, journal},
  door::Door,
  ears::{ears, json_of_line},
  error::LifeError,
  event::{Event, Seq},
  opens::{Heard, Opens, Told, WHOLE, thousandths},
  queue::{QUEUE, Queue},
  rebirth::{self, Imaging, TAIL, Watch},
};

/// How many events a reader may stand behind the life before it reads them again from the log of
/// the life.
const BEHIND: usize = 256;

/// The least time between two tells of the cards of a life.
const CARDS: Duration = Duration::from_millis(250);

/// The value with which the operator closes a prompt of his that takes a text when he resolves its
/// thread.
const RESOLVED: &str = "resolved";

/// What a client says to a life. A command that names no chain says it on the root.
#[derive(Debug, Clone, PartialEq)]
pub enum Command {
  /// A prompt on a chain, of a shape, with a message, to an actor or to the actor of the chain: the
  /// act.
  Prompt { shape: String, message: String, to: Option<String>, on: Option<String> },
  /// A word that runs on a chain as a turn of the operator: the act of its rung.
  Rung { word: String, on: Option<String> },
  /// A prompt to the operator, closed with a line that the operator wrote, read as the shape that
  /// the prompt wants.
  Answer { id: String, line: String },
  /// A pause of an act or of a chain, with a cause.
  Pause { id: String, why: Option<String> },
  /// A wake of an act or of a chain.
  Wake { id: String },
  /// A cancel of an act or of a chain, with a cause.
  Cancel { id: String, why: Option<String> },
  /// A cancel of each open work of the life, as a kill asks before the end: each act that is not
  /// done and is no chain, that no other open work made, so the next life does not take it again.
  Halt,
  /// The turns of a chain, each as JSON.
  Turns { on: Option<String> },
  /// The words of a chain that run, by the rung that gave each one.
  Program { on: Option<String> },
  /// The standing of the life.
  Standing,
  /// The share of the window that the answer of a reply filled.
  Filled { id: String },
  /// The facts of a chain, of one kind or of each kind.
  Transcript { on: Option<String>, of: Option<String> },
  /// One name that the module of a chain binds.
  Inspect { name: String, on: Option<String> },
  /// The facts of an act, or null when no act has its name.
  Get { id: String },
  /// What an act came to, refused while it lives.
  Peek { id: String },
  /// The folder of a chain.
  Cwd { on: Option<String> },
  /// The acts that wait for a wake, each as its name and its kind.
  Pending,
  /// A close of an act with a value, as the record writes a value: `2.0` stays a float, and
  /// `{"is": "Refused", "args": ["why"]}` is a refusal.
  Close { id: String, value: String },
  /// The names that the module of a chain binds.
  Names { on: Option<String> },
  /// A stand of the life on its root, which the World makes after a change of its settings, as
  /// boot makes one: it reads the roster and the actor again. A person stands a life with the
  /// word `stand()`, as a model does.
  Stand,
  /// Each key of the configs of the folder of the life, with the value that wins for it and its
  /// layer.
  Settings,
  /// The skills of the life as its root finds them, each with how it plays.
  Plays,
  /// A change of a key of a layer of the configs, which the World keeps only when the catalog
  /// reads it, then a stand of the life on them: the act of the stand.
  Configure(Change),
  /// An image, in base64, kept in the gallery of the life under the digest of its bytes: the text
  /// by which a message names it under a name. A life with no gallery, as one that keeps no
  /// record, refuses it.
  Image { name: String, data: String },
  /// An image that the life shows: one of its gallery by its uri, or a file by its absolute path,
  /// as a value with its media type and its bytes in base64.
  Picture { source: String },
  /// The names of the models of the roster of the life put in place of the ones it held, then a
  /// stand of the life, which reads the catalog again and offers them: the act of the stand. The
  /// life goes on, and each later birth of it keeps them.
  Roster(Vec<String>),
  /// The fact that the operator read a chain or a thread up to now.
  Seen { about: String },
  /// The resolve of a thread of the operator: a close of each act that keeps it open, the last
  /// first, with the text `resolved` or with None, as its shape takes.
  Resolve { thread: String },
  /// A word of the operator that writes back what the life knew before a list of writes, at each
  /// path that the first of them wrote, as `Verb::Revert` says.
  Revert { writes: Vec<String>, on: Option<String> },
  /// A follow-up that the operator queued on a chain, under an entry that a second queue finds,
  /// which the life sends as a prompt of its shape and its message once the chain rests.
  Queue { entry: String, shape: String, message: String, on: Option<String> },
  /// A follow-up taken out of its queue before the life sent it.
  Unqueue { entry: String },
  /// The follow-ups that wait on a chain, in order.
  Queued { on: Option<String> },
  /// What waits for the operator, as a [`furb::view::Desk`], with each notice that the window
  /// still shows.
  Desk { notices: Vec<String> },
  /// The threads of a chain, as [`furb::view::Threads`], now or as they stood just after a
  /// moment. `read` is the place up to which the window read the chain, from which the runs of
  /// notes count the ones not yet read; none reads nothing.
  /// The threads of a chain as the window of `site` reads them: the mark of what it has not seen
  /// counts the seen of that site alone, and of the operator alone when none is given.
  Threads { on: Option<String>, at: Option<u64>, read: Option<u64>, site: Option<String> },
  /// The threads of every chain of the life but those it names, as one tree in the order of the
  /// list of the threads, now or as they stood just after a moment.
  Rail { hidden: Vec<String>, at: Option<u64> },
  /// The ladder of a chain, as [`furb::view::Held::ladder`] folds it, now or as it stood just
  /// after a moment.
  Ladder {
    on: Option<String>,
    at: Option<u64>,
    opened: Vec<String>,
    owed: Vec<String>,
    taken: Option<Vec<String>>,
    shown: Option<Shown>,
  },
  /// The acts as they stood just after a moment, each with its meaning then.
  AsOf { at: u64 },
  /// The act of a name as the life folds it now.
  Folded { id: String },
  /// A page of a thread, as [`furb::view::Held::page`] gives it, now or as it stood just after
  /// a moment.
  Thread { thread: String, reach: Reach, at: Option<u64> },
  /// The next page of the end of a thread for a reader who was given its pages before, as
  /// [`furb::view::Held::retold`] gives it from what those pages rendered, which the reply gives
  /// back with the page for the next one.
  Retell { rendered: Box<Rendered> },
  /// What each operator sent to the life, as the life holds it now.
  Sent,
  /// Each moment at which an act began or ended, in order, of the life, of the acts of one chain,
  /// or of the acts that the page of one thread shows.
  Moments { on: Option<String> },
  /// Each chain of the life in time, as [`furb::view::Held::tracks`] gives it.
  Tracks,
  /// The image of the life, which it takes once its record holds each fact that it said, and writes
  /// while it goes on: the reply comes once the write ended. An end soon after it writes no other
  /// image, so a handover asks it first. A life that keeps no record writes none and replies.
  Keep,
  /// The move of the life to the Monty of the next build, by its name, as [`Engine::leave`] says,
  /// once its record holds each fact that it said: a handover to a build of another Monty asks it
  /// in place of the image, which that build cannot read. The reply comes once the life moved, or
  /// once it cannot, which a notice says, and it then goes on. A life that moved says no fact more:
  /// it answers the views of its windows until its end, and each other command waits for that end.
  Leave { monty: String },
  /// The end of the life, which replies and then ends the life. A life whose record does not hold
  /// each fact that it said yet, as on a full disk, keeps the end, tells why in a notice, and ends
  /// once the record holds them: the reply comes then.
  End,
  /// A command of the engine said by a speaker other than the life itself, a skill as
  /// `skill/<name>` or a window as `operator/<login>`: each act and each fact that the command
  /// says is of that speaker, so a fact seen names the person who read.
  By { speaker: String, command: Box<Self> },
}

impl Command {
  /// The command said by a speaker, when it says acts or facts on the engine. A query, and a
  /// command of the configs, of the queue or of the meaning of the acts, stays as it is.
  #[must_use]
  pub fn by(self, speaker: String) -> Self {
    match self {
      Self::Prompt { .. }
      | Self::Rung { .. }
      | Self::Answer { .. }
      | Self::Pause { .. }
      | Self::Wake { .. }
      | Self::Cancel { .. }
      | Self::Halt
      | Self::Close { .. }
      | Self::Seen { .. }
      | Self::Resolve { .. }
      | Self::Revert { .. } => Self::By { speaker, command: Box::new(self) },
      // A read of the threads tells the window of the speaker what it has not seen.
      Self::Threads { on, at, read, .. } => Self::Threads { on, at, read, site: Some(speaker) },
      other => other,
    }
  }

  /// Whether the command reads the meaning of the acts that the life told, which the life answers
  /// with no engine, so after its end too, as [`viewed`] says.
  fn views(&self) -> bool {
    matches!(
      self,
      Self::Desk { .. }
        | Self::Threads { .. }
        | Self::Rail { .. }
        | Self::Ladder { .. }
        | Self::AsOf { .. }
        | Self::Folded { .. }
        | Self::Moments { .. }
        | Self::Tracks
        | Self::Thread { .. }
        | Self::Retell { .. }
        | Self::Sent
        | Self::Picture { .. }
    )
  }
}

/// What a life replies to a command.
#[derive(Debug, Clone, PartialEq)]
pub enum Reply {
  /// The command is done.
  Done,
  /// The name of the act that the command made.
  Act(String),
  /// What a query gives, as JSON.
  Value(Value),
  /// The items that a query gives, each as JSON.
  Values(Vec<Value>),
  /// A name of a module: the name of its type, its representation, and its value as JSON.
  Inspected {
    kind: String,
    repr: String,
    value: Value,
  },
  /// What waits for the operator.
  Desk(Desk),
  /// The threads of a chain.
  Threads(Threads),
  /// The threads of every chain of the life, as one tree.
  Rail(Vec<ThreadNode>),
  Ladder(Vec<Rung>),
  /// The acts as they stood at a moment.
  Acts(Vec<Act>),
  /// Each moment at which an act began or ended.
  Moments(Vec<u64>),
  /// Each chain of the life in time.
  Tracks(Vec<ChainTrack>),
  /// A page of a thread.
  Page(Page),
  /// The next page of the end of a thread for its reader, with what it rendered for the next one.
  Retold(Page, Box<Rendered>),
  /// What each operator sent.
  Sent(Vec<Sent>),
  /// The skills of the life, each with how it plays.
  Skills(Vec<Skill>),
}

/// One event under its place in the log.
pub(crate) type Logged = (Seq, Arc<Event>);

/// Where the thread of a life replies to a command.
pub(crate) type Replier = oneshot::Sender<Result<Reply, LifeError>>;

/// What a handle says to the thread of its life.
enum Message {
  Command(Command, Replier),
  /// What a reader of the log asks.
  Read(Read),
}

/// What a reader of the log asks of the thread of a life.
enum Read {
  /// The events of the log from a place, for a reader that stands behind the life.
  Since(Seq, oneshot::Sender<Since>),
  /// The reply of a command, with the place in the log where the life gave it.
  After(Command, oneshot::Sender<(Result<Reply, LifeError>, Seq)>),
}

impl Read {
  /// The reply, once the log took each event that the ears told, so each fact that the life said
  /// before it stands before the place that it gives. A life that ended answers only a view.
  async fn answered(self, engine: Option<&mut Engine>, life: &mut Life) {
    match self {
      Self::Since(from, reply) => {
        life.told(None);
        reply.send(life.since(from)).ok();
      }
      Self::After(command, reply) => {
        let replied = match engine {
          Some(engine) => commanded(engine, life, command).await,
          None if command.views() => viewed(life, ROOT, command),
          None => Err(LifeError::Ended),
        };
        life.told(None);
        reply.send((replied, life.since(Seq::MAX).tip)).ok();
      }
    }
  }
}

/// A life on its thread: what it keeps of the events that it told, the readers that hear each next
/// one, and what the ears and the provider told that is not in the log yet.
pub struct Life {
  kept: Kept,
  readers: broadcast::Sender<Logged>,
  heard: UnboundedReceiver<Event>,
  configs: Layers,
  /// Where the life keeps the images that a message names, which the provider reads.
  gallery: Option<PathBuf>,
  /// The home of the names of the roster that each birth of the life reads at a stand.
  roster: world::Roster,
  /// Where the handle reads the name of the session.
  name: Arc<Mutex<Option<String>>>,
  /// The record that the life keeps.
  record: Option<String>,
  /// How far the open of the life stands, which each window reads while the thread opens.
  opens: Told,
  /// The cards of the life as the daemon reads them, and what makes them: see [`Life::carded`].
  cards: watch::Sender<Option<Arc<Session>>>,
  /// The id of each command of the life that runs, whose end a handover waits for.
  commands: watch::Sender<BTreeSet<Name>>,
  times: Times,
  /// Whether an event changed what the cards read since the life last told them, and when it may
  /// tell them next.
  stale: bool,
  due: Instant,
  /// The time of each card that the life tells first: when its record last changed.
  first: Option<u64>,
  /// Why no life of this build opens the record, whose threads then only read.
  refused: Option<String>,
}

/// What a life keeps of the events that it told, which is the part of the host in the image of the
/// life, so a later life of the record stands where this one stood and reads no fact of its past:
/// the log, which is each event that it told, less those that a later event replaced (see
/// `Spent`), how many facts it told, the place in the time of the life of the last fact that
/// takes one, as [`view::timed`] says, the place in that time of each fact by its digest and of
/// each fact that the engine of this birth heard, what the actor watches to know when the life
/// writes its image, the queue of the follow-ups, the acts with their meaning, the work that the
/// life holds for its record, the name of the session, folded from each fact of the life, the facts
/// that the log let go since the record holds them, as [`Life::let_go`] says, and what the models
/// wrote and thought and when each act that lives began, which no fact holds and a page of a
/// thread reads. The image holds it as a [`Part`].
#[derive(Default, Serialize, Deserialize)]
struct Kept {
  log: Vec<Option<Slot>>,
  spent: Spent,
  said: Seq,
  time: Seq,
  facts: HashMap<u64, Seq>,
  births: Vec<Seq>,
  watch: Watch,
  queue: Queue,
  held: Held,
  backlog: Backlog,
  named: Named,
  gone: Gone,
  streams: Streamed,
}

/// A place of the log that holds an event. The place of the last event of an act names the act that
/// `Held` holds, which is that event, so the life and its image hold each act once. When a later
/// event of the act comes, the place takes the act as `Held` held it, as an event told.
#[derive(Clone, Serialize, Deserialize)]
enum Slot {
  Told(Arc<Event>),
  Held(Name),
}

impl Slot {
  /// The fact that the place holds.
  fn fact(&self) -> Option<&Value> {
    match self {
      Self::Told(event) => match &**event {
        Event::Fact(fact) => Some(fact),
        _ => None,
      },
      Self::Held(_) => None,
    }
  }
}

/// The part of the host in the image of a life: what the life keeps, under the version of its
/// meaning. serde reads it by the names of its fields, as the image of the crate reads its half: a
/// host of a later build reads the part of an earlier one when each field that it lacks takes a
/// default, and takes no part of another version, so the life opens by its record.
#[derive(Serialize, Deserialize)]
struct Part<K> {
  #[serde(deserialize_with = "version")]
  version: u32,
  kept: K,
}

/// The meaning of what the host keeps in the image of a life. The part keeps the view as the build
/// that wrote it folded the past of the life, so a later build shows the session as it was shown,
/// and folds only what comes after. A change that reads a part of before to another meaning with
/// no fault of the parse raises it, as a field of [`Kept`], or of a type of the view that it holds,
/// that keeps its name and its type and holds another thing, and so does a fix of the fold that
/// must reach the past of each life: each life then opens once by its record, which folds its past
/// again. A new field takes `#[serde(default)]`, a field that changes its name takes
/// `#[serde(alias)]`, and no type that the part holds denies a field that it does not know.
///
/// Version 6 holds each long text of the acts once, as [`Held`] writes them. Version 5 holds each
/// text in full, which [`Held`] reads as well, so a life opens from an image of either.
const VERSION: u32 = 6;
const READS: RangeInclusive<u32> = 5..=VERSION;

/// Refuse an old image before reading its events: version 4 kept whole modules in prefixes.
fn version<'de, D: serde::Deserializer<'de>>(read: D) -> Result<u32, D::Error> {
  let version = u32::deserialize(read)?;
  if !READS.contains(&version) {
    return Err(de::Error::custom("another version of the host"));
  }
  Ok(version)
}

/// The facts that the log of a life let go: each one before the last crossing of the record, which
/// the record holds, each fact that an open told but a fact of keep, and each fact of before the
/// last places when the life took its image, which the file of the log of the record holds, so a
/// log holds the last facts and not those of a whole life, and no fact that an open says again. The
/// log keeps the place and the digest of each, and a reader behind them reads them again from the
/// record or from that file, as [`Retell`] says.
#[derive(Clone, Default, Serialize, Deserialize)]
struct Gone {
  /// The place in the log of each fact let go that the record holds, in order, with its digest.
  places: Vec<(Seq, Digest)>,
  /// The place in the log of each fact let go that the file of the log holds, in order, with its
  /// digest.
  logged: Vec<(Seq, Digest)>,
  /// The length of the log when it last let go, from which the next let go reads.
  scanned: usize,
  /// The places of the log of what each open told, whose facts of keep the log keeps: the journal
  /// says them again at the opening of a birth, and the file of the record does not hold them.
  opened: Vec<Range<usize>>,
}

/// The places of the log whose event a later event replaced, which the log drops once the life told
/// [`BEHIND`] events after the event that replaced them, so a reader that stands no further behind,
/// and reads the log, still hears each event: an event of an act replaces each earlier event of
/// that act, and the act of a rung that has its word, or is done, replaces each part that a model
/// wrote for it. A life that holds an act for each fact, and a part
/// for each few words that a model streams, would else hold every state of each act and every part
/// of each reply for its whole life.
#[derive(Clone, Default, Serialize, Deserialize)]
struct Spent {
  /// The place of the last event of each act.
  acts: HashMap<Name, Seq>,
  /// The places of the parts that a model wrote for each rung that has no word yet.
  parts: HashMap<String, Vec<Seq>>,
  /// Each place that a later event replaced, under the place of that event, in order.
  replaced: VecDeque<(Seq, Seq)>,
}

impl Spent {
  /// An event heard at a place of the log, and the places that the log may drop now.
  fn heard(&mut self, seq: Seq, event: &Event) -> Vec<Seq> {
    match event {
      Event::Act(act) => {
        // A later event of an act moves the place of its name, which the map holds once.
        if let Some(at) = self.acts.get_mut(&*act.id) {
          self.replaced.push_back((seq, mem::replace(at, seq)));
        } else {
          self.acts.insert(Arc::clone(&act.id), seq);
        }
        if act.word.is_some() || matches!(act.phase, Phase::Done(_)) {
          let parts = self.parts.remove(&*act.id).unwrap_or_default();
          self.replaced.extend(parts.into_iter().map(|part| (seq, part)));
        }
      }
      Event::Text { rung, .. } | Event::Retried { rung, .. } => match self.parts.get_mut(rung) {
        Some(parts) => parts.push(seq),
        None => drop(self.parts.insert(rung.clone(), vec![seq])),
      },
      _ => {}
    }
    let mut dropped = Vec::new();
    while let Some(&(by, at)) = self.replaced.front()
      && by + BEHIND as Seq <= seq
    {
      self.replaced.pop_front();
      dropped.push(at);
    }
    dropped
  }
}

/// The handle of a life, which any thread holds: it says a command to the life and reads its
/// events.
#[derive(Clone)]
pub struct LifeHandle {
  inbox: UnboundedSender<Message>,
  readers: broadcast::Sender<Logged>,
  name: Arc<Mutex<Option<String>>>,
  opens: watch::Receiver<Opens>,
  cards: watch::Receiver<Option<Arc<Session>>>,
  commands: watch::Receiver<BTreeSet<Name>>,
  beat: watch::Receiver<Instant>,
}

/// How often the thread of a life marks that its loop turns: a thread that a call holds still marks
/// nothing, which [`LifeHandle::still`] reads.
const BEAT: Duration = Duration::from_millis(250);

impl Life {
  /// A life opened on a thread of its own, on the ears of the host and then on the ears of the
  /// crate. The host tells what the models write and what the life reports as events, in the place
  /// of the `stream` and the `log` of the opening. A life that does not open ends at once, with its
  /// fault.
  pub fn spawn(opening: Opening) -> Result<LifeHandle, LifeError> {
    // The life holds the record that it keeps from its spawn, before it reads it, so a host that
    // spawns it answers only once no other process can take the record.
    let lease = opening.record.as_deref().filter(|_| opening.keeps()).map(world::Lease::of);
    let lease = lease.transpose().map_err(|fault| LifeError::Refused(fault.to_string()))?;
    let (inbox, received) = mpsc::unbounded_channel();
    let (readers, _) = broadcast::channel(BEHIND);
    let told = readers.clone();
    let name = Arc::new(Mutex::new(None));
    let named = Arc::clone(&name);
    let (opened, opens) = Told::new();
    let (carded, cards) = watch::channel(None);
    let (running, commands) = watch::channel(BTreeSet::new());
    let (beating, beat) = watch::channel(Instant::now());
    let told = Tells {
      readers: told,
      name: named,
      opens: opened,
      cards: carded,
      commands: running,
      beat: beating,
    };
    thread::Builder::new()
      .name("furb-life".to_owned())
      .spawn(move || lived(opening, lease, received, told))
      .map_err(LifeError::Thread)?;
    Ok(LifeHandle { inbox, readers, name, opens, cards, commands, beat })
  }

  /// One event put in the log, and sent to each reader, then the follow-ups of a chain when the
  /// event changed them.
  fn put(&mut self, mut event: Event) {
    if let Event::Fact(fact) = &event {
      self.kept.said += 1;
      self.kept.time += u64::from(view::timed(fact));
      self.kept.held.noted(fact, self.kept.time);
      self.stale |= fact[0] == "seen";
      self.kept.facts.entry(digest(fact)).or_insert(self.kept.time);
      if self.kept.named.hear(fact, false) {
        self.named();
        self.stale = true;
      }
    }
    self.kept.watch.heard(&event);
    let queued = self.kept.queue.heard(&event);
    match &event {
      Event::Act(act) => {
        self.kept.streams.heard(act, cards::millis());
        let before = self.kept.held.took(Arc::clone(act)).map(|one| Event::Act(one).into());
        // Each reader hears the act as the life holds it, which keeps who made it through a birth.
        let held = self.kept.held.shared(&act.id).map(Arc::clone);
        let place = self.kept.spent.acts.get(&*act.id).and_then(|at| usize::try_from(*at).ok());
        if let (Some(before), Some(slot)) = (before, place.and_then(|at| self.kept.log.get_mut(at)))
        {
          *slot = Some(Slot::Told(before));
        }
        self.stale = true;
        // The commands that run change before any reader hears the act, so a reader that hears a
        // command start, as a handover asked then, finds it among them and waits for its end.
        if act.kind == Kind::Bash {
          let commands = &self.kept.held;
          self.commands.send_if_modified(|was| mem::replace(was, commands.commands()) != *was);
        }
        if let Some(held) = held {
          event = Event::Act(held);
        }
      }
      Event::Text { rung, text, thinking, .. } => {
        self.kept.streams.wrote(rung, [text, thinking], cards::millis());
      }
      Event::Retried { rung, retry, .. } => self.kept.streams.retried(rung, retry.clone()),
      Event::Fact(fact) => self.kept.streams.out(fact),
      _ => {}
    }
    let seq = self.kept.log.len() as Seq;
    for at in self.kept.spent.heard(seq, &event) {
      if let Some(slot) = usize::try_from(at).ok().and_then(|at| self.kept.log.get_mut(at)) {
        *slot = None;
      }
    }
    let event = Arc::new(event);
    self.kept.log.push(Some(match &*event {
      Event::Act(act) => Slot::Held(Arc::clone(&act.id)),
      _ => Slot::Told(Arc::clone(&event)),
    }));
    self.readers.send((seq, event)).ok();
    if let Some(queued) = queued {
      self.put(queued);
    }
  }

  /// The name of the session, as the facts of the life fold it, told to each handle.
  fn named(&self) {
    if let Ok(mut name) = self.name.lock() {
      *name = self.kept.named.name().map(str::to_owned);
    }
  }

  /// The cards of the life told to the daemon, when an event changed what they read and they are
  /// not the cards told before. A card is a fold of each act of the life, so the life tells its
  /// cards once in [`CARDS`] at most, whatever the count of its events.
  fn carded(&mut self) {
    if !mem::take(&mut self.stale) {
      return;
    }
    let at = self.first.take().unwrap_or_else(cards::now);
    let name = self.kept.named.name().map(str::to_owned);
    let threads = self.times.timed(self.kept.held.cards(&self.kept.streams), at);
    let (sent, skills) = (self.kept.held.sent(), self.kept.held.skills());
    let session = Session { name, threads, sent, skills, refused: self.refused.clone() };
    self.cards.send_if_modified(|told| {
      let changed = told.as_deref() != Some(&session);
      if changed {
        *told = Some(Arc::new(session));
      }
      changed
    });
    self.due = Instant::now() + CARDS;
  }

  /// The index of the threads of the record written from the cards of the life, at its end, unless
  /// the index of the record says them already.
  fn indexed(&mut self) {
    self.stale = true;
    self.carded();
    let told = self.cards.borrow().clone();
    if let (Some(record), Some(session)) = (&self.record, told)
      && cards::kept(Path::new(record)).is_none_or(|(kept, fresh)| !fresh || kept != *session)
      && let Err(no) = cards::keep(Path::new(record), &session)
    {
      self.put(Event::Notice(format!("The index of the threads of {record} is not written: {no}")));
    }
  }

  /// An event, and each event told after it that the log lacks, put in the log in turn, with each
  /// chain that they changed told once, after the last of them.
  fn told(&mut self, mut first: Option<Event>) {
    let mut changed: Vec<String> = Vec::new();
    while let Some(event) = first.take().or_else(|| self.heard.try_recv().ok()) {
      match event {
        Event::Changed(chain) if !changed.contains(&chain) => changed.push(chain),
        Event::Changed(_) => {}
        Event::Fact(fact) => {
          let timed = view::timed(&fact);
          self.put(Event::Fact(fact));
          if timed {
            self.kept.births.push(self.kept.time);
          }
        }
        Event::Act(act) => {
          let act = self.placed(act);
          self.put(Event::Act(act));
        }
        event => self.put(event),
      }
    }
    for chain in changed {
      self.put(Event::Changed(chain));
    }
  }

  /// Whether a fact is of the opening of a birth on a carry, which ends with the stand of its
  /// boot: the facts after that stand are those of the life.
  fn birth(&mut self, opening: &mut bool, fact: &Value) -> bool {
    let word = |at: usize| fact.get(at).and_then(Value::as_str);
    *opening &=
      !checkpoint::opened(word(0).unwrap_or_default(), word(2).unwrap_or_default(), word(3));
    // A carry can be the only source of a jump's destination. Keep the link without
    // counting the opening as another event in the history.
    if *opening && word(0) == Some("jumped") {
      self.kept.held.noted(fact, self.kept.time);
    }
    *opening
  }

  /// What an open told, less each fact of the opening of a birth on a carry: that opening says
  /// again what the carry restates, which each reader already heard, and the facts by
  /// which the life is born there, which a whole replay of the record never says, so none of them
  /// takes a place in the time of the life. The life then goes on with facts of its own, which the
  /// log tells whole.
  fn opened(&mut self, told: Vec<Event>, born: bool, progress: &Progress) {
    self.kept.births.clear();
    self.kept.held.born(born);
    let start = self.kept.log.len();
    let (mut opening, of) = (born, told.len() as u64);
    (progress.0)(Stage::Log, 0, of);
    for (at, event) in (1..).zip(told) {
      match &event {
        Event::Fact(fact) if self.birth(&mut opening, fact) => {
          let place = self.kept.facts.get(&digest(fact)).copied().unwrap_or(self.kept.time);
          self.kept.births.push(place);
        }
        _ => self.told(Some(event)),
      }
      (progress.0)(Stage::Log, at, of);
    }
    let told = start..self.kept.log.len();
    if self.record.is_some() {
      for (at, slot) in self.kept.log.iter_mut().enumerate().skip(start) {
        let Some(fact) = slot.as_ref().and_then(Slot::fact).filter(|fact| fact[0] != "keep") else {
          continue;
        };
        self.kept.gone.logged.push((at as Seq, Digest::of(fact)));
        *slot = None;
      }
    }
    self.kept.gone.opened.push(told);
  }

  /// Each act that a reader holds open and that the engine does not hold, told as ended by the end
  /// of the life that held it: the life before a crossing, whose carry made again only what this
  /// life holds, so no later fact ends the rest. A life that crossed nothing, as one on the image
  /// of a life on the same texts, holds each act that its readers hold open, so an act that it
  /// does not hold there is a defect, which the operator is told.
  fn unheld(&mut self, engine: &mut Engine, crossed: bool) -> Result<(), Fault> {
    let ended =
      self.kept.held.unheld(|id| Ok::<_, Fault>(engine.get(id)?.is_some()), self.kept.time)?;
    if !crossed && !ended.is_empty() {
      let names: Vec<&str> = ended.iter().map(|act| &*act.id).collect();
      self.put(Event::Notice(format!(
        "The view held acts open that this life does not hold, which a crossing left open: {}. \
         They end as interrupted.",
        names.join(", ")
      )));
    }
    for act in ended {
      self.put(Event::Act(Arc::new(act)));
    }
    Ok(())
  }

  /// The life stands where the life of its image stood, on what that life kept: no open told a
  /// fact, so the log takes none, and each reader reads the log of the life before. The fresh ears
  /// of the life take again the acts that the ears before held, and tell what they say as each
  /// later event.
  fn imaged(&mut self, kept: Kept, progress: &Progress) {
    self.kept = kept;
    self.let_go_logged();
    self.named();
    self.stale = true;
    (progress.0)(Stage::Log, 0, 0);
  }

  /// An act that the engine of this birth told, at its place in the log. The fold of the engine
  /// counts the facts that it heard, and the log holds each fact of the life once, from its first
  /// birth on, so a reader reads the place of each act in one time for the whole life.
  fn placed(&self, mut act: Arc<Act>) -> Arc<Act> {
    let placed = Arc::make_mut(&mut act);
    placed.began = self.place(placed.began);
    placed.ended = placed.ended.map(|ended| self.place(ended));
    act
  }

  /// The place in the log of a fact that the engine of this birth heard, by its count in the fold.
  fn place(&self, clock: Seq) -> Seq {
    let at = clock.checked_sub(1).and_then(|one| usize::try_from(one).ok());
    at.and_then(|one| self.kept.births.get(one)).copied().unwrap_or(clock)
  }

  /// The facts of a record before its last crossing, told first, in order, each with the acts
  /// that it changed, then the birth on the carry across it: the life boots on the carry and
  /// replays none of them, so each reader hears the life whole, and the watch of a stall holds
  /// only the acts that the open tells again. No engine of the life reads them, so no pause covers
  /// their acts. The facts of the opening of each birth on a carry before the last are told to no
  /// reader, as [`Life::opened`] says; each other fact is told, though it equals one before it, as
  /// a second pause of a chain. A record that the store cannot read tells nothing here, and its
  /// open says why. It gives whether the life is born on a carry. With `whole`, as for a record
  /// that no life opens, it tells each fact of the record, the facts after its last crossing too,
  /// and those of a record that never crossed.
  fn recalled(&mut self, record: &str, told: &Progress, whole: bool) -> bool {
    if !Path::new(record).exists() {
      return false;
    }
    (told.0)(Stage::Recall, 0, 0);
    // One pass over the heads of the lines gives the place of each crossing, and a record with
    // none tells nothing here, but a whole one.
    let Ok(crossings) = world::crossings(record) else { return false };
    let marks: Vec<usize> = crossings.into_iter().map(|at| at + 1).collect();
    if marks.is_empty() && !whole {
      return false;
    }
    let reads = &mut |done, of| (told.0)(Stage::Recall, thousandths((done, of), (0, 1)), WHOLE);
    let Ok(retold) = world::retold_with(record, reads) else { return true };
    // A fact that the record kept after its last entry stands nowhere, so a whole read reads on to
    // the end of the facts.
    let last = match marks.last() {
      Some(last) if !whole => *last,
      _ => retold.entries + 1,
    };
    let (mut passed, mut opening) = (0, false);
    let mut fold = Fold::default();
    // Each fact is folded as the read gives it and let go at once, since the record holds it: the
    // life holds the acts of its past, and no list of its facts.
    let mut take = |kept: usize, line: &str| {
      let Some(fact) = json_of_line(line) else { return };
      (told.0)(Stage::Recall, thousandths((1, 1), (kept as u64, last as u64)), WHOLE);
      while marks.get(passed).is_some_and(|mark| kept >= *mark) {
        (passed, opening) = (passed + 1, true);
      }
      if !self.birth(&mut opening, &fact) {
        let acts = fold.hear(&fact, &[], None);
        self.put(Event::Fact(fact));
        for act in acts {
          self.put(Event::Act(Arc::new(act)));
        }
        self.let_go();
      }
    };
    // A read that fails after it told a fact leaves the facts before it told, and the life is
    // born after them, as after a past that the read gave whole.
    if retold.before_kept(last, &mut take).is_ok() || self.kept.said > 0 {
      (told.0)(Stage::Recall, WHOLE, WHOLE);
      self.reborn();
    }
    true
  }

  /// Each fact of the log let go, since the record holds it: those that a crossing of the record
  /// passed, which the log and each image of it would else hold again. The log keeps an empty
  /// place for each, which [`Life::since`] fills from the record. A fact that kept a fact made
  /// stays, since the log of the record holds that entry as its number alone, and the fact made
  /// that an open says under another speaker.
  fn let_go(&mut self) {
    let opened = mem::take(&mut self.kept.gone.opened);
    let kept = |at: usize| opened.iter().any(|one| one.contains(&at));
    for (at, slot) in self.kept.log.iter_mut().enumerate().skip(self.kept.gone.scanned) {
      let fact = slot.as_ref().and_then(Slot::fact);
      let gone = |fact: &&Value| kept_kind(fact) != Some(world::MADE) && !kept(at);
      let Some(fact) = fact.filter(gone) else { continue };
      self.kept.gone.places.push((at as Seq, Digest::of(fact)));
      *slot = None;
    }
    self.kept.gone.scanned = self.kept.log.len();
  }

  /// Each fact of the log let go but those of its last [`TAIL`] places, since the file of the log of
  /// the record holds them: a life that never crosses would else hold each fact that it ever said,
  /// twice with the fact that says the record kept it, in memory and in each image, as one that held
  /// 6 GB of them after a day. A reader a little behind still finds its facts here and reads no
  /// file. The record holds each fact that the life said when it calls this, so the file does too.
  /// The facts of keep that an open told and the facts made stay, as in [`Life::let_go`].
  fn let_go_logged(&mut self) {
    if self.record.is_none() {
      return;
    }
    let gone = &mut self.kept.gone;
    let end = self.kept.log.len().saturating_sub(usize::try_from(TAIL).unwrap_or(usize::MAX));
    let slots = self.kept.log.iter_mut().enumerate().take(end).skip(gone.scanned);
    for (at, slot) in slots {
      let Some(fact) = slot.as_ref().and_then(Slot::fact) else { continue };
      let keep = fact[0] == "keep";
      let opened = || gone.opened.iter().any(|one| one.contains(&at));
      if keep && (kept_kind(fact) == Some(world::MADE) || opened()) {
        continue;
      }
      gone.logged.push((at as Seq, Digest::of(fact)));
      *slot = None;
    }
    gone.scanned = gone.scanned.max(end);
  }

  /// The birth after the past of the record: each event told so far, then each fact let go, since
  /// the record holds it, then the event of the birth, on no image.
  fn reborn(&mut self) {
    self.told(None);
    self.let_go();
    self.put(Event::Reborn(None));
    self.kept.watch.reborn();
  }

  /// The events of the log from a place, and the read of the facts among them that the log let
  /// go, which the reader reads from the record.
  fn since(&self, from: Seq) -> Since {
    let start = usize::try_from(from).unwrap_or(usize::MAX);
    let since = self.kept.log.iter().enumerate().skip(start);
    let logged = since.filter_map(|(at, one)| {
      let event = match one.as_ref()? {
        Slot::Told(event) => Arc::clone(event),
        Slot::Held(id) => Event::Act(Arc::clone(self.kept.held.shared(id)?)).into(),
      };
      Some((at as Seq, event))
    });
    let wanted = |places: &[(Seq, Digest)]| {
      places.iter().skip(places.partition_point(|(at, _)| *at < from)).cloned().collect::<Vec<_>>()
    };
    let retells = self.record.as_deref().map_or_else(Vec::new, |path| {
      let gone = &self.kept.gone;
      let record = Retell { from: Source::Record(path.to_owned()), wanted: wanted(&gone.places) };
      let log = Retell { from: Source::Log(format!("{path}.log")), wanted: wanted(&gone.logged) };
      [record, log].into_iter().filter(|one| !one.wanted.is_empty()).collect()
    });
    // The tip of a life that ended is its end, so a reader that comes at the tip hears the end.
    let ended = matches!(
      self.kept.log.last(),
      Some(Some(Slot::Told(event))) if matches!(**event, Event::Ended(_))
    );
    Since { logged: logged.collect(), retells, tip: self.kept.log.len() as Seq - Seq::from(ended) }
  }
}

/// What a fact that the log let go was: a fact of its digest, or the fact `keep` by which the
/// journal told that the record kept an entry, which holds the fact of its digest, with that
/// speaker and the rest of the entry, its place and whether the life rested. The file of the
/// record holds that entry as its number alone, so a reader makes the fact again from the fact
/// that the entry holds.
#[derive(Clone, Serialize, Deserialize)]
enum Digest {
  Fact(u64),
  Keep(u64, String, Vec<Value>),
}

impl Digest {
  /// What a fact of the log is.
  fn of(fact: &Value) -> Self {
    match fact.as_array().map(Vec::as_slice) {
      Some([kind, about, by, Value::Array(entry)]) if kind == "keep" && about == "" => {
        match entry.split_first() {
          Some((kept, rest)) => {
            Self::Keep(digest(kept), by.as_str().unwrap_or_default().to_owned(), rest.to_vec())
          }
          None => Self::Fact(digest(fact)),
        }
      }
      _ => Self::Fact(digest(fact)),
    }
  }
}

/// The events of the log from a place, and the reads of the facts among them that the log let go.
struct Since {
  logged: Vec<Logged>,
  retells: Vec<Retell>,
  tip: Seq,
}

/// What holds the facts that the log let go: the record, or the file of the log of the record,
/// which holds each fact that the life said, as `json_of` writes it, so each of its lines has the
/// digest of its fact.
enum Source {
  Record(String),
  Log(String),
}

/// The read of the facts that the log let go from a place on: their source, and the place and
/// digest of each. A source holds the facts in the order that the engine said them, which is not
/// always the order in which the life told them, so a fact of the source takes the first place of
/// its digest that no fact took yet, and the read gives each in the order of the places, as soon as
/// each place before it is taken. A place is a gap only when the read of the source ends with no
/// fact for it, as when the source does not read: a reader never loses a fact that it holds.
struct Retell {
  from: Source,
  wanted: Vec<(Seq, Digest)>,
}

/// The places that wait for a fact of the record, by the kind and the digest of the fact, each with
/// the speaker of a `keep` fact and the rest of the entry that it says.
type Places = HashMap<(bool, u64), VecDeque<(Seq, Option<(String, Vec<Value>)>)>>;

/// The facts of each read, given to a reader in the order of their places, one ahead of what the
/// reader read: a fact that is read again is a copy, and the facts that an open told are large.
/// Each read gives its own facts in order.
fn retold(retells: Vec<Retell>) -> Option<mpsc::Receiver<Logged>> {
  let mut reads: Vec<mpsc::Receiver<Logged>> = retells.into_iter().map(Retell::spawned).collect();
  if reads.len() < 2 {
    return reads.pop();
  }
  let (sender, receiver) = mpsc::channel(1);
  tokio::spawn(async move {
    let mut heads: Vec<Option<Logged>> = vec![None; reads.len()];
    loop {
      for (read, head) in reads.iter_mut().zip(&mut heads) {
        if head.is_none() {
          *head = read.recv().await;
        }
      }
      let first = heads
        .iter_mut()
        .filter(|one| one.is_some())
        .min_by_key(|one| one.as_ref().map(|one| one.0));
      let Some(one) = first.and_then(Option::take) else { return };
      if sender.send(one).await.is_err() {
        return;
      }
    }
  });
  Some(receiver)
}

impl Retell {
  /// The facts, read on a thread that may block, sent in the order of their places to a reader,
  /// one of them in the channel ahead of what the reader read.
  fn spawned(self) -> mpsc::Receiver<Logged> {
    let (sender, receiver) = mpsc::channel(1);
    spawn_blocking(move || self.told(&sender));
    receiver
  }

  /// Each fact read and sent, until the source ends, each place is filled, or the reader is gone.
  fn told(self, sender: &mpsc::Sender<Logged>) {
    let mut places: Places = HashMap::new();
    for (at, one) in &self.wanted {
      let (key, kept) = match one {
        Digest::Fact(one) => ((false, *one), None),
        Digest::Keep(one, by, rest) => ((true, *one), Some((by.clone(), rest.clone()))),
      };
      places.entry(key).or_default().push_back((*at, kept));
    }
    let mut order: VecDeque<Seq> = self.wanted.iter().map(|one| one.0).collect();
    // The facts that wait for a place before them. The journal tells the keep of each fact of a
    // run at the end of that run, so the keeps of a whole run wait here while the read passes the
    // run. No bound cuts the wait, since a place that is given up before the read reaches its
    // fact is a fact lost. At its worst, when the source lacks the fact of the first place, each
    // fact that is retold waits here until the read ends: the facts that the log let go, and no
    // more, since a fact with no place is not held.
    let mut ready: BTreeMap<Seq, Value> = BTreeMap::new();
    let give = |at: Seq, fact: Value| {
      sender.blocking_send((at, Arc::new(Event::Fact(fact)))).ok();
    };
    let first = order.front().copied();
    // A fact of the source by its digest, which the read makes only for a place that takes it,
    // and whether the read goes on.
    let mut take = |one: u64, fact: &dyn Fn() -> Value| {
      if let Some((at, kept)) = places.get_mut(&(true, one)).and_then(VecDeque::pop_front) {
        let (by, rest) = kept.unwrap_or_default();
        let entry: Vec<Value> = [fact()].into_iter().chain(rest).collect();
        ready.insert(at, json!(["keep", "", by, entry]));
      }
      if let Some((at, _)) = places.get_mut(&(false, one)).and_then(VecDeque::pop_front) {
        ready.insert(at, fact());
      }
      while let Some(&at) = order.front() {
        let Some(fact) = ready.remove(&at) else { break };
        give(at, fact);
        order.pop_front();
      }
      !order.is_empty() && !sender.is_closed()
    };
    let (read, name) = match &self.from {
      Source::Record(record) => (read_record(record, &mut take), record),
      Source::Log(log) => (read_log(log, &mut take), log),
    };
    if read.is_none()
      && let Some(at) = first
    {
      let why =
        format!("The file {name} does not read, so the facts that the log let go are gaps here.");
      sender.blocking_send((at, Arc::new(Event::Notice(why)))).ok();
    }
    // The read ended: each place that has no fact is a gap, and each fact that waited behind one
    // goes in the order of the places.
    for (at, fact) in ready {
      give(at, fact);
    }
  }
}

/// A fact by its digest, and whether the read goes on.
type Take<'a> = dyn FnMut(u64, &dyn Fn() -> Value) -> bool + 'a;

/// Each fact of the whole record. Once each place is filled, the rest of the record is read and
/// left.
fn read_record(record: &str, take: &mut Take<'_>) -> Option<()> {
  let mut goes = true;
  let told = &mut |line: &str| {
    if goes && let Some(fact) = json_of_line(line) {
      let one = digest(&fact);
      goes = take(one, &|| fact.clone());
    }
  };
  world::retold_live(record).ok()?.each(told).ok()
}

/// Each line of the file of the log, until each place is filled: a line is a fact as JSON writes
/// it, so its digest is the digest of its text, and only a line that a place takes is parsed. A
/// checkpoint is told as a view reads it, less what its line holds, so its line is parsed and its
/// digest is the digest of that fact.
fn read_log(log: &str, take: &mut Take<'_>) -> Option<()> {
  let head = format!("[\"{}\"", checkpoint::CHECKPOINT);
  for line in BufReader::new(File::open(log).ok()?).lines() {
    let line = line.ok()?;
    let viewed = line.starts_with(&head).then(|| json_of_line(&line)).flatten();
    let one = viewed.as_ref().map_or_else(|| digested(&line), digest);
    let fact = || viewed.clone().unwrap_or_else(|| serde_json::from_str(&line).unwrap_or_default());
    if !take(one, &fact) {
      break;
    }
  }
  Some(())
}

/// The kind of the entry that a fact tells the record kept, when it is a fact `keep`.
fn kept_kind(fact: &Value) -> Option<&str> {
  let entry = fact.get(3).and_then(|one| one.get(0)).and_then(|one| one.get(0));
  (fact.get(0).and_then(Value::as_str) == Some("keep")).then(|| entry?.as_str()).flatten()
}

/// The digest of a fact, by which the log knows a fact that it told: the digest of the text that
/// JSON writes of it, hashed as JSON writes it, with no copy of that text.
fn digest(fact: &Value) -> u64 {
  let mut hashing = Hashing(DefaultHasher::new());
  // A value writes to a writer that takes each byte with no fault, so no write fails.
  serde_json::to_writer(&mut hashing, fact).ok();
  // The end of a text, as the hash of a str adds it, so the digest is that of `digested`.
  hashing.0.write_u8(0xff);
  hashing.0.finish()
}

/// A writer that hashes each byte that it takes.
struct Hashing(DefaultHasher);

impl io::Write for Hashing {
  fn write(&mut self, bytes: &[u8]) -> io::Result<usize> {
    self.0.write(bytes);
    Ok(bytes.len())
  }

  fn flush(&mut self) -> io::Result<()> {
    Ok(())
  }
}

/// The digest of a fact as JSON writes it.
fn digested(text: &str) -> u64 {
  let mut hasher = DefaultHasher::new();
  text.hash(&mut hasher);
  hasher.finish()
}

/// The thread of a life, until each handle of the life is gone.
#[expect(
  clippy::disallowed_methods,
  reason = "the thread of each life blocks on its own current_thread runtime by design (#983 section 2)"
)]
fn lived(
  opening: Opening,
  lease: Option<world::Lease>,
  received: UnboundedReceiver<Message>,
  tells: Tells,
) {
  match runtime::Builder::new_current_thread().enable_all().build() {
    Ok(runtime) => LocalSet::new().block_on(&runtime, run(opening, lease, received, tells)),
    Err(no) => {
      let ended = Event::Ended(Some(format!("the life has no runtime: {no}")));
      tells.readers.send((0, Arc::new(ended))).ok();
    }
  }
}

/// Where the thread of a life tells what each handle of the life reads: its events, the name of
/// its session, how far its open stands, and its cards.
struct Tells {
  readers: broadcast::Sender<Logged>,
  name: Arc<Mutex<Option<String>>>,
  opens: Told,
  cards: watch::Sender<Option<Arc<Session>>>,
  commands: watch::Sender<BTreeSet<Name>>,
  beat: watch::Sender<Instant>,
}

/// The life: opened, then driven until it ends, and its log held for the readers after its end.
/// The lease of its record goes when it ends, so a later life of the record takes it.
async fn run(
  mut opening: Opening,
  lease: Option<world::Lease>,
  mut received: UnboundedReceiver<Message>,
  tells: Tells,
) {
  let Tells { readers, name, opens, cards, commands, beat } = tells;
  // The loop of the thread marks each of its turns, so a host knows a life whose thread a call
  // holds still.
  spawn_local(async move {
    loop {
      beat.send_replace(Instant::now());
      sleep(BEAT).await;
    }
  });
  let record = opening.record.clone().filter(|_| opening.keeps());
  let (told, heard) = mpsc::unbounded_channel();
  let configs = Layers::new(&opening.directory, opening.config.as_ref().map(PathBuf::from))
    .claude(opening.claude.as_ref().map(PathBuf::from));
  let mut life = Life {
    kept: Kept::default(),
    readers,
    heard,
    configs,
    gallery: opening.gallery(),
    roster: opening.roster.get_or_insert_default().clone(),
    name,
    first: record.as_deref().map(|one| cards::changed(Path::new(one))),
    refused: None,
    times: Times::kept(record.as_deref()),
    record,
    opens,
    cards,
    commands,
    stale: false,
    due: Instant::now(),
  };
  heard_as_events(&mut opening, &told);
  let folder = PathBuf::from(&opening.directory);
  let journal = life.record.clone().map(|one| Journal::spawn(folder, journal(&one), told.clone()));
  // The open, the move and the life hold large futures, which stay on the heap.
  let lives = lives(opening, lease, &mut life, &mut received, &told, journal.as_ref());
  let end = Box::pin(lives).await;
  let fault = flushed(end.fault, journal.as_ref()).await;
  for asked in end.asked {
    asked.send(fault.clone().map_or(Ok(Reply::Done), |one| Err(LifeError::Refused(one)))).ok();
  }
  life.told(None);
  if end.stood {
    life.indexed();
  }
  life.put(Event::Ended(fault.clone()));
  // A verb that waited for an open that failed hears why, and not only that the life ended, and a
  // view reads what the life told, read only.
  while let Some(message) = received.recv().await {
    match message {
      Message::Read(read) => read.answered(None, &mut life).await,
      Message::Command(command, reply) if command.views() => {
        reply.send(viewed(&life, ROOT, command)).ok();
      }
      Message::Command(_, reply) => {
        drop(reply.send(Err(fault.clone().map_or(LifeError::Ended, LifeError::Refused))));
      }
    }
  }
}

/// The opening tells the life, as events, what its models write, each retry of the call of a
/// model, and what it reports, in the place of the functions of the host that the opening holds.
fn heard_as_events(opening: &mut Opening, told: &UnboundedSender<Event>) {
  let writes = told.clone();
  opening.stream = Some(Stream(Arc::new(move |rung, chain, text, thinking| {
    let (rung, chain) = (rung.to_owned(), chain.to_owned());
    let (text, thinking) = (text.to_owned(), thinking.to_owned());
    writes.send(Event::Text { rung, chain, text, thinking }).ok();
  })));
  let retries = told.clone();
  opening.retrying = Some(Retrying(Arc::new(move |rung, chain, retry| {
    let (rung, chain) = (rung.to_owned(), chain.to_owned());
    let wait = u64::try_from(retry.wait.as_millis()).unwrap_or(u64::MAX);
    let at = cards::millis().saturating_add(wait).div_ceil(1000);
    let (attempt, most, wait, why) = (retry.attempt, retry.most, wait.div_ceil(1000), &retry.why);
    let retry = view::Retrying { attempt, most, wait, at, why: why.clone() };
    retries.send(Event::Retried { rung, chain, retry }).ok();
  })));
  let reports = told.clone();
  opening.log = Some(Log(Arc::new(move |line| {
    reports.send(Event::Notice(line.to_owned())).ok();
  })));
}

/// The fault that ended a life, with what its journal lost, once each change of its files is on the
/// disk: the end of a life waits for it, so a client that hears the end finds the journal whole.
async fn flushed(fault: Option<String>, journal: Option<&Journal>) -> Option<String> {
  let Some(journal) = journal else { return fault };
  match (fault, journal.flushed().await) {
    (fault, Ok(())) => fault,
    (None, Err(lost)) => Some(lost.to_string()),
    (Some(fault), Err(lost)) => Some(format!("{fault}, and {lost}")),
  }
}

/// How a life ended: the fault that ended it, when one did, each client that ended it, which
/// hears the reply once the life is over, and whether the life stood. A life that never opened
/// holds no act of the tail of its record, so it writes no index of its threads.
struct End {
  fault: Option<String>,
  asked: Vec<Replier>,
  stood: bool,
}

/// The life opened and driven until it ends, on the one journal of its changes, and how it ended.
/// A record that no life opens ends with no life, once it told its facts.
///
/// A life whose image agrees with its record opens from it: the host stands on what the life of
/// the image kept, reads no fact of the record before the image, and hears what the engine says
/// of each entry after it, as after an image at rest. Each other life tells the past of its record
/// first, as [`Life::recalled`] says, and opens by the record. A life whose image does not load
/// opens by the record once, and tells its past after that open and before its birth.
#[expect(
  clippy::too_many_arguments,
  reason = "the thread of a life owns the opening, the lease of its record, the engine, the inbox, the events and the journal, and lends each to this open"
)]
async fn lives(
  opening: Opening,
  lease: Option<world::Lease>,
  life: &mut Life,
  received: &mut UnboundedReceiver<Message>,
  told: &UnboundedSender<Event>,
  journal: Option<&Journal>,
) -> End {
  // The host reads the entries of the record itself, one at a time.
  let opening = Opening { entries: Some(false), ..opening };
  let record = opening.record.clone().filter(|_| opening.keeps());
  let progress = life.opens.progress();
  life.opens.born();
  // A record that no life opens, as one from before the stable cut, tells each of its facts, which
  // each window reads, read only, and the life ends with why.
  if let Some((one, no)) =
    record.as_deref().and_then(|one| Some((one, world::unopened(Path::new(one))?)))
  {
    life.refused = Some(no.to_string());
    life.recalled(one, &progress, true);
    return End { fault: Some(no.to_string()), asked: Vec::new(), stood: false };
  }
  let images = record.as_deref().is_some_and(|one| image::agrees(Path::new(one)));
  let mut born =
    record.as_deref().filter(|_| !images).is_some_and(|one| life.recalled(one, &progress, false));
  let ears = ears(told.clone(), journal, record.as_deref());
  let mut kept = None::<Kept>;
  // A life that told its past stands on it, and on no image that came after.
  let mut stands = |part: &[u8]| {
    kept = stood(images, part);
    kept.is_some()
  };
  let again = opening.clone();
  let engine = match opening.open(ears, progress.clone(), &mut stands, lease.clone()).await {
    Ok((engine, _)) => engine,
    Err(fault) => return End { fault: Some(fault.to_string()), asked: Vec::new(), stood: false },
  };
  match (kept, images, record.as_deref()) {
    (Some(kept), ..) => life.imaged(kept, &progress),
    (None, images, record) => {
      let birth = iter::from_fn(|| life.heard.try_recv().ok()).collect();
      // The image named the tip of the record and did not load, as one whose body is torn, so
      // the life opened by its record before it told its past: it tells its past, then the
      // birth that its record already keeps.
      if let (true, Some(one)) = (images, record) {
        born = life.recalled(one, &progress, false);
      }
      life.opened(birth, born, &progress);
    }
  }
  let crosses = record.is_some() && engine.crosses();
  let (mut engine, held) = if crosses {
    match moved(engine, again.clone(), lease, life, told, journal, &progress, received).await {
      Ok(moved) => moved,
      Err(fault) => return End { fault: Some(fault.to_string()), asked: Vec::new(), stood: true },
    }
  } else {
    (engine, Vec::new())
  };
  if let Err(fault) = life.unheld(&mut engine, born || crosses) {
    return End { fault: Some(fault.to_string()), asked: Vec::new(), stood: true };
  }
  let inbox = Inbox { held: held.into(), received };
  let (fault, asked) = driven(engine, life, inbox, &again).await;
  End { fault: fault.map(|one| one.to_string()), asked, stood: true }
}

/// What the host part of an image holds, which the life stands on when an image agrees with its
/// record.
fn stood(images: bool, part: &[u8]) -> Option<Kept> {
  images.then(|| serde_json::from_slice::<Part<Kept>>(part).ok().map(|one| one.kept)).flatten()
}

/// The life that opened on the texts of an earlier build, as its image or its record holds them,
/// moved to this build once each reader heard it: the carry of its tip, gathered from the life,
/// which then ends, the move of its record, as [`furb::checkpoint::Crossing::crossed`] says, then
/// the open again by its record, which boots on that carry and tells each chain the lines of the
/// engine that differ, as an open of its own, whose stages each window shows. The life ends before
/// the move proves that this build boots on the carry, so the host holds one engine of the life at
/// a time: a long life holds gigabytes. Each reader reads the life that it leaves meanwhile, as
/// [`crossing`] says, and each other message waits, so no word runs on the texts that the life
/// leaves: the life gives back those messages, in order, with the engine on this build. A carry
/// that the life does not give leaves the life as it runs. A move that this build refuses, as one
/// whose carry it cannot boot, writes nothing: the life opens again on the texts of its record, by
/// its image as at its first open, and its windows are told why.
#[expect(
  clippy::too_many_arguments,
  reason = "a crossing takes the engine and the opening that it leaves, the lease of the record, the life, the events, the journal, the progress of the open and the inbox"
)]
async fn moved(
  mut engine: Engine,
  opening: Opening,
  lease: Option<world::Lease>,
  life: &mut Life,
  told: &UnboundedSender<Event>,
  journal: Option<&Journal>,
  progress: &Progress,
  received: &mut UnboundedReceiver<Message>,
) -> Result<(Engine, Vec<Message>), Fault> {
  life.opens.born();
  (progress.0)(Stage::Cross, 0, 0);
  // The gather of the carry holds the thread, so each window that asked before it reads the life
  // first.
  let mut held = Vec::new();
  while let Ok(message) = received.try_recv() {
    crossing(message, life, &mut held);
  }
  let notice = |no: Fault| {
    Event::Notice(format!(
      "The life goes on with the engine of its record, which this build does not cross: {no}"
    ))
  };
  let carry = match engine.crossing() {
    Ok(carry) => carry,
    Err(no) => {
      life.put(notice(no));
      (progress.0)(Stage::Log, 0, 0);
      return Ok((engine, held));
    }
  };
  drop(engine);
  if let Some(lost) = flushed(None, journal).await {
    return Err(Fault::refused(lost));
  }
  while let Ok(event) = life.heard.try_recv() {
    life.told(Some(event));
  }
  // The life kept each fact of the log before it ended, so the record holds each of them.
  life.let_go();
  let crossed = carry.crossed(&opening, lease.clone());
  if let Err(no) = answering(pin!(crossed), life, received, &mut held).await {
    life.put(notice(no));
  }
  // A move drops the image, so only a life that stays on the texts of its record opens from it.
  let images = opening.record.as_deref().is_some_and(|one| image::agrees(Path::new(one)));
  let mut kept = None::<Kept>;
  let mut stands = |part: &[u8]| {
    kept = stood(images, part);
    kept.is_some()
  };
  let ears = ears(told.clone(), journal, opening.record.as_deref());
  let open = opening.open(ears, progress.clone(), &mut stands, lease);
  let (engine, _) = answering(pin!(open), life, received, &mut held).await?;
  if let Some(kept) = kept {
    life.imaged(kept, progress);
  } else {
    let birth = iter::from_fn(|| life.heard.try_recv().ok()).collect();
    life.opened(birth, true, progress);
  }
  Ok((engine, held))
}

/// The end of a step of a crossing, with each message that comes meanwhile answered by
/// [`crossing`].
async fn answering<T>(
  mut step: Pin<&mut impl Future<Output = T>>,
  life: &Life,
  received: &mut UnboundedReceiver<Message>,
  held: &mut Vec<Message>,
) -> T {
  loop {
    tokio::select! {
      biased;
      done = &mut step => break done,
      Some(message) = received.recv() => crossing(message, life, held),
    }
  }
}

/// A message that a life receives while it crosses, answered from what it holds before the
/// crossing: a read of its log and a view. Each other message waits in `held`, in order. A read
/// takes no event that the open after the crossing tells, which the log takes once that open ends.
fn crossing(message: Message, life: &Life, held: &mut Vec<Message>) {
  match message {
    Message::Read(Read::Since(from, reply)) => {
      reply.send(life.since(from)).ok();
    }
    Message::Command(command, reply) if command.views() => {
      reply.send(viewed(life, ROOT, command)).ok();
    }
    other => held.push(other),
  }
}

/// The messages of a life on this build: each that waited while the life crossed, in order, then
/// each that it receives.
struct Inbox<'a> {
  held: VecDeque<Message>,
  received: &'a mut UnboundedReceiver<Message>,
}

impl Inbox<'_> {
  async fn next(&mut self) -> Option<Message> {
    match self.held.pop_front() {
      Some(message) => Some(message),
      None => self.received.recv().await,
    }
  }
}

/// What woke the thread of a life.
enum Woke {
  Told(Event),
  Stopped(Fault),
  Said(Option<Message>),
  /// The record holds each fact that the life waited for it to hold, or the life told its cards,
  /// which were due.
  Kept,
  /// The image that the life wrote as it goes landed, or did not.
  Imaged(Result<(), Fault>),
}

/// The engine driven while it hears each command, until a client ends it, each handle is gone, or
/// a fault stops it, with that fault and each client that ended it. A life that keeps a record
/// ends with its image, as [`ended`] says.
///
/// While the record holds no place for facts that the life said, as on a full disk, the engine
/// holds them in memory, and a drop of the engine loses them: the life keeps each end that it is
/// told and outlives its handles until the record takes each of them. It wakes
/// on the outcome of each write of the record, which the ear of the record tries again on a clock
/// of its own, since no event tells that a disk has room again.
async fn driven(
  mut engine: Engine,
  life: &mut Life,
  mut inbox: Inbox<'_>,
  opening: &Opening,
) -> (Option<Fault>, Vec<Replier>) {
  let record = if opening.keeps() { opening.record.as_deref() } else { None };
  let mut asks = Asks { opening, ended: Vec::new(), leaves: None };
  let mut gone = false;
  let mut imaging = Imaging::default();
  life.kept.streams.lined(engine.lines());
  // A life that opened on no image may owe one before anything wakes it.
  owed_image(&mut engine, life, record, &mut imaging);
  loop {
    let ends = gone || !asks.ended.is_empty();
    let owed = imaging.asked() || life.kept.watch.images(life.kept.said);
    let holds = ends || asks.leaves.is_some() || life.kept.backlog.holds();
    let waits = (holds || record.is_some() && owed) && engine.unkept() > 0;
    let woke = tokio::select! {
      biased;
      Some(event) = life.heard.recv() => Woke::Told(event),
      () = sleep_until(life.due), if life.stale => { life.carded(); Woke::Kept }
      woke = pumped(&mut engine, waits) => woke,
      message = inbox.next(), if !gone => Woke::Said(message),
      written = imaging.written(), if imaging.writes() => Woke::Imaged(written),
    };
    match woke {
      Woke::Told(event) => life.told(Some(event)),
      Woke::Kept | Woke::Imaged(Ok(())) => {}
      Woke::Imaged(Err(no)) => life.put(unimaged(&no)),
      Woke::Stopped(fault) => {
        drop(engine);
        return (Some(fault), asks.ended);
      }
      Woke::Said(None) => gone = true,
      Woke::Said(Some(Message::Command(Command::Keep, reply))) => imaging.ask(reply, record),
      Woke::Said(Some(message)) => {
        said(message, &mut engine, life, &mut asks).await;
        if let Some(fault) = engine.stopped().cloned() {
          drop(engine);
          return (Some(fault), asks.ended);
        }
      }
    }
    drained(&mut engine, life);
    life.kept.streams.lined(engine.lines());
    weighed(&mut engine, life, record);
    if let Some(fault) = engine.stopped().cloned() {
      drop(engine);
      return (Some(fault), asks.ended);
    }
    if (gone || !asks.ended.is_empty()) && engine.unkept() == 0 {
      return (ended(engine, life, imaging).await, asks.ended);
    }
    if engine.unkept() == 0
      && let Some(leaves) = asks.leaves.take()
      && let Some(clients) = left(&mut engine, life, &mut inbox, leaves).await
    {
      return (None, clients);
    }
    owed_image(&mut engine, life, record, &mut imaging);
  }
}

/// What the clients of a life asked that waits until the record holds each fact: how the life
/// opened, the clients that ended it, and its move to another Monty.
struct Asks<'a> {
  opening: &'a Opening,
  ended: Vec<Replier>,
  leaves: Option<Leaves<'a>>,
}

/// One message of a client that the life hears as it goes: a read of its log, a command, or an ask
/// that waits.
async fn said(message: Message, engine: &mut Engine, life: &mut Life, asks: &mut Asks<'_>) {
  match message {
    Message::Read(read) => read.answered(Some(engine), life).await,
    Message::Command(Command::End, reply) => {
      asks.ended.push(reply);
      if engine.unkept() > 0 {
        life.put(Event::Notice(backlog::unkept(engine.unkept())));
      }
    }
    Message::Command(Command::Leave { monty }, reply) => {
      asks.leaves = Some(Leaves { opening: asks.opening, monty, reply });
    }
    Message::Command(command, reply) => {
      let replied = commanded(engine, life, command);
      reply.send(replied.await).ok();
    }
  }
}

/// The ask of a life to move to the Monty of the next build: how the life opened, the name of that
/// Monty, and the peer that hears once it moved.
struct Leaves<'a> {
  opening: &'a Opening,
  monty: String,
  reply: Replier,
}

/// The life moved to another Monty, as [`Command::Leave`] says, then held for its windows until its
/// end: each client that ended it, or nothing when it cannot move and goes on. The gather of the
/// carry holds the thread, so each view asked before it is answered first, and the stage `cross`
/// tells each window what it waits for. No image is written: the record goes past each of them.
async fn left(
  engine: &mut Engine,
  life: &mut Life,
  inbox: &mut Inbox<'_>,
  Leaves { opening, monty, reply }: Leaves<'_>,
) -> Option<Vec<Replier>> {
  life.told(None);
  life.opens.born();
  let progress = life.opens.progress();
  (progress.0)(Stage::Cross, 0, 0);
  let mut held = Vec::new();
  let mut leaving = pin!(engine.leave(opening, &monty));
  let moved = loop {
    tokio::select! {
      biased;
      Some(message) = inbox.next() => crossing(message, life, &mut held),
      moved = &mut leaving => break moved,
    }
  };
  inbox.held.extend(held);
  if let Err(no) = &moved {
    life.put(Event::Notice(format!(
      "The life does not cross to the Monty of the next build, which opens it by its record: {no}"
    )));
    (progress.0)(Stage::Log, 0, 0);
  }
  reply.send(Ok(Reply::Done)).ok();
  moved.ok()?;
  let mut waiting = Vec::new();
  while let Some(message) = inbox.next().await {
    match message {
      Message::Command(Command::End, ended) => return Some(vec![ended]),
      Message::Command(Command::Keep | Command::Leave { .. }, again) => {
        again.send(Ok(Reply::Done)).ok();
      }
      other => crossing(other, life, &mut waiting),
    }
  }
  Some(Vec::new())
}

/// The engine of a life dropped at the end of the life, as [`rebirth::ended`] says, with what the
/// life keeps once the log took each event that the ears told, and once the image that it wrote as
/// it went landed. A life whose image landed as it went and that said few facts after it writes no
/// other, as [`rebirth::Watch::near`] says: what no fact holds, as a notice or the thinking of a
/// reply told after that image, goes with the life.
async fn ended(engine: Engine, life: &mut Life, mut imaging: Imaging) -> Option<Fault> {
  life.kept.streams.lined(engine.lines());
  if imaging.writes()
    && let Err(no) = imaging.written().await
  {
    life.put(unimaged(&no));
  }
  life.told(None);
  life.kept.held.shown(&mut life.kept.streams);
  // The index stands before the image: a daemon that ends between them leaves a record whose
  // next daemon reads its cards from the index, where none would fold the whole record for them.
  life.indexed();
  // The record holds each fact after that image, so the next life feeds them, as after a crash.
  if imaging.landed() && life.kept.watch.near() {
    return None;
  }
  life.let_go_logged();
  // The next life opens from this image, so it stands on one.
  life.kept.watch.imaged();
  let record = life.record.as_deref().map(Path::new);
  let part = Part { version: VERSION, kept: &life.kept };
  rebirth::ended(engine, record, &part)
}

/// The image of a life that keeps its record and passed its tail, as [`rebirth::TAIL`] says, or
/// that a peer asked for its image, taken once the record holds each fact, and written as the life
/// goes on: a later open goes on from the image and feeds what the record took after it. A life
/// that cannot take or write an image tries again past its next tail, and one whose last image is
/// still being written takes none.
fn owed_image(engine: &mut Engine, life: &mut Life, record: Option<&str>, imaging: &mut Imaging) {
  let owed = imaging.asked() || life.kept.watch.images(life.kept.said);
  let ready = owed && engine.unkept() == 0 && !imaging.writes();
  let (Some(record), true) = (record, ready) else { return imaging.replied() };
  imaging.takes();
  life.told(None);
  life.let_go_logged();
  life.kept.watch.imaged();
  life.kept.held.shown(&mut life.kept.streams);
  // The part of the host goes to the write as its text, which one buffer holds, where a copy of
  // what the life keeps would allocate each act and each event again.
  match image::take(engine, Path::new(record)) {
    Ok(Some(taken)) => match to_raw_value(&Part { version: VERSION, kept: &life.kept }) {
      Ok(part) => imaging.start(taken, part),
      Err(no) => life.put(unimaged(&Fault::refused(no.to_string()))),
    },
    Ok(None) => {}
    Err(no) => life.put(unimaged(&no)),
  }
  imaging.replied();
}

/// The notice of an image that the life did not write.
fn unimaged(no: &Fault) -> Event {
  Event::Notice(format!("The life wrote no image at its rest: {no}"))
}

/// The work of a life paused or woken as its record lacks facts or holds each again, as
/// [`backlog`] says, with the notice of each change.
fn weighed(engine: &mut Engine, life: &mut Life, record: Option<&str>) {
  match record.map(|one| life.kept.backlog.weighed(engine, one)) {
    Some(Ok(Some(notice))) => life.put(Event::Notice(notice)),
    Some(Err(no)) => life.put(Event::Notice(format!("The life cannot hold its work: {no}"))),
    Some(Ok(None)) | None => {}
  }
}

/// What the engine comes to, pumped: a fault that stops it, or, when the life waits for its record,
/// the moment the record holds each fact that the life said. Each pump lets the ear of the record
/// write what waits, so the life hears the outcome of each write.
async fn pumped(engine: &mut Engine, waits: bool) -> Woke {
  poll_fn(|cx| match engine.pump(cx.waker()) {
    Err(fault) => Poll::Ready(Woke::Stopped(fault)),
    Ok(()) if waits && engine.unkept() == 0 => Poll::Ready(Woke::Kept),
    Ok(()) => Poll::Pending,
  })
  .await
}

/// The chain whose queue a command of the queue names, and the thread that it names on that
/// chain: a follow-up on a thread waits on the chain of the thread.
fn queued_on(life: &Life, on: String) -> (String, Option<String>) {
  let thread = life.kept.held.shared(&on).filter(|act| act.kind == Kind::Prompt);
  match thread {
    Some(act) => (act.chain.to_string(), Some(on)),
    None => (on, None),
  }
}

/// What a command comes to: on the configs of the life for a command of its configs, on the home of
/// its roster for a change of the roster, on the queue of the life for a command of the queue, on
/// the acts that the life told for a query of their meaning, and else on the engine.
async fn commanded(engine: &mut Engine, life: &Life, command: Command) -> Result<Reply, LifeError> {
  let root = engine.root().to_owned();
  let chain = |on: Option<String>| on.unwrap_or_else(|| root.clone());
  match command {
    Command::By { speaker, command } => spoken(engine, life, &speaker, *command).await,
    Command::Resolve { thread } => resolved(engine, life, &thread),
    Command::Revert { writes, on } => revert(engine, life, &writes, on),
    Command::Halt => {
      for id in life.kept.held.open_work() {
        engine.cancel(&id, verbs::Cancel { why: None })?;
      }
      Ok(Reply::Done)
    }
    Command::Queue { entry, shape, message, on } => {
      let (chain, on) = queued_on(life, chain(on));
      if !life.kept.queue.holds(&entry) {
        let mut words: Vec<Object> = ["add", &entry, &shape, &message].map(Object::string).into();
        words.extend(on.as_deref().map(Object::string));
        engine.say(QUEUE, &chain, words)?;
      }
      Ok(Reply::Done)
    }
    Command::Unqueue { entry } => {
      let follow = life.kept.queue.takes(&entry);
      let follow =
        follow.ok_or_else(|| LifeError::Refused(format!("No follow-up {entry} waits.")))?;
      engine.say(QUEUE, &follow.chain, ["drop", &entry].map(Object::string).into())?;
      Ok(Reply::Done)
    }
    Command::Queued { on } => {
      let (chain, on) = queued_on(life, chain(on));
      let mut waiting = life.kept.queue.waiting(&chain);
      waiting.retain(|one| on.is_none() || one.thread == on);
      let waiting = waiting.iter().map(serde_json::to_value).collect::<Result<_, _>>();
      Ok(Reply::Values(waiting.map_err(|no| LifeError::Refused(no.to_string()))?))
    }
    command if command.views() => viewed(life, &root, command),
    Command::Settings => {
      let settings = life.configs.get()?.into_iter().map(|one| json!(one));
      Ok(Reply::Values(settings.collect()))
    }
    Command::Plays => {
      let standing = outward(engine.standing()?.as_ref());
      let directory = standing.get(1).and_then(Value::as_str).unwrap_or_default().to_owned();
      let cwd = engine.cwd(verbs::Cwd { on: Some(root.clone()) })?;
      let of = verbs::Transcript { on: Some(root.clone()), of: Some(ENABLE.to_owned()), at: None };
      let facts = engine.transcript(of)?;
      let places = life.configs.places();
      Ok(Reply::Skills(skills::played(&directory, &cwd, &places, &facts)))
    }
    Command::Configure(change) => configured(engine, life, change).await,
    Command::Image { name, data } => imaged(life, &name, &data),
    Command::Roster(names) => {
      life.roster.set(Some(names));
      answered_by(engine, Command::Stand)
    }
    other => answered_by(engine, other),
  }
}

/// A change of the configs of a life kept, then a stand of the life on them: the act of the stand.
/// The life says the value that now wins for the key, so each kit hears the change of its own
/// keys, as the fact of a record says it to each later life.
async fn configured(engine: &mut Engine, life: &Life, change: Change) -> Result<Reply, LifeError> {
  let key = change.key.clone();
  life.configs.set(change).await?;
  let won = life.configs.get()?.into_iter().find(|one| one.key == key);
  let value = won.map_or(Value::Null, |one| one.value);
  let [key, value] = [json!(key), value].map(|one| parsed(&one.to_string()));
  engine.say(CONFIGURED, ROOT, [key?, value?].into())?;
  answered_by(engine, Command::Stand)
}

/// An image, in base64, kept in the gallery of a life: the text by which a message names it.
fn imaged(life: &Life, name: &str, data: &str) -> Result<Reply, LifeError> {
  let refused = |why: String| LifeError::Refused(why);
  let gallery = life.gallery.as_deref();
  let gallery = gallery.ok_or_else(|| refused("This session keeps no image.".to_owned()))?;
  let bytes = STANDARD.decode(data).map_err(|no| refused(no.to_string()))?;
  let (uri, _) = images::keep(gallery, &bytes).map_err(|no| refused(no.to_string()))?;
  Ok(Reply::Value(Value::String(images::reference(name, &uri))))
}

/// An image that the life shows, from its gallery or from a file, with its media type.
fn pictured(life: &Life, source: &str) -> Result<Reply, LifeError> {
  let refused = |why: String| LifeError::Refused(why);
  let (media, bytes) = match life.gallery.as_deref() {
    Some(gallery) if source.starts_with(images::SCHEME) => images::read(gallery, source),
    _ => images::file(Path::new(source)),
  }
  .map_err(|no| refused(no.to_string()))?;
  Ok(Reply::Value(json!({ "media": media, "data": STANDARD.encode(bytes) })))
}

/// What a command comes to, said by a speaker: the life speaks as that speaker for the command
/// alone, then as before, whatever the command came to.
async fn spoken(
  engine: &mut Engine,
  life: &Life,
  speaker: &str,
  command: Command,
) -> Result<Reply, LifeError> {
  let before = engine.site(Some(speaker))?;
  let reply = Box::pin(commanded(engine, life, command)).await;
  engine.site(Some(&before))?;
  reply
}

/// The revert of a list of writes: a word of his that writes back what the life knew at each path
/// that they wrote, which the transcript shows as his turn, as each act of a person. The word names
/// each path in the folder where it runs from that folder, as a model would.
fn revert(
  engine: &mut Engine,
  life: &Life,
  writes: &[String],
  on: Option<String>,
) -> Result<Reply, LifeError> {
  let root = engine.root().to_owned();
  let cwd = engine.cwd(verbs::Cwd { on: Some(on.clone().unwrap_or(root)) }).ok();
  let texts = life.kept.held.reverted(writes);
  if texts.is_empty() {
    let why = "No file that these writes wrote was known before them.";
    return Err(LifeError::Refused(why.to_owned()));
  }
  // A path in the folder of the chain names it from there, by the separators of the system, as
  // `notes.md` from `~\furb\notes.md` on Windows.
  let from = |path: String| {
    let inside = cwd.as_deref().and_then(|cwd| Path::new(&path).strip_prefix(cwd).ok());
    inside.map_or_else(|| path.clone(), |one| one.display().to_string())
  };
  let doors =
    texts.into_iter().map(|(path, content)| Door::Write { path: from(path), content }.word());
  let word = doors.collect::<Vec<_>>().join("\n");
  answered_by(engine, Command::Rung { word, on })
}

/// The resolve of a thread of the operator: a close of each act that keeps it open, the last
/// first, with the value that its shape takes from the text `resolved`. An act whose shape takes
/// no text refuses it, before any act is closed.
fn resolved(engine: &mut Engine, life: &Life, thread: &str) -> Result<Reply, LifeError> {
  let closes: Vec<_> = life
    .kept
    .held
    .open_in(thread)
    .into_iter()
    .rev()
    .map(|(act, shape)| match answered(&shape, RESOLVED) {
      Ok(value) => Ok((act, value)),
      Err(_) => Err(LifeError::Refused(format!(
        "{act} takes a value of the shape {shape}, so only its model resolves it."
      ))),
    })
    .collect::<Result<_, _>>()?;
  for (act, value) in closes {
    engine.close(value, verbs::Close { id: Some(act) })?;
  }
  Ok(Reply::Done)
}

/// What a query of the meaning of the acts that the life told comes to, on its chain or on the
/// root.
fn viewed(life: &Life, root: &str, command: Command) -> Result<Reply, LifeError> {
  let chain = |on: Option<String>| on.unwrap_or_else(|| root.to_owned());
  match command {
    Command::Desk { notices } => Ok(Reply::Desk(life.kept.held.desk(&notices))),
    Command::Threads { on, at, read, site } => {
      let site = site.as_deref().unwrap_or("operator");
      let reader = view::Reader { site, read: read.unwrap_or_default() };
      Ok(Reply::Threads(life.kept.held.threads_as(&chain(on), at, reader)))
    }
    Command::Rail { hidden, at } => Ok(Reply::Rail(life.kept.held.rail(&hidden, at))),
    Command::Ladder { on, at, opened, owed, taken, shown } => {
      let shown = shown.unwrap_or(SHOWN);
      let asked = Asked { opened: &opened, owed: &owed, taken: taken.as_deref(), shown };
      Ok(Reply::Ladder(life.kept.held.ladder(&chain(on), at, asked)))
    }
    Command::AsOf { at } => Ok(Reply::Acts(life.kept.held.as_of(at))),
    Command::Folded { id } => match life.kept.held.shared(&id) {
      Some(act) => Ok(Reply::Acts(vec![(**act).clone()])),
      None => Err(LifeError::Refused(format!("No act named {id} stands in this life."))),
    },
    Command::Moments { on } => Ok(Reply::Moments(life.kept.held.moments(on.as_deref()))),
    Command::Tracks => Ok(Reply::Tracks(life.kept.held.tracks())),
    Command::Thread { thread, reach, at: None } => {
      Ok(Reply::Page(life.kept.held.page(&life.kept.streams, &thread, reach)))
    }
    Command::Retell { mut rendered } => {
      let page = life.kept.held.retold(&life.kept.streams, &mut rendered);
      Ok(Reply::Retold(page, rendered))
    }
    Command::Thread { thread, reach, at: Some(at) } => {
      Ok(Reply::Page(life.kept.held.past(at).page(&life.kept.streams, &thread, reach)))
    }
    Command::Sent => Ok(Reply::Sent(life.kept.held.sent())),
    Command::Picture { source } => pictured(life, &source),
    other => Err(LifeError::Refused(format!("{other:?} is no view"))),
  }
}

/// Each follow-up that is due sent as a prompt on its chain, or why its send failed, which holds
/// the queue of its chain and stands in the record.
fn drained(engine: &mut Engine, life: &mut Life) {
  for follow in life.kept.queue.due() {
    let made = sent(engine, &follow).map_err(|no| no.to_string());
    if let Err(why) = &made {
      let words = ["failed", &follow.entry, why].map(Object::string);
      if let Err(no) = engine.say(QUEUE, &follow.chain, words.into()) {
        life.put(Event::Notice(format!(
          "The failure of the follow-up {} is not kept: {no}",
          follow.entry
        )));
      }
    }
    life.kept.queue.sent(&follow.entry, made);
  }
}

/// What a command comes to on the engine.
fn answered_by(engine: &mut Engine, command: Command) -> Result<Reply, LifeError> {
  let root = engine.root().to_owned();
  let on = |chain: Option<String>| Some(chain.unwrap_or_else(|| root.clone()));
  let id = |made: &str| Reply::Act(made.to_owned());
  Ok(match command {
    Command::Prompt { shape, message, to, on: chain } => {
      let with = verbs::Prompt { message: Some(message), to, on: on(chain) };
      id(engine.prompt(Shape::object(&shape), with)?.id())
    }
    Command::Close { id, value } => {
      engine.close(parsed(&value)?, verbs::Close { id: Some(id) })?;
      Reply::Done
    }
    Command::Stand => id(engine.stand(verbs::Stand { on: on(None) })?.id()),
    Command::Seen { about } => {
      engine.say("seen", &about, vec![])?;
      Reply::Done
    }
    Command::Rung { word, on: chain } => {
      let with = verbs::Rung { word: Some(word), on: on(chain), ..verbs::Rung::default() };
      id(engine.rung(with)?.id())
    }
    Command::Answer { id, line } => {
      let shape = engine.get(&id)?.filter(|one| one.kind() == "prompt");
      let shape = shape.and_then(|one| one.word(1).and_then(|w| w.as_str().map(str::to_owned)));
      let shape = shape.ok_or_else(|| LifeError::Refused(format!("No prompt is named {id}.")))?;
      engine.close(answered(&shape, &line)?, verbs::Close { id: Some(id) })?;
      Reply::Done
    }
    control @ (Command::Pause { .. } | Command::Wake { .. } | Command::Cancel { .. }) => {
      controlled(engine, control)?
    }
    Command::Keep | Command::Leave { .. } | Command::End => Reply::Done,
    query => queried(engine, query, &root)?,
  })
}

/// What a pause, a wake or a cancel comes to on the engine.
fn controlled(engine: &mut Engine, control: Command) -> Result<Reply, LifeError> {
  Ok(match control {
    Command::Pause { id, why } => {
      engine.pause(&id, verbs::Pause { why: why.map(Object::string) }).map(|()| Reply::Done)?
    }
    Command::Wake { id } => engine.wake(&id).map(|()| Reply::Done)?,
    Command::Cancel { id, why } => {
      engine.cancel(&id, verbs::Cancel { why: why.map(Object::string) }).map(|()| Reply::Done)?
    }
    other => return Err(LifeError::Refused(format!("{other:?} is no control"))),
  })
}

/// What a query gives, read on the engine.
fn queried(engine: &mut Engine, query: Command, root: &str) -> Result<Reply, LifeError> {
  let on = |chain: Option<String>| chain.unwrap_or_else(|| root.to_owned());
  let named = |chain: Option<String>| vec![("on", Object::string(on(chain)))];
  Ok(match query {
    Command::Turns { on: chain } => {
      let turns = engine.turns(verbs::Turns { on: Some(on(chain)) })?;
      Reply::Values(turns.iter().map(|one| outward(one.as_ref())).collect())
    }
    Command::Transcript { on: chain, of } => {
      let facts = engine.transcript(verbs::Transcript { on: Some(on(chain)), of, at: None })?;
      Reply::Values(facts.iter().map(|one| outward(one.object().as_ref())).collect())
    }
    Command::Program { on: chain } => {
      Reply::Value(outward(engine.verb("program", &[], named(chain))?.as_ref()))
    }
    Command::Standing => Reply::Value(outward(engine.standing()?.as_ref())),
    Command::Filled { id } => {
      Reply::Value(outward(engine.verb("filled", &[Object::string(id)], vec![])?.as_ref()))
    }
    Command::Inspect { name, on: chain } => {
      let (kind, repr, value) = engine.inspect(&name, Some(&on(chain)))?;
      Reply::Inspected { kind, repr, value: outward(value.as_ref()) }
    }
    Command::Get { id } => {
      Reply::Value(engine.get(&id)?.map_or(Value::Null, |made| outward(made.object().as_ref())))
    }
    Command::Peek { id } => match engine.outcome(&id)? {
      Some(got) => Reply::Value(outward(got.as_ref())),
      None => return Err(LifeError::Refused(format!("No act named {id} is done."))),
    },
    Command::Cwd { on: chain } => {
      Reply::Value(Value::String(engine.cwd(verbs::Cwd { on: Some(on(chain)) })?))
    }
    Command::Pending => {
      let pending = engine.pending()?.into_iter().map(|(id, kind)| json!([id, kind]));
      Reply::Values(pending.collect())
    }
    Command::Names { on: chain } => {
      Reply::Values(engine.names(Some(&on(chain)))?.into_iter().map(Value::String).collect())
    }
    acted => return Err(LifeError::Refused(format!("{acted:?} is no query"))),
  })
}

/// The act of the prompt that a follow-up went as on its chain, between the facts that begin and
/// end its send.
fn sent(engine: &mut Engine, follow: &FollowUp) -> Result<String, LifeError> {
  let chain = follow.chain.as_str();
  engine.say(QUEUE, chain, ["begin", &follow.entry].map(Object::string).into())?;
  let on = follow.thread.clone().unwrap_or_else(|| chain.to_owned());
  let with = verbs::Prompt { message: Some(follow.message.clone()), to: None, on: Some(on) };
  let made = engine.prompt(Shape::object(&follow.shape), with)?.id().to_owned();
  engine.say(QUEUE, chain, ["sent", &follow.entry, &made].map(Object::string).into())?;
  Ok(made)
}

impl LifeHandle {
  /// The id of each command of the life that runs now.
  #[must_use]
  pub fn commands(&self) -> BTreeSet<Name> {
    self.commands.borrow().clone()
  }

  /// Once none of these commands of the life runs, or the life ended: the end of a life cuts each
  /// command that it runs, which no later life takes again.
  pub async fn settled(&self, of: &BTreeSet<Name>) {
    let mut commands = self.commands.clone();
    // A life that ended runs no command.
    commands.wait_for(|runs| runs.is_disjoint(of)).await.ok();
  }

  /// Once the thread of the life stood still for `bound`, as a call that never returns holds it:
  /// such a life answers nothing, writes no image and ends no command, so a handover goes on
  /// without it, and the process that ends takes the thread with it. Never for a life whose thread
  /// ended.
  pub async fn still(&self, bound: Duration) {
    loop {
      if self.beat.has_changed().is_err() {
        return future::pending().await;
      }
      let last = *self.beat.borrow();
      if last.elapsed() >= bound {
        return;
      }
      sleep_until(last + bound).await;
    }
  }

  /// The name of the session of the life, as its facts fold it: the one that the operator said last
  /// on the root, which wins, else the one that the skill naming gave, and nothing while it
  /// holds neither.
  pub(crate) fn cards(&self) -> watch::Receiver<Option<Arc<Session>>> {
    self.cards.clone()
  }

  /// The cards that the life told last, and none before it told any.
  pub(crate) fn session(&self) -> Option<Arc<Session>> {
    self.cards.borrow().clone()
  }

  pub fn name(&self) -> Option<String> {
    self.name.lock().ok().and_then(|name| name.clone())
  }

  /// How far the open of the life stands, as one window hears it: each stage of the open that
  /// runs now.
  pub(crate) fn opens(&self) -> Heard {
    Heard::new(self.opens.clone())
  }

  /// Each event that the life tells from now on, with its place in the log, which a reader that
  /// stands too far behind misses.
  pub(crate) fn told(&self) -> broadcast::Receiver<Logged> {
    self.readers.subscribe()
  }

  /// The reply of the life to a command, once the life ran it, in the order that the life heard
  /// each command, but for a view that comes while the life moves to this build: the life answers
  /// it at once, from the life that it leaves, and each other command waits for the move.
  pub async fn send(&self, command: Command) -> Result<Reply, LifeError> {
    let (reply, replied) = oneshot::channel();
    if self.inbox.send(Message::Command(command, reply)).is_err() {
      return Err(LifeError::Ended);
    }
    replied.await.unwrap_or(Err(LifeError::Ended))
  }

  /// The events of the life from a place in its log, each once and in order, until the event that
  /// ends the life. A reader that stands too far behind the life reads again from the log of the
  /// life, which holds no event that a later one replaced: of each act its last event, and no part
  /// that a model wrote for a rung that has its word. Such a reader may find a gap in the places.
  /// A reader from a place past the tip, as a window that reads no event, gives the end alone.
  pub fn events(&self, from: Seq) -> impl Streams<Item = Logged> + Send + 'static {
    stream::unfold(self.reader(self.readers.subscribe(), from, true), Reader::next)
  }

  /// The events that the log of the life holds from a place, as [`LifeHandle::events`] gives
  /// them, with no fact that the log let go: a reader that needs the acts that live and no fact of
  /// the past reads nothing of the record.
  pub fn held(&self, from: Seq) -> impl Streams<Item = Logged> + Send + 'static {
    stream::unfold(self.reader(self.readers.subscribe(), from, false), Reader::next)
  }

  /// The events of the life from its tip at the call on, as [`LifeHandle::events`] gives them,
  /// or none once the thread of the life is gone.
  pub async fn tipped(&self) -> Option<impl Streams<Item = Logged> + Send + 'static> {
    let receiver = self.readers.subscribe();
    let tip = self.since(Seq::MAX).await?.tip;
    Some(stream::unfold(self.reader(receiver, tip, true), Reader::next))
  }

  /// The reply of a command, and the events of the life from the place where the life gave that
  /// reply, as [`LifeHandle::events`] gives them, or none once the thread of the life is gone.
  pub async fn after(
    &self,
    command: Command,
  ) -> Option<(Result<Reply, LifeError>, impl Streams<Item = Logged> + Send + 'static)> {
    let receiver = self.readers.subscribe();
    let (reply, replied) = oneshot::channel();
    self.inbox.send(Message::Read(Read::After(command, reply))).ok()?;
    let (got, tip) = replied.await.ok()?;
    Some((got, stream::unfold(self.reader(receiver, tip, true), Reader::next)))
  }

  /// A reader of the events of the life from a place, which reads again from the record or the
  /// file of its log the facts that the log let go when it `retells`.
  fn reader(&self, receiver: broadcast::Receiver<Logged>, from: Seq, retells: bool) -> Reader {
    Reader {
      life: self.clone(),
      receiver,
      next: from,
      read: VecDeque::new(),
      retold: None,
      ahead: None,
      behind: true,
      gives: Gives::Each,
      retells,
    }
  }

  /// The events of the log of the life from a place, or none once the thread of the life is gone.
  async fn since(&self, from: Seq) -> Option<Since> {
    let (reply, replied) = oneshot::channel();
    self.inbox.send(Message::Read(Read::Since(from, reply))).ok()?;
    replied.await.ok()
  }
}

/// A reader of the events of a life: the place of the next event that it gives, the events that it
/// read from the log and did not give yet, the facts among them that the log let go as the record
/// gives them again, with the next of them, whether it stands behind the life, what it gives
/// still, and whether it reads those facts again.
struct Reader {
  life: LifeHandle,
  receiver: broadcast::Receiver<Logged>,
  next: Seq,
  read: VecDeque<Logged>,
  retold: Option<mpsc::Receiver<Logged>>,
  retells: bool,
  ahead: Option<Logged>,
  behind: bool,
  gives: Gives,
}

/// What a reader of the events of a life gives still.
#[derive(PartialEq, Eq)]
enum Gives {
  /// Each event from its place.
  Each,
  /// The end of the life alone, for a reader that came past the tip.
  End,
  /// Nothing, since it gave the end.
  Nothing,
}

impl Reader {
  /// The next event, and the reader after it, or only the end of the life for a reader that came
  /// past the tip.
  async fn next(mut self) -> Option<(Logged, Self)> {
    loop {
      let (logged, reader) = self.step().await?;
      if reader.gives != Gives::End {
        return Some((logged, reader));
      }
      self = reader;
    }
  }

  /// The next event, and the reader after it: of the events read from the log and the facts that
  /// the record gives again, the one of the first place.
  async fn step(mut self) -> Option<(Logged, Self)> {
    while self.gives != Gives::Nothing {
      if self.ahead.is_none()
        && let Some(retold) = &mut self.retold
      {
        match retold.recv().await {
          Some(one) => self.ahead = Some(one),
          None => self.retold = None,
        }
        continue;
      }
      let first = match (&self.ahead, self.read.front()) {
        (Some(fact), Some(logged)) => fact.0 < logged.0,
        (Some(_), None) => true,
        (None, _) => false,
      };
      if first {
        if let Some(fact) = self.ahead.take()
          && fact.0 >= self.next
        {
          return Some(self.given(fact));
        }
      } else if let Some(logged) = self.read.pop_front() {
        if logged.0 >= self.next {
          return Some(self.given(logged));
        }
      } else if self.behind {
        self.behind = false;
        let Since { logged, retells, tip } = self.life.since(self.next).await?;
        // A reader from past the tip, as a window that reads no event, still hears the end.
        if self.next > tip {
          (self.next, self.behind, self.gives) = (tip, true, Gives::End);
          continue;
        }
        self.read = logged.into();
        self.retold = if self.retells { retold(retells) } else { None };
        self.ahead = None;
      } else {
        match self.receiver.recv().await {
          Ok(logged) if logged.0 == self.next => return Some(self.given(logged)),
          Ok(logged) if logged.0 < self.next => {}
          Ok(_) | Err(RecvError::Lagged(_)) => self.behind = true,
          Err(RecvError::Closed) => return None,
        }
      }
    }
    None
  }

  /// One event given, and the reader after it.
  fn given(mut self, logged: Logged) -> (Logged, Self) {
    self.next = logged.0 + 1;
    if matches!(*logged.1, Event::Ended(_)) {
      self.gives = Gives::Nothing;
    }
    (logged, self)
  }
}
