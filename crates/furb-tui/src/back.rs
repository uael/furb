//! back: how this window comes back once the terminal itself began anew, as after a restart of the machine. Such a terminal gives each window a secret, with
//! which the window tells it by OSC 7577 which command opens the session again.
use furb_client::face::SECRET;
use furb_machine::now;
use furb_protocol::{Place, at};
use sha2::{Digest as _, Sha256};
use std::{env, fmt, fs, path::Path, process};

const SIGNS: &[u8; 64] = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
/// The most bytes that a terminal reads of one word.
const MOST: usize = 2048;

pub(crate) struct Back {
  secret: String,
  /// The program with the words that lead to this home, before the id of the session.
  command: Vec<String>,
  session: String,
}

impl Back {
  /// None where the terminal opens nothing again, and for somebody who was let in, whose way in no command holds.
  pub(crate) fn found(place: &Place) -> Option<Self> {
    let set = |name: &str| env::var(name).ok().filter(|value| !value.is_empty());
    let secret = set(SECRET).filter(|_| set("FURB_AS").is_none())?;
    let real = |one: &Path| fs::canonicalize(one).ok();
    // What he calls `furb` is the name that a terminal knows and that an update leaves in place. Any other program comes back by its path.
    let named = env::split_paths(&env::var_os("PATH")?).map(|folder| folder.join("furb")).find(|one| one.exists());
    let mut command = vec![if named.is_some_and(|one| real(&one) == real(&place.program)) { "furb".to_owned() } else { place.program.to_str()?.to_owned() }];
    if env::home_dir().is_none_or(|home| home.join(".furb/home") != place.home.0) {
      command.extend(["--home".to_owned(), fs::canonicalize(&place.home.0).ok()?.to_str()?.to_owned()]);
    }
    command.extend(at().into_iter().flat_map(|machine| ["--at".to_owned(), machine]));
    Some(Self { secret, command, session: String::new() })
  }

  /// What the terminal hears once another session stands in the window.
  pub(crate) fn opens(&mut self, session: String) -> String {
    self.session = session;
    self.tells()
  }

  /// The same once more, as after another program had the terminal and could say its own.
  pub(crate) fn tells(&self) -> String {
    if self.session.is_empty() {
      return self.ends();
    }
    let words: Vec<_> = self.command.iter().chain([&self.session]).map(|word| base64(word)).collect();
    self.signs(&format!("argv={}", words.join(",")))
  }

  /// That nothing comes back, since the person closed the window.
  pub(crate) fn ends(&self) -> String { self.signs("clear=1") }

  fn signs(&self, what: &str) -> String { signed(&format!("pid={}:time={:.0}:{what}", process::id(), now().floor()), &self.secret) }
}

/// A word as the terminal takes it: whoever does not have the secret cannot say it.
fn signed(body: &str, secret: &str) -> String {
  let sign = Sha256::digest(format!("{body}:{secret}"));
  let sign = fmt::from_fn(|to| sign.iter().try_for_each(|byte| write!(to, "{byte:02x}")));
  if body.len() > MOST - 80 { String::new() } else { format!("\x1b]7577;{body}:mac={sign}\x1b\\") }
}

fn base64(word: &str) -> String {
  word.as_bytes().chunks(3).flat_map(|three| {
    let bits = three.iter().fold(0, |bits, byte| bits << 8 | usize::from(*byte)) << (8 * (3 - three.len()));
    (0..4).map(move |at| if at > three.len() { '=' } else { SIGNS.get(bits >> (18 - 6 * at) & 63).map_or('=', |sign| char::from(*sign)) })
  }).collect()
}

#[cfg(test)]
mod tests {
  use super::*;

  #[test]
  fn a_word_is_signed_as_the_protocol_shows_it() {
    assert_eq!(signed("pid=74877:time=1795543200:clear=1", "dummy-token-replace-me"), "\x1b]7577;pid=74877:time=1795543200:clear=1:mac=c30603369f98fef581a4098be889175b0c74f0641e49f8b25f4326cb38f97c93\x1b\\");
    assert_eq!(["furb", "--home", "/a b", ""].map(base64), ["ZnVyYg==", "LS1ob21l", "L2EgYg==", ""]);
  }
}
