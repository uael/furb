//! The programs of kits that talk with a face: a sign-in at a provider, as `kits/PROVIDER.md` says, and what a window begins on the machine of
//! its session. Nothing that the person types stays here.

use crate::{pool::held, core::{Happened, Whom}, kits::python, looks, settings::{each, text}, site::{Asks, Info, Site}};
use furb_machine::{Fault, Result, aside, here};
use furb_protocol::{Scope, Told};
use serde_json::{Value, json};
use std::{collections::BTreeMap, io::{self, BufRead as _, BufReader, Write as _}, path::Path, process::{ChildStdin, Stdio}, sync::{Mutex, mpsc::{Receiver, SyncSender, sync_channel}}, thread};

/// So many lines wait for a program that reads none.
const MOST: usize = 1000;

/// A face, and the key of its line.
type Of = (u64, String);

/// Those that run, by the face and the key that began them. Once its sender goes the stdin of one closes, by which it ends, and a sign-in with
/// none is through and waits for the list that shows its account. The second lock is for who writes settings, since the loop takes the first.
#[derive(Default)]
pub(crate) struct Logins(Mutex<BTreeMap<Of, Option<SyncSender<String>>>>, Mutex<()>);

fn gives(mut stdin: ChildStdin, takes: Receiver<String>) { aside("gives", move || while takes.recv().is_ok_and(|line| writeln!(stdin, "{line}").is_ok()) {}, |_| ()); }

impl Logins {
  /// Makes its place before the program stands, so a face that leaves meanwhile ends it too.
  pub(crate) fn begins(&self, of: &Of) -> Receiver<String> {
    let (gives, takes) = sync_channel(MOST);
    held(&self.0).insert(of.clone(), Some(gives));
    takes
  }

  /// Runs a program of a kit to its end, and tells the face each line of it.
  pub(crate) fn plays(&self, site: &Site, of: &Of, info: &Info, (kit, file, words): (&str, &str, &[String]), takes: Receiver<String>, say: &impl Fn(Happened)) {
    let whom = Whom::Face(of.0);
    let plays = || -> Result<()> {
      let counts = site.counts(info);
      let program = counts.kit(kit)?.0.join(file);
      if Path::new(file).file_name().is_none_or(|name| name != file) || !program.is_file() {
        return Err(Fault(format!("the kit {kit} has no {file} on {}", here())));
      }
      let mut child = python(&[], site.env(&counts, false)).arg(program).args(words).stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::piped()).spawn()?;
      let (Some(stdin), Some(stdout), Some(stderr)) = (child.stdin.take(), child.stdout.take(), child.stderr.take()) else { return Ok(()) };
      gives(stdin, takes);
      let last = thread::spawn(|| BufReader::new(stderr).lines().map_while(io::Result::ok).filter(|line| !line.is_empty()).last());
      for line in BufReader::new(stdout).lines().map_while(io::Result::ok) {
        let line = serde_json::from_str(&line).unwrap_or_else(|_| line.into());
        say(Happened::Answered { whom: whom.clone(), told: Told::Line { key: of.1.clone(), line } });
      }
      let end = child.wait()?;
      if end.success() { Ok(()) } else { Err(Fault(last.join().ok().flatten().unwrap_or_else(|| end.to_string()))) }
    };
    let done = plays();
    held(&self.0).remove(of);
    let told = done.map_or_else(|why| Told::refused(of.1.clone(), why.0), |()| Told::Given { key: of.1.clone(), value: Value::Null });
    say(Happened::Answered { whom, told });
  }

  /// Signs in to its end, and tells the face each step.
  pub(crate) fn runs(&self, site: &Site, of: &Of, account: (&str, &str), takes: Receiver<String>, say: &impl Fn(Happened)) {
    let (face, key) = of.clone();
    let (done, out) = (self.talks(site, of, account, takes, say), account.1.starts_with('-'));
    let renews = || say(Happened::Offers(site.renewed(0.0)));
    let well = done.is_ok();
    // The list that shows the account comes before the end, or the face goes on with the one of before. One provider can hold it for long, so
    // what needs no list ends at once.
    if well && !out {
      say(Happened::Answered { whom: Whom::Face(face), told: Told::Signs { key: key.clone(), open: String::new(), says: "One moment, your accounts are read anew".to_owned(), asks: String::new() } });
      renews();
    }
    held(&self.0).remove(of);
    let told = match done {
      Ok(says) => Told::Given { key, value: says.into() },
      Err(why) => Told::refused(key, why.0),
    };
    say(Happened::Answered { whom: Whom::Face(face), told });
    if well && out { renews(); }
  }

  fn talks(&self, site: &Site, of: &Of, (service, name): (&str, &str), typed: Receiver<String>, say: &impl Fn(Happened)) -> Result<String> {
    let counts = site.counts(&Info::default());
    let Asks { by: kit, program, settings, .. } = site.provider(&counts, &format!("{service}/"))?;
    let mut child = python(&[], site.env(&counts, false)).arg(program).args(["login", service, name])
      .stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null()).spawn()?;
    let (Some(mut stdin), Some(takes)) = (child.stdin.take(), child.stdout.take()) else { return Ok(String::new()) };
    writeln!(stdin, "{}", json!({"settings": settings}))?;
    gives(stdin, typed);
    let mut end = Err(Fault("the sign-in ended with no word".to_owned()));
    for line in BufReader::new(takes).lines() {
      let said: Value = serde_json::from_str(&line?)?;
      let text = |name: &str| text(&said, name);
      for (setting, value) in each(&said, "set") {
        // Another sign-in can have ended since this one began, so of a list only what this one took away, changed or added does, one at a time.
        // A row that has a name is one account, whatever else it says.
        let id = |one: &Value| one["name"].as_str().map_or_else(|| (one.to_string(), String::new()), |name| (name.to_owned(), one["of"].as_str().unwrap_or(name).to_owned()));
        let alone = held(&self.1);
        let rows = |of: &Value| of[setting].as_array().cloned().unwrap_or_default();
        let (was, mut now) = (rows(&settings), rows(&site.provider(&site.counts(&counts.info), &format!("{service}/"))?.settings));
        let value = match value.as_array() {
          Some(new) if now != was => {
            let lists = |all: &[Value], one: &Value| all.iter().any(|other| id(other) == id(one));
            now.retain(|one| !lists(&was, one) || lists(new, one));
            for one in new.iter().filter(|one| !was.contains(one)) {
              // It takes the place of each that stood there for that account: an older furb could leave two.
              let at = now.iter().position(|old| id(old) == id(one)).unwrap_or(now.len());
              now.retain(|old| id(old) != id(one));
              now.insert(at, one.clone());
            }
            &now.into()
          }
          _ => value,
        };
        looks::set(site, &counts.info, &format!("kits.{kit}.{setting}"), value, Scope::Person)?;
        drop(alone);
        say(Happened::Due);
      }
      if said.get("done").is_some() {
        end = if text("done").is_empty() { Ok(text("says")) } else { Err(Fault(text("done"))) };
      } else if said.get("set").is_none() {
        say(Happened::Answered { whom: Whom::Face(of.0), told: Told::Signs { key: of.1.clone(), open: text("open"), says: text("says"), asks: text("asks") } });
      }
    }
    held(&self.0).entry(of.clone()).and_modify(|gives| *gives = None);
    child.wait()?;
    end
  }

  /// Gives a line to one, or shuts its stdin when that is nothing. A sign-in that is through needs neither.
  pub(crate) fn types(&self, (face, key): Of, of: &str, text: &str) -> Happened {
    let of = (face, of.to_owned());
    let took = if text.trim().is_empty() { held(&self.0).remove(&of).is_some() } else { held(&self.0).get(&of).is_some_and(|gives| gives.as_ref().is_none_or(|gives| gives.try_send(text.trim().to_owned()).is_ok())) };
    Happened::Answered { whom: Whom::Face(face), told: if took { Told::Kept { key, row: 0 } } else { Told::refused(key, "that is over, or reads nothing: begin it again") } }
  }

  pub(crate) fn leaves(&self, face: u64) { held(&self.0).retain(|(of, _), _| *of != face); }
}
