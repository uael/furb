//! The threads of a chain: each prompt to a model that is no message of another thread, with its
//! messages and what it asks the operator, nested under the thread whose ladder made it, or under
//! the thread that it is on when its message carries an anchor, as a sub thread.

use std::{
  collections::{HashMap, HashSet},
  hash::BuildHasher,
  sync::Arc,
};

use serde_json::Value;

use furb_wire::{
  act::{Act, Kind, Name, WATCH, operator},
  anchor::Anchor,
  state::{State, working},
  threads::{
    Aside, Attention, ChainAside, ChainThread, Concern, NoteRun, Origin, PICTURE, ThreadNode,
  },
};

use super::{fold::followed, named::NAME};
use crate::world::images;
use std::{iter, mem};

/// The acts of a life by their names.
pub type Rows<'a> = HashMap<&'a str, &'a Act>;

/// What finds an act of a life by its name: the acts of a life by their names, or the acts that
/// a host holds, which a page of one thread reads with no map of the whole life.
pub trait Lookup<'a> {
  fn act(&self, id: &str) -> Option<&'a Act>;
}

impl<'a> Lookup<'a> for Rows<'a> {
  fn act(&self, id: &str) -> Option<&'a Act> {
    self.get(id).copied()
  }
}

/// What finds an act of a life by its name and says whether an agent works on a chain at a place
/// of the life, which decides what a note to that chain is.
pub(super) trait Works<'a>: Lookup<'a> {
  fn works(&self, chain: &str, at: u64) -> bool;
}

/// Whether one of the acts of a chain is an agent that works at a place: a prompt to its model
/// that began before it and was not done then.
pub(super) fn works<'a>(on: impl IntoIterator<Item = &'a Act>, at: u64) -> bool {
  on.into_iter().any(|one| {
    one.kind == Kind::Prompt
      && !one.to_operator()
      && one.began < at
      && one.ended.is_none_or(|end| end > at)
  })
}

/// How deep a walk up the threads or the makers goes at most.
const DEEP: usize = 64;

/// The anchor of a sub thread: a prompt on a thread whose message carries an anchor, which starts a
/// thread of its own under the thread that it is on.
pub(super) fn anchor_of(act: &Act) -> Option<Anchor> {
  act.thread()?;
  Anchor::of(act.words.get(1)?.as_str()?).map(|(anchor, _)| anchor)
}

/// The text of the message of a prompt that a person reads: what a message about a line says of
/// it, and else the whole message.
pub(super) fn said_of(act: &Act) -> &str {
  let message = act.words.get(1).and_then(Value::as_str).unwrap_or_default();
  Anchor::of(message).map_or(message, |(_, said)| said)
}

/// The thread that a prompt stands under: the thread that a sub thread is on, and else the thread
/// of its makers.
pub(super) fn parent_of<'a>(act: &'a Act, rows: &impl Lookup<'a>) -> Option<&'a str> {
  match act.thread().and_then(|up| rows.act(up)) {
    Some(up) if anchor_of(act).is_some() => Some(root_of(up, rows)),
    _ => thread_of(act, rows),
  }
}

/// The first prompt of the thread that a prompt stands in: the prompt itself, or the prompt that
/// its thread starts at, which a sub thread is itself.
pub fn root_of<'a>(prompt: &'a Act, rows: &impl Lookup<'a>) -> &'a str {
  let mut at = prompt;
  for _ in 0..DEEP {
    if anchor_of(at).is_some() {
      break;
    }
    match at.thread().and_then(|up| rows.act(up)) {
      Some(up) => at = up,
      None => break,
    }
  }
  &at.id
}

/// The thread that an act stands in: the first prompt of the thread of the nearest prompt above it,
/// walking up the maker of each act whatever its kind, a rung, a conduct, a chain or any other, so
/// that a worker that a round made stands in the thread whose word started the round. An act whose
/// makers end before a prompt, as one that the operator made, stands in none.
pub fn thread_of<'a>(act: &Act, rows: &impl Lookup<'a>) -> Option<&'a str> {
  let mut maker = rows.act(act.by.as_ref())?;
  for _ in 0..DEEP {
    if maker.kind == Kind::Prompt {
      return Some(root_of(maker, rows));
    }
    maker = rows.act(maker.by.as_ref())?;
  }
  None
}

/// What a prompt is to the threads.
enum Verdict<'a> {
  /// A thread of its own.
  Own,
  /// A message of a thread.
  Message(&'a str),
  /// No conversation.
  Aside(Aside),
}

/// Whether a prompt is a note to its chain, as the threads of the chain read it: a notice, a word
/// of the operator or a wake, which no list of threads holds.
pub(super) fn noted<'a>(act: &'a Act, rows: &impl Works<'a>) -> bool {
  matches!(verdict(act, rows), Verdict::Aside(Aside::Notice | Aside::Rung | Aside::Wake))
}

/// The thread that a prompt of a chain is a message of, as the threads of the chain read it.
pub(super) fn message_of<'a>(act: &'a Act, rows: &impl Works<'a>) -> Option<&'a str> {
  match verdict(act, rows) {
    Verdict::Message(thread) if !act.to_operator() => Some(thread),
    _ => None,
  }
}

/// What a prompt to a model is: a message of a thread when it stands on one, the end notice of
/// an act that a chain made, which belongs to the thread of that act, a notice, a word of the
/// operator, a wake or a question of another chain, and else a thread of its own, as each prompt
/// that the operator made himself. A note that a word puts on another chain where no agent works
/// starts work there, as a question does, while a note to a chain whose agent works steers that
/// agent. What the watch of the daemon tells of a stall, and what the act that names the session
/// asks, are notices: no one of the operator made them.
fn verdict<'a>(act: &'a Act, rows: &impl Works<'a>) -> Verdict<'a> {
  if act.thread().is_some() {
    let root = root_of(act, rows);
    return if root == &*act.id { Verdict::Own } else { Verdict::Message(root) };
  }
  let maker = rows.act(act.by.as_ref());
  let starts = maker.is_some_and(|one| {
    one.kind == Kind::Rung && one.chain != act.chain && !rows.works(&act.chain, act.began)
  });
  let none = !starts && act.words.first().is_some_and(|shape| shape == "None");
  match maker {
    Some(maker) if none && maker.kind == Kind::Chain => end_notice(act, rows),
    _ if *act.by == *WATCH => Verdict::Aside(Aside::Notice),
    Some(maker) if maker.kind.as_str() == NAME => Verdict::Aside(Aside::Notice),
    _ if operator(&act.by) => Verdict::Own,
    Some(maker) if none && maker.kind == Kind::Rung && operator(&maker.by) => {
      Verdict::Aside(Aside::Rung)
    }
    Some(maker) if none && matches!(maker.kind, Kind::Rung | Kind::Prompt) => {
      Verdict::Aside(Aside::Notice)
    }
    _ if none => Verdict::Aside(Aside::Wake),
    Some(maker) if maker.chain != act.chain && !within(&act.chain, &maker.chain, rows) => {
      Verdict::Aside(Aside::Question(Arc::clone(&maker.chain)))
    }
    Some(maker)
      if maker.kind == Kind::Rung && maker.chain != act.chain && thread_of(act, rows).is_none() =>
    {
      Verdict::Aside(Aside::Agent)
    }
    _ => Verdict::Own,
  }
}

/// What the end notice of an act that a chain made is: a message of the thread of that act, or
/// an aside when the act stands in no thread.
fn end_notice<'a>(act: &'a Act, rows: &impl Lookup<'a>) -> Verdict<'a> {
  let message = act.words.get(1).and_then(|one| one.as_str()).unwrap_or_default();
  let about = message.split_once(' ').map(|(about, _)| about).filter(|about| {
    about.len() > 1
      && about.ends_with(|one: char| one.is_ascii_digit())
      && about.chars().all(|one| one.is_ascii_alphanumeric() || one == '_')
  });
  let Some(subject) = about.and_then(|about| rows.act(about)) else {
    return Verdict::Aside(Aside::Notice);
  };
  if subject.kind == Kind::Prompt {
    return Verdict::Message(thread_of(subject, rows).unwrap_or(&subject.id));
  }
  match thread_of(subject, rows) {
    Some(thread) => Verdict::Message(thread),
    None if subject.kind == Kind::Rung => Verdict::Aside(Aside::Rung),
    None => Verdict::Aside(Aside::Notice),
  }
}

/// Whether a chain stands under another, or is it, walking up the makers of the chains.
fn within<'a>(chain: &'a str, of: &str, rows: &impl Lookup<'a>) -> bool {
  let mut at = chain;
  for _ in 0..DEEP {
    if at == of {
      return true;
    }
    match rows.act(at).and_then(|one| rows.act(one.by.as_ref())) {
      Some(maker) if *maker.chain != *at => at = &maker.chain,
      _ => return false,
    }
  }
  false
}

/// The threads of one chain, from its acts in the order they began: each prompt to a model on the
/// chain that is no message of another thread and no aside, and each question to the operator that
/// stands in no thread of the list, so he sees it. It asks while a question waits in it.
pub fn chain_threads(on: &[&Act], rows: &Rows<'_>) -> Vec<ChainThread> {
  sorted(on, rows).0
}

/// The asides of one chain, from its acts in the order they began: each prompt to a model on the
/// chain that is no conversation, with the prompts on it, and each message of a thread that is no
/// thread of the chain, as a notice.
pub fn chain_asides(on: &[&Act], rows: &Rows<'_>) -> Vec<ChainAside> {
  sorted(on, rows).1
}

/// The runs of notes of one chain, from its acts in the order they began. Only a step of the top of
/// the chain draws a card: an act that a rung of the chain made stands in the program of that rung,
/// a message stands in its thread or its note, and a reply, a grant, a chain and a rung that the
/// chain wrote to retell its source draw none. Each other act ends the run that it follows, as a
/// thread, a question, a command and a word of the operator do. `read` is the place up to which
/// the operator read the chain, which only a window knows.
pub fn chain_notes(on: &[&Act], rows: &Rows<'_>, read: u64) -> Vec<NoteRun> {
  let (threads, asides) = sorted(on, rows);
  let notes: HashSet<&str> = asides
    .iter()
    .filter(|one| !matches!(one.aside, Aside::Question(_) | Aside::Agent))
    .map(|one| one.prompt.as_ref())
    .collect();
  let inside: HashSet<&str> = threads
    .iter()
    .flat_map(|one| one.messages.iter().chain(&one.asked))
    .chain(asides.iter().flat_map(|one| &one.messages))
    .map(AsRef::as_ref)
    .collect();
  let mut runs: Vec<NoteRun> = Vec::new();
  let mut open = false;
  for act in on {
    let maker = rows.get(act.by.as_ref());
    let below = maker.is_some_and(|one| one.chain == act.chain && one.kind != Kind::Chain);
    let retold = act.kind == Kind::Rung && maker.is_some_and(|one| one.kind == Kind::Chain);
    let silent = act.kind == Kind::Chain
      || !followed(act.kind.as_str())
      || matches!(&act.kind, Kind::Other(kind) if kind == "grant");
    if below || retold || silent || inside.contains(act.id.as_ref()) {
      continue;
    }
    if !notes.contains(act.id.as_ref()) {
      open = false;
      continue;
    }
    if !open {
      runs.push(NoteRun::default());
      open = true;
    }
    let Some(run) = runs.last_mut() else { continue };
    run.prompts.push(Arc::clone(&act.id));
    run.count += 1;
    run.unread += usize::from(act.ended.unwrap_or(act.began) > read);
  }
  runs
}

/// The threads and the asides of one chain.
fn sorted<'a>(on: &[&'a Act], rows: &Rows<'a>) -> (Vec<ChainThread>, Vec<ChainAside>) {
  let chain = OnChain { rows, on };
  let mut out: Vec<ChainThread> = Vec::new();
  let mut asides: Vec<(u64, ChainAside)> = Vec::new();
  let mut later: Vec<(&str, &Act)> = Vec::new();
  // A view that a word draws is no part of a conversation.
  let prompts = on.iter().copied().filter(|act| act.kind == Kind::Prompt && act.view().is_none());
  for act in prompts {
    // A question about a line of a file is a sub thread, as a message about one is.
    if act.asks_operator() && anchor_of(act).is_none() {
      // A question that stands in no thread, as one that the operator asked himself, is its own.
      match thread_of(act, rows) {
        Some(thread) => later.push((thread, act)),
        None => out.extend(questions(act).then(|| opened(act, rows))),
      }
      continue;
    }
    match verdict(act, &chain) {
      Verdict::Message(thread) => later.push((thread, act)),
      Verdict::Aside(aside) => asides.push((act.began, aside_of(act, aside))),
      Verdict::Own => out.push(opened(act, rows)),
    }
  }
  for (thread, act) in later {
    let Some(at) = out.iter_mut().find(|one| *one.prompt == *thread) else {
      // A question in an aside, as in the work of an agent that no thread made, is a thread of its
      // own, so the operator sees it.
      match asides.iter_mut().find(|one| *one.1.prompt == *thread) {
        _ if act.asks_operator() => out.extend(questions(act).then(|| opened(act, rows))),
        Some(aside) => aside.1.messages.push(Arc::clone(&act.id)),
        None => asides.push((act.began, aside_of(act, Aside::Notice))),
      }
      continue;
    };
    if act.asks_operator() {
      at.asked.push(Arc::clone(&act.id));
      at.asks.extend(act.owed().then(|| Arc::clone(&act.id)));
    } else {
      at.messages.push(Arc::clone(&act.id));
    }
  }
  asides.sort_by_key(|one| one.0);
  let asides = asides.into_iter().map(|one| one.1).collect();
  named(&mut out, rows);
  for thread in &mut out {
    let acts = iter::once(&thread.prompt).chain(&thread.messages);
    let acts: Vec<&Act> = acts.filter_map(|id| rows.get(id.as_ref())).copied().collect();
    let open = acts.iter().rfind(|act| !act.done());
    thread.over = open.is_none();
    // With none open, the last message that he did not take back says how the thread ended: one
    // that the model closed after a stop of the thread resolves it. Else its prompt says it.
    let last = || acts.iter().rfind(|act| *act.id == *thread.prompt || !act.taken_back());
    thread.state = match open.or_else(last).copied() {
      _ if !thread.asks.is_empty() => State::Asks,
      Some(act) => match State::of(act) {
        // A model that writes a word for the thread thinks, and a thread whose work is only a timed
        // wait waits, as the chain and the session say.
        State::Runs if act.kind == Kind::Prompt => match working(&work_of(&act.id, on), &[]) {
          state @ (State::Thinks | State::Waits) => state,
          _ => State::Runs,
        },
        state => state,
      },
      None => State::Idle,
    };
  }
  (out, asides)
}

/// The acts that work for a prompt: the rungs that advance on it, and the acts that those rungs
/// made, as the commands and the waits of their words.
fn work_of<'a>(prompt: &str, on: &[&'a Act]) -> Vec<&'a Act> {
  let rungs: HashSet<&str> = on
    .iter()
    .filter(|act| act.kind == Kind::Rung && *act.by == *prompt)
    .map(|act| act.id.as_ref())
    .collect();
  on.iter()
    .copied()
    .filter(|act| rungs.contains(act.id.as_ref()) || rungs.contains(act.by.as_ref()))
    .collect()
}

/// The first thread that no operator made on a chain under the root takes the label of that chain.
/// Any other thread keeps the first line of its own message, also each thread of the root: the
/// name of the session stands on the row of the session alone, and a thread never takes it.
fn named(out: &mut [ChainThread], rows: &Rows<'_>) {
  let Some(chain) = out.first().and_then(|one| rows.get(one.prompt.as_ref())).map(|act| &act.chain)
  else {
    return;
  };
  let Some(chain) = rows.get(chain.as_ref()).filter(|act| act.kind == Kind::Chain) else { return };
  if chain.on.is_empty() {
    return;
  }
  let Some(name) =
    chain.words.first().and_then(Value::as_str).map(str::trim).filter(|one| !one.is_empty())
  else {
    return;
  };
  if let Some(first) = out.iter_mut().find(|one| one.origin != Origin::Operator) {
    name.clone_into(&mut first.title);
  }
}

/// The threads of a chain as a tree, with the threads of each chain under it that nest under one
/// of them: the workers that a round made under a thread, at any depth, so a window draws them
/// under the thread whose word started the round. A thread of a chain under it that nests in none
/// stays the answer of its own chain, but one whose question waits for the operator, which stands
/// at the top, so he sees each question of the life.
pub fn chain_tree<'a>(chain: &str, acts: &[&'a Act], rows: &Rows<'a>) -> Vec<ThreadNode> {
  let mut by_chain: HashMap<&str, Vec<&Act>> = HashMap::new();
  for act in acts.iter().copied().filter(|act| act.id != act.chain) {
    by_chain.entry(act.chain.as_ref()).or_default().push(act);
  }
  let mut list = by_chain.get(chain).map(|on| chain_threads(on, rows)).unwrap_or_default();
  let mut under: Vec<&Act> = acts
    .iter()
    .copied()
    .filter(|act| act.kind == Kind::Chain && *act.id != *chain && within(&act.id, chain, rows))
    .collect();
  under.sort_by_key(|act| act.began);
  for inner in under {
    let Some(on) = by_chain.get(inner.id.as_ref()) else { continue };
    for thread in chain_threads(on, rows) {
      let parent = rows.get(thread.prompt.as_ref()).and_then(|act| parent_of(act, rows));
      let nests = parent.is_some_and(|parent| list.iter().any(|one| *one.prompt == *parent));
      if nests || !thread.asks.is_empty() {
        list.push(thread);
      }
    }
  }
  nest_threads(list, rows)
}

/// Whether a prompt to the operator is a question, which waits for his answer, and no note.
fn questions(act: &Act) -> bool {
  act.words.first().is_some_and(|shape| shape != "None")
}

/// An aside of its own, from its prompt, before the prompts on it join it.
fn aside_of(act: &Act, aside: Aside) -> ChainAside {
  ChainAside { prompt: Arc::clone(&act.id), aside, messages: Vec::new() }
}

/// A thread of its own, from its prompt, before its messages and its questions join it. A sub
/// thread that asks the operator is its own first question.
fn opened(act: &Act, rows: &Rows<'_>) -> ChainThread {
  let maker = rows.get(act.by.as_ref());
  let mine = operator(&act.by);
  let origin = match maker {
    _ if mine => Origin::Operator,
    Some(maker) if maker.kind == Kind::Rung => Origin::Rung,
    _ => Origin::Ear,
  };
  let title = said_of(act).lines().find(|line| !line.trim().is_empty()).unwrap_or_default();
  // An image that the title names stands as its name after its sign.
  let title = images::references(title).into_iter().fold(title.to_owned(), |title, one| {
    title.replacen(&one.text, &format!("{PICTURE}{}", one.name), 1)
  });
  let asked: Vec<Name> = act.asks_operator().then(|| Arc::clone(&act.id)).into_iter().collect();
  ChainThread {
    prompt: Arc::clone(&act.id),
    title,
    messages: Vec::new(),
    asks: asked.iter().filter(|_| act.owed()).cloned().collect(),
    asked,
    state: State::Done,
    over: true,
    origin,
    yours: mine || (origin == Origin::Rung && maker.is_some_and(|one| operator(&one.by))),
  }
}

/// The threads of a list as a tree: each under the thread whose ladder made its prompt, or that a
/// sub thread is on, and a thread whose maker is no thread of the list at the top, each list in
/// the order that it was given.
pub fn nest_threads(list: Vec<ChainThread>, rows: &Rows<'_>) -> Vec<ThreadNode> {
  let at: HashMap<&str, usize> =
    list.iter().enumerate().map(|(n, one)| (one.prompt.as_ref(), n)).collect();
  let parents: Vec<Option<usize>> = list
    .iter()
    .enumerate()
    .map(|(n, one)| {
      let act = rows.get(one.prompt.as_ref())?;
      at.get(parent_of(act, rows)?).copied().filter(|parent| *parent != n)
    })
    .collect();
  let mut threads: Vec<Option<ChainThread>> = list.into_iter().map(Some).collect();
  let tops = (0..threads.len()).filter(|n| parents.get(*n) == Some(&None));
  tops.filter_map(|top| node(top, &parents, &mut threads)).collect()
}

/// The node of a thread of the list, with its agents.
fn node(
  n: usize,
  parents: &[Option<usize>],
  threads: &mut [Option<ChainThread>],
) -> Option<ThreadNode> {
  let thread = threads.get_mut(n)?.take()?;
  let agents: Vec<ThreadNode> = (0..parents.len())
    .filter(|one| parents.get(*one) == Some(&Some(n)))
    .filter_map(|one| node(one, parents, threads))
    .collect();
  let asks = agents.iter().any(|one| one.state == State::Asks);
  let state = if asks { State::Asks } else { thread.state };
  Some(ThreadNode { thread, agents, state })
}

/// The threads of a tree in the order that the list of the threads shows them: the closed ones
/// first and the open ones last, so that the open ones stand nearest the input, and in each group
/// by the time of their last message, the oldest first. The agents of each thread take the same
/// order.
pub fn order_threads(mut nodes: Vec<ThreadNode>, rows: &Rows<'_>) -> Vec<ThreadNode> {
  for node in &mut nodes {
    node.agents = order_threads(mem::take(&mut node.agents), rows);
  }
  nodes.sort_by_key(|node| (open(node), last_message(&node.thread, rows)));
  nodes
}

/// Whether a thread stands open in the list of the threads: it is not over, or a question
/// waits in it or in an agent under it.
pub fn open(node: &ThreadNode) -> bool {
  !node.thread.over || node.state == State::Asks
}

/// When the last message of a thread began: its prompt, or the last prompt on it.
fn last_message(thread: &ChainThread, rows: &Rows<'_>) -> u64 {
  let acts = iter::once(&thread.prompt).chain(&thread.messages);
  acts.filter_map(|id| rows.get(id.as_ref())).map(|act| act.began).max().unwrap_or_default()
}

/// How a thread concerns the operator, or none, from the state of its node. The failure of an agent
/// does not concern him: it rolls into the thread that made it, and only a question escalates.
pub fn concerns<S: BuildHasher>(
  node: &ThreadNode,
  rows: &Rows<'_>,
  seen: &HashMap<String, u64, S>,
) -> Option<Concern> {
  match node.state {
    State::Asks => Some(Concern::Asks),
    State::Failed if node.thread.yours => Some(Concern::Failed),
    State::Paused if node.thread.yours => Some(Concern::Paused),
    State::Done | State::Idle if unseen(&node.thread, rows, seen) => Some(Concern::Unread),
    _ => None,
  }
}

/// Whether a thread that he started is over with work past the place up to which he saw it: the
/// last place of its prompt, its messages and its questions, against the later of what he saw of
/// the thread and of its chain.
pub(super) fn unseen<S: BuildHasher>(
  thread: &ChainThread,
  rows: &Rows<'_>,
  seen: &HashMap<String, u64, S>,
) -> bool {
  if !(thread.yours && thread.over) {
    return false;
  }
  let ids = iter::once(&thread.prompt).chain(&thread.messages).chain(&thread.asked);
  let work = ids
    .filter_map(|id| rows.get(id.as_ref()))
    .map(|act| act.ended.unwrap_or(act.began).max(act.began))
    .max()
    .unwrap_or_default();
  let chain = rows.get(thread.prompt.as_ref()).map(|act| act.chain.as_ref()).unwrap_or_default();
  let read = |id: &str| seen.get(id).copied().unwrap_or_default();
  work > read(&thread.prompt).max(read(chain))
}

/// What a tree of threads says to the operator, counted by thread: a question counts once, in the
/// thread where it waits, and the failure or the pause of a thread that he started counts in that
/// thread.
pub fn attention<S: BuildHasher>(
  tops: &[ThreadNode],
  rows: &Rows<'_>,
  seen: &HashMap<String, u64, S>,
) -> Attention {
  let mut count = Attention::default();
  let mut stack: Vec<&ThreadNode> = tops.iter().collect();
  while let Some(node) = stack.pop() {
    match concerns(node, rows, seen) {
      Some(Concern::Asks) if node.agents.iter().any(|one| one.state == State::Asks) => {}
      Some(Concern::Asks) => count.asks += 1,
      Some(Concern::Failed) => count.failed += 1,
      Some(Concern::Paused) => count.paused += 1,
      Some(Concern::Unread) => count.unread += 1,
      None => {}
    }
    stack.extend(&node.agents);
  }
  count
}

/// The acts of one chain beside the acts of the life, which say whether an agent works on that
/// chain with no walk of the whole life.
struct OnChain<'r, 'a> {
  rows: &'r Rows<'a>,
  on: &'r [&'a Act],
}

impl<'a> Lookup<'a> for OnChain<'_, 'a> {
  fn act(&self, id: &str) -> Option<&'a Act> {
    self.rows.act(id)
  }
}

impl<'a> Works<'a> for OnChain<'_, 'a> {
  fn works(&self, chain: &str, at: u64) -> bool {
    works(self.on.iter().copied().filter(|one| *one.chain == *chain), at)
  }
}
