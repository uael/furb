//! The ear of the provider: one method for each event that it hears, and the replies that it took.

use std::{
  collections::{HashMap, HashSet},
  path::Path,
  sync::{Arc, PoisonError, RwLock},
  time::Duration,
};

use futures::{FutureExt, stream};
use monty::ReplContinuationMode;
use rig_core::completion::CompletionError;
use serde::{Deserialize, Serialize};
use tokio::{
  sync::{mpsc, watch as holding},
  time::{self, Instant},
};

use super::{
  Advertised, Mode, Provider, Refresh, Retries, Search, Settings, Systems, Told, Unrefreshed,
  Writes,
  answer::{Answering, Bill, answered, cut, paying},
  digest::{DIGEST, Recorded, Requests, digested},
  images::Images,
  messages::rendered,
  model::{Ask, Model, Tells, configured, requested, standing},
  retry::{Backoff, Retry, failure, overflows, recoverable},
  search::Error as Unsearched,
  thinking::{Thinking, thinks},
  watch::{self, Watch},
  word::{AFTER, RAN, STOPPED, ending, kept, unpython, unquoted, writing},
};
use crate::fact;
use crate::skill;
use crate::value;
use crate::world::kits::{self, Asks};
use crate::{
  ear::{Co, say, spawned},
  engine::OPERATOR,
  fact::Fact,
  value::{Fault, Object, entry, field, items},
};
use std::fmt;
use std::mem;

/// The ear of the provider as it hears a life: what the provider stands on, which a refresh
/// changes, the replies that it took, and the stands and the searches that it answers.
pub(super) struct Hearer {
  life: String,
  directory: String,
  places: Option<skill::Places>,
  skills: Option<Vec<Advertised>>,
  models: Arc<RwLock<Vec<Model>>>,
  actor: String,
  thinking: Thinking,
  images: Images,
  writes: Option<Writes>,
  backoff: Backoff,
  retries: Option<Retries>,
  refresh: Option<Refresh>,
  gone: Vec<String>,
  members: super::Members,
  mode: Mode,
  /// The system prompt of each request, as [`Provider::system`] sets it.
  system: Arc<str>,
  /// The system prompt of each chain that read another engine first.
  systems: Systems,
  /// Where a request of a model of the provider of a kit goes, as [`Provider::kits`] says.
  asks: Option<Asks>,
  /// Where the ear renders each request again, as [`Provider::requests`] says.
  requests: Option<Requests>,
  native: Search,
  replies: Replies,
  /// The end of the usage limit of each actor that met one, which each chain of the life reads: a
  /// stand forgets them all, since a sign in or a new account can end a limit.
  limits: HashMap<String, Instant>,
  /// The stand that the ear answers next with the standing, and whether a word made it.
  stands: Option<(String, bool)>,
}

/// What the ear of the provider keeps of the stands that it heard.
#[derive(Default, Serialize, Deserialize)]
pub(super) struct Stood {
  /// Whether the ear heard a stand. The opening of the life loaded the settings just now, so the
  /// first stand, which the boot asks, reads them again only after it: a refresh there asks each
  /// program of a model, as the claude command line, a second time. An open by an image loads
  /// them too, so the image keeps no such stand.
  #[serde(skip)]
  first: bool,
  /// The chains that the ear told which names left the catalog.
  lacked: HashSet<String>,
}

/// How many times the ear wakes a chain that it paused, each after the backoff of its next attempt,
/// before it leaves the chain paused for a person.
pub(super) const WOKEN: u32 = 3;

impl Hearer {
  pub(super) fn new(provider: Provider, life: String) -> Self {
    let native = provider.search();
    let Provider {
      directory,
      places,
      skills,
      models,
      actor,
      thinking,
      images,
      writes,
      backoff,
      retries,
      refresh,
      gone,
      members,
      mode,
      system,
      systems,
      asks,
      requests,
    } = provider;
    if let Some(requests) = &requests {
      requests.engine(&system);
    }
    let actor = actor.unwrap_or_else(|| {
      models
        .read()
        .unwrap_or_else(PoisonError::into_inner)
        .first()
        .map_or_else(|| OPERATOR.to_owned(), |model| model.at(None))
    });
    Self {
      life,
      directory,
      places,
      skills,
      models,
      actor,
      thinking,
      images: Images::new(images),
      writes,
      backoff,
      retries,
      refresh,
      gone,
      members,
      mode,
      system,
      systems,
      asks,
      requests,
      native,
      replies: Replies::default(),
      limits: HashMap::new(),
      stands: None,
    }
  }

  pub(super) async fn heard(&mut self, co: &mut Co<Replied>, a: &Fact) -> Result<(), Fault> {
    match a.kind() {
      "stand" if a.question() => self.stand(co, a),
      "reply" if a.question() => self.reply(co, a).await?,
      RAN => self.ran(co, a).await,
      "done" => self.done(a),
      DIGEST => self.rendered(co, a).await?,
      "search" if a.question() => self.search(co, a),
      "pause" | "wake" => {
        self.held(co).await;
        if a.kind() == "pause" {
          self.sleep(co, a.about()).await;
        } else {
          self.unlimited(co).await?;
        }
      }
      _ => {}
    }
    Ok(())
  }

  /// A stand that a word makes, as the stand of a setup, reads the standing alone: only a stand
  /// from outside an act reads the settings again, so a setup or a new standing on many chains
  /// asks no command line.
  fn stand(&mut self, co: &mut Co<Replied>, a: &Fact) {
    let about = a.about().to_owned();
    if self.mode == Mode::Held {
      say(co, Fact::says("started", &about, []));
      return;
    }
    let word = fact::named(a.by(), "rung");
    // What the ear keeps of the stands that it heard, which the image of a life holds.
    let first = co.kept::<Stood>().is_ok_and(|stood| !mem::replace(&mut stood.first, true));
    if let Some(refresh) = self.refresh.as_ref().filter(|_| !first && !word) {
      // Reading the settings asks each program of a model, which can take seconds, so the
      // stand awaits them as a task of the runtime of the ears, and every chain of the life
      // goes on meanwhile.
      say(co, Fact::says("started", &about, []));
      let read = spawned(refresh());
      co.take(
        a.about(),
        stream::once(read.map(move |got| {
          let got = got.map_err(Unrefreshed::from).and_then(|got| got);
          Replied::Refreshed { about, got }
        })),
      );
      return;
    }
    let lacked = |stood: &mut Stood| stood.lacked.insert(a.on().to_owned());
    if !self.gone.is_empty() && co.kept::<Stood>().is_ok_and(lacked) {
      told(co, a.on(), &departed(&about, &self.gone));
    }
    self.stands = Some((about, word));
  }

  /// The settings that a refresh read, on which the provider stands from now on, or why it read
  /// none.
  pub(super) fn refreshed(
    &mut self,
    co: &mut Co<Replied>,
    about: String,
    got: Result<Settings, Unrefreshed>,
  ) {
    match got {
      Ok((fresh, default, budget)) => {
        if !fresh.iter().any(|model| model.settings(&self.actor).is_some()) {
          self.actor = default
            .or_else(|| fresh.first().map(|model| model.at(None)))
            .unwrap_or_else(|| OPERATOR.to_owned());
        }
        *self.models.write().unwrap_or_else(PoisonError::into_inner) = fresh;
        self.thinking = budget;
        self.stands = Some((about, false));
      }
      Err(why) => say(co, Fact::says("done", &about, [Fault::refused(why.to_string()).object()])),
    }
  }

  /// The stand that waits, answered with the standing. A stand reads the settings again, as after
  /// a change of the command line or of its account, or when the operator asks to retry now, so a
  /// reply whose call waits for a retry, which can wait for days at a usage limit, ends its wait
  /// and asks again at once, on the models that stand now.
  pub(super) async fn answer(&mut self, co: &mut Co<Replied>) -> Result<(), Fault> {
    let Some((about, word)) = self.stands.take() else { return Ok(()) };
    let here;
    let places = if let Some(one) = &self.places {
      one
    } else {
      here = skill::Places::here();
      &here
    };
    let given = standing(
      &self.models.read().unwrap_or_else(PoisonError::into_inner),
      &self.directory,
      &self.actor,
      self.skills.as_deref(),
      &self.members.get(),
      places,
    );
    say(co, Fact::says("done", &about, [given]));
    if word {
      return Ok(());
    }
    self.limits.clear();
    let waiting: Vec<String> = self
      .replies
      .taken
      .iter()
      .filter(|(_, reply)| reply.waits != Waits::No)
      .map(|(id, _)| id.clone())
      .collect();
    for id in waiting {
      let Some(reply) = self.replies.taken.get(&id) else { continue };
      let (chain, actor) = (reply.chain.clone(), reply.wanted.clone());
      let after = Duration::ZERO;
      let asking = Asking { about: &id, chain: &chain, actor: &actor, again: true, after };
      let call = self.asking(co, asking).await?;
      if let Some(reply) = self.replies.taken.get_mut(&id) {
        reply.waits = Waits::No;
        reply.actor = actor;
        reply.failed.clear();
        reply.call = call;
      }
    }
    Ok(())
  }

  async fn reply(&mut self, co: &mut Co<Replied>, a: &Fact) -> Result<(), Fault> {
    let about = a.about().to_owned();
    say(co, Fact::says("started", &about, []));
    let chain = a.on().to_owned();
    // An actor that is no name, as a list that a word bound, is refused under its repr.
    let actor = a.word(1).map(|one| one.as_str().map_or_else(|| one.py_repr(), str::to_owned));
    let actor = actor.unwrap_or_default();
    let rung = a.by().to_owned();
    // A reply that a life before this one took and whose word ran a part there is not asked again,
    // since its model would write another word: it ends with the word that ran, as a reply whose
    // call ends after a part of its word ran.
    let ran = ran_before(co, &chain, &rung).await;
    if !ran.is_empty()
      && let Ok(turn) = cut(&ran, Bill::usage(None))
    {
      let fields = [("why", LOST.to_owned()), ("ran", ending(&ran))];
      noted(co, &rung, STOPPED, &fields).await;
      let turn = self.replies.paying(&chain, turn);
      say(co, Fact::says("done", &about, [turn]));
      return Ok(());
    }
    // An actor at its limit answers no reply before the reset, so its fallback is asked first.
    let wanted = actor;
    let actor = self.free(&wanted, &[]).unwrap_or_else(|| wanted.clone());
    let after = Duration::ZERO;
    let asking = Asking { about: &about, chain: &chain, actor: &actor, again: false, after };
    let call = self.asking(co, asking).await?;
    if let Some(note) = self.replies.falls(&chain, &wanted, &actor) {
      told(co, &chain, &note);
    }
    let again = self.replies.mute.get(&chain) == Some(&actor);
    let (waits, failed) = (Waits::No, Vec::new());
    let reply = Reply { chain, wanted, actor, failed, rung, again, waits, noted: None, call };
    self.replies.taken.insert(about, reply);
    Ok(())
  }

  /// The call of the model of a reply, begun on the turns of its chain and the models that stand
  /// now, as a work of the ear.
  async fn asking(&mut self, co: &mut Co<Replied>, asking: Asking<'_>) -> Result<Call, Fault> {
    let Asking { about, chain, actor, again, after } = asking;
    let turns = co.call("turns", vec![], vec![("on", Object::string(chain))]).await?;
    let system = self.system_of(co, chain).await?;
    let (tells, told) = mpsc::unbounded_channel();
    let wrote = written(about, &tells);
    let key = format!("{}/{chain}", self.life);
    let (asked, digest) = {
      let held = self.models.read().unwrap_or_else(PoisonError::into_inner);
      let asked = Ask { system: &system, actor, chain, turns: turns.as_ref(), conversation: &key };
      let made = requested(&held, asked, &mut self.images, wrote);
      let digest = made.as_ref().ok().map(|(model, asked)| {
        let digest = digested(&system, &asked.request.chat_history);
        [Object::string(digest), Object::bool(model.forgets)]
      });
      let asked = made
        .map(|(model, asked)| thinks((kitted(model, self.asks.as_ref()), asked), self.thinking));
      (asked, digest)
    };
    // The digest is said before any other fact, so an audit reads the turns that this request read.
    if let Some(digest) = digest {
      say(co, Fact::says(DIGEST, about, digest));
    }
    for uri in self.images.lost() {
      self::told(co, chain, &format!("#{about} lost an image\n{about}_image = '{uri}'"));
    }
    let streams = asked.as_ref().is_ok_and(|(model, _)| model.streams_its_word());
    let paused = co.call("paused", vec![Object::string(about)], vec![]).await;
    let paused = paused.ok().and_then(|one| one.as_ref().as_bool()).unwrap_or(false);
    let (hold, holds) = holding::channel(paused);
    let id = about.to_owned();
    let backoff = self.backoff;
    let call = Answering { id, asked, backoff, tells, told, hold: holds, again, after };
    co.take(about, answered(call));
    Ok(Call { watch: streams.then(Watch::default), hold, bill: None })
  }

  /// The request that the record holds a digest of, rendered again for an audit from the turns that
  /// its chain has at the place of the digest, which are the turns that the request read.
  async fn rendered(&mut self, co: &mut Co<Replied>, a: &Fact) -> Result<(), Fault> {
    let Some(requests) = self.requests.clone() else { return Ok(()) };
    let reply = a.about().to_owned();
    let asked = co.call("get", vec![Object::string(&reply)], vec![]).await?;
    let Some(chain) = Fact::of(asked.as_ref()).map(|one| one.on().to_owned()) else {
      return Ok(());
    };
    let turns = co.call("turns", vec![], vec![("on", Object::string(&chain))]).await?;
    let system = self.system_of(co, &chain).await?;
    let digest = a.word(0).and_then(|one| one.as_str().map(str::to_owned)).unwrap_or_default();
    let forgets = a.word(1).and_then(|one| one.as_bool()).unwrap_or(false);
    let messages = rendered(turns.as_ref(), forgets, &mut self.images);
    requests.again(Recorded { reply, chain, digest, forgets }, &system, messages);
    Ok(())
  }

  /// The system prompt of a chain, as [`Systems`] says: a life that holds no other engine reads
  /// no source of the chain.
  async fn system_of(&self, co: &mut Co<Replied>, chain: &str) -> Result<Arc<str>, Fault> {
    if self.systems.0.is_empty() {
      return Ok(Arc::clone(&self.system));
    }
    let mut lineage = vec![chain.to_owned()];
    loop {
      let last = lineage.last().map(|one| Object::string(one.as_str()));
      let act = co.call("get", last.into_iter().collect(), vec![]).await?;
      let source = entry(&act.as_ref(), 5).and_then(|one| one.as_str().map(str::to_owned));
      match source.filter(|one| !one.is_empty()) {
        Some(source) => lineage.push(source),
        None => break,
      }
    }
    let read = self.systems.of(lineage.iter().map(String::as_str));
    Ok(read.map_or_else(|| Arc::clone(&self.system), Arc::from))
  }

  /// What the model of a reply that still stands writes, told to the host under the rung it writes
  /// for, and each new part of its word, said as a writing of that rung.
  pub(super) async fn wrote(&mut self, co: &mut Co<Replied>, wrote: Wrote) {
    let Wrote { id, text, thinking } = wrote;
    let Some(reply) = self.replies.taken.get_mut(&id) else { return };
    reply.waits = Waits::No;
    if let Some(writes) = &self.writes {
      writes(&reply.rung, &reply.chain, &text, &thinking);
    }
    let rung = reply.rung.clone();
    let Some(watch) = reply.call.watch.as_mut() else { return };
    let end = watch.wrote(&text).filter(|_| !text.is_empty());
    if watch.forged() {
      // The model writes the turn of furb now, so the reply ends with the word before it, whose
      // statements that did not run yet run with the turn, and the call of the model ends.
      let Ok(turn) = cut(watch.word(), Bill::usage(reply.call.bill.as_ref())) else { return };
      return self.replies.end(co, &id, Ending { turn, note: None }).await;
    }
    let Some(end) = end else { return };
    // The statements before the last line at the left edge, as python: each quote in them bound
    // as a string.
    let read = watch.upto(end).to_owned();
    if read.contains(watch::QUOTE) && watch::open(&read) {
      return;
    }
    let Some(word) = unquoted(co, &read).await else { return };
    let Some(line) = watch::broken(&word) else {
      // The word holds no statement that cannot be python so far, so its new statements run now,
      // as the turn holds them: from its first line that is not blank, once monty calls them
      // complete. A statement whose clause starts at the end, as an `else`, waits, and so does a
      // word that monty calls incomplete or invalid.
      let (word, end) = match watch.clause(end).then(|| watch::last(&word)).flatten() {
        Some(line) => {
          let held: String = word.split_inclusive('\n').take(line - 1).collect();
          (held, watch.start(line))
        }
        None if watch.clause(end) => return,
        None => (word, end),
      };
      if watch::complete(&word) != ReplContinuationMode::Complete {
        return;
      }
      let given = word.trim_start();
      let Some((part, before)) = watch.part(given) else { return };
      if writing(co, &rung, part, before).await {
        watch.gave(given, end);
      } else if watch.ran().is_none() {
        // A word whose first part a pause held is given whole, so no later part of it is given.
        watch.untaken();
      }
      return;
    };
    // The word as far as the statement that cannot be python is the turn of the reply, so its run
    // raises there and the chain tells why; and once a part of the word ran, the turn is the word
    // that ran, which the chain runs as it ran, and the chain is told why before it. The model
    // wrote no more of it that counts, and its call ends with the reply.
    let ran = watch.ran().map(str::to_owned);
    let word = ran.as_deref().unwrap_or_else(|| watch.through(line));
    let Ok(turn) = cut(word, Bill::usage(reply.call.bill.as_ref())) else { return };
    let note = ran.map(|ran| (AFTER, [("why", unpython(line)), ("ran", ending(&ran))]));
    self.replies.end(co, &id, Ending { turn, note }).await;
  }

  /// What the request of the call of a reply that still stands read so far.
  pub(super) fn billed(&mut self, id: &str, bill: Bill) {
    if let Some(reply) = self.replies.taken.get_mut(id) {
      reply.call.bill = Some(bill);
    }
  }

  /// A retry of the call of the model of a reply that still stands, told to the host under its
  /// rung.
  pub(super) async fn retried(
    &mut self,
    co: &mut Co<Replied>,
    retried: Retried,
  ) -> Result<(), Fault> {
    let Retried { id, retry, limit, quota } = retried;
    let Some(reply) = self.replies.taken.get_mut(&id) else { return Ok(()) };
    // A model asked again writes another word, and a part of this one ran, so the reply ends with
    // the word that ran, and the model is not asked again. The call failed, so the provider gives
    // The reply pays the request of the call that failed.
    if let Some(ran) = reply.call.watch.as_ref().and_then(Watch::ran).map(str::to_owned)
      && let Ok(turn) = cut(&ran, Bill::usage(reply.call.bill.as_ref()))
    {
      let note = Some((STOPPED, [("why", retry.why.clone()), ("ran", ending(&ran))]));
      self.replies.end(co, &id, Ending { turn, note }).await;
      return Ok(());
    }
    reply.waits = if limit || quota { Waits::Limit } else { Waits::Retry };
    if quota {
      self.limits.insert(reply.actor.clone(), Instant::now() + retry.wait);
    } else if limit && reply.actor != reply.wanted {
      reply.failed.push(reply.actor.clone());
    }
    // The next turn of the chain pays the request of the call that failed.
    let failed = reply.call.bill.take().map_or(0.0, |bill| bill.dollars);
    owe(&mut self.replies.owed, &reply.chain, failed);
    if let Some(watch) = reply.call.watch.as_mut() {
      watch.forget();
    }
    if let Some(retries) = &self.retries {
      retries(&reply.rung, &reply.chain, &retry);
    }
    // A wait for the end of a limit lasts hours, so the chain is told once, before it. A stand
    // asks the call again, and a call that meets the same wait tells nothing more.
    if limit && self.switched(co, &id).await? {
      return Ok(());
    }
    let moved = (limit || quota) && self.moved(co, &id).await?;
    if moved || !limit {
      return Ok(());
    }
    let Some(reply) = self.replies.taken.get_mut(&id) else { return Ok(()) };
    let chain = &reply.chain;
    let other = if quota {
      format!(
        ". To go on with another actor, say rung(\"actor = '<model>'\", on=\"{chain}\") and wake(\"{chain}\")."
      )
    } else {
      String::new()
    };
    let note = format!("#{chain} waits on {}: {}{other}", reply.actor, retry.why);
    if reply.noted.as_deref() != Some(note.as_str()) {
      told(co, &reply.chain, &note);
      reply.noted = Some(note);
    }
    Ok(())
  }

  /// Each reply that waits at a limit goes on with the actor that its chain names now, as at a
  /// wake, which a word gives after it binds another actor.
  async fn unlimited(&mut self, co: &mut Co<Replied>) -> Result<(), Fault> {
    let limited: Vec<String> = self
      .replies
      .taken
      .iter()
      .filter(|(_, reply)| reply.waits == Waits::Limit)
      .map(|(id, _)| id.clone())
      .collect();
    for id in limited {
      self.switched(co, &id).await?;
    }
    Ok(())
  }

  /// A reply that waits at a limit asks at once the actor that its chain names now, when that actor
  /// is another, so the limit of one actor never holds a chain that names another, as a prompt
  /// whose own target is that actor: whether it asked.
  async fn switched(&mut self, co: &mut Co<Replied>, id: &str) -> Result<bool, Fault> {
    let Some(chain) = self.replies.taken.get(id).map(|reply| reply.chain.clone()) else {
      return Ok(false);
    };
    let module = co.call("module", vec![], vec![("on", Object::string(&chain))]).await?;
    let named = field(&module.as_ref(), "actor").and_then(|one| one.as_str().map(str::to_owned));
    let Some(actor) = named.filter(|actor| !actor.is_empty() && actor != OPERATOR) else {
      return Ok(false);
    };
    if !self
      .replies
      .taken
      .get(id)
      .is_some_and(|reply| reply.waits == Waits::Limit && reply.wanted != actor)
    {
      return Ok(false);
    }
    let after = Duration::ZERO;
    let asking = Asking { about: id, chain: &chain, actor: &actor, again: true, after };
    let call = self.asking(co, asking).await?;
    let Some(reply) = self.replies.taken.get_mut(id) else { return Ok(false) };
    told(co, &chain, &format!("#{chain} asks {actor}, since {} waits at its limit", reply.actor));
    reply.again = self.replies.mute.get(&chain) == Some(&actor);
    reply.wanted.clone_from(&actor);
    reply.actor = actor;
    reply.failed.clear();
    reply.waits = Waits::No;
    reply.noted = None;
    reply.call = call;
    Ok(true)
  }

  /// The actors that can answer for an actor: itself, then each one of the list `fallbacks` of the
  /// configs that a model of the provider is, less those that failed. A name with no effort takes
  /// the effort of [`Model::at`].
  fn candidates(&self, wanted: &str, failed: &[String]) -> Vec<String> {
    let here;
    let config = if let Some(places) = &self.places {
      &places.config
    } else {
      here = skill::Places::here();
      &here.config
    };
    let listed = configured(config, Path::new(&self.directory)).fallbacks;
    let models = self.models.read().unwrap_or_else(PoisonError::into_inner);
    let mut all = vec![wanted.to_owned()];
    for name in listed {
      let Some(model) = models.iter().find(|model| model.settings(&name).is_some()) else {
        continue;
      };
      let actor = if name == model.name { model.at(None) } else { name };
      if !all.contains(&actor) && !failed.contains(&actor) {
        all.push(actor);
      }
    }
    all
  }

  /// The end of the usage limit of an actor that did not reset yet.
  fn limit(&self, actor: &str) -> Option<Instant> {
    self.limits.get(actor).copied().filter(|end| *end > Instant::now())
  }

  /// The first actor that can answer for an actor and that is at no limit. An actor at no limit
  /// reads no config.
  fn free(&self, wanted: &str, failed: &[String]) -> Option<String> {
    if self.limit(wanted).is_none() {
      return Some(wanted.to_owned());
    }
    self.candidates(wanted, failed).into_iter().find(|one| self.limit(one).is_none())
  }

  /// A reply whose actor is at a usage limit, or whose fallback failed, asks the first actor that
  /// can answer for the one that it wants and that is at no limit, and when each one is at its
  /// limit, the one whose limit resets first, once it does: whether it asked another actor.
  async fn moved(&mut self, co: &mut Co<Replied>, id: &str) -> Result<bool, Fault> {
    let Some(reply) = self.replies.taken.get(id) else { return Ok(false) };
    let (chain, wanted, last) = (reply.chain.clone(), reply.wanted.clone(), reply.actor.clone());
    let failed = reply.failed.clone();
    // A failed sign in of the actor that the chain wants waits for the person.
    if self.limit(&last).is_none() && !failed.contains(&last) {
      return Ok(false);
    }
    let (actor, after) = if let Some(free) = self.free(&wanted, &failed) {
      (free, Duration::ZERO)
    } else {
      let all = self.candidates(&wanted, &failed).into_iter();
      let first = all.filter_map(|one| self.limit(&one).map(|end| (one, end)));
      let Some((first, end)) = first.min_by_key(|(_, end)| *end) else { return Ok(false) };
      (first, end.saturating_duration_since(Instant::now()))
    };
    if actor == last {
      return Ok(false);
    }
    let asking = Asking { about: id, chain: &chain, actor: &actor, again: true, after };
    let call = self.asking(co, asking).await?;
    let Some(reply) = self.replies.taken.get_mut(id) else { return Ok(false) };
    reply.again = self.replies.mute.get(&chain) == Some(&actor);
    reply.waits = if after.is_zero() { Waits::No } else { Waits::Limit };
    reply.actor.clone_from(&actor);
    reply.call = call;
    // What the call before it wrote is void, and its wait too.
    if let Some(retries) = &self.retries {
      let cause = if failed.contains(&last) { "gave no answer" } else { "is at its usage limit" };
      let (most, why) = (self.backoff.most, format!("{last} {cause}, so {actor} answers"));
      retries(&reply.rung, &chain, &Retry { attempt: 1, most, wait: after, why });
    }
    let note = if after.is_zero() {
      reply.noted = None;
      self.replies.falls(&chain, &wanted, &actor)
    } else {
      let note = format!("#{chain} waits on {actor}, whose usage limit resets first");
      let new = reply.noted.as_ref() != Some(&note);
      reply.noted = Some(note.clone());
      new.then_some(note)
    };
    if let Some(note) = note {
      told(co, &chain, &note);
    }
    Ok(true)
  }

  /// What the model of a reply came to, unless it is a fallback that failed, which gives its place
  /// to the next actor that can answer: the chain is told of that actor and not of the failure. A
  /// fallback whose word ran in part ends its reply with that word.
  pub(super) async fn passed(
    &mut self,
    co: &mut Co<Replied>,
    came: Came,
  ) -> Result<Option<Came>, Fault> {
    let Some(reply) = self.replies.taken.get_mut(&came.id) else { return Ok(Some(came)) };
    let ran = reply.call.watch.as_ref().and_then(Watch::ran).is_some();
    if came.got.is_ok() || ran || reply.actor == reply.wanted {
      return Ok(Some(came));
    }
    reply.failed.push(reply.actor.clone());
    let read = reply.call.bill.take().map_or(0.0, |bill| bill.dollars);
    owe(&mut self.replies.owed, &reply.chain, read);
    Ok(if self.moved(co, &came.id).await? { None } else { Some(came) })
  }

  /// The backoff of a chain that a pause of the provider holds. The record says how many wakes the
  /// provider gave the chain since its last turn, so a life that opens on a record goes on with
  /// the count, and a pause of a person alone starts no backoff.
  async fn sleep(&mut self, co: &mut Co<Replied>, chain: &str) {
    if self.mode == Mode::Inspecting {
      return;
    }
    let Some(woken) = owed(co, chain).await else { return };
    let wait = self.backoff.wait(woken + 2);
    let chain = chain.to_owned();
    co.work(stream::once(spawned(time::sleep(wait)).map(move |_| Replied::Woken { chain })));
  }

  /// The end of the backoff of a chain that the ear paused: the ear wakes it, with a fact that the
  /// record keeps, while no person paused or woke it since and a pause still holds it.
  pub(super) async fn woke(&mut self, co: &mut Co<Replied>, chain: &str) {
    if owed(co, chain).await.is_none() {
      return;
    }
    let paused = co.call("paused", vec![Object::string(chain)], vec![]).await;
    if paused.ok().and_then(|one| one.as_ref().as_bool()).unwrap_or(false) {
      told(co, chain, &format!("#{chain} woke by the provider after its backoff"));
      say(co, Fact::says("wake", chain, []));
    }
  }

  /// What the model of a reply that still stands came to.
  pub(super) async fn came(&mut self, co: &mut Co<Replied>, came: Came) {
    let Came { id, got, dropped, account, subscription } = came;
    let Some(reply) = self.replies.taken.get(&id) else { return };
    let bill = reply.call.bill.as_ref();
    let account = account.or_else(|| bill.and_then(|bill| bill.account.clone()));
    let subscription = subscription || bill.is_some_and(|bill| bill.subscription);
    let Some(got) = kept(co, reply, got).await else { return };
    // The word that runs is not all the text that the model wrote, so the chain is told what went,
    // before it.
    let wrapped = reply.call.watch.as_ref().and_then(Watch::note);
    if let Some(dropped) = dropped.or(wrapped) {
      told(co, &reply.rung, &format!("#{} {dropped}", reply.rung));
    }
    let recoverable = got.as_ref().is_err_and(recoverable);
    let overflow = got.as_ref().err().is_some_and(overflows);
    let got = got.map_err(|no| format!("{} answered nothing: {}", reply.actor, failure(&no)));
    let chain = reply.chain.clone();
    if let (Err(why), true) = (&got, reply.again)
      && !recoverable
    {
      let paused =
        co.call("pause", vec![Object::string(&reply.chain), Object::string(why)], vec![]).await;
      if let Err(no) = paused {
        let note = format!("#{} could not pause the chain: {}", reply.rung, no.message());
        told(co, &reply.chain, &note);
      }
    }
    if got.is_ok() {
      paid(co, &id, account.as_deref(), subscription);
    }
    let got = got
      .map_err(|why| {
        if overflow {
          Fault::new("Overflow", vec![Object::string(why)])
        } else {
          Fault::refused(why)
        }
      })
      .map_or_else(|fault| fault.object(), |turn| self.replies.paying(&chain, turn));
    say(co, Fact::says("done", &id, [got]));
  }

  /// A part of a word that raised ends the word where it raised, so its reply ends with the word
  /// that ran, whose run is done with that raise.
  async fn ran(&mut self, co: &mut Co<Replied>, a: &Fact) {
    if a.word(1).is_none_or(|one| one.type_name() == "NoneType") {
      return;
    }
    let mine = self.replies.taken.iter().find(|(_, reply)| reply.rung == a.about());
    let Some((id, reply)) = mine else { return };
    let ran = reply.call.watch.as_ref().and_then(Watch::ran);
    let Some(Ok(turn)) = ran.map(|ran| cut(ran, Bill::usage(reply.call.bill.as_ref()))) else {
      return;
    };
    let id = id.clone();
    self.replies.end(co, &id, Ending { turn, note: None }).await;
  }

  /// A done of a reply ends it. A done that the ear said of its own reply ends the row of
  /// refusals on the chain with a turn, or adds to it with a refusal, which is what the ear says
  /// when it says no turn; a done that a control said leaves the row as it is.
  fn done(&mut self, a: &Fact) {
    let Some(Reply { chain, actor, call, .. }) = self.replies.taken.remove(a.about()) else {
      return;
    };
    // The done of a control is said under the reply itself, and that of the ear under the ear. A
    // reply that comes to no turn of the ear leaves what its call read to the next turn of its
    // chain, and a turn of the ear paid it already.
    if a.by() == a.about() || !turned(a) {
      let read = call.bill.map_or(0.0, |bill| bill.dollars);
      owe(&mut self.replies.owed, &chain, read);
    }
    if a.by() == a.about() {
      return;
    }
    if turned(a) {
      self.replies.mute.remove(&chain);
    } else {
      self.replies.mute.insert(chain, actor);
    }
  }

  /// A search of the web by the native search of the provider of its actor, as a work of the ear,
  /// so every chain of the life goes on meanwhile. The ear does not take the search of an actor
  /// whose provider has none, which the ears after it answer. A life that inspects searches
  /// nothing.
  fn search(&mut self, co: &mut Co<Replied>, a: &Fact) {
    let about = a.about().to_owned();
    let word = |at: usize| a.word(at).and_then(|one| one.as_str().map(str::to_owned));
    let (query, actor) = (word(1).unwrap_or_default(), word(2).unwrap_or_default());
    if self.mode != Mode::Live {
      let no = "a life that inspects searches nothing";
      say(co, Fact::says("done", &about, [Fault::refused(no).object()]));
      return;
    }
    let Some(search) = (self.native)(&actor) else { return };
    say(co, Fact::says("started", &about, []));
    let id = about.clone();
    let asked = async move {
      let got = search(query.clone()).await;
      Replied::Searched { id, got: got.map(|answer| value::Text::new(query, answer)) }
    };
    co.take(&about, stream::once(asked));
  }

  /// A pause or a wake changes what holds a reply, so each reply that stands reads whether a pause
  /// holds it now, and a call that waits to be made again goes on at the wake.
  async fn held(&mut self, co: &mut Co<Replied>) {
    let ids: Vec<String> = self.replies.taken.keys().cloned().collect();
    for id in ids {
      let held = co.call("paused", vec![Object::string(&id)], vec![]).await;
      let held = held.ok().and_then(|one| one.as_ref().as_bool()).unwrap_or(false);
      if let Some(reply) = self.replies.taken.get(&id) {
        reply.call.hold.send_replace(held);
      }
    }
  }
}

/// Whether a fact is a done that ended a reply with a turn of the model.
fn turned(a: &Fact) -> bool {
  a.kind() == "done"
    && a.word(0).is_some_and(|turn| {
      items(turn).is_some_and(|held| held.len() == 4)
        && entry(&turn, 0).and_then(|one| one.as_str()) == Some("assistant")
    })
}

/// Why a reply that a life before this one took ends with the word that ran.
const LOST: &str = "the life that asked its model ended";

/// The word of a rung that ran in a life before this one: each part of each writing of the rung
/// that the record holds, in order, and nothing when none ran.
async fn ran_before(co: &mut Co<Replied>, chain: &str, rung: &str) -> String {
  let writings = said_by(co, chain, "writing").await;
  let parts = writings.iter().filter(|one| one.kind() == "writing" && one.about() == rung);
  parts.filter_map(|one| one.word(0)?.as_str().map(str::to_owned)).collect()
}

/// The facts of a chain that a speaker said, in order, from the record.
async fn said_by(co: &mut Co<Replied>, chain: &str, by: &str) -> Vec<Fact> {
  let of = [chain, by].map(Object::string).to_vec();
  let Ok(got) = co.call("transcript", of, vec![]).await else { return Vec::new() };
  items(got.as_ref()).into_iter().flatten().filter_map(Fact::of).collect()
}

/// How many wakes the provider gave a chain since its last turn, while the last pause or wake of
/// the chain is a pause of the provider and [`WOKEN`] bounds the count: the record holds both.
async fn owed(co: &mut Co<Replied>, chain: &str) -> Option<u32> {
  let control = |one: &Fact| matches!(one.kind(), "pause" | "wake") && one.about() == chain;
  let last = said_by(co, chain, "pause").await.into_iter().rfind(|one| control(one))?;
  if last.kind() != "pause" || last.by() != "provider" {
    return None;
  }
  let mine = said_by(co, chain, "provider").await;
  let since = mine.iter().rev().take_while(|one| !turned(one));
  let woken = since.filter(|one| control(one) && one.kind() == "wake").count();
  u32::try_from(woken).ok().filter(|woken| *woken < WOKEN)
}

/// The replies that the ear took and that still stand, by id, and the actor whose last reply on
/// each chain the ear refused.
#[derive(Default)]
struct Replies {
  taken: HashMap<String, Reply>,
  mute: HashMap<String, String>,
  /// What the requests of each chain read that no turn paid: each call of a reply that failed and
  /// was made again, and each reply that came to no turn of the ear, as one that a cancel ended.
  /// The next turn of the chain pays it.
  owed: HashMap<String, f64>,
  /// The fallback that answers on each chain in place of the actor that it wants.
  fallen: HashMap<String, String>,
}

impl Replies {
  /// The actor that a reply of a chain asks in place of the one that it wants, or that one itself:
  /// what the chain is told of it, when it is not the one that the last reply asked.
  fn falls(&mut self, chain: &str, wanted: &str, actor: &str) -> Option<String> {
    if actor == wanted {
      return self.fallen.remove(chain).map(|_| format!("#{chain} asks {wanted} again"));
    }
    if self.fallen.get(chain).is_some_and(|held| held == actor) {
      return None;
    }
    self.fallen.insert(chain.to_owned(), actor.to_owned());
    Some(format!("#{chain} asks {actor}, since {wanted} is at its usage limit"))
  }

  /// The end of a reply that still stands with the word that ran: its chain is told what its model
  /// wrote that the word lost, then why the reply ends there, and the reply is done with its turn,
  /// which ends the row of refusals on its chain. The bill of its call names who pays the turn.
  async fn end(&mut self, co: &mut Co<Replied>, id: &str, ending: Ending) {
    let Some(Reply { chain, rung, call, .. }) = self.taken.remove(id) else { return };
    self.mute.remove(&chain);
    if let Some(note) = call.watch.as_ref().and_then(Watch::note) {
      told(co, &rung, &format!("#{rung} {note}"));
    }
    if let Some((what, fields)) = ending.note {
      noted(co, &rung, what, &fields).await;
    }
    if let Some(bill) = &call.bill {
      paid(co, id, bill.account.as_deref(), bill.subscription);
    }
    let turn = self.paying(&chain, ending.turn);
    say(co, Fact::says("done", id, [turn]));
  }

  /// This turn of a chain, which pays what the chain owes.
  fn paying(&mut self, chain: &str, turn: Object) -> Object {
    paying(turn, self.owed.remove(chain).unwrap_or_default())
  }
}

/// How a reply ends with the word that ran: the turn that it is done with, and the note that tells
/// its chain why, after its rung, as what the note says and its fields.
struct Ending {
  turn: Object,
  note: Option<(&'static str, [(&'static str, String); 2])>,
}

/// A reply the ear took: its chain, its actor, the rung it answers, whether a prior refusal of it
/// pauses its chain, whether its call waits for a retry, and the call of its model.
pub(super) struct Reply {
  pub(super) chain: String,
  /// The actor that the chain asked for.
  wanted: String,
  /// The actor that the call asks: the one that the chain wants, or a fallback at its limit.
  actor: String,
  /// The fallbacks that failed for another cause than a limit, which the reply asks no more.
  failed: Vec<String>,
  pub(super) rung: String,
  again: bool,
  waits: Waits,
  /// The last note that told the chain of a wait, so the same wait asked again after a stand is
  /// told once.
  noted: Option<String>,
  pub(super) call: Call,
}

/// What the call of a reply waits for before it is made again: nothing, the end of a failure that
/// passes, or the end of a limit, which can last days and which the actor of its chain can end.
#[derive(Clone, Copy, PartialEq, Eq)]
enum Waits {
  No,
  Retry,
  Limit,
}

/// A call of the model of a reply that the ear makes: the id of the reply, its chain, its actor,
/// whether it asks again a call that waits for a retry, which a pause holds until the wake, and how
/// long it waits for the end of a usage limit before it asks.
struct Asking<'a> {
  about: &'a str,
  chain: &'a str,
  actor: &'a str,
  again: bool,
  after: Duration,
}

/// The call of the model of a reply that works: the watch over its word while its model writes
/// it, when the model streams its word, and what tells the call whether a pause holds its reply.
pub(super) struct Call {
  pub(super) watch: Option<Watch>,
  /// Whether a pause holds the reply, which holds the next call of its model: a call that runs
  /// returns, and a call that waits to be made again waits for the wake.
  hold: holding::Sender<bool>,
  /// What the request of the call read as far as its stream told, which the reply pays when it
  /// ends before its stream does.
  pub(super) bill: Option<Bill>,
}

/// What a search came to: its text, or why it gives none.
pub(super) fn searched(co: &mut Co<Replied>, id: &str, got: Result<value::Text, Unsearched>) {
  let got = got.map_or_else(|no| Fault::refused(no.to_string()).object(), |one| one.object());
  say(co, Fact::says("done", id, [got]));
}

/// The wait of a call of a model to be made again while a pause holds its reply, which the wake
/// ends. A reply that went has no pause to wait for, so its call ends.
pub(super) async fn released(hold: &mut holding::Receiver<bool>) -> Result<(), CompletionError> {
  hold.wait_for(|paused| !*paused).await.map(drop).map_err(reply_gone)
}

/// The failure of a call of a model whose reply went: no one reads what it would give.
pub(super) fn reply_gone(why: impl fmt::Display) -> CompletionError {
  CompletionError::ProviderError(format!(
    "the reply went before its call of the model ended: {why}"
  ))
}

/// What the work of a reply gives: a part that its model wrote, a retry of the call of its model,
/// or what the reply came to, and what the chain is told when its turn lost marks of its text: the
/// marks of a fence, of a tool call or of a break of HTML, and the name that a binding of no name
/// lacked, which [`watch::bare`] drops and gives, or the line of three backticks at the end of its
/// word, which [`unclosed`](super::answer::unclosed) drops.
pub(super) enum Replied {
  Wrote(Wrote),
  /// What the request of the call of a reply read so far: the id of the reply, and its bill.
  Billed(String, Bill),
  Retried(Retried),
  Came(Came),
  Refreshed {
    about: String,
    got: Result<Settings, Unrefreshed>,
  },
  Searched {
    id: String,
    got: Result<value::Text, Unsearched>,
  },
  /// The end of the backoff of a chain that the ear paused.
  Woken {
    chain: String,
  },
}

/// A part that the model of a reply wrote: the id of the reply, and what the part added to its
/// text and to its thought.
pub(super) struct Wrote {
  id: String,
  text: String,
  thinking: String,
}

/// A retry of the call of the model of a reply: the id of the reply, the retry, whether the chain
/// of the reply is told of its wait, and whether it waits for the end of a usage limit.
pub(super) struct Retried {
  pub(super) id: String,
  pub(super) retry: Retry,
  pub(super) limit: bool,
  pub(super) quota: bool,
}

/// What the call of the model of a reply came to: the id of the reply, its turn or why it gives
/// none, the marks that its turn lost, the account that served it, and whether a subscription paid
/// it.
pub(super) struct Came {
  pub(super) id: String,
  pub(super) got: Result<Object, CompletionError>,
  pub(super) dropped: Option<String>,
  pub(super) account: Option<String>,
  pub(super) subscription: bool,
}

/// Who pays the turn of a reply, as facts of their own before its done, which no reader of a usage
/// meets: the account that served it, when it has a name, and that a subscription paid it.
fn paid(co: &mut Co<Replied>, id: &str, account: Option<&str>, subscription: bool) {
  if let Some(account) = account {
    say(co, Fact::says("account", id, [Object::string(account)]));
  }
  if subscription {
    say(co, Fact::says("subscription", id, []));
  }
}

/// A note told about a chain, or about a rung of it, whose thread reads it as a fact of its own.
pub(super) fn told(co: &mut Co<Replied>, about: &str, note: &str) {
  say(co, Fact::says("tell", about, [Object::list([Object::string(note)])]));
}

/// The note that tells a chain which names of the roster and of the actor left the catalog, as a
/// stand names it.
fn departed(about: &str, names: &[String]) -> String {
  let quote = |name: &String| format!("'{}'", name.replace('\\', "\\\\").replace('\'', "\\'"));
  let list = names.iter().map(quote).collect::<Vec<_>>().join(", ");
  format!("#{about} names left the catalog\n{about}_left = [{list}]")
}

/// A note of the chain about the turn of a rung: its header, then each text that the watch or the
/// call gave, which the engine binds under the rung as it binds a value of an act, so the turn that
/// holds the note stays python. A text after the header as a line of its own is no python, and the
/// run of the turn would raise a `SyntaxError`.
pub(super) async fn noted(co: &mut Co<Replied>, rung: &str, what: &str, fields: &[(&str, String)]) {
  let words = vec![Object::string(rung), Object::string(what)];
  let fields = fields.iter().map(|(word, text)| (*word, Object::string(text))).collect();
  let got = co.call("headed", words, fields).await;
  let note = got.ok().and_then(|one| one.as_ref().as_str().map(str::to_owned));
  told(co, rung, &note.unwrap_or_else(|| format!("#{rung} {what}")));
}

/// What a turn tells as it streams, sent to the work of its reply, which tells the host and reads
/// the word, and keeps the bill of its request. A reply that went has no reader for what its model
/// still tells.
pub(super) fn written(id: &str, tells: &mpsc::UnboundedSender<Replied>) -> Tells {
  let (them, by) = (tells.clone(), id.to_owned());
  let billed = Arc::new(move |bill| drop(them.send(Replied::Billed(by.clone(), bill))));
  let (id, tells) = (id.to_owned(), tells.clone());
  let told: Told = Arc::new(move |text, thinking| {
    let (text, thinking) = (text.to_owned(), thinking.to_owned());
    drop(tells.send(Replied::Wrote(Wrote { id: id.clone(), text, thinking })));
  });
  Tells { told, billed }
}

/// What a chain owes for the calls of its model, grown by an amount: the map copies the name of a
/// chain only the first time that it holds it.
fn owe(owed: &mut HashMap<String, f64>, chain: &str, amount: f64) {
  match owed.get_mut(chain) {
    Some(one) => *one += amount,
    None => drop(owed.insert(chain.to_owned(), amount)),
  }
}

/// A model of the provider of a kit, whose turns the process of the kit answers through the ear of
/// the kits of the life, or the model as it stands.
fn kitted(model: Model, asks: Option<&Asks>) -> Model {
  match (model.kit.clone(), asks) {
    (Some(kit), Some(asks)) => model.answered(kits::hosted(asks.clone(), kit)),
    _ => model,
  }
}
