//! The daemon of `furb host` on the tailnet, with a fake of the local API of Tailscale, and by
//! TLS: it reads `host.json` again at each change of the file.
#![expect(clippy::panic, reason = "a panic is how a test fails")]
#![expect(clippy::unreachable, reason = "a panic is how a test fails")]
#![expect(
  clippy::disallowed_methods,
  reason = "the test blocks on the runtime that tokio starts for it"
)]

use crate::{tailscale::tailscale, yard::Yard};

use std::{
  fs,
  path::Path,
  process::{self, Stdio},
  time::Duration,
};

use furb_host::{
  STARTING,
  protocol::{Answer, Frame, Hello, Kind, PROTOCOL, Request, Role, Verb},
  transport::{Dialer, Keys, LocalApi, Tls},
};
use serde_json::json;
use tokio::{
  io::{AsyncBufReadExt, AsyncRead, AsyncWrite, AsyncWriteExt, BufReader},
  net::{TcpListener, TcpStream},
  process::{Child, Command},
  time::{sleep, timeout},
};

/// How long the test waits for the daemon before it fails.
const PATIENCE: Duration = Duration::from_secs(30);

/// `furb host` as a process, once it says that it listens. A failure names the status of a daemon
/// that ended first, since a process that a signal ended says nothing on its pipes.
pub(crate) async fn listening(daemon: &mut Child) {
  let out = daemon.stdout.take().unwrap_or_else(|| panic!("no stdout"));
  let mut lines = BufReader::new(out).lines();
  let said = timeout(STARTING, lines.next_line()).await;
  let said = said.unwrap_or_else(|_| panic!("furb host said nothing in {STARTING:?}"));
  let Some(line) = said.unwrap_or_else(|no| panic!("the stdout of furb host: {no}")) else {
    let status = daemon.wait().await.unwrap_or_else(|no| panic!("furb host has no end: {no}"));
    panic!("furb host ended before it listened: {status}");
  };
  assert!(line.starts_with("furb host listens in "), "furb host said {line:?}");
}

/// A port of loopback that no listener holds now.
async fn free() -> u16 {
  let listener =
    TcpListener::bind("127.0.0.1:0").await.unwrap_or_else(|no| panic!("no port: {no}"));
  listener.local_addr().unwrap_or_else(|no| panic!("no address: {no}")).port()
}

/// The file `host.json` that turns on the tailnet on a port and gives each operator the right to
/// write.
fn listed(path: &Path, tcp: u16, operators: &[&str]) {
  let roles: serde_json::Map<String, serde_json::Value> =
    operators.iter().map(|one| ((*one).to_owned(), json!("write"))).collect();
  let written = json!({ "tailnet": { "tcp": tcp, "websocket": null }, "roles": roles });
  fs::write(path, written.to_string()).unwrap_or_else(|no| panic!("host.json: {no}"));
}

/// The role that the daemon welcomes a peer of the tailnet with, or none when it does not welcome
/// it, once its port listens.
async fn welcomed(tcp: u16) -> Option<(String, Role)> {
  let stream = loop {
    if let Ok(stream) = TcpStream::connect(("127.0.0.1", tcp)).await {
      break stream;
    }
    sleep(Duration::from_millis(20)).await;
  };
  hailed(stream).await
}

/// The operator and the role that the daemon welcomes a peer of a stream with, or none when it
/// does not welcome it.
async fn hailed(stream: impl AsyncRead + AsyncWrite + Unpin) -> Option<(String, Role)> {
  let mut lines = BufReader::new(stream);
  let hello = Verb::Hello(Hello { protocol: PROTOCOL, kind: Kind::Window, name: None, role: None });
  let request = serde_json::to_string(&Request { id: 0, verb: hello }).ok()? + "\n";
  lines.get_mut().write_all(request.as_bytes()).await.ok()?;
  let mut line = String::new();
  lines.read_line(&mut line).await.ok()?;
  match serde_json::from_str(&line).ok()? {
    Frame::Reply { answer: Answer::Welcome { peer, .. }, .. } => Some((peer.operator, peer.role)),
    _ => None,
  }
}

#[tokio::test]
async fn the_daemon_takes_each_change_of_host_json_and_keeps_its_list_when_the_file_does_not_parse()
{
  let (api, _) = tailscale("cat").await;
  let LocalApi::Port { port, token } = api else { unreachable!("the fake listens on a port") };
  let yard = Yard::new(format!("fch{}", process::id()));
  let path = yard.join("config/host.json");
  fs::create_dir_all(yard.join("config")).unwrap_or_else(|no| panic!("config: {no}"));
  let tcp = free().await;
  listed(&path, tcp, &["ann"]);
  let mut daemon = Command::new(crate::program());
  daemon.arg("host").env("FURB_TAILSCALE_API", format!("{port}:{token}"));
  daemon.env("XDG_CACHE_HOME", &*yard).env("FURB_CONFIG_DIR", yard.join("config"));
  daemon.stdout(Stdio::piped()).stderr(Stdio::piped()).kill_on_drop(true);
  let mut daemon = daemon.spawn().unwrap_or_else(|no| panic!("furb host did not start: {no}"));
  listening(&mut daemon).await;
  assert_eq!(welcomed(tcp).await, None, "an operator that the list does not name is refused");
  listed(&path, tcp, &["ann", "cat"]);
  let waited = async {
    while welcomed(tcp).await.is_none() {
      sleep(Duration::from_millis(20)).await;
    }
  };
  timeout(PATIENCE, waited).await.unwrap_or_else(|_| panic!("the daemon never took the new list"));
  fs::write(&path, "{ not json").unwrap_or_else(|no| panic!("host.json: {no}"));
  let mut told =
    BufReader::new(daemon.stderr.take().unwrap_or_else(|| panic!("no stderr"))).lines();
  let kept = async {
    while let Ok(Some(line)) = told.next_line().await {
      if line.contains("keeps the access list before the change of the file") {
        return true;
      }
    }
    false
  };
  assert!(timeout(PATIENCE, kept).await.unwrap_or(false), "the daemon says why it keeps the list");
  assert_eq!(
    welcomed(tcp).await,
    Some(("cat".to_owned(), Role::Write)),
    "a file that does not parse keeps the list"
  );
}

/// The file `host.json` that turns on the door of TLS on a port, with the keys of the daemon in
/// the folder `tls` beside it, and gives each operator the right to write.
fn certified(path: &Path, port: u16, operators: &[&str]) {
  let roles: serde_json::Map<String, serde_json::Value> =
    operators.iter().map(|one| ((*one).to_owned(), json!("write"))).collect();
  let cloud = json!({
    "listen": format!("127.0.0.1:{port}"),
    "certificate": "tls/daemon.pem",
    "key": "tls/daemon.key",
    "operators": "tls/authority.pem",
  });
  let written = json!({ "cloud": cloud, "roles": roles });
  fs::write(path, written.to_string()).unwrap_or_else(|no| panic!("host.json: {no}"));
}

/// The operator and the role that the daemon welcomes alice with by TLS, or none when it does
/// not welcome her, once its port listens.
async fn landed(port: u16) -> Option<(String, Role)> {
  let tests = Path::new(env!("CARGO_MANIFEST_DIR")).join("../host/tests/tls");
  let keys = Keys {
    certificate: tests.join("alice.pem"),
    key: tests.join("alice.key"),
    authority: tests.join("authority.pem"),
  };
  let tls = Tls::new(&format!("localhost:{port}"), &keys)
    .unwrap_or_else(|no| panic!("the keys of alice: {no}"));
  let stream = loop {
    if let Ok(stream) = tls.dial().await {
      break stream;
    }
    sleep(Duration::from_millis(20)).await;
  };
  hailed(stream).await
}

#[tokio::test]
async fn the_daemon_lets_in_by_tls_the_operator_that_a_certificate_names_while_host_json_lists_it()
{
  let yard = Yard::new(format!("fct{}", process::id()));
  let path = yard.join("config/host.json");
  fs::create_dir_all(yard.join("config/tls")).unwrap_or_else(|no| panic!("config: {no}"));
  let tests = Path::new(env!("CARGO_MANIFEST_DIR")).join("../host/tests/tls");
  for one in ["daemon.pem", "daemon.key", "authority.pem"] {
    fs::copy(tests.join(one), yard.join("config/tls").join(one))
      .unwrap_or_else(|no| panic!("{one}: {no}"));
  }
  let port = free().await;
  certified(&path, port, &["alice"]);
  let mut daemon = Command::new(crate::program());
  daemon.arg("host").env("XDG_CACHE_HOME", &*yard).env("FURB_CONFIG_DIR", yard.join("config"));
  daemon.stdout(Stdio::piped()).stderr(Stdio::null()).kill_on_drop(true);
  let mut daemon = daemon.spawn().unwrap_or_else(|no| panic!("furb host did not start: {no}"));
  listening(&mut daemon).await;
  let alice = timeout(PATIENCE, landed(port)).await.unwrap_or_else(|_| panic!("no door of TLS"));
  assert_eq!(alice, Some(("alice".to_owned(), Role::Write)));
  certified(&path, port, &["bob"]);
  let dropped = async {
    while landed(port).await.is_some() {
      sleep(Duration::from_millis(20)).await;
    }
  };
  timeout(PATIENCE, dropped).await.unwrap_or_else(|_| panic!("the daemon never took the new list"));
}
