//! The opening of a life, which every host shares: the directory it stands on, the record it opens
//! on and keeps, the ears of the World that the crate writes, the provider of its models among
//! them, and the kits it runs. A host adds its own ears, such as the console of its operator, which
//! come first in the order of boot, so each takes a question in the place of an ear of the crate,
//! or wraps it.
//!
//! Every life hears the ear of the kits and the ear of each official kit, whatever it enables,
//! since a record is made again by running its words: a life whose host turns the kits off enables
//! nothing new, and runs what its record enables all the same. The ears are named as every host
//! names them, so the record of one host opens in another.

use std::{
  fs,
  ops::Range,
  panic,
  path::{Path, PathBuf},
  slice,
  sync::Arc,
  task::Waker,
  time::Duration,
};

use tokio::task;

pub use furb_wire::Stage;

use crate::world::secrets::Secrets;
use crate::{
  Ear, Engine, Fault, Object, ObjectRef, checkpoint,
  ear::{hear, lasting, observing},
  engine::{OPERATOR, ROOT},
  image::{self, Image},
  minify,
  skill::{self, Places},
  value::{entry, items},
  world::{self, Catalog, Mode, Retries, Scratch, Writes, skills::skills},
};

/// The ears of a life, each under the name the engine hears it by, in the order of boot.
pub type Ears = Vec<(String, Box<dyn Ear>)>;

/// The names of the ears that a host drives in each life before those of the crate, in their order:
/// the console of the operator, the events, the upgrade and the journal of the changes of files.
pub const HOSTED: [&str; 4] = [world::CONSOLE, "events", "upgrade", "changes"];

/// The tip of a record as [`Opening::tip`] finds it: the image that agrees with it, the entries of
/// the record when the life opens by them, and the carry across its last crossing.
type Tip = (Option<Image>, Option<world::Last>, Option<Object>);

/// What a life waits for before it boots, as [`Opening::prepared`] gives it.
struct Prepared {
  waited: Waited,
  /// The entries of the record, which the boot takes, so an open reads them one time.
  last: Option<world::Last>,
  /// The carry that the last engine of the record boots on, when the record crossed, as
  /// [`Opening::carried`] makes it.
  carry: Option<Object>,
  /// The image of the record, when one agrees with it: the life then opens from it, and reads no
  /// entry.
  image: Option<Image>,
  /// The lease of the record that the life keeps, which it holds before it reads the record.
  lease: Option<world::Lease>,
}

/// The kits that the configs turn on and the provider of the models, which a life waits for
/// before it boots and builds its ears of.
#[derive(Clone)]
struct Waited {
  places: Places,
  played: Vec<skill::Skill>,
  /// The line that tells why each kit that the configs turn on does not play.
  refused: Vec<String>,
  provider: world::Provider,
  /// The secrets of the configs, which each ear masks in what it says and which the provider
  /// renews.
  secrets: Secrets,
}

/// How a host takes a life, which says whether it opens by its image and whether it first moves to
/// this build, as [`Opening::tip`] says.
enum Taken {
  /// Its parts, which the host boots by its record alone, on this build.
  Parts,
  /// Booted, by its image or its record, on this build.
  Boot,
  /// Opened, by its image or its record, on the texts that they hold, which its host moves to this
  /// build after.
  Open,
  /// Opened again by its record after its crossing, on this build and on the carry that the
  /// crossing gathered, as [`checkpoint::Crossed::open`] says.
  After(Object),
  /// By its record, for an audit that renders again each request that the record holds a digest of.
  Audit(world::Requests),
}

/// What the open of a life from its image comes to.
#[expect(
  clippy::large_enum_variant,
  reason = "an open makes one, which its caller takes apart at once, and no collection holds it"
)]
enum Imaged {
  /// The life at the tip of the image.
  Life(Engine),
  /// No image agrees with the record: the ears of the host, and what the life waited for, on which
  /// it opens by its record.
  Back(Ears, Prepared),
  /// The image does not load: the ears of the host, and what the life waited for, which holds no
  /// record yet. The caller reads the record and its carry off the runtime of the ears, as
  /// [`Opening::reread`] does, since a carry boots engines on the catalog, and the life then opens
  /// by its record.
  Unloaded(Ears, Prepared),
}

/// What `work` gives, from a blocking thread of the runtime of the ears, which may wait on the
/// catalog. A panic of the work goes on in the task that awaits.
async fn blocking<T: Send + 'static>(
  work: impl FnOnce() -> T + Send + 'static,
) -> Result<T, Fault> {
  match task::spawn_blocking(work).await {
    Ok(done) => Ok(done),
    Err(no) => match no.try_into_panic() {
      Ok(panic) => panic::resume_unwind(panic),
      Err(no) => Err(Fault::refused(format!("the life did not open: {no}"))),
    },
  }
}

/// A function of the host that answers each request in place of the models: it is given the
/// request, a function that tells what it writes as it writes it and one that tells the bill of the
/// request, and it gives the turn.
#[derive(Clone)]
pub struct Answer(pub world::Hosted);

/// A function of the host that is told what a model writes, as it writes it: the rung it writes for, the chain of
/// that rung, and what it added to its text and to its thought.
#[derive(Clone)]
pub struct Stream(pub Writes);

/// A function of the host that is told each retry of a call of a model, before its wait: the rung the reply is for,
/// the chain of that rung, the attempt that comes next, the most attempts, the seconds of the wait, and why the
/// attempt before it failed. What the model wrote for that rung before the retry is void.
#[derive(Clone)]
pub struct Retrying(pub Retries);

/// A function of the host that is told each report of the life that no model reads, one line each, such as a file
/// of the record that the scratch directory leaves out. The host shows it in its log.
#[derive(Clone)]
pub struct Log(pub Arc<dyn Fn(&str) + Send + Sync>);

/// A function of the host that is told how far the open of a life stands, as [`Opening::open`]
/// passes each [`Stage`]: the stage, the work done and the work known. It is told at the start of
/// each stage and then once for each line of the record or each entry, from the thread that does
/// the work, so it must be cheap.
#[derive(Clone)]
pub struct Progress(pub Arc<dyn Fn(Stage, u64, u64) + Send + Sync>);

impl Default for Progress {
  /// A function that tells no one.
  fn default() -> Self {
    Self(Arc::new(|_, _, _| {}))
  }
}

/// What a life is opened on, which every host gives the same: the directory it stands on, the
/// record it opens on and whether it keeps what it says there, whether it does work or only
/// inspects its record, whether it enables the kits that the configs turn on, the config directory
/// of the user, and what its provider offers. Each part that is unsaid takes the default it names.
#[derive(Default, Clone)]
#[cfg_attr(feature = "typescript", napi_derive::napi(object, object_to_js = false))]
#[cfg_attr(feature = "python", derive(pyo3::FromPyObject), pyo3(from_item_all))]
pub struct Opening {
  /// The directory the life stands on, which each chain stands in until it goes elsewhere, and whose config turns
  /// kits on.
  pub directory: String,
  /// The record the life opens on; none when unsaid.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub record: Option<String>,
  /// Whether the life keeps what it says to its record, under the lease of the store; true when unsaid. A life that
  /// keeps nothing reads its record with no lease, and has a scratch directory of its own in place of the one of its
  /// record.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub keeps: Option<bool>,
  /// Whether the open gives its host the entries that the life booted on; true when unsaid. The
  /// boot then holds each entry a second time until it ends, so a host that reads none of them
  /// says false and is given an empty list.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub entries: Option<bool>,
  /// Whether the life only inspects its record; false when unsaid. Such a life keeps nothing,
  /// enables no new kit, asks no model and says no new stand, so its standing is the one its
  /// record holds, and the ears that do work, the files, the commands and time, are silent under
  /// their names, so it runs no command and touches no file.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub inspecting: Option<bool>,
  /// Whether the life enables at its tip the kits that the configs turn on; true when unsaid. A
  /// life runs what its record enables either way.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub skills: Option<bool>,
  /// The config directory of the user, which the configs and the official kits read; the one of
  /// this process when unsaid.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub config: Option<String>,
  /// The home folder of the user, against which the World resolves each path that starts with `~`,
  /// and from which it tells each path; the one of this process when unsaid.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub home: Option<String>,
  /// The home of the members who answer as the operator, each by his login, as the access list of a
  /// host and its local user give them, each of which a prompt can ask with
  /// `to="operator/<login>"`; none when unsaid. A host that changes it changes the roster at the
  /// next stand.
  #[cfg_attr(feature = "typescript", napi(ts_type = "Array<string>"))]
  #[cfg_attr(feature = "python", pyo3(default))]
  pub members: Option<world::Members>,
  /// The actor a prompt goes to when it names none, as the catalog names a model, and an effort after a slash, at its
  /// level as [`world::Model::at`] moves it. When unsaid, the default actor of the last stand
  /// that the record answered, so a life opened again goes on with the actor it had, and on a
  /// record with no stand, the first model of the roster; the first when the catalog lacks the
  /// model of the actor.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub actor: Option<String>,
  /// The home of the models the provider offers beside the model of the actor, as the catalog
  /// names them; a name that the catalog lacks is dropped, and each chain is told so once.
  /// When it is unsaid or holds none, the
  /// roster of the last stand that the record answered, less the operator, so a life opened
  /// again goes on with the roster it had, and on a record with no stand, the
  /// provider offers every model that the catalog offers, after the model of the actor; a roster that names none
  /// offers the model of the actor alone, and, with no actor, the operator alone. A host that
  /// puts other names in the home changes the roster at the next stand that reads the catalog
  /// again, with no new life, and the record keeps the answer of that stand.
  #[cfg_attr(feature = "typescript", napi(ts_type = "Array<string>"))]
  #[cfg_attr(feature = "python", pyo3(default))]
  pub roster: Option<world::Roster>,
  /// The claude command line to run, in place of the one that `FURB_CLAUDE_BIN` names or this machine holds.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub claude: Option<String>,
  /// How many seconds a turn of the claude command line may go with no progress.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub stall: Option<f64>,
  /// The directory of the images that a turn names, where a read of an image keeps it; when unsaid, the folder
  /// `<record>.images` beside the record that the life keeps, and none for a life that keeps no record.
  #[cfg_attr(feature = "python", pyo3(default))]
  pub images: Option<String>,
  /// A function of the host that answers each request in place of the models.
  #[cfg_attr(
    feature = "typescript",
    napi(
      ts_type = "(request: { actor: string; chain: string; system: string; messages: unknown[]; settings: Record<string, unknown> }, write: (delta: { text?: string; thinking?: string }) => void) => Promise<unknown>"
    )
  )]
  #[cfg_attr(feature = "python", pyo3(default))]
  pub answer: Option<Answer>,
  /// A function of the host that is told what a model writes, as it writes it.
  #[cfg_attr(
    feature = "typescript",
    napi(ts_type = "(rung: string, chain: string, text: string, thinking: string) => void")
  )]
  #[cfg_attr(feature = "python", pyo3(default))]
  pub stream: Option<Stream>,
  /// A function of the host that is told each retry of a call of a model, before its wait.
  #[cfg_attr(
    feature = "typescript",
    napi(
      ts_type = "(rung: string, chain: string, attempt: number, most: number, seconds: number, why: string) => void"
    )
  )]
  #[cfg_attr(feature = "python", pyo3(default))]
  pub retrying: Option<Retrying>,
  /// A function of the host that is told each report of the life that no model reads, one line each; the stderr of
  /// this process when unsaid.
  #[cfg_attr(feature = "typescript", napi(ts_type = "(line: string) => void"))]
  #[cfg_attr(feature = "python", pyo3(default))]
  pub log: Option<Log>,
}

impl Opening {
  /// Whether the life does work, which a life that inspects does not.
  fn works(&self) -> bool {
    self.inspecting != Some(true)
  }

  /// The record the life opens on, and the ears of the crate, in the order of boot: the provider,
  /// the kits, each official kit, the files, the commands and time, and the store and
  /// the log of the life when the life keeps. The ear of the kits does work, so a life that
  /// inspects hears it silent.
  ///
  /// The files and the commands share the scratch directory of the life: the one of its record when it keeps the
  /// record, and else one of its own, which goes with the life. A new record starts with an empty scratch directory,
  /// and the files of the record are made again in one that is missing.
  pub fn parts(self) -> Result<(Vec<Object>, Ears), Fault> {
    let untold = Progress::default();
    let prepared = self.prepared(&untold, Taken::Parts, None)?;
    self.parted(prepared, &untold)
  }

  /// Whether the life keeps what it says to its record, under the lease of the store.
  pub fn keeps(&self) -> bool {
    self.keeps != Some(false) && self.works() && self.record.is_some()
  }

  /// The directory of the images: the one that the host names, or else the one beside the record that the life keeps.
  pub fn gallery(&self) -> Option<PathBuf> {
    match (&self.images, &self.record) {
      (Some(images), _) => Some(PathBuf::from(images)),
      (None, Some(record)) if self.keeps() => Some(PathBuf::from(format!("{record}.images"))),
      _ => None,
    }
  }

  /// The record and the ears of the crate, as [`Opening::parts`] gives them, on what the life
  /// waited for.
  fn parted(self, mut prepared: Prepared, told: &Progress) -> Result<(Vec<Object>, Ears), Fault> {
    let keeps = self.keeps != Some(false) && self.works();
    // A life that keeps its record holds its lease, which its store takes.
    let (mut last, store) = match (&self.record, prepared.last.take(), prepared.lease.take()) {
      (Some(path), read, Some(lease)) => {
        let (path, bytes) = (Path::new(path), size(path));
        let mut reads = |at| (told.0)(Stage::Read, at, bytes);
        let (last, store) = world::stored(path, lease, read, &mut reads)?;
        (last, Some(store))
      }
      (Some(_), Some(read), None) => (read, None),
      (Some(path), None, None) => (world::last(Path::new(path), &mut |_| {})?, None),
      (None, ..) => (world::Last::default(), None),
    };
    // The log takes the place where the last segment starts, so a life after a crossing writes on
    // after the log of the lives before it.
    let logs = self.record.as_ref().filter(|_| keeps);
    let logs = logs.map(|path| world::logging(path, &mut last));
    let record: Vec<Object> = prepared.carry.into_iter().chain(last.entries).collect();
    let mut ears = self.eared(prepared.waited, Some(&record), checkpoint::stood(&record))?;
    // A word that names what listens says the store and the log too, so a life that inspects holds
    // them silent.
    if !self.works() {
      ears.extend(mute([world::STORE, "log"]));
    }
    ears.extend(store.map(|store| (world::STORE.to_owned(), store)));
    ears.extend(logs.map(|log| ("log".to_owned(), log)));
    Ok((record, ears))
  }

  /// The ears of the crate but the store and the log, as [`Opening::parts`] gives them, for a life
  /// that boots on a record, which holds the standing of its root or not, or for a life that opens
  /// from its image and reads no record: its scratch directory then stands as the life before left
  /// it, which the key of the image holds.
  fn eared(&self, waited: Waited, record: Option<&[Object]>, stood: bool) -> Result<Ears, Fault> {
    let works = self.works();
    let keeps = self.keeps != Some(false) && works;
    let Waited { places, played, refused, provider, secrets } = waited;
    let told = |line: &str| self.logged(line);
    let scratch = works
      .then(|| -> Result<Scratch, Fault> {
        let kept = self
          .record
          .as_ref()
          .filter(|_| keeps)
          .map(|path| Scratch::of(Path::new(path)))
          .transpose()?
          .flatten();
        let scratch = kept.unwrap_or_else(Scratch::own);
        record.map_or_else(|| scratch.hold(), |record| scratch.remade(record, &told));
        scratch.reap(&places.config, Path::new(&self.directory));
        Ok(scratch)
      })
      .transpose()?;
    let gallery = self.gallery();
    let project = PathBuf::from(&self.directory);
    let life = self.record.clone().unwrap_or_default();
    // The ear of the kits gives the process of a kit each request of a model of that kit, which the
    // provider sends it.
    let (kits, asks) = world::kits::kits(life, project, gallery.clone(), places.clone());
    let provider = provider.mode(Mode::of(works, stood)).kits(asks).ear();
    let working = |made: Option<Box<dyn Ear>>| made.unwrap_or_else(|| silent(&[]));
    // An ear that holds nothing that a fresh one lacks starts again after it raises.
    let (user, filing, home) = (places.clone(), places.clone(), places.home.clone());
    let ears = vec![
      ("provider", provider),
      (skill::EAR, skill::telling(played, refused, places, record)),
      ("skills", lasting(skills(user.clone()), move || skills(user.clone()))),
      ("kits", working(works.then_some(kits))),
      (
        "files",
        working(scratch.clone().map(|one| {
          let again = gallery.clone();
          lasting(world::files(one.clone(), filing.clone(), gallery.clone()), move || {
            world::files(one.clone(), filing.clone(), again.clone())
          })
        })),
      ),
      (
        "bash",
        scratch.map_or_else(
          || silent(world::bash::KINDS),
          |one| {
            lasting(world::bash(one.clone(), home.clone()), move || {
              world::bash(one.clone(), home.clone())
            })
          },
        ),
      ),
      ("time", working(works.then(|| lasting(world::time(), world::time)))),
    ];
    // Each ear says through the mask, so no secret of the configs enters the life.
    let masked =
      ears.into_iter().map(|(name, ear)| (name.to_owned(), world::secrets::masking(ear, &secrets)));
    Ok(masked.collect())
  }

  /// What the life waits for before it boots: the kits that the configs turn on, and the
  /// provider of the models, whose catalog asks the servers and the command lines of the models. A
  /// host with a runtime waits for it on a blocking thread.
  fn prepared(
    &self,
    told: &Progress,
    taken: Taken,
    lease: Option<world::Lease>,
  ) -> Result<Prepared, Fault> {
    let works = self.works();
    // A life holds the record that it keeps before it reads it, so no other process takes the
    // record between the read and the store of the life.
    let lease = match lease {
      Some(lease) => Some(lease),
      None => self.record.as_deref().filter(|_| self.keeps()).map(world::Lease::of).transpose()?,
    };
    let requests = match &taken {
      Taken::Audit(requests) => Some(requests.clone()),
      _ => None,
    };
    let (image, last, carry) = self.tip(told, taken, lease.as_ref())?;
    // The models of a life read the engine that the life runs: the one that its image holds, or
    // the one that the last segment of its record holds; and each chain that read another engine
    // first reads that one, as the image or the carry says.
    let source = (image.is_some() || last.is_some())
      .then(|| Self::texts(image.as_ref(), last.as_ref()).map(|texts| texts.0))
      .transpose()?;
    let systems = match &image {
      Some(image) => image.half.systems.clone(),
      None => checkpoint::systems(carry.as_slice()),
    };
    let here = Places::here();
    let places = Places {
      config: self.config.clone().map_or(here.config, PathBuf::from),
      home: self.home.clone().map(PathBuf::from).or(here.home),
    };
    let (played, refused) = if self.skills != Some(false) && works {
      skill::configured(&places, self.directory.as_ref())?
    } else {
      (Vec::new(), Vec::new())
    };
    // The standing gives each kit whose word or life word plays, with the file of a word that is
    // not blank, and the path that shows it.
    let mut shown = world::skills::shown(Path::new(&*self.directory), &places);
    let advertised = played
      .iter()
      .filter(|one| !(one.word.trim().is_empty() && one.life.is_empty()))
      .map(|one| {
        let file = if one.word.trim().is_empty() { String::new() } else { one.file.clone() };
        let shown = shown.remove(&one.name).unwrap_or_else(|| file.clone());
        (one.name.clone(), file, one.life.clone(), one.root, shown)
      })
      .collect();
    // A life that names no actor or no roster goes on with the ones that its record stood on last.
    let stood = match &last {
      Some(last) => last.stood.clone(),
      None => image.as_ref().map(|image| image.half.stood.clone()),
    };
    let (actor, roster) = stood.as_ref().map_or((None, None), |one| offered(one.as_ref()));
    let actor = self.actor.clone().or(actor);
    let (provider, secrets) = self.provider(advertised, actor, roster)?;
    let source = source.as_deref().unwrap_or(crate::ENGINE);
    let provider = provider.places(places.clone()).requests(requests);
    let provider = reading(provider, source, systems)?;
    let waited = Waited { places, played, refused, provider, secrets };
    Ok(Prepared { waited, last, carry, image, lease })
  }

  /// The entries of the record, with each byte that the read passes told to `passed`, and none
  /// for a record that is not there yet. A record of another major of its schema is refused before
  /// any build writes on it.
  fn last(&self, passed: &mut dyn FnMut(u64)) -> Result<Option<world::Last>, Fault> {
    let Some(path) = self.record.as_deref().map(Path::new).filter(|one| one.exists()) else {
      return Ok(None);
    };
    Ok(Some(world::last(path, passed)?))
  }

  /// The carry that the last engine of a record boots on, and nothing when the record never
  /// crossed. Each segment but the last replays in a life that inspects it, on the texts of its own
  /// fact made, after the carry of the segment before it, and gives the carry to the texts that the
  /// next fact made names, as [`checkpoint::carried`] says. So each engine replays only what it
  /// made, and the record stays the one truth of the life. A life that keeps its record starts
  /// from the carry that it kept beside it, as [`checkpoint::kept`] says, and keeps the carry of
  /// the last crossing there, so each segment replays on its engine once. A read holds the last
  /// segment alone, so each segment before it is read again, one at a time. A fact made `next`
  /// after the entries is one more crossing, across which the last segment replays too. The carry
  /// that a crossing of this life gathered, [`Taken::After`], stands at the crossing that ends the
  /// record, so the life boots on it, reads no kept carry and keeps it.
  fn carried(
    &self,
    record: &world::Last,
    next: Option<&Object>,
    taken: Taken,
  ) -> Result<Option<Object>, Fault> {
    let (crossed, requests) = match taken {
      Taken::After(carry) => (Some(carry), None),
      Taken::Audit(requests) => (None, Some(requests)),
      _ => (None, None),
    };
    let mut crossings: Vec<usize> = record.crossings.iter().map(|one| one.0).collect();
    crossings.extend(next.map(|_| record.count()));
    if crossings.is_empty() {
      return Ok(None);
    }
    let path = self.record.as_deref().map(Path::new).filter(|_| self.keeps());
    let tip = crossings.last().copied().filter(|at| at + 1 == record.count());
    let (mut carry, mut from, mut new) = match crossed.zip(tip) {
      Some((carry, at)) => (Some(carry), at, true),
      None => path
        .and_then(|one| checkpoint::kept(one, record))
        .map_or((None, 0, false), |(at, one)| (Some(one), at, false)),
    };
    let left: Vec<usize> = crossings.into_iter().filter(|at| *at > from).collect();
    new |= !left.is_empty();
    if !left.is_empty() {
      let (inspects, mut waited) = self.inspecting()?;
      for at in left {
        let (mut entries, made) = self.segment(record, from..at, next)?;
        // An audit renders each request of the segment on the engine that its model read.
        if let Some(requests) = &requests {
          let provider = waited.provider.clone().requests(Some(requests.clone()));
          let source = world::texts(&entries)?.0;
          waited.provider = reading(provider, &source, checkpoint::systems(carry.as_slice()))?;
        }
        entries.splice(0..0, carry);
        let mut engine = inspects.inspected(&waited, entries)?;
        carry = Some(checkpoint::carried(&mut engine, &made)?);
        from = at;
      }
    }
    // The carry across a fact made that the record does not hold yet waits for that fact, as
    // [`Opening::crossed`] keeps it.
    let keeps =
      path.filter(|_| new && next.is_none()).zip(carry.as_ref()).zip(record.digest(from, next));
    if let Some(((path, carry), entries)) = keeps {
      checkpoint::keep(path, from, entries, carry);
    }
    Ok(carry)
  }

  /// The entries of the record in a span, which ends at a crossing, with the fact made of that
  /// crossing: from the entries that a read holds, or else read again from the record, or `next`
  /// past its last entry.
  fn segment(
    &self,
    record: &world::Last,
    Range { start: from, end: at }: Range<usize>,
    next: Option<&Object>,
  ) -> Result<(Vec<Object>, Object), Fault> {
    let missing = || Fault::refused(format!("the record holds no crossing at {at}"));
    let held =
      |place: usize| place.checked_sub(record.from).and_then(|one| record.entries.get(one));
    if from >= record.from {
      let segment = (from..at).map(held).collect::<Option<Vec<_>>>().ok_or_else(missing)?;
      let made = held(at).or(next.filter(|_| at == record.count())).ok_or_else(missing)?;
      return Ok((segment.into_iter().cloned().collect(), made.clone()));
    }
    let path = self.record.as_deref().map(Path::new).ok_or_else(missing)?;
    let mut entries = Vec::new();
    world::each_before(path, at + 1, &mut |place, one| {
      if place >= from {
        entries.push(one);
      }
    })?;
    let made = entries.pop().filter(|_| entries.len() == at - from).ok_or_else(missing)?;
    Ok((entries, made))
  }

  /// A report of the life that no model reads, to the log of the host, or else to stderr.
  fn logged(&self, line: &str) {
    match &self.log {
      Some(log) => (log.0)(line),
      None => eprintln!("furb: {line}"),
    }
  }

  /// The image of the record when one agrees with it, else the entries of the record, which the
  /// open reads in the stage find, with the carry that its last engine boots on. A life that keeps
  /// its record and runs another engine, Kernel or checkpointer than this build crosses first,
  /// under the lease that it holds, as [`Opening::crossed`] says, and then opens by its record, but
  /// for a life that is [`Taken::Open`]: it opens on those texts, by its image or by its record,
  /// and its host moves it to this build after, by [`Engine::cross`]; and for a life that is
  /// [`Taken::After`], which runs this build and boots by its record on the carry of its crossing,
  /// since an image that agrees with the record was made before the crossing. A record of a
  /// schema that this build does not open, as one from before the stable cut, is refused, by its
  /// image too.
  fn tip(&self, told: &Progress, taken: Taken, lease: Option<&world::Lease>) -> Result<Tip, Fault> {
    // The first stage is told at once, also for a record that is not there yet, so a host never
    // waits for the first one behind the catalog.
    let bytes = self.record.as_deref().map_or(0, size);
    (told.0)(Stage::Find, 0, bytes);
    let image = self
      .image(matches!(taken, Taken::Boot | Taken::Open))
      .inspect(|_| (told.0)(Stage::Find, bytes, bytes));
    let last = match image {
      Some(_) => None,
      None => self.last(&mut |at| (told.0)(Stage::Find, at, bytes))?,
    };
    if let Some(image) = &image {
      world::readable(slice::from_ref(&image.half.made))?;
    }
    let texts = Self::texts(image.as_ref(), last.as_ref())?;
    // Only a life that keeps its record holds its lease, so only such a life crosses.
    let crossing = lease.filter(|_| matches!(taken, Taken::Parts | Taken::Boot));
    let build = Self::texts(None, None)?;
    let Some(lease) = crossing.filter(|_| texts != build) else {
      let carry = last.as_ref().map(|last| self.carried(last, None, taken)).transpose()?.flatten();
      return Ok((image, last, carry));
    };
    (told.0)(Stage::Cross, 0, 0);
    // The record crosses only when it carries to this build and this build boots on that carry, so
    // a record that does not replay, or whose carry this build cannot boot, stays as it was with
    // its image, and the life goes on with the texts that it runs.
    let read = match last {
      Some(last) => last,
      None => self.last(&mut |_| {})?.unwrap_or_default(),
    };
    let made = world::running(&[]);
    let proof = self.carried(&read, Some(&made), Taken::Parts).and_then(|carry| {
      let carry = carry.ok_or_else(|| Fault::refused("the crossing gathered no carry"))?;
      self.proved(&carry, &made).map(|()| carry)
    });
    match proof {
      Ok(carry) => {
        self.crossed(lease, &read, &carry)?;
        Ok((None, self.last(&mut |_| {})?, Some(carry)))
      }
      Err(no) => {
        self.logged(&format!("the life stays on the texts of its record, since {no}"));
        let last = image.is_none().then_some(read);
        let carry =
          last.as_ref().map(|last| self.carried(last, None, Taken::Parts)).transpose()?.flatten();
        Ok((image, last, carry))
      }
    }
  }

  /// The texts of the engine, of the Kernel and of the checkpointer that a life runs: those that
  /// its image holds, or those that the last segment of its record holds, or this build's own.
  fn texts(
    image: Option<&Image>,
    last: Option<&world::Last>,
  ) -> Result<(String, String, String), Fault> {
    match (image, last) {
      (Some(image), _) => world::texts(slice::from_ref(&image.half.made)),
      (None, Some(last)) => world::texts(&last.entries),
      (None, None) => world::texts(&[]),
    }
  }

  /// Moves a life that ran another engine, Kernel or checkpointer of the major across to this
  /// build, so a life never dies on a fault that this build fixed: the record takes after the last
  /// entry that a read of it gave the fact made of this build, as [`checkpoint::crossed`] says,
  /// and each later open carries the life across it, which tells each chain the change. The
  /// carry of the crossing stays beside the record, as [`checkpoint::keep`] keeps it, so the next
  /// open boots on it. The image goes, since no life goes on from it.
  fn crossed(&self, lease: &world::Lease, read: &world::Last, carry: &Object) -> Result<(), Fault> {
    let Some(path) = self.record.as_deref().map(Path::new) else { return Ok(()) };
    checkpoint::crossed(path, lease.clone(), read)?;
    let at = read.count();
    if let Some(entries) = read.digest(at, Some(&world::running(&[]))) {
      checkpoint::keep(path, at, entries, carry);
    }
    image::drop_of(path);
    Ok(())
  }

  /// A life that inspects, as each replay of a segment and the proof of a crossing boot, with what
  /// it waited for: it asks no model and writes nothing.
  fn inspecting(&self) -> Result<(Self, Waited), Fault> {
    let inspects =
      Self { inspecting: Some(true), keeps: Some(false), record: None, ..self.clone() };
    let waited = inspects.prepared(&Progress::default(), Taken::Parts, None)?.waited;
    Ok((inspects, waited))
  }

  /// The life that inspects booted on `entries`, refused with the fault of its boot.
  fn inspected(&self, waited: &Waited, entries: Vec<Object>) -> Result<Engine, Fault> {
    // An older engine names the ears of its host in listening, so a word that printed them replays
    // only in a life that holds each of them, in the order of a host.
    let mut ears = hosted(Vec::new());
    ears.extend(self.eared(waited.clone(), Some(&entries), checkpoint::stood(&entries))?);
    ears.extend(mute([world::STORE, "log"]));
    let engine = Engine::boot(entries, ears)?;
    if let Some(no) = engine.raised() {
      return Err(no.clone());
    }
    Ok(engine)
  }

  /// Whether this build boots on the carry of a crossing to its fact made `made`, as the open after
  /// the crossing boots on them, in a life that inspects. A crossing writes its fact made only
  /// once this holds, so a carry that this build cannot boot leaves the record and its image as
  /// they were.
  fn proved(&self, carry: &Object, made: &Object) -> Result<(), Fault> {
    let (inspects, waited) = self.inspecting()?;
    inspects.inspected(&waited, vec![carry.clone(), made.clone()]).map(drop)
  }

  /// The carry, once [`Opening::proved`] holds for it, from a blocking thread of the runtime, as
  /// [`Engine::cross`] awaits it: the life that inspects waits on the catalog.
  pub(crate) async fn proving(&self, carry: Object, made: Object) -> Result<Object, Fault> {
    let opening = self.clone();
    blocking(move || opening.proved(&carry, &made).map(|()| carry)).await?
  }

  /// The image of the record, when the open reads images and one agrees with the record: it holds
  /// the life at its tip, so the open then reads no entry.
  fn image(&self, images: bool) -> Option<Image> {
    let record = self.record.as_deref().filter(|_| images)?;
    image::read(Path::new(record))
  }

  /// The catalog of the models that a life of this opening reads: the settings of its config
  /// folder and of its directory, and its claude command line. A host that holds no life yet
  /// lists the models that an open may take from it.
  pub fn catalog(&self) -> Result<Catalog, Fault> {
    let claude = self.claude.as_ref().map(PathBuf::from);
    let stall = self.stall.and_then(|seconds| Duration::try_from_secs_f64(seconds).ok());
    let (directory, config) = (Path::new(&self.directory), self.config.as_deref().map(Path::new));
    let configured = world::catalog::blocking(async {
      Catalog::loaded(claude.clone())
        .await
        .discovered(claude, stall)
        .await
        .configure(directory, config)
        .await
    });
    configured
      .map_err(|no| Fault::refused(no.to_string()))?
      .map_err(|no| Fault::refused(no.to_string()))
  }

  /// The provider: the models of the roster that the catalog makes, which the function of the host answers when it
  /// gives one, and which a life that inspects asks nothing; and the native search of the web of each of them, which
  /// the provider answers the question search with. Its roster is the one of the home of the
  /// opening at each read of the catalog, else the one that the record stood on last.
  fn provider(
    &self,
    advertised: Vec<world::Advertised>,
    actor: Option<String>,
    stood: Option<Vec<String>>,
  ) -> Result<(world::Provider, Secrets), Fault> {
    let home = self.roster.clone().unwrap_or_default();
    let roster = move || home.get().or_else(|| stood.clone());
    let works = self.works();
    let gallery = self.gallery();
    let stall = self.stall.and_then(|seconds| Duration::try_from_secs_f64(seconds).ok());
    let claude = self.claude.as_ref().map(PathBuf::from);
    let config = self.config.as_ref().map(PathBuf::from);
    let directory = self.directory.clone();
    let catalog = self.catalog()?;
    let asks: world::Hosted =
      Arc::new(|_, _, _| Box::pin(async { Err("a life that inspects asks no model".into()) }));
    let answer =
      if works { self.answer.as_ref().map(|one| Arc::clone(&one.0)) } else { Some(asks) };
    let kept = catalog
      .keep(roster().as_deref(), actor.as_deref())
      .map_err(|no| Fault::refused(no.to_string()))?;
    let mut provider = catalog
      .provider(directory.clone(), &kept, answer.clone())
      .map_err(|no| Fault::refused(no.to_string()))?
      .gone(kept.left);
    // The secrets of the configs, which the provider reads again with its catalog.
    let secrets = Secrets::of(Path::new(&directory), config.as_deref());
    let (preferred, renewed) = (actor, secrets.clone());
    provider = provider.refreshing(Arc::new(move || {
      let (claude, config, directory) = (claude.clone(), config.clone(), directory.clone());
      let (names, preferred, answer) = (roster(), preferred.clone(), answer.clone());
      let secrets = renewed.clone();
      Box::pin(async move {
        world::claude::refresh(claude.as_deref());
        let fresh = Catalog::loaded(claude.clone())
          .await
          .discovered(claude, stall)
          .await
          .configure(Path::new(&directory), config.as_deref())
          .await?;
        // The secrets follow the configs that the catalog just read.
        secrets.renew(Path::new(&directory), config.as_deref());
        let kept = fresh.keeping(names.as_deref(), preferred.as_deref()).await;
        let candidate = fresh.provided(directory, &kept, answer).await?;
        Ok(candidate.into_settings())
      })
    }));
    let members = self.members.clone().unwrap_or_default();
    provider = provider.advertises(advertised).members(members);
    if let Some(gallery) = gallery {
      provider = provider.images(gallery);
    }
    if let Some(stream) = &self.stream {
      provider = provider.writes(Arc::clone(&stream.0));
    }
    if let Some(retrying) = &self.retrying {
      provider = provider.retries(Arc::clone(&retrying.0));
    }
    Ok((provider, secrets))
  }

  /// The life, booted on the ears of the host and then on the ears of the crate, and the entries it
  /// booted on: the carry of its last engine, when the record crossed, and the entries of its last
  /// segment, as [`Opening::carried`] says. The list is empty when [`Opening::entries`] is false,
  /// and for a life that opens from its image, which boots on none. A life whose record drifted is
  /// refused, since it would keep nothing more.
  /// A life that does work then puts the work that an earlier life left to the outside again, as
  /// [`Engine::resume`] says, so no act of the record stays running with no process.
  pub fn boot<N: Into<String>>(
    self,
    host: impl IntoIterator<Item = (N, Box<dyn Ear>)>,
  ) -> Result<(Engine, Vec<Object>), Fault> {
    let untold = Progress::default();
    let host = host.into_iter().map(|(name, ear)| (name.into(), ear)).collect();
    let prepared = self.prepared(&untold, Taken::Boot, None)?;
    match self.imaged(host, prepared, &mut |_| true)? {
      Imaged::Life(engine) => Ok((engine, Vec::new())),
      Imaged::Back(host, prepared) => self.booted(host, prepared, &untold),
      Imaged::Unloaded(host, prepared) => {
        let prepared = self.reread(prepared)?;
        self.booted(host, prepared, &untold)
      }
    }
  }

  /// The life that an audit of its record opens by the record, as [`Opening::boot`] boots it, with
  /// each request of a model that a segment of the record holds a digest of rendered again in
  /// `requests`.
  pub fn audited(self, requests: &world::Requests) -> Result<(Engine, Vec<Object>), Fault> {
    let untold = Progress::default();
    let prepared = self.prepared(&untold, Taken::Audit(requests.clone()), None)?;
    self.booted(Vec::new(), prepared, &untold)
  }

  /// The life, booted as [`Opening::boot`] boots it, on the runtime of tokio of the thread that awaits it: each ear of
  /// the crate registers its IO on that runtime, and what the life waits for before it boots runs on a blocking thread
  /// of that runtime, so the thread of the life waits on no command and no server. A panic of that wait goes on in the
  /// task that awaits. The host is told how far the open stands, stage by stage, from the blocking
  /// thread and then from the thread that awaits.
  ///
  /// Before the life loads its image, `stands` is given the part of the host that the image holds,
  /// as the host of the life before gave it to [`image::keep`], on the thread that awaits: it
  /// says whether the host stands on it, and the life opens by its record when it does not.
  ///
  /// A life that keeps its record opens on the texts that its image or the last segment of its
  /// record holds, as those of an earlier build, so its host shows it at once: the host then moves
  /// it to this build as a stage of its own, before any word runs, by [`Engine::cross`] and an open
  /// again, while [`Engine::crosses`] says that it runs other texts.
  ///
  /// A host that took the lease of the record before, as it holds a life from its birth, gives it
  /// here, and the life opens under it; else a life that keeps its record takes its lease first.
  #[expect(
    clippy::too_many_arguments,
    reason = "an open takes each thing that its host gives: its ears, its two callbacks and its lease"
  )]
  pub async fn open<N: Into<String>>(
    self,
    host: impl IntoIterator<Item = (N, Box<dyn Ear>)>,
    told: Progress,
    stands: &mut dyn FnMut(&[u8]) -> bool,
    lease: Option<world::Lease>,
  ) -> Result<(Engine, Vec<Object>), Fault> {
    let host = host.into_iter().map(|(name, ear)| (name.into(), ear)).collect();
    let (opening, prepared) = self.waited(&told, lease, Taken::Open).await?;
    if prepared.image.is_some() {
      (told.0)(Stage::Seed, 0, 0);
    }
    match opening.imaged(host, prepared, stands)? {
      Imaged::Life(engine) => Ok((engine, Vec::new())),
      Imaged::Back(host, prepared) => opening.booted(host, prepared, &told),
      // Boxed, so the future of each open holds no room for a reread that few opens take.
      Imaged::Unloaded(host, prepared) => {
        let (opening, prepared) = blocking(move || {
          let prepared = opening.reread(prepared);
          (opening, prepared)
        })
        .await?;
        opening.booted(host, prepared?, &told)
      }
    }
  }

  /// The life on this build after its crossing, opened by its record on `carry`, as
  /// [`checkpoint::Crossed::open`] says. The crossing made the record end after the image, so the
  /// life boots.
  #[expect(
    clippy::too_many_arguments,
    reason = "an open after a crossing takes its carry and each thing that its host gives"
  )]
  pub(crate) async fn after(
    self,
    carry: Object,
    host: Ears,
    told: Progress,
    lease: Option<world::Lease>,
  ) -> Result<(Engine, Vec<Object>), Fault> {
    let (opening, prepared) = self.waited(&told, lease, Taken::After(carry)).await?;
    opening.booted(host, prepared, &told)
  }

  /// What the life waits for before it boots, as [`Opening::prepared`] gives it, from a blocking
  /// thread of the runtime.
  async fn waited(
    self,
    told: &Progress,
    lease: Option<world::Lease>,
    taken: Taken,
  ) -> Result<(Self, Prepared), Fault> {
    let waits = told.clone();
    let (opening, prepared) = blocking(move || {
      let prepared = self.prepared(&waits, taken, lease);
      (self, prepared)
    })
    .await?;
    Ok((opening, prepared?))
  }

  /// What the life waited for, with the record read and the carry across its last crossing, for
  /// a life whose image agreed with the record and did not load: the image named the engine and the
  /// standing of the record at its tip, on which the life waited, so the open reads the record in
  /// the stage seed.
  fn reread(&self, mut prepared: Prepared) -> Result<Prepared, Fault> {
    prepared.last = self.last(&mut |_| {})?;
    let last = prepared.last.as_ref();
    prepared.carry = last.map(|one| self.carried(one, None, Taken::Parts)).transpose()?.flatten();
    Ok(prepared)
  }

  /// The life booted on the ears of the host, on what it waited for, and then on the ears of the crate.
  fn booted(
    self,
    host: Ears,
    prepared: Prepared,
    told: &Progress,
  ) -> Result<(Engine, Vec<Object>), Fault> {
    let host = hosted(host);
    let works = self.works();
    let kept = self.record.as_ref().filter(|_| self.keeps()).map(PathBuf::from);
    let unread = self.entries == Some(false);
    let (record, ears) = self.parted(prepared, told)?;
    let given = if unread { Vec::new() } else { record.clone() };
    (told.0)(Stage::Seed, 0, 0);
    let boots = told.clone();
    let replayed = Box::new(move |done, of| (boots.0)(Stage::Boot, done, of));
    let mut engine = Engine::booting(record, host.into_iter().chain(ears), replayed)?;
    if let Some(no) = engine.raised() {
      return Err(no.clone());
    }
    // The life stands on its record by the record, so the image beside it is of no life that
    // goes on.
    if let Some(record) = &kept {
      image::drop_of(record);
    }
    // A resume returns to the state at the tip of the record, so the work that the stop cut goes
    // on with no wake.
    if works {
      engine.resume()?;
    }
    Ok((engine, given))
  }

  /// The life that the image of its record holds, on the ears of the host and then on fresh ears
  /// of the crate, each of which stands where the ear of the life before stood. No boot runs, and
  /// no entry before the image is read. A life that went on from the image and wrote no later one,
  /// as one that crashed, kept entries after it: the journal of the life says them again, as a boot
  /// says a record again, so the open costs that tail alone. A life that works then stands the root
  /// once, as a boot does, and puts each act that an ear of the life of the image held in flight,
  /// and that no such entry ended, to its fresh ear at a wake, as an act that an earlier life took,
  /// as [`Engine::resume`] does after a boot, so each way to open reaches the same state.
  ///
  /// The session steps the ears that the life before had, by their names, so the life needs each of
  /// them and no other: a life that inspects hears a silent ear in the place of each that it lacks,
  /// as it does for each ear that does work, and each life does for an ear of [`HOSTED`]. The ears
  /// of the host come back when the image does not load: its ears are not those of this life, no
  /// life goes on from it on the record, as [`world::stored_after`] says, monty does not load its
  /// session, or the host does not stand on its part, which it is asked last, so a host that takes
  /// its part opens from the image. The log of the host says why. The life then opens by its
  /// record, on what it waited for, since an image that agrees names the engine and the standing of
  /// the record at its tip, and a life that keeps drops the image once it stands. The ears come
  /// back too when no image agrees with the record, with what the life waited for, on which it
  /// opens by its record.
  fn imaged(
    &self,
    host: Ears,
    mut prepared: Prepared,
    stands: &mut dyn FnMut(&[u8]) -> bool,
  ) -> Result<Imaged, Fault> {
    let Some(image) = prepared.image.take() else { return Ok(Imaged::Back(host, prepared)) };
    let keeps = self.keeps != Some(false) && self.works();
    let record = self.record.as_deref().map(Path::new);
    let path = record.filter(|_| keeps);
    // The entries that a life kept after the image, which went on from it and wrote no later one,
    // or the image is stale.
    let lease = prepared.lease.clone().filter(|_| keeps);
    let after = record.map(|one| world::stored_after(one, image.bytes, lease)).transpose()?;
    let goes = after.as_ref().is_some_and(Option::is_some);
    let world::After { entries: tail, store } = after.flatten().unwrap_or_default();
    let mut ears = self.eared(prepared.waited.clone(), None, true)?;
    if let (Some(store), Some(path)) = (store, path) {
      let Some(log) = world::logging_on(path, tail.len()) else {
        self.logged("The life opens by its record, since its log is of another version.");
        return Ok(Imaged::Unloaded(host, prepared));
      };
      ears.extend([(world::STORE.to_owned(), store), ("log".to_owned(), log)]);
    }
    let given = |name: &str| host.iter().chain(&ears).any(|one| one.0 == name);
    let lacked: Vec<String> =
      image.half.names().filter(|name| !given(name)).map(str::to_owned).collect();
    let known = host.iter().chain(&ears).all(|one| image.half.names().any(|name| name == one.0));
    let loaded = match (
      goes,
      known && (!self.works() || lacked.iter().all(|one| HOSTED.contains(&one.as_str()))),
    ) {
      (false, _) => Err("a later birth of its record passed it".to_owned()),
      (true, false) => Err("its ears are not the ears of this life".to_owned()),
      (true, true) => image
        .session()
        .map_err(|no| no.to_string())
        .and_then(|session| image.half.sand(&session).map_err(|no| no.to_string())),
    };
    // The host is asked last, so a host that takes its part opens from the image.
    let taken = loaded.and_then(|sand| {
      let taken = image.host().is_ok_and(|part| stands(&part));
      if taken { Ok(sand) } else { Err("its host does not take its part".to_owned()) }
    });
    let sand = match taken {
      Ok(sand) => sand,
      Err(why) => {
        self.logged(&format!("The life opens by its record, since its image does not load: {why}"));
        return Ok(Imaged::Unloaded(host, prepared));
      }
    };
    ears.extend(lacked.into_iter().map(|name| (name, silent(&[]))));
    let mut engine = Engine::imaged(image.half, sand, host.into_iter().chain(ears))?;
    if !tail.is_empty() {
      engine.feed(&tail)?;
      if let Some(no) = engine.raised() {
        return Err(no.clone());
      }
    }
    // Each later life that works stands the root once after the state that it opens at, as a boot
    // does. A life that inspects keeps no fact, so it stands at the tip of the record as it is. A
    // life that its host moves to this build at once stands there instead: the carry cuts each act
    // in flight, and the root stands after the crossing.
    if self.works() && !(self.keeps() && engine.crosses()) {
      engine.verb("stand", &[Object::string(ROOT)], vec![])?;
      engine.flight()?;
    }
    engine.pump(Waker::noop())?;
    Ok(Imaged::Life(engine))
  }
}

/// The provider of a life whose models read this engine, minified, as their system prompt, but for
/// each chain that read another engine first, as [`world::Systems`] says.
fn reading(
  provider: world::Provider,
  source: &str,
  systems: world::Systems,
) -> Result<world::Provider, Fault> {
  let provider = provider.systems(systems);
  if source == crate::ENGINE {
    return Ok(provider.system(crate::SYSTEM.into()));
  }
  let system = minify::minified(source)
    .ok_or_else(|| Fault::refused("this build cannot minify the engine that the life runs"))?;
  Ok(provider.system(system.into()))
}

/// The bytes of the record at a path, and 0 for a record that is not there yet.
fn size(path: impl AsRef<Path>) -> u64 {
  fs::metadata(path).map_or(0, |held| held.len())
}

/// The default actor of a standing and the name of each model of its roster, each but the operator,
/// who is no model of the catalog, so a later life never tells that the operator left it.
fn offered(standing: ObjectRef<'_>) -> (Option<String>, Option<Vec<String>>) {
  if items(standing).is_none() {
    return (None, None);
  }
  let actor = entry(&standing, 2)
    .and_then(|one| one.as_str())
    .filter(|one| *one != OPERATOR)
    .map(str::to_owned);
  let roster = entry(&standing, 0).and_then(items).map(|models| {
    let names = models.filter_map(|model| Some(entry(&model, 0)?.as_str()?.to_owned()));
    names.filter(|name| name != OPERATOR).collect()
  });
  (actor, roster)
}

/// The ears of a host, those of [`HOSTED`] first in their order, silent where the host drives none,
/// so each host opens the record and the image of another.
fn hosted(mut host: Ears) -> Ears {
  let mut ears: Ears = HOSTED
    .into_iter()
    .map(|name| match host.iter().position(|one| one.0 == name) {
      Some(at) => host.remove(at),
      None => (name.to_owned(), silent(&[])),
    })
    .collect();
  ears.append(&mut host);
  ears
}

/// Ears under these names that take nothing and say nothing.
fn mute<const N: usize>(names: [&str; N]) -> Ears {
  names.map(|name| (name.to_owned(), silent(&[]))).into()
}

/// An ear that takes nothing and says nothing, which stands in the place of an ear that does work.
fn silent(kinds: &[&str]) -> Box<dyn Ear> {
  observing(Some(kinds), |mut co| async move {
    loop {
      hear(&mut co).await;
    }
  })
}

mod host;
pub use host::{Chain, Life, Open, Question, Shape, Thread};

#[cfg(test)]
#[path = "life.test.rs"]
mod test;
