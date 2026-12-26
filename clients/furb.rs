//! furb from Rust: open a session, say, ask for a typed value, read what comes, stop.
//!
//! Copy this file beside yours. It needs the program furb, `serde` and `serde_json`.
//!
//! ```ignore
//! let slow: Vec<String> = Session::of(".")?.ask("Which tests take over a second?", "list[str]", None)?;
//! ```
#![allow(dead_code, reason = "a program uses only a part of it")]

use serde::de::DeserializeOwned;
use serde_json::{Value, json};
use std::collections::BTreeMap;
use std::hash::{BuildHasher as _, RandomState};
use std::io::{self, BufRead as _, BufReader, Lines, Write as _};
use std::process::{Child, ChildStdout, Command, Stdio};
use std::{env, fmt, fs, path::Path, time::Instant, vec};

/// Why furb did not do it, inside of the `io::Error`, with what the program of a `run()` had `printed` before.
#[derive(Debug)]
pub struct Fault {
  pub why: String,
  pub printed: String,
}

impl fmt::Display for Fault {
  fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result { f.write_str(&self.why) }
}

impl std::error::Error for Fault {}

/// One line to furb, and all that comes behind it, until it is dropped.
struct Link {
  line: Value,
  furb: Child,
  told: Lines<BufReader<ChildStdout>>,
}

fn joins(line: &Value) -> io::Result<(Child, Lines<BufReader<ChildStdout>>)> {
  let mut furb = Command::new(env::var_os("FURB").unwrap_or_else(|| "furb".into())).arg("link").stdin(Stdio::piped()).stdout(Stdio::piped()).spawn()?;
  // One that ended already says why on stderr.
  drop(furb.stdin.as_mut().map(|stdin| stdin.write_all(format!("{line}\n").as_bytes())));
  let told = furb.stdout.take().ok_or_else(|| io::Error::other("furb has no stdout"))?;
  Ok((furb, BufReader::new(told).lines()))
}

impl Link {
  fn new(what: &str, session: &str, key: Option<&str>, more: Value) -> io::Result<Self> {
    let key = key.map_or_else(|| format!("{:016x}", RandomState::new().hash_one(Instant::now())), str::to_owned);
    let mut line = json!({"key": key, "in": session, "by": env::var("FURB_SESSION").unwrap_or_default(), "do": what});
    for (name, value) in more.as_object().into_iter().flatten() {
      line[name] = value.clone();
    }
    let (furb, told) = joins(&line)?;
    Ok(Self { line, furb, told })
  }

  /// What comes next of a kind. When furb begins anew meanwhile, the line is said again, and by its key it counts once.
  fn hears(&mut self, wanted: &str) -> io::Result<Value> {
    loop {
      let Some(text) = self.told.next() else {
        if !self.furb.wait()?.success() {
          return Err(io::Error::other("furb link ended, and said why on stderr"));
        }
        (self.furb, self.told) = joins(&self.line)?;
        continue;
      };
      let Some((kind, what)) = serde_json::from_str::<BTreeMap<String, Value>>(&text?)?.pop_first() else { continue };
      let own = what["key"] == self.line["key"];
      if own && kind == "refused" {
        let text = |name: &str| what[name].as_str().unwrap_or_default().to_owned();
        return Err(io::Error::other(Fault { why: text("why"), printed: text("printed") }));
      }
      if kind == wanted && (own || kind == "rows") {
        return Ok(what);
      }
    }
  }
}

impl Drop for Link {
  fn drop(&mut self) {
    // One that ended by itself is no fault.
    drop(self.furb.kill().and_then(|()| self.furb.wait()));
  }
}

fn given<T: DeserializeOwned>(what: &str, session: &str, key: Option<&str>, more: Value) -> io::Result<T> { Ok(serde_json::from_value(Link::new(what, session, key, more)?.hears("given")?["value"].take())?) }

/// Each open session of this machine, or of the project of a folder: its `id`, `name`, `folder`, what it `does` and more.
pub fn sessions(folder: Option<&Path>) -> io::Result<Vec<Value>> { given("sessions", "", None, json!({"folder": folder.map(fs::canonicalize).transpose()?})) }

/// A session of furb, which a person can have open too.
pub struct Session {
  /// Its id, or its name. One from any folder is `Session { id: "red door".into() }`.
  pub id: String,
}

impl Session {
  /// The last one of a folder, which a person can have open there too. With none there it begins.
  pub fn of(folder: impl AsRef<Path>) -> io::Result<Self> {
    let here = fs::canonicalize(folder)?;
    let last = sessions(Some(&here))?.into_iter().filter(|one| one["folder"] == json!(here)).max_by(|a, b| a["last"].as_f64().unwrap_or(0.0).total_cmp(&b["last"].as_f64().unwrap_or(0.0)));
    last.map_or_else(|| Self::begin(&here, ""), |one| Ok(Self { id: one["id"].as_str().unwrap_or_default().to_owned() }))
  }

  /// One more in a folder, beside those that are there, with a name or an empty text.
  pub fn begin(folder: impl AsRef<Path>, name: &str) -> io::Result<Self> {
    let one: Value = given("begin", "", None, json!({"folder": fs::canonicalize(folder)?, "name": name}))?;
    Ok(Self { id: one["id"].as_str().unwrap_or_default().to_owned() })
  }

  /// The answer, as a value of a type in the words of Python, such as `list[str]` for a `Vec<String>`. It can take minutes. With a key it is asked once:
  /// the same key gives the same answer again.
  pub fn ask<T: DeserializeOwned>(&self, text: &str, kind: &str, key: Option<&str>) -> io::Result<T> { given("ask", &self.id, key, json!({"text": text, "type": kind})) }

  /// Tell it something and go on.
  pub fn say(&self, text: &str, key: Option<&str>) -> io::Result<()> { Link::new("say", &self.id, key, json!({"text": text}))?.hears("kept").map(drop) }

  /// Run a program in it with no model between, for what that printed.
  pub fn run(&self, code: &str) -> io::Result<String> { given("run", &self.id, None, json!({"code": code})) }

  /// Stop all that goes on there. What was done stays.
  pub fn stop(&self) -> io::Result<()> { self.run("stop()").map(drop) }

  /// Each row from this call on, behind the `last` ones before it.
  pub fn watch(&self, last: u32) -> io::Result<Watch> {
    let mut link = Link::new("open", &self.id, None, json!({"most": last}))?;
    link.hears("kept")?; // from here on nothing is missed, so what you say next is heard here
    Ok(Watch { link, rows: Vec::new().into_iter() })
  }
}

/// What comes, until it is dropped: `row`, `at`, and in `did` what it is. Pass over one that you do not know.
pub struct Watch {
  link: Link,
  rows: vec::IntoIter<Value>,
}

impl Iterator for Watch {
  type Item = io::Result<Value>;

  fn next(&mut self) -> Option<Self::Item> {
    loop {
      if let Some(row) = self.rows.next() {
        self.link.line["after"] = row["row"].clone();
        return Some(Ok(row));
      }
      match self.link.hears("rows").and_then(|mut told| Ok(serde_json::from_value::<Vec<Value>>(told["rows"].take())?)) {
        Ok(rows) => self.rows = rows.into_iter(),
        Err(why) => return Some(Err(why)),
      }
    }
  }
}
