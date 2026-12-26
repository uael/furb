//! A sign-in at a provider. The program of a kit does it, as `kits/PROVIDER.md` says, and nothing that the person types stays here.

use crate::{pool::held, core::{Happened, Whom}, looks, site::{Asks, Info, Site}};
use furb_machine::{Fault, Result};
use furb_protocol::{Scope, Told};
use serde_json::{Value, json};
use std::{collections::BTreeMap, io::{BufRead as _, BufReader, Write as _}, process::{ChildStdin, Command, Stdio}, sync::{Mutex, MutexGuard}};

/// The sign-ins that run, by the face and the key that began them. One whose stdin closes gives up.
#[derive(Default)]
pub(crate) struct Logins(Mutex<BTreeMap<(u64, String), ChildStdin>>);

impl Logins {
  fn open(&self) -> MutexGuard<'_, BTreeMap<(u64, String), ChildStdin>> { held(&self.0) }

  /// Signs in to its end, and tells the face each step.
  pub(crate) fn runs(&self, site: &Site, of: &(u64, String), account: (&str, &str), say: &impl Fn(Happened)) {
    let (face, key) = of.clone();
    let done = self.talks(site, of, account, say);
    self.open().remove(of);
    let told = match done {
      Ok(says) => Told::Given { key, value: says.into() },
      Err(why) => Told::refused(key, why.0),
    };
    say(Happened::Answered { whom: Whom::Face(face), told });
    say(Happened::Accounts(site.renewed(0.0).accounts));
  }

  fn talks(&self, site: &Site, of: &(u64, String), (service, name): (&str, &str), say: &impl Fn(Happened)) -> Result<String> {
    let info = Info::default();
    let Asks { by: kit, program, settings, .. } = site.provider(&info, &format!("{service}/"))?;
    let mut child = Command::new("python3").arg("-B").arg(program).args(["login", service, name]).envs(site.env(&info)).current_dir(&site.home.0)
      .stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null()).spawn()?;
    let (Some(mut gives), Some(takes)) = (child.stdin.take(), child.stdout.take()) else { return Ok(String::new()) };
    writeln!(gives, "{}", json!({"settings": settings}))?;
    self.open().insert(of.clone(), gives);
    let mut end = Err(Fault("the sign-in ended with no word".to_owned()));
    for line in BufReader::new(takes).lines() {
      let said: Value = serde_json::from_str(&line?)?;
      let text = |name: &str| said.get(name).and_then(Value::as_str).unwrap_or_default().to_owned();
      for (setting, value) in said.get("set").and_then(Value::as_object).into_iter().flatten() {
        looks::set(site, &info, &format!("kits.{kit}.{setting}"), value, Scope::Person)?;
        say(Happened::Due);
      }
      if said.get("done").is_some() {
        end = if text("done").is_empty() { Ok(text("says")) } else { Err(Fault(text("done"))) };
      } else if said.get("set").is_none() {
        say(Happened::Answered { whom: Whom::Face(of.0), told: Told::Signs { key: of.1.clone(), open: text("open"), says: text("says"), asks: text("asks") } });
      }
    }
    self.open().remove(of);
    child.wait()?;
    end
  }

  /// Gives what he typed to a sign-in, or ends it when that is nothing.
  pub(crate) fn types(&self, (face, key): (u64, String), of: &str, text: &str) -> Happened {
    let of = (face, of.to_owned());
    let took = if text.trim().is_empty() { self.open().remove(&of).is_some() } else { self.open().get_mut(&of).is_some_and(|gives| writeln!(gives, "{}", text.trim()).is_ok()) };
    Happened::Answered { whom: Whom::Face(face), told: if took { Told::Kept { key, row: 0 } } else { Told::refused(key, "that sign-in is over: begin it again") } }
  }

  /// A face left, and its sign-ins with it.
  pub(crate) fn leaves(&self, face: u64) { self.open().retain(|(of, _), _| *of != face); }
}
