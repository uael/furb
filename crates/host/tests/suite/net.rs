//! The proofs of the transports of the network: TCP and WebSocket on loopback, the identity that
//! a fake of the local API of Tailscale gives, TLS and the identity that a certificate gives, the
//! access list, the daemon on the tailnet, and the door of the windows. Each runs on each system:
//! the fake of Tailscale serves on a port of loopback, as the app of Tailscale for macOS does.
#![expect(clippy::string_slice, reason = "a panic is how a test fails")]
#![cfg(test)]
#![expect(
  clippy::disallowed_methods,
  reason = "the tests block on the runtime that tokio starts for them"
)]

use crate::{
  tailscale::{tailnet, tailscale},
  yard,
};

use std::{
  fs, future,
  net::{IpAddr, SocketAddr},
  path::Path,
  process,
  sync::{
    Arc,
    atomic::{AtomicU32, Ordering},
  },
  time::Duration,
};
use yard::Yard;

use furb::life::{Log, Opening};
use furb_host::{
  AccessError, Host, Outbox, ProtocolError, STALL, STARTING, Settings, Tailnet, TransportError,
  access::{Access, Config, Ports, Roles},
  protocol::{Answer, Frame, Hello, Kind, PROTOCOL, Peer, Request, Role, Verb},
  run, serve,
  transport::{Certified, Dialer, Identity, Keys, Local, Tailscale, Tcp, Tls, WebSocket, upgraded},
};
use serde_json::json;
use tokio::net::TcpStream;
use tokio::{
  io::{AsyncBufReadExt, AsyncRead, AsyncWrite, AsyncWriteExt, BufReader},
  sync::mpsc,
  task::JoinHandle,
  time,
};

/// A host that answers each verb with the verb itself, as JSON.
struct Echo;

impl Host for Echo {
  fn answer(
    &self,
    _: &Peer,
    verb: Verb,
    _: &Outbox,
  ) -> impl Future<Output = Result<Answer, ProtocolError>> + Send {
    future::ready(Ok(Answer::Value(serde_json::to_value(&verb).unwrap())))
  }
}

/// A peer of a stream: it writes lines and reads frames.
struct Client<S> {
  lines: BufReader<S>,
}

impl<S: AsyncRead + AsyncWrite + Unpin> Client<S> {
  async fn ask(&mut self, id: u64, verb: Verb) -> Option<Frame> {
    let stream = self.lines.get_mut();
    let line = serde_json::to_string(&Request { id, verb }).unwrap() + "\n";
    stream.write_all(line.as_bytes()).await.unwrap();
    stream.flush().await.unwrap();
    self.heard().await
  }

  /// The next frame that the peer gets, none once the daemon closed it.
  async fn heard(&mut self) -> Option<Frame> {
    let mut line = String::new();
    let read = self.lines.read_line(&mut line).await.unwrap();
    (read > 0).then(|| serde_json::from_str(&line).unwrap())
  }

  async fn hello(&mut self) -> Option<Frame> {
    self
      .ask(0, Verb::Hello(Hello { protocol: PROTOCOL, kind: Kind::Window, name: None, role: None }))
      .await
  }
}

/// A folder of its own for one test, short enough for the path of a socket.
fn folder() -> Yard {
  static NEXT: AtomicU32 = AtomicU32::new(0);
  let n = NEXT.fetch_add(1, Ordering::Relaxed);
  Yard::new(format!("fn{}-{n}", process::id()))
}

fn access(operator: &str, role: Role) -> Access {
  [(operator.to_owned(), role)].into_iter().collect()
}

fn loopback() -> SocketAddr {
  "127.0.0.1:0".parse().unwrap()
}

/// The peer of a window as a welcome names it.
fn welcomed(operator: &str, role: Role) -> Peer {
  Peer { operator: operator.to_owned(), role, kind: Kind::Window, name: None }
}

/// The peer that the welcome of a daemon of this protocol names.
fn peer(frame: Frame) -> Peer {
  match frame {
    Frame::Reply { id: 0, answer: Answer::Welcome { protocol: PROTOCOL, peer, .. } } => peer,
    other => panic!("no welcome: {other:?}"),
  }
}

/// The path that asks the login of a peer at an address.
fn whois(addr: SocketAddr) -> String {
  format!("/localapi/v0/whois?addr={}", addr.to_string().replace(':', "%3A"))
}

/// A listener of TCP on loopback that serves one peer under the identity of Tailscale, upgraded
/// to WebSocket when `websocket` says so.
async fn door(identity: Tailscale, websocket: bool) -> SocketAddr {
  let listener = Tcp::new(loopback()).listen().await.unwrap();
  let addr = listener.local_addr().unwrap();
  tokio::spawn(async move {
    let (stream, _) = listener.accept().await.unwrap();
    let who = identity.identify(&stream).await.unwrap();
    let granted = identity.roles().follow(&who);
    if websocket {
      serve(&Echo, upgraded(stream).await.unwrap(), who, granted).await
    } else {
      serve(&Echo, stream, who, granted).await
    }
  });
  addr
}

#[tokio::test]
async fn a_peer_of_tcp_is_the_profile_that_tailscale_gives_for_its_address() {
  let (api, mut heard) = tailscale("alice@github").await;
  let addr =
    door(Tailscale::new(api, Roles::new(access("alice@github", Role::Write))), false).await;
  let stream = Tcp::new(addr).dial().await.unwrap();
  let from = stream.local_addr().unwrap();
  let mut client = Client { lines: BufReader::new(stream) };
  assert_eq!(client.hello().await.map(peer), Some(welcomed("alice@github", Role::Write)));
  assert_eq!(heard.recv().await, Some(whois(from)));
  let answer = Answer::Value(serde_json::to_value(Verb::List { config: None }).unwrap());
  assert_eq!(
    client.ask(1, Verb::List { config: None }).await,
    Some(Frame::Reply { id: 1, answer })
  );
}

#[tokio::test]
async fn a_peer_of_websocket_says_each_frame_as_a_message() {
  let (api, _) = tailscale("alice@github").await;
  let addr = door(Tailscale::new(api, Roles::new(access("alice@github", Role::Write))), true).await;
  let mut client = Client { lines: BufReader::new(WebSocket::new(addr).dial().await.unwrap()) };
  assert_eq!(client.hello().await.map(peer), Some(welcomed("alice@github", Role::Write)));
  let verb = Verb::Pin { life: "/a.jsonl".to_owned(), holder: "job".to_owned() };
  let answer = Answer::Value(serde_json::to_value(&verb).unwrap());
  assert_eq!(client.ask(1, verb).await, Some(Frame::Reply { id: 1, answer }));
}

#[tokio::test]
async fn a_profile_with_no_entry_is_refused() {
  let (api, _) = tailscale("mallory@github").await;
  let identity = Tailscale::new(api, Roles::new(access("alice@github", Role::Write)));
  let listener = Tcp::new(loopback()).listen().await.unwrap();
  let dialed = Tcp::new(listener.local_addr().unwrap()).dial().await.unwrap();
  let (stream, _) = listener.accept().await.unwrap();
  let refused = identity.identify(&stream).await;
  assert!(
    matches!(
      &refused,
      Err(TransportError::Access(AccessError::Unlisted { operator })) if operator == "mallory@github"
    ),
    "{refused:?}"
  );
  drop(dialed);
}

#[tokio::test]
async fn a_reader_of_the_tailnet_is_refused_each_write() {
  let (api, _) = tailscale("bob@github").await;
  let addr = door(Tailscale::new(api, Roles::new(access("bob@github", Role::Read))), false).await;
  let mut client = Client { lines: BufReader::new(Tcp::new(addr).dial().await.unwrap()) };
  assert_eq!(client.hello().await.map(peer), Some(welcomed("bob@github", Role::Read)));
  let verb = Verb::Run { life: "/a.jsonl".to_owned(), word: "1".to_owned(), on: None };
  let error = ProtocolError::Role { needs: Role::Write, has: Role::Read };
  assert_eq!(client.ask(1, verb).await, Some(Frame::refused(Some(1), error)));
}

/// The PEM files of one end of the tests of TLS, whose certificate `tests/tls` holds, where it
/// trusts the authority `trusted`: `authority` signs the daemon, alice and bob, and `stranger`
/// signs eve, whose certificate names alice too.
fn keys(name: &str, trusted: &str) -> Keys {
  let folder = Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/tls");
  Keys {
    certificate: folder.join(format!("{name}.pem")),
    key: folder.join(format!("{name}.key")),
    authority: folder.join(format!("{trusted}.pem")),
  }
}

/// The transport of TLS to the daemon at `addr`, under the name localhost, with the keys of
/// `name` and the authority that it trusts.
fn tls(addr: SocketAddr, name: &str, trusted: &str) -> Tls {
  Tls::new(&format!("localhost:{}", addr.port()), &keys(name, trusted)).unwrap()
}

/// A door of TLS on loopback that serves one peer once its certificate proved it, and what that
/// came to.
async fn landing(access: Access) -> (SocketAddr, JoinHandle<Result<(), TransportError>>) {
  let identity = Certified::new(loopback(), &keys("daemon", "authority"), Roles::new(access));
  let identity = identity.unwrap();
  let listener = identity.listen().await.unwrap();
  let addr = listener.local_addr().unwrap();
  let served = tokio::spawn(async move {
    let (stream, _) = listener.accept().await.unwrap();
    let stream = identity.accept(stream).await?;
    let who = identity.identify(&stream).await?;
    let granted = identity.roles().follow(&who);
    serve(&Echo, stream, who, granted).await
  });
  (addr, served)
}

#[tokio::test]
async fn a_peer_of_tls_is_the_operator_that_the_name_of_its_certificate_gives() {
  let (addr, _) = landing(access("alice", Role::Write)).await;
  let tls = tls(addr, "alice", "authority");
  let mut client = Client { lines: BufReader::new(tls.dial().await.unwrap()) };
  assert_eq!(client.hello().await.map(peer), Some(welcomed("alice", Role::Write)));
  let answer = Answer::Value(serde_json::to_value(Verb::List { config: None }).unwrap());
  assert_eq!(
    client.ask(1, Verb::List { config: None }).await,
    Some(Frame::Reply { id: 1, answer })
  );
}

#[tokio::test]
async fn tls_refuses_an_unsigned_peer_an_unlisted_name_and_an_unsigned_daemon() {
  let (addr, served) = landing(access("alice", Role::Write)).await;
  let eve = tls(addr, "eve", "authority").dial().await;
  let refused = served.await.unwrap();
  assert!(matches!(refused, Err(TransportError::Handshake(_))), "{refused:?}");
  drop(eve);
  let (addr, served) = landing(access("alice", Role::Write)).await;
  let bob = tls(addr, "bob", "authority").dial().await;
  let refused = served.await.unwrap();
  assert!(
    matches!(
      &refused,
      Err(TransportError::Access(AccessError::Unlisted { operator })) if operator == "bob"
    ),
    "{refused:?}"
  );
  drop(bob);
  let (addr, _) = landing(access("alice", Role::Write)).await;
  let wary = tls(addr, "alice", "stranger").dial().await;
  assert!(matches!(wary, Err(TransportError::Dial { .. })), "{:?}", wary.err());
}

#[tokio::test]
async fn plain_tcp_listens_on_no_address_off_loopback_and_the_tailnet() {
  let open: SocketAddr = "0.0.0.0:0".parse().unwrap();
  let refused = Tcp::new(open).listen().await;
  assert!(matches!(refused, Err(TransportError::Open { addr }) if addr == open));
}

#[tokio::test]
async fn plain_tcp_dials_no_address_off_loopback_and_the_tailnet() {
  let public: SocketAddr = "93.184.215.14:7860".parse().unwrap();
  let refused = Tcp::new(public).dial().await;
  assert!(matches!(refused, Err(TransportError::Open { addr }) if addr == public));
}

#[tokio::test]
async fn the_local_api_names_each_other_machine_of_the_tailnet_by_its_name_in_magicdns() {
  let (api, _heard) = tailnet("alice@github", &["studio", "attic"]).await;
  let loopback = IpAddr::from([127, 0, 0, 1]);
  let machines = api.machines().await.unwrap();
  assert_eq!(machines, [("attic".to_owned(), loopback), ("studio".to_owned(), loopback)]);
}

#[test]
fn host_json_gives_the_ports_of_the_tailnet_and_the_role_of_each_profile() {
  let held = folder();
  let path = held.join("host.json");
  assert_eq!(Config::load(&path).unwrap(), Config::default());
  let written = json!({
    "tailnet": {"tcp": 7860, "websocket": 7861},
    "roles": {"alice@github": "write", "bob@github": "read"},
  });
  fs::write(&path, written.to_string()).unwrap();
  let config = Config::load(&path).unwrap();
  assert_eq!(config.tailnet, Some(Ports { tcp: Some(7860), websocket: Some(7861) }));
  assert_eq!(config.roles.role("bob@github").unwrap(), Role::Read);
  assert!(matches!(config.roles.role("carol@github"), Err(AccessError::Unlisted { .. })));
  let written = json!({
    "cloud": {
      "listen": "0.0.0.0:7862", "certificate": "d.pem", "key": "d.key", "operators": "o.pem",
    },
  });
  fs::write(&path, written.to_string()).unwrap();
  let cloud = Config::load(&path).unwrap().cloud.unwrap();
  assert_eq!(
    (cloud.listen, cloud.certificate, cloud.key, cloud.operators),
    ("0.0.0.0:7862".parse().unwrap(), "d.pem".into(), "d.key".into(), "o.pem".into())
  );
}

/// A daemon on the tailnet under an identity, with its ports, which a folder holds while the
/// test runs, with its socket in `host` and the file of its door in `door/window.json`. The daemon
/// takes a port of each door that the system gives, as it reports, and no other test can take
/// first: a port that a test found free and let go could be taken by the door of another test
/// before the daemon binds it, and a peer dialing it would reach that door.
async fn tailed(identity: Tailscale) -> (Ports, Yard) {
  let held = folder();
  let config = Some(held.join("config").display().to_string());
  let (tell, mut reported) = mpsc::unbounded_channel();
  let log = Log(Arc::new(move |line: &str| drop(tell.send(line.to_owned()))));
  let opening = Opening { skills: Some(false), config, log: Some(log), ..Opening::default() };
  let ports = Ports { tcp: Some(0), websocket: Some(0) };
  let settings = Settings {
    opening,
    grace: Duration::from_secs(1),
    first: STARTING,
    stall: STALL,
    tailnet: Some(Tailnet { identity, ports }),
    cloud: None,
    door: Some(held.join("door/window.json")),
    data: None,
  };
  let local = Local::new(held.join("host"));
  let listener = local.listen().await.unwrap();
  tokio::spawn(async move { run(&local, listener, settings).await });
  let mut ports = Ports { tcp: None, websocket: None };
  while ports.tcp.is_none() || ports.websocket.is_none() {
    let line = time::timeout(Duration::from_secs(10), reported.recv()).await;
    let line = line.expect("the daemon never listened").expect("the daemon reports");
    let Some(listens) = line.strip_prefix("furb host: listens on the tailnet at ") else {
      continue;
    };
    let (at, by) = listens.split_once(" by ").unwrap();
    let port = at.parse::<SocketAddr>().unwrap().port();
    match by {
      "TCP" => ports.tcp = Some(port),
      _ => ports.websocket = Some(port),
    }
  }
  (ports, held)
}

/// The address of a port of the daemon on the tailnet.
fn at(port: Option<u16>) -> SocketAddr {
  SocketAddr::new([127, 0, 0, 1].into(), port.unwrap())
}

/// A peer of TCP on the port of the daemon, once the daemon listens.
async fn dialed(ports: Ports) -> Client<TcpStream> {
  let mut tries = 0..250;
  loop {
    match Tcp::new(at(ports.tcp)).dial().await {
      Ok(stream) => break Client { lines: BufReader::new(stream) },
      Err(no) if tries.next().is_none() => panic!("the daemon never listened: {no}"),
      Err(_) => time::sleep(Duration::from_millis(20)).await,
    }
  }
}

#[tokio::test]
async fn the_daemon_serves_the_tailnet_by_tcp_and_by_websocket() {
  let (api, _) = tailscale("alice@github").await;
  let (ports, _held) =
    tailed(Tailscale::new(api, Roles::new(access("alice@github", Role::Read)))).await;
  let mut tcp = dialed(ports).await;
  let ws = WebSocket::new(at(ports.websocket)).dial().await.unwrap();
  let mut ws = Client { lines: BufReader::new(ws) };
  assert_eq!(tcp.hello().await.map(peer), Some(welcomed("alice@github", Role::Read)));
  assert_eq!(
    tcp.ask(1, Verb::List { config: None }).await,
    Some(Frame::Reply { id: 1, answer: Answer::Lives(vec![]) })
  );
  assert_eq!(ws.hello().await.map(peer), Some(welcomed("alice@github", Role::Read)));
  assert_eq!(
    ws.ask(1, Verb::List { config: None }).await,
    Some(Frame::Reply { id: 1, answer: Answer::Lives(vec![]) })
  );
}

#[tokio::test]
async fn one_person_is_one_operator_from_the_machine_of_the_daemon_and_from_another_machine() {
  let (api, mut heard) = tailscale("alice@github").await;
  let (ports, held) =
    tailed(Tailscale::new(api, Roles::new(access("alice@github", Role::Write)))).await;
  let alice = Some(welcomed("alice@github", Role::Write));
  assert_eq!(dialed(ports).await.hello().await.map(peer), alice, "from another machine");
  let here = Local::new(held.join("host")).dial().await.unwrap();
  let mut here = Client { lines: BufReader::new(here) };
  assert_eq!(here.hello().await.map(peer), alice, "from the socket of this machine");
  let url = said(&held.join("door/window.json"), None).await;
  assert_eq!(Some(peer(welcome(&url).await)), alice, "from the door of the windows");
  let mut asked = Vec::new();
  while let Ok(path) = heard.try_recv() {
    asked.push(path);
  }
  assert!(asked.contains(&"/localapi/v0/whois?addr=127.0.0.1".to_owned()), "{asked:?}");
}

/// A write that a life that is not open refuses for its life, and that a reader is refused for
/// its role.
fn written() -> Verb {
  Verb::Run { life: "/a.jsonl".to_owned(), word: "1".to_owned(), on: None }
}

#[tokio::test]
async fn a_peer_of_the_tailnet_holds_the_new_role_of_its_profile_at_once() {
  let (api, _) = tailscale("alice@github").await;
  let identity = Tailscale::new(api, Roles::new(access("alice@github", Role::Write)));
  let (ports, _held) = tailed(identity.clone()).await;
  let mut client = dialed(ports).await;
  assert_eq!(client.hello().await.map(peer), Some(welcomed("alice@github", Role::Write)));
  let closed = ProtocolError::Closed { life: "/a.jsonl".to_owned() };
  assert_eq!(
    client.ask(1, written()).await,
    Some(Frame::refused(Some(1), closed)),
    "a writer reaches the life"
  );
  identity.roles().replace(access("alice@github", Role::Read));
  // The peer hears its new role, which holds from its next verb.
  let told = time::timeout(Duration::from_secs(10), client.heard()).await;
  assert_eq!(told.expect("the peer was not told"), Some(Frame::Granted { role: Role::Read }));
  let error = ProtocolError::Role { needs: Role::Write, has: Role::Read };
  assert_eq!(client.ask(2, written()).await, Some(Frame::refused(Some(2), error)));
}

#[tokio::test]
async fn a_peer_of_the_tailnet_whose_profile_the_list_drops_is_refused_and_closed_at_once() {
  let (api, _) = tailscale("alice@github").await;
  let identity = Tailscale::new(api, Roles::new(access("alice@github", Role::Write)));
  let (ports, _held) = tailed(identity.clone()).await;
  let mut client = dialed(ports).await;
  assert_eq!(client.hello().await.map(peer), Some(welcomed("alice@github", Role::Write)));
  identity.roles().replace(access("bob@github", Role::Write));
  let wait = Duration::from_secs(10);
  let why = "the access list no longer names alice@github".to_owned();
  let told = time::timeout(wait, client.heard()).await.expect("the peer was not told");
  assert_eq!(told, Some(Frame::refused(None, ProtocolError::Refused { why })));
  let ended = time::timeout(wait, client.heard()).await.expect("the peer was not closed");
  assert_eq!(ended, None);
}
/// The login of the user of this test, from the same call of the system as the daemon makes.
#[cfg_attr(
  windows,
  expect(unsafe_code, reason = "the login is a call of Windows, as the daemon makes it")
)]
fn me() -> String {
  #[cfg(unix)]
  {
    use std::env;
    env::var("USER").unwrap()
  }
  #[cfg(windows)]
  {
    use windows_sys::Win32::System::WindowsProgramming::GetUserNameW;
    let mut name = [0u16; 257];
    let mut size: u32 = 257;
    // SAFETY: name holds size units, and the call writes at most that many.
    assert_ne!(unsafe { GetUserNameW(name.as_mut_ptr(), &raw mut size) }, 0);
    String::from_utf16_lossy(&name[..usize::try_from(size).unwrap() - 1])
  }
}

/// A daemon with no tailnet, which opens its door in `file`.
async fn daemon(yard: &Yard, file: &Path) -> JoinHandle<()> {
  let opening = Opening { skills: Some(false), ..Opening::default() };
  let settings = Settings {
    opening,
    grace: Duration::from_secs(1),
    first: STARTING,
    stall: STALL,
    tailnet: None,
    cloud: None,
    door: Some(file.to_owned()),
    data: None,
  };
  let local = Local::new(yard.join("host"));
  let listener = local.listen().await.unwrap();
  tokio::spawn(async move {
    run(&local, listener, settings).await.unwrap();
  })
}

/// The address that the file of the door says once it says another than `before`.
async fn said(file: &Path, before: Option<&str>) -> String {
  for _ in 0..250 {
    if let Ok(bytes) = fs::read(file) {
      let said: serde_json::Value = serde_json::from_slice(&bytes).unwrap();
      let url = said["url"].as_str().unwrap().to_owned();
      if before != Some(url.as_str()) {
        return url;
      }
    }
    time::sleep(Duration::from_millis(20)).await;
  }
  panic!("the daemon never opened its door in {}", file.display());
}

/// The token of an address with its first character changed, so it is never the same token.
fn forged(url: &str) -> String {
  let (base, token) = url.split_once("?token=").unwrap();
  let first = if token.starts_with('A') { 'B' } else { 'A' };
  format!("{base}?token={first}{}", &token[1..])
}

/// Whether the door at an address answers the upgrade with a refusal of HTTP.
async fn refused(url: &str) -> bool {
  let addr = url.trim_start_matches("ws://").split('/').next().unwrap().to_owned();
  let Ok(stream) = TcpStream::connect(&addr).await else { return true };
  match tokio_tungstenite::client_async(url, stream).await {
    Ok(_) => false,
    Err(no) => no.to_string().contains("403"),
  }
}

/// The welcome of the daemon to a window that dials the door at an address.
async fn welcome(url: &str) -> Frame {
  use futures::{SinkExt, StreamExt};
  use tokio_tungstenite::tungstenite::Message;

  let addr = url.trim_start_matches("ws://").split('/').next().unwrap().to_owned();
  let stream = TcpStream::connect(&addr).await.unwrap();
  let (mut socket, _) = tokio_tungstenite::client_async(url, stream).await.unwrap();
  let hello = Verb::Hello(Hello { protocol: PROTOCOL, kind: Kind::Window, name: None, role: None });
  let request = serde_json::to_string(&Request { id: 0, verb: hello }).unwrap();
  socket.send(Message::text(request)).await.unwrap();
  let Some(Ok(Message::Text(heard))) = socket.next().await else { panic!("no welcome") };
  serde_json::from_str(&heard).unwrap()
}

#[test]
fn a_forged_token_is_never_the_token() {
  for first in ['0', 'A', 'B', '_'] {
    let url = format!("ws://127.0.0.1:1/?token={first}bcd");
    assert_ne!(forged(&url), url);
  }
}

#[tokio::test]
async fn the_door_of_the_windows_lets_in_only_the_peer_that_gives_its_token() {
  let yard = folder();
  // A cold cache: no folder of the door stands before the daemon.
  let file = yard.join("door").join("window.json");
  let _daemon = daemon(&yard, &file).await;
  let url = said(&file, None).await;
  #[cfg(unix)]
  {
    use std::os::unix::fs::PermissionsExt;
    let mode = |path: &Path| fs::metadata(path).unwrap().permissions().mode();
    assert_eq!(mode(&file) & 0o777, 0o600);
    assert_eq!(mode(file.parent().unwrap()) & 0o777, 0o700);
  }
  let (base, _) = url.split_once("?token=").unwrap();
  for no in [base.to_owned(), forged(&url)] {
    assert!(refused(&no).await, "{no}");
  }
  assert_eq!(peer(welcome(&url).await), welcomed(&me(), Role::Write));
}

#[tokio::test]
async fn a_new_daemon_opens_its_door_with_a_new_token_in_the_place_of_the_old() {
  let yard = folder();
  let file = yard.join("door").join("window.json");
  let first = daemon(&yard, &file).await;
  let old = said(&file, None).await;
  assert_eq!(peer(welcome(&old).await), welcomed(&me(), Role::Write));
  first.abort();
  assert!(first.await.unwrap_err().is_cancelled());
  let _second = daemon(&yard, &file).await;
  let new = said(&file, Some(&old)).await;
  assert_ne!(new.split_once("?token=").unwrap().1, old.split_once("?token=").unwrap().1);
  let (base, _) = new.split_once("?token=").unwrap();
  let (_, token) = old.split_once("?token=").unwrap();
  assert!(refused(&format!("{base}?token={token}")).await);
  assert_eq!(peer(welcome(&new).await), welcomed(&me(), Role::Write));
}
