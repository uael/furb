//! The transport of TLS: TCP on any network, where TLS encrypts each frame and proves both ends
//! by a certificate. The daemon proves itself by the certificate that its peer trusts, and each
//! peer by a certificate that an authority of the daemon signed, whose first DNS name is its
//! operator. A frame crosses as one line, as on the machine.

use std::{
  fmt, fs,
  future::{self, Future},
  io,
  net::SocketAddr,
  path::{Path, PathBuf},
  sync::Arc,
};

use rustls::{
  ClientConfig, RootCertStore, ServerConfig,
  crypto::{CryptoProvider, aws_lc_rs},
  pki_types::{
    CertificateDer, PrivateKeyDer, ServerName,
    pem::{self, PemObject},
  },
  server::WebPkiClientVerifier,
};
use tokio::net::{TcpListener, TcpStream};
use tokio_rustls::{TlsAcceptor, TlsConnector, client, rustls, server};
use webpki::EndEntityCert;

use super::{Dialer, Identity, Who};
use crate::{access::Roles, error::TransportError};

/// The PEM files of one end of TLS: its certificate chain, its own certificate first, the private
/// key of that certificate, and each authority that signs the certificate of the other end.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Keys {
  pub certificate: PathBuf,
  pub key: PathBuf,
  pub authority: PathBuf,
}

/// The transport of TLS to a daemon at a place, `host:port`, whose certificate names the host.
#[derive(Clone)]
pub struct Tls {
  place: String,
  name: ServerName<'static>,
  connector: TlsConnector,
}

/// The identity of a peer of TLS, and the door that proves it: the operator that the first DNS
/// name of its certificate gives, with the role that the access list gives that operator.
#[derive(Clone)]
pub struct Certified {
  listen: SocketAddr,
  acceptor: TlsAcceptor,
  roles: Roles,
}

impl Tls {
  /// The transport to the daemon at `place`, `host:port`, whose certificate names that host and
  /// an authority of `keys` signed, where this end gives the certificate of `keys`.
  pub fn new(place: &str, keys: &Keys) -> Result<Self, TransportError> {
    let named = || TransportError::Named { place: place.to_owned() };
    let (host, _) = place.rsplit_once(':').ok_or_else(named)?;
    let host = host.trim_start_matches('[').trim_end_matches(']');
    let name = ServerName::try_from(host.to_owned()).map_err(|_invalid| named())?;
    let config = ClientConfig::builder_with_provider(provider())
      .with_safe_default_protocol_versions()?
      .with_root_certificates(authorities(&keys.authority)?)
      .with_client_auth_cert(chain(&keys.certificate)?, key(&keys.key)?)?;
    Ok(Self { place: place.to_owned(), name, connector: TlsConnector::from(Arc::new(config)) })
  }
}

impl fmt::Debug for Tls {
  fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
    f.debug_struct("Tls").field("place", &self.place).finish_non_exhaustive()
  }
}

impl Dialer for Tls {
  type Stream = client::TlsStream<TcpStream>;

  async fn dial(&self) -> Result<Self::Stream, TransportError> {
    let dial = |source| TransportError::Dial { place: self.place.clone(), source };
    let stream = TcpStream::connect(&*self.place).await.map_err(dial)?;
    self.connector.connect(self.name.clone(), stream).await.map_err(dial)
  }
}

impl Certified {
  /// The door at `listen`, which proves itself by the certificate of `keys` and lets in each
  /// peer whose certificate an authority of `keys` signed, with the role that `roles` gives it.
  pub fn new(listen: SocketAddr, keys: &Keys, roles: Roles) -> Result<Self, TransportError> {
    let verifier =
      WebPkiClientVerifier::builder_with_provider(authorities(&keys.authority)?.into(), provider())
        .build()?;
    let config = ServerConfig::builder_with_provider(provider())
      .with_safe_default_protocol_versions()?
      .with_client_cert_verifier(verifier)
      .with_single_cert(chain(&keys.certificate)?, key(&keys.key)?)?;
    Ok(Self { listen, acceptor: TlsAcceptor::from(Arc::new(config)), roles })
  }

  /// The access list that gives each operator of TLS its role.
  pub fn roles(&self) -> &Roles {
    &self.roles
  }

  /// The door listening at its address, on any network, since TLS encrypts each frame.
  pub async fn listen(&self) -> Result<TcpListener, TransportError> {
    let place = self.listen.to_string();
    TcpListener::bind(self.listen).await.map_err(|cause| TransportError::Listen { place, cause })
  }

  /// The stream of a peer once it proved itself by a certificate that an authority signed.
  pub async fn accept(
    &self,
    stream: TcpStream,
  ) -> Result<server::TlsStream<TcpStream>, TransportError> {
    self.acceptor.accept(stream).await.map_err(TransportError::Handshake)
  }
}

impl Identity for Certified {
  type Stream = server::TlsStream<TcpStream>;

  /// The operator that the first DNS name of the certificate of the peer gives, refused unless
  /// the access list gives it a role.
  fn identify(
    &self,
    stream: &Self::Stream,
  ) -> impl Future<Output = Result<Who, TransportError>> + Send {
    let (_, session) = stream.get_ref();
    let first = session.peer_certificates().and_then(|all| all.first());
    let operator = first
      .and_then(|one| EndEntityCert::try_from(one).ok())
      .and_then(|one| one.valid_dns_names().next().map(str::to_owned))
      .ok_or(TransportError::Nameless);
    let who = operator.and_then(|operator| {
      let role = self.roles.role(&operator)?;
      Ok(Who { operator, role })
    });
    future::ready(who)
  }
}

/// The one provider of the cryptography of TLS that furb takes, so no default of the process
/// decides it.
fn provider() -> Arc<CryptoProvider> {
  Arc::new(aws_lc_rs::default_provider())
}

fn chain(path: &Path) -> Result<Vec<CertificateDer<'static>>, TransportError> {
  let all = CertificateDer::pem_slice_iter(&read(path)?).collect::<Result<Vec<_>, _>>();
  let all = all.map_err(|source| pem(path, source))?;
  if all.is_empty() {
    return Err(TransportError::Keys {
      path: path.to_owned(),
      source: io::ErrorKind::InvalidData.into(),
    });
  }
  Ok(all)
}

fn key(path: &Path) -> Result<PrivateKeyDer<'static>, TransportError> {
  PrivateKeyDer::from_pem_slice(&read(path)?).map_err(|source| pem(path, source))
}

fn authorities(path: &Path) -> Result<RootCertStore, TransportError> {
  let mut store = RootCertStore::empty();
  for one in chain(path)? {
    store.add(one)?;
  }
  Ok(store)
}

fn read(path: &Path) -> Result<Vec<u8>, TransportError> {
  fs::read(path).map_err(|source| TransportError::Keys { path: path.to_owned(), source })
}

fn pem(path: &Path, source: pem::Error) -> TransportError {
  TransportError::Pem { path: path.to_owned(), source }
}
