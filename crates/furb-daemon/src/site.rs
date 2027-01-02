//! What all sessions of a person share: his folders, the texts of furb, his kits, and the index of his sessions.

use crate::{before, note, pool::held, core::{Limits, Watched}, kits::{Offers, runs}, settings::{self, Joined}, stand::Stand, tidy::inside, trees::BEGAN, work::unended};
use furb_agent::Interpreter;
use furb_log::{Entry, Log};
use furb_machine::{At as _, Fault, Result, aside, files::{self, Places, digest, there}, job};
use furb_protocol::{Home, May, Model, Origin, Place, Setting, Wrong};
use rusqlite::{Connection, Params, Row, params};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::{collections::{BTreeMap, BTreeSet}, env, fs::{self, Permissions}, hash::{BuildHasher as _, BuildHasherDefault, DefaultHasher}, io, iter, os::unix::fs::{DirEntryExt as _, MetadataExt as _, PermissionsExt as _}, mem, path::{Path, PathBuf}, process::{self, Command}, sync::{Arc, Condvar, Mutex, MutexGuard, PoisonError, atomic::{AtomicBool, AtomicU8, AtomicU64, Ordering}, mpsc}, thread, time::{Duration, Instant, SystemTime, UNIX_EPOCH}};

/// Who keeps in the notes what he said yes to: nobody else is named so.
const TRUST: &str = "trust";
/// Who keeps in the notes by which mark the disk knows the folder of each project.
const PLACE: &str = "place";
/// Which copy furb keeps of a kit on a disk that can go away, for a start without it.
const KEPT: &str = "kept";
/// Who keeps in the notes what each file of settings said when it was whole last.
const WHOLE: &str = "whole";
const OWNER: &str = "owner";
/// Who keeps in the notes that somebody asked for the end of the daemon. The next start takes it out.
const ASKED: &str = "asked";
/// Under this name the index keeps each folder of the setting `spare` that stood there.
const SPARE: &str = "spare";
/// Under this name it keeps for each session, by a dot and its id, the row of the cut before which all is packed.
const PACKED: &str = "packed";
/// So often in a row the daemon can end while one opens, and the next one still opens it at once.
pub(crate) const TWICE: u32 = 2;
/// So long a folder may take to answer. No answer counts for the next act, since a disk can go away in between.
const SILENT: Duration = Duration::from_secs(2);
pub(crate) const FULL: &str = "the disk has less than 64 MiB left, so furb takes nothing new until there is room";
/// The end of the name of a folder that goes into the trash.
const GONE: &str = ".gone";

/// Moves a folder into the trash of its person, or into that at the top of another disk on which it stands. HOME says whose it is, so what
/// a check removes goes with the check. No other user of the machine can read there what he said.
pub(crate) fn trash(path: &Path) -> Result<()> {
  let (mac, home) = (cfg!(target_os = "macos"), env::home_dir().unwrap_or_default());
  let disk = |at: &Path| fs::metadata(at).map(|one| one.dev()).ok();
  let (trash, from) = if disk(&home) != disk(path) {
    let top = path.ancestors().take_while(|at| disk(at) == disk(path)).last().unwrap_or(path);
    (top.join(format!("{}{}", if mac { ".Trashes/" } else { ".Trash-" }, fs::metadata(path)?.uid())), path.strip_prefix(top)?)
  } else if mac {
    (home.join(".Trash"), path)
  } else {
    (env::var_os("XDG_DATA_HOME").map_or_else(|| home.join(".local/share"), PathBuf::from).join("Trash"), path)
  };
  let (own, files, notes) = (path.file_name().unwrap_or_default().to_string_lossy(), trash.join(if mac { "" } else { "files" }), trash.join(if mac { "" } else { "info" }));
  fs::create_dir_all(&files).and_then(|()| fs::create_dir_all(&notes)).at(&trash)?;
  let name = &(1..=999).map(|n| if n < 2 { own.to_string() } else { format!("{own} {n}") }).find(|name| fs::symlink_metadata(files.join(name)).is_err()).unwrap_or_default();
  if !mac {
    // The desktops of Linux take from this note where it stood and when it went.
    let (from, sql) = (from.display().to_string().replace('%', "%25").replace(' ', "%20"), "select strftime('%FT%T', 'now', 'localtime')");
    let when: String = Connection::open_in_memory()?.query_row(sql, [], |row| row.get(0))?;
    fs::write(notes.join(name).with_added_extension("trashinfo"), format!("[Trash Info]\nPath={from}\nDeletionDate={when}\n")).at(&notes)?;
  }
  fs::set_permissions(path, Permissions::from_mode(0o700)).and_then(|()| fs::rename(path, files.join(name))).at(&files)
}

/// By what the disk knows a folder, whatever its name is: its number, and its birth, since a number is given again.
fn mark(folder: &Path) -> Option<Value> {
  let is = fs::metadata(folder).ok().filter(fs::Metadata::is_dir)?;
  Some(json!([is.ino(), is.created().ok().and_then(|at| at.duration_since(UNIX_EPOCH).ok()).map_or(0.0, |at| at.as_secs_f64())]))
}

/// The nearest folder at or above one that holds a repository or a `.furb`, or else that one itself. What a project brings stands there.
/// The `.furb` in which furb keeps its own files makes no project, or all that lies in the home of a person would be one.
pub(crate) fn top(folder: &Path) -> &Path { folder.ancestors().find(|one| one.join(".git").exists() || one.join(".furb").is_dir() && !one.join(".furb/home").is_dir()).unwrap_or(folder) }

/// The folder of this mark beside the one that had it.
fn beside(folder: &Path, was: &Value) -> Option<PathBuf> { fs::read_dir(folder.parent()?).ok()?.flatten().filter(|one| was[0].as_u64() == Some(one.ino())).map(|one| one.path()).find(|path| mark(path).as_ref() == Some(was)) }

/// The folder that names the project of a folder: its top, and for a worktree of git that of its repository, so all are one project.
pub(crate) fn shared(folder: &Path) -> PathBuf {
  let top = top(folder);
  let of = || {
    let link = reads(&top.join(".git")).ok()?;
    let git = top.join(link.strip_prefix("gitdir:")?.trim()).parent().filter(|all| all.ends_with(".git/worktrees"))?.join("../..");
    fs::canonicalize(git).ok().filter(|repository| repository.is_dir())
  };
  of().unwrap_or_else(|| top.to_owned())
}

/// The worktree in which a folder lies, or nothing for the first one of its repository.
fn worktree(folder: &Path) -> PathBuf { Some(top(folder)).filter(|tree| **tree != shared(folder)).map_or_default(Path::to_owned) }

fn folder(home: &Path, id: &str) -> PathBuf { home.join("sessions").join(id) }

/// What never follows from the log of a session.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub(crate) struct Info {
  pub(crate) id: String,
  pub(crate) name: String,
  pub(crate) model: String,
  pub(crate) project: String,
  pub(crate) folder: PathBuf,
  /// Its worktree, where that is another folder than the one of its project. One from before names had room there has none.
  #[serde(default)]
  pub(crate) tree: PathBuf,
  pub(crate) by: String,
  pub(crate) born: f64,
  pub(crate) ended: bool,
  /// Whether a person put it away, so no agent opens it.
  #[serde(default)]
  pub(crate) his: bool,
}

impl Info {
  pub(crate) fn chance(&self) -> i64 { i64::from_str_radix(self.id.get(..15).unwrap_or(&self.id), 16).unwrap_or(1) }

  /// Where the paths of its agent lie, by those that all agents share.
  pub(crate) fn places(&self, roots: &Places) -> Places { Places { folder: self.folder.clone(), own: Some(folder(&roots.kept, &self.id).join("tmp")), ..roots.clone() } }
}

pub(crate) struct Site {
  pub(crate) home: Home,
  /// The name of the owner, for good from the first start that knew it: what works for him bears it, and has no right under another one.
  pub(crate) owner: String,
  /// The folder of furb itself. What is read below it goes through `root()`.
  pub(crate) own: PathBuf,
  /// Which furb that is, its number first.
  pub(crate) furb: String,
  /// The program of furb as this daemon began. What is started goes through `program()`.
  pub(crate) program: PathBuf,
  pub(crate) interpreter: Arc<Interpreter>,
  older: Mutex<BTreeMap<String, Arc<Interpreter>>>,
  pub(crate) cache: PathBuf,
  /// The copies of kits, each by its digest. All homes share them by one path, so those that begin with the same kits share a snapshot.
  pub(crate) used: PathBuf,
  marks: Mutex<Marks>,
  index: Mutex<Index>,
  whole: Mutex<BTreeMap<PathBuf, String>>,
  /// Grows whenever a setting or a text of a kit changed.
  version: AtomicU64,
  /// The time and the size of each file that somebody looked at for a change.
  seen: Mutex<BTreeMap<PathBuf, Option<(u64, SystemTime)>>>,
  /// What the providers offered last: when, by which version of the settings, and what.
  pub(crate) offers: Mutex<Option<(f64, u64, Offers)>>,
  pub(crate) asking: Mutex<()>,
  /// With whether the shell of the person said it whole.
  path: Mutex<Option<(String, bool)>>,
  /// Whether the system put up a wall by now.
  pub(crate) walls: AtomicBool,
  /// How little room the disk has: 1 when people have to hear so, and 2 when nothing new is kept.
  scarce: AtomicU8,
  /// Since when each folder that was asked has no answer, and what tells of one.
  asked: Arc<(Mutex<BTreeMap<PathBuf, Instant>>, Condvar)>,
  /// Who holds it alone begins, ends or removes the folder of a job.
  pub(crate) jobs: Mutex<()>,
  /// Who holds it alone writes a second copy or takes one away.
  copies: Mutex<()>,
  /// Whose worktree this daemon made.
  pub(crate) trees: Mutex<BTreeSet<String>>,
  /// What is wrong with furb itself, each by a name whose first word is its kind, and whether a face can have all of them by now.
  faults: Mutex<(BTreeMap<String, Wrong>, bool)>,
}

impl Site {
  pub(crate) fn new(Place { home, root, program, interpreter, cache }: Place) -> Result<Self> {
    ["sessions", "projects"].iter().try_for_each(|name| fs::create_dir_all(home.0.join(name))).at(&home.0)?;
    let (index, fault) = Index::open(&home.0)?;
    let whole = Mutex::new(index.notes(WHOLE)?.into_iter().filter_map(|(path, text)| Some((path.into(), text.as_str()?.into()))).collect());
    let marks = index.notes(KEPT)?.into_iter().filter_map(|(at, mark)| Some((at.into(), (0, mark.as_str()?.into(), Vec::new())))).collect();
    let said = env::var("USER").ok();
    let owner = index.notes(OWNER)?.into_keys().next().unwrap_or_else(|| format!("@{}", said.as_deref().unwrap_or(OWNER)));
    // A start writes nothing twice, since the disk can be full.
    if index.notes(OWNER)?.is_empty() && (said.is_some() || index.all()?.is_empty()) {
      index.note(OWNER, &owner, &json!(true))?;
    }
    let (index, faults) = (Mutex::new(index), Mutex::new((fault.map(|(says, why)| ("index".to_owned(), wrong("index", false, says, why))).into_iter().collect(), false)));
    let (interpreter, used) = (Arc::new(Interpreter::new(&interpreter, &cache)?), cache.with_file_name("kits-1"));
    let used = fs::create_dir_all(&used).and_then(|()| fs::canonicalize(&used)).at(&used)?;
    Ok(Self { home, owner, furb: Place::version(&root), own: root, program, interpreter, older: Mutex::default(), cache, used, marks: Mutex::new(marks), index, whole, version: AtomicU64::new(1), seen: Mutex::default(), offers: Mutex::default(), asking: Mutex::default(), path: Mutex::default(), walls: AtomicBool::new(false), scarce: AtomicU8::new(0), jobs: Mutex::default(), copies: Mutex::default(), trees: Mutex::default(), faults, asked: Arc::default() })
  }

  /// Keeps the Python of this furb for the sessions that begin with it, since a later one can bring another, and of one that kept none.
  pub(crate) fn lasts(&self, from: &Path) -> Result<()> {
    for from in [from, &self.home.0.join("before/interpreter")] {
      let Some(bytes) = there(fs::read(from.join("interpreter.wasm"))).at(from)? else { continue };
      let to = self.home.0.join(format!("python-{:.12}", digest(&bytes)));
      drop(fs::create_dir(&to));
      for (from, to) in ["interpreter.wasm", "library.json"].map(|name| (from.join(name), to.join(name))) {
        if !to.exists() { fs::hard_link(&from, &to).or_else(|_| files::replace(&to, &fs::read(&from)?)).at(&to)?; }
      }
    }
    Ok(())
  }

  /// The interpreter that a row `born` names, or the newest where that is gone.
  pub(crate) fn by(&self, name: &str) -> Arc<Interpreter> {
    if name == self.interpreter.name() {
      return Arc::clone(&self.interpreter);
    }
    let made = || Interpreter::new(&self.home.0.join(format!("python-{name}")), &self.cache).map_or_else(|_| Arc::clone(&self.interpreter), Arc::new);
    Arc::clone(held(&self.older).entry(name.to_owned()).or_insert_with(made))
  }

  pub(crate) fn folder(&self, id: &str) -> PathBuf { folder(&self.home.0, id) }
  pub(crate) fn spare(&self, id: &str) -> PathBuf { spares(&self.home.0).0.join(id) }
  /// The second copy and its last row, or nothing when none is whole. One that nobody can read now is a fault, and never taken
  /// for none: a new log would stand in the place of one that can come back.
  pub(crate) fn second(&self, id: &str) -> Result<Option<(PathBuf, Entry)>> {
    let (folder, named) = spares(&self.home.0);
    if let Some(named) = named && folder != named && self.made(&named)? {
      return Err(Fault(format!("Its second copy stands in {}, as the setting `spare` says, and that folder is not there. It opens once the folder is back or the setting names another one", named.display())));
    }
    let copy = folder.join(id);
    if there(fs::metadata(&copy)).at(&copy)?.is_none() || furb_log::damage(&copy)?.is_some() {
      return Ok(None);
    }
    let log = Log::reads(&copy)?;
    Ok(log.entry(log.last()?)?.map(|last| (copy, last)))
  }
  fn made(&self, folder: &Path) -> Result<bool> { Ok(self.index().notes(SPARE)?.contains_key(&*folder.to_string_lossy())) }
  /// Brings the second copy up to its log, and gives it.
  pub(crate) fn spares(&self, id: &str) -> Result<Option<PathBuf>> {
    let (_alone, log) = (held(&self.copies), self.folder(id).join("log"));
    let own = Log::reads(&log)?;
    if own.last()? == 0 {
      return Ok(None);
    }
    let (mut folder, named) = spares(&self.home.0);
    // The named one is made once, or stood there. When it is gone later its disk is, and the copies stand beside the sessions.
    if let Some(named) = &named && !self.made(named)? && (folder == *named || fs::create_dir(named).is_ok()) {
      self.index().note(SPARE, &named.to_string_lossy(), &Value::Bool(true))?;
      folder.clone_from(named);
    }
    self.lacks(named.filter(|named| *named != folder));
    fs::create_dir_all(&folder).at(&folder)?;
    let spare = folder.join(id);
    if there(fs::metadata(&spare)).at(&spare)?.is_some() {
      let kept = Log::open(&spare).and_then(|one| one.follow(&log));
      // Only a damaged one goes. One that cannot be read now can be the last whole one tomorrow.
      if kept.is_ok() || furb_log::damage(&spare)?.is_none() {
        return kept.map(|()| Some(spare));
      }
    }
    own.copy(&spare, None).map(|()| Some(spare))
  }
  /// Says that this folder for backups is away, or takes that back.
  fn lacks(&self, named: Option<PathBuf>) {
    match named {
      Some(named) => self.tells("spare", false, format!("The folder for backups, {}, is not there, so they stand on the disk of furb until it is back", named.display()), String::new()),
      None => self.mended("spare"),
    }
  }

  /// Packs what these sessions said before their last cut, in the log and in the second copy. The disk gets the room
  /// of a log that rests or of which two thirds are empty, since that holds up who writes there, and the index notes the row of that cut once it rests.
  pub(crate) fn packs(&self, all: Vec<(String, i64, bool)>) {
    let packed = self.index().notes(PACKED).unwrap_or_default();
    for (id, cut, rests) in all.into_iter().filter(|(id, cut, _)| packed.get(&format!(".{id}")) != Some(&(*cut).into())) {
      let log = self.folder(&id).join("log");
      let one = || -> Result<()> {
        while furb_log::packs(&log)? {}
        furb_log::shrinks(&log, if rests { 2 } else { 3 })?;
        if let Some(spare) = self.spares(&id)? {
          furb_log::shrinks(&spare, 2)?;
        }
        if rests {
          self.index().note(PACKED, &format!(".{id}"), &cut.into())?;
        }
        Ok(())
      };
      if let Err(why) = one() && log.exists() {
        note(&format!("the past of {id} could not be packed: {why}"));
      }
    }
  }

  pub(crate) fn faults(&self) -> Vec<Wrong> { held(&self.faults).0.values().cloned().collect() }
  /// Says what is wrong with furb until [`Site::mended`] takes it back by the same name.
  pub(crate) fn tells(&self, name: &str, stops: bool, says: String, why: String) {
    let new = wrong(name.split(' ').next().unwrap_or_default(), stops, says, why);
    let mut faults = held(&self.faults);
    let was = faults.0.insert(name.to_owned(), new.clone());
    faults.1 &= was == Some(new);
  }
  pub(crate) fn mended(&self, name: &str) {
    let mut faults = held(&self.faults);
    faults.1 &= faults.0.remove(name).is_none();
  }
  /// Which of these folders do not answer within two seconds, as on a disk that is away.
  pub(crate) fn away<'a>(&self, folders: impl IntoIterator<Item = &'a PathBuf>) -> BTreeSet<PathBuf> {
    let folders: BTreeSet<&PathBuf> = folders.into_iter().collect();
    let mut asked = held(&self.asked.0);
    for &folder in &folders {
      if !asked.contains_key(folder) {
        asked.insert(folder.clone(), Instant::now());
        let (all, folder) = (Arc::clone(&self.asked), folder.clone());
        aside("away", move || {
          drop(fs::metadata(&folder));
          held(&all.0).remove(&folder);
          all.1.notify_all();
        }, |_| ());
      }
    }
    let waits = |asked: &mut BTreeMap<PathBuf, Instant>| asked.iter().any(|(one, at)| folders.contains(one) && at.elapsed() < SILENT);
    let asked = self.asked.1.wait_timeout_while(asked, SILENT, waits).unwrap_or_else(PoisonError::into_inner).0;
    asked.iter().filter(|(one, at)| folders.contains(one) && at.elapsed() >= SILENT).map(|(one, _)| one.clone()).collect()
  }
  pub(crate) fn private(&self, project: &str) -> PathBuf { self.home.0.join("projects").join(project) }
  pub(crate) fn index(&self) -> MutexGuard<'_, Index> { held(&self.index) }

  /// Finds the project of a new session, its model, and its past when it is a copy: that of another one up to the step of a row.
  pub(crate) fn begin(&self, info: &mut Info, copy: Option<(String, Option<i64>, String)>, origin: Option<&Origin>, tree: bool) -> Result<PathBuf> {
    if let Some(origin) = origin {
      self.grows(info, origin)?;
    }
    if info.folder.as_os_str().is_empty() {
      info.folder = self.folder(&info.id).join("no-folder");
      // It is a project of its own, whatever lies above it.
      let own = info.folder.join(".furb");
      fs::create_dir_all(&own).at(&own)?;
    }
    // One folder has one name, also behind a link.
    info.folder = fs::canonicalize(&info.folder).at(&info.folder)?;
    if tree && top(&info.folder).join(".git").exists() {
      self.branches(info)?;
    }
    let folder = shared(&info.folder);
    if origin.is_none() && folder.join(BEGAN).exists() {
      // By its end the other machine sends them again.
      return Err(Fault(format!("not all files of {} arrived from the other machine. Begin it from there once more, or delete {BEGAN} to go on without them (os error 2)", folder.display())));
    }
    info.project = self.project(&folder)?;
    info.tree = worktree(&info.folder);
    if info.model.is_empty() {
      let chosen = copy.as_ref().map_or_else(|| self.counts(info).model(), |(.., model)| model.clone());
      info.model = if chosen.is_empty() { self.offers().first } else { chosen };
    } else {
      let (offers, counts) = (self.offers(), self.counts(info));
      let model = offers.named(&counts.joined, &info.model);
      // It would wait for ever. The model of a source is not judged: a way back opens also while its kit is off.
      if counts.answers(&model).is_none_or(|(long, _)| long < 2 && !offers.serves(&model)) {
        return Err(Fault(format!("nobody here answers for the model {model:?}. models() and /model name those that do. /login or `furb login SERVICE` brings more")));
      }
    }
    if let Some((of, row, _)) = copy {
      let (from, own, mut last) = (self.folder(&of), self.folder(&info.id), i64::MAX);
      let log = Log::reads(&from.join("log"))?;
      if let Some(row) = row {
        last = log.entry(row)?.ok_or_else(|| Fault(format!("no row {row}")))?.cause;
        last = log.calls(last)?.last().map_or(last, |call| call.row);
      }
      // What its source set for itself alone holds for it too. The memory goes before the log, or it could hold what the copy never heard.
      let mut all = ["furb.toml", "heap"].map(|name| (from.join(name), name.into())).to_vec();
      before::below(from.join("kits"), "kits".into(), &mut all)?;
      fs::create_dir_all(&own).at(&own)?;
      before::copies(&all, &own)?;
      // One that has not begun yet has no past to give, and its log is being made at this moment.
      if log.last()? > 0 {
        log.copy(&own.join("log"), Some(last))?;
      }
    }
    Ok(folder)
  }

  pub(crate) fn row(&self, id: &str) -> i64 { Log::reads(&self.folder(id).join("log")).and_then(|log| log.last()).unwrap_or_default() }

  /// Each session as it stood last, and how often in a row it was opened. Above 0 its log says how it stood, or with no row cannot be read.
  pub(crate) fn all(&self) -> Result<Vec<(Info, Stand, u32)>> {
    let mut all = self.index().all()?;
    for (info, stand, opens) in &mut all {
      if *opens > 0 {
        let own = |log: &Log| serde_json::from_str::<(Info, Stand)>(&log.stands().ok()??).ok().filter(|(whose, _)| whose.id == info.id);
        let (own, last) = Log::reads(&self.folder(&info.id).join("log")).map_or((None, 0), |log| (own(&log), log.last().unwrap_or(0)));
        // The log of a copy that no step opened yet says how its source stood, but its rows count.
        *stand = own.map_or_else(|| Stand { row: stand.row.max(last), name: info.name.clone(), model: info.model.clone(), chosen: mem::take(&mut stand.chosen), ..Stand::default() }, |(was, mut own)| {
          own.unheard.extend(unended(info, &was).into_iter().flatten().map(|came| came.said));
          own
        });
      }
    }
    Ok(all)
  }

  /// Ends all that runs for a session, and puts its files into the trash of the system.
  pub(crate) fn remove(&self, info: &Info) -> Result<()> {
    let own = self.folder(&info.id);
    job::stop_all(&own.join("jobs"), &|| self.program()).at(&own)?;
    // Under this name no start of the daemon takes it for a session, and he knows it in his trash.
    let gone = own.with_file_name(format!("furb {:.50} {}{GONE}", info.name.replace('/', "-"), info.id));
    let _alone = held(&self.copies);
    if own.exists() {
      fs::rename(&own, &gone).at(&own)?;
    }
    self.index().remove(&info.id)?;
    for name in ["", "-wal", "-shm"] {
      let spare = self.spare(&format!("{}{name}", info.id));
      there(fs::remove_file(&spare)).at(&spare)?;
    }
    self.sweep()
  }

  /// Brings each session that was removed into the trash, also when a kill came between, and takes away the answers of a shell to daemons
  /// that ended before they read them.
  pub(crate) fn sweep(&self) -> Result<()> {
    let own = process::id().to_string();
    for one in fs::read_dir(&self.home.0).at(&self.home.0)? {
      let one = one?;
      if one.file_name().to_str().is_some_and(|name| name.starts_with("path-") && !name.ends_with(&own)) {
        fs::remove_file(one.path()).unwrap_or_default();
      }
    }
    let all = self.home.0.join("sessions");
    for one in fs::read_dir(&all).at(&all)? {
      let path = one?.path();
      if let Some(name) = path.file_name().and_then(|name| name.to_str()).and_then(|name| name.strip_suffix(GONE)) {
        self.index().remove(name.rsplit(' ').next().unwrap_or(name))?;
        trash(&path).map_err(|why| Fault(format!("{} did not go into the trash: {why}", path.display())))?;
      }
    }
    Ok(())
  }

  /// The folder with the texts of furb: its own one, or the copy of `before` while that is gone.
  pub(crate) fn root(&self) -> PathBuf {
    let copy = self.home.0.join("before");
    if self.own.join(ENGINE).exists() || !copy.join(ENGINE).exists() { self.own.clone() } else { copy }
  }

  /// Only its number brings a newer engine to a session, since that costs its cache.
  pub(crate) fn number(&self) -> &str { self.furb.split(' ').next().unwrap_or_default() }

  pub(crate) fn program(&self) -> Result<PathBuf> { self.home.goes_on(&self.program) }

  /// The kernel, the engine and what brings names into a new memory, as they stand on the disk now.
  pub(crate) fn texts(&self) -> Result<[String; 3]> {
    let root = self.root();
    let text = |path: &str| fs::read_to_string(root.join(path)).at(root.join(path));
    Ok([text("crates/furb-agent/interpreter/kernel.py")?, text(ENGINE)?, text("crates/furb-agent/interpreter/crosses.py")?])
  }

  /// The four files of settings, the later one before the one above it. A session that is none yet has but the first.
  pub(crate) fn files(&self, info: &Info) -> Vec<PathBuf> {
    let own = [top(&info.folder).join(".furb"), self.private(&info.project), self.folder(&info.id)].map(|at| at.join("furb.toml"));
    [self.home.0.join("furb.toml")].into_iter().chain(own.into_iter().filter(|_| !info.id.is_empty())).collect()
  }

  /// What a file of settings says. One that is torn, as while somebody writes it, says what it did when it was whole, and `wrong` tells so.
  fn said(&self, path: &Path, wrong: &mut Vec<(PathBuf, usize, String)>) -> Option<String> {
    let was = held(&self.whole).get(path).cloned();
    let (line, why) = match there(reads(path)) {
      Ok(None) => {
        // One that comes in its place begins empty, and brings no rule of this one back.
        if was.is_some_and(|was| !was.is_empty()) {
          self.holds(path, "");
        }
        return None;
      }
      Ok(Some(text)) if was.as_ref() == Some(&text) => return was,
      Ok(Some(text)) => {
        let empty = || (text.trim().is_empty() && !was.as_deref().unwrap_or_default().trim().is_empty()).then(|| (1, "it is empty".into()));
        let Some(torn) = settings::torn(&text).or_else(empty) else {
          self.holds(path, &text);
          return Some(text);
        };
        torn
      }
      Err(why) => (1, why.to_string()),
    };
    wrong.push((path.to_owned(), line, format!("{why}. All else in the file counts as it did before, and what is new once this is right")));
    was
  }

  /// Keeps what a file of settings says while it is whole, also for a start of the daemon.
  pub(crate) fn holds(&self, path: &Path, text: &str) {
    held(&self.whole).insert(path.to_owned(), text.to_owned());
    let name = format!("index {}", path.display());
    match self.index().note(WHOLE, &path.to_string_lossy(), &json!(text)) {
      Ok(()) => self.mended(&name),
      Err(why) => self.tells(&name, false, format!("What {} says could not be kept", path.display()), why.0),
    }
  }

  /// What a project brings, as one digest: its settings, and each file of the kits that they name. Behind it the copy of each folder.
  fn brought(&self, file: &Path, text: &str) -> Result<(String, BTreeMap<PathBuf, PathBuf>)> {
    let (mut all, mut copies) = (text.to_owned(), BTreeMap::new());
    for (name, folder) in self.named(&settings::joined([(file.to_owned(), text.to_owned())]), &mut Vec::new()) {
      let mark = self.keeps(&name, &folder)?;
      all.extend(["\0", &name, " ", &mark]);
      copies.insert(folder, self.used.join(mark).join(name));
    }
    Ok((digest(all.as_bytes()), copies))
  }

  /// The copies of the kits of a project, once he said yes to it as it stands. One that sets nothing needs none. Before a yes none is read.
  fn trusted(&self, file: &Path, text: &str) -> Option<BTreeMap<PathBuf, PathBuf>> {
    let yes = self.index().notes(TRUST).ok().and_then(|mut all| all.remove(&*file.to_string_lossy()));
    let none = || settings::joined([(file.to_owned(), text.to_owned())]).keys.is_empty().then(BTreeMap::new);
    yes.and_then(|yes| self.brought(file, text).ok().filter(|(all, _)| yes == **all)).map(|(_, copies)| copies).or_else(none)
  }

  /// The file of a project while something in it waits for his yes.
  pub(crate) fn waits(&self, info: &Info) -> Option<PathBuf> {
    let file = top(&info.folder).join(".furb/furb.toml");
    self.said(&file, &mut Vec::new()).is_some_and(|text| self.trusted(&file, &text).is_none()).then_some(file)
  }

  /// Takes the yes to what one folder brings over to another one that brings the very same.
  pub(crate) fn trusts_as(&self, was: &Path, new: &Path) -> Result<()> {
    let [was, new] = [was, new].map(|at| at.join(".furb/furb.toml"));
    // In the condition its lock would last until `note`.
    let said = self.index().notes(TRUST)?.remove(&*was.to_string_lossy());
    if let Some(yes) = said && let Some(text) = there(reads(&new)).at(&new)? && self.brought(&new, &text).is_ok_and(|(all, _)| yes == *all) {
      self.index().note(TRUST, &new.to_string_lossy(), &yes)?;
    }
    Ok(())
  }

  /// Says yes to what a project brings, as it stands now, or takes that back.
  pub(crate) fn trust(&self, info: &Info, yes: bool) -> Result<()> {
    let file = top(&info.folder).join(".furb/furb.toml");
    let brought = match there(reads(&file)).at(&file)?.filter(|_| yes) {
      Some(text) => {
        settings::whole(&file, &text)?;
        self.brought(&file, &text)?.0.into()
      }
      None => Value::Null,
    };
    self.index().note(TRUST, &file.to_string_lossy(), &brought)?;
    self.moves_on();
    // The next look takes it for changed, and tells each window and session that is open.
    held(&self.seen).insert(file, None);
    Ok(())
  }

  /// What counts for a session: the four files joined, and each kit that there is. A line that says nothing counts as not there.
  pub(crate) fn counts(&self, info: &Info) -> Counts {
    let (files, mut waits, mut copies) = (self.files(info), Vec::new(), BTreeMap::<PathBuf, PathBuf>::new());
    let mut texts: Vec<(PathBuf, String)> = files.iter().filter_map(|path| Some((path.clone(), self.said(path, &mut waits)?))).collect();
    texts.retain(|(path, text)| {
      let counts = files.get(1) != Some(path) || self.trusted(path, text).map(|all| copies = all).is_some();
      if !counts {
        waits.push((path.clone(), 1, "it came with the project, so none of it counts until you say yes by the setting trust".to_owned()));
      }
      counts
    });
    let mut joined = settings::joined(texts);
    let root = self.root();
    if root != self.own {
      waits.push((self.own.clone(), 1, format!("the files of furb are gone, so it goes on with their copy in {}", root.display())));
    }
    let lie: BTreeMap<_, _> = inside(&root.join("kits")).into_iter().filter_map(called).chain(self.own(&mut waits)).filter(is_kit).chain(self.named(&joined, &mut waits)).collect();
    let (mut kits, mut was) = (BTreeMap::new(), BTreeMap::new());
    for (lies, folder) in lie {
      // What came with the project runs from the copy to which he said yes, so nothing that changed or came since does.
      let folder = copies.get(&folder).cloned().unwrap_or(folder);
      let says = settings::table(&self.said(&folder.join("kit.toml"), &mut waits).unwrap_or_default());
      let name = Some(settings::text(&says, "name")).filter(|name| names(name)).unwrap_or_else(|| lies.clone());
      was.extend(says.get("was").and_then(Value::as_array).into_iter().flatten().filter_map(Value::as_str).chain([&*lies]).map(|was| (was.to_owned(), name.clone())));
      // Of two with one name that one counts whose folder bears it.
      if lies == name || !kits.contains_key(&name) {
        kits.insert(name, (folder, says));
      }
    }
    was.retain(|was, _| !kits.contains_key(was));
    joined.renames(&was, &files);
    let known = settings::known(&kits);
    joined.judge(&known);
    // Each that can stand in a path and behind an @. His order holds: a new session takes a model of the first that lends one.
    let named = joined.get("machines").as_array().into_iter().flatten().filter_map(Value::as_str).filter(|at| !at.is_empty() && !at.contains(['/', '@']));
    let (roads, mut seen) = (BTreeSet::from_iter(inside(&self.home.0.join("ways"))), BTreeSet::new());
    // A way with a dot in front is half written.
    let laid = roads.iter().filter_map(|at| at.file_name()?.to_str()).filter(|at| !at.starts_with('.'));
    let machines = Vec::from_iter(named.chain(laid).filter(|at| seen.insert(*at)).map(str::to_owned));
    joined.wrong.extend(waits);
    let mut counts = Counts { joined, machines, kits, was, known, broken: BTreeMap::new(), own: self.folder(&info.id).join("furb.toml"), info: info.clone() };
    for (name, (file, line, why)) in counts.clashes(&root) {
      let Some((folder, _)) = counts.kits.get(&name) else { continue };
      // Who makes a kit writes one file after the other.
      if folder.join(file).exists() || !grows(folder) {
        // He mends his own file, and no copy of it.
        let place = copies.iter().find(|(_, copy)| *copy == folder).map_or(folder, |(own, _)| own).join(file);
        counts.joined.wrong.push((place, line, why.clone()));
      }
      counts.broken.insert(name, why);
    }
    counts
  }

  /// Whether a kit that an agent asks for has verbs, or why it cannot be on.
  pub(crate) fn kit(&self, info: &Info, name: &str) -> Result<bool> {
    let counts = self.counts(info);
    match (counts.broken.get(name), counts.joined.keys.get(&format!("kits.{name}.on")).and_then(|said| said.last())) {
      (Some(why), _) => Err(Fault(why.clone())),
      (None, Some((_, path, line))) if counts.kits.contains_key(name) && !counts.on(name) => Err(Fault(format!("{name} is off, as {}:{line} says. Only a person turns it on", path.display()))),
      _ => {
        let has = counts.kit(name)?.0.join("agent.py").exists();
        if has {
          self.load(&counts, name)?;
        }
        Ok(has)
      }
    }
  }

  pub(crate) fn load(&self, counts: &Counts, name: &str) -> Result<Load> {
    let (folder, kit) = counts.kit(name)?;
    let (mark, settings) = (self.keeps(name, folder)?, json!(counts.given(name, kit).to_string()).to_string());
    let copy = self.used.join(&mark).join(name);
    let code = fs::read_to_string(copy.join("agent.py")).at(folder.join("agent.py"))?;
    Ok(Load { name: name.to_owned(), code, mark: [mark, digest(settings.as_bytes())], settings, folder: copy, ours: folder.starts_with(self.root().join("kits")) })
  }

  /// Keeps a kit as it stands now, and gives the digest of all its files. An agent works with the copy that it loaded, so its `agent.py`
  /// and what that calls are of one version, whatever takes the place of the kit.
  fn keeps(&self, name: &str, folder: &Path) -> Result<String> {
    let (version, mut files) = (self.version(), Vec::new());
    if let Some((_, mark, _)) = held(&self.marks).get(folder).filter(|one| one.0 == version && self.used.join(&one.1).join(name).exists()) {
      return Ok(mark.clone());
    }
    before::below(folder.to_owned(), PathBuf::new(), &mut files)?;
    files.sort();
    // One that goes at this moment, as that of an editor, is none of it.
    let texts: Vec<_> = files.iter().filter_map(|(from, to)| Some((to, fs::read(from).ok()?))).collect();
    let mark = digest(&texts.iter().flat_map(|(to, text)| format!("{} {}\n", to.display(), digest(text)).into_bytes()).collect::<Vec<_>>());
    let mut marks = held(&self.marks);
    for (to, text) in texts {
      let to = self.used.join(&mark).join(name).join(to);
      // Another home can write it at this moment, and the power can go before the disk has it.
      if fs::read(&to).ok().as_ref() != Some(&text) {
        let new = to.with_extension(process::id().to_string());
        fs::create_dir_all(new.parent().unwrap_or(&new)).and_then(|()| fs::write(&new, text)).and_then(|()| fs::set_permissions(&new, Permissions::from_mode(0o755))).and_then(|()| fs::rename(&new, &to)).at(&to)?;
      }
    }
    let was = marks.insert(folder.to_owned(), (version, mark.clone(), files.into_iter().map(|(from, _)| from).collect()));
    if self.far(folder) && was.is_none_or(|(_, was, _)| was != mark) {
      self.index().note(KEPT, &folder.to_string_lossy(), &json!(mark))?;
    }
    Ok(mark)
  }

  /// The copy of a kit, while it stands. One that nobody asks for goes after two weeks.
  pub(crate) fn copy(&self, mark: &str, name: &str) -> Option<PathBuf> {
    let copy = self.used.join(mark).join(name);
    fs::File::open(copy.join("kit.toml")).and_then(|one| one.set_modified(SystemTime::now())).ok()?;
    Some(copy)
  }

  pub(crate) fn limits(&self) -> Limits {
    let Counts { joined, machines, .. } = self.counts(&Info::default());
    let models = joined.keys.iter().filter_map(|(key, said)| Some((key.strip_prefix("agents.limits.")?.to_owned(), said.last()?.0.as_u64()?))).collect();
    // What was offered last, without a wait: nothing when nobody asked yet.
    let offers = held(&self.offers).clone().map_or_default(|(.., offers)| offers);
    Limits { most: joined.get("agents.most").as_u64().unwrap_or(0), models, names: offers.all(&joined), machines: machines.into_iter().map(|at| (at.clone(), held(&self.seen).get(&self.home.0.join("ways").join(at)).copied().flatten())).collect(), takes: joined.get("takes") != false, full: false }
  }

  pub(crate) fn ends(&self) -> Result<()> { self.index().note(ASKED, "", &true.into()) }

  /// Which sessions were at work and wait for a person now, since nobody asked for the last end and he set it so.
  pub(crate) fn still(&self, sessions: &[(Info, Stand, u32)], projects: &BTreeMap<String, PathBuf>) -> Result<BTreeSet<String>> {
    // All at once, since each that is away costs two seconds.
    let kits: Vec<_> = held(&self.marks).keys().cloned().collect();
    drop(self.away(projects.values().chain(&kits).chain(sessions.iter().filter(|one| !one.0.ended).flat_map(|one| [&one.0.folder, &one.0.tree]))));
    let asked = !self.index().notes(ASKED)?.is_empty();
    self.index().note(ASKED, "", &Value::Null)?;
    let waits = !asked && self.counts(&Info::default()).joined.get("goes_on") == false;
    Ok(sessions.iter().filter(|(_, stand, opens)| waits && *opens > 0 && (stand.works() || stand.paused())).map(|(info, ..)| info.id.clone()).collect())
  }

  /// The share that all commands of this person may hold together, and the file in which each says what it holds. All his homes share it,
  /// and its name says the version of its form.
  pub(crate) fn together(&self, counts: &Counts) -> Option<(PathBuf, f64)> { Some((self.cache.with_file_name("holds-1"), counts.part("memory_all", 60.0)?)) }

  pub(crate) fn places(&self, info: &Info) -> Places { info.places(&self.roots()) }

  /// Where the paths of every agent lie, but for its own folders.
  pub(crate) fn roots(&self) -> Places { Places { folder: PathBuf::new(), home: env::home_dir().map_or_default(|home| fs::canonicalize(&home).unwrap_or(home)), furb: self.root(), kept: self.home.0.clone(), own: None } }

  /// What each program of furb finds in its environment, on top of that of the daemon.
  pub(crate) fn env(&self, counts: &Counts, made: bool) -> Vec<(String, String)> {
    // A kit can bring programs, which stand before those of the machine, and between them the `rm` that deletes no home.
    let info = &counts.info;
    let bins: Vec<_> = counts.lives().filter(|(name, _)| made || !counts.homemade(name)).map(|(_, (folder, _))| folder.join("bin")).filter(|bin| bin.is_dir()).chain([self.root().join("crates/furb-daemon/bin")]).map(|bin| bin.display().to_string()).chain([self.path()]).collect();
    let mut all = vec![("PATH", bins.join(":")), ("FURB_HOME", self.home.0.display().to_string()), ("FURB_OWNER", self.owner.clone()), ("FURB_ROOT", self.root().display().to_string()), ("FURB", self.program().unwrap_or_else(|_| self.program.clone()).display().to_string())];
    if !info.id.is_empty() {
      all.extend([("FURB_USER_HOME", self.roots().home.display().to_string()), ("FURB_TOP", top(&info.folder).display().to_string()), ("FURB_SESSION", info.id.clone()), ("FURB_NAME", info.name.clone()), ("FURB_PROJECT", self.private(&info.project).display().to_string()), ("TMPDIR", self.folder(&info.id).join("tmp").display().to_string())]);
    }
    // Many commit in one folder, and two that packed its objects at once took commits away. So none packs by itself, unless he set these.
    if env::var_os("GIT_CONFIG_COUNT").is_none() {
      let sets = [("GIT_CONFIG_COUNT", "2"), ("GIT_CONFIG_KEY_0", "gc.auto"), ("GIT_CONFIG_VALUE_0", "0"), ("GIT_CONFIG_KEY_1", "maintenance.auto"), ("GIT_CONFIG_VALUE_1", "false")];
      all.extend(sets.map(|(name, value)| (name, value.to_owned())));
    }
    all.into_iter().map(|(name, value)| (name.to_owned(), value)).collect()
  }

  pub(crate) fn path(&self) -> String { held(&self.path).get_or_insert_with(|| self.asks()).0.clone() }

  /// Asks before the first command waits for it, and again until the shell says all and a python3 is here.
  pub(crate) fn paths(&self) {
    let mut later = Duration::from_secs(5);
    self.path();
    while held(&self.path).as_ref().is_some_and(|(_, whole)| !whole) {
      thread::sleep(later);
      later *= 2;
      let new = self.asks(); // each command goes on with the old one
      *held(&self.path) = Some(new);
    }
  }

  /// The folders of programs as the shell of the person has them, since an app or ssh starts the daemon with fewer.
  fn asks(&self) -> (String, bool) {
    let shell = env::var("SHELL").unwrap_or_else(|_| "/bin/sh".to_owned());
    let own = env::var("PATH").unwrap_or_default();
    // It goes into a file, since a profile says words of its own, leaves something running or ends with a code. One that goes on in
    // another shell does so for `-i` alone, and tcsh takes no `-l` beside another letter.
    let says = |how: &str| {
      // One for each look: two shells that wrote one file left a NUL, by which no command began. The end of the line says that it is whole.
      let at = self.home.0.join(format!("path{how}{}", process::id()));
      let end = runs(Command::new(&shell).args([how, "printf '%s\\n' \"$PATH\" > \"$FURB_PATH\""]).env("FURB_PATH", &at), "", Duration::from_secs(10));
      let said = fs::read_to_string(&at).and_then(|said| fs::remove_file(&at).map(|()| said)).map_err(|none| end.map_or_else(|why| why.0, |_| none.to_string()))?;
      let good = |path: &&str| !path.contains('\0') && path.split(':').any(|one| Path::new(one).join("sh").exists());
      said.strip_suffix('\n').filter(good).map(str::to_owned).ok_or_else(|| "what it says is no whole PATH with a program `sh`".to_owned())
    };
    let his = says("-lic").or_else(|_| says("-lc")).or_else(|_| says("-ic"));
    match &his {
      Ok(_) => self.mended("path"),
      Err(why) => self.tells("path", false, format!("{shell} does not say where your programs are, so commands find only what stands in {own}. furb asks it again"), why.clone()),
    }
    let (whole, his) = (his.is_ok(), his.unwrap_or_default());
    let furb = self.program.parent().map_or_default(|one| one.display().to_string());
    let mut seen = BTreeSet::new();
    let path = his.split(':').chain(own.split(':')).chain([furb.as_str(), "/usr/bin", "/bin"]).filter(|one| !one.is_empty() && seen.insert(*one)).collect::<Vec<_>>().join(":");
    let python = |what: &str| runs(Command::new("sh").args(["-c", PYTHON, "sh", what]).arg(self.cache.with_file_name("python")).env("PATH", &path), "", Duration::from_mins(10));
    let found = python("has").or_else(|_| {
      let says = |why| self.tells("python", true, "No python3 is here, by which furb asks a model. Install one, or wait until furb has fetched its own, some 25 MB".to_owned(), why);
      says(String::new());
      python("fetch").inspect_err(|why| says(why.0.clone()))
    });
    let Ok(folder) = found else { return (path, false) };
    self.mended("python");
    (if folder.is_empty() { path } else { format!("{}:{path}", folder.trim()) }, whole)
  }

  pub(crate) fn version(&self) -> u64 { self.version.load(Ordering::Relaxed) }

  pub(crate) fn moves_on(&self) { self.version.fetch_add(1, Ordering::Relaxed); }

  /// What a face and the sessions need of the settings, the kits and the projects, when any of it is not as at the last look.
  pub(crate) fn watch(self: &Arc<Self>, infos: &[Info], projects: &BTreeMap<String, PathBuf>) -> Option<Watched> {
    let away = self.away(projects.values().chain(infos.iter().map(|info| &info.folder)));
    let there = |project: &String| projects.get(project).is_none_or(|folder| !away.contains(folder));
    let infos = &*infos.iter().filter(|info| there(&info.project) && !away.contains(&info.folder)).cloned().collect::<Vec<_>>();
    let moved: Vec<(String, PathBuf)> = projects.iter().filter(|(id, _)| there(id)).filter_map(|(id, folder)| Some((id.clone(), self.moved(id, folder).ok()??))).collect();
    let (changed, scarce) = (self.changed(infos), self.room());
    self.scarce.store(scarce, Ordering::Relaxed);
    let few = |says| self.tells("disk", scarce > 1, format!("the disk of {} has less than {says}", self.home.0.display()), String::new());
    match scarce {
      0 => self.mended("disk"),
      1 => few("1 GiB left. Under 64 MiB furb begins nothing new"),
      _ => few("64 MiB left, so furb begins nothing new until there is room. What runs goes on"),
    }
    let named = named(&self.home.0);
    let hangs = !self.away(&named).is_empty();
    let gone = named.filter(|one| hangs || !one.is_dir());
    // One that never stood there is made with the first copy, which says when it cannot be.
    if gone.as_ref().is_none_or(|one| self.made(one).unwrap_or_default()) {
      self.lacks(gone);
    }
    let (faults, told) = { let mut all = held(&self.faults); (all.0.clone(), mem::replace(&mut all.1, away.is_empty())) };
    if changed.is_none() && moved.is_empty() && away.is_empty() && told {
      return None;
    }
    let silent = away.iter().filter(|one| !one.ancestors().skip(1).any(|up| away.contains(up))).map(|one| wrong("folder", true, format!("{} does not answer, as a network disk that is away. What works there waits, and all else goes on", one.display()), String::new()));
    let mut settings = BTreeMap::<String, BTreeSet<String>>::new();
    for info in infos.iter().chain([&Info::default()]) {
      for (path, line, why) in self.counts(info).joined.wrong {
        settings.entry(format!("{}:{line} counts as not there: {why}", path.display())).or_default().insert(info.project.clone());
      }
    }
    let settings = settings.into_iter().map(|(says, of)| (wrong("setting", false, says, String::new()), of));
    let wrong = faults.into_values().chain(silent).map(|one| (one, [String::new()].into())).chain(settings).collect();
    Some(Watched { changed: changed == Some(true) || !moved.is_empty(), kits: self.kits(infos), limits: Limits { full: scarce > 1, ..self.limits() }, wrong, moved })
  }

  /// How little room the disk has by now. It has to win some back before the last word is taken back, or he hears it again and again.
  pub(crate) fn room(&self) -> u8 {
    let was = self.scarce.load(Ordering::Relaxed);
    let under = |most: u64, level: u8| files::room(&self.home.0).is_ok_and(|room| room < if was >= level { most * 2 } else { most });
    if under(64 << 20, 2) { 2 } else { u8::from(under(1 << 30, 1)) }
  }

  /// Where the folder of a project lies by now, when it has another name beside its old one.
  fn moved(&self, id: &str, folder: &Path) -> Result<Option<PathBuf>> {
    let (now, was) = (mark(folder), self.index().notes(PLACE)?.remove(id));
    let new = was.as_ref().filter(|was| now.as_ref() != Some(was)).and_then(|was| beside(folder, was));
    match (&new, now) {
      (Some(new), _) => self.moves(id, new)?,
      // It was made anew, as by a clone.
      (None, Some(now)) if was.as_ref() != Some(&now) => self.index().note(PLACE, id, &now)?,
      _ => {}
    }
    Ok(new)
  }

  /// A project and all its sessions go at once, and with it who stood there before and moved too, so no kill leaves one behind.
  fn moves(&self, project: &str, to: &Path) -> Result<()> {
    let index = self.index();
    let (mut all, marks, mut next) = (index.projects()?, index.notes(PLACE)?, Some((project.to_owned(), to.to_owned())));
    let whole = index.0.unchecked_transaction()?;
    while let Some((id, to)) = next {
      let from = all.remove(&id).unwrap_or_else(|| to.clone());
      let by = params![id, from.to_string_lossy(), to.to_string_lossy()];
      for at in ["folder", "tree"] {
        index.does(&format!("update session set {at} = ?3 || substr({at}, length(?2) + 1) where project = ?1 and substr({at} || '/', 1, length(?2) + 1) = ?2 || '/'"), by)?;
      }
      index.does("insert or replace into project(id, folder) values(?1, ?3)", by)?;
      next = all.iter().find(|(_, at)| **at == to).and_then(|(id, at)| Some((id.clone(), beside(at, marks.get(id)?)?)));
    }
    whole.commit()?;
    self.moves_on();
    Ok(())
  }

  pub(crate) fn project(&self, top: &Path) -> Result<String> {
    let (all, mark) = (self.index().projects()?, mark(top));
    // One that had this name can have another one by now, and this is a new folder in its place.
    if let Some((id, _)) = all.iter().find(|(id, one)| *one == top && matches!(self.moved(id, one), Ok(None))) {
      return Ok(id.clone());
    }
    let known = self.index().notes(PLACE)?.into_iter().find(|(_, was)| Some(was) == mark.as_ref());
    let id = known.map_or_else(|| format!("{:.12}", digest(format!("{}{}", top.display(), furb_machine::now()).as_bytes())), |(id, _)| id);
    self.moves(&id, top)?;
    self.index().note(PLACE, &id, &mark.unwrap_or_default())?;
    Ok(id)
  }

  fn named(&self, joined: &Joined, waits: &mut Waits) -> BTreeMap<String, PathBuf> {
    let all = joined.keys.iter().filter_map(|(key, said)| said.last().and_then(|(from, file, _)| led(key, from, file))).collect();
    self.near(all, waits).into_iter().filter(is_kit).collect()
  }

  /// What lies in `kits` of the home, which can be a link itself.
  fn own(&self, waits: &mut Waits) -> Vec<(String, PathBuf)> {
    let own = self.near(vec![(String::new(), self.home.0.join("kits"))], waits);
    self.near(own.iter().flat_map(|(_, at)| inside(at)).filter_map(called).collect(), waits)
  }

  /// Whether a disk can take a kit away: one outside of the home, furb and the copies, also by `../it` or a link. A look below a link waits
  /// for its disk, so it goes down from the top.
  fn far(&self, at: &Path) -> bool {
    let near = [&self.home.0, &self.own, &self.used].into_iter().find_map(|one| Some((one.clone(), at.strip_prefix(one).ok()?)));
    near.is_none_or(|(mut from, rest)| rest.iter().any(|one| { from.push(one); one == ".." || from.is_symlink() }))
  }

  /// Where each kit is read: in its folder or, while that does not answer, in the copy that furb keeps of it.
  pub(crate) fn near(&self, all: Vec<(String, PathBuf)>, waits: &mut Waits) -> Vec<(String, PathBuf)> {
    let away = self.away(all.iter().map(|(_, at)| at).filter(|at| self.far(at)));
    all.into_iter().filter_map(|(name, at)| {
      if !away.contains(&at) {
        return Some((name, at));
      }
      let copy = held(&self.marks).get(&at).and_then(|is| self.copy(&is.1, inside(&self.used.join(&is.1)).pop()?.file_name()?.to_str()?));
      waits.push((at, 1, format!("it does not answer, as a disk that is away{}", copy.as_ref().map_or("", |_| ", so furb uses its copy"))));
      Some((name, copy?))
    }).collect()
  }

  /// Looks at each file that these sessions read from, and says whether one changed since the last look: nothing when none did or is new.
  fn changed(&self, infos: &[Info]) -> Option<bool> {
    let (mut files, mut folders, mut prints) = (BTreeSet::new(), BTreeSet::new(), Vec::new());
    let print = |of: Vec<PathBuf>, name: &str| (Some((BuildHasherDefault::<DefaultHasher>::default().hash_one(of), UNIX_EPOCH)), PathBuf::from(name));
    // Most sessions have the very same files, and what these say is some fifty to read.
    let mut same = BTreeMap::new();
    for info in infos.iter().chain([&Info::default()]) {
      let its = self.files(info);
      let all = same.entry(its.iter().filter(|one| one.exists()).cloned().collect::<Vec<_>>()).or_insert_with(|| self.counts(info));
      // A kit can lay a way to another machine while the link by ssh still waits.
      files.extend(all.machines.iter().map(|at| self.home.0.join("ways").join(at)));
      files.extend(its);
      // Which kits it has counts as a file, since nothing else shows one that a setting names and that went or did not come yet.
      prints.push(print(all.kits.values().map(|(folder, _)| folder.clone()).collect(), &info.id));
      for (folder, kit) in all.kits.values() {
        let maker = kit.pointer("/provider/maker").and_then(Value::as_str);
        files.extend(["kit.toml", "agent.py", "look.py", "window.py"].into_iter().chain(maker).map(|name| folder.join(name)));
        folders.insert(folder.clone());
      }
    }
    let own = self.home.0.join("kits");
    files.insert(self.home.0.join("ways"));
    // Each kit that was read, also for a session at rest, and nothing below one that does not answer.
    let read = held(&self.marks).iter().filter(|(_, one)| !one.2.is_empty()).map(|(kit, one)| (kit.clone(), one.2.clone())).chain([(own.clone(), vec![own])]).collect::<BTreeMap<_, _>>();
    let away = self.away(read.keys().filter(|one| self.far(one)));
    files.extend(read.into_iter().filter(|(kit, _)| !away.contains(kit)).flat_map(|(_, its)| its));
    // A kit that comes or goes changes the time of this folder, but its `kit.toml` can come last.
    files.extend(self.own(&mut Vec::new()).into_iter().map(|(_, at)| at.join("kit.toml")));
    // Which ones are silent counts as one too, so each that goes or comes back is a change.
    prints.push(print(held(&self.asked.0).iter().filter(|(_, at)| at.elapsed() >= SILENT).map(|(one, _)| one.clone()).collect(), "silent"));
    let rests = |one: PathBuf| (before::stamp(&one).filter(|_| !grows(&one)), one);
    let lives = |one: &PathBuf| !one.starts_with(&self.used); // a copy stays, and has a new time after each use
    let files: Vec<_> = files.into_iter().filter(lives).map(|at| (before::stamp(&at), at)).chain(folders.into_iter().filter(lives).map(rests)).chain(prints).collect();
    let (mut changed, mut new, mut seen) = (false, false, held(&self.seen));
    for (is, path) in files {
      match seen.insert(path, is) {
        Some(was) => changed |= was != is,
        None => new = true,
      }
    }
    if changed {
      self.moves_on();
    }
    (changed || new).then_some(changed)
  }

  /// Each model that somebody can name in a session: first the names that stand for another one, then those that the kits offer.
  pub(crate) fn models(&self, info: &Info) -> Vec<Model> {
    let (offers, joined) = (self.offers(), self.counts(info).joined);
    let named = offers.all(&joined).into_iter().map(|(name, version)| Model { name, ..offers.model(&version).cloned().map_or_default(|one| Model { version, ..one }) });
    named.chain(offers.models.iter().cloned()).collect()
  }

  /// A name of a model, then each one for which it stands now, up to its model.
  pub(crate) fn stands(&self, info: &Info, name: &str) -> Vec<String> {
    let (offers, joined) = (self.offers(), self.counts(info).joined);
    // Two names can stand for each other.
    iter::successors(Some(name.to_owned()), |one| Some(offers.named(&joined, one)).filter(|next| next != one)).take(9).collect()
  }

  pub(crate) fn provider(&self, counts: &Counts, word: &str) -> Result<Asks> {
    let model = self.offers().named(&counts.joined, word);
    let found = counts.answers(&model).and_then(|(_, (name, by))| {
      let (folder, kit) = counts.kits.get(by)?;
      let mut settings = counts.given(by, kit);
      // A maker of its agent runs in the wall, where that of an account can need more, so only its own models bring it.
      if let Some(makers) = settings.get_mut("makers").and_then(Value::as_array_mut).filter(|_| !counts.homemade(name)) {
        makers.retain(|one| !counts.homemade(&settings::text(one, "kit")));
      }
      Some(Asks { model: model.clone(), name: name.to_owned(), by: by.to_owned(), program: folder.join(kit.pointer("/provider/program")?.as_str()?), settings })
    });
    found.ok_or_else(|| Fault(format!("no kit that is on asks the model {model:?}")))
  }
}

/// `has FOLDER` ends well when a python3 of this machine runs what furb brings, or one in that folder, which it names. `fetch` brings it.
const PYTHON: &str = include_str!("python.sh");

/// The engine as a model reads it, below the folder of furb.
const ENGINE: &str = "crates/furb-agent/text/engine.min.py";

/// Who asks a model: the kit that answers for it, and the one whose program and settings do it: itself, or one that it brings a maker.
pub(crate) struct Asks {
  pub(crate) model: String,
  pub(crate) name: String,
  pub(crate) by: String,
  pub(crate) program: PathBuf,
  pub(crate) settings: Value,
}

pub(crate) struct Counts {
  pub(crate) joined: Joined,
  /// His other machines, those of the setting first.
  pub(crate) machines: Vec<String>,
  /// Each kit by its name, with its folder and what its `kit.toml` says.
  pub(crate) kits: BTreeMap<String, (PathBuf, Value)>,
  /// Each name that a kit had before, with the one that it has now.
  pub(crate) was: BTreeMap<String, String>,
  pub(crate) known: Vec<Setting>,
  broken: BTreeMap<String, String>,
  /// The settings of that session alone.
  own: PathBuf,
  pub(crate) info: Info,
}

impl Counts {
  /// Each kit that is on and whose code cannot be read, or has a verb of another one, by the line of that verb: an agent holds each name
  /// once. Those of furb go before those of a person, but last beside a kit that still bears their former name, as his own copy of one,
  /// and then the name decides. A verb of the engine is free, since each kit around it goes on to the one below.
  fn clashes(&self, root: &Path) -> BTreeMap<String, (&'static str, usize, String)> {
    let was = |kit: &Value| kit["was"].as_array().into_iter().flatten().filter_map(Value::as_str).any(|was| self.kits.contains_key(was));
    let mut on: Vec<_> = self.lives().map(|(name, (folder, kit))| (was(kit), !folder.starts_with(root), name, folder)).collect();
    on.sort();
    let engine = fs::read_to_string(root.join(ENGINE)).unwrap_or_default();
    let free: BTreeSet<&str> = engine.lines().filter_map(verb).collect();
    let (mut taken, mut broken) = (BTreeMap::<String, &String>::new(), BTreeMap::new());
    for (_, _, name, folder) in on {
      // One that only draws, asks models, or brings skills or a theme, needs no code of an agent.
      let bare = || ["window.py", "skills", "bin"].iter().any(|one| folder.join(one).exists()) || self.kits.get(name).is_some_and(|(_, kit)| kit.get("provider").or_else(|| kit.get("settings")?.get("theme")).is_some());
      let code = match there(fs::read_to_string(folder.join("agent.py"))) {
        Ok(Some(code)) => code,
        Ok(None) if bare() => continue,
        none => {
          let why = none.err().map_or_else(|| "it lacks its agent.py".to_owned(), |why| format!("its agent.py cannot be read: {why}"));
          broken.insert(name.clone(), ("agent.py", 1, format!("the kit {name} is off, since {why}. It comes on once furb can read that")));
          continue;
        }
      };
      let verbs: Vec<(usize, String)> = (1..).zip(code.lines()).filter_map(|(at, line)| Some((at, verb(line).filter(|name| !free.contains(name))?.to_owned()))).collect();
      match verbs.iter().find_map(|(at, verb)| Some((at, verb, taken.get(verb)?))) {
        Some((at, verb, first)) => drop(broken.insert(name.clone(), ("agent.py", *at, format!("{name}: {verb} is a verb of {first} already. Rename one of them")))),
        None => taken.extend(verbs.into_iter().map(|(_, verb)| (verb, name))),
      }
    }
    for (name, _, _, with) in self.brings().filter(|(name, _, _, with)| name != with) {
      if !self.on(with) || broken.contains_key(with) || self.kits.get(with).is_none_or(|kit| kit.1.pointer("/provider/program").is_none()) {
        broken.insert(name.to_owned(), ("kit.toml", 1, format!("the kit {name} is off, since {with} has to ask for it, and that kit is off or asks no model. It is on again with it")));
      }
    }
    broken
  }

  /// Each kit that is on and answers for models: its name, folder and words, and who asks: itself, or the kit to which it brings a maker.
  fn brings(&self) -> impl Iterator<Item = (&str, &Path, &Value, &str)> {
    self.lives().filter_map(|(name, (folder, kit))| {
      let by = kit.get("provider")?.get("with").map_or(Some(name.as_str()), Value::as_str)?;
      Some((name.as_str(), folder.as_path(), kit, self.was.get(by).map_or(by, String::as_str)))
    })
  }

  /// The kit that is on and answers for a model, by the longest of the names that fit, and the one whose program asks.
  pub(crate) fn answers(&self, model: &str) -> Option<(usize, (&str, &str))> {
    let fits = self.brings().filter_map(|(name, _, kit, by)| {
      let long = kit.pointer("/provider/models")?.as_array()?.iter().filter_map(Value::as_str).filter(|one| one.strip_suffix('*').map_or(*one == model, |head| model.starts_with(head))).map(str::len).max()?;
      Some((long, (name, by)))
    });
    fits.max_by_key(|(long, _)| *long)
  }

  /// What a program that asks models reads: the settings of its kit, as `makers` what other kits that are on bring to it, and the `machines`.
  pub(crate) fn given(&self, name: &str, kit: &Value) -> Value {
    let makers = self.brings().filter(|(_, _, _, by)| *by == name).filter_map(|(one, folder, kit, _)| {
      let path = folder.join(Path::new(kit.pointer("/provider/maker")?.as_str()?).file_name()?);
      Some(json!({"kit": one, "path": path, "models": kit.pointer("/provider/models"), "settings": self.joined.kit(one, kit)}))
    });
    let (makers, mut given) = (makers.collect::<Vec<_>>(), self.joined.kit(name, kit));
    if let Some(given) = given.as_object_mut() {
      given.extend((!makers.is_empty()).then(|| ("makers".to_owned(), makers.into())));
      if !self.machines.is_empty() && kit.pointer("/provider/program").is_some() {
        // A kit can have a setting of its own by this name.
        given.entry("machines").or_insert(json!(self.machines));
      }
    }
    given
  }

  /// Whether an agent made a kit, since its session alone has it.
  pub(crate) fn homemade(&self, name: &str) -> bool { self.joined.keys.get(&format!("kits.{name}.from")).and_then(|said| said.last()).is_some_and(|one| one.1 == self.own) }

  /// Whether a kit is on. Each one that is here is, until he turns it off.
  pub(crate) fn on(&self, name: &str) -> bool { !self.broken.contains_key(name) && !self.off(name) }

  pub(crate) fn lives(&self) -> impl Iterator<Item = (&String, &(PathBuf, Value))> { self.kits.iter().filter(|(name, _)| self.on(name)) }

  pub(crate) fn off(&self, name: &str) -> bool { self.joined.get(&format!("kits.{name}.on")) == false }

  /// An older session has a kit by its older name.
  pub(crate) fn kit(&self, name: &str) -> Result<&(PathBuf, Value)> {
    let now = self.was.get(name).map_or(name, String::as_str);
    self.kits.get(now).ok_or_else(|| Fault(format!("no kit is named {name}. There are {:?}", self.kits.keys())))
  }

  /// The share of the memory of the machine that a setting gives to commands, or nothing when they may take all.
  pub(crate) fn part(&self, key: &str, usual: f64) -> Option<f64> {
    Some(self.joined.get(key).as_f64().unwrap_or(usual) / 100.0).filter(|part| *part > 0.0)
  }

  pub(crate) fn outside(&self) -> Vec<Value> {
    self.joined.fill(self.known.clone()).iter().find(|at| at.key == "outside").and_then(|at| at.value.as_array().cloned()).unwrap_or_default()
  }

  pub(crate) fn model(&self) -> String { self.joined.get("model").as_str().unwrap_or_default().to_owned() }
}

/// Whether a file came into a folder or went in the last minute, in which a model writes 200 lines.
fn grows(folder: &Path) -> bool { before::stamp(folder).is_some_and(|(_, at)| at.elapsed().is_ok_and(|one| one < Duration::from_mins(1))) }

/// What counts as not there: the file, its line and why.
type Waits = Vec<(PathBuf, usize, String)>;
/// The digest of the kit in each folder, with the version for which it holds, and its files.
type Marks = BTreeMap<PathBuf, (u64, String, Vec<PathBuf>)>;

pub(crate) struct Load {
  pub(crate) name: String,
  pub(crate) code: String,
  /// The digests of all its files and of its settings, by which an agent knows that it has them.
  pub(crate) mark: [String; 2],
  settings: String,
  pub(crate) folder: PathBuf,
  /// Whether furb brings it, so it is made for the engine that stands beside it.
  pub(crate) ours: bool,
}

impl Load {
  pub(crate) fn whole(&self) -> String { self.line(&json!(self.code).to_string(), "") }

  /// The line that gives other settings to the copy that an agent has. One that a newer text knows no more stays for it.
  pub(crate) fn given(&self) -> String {
    let name = json!(self.name);
    self.line(&format!("''.join(__import__('linecache').getlines({name}))"), &format!("kits[{name}]['settings'] | "))
  }

  fn line(&self, code: &str, over: &str) -> String {
    format!("load({}, {code}, settings={over}__import__('json').loads({}), folder={})", json!(self.name), self.settings, json!(self.folder))
  }
}

/// The text of a file that a stranger can have laid there: a pipe or a device has no end.
pub(crate) fn reads(path: &Path) -> io::Result<String> { if fs::metadata(path)?.is_file() { fs::read_to_string(path) } else { Err(io::Error::other("it is no file")) } }

fn his(path: &str) -> PathBuf { path.strip_prefix("~/").and_then(|rest| Some(env::home_dir()?.join(rest))).unwrap_or_else(|| path.into()) }

fn verb(line: &str) -> Option<&str> {
  let rest = ["async def ", "def ", "class "].iter().find_map(|head| line.strip_prefix(head))?;
  // `FIRST`, `BEFORE` and their like are what a kit says to furb, and each one has its own.
  rest.split(|c: char| !c.is_alphanumeric() && c != '_').next().filter(|name| name.contains(char::is_lowercase) && !name.starts_with('_'))
}

/// Where second copies stand: in the folder of the setting while that is there, and else beside the sessions. The named one comes behind.
fn named(home: &Path) -> Option<PathBuf> {
  let file = home.join("furb.toml");
  settings::joined(fs::read_to_string(&file).ok().map(|text| (file, text))).get("spare").as_str().filter(|one| !one.is_empty()).map(his)
}

fn spares(home: &Path) -> (PathBuf, Option<PathBuf>) {
  let named = named(home);
  (named.clone().filter(|one| one.is_dir()).unwrap_or_else(|| home.join("spares")), named)
}

/// The kit that a setting names by its folder, which counts from the project or the folder of its file.
pub(crate) fn led(key: &str, from: &Value, file: &Path) -> Option<(String, PathBuf)> {
  let name = key.strip_prefix("kits.")?.strip_suffix(".from").filter(|name| names(name))?;
  let near = file.parent().map(|near| if near.ends_with(".furb") { near.parent().unwrap_or(near) } else { near })?;
  Some((name.to_owned(), near.join(his(from.as_str()?))))
}

fn called(at: PathBuf) -> Option<(String, PathBuf)> { Some((at.file_name()?.to_str()?.to_owned(), at)) }
pub(crate) fn is_kit((_, at): &(String, PathBuf)) -> bool { at.join("kit.toml").exists() }

/// Whether a kit can have a name. It becomes a folder of its copy, so it is none that leads out of there.
fn names(name: &str) -> bool { !name.is_empty() && !name.starts_with('.') && !name.contains('/') }

/// Which sessions there are, in one file. What a session is stands in its own log.
pub(crate) struct Index(Connection);

pub(crate) fn wrong(of: &str, stops: bool, says: String, why: String) -> Wrong { Wrong { of: of.to_owned(), stops, says, why } }

impl Index {
  /// Opens the index of a home, and says what it means for people when it was lost, and why. It comes anew from the log of each session.
  fn open(home: &Path) -> Result<(Self, Option<(String, String)>)> {
    let (path, all) = (home.join("index"), home.join("sessions"));
    let why = if fs::metadata(&path).is_ok_and(|one| one.len() > 0) {
      let Some(why) = furb_log::damage(&path)? else { return Ok((Self::at(&path)?, None)) };
      let aside = home.join(format!("index.damaged{:.0}", furb_machine::now()));
      fs::rename(&path, &aside).at(&path)?;
      ["index-wal", "index-shm"].iter().try_for_each(|name| there(fs::remove_file(home.join(name))).map(drop)).at(home)?;
      format!("{why}. The old one is {}", aside.display())
    } else {
      "it was gone".to_owned()
    };
    let (index, mut many) = (Self::at(&path)?, 0);
    for one in fs::read_dir(&all).at(&all)? {
      many += usize::from(index.takes(&one?.path().join("log"))?);
    }
    many += index.finds(home)?;
    Ok((index, (many > 0).then(|| (format!("The list of the sessions could not be read, so it was made anew from the logs of {many}. Drafts, pins and the rights of others are gone"), why))))
  }

  /// Takes the session of a log into the list, when the log can say which one it is.
  fn takes(&self, log: &Path) -> Result<bool> {
    let said = || Some(serde_json::from_str::<(Info, Value)>(&Log::reads(log).ok()?.stands().ok()??).ok()?.0);
    let Some(mut info) = said() else { return Ok(false) };
    let top = shared(&info.folder);
    self.0.execute("insert or ignore into project(id, folder) values(?, ?)", params![info.project, top.to_string_lossy()])?;
    // A folder is one project. After the disk of all went it can have a new one already, and then the session goes there.
    let it = "select id from project where id = ?1 or folder = ?2 order by id != ?1";
    info.project = self.0.query_row(it, params![info.project, top.to_string_lossy()], |r| r.get(0))?;
    self.put(&info, None)?;
    Ok(true)
  }

  /// Takes each session of which a second copy stands alone, as when the disk of all went. Another machine can keep its own copies there,
  /// so no start does this while the list is whole.
  pub(crate) fn finds(&self, home: &Path) -> Result<usize> {
    let (known, mut many) = (self.all()?.into_iter().map(|(info, ..)| info.id).collect::<BTreeSet<_>>(), 0);
    for one in there(fs::read_dir(spares(home).0))?.into_iter().flatten() {
      let one = one?;
      if one.file_name().to_str().is_some_and(|name| !name.contains('-') && !known.contains(name)) {
        many += usize::from(self.takes(&one.path())?);
      }
    }
    Ok(many)
  }

  fn at(path: &Path) -> Result<Self> {
    let db = Connection::open(path)?;
    furb_log::takes(&db, &format!("To begin anew with your settings, move `index` and `sessions` out of {}", path.with_file_name("").display()))?;
    db.execute_batch("pragma journal_mode = wal; pragma synchronous = normal; pragma secure_delete = on;
      create table if not exists session(id text primary key, name text not null, model text not null, project text not null, folder text not null, by text not null, born real not null, ended integer not null, busy integer not null, stand text) strict;
      create table if not exists project(id text primary key, folder text not null unique) strict;
      create table if not exists person(name text not null, project text not null, may text not null, primary key(name, project)) strict;
      create table if not exists note(who text not null, name text not null, value text not null, primary key(who, name)) strict;")?;
    // One of a furb of before has no place for a worktree.
    if db.prepare("select tree from session").is_err() {
      let folders: Vec<String> = db.prepare("select distinct folder from session")?.query_map([], |r| r.get(0))?.collect::<rusqlite::Result<_>>()?;
      let whole = db.unchecked_transaction()?;
      whole.execute_batch("alter table session add column tree text not null default ''")?;
      for folder in folders {
        // A folder on a disk that hangs holds no start: its sessions stand in their project then.
        let ((says, said), at) = (mpsc::channel(), PathBuf::from(&folder));
        aside("tree", move || drop(says.send(worktree(&at))), |_| ());
        if let Ok(tree) = said.recv_timeout(Duration::from_millis(500)) && !tree.as_os_str().is_empty() {
          whole.execute("update session set tree = ?1 where folder = ?2", params![tree.to_string_lossy(), folder])?;
        }
      }
      whole.commit()?;
    }
    Ok(Self(db))
  }

  fn does(&self, change: &str, by: impl Params) -> Result<()> { Ok(self.0.prepare_cached(change)?.execute(by).map(drop)?) }

  fn asks<T, A: FromIterator<T>>(&self, question: &str, by: impl Params, each: impl FnMut(&Row<'_>) -> Result<T>) -> Result<A> {
    self.0.prepare(question)?.query_and_then(by, each)?.collect()
  }

  /// Keeps what a session is, and with which state it is `born`: until its log has a row, that alone says whether its model was given.
  pub(crate) fn put(&self, info: &Info, born: Option<&Stand>) -> Result<()> {
    self.does("insert into session(id, name, model, project, folder, by, born, ended, busy, stand, tree) values(?1, ?2, ?3, ?4, ?5, ?6, ?7, ?8, 0, ?9, ?10) on conflict(id) do update set name = ?2, project = ?4, by = ?6, ended = ?8",
      params![info.id, info.name, info.model, info.project, info.folder.to_string_lossy(), info.by, info.born, i64::from(info.ended) + i64::from(info.his), born.map(serde_json::to_string).transpose()?, info.tree.to_string_lossy()])
  }

  pub(crate) fn remove(&self, id: &str) -> Result<()> {
    self.does("delete from session where id = ?", [id])?;
    self.does("delete from note where name like '%.' || ?", [id])?;
    // Words of him stood in both, and the file beside the index holds them until a page of it is written over.
    Ok(self.0.query_row("pragma wal_checkpoint(truncate)", [], |_| Ok(()))?)
  }

  /// Whether one that it began is open.
  pub(crate) fn helps(&self, id: &str) -> Result<bool> { Ok(self.0.prepare_cached("select 1 from session where by = ? and ended = 0")?.exists([id])?) }

  /// Counts that a session is about to open, so a start looks into its log, and knows how often in a row furb ended there.
  pub(crate) fn opens(&self, id: &str) -> Result<Vec<u32>> { self.asks("update session set busy = busy + 1 where id = ? returning busy", [id], |one| Ok(one.get(0)?)) }

  /// A try that furb outlived is no end of it: a session like this opens at once at the next start.
  pub(crate) fn forgives(&self, id: &str) -> Result<()> { self.does("update session set busy = min(busy, 2) where id like ?", [id]) }

  /// Keeps how a session stands as it opened, for the day its log is gone, or its Python goes.
  pub(crate) fn stands(&self, info: &Info, stand: &Stand, busy: bool) -> Result<()> {
    self.does("update session set busy = ?, stand = ? where id = ?", params![busy, serde_json::to_string(stand)?, info.id])
  }

  /// Each session with how it stood as it rested last, and how often the daemon opened it since.
  fn all(&self) -> Result<Vec<(Info, Stand, u32)>> {
    self.asks("select id, name, model, project, folder, by, born, ended, stand, busy, tree from session order by born", [], |r| {
      let info = Info { id: r.get(0)?, name: r.get(1)?, model: r.get(2)?, project: r.get(3)?, folder: r.get::<_, String>(4)?.into(), tree: r.get::<_, String>(10)?.into(), by: r.get(5)?, born: r.get(6)?, ended: r.get(7)?, his: r.get::<_, i64>(7)? > 1 };
      let stand = r.get::<_, Option<String>>(8)?.and_then(|text| serde_json::from_str::<Stand>(&text).ok()).unwrap_or_default();
      let busy = r.get::<_, u32>(9)?.max(u32::from(stand.row == 0));
      Ok((info, stand, busy))
    })
  }

  pub(crate) fn projects(&self) -> Result<BTreeMap<String, PathBuf>> {
    self.asks("select id, folder from project", [], |r| Ok((r.get(0)?, r.get::<_, String>(1)?.into())))
  }

  pub(crate) fn note(&self, who: &str, name: &str, value: &Value) -> Result<()> {
    match value {
      Value::Null => self.does("delete from note where who = ? and name = ?", [who, name]),
      _ => self.does("insert or replace into note(who, name, value) values(?, ?, ?)", params![who, name, value.to_string()]),
    }
  }

  pub(crate) fn notes(&self, who: &str) -> Result<BTreeMap<String, Value>> {
    self.asks("select name, value from note where who = ?", [who], |r| Ok((r.get(0)?, serde_json::from_str(&r.get::<_, String>(1)?)?)))
  }

  /// Who has which right in which project. An empty project stands for each one.
  pub(crate) fn people(&self) -> Result<Vec<(String, String, Option<May>)>> {
    self.asks("select name, project, may from person", [], |r| Ok((r.get(0)?, r.get(1)?, serde_json::from_value(Value::String(r.get(2)?)).ok())))
  }

  pub(crate) fn allow(&self, who: &str, project: &str, may: Option<May>) -> Result<()> {
    self.does("replace into person(name, project, may) values(?, ?, ?)", params![who, project, json!(may).as_str().unwrap_or_default()])
  }
}
