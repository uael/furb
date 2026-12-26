//! The links to the faces: one thread reads what each says, and one writes what it is told.

use crate::{core::{Happened, Whom}, site::shared};
use furb_protocol::{Line, Told, What};
use std::{env, fs, io::{BufRead as _, BufReader, Write as _}, mem, net::Shutdown, os::unix::net::{UnixListener, UnixStream}, sync::{Arc, atomic::{AtomicUsize, Ordering}, mpsc::{self, Sender}}, thread};

/// A face that leaves so many bytes unread is cut off. It comes back after the last row that it has.
const UNREAD: usize = 16 << 20;

/// The way to one face.
pub(crate) struct Mouth {
  lines: Sender<Vec<u8>>,
  unread: Arc<AtomicUsize>,
  link: UnixStream,
}

impl Mouth {
  pub(crate) fn say(&self, told: &Told) {
    let Ok(mut line) = serde_json::to_vec(told) else { return };
    line.push(b'\n');
    if self.unread.fetch_add(line.len(), Ordering::Relaxed) > UNREAD {
      drop(self.link.shutdown(Shutdown::Both));
    }
    drop(self.lines.send(line));
  }
}

/// Takes each face that comes.
pub(crate) fn listen(socket: &UnixListener, owner: &str, says: &Sender<Happened>, joins: &Sender<(u64, Mouth)>) {
  for (face, link) in (1..).zip(socket.incoming()) {
    let Ok(link) = link else { continue };
    let (who, says, joins) = (owner.to_owned(), says.clone(), joins.clone());
    let served = thread::Builder::new().name("face".to_owned()).stack_size(1 << 20).spawn(move || serve(face, link, who, &says, &joins));
    drop(served);
  }
}

fn serve(face: u64, stream: UnixStream, owner: String, says: &Sender<Happened>, joins: &Sender<(u64, Mouth)>) {
  let (Ok(own), Ok(mut out)) = (stream.try_clone(), stream.try_clone()) else { return };
  let (lines, rest) = mpsc::channel::<Vec<u8>>();
  let unread = Arc::new(AtomicUsize::new(0));
  let left = Arc::clone(&unread);
  let writes = thread::Builder::new().name("tells".to_owned()).stack_size(1 << 20).spawn(move || {
    for line in rest {
      if out.write_all(&line).is_err() {
        break;
      }
      left.fetch_sub(line.len(), Ordering::Relaxed);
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
        let key = serde_json::from_slice::<serde_json::Value>(&line).ok().and_then(|line| Some(line.get("key")?.as_str()?.to_owned())).unwrap_or_default();
        drop(says.send(Happened::Answered { whom: Whom::Face(face), told: Told::refused(key, format!("this line says nothing that furb knows: {why}")) }));
      }
    }
    line.clear();
  }
  drop(says.send(Happened::Left { face }));
}
