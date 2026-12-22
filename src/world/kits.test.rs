//! The command that runs the program of a kit, and the frames that its process reads.

use std::{
  iter,
  path::{Path, PathBuf},
};

use furb_wire::protocol::Frame;
use tokio::sync::{mpsc, oneshot};

use super::{Running, UNCACHED, commanded};

/// The number of each request whose early end the process of a kit of a version reads, one told
/// before its attach and one told after it.
fn unasked(protocol: u32) -> Vec<u64> {
  let (stdin, mut lines) = mpsc::unbounded_channel();
  let (stop, _stopped) = oneshot::channel();
  let waiting = Some(Vec::new());
  let mut running = Running { stdin, protocol, waiting, keys: Vec::new(), _stop: stop };
  running.tell(Frame::Unasked { life: String::new(), ask: 1 });
  assert!(lines.try_recv().is_err(), "a frame waits for the attach of the process");
  running.attach();
  running.tell(Frame::Unasked { life: String::new(), ask: 2 });
  let frames = iter::from_fn(|| lines.try_recv().ok());
  frames
    .map(|line| match serde_json::from_str(&line) {
      Ok(Frame::Unasked { ask, .. }) => ask,
      other => panic!("no early end of a request: {other:?}"),
    })
    .collect()
}

#[test]
fn a_process_hears_the_early_end_of_a_request_unless_the_version_of_its_hello_did_not_have_it() {
  assert_eq!(unasked(90), [1, 2]);
  assert!(unasked(89).is_empty(), "a version from before the frame reads none");
}

#[test]
fn a_module_that_uv_runs_takes_the_cache_of_uv_whatever_a_project_above_it_says() {
  let program = Path::new("/kits/web/process.py");
  let script: &[&str] = &["run", "--quiet", "--script"];
  let command = commanded(Some((PathBuf::from("uv"), script)), program);
  let said =
    command.as_std().get_envs().find(|(name, _)| *name == UNCACHED).and_then(|(_, value)| value);
  assert_eq!(said.and_then(|one| one.to_str()), Some("false"));
  let plain = commanded(None, program);
  assert!(
    plain.as_std().get_envs().all(|(name, _)| name != UNCACHED),
    "a program on no runner takes no setting of uv"
  );
}
