//! Git, and what listens on a port, over the link of furb. The one here speaks with the one on another machine, each part of its bytes as a
//! line in base64, so nothing else has to answer there. The daemon there says its lines between them, each a JSON.

use crate::says;
use furb_machine::{At as _, Fault, GIT, Result, files::there, waited};
use furb_protocol::{Place, base64, bytes, far};
use serde::{Deserialize, Serialize};
use serde_json::json;
use std::{env, fs, io::{self, BufRead, Read, Write as _}, net::{Ipv4Addr, Shutdown, TcpStream}, process::{Command, Stdio}, thread};

/// So many bytes go in one line.
const PART: usize = 48 << 10;
/// In place of the words of a git: what listens there on the port behind it, or the program of that name that a kit put into `ports` of the
/// home. It ends with its stdin.
const PORT: &str = "port ";
/// How the words begin with which a furb refuses what it does not know.
const STRANGE: &str = "this is no word of git";

/// The first line of who asks, with the words of git for `ssh`, and the last one of who answers, with why it failed, or nothing. A cut
/// between two parts looks whole, so without that last one it is no end.
#[derive(Serialize, Deserialize)]
struct Says { git: String }

/// Is the `ssh` of a git here: runs these words of it on another machine. Who asks for a port there is silent for minutes, so a machine that
/// went away shows by its link within 15 s.
pub(crate) fn carries(at: &str, words: &str) -> Result<()> {
  let (mut mouth, mut ears) = far(&Place::found()?.home, at, false, if words.starts_with(PORT) { 5 } else { 15 })?;
  mouth.text(&json!(Says { git: words.to_owned() }).to_string())?;
  thread::spawn(move || parts(io::stdin(), |part| mouth.text(&part)).and_then(|()| mouth.rests()));
  let mut out = io::stdout();
  while let Some(line) = ears.line() {
    if line.starts_with('{') {
      // Where a daemon got the first line, it knows no such word.
      let why = asked(&line).or_else(|| line.starts_with("{\"refused\"").then(|| STRANGE.to_owned()));
      match why.as_deref() {
        None => continue,
        Some("") => return Ok(()),
        Some(old) if old.starts_with(STRANGE) => return Err(Fault(format!("the furb at {at} is too old for that. Type /update there"))),
        Some(why) => return Err(Fault(format!("{at} says: {why}"))),
      }
    }
    out.write_all(&bytes(&line)).and_then(|()| out.flush())?;
  }
  let why = Some(ears.ends()).filter(|why| !why.is_empty()).map_or_default(|why| format!(": {why}"));
  Err(Fault(format!("the link to {at} ended before all had arrived, so try it again{why}")))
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
    return Err(Fault("only the owner of this machine reaches its files and ports".to_owned()));
  }
  let mut its = match words.strip_prefix(PORT) {
    Some(port) => {
      let own = Place::found()?.home.0.join("ports").join(port);
      if port.contains('/') || !own.is_file() {
        return joins(port, from);
      }
      waited(own)
    }
    None => git(words)?,
  };
  let mut child = its.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn().at(words)?;
  let (gives, out, err) = (child.stdin.take(), child.stdout.take(), child.stderr.take());
  thread::spawn(move || -> io::Result<()> {
    let Some(mut gives) = gives else { return Ok(()) };
    from.lines().try_for_each(|line| gives.write_all(&bytes(&line?)))
  });
  let why = thread::spawn(move || err.map(io::read_to_string).transpose());
  out.map(|out| parts(out, |part| { says(part); Ok(()) })).transpose()?;
  let end = child.wait()?;
  let why = why.join().ok().and_then(Result::ok).flatten().unwrap_or_default();
  if end.success() { Ok(()) } else { Err(Fault(format!("{words} ended there by {end}. {}", why.trim()))) }
}

/// Joins one elsewhere with what listens on a port of this machine. Once he is gone that hears it, and a model stops there.
fn joins(port: &str, from: impl BufRead + Send + 'static) -> Result<()> {
  let to = port.parse().map_err(io::Error::other).and_then(|port: u16| TcpStream::connect((Ipv4Addr::LOCALHOST, port))).map_err(|why| Fault(format!("nothing answers on port {port} there: {why}")))?;
  let mut gives = to.try_clone()?;
  thread::spawn(move || {
    let all = from.lines().try_for_each(|line| gives.write_all(&bytes(&line?)));
    all.and(gives.shutdown(Shutdown::Both))
  });
  Ok(parts(to, |part| { says(part); Ok(()) })?)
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
        own(&["init", "-q"]).stdin(Stdio::null()).stdout(Stdio::null()).status().at(GIT[0])?;
      }
      Ok(own(&["receive-pack"]))
    }
    _ => Err(Fault(format!("{STRANGE}: {words}"))),
  }
}

/// Gives what comes as it comes, in base64.
fn parts(mut from: impl Read, mut gives: impl FnMut(String) -> io::Result<()>) -> io::Result<()> {
  let mut part = vec![0; PART];
  while let many @ 1.. = from.read(&mut part)? {
    gives(base64(part.get(..many).unwrap_or_default()))?;
  }
  Ok(())
}
