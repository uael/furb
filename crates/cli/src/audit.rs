//! The audit of a record: a replay with no model and no network that checks each word and each
//! answer of the record, as `docs/audit.md` says.

use std::{
  env,
  fs::{self, File},
  io::{BufRead, BufReader, ErrorKind},
  path::Path,
  process,
};

use base16ct::lower;
use furb::{Engine, Object, ObjectRef, engine::OPERATOR, life::Opening, value::entry, wire, world};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};

use crate::error::CliError;

/// The audit of a record that its maker says hashes as `sha256`: its report, printed and kept
/// where `report` names, and a refusal when one thing of it does not agree. The audit reads the
/// record one entry at a time, so its memory follows the life that it makes again, not the size of
/// the record.
pub(crate) fn audited(record: &Path, sha256: &str, report: Option<&Path>) -> Result<(), CliError> {
  // The life reads a copy, so the audit holds no lease of the record and leaves nothing beside it.
  let folder = env::temp_dir().join(format!("furb-audit-{}", process::id()));
  let mut wrong = Vec::new();
  let told = compared(record, sha256, &folder, &mut wrong);
  if let Err(no) = fs::remove_dir_all(&folder)
    && no.kind() != ErrorKind::NotFound
  {
    eprintln!("furb: {} stays: {no}", folder.display());
  }
  let mut told = told?;
  let count = wrong.len();
  if let Some(fields) = told.as_object_mut() {
    fields.insert("agrees".to_owned(), json!(wrong.is_empty()));
    fields.insert("wrong".to_owned(), json!(wrong));
  }
  let text = serde_json::to_string_pretty(&told).unwrap_or_default() + "\n";
  if let Some(report) = report {
    fs::write(report, &text)
      .map_err(|source| CliError::Kept { path: report.to_owned(), source })?;
  }
  print!("{text}");
  if count == 0 { Ok(()) } else { Err(CliError::Disagrees(count)) }
}

/// The report of a record from a copy of it in `folder`: its hash, and when that hash is the one
/// that its maker says, what the record says and what the life makes again, with each thing that
/// does not agree. The copy is a clone where the file system makes one, and the audit hashes the
/// copy, so the bytes that it hashes are the bytes that the life replays.
fn compared(
  record: &Path,
  sha256: &str,
  folder: &Path,
  wrong: &mut Vec<String>,
) -> Result<Value, CliError> {
  fs::create_dir_all(folder)
    .map_err(|source| CliError::Kept { path: folder.to_owned(), source })?;
  let copy = folder.join("record.jsonl");
  fs::copy(record, &copy).map_err(|source| CliError::Kept { path: record.to_owned(), source })?;
  let hashed = hashed_file(&copy)?;
  let mut told = json!({"record": record.display().to_string(), "sha256": hashed});
  if hashed == sha256.trim().to_lowercase() {
    checked(folder, &copy, &mut told, wrong)?;
  } else {
    wrong.push(format!("the record hashes as {hashed}, not as {sha256}"));
  }
  Ok(told)
}

/// The sha256 of the bytes of a file, as hex, read a block at a time.
fn hashed_file(path: &Path) -> Result<String, CliError> {
  let kept = |source| CliError::Kept { path: path.to_owned(), source };
  let mut file = BufReader::with_capacity(1 << 16, File::open(path).map_err(kept)?);
  let mut hash = Sha256::new();
  loop {
    let block = file.fill_buf().map_err(kept)?;
    if block.is_empty() {
      break Ok(lower::encode_string(&hash.finalize()));
    }
    hash.update(block);
    let read = block.len();
    file.consume(read);
  }
}

/// What the record says and what a life that only inspects its copy makes again, told in the
/// report, with each thing that does not agree.
fn checked(
  folder: &Path,
  copy: &Path,
  told: &mut Value,
  wrong: &mut Vec<String>,
) -> Result<(), CliError> {
  let said = Said::read(copy)?;
  told["engine"] = said.engine.map_or(Value::Null, Value::String);
  told["entries"] = json!(said.entries);
  told["acts"] = json!(said.acts);
  // Each segment of the record before the last one was proven as the open replayed it on its own
  // engine and carried it across, and the life at the tip holds the acts of the last segment.
  told["crossings"] = json!(said.crossings);
  // The life keeps nothing, enables no new kit and offers no model, and the World is silent
  // in it, so it runs no command, touches no file and reaches no network. It opens by the record,
  // so each engine of the record replays the segment that it made, and makes each act of it again.
  // It hears under the names of the ears of a host, since a word that names what listens says them.
  let opening = Opening {
    directory: folder.display().to_string(),
    record: Some(copy.display().to_string()),
    keeps: Some(false),
    entries: Some(false),
    inspecting: Some(true),
    skills: Some(false),
    roster: Some(Vec::<String>::new().into()),
    ..Opening::default()
  };
  let requests = world::Requests::default();
  let opened = opening.audited(&requests);
  let checked = requests.checked();
  told["requests"] = json!(checked.count);
  told["lost"] = json!(checked.lost);
  if let Some(world::Differs { reply, chain, record, replay }) = checked.differs {
    let digests = format!("{record} in the record, {replay} in the replay");
    wrong.push(format!("the request of {reply} on {chain} renders otherwise: {digests}"));
  }
  let mut engine = match opened {
    Ok((engine, _)) => engine,
    Err(no) => {
      wrong.push(format!("the replay stops: {no}"));
      return Ok(());
    }
  };
  let (mut answers, mut words) = (Vec::new(), Vec::new());
  for since in said.tip {
    match since {
      Since::Answer { about, record } => {
        let again = hashed_of(&mut engine, "peek", &about, 2)?;
        if record != again {
          wrong.push(format!("the answer of {about} does not hash as the record says"));
        }
        answers.push(json!({"reply": about, "record": record, "replay": again}));
      }
      Since::Act { about, record, ran } => {
        let again = hashed_of(&mut engine, "get", &about, 1)?;
        if record != again {
          wrong.push(format!("the life did not make {about} again as the record holds it"));
        }
        if let Some((rung, word)) = ran {
          let made = engine.verb("get", &[Object::string(&about)], vec![])?;
          let run =
            entry(&made.as_ref(), 5).and_then(|one| one.as_str().map(|one| hex(one.as_bytes())));
          words.push(json!({"rung": rung, "record": word, "run": run}));
        }
      }
    }
  }
  told["answers"] = json!(answers);
  told["words"] = json!(words);
  Ok(())
}

/// What a record says, read one entry at a time: its counts, the engine that made it, and each fact
/// after its last crossing that the audit compares with what the life makes again, by its hash, so
/// the audit keeps no entry of the record.
#[derive(Default)]
struct Said {
  /// The engine that the first fact made names.
  engine: Option<String>,
  entries: usize,
  acts: usize,
  crossings: usize,
  /// The engine and the Monty that the last fact made names.
  made: Option<(String, String)>,
  tip: Vec<Since>,
}

/// A fact after the last crossing of a record that the life makes again.
enum Since {
  /// The answer of a reply, by the hash of its value.
  Answer { about: String, record: String },
  /// An act that the operator or the life made, by the hash of its fact, with the rung and the hash
  /// of the word when it is a run.
  Act { about: String, record: String, ran: Option<(String, String)> },
}

impl Said {
  fn read(copy: &Path) -> Result<Self, CliError> {
    let mut said = Self::default();
    world::each(copy, &mut |one| {
      if let Some(fact) = entry(&one.as_ref(), 0) {
        said.take(&fact);
      }
    })
    .map_err(CliError::Unread)?;
    Ok(said)
  }

  /// Takes the next fact of the record. A fact made whose engine or whose Monty differs from the
  /// one of the fact made before it is a crossing, which lets go of each fact before it.
  fn take(&mut self, fact: &ObjectRef<'_>) {
    let (kind, about, maker) = (word(fact, 0), word(fact, 1), word(fact, 2));
    self.entries += 1;
    self.acts += usize::from(question(&kind, &about));
    if kind == "made" {
      let engine = word(fact, 3);
      self.engine.get_or_insert_with(|| engine.clone());
      let made = (engine, word(fact, 4));
      if self.made.replace(made.clone()).is_some_and(|was| was != made) {
        self.crossings += 1;
        self.tip.clear();
      }
    }
    if kind == "done" && question("reply", &about) {
      let record = entry(fact, 3).map_or_else(String::new, |one| hashed(&wire::outward(one)));
      self.tip.push(Since::Answer { about, record });
    } else if question(&kind, &about) && (maker == OPERATOR || made_by_act(&maker)) {
      let ran = (kind == "run").then(|| (word(fact, 4), hex(word(fact, 5).as_bytes())));
      self.tip.push(Since::Act { about, record: hashed(&wire::outward(*fact)), ran });
    }
  }
}

/// The word of a fact at a place, as text, or empty.
fn word(fact: &ObjectRef<'_>, at: usize) -> String {
  entry(fact, at).and_then(|one| one.as_str().map(str::to_owned)).unwrap_or_default()
}

/// The hash of what a view of the engine gives for an act, its fact or its value, in the form
/// that the record keeps it in at its place: a fact in its entry, at depth 1, and a value in its
/// fact, at depth 2. The record marks a tuple and a whole float only below the entry and its fact,
/// so both sides hash one form, and a tuple that the life makes again as a list does not agree.
fn hashed_of(
  engine: &mut Engine,
  view: &str,
  about: &str,
  depth: usize,
) -> Result<String, CliError> {
  let made = engine.verb(view, &[Object::string(about)], vec![])?;
  let line = (0..depth).fold(made, |held, _| Object::list(vec![held]));
  let kept = (0..depth).fold(wire::record(line.as_ref()), |mut held, _| {
    held.get_mut(0).map(Value::take).unwrap_or_default()
  });
  Ok(hashed(&kept))
}

/// The hash of a value as JSON, which a line of the record holds.
fn hashed(value: &Value) -> String {
  hex(value.to_string().as_bytes())
}

fn hex(bytes: &[u8]) -> String {
  lower::encode_string(&Sha256::digest(bytes))
}

/// Whether a name is the name of an act of its kind: the kind, then its number.
fn question(kind: &str, about: &str) -> bool {
  about
    .strip_prefix(kind)
    .is_some_and(|number| !number.is_empty() && number.bytes().all(|one| one.is_ascii_digit()))
}

/// Whether a maker is an act of the life, as a rung or a chain: a word that ends in its number. An
/// act that an ear of the outside made is of the World, which a life that inspects holds silent.
fn made_by_act(maker: &str) -> bool {
  let word = maker.trim_end_matches(|one: char| one.is_ascii_digit());
  word.len() < maker.len()
    && !word.is_empty()
    && word.bytes().all(|one| one.is_ascii_alphanumeric() || one == b'_')
}
