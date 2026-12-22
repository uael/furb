//! The carry of a life across builds: what each chain that lives holds, as plain data that a build
//! of any version of the major reads, so a life on another engine goes on from it, with no replay
//! of what came before it on that engine.
//!
//! The entry is `("checkpoint", "chain1", "store", data)`, which no record keeps: an open makes it
//! in memory at each place where the record crosses, as [`crossings`] says, and boots the next
//! engine on it and on the entries after it, so the record stays the one truth of the life (R148,
//! R354). Its data is a map: `schema`, the version of its own shape, [`CHECKPOINT_SCHEMA`];
//! `engine`, the engine that the carry leaves; `taken`, the highest number of each kind; `chains`,
//! each chain that lives with its parent, its label, its source, whether it is paused, its turns,
//! the definitions of each word, its plain values by name, the names that it lost, and the acts
//! that the carry cut, each word that ran on it among them, which no later life runs again;
//! `acts`, each act that a value names, the last stand and the last clock, with its value and its
//! words, or, for an open prompt, with its shape, its message, its actor and the ear that held it;
//! `jumped`, each chain that jumped, with the chain that it went on as, which the next life makes
//! again under its name, so a root that jumped stays the root;
//! and `lines`, the line of the word that made each act that a word made, which the host adds,
//! since only the sandbox of the engine that the carry leaves saw those words run.
//! `gathered` of the checkpointer that the next fact made names gathers it, so each later build
//! carries a record the same, and `seed` of the checkpointer of the next engine reads it, so the
//! checkpointer is the one home of its shape, and this file holds the entry and the places where a
//! record crosses alone.
//!
//! A life that keeps its record keeps the carry of its last crossing beside it, as
//! `<record>.carry`, so each segment before that crossing replays on its engine once, at the first
//! open that carries across it, and each later open boots on that carry. A life that crosses
//! from its own tip, as [`Engine::crossing`] gathers it, keeps there the carry that it gathers at
//! that tip, so no segment replays. It is a cache, as the image is: its key names each entry up to
//! that crossing and what a replay takes from the build beside the texts that the record names, and
//! not the texts that the build runs, so a new build replays no segment before that crossing. A
//! reader takes none that does not agree, and the open then replays those segments again, to the
//! same carry.
//!
//! A word can end otherwise on another Monty, so no build replays the segments of another Monty to
//! the state that they reached. A life that a build of another Monty takes crosses to it first, as
//! [`Engine::leave`] says, on the Monty that ran it. The carry of that crossing stands beside the
//! record before the record names the crossing, and a later build takes it whatever a replay takes
//! from that build, since no replay gives it again.

use std::{
  fs::{self, File},
  io::{BufReader, BufWriter, Write},
  path::{Path, PathBuf},
  slice,
};

use serde::{Deserialize, Serialize};
use similar::TextDiff;

use crate::{
  Engine,
  engine::{self, Hands, OPERATOR, ROOT},
  fact::Fact,
  image,
  life::{Opening, blocking},
  minify::minified,
  skill::definitions,
  value::{Fault, Object, ObjectRef, field, items, pairs},
  view::closes,
  wire,
  world::{self, CHECKPOINT_SCHEMA, Systems, disk},
};

/// The kind of the fact of a carry.
pub const CHECKPOINT: &str = "checkpoint";

/// The entry of the carry of a life at its tip to the texts of the fact made `next`, which the next
/// engine boots on. Its engine is the one that the fact made of the texts that the life runs names.
/// Its `systems` holds the system prompt of each chain whose model reads an engine that the next
/// life does not run, as [`Systems`] says. Each chain keeps the system prompt that it read, and its
/// turns end with one paragraph that tells it the change, the lines of the minified engine that
/// differ.
pub(crate) fn carried(engine: &mut Engine, next: &Object) -> Result<Object, Fault> {
  let mut hands = Hands::default();
  let define = hands.callable(|args: Vec<Object>| {
    let word = args.first().and_then(|one| one.as_ref().as_str().map(str::to_owned));
    Ok(Object::string(definitions(&word.unwrap_or_default())))
  });
  engine.hand(hands);
  let floor = engine.taken().clone();
  // The gather is the engine's own work over the whole life, so no bound of a turn cuts it.
  let (_, _, by) = world::texts(slice::from_ref(next))?;
  let data = engine.unbounded(|engine| engine.gathered_for(&by, &[define, floor]))?;
  let mut next = Next::of(engine.running(), next)?;
  let mut fields = vec![
    (Object::string("schema"), CHECKPOINT_SCHEMA.object()),
    (
      Object::string("engine"),
      Object::string(world::made(slice::from_ref(engine.running())).unwrap_or_default()),
    ),
  ];
  for (key, one) in pairs(data.as_ref()).into_iter().flatten() {
    let one = match key.as_str() {
      Some("chains") => {
        let chains = items(one).into_iter().flatten();
        Object::list(chains.map(|chain| next.chain(engine, chain)).collect::<Result<Vec<_>, _>>()?)
      }
      _ => one.to_owned(),
    };
    fields.push((key.to_owned(), one));
  }
  if !next.systems.0.is_empty() {
    fields.push((Object::string("systems"), next.systems.object()));
  }
  // The next engine runs none of the words before the carry, so it takes the line of each act
  // that they made from here.
  let lines =
    engine.lines().iter().map(|(name, line)| (Object::string(name), Object::int(i64::from(*line))));
  fields.push((Object::string("lines"), Object::dict(lines)));
  let fact =
    [CHECKPOINT, ROOT, "store"].map(Object::string).into_iter().chain([Object::dict(fields)]);
  // The carry crosses to the next engine as plain data, in the form that a record keeps, so the
  // next engine makes each value again from its data and holds no object of the engine that
  // gathered it.
  wire::inward(&wire::record(Object::list([Object::list(fact)]).as_ref()))
}

/// What a carry says of each chain to the life born on it: the system prompt of the life that
/// it leaves, the one of the next life, the lines that differ when they differ, and the system
/// prompt of each chain that does not read the one of the next life.
struct Next {
  running: String,
  after: String,
  diff: Option<String>,
  systems: Systems,
}

impl Next {
  /// From the fact made of the texts that the life runs, and of those that the next life runs.
  fn of(running: &Object, next: &Object) -> Result<Self, Fault> {
    let (running, after) = (system(running)?, system(next)?);
    let diff = (running != after).then(|| {
      let diff = TextDiff::from_lines(&running, &after);
      diff
        .unified_diff()
        .context_radius(0)
        .missing_newline_hint(false)
        .header("engine", "engine")
        .to_string()
    });
    Ok(Self { running, after, diff, systems: Systems::default() })
  }

  /// A chain of the data as the next life reads it: the engine that its model reads joins
  /// `systems` when the next life runs another one, and at a crossing its turns end with one
  /// paragraph that tells it the lines of the minified engine that differ.
  fn chain(&mut self, engine: &mut Engine, chain: ObjectRef<'_>) -> Result<Object, Fault> {
    let id = field(&chain, "id").and_then(|one| one.as_str()).unwrap_or_default().to_owned();
    let lineage = engine.lineage(&id)?;
    let read = engine.systems().of(lineage.iter().map(String::as_str));
    let read = read.unwrap_or(&self.running).to_owned();
    if read != self.after {
      self.systems.hold(read, id.clone());
    }
    let Some(diff) = &self.diff else { return Ok(chain.to_owned()) };
    let mut name = format!("{id}_diff");
    while closes(diff, &name) {
      name.push('_');
    }
    let note =
      Object::list([Object::string(format!("#{id} crossed\n<s:{name}>\n{diff}</s:{name}>"))]);
    let tell = Object::tuple(["tell", &id, "store"].map(Object::string).into_iter().chain([note]));
    let pairs = pairs(chain).into_iter().flatten().map(|(key, one)| {
      let one = match key.as_str() {
        Some("turns") => {
          let turns = items(one).into_iter().flatten().map(|turn| turn.to_owned());
          Object::list(turns.chain([tell.clone()]))
        }
        _ => one.to_owned(),
      };
      (key.to_owned(), one)
    });
    Ok(Object::dict(pairs))
  }
}

/// The system prompt of the life of a fact made: the engine that it holds, minified.
fn system(made: &Object) -> Result<String, Fault> {
  let (source, ..) = world::texts(slice::from_ref(made))?;
  minified(&source).ok_or_else(|| Fault::refused("this build cannot minify the engine of a life"))
}

/// The system prompt of each chain that the carry of the entries that a life boots on holds, as
/// `systems` of its data says. With no carry, each chain reads
/// the engine that the life runs.
pub(crate) fn systems(record: &[Object]) -> Systems {
  let data =
    last(record).and_then(|at| Fact::of_entry(record.get(at)?)?.word(0).map(|one| one.to_owned()));
  let held = data.as_ref().and_then(|data| items(field(&data.as_ref(), "systems")?));
  let read = |one: ObjectRef<'_>| {
    let mut held = items(one).filter(|held| held.len() == 2)?;
    let (text, chains) = (held.next()?, held.next()?);
    let chains = items(chains)?.filter_map(|one| one.as_str().map(str::to_owned));
    Some((text.as_str()?.to_owned(), chains.collect()))
  };
  Systems(held.into_iter().flatten().filter_map(read).collect())
}

impl Engine {
  /// The carry of a life that opened on the texts of another engine, Kernel or checkpointer to
  /// those of this build, gathered at its tip from the life itself, for the move of its record to
  /// this build, which [`Crossing::crossed`] makes once the life ended. A life that keeps no
  /// record is refused, and so is one whose store did not keep each entry, as [`Engine::unkept`]
  /// counts them, since the entries that wait end with the life.
  pub fn crossing(&mut self) -> Result<Crossing, Fault> {
    if !self.records() {
      return Err(Fault::refused("a life that keeps no record does not cross"));
    }
    if self.unkept() != 0 {
      return Err(Fault::refused("a life whose record did not keep each entry does not cross"));
    }
    carried(self, &world::running(&[])).map(Crossing)
  }

  /// The move of a life at its tip to the Monty of another build, which takes the life after it,
  /// with the texts that the life runs. A later Monty can end a word otherwise, and it reads no
  /// image of this one, so its replay of the record drifts: the next open boots on the carry that
  /// this life gathers on its own Monty, and replays no word. The life ends with it. The next
  /// build then moves the life to its own texts, as [`Engine::crossing`] says.
  /// It refuses what [`Engine::crossing`] refuses, and leaves the record as it was. The carry lands
  /// before the record names the crossing, beside the carry of the crossing before it, so a
  /// process that ends between the two leaves a record that opens on one of them.
  pub async fn leave(&mut self, opening: &Opening, monty: &str) -> Result<(), Fault> {
    let path = match &opening.record {
      Some(path) if self.records() && self.unkept() == 0 => PathBuf::from(path),
      _ => {
        return Err(Fault::refused("a life whose record does not keep each entry does not cross"));
      }
    };
    let made = world::remade(self.running(), monty);
    let carry = carried(self, &made)?;
    let [kept, next] = CARRIES.map(|end| world::beside(&path, end));
    let (to, last, proof) = (next.clone(), made.clone(), opening.clone());
    // The proof takes the carry, so the carry lands first.
    blocking(move || {
      left(&path, &to, &last, &carry)?;
      proof.proved(carry, &last).inspect_err(|_| drop(fs::remove_file(&to)))
    })
    .await??;
    if let Err(no) = self.moves(made) {
      fs::remove_file(&next).ok();
      return Err(no);
    }
    // A carry that keeps its first name is read there, as [`kept`] says.
    fs::rename(&next, &kept).ok();
    Ok(())
  }

  /// The fact made of a crossing said to the store of the life, which must keep it.
  fn moves(&mut self, made: Object) -> Result<(), Fault> {
    // A keep is no fact of the life, so it waits in the log: the feed of no entry hands it on.
    self.word("say('keep', '', __made), feed(())", vec![("__made", made)])?;
    if self.unkept() != 0 {
      return Err(Fault::refused("a life whose record did not keep each entry does not cross"));
    }
    Ok(())
  }

  /// Whether the life runs the texts of another engine, Kernel or checkpointer than this build, or
  /// its record names another Monty, as a life that opened on the image or on the carry of another
  /// build does until it crosses.
  pub fn crosses(&self) -> bool {
    !world::ours(slice::from_ref(self.running())).unwrap_or_default()
  }
}

/// Where a record crosses: each fact made whose engine or whose Monty differs from the one of the
/// fact made before it. The entries before the first such place replay on the texts of the first
/// fact made, and the entries from each such place on the texts that its fact names.
pub(crate) fn crossings(record: &[Object]) -> Vec<usize> {
  let (mut at, mut was) = (Vec::new(), None);
  for (n, one) in record.iter().enumerate() {
    let Some(runs) = world::Runs::of(one) else { continue };
    if was.as_ref().is_some_and(|was| *was != runs) {
      at.push(n);
    }
    was = Some(runs);
  }
  at
}

/// The carry of a life at the tip where it crosses to the texts of this build, as
/// [`Engine::crossing`] gathers it. The life stood at the exact state of that tip, so the open
/// after the crossing boots on it and replays no segment before it. It holds the whole life, so
/// the life that gave it ends before [`Crossing::crossed`] boots this build on it: a host then
/// holds one engine of the life at a time.
#[derive(Debug)]
pub struct Crossing(Object);

impl Crossing {
  /// The move of the record of the life of `opening` to the texts of this build, as [`moved`]
  /// says, under the lease of the record that the host holds, or one that it takes when it holds
  /// none, on a blocking thread of the runtime that awaits it. The host then opens the life again
  /// by its record: on this carry, or on the texts of its record when the move is refused.
  pub async fn crossed(self, opening: &Opening, lease: Option<world::Lease>) -> Result<(), Fault> {
    let opening = opening.clone();
    blocking(move || {
      let no = || Fault::refused("a life that keeps no record does not cross");
      let path = opening.record.as_deref().map(Path::new).ok_or_else(no)?;
      let lease = match lease {
        Some(one) => one,
        None => world::Lease::of(path)?,
      };
      moved(&opening, path, &lease, self.0)
    })
    .await?
  }
}

/// The move of the record at a path to the texts of this build, under a lease of it that the
/// caller holds, with no life on the record and the carry of its tip, as [`carried`] gathers it:
/// the carry lands beside the record under its second name, a life of `opening` that inspects
/// boots on it, as the open after the crossing boots on it, and only then the record takes the
/// fact made of this build after its last entry, and the carry takes its first name. So each later
/// open carries the life across that fact, as [`crossings`] says, and boots on that carry, and
/// the image goes, since no life goes on from it. A carry that does not land, or that this build
/// cannot boot, is refused, and the record, its image and its carry stay as they were. This is the
/// one place where a record crosses to the texts of a build.
pub(crate) fn moved(
  opening: &Opening,
  path: &Path,
  lease: &world::Lease,
  carry: Object,
) -> Result<(), Fault> {
  let made = world::running(&[]);
  let read = world::ended(path)?;
  let at = read.count();
  let entries =
    read.digest(at, Some(&made)).ok_or_else(|| Fault::refused("an entry has no JSON"))?;
  let [kept, next] = CARRIES.map(|end| world::beside(path, end));
  let landing = Kept { version: KEPT, replays: engine::replays(), at, entries, carry: &carry };
  landed(&next, &landing).map_err(|no| Fault::refused(no.to_string()))?;
  // The proof takes the carry with no copy of it: a copy of an object of Monty copies each value
  // that it reaches, which for a carry is the whole life, gigabytes for a long one.
  let crossed = opening
    .proved(carry, &made)
    .and_then(|()| world::appended(path, lease.clone(), &read, made.as_ref()));
  if crossed.is_err() {
    fs::remove_file(&next).ok();
    return crossed;
  }
  // A carry that keeps its second name is read there, as [`kept`] says.
  fs::rename(&next, &kept).ok();
  image::drop_of(path);
  Ok(())
}

/// The names of the carry beside its record: the one that it keeps, and the one that it takes while
/// the record does not name its crossing yet.
const CARRIES: [&str; 2] = [".carry", ".carry.next"];

/// The meaning of what [`Kept`] holds, which a change of meaning raises.
const KEPT: u32 = 2;

/// The carry at a crossing of a record, as `<record>.carry` holds it, with its key: the place of
/// that crossing among the entries, the digest of each entry up to it, which names the texts that
/// each segment replays on, and what the replay takes from the build that gathers the carry, as
/// [`engine::replays`] says. The texts that the build runs are no part of it: each build of the
/// major replays a segment to the same carry, so a new build replays no segment before the
/// crossing.
#[derive(Serialize, Deserialize)]
struct Kept<C> {
  version: u32,
  replays: String,
  at: usize,
  entries: String,
  carry: C,
}

/// The carry kept beside the record at a path, with the place of its crossing, when its key agrees
/// with the entries of the record that a read gave. A process that ended as its life left for
/// another Monty can leave that carry under its first name, beside the carry of an earlier
/// crossing, which agrees too: the later crossing counts.
pub(crate) fn kept(path: &Path, record: &world::Last) -> Option<(usize, Object)> {
  let agree = CARRIES.into_iter().filter_map(|end| agreed(&world::beside(path, end), record));
  agree.max_by_key(|(at, _)| *at)
}

/// The carry of a file, when its key agrees with the record. It is parsed as its file streams, with
/// no copy of its text: it can hold each turn of a long life. What a replay takes from the build
/// counts only while this build can replay each segment before the carry: past a crossing to
/// another Monty no build can, so the carry stands.
fn agreed(file: &Path, record: &world::Last) -> Option<(usize, Object)> {
  let file = BufReader::new(File::open(file).ok()?);
  let kept: Kept<Object> = serde_json::from_reader(file).ok()?;
  let agrees = kept.version == KEPT
    && (kept.replays == engine::replays() || record.moved.is_some_and(|at| at <= kept.at))
    && record.digest(kept.at, None).is_some_and(|one| one == kept.entries);
  agrees.then_some((kept.at, kept.carry))
}

/// The carry at the crossing at `at`, whose entries up to it have the digest `entries`, as
/// [`world::Last::digest`] gives it, kept beside the record at a path. A carry that does not land
/// leaves the one before it whole, from which the next open replays, and costs nothing else.
pub(crate) fn keep(path: &Path, at: usize, entries: String, carry: &Object) {
  let kept = Kept { version: KEPT, replays: engine::replays(), at, entries, carry };
  drop(landed(&world::beside(path, ".carry"), &kept));
}

/// A carry written whole to a file, as JSON writes it, with no copy of its text: a carry can hold
/// each turn of a long life.
fn landed(file: &Path, kept: &Kept<&Object>) -> Result<(), disk::Error> {
  disk::filled(file, disk::Access::Shared, |file| {
    let mut out = BufWriter::new(file);
    serde_json::to_writer(&mut out, kept)?;
    out.flush()
  })
}

/// The carry of a life that leaves for another Monty, written to a file under the key of the
/// crossing that its record names next: each entry that the record at a path holds, read one at a
/// time, then the fact made of that crossing.
fn left(path: &Path, to: &Path, made: &Object, carry: &Object) -> Result<(), Fault> {
  let (mut hashed, mut at) = (world::Hashed::default(), 0);
  world::each_before(path, usize::MAX, &mut |_, one| {
    hashed.take(&one);
    at += 1;
  })?;
  hashed.take(made);
  let entries = hashed.digest().ok_or_else(|| Fault::refused("an entry has no JSON"))?;
  let kept = Kept { version: KEPT, replays: engine::replays(), at, entries, carry };
  landed(to, &kept).map_err(|no| Fault::refused(no.to_string()))
}

/// The highest number that each kind took in the entries that a life boots on, as a map. A later
/// life makes again no act that an ear of the outside made, as the merged of a command, so its
/// transcripts do not hold each name that the record took, and the carry keeps each of them taken.
pub(crate) fn taken(record: &[Object]) -> Object {
  let mut most: Vec<(String, i64)> = Vec::new();
  for a in record.iter().filter_map(Fact::of_entry).filter(Fact::question) {
    let Some(n) = a.about().strip_prefix(a.kind()).and_then(|one| one.parse::<i64>().ok()) else {
      continue;
    };
    match most.iter_mut().find(|one| one.0 == a.kind()) {
      Some(one) => one.1 = one.1.max(n),
      None => most.push((a.kind().to_owned(), n)),
    }
  }
  Object::dict(most.into_iter().map(|(kind, n)| (Object::string(kind), Object::int(n))))
}

/// Where the carry of the entries that a life boots on stands, and nothing when they hold none.
pub(crate) fn last(record: &[Object]) -> Option<usize> {
  record.iter().rposition(|one| Fact::of_entry(one).is_some_and(|a| a.kind() == CHECKPOINT))
}

/// Whether a fact ends the opening of a life born from a carry: the stand of the root that the
/// operator asks as the life boots, or that the tail after the carry replays. Before it, the life
/// says again what its carry restates; from it on, each fact is one of its own life, a
/// fact equal to an earlier one among them. The fact is read by its kind, its speaker and the chain
/// that it stands on.
pub fn opened(kind: &str, by: &str, on: Option<&str>) -> bool {
  kind == "stand" && by == OPERATOR && on == Some(ROOT)
}

/// Whether a record holds a stand of the root that was answered.
pub fn stood(record: &[Object]) -> bool {
  record.iter().any(|one| world::stood(one).is_some())
}

/// The entries that the last engine of the entries that a life boots on made: those after the
/// carry, or all of them when they hold none.
pub fn segment(record: &[Object]) -> &[Object] {
  last(record).and_then(|at| record.get(at + 1..)).unwrap_or(record)
}
