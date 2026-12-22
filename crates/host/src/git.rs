//! The changes of a checkout of git as a window shows them: its branch, the files that differ from
//! the last commit with the lines that each adds and removes, and the diff of one of them. Each
//! asks the program git of the machine, which knows each form of a checkout, a worktree among them,
//! and runs off the loop of the daemon under a bound of time, so a slow disk holds back no verb.
//! Each read writes nothing in the checkout: a status takes no optional lock, and each diff is the
//! plumbing `diff-index`, which never refreshes the index, so a git command that the operator runs
//! there at the same moment never meets the lock of the index.

use std::{
  collections::HashMap,
  fs::{self, File},
  io::{BufRead, BufReader, Read},
  path::{Path, PathBuf},
  process::Stdio,
  time::{Duration, Instant},
};

use serde::Deserialize;
use tokio::{
  join,
  process::Command,
  select,
  sync::{mpsc, oneshot},
  task::{Id, JoinSet, spawn_blocking},
  time::timeout,
};

use crate::{
  error::ProtocolError,
  protocol::{self, Answer, Change, Changed, Changes, Lines, Pull},
};

/// How long git may take to answer, past which the daemon says that it did not, and how long the
/// daemon reads the files that git does not track.
const BOUND: Duration = Duration::from_secs(10);

/// The most bytes of a file whose lines a window counts and whose diff it shows, as one frame holds
/// them. A larger file, as a log or a copy of a record, counts and shows as a binary one, for git
/// as for the daemon, so no ask of a window reads such a file.
const TEXT: u64 = protocol::BOUND as u64;

/// An ask of the changes of the checkout that holds a folder, with the diff of a file when the peer
/// named one, and the reply to that peer.
pub(crate) struct Ask {
  pub(crate) folder: PathBuf,
  pub(crate) path: Option<String>,
  pub(crate) reply: oneshot::Sender<Result<Answer, ProtocolError>>,
}

/// The task that answers each ask of the changes of a folder, until the daemon ends. It reads each
/// folder once at a time. An ask that comes during a read of its folder waits for the end of that
/// read, which can miss the change that the peer asks for, and the next read then answers each ask
/// that waits for the same folder and file.
pub(crate) async fn answered(mut asks: mpsc::UnboundedReceiver<Ask>) {
  let (mut waiting, mut reads) = (Vec::<Ask>::new(), JoinSet::new());
  let mut reading: HashMap<Id, PathBuf> = HashMap::new();
  loop {
    select! {
      ask = asks.recv() => match ask {
        Some(ask) => waiting.push(ask),
        None => return,
      },
      Some(ended) = reads.join_next_with_id() => {
        let id = ended.map_or_else(|no| no.id(), |(id, ())| id);
        reading.remove(&id);
      }
    }
    while let Some(next) =
      waiting.iter().find(|one| !reading.values().any(|busy| *busy == one.folder))
    {
      let (folder, path) = (next.folder.clone(), next.path.clone());
      let same = |one: &Ask| one.folder == folder && one.path == path;
      let (now, later): (Vec<Ask>, Vec<Ask>) = waiting.into_iter().partition(same);
      waiting = later;
      let read = reads.spawn(answer(folder.clone(), path, now));
      reading.insert(read.id(), folder);
    }
  }
}

/// One read of the changes of a folder, told to each peer that asked them, with why git did not
/// give them.
async fn answer(folder: PathBuf, path: Option<String>, asks: Vec<Ask>) {
  let read = changes(&folder, path.as_deref()).await;
  for ask in asks {
    let told = read.clone().map(Answer::Changes);
    // A peer that is gone takes no answer.
    ask.reply.send(told.map_err(|why| ProtocolError::Refused { why })).ok();
  }
}

/// The changes of the checkout that holds a folder, in that folder alone, with the diff of the file
/// at a path from its top when one is named: none in a folder that no checkout holds. A folder deep
/// in a large checkout names none of the files of the rest of it, as a project in a folder that a
/// checkout of many other projects holds.
async fn changes(folder: &Path, path: Option<&str>) -> Result<Changes, String> {
  let status = ["status", "--porcelain=v1", "-z", "--branch", "--untracked-files=all", "--", "."];
  let Some(status) = git(folder, &status).await? else {
    return Ok(Changes::default());
  };
  let (branch, mut files) = statused(&status);
  // A checkout with no commit has no head to count against: each file is new there.
  let counts = git(folder, &["diff-index", "-M", "--numstat", "-z", "HEAD", "--", "."])
    .await?
    .unwrap_or_default();
  let top = git(folder, &["rev-parse", "--show-toplevel"]).await?.unwrap_or_default();
  let top = PathBuf::from(top.trim());
  for (path, added, removed) in counted(&counts) {
    if let Some(one) = files.iter_mut().find(|one| one.path == path) {
      (one.added, one.removed) = (added, removed);
    }
  }
  let files = added(top, files).await?;
  let (diff, base, pull) = if let Some(path) = path {
    (Some(diff(folder, path).await?), None, None)
  } else {
    let (base, pull) = join!(based(folder), pulled(folder));
    (None, base, pull)
  };
  Ok(Changes { branch, files, diff, base, pull })
}

/// The lines that the checkout adds and removes in the folder against the point where its branch
/// leaves the default branch of its remote, its tree included: none with no such remote, as git
/// then has nothing to count against.
async fn based(folder: &Path) -> Option<Lines> {
  let remote = git(folder, &["rev-parse", "--abbrev-ref", "origin/HEAD"]).await.ok()??;
  let base = git(folder, &["merge-base", "HEAD", remote.trim()]).await.ok()??;
  let counts =
    git(folder, &["diff-index", "-M", "--numstat", "-z", base.trim(), "--", "."]).await.ok()??;
  let sums = counted(&counts).into_iter().fold((0, 0), |sum, one| (sum.0 + one.1, sum.1 + one.2));
  Some(Lines { added: sums.0, removed: sums.1 })
}

/// A pull request as `gh pr view --json` writes it.
#[derive(Deserialize)]
struct Viewed {
  number: u64,
  title: String,
  url: String,
  additions: u32,
  deletions: u32,
  #[serde(default, rename = "statusCheckRollup")]
  checks: Vec<Check>,
}

/// A check of a pull request as gh writes it: a run of a workflow with its conclusion once it
/// ended, or a status with its state.
#[derive(Deserialize)]
struct Check {
  #[serde(default)]
  conclusion: Option<String>,
  #[serde(default)]
  state: Option<String>,
}

/// The pull request of the branch of the checkout, as the program gh of the machine gives it: none
/// with no gh, no pull request or no answer in time, which the part of the changes shows as a
/// branch with no pull request.
async fn pulled(folder: &Path) -> Option<Pull> {
  let fields = "number,title,url,additions,deletions,statusCheckRollup";
  let mut command = Command::new("gh");
  command.current_dir(folder).args(["pr", "view", "--json", fields]);
  command.stdin(Stdio::null()).stderr(Stdio::null()).kill_on_drop(true);
  let out = timeout(BOUND, command.output()).await.ok()?.ok()?;
  let viewed: Viewed = serde_json::from_slice(&out.stdout).ok()?;
  let mut pull = Pull {
    number: viewed.number,
    title: viewed.title,
    url: viewed.url,
    added: viewed.additions,
    removed: viewed.deletions,
    failing: 0,
    pending: 0,
    passing: 0,
  };
  for check in &viewed.checks {
    let word = check.conclusion.as_deref().filter(|one| !one.is_empty()).or(check.state.as_deref());
    match word.unwrap_or_default() {
      "SUCCESS" | "NEUTRAL" | "SKIPPED" => pull.passing += 1,
      "FAILURE" | "ERROR" | "TIMED_OUT" | "CANCELLED" | "ACTION_REQUIRED" | "STARTUP_FAILURE" => {
        pull.failing += 1;
      }
      _ => pull.pending += 1,
    }
  }
  Some(pull)
}

/// The diff of one file of the checkout that holds a folder, by its path from its top.
async fn diff(folder: &Path, path: &str) -> Result<String, String> {
  let top = format!(":(top){path}");
  let tracked = git(folder, &["ls-files", "--error-unmatch", "--", &top]).await?.is_some();
  let diff = if tracked {
    git(folder, &["diff-index", "-p", "HEAD", "--", &top]).await?
  } else {
    let root = git(folder, &["rev-parse", "--show-toplevel"]).await?.unwrap_or_default();
    let file = Path::new(root.trim()).join(path).display().to_string();
    // A diff of no index says by its status 1 that the files differ, which is its answer here.
    git_any(folder, &["diff", "--no-index", "--", "/dev/null", &file]).await?
  };
  Ok(diff.unwrap_or_default())
}

/// What git writes for its arguments in a folder, or none when it fails, as in a folder that no
/// checkout holds. Why git did not run or did not answer in time is the error.
async fn git(folder: &Path, args: &[&str]) -> Result<Option<String>, String> {
  ran(folder, args, |code| code == 0).await
}

/// What git writes for its arguments in a folder when it ends with 0 or 1.
async fn git_any(folder: &Path, args: &[&str]) -> Result<Option<String>, String> {
  ran(folder, args, |code| code <= 1).await
}

async fn ran(
  folder: &Path,
  args: &[&str],
  fine: fn(i32) -> bool,
) -> Result<Option<String>, String> {
  let mut command = Command::new("git");
  command.arg("--no-optional-locks").arg("-c").arg(format!("core.bigFileThreshold={TEXT}"));
  command.arg("-C").arg(folder).args(args);
  command.stdin(Stdio::null()).kill_on_drop(true);
  let run = command.output();
  let out = match timeout(BOUND, run).await {
    Ok(Ok(out)) => out,
    Ok(Err(no)) => return Err(format!("git did not run: {no}")),
    Err(_) => return Err(format!("git did not answer in {} s", BOUND.as_secs())),
  };
  let done = out.status.code().is_some_and(fine);
  Ok(done.then(|| String::from_utf8_lossy(&out.stdout).into_owned()))
}

/// The branch and the files of a status of git in its form for programs, with `-z`: a head line
/// that starts with `## `, then each file as two letters of state, a blank and its path, and the
/// path that a renamed file had after it. The records of the sessions of furb stay out.
fn statused(status: &str) -> (Option<String>, Vec<Changed>) {
  let mut parts = status.split('\0').filter(|one| !one.is_empty());
  let mut branch = None;
  let mut files = Vec::new();
  while let Some(part) = parts.next() {
    if let Some(head) = part.strip_prefix("## ") {
      branch = branched(head);
      continue;
    }
    let (Some(code), Some(path)) = (part.get(..2), part.get(3..)) else { continue };
    // The records of the sessions of furb are no change of the project, nor of one deeper in the
    // checkout.
    if path.starts_with(".furb/sessions/") || path.contains("/.furb/sessions/") {
      continue;
    }
    let state = match code {
      "??" => Change::Untracked,
      _ if code.contains('R') => {
        // The path that the file had before comes next.
        parts.next();
        Change::Renamed
      }
      _ if code.contains('A') => Change::Added,
      _ if code.contains('D') => Change::Deleted,
      _ => Change::Modified,
    };
    files.push(Changed { path: path.to_owned(), added: 0, removed: 0, state });
  }
  (branch, files)
}

/// The branch of the head line of a status: `main...origin/main [ahead 1]`, `No commits yet on
/// main`, or none for a head that names no branch.
fn branched(head: &str) -> Option<String> {
  let head = head.strip_prefix("No commits yet on ").unwrap_or(head);
  if head.starts_with("HEAD (no branch)") {
    return None;
  }
  let name = head.split("...").next()?.split_whitespace().next()?;
  Some(name.to_owned())
}

/// The lines that each file adds and removes, from the counts of git with `-z`: a binary file
/// counts none, and a renamed file names its new path last.
fn counted(counts: &str) -> Vec<(String, u32, u32)> {
  let mut parts = counts.split('\0');
  let mut all = Vec::new();
  while let Some(part) = parts.next() {
    let mut fields = part.splitn(3, '\t');
    let (Some(added), Some(removed), Some(path)) = (fields.next(), fields.next(), fields.next())
    else {
      continue;
    };
    let path = if path.is_empty() {
      parts.next();
      parts.next().unwrap_or_default()
    } else {
      path
    };
    let count = |one: &str| one.parse().unwrap_or_default();
    all.push((path.to_owned(), count(added), count(removed)));
  }
  all
}

/// The files with the lines of each one that git does not track yet, all of them added, read one
/// at a time on a thread that may block. A file that the read does not reach in [`BOUND`] counts
/// none, as one that cannot be read, so a slow disk or a folder of many files holds back neither
/// the names of the files nor the thread.
async fn added(top: PathBuf, mut files: Vec<Changed>) -> Result<Vec<Changed>, String> {
  let read = move || {
    let began = Instant::now();
    let untracked = files.iter_mut().filter(|one| one.state == Change::Untracked);
    for one in untracked.take_while(|_| began.elapsed() < BOUND) {
      one.added = lines(&top.join(&one.path)).unwrap_or_default();
    }
    files
  };
  spawn_blocking(read).await.map_err(|no| format!("the files were not read: {no}"))
}

/// The lines of a file, counted through the one small buffer of its reader, however large the file
/// and each of its lines are: none for a file past [`TEXT`], for a binary one, which git knows by a
/// zero byte near its start, and for one that cannot be read.
fn lines(file: &Path) -> Option<u32> {
  fs::metadata(file).ok().filter(|one| one.is_file() && one.len() <= TEXT)?;
  // A file that grows under the read, as a log, gives no more than the bound.
  let mut text = BufReader::new(File::open(file).ok()?.take(TEXT));
  if text.fill_buf().ok()?.contains(&0) {
    return None;
  }
  let mut count = 0;
  while text.skip_until(b'\n').ok()? > 0 {
    count += 1;
  }
  Some(count)
}
