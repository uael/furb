//! Git over the link of furb. The one here speaks with the one on another machine, each part of its bytes as a line in base64, so where
//! furb answers nothing else has to: no server of git, and no other way in. The daemon there says its lines between them, each a JSON.

use crate::says;
use furb_machine::{Fault, GIT, Result, files::there, waited};
use furb_protocol::{Place, base64, bytes, far};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::{env, fs, io::{self, BufRead, Read, Write as _}, process::{Command, Stdio}, thread};

/// So many bytes go in one line.
const PART: usize = 48 << 10;

/// The first line of who asks, with the words that git gives to `ssh`, and the last one of who answers, with why it failed, or nothing. A cut
/// between two parts looks whole, so what ends without that last one is no end.
#[derive(Serialize, Deserialize)]
struct Says { git: String }

/// Is the `ssh` of a git here: runs these words of it on another machine.
pub(crate) fn carries(at: &str, words: &str) -> Result<()> {
  let (mut mouth, mut ears) = far(&Place::found()?.home, at, false)?;
  mouth.text(&json!(Says { git: words.to_owned() }).to_string())?;
  thread::spawn(move || parts(io::stdin(), |part| mouth.text(&part)).and_then(|()| mouth.rests()));
  let mut out = io::stdout();
  while let Some(line) = ears.line() {
    if line.starts_with('{') {
      if let Ok(Says { git }) = serde_json::from_str(&line) {
        return if git.is_empty() { Ok(()) } else { Err(Fault(format!("{at} says: {git}"))) };
      }
      // Its daemon got the first line, and knows no such word.
      if line.starts_with("{\"refused\"") {
        return Err(Fault(format!("the furb at {at} is too old to take files. Update it there: it does so by itself, or run the line that installs it")));
      }
      continue;
    }
    out.write_all(&bytes(&line)).and_then(|()| out.flush())?;
  }
  let why = Some(ears.ends()).filter(|why| !why.is_empty()).map_or_default(|why| format!(": {why}"));
  Err(Fault(format!("the link to {at} ended before all files had arrived, so try it again{why}")))
}

/// The words of a git elsewhere, when a line asks for one here.
pub(crate) fn asked(line: &str) -> Option<String> { serde_json::from_str(line).ok().map(|Says { git }| git) }

/// Runs a git here for one elsewhere, and says how it ended.
pub(crate) fn serves(words: &str, from: impl BufRead + Send + 'static) {
  says(json!(Says { git: runs(words, from).err().map_or_default(|Fault(why)| why) }));
}

fn runs(words: &str, from: impl BufRead + Send + 'static) -> Result<()> {
  // It would reach all that the owner has, and not one project.
  if env::var_os("FURB_AS").is_some_and(|who| !who.is_empty()) {
    return Err(Fault("only the owner of this machine sends files to it".to_owned()));
  }
  let mut child = git(words)?.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().map_err(|why| Fault(format!("git did not start on that machine: {why}")))?;
  let (gives, out, err) = (child.stdin.take(), child.stdout.take(), child.stderr.take());
  thread::spawn(move || -> io::Result<()> {
    let Some(mut gives) = gives else { return Ok(()) };
    from.lines().try_for_each(|line| gives.write_all(&bytes(&line?)))
  });
  let why = thread::spawn(move || err.map(io::read_to_string).transpose());
  out.map(|out| parts(out, |part| { says(part); Ok(()) })).transpose()?;
  let end = child.wait()?;
  let why = why.join().ok().and_then(Result::ok).flatten().unwrap_or_default();
  if end.success() { Ok(()) } else { Err(Fault(if why.trim().is_empty() { format!("git ended there by {end}") } else { why.trim().to_owned() })) }
}

/// The git for the words that one gives to `ssh`. A repository that is not here yet begins empty.
fn git(words: &str) -> Result<Command> {
  let (verb, path) = words.split_once(' ').unwrap_or_default();
  let path = path.trim();
  let path = path.strip_prefix('\'').and_then(|path| path.strip_suffix('\'')).unwrap_or(path).replace("'\\''", "'").replace("'\\!'", "!");
  let path = path.strip_prefix("~/").and_then(|rest| Some(env::home_dir()?.join(rest))).unwrap_or_else(|| path.into());
  let own = |words: &[&str]| { let mut git = waited(GIT[0]); git.args(&GIT[1..]).args(words).arg(&path); git };
  match verb {
    "git-upload-pack" => Ok(own(&["-c", "uploadpack.allowAnySHA1InWant=true", "upload-pack"])), // a newer answer moves the name of the commit
    "git-receive-pack" => {
      if there(fs::read_dir(&path))?.is_none_or(|mut all| all.next().is_none()) {
        own(&["init", "-q"]).stdin(Stdio::null()).stdout(Stdio::null()).status().map_err(|why| Fault(format!("git did not start on that machine: {why}")))?;
      }
      Ok(own(&["receive-pack"]))
    }
    _ => Err(Fault(format!("this is no word of git: {words}"))),
  }
}

/// Gives what comes as it comes, in base64.
fn parts(mut from: impl Read, mut gives: impl FnMut(String) -> io::Result<()>) -> io::Result<()> {
  let mut part = vec![0; PART];
  loop {
    let many = from.read(&mut part)?;
    if many == 0 {
      return Ok(());
    }
    gives(base64(part.get(..many).unwrap_or_default()))?;
  }
}
