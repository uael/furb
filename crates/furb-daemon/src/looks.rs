//! What a face asks for that only the disk knows. Each look has a thread, and the loop goes on meanwhile.

use crate::{paths::paths, settings::{known as knows, secret, set as write}, site::{Counts, Info, Site, is_kit, led, top}, stand::line as first, view};
use furb_log::{Fault, Log, Result};
use furb_machine::{At as _, files::digest};
use furb_protocol::{Bytes, Line, Page, Part, Scope, Setting, Settings, Spoken, Told, What, base64};
use serde_json::{Value, json};
use std::{fs, os::unix::fs::MetadataExt as _, path::{Path, PathBuf}};

/// The largest file that a face gets.
const BYTES: u64 = 4 << 20;

fn log(site: &Site, info: &Info) -> Result<Log> { Log::reads(&site.folder(&info.id).join("log")) }

/// The past with which a face opens a session, and the commands of its kits.
pub(crate) fn opened(site: &Site, info: &Info, after: Option<i64>, most: usize, row: i64, commands: i64) -> (Page, Option<Value>) {
  let read = || -> Result<_> {
    let log = log(site, info)?;
    let (rows, first) = after.map_or_else(|| view::page(&log, row + 1, most, i64::MAX, 1000), |after| view::page(&log, row + 1, 0, after + 1, 0))?;
    Ok((Page { session: info.id.clone(), rows, first: first && after.is_none() }, log.entry(commands)?.and_then(|one| one.said.get(1).cloned())))
  };
  // A session that is being born has no log yet.
  read().unwrap_or_else(|_| (Page { session: info.id.clone(), rows: Vec::new(), first: true }, None))
}

#[derive(Default)]
pub(crate) struct Of {
  /// The session, or an empty one for the person himself.
  pub(crate) info: Info,
  pub(crate) cwd: PathBuf,
  pub(crate) row: i64,
  /// Whether a person has it open, or asks himself, so it goes before those of all others.
  pub(crate) first: bool,
  pub(crate) agent: bool,
  /// The agent that says it by itself, by its id, which no new name changes. Empty for a person, also through a program of his own in it.
  pub(crate) by: String,
  /// The digest of the kit that it asks, as it loaded that.
  pub(crate) mark: Option<String>,
  pub(crate) who: String,
  /// Whether that is somebody else than the owner of this machine: he finds the files of the project alone, and no key.
  pub(crate) guest: bool,
  /// All sessions of its project, the one that spoke last first.
  pub(crate) near: Vec<Info>,
}

pub(crate) fn look(site: &Site, line: &Line, of: &Of) -> Told {
  let key = line.key.clone();
  // His other machine asks a kit with no session.
  if of.info.id.is_empty() && !matches!(line.what, What::Settings | What::Set { .. } | What::Models { .. }) && (of.guest || !matches!(line.what, What::Look { .. })) {
    return Told::refused(key, "say which session, by `in`");
  }
  match asked(site, of, line) {
    Ok(value) => Told::Given { key, value },
    Err(why) => Told::refused(key, why.0),
  }
}

fn asked(site: &Site, of: &Of, line: &Line) -> Result<Value> {
  let Of { info, cwd, row: top, .. } = of;
  // A file is named from the folder of the session, wherever its agent stands, and a folder for /cd from where it stands.
  let from = if matches!(line.what, What::Paths { folders: false, .. }) { &info.folder } else { cwd };
  match &line.what {
    What::Past { before, most, until } => {
      let (rows, first) = view::page(&log(site, info)?, *before, *most, until.unwrap_or(i64::MAX), 0)?;
      Ok(json!(Page { session: info.id.clone(), rows, first }))
    }
    What::Whole { row } => {
      let log = log(site, info)?;
      Ok(json!(log.entry(*row)?.and_then(|one| view::row(&one, true, &log)).ok_or_else(|| Fault(format!("no row {row}")))?))
    }
    What::Find { text, before, most } => {
      let log = log(site, info)?;
      let mut rows = log.find(text, before.unwrap_or(i64::MAX), *most, |one| view::row(one, false, &log))?;
      rows.reverse();
      Ok(json!(Page { session: info.id.clone(), rows, first: false }))
    }
    What::Context { part, upto } => {
      let (log, top) = (log(site, info)?, upto.unwrap_or(*top).min(*top));
      let mut parts = log.sent(top)?;
      if !parts.is_empty() && let Some(born) = log.born(top)? {
        parts.insert(0, ("furb".to_owned(), log.text(born.text(2))?));
      }
      Ok(json!(parts.into_iter().enumerate().filter(|(n, _)| part.is_none_or(|part| part == *n)).map(|(_, (name, text))| Part { name, size: text.len() as u64, head: first(&text, 120), text: if part.is_some() { text } else { String::new() } }).collect::<Vec<_>>()))
    }
    What::Commit => Ok(json!(site.gives(info)?)),
    What::Look { kit, name, words } => site.look(of, kit, name, words),
    What::Models { name } => Ok(if name.is_empty() { json!(site.models(info)) } else { json!(site.stands(info, name)) }),
    What::Settings => {
      let mut all = settings(site, info);
      if of.guest {
        hides(&mut all);
      }
      Ok(json!(all))
    }
    // It says yes to nothing by itself.
    What::Set { name, value, .. } if !of.by.is_empty() && name == "outside" => set(site, info, name, &site.lent(info, &of.by, value)?, Scope::Person),
    What::Set { name, .. } if !of.by.is_empty() && name == "machines" => Err(Fault("only a person adds a machine: ask him to add it to `machines` in /config".to_owned())),
    What::Set { name, value, place } => set(site, info, name, value, *place),
    What::Paths { word, .. } | What::Bytes { path: word, .. } if of.guest && !within(site, info, &site.places(info).real(&from.to_string_lossy(), word)) => Err(Fault(format!("{word} lies outside of the project"))),
    What::Paths { word, folders } => Ok(json!(paths(&site.places(info), from, word, *folders))),
    What::Bytes { path, known } => {
      let file = site.places(info).real(&cwd.to_string_lossy(), path);
      let bytes = fs::metadata(&file).at(&file)?.len();
      if bytes > BYTES {
        return Err(Fault(format!("{path} has {} MB, and a face takes 4", bytes.div_ceil(1 << 20))));
      }
      let all = fs::read(&file).at(&file)?;
      let sha = digest(&all);
      Ok(json!(Bytes { data: (sha != *known).then(|| base64(&all)), sha }))
    }
    What::Sent { most } => {
      let mut all: Vec<Spoken> = of.near.iter().filter_map(|one| Some(log(site, one).ok()?.said(&of.who, *most).ok()?.into_iter().map(move |said| (&one.id, said)))).flatten().map(|(id, one)| Spoken { row: one.row, who: of.who.clone(), text: one.text(2).to_owned(), at: one.at, session: id.clone() }).collect();
      all.sort_by(|one, other| other.at.total_cmp(&one.at));
      all.truncate(*most);
      Ok(json!(all))
    }
    _ => Err(Fault("nobody looks that up".to_owned())),
  }
}

/// Whether a path lies in the folder of a session or among the images of people, by its real place. A new name counts where its folder is.
fn within(site: &Site, info: &Info, path: &Path) -> bool {
  path.ancestors().find_map(|one| fs::canonicalize(one).ok()).is_some_and(|real| [&info.folder, &site.home.0.join("images")].into_iter().any(|own| fs::canonicalize(own).is_ok_and(|own| real.starts_with(own))))
}

/// Takes the values out that can hold a key, for who is not the owner.
pub(crate) fn hides(all: &mut Settings) {
  all.keys.iter_mut().filter(|one| secret(&one.kind, &one.fields)).for_each(|one| one.value = one.default.clone());
}

pub(crate) fn settings(site: &Site, info: &Info) -> Settings {
  let Counts { joined, known, machines, .. } = site.counts(info);
  let asks = !info.id.is_empty() && !joined.keys.contains_key("worktree");
  let script = Some("./worktree.sh").filter(|name| asks && fs::metadata(top(&info.folder).join(name)).is_ok_and(|one| one.is_file() && one.mode() & 0o111 != 0));
  Settings { session: info.id.clone(), script: script.unwrap_or_default().to_owned(), keys: joined.fill(known), machines, wrong: joined.wrong }
}

pub(crate) fn set(site: &Site, info: &Info, name: &str, value: &Value, place: Scope) -> Result<Value> {
  let path = site.files(info).into_iter().nth(place as usize).ok_or_else(|| Fault("say for which session, by `in`".to_owned()))?;
  if name == "trust" {
    site.trust(info, *value == true)?;
    return Ok(value.clone());
  }
  let Counts { mut known, was, .. } = site.counts(info);
  // By its line `from` furb learns of a kit, so none is known before it.
  if let Some(kit) = led(name, value, &path) {
    let (kit, folder) = site.near(vec![kit.clone()], &mut Vec::new()).into_iter().find(is_kit).ok_or_else(|| Fault(format!("no kit.toml stands in {}, or it does not answer", kit.1.display())))?;
    known.extend(knows(&[(kit, (folder, Value::Null))].into()));
  }
  let setting = known.iter().find(|one| one.key == name).ok_or_else(|| Fault(format!("no setting is named {name}")))?;
  if place == Scope::Project && let Some(file) = site.waits(info) {
    return Err(Fault(format!("{} waits for your yes, since it came with the project, and this would say it unread. Read it and say yes by the setting trust, or set {name} in the place private, for yourself alone", file.display())));
  }
  let mut text = write(&path, setting, value)?;
  // The line of an older name goes, or it would count again behind a null.
  for (was, rest) in was.iter().filter_map(|(was, now)| Some((was, name.strip_prefix(&format!("kits.{now}."))?))) {
    text = write(&path, &Setting { key: format!("kits.{was}.{rest}"), ..setting.clone() }, &Value::Null)?;
  }
  site.holds(&path, &text);
  site.moves_on();
  if place == Scope::Project {
    // All else in it has his yes, and this line he wrote himself.
    site.trust(info, true)?;
  }
  Ok(json!(settings(site, info).keys.into_iter().find(|one| one.key == name)))
}

/// The answer to an ask, nothing while it has none, or what a program of somebody printed. One that raised or was stopped is refused so.
pub(crate) fn recall(site: &Site, info: &Info, key: &str, row: i64) -> Result<Option<Told>> {
  let log = log(site, info)?;
  let event = log.entry(row)?.ok_or_else(|| Fault(format!("no row {row}")))?;
  let after = log.after(row)?;
  let given = |value| Told::Given { key: key.to_owned(), value };
  if event.kind() == "say" {
    let answer = after.iter().find(|one| one.by.is_some() && one.kind() == "answer" && one.text(1) == event.text(1));
    return Ok(answer.map(|answer| if answer.text(3).is_empty() { given(answer.said.get(2).cloned().unwrap_or_default()) } else { Told::refused(key, answer.text(3)) }));
  }
  let name = format!("run{}", row + 1);
  let (mut printed, mut why) = (String::new(), "");
  for one in &after {
    let own = one.text(1) == name;
    match one.kind() {
      "told" if own && one.by.is_some() && one.text(3).is_empty() => printed.extend([one.text(2), "\n"]),
      "told" if own && one.by.is_some() && why.is_empty() => why = one.text(2).trim_end(),
      // One that computes too long says nothing of its end: furb does, by its name.
      "say" if one.text(1) == "furb" && one.text(2).starts_with(&format!("{name} ")) => why = one.text(2),
      "stop" if own && why.is_empty() => why = "it was stopped",
      _ => {}
    }
  }
  Ok(Some(if why.is_empty() { given(json!(printed)) } else { Told::Refused { key: key.to_owned(), why: why.to_owned(), printed } }))
}
