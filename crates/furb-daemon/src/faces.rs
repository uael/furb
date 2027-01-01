//! The links to the faces: one thread reads what each says, and one writes what it is told.

use crate::{core::{Happened, Whom}, site::shared};
use furb_machine::aside;
use furb_protocol::{Line, Told, What};
use std::{env, fs, io::{self, BufRead as _, BufReader, ErrorKind, Read, Write as _}, mem, net::Shutdown, path::Path, os::unix::net::{UnixListener, UnixStream}, sync::{Arc, atomic::{AtomicUsize, Ordering}, mpsc::{self, Sender}}, thread, time::Duration};

/// A face that leaves so many bytes unread is cut off, and comes back after its last row. A line that it says is no longer either.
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

/// A read of macOS can sleep on past the end of its link, once in some thousand, and nothing wakes it: so it looks again after `AGAIN`.
struct Looks(UnixStream);

const AGAIN: Duration = Duration::from_secs(5);

impl Read for Looks {
  fn read(&mut self, into: &mut [u8]) -> io::Result<usize> {
    loop {
      match self.0.read(into) {
        Err(why) if why.kind() == ErrorKind::WouldBlock => {}
        got => return got,
      }
    }
  }
}

pub(crate) fn listen(socket: &UnixListener, owner: &str, says: &Sender<Happened>, joins: &Sender<(u64, Mouth)>) {
  for (face, link) in (1..).zip(socket.incoming()) {
    let Ok(link) = link else { continue };
    let (who, says, joins) = (owner.to_owned(), says.clone(), joins.clone());
    aside("face", move || serve(face, link, who, &says, &joins), |_| ());
  }
}

fn serve(face: u64, stream: UnixStream, owner: String, says: &Sender<Happened>, joins: &Sender<(u64, Mouth)>) {
  let (Ok(own), Ok(mut out)) = (stream.try_clone(), stream.try_clone()) else { return };
  let (lines, rest) = mpsc::channel::<Vec<u8>>();
  let unread = Arc::new(AtomicUsize::new(0));
  let left = Arc::clone(&unread);
  aside("tells", move || {
    for line in rest {
      if out.write_all(&line).is_err() {
        break;
      }
      left.fetch_sub(counts(&line), Ordering::Relaxed);
    }
  }, |_| ());
  if joins.send((face, Mouth { lines, unread, link: own })).is_err() {
    return;
  }
  drop(says.send(Happened::Joined { face, who: owner }));
  let (mut guest, home) = (false, env::home_dir().unwrap_or_default());
  stream.set_read_timeout(Some(AGAIN)).unwrap_or_default(); // one whose other end is gone takes none, and needs none
  let (mut reads, mut line) = (BufReader::new(Looks(stream)), Vec::new());
  while reads.by_ref().take(UNREAD as u64).read_until(b'\n', &mut line).is_ok_and(|size| size > 0) {
    // The rest of a longer one is read and forgotten: a face that lost its link for it would come back and say it again.
    let long = line.len() == UNREAD && !line.ends_with(b"\n") && reads.skip_until(b'\n').is_ok();
    match serde_json::from_slice::<Line>(&line) {
      Ok(mut line) => {
        // A folder counts from his home, for who knows nothing else. One project has one name, also behind a link and for each worktree.
        if let What::Begin { folder, .. } | What::Sessions { folder: Some(folder), .. } = &mut line.what && !folder.as_os_str().is_empty() {
          *folder = home.join(folder.strip_prefix("~").unwrap_or(folder)).components().collect();
        }
        if let What::Begin { origin: Some(origin), .. } = &mut line.what {
          origin.top = home.join(Path::new(&origin.top).strip_prefix("~").unwrap_or(Path::new(&origin.top))).to_string_lossy().into_owned();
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
        let text = String::from_utf8_lossy(&line);
        let key = text.split_once("\"key\":").and_then(|(_, rest)| rest.split('"').nth(1)).unwrap_or_default().to_owned();
        let why = if long { "this line has more than 16 MB".to_owned() } else { format!("this line says nothing that furb knows: {why}") };
        drop(says.send(Happened::Answered { whom: Whom::Face(face), told: Told::refused(key, why) }));
      }
    }
    line = Vec::new();
  }
  drop(says.send(Happened::Left { face }));
}
