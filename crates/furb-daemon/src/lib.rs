//! The daemon: it owns each session of a person on a machine.
//!
//! One loop takes what happened, one thing after the other, and [`core`] says what follows. All that takes time has a thread of its own: a
//! session's Python with its log in [`work`], commands and replies in [`jobs`], what a face reads in [`looks`], and each face.
//!
//! What must outlive a kill stands in the log of its session before anything follows from it. A start opens each session that was at work,
//! and begins its open calls again: a command or a reply that still runs is found by its folder, and none runs twice.

use crate::{core::{Act, Core, Happened, MOST, Whom, fleet}, faces::Mouth, pool::{Pool, caught}, site::{FULL, Info, Site}};
use furb_machine::{At as _, Fault, Result, aside, files::there, held, job, now, opens_many, sign, takes, zone};
use furb_protocol::{Hello, Line, Place, Told, What};
use rustix::process::setsid;
use std::{collections::BTreeMap, env, fs, io::{self, Write as _}, os::unix::{fs::{MetadataExt as _, PermissionsExt as _}, net::UnixListener}, path::PathBuf, ptr, sync::{Arc, mpsc::{self, Receiver, RecvTimeoutError, Sender}}, thread, time::{Duration, Instant}};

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
mod stand;
mod tidy;
mod trees;
mod view;
mod wall;
mod work;

/// A furb that served for so long is good enough to come back to.
const GOOD: Duration = Duration::from_secs(10);
/// And for so long, to take the place of one that is no day old, since a fault can show late.
const PROVED: Duration = Duration::from_secs(3600);
/// So long a repair waits for the daemon to end.
const ENDS: Duration = Duration::from_secs(20);
/// So many seconds the loop sleeps at most, then it looks for its home.
const LOOKS: f64 = 20.0;

/// Serves until [`furb_protocol::What::Restart`] or a kill. It gives nothing back when another daemon serves this home already.
#[expect(clippy::too_many_lines, reason = "each act that the loop itself does is one arm")]
pub fn serve(place: Place) -> Result<()> {
  let Place { home, root, program, interpreter, .. } = place.clone();
  fs::set_permissions(&home.0, fs::Permissions::from_mode(0o700)).at(&home.0)?;
  let at = home.lock();
  let Some(lock) = held(&at).at(&at)? else { return Ok(()) };
  sign(&lock)?;
  let own = lock.metadata()?;
  // The terminal in which somebody began it can close, and the shell of `Site::path` has to have none.
  let _own = setsid();
  opens_many()?;
  let (socket, mut newer) = (home.socket(), before::stamp(&program));
  let site = Arc::new(Site::new(place)?);
  let owner = site.owner.clone();
  let hello = Hello { you: owner.clone(), owner: true, build: site.furb.clone(), root, home: site.roots().home, furb_home: home.0, now: now(), zone: zone(now()), serves: furb_protocol::key() };
  site.sweep()?;
  site.lasts(&interpreter).unwrap_or_else(|why| note(&format!("the Python of a furb could not be kept: {why}")));
  if let Ok(why) = env::var("FURB_WHY") {
    site.tells("older", false, "The furb of now does not start. So the one of before serves, until `furb restart` tries the other one again".to_owned(), why);
  }
  let (sessions, projects) = (site.all()?, site.index().projects()?);
  // All at once, since each that is away costs its first question two seconds.
  drop(site.away(projects.values().chain(&site.afar()).chain(sessions.iter().filter(|one| !one.0.ended).flat_map(|one| [&one.0.folder, &one.0.tree]))));
  let still = site.still(&sessions)?;
  let seen = site.watch(&[], &projects);
  let mut roots = site.roots();
  // A project has its real name, so the home that is compared with it needs its own.
  roots.home = fs::canonicalize(&roots.home).unwrap_or(roots.home);
  let mut core = Core::new(hello, sessions, projects, site.index().people()?, seen, roots, still);
  // By the lock nobody else can serve now.
  there(fs::remove_file(&socket)).at(&socket)?;
  let listener = UnixListener::bind(&socket).at(&socket)?;
  let (says, hears) = mpsc::channel::<Happened>();
  let (joins, joined) = mpsc::channel();
  let tells = says.clone();
  aside("door", move || faces::listen(&listener, &owner, &tells, &joins), |_| ());
  // The shell of the person can take a second to say its folders, so it is asked before the first command waits for that.
  aside("path", { let site = Arc::clone(&site); move || site.paths() }, |_| ());
  aside("before", {
    let site = Arc::clone(&site);
    move || {
      let serves = before::Furb::stands(&site.own, &site.program, &interpreter);
      thread::sleep(GOOD);
      for folder in [&site.cache, &site.used] {
        tidy::cache(folder, site.interpreter.name());
      }
      if before::stamp(&site.home.0.join("before")).is_some_and(|(_, at)| at.elapsed().is_ok_and(|since| since < 24 * PROVED)) {
        thread::sleep(PROVED);
      }
      if let Err(why) = serves.and_then(|serves| before::keeps(&site.home.0, &site.own, &site.program, &interpreter, serves)) {
        site.tells("before", false, "No furb could be kept to which this one can go back".to_owned(), why.0);
      }
    }
  }, |_| ());
  let cores = thread::available_parallelism().map_or(4, usize::from);
  let one = |name| Pool::new(name, 1, 0);
  let mut shell = Shell { left: jobs::guards(&site, says.clone()), site, says, steps: Pool::new("step", (cores / 2).max(2), MOST), reads: Pool::new("look", 4, 0), asks: Pool::new("ask", 8, 2), sets: one("set"), spares: one("spare"), packs: one("pack"), stops: one("stop"), starts: one("start"), logins: Arc::default(), recalls: BTreeMap::new() };
  let mut mouths = BTreeMap::<u64, Mouth>::new();
  let mut ways = BTreeMap::<u64, Sender<Line>>::new();
  loop {
    for act in core.acts() {
      let (face, told) = match act {
        Act::Tell { face, told } => (face, told),
        Act::Notes { face, who } => (face, Told::Notes(shell.site.index().notes(&who)?)),
        Act::End { face } => {
          mouths.remove(&face).into_iter().for_each(Mouth::ends);
          return shell.site.ends();
        }
        Act::Link { link, at, after } => {
          let (lines, rest) = mpsc::channel();
          ways.insert(link, lines);
          let (says, home) = (shell.says.clone(), shell.site.home.clone());
          aside("far", move || fleet::links(&home, (link, &at, after), &rest, &says), |_| ());
          continue;
        }
        Act::Unlink(link) => {
          ways.remove(&link);
          continue;
        }
        Act::Pass { link, line } => {
          // When it is gone its end is on its way, and the line is said again behind it.
          ways.get(&link).into_iter().for_each(|way| drop(way.send(line.clone())));
          continue;
        }
        act => {
          // One that finds no room on the disk, or no thread, fails alone.
          if let Err(why) = shell.does(act) {
            once(&shell.says, format!("One thing failed that furb had to do, and all else goes on: {why}"));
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
    if let Some(is) = before::stamp(&shell.site.program().unwrap_or_default()).filter(|is| Some(*is) != newer && is.1.elapsed().is_ok_and(|since| since.as_secs() > 1)) {
      newer = Some(is);
      core.happens(Happened::Newer(format!("{:?}", is.1)), now());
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
  let Some((_lock, ended)) = takes(&home.lock(), ENDS).at(home.lock())? else {
    return Err(Fault(format!("the daemon that runs did not end within {} seconds, as one that waits for its disk. Nothing was changed. Look whether the disk of {} answers, and repair again", ENDS.as_secs(), home.0.display())));
  };
  if ended {
    told.push("The daemon that ran was ended. Commands and replies go on".to_owned());
  }
  // What furb compiled once it can compile again.
  there(fs::remove_dir_all(&cache)).at(&cache)?;
  let site = Site::new(place)?;
  if ended {
    site.ends()?;
  }
  let found = site.index().finds(&site.home.0)?;
  if found > 0 {
    told.push(format!("{found} that stood only as a second copy are back in the list"));
  }
  site.index().forgives("%")?;
  told.extend(site.faults().iter().map(ToString::to_string));
  Ok(told)
}

struct Shell {
  site: Arc<Site>,
  says: Sender<Happened>,
  steps: Pool,
  reads: Pool,
  /// What waits for a program of a kit.
  asks: Pool,
  /// Settings: no change takes another one away.
  sets: Pool,
  spares: Pool,
  packs: Pool,
  /// Stops and pauses, in their order. They wait for the disk, and for a reply that begins anew.
  stops: Pool,
  /// What gets a thread of its own, for which it can have to wait.
  starts: Pool,
  logins: Arc<login::Logins>,
  left: Sender<PathBuf>,
  /// What reads an answer out of the log of a session holds the first, and its removal waits at the second.
  recalls: BTreeMap<String, (Sender<()>, Receiver<()>)>,
}

impl Shell {
  /// Puts a mark at a call, after each one that was asked before it. Nobody hears of a fault once the session is gone.
  fn marks(&self, id: String, name: String, how: &'static str, mark: impl FnOnce(&Site, &str, &str) -> io::Result<()> + Send + 'static) {
    let (site, says) = (Arc::clone(&self.site), self.says.clone());
    self.stops.does(&id.clone(), true, move || {
      if let Err(why) = mark(&site, &id, &name) && site.folder(&id).exists() {
        once(&says, format!("{name} could not be {how}: {why}"));
      }
    });
  }

  /// A line of threads waits for it, but only a moment for what reads, as any path can be asked for, and while its folder does not answer.
  fn there(&self, pool: &Pool, Info { id, folder, .. }: Info, first: bool, work: impl FnOnce() + Send + 'static) {
    let (site, reads) = (Arc::clone(&self.site), ptr::eq(pool, &raw const self.reads));
    pool.does(&id, first, move || {
      let (ends, ended) = mpsc::channel::<()>();
      aside("does", move || drop((work(), ends)), |_| ());
      while ended.recv_timeout(Duration::from_millis(200)) == Err(RecvTimeoutError::Timeout) && !reads && site.away([&folder]).is_empty() {}
    });
  }

  #[expect(clippy::too_many_lines, reason = "each act is one arm")]
  fn does(&mut self, act: Act) -> Result<()> {
    let (site, says) = (Arc::clone(&self.site), self.says.clone());
    // With no loop left nobody hears it, and the next daemon asks the log.
    let say = move |happened| drop(says.send(happened));
    match act {
      act @ (Act::Look { .. } | Act::Recall { .. } | Act::Open { .. } | Act::Watch { .. } | Act::Settings(_) | Act::Offers(_)) => {
        let (pool, info, first) = match &act {
          Act::Look { of, line: Line { what: What::Set { .. } | What::Settings, .. }, .. } => (&self.sets, of.info.clone(), of.first),
          Act::Look { of, line: Line { what: What::Models | What::Look { .. } | What::Commit, .. }, .. } => (&self.asks, of.info.clone(), of.first),
          Act::Look { of, .. } => (&self.reads, of.info.clone(), of.first),
          Act::Offers(_) => (&self.asks, Info::default(), false),
          // By the one thread, or what was read before a change can be told behind what was read after it, and stays.
          Act::Settings(_) => (&self.sets, Info::default(), false),
          _ => (&self.reads, Info::default(), false),
        };
        let recalls = if let Act::Recall { info, .. } = &act { Some(self.recalls.entry(info.id.clone()).or_insert_with(mpsc::channel).0.clone()) } else { None };
        self.there(pool, info, first, move || drop((looks(&site, act, &say), recalls)));
      }
      Act::Git(info) => self.there(&self.reads, info.clone(), false, move || {
        let begun = Instant::now();
        let git = site.git(&info);
        say(Happened::Git { folder: info.folder, git, took: begun.elapsed().as_secs_f64() });
      }),
      Act::First(id) => {
        self.steps.hurries(&id);
        self.asks.hurries(&id);
      }
      Act::Step { info, stand, body, came, first } => {
        self.there(&self.steps, info.clone(), first, move || {
          let again = |part| say(Happened::Opens { id: info.id.clone(), part });
          let (body, stepped) = work::step(work::On { site: &site, info: &info, now: now(), again: &again }, body.map(|body| *body), stand, came);
          say(Happened::Stepped { id: info.id, body: body.map(Box::new), stepped: Box::new(stepped) });
        });
      }
      Act::Rest { info, stand, body } => {
        self.there(&self.steps, info.clone(), false, move || {
          if let Err(why) = caught(|| work::rest(&site, &info, *body, &stand)) {
            note(&format!("{} could not be laid to rest: {why}", info.id));
          }
          say(Happened::Rested { id: info.id });
        });
      }
      Act::Start { info, name, model, his } => {
        let job = Arc::new(jobs::Job { site, info, name, model, his, says: self.says.clone(), left: self.left.clone() });
        self.starts.does("", true, move || aside("job", { let job = Arc::clone(&job); move || job.run() }, |why| job.lacks(why)));
      }
      Act::Stop { id, name, anew } => self.marks(id, name, "stopped", move |site, id, name| jobs::stop(site, id, name, anew.as_deref())),
      Act::Remove { info, top, whom, key } => {
        let recalls = self.recalls.remove(&info.id).map(|(_, reads)| reads);
        self.starts.does("", true, move || aside("remove", move || {
          if let Some(reads) = recalls {
            reads.recv_timeout(Duration::from_secs(9)).unwrap_or_default();
          }
          let told = site.remove(&info).map_or_else(|why| Told::refused(key.clone(), why.0), |()| Told::Kept { key: key.clone(), row: 0 });
          // The disk refused it. It is back before he hears so, or his next word finds nothing.
          if site.folder(&info.id).exists() {
            say(Happened::Begun { whom: Whom::Nobody, key, chosen: String::new(), row: site.row(&info.id), info, project: top, far: false });
          }
          say(Happened::Answered { whom, told });
        }, |_| ()));
      }
      Act::Hold { id, name, on } => {
        let steps = self.steps.clone();
        self.marks(id, name, "paused or resumed", move |site, id, name| {
          let folder = jobs::place(site, id, name);
          job::hold(&folder, on).map(|()| steps.does(id, true, move || job::settle(&folder)))
        });
      }
      Act::Sends { at, key, line, info, to } => self.there(&self.asks, info.clone(), true, move || {
        let asks = matches!(line.what, What::Ask { .. });
        say(match caught(|| site.sends(&at, &info, to.as_deref(), line)) {
          Err(Fault(why)) if asks && trees::unreached(&at, &why) => Happened::Dropped { at, key, why },
          told => Happened::Sent { at, key, told: told.map_err(|why| why.0) },
        });
      }),
      Act::Fetches { at, key, info, name, value } => self.there(&self.asks, info.clone(), true, move || {
        say(match caught(|| site.fetches(&at, &info, &name, &value)) {
          Err(Fault(why)) if trees::unreached(&at, &why) => Happened::Dropped { at, key, why },
          told => Happened::Fetched { at, key, told: told.map_err(|why| format!("What {name} changed there did not come back: {why}. It stands in its folder there")) },
        });
      }),
      Act::Begin { whom, key, mut info, copy, origin, tree } => {
        // To bring or lay out all files can take minutes.
        self.there(if origin.is_some() || tree { &self.asks } else { &self.steps }, info.clone(), true, move || {
          let far = origin.is_some();
          let (own, made) = (!info.model.is_empty() || copy.is_some(), caught(|| site.begin(&mut info, copy, origin.as_ref(), tree)));
          say(match made {
            Ok(project) => Happened::Begun { whom, key, chosen: if own { String::new() } else { info.model.clone() }, row: site.row(&info.id), info, project, far },
            Err(why) => {
              // One line can come twice, and the first one made it whole then. A rest that stays costs its room alone.
              if !site.folder(&info.id).join("log").exists() { drop(fs::remove_dir_all(site.folder(&info.id))) }
              Happened::Answered { whom, told: Told::refused(key, if site.room() > 1 { FULL.to_owned() } else { why.0 }) }
            }
          });
        });
      }
      Act::Login { face, key, service, name } => {
        let (logins, of) = (Arc::clone(&self.logins), (face, key));
        let takes = logins.begins(&of);
        self.starts.does("", true, move || aside("login", move || logins.runs(&site, &of, (&service, &name), takes, &say), |_| ()));
      }
      Act::Program { face, key, info, kit, file, words } => {
        let (logins, of) = (Arc::clone(&self.logins), (face, key));
        let takes = logins.begins(&of);
        self.starts.does("", true, move || aside("program", move || logins.plays(&site, &of, &info, (&kit, &file, &words), takes, &say), |_| ()));
      }
      Act::Types { face, key, of, text } => say(self.logins.types((face, key), &of, &text)),
      Act::Spare(id) => {
        self.spares.does(&id.clone(), false, move || {
          let name = format!("spare {id}");
          match site.spares(&id) {
            // One that has no log says so itself as it opens.
            Err(why) if site.folder(&id).join("log").exists() => site.tells(&name, false, format!("{id} has no new second copy"), why.0),
            _ => site.mended(&name),
          }
        });
      }
      Act::Tidy { info, stand, away } => {
        // To weigh what an agent keeps can take minutes: no second copy waits for it, nor a session that is away and opens again after this.
        let pool = if away.is_some() { &self.spares } else { &self.packs };
        pool.does(&info.id.clone(), false, move || {
          match tidy::session(&site, &info, &stand, away) {
            Ok(new) if new.is_empty() => {}
            Ok(new) => {
              let text = format!("These in your $TMPDIR are large, or nobody used them for 7 days: {}. Delete what you need no more. What nobody changes goes by itself, so `touch` what you only read", new.join(", "));
              say(Happened::Came { id: info.id.clone(), came: work::Came::tells(&text) });
            }
            Err(why) => note(&format!("what {} left could not be taken away: {why}", info.id)),
          }
          if away.is_some() {
            say(Happened::Rested { id: info.id });
          }
        });
      }
      Act::Pack(all) => self.packs.does("", false, move || {
        site.packs(all);
        site.clears();
      }),
      Act::Put(info, born) => site.index().put(&info, born.as_deref())?,
      Act::Note { who, name, value } => site.index().note(&who, &name, &value)?,
      Act::Allow { who, project, may } => site.index().allow(&who, &project, may)?,
      Act::Tell { .. } | Act::Notes { .. } | Act::End { .. } | Act::Link { .. } | Act::Unlink(_) | Act::Pass { .. } => {}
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
      say(Happened::Opened { face, id: info.id, again: after.is_some(), page, commands, wrote });
    }
    Act::Recall { whom, key, info, row } => {
      if let Some(told) = looks::recall(site, &info, &key, row).unwrap_or_else(|why| Some(Told::refused(key, why.0))) {
        say(Happened::Answered { whom, told });
      }
    }
    Act::Look { whom, line, of } => {
      let models = matches!((&whom, &line.what), (Whom::Face(_), What::Models));
      say(Happened::Answered { whom, told: caught(|| Ok(looks::look(site, &line, &of))).unwrap_or_else(|why| Told::refused(line.key.clone(), why.0)) });
      if models {
        // A view of them that stays open asks again and again.
        say(Happened::Offers(site.renewed(9.0)));
      }
      if matches!(line.what, What::Set { .. }) {
        say(Happened::Due);
      }
    }
    Act::Watch { all, projects } => say(Happened::Watched(site.watch(&all, &projects).map(Box::new))),
    Act::Settings(info) => say(Happened::Follows { id: info.id.clone(), told: Told::Settings(Box::new(looks::settings(site, &info))) }),
    Act::Offers(within) => say(Happened::Offers(site.renewed(within))),
    _ => {}
  }
}

/// Tells who looks what went wrong once, and the file of faults whoever comes later.
fn once(says: &Sender<Happened>, text: String) {
  note(&text);
  drop(says.send(Happened::Notice(text)));
}

#[expect(clippy::let_underscore_must_use, let_underscore_drop, reason = "on a full disk `eprintln!` would end the work that says this")]
fn note(text: &str) { let _ = io::stderr().write_all(format!("{:.0} {text}\n", now()).as_bytes()); }
