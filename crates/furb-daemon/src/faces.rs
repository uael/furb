//! The links to the faces: one thread reads what each says, and one writes what it is told.

use crate::{core::{Happened, Whom}, pool::apart, site::shared};
use furb_protocol::{Line, Told, What};
use std::{env, fs, io::{BufRead as _, BufReader, Write as _}, mem, net::Shutdown, os::unix::net::{UnixListener, UnixStream}, sync::{Arc, atomic::{AtomicUsize, Ordering}, mpsc::{self, Sender}}, thread, time::Duration};

/// A face that leaves so many bytes unread is cut off. It comes back after the last row that it has.
const UNREAD: usize = 16 << 20;

/// What a line counts of them. All that came while a face was away is one line, for which a slow network needs its time.
fn counts(line: &[u8]) -> usize { line.len().min(1 << 20) }

pub(crate) struct Mouth {
  lines: Sender<Vec<u8>>,
  unread: Arc<AtomicUsize>,
  link: UnixStream,
}

impl Mouth {
  pub(crate) fn say(&self, told: &Told) {
    let Ok(mut line) = serde_json::to_vec(told) else { return };
    line.push(b'\n');
    if self.unread.fetch_add(counts(&line), Ordering::Relaxed) > UNREAD {
      drop(self.link.shutdown(Shutdown::Both));
    }
    drop(self.lines.send(line));
  }

  /// Waits until all is written, for a face that reads. The thread that writes holds `unread` as long.
  pub(crate) fn ends(self) {
    drop(self.lines);
    (0..5000).take_while(|_| Arc::strong_count(&self.unread) > 1).for_each(|_| thread::sleep(Duration::from_millis(1)));
  }
}

pub(crate) fn listen(socket: &UnixListener, owner: &str, says: &Sender<Happened>, joins: &Sender<(u64, Mouth)>) {
  for (face, link) in (1..).zip(socket.incoming()) {
    let Ok(link) = link else { continue };
    let (who, says, joins) = (owner.to_owned(), says.clone(), joins.clone());
    drop(apart("face", move || serve(face, link, who, &says, &joins)));
  }
}

fn serve(face: u64, stream: UnixStream, owner: String, says: &Sender<Happened>, joins: &Sender<(u64, Mouth)>) {
  let (Ok(own), Ok(mut out)) = (stream.try_clone(), stream.try_clone()) else { return };
  let (lines, rest) = mpsc::channel::<Vec<u8>>();
  let unread = Arc::new(AtomicUsize::new(0));
  let left = Arc::clone(&unread);
  let writes = apart("tells", move || {
    for line in rest {
      if out.write_all(&line).is_err() {
        break;
      }
      left.fetch_sub(counts(&line), Ordering::Relaxed);
    }
  });
  if writes.is_err() || joins.send((face, Mouth { lines, unread, link: own })).is_err() {
    return;
  }
  drop(says.send(Happened::Joined { face, who: owner }));
  let (mut guest, home) = (false, env::home_dir().unwrap_or_default());
  let mut reads = BufReader::new(stream);
  let mut line = Vec::new();
  while reads.read_until(b'\n', &mut line).is_ok_and(|size| size > 0) {
    match serde_json::from_slice::<Line>(&line) {
      Ok(mut line) => {
        // A folder counts from the home of the person, for who knows nothing else here. One project has one name, also behind a link and for each worktree.
        if let What::Begin { folder, .. } | What::Sessions { folder: Some(folder), .. } = &mut line.what && !folder.as_os_str().is_empty() {
          *folder = home.join(folder.strip_prefix("~").unwrap_or(folder)).components().collect();
        }
        if let What::Sessions { folder: Some(folder), .. } = &mut line.what && let Ok(real) = fs::canonicalize(&*folder) {
          *folder = shared(&real);
        }
        let other = if let What::As { who } = &line.what && !mem::replace(&mut guest, true) { Some(who.clone()) } else { None };
        drop(says.send(Happened::Line { whom: Whom::Face(face), line }));
        if let Some(who) = other {
          drop(says.send(Happened::Joined { face, who }));
        }
      }
      Err(why) => {
        let key = serde_json::from_slice::<serde_json::Value>(&line).map_or_default(|line| line.get("key").and_then(|key| key.as_str()).unwrap_or_default().to_owned());
        drop(says.send(Happened::Answered { whom: Whom::Face(face), told: Told::refused(key, format!("this line says nothing that furb knows: {why}")) }));
      }
    }
    line.clear();
  }
  drop(says.send(Happened::Left { face }));
}
