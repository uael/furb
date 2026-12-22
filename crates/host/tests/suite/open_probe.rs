//! The time that a life takes to open on a copy of a real record, as a person measures it: the
//! moment from the spawn of the life to the first event that a window of it reads, and to its
//! first reply to the standing, or to its end when its open is refused. A probe, which a person
//! runs on a copy of a record with a line of facts:
//!
//! ```sh
//! FURB_PROBE_RECORD=<copy> FURB_PROBE_DIRECTORY=<directory of the life> \
//!   cargo test -p furb-host --test suite open_probe:: -- --ignored --nocapture
//! ```
//!
//! The life keeps its record, so the probe writes to the copy and never to a record of a person.
//! To measure an open from the image, copy `<record>.image` beside the copy, and copy the whole
//! scratch directory of the record to the one of the copy, which stands in the cache of furb under
//! the digest of the path of the record. The key of an image checks only whether that directory
//! holds an entry other than `.furb-scratch`, and an open from the image makes no missing file.

#![expect(
  clippy::disallowed_methods,
  reason = "the test blocks on the runtime that tokio starts for it"
)]

use std::env;
use std::process;
use std::time::Instant;

use furb::life::Opening;
use furb_host::{Command, Life};
use futures::StreamExt;

#[tokio::test]
#[ignore = "a probe: FURB_PROBE_RECORD names a copy of a record, FURB_PROBE_DIRECTORY its folder"]
async fn the_time_to_open_a_life_on_a_record() {
  let record = env::var("FURB_PROBE_RECORD").expect("FURB_PROBE_RECORD names a record");
  let directory = env::var("FURB_PROBE_DIRECTORY").expect("FURB_PROBE_DIRECTORY names a folder");
  let config = env::temp_dir().join(format!("furb-open-probe-{}", process::id()));
  let opening = Opening {
    directory,
    record: Some(record),
    config: Some(config.display().to_string()),
    skills: Some(false),
    ..Opening::default()
  };
  let started = Instant::now();
  let life = Life::spawn(opening).expect("the life has a thread");
  let mut held = Box::pin(life.held(0));
  let shown = tokio::spawn(async move { held.next().await.map(|_| started.elapsed()) });
  let standing = life.send(Command::Standing).await;
  let answered = started.elapsed();
  eprintln!("a window read the first event in {:?}", shown.await.ok().flatten());
  eprintln!("the life answered in {:?}: {}", answered, standing.is_ok());
  life.send(Command::End).await.ok();
}
