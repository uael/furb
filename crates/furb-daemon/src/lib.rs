//! The daemon: it owns each session of a person on a machine.
//!
//! One loop takes what happened, one thing after the other, and [`core`] says what follows. All that takes time has a thread of its own: the Python of a session
//! with its log in [`work`], commands and replies in [`jobs`], what a face wants to read in [`looks`], and the faces themselves. So nobody waits for anybody else.
//!
//! What must outlive a kill stands in the log of its session before anything follows from it. A start opens each session that was at work, and begins its open
//! calls again: a command or a reply that still runs is found by its folder, and none runs twice.

use crate::{core::{Act, Core, Happened, MOST, Whom}, faces::Mouth, pool::Pool, site::Site, work::Stepped};
use furb_machine::{At as _, Fault, Result, files::there, goes_first, held, job, now, opens_many, sign, takes, zone};
use furb_protocol::{Hello, Place, Told, What};
use rustix::process::setsid;
use serde_json::json;
use std::{collections::BTreeMap, env, fs, io, os::unix::{fs::{MetadataExt as _, PermissionsExt as _}, net::UnixListener}, path::PathBuf, panic::{AssertUnwindSafe, catch_unwind}, sync::{Arc, mpsc::{self, RecvTimeoutError, Sender}}, thread, time::Duration};

mod before;
mod core;
mod faces;
mod jobs;
mod kits;
mod login;
mod looks;
mod paths;
mod pool;
mod settings;
mod site;
mod solo;
mod stand;
mod tidy;
mod view;
mod work;

pub use solo::Solo;

/// A furb that served for so long is good enough to come back to.
const GOOD: Duration = Duration::from_secs(10);
/// And for so long, to take the place of the one that stands there.
const PROVED: Duration = Duration::from_secs(3600);
/// So long a repair waits for the daemon to end.
const ENDS: Duration = Duration::from_secs(20);
/// So many seconds the loop sleeps at most before it looks whether its home still stands.
const LOOKS: f64 = 20.0;

/// Serves until [`furb_protocol::What::Restart`] or a kill. It gives nothing back when another daemon serves this home already.
pub fn serve(place: Place) -> Result<()> {
  let Place { home, root, program, interpreter, .. } = place.clone();
  fs::set_permissions(&home.0, fs::Permissions::from_mode(0o700)).at(&home.0)?;
  let Some(lock) = held(&home.lock()).at(home.lock())? else { return Ok(()) };
  sign(&lock)?;
  let (own, at) = (lock.metadata()?, home.lock());
  // The terminal in which somebody began it can close, and the shell of `Site::path` has to have none.
  let _own = setsid();
  goes_first();
  opens_many()?;
  let owner = format!("@{}", env::var("USER").unwrap_or_else(|_| "owner".to_owned()));
  let hello = Hello { you: owner.clone(), owner: true, build: env!("CARGO_PKG_VERSION").to_owned(), root, home: env::home_dir().unwrap_or_default(), now: now(), zone: zone(now()) };
  let (socket, was) = (home.socket(), before::stamp(&program));
  let site = Arc::new(Site::new(place)?);
  site.sweep()?;
  if let Some(why) = env::var("FURB_WHY").ok().filter(|why| !why.is_empty()) {
    site.tells(format!("The furb of now does not start: {why}. So the one of before serves, until `furb restart` tries the other one again"));
  }
  let sessions = site.all()?;
  let (projects, people) = {
    let index = site.index();
    (index.projects()?, index.people()?)
  };
  let seen = site.watch(&[], &projects);
  let mut roots = site.roots();
  // The folder of a project has its real name, so the home of the person that is compared with it needs its own.
  roots.home = fs::canonicalize(&roots.home).unwrap_or(roots.home);
  let mut core = Core::new(hello, sessions, projects, people, seen, roots);
  // The old socket goes once this one can serve, and nobody else can: the lock says so.
  there(fs::remove_file(&socket)).at(&socket)?;
  let listener = UnixListener::bind(&socket).at(&socket)?;
  let (says, hears) = mpsc::channel::<Happened>();
  let (joins, joined) = mpsc::channel();
  thread::Builder::new().name("door".to_owned()).spawn({
    let says = says.clone();
    move || faces::listen(&listener, &owner, &says, &joins)
  })?;
  // The shell of the person can take a second to say its folders, so it is asked before the first command waits for that.
  thread::Builder::new().name("path".to_owned()).spawn({
    let site = Arc::clone(&site);
    move || site.path().len()
  })?;
  thread::Builder::new().name("before".to_owned()).spawn({
    let site = Arc::clone(&site);
    move || {
      let serves = before::Furb::stands(&site.own, &site.program, &interpreter);
      thread::sleep(GOOD);
      if let Err(why) = [&site.cache, &site.used].into_iter().try_for_each(|folder| tidy::cache(folder, site.interpreter.name())) {
        note(&format!("what is old in the cache could not be taken away: {why}"));
      }
      // The one that stands there has served, and a fault of a newer one can show late.
      if site.home.0.join("before").exists() {
        thread::sleep(PROVED);
      }
      if let Err(why) = serves.and_then(|serves| before::keeps(&site.home.0, &site.own, &site.program, &interpreter, serves)) {
        site.tells(format!("No furb of before could be kept: {why}"));
      }
    }
  })?;
  let cores = thread::available_parallelism().map_or(4, usize::from);
  let shell = Shell { site, says, steps: Pool::new("step", (cores / 2).max(2), MOST)?, reads: Pool::new("look", 4, 0)?, asks: Pool::new("ask", 8, 2)?, spares: Pool::new("spare", 1, 0)?, stops: Pool::new("stop", 1, 0)?, logins: Arc::default() };
  let (mut mouths, mut newer) = (BTreeMap::<u64, Mouth>::new(), None);
  loop {
    for act in core.acts() {
      let (face, told) = match act {
        Act::Tell { face, told } => (face, told),
        Act::Notes { face, who } => (face, Told::Notes(shell.site.index().notes(&who)?)),
        Act::End => return Ok(()),
        act => {
          // One that finds no room on the disk, or no thread, fails alone.
          if let Err(why) = shell.does(act) {
            shell.site.tells(format!("One thing failed that furb had to do, and all else goes on: {why}"));
          }
          continue;
        }
      };
      mouths.extend(joined.try_iter());
      if let Some(mouth) = mouths.get(&face) {
        mouth.say(&told);
      }
    }
    // Nobody can reach a daemon whose home was deleted. The supervisor of each command ends it by the same sign.
    if !fs::metadata(&at).is_ok_and(|now| (now.dev(), now.ino()) == (own.dev(), own.ino())) {
      return Ok(());
    }
    // A build that is being written changes again within a second.
    let is = before::stamp(&shell.site.program().unwrap_or_default()).filter(|is| Some(*is) != was && is.1.elapsed().is_ok_and(|since| since.as_secs() > 1));
    if is.is_some() && is != newer {
      newer = is;
      core.happens(Happened::Newer(is.map_or_default(|is| format!("{:?}", is.1))), now());
      continue;
    }
    let wait = core.next(now()).map_or(LOOKS, |at| (at - now()).clamp(0.0, LOOKS));
    let happened = match hears.recv_timeout(Duration::from_secs_f64(wait)) {
      Ok(happened) => happened,
      Err(RecvTimeoutError::Timeout) => Happened::Tick,
      Err(RecvTimeoutError::Disconnected) => return Ok(()),
    };
    if let Happened::Left { face } = &happened {
      mouths.remove(face);
      shell.logins.leaves(*face);
    }
    core.happens(happened, now());
  }
}

/// Repairs what can keep furb from starting, and gives a line for each thing that it did. It ends the daemon, and what that began goes on.
pub fn repair(place: Place) -> Result<Vec<String>> {
  let Place { home, cache, .. } = place.clone();
  let mut told = Vec::new();
  let Some((lock, ended)) = takes(&home.lock(), ENDS).at(home.lock())? else {
    return Err(Fault(format!("the daemon that runs did not end within {} seconds, as one that waits for its disk. Nothing was changed. Look whether the disk of {} answers, and repair again", ENDS.as_secs(), home.0.display())));
  };
  if ended {
    told.push("The daemon that ran was ended. Commands and replies go on".to_owned());
  }
  // What furb compiled once it can compile again.
  there(fs::remove_dir_all(&cache)).at(&cache)?;
  let site = Site::new(place)?;
  let found = site.index().finds(&site.home.0)?;
  if found > 0 {
    told.push(format!("{found} that stood only as a second copy are back in the list"));
  }
  let known: BTreeMap<String, i64> = site.all()?.into_iter().map(|(info, stand, _)| (info.id, stand.row)).collect();
  let folders = site.home.0.join("sessions");
  for one in fs::read_dir(&folders).at(&folders)? {
    let path = one?.path();
    let Some(id) = path.file_name().and_then(|name| name.to_str()).filter(|name| !name.contains(' ')) else { continue };
    let log = path.join("log");
    match if log.exists() { furb_log::damage(&log) } else { Ok(None) } {
      Ok(None) => {}
      Ok(Some(why)) => told.push(match work::lost(&site, id, known.get(id).copied().unwrap_or(0), &why) {
        Ok(()) => format!("The log of {id} was damaged: {why}. {}", if log.exists() { "Its second copy stands in its place" } else { "It had no second copy, so it begins anew" }),
        Err(why) => format!("The log of {id} stays as it is: {why}"),
      }),
      Err(why) => told.push(format!("Nobody can read the log of {id} now, so it stays as it is: {why}")),
    }
    there(fs::remove_file(path.join("heap"))).at(&path)?;
  }
  let again = site.index().forgives()?;
  if again > 0 {
    told.push(format!("{again} that stood aside may open again"));
  }
  told.extend(site.faults());
  drop(lock);
  Ok(told)
}

/// What does the acts.
struct Shell {
  site: Arc<Site>,
  says: Sender<Happened>,
  /// What computes.
  steps: Pool,
  /// What waits for the disk alone.
  reads: Pool,
  /// What waits for a program of a kit.
  asks: Pool,
  /// Second copies, one after the other.
  spares: Pool,
  /// Stops and pauses, in their order. They wait for the disk, and for a reply that begins anew.
  stops: Pool,
  logins: Arc<login::Logins>,
}

impl Shell {
  /// Puts a mark at a call, after each one that was asked before it. Nobody hears of a fault once the session is gone.
  fn marks(&self, id: String, name: String, how: &'static str, mark: impl FnOnce(&Site, &str, &str) -> io::Result<()> + Send + 'static) {
    let site = Arc::clone(&self.site);
    self.stops.does(&id.clone(), true, move || {
      if let Err(why) = mark(&site, &id, &name) && site.folder(&id).exists() {
        site.tells(format!("{name} could not be {how}: {why}"));
      }
    });
  }

  /// A line of threads does it, or a thread of its own while its folder does not answer, so nobody else waits for that.
  fn there(&self, pool: &Pool, (of, folder): (String, PathBuf), first: bool, work: impl FnOnce() + Send + 'static) {
    let site = Arc::clone(&self.site);
    pool.does(&of, first, move || if site.away([&folder]).is_empty() { work() } else { drop(thread::spawn(work)) });
  }

  fn does(&self, act: Act) -> Result<()> {
    let (site, says) = (Arc::clone(&self.site), self.says.clone());
    // With no loop left nobody hears it, and the next daemon asks the log.
    let say = move |happened| drop(says.send(happened));
    match act {
      act @ (Act::Look { .. } | Act::Recall { .. } | Act::Open { .. } | Act::Watch { .. } | Act::Settings(_) | Act::Offers) => {
        let pool = if matches!(&act, Act::Offers) || matches!(&act, Act::Look { line, .. } if matches!(line.what, What::Models | What::Look { .. })) { &self.asks } else { &self.reads };
        let (at, first) = match &act {
          Act::Look { of, .. } => ((of.info.id.clone(), of.info.folder.clone()), of.first),
          Act::Settings(info) => ((String::new(), info.folder.clone()), false),
          _ => Default::default(),
        };
        self.there(pool, at, first, move || looks(&site, act, &say));
      }
      Act::First(id) => {
        self.steps.hurries(&id);
        self.asks.hurries(&id);
      }
      Act::Step { info, stand, body, came, first } => {
        let id = info.id.clone();
        self.there(&self.steps, (info.id.clone(), info.folder.clone()), first, move || {
          let before = stand.clone();
          // One session whose step breaks furb itself is set aside, and all others go on.
          let done = catch_unwind(AssertUnwindSafe(|| {
            let again = |part| say(Happened::Opens { id: info.id.clone(), part });
            work::step(work::On { site: &site, info: &info, now: now(), again: &again }, body.map(|body| *body), stand, came)
          }));
          let (body, stepped) = done.unwrap_or_else(|_| (None, Stepped { stand: before, halted: Some("furb itself failed at it".to_owned()), ..Stepped::default() }));
          say(Happened::Stepped { id, body: body.map(Box::new), stepped: Box::new(stepped) });
        });
      }
      Act::Rest { info, stand, body } => {
        self.there(&self.steps, (info.id.clone(), info.folder.clone()), false, move || {
          if let Err(why) = work::rest(&site, &info, *body, &stand) {
            note(&format!("{} could not be laid to rest: {why}", info.id));
          }
          say(Happened::Rested { id: info.id });
        });
      }
      Act::Start { info, name, model } => {
        let (id, call) = (info.id.clone(), name.clone());
        if let Err(why) = (jobs::Job { site, info, name, model, says: self.says.clone() }).start() {
          say(Happened::Came { id, came: work::Came::new(json!(["done", call, null, format!("it could not begin: {why}")])) });
        }
      }
      Act::Stop { id, name, anew } => self.marks(id, name, "stopped", move |site, id, name| jobs::stop(site, id, name, anew.as_deref())),
      Act::Remove { info, whom, key } => drop(thread::Builder::new().name("remove".to_owned()).spawn(move || {
        say(Happened::Answered { whom, told: match site.remove(&info) {
          Ok(()) => Told::Kept { key, row: 0 },
          Err(why) => Told::refused(key, why.0),
        } });
      })?),
      Act::Hold { id, name, on } => {
        let steps = self.steps.clone();
        self.marks(id, name, "paused or resumed", move |site, id, name| {
          let folder = jobs::place(site, id, name);
          job::hold(&folder, on).map(|()| steps.does(id, true, move || job::settle(&folder)))
        });
      }
      Act::Begin { whom, key, mut info, copy } => {
        self.there(&self.steps, (info.id.clone(), info.folder.clone()), true, move || {
          let (own, of, made) = (!info.model.is_empty() || copy.is_some(), copy.is_some(), site.begin(&mut info, copy));
          say(match made {
            Ok(project) => Happened::Begun { whom, key, chosen: if own { String::new() } else { info.model.clone() }, info, project, copy: of },
            Err(why) => Happened::Answered { whom, told: Told::refused(key, why.0) },
          });
        });
      }
      Act::Login { face, key, service, name } => {
        let logins = Arc::clone(&self.logins);
        thread::Builder::new().name("login".to_owned()).spawn(move || logins.runs(&site, &(face, key), (&service, &name), &say))?;
      }
      Act::Types { face, key, of, text } => say(self.logins.types((face, key), &of, &text)),
      Act::Spare(id) => {
        self.spares.does(&id.clone(), false, move || {
          if let Err(why) = site.spares(&id) && site.folder(&id).join("log").exists() { // one that has no log says so itself as it opens
            site.tells(format!("{id} has no new second copy: {why}"));
          }
        });
      }
      Act::Tidy { info, stand, over } => {
        self.spares.does(&info.id.clone(), false, move || {
          match tidy::session(&site, &info, &stand, over) {
            Ok(new) if new.is_empty() => {}
            Ok(new) => {
              let text = format!("These in your $TMPDIR are large, or nobody used them for 7 days: {}. Delete what you need no more. What nobody changes goes by itself, so `touch` what you only read", new.join(", "));
              say(Happened::Came { id: info.id.clone(), came: work::Came::tells(&text) });
            }
            Err(why) => note(&format!("what {} left could not be taken away: {why}", info.id)),
          }
          if over {
            say(Happened::Rested { id: info.id });
          }
        });
      }
      Act::Put(info) => site.index().put(&info)?,
      Act::Note { who, name, value } => site.index().note(&who, &name, &value)?,
      Act::Allow { who, project, may } => site.index().allow(&who, &project, may)?,
      Act::Tell { .. } | Act::Notes { .. } | Act::End => {}
    }
    Ok(())
  }
}

/// Does what waits for the disk or a kit alone, and says what it found.
fn looks(site: &Arc<Site>, act: Act, say: &impl Fn(Happened)) {
  match act {
    Act::Open { face, info, after, most, row, commands, runs } => {
      let (page, commands) = looks::opened(site, &info, after, most, row, commands);
      let wrote = jobs::wrote(site, &info.id, runs);
      say(Happened::Opened { face, id: info.id, page, commands, wrote });
    }
    Act::Recall { whom, key, info, row } => {
      if let Some(told) = looks::recall(site, &info, &key, row).unwrap_or_else(|why| Some(Told::refused(key, why.0))) {
        say(Happened::Answered { whom, told });
      }
    }
    Act::Look { whom, line, of } => {
      let models = matches!((&whom, &line.what), (Whom::Face(_), What::Models));
      say(Happened::Answered { whom, told: looks::look(site, &line, &of) });
      if models {
        // A view of them that stays open asks again and again, and has the accounts of that moment too.
        say(Happened::Offers(site.renewed(9.0)));
      }
      if matches!(line.what, What::Set { .. }) {
        say(Happened::Due);
      }
    }
    Act::Watch { all, projects } => {
      if let Some(seen) = site.watch(&all, &projects) {
        say(Happened::Watched(Box::new(seen)));
      }
    }
    Act::Settings(info) => say(Happened::Follows { id: info.id.clone(), told: Told::Settings(Box::new(looks::settings(site, &info))) }),
    Act::Offers => say(Happened::Offers(site.renewed(0.0))),
    _ => {}
  }
}

/// Writes a line for who repairs furb.
#[expect(clippy::print_stderr, reason = "stderr of the daemon is its file of faults")]
fn note(text: &str) { eprintln!("{:.0} {text}", now()) }
