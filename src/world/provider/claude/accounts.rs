//! The accounts that the claude command line runs as, and which of them serves a turn.
//!
//! An account takes its credential from a token that `claude setup-token` made, which lives a year
//! and never refreshes, or from a config dir where the account logged in. With one account or none,
//! nothing is parked and the command line runs as it did. With several, a new conversation takes
//! the first account of its [`Order`] that is not parked: the accounts that the folder of the
//! project prefers, in their order, then the others, in the order of the list or, with
//! [`Switch::Spread`], the one that used the least of its limits first.
//!
//! claude tells the limits of the account of a turn at the start of each request. furb keeps what
//! it told in a file of each account, which every process of furb on the machine reads, so each of
//! them orders and parks the accounts alike. An account parks until the reset of its limit when a
//! turn meets that limit, or when claude charges the turn to usage credits beyond the plan. A
//! failed sign in parks an account in this process until a new command line stands.
//!
//! An account of a token runs in a config dir of furb, never in the config dir of the person, whose
//! login gives the command line an email that it adds to each conversation as context.

use std::{
  collections::BTreeMap,
  env, fs, io,
  path::{Path, PathBuf},
  process::Command,
  sync::{self, Mutex, MutexGuard},
  time::{Duration, SystemTime, UNIX_EPOCH},
};

use base16ct::lower;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

use super::protocol::{Status, Told};
use crate::world::{
  disk::{self, Access},
  provider::LIMIT_POLL,
};

/// The variable that holds a token of `claude setup-token`.
const TOKEN: &str = "CLAUDE_CODE_OAUTH_TOKEN";

/// The variable that names the config dir of the command line.
const CONFIG: &str = "CLAUDE_CONFIG_DIR";

/// The variables that give the command line another credential than the one of its account.
const OTHERS: [&str; 4] = [
  "ANTHROPIC_API_KEY",
  "ANTHROPIC_AUTH_TOKEN",
  "CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR",
  "CLAUDE_CODE_API_KEY_FILE_DESCRIPTOR",
];

/// Where an account takes its credential.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Source {
  /// A file that holds a token of `claude setup-token`, which each process reads when it starts.
  TokenFile(PathBuf),
  /// The name of a variable of the environment of furb that holds such a token.
  TokenEnv(String),
  /// A config dir of the command line, where the account logged in.
  ConfigDir(PathBuf),
}

/// One account the command line may run as.
#[derive(Clone, Debug, PartialEq, Eq)]
pub struct Account {
  pub name: String,
  pub source: Source,
}

/// The accounts of the command line and the order in which a new conversation tries them.
#[derive(Clone, Debug, Default, PartialEq, Eq)]
pub struct Order {
  /// The accounts, in the order of the config.
  pub accounts: Vec<Account>,
  /// The places in `accounts` of the accounts that the folder of the project prefers, which a new
  /// conversation tries first, in this order.
  pub preferred: Vec<usize>,
  /// How a new conversation orders the accounts that the folder does not prefer.
  pub switch: Switch,
}

/// How a new conversation orders the accounts that the folder of the project does not prefer.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Switch {
  /// The order of the list.
  #[default]
  Failover,
  /// The account whose plan resets first, as claude last told it, since the share that it leaves
  /// is lost then. Of two that reset together, the one that used the least of its fullest window,
  /// and then the order of the list. An account that claude told nothing of comes before them: its
  /// first turn tells its limits.
  Spread,
}

/// What claude last told of the limits of an account, which every process of furb on the machine
/// reads in the file of the account.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub(super) struct Limits {
  /// The share that the account used of each window of its plan, by the name that claude gives
  /// the window, as `five_hour`.
  #[serde(default)]
  windows: BTreeMap<String, Window>,
  /// The second of Unix time until which the account serves no turn, when it reached a limit or
  /// charged a turn to usage credits.
  #[serde(default)]
  until: Option<u64>,
}

/// The share that an account used of one window of its plan.
#[derive(Clone, Copy, Debug, Default, PartialEq, Serialize, Deserialize)]
struct Window {
  /// The share used: 1 is the whole window, and claude can go past it.
  utilization: f64,
  /// The second of Unix time when the window resets.
  #[serde(default)]
  resets: Option<u64>,
}

/// What claude last told of the limits of an account, for a person who reads them.
#[derive(Clone, Debug, PartialEq)]
pub struct Standing {
  pub name: String,
  /// Each window of the plan of the account that has not reset, by the name that claude gives it:
  /// the share used, where 1 is the whole window, and the second of Unix time when it resets.
  pub windows: Vec<(String, f64, Option<u64>)>,
  /// The second of Unix time until which the account serves no turn, while one is to come.
  pub until: Option<u64>,
}

impl Limits {
  /// The limits that claude tells. The account parks when claude refused the turn at a limit or
  /// charges it to usage credits: until the last end of a window that refused it, or for
  /// [`LIMIT_POLL`] when claude names no end to come.
  fn told(told: &Told, now: SystemTime) -> Self {
    let windows = told.unified_windows.iter().map(|(name, one)| {
      (name.clone(), Window { utilization: one.utilization, resets: one.resets_at })
    });
    let rejected = told.status == Status::Rejected;
    let until = (rejected || told.is_using_overage).then(|| {
      let refused = told.unified_windows.values().filter(|one| one.status == Status::Rejected);
      let ends =
        refused.filter_map(|one| one.resets_at).chain(rejected.then_some(told.resets_at).flatten());
      ends.max().filter(|end| *end > seconds(now)).unwrap_or_else(|| seconds(now + LIMIT_POLL))
    });
    Self { windows: windows.collect(), until }
  }

  /// What orders the account under [`Switch::Spread`]: the second when the last of its windows that
  /// are open resets, which ends its plan, and the share used of the fullest one.
  fn left(&self, now: SystemTime) -> (Option<u64>, f64) {
    let open = self.windows.values().filter(|one| one.resets.is_none_or(|end| end > seconds(now)));
    open.fold((None, 0.0), |(end, used), one| (end.max(one.resets), one.utilization.max(used)))
  }

  /// The end of the park of the account, when it lasts past now.
  fn parked(&self, now: SystemTime) -> Option<SystemTime> {
    self.until.filter(|end| *end > seconds(now)).map(moment)
  }
}

/// The second of Unix time of a moment, or 0 before 1970.
fn seconds(at: SystemTime) -> u64 {
  at.duration_since(UNIX_EPOCH).map_or(0, |one| one.as_secs())
}

/// The moment of a second of Unix time, or the farthest one that the system holds.
fn moment(second: u64) -> SystemTime {
  let far = UNIX_EPOCH + Duration::from_secs(u64::from(u32::MAX));
  UNIX_EPOCH.checked_add(Duration::from_secs(second)).unwrap_or(far)
}

struct State {
  /// Whether each account failed to sign in, which parks it until a new command line stands.
  out: Vec<bool>,
  /// The limits of each account as this process last knew them, which serve while its file
  /// cannot be read.
  known: Vec<Limits>,
}

/// The accounts of one command line, and which of them are parked. An empty list is one account,
/// the login that the environment of furb gives the command line.
pub(super) struct Accounts {
  list: Vec<Account>,
  preferred: Vec<usize>,
  switch: Switch,
  /// The config dir of each account of a token, where its conversations stay.
  tokens: PathBuf,
  /// The folder of the file of the limits of each account, which every process of furb shares.
  limits: PathBuf,
  state: Mutex<State>,
}

impl Accounts {
  /// The accounts of an order, whose config dirs of tokens and files of limits stand in `folder`.
  pub(super) fn new(order: Order, folder: &Path) -> Self {
    let count = order.accounts.len().max(1);
    let state = State { out: vec![false; count], known: vec![Limits::default(); count] };
    Self {
      list: order.accounts,
      preferred: order.preferred,
      switch: order.switch,
      tokens: folder.join("config"),
      limits: folder.join("accounts"),
      state: Mutex::new(state),
    }
  }

  fn state(&self) -> MutexGuard<'_, State> {
    self.state.lock().unwrap_or_else(sync::PoisonError::into_inner)
  }

  /// How many accounts the command line may run as.
  pub(super) fn count(&self) -> usize {
    self.list.len().max(1)
  }

  /// Whether a turn may move to another account.
  pub(super) fn switchable(&self) -> bool {
    self.list.len() > 1
  }

  /// The name of an account, which is empty for the login of the environment.
  pub(super) fn name(&self, at: usize) -> &str {
    self.list.get(at).map_or("", |one| one.name.as_str())
  }

  /// The config dir an account keeps its conversations in, none for the login of the environment,
  /// which uses the default one.
  pub(super) fn store(&self, at: Option<usize>) -> Option<&Path> {
    match &self.list.get(at?)?.source {
      Source::ConfigDir(dir) => Some(dir.as_path()),
      Source::TokenFile(_) | Source::TokenEnv(_) => Some(self.tokens.as_path()),
    }
  }

  /// The file of the limits of an account, named by its name and the place of its credential, so
  /// each process that runs the same account reads the same file.
  fn file(&self, at: usize) -> Option<PathBuf> {
    let one = self.list.get(at)?;
    let source = match &one.source {
      Source::TokenFile(file) => format!("file\0{}", file.display()),
      Source::TokenEnv(var) => format!("env\0{var}"),
      Source::ConfigDir(dir) => format!("dir\0{}", dir.display()),
    };
    let digest = Sha256::digest(format!("{}\0{source}", one.name).as_bytes());
    let key = lower::encode_string(digest.get(..16).unwrap_or(&digest));
    Some(self.limits.join(format!("{key}.json")))
  }

  /// The limits of an account as the processes of the machine last knew them. A file that is
  /// missing or that does not read gives what this process knew.
  fn limits(&self, state: &mut State, at: usize) -> Limits {
    let read = self.file(at).and_then(|file| fs::read(file).ok());
    match read.and_then(|bytes| serde_json::from_slice::<Limits>(&bytes).ok()) {
      Some(one) => {
        if let Some(slot) = state.known.get_mut(at) {
          slot.clone_from(&one);
        }
        one
      }
      None => state.known.get(at).cloned().unwrap_or_default(),
    }
  }

  /// Keep the limits of an account for every process of the machine.
  fn record(&self, state: &mut State, at: usize, limits: Limits) {
    if let (Some(file), Ok(bytes)) = (self.file(at), serde_json::to_vec(&limits)) {
      // A file that cannot be written leaves the limits known to this process alone, in `known`,
      // until claude tells them again, so the failure ends here.
      drop(disk::write(&file, &bytes, Access::Owner));
    }
    if let Some(slot) = state.known.get_mut(at) {
      *slot = limits;
    }
  }

  fn free_in(&self, state: &mut State, at: usize, now: SystemTime) -> bool {
    !self.switchable()
      || (!state.out.get(at).copied().unwrap_or(false)
        && self.limits(state, at).parked(now).is_none())
  }

  /// Whether an account is not parked at this time.
  pub(super) fn free(&self, at: usize, now: SystemTime) -> bool {
    self.free_in(&mut self.state(), at, now)
  }

  /// The accounts in the order that a new conversation tries them: those that the folder
  /// prefers, then the others as the switch orders them.
  fn ordered(&self, state: &mut State, now: SystemTime) -> Vec<usize> {
    let mut rest: Vec<usize> =
      (0..self.count()).filter(|at| !self.preferred.contains(at)).collect();
    if self.switch == Switch::Spread {
      let left: Vec<_> = (0..self.count()).map(|at| self.limits(state, at).left(now)).collect();
      let of = |at: &usize| left.get(*at).copied().unwrap_or_default();
      rest.sort_by(|one, other| {
        let ((end, used), (later, more)) = (of(one), of(other));
        end.cmp(&later).then(used.total_cmp(&more))
      });
    }
    self.preferred.iter().copied().chain(rest).collect()
  }

  /// What claude last told of each account, in the order that a new conversation tries them. The
  /// login of the environment keeps no limits, so a command line with no account gives none.
  pub(super) fn standings(&self, now: SystemTime) -> Vec<Standing> {
    if self.list.is_empty() {
      return Vec::new();
    }
    let mut state = self.state();
    let order = self.ordered(&mut state, now);
    let standing = |at: usize| {
      let limits = self.limits(&mut state, at);
      let until = limits.parked(now).map(seconds);
      let open = |one: &Window| one.resets.is_none_or(|end| end > seconds(now));
      let windows = limits.windows.into_iter().filter(|(_, one)| open(one));
      let windows = windows.map(|(name, one)| (name, one.utilization, one.resets)).collect();
      Standing { name: self.name(at).to_owned(), windows, until }
    };
    order.into_iter().map(standing).collect()
  }

  /// The account a new conversation takes: the first of the order that is not parked.
  pub(super) fn pick(&self, now: SystemTime) -> Option<usize> {
    let mut state = self.state();
    self.ordered(&mut state, now).into_iter().find(|at| self.free_in(&mut state, *at, now))
  }

  /// The account that a command of no conversation runs as: the one a new conversation takes, or
  /// the first when every account is parked.
  pub(super) fn first_free(&self, now: SystemTime) -> usize {
    self.pick(now).unwrap_or(0)
  }

  /// Park an account until a time, for every process of the machine, or in this process until a
  /// new command line stands when no time is given.
  pub(super) fn park(&self, at: usize, until: Option<SystemTime>) {
    let mut state = self.state();
    match until {
      Some(end) => {
        let limits = Limits { until: Some(seconds(end)), ..self.limits(&mut state, at) };
        self.record(&mut state, at, limits);
      }
      None => {
        if let Some(slot) = state.out.get_mut(at) {
          *slot = true;
        }
      }
    }
  }

  /// Keep what claude told of the limits of an account, and give the end of the park that it
  /// calls for.
  pub(super) fn told(&self, at: usize, told: &Told, now: SystemTime) -> Option<SystemTime> {
    let limits = Limits::told(told, now);
    let until = limits.parked(now);
    self.record(&mut self.state(), at, limits);
    until
  }

  /// The first time that an account parked until a limit ends.
  pub(super) fn earliest(&self, now: SystemTime) -> Option<SystemTime> {
    let mut state = self.state();
    (0..self.list.len()).filter_map(|at| self.limits(&mut state, at).parked(now)).min()
  }

  /// Give a command the credential of an account, and take away each other one that would win
  /// over it. It fails when the token cannot be read, and the failure never holds a token.
  pub(super) fn apply(&self, at: usize, command: &mut Command) -> Result<(), Token> {
    let Some(account) = self.list.get(at) else { return Ok(()) };
    for name in OTHERS {
      command.env_remove(name);
    }
    let name = account.name.clone();
    let (token, empty) = match &account.source {
      Source::ConfigDir(dir) => {
        command.env_remove(TOKEN).env(CONFIG, dir);
        return Ok(());
      }
      Source::TokenFile(file) => {
        let said = fs::read_to_string(file).map_err(|source| Token::Unread {
          name: name.clone(),
          file: file.clone(),
          source,
        })?;
        (said, Token::EmptyFile { name, file: file.clone() })
      }
      Source::TokenEnv(var) => {
        (env::var(var).unwrap_or_default(), Token::EmptyEnv { name, var: var.clone() })
      }
    };
    let token = token.trim();
    if token.is_empty() {
      return Err(empty);
    }
    command.env(TOKEN, token).env(CONFIG, &self.tokens);
    Ok(())
  }
}

/// Why an account has no token to give a command.
#[derive(Debug, thiserror::Error)]
pub enum Token {
  #[error("The account {name} has no token: its token file {} cannot be read: {source}", file.display())]
  Unread { name: String, file: PathBuf, source: io::Error },
  #[error("The account {name} has no token: its token file {} is empty", file.display())]
  EmptyFile { name: String, file: PathBuf },
  #[error("The account {name} has no token: its token variable {var} is empty or not set")]
  EmptyEnv { name: String, var: String },
}
