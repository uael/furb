//! The sign-ins of the providers that furb keeps for the user of a machine, outside each project:
//! the account of a `ChatGPT` plan for Codex, and a key of `OpenRouter`. Each runs in the browser
//! and tells each change of its state to each subscriber.

use std::{
  collections::HashMap,
  env, fmt, fs,
  net::TcpListener,
  path::{Path, PathBuf},
  sync::{Mutex, MutexGuard, OnceLock, PoisonError},
  time::{Duration, SystemTime, UNIX_EPOCH},
};

use base64::{Engine as _, engine::general_purpose::URL_SAFE_NO_PAD};
use serde::{Serialize, de};
use std::io;
use tokio::{
  io::{AsyncReadExt, AsyncWriteExt},
  net,
  sync::watch,
  task, time,
};

use super::{codex, openrouter};
use crate::{
  ear::runtime,
  skill::Places,
  world::disk::{self, Access},
};

/// A provider whose models need a sign-in that furb keeps.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Provider {
  /// The models of `OpenAI` on a `ChatGPT` plan, with no key.
  Codex,
  /// The models of `OpenRouter`, on a key that the sign-in gives.
  OpenRouter,
}

impl Provider {
  /// The provider of a name of the catalog, if it has a sign-in.
  pub fn named(name: &str) -> Option<Self> {
    match name {
      codex::NAME => Some(Self::Codex),
      openrouter::NAME => Some(Self::OpenRouter),
      _ => None,
    }
  }

  /// The name of the provider in the catalog.
  pub fn name(self) -> &'static str {
    match self {
      Self::Codex => codex::NAME,
      Self::OpenRouter => openrouter::NAME,
    }
  }

  /// Where the sign-in of the provider runs in the folder of the sign-ins, which keys its flow.
  fn place(self, folder: &Path) -> PathBuf {
    match self {
      Self::Codex => folder.to_path_buf(),
      Self::OpenRouter => folder.join(openrouter::NAME),
    }
  }
}

/// The current state of the sign-in of a provider. This view starts no sign-in and makes no
/// request.
pub fn status(provider: Provider, config: Option<&Path>) -> SignIn {
  let folder = directory(config);
  if let Some(flow) = flows().get(&provider.place(&folder)) {
    let state = flow.state.borrow().clone();
    if !matches!(state, SignIn::Connected | SignIn::Disconnected) {
      return state;
    }
  }
  let settled = match provider {
    Provider::Codex => codex::settled(&folder),
    Provider::OpenRouter => openrouter::held(&folder).is_some(),
  };
  if settled { SignIn::Connected } else { SignIn::Disconnected }
}

/// The state of the sign-in of a provider as it changes: the current state at once, then each
/// change that a writer of the sign-in makes, so a host tells its windows with no poll.
pub fn subscribe(provider: Provider, config: Option<&Path>) -> watch::Receiver<SignIn> {
  let current = status(provider, config);
  let mut all = flows();
  let flow =
    all.entry(provider.place(&directory(config))).or_insert_with(|| fresh(current.clone()));
  // A state that no writer set, as the account that connects or disconnects, is read from the disk.
  flow.state.send_if_modified(|state| {
    let settled = matches!(state, SignIn::Connected | SignIn::Disconnected) && *state != current;
    if settled {
      *state = current;
    }
    settled
  });
  flow.state.subscribe()
}

/// Cancel a sign-in of a provider that has not finished. Saved credentials stay available.
pub fn cancel(provider: Provider, config: Option<&Path>) {
  let all = flows();
  let running = all.get(&provider.place(&directory(config)));
  if let Some(flow) = running.filter(|flow| flow.state.borrow().running()) {
    flow.canceled.send_replace(true);
    flow.state.send_replace(SignIn::Canceled);
  }
}

/// The sign-in of a provider brought up to date with no browser: Codex lists the models of its
/// account again when they are more than five minutes old, and a key of `OpenRouter` needs nothing.
pub fn refresh(provider: Provider, config: Option<&Path>) -> Result<SignIn, AuthError> {
  match provider {
    Provider::Codex => codex::refresh(config),
    Provider::OpenRouter => Ok(status(provider, config)),
  }
}

/// Start a sign-in of a provider in the browser, or connect with one that the folder holds. The
/// browser address is in the state. A sign-in from a `device` gives a code that the person enters
/// on a page in the browser of any device, which only Codex offers.
pub fn begin(provider: Provider, config: Option<&Path>, device: bool) -> Result<SignIn, AuthError> {
  match provider {
    Provider::Codex => codex::begin(config, device),
    Provider::OpenRouter if device => Err(AuthError::NoDevice),
    Provider::OpenRouter => keyed(config),
  }
}

/// The key of each provider that a sign-in holds, by the name of the provider.
pub(crate) fn keys(config: Option<&Path>) -> Vec<(&'static str, String)> {
  openrouter::held(&directory(config)).map(|key| (openrouter::NAME, key)).into_iter().collect()
}

/// The variable of each key that a sign-in holds, which the environment of this process does not
/// set, with the key: the first variable of its provider in the catalog, as a kit reads a key.
pub(crate) fn variables(config: Option<&Path>) -> Vec<(&'static str, String)> {
  let unset = |variable: &&str| !env::var(variable).is_ok_and(|one| !one.is_empty());
  let named = |name: &str| match name {
    openrouter::NAME => Some(openrouter::VARIABLE),
    _ => None,
  };
  keys(config)
    .into_iter()
    .filter_map(|(name, key)| Some((named(name).filter(unset)?, key)))
    .collect()
}

/// A sign-in of `OpenRouter` in the browser of this machine, unless one runs: its page at once,
/// then its callback, then the exchange of its code for a key.
fn keyed(config: Option<&Path>) -> Result<SignIn, AuthError> {
  let folder = directory(config);
  let place = Provider::OpenRouter.place(&folder);
  if let Some(flow) = flows().get(&place).filter(|one| one.state.borrow().running()) {
    return Ok(flow.state.borrow().clone());
  }
  let runtime = runtime().inspect_err(|no| publish(&place, SignIn::Failed(no.to_string())))?;
  let (url, pending) = openrouter::authorize()
    .inspect_err(|failure| publish(&place, SignIn::Failed(failure.to_string())))?;
  let (stop, canceled) = watch::channel(false);
  let status = SignIn::Waiting { url, code: None };
  {
    let mut all = flows();
    let flow = all.entry(place.clone()).or_insert_with(|| fresh(status.clone()));
    flow.canceled = stop;
    flow.state.send_replace(status.clone());
  }
  runtime.spawn(async move {
    let openrouter::Pending { listener, path, verifier } = pending;
    let got = async {
      let code = callback(listener, &path, None, canceled.clone()).await?;
      update(&place, &canceled, SignIn::Connecting);
      openrouter::exchanged(&folder, &code, &verifier).await
    };
    let state = match got.await {
      Ok(()) => SignIn::Connected,
      Err(failure) => SignIn::Failed(failure.to_string()),
    };
    update(&place, &canceled, state);
  });
  Ok(status)
}

/// The state of a sign-in. It shows as the word that the World shows.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub enum SignIn {
  #[default]
  Disconnected,
  /// The browser address to open while the sign-in waits for its callback, and the code to enter
  /// there for a sign-in from a device.
  Waiting {
    url: String,
    code: Option<String>,
  },
  Connecting,
  Connected,
  NeedsLogin(String),
  Failed(String),
  Canceled,
}

impl SignIn {
  /// The word of the state, as the World shows it.
  pub fn state(&self) -> &'static str {
    match self {
      Self::Disconnected => "disconnected",
      Self::Waiting { .. } => "waiting",
      Self::Connecting => "connecting",
      Self::Connected => "connected",
      Self::NeedsLogin(_) => "needs-login",
      Self::Failed(_) => "failed",
      Self::Canceled => "canceled",
    }
  }

  /// The browser address, while the sign-in waits.
  pub fn url(&self) -> Option<&str> {
    match self {
      Self::Waiting { url, .. } => Some(url),
      _ => None,
    }
  }

  /// The code to enter on the page of the address, while a sign-in from a device waits.
  pub fn code(&self) -> Option<&str> {
    match self {
      Self::Waiting { code, .. } => code.as_deref(),
      _ => None,
    }
  }

  /// What to tell the operator when the sign-in needs him or failed.
  pub fn message(&self) -> Option<&str> {
    match self {
      Self::NeedsLogin(message) | Self::Failed(message) => Some(message),
      _ => None,
    }
  }

  /// Whether a browser sign-in or a connection runs now.
  pub(super) fn running(&self) -> bool {
    matches!(self, Self::Waiting { .. } | Self::Connecting)
  }
}

impl fmt::Display for SignIn {
  fn fmt(&self, formatter: &mut fmt::Formatter<'_>) -> fmt::Result {
    formatter.write_str(self.state())
  }
}

/// Why a sign-in, a refresh or a listing of models did not go.
#[derive(Debug, thiserror::Error)]
pub enum AuthError {
  #[error("The credential has no directory")]
  NoDirectory,
  #[error("{0}")]
  Io(#[from] io::Error),
  #[error("{0}")]
  Json(#[from] serde_json::Error),
  #[error("{0}")]
  Random(#[from] getrandom::Error),
  #[error("{0}")]
  Write(#[from] disk::Error),
  #[error("{0}")]
  Task(#[from] task::JoinError),
  #[error("{0}")]
  Url(#[from] url::ParseError),
  #[error("{0}")]
  Request(#[from] reqwest::Error),
  #[error("Sign in to codex from Providers")]
  SignInNeeded,
  #[error("Sign in to codex again")]
  SignInAgain,
  #[error("OpenAI did not return a ChatGPT account")]
  NoAccount,
  #[error("OpenAI did not return a refresh credential. Sign in again.")]
  NoRefresh,
  #[error("OpenAI sign-in failed (HTTP {status}). {}", advice(*.status))]
  Rejected { status: u16 },
  #[error("OpenAI returned an invalid sign-in response")]
  InvalidToken(#[source] serde_json::Error),
  #[error("OpenAI could not list this account's models (HTTP {status}).")]
  ListRefused { status: u16 },
  #[error("OpenAI returned a model list that is too large")]
  ListTooLarge,
  #[error("OpenAI returned an invalid model list")]
  InvalidList(#[source] serde_json::Error),
  #[error("This ChatGPT account offers no model to furb")]
  NoModels,
  #[error("Another sign-in uses the port of its callback. Finish it, then try again.")]
  PortBusy(#[source] io::Error),
  #[error("OpenRouter gave no key (HTTP {status}). Sign in again.")]
  KeyRefused { status: u16 },
  #[error("OpenRouter returned an invalid key")]
  InvalidKey(#[source] serde_json::Error),
  #[error("OpenRouter returned an empty key. Sign in again.")]
  NoKey,
  #[error("Sign-in canceled")]
  Canceled,
  #[error("OpenAI sign-in was canceled or timed out")]
  Ended,
  #[error("OpenAI sign-in was refused")]
  Declined,
  #[error("This sign-in takes no code here. Sign in from a browser on the machine of furb.")]
  NoDevice,
}

fn advice(status: u16) -> &'static str {
  if matches!(status, 400 | 401 | 403) { "Sign in again." } else { "Try again." }
}

impl AuthError {
  /// Whether the account must sign in again for this to go.
  pub(super) fn login(&self) -> bool {
    match self {
      Self::Rejected { status } => matches!(status, 400 | 401 | 403),
      Self::ListRefused { status } => matches!(status, 401 | 403),
      _ => false,
    }
  }
}

/// The sign-in of a folder, with the way to cancel it. It outlives the call that began it: the
/// host asks for the state in later calls, with no object of its own to hold it between them. Its
/// state lives in the watch alone, which each writer sends to and each reader borrows from, so a
/// host that subscribes sees each change at once and polls nothing.
pub(super) struct Flow {
  pub(super) state: watch::Sender<SignIn>,
  pub(super) canceled: watch::Sender<bool>,
}

pub(super) fn fresh(state: SignIn) -> Flow {
  Flow { state: watch::channel(state).0, canceled: watch::channel(false).0 }
}

/// The new state of the sign-in of a folder, which each subscriber sees.
pub(super) fn publish(path: &Path, state: SignIn) {
  flows().entry(path.to_owned()).or_insert_with(|| fresh(state.clone())).state.send_replace(state);
}

pub(super) fn now() -> u64 {
  let since = SystemTime::now().duration_since(UNIX_EPOCH).unwrap_or_default();
  u64::try_from(since.as_millis()).unwrap_or(u64::MAX)
}

pub(super) fn directory(config: Option<&Path>) -> PathBuf {
  config.map_or_else(|| Places::here().config, Path::to_path_buf).join("auth")
}

pub(super) fn flows() -> MutexGuard<'static, HashMap<PathBuf, Flow>> {
  static FLOWS: OnceLock<Mutex<HashMap<PathBuf, Flow>>> = OnceLock::new();
  FLOWS.get_or_init(Mutex::default).lock().unwrap_or_else(PoisonError::into_inner)
}

pub(super) fn read<T: de::DeserializeOwned>(path: &Path) -> Option<T> {
  serde_json::from_slice(&fs::read(path).ok()?).ok()
}

pub(super) fn save(path: &Path, value: &impl Serialize) -> Result<(), AuthError> {
  let parent = path.parent().ok_or(AuthError::NoDirectory)?;
  fs::create_dir_all(parent)?;
  #[cfg(unix)]
  {
    use std::os::unix::fs::PermissionsExt;
    fs::set_permissions(parent, fs::Permissions::from_mode(0o700))?;
  }
  disk::write(path, &serde_json::to_vec(value)?, Access::Owner)?;
  Ok(())
}

pub(super) fn random() -> Result<String, AuthError> {
  let mut bytes = [0; 32];
  getrandom::fill(&mut bytes)?;
  Ok(URL_SAFE_NO_PAD.encode(bytes))
}

pub(super) fn update(path: &Path, canceled: &watch::Receiver<bool>, status: SignIn) {
  if *canceled.borrow() {
    return;
  }
  publish(path, status);
}

/// The code of a sign-in that the browser gives back on the callback of furb, at its path and with
/// its state when the provider sends one, awaited on the runtime of the ears until it comes, the
/// sign-in is canceled or ten minutes pass.
pub(super) async fn callback(
  listener: TcpListener,
  path: &str,
  state: Option<&str>,
  mut canceled: watch::Receiver<bool>,
) -> Result<String, AuthError> {
  let listener = net::TcpListener::from_std(listener)?;
  let heard = async {
    loop {
      let (mut stream, _) = listener.accept().await?;
      let mut bytes = [0; 8192];
      let mut count = 0;
      while !bytes.get(..count).unwrap_or_default().windows(4).any(|part| part == b"\r\n\r\n") {
        let Some(free) = bytes.get_mut(count..).filter(|free| !free.is_empty()) else { break };
        let read = time::timeout(Duration::from_secs(2), stream.read(free));
        match read.await {
          Ok(Ok(0)) | Err(_) => break,
          Ok(Ok(read)) => count += read,
          Ok(Err(no)) => return Err(AuthError::from(no)),
        }
      }
      let text = String::from_utf8_lossy(bytes.get(..count).unwrap_or_default());
      let target = text
        .lines()
        .next()
        .and_then(|line| line.strip_prefix("GET "))
        .and_then(|line| line.split_once(' '))
        .map(|one| one.0);
      let url =
        target.and_then(|target| url::Url::parse(&format!("http://localhost{target}")).ok());
      let pairs: HashMap<_, _> =
        url.as_ref().map(|url| url.query_pairs().into_owned().collect()).unwrap_or_default();
      let valid = url.as_ref().is_some_and(|url| url.path() == path)
        && state.is_none_or(|state| pairs.get("state").is_some_and(|one| one == state));
      let code = valid.then(|| pairs.get("code").cloned()).flatten();
      let (status, body) = if code.is_some() {
        ("200 OK", "Finishing the sign-in. Return to furb.")
      } else {
        ("400 Bad Request", "This sign-in response is invalid. Return to furb and try again.")
      };
      let answer = format!(
        "HTTP/1.1 {status}\r\nContent-Type: text/plain; charset=utf-8\r\nContent-Length: {}\r\nConnection: close\r\n\r\n{body}",
        body.len()
      );
      // The browser shows the answer when it can; the code holds whether or not it does.
      drop(stream.write_all(answer.as_bytes()).await);
      if let Some(code) = code {
        return Ok(code);
      }
      if valid && pairs.contains_key("error") {
        return Err(AuthError::Declined);
      }
    }
  };
  tokio::select! {
    got = time::timeout(Duration::from_secs(600), heard) => got.unwrap_or(Err(AuthError::Ended)),
    _ = canceled.wait_for(|one| *one) => Err(AuthError::Ended),
  }
}
