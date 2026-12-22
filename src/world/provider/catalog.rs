//! The catalog of models: the models that this machine can ask, and of each its window, its
//! efforts, its price, its class, and whether it takes an image.
//!
//! The crate carries a snapshot of the catalog, cut down to the providers that pi-ai serves, which
//! `cargo xtask catalog` makes again from models.dev and, for the two providers that models.dev
//! does not list, from the data of pi-ai. A life reads the models of a provider from the caches of
//! furb when they hold them newer than the snapshot, and a life updates the caches in the
//! background when they are a day old, so no life waits on the network and a life with no network
//! reads the snapshot. [`update`] says how a source is fetched and kept. The claude command line is
//! the provider `claude-cli`, whose models are opus, sonnet, haiku and fable.
//!
//! The snapshot gives each model its class, cheap or dear. It lists the families that a program of
//! their own serves, the claude command line and Codex, with the class of each of their models
//! alone, since they say no price, and [`family`] gives it. A list of the network says no class, so
//! a model that it lists keeps the class that the snapshot gives a model of its name, and a model
//! that the snapshot does not list takes the class of its price.
//!
//! A model is named `provider:id`. The catalog offers the models of a provider when its credential
//! stands in the environment, with every name that its address holds a place for, and the models of
//! the claude command line when it finds the program. An effort is one of [`LEVELS`], which each
//! provider reads in its own words, an actor that names none takes [`LEVEL`], and a level that a
//! model does not take moves to the nearest one it takes.
//!
//! The models of the local server that the environment names are the provider `local`, which
//! [`local`] lists. The catalog asks that server only when a roster or an actor names a model of
//! the provider local, or of a provider that the catalog does not know, and when a host lists the
//! models that the catalog offers, as a roster that the host does not name does. It offers them
//! after the claude command line and the providers of the network, so the default actor is a model
//! of the local server only when the catalog offers no other model.
//!
//! [`local`]: super::local
mod config;
pub(crate) use config::secrets;
mod error;
mod update;

pub use error::{Error, Unreached};
pub use update::{Source, Status, keep_fresh, status, updated};

use std::{
  collections::{HashMap, HashSet},
  env, fs, io,
  path::{Path, PathBuf},
  sync::{Arc, Mutex, OnceLock, PoisonError},
  time::Duration,
};

use indexmap::IndexMap;
use rig_core::completion::CompletionError;
use serde::Deserialize;
use serde_json::{Map, Value, json};

use super::{
  Class, Hosted, Model, Provider, Streams,
  claude::{self, Claude},
  clients::{self, Client, Reach},
  local::{self, ENV_URL, Heard, LOCAL, Server},
  search,
};
use crate::ear;
use crate::world::{
  cache,
  disk::{self, Access},
};

/// The levels of effort, from least to most, which an actor names after its model, as `claude-cli:opus/low`.
pub const LEVELS: [&str; 7] = ["off", "minimal", "low", "medium", "high", "xhigh", "max"];

/// An actor as its words say it: its model, and the level after its last slash when that word is
/// one of [`LEVELS`]. A slash before any other word is a part of the name of the model, as in the
/// id of a model of a local server. A caller that knows a model whose whole name is the actor
/// reads that model first, as [`Catalog`], the names of a local model and the maker of an act in
/// the view do.
pub fn leveled(actor: &str) -> (&str, Option<&str>) {
  match actor.rsplit_once('/') {
    Some((model, level)) if LEVELS.contains(&level) => (model, Some(level)),
    _ => (actor, None),
  }
}

/// The level of an actor that names none.
pub const LEVEL: &str = "high";

/// The doctrine of furb, which says how a model works in furb and holds no law: `DOCTRINE.md` at the root of the
/// repository. A chain reads it as a file, in the first turn of its actor, at the path that [`doctrine`] gives.
const DOCTRINE: &str = include_str!("../../../DOCTRINE.md");

/// The path of the doctrine that a chain in a directory reads: `.furb/DOCTRINE.md` of that
/// directory when it holds one, as a doctrine of the project; else, in dev mode, the `DOCTRINE.md`
/// of the checkout that [`developed`] gives; else the official copy, `.furb/DOCTRINE.md` in the
/// home, which it writes from [`DOCTRINE`] when that file holds another text. It gives none when no
/// home stands or the official copy cannot be written.
pub fn doctrine(directory: &Path) -> Option<PathBuf> {
  let dev = developed(directory, Path::new(env!("CARGO_MANIFEST_DIR")));
  doctrine_in(directory, dev.as_deref(), env::home_dir().as_deref())
}

/// The checkout of dev mode, none when furb was built outside git: the checkout that holds the
/// directory when it shares the repository of the build, as another worktree of it, else the
/// checkout of the build. A life then reads the doctrine of the tree that it works in, and a
/// handover to a build of another worktree never moves it.
fn developed(directory: &Path, built: &Path) -> Option<PathBuf> {
  let repository = shared(built)?;
  let own = directory.ancestors().find(|one| one.join(".git").exists());
  Some(own.filter(|one| shared(one).as_ref() == Some(&repository)).unwrap_or(built).to_path_buf())
}

/// The folder of git that each worktree of the repository of a checkout shares, as the common dir
/// of git, read from the files of git.
fn shared(checkout: &Path) -> Option<PathBuf> {
  let git = checkout.join(".git");
  if git.is_dir() {
    return fs::canonicalize(git).ok();
  }
  let own = checkout.join(fs::read_to_string(&git).ok()?.strip_prefix("gitdir:")?.trim());
  let common = fs::read_to_string(own.join("commondir"))
    .map_or_else(|_| own.clone(), |one| own.join(one.trim()));
  fs::canonicalize(common).ok()
}

/// Where the doctrine of a directory stands.
enum Place {
  /// A file that a chain reads as it is: the doctrine of the project or the checkout of dev mode.
  Held(PathBuf),
  /// The official copy in the home, which stands only once [`write_official`] has written it.
  Official(PathBuf),
}

/// Where the doctrine stands for the directory, the checkout of dev mode and the home.
/// It writes nothing.
fn doctrine_place(directory: &Path, checkout: Option<&Path>, home: Option<&Path>) -> Option<Place> {
  let project = directory.join(".furb").join("DOCTRINE.md");
  if project.is_file() {
    return Some(Place::Held(project));
  }
  if let Some(dev) = checkout.map(|one| one.join("DOCTRINE.md")).filter(|one| one.is_file()) {
    return Some(Place::Held(dev));
  }
  Some(Place::Official(home?.join(".furb").join("DOCTRINE.md")))
}

/// The official copy of the doctrine, written from [`DOCTRINE`] when that file holds another text.
fn write_official(official: &Path) -> Option<()> {
  if fs::read_to_string(official).ok().as_deref() != Some(DOCTRINE) {
    disk::write(official, DOCTRINE.as_bytes(), Access::Shared).ok()?;
  }
  Some(())
}

/// The path that [`doctrine`] gives, from the directory, the checkout of dev mode and the home.
fn doctrine_in(directory: &Path, checkout: Option<&Path>, home: Option<&Path>) -> Option<PathBuf> {
  match doctrine_place(directory, checkout, home)? {
    Place::Held(path) => Some(path),
    Place::Official(path) => write_official(&path).map(|()| path),
  }
}

/// The snapshot of the catalog that the crate carries.
const SNAPSHOT: &str = include_str!("catalog.json");

/// One provider of the snapshot: the client of rig that asks it, the names of its credential, those whose credential
/// goes as a bearer, its address, the names of the environment that a place of an address reads before its own, and
/// its models.
#[derive(Clone, Deserialize)]
pub(super) struct Listed {
  rig: Client,
  env: Vec<String>,
  #[serde(default)]
  bearer: Vec<String>,
  #[serde(default)]
  api: Option<String>,
  #[serde(default)]
  aliases: HashMap<String, String>,
  models: IndexMap<String, Listing>,
  #[serde(skip)]
  key: Option<String>,
  /// Whether a config named the address, which then reaches each client in place of its own.
  #[serde(skip)]
  named: bool,
}

/// One provider as the cache holds it, which is the catalog of models.dev whole: its models alone count.
#[derive(Deserialize)]
struct Cached {
  #[serde(default)]
  models: IndexMap<String, Listing>,
}

/// One model of the catalog, in the words of models.dev: `provider` names the package and the address of a model
/// that its provider serves apart.
#[derive(Clone, Deserialize, Default)]
#[serde(default)]
struct Listing {
  /// The class that the snapshot gives the model.
  class: Option<Class>,
  reasoning: bool,
  reasoning_options: Vec<Reasoning>,
  limit: Limit,
  cost: Option<Cost>,
  modalities: Modalities,
  status: Option<String>,
  last_updated: Option<String>,
  provider: Option<Own>,
  /// The levels of effort that the settings give a model of the protocol `chat`, which it takes as a model of a local
  /// server takes them.
  #[serde(skip)]
  levels: Option<Vec<String>>,
}

/// The package that asks a model apart from its provider, the address it asks, and the shape of its request.
#[derive(Clone, Deserialize, Default)]
#[serde(default)]
struct Own {
  npm: String,
  api: Option<String>,
  shape: Option<String>,
}

#[derive(Clone, Deserialize, Default)]
#[serde(default)]
struct Reasoning {
  r#type: String,
  values: Vec<String>,
}

#[derive(Clone, Deserialize, Default)]
#[serde(default)]
struct Limit {
  context: u64,
  output: u64,
}

#[derive(Deserialize, Default, Clone, Copy)]
#[serde(default)]
struct Cost {
  input: f64,
  output: f64,
  cache_read: f64,
  cache_write: f64,
}

impl Cost {
  /// The four prices, in the order of [`Model::priced`].
  fn prices(self) -> [f64; 4] {
    [self.input, self.output, self.cache_read, self.cache_write]
  }
}

#[derive(Clone, Deserialize, Default)]
#[serde(default)]
struct Modalities {
  input: Vec<String>,
  output: Vec<String>,
}

/// How a provider reads an effort: the words of its request that think, and whether it can turn thought off. A
/// provider of the silent dialect reads no effort.
#[derive(Clone, Copy, PartialEq)]
enum Dialect {
  Anthropic,
  Responses,
  Gemini,
  OpenRouter,
  Chat,
  Pi,
  Silent,
}

/// A model, and whether the catalog offers it.
struct Offer {
  model: Model,
  offered: bool,
}

impl Offer {
  fn new(model: Model, offered: bool) -> Self {
    Self { model, offered }
  }
}

/// A provider, with the names of its credential and whether the settings enable it.
struct Entry {
  name: String,
  env: Vec<String>,
  enabled: bool,
}

/// The settings of a provider that a true or a false is given over: an object keeps its fields and
/// takes the flag as its field `enabled`, so a provider that is off keeps its settings, which each
/// writer of the configs keeps.
pub(crate) fn switched(settings: &mut Map<String, Value>, on: bool) {
  settings.insert("enabled".to_owned(), Value::Bool(on));
}

/// The models this machine can ask, each with whether the catalog offers it: those of the claude command line and of
/// the network, the local server that the environment names, which holds what it listed, and the most tokens of
/// thought of a model in one turn that the environment gives as `MAX_THINKING_TOKENS`.
pub struct Catalog {
  models: Vec<Offer>,
  providers: Vec<Entry>,
  local: Option<Arc<Server>>,
  thinking: Option<String>,
  /// The claude command line that the catalog found, which a first run asks whether it is signed in.
  claude: Option<Claude>,
}

/// What this machine offers through each way to a model, as a first run checks it: the claude command line and
/// whether it is signed in, each configured provider, and the local server that the environment names.
pub struct Setup {
  pub claude: bool,
  /// Whether the claude command line is signed in, which is false when the catalog found none.
  pub signed: bool,
  pub providers: Vec<Ready>,
  pub local: Option<Local>,
}

/// A provider as a first run checks it: its name, the names of its credential, whether the settings enable it, and
/// how many of its models the catalog offers.
pub struct Ready {
  pub provider: String,
  pub env: Vec<String>,
  pub offered: usize,
  /// Whether the provider settings enable this provider.
  pub enabled: bool,
}

/// The local server that the environment names, as a first run checks it: its address, how many models for chat the
/// catalog offers of it, and why it listed none, when it did not answer.
pub struct Local {
  pub address: String,
  pub offered: usize,
  pub failed: Option<String>,
}

impl Catalog {
  /// The catalog of this machine: the snapshot, with the models the cache holds of its providers,
  /// the claude command line when it finds one, the one at a path in the place of the one of this
  /// machine when a path is given, so a life that names its command line asks no other, and the
  /// local server that the environment of the process names, one for the process, so what it
  /// listed holds for every catalog after. A cache a day old is refreshed in the background, for
  /// the next life, when the host has called [`keep_fresh`].
  /// It gives why the system gave it no runtime to wait on.
  pub fn load(bin: Option<PathBuf>) -> io::Result<Self> {
    blocking(Self::loaded(bin))
  }

  /// The catalog of this machine, as [`Catalog::load`] gives it, for a caller that awaits.
  pub async fn loaded(bin: Option<PathBuf>) -> Self {
    static SERVER: OnceLock<Option<Arc<Server>>> = OnceLock::new();
    let env = |name: &str| env::var(name).ok();
    let server = SERVER.get_or_init(|| Server::named(env).map(Arc::new)).clone();
    let cached = cache().map(|at| at.join(update::MODELS));
    let listed = listed(cached.as_ref());
    let claude = match bin.map(|bin| Claude::with(Some(bin), None)).or_else(Claude::found) {
      Some(claude) => {
        let models = claude.models().await;
        Some((claude, models))
      }
      None => None,
    };
    let mut catalog = Self::of(&listed, claude, server, env);
    catalog.providers.push(Entry {
      name: super::codex::NAME.to_owned(),
      env: Vec::new(),
      enabled: false,
    });
    catalog
  }

  /// The catalog with the claude command line at a path, or the one of this machine when only a stall is given, which
  /// it offers, and whose turn may go with no progress for the stall; and the catalog as it stands when neither is
  /// given, or when it finds no program.
  /// It gives why the system gave it no runtime to wait on.
  pub fn claude(self, bin: Option<PathBuf>, stall: Option<Duration>) -> io::Result<Self> {
    blocking(self.discovered(bin, stall))
  }

  /// The catalog with the claude command line, as [`Catalog::claude`] gives it, for a caller that
  /// awaits.
  pub async fn discovered(self, bin: Option<PathBuf>, stall: Option<Duration>) -> Self {
    let Some(bin) = bin.or_else(|| stall.and_then(|_| claude::located())) else { return self };
    let claude = Claude::with(Some(bin), stall);
    let found = Some(claude.clone());
    let prefix = format!("{}:", claude::CLAUDE);
    let network = self.models.into_iter().filter(|one| !one.model.name.starts_with(&prefix));
    let mut models: Vec<_> =
      claude.models().await.into_iter().map(|model| Offer::new(model, true)).collect();
    models.extend(network);
    Self { models, claude: found, ..self }
  }

  /// The catalog of the claude command line, which it offers when it found the program, of these providers, each model
  /// of which it offers when the environment holds its credential and each name its address holds a place for, and of
  /// a local server, which it asks when it needs its models.
  pub(super) fn of(
    listed: &IndexMap<String, Listed>,
    claude: Option<(Claude, Vec<Model>)>,
    local: Option<Arc<Server>>,
    env: impl Fn(&str) -> Option<String>,
  ) -> Self {
    let env = |name: &str| env(name).filter(|one| !one.is_empty());
    let found = claude.is_some();
    let (kept, claude) = match claude {
      Some((claude, models)) => (Some(claude), models),
      None => (None, Claude::with(None, None).fixed()),
    };
    let mut models: Vec<_> = claude.into_iter().map(|model| Offer::new(model, found)).collect();
    let mut providers = Vec::new();
    for (provider, one) in listed {
      providers.push(Entry { name: provider.clone(), env: one.env.clone(), enabled: true });
      let credential = one.credential(&env);
      for (id, listing) in &one.models {
        let Some(client) = listing.client(one.rig).filter(|_| listing.kept()) else { continue };
        let reach = credential.clone().and_then(|key| one.reach(id, listing, client, key, &env));
        let offered = reach.is_ok();
        models.push(Offer::new(model(provider, id, listing, client, reach), offered));
      }
    }
    Self { models, providers, local, thinking: env(super::ENV_THINKING), claude: kept }
  }

  /// What a first run checks: the claude command line, each provider of the network, and the local server, which it
  /// asks for what it lists.
  /// It gives why the system gave it no runtime to wait on.
  pub fn setup(&self) -> io::Result<Setup> {
    blocking(self.checked())
  }

  /// What a first run checks, as [`Catalog::setup`] gives it, for a caller that awaits.
  async fn checked(&self) -> Setup {
    let offered = |provider: &str| {
      let of = |model: &Model| model.name.split_once(':').is_some_and(|(one, _)| one == provider);
      self.models.iter().filter(|one| one.offered && of(&one.model)).count()
    };
    let providers = self.providers.iter();
    let signed = match &self.claude {
      Some(claude) => claude.signed().await,
      None => false,
    };
    let local = match &self.local {
      Some(server) => {
        let heard = server.heard(None).await;
        let offered = heard.models.len();
        Some(Local { address: server.root.clone(), offered, failed: heard.failed })
      }
      None => None,
    };
    Setup {
      claude: offered(claude::CLAUDE) > 0,
      signed,
      providers: providers
        .map(|one| Ready {
          provider: one.name.clone(),
          env: one.env.clone(),
          offered: offered(&one.name),
          enabled: one.enabled,
        })
        .collect(),
      local,
    }
  }

  /// What the local server lists, for the name that the catalog wants of it, if any; and nothing when the environment
  /// names no server.
  async fn heard(&self, wanted: Option<&str>) -> Option<Heard> {
    match &self.local {
      Some(server) => Some(server.heard(wanted).await),
      None => None,
    }
  }

  /// Every model the catalog offers, by its name: those of the claude command line, then those of the network, then
  /// those of the local server, so the first is the default actor.
  /// It gives why the system gave it no runtime to wait on.
  pub fn offered(&self) -> io::Result<Vec<Model>> {
    blocking(self.offers())
  }

  /// Every model the catalog offers, as [`Catalog::offered`] gives them, for a caller that awaits.
  pub async fn offers(&self) -> Vec<Model> {
    let offered = self.models.iter().filter(|one| one.offered).map(|one| one.model.clone());
    let served = self.heard(None).await.into_iter().flat_map(|heard| heard.models);
    offered.chain(served).collect()
  }

  /// The model a name names: its name, `provider:id`, or an id that one model alone holds, among the models of the
  /// claude command line and of the network, and then, for a name of the provider local or of a provider that the
  /// catalog does not know, among those of the local server.
  /// It gives why the system gave it no runtime to wait on.
  pub fn find(&self, name: &str) -> io::Result<Option<Model>> {
    blocking(self.seek(name))
  }

  /// The model a name names, as [`Catalog::find`] gives it, for a caller that awaits.
  pub async fn seek(&self, name: &str) -> Option<Model> {
    match named(&self.known(), name) {
      Some(model) => Some(model.clone()),
      None => self.served(name).await,
    }
  }

  /// The models of the claude command line and of the network.
  fn known(&self) -> Vec<&Model> {
    self.models.iter().map(|one| &one.model).collect()
  }

  /// Whether the local server may hold a model of a name: a name of the provider local, or of a provider that the
  /// catalog does not know.
  fn asks(&self, name: &str) -> bool {
    let Some((provider, _)) = name.split_once(':') else { return false };
    let known = |model: &&Model| model.name.split_once(':').is_some_and(|(one, _)| one == provider);
    provider == LOCAL || !self.known().iter().any(known)
  }

  /// The model of the local server that a name with a colon names: among what the server listed, which the catalog
  /// asks the server for only when the server may hold it, and among what it listed already for any other name, as an
  /// id of Ollama whose part before its colon is the name of a provider of the network.
  async fn served(&self, name: &str) -> Option<Model> {
    let server = self.local.as_ref().filter(|_| name.contains(':'))?;
    let heard = if self.asks(name) { server.heard(Some(name)).await } else { server.held() };
    named(&heard.models.iter().collect::<Vec<_>>(), name).cloned()
  }

  /// The model and the level an actor names: a model alone, or a model and a level after a slash, among the models of
  /// the claude command line and of the network first, and then among those of the local server.
  async fn actor<'a>(&self, actor: &'a str) -> Option<(Model, Option<&'a str>)> {
    let (name, level) = leveled(actor);
    {
      let known = self.known();
      if let Some(model) = named(&known, actor) {
        return Some((model.clone(), None));
      }
      if level.is_some()
        && let Some(model) = named(&known, name)
      {
        return Some((model.clone(), level));
      }
    }
    if let Some(model) = self.served(actor).await {
      return Some((model, None));
    }
    let level = level?;
    Some((self.served(name).await?, Some(level)))
  }

  /// What the catalog still holds of the roster and the actor that a host names, as [`Kept`] says.
  /// A name that no model of the catalog answers to is dropped from the roster and from the actor,
  /// and named in `left`, in the order the host named them, each once.
  /// It gives why the system gave it no runtime to wait on.
  pub fn keep(&self, names: Option<&[String]>, actor: Option<&str>) -> io::Result<Kept> {
    blocking(self.keeping(names, actor))
  }

  /// What the catalog still holds of a roster and an actor, as [`Catalog::keep`] gives it, for a
  /// caller that awaits.
  pub async fn keeping(&self, names: Option<&[String]>, actor: Option<&str>) -> Kept {
    let (mut found, mut left) = (Vec::new(), Vec::new());
    for name in names.unwrap_or_default() {
      if self.seek(name).await.is_some() {
        found.push(name.clone());
      } else {
        left.push(name.clone());
      }
    }
    let held = match actor {
      Some(name) if self.actor(name).await.is_some() => Some(name),
      _ => None,
    };
    let gone = actor.filter(|_| held.is_none()).map(str::to_owned);
    if let Some(name) = gone
      && !left.contains(&name)
    {
      left.push(name);
    }
    Kept { names: names.map(|_| found), actor: held.map(str::to_owned), left }
  }

  /// The models of a roster, and its default actor: the model of the actor first, then the models the host names, or,
  /// when the host names no roster, every model the catalog offers, in the order of [`Catalog::offered`], whose first
  /// stands for the actor when there is no actor. The actor is named as the catalog names its model, at its level as
  /// [`Model::at`] moves it.
  pub fn roster(
    &self,
    names: Option<&[String]>,
    actor: Option<&str>,
  ) -> Result<(Vec<Model>, Option<String>), Unknown> {
    blocking(self.rostered(names, actor))?
  }

  /// The models of a roster and its default actor, as [`Catalog::roster`] gives them, for a caller
  /// that awaits.
  pub async fn rostered(
    &self,
    names: Option<&[String]>,
    actor: Option<&str>,
  ) -> Result<(Vec<Model>, Option<String>), Unknown> {
    let mut models = Vec::new();
    match names {
      Some(names) => {
        for name in names {
          match self.seek(name).await {
            Some(model) => models.push(model),
            None => return Err(self.unknown(name).await),
          }
        }
      }
      None => models = self.offers().await,
    }
    let actor = match actor {
      Some(actor) => {
        let Some((model, level)) = self.actor(actor).await else {
          return Err(self.unknown(actor).await);
        };
        let leveled = model.at(level);
        models.insert(0, model);
        Some(leveled)
      }
      None => None,
    };
    let mut seen = HashSet::new();
    models.retain(|model| seen.insert(model.name.clone()));
    Ok((models, actor))
  }

  /// Why a name is no model of the catalog: no local server is named, or what the local server says
  /// of it.
  async fn unknown(&self, name: &str) -> Unknown {
    let unnamed = self.local.is_none() && name.starts_with(&format!("{LOCAL}:"));
    let mut why = unnamed.then(|| format!("no local server is named: set {ENV_URL}"));
    if why.is_none() && self.asks(name) {
      why = self.heard(Some(name)).await.and_then(|heard| heard.why(name).map(str::to_owned));
    }
    let name = name.to_owned();
    match why {
      Some(why) => Unknown::Why { name, why },
      None => Unknown::Name { name },
    }
  }

  /// The provider of the roster that the catalog keeps of what a host named, on a directory, with
  /// the default actor of the roster, whose models a function of the host answers in place of the
  /// models when it gives one, and whose model thinks at most the tokens in one turn that the
  /// environment gives, else the config of the project in the directory, else 32768.
  pub fn provider(
    &self,
    directory: impl Into<String>,
    kept: &Kept,
    host: Option<Hosted>,
  ) -> Result<Provider, Unknown> {
    blocking(self.provided(directory.into(), kept, host))?
  }

  /// The provider of a roster, as [`Catalog::provider`] gives it, for a caller that awaits.
  pub async fn provided(
    &self,
    directory: String,
    kept: &Kept,
    host: Option<Hosted>,
  ) -> Result<Provider, Unknown> {
    let (models, actor) = self.rostered(kept.names.as_deref(), kept.actor.as_deref()).await?;
    let models = match host {
      Some(host) => models.into_iter().map(|model| model.hosted(Arc::clone(&host))).collect(),
      None => models,
    };
    let thinking = super::thinking(self.thinking.as_deref(), Path::new(&directory));
    Ok(Provider::new(directory, models).actor(actor).thinking(thinking))
  }
}

/// The one door to the catalog for a caller off the runtime of the ears, as the boot of a life
/// on its blocking thread and the doors of the bindings are: it waits there for a question of
/// the catalog that awaits, or gives why the system gave it no runtime. It panics on a thread of
/// that runtime, so an ear awaits the question itself.
#[expect(
  clippy::disallowed_methods,
  reason = "debt: the one bridge from the sync doors of the bindings and of the boot of a life to the catalog that \
            awaits, until the design of the host (#983) makes those doors async"
)]
pub(crate) fn blocking<T>(work: impl Future<Output = T>) -> io::Result<T> {
  Ok(ear::runtime()?.block_on(work))
}

/// The roster and the actor that a catalog still holds of what a host named, and the names that
/// left it. A roster that the host did not name stays unnamed. An actor that left is none, which
/// gives the first model of the roster.
pub struct Kept {
  pub names: Option<Vec<String>>,
  pub actor: Option<String>,
  pub left: Vec<String>,
}

/// Why a name is no model of the catalog: the reason that its server gives, none to give, or why
/// the catalog could not be read.
#[derive(Debug, thiserror::Error)]
pub enum Unknown {
  #[error("No model can be read: {0}.")]
  Unread(#[from] io::Error),
  #[error("No model is {name}: {why}.")]
  Why { name: String, why: String },
  #[error("No model is {name}. Name one as provider:id.")]
  Name { name: String },
}

/// The model that a name names among these models: the one of that name, or the one model of that id.
fn named<'a>(models: &[&'a Model], name: &str) -> Option<&'a Model> {
  if let Some(model) = models.iter().find(|model| model.name == name) {
    return Some(model);
  }
  let mut found =
    models.iter().filter(|model| model.name.split_once(':').is_some_and(|(_, id)| id == name));
  match (found.next(), found.next()) {
    (Some(model), None) => Some(model),
    _ => None,
  }
}

/// The level of these efforts nearest a level: the level itself when a model takes it, the next one up that it
/// takes, or the next one down; and nothing for a model that takes no effort.
pub fn clamp<'a>(efforts: &[&'a str], level: &str) -> Option<&'a str> {
  if let Some(found) = efforts.iter().find(|one| **one == level) {
    return Some(found);
  }
  let Some(at) = LEVELS.iter().position(|one| *one == level) else {
    return efforts.first().copied();
  };
  let mut near = LEVELS.iter().skip(at).chain(LEVELS.iter().take(at).rev());
  near.find_map(|one| efforts.iter().find(|taken| *taken == one).copied())
}

impl Listing {
  /// Whether the catalog keeps a model: one that reads and writes text, and is not deprecated.
  fn kept(&self) -> bool {
    let text = |sides: &[String]| sides.iter().any(|one| one == "text");
    self.status.as_deref() != Some("deprecated")
      && text(&self.modalities.input)
      && text(&self.modalities.output)
  }

  /// The client of rig that asks the model where its provider stands: the client of its provider, or that of its own
  /// package; and none for a package that no client of rig serves there. The gateway of Cloudflare asks every model
  /// itself.
  fn client(&self, provider: Client) -> Option<Client> {
    let Some(own) = &self.provider else { return Some(provider) };
    match (provider, own.npm.as_str()) {
      (Client::Gateway, _) => Some(Client::Gateway),
      (Client::Bedrock | Client::Vertex, _) => None,
      _ if own.shape.as_deref() == Some("completions") => None,
      (_, "@ai-sdk/anthropic") => Some(Client::Anthropic),
      (_, "@ai-sdk/openai") => Some(Client::Openai),
      (_, "@ai-sdk/openai-compatible") => Some(Client::Chat),
      _ => None,
    }
  }

  /// Whether its options of reasoning hold one of this type.
  fn reasons(&self, kind: &str) -> bool {
    self.reasoning && self.reasoning_options.iter().any(|one| one.r#type == kind)
  }

  /// The levels the model takes by their names, `none` being `off`.
  fn named(&self) -> Vec<&'static str> {
    let words =
      self.reasoning_options.iter().filter(|one| self.reasoning && one.r#type == "effort");
    let words: Vec<&str> = words
      .flat_map(|one| &one.values)
      .map(|word| if word == "none" { "off" } else { word })
      .collect();
    LEVELS.into_iter().filter(|level| words.contains(level)).collect()
  }

  /// The efforts it takes, each with the settings that a provider of this dialect reads it by. The levels are those
  /// the model names; a model that counts its thought by a budget takes the levels of a budget where the provider
  /// reads a budget; and a model that can think or not takes `off` too where the provider can turn thought off.
  fn efforts(&self, dialect: Dialect) -> Vec<(String, Map<String, Value>)> {
    if dialect == Dialect::Silent {
      return Vec::new();
    }
    let named = self.named();
    let budgets = matches!(dialect, Dialect::Anthropic | Dialect::Gemini | Dialect::OpenRouter)
      && self.reasons("budget_tokens");
    let quiets = matches!(dialect, Dialect::Anthropic | Dialect::OpenRouter)
      && (self.reasons("toggle") || budgets)
      && (budgets || !named.is_empty());
    let taken = LEVELS.into_iter().filter(|level| {
      named.contains(level)
        || (named.is_empty() && budgets && ["minimal", "low", "medium", "high"].contains(level))
        || (*level == "off" && quiets)
    });
    let each = taken.map(|level| (level, self.settings(dialect, level, named.contains(&level))));
    each.map(|(level, settings)| (level.to_owned(), settings)).collect()
  }

  /// The settings of a request that make the model think at a level, in the words of a dialect: `named` when the
  /// model takes the level by its name, and by a budget of thought otherwise.
  fn settings(&self, dialect: Dialect, level: &str, named: bool) -> Map<String, Value> {
    let word = if level == "off" { "none" } else { level };
    let thought = json!({"type": "enabled", "budget_tokens": budget(level)});
    let settings = match dialect {
      Dialect::Anthropic if level == "off" && self.reasons("toggle") => {
        json!({"thinking": {"type": "disabled"}})
      }
      Dialect::Anthropic | Dialect::Pi if level == "off" => json!({}),
      Dialect::Anthropic if named && self.reasons("budget_tokens") => {
        json!({"output_config": {"effort": level}, "thinking": thought})
      }
      Dialect::Anthropic if named => {
        json!({"output_config": {"effort": level}, "thinking": {"type": "adaptive"}})
      }
      Dialect::Anthropic => json!({"thinking": thought}),
      Dialect::Responses => json!({"reasoning": {"effort": word}}),
      Dialect::Gemini => {
        let config = if named {
          json!({"thinkingLevel": level, "includeThoughts": true})
        } else {
          json!({"thinkingBudget": budget(level), "includeThoughts": true})
        };
        json!({"generationConfig": {"thinkingConfig": config}})
      }
      Dialect::OpenRouter if named => json!({"reasoning": {"effort": word}}),
      Dialect::OpenRouter if level == "off" => json!({"reasoning": {"enabled": false}}),
      Dialect::OpenRouter => json!({"reasoning": {"max_tokens": budget(level)}}),
      Dialect::Chat => json!({"reasoning_effort": word}),
      Dialect::Pi => json!({"reasoning": level}),
      Dialect::Silent => json!({}),
    };
    match settings {
      Value::Object(settings) => settings,
      _ => Map::new(),
    }
  }
}

/// The tokens of thought a level spends on a model that counts its thought by a budget: a budget for each level from
/// minimal to high, and the budget of high for a level past it.
fn budget(level: &str) -> u64 {
  match level {
    "minimal" => 1024,
    "low" => 2048,
    "medium" => 8192,
    _ => 16_384,
  }
}

/// The credential of a provider, and whether it goes as a bearer.
#[derive(Clone)]
struct Credential {
  key: String,
  bearer: bool,
}

impl Credential {
  fn bare(key: String) -> Self {
    Self { key, bearer: false }
  }
}

impl Listed {
  /// The credential of the provider and whether it goes as a bearer, or why the environment holds none. The clients
  /// of Amazon and Google read their credentials themselves: those of Google are its key of an API, or its
  /// credentials of an application where its client finds them, under the application data on Windows and under
  /// the home elsewhere.
  fn credential(&self, env: &impl Fn(&str) -> Option<String>) -> Result<Credential, Unreached> {
    if let Some(key) = &self.key {
      return Ok(Credential::bare(key.clone()));
    }
    let named = self.env.iter().find_map(|name| env(name).map(|key| (name, key)));
    let adc = || {
      let (root, gcloud) =
        if cfg!(windows) { ("APPDATA", "gcloud") } else { ("HOME", ".config/gcloud") };
      let root = env(root).map(PathBuf::from);
      root.is_some_and(|root| {
        root.join(gcloud).join("application_default_credentials.json").is_file()
      })
    };
    match (self.rig, named) {
      (Client::Bedrock, Some(_)) => Ok(Credential::bare(String::new())),
      (Client::Vertex, Some(_)) => {
        Ok(Credential::bare(env("GOOGLE_CLOUD_API_KEY").unwrap_or_default()))
      }
      (Client::Vertex, None) if adc() => Ok(Credential::bare(String::new())),
      (_, Some((name, key))) => Ok(Credential { key, bearer: self.bearer.contains(name) }),
      (_, None) => Err(Unreached::NoCredential { env: self.env.clone() }),
    }
  }

  /// Where a model of the provider is asked, with its credential: its address, with each place filled from the
  /// environment, the name that Azure knows it by, and the project and the location of Google; or why the
  /// environment does not say it.
  #[expect(
    clippy::too_many_arguments,
    reason = "where a model is asked takes its id, its listing, its client, the credential of its provider and the environment, each from another part of the catalog"
  )]
  fn reach(
    &self,
    id: &str,
    listing: &Listing,
    client: Client,
    credential: Credential,
    env: &impl Fn(&str) -> Option<String>,
  ) -> Result<Reach, Unreached> {
    let own = listing.provider.as_ref().and_then(|own| own.api.clone());
    let based = env("AZURE_OPENAI_BASE_URL").filter(|_| client == Client::Azure);
    let api = match based {
      Some(base) => Some(
        base.trim_end_matches('/').trim_end_matches("/v1").trim_end_matches("/openai").to_owned(),
      ),
      None => own.or_else(|| self.api.clone()).map(|api| self.filled(&api, env)).transpose()?,
    };
    // Azure knows a model by the name of its deployment, which the map of the environment gives as `id=name`.
    let deployments = env("AZURE_OPENAI_DEPLOYMENT_NAME_MAP").filter(|_| client == Client::Azure);
    let deployed = deployments.unwrap_or_default().split(',').find_map(|one| {
      let (model, name) = one.split_once('=')?;
      (model.trim() == id).then(|| name.trim().to_owned())
    });
    let project = match client {
      Client::Vertex => {
        let project = env("GOOGLE_CLOUD_PROJECT").or_else(|| env("GCLOUD_PROJECT"));
        let project = project.ok_or(Unreached::NoProject)?;
        Some((project, env("GOOGLE_CLOUD_LOCATION").unwrap_or_else(|| "global".to_owned())))
      }
      _ => None,
    };
    let version = env("AZURE_OPENAI_API_VERSION").filter(|_| client == Client::Azure);
    let id = deployed.unwrap_or_else(|| id.to_owned());
    let named = self.named;
    Ok(Reach { key: credential.key, bearer: credential.bearer, api, named, id, version, project })
  }

  /// An address with each place `${NAME}` filled from the environment, which reads the name of pi-ai for the place
  /// before the name itself; or the first name that the environment does not hold. Each place is filled once, after
  /// the value of the place before it, so a value that names a place stands as it is.
  fn filled(&self, api: &str, env: &impl Fn(&str) -> Option<String>) -> Result<String, Unreached> {
    let (mut filled, mut from) = (api.to_owned(), 0);
    while let Some(at) = filled.get(from..).and_then(|rest| rest.find("${")).map(|at| from + at) {
      let Some(end) = filled.get(at..).and_then(|rest| rest.find('}')).map(|end| at + end) else {
        break;
      };
      let name = filled.get(at + 2..end).unwrap_or_default().to_owned();
      let value = self.aliases.get(&name).and_then(|alias| env(alias)).or_else(|| env(&name));
      let value = value.ok_or_else(|| Unreached::Unfilled { name: name.clone() })?;
      filled.replace_range(at..=end, &value);
      from = at + value.len();
    }
    Ok(filled)
  }
}

impl Client {
  /// How the provider of this client reads an effort for a model: the models of Anthropic on Amazon read it as
  /// Anthropic does, and GitHub Copilot and the other models of Amazon read none.
  fn dialect(self, id: &str) -> Dialect {
    match self {
      Self::Anthropic => Dialect::Anthropic,
      Self::Bedrock if id.contains("anthropic.") => Dialect::Anthropic,
      Self::Openai | Self::Xai => Dialect::Responses,
      Self::Gemini | Self::Vertex => Dialect::Gemini,
      Self::Openrouter => Dialect::OpenRouter,
      Self::Pi => Dialect::Pi,
      Self::Bedrock | Self::Copilot => Dialect::Silent,
      _ => Dialect::Chat,
    }
  }
}

/// A model of a provider of the network. A model of Anthropic, of Amazon or of pi-ai counts what it read of the cache
/// apart, and is told the most it writes.
#[expect(
  clippy::too_many_arguments,
  reason = "a model of the network takes its provider, its id, its listing, its client and where it is asked, each from another part of the catalog"
)]
fn model(
  provider: &str,
  id: &str,
  listing: &Listing,
  client: Client,
  reach: Result<Reach, Unreached>,
) -> Model {
  let dialect = client.dialect(id);
  let mut model = reached(format!("{provider}:{id}"), listing.limit.context, client, reach);
  model.efforts = listing.efforts(dialect);
  // A model of the settings with efforts takes them as a model of a local server does, and one that takes `off` is cut
  // at the most tokens of thought of a turn and asked again with its thought off.
  if let (Some(levels), Dialect::Chat) = (&listing.levels, dialect) {
    let mut each = local::efforts();
    each.retain(|(level, _)| levels.contains(level));
    model.efforts = each;
    if levels.iter().any(|one| one == "off") {
      model.thought = Some(super::Thought::Off(local::silenced()));
    }
  }
  model.images = listing.modalities.input.iter().any(|one| one == "image");
  model.price = listing.cost.map(Cost::prices);
  if let Some(class) = listing.class {
    model = model.classed(class);
  }
  model.apart = matches!(client, Client::Anthropic | Client::Bedrock | Client::Pi);
  let told = matches!(client, Client::Anthropic | Client::Bedrock) && listing.limit.output > 0;
  model.tokens = told.then_some(listing.limit.output);
  match client {
    Client::Pi => model.conversation("sessionId"),
    _ => model,
  }
}

/// A model under a name, with the window it reads, whose client is made when it is first asked, or why it cannot be.
pub(super) fn reached(
  name: String,
  window: u64,
  client: Client,
  reach: Result<Reach, Unreached>,
) -> Model {
  let made: Arc<OnceLock<Result<Streams, clients::Error>>> = Arc::default();
  let search = reach.as_ref().ok().and_then(|one| search::native(client, one));
  let model = Model::lazy(name, window, move || {
    let got = made.get_or_init(|| {
      let reach = reach.clone().map_err(clients::Error::Unreached)?;
      client.streams(&reach)
    });
    got.clone().map_err(|no| CompletionError::ProviderError(no.to_string()))
  });
  match search {
    Some(search) => model.searches(search),
    None => model,
  }
}

/// The providers of the snapshot, with the models of each that the caches hold, read again by each catalog so that a
/// life which stands again sees an update. The parse of the caches stays while both files hold the same text, since
/// the cache of models.dev is several megabytes and a catalog is made at each stand, each setup and each query. The
/// cache of models.dev is refreshed in the background when it is a day old and the host called
/// [`keep_fresh`].
fn listed(cached: Option<&PathBuf>) -> Arc<IndexMap<String, Listed>> {
  type Kept = (Option<String>, Option<String>, Arc<IndexMap<String, Listed>>);
  static KEPT: OnceLock<Mutex<HashMap<Option<PathBuf>, Kept>>> = OnceLock::new();
  if let Some(at) = cached {
    update::background(at);
  }
  let text = cached.and_then(|at| fs::read_to_string(at).ok());
  let pi = cached.and_then(|at| fs::read_to_string(at.with_file_name(update::PI)).ok());
  let mut kept = KEPT.get_or_init(Default::default).lock().unwrap_or_else(PoisonError::into_inner);
  match kept.get(&cached.cloned()) {
    Some((was, was_pi, made)) if *was == text && *was_pi == pi => return Arc::clone(made),
    _ => {}
  }
  let mut made = parsed(SNAPSHOT, text.as_deref());
  update::applied(&mut made, pi.as_deref());
  let made = Arc::new(made);
  kept.insert(cached.cloned(), (text, pi, Arc::clone(&made)));
  made
}

/// The providers of a snapshot, each with the models of the cache when the cache holds models of it as new as those
/// of the snapshot or newer. The last day that a model of a list changed says how new the list is.
#[expect(
  clippy::expect_used,
  reason = "the snapshot is a file of the build, which each test of `world::offered` parses whole"
)]
pub(super) fn parsed(snapshot: &str, cached: Option<&str>) -> IndexMap<String, Listed> {
  let entries: IndexMap<String, Value> = serde_json::from_str(snapshot)
    .expect("the snapshot of the catalog is the JSON of its providers");
  // A family that a program of its own serves names no client, and gives only the classes of its
  // models.
  let mut listed: IndexMap<String, Listed> = entries
    .into_iter()
    .filter(|(_, one)| one.get("rig").is_some())
    .map(|(name, one)| {
      (name, serde_json::from_value(one).expect("a provider of the snapshot is whole"))
    })
    .collect();
  let cached = cached.and_then(|text| serde_json::from_str::<HashMap<String, Cached>>(text).ok());
  let newest = |models: &IndexMap<String, Listing>| {
    models.values().filter_map(|one| one.last_updated.clone()).max()
  };
  for (provider, one) in cached.into_iter().flatten() {
    let Some(held) = listed.get_mut(&provider) else { continue };
    if !one.models.is_empty() && newest(&one.models) >= newest(&held.models) {
      held.renew(one.models);
    }
  }
  listed
}

impl Listed {
  /// The models of a list in place of those that the provider holds, each with the class that the
  /// provider gave the model of its name, since a list of the network says no class.
  fn renew(&mut self, mut models: IndexMap<String, Listing>) {
    for (id, one) in &mut models {
      one.class = one.class.or_else(|| self.models.get(id).and_then(|was| was.class));
    }
    self.models = models;
  }

  /// The list price of a model of the provider, in the order of [`Model::priced`], and nothing for
  /// a model that it does not list or lists with no price.
  pub(super) fn price(&self, model: &str) -> Option<[f64; 4]> {
    self.models.get(model)?.cost.map(Cost::prices)
  }
}

/// The class that the snapshot gives a model, by the name of a family that a program of its own
/// serves, as `claude-cli` or `codex`, or of a provider, and the name of the model in it, and
/// nothing for a model that it does not list.
pub(super) fn family(name: &str, model: &str) -> Option<Class> {
  snapshot().get(name)?.models.get(model)?.class
}

/// The price that the snapshot gives a model of a provider, in dollars for a million tokens: what
/// it reads fresh, what it writes, what it reads from the cache and what it writes to it.
pub(super) fn priced(name: &str, model: &str) -> Option<[f64; 4]> {
  Some(snapshot().get(name)?.models.get(model)?.cost?.prices())
}

/// The models of each provider and of each family of the snapshot, by its name.
#[expect(
  clippy::expect_used,
  reason = "the snapshot is a file of the build, which each test of `world::offered` parses whole"
)]
fn snapshot() -> &'static HashMap<String, Cached> {
  static PROVIDERS: OnceLock<HashMap<String, Cached>> = OnceLock::new();
  PROVIDERS.get_or_init(|| {
    let entries: HashMap<String, Value> = serde_json::from_str(SNAPSHOT)
      .expect("the snapshot of the catalog is the JSON of its providers");
    entries
      .into_iter()
      .filter_map(|(name, one)| Some((name, serde_json::from_value(one).ok()?)))
      .collect()
  })
}

#[cfg(test)]
#[path = "catalog.test.rs"]
mod test;
