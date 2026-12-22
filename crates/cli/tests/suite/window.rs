//! The window and the program furb: a window whose machine has no daemon starts `furb host`.

#![cfg(test)]
#![expect(
  clippy::disallowed_methods,
  reason = "the test blocks on the runtime that tokio starts for it"
)]

use crate::yard::Yard;
#[cfg(unix)]
use crate::{found::copied, yard};

#[cfg(unix)]
use std::{fs, path::Path};
use std::{process, time::Duration};

#[cfg(unix)]
use furb::world;
use furb_host::{
  protocol::{Answer, Frame, Hello, Kind, PROTOCOL, Request, Verb},
  transport::{Dialer, Local},
};
use furb_window::{Error, Machine, Reach};
use futures::{SinkExt, StreamExt};
use tokio::{
  process::Command,
  time::{sleep, timeout},
};
use tokio_util::codec::{Framed, LinesCodec};

/// How long the test waits for the daemon before it fails.
const PATIENCE: Duration = Duration::from_secs(60);

#[tokio::test]
async fn a_window_starts_the_daemon_of_its_machine_when_none_listens_and_no_daemon_outlives_it() {
  let yard = Yard::new(format!("fcw{}", process::id()));
  let folder = yard.join("furb").join("host");
  // The daemon reads no file of this machine, and ends with its last window.
  let mut served = Command::new(crate::program());
  served.args(["host", "--grace", "0"]).env_remove("FURB_WINDOW");
  served.env("XDG_CACHE_HOME", &*yard).env("FURB_CONFIG_DIR", yard.join("config"));
  let reach = Reach::Here { folder: folder.clone(), served: Box::new(served) };
  let mut machine = Machine { name: "test-machine".to_owned(), reach, reads: false };

  let stream = timeout(PATIENCE, machine.reach()).await.expect("the daemon listens in time");
  let mut lines = Framed::new(stream.expect("the window reaches its daemon"), LinesCodec::new());
  let hello = Hello { protocol: PROTOCOL, kind: Kind::Window, name: None, role: None };
  let request = Request { id: 0, verb: Verb::Hello(hello) };
  lines.send(serde_json::to_string(&request).unwrap()).await.unwrap();
  let welcome = timeout(PATIENCE, lines.next()).await.expect("the daemon answers in time");
  let welcome: Frame = serde_json::from_str(&welcome.unwrap().unwrap()).unwrap();
  assert!(matches!(welcome, Frame::Reply { id: 0, answer: Answer::Welcome { .. } }), "{welcome:?}");

  drop(lines);
  let local = Local::new(&folder);
  let gone = async {
    while local.dial().await.is_ok() {
      sleep(Duration::from_millis(25)).await;
    }
  };
  timeout(PATIENCE, gone).await.expect("the daemon ends once its last window left");
}

#[tokio::test]
async fn a_daemon_that_ends_before_it_listens_tells_the_window_the_last_line_that_it_said() {
  let yard = Yard::new(format!("fce{}", process::id()));
  let folder = yard.join("furb").join("host");
  // The command line refuses a grace that is no number, says why, and ends.
  let mut served = Command::new(crate::program());
  served.args(["host", "--grace", "never"]).env_remove("FURB_WINDOW");
  let reach = Reach::Here { folder, served: Box::new(served) };
  let mut machine = Machine { name: "test-machine".to_owned(), reach, reads: false };
  let ended = timeout(PATIENCE, machine.reach()).await.expect("the daemon ends in time");
  let Err(Error::Ended { status, said }) = ended else { panic!("the daemon listened") };
  assert!(!status.success() && !said.is_empty(), "{status}: {said}");
}

/// A daemon of the protocol before this one, which refuses each hello of another protocol as each
/// daemon does, and gives no life at its handover.
#[cfg(unix)]
async fn older(local: Local) {
  use furb_host::ProtocolError;
  let mut listener = local.listen().await.unwrap();
  let before = PROTOCOL - 1;
  loop {
    let mut lines = Framed::new(listener.accept().await.unwrap(), LinesCodec::new());
    // A dial that only looks whether the daemon listens says nothing.
    let Some(line) = lines.next().await else { continue };
    let line = line.unwrap();
    let Ok(Request { verb: Verb::Hello(hello), .. }) = serde_json::from_str(&line) else {
      panic!("no hello: {line}")
    };
    if hello.protocol != before {
      let error = ProtocolError::Protocol { ours: before, theirs: hello.protocol };
      lines.send(serde_json::to_string(&Frame::refused(Some(0), error)).unwrap()).await.unwrap();
      continue;
    }
    let welcome = Frame::Reply { id: 0, answer: Answer::Done };
    lines.send(serde_json::to_string(&welcome).unwrap()).await.unwrap();
    let line = lines.next().await.unwrap().unwrap();
    let asked = serde_json::from_str::<Request>(&line).unwrap().verb;
    if matches!(asked, Verb::List { .. }) {
      let listed = Frame::Reply { id: 1, answer: Answer::Lives(Vec::new()) };
      lines.send(serde_json::to_string(&listed).unwrap()).await.unwrap();
      continue;
    }
    assert_eq!(asked, Verb::Handover { monty: Some(world::MONTY.to_owned()) });
    drop(listener);
    let handed = Frame::Reply { id: 1, answer: Answer::Handed(Vec::new()) };
    lines.send(serde_json::to_string(&handed).unwrap()).await.unwrap();
    return;
  }
}

/// A program of a window at `path` that says `protocol` when a daemon asks it, written whole
/// before it stands at its path, as a build writes it.
#[cfg(unix)]
fn window_of(path: &Path, protocol: u32) {
  let written = path.with_extension("new");
  yard::program(&written, &format!("#!/bin/sh\necho {protocol}\n"));
  fs::rename(&written, path).unwrap();
}

#[cfg(unix)]
#[tokio::test]
async fn an_upgrade_across_protocols_waits_until_the_window_beside_its_program_speaks_its_protocol()
{
  use tokio::io::{AsyncBufReadExt, BufReader};
  let yard = Yard::new(format!("fcp{}", process::id()));
  let local = Local::new(yard.join("furb").join("host"));
  let program = copied(&yard);
  let window = program.with_file_name("furb-window");
  window_of(&window, PROTOCOL - 1);
  let old = tokio::spawn(older(local.clone()));
  let listens = async {
    while local.dial().await.is_err() {
      sleep(Duration::from_millis(25)).await;
    }
  };
  timeout(PATIENCE, listens).await.expect("the daemon before listens in time");

  let mut upgrade = Command::new(&program);
  upgrade.args(["host", "upgrade"]).env_remove("FURB_WINDOW").kill_on_drop(true);
  upgrade.env("XDG_CACHE_HOME", &*yard).env("FURB_CONFIG_DIR", yard.join("config"));
  upgrade.stdout(process::Stdio::null()).stderr(process::Stdio::piped());
  let mut new = upgrade.spawn().unwrap();
  let mut said = BufReader::new(new.stderr.take().unwrap()).lines();
  let waits = async {
    while let Some(line) = said.next_line().await.unwrap() {
      if line.contains("the handover waits until") {
        return line;
      }
    }
    panic!("the upgrade ended before it waited")
  };
  let line = timeout(PATIENCE, waits).await.expect("the upgrade waits for the window in time");
  assert!(line.ends_with(&format!("speaks protocol {PROTOCOL}")), "{line}");
  assert!(!old.is_finished(), "the daemon that runs keeps the window of its protocol");

  window_of(&window, PROTOCOL);
  timeout(PATIENCE, old).await.expect("the handover comes in time").unwrap();
  let welcomed = async {
    loop {
      if let Ok(stream) = local.dial().await {
        let mut lines = Framed::new(stream, LinesCodec::new());
        let hello = Hello { protocol: PROTOCOL, kind: Kind::Window, name: None, role: None };
        let request = Request { id: 0, verb: Verb::Hello(hello) };
        lines.send(serde_json::to_string(&request).unwrap()).await.unwrap();
        if let Some(Ok(line)) = lines.next().await
          && let Ok(Frame::Reply { answer: Answer::Welcome { .. }, .. }) =
            serde_json::from_str(&line)
        {
          return;
        }
      }
      sleep(Duration::from_millis(25)).await;
    }
  };
  timeout(PATIENCE, welcomed).await.expect("the new daemon welcomes a window of its protocol");
  new.kill().await.unwrap();
}
