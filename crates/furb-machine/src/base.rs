//! What [`crate`] offers beside its two parts: a fault, words for a person, the clock and a lock.
use crate::Fault;
use rustix::process::{Resource, Rlimit, getrlimit, setrlimit};
use std::{any::type_name, error::Error, fmt, fs::{self, File, TryLockError}, io, mem::MaybeUninit, path::Path, time::{SystemTime, UNIX_EPOCH}};

pub(crate) fn at<E: fmt::Display>(place: impl AsRef<Path>) -> impl Fn(E) -> Fault {
  move |why| Fault(format!("{}: {why}", place.as_ref().display()))
}

pub(crate) fn from<E: Error + 'static>(why: &E) -> Fault {
  let from = type_name::<E>().split("::").next().unwrap_or_default();
  // The library of Rust passes on what the system says, and its own name, as `core`, tells nobody anything.
  Fault(format!("{}: {why}", if ["alloc", "core", "std"].contains(&from) { "the system" } else { from }))
}

pub(crate) fn homed(home: &Path, text: &str) -> String {
  let Some(home) = home.to_str().map(|home| home.trim_end_matches('/')).filter(|home| !home.is_empty()) else { return text.to_owned() };
  let named = |sign: char| sign.is_alphanumeric() || matches!(sign, '/' | '.' | '-' | '_');
  let mut parts = text.split(home);
  let mut told = parts.next().unwrap_or_default().to_owned();
  for rest in parts {
    // A sign of a name at either side makes it a part of another path, such as `/home/ada` in `/home/adam`.
    let other = told.ends_with(named) || rest.starts_with(|sign| sign != '/' && named(sign));
    told.push_str(if other { home } else { "~" });
    told.push_str(rest);
  }
  told
}

pub(crate) fn now() -> f64 {
  SystemTime::now().duration_since(UNIX_EPOCH).map_or(0.0, |since| since.as_secs_f64())
}

pub(crate) fn zone(at: f64) -> i32 {
  #[expect(clippy::cast_possible_truncation, reason = "a moment of the clock is no larger")]
  let at = at as i64;
  let mut told = MaybeUninit::<libc::tm>::zeroed();
  #[expect(unsafe_code, reason = "the standard library does not know the zone")]
  // SAFETY: both point to values of this function.
  let _same = unsafe { libc::localtime_r(&raw const at, told.as_mut_ptr()) };
  #[expect(unsafe_code, reason = "the standard library does not know the zone")]
  // SAFETY: all zeros are a `tm`, so it is one also when the call failed.
  let told = unsafe { told.assume_init() };
  i32::try_from(told.tm_gmtoff).unwrap_or(0)
}

/// With more work than cores 30 ms of work took 240 ms, and 30 ms once the thread had this class. Linux lets nobody take a better turn who has no
/// right to it.
pub(crate) fn goes_first() {
  #[cfg(target_os = "macos")]
  #[expect(unsafe_code, reason = "no safe call gives a thread its class")]
  // SAFETY: it takes two numbers and no pointer, and changes nothing but the turn of the thread that calls it.
  let _refused = unsafe { libc::pthread_set_qos_class_self_np(libc::qos_class_t::QOS_CLASS_USER_INITIATED, 0) };
}

/// macOS takes no number above this, which stands for its `OPEN_MAX`.
const FILES: u64 = 10_240;

pub(crate) fn opens_many() -> io::Result<()> {
  let now = getrlimit(Resource::Nofile);
  let most = now.maximum.map_or(FILES, |hard| hard.min(FILES));
  if now.current.is_none_or(|soft| soft >= most) {
    return Ok(());
  }
  Ok(setrlimit(Resource::Nofile, Rlimit { current: Some(most), ..now })?)
}

pub(crate) fn opened(path: &Path) -> io::Result<File> { fs::OpenOptions::new().read(true).write(true).create(true).truncate(false).open(path) }

pub(crate) fn held(path: &Path) -> io::Result<Option<File>> {
  let file = opened(path)?;
  match file.try_lock() {
    Ok(()) => Ok(Some(file)),
    Err(TryLockError::WouldBlock) => Ok(None),
    Err(TryLockError::Error(why)) => Err(why),
  }
}
