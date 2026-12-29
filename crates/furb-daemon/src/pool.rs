//! Threads that share one line of work, in which what a person waits for comes before all else.

use furb_machine::{Fault, Result};
use std::{collections::VecDeque, io, panic::{AssertUnwindSafe, catch_unwind}, sync::{Arc, Condvar, Mutex, MutexGuard, PoisonError}, thread};

/// What a lock keeps, also behind a thread that fell while it held it.
pub(crate) fn held<T>(lock: &Mutex<T>) -> MutexGuard<'_, T> { lock.lock().unwrap_or_else(PoisonError::into_inner) }

/// Does it, and says a fall of furb itself as each other fault.
pub(crate) fn caught<T>(does: impl FnOnce() -> Result<T>) -> Result<T> { catch_unwind(AssertUnwindSafe(does)).unwrap_or_else(|_| Err(Fault("furb itself failed at it".to_owned()))) }

type Work = Box<dyn FnOnce() + Send>;

struct Waits {
  of: String,
  /// Whether a person waits for it.
  first: bool,
  work: Work,
}

#[derive(Default)]
struct Line {
  all: Mutex<VecDeque<Waits>>,
  came: Condvar,
}

pub(crate) fn apart<T: Send + 'static>(name: &str, does: impl FnOnce() -> T + Send + 'static) -> io::Result<()> { thread::Builder::new().name(name.to_owned()).spawn(does).map(drop) }

#[derive(Clone)]
pub(crate) struct Pool(Arc<Line>);

impl Pool {
  /// So many threads take whatever comes, and some more only that for which a person waits: so he finds one however much all others do.
  pub(crate) fn new(name: &str, many: usize, more: usize) -> io::Result<Self> {
    let line = Arc::<Line>::default();
    for n in 0..many + more {
      let line = Arc::clone(&line);
      apart(name, move || -> ! {
        loop {
          // One piece that falls takes no thread along: a stop has one alone. Its words are in `faults`.
          drop(catch_unwind(AssertUnwindSafe(line.next(n >= many))));
        }
      })?;
    }
    Ok(Self(line))
  }

  pub(crate) fn does(&self, of: &str, first: bool, work: impl FnOnce() + Send + 'static) {
    held(&self.0.all).push_back(Waits { of: of.to_owned(), first, work: Box::new(work) });
    self.0.came.notify_all();
  }

  /// From now on a person waits for what a session has here.
  pub(crate) fn hurries(&self, of: &str) {
    held(&self.0.all).iter_mut().filter(|one| one.of == of).for_each(|one| one.first = true);
    self.0.came.notify_all();
  }
}

impl Line {
  /// Waits for the next work: the oldest for which a person waits, or else the oldest, unless this thread is for him alone. What else waits
  /// for that session goes behind all others, so one with hundreds of looks holds nobody up.
  fn next(&self, his: bool) -> Work {
    let mut all = held(&self.all);
    loop {
      if let Some(one) = all.iter().position(|one| one.first).or((!his).then_some(0)).and_then(|at| all.remove(at)) {
        all.make_contiguous().sort_by_key(|waits| waits.of == one.of);
        return one.work;
      }
      all = self.came.wait(all).unwrap_or_else(PoisonError::into_inner);
    }
  }
}
