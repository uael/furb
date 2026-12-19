//! Who may reach the daemon over the network, and with which role (#983, Q5): the file
//! `host.json` in the config folder of furb, which turns on the daemon on the tailnet or on any
//! network by TLS, and gives each operator its role. The daemon refuses an operator that the file
//! does not name.

use std::{
  collections::HashMap,
  fs, io, mem,
  net::SocketAddr,
  path::{Path, PathBuf},
  sync::Arc,
};

use serde::Deserialize;
use tokio::sync::watch;

use crate::{error::AccessError, protocol::Role, serve::Granted, transport::Who};

/// The settings of the daemon that the operator writes in `host.json`.
#[derive(Debug, Clone, Default, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Config {
  /// The ports of the daemon on the address of the machine on the tailnet. With none, the daemon
  /// listens on the machine alone.
  #[serde(default)]
  pub tailnet: Option<Ports>,
  /// The door of the daemon on any network, by TLS. With none, the daemon listens there on no
  /// address.
  #[serde(default)]
  pub cloud: Option<Cloud>,
  #[serde(default)]
  pub roles: Access,
  /// The seconds that a life that holds an open act says no fact before the daemon tells that it
  /// stalled, [`crate::STALL`] when none is given.
  #[serde(default)]
  pub stall: Option<u64>,
}

/// The port of each transport of the network that the daemon listens on, if it does.
#[derive(Debug, Clone, Copy, Default, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Ports {
  pub tcp: Option<u16>,
  pub websocket: Option<u16>,
}

/// The door of the daemon on any network, by TLS, where each end proves itself by a certificate.
/// A path that is relative stands in the folder of `host.json`.
#[derive(Debug, Clone, PartialEq, Eq, Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Cloud {
  /// The address where the daemon listens, as `0.0.0.0:7862`.
  pub listen: SocketAddr,
  /// The PEM file of the certificate chain of the daemon, its own certificate first.
  pub certificate: PathBuf,
  /// The PEM file of the private key of that certificate.
  pub key: PathBuf,
  /// The PEM file of each authority that signs the certificate of an operator.
  pub operators: PathBuf,
}

/// The role of each operator of the network, by the login that its transport proves.
#[derive(Debug, Clone, Default, PartialEq, Eq, Deserialize)]
#[serde(transparent)]
pub struct Access(HashMap<String, Role>);

/// The access list as it changes, which each identity of the network reads and each clone follows.
#[derive(Debug, Clone)]
pub struct Roles(Arc<watch::Sender<Access>>);

impl Config {
  /// The settings in a file, or the settings that turn nothing on when no file stands there.
  pub fn load(path: &Path) -> Result<Self, AccessError> {
    let shown = || PathBuf::from(path);
    match fs::read_to_string(path) {
      Err(no) if no.kind() == io::ErrorKind::NotFound => Ok(Self::default()),
      Err(source) => Err(AccessError::Read { path: shown(), source }),
      Ok(text) => {
        serde_json::from_str(&text).map_err(|source| AccessError::Parse { path: shown(), source })
      }
    }
  }
}

impl Access {
  /// Each operator that the list names, in the order of their names.
  pub fn operators(&self) -> Vec<String> {
    let mut all: Vec<String> = self.0.keys().cloned().collect();
    all.sort_unstable();
    all
  }

  /// The role of an operator, or its refusal when the list does not name it.
  pub fn role(&self, operator: &str) -> Result<Role, AccessError> {
    let unlisted = || AccessError::Unlisted { operator: operator.to_owned() };
    self.0.get(operator).copied().ok_or_else(unlisted)
  }
}

impl Roles {
  /// The roles that an access list gives, until [`Roles::replace`] gives another.
  pub fn new(access: Access) -> Self {
    Self(Arc::new(watch::channel(access).0))
  }

  /// The access list in the place of the one that these roles hold, which each clone follows,
  /// and which those that [`Roles::changes`] gave hear. The lives hear nothing when the list is
  /// the same.
  pub fn replace(&self, access: Access) {
    self.0.send_if_modified(|held| {
      let changed = *held != access;
      *held = access;
      changed
    });
  }

  /// Each operator that the access list names now.
  pub fn operators(&self) -> Vec<String> {
    self.0.borrow().operators()
  }

  /// The role of an operator now, or its refusal when the list does not name it.
  pub fn role(&self, operator: &str) -> Result<Role, AccessError> {
    self.0.borrow().role(operator)
  }

  /// The access list as it changes.
  pub fn changes(&self) -> watch::Receiver<Access> {
    self.0.subscribe()
  }

  /// The role that the access list gives a peer, as it changes: the role of its operator stands
  /// until the list says otherwise, and none once the list drops the operator.
  pub fn follow(&self, who: &Who) -> Granted {
    let (told, granted) = watch::channel(Some(who.role));
    let (mut access, operator) = (self.changes(), who.operator.clone());
    tokio::spawn(async move {
      loop {
        let role = access.borrow_and_update().role(&operator).ok();
        told.send_if_modified(|held| mem::replace(held, role) != role);
        tokio::select! {
          () = told.closed() => return,
          Ok(()) = access.changed() => {}
        }
      }
    });
    granted
  }
}

impl FromIterator<(String, Role)> for Access {
  fn from_iter<I: IntoIterator<Item = (String, Role)>>(roles: I) -> Self {
    Self(roles.into_iter().collect())
  }
}
