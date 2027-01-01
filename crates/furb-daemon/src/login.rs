//! A sign-in at a provider. The program of a kit does it, as `kits/PROVIDER.md` says, and nothing that the person types stays here.

use crate::{pool::held, core::{Happened, Whom}, kits::python, looks, settings::{each, text}, site::{Asks, Info, Site}};
use furb_machine::{Fault, Result};
use furb_protocol::{Scope, Told};
use serde_json::{Value, json};
use std::{collections::BTreeMap, io::{BufRead as _, BufReader, Write as _}, process::{ChildStdin, Stdio}, sync::Mutex};

/// The sign-ins that run, by the face and the key that began them. One whose stdin closes gives up, and one with none is through and waits
/// for the list that shows its account. The second lock is for who writes settings, since the loop takes the first.
#[derive(Default)]
pub(crate) struct Logins(Mutex<BTreeMap<(u64, String), Option<ChildStdin>>>, Mutex<()>);

impl Logins {
  /// Signs in to its end, and tells the face each step.
  pub(crate) fn runs(&self, site: &Site, of: &(u64, String), account: (&str, &str), say: &impl Fn(Happened)) {
    let (face, key) = of.clone();
    let (done, out) = (self.talks(site, of, account, say), account.1.starts_with('-'));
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

  fn talks(&self, site: &Site, of: &(u64, String), (service, name): (&str, &str), say: &impl Fn(Happened)) -> Result<String> {
    let counts = site.counts(&Info::default());
    let Asks { by: kit, program, settings, .. } = site.provider(&counts, &format!("{service}/"))?;
    let mut child = python(&[], site.env(&counts, false)).arg(program).args(["login", service, name])
      .stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null()).spawn()?;
    let (Some(mut gives), Some(takes)) = (child.stdin.take(), child.stdout.take()) else { return Ok(String::new()) };
    writeln!(gives, "{}", json!({"settings": settings}))?;
    held(&self.0).insert(of.clone(), Some(gives));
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
    held(&self.0).insert(of.clone(), None);
    child.wait()?;
    end
  }

  /// Gives what he typed to a sign-in, or ends it when that is nothing. One that is through needs neither.
  pub(crate) fn types(&self, (face, key): (u64, String), of: &str, text: &str) -> Happened {
    let of = (face, of.to_owned());
    let took = if text.trim().is_empty() { held(&self.0).remove(&of).is_some() } else { held(&self.0).get_mut(&of).is_some_and(|gives| gives.as_mut().is_none_or(|gives| writeln!(gives, "{}", text.trim()).is_ok())) };
    Happened::Answered { whom: Whom::Face(face), told: if took { Told::Kept { key, row: 0 } } else { Told::refused(key, "that sign-in is over: begin it again") } }
  }

  pub(crate) fn leaves(&self, face: u64) { held(&self.0).retain(|(of, _), _| *of != face); }
}
