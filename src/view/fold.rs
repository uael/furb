//! The fold of the facts of a life into its acts, each with its meaning, as the facts come.

use std::{
  collections::{BTreeMap, HashMap, HashSet},
  mem,
  sync::Arc,
};

use crate::{fact::named, skill};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};

use furb_wire::{
  OPERATOR,
  act::{
    Act, Answer, Kind, Maker, Name, Pause, Phase, RunState, Spend, fault, interruption, operator,
  },
  state::{State, chain_state},
};

use crate::world::{CONSOLE, catalog::leveled};

use super::texts::Shares;

/// The questions that the engine asks on the way to what an act does, which no person follows: each
/// is answered for the act that asked it, which shows what it came to. A record of an earlier build
/// holds the questions of the kind gate.
const STEPS: [&str; 11] =
  ["setup", "stand", "clock", "chance", "gate", "cd", "merged", "run", "writing", "wants", "reply"];

/// The maker that an actor names, as a chain or a reply names it: the operator, a member when
/// the operator after `operator/` is one of these members, else the operator in one of his
/// sessions; a model else, read as [`leveled`] reads it, unless the models hold the whole
/// name. No actor is the engine.
pub(crate) fn maker_of(actor: &str, models: &[String], members: &[String]) -> Maker {
  let model = |model: &str, effort: Option<&str>| Maker::Model {
    model: model.to_owned(),
    effort: effort.map(str::to_owned),
  };
  match actor {
    "" => Maker::Engine,
    _ if operator(actor) => {
      match actor.strip_prefix(OPERATOR).and_then(|rest| rest.strip_prefix('/')) {
        Some(login) if members.iter().any(|one| one == login) => {
          Maker::Member { operator: login.to_owned() }
        }
        _ => Maker::Operator,
      }
    }
    _ if models.iter().any(|one| one == actor) => model(actor, None),
    _ => {
      let (name, effort) = leveled(actor);
      model(name, effort)
    }
  }
}

/// Whether a person follows an act of a kind, so that a pause can hold it.
pub fn followed(kind: &str) -> bool {
  !STEPS.contains(&kind)
}

/// Whether a fact takes a place in the time of a life. A fact `keep` says that the record kept an
/// entry, which a whole replay of the record never says again, so it takes none, and a moment is
/// the same place by each way to open a record.
pub fn timed(fact: &Value) -> bool {
  fact.get(0).and_then(Value::as_str) != Some("keep")
}

/// What the fold holds of a chain, each act by the place it began: its live acts of work, its last
/// act of work, its last prompt, and the live prompts that its words made on other chains. These
/// are all the acts that the state of the chain reads.
#[derive(Default, Serialize, Deserialize)]
struct Chain {
  open: BTreeMap<u64, Name>,
  last: Option<Name>,
  prompt: Option<Name>,
  remote: BTreeMap<u64, Name>,
}

/// A reply that is not done: the chain that it stands on, the actor that answers it, and the rung
/// that waits for the word that it writes.
#[derive(Serialize, Deserialize)]
struct Reply {
  chain: Name,
  actor: String,
  maker: Name,
  /// The account that served it, once a fact says so.
  account: Option<String>,
  /// Whether a subscription paid it, once a fact says so.
  #[serde(default)]
  subscription: bool,
}

/// The acts of a life, folded from its facts in the order of its log. It reads from each fact what
/// the fact says alone, and takes from the engine what the engine alone can say: which acts a pause
/// or a wake covers.
#[derive(Default, Serialize, Deserialize)]
pub struct Fold {
  #[serde(with = "super::texts::named")]
  acts: HashMap<Name, Act>,
  /// The long values of the acts, which an act shares from the first event that tells it. An image
  /// holds none, so the first fact that the fold hears makes them from its acts.
  #[serde(skip)]
  shares: Option<Shares>,
  /// How many facts the fold heard that take a place in time, which is the place of the fact that
  /// it hears.
  clock: u64,
  chains: HashMap<Name, Chain>,
  replies: HashMap<Name, Reply>,
  /// The rung of each run, and what the run of the word of each rung gave once it is done.
  runs: HashMap<String, String>,
  ran: HashMap<String, Value>,
  children: HashMap<Name, Vec<Name>>,
  /// The acts that a person follows and that are not done, by the place they began.
  live: BTreeMap<u64, Name>,
  /// The acts that the fact that the fold hears changed, in order.
  moved: Vec<Name>,
  /// Each pause and each wake that the fold heard, in order, which [`Fold::recorded`] reads to find
  /// what a pause or a wake covers and the pause that holds a new act.
  pauses: Vec<Value>,
  /// The models of the roster and the members of the operator, each by his login, as the last stand
  /// gave them, which the role of an actor reads.
  models: Vec<String>,
  members: Vec<String>,
}

impl Fold {
  /// How many facts the fold heard that take a place in time, the place of the last one.
  pub fn clock(&self) -> u64 {
    self.clock
  }

  /// The chain that an act stands in.
  pub fn chain_of(&self, id: &str) -> Option<&str> {
    self.acts.get(id).map(|act| act.chain.as_ref())
  }

  /// The live acts whose pause a pause, or a wake, would change: each that no pause holds, or each
  /// that one holds.
  pub fn open(&self, pausing: bool) -> Vec<Name> {
    let acts = self.live.values().filter_map(|id| self.acts.get(id));
    acts.filter(|act| act.pause.is_some() != pausing).map(|act| Arc::clone(&act.id)).collect()
  }

  /// The acts that a fact of a record changes, each as it stands after the fact, for a reader with
  /// no engine: the fold finds itself, as the engine does, each live act that a pause or a wake
  /// covers, and the last pause or wake that covers a new act, so a record folds as its life did.
  pub fn recorded(&mut self, fact: &Value) -> Vec<Act> {
    let text = |at: usize| fact.get(at).and_then(Value::as_str).unwrap_or_default();
    let (kind, about, by) = (text(0), text(1), text(2));
    if named(about, kind) {
      let on = text(3);
      let chain = if kind == "chain" { about } else { self.chain_of(on).unwrap_or(on) };
      let covers = |of: &str| {
        of == about
          || (kind == "prompt" && self.reaches(of, on))
          || self.lineage_reaches(of, by)
          || chain == of
      };
      let last =
        self.pauses.iter().rev().find(|one| one.get(1).and_then(Value::as_str).is_some_and(covers));
      let born = last.and_then(Pause::of);
      return self.hear(fact, &[], born);
    }
    if matches!(kind, "pause" | "wake") {
      let open = self.open(kind == "pause");
      let covered: Vec<Name> = open.into_iter().filter(|id| self.covers(about, id)).collect();
      return self.hear(fact, &covered, None);
    }
    self.hear(fact, &[], None)
  }

  /// Whether a pause or a wake of `of` covers an act, as the engine finds: the act or a maker of it
  /// is `of`, or stands on `of` through the prompts that it was made on, or its chain is `of`.
  fn covers(&self, of: &str, id: &str) -> bool {
    self.lineage_reaches(of, id) || self.chain_of(id) == Some(of)
  }

  /// Whether an act or a maker of it reaches `of` through the prompts that it stands on.
  fn lineage_reaches(&self, of: &str, id: &str) -> bool {
    let mut name = Some(id);
    for _ in 0..=self.acts.len() {
      let Some(one) = name else { return false };
      if self.reaches(of, one) {
        return true;
      }
      name = self.acts.get(one).map(|act| act.by.as_ref());
    }
    false
  }

  /// Whether a name is `of`, or a prompt that stands on `of` through the prompts it was made on.
  fn reaches(&self, of: &str, name: &str) -> bool {
    let mut name = name;
    for _ in 0..=self.acts.len() {
      if name == of {
        return true;
      }
      match self.acts.get(name) {
        Some(act) if act.kind == Kind::Prompt => name = &act.on,
        _ => return false,
      }
    }
    false
  }

  /// The acts that a fact changes, each as it stands after the fact. `covered` names each live act
  /// that a pause or a wake covers, and `born` the pause that holds a new act, as the engine found.
  pub fn hear(&mut self, fact: &Value, covered: &[Name], born: Option<Pause>) -> Vec<Act> {
    self.clock += u64::from(timed(fact));
    let text = |at: usize| fact.get(at).and_then(Value::as_str).unwrap_or_default();
    let (kind, about, by) = (text(0), text(1), text(2));
    let rest = fact.as_array().map_or(&[][..], |all| all.get(3..).unwrap_or_default());
    if named(about, kind) {
      self.asked([kind, about, by], rest, born);
    } else {
      self.said([kind, about, by], fact, covered);
    }
    self.settled()
  }

  /// A new act: its kind, its name and its maker, then what it is on and its words.
  fn asked(&mut self, [kind, id, by]: [&str; 3], rest: &[Value], born: Option<Pause>) {
    let word = |at: usize| rest.get(at).and_then(Value::as_str).unwrap_or_default();
    let (id, by, on) = (Name::from(id), self.name(by), self.name(word(0)));
    let followed = followed(kind);
    let kind = Kind::from(kind);
    let chain = if kind == Kind::Chain {
      Arc::clone(&id)
    } else {
      self.acts.get(&on).map_or_else(|| Arc::clone(&on), |act| Arc::clone(&act.chain))
    };
    self.linked(&kind, [&id, &by, &on], rest);
    let maker = self.maker(&kind, &by, rest);
    let run = (kind == Kind::Rung).then_some(RunState::Running);
    let act = Act {
      kind,
      id,
      by,
      maker,
      on,
      chain,
      words: rest.get(1..).unwrap_or_default().to_vec().into(),
      phase: Phase::Asked,
      operator: false,
      pause: born.filter(|_| followed),
      run,
      word: None,
      asking: false,
      taken: Vec::new(),
      began: self.clock,
      ended: None,
      spend: None,
      closer: None,
      state: State::Idle,
    };
    let taken = if act.kind == Kind::Chain { self.carried(rest) } else { Vec::new() };
    let act = Act { taken, ..act };
    self.placed(&act);
    self.moved.push(Arc::clone(&act.id));
    self.acts.insert(Arc::clone(&act.id), act);
  }

  /// What a new run or reply ties to the acts that it names: a run gives its rung its word and
  /// names it, and a reply holds its chain, its actor and the rung that asks it.
  fn linked(&mut self, kind: &Kind, [id, by, on]: [&Name; 3], rest: &[Value]) {
    let text = |at: usize| rest.get(at).and_then(Value::as_str).unwrap_or_default().to_owned();
    match kind {
      Kind::Run => {
        let rung = text(1);
        if let Some(act) = self
          .acts
          .get_mut(rung.as_str())
          .filter(|act| act.kind == Kind::Rung && act.word.is_none())
        {
          act.word = Some(text(2).into());
          self.moved.push(Arc::clone(&act.id));
        }
        self.runs.insert(id.to_string(), rung);
      }
      Kind::Reply => {
        let reply = Reply {
          chain: Arc::clone(on),
          actor: text(1),
          maker: Arc::clone(by),
          account: None,
          subscription: false,
        };
        if let Some(maker) = self.acts.get_mut(by).filter(|act| act.kind == Kind::Rung) {
          maker.asking = true;
          self.moved.push(Arc::clone(by));
        }
        self.replies.insert(Arc::clone(id), reply);
      }
      _ => {}
    }
  }

  /// The name of an act that the fold holds, shared, or a new name for a text that names none.
  fn name(&self, text: &str) -> Name {
    self.acts.get_key_value(text).map_or_else(|| Name::from(text), |(name, _)| Arc::clone(name))
  }

  /// Who made a new act of a kind, by its maker and its words after its kind, its name and its
  /// maker. A rung with no word that waits for an actor is the rung of that actor; else the
  /// operator, a member or a skill made the act, or an act whose role it takes, as the word of a
  /// rung takes the role of its rung, and the engine made any other.
  fn maker(&self, kind: &Kind, by: &str, rest: &[Value]) -> Maker {
    let text = |at: usize| rest.get(at).and_then(Value::as_str).unwrap_or_default();
    match (kind, by, self.acts.get(by)) {
      (Kind::Rung, ..) if text(1).is_empty() && !text(3).is_empty() => {
        maker_of(text(3), &self.models, &self.members)
      }
      (_, by, _) if operator(by) => maker_of(by, &self.models, &self.members),
      (_, skill::EAR, _) => Maker::Skill,
      (_, _, Some(made)) if made.kind != Kind::Chain => made.maker.clone(),
      _ => Maker::Engine,
    }
  }

  /// What a stand gave: the models of its roster, and the operators that the entry of the operator
  /// lists in place of its efforts.
  fn stood(&mut self, standing: &Value) {
    let Some(roster) = standing.get(0).and_then(Value::as_array) else { return };
    let name = |one: &Value| one.get(0).and_then(Value::as_str).unwrap_or_default().to_owned();
    self.models = roster.iter().map(name).filter(|one| !operator(one)).collect();
    let listed = roster.iter().filter(|one| operator(&name(one)));
    let operators = listed.filter_map(|one| one.get(1).and_then(Value::as_array)).flatten();
    self.members = operators.filter_map(Value::as_str).map(str::to_owned).collect();
  }

  /// The messages that a chain with a source takes from it: its fact names the acts of the source
  /// that it carries, which a record holds though it holds no prefix, and the prompts of the
  /// operator among them are its messages.
  fn carried(&self, rest: &[Value]) -> Vec<String> {
    let named = rest.get(3).and_then(Value::as_array).map_or(&[][..], Vec::as_slice);
    named
      .iter()
      .filter_map(Value::as_str)
      .filter(|id| {
        self.acts.get(*id).is_some_and(|one| one.kind == Kind::Prompt && operator(&one.by))
      })
      .map(str::to_owned)
      .collect()
  }

  /// A new act in the places that the fold reads it from: the live acts, the children of its maker,
  /// and the acts of its chain and of the chain of its maker that its state reads.
  fn placed(&mut self, act: &Act) {
    if !followed(act.kind.as_str()) {
      return;
    }
    let id = || Arc::clone(&act.id);
    self.live.insert(act.began, id());
    self.children.entry(Arc::clone(&act.by)).or_default().push(id());
    if !act.kind.work() {
      return;
    }
    let held = self.chains.entry(Arc::clone(&act.chain)).or_default();
    held.open.insert(act.began, id());
    held.last = Some(id());
    if act.kind == Kind::Prompt {
      held.prompt = Some(id());
      if let Some(maker) = self.remote_of(act) {
        self.chains.entry(maker).or_default().remote.insert(act.began, id());
      }
    }
  }

  /// The chain of the rung that made a prompt on another chain.
  fn remote_of(&self, prompt: &Act) -> Option<Name> {
    let maker = self.acts.get(&prompt.by).filter(|maker| maker.kind == Kind::Rung)?;
    (prompt.kind == Kind::Prompt && maker.chain != prompt.chain).then(|| Arc::clone(&maker.chain))
  }

  /// A fact about an act: its kind, what it is about and who said it, then the fact whole.
  fn said(&mut self, [kind, about, by]: [&str; 3], fact: &Value, covered: &[Name]) {
    match kind {
      "pause" | "wake" => {
        self.pauses.push(fact.clone());
        let pause = Pause::of(fact);
        for id in covered {
          if let Some(act) = self.acts.get_mut(id) {
            act.pause.clone_from(&pause);
            self.moved.push(Arc::clone(id));
          }
        }
      }
      // A done act stays done, as the engine keeps the first done of an act: a start that the
      // World tells after it changes nothing.
      "started" => {
        if let Some(act) = self.acts.get_mut(about).filter(|act| !act.done()) {
          act.phase = Phase::Started;
          act.operator |= by == CONSOLE;
          self.moved.push(Arc::clone(&act.id));
        }
      }
      "account" | "subscription" => self.served(kind, about, fact),
      "done" => self.done(about, fact.get(3).cloned().unwrap_or_default()),
      // The done that a close or a cancel makes tells the act with its closer, so the close moves
      // nothing. A cancel that names a prompt under the act, as a stop of its thread, names no
      // closer of the act.
      "close" | "cancel" => {
        let closer = self.acts.get(about).map(|act| self.maker(&act.kind, by, &[]));
        if let Some((act, closer)) = self.acts.get_mut(about).zip(closer) {
          act.closer = Some(closer);
        }
      }
      "ready" => {
        let word = fact.get(3).and_then(Value::as_str);
        if let Some((act, word)) =
          self.acts.get_mut(about).filter(|act| act.kind == Kind::Rung).zip(word)
        {
          act.word = Some(word.to_owned().into());
          self.moved.push(Arc::clone(&act.id));
        }
      }
      "prefix" => {
        let carried = fact.get(3).and_then(Value::as_array).map_or(&[][..], Vec::as_slice);
        let mut taken: Vec<String> = Vec::new();
        for entry in carried {
          let text = |at: usize| entry.get(at).and_then(Value::as_str).unwrap_or_default();
          let (kind, id) = (text(0), text(1));
          let message = kind == "prompt" && named(id, kind) && operator(text(2));
          if message && !taken.iter().any(|one| one == id) {
            taken.push(id.to_owned());
          }
        }
        if let Some(chain) = self.acts.get_mut(about).filter(|act| act.kind == Kind::Chain) {
          chain.taken = taken;
          self.moved.push(Arc::clone(&chain.id));
        }
      }
      "checkpoint" => self.checkpointed(fact.get(3).unwrap_or(&Value::Null)),
      _ => {}
    }
  }

  /// What a fact says of a reply before its done: the account that served it, or that a
  /// subscription paid it.
  fn served(&mut self, kind: &str, about: &str, fact: &Value) {
    let Some(reply) = self.replies.get_mut(about) else { return };
    if kind == "account" {
      reply.account = fact.get(3).and_then(Value::as_str).map(str::to_owned);
    } else {
      reply.subscription = true;
    }
  }

  /// What a checkpoint carries: each chain that lives, each act that a value names with its value,
  /// and each open prompt. A record whose past stands in a checkpoint holds no other fact of them,
  /// and a record whose log does not agree with it keeps no end of an act that a model closed. So
  /// the fold makes each act that it does not hold, by the maker that the checkpoint names for it,
  /// or by `journal`, as a birth on a checkpoint of an earlier build that names none says it again,
  /// and ends each act that the checkpoint ends, and each run of a word.
  fn checkpointed(&mut self, data: &Value) {
    let list = |key: &str| data.get(key).and_then(Value::as_array).map_or(&[][..], Vec::as_slice);
    let text = |one: &Value, key: &str| one.get(key).cloned().unwrap_or_default();
    let by = |one: &Value| one.get("by").and_then(Value::as_str).unwrap_or(JOURNAL).to_owned();
    for chain in list("chains") {
      let id = chain.get("id").and_then(Value::as_str).unwrap_or_default();
      if !self.acts.contains_key(id) {
        let rest = [text(chain, "on"), text(chain, "label"), text(chain, "source")];
        self.asked(["chain", id, &by(chain)], &rest, None);
      }
    }
    for act in list("acts") {
      let (kind, id) = (text(act, "kind"), text(act, "id"));
      let (Some(kind), Some(id)) = (kind.as_str(), id.as_str()) else { continue };
      let value = act.get("value");
      if !self.acts.contains_key(id) {
        let words = match value {
          Some(_) => words(act.get("words")),
          None => vec![text(act, "shape"), text(act, "message"), text(act, "to")],
        };
        let rest: Vec<Value> = [text(act, "on")].into_iter().chain(words).collect();
        self.asked([kind, id, &by(act)], &rest, None);
      }
      if let Some(value) = value.filter(|_| self.acts.get(id).is_some_and(|one| !one.done())) {
        self.done(id, value.clone());
      }
    }
    // The life that wrote the checkpoint ended each run of a word that the fold holds as running,
    // though the record holds no end of most of them: a run that the checkpoint cut with the
    // refusal that says so, which is no failure, and each other run well.
    let cut: HashSet<&str> = list("chains")
      .iter()
      .filter_map(|chain| chain.get("cut").and_then(Value::as_array))
      .flatten()
      .filter_map(Value::as_str)
      .collect();
    let mut running: Vec<String> = self
      .runs
      .iter()
      .filter(|(_, rung)| !self.ran.contains_key(*rung))
      .map(|one| one.0.clone())
      .collect();
    running.sort();
    for run in running {
      let ended =
        cut.contains(run.as_str()).then(|| json!({"is": "Refused", "args": [interruption(&run)]}));
      self.done(&run, ended.unwrap_or(Value::Null));
    }
    // No later life knows an act that the checkpoint does not carry, a chain or an act of its acts,
    // as a reply on the way, which no list of live acts holds as a step, or a rung whose word the
    // crossing cut, so no fact ends it: it ends here,
    // a rung as its run ended or well, as a run that the carry cut did not fail, and each other act
    // as interrupted. Else it stays open in each view, and the watch of a daemon tells its chain of
    // it again and again.
    let carried: HashSet<&str> =
      list("acts").iter().filter_map(|act| act.get("id")?.as_str()).collect();
    let left: Vec<Name> = self
      .live
      .values()
      .chain(self.replies.keys())
      .filter(|id| !carried.contains(id.as_ref()))
      .filter(|id| self.acts.get(*id).is_some_and(|act| act.kind != Kind::Chain && !act.done()))
      .cloned()
      .collect();
    for id in left {
      let rung = self.acts.get(&id).is_some_and(|act| act.kind == Kind::Rung);
      let cut = json!({"is": "Refused", "args": [interruption(&id)]});
      let value = if rung { self.ran.get(&*id).cloned().unwrap_or(Value::Null) } else { cut };
      self.done(&id, value);
    }
  }

  /// The end of an act, with what it came to: the answer of a reply costs its chain and its rung,
  /// the run of a word ends its rung, and the act ends with its value.
  fn done(&mut self, about: &str, value: Value) {
    if self.acts.get(about).is_some_and(|act| act.kind == Kind::Stand) {
      self.stood(&value);
    }
    if let Some(reply) = self.replies.remove(about) {
      if let Some(maker) = self.acts.get_mut(&reply.maker).filter(|act| act.asking) {
        maker.asking = false;
        self.moved.push(Arc::clone(&reply.maker));
      }
      let usage = value.get(2).and_then(Value::as_array);
      if let Some(usage) = usage {
        let part = |at: usize| usage.get(at).and_then(Value::as_f64).unwrap_or_default();
        // A record of fdc46c95b holds the account as the sixth item of the usage: it is read
        // there too.
        let legacy = || usage.get(5).and_then(Value::as_str).map(str::to_owned);
        let account = reply.account.or_else(legacy);
        let usage = [part(0), part(1), part(2), part(3), part(4)];
        let answer =
          Answer { actor: reply.actor, usage, account, subscription: reply.subscription };
        for id in [reply.chain, reply.maker] {
          if let Some(act) =
            self.acts.get_mut(&id).filter(|act| matches!(act.kind, Kind::Chain | Kind::Rung))
          {
            act.spend.get_or_insert_with(Spend::default).add(&answer);
            self.moved.push(id);
          }
        }
      }
    }
    if let Some(rung) = self.runs.get(about).cloned() {
      // A run that the end of its life cut did not fail, as no act that it cut did.
      let cut = fault(&value).is_some_and(
        |(_, args)| matches!(args, [Value::String(why)] if *why == interruption(about)),
      );
      self.ran.insert(rung.clone(), if cut { Value::Null } else { value.clone() });
      self.update_run(&rung);
    }
    let Some(act) = self.acts.get(about) else { return };
    let (began, chain, remote) = (act.began, Arc::clone(&act.chain), self.remote_of(act));
    self.live.remove(&began);
    if let Some(held) = self.chains.get_mut(&chain) {
      held.open.remove(&began);
    }
    if let Some(held) = remote.and_then(|maker| self.chains.get_mut(&maker)) {
      held.remote.remove(&began);
    }
    if let Some(act) = self.acts.get_mut(about) {
      act.phase = Phase::Done(value.into());
      act.ended.get_or_insert(self.clock);
      self.moved.push(Arc::clone(&act.id));
    }
    self.update_run(about);
    for child in self.children.get(about).cloned().unwrap_or_default() {
      self.update_run(&child);
    }
  }

  /// How the word of a rung ran, from the value of its run and its own value. A cancel ends it
  /// well when it retells, when the rung itself ended well, or when its prompt did.
  fn update_run(&mut self, id: &str) {
    let Some(act) = self.acts.get(id).filter(|act| act.kind == Kind::Rung) else { return };
    let ran = self.ran.get(id);
    let run = match ran.or(act.value()).and_then(fault) {
      Some((is, args)) => {
        let well = |one: &Act| one.done() && one.value().and_then(fault).is_none();
        let parent = self.acts.get(&act.by).filter(|one| one.kind == Kind::Prompt);
        let retells = act.words.get(1).is_some_and(truthy);
        let reason = format!("{is}: {}", args.iter().map(display).collect::<Vec<_>>().join(", "));
        match is {
          "CancelledError" if retells || well(act) || parent.is_some_and(well) => RunState::Done,
          "CancelledError" => RunState::Cancelled(reason),
          _ => RunState::Failed(reason),
        }
      }
      // A rung that is done ran its word, though a birth tells the rung again and not its run.
      None if ran.is_some() || act.done() => RunState::Done,
      None => RunState::Running,
    };
    if let Some(act) = self.acts.get_mut(id) {
      act.run = Some(run);
      self.moved.push(Arc::clone(&act.id));
    }
  }

  /// The acts that the fact moved, each in its state, and each chain whose state the fact changed.
  fn settled(&mut self) -> Vec<Act> {
    let mut moved = mem::take(&mut self.moved);
    let mut seen = HashSet::new();
    moved.retain(|id| seen.insert(Arc::clone(id)));
    let mut chains: Vec<Name> = Vec::new();
    let shares = self.shares.get_or_insert_with(|| Shares::of(self.acts.values_mut()));
    for id in &moved {
      if let Some(act) = self.acts.get_mut(id) {
        shares.share(act);
      }
    }
    for id in &moved {
      let Some(act) = self.acts.get(id) else { continue };
      chains.push(Arc::clone(&act.chain));
      chains.extend(self.remote_of(act));
      if act.kind != Kind::Chain {
        let state = State::of(act);
        if let Some(act) = self.acts.get_mut(id) {
          act.state = state;
        }
      }
    }
    // A chain is read once, however many of its acts moved.
    let mut read = HashSet::new();
    chains.retain(|chain| read.insert(Arc::clone(chain)));
    for chain in chains {
      let state = self.chain_state(&chain);
      let Some(act) = self.acts.get_mut(&chain).filter(|act| act.kind == Kind::Chain) else {
        continue;
      };
      if act.state != state {
        act.state = state;
        if !moved.contains(&chain) {
          moved.push(chain);
        }
      }
    }
    moved.iter().filter_map(|id| self.acts.get(id)).cloned().collect()
  }

  /// The state of a chain, from the acts of it that the state reads.
  fn chain_state(&self, chain: &str) -> State {
    let Some(held) = self.chains.get(chain) else { return chain_state(&[], &[]) };
    let mut on: Vec<&Act> = held
      .open
      .values()
      .chain(&held.last)
      .chain(&held.prompt)
      .filter_map(|id| self.acts.get(id))
      .collect();
    on.sort_by_key(|act| act.began);
    on.dedup_by_key(|act| act.began);
    let remote: Vec<&Act> = held.remote.values().filter_map(|id| self.acts.get(id)).collect();
    chain_state(&on, &remote)
  }
}

/// Who makes an act that a checkpoint of an earlier build carries with no maker: the name by which
/// a birth on it says each act again.
const JOURNAL: &str = "journal";

/// The words of an act that a checkpoint carries: a list, or a tuple as the record marks it.
fn words(said: Option<&Value>) -> Vec<Value> {
  let said = said.map(|one| one.get("args").and_then(|args| args.get(0)).unwrap_or(one));
  said.and_then(Value::as_array).cloned().unwrap_or_default()
}

/// Whether a value is true as python reads it.
fn truthy(value: &Value) -> bool {
  match value {
    Value::Null => false,
    Value::Bool(one) => *one,
    Value::Number(one) => one.as_f64().is_some_and(|one| one != 0.0),
    Value::String(one) => !one.is_empty(),
    Value::Array(all) => !all.is_empty(),
    Value::Object(all) => !all.is_empty(),
  }
}

/// A value as a person reads it: a string as it is, and any other value as JSON.
fn display(value: &Value) -> String {
  match value {
    Value::String(one) => one.clone(),
    one => serde_json::to_string_pretty(one).unwrap_or_default(),
  }
}
