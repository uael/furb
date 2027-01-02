//! The files of a session on another machine of its person. All that stands in the repository of who asks goes there as one commit, and what
//! was done with it comes back as one. Git brings only what is missing, over the link of furb, and nobody merges anything by itself.
//!
//! In both repositories the names below `refs/furb` hold these commits, each with the id of the session there: `to` what went, and there
//! `in` what came and `out` what it gives back. What came back stands under the name of its session, as `refs/furb/judge@box`.

use crate::{core::fleet::grown, kits::runs_on, note, now, pool::held, settings::text, site::{Info, Site, shared, top, trash}, stand::SETUP, tidy::inside, wall::real};
use furb_machine::{At as _, Fault, GIT, Result, files::{digest, replace, there}};
use furb_protocol::{Git, Line, Origin, What, key};
use serde_json::{Value, json};
use std::{borrow::Cow, fs::{self, File}, io::Read as _, mem, path::{Path, PathBuf}, process::{Command, Stdio}, time::{Duration, UNIX_EPOCH}};

/// Whether furb made this worktree for new sessions, by the one place where such stand.
pub(crate) fn made(info: &Info) -> bool { info.tree.parent().is_some_and(|all| !info.project.is_empty() && all.ends_with(Path::new("trees").join(&info.project))) }

/// The file beside such a worktree that holds its name: the session that sets it up in its first line, and the branch of one that was taken away in the next.
fn claim(tree: &Path) -> PathBuf { tree.with_file_name(format!(".{}", name(tree))) }

fn branch(tree: &Path) -> String { format!("furb/{}", name(tree)) }

/// Where the last commit of a worktree stays that was taken away.
fn last(tree: &Path) -> String { format!("refs/furb/was/{}", name(tree)) }

fn name(tree: &Path) -> Cow<'_, str> { tree.file_name().unwrap_or_default().to_string_lossy() }

const DAY: Duration = Duration::from_hours(24);
/// A first commit of a large repository can take long on a slow link.
const MOST: Duration = Duration::from_hours(1);

/// A repository, with the wall in which each git of it runs here: a filter in its settings can be of an agent.
struct Tree<'a> { site: &'a Site, at: PathBuf, wall: Vec<String> }

impl Tree<'_> {
  fn does(&self, env: &[(&str, &str)], words: &[&str]) -> Result<String> { self.within(MOST, Stdio::null(), env, words) }

  fn within(&self, most: Duration, stdin: Stdio, env: &[(&str, &str)], words: &[&str]) -> Result<String> {
    let own = ["AUTHOR", "COMMITTER"].map(|who| [(format!("GIT_{who}_NAME"), "furb"), (format!("GIT_{who}_EMAIL"), "furb@localhost")]);
    let mut git = Command::new("/usr/bin/env");
    git.args(&self.wall).args(GIT).arg("-C").arg(&self.at).args(words).env("PATH", self.site.path()).envs(own.into_iter().flatten()).envs(env.iter().copied());
    runs_on(git.stdin(stdin), "", most).map(|out| out.trim().to_owned())
  }

  fn finds(&self, words: &[&str]) -> String { self.does(&[], words).unwrap_or_default() }

  fn commit(&self, name: &str) -> String { self.finds(&["rev-parse", "-q", "--verify", &format!("{name}^{{commit}}")]) }

  /// Lays out a worktree, which holds the lock `alone` until all its files stand. What a kill left of one goes first, with the mark by which git keeps it.
  fn lays(&self, alone: &File, place: &Path, words: &[&str]) -> Result<()> {
    there(fs::remove_dir_all(place)).at(place)?;
    self.finds(&["worktree", "unlock", &place.to_string_lossy()]);
    self.does(&[], &["worktree", "prune"])?;
    self.within(MOST, alone.try_clone()?.into(), &[], &[&["worktree", "add", "-q"], words].concat()).map(drop)
  }

  /// What a list of sessions says of it. No other git has to wait for this one, and none begins in a submodule, which has settings of its own.
  fn says(&self) -> Option<Git> {
    let asks = |words: &[&str]| self.within(Duration::from_secs(5), Stdio::null(), &[("GIT_OPTIONAL_LOCKS", "0")], words).ok();
    let all = asks(&["status", "--porcelain=v2", "--branch", "-z", "--no-renames", "--untracked-files=all", "--ignore-submodules=dirty"])?;
    let head = |name: &str| all.split('\0').find_map(|line| line.strip_prefix("# branch.")?.strip_prefix(name)).unwrap_or_default();
    let branch = Some(head("head ")).filter(|name| *name != "(detached)").unwrap_or_else(|| head("oid ").get(..7).unwrap_or_default()).to_owned();
    // No diff counts a file that git does not know, and there can be many.
    let added = all.split('\0').filter_map(|line| lines(&self.at.join(line.strip_prefix("? ")?))).take(500).sum();
    let files = all.split('\0').map(|line| u64::from(!line.is_empty() && !line.starts_with('#'))).sum();
    let mut git = Git { branch, files, added, gone: 0, upstream: !head("upstream ").is_empty() };
    // With no commit yet there is nothing to compare with, and a file that is no text has no lines.
    for line in asks(&["diff", "--numstat", "--no-ext-diff", "--no-textconv", "--ignore-submodules=dirty", "HEAD"]).unwrap_or_default().lines() {
      let mut counts = line.split('\t').map(|part| part.parse().unwrap_or(0));
      git.added += counts.next().unwrap_or(0);
      git.gone += counts.next().unwrap_or(0);
    }
    Some(git)
  }

  /// The commit of all that stands here, for one that has `was` already. Nothing that its person sees changes: no index, no branch.
  fn stands(&self, was: &str) -> Result<String> {
    let folder = PathBuf::from(self.does(&[], &["rev-parse", "--absolute-git-dir"])?);
    let index = folder.join(format!("furb-{}", key()));
    // With the one that stands there git reads only the files that changed since.
    there(fs::copy(folder.join("index"), &index)).at(&index)?;
    let own = index.to_string_lossy();
    let tree = self.does(&[("GIT_INDEX_FILE", &own)], &["add", "-A"]).and_then(|_| self.does(&[("GIT_INDEX_FILE", &own)], &["write-tree"]));
    there(fs::remove_file(&index)).at(&index)?;
    let (tree, head, was) = (tree?, self.commit("HEAD"), Some(was).filter(|was| !was.is_empty()).map_or_default(|was| self.commit(was)));
    let same = |one: &str| !one.is_empty() && self.finds(&["rev-parse", &format!("{one}^{{tree}}")]) == tree;
    if let Some(one) = [&was, &head].into_iter().find(|one| same(one)).filter(|one| was.is_empty() || **one == was) {
      return Ok(one.clone());
    }
    // The same files give the same commit, by the time of what they stand on.
    let at = format!("@{} +0000", Some(self.finds(&["show", "-s", "--format=%ct", "HEAD"])).filter(|at| !at.is_empty()).unwrap_or_else(|| "0".to_owned()));
    let on: Vec<&str> = [&head, &was].into_iter().filter(|one| !one.is_empty()).flat_map(|one| ["-p", one]).collect();
    self.does(&[("GIT_AUTHOR_DATE", &at), ("GIT_COMMITTER_DATE", &at)], &[&["commit-tree", "-m", "The files as they stand", &tree], &*on].concat())
  }

  /// Brings all that stands here to a session there, and gives its commit.
  fn goes(&self, at: &str, id: &str, top: &str) -> Result<String> {
    let to = format!("refs/furb/to/{id}");
    let (was, commit) = (self.commit(&to), self.stands(&to)?);
    if commit != was {
      self.far(at, top, &["push", "-q", "--no-verify", "--force"], &format!("{commit}:refs/furb/in/{id}"))?;
      self.does(&[], &["update-ref", &to, &commit])?;
    }
    Ok(commit)
  }

  /// Speaks with the repository of the same folder on another machine.
  fn far(&self, at: &str, there: &str, words: &[&str], refs: &str) -> Result<()> {
    let program = self.site.program()?;
    let ssh = format!("'{}' carries", program.to_string_lossy().replace('\'', "'\\''"));
    let home = self.site.home.0.to_string_lossy();
    // No wall: it goes through the door of the person, and nothing here reads a filter.
    let free = Tree { site: self.site, at: self.at.clone(), wall: Vec::new() };
    let env = [("GIT_SSH_COMMAND", &*ssh), ("GIT_SSH_VARIANT", "simple"), ("GIT_TERMINAL_PROMPT", "0"), ("FURB_HOME", &home)];
    // What git says behind a link that ended helps nobody.
    let why = |Fault(why): Fault| Fault(why.lines().find_map(|line| line.strip_prefix("furb: ")).map_or_else(|| why.clone(), str::to_owned));
    let to = format!("{at}:{there}");
    let tries = || free.does(&env, &[words, &[&to, refs]].concat());
    // The git of a daemon that was killed goes on, and the same one of the next fails as that arrives. A second try finds what is there.
    // Where no machine answers, which furb itself says, it would wait again for nothing.
    tries().or_else(|Fault(why)| if why.lines().any(|line| line.starts_with("furb: ")) { Err(Fault(why)) } else { tries() }).map(drop).map_err(why)
  }
}

/// Whether all files of a worktree stand. Until then git keeps a mark.
fn whole(tree: &Path) -> bool {
  let mark = |link: String| fs::read_to_string(Path::new(link.strip_prefix("gitdir: ")?.trim()).join("locked")).ok();
  tree.exists() && fs::read_to_string(tree.join(".git")).ok().and_then(mark).is_none_or(|why| why.trim() != "initializing")
}

/// Where the files of a folder go on another machine: to the same repository there, and those of a clone to the one here from which it came.
fn home(tree: &Tree, folder: &Path) -> PathBuf {
  let from = PathBuf::from(tree.finds(&["config", "--get", "remote.origin.url"]));
  shared(if from.is_absolute() && from.join(".git").exists() { &from } else { folder })
}

/// How many lines its first MB has.
fn lines(path: &Path) -> Option<u64> {
  let mut first = Vec::new();
  path.symlink_metadata().ok().filter(fs::Metadata::is_file)?;
  File::open(path).ok()?.take(1 << 20).read_to_end(&mut first).ok()?;
  Some(first.split_inclusive(|one| *one == b'\n').map(|_| 1).sum())
}

/// Whether no link carried it, in the words of `furb carries`, and not git refused it.
pub(crate) fn unreached(at: &str, why: &str) -> bool { ["no furb answers at", "the link to"].iter().any(|one| why.starts_with(&format!("{one} {at}"))) }

/// Stands in a folder that is new here until all files of another machine arrived in it, and names the commit of those that come.
pub(crate) const BEGAN: &str = ".git/furb-began";

impl Site {
  /// One worktree is made or taken away at a time. The git of a daemon that was killed goes on, and the next one waits here for its end.
  fn alone(&self) -> Result<File> {
    let at = self.home.0.join("trees.lock");
    let file = File::options().create(true).append(true).open(&at).at(&at)?;
    file.lock().at(&at)?;
    Ok(file)
  }

  fn repository(&self, info: &Info, more: &[&Path]) -> Option<Tree<'_>> {
    let at = top(&info.folder).to_owned();
    let lets = more.iter().fold(self.lets(&self.counts(info), false), |lets, place| lets.takes(place));
    at.join(".git").exists().then(|| Tree { site: self, wall: self.wall(info, &lets, ""), at })
  }

  pub(crate) fn git(&self, info: &Info) -> Option<Git> { self.repository(info, &[])?.says() }

  /// Brings the files of who says a line to another machine, and gives the line as it goes there, with their commit,
  /// or without them where `to` is another repository.
  pub(crate) fn sends(&self, at: &str, info: &Info, to: Option<&Path>, mut line: Line) -> Result<(Line, String)> {
    if let What::Begin { folder, origin, .. } = &mut line.what {
      let here = Info { folder: folder.clone(), ..info.clone() };
      let short = |path: &Path| self.roots().short(path);
      if let Some(tree) = self.repository(&here, &[]) {
        let his = info.id.is_empty() && line.by.is_empty();
        // One that lies in the worktree of a session is no folder of another machine: there it is the repository itself.
        let top = short(&if his { shared(folder) } else { home(&tree, folder) });
        let mut all = Origin { id: digest(line.key.as_bytes()).chars().take(16).collect(), top, url: tree.finds(&["config", "--get", "remote.origin.url"]), branch: tree.finds(&["symbolic-ref", "--short", "-q", "HEAD"]), head: tree.commit("HEAD"), commit: String::new(), his };
        all.commit = tree.goes(at, &all.id, &all.top)?;
        let rest = folder.strip_prefix(&tree.at).unwrap_or(Path::new("")).to_owned();
        *folder = Path::new(&all.top).join(rest);
        *origin = Some(all);
      } else {
        *folder = short(folder).into();
      }
      return Ok((line, String::new()));
    }
    let tree = self.repository(info, &[]);
    let home = tree.as_ref().map_or_default(|tree| home(tree, &info.folder));
    if to.is_some_and(|to| real(&home) != real(to)) {
      return Ok((line, String::new()));
    }
    let commit = tree.ok_or_else(|| Fault("your folder is no repository of git".to_owned()))?.goes(at, &line.session, &self.roots().short(&home))?;
    // Each question says it, since one of before can have been lost with its words.
    if let What::Ask { text, .. } = &mut line.what {
      *text = format!("{text}\n\nMy files as they stand now are the commit {commit:.12} in your repository: `git merge {commit:.12}` takes them.");
    }
    Ok((line, commit))
  }

  /// Makes the worktree of a session whose files came from another machine, whole also behind a kill.
  pub(crate) fn grows(&self, info: &mut Info, origin: &Origin) -> Result<()> {
    let (at, own) = (self.roots().real(".", &origin.top), self.folder(&info.id).join("tree"));
    let place = own.join(at.file_name().unwrap_or_default());
    let folder = place.join(self.roots().real(".", &info.folder.to_string_lossy()).strip_prefix(&at).unwrap_or(Path::new("")));
    let alone = self.alone()?;
    // A line that comes twice makes one.
    let mut made = held(&self.trees);
    if made.contains(&info.id) && (origin.his || place.join(".git").exists()) {
      info.folder = if origin.his { mem::take(&mut info.folder) } else { folder };
      return Ok(());
    }
    let tree = self.repository(&Info { folder: at.clone(), ..info.clone() }, &[&own]).ok_or_else(|| Fault(format!("the files of {} did not arrive", origin.top)))?;
    there(fs::remove_dir_all(&own)).at(&own)?;
    fs::create_dir_all(&own).at(&own)?;
    let mark = at.join(BEGAN);
    if mark.exists() || tree.commit("HEAD").is_empty() && fs::read_dir(&at).at(&at)?.count() == 1 {
      // A folder that is new here stands as it does there, for a person who opens it. While the mark stands a kill cut this. It names the commits
      // whose files can lie here by then, and these go before it names others: what is gone at its source by now would stay else.
      for before in there(fs::read_to_string(&mark)).at(&mark)?.unwrap_or_default().lines() {
        tree.does(&[], &["read-tree", "--reset", before])?;
        tree.does(&[], &["read-tree", "--reset", "-u", &tree.does(&[], &["hash-object", "-t", "tree", "/dev/null"])?])?;
      }
      replace(&mark, format!("{}\n{}", origin.commit, origin.head).as_bytes()).at(&mark)?;
      for (name, value) in [("remote.origin.url", &*origin.url), ("remote.origin.fetch", "+refs/heads/*:refs/remotes/origin/*")].into_iter().filter(|_| !origin.url.is_empty()) {
        tree.does(&[], &["config", "--replace-all", name, value])?;
      }
      let on = if origin.branch.is_empty() { vec!["--detach"] } else { vec!["-B", &*origin.branch] };
      if !origin.head.is_empty() {
        tree.does(&[], &[&["checkout", "-q", "--force"], &*on, &[&*origin.head]].concat())?;
      }
      if origin.his {
        tree.does(&[], &["read-tree", "--reset", "-u", &origin.commit])?;
        tree.does(&[], &["reset", "-q"])?;
        fs::create_dir_all(&info.folder).at(&info.folder)?;
        made.insert(info.id.clone());
        return fs::remove_file(&mark).at(&mark);
      }
      fs::remove_file(&mark).at(&mark)?;
    }
    for name in tree.finds(&["for-each-ref", "--format=%(refname)", "refs/furb/in", "refs/furb/out"]).lines().filter(|name| name.rsplit('/').next().is_some_and(|id| !self.folder(id).exists())) {
      tree.finds(&["update-ref", "-d", name]);
    }
    tree.does(&[], &["update-ref", &format!("refs/furb/in/{}", info.id), &origin.commit])?;
    tree.lays(&alone, &place, &["--detach", &place.to_string_lossy(), &origin.commit])?;
    made.insert(info.id.clone());
    info.folder = folder;
    // Git keeps no empty one.
    fs::create_dir_all(&info.folder).at(&info.folder)
  }

  /// Makes a new worktree of the repository of a session for it, whole also behind a kill, and moves the session there.
  pub(crate) fn branches(&self, info: &mut Info) -> Result<()> {
    let (from, project) = (top(&info.folder).to_owned(), self.project(&shared(&info.folder))?);
    let all = self.home.0.join("trees").join(project);
    let tree = self.repository(info, &[&all]).ok_or_else(|| Fault(format!("{} is no repository of git", from.display())))?;
    if tree.commit("HEAD").is_empty() {
      return Err(Fault(format!("{} has no commit yet, and a new folder begins from one. Commit something first", from.display())));
    }
    fs::create_dir_all(&all).at(&all)?;
    let alone = self.alone()?;
    // A line that comes again, also behind a kill, finds the name that it took. Nobody worked there yet, so what lies there goes.
    let his = inside(&all).into_iter().find(|one| fs::read_to_string(one).is_ok_and(|by| by == info.id));
    let place = if let Some(name) = his.as_deref().and_then(|one| one.file_name()?.to_str()?.strip_prefix('.')) { all.join(name) } else {
      let asked: String = info.name.chars().map(|sign| if sign.is_alphanumeric() || sign == '_' { sign } else { '-' }).take(40).collect();
      let asked = Some(asked.trim_matches('-')).filter(|name| !name.is_empty());
      let own = name(&shared(&from)).trim_start_matches('.').to_owned();
      let names = asked.map(str::to_owned).into_iter().chain((2..).map(|n| format!("{}-{n}", asked.unwrap_or(&own)))).map(|name| all.join(name));
      let free = |one: &PathBuf| !one.exists() && !claim(one).exists() && tree.commit(&format!("refs/heads/{}", branch(one))).is_empty();
      names.take(1000).find(free).ok_or_else(|| Fault("no name is free for a new folder".to_owned()))?
    };
    replace(&claim(&place), info.id.as_bytes()).at(&place)?;
    if let Err(why) = tree.lays(&alone, &place, &["-B", &branch(&place), &place.to_string_lossy(), "HEAD"]) {
      there(fs::remove_dir_all(&place)).at(&place)?;
      tree.finds(&["worktree", "prune"]);
      tree.finds(&["branch", "-D", &branch(&place)]);
      fs::remove_file(claim(&place)).at(&place)?;
      return Err(why);
    }
    self.trusts_as(&from, &fs::canonicalize(&place).at(&place)?)?;
    let folder = place.join(info.folder.strip_prefix(&from).unwrap_or(Path::new("")));
    // Git keeps no empty one.
    fs::create_dir_all(&folder).at(&folder)?;
    info.folder = fs::canonicalize(&folder).at(&folder)?;
    Ok(())
  }

  /// The program that sets up the worktree of a session, for the one that made it or brought it back, its key, and how a person reads it.
  pub(crate) fn sets_up(&self, info: &Info) -> Result<Option<(String, String, String)>> {
    if !made(info) {
      return Ok(None);
    }
    let (counts, claim) = (self.counts(info), claim(&info.tree));
    let command = counts.joined.get("worktree").as_str().unwrap_or_default().trim();
    let by = there(fs::read_to_string(&claim)).at(&claim)?.unwrap_or_default();
    if command.is_empty() || by.lines().next() != Some(&info.id) {
      return Ok(None);
    }
    // Each time that the folder is made the claim is new, and so is the key.
    let new = fs::metadata(&claim).and_then(|one| one.modified()).at(&claim)?.duration_since(UNIX_EPOCH).unwrap_or_default().as_nanos();
    // He can have begun below the top, where the script stands.
    let up = "../".repeat(info.folder.strip_prefix(&info.tree).map_or(0, |below| below.components().count()));
    let runs = if up.is_empty() { command.to_owned() } else { format!("cd {up} && {command}") };
    Ok(Some((format!("{}{SETUP}{new}", info.id), format!("await bash({}, timeout=3600)", json!(runs)), command.to_owned())))
  }

  /// Takes each worktree away that furb made for new sessions, where none worked for a day and all that was done stands elsewhere too.
  pub(crate) fn clears(&self) {
    for claim in inside(&self.home.0.join("trees")).iter().flat_map(|all| inside(all)).filter(|one| one.is_file()) {
      if let Err(Fault(why)) = self.clear(&claim) {
        note(&format!("{} could not be looked at: {why}", claim.display()));
      }
    }
  }

  fn clear(&self, claim: &Path) -> Result<()> {
    let _alone = self.alone()?;
    let Some(place) = claim.file_name().and_then(|name| name.to_str()?.strip_prefix('.')).map(|name| claim.with_file_name(name)).filter(|place| place.exists()) else { return Ok(()) };
    let place = fs::canonicalize(&place).at(&place)?;
    let old = fs::metadata(claim).and_then(|one| one.modified()).at(claim)?.elapsed().is_ok_and(|since| since > DAY);
    if !old || self.all()?.iter().any(|(info, stand, _)| info.tree == place && !(info.ended && stand.rested() && now() - stand.at > DAY.as_secs_f64())) {
      return Ok(());
    }
    let project = name(claim.parent().unwrap_or(claim)).into_owned();
    let Some(tree) = self.repository(&Info { folder: place.clone(), project, ..Info::default() }, &[]) else { return Ok(()) };
    let on = tree.finds(&["symbolic-ref", "--short", "-q", "HEAD"]);
    let mut alone = vec!["rev-list", "-1", "HEAD", "--not"];
    let but = format!("--exclude={on}");
    alone.extend((!on.is_empty()).then_some(&*but).into_iter().chain(["--branches", "--remotes", "--tags"]));
    if !tree.does(&[], &["status", "--porcelain", "--untracked-files=all"])?.is_empty() || !tree.does(&[], &alone)?.is_empty() {
      return Ok(());
    }
    tree.does(&[], &["update-ref", &last(&place), "HEAD"])?;
    replace(claim, format!("\n{on}").as_bytes()).at(claim)?;
    let git = PathBuf::from(tree.does(&[], &["rev-parse", "--path-format=absolute", "--git-common-dir"])?);
    trash(&place)?;
    // Until then git holds its branch for checked out.
    Tree { at: git, ..tree }.does(&[], &["worktree", "prune"]).map(drop)
  }

  /// The commit of all that stands in the folder of a session here, and the one that its files came from.
  pub(crate) fn gives(&self, info: &Info) -> Result<Value> {
    let tree = self.repository(info, &[]).ok_or_else(|| Fault("its folder is no repository of git".to_owned()))?;
    let (commit, came) = (tree.stands("")?, format!("refs/furb/in/{}", info.id));
    tree.does(&[], &["update-ref", &format!("refs/furb/out/{}", info.id), &commit])?;
    let base = Some(tree.finds(&["merge-base", &came, &commit])).filter(|base| !base.is_empty()).unwrap_or_else(|| tree.commit(&came));
    Ok(json!({"commit": commit, "base": base}))
  }

  /// Brings what a session on another machine gave back, and says how to take it.
  pub(crate) fn fetches(&self, at: &str, info: &Info, name: &str, value: &Value) -> Result<String> {
    let [commit, base] = ["commit", "base"].map(|key| text(value, key));
    let tree = self.repository(info, &[]).ok_or_else(|| Fault("your folder is no repository of git".to_owned()))?;
    let here = format!("refs/furb/{}", name.replace(|sign: char| !sign.is_alphanumeric() && !"-_@".contains(sign), "-"));
    tree.far(at, &self.roots().short(&home(&tree, &info.folder)), &["fetch", "-q", "--no-tags", "--no-write-fetch-head", "--no-recurse-submodules", "--force"], &format!("{commit}:{here}"))?;
    let files = tree.finds(&["diff", "--name-only", &base, &commit]);
    let many = files.lines().count();
    let some = files.lines().take(5).collect::<Vec<_>>().join(", ");
    Ok(format!("{name} changed {many} file{} there: {some}{}. They came as the commit {commit:.12}, and nothing is merged. In the top folder `git diff --binary {base:.12} {commit:.12} | git apply` takes them", if many == 1 { "" } else { "s" }, if many > 5 { " .." } else { "" }))
  }

  /// Takes the worktree of a session that is over away, and keeps all that stood there as a commit.
  pub(crate) fn fells(&self, info: &Info) -> Result<()> {
    if !grown(&info.id, &info.tree) {
      return Ok(());
    }
    // Under another name first, so a kill leaves no half of it that a start takes for the whole.
    let gone = info.tree.with_added_extension("gone");
    there(fs::remove_dir_all(&gone)).at(&gone)?;
    if !info.tree.exists() {
      return Ok(());
    }
    self.gives(info)?;
    fs::rename(&info.tree, &gone).and_then(|()| fs::remove_dir_all(&gone)).at(&gone)
  }

  /// Brings that worktree back as its session opens again.
  pub(crate) fn stands_again(&self, info: &Info) -> Result<()> {
    let own = if made(info) { info.tree.with_file_name("") } else { self.folder(&info.id).join("tree") };
    if !made(info) && !grown(&info.id, &info.tree) || whole(&info.tree) {
      return Ok(());
    }
    let at = self.index().projects()?.remove(&info.project).unwrap_or_default();
    let tree = self.repository(&Info { folder: at.clone(), ..info.clone() }, &[&own]).ok_or_else(|| Fault(format!("the repository {} is gone, and the files of this session stood in it", at.display())))?;
    let alone = self.alone()?;
    // Another session can have brought it back meanwhile.
    if whole(&info.tree) {
      return Ok(());
    }
    let place = info.tree.to_string_lossy();
    if !made(info) {
      return tree.lays(&alone, &info.tree, &["--detach", &place, &format!("refs/furb/out/{}", info.id)]);
    }
    let claim = claim(&info.tree);
    let on = there(fs::read_to_string(&claim)).at(&claim)?.and_then(|text| Some(text.split_once('\n')?.1.to_owned())).unwrap_or_else(|| branch(&info.tree));
    // It says who sets the folder up before that stands, so a kill between the two leaves none without.
    replace(&claim, format!("{}\n{on}", info.id).as_bytes()).at(&claim)?;
    // Its branch can be gone by now, or stand in another folder.
    let back = if on.is_empty() { Err(Fault(String::new())) } else { tree.lays(&alone, &info.tree, &[&place, &on]) };
    back.or_else(|_| tree.lays(&alone, &info.tree, &["--detach", &place, &last(&info.tree)]))
  }
}
