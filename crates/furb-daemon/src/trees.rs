//! The files of a session on another machine of its person. All that stands in the repository of who asks goes there as one commit, and what
//! was done with it comes back as one. Git brings only what is missing, over the link of furb, and nobody merges anything by itself.
//!
//! In both repositories the names below `refs/furb` hold these commits, each with the id of the session there: `to` what went, and there
//! `in` what came and `out` what it gives back. What came back stands under the name of its session, as `refs/furb/judge@box`.

use crate::{core::fleet::grown, kits::runs, pool::held, settings::text, site::{Info, Site, shared, top}, wall::real};
use furb_machine::{At as _, Fault, GIT, Result, files::{digest, replace, there}};
use furb_protocol::{Git, Line, Origin, What, key};
use serde_json::{Value, json};
use std::{fs, io::Read as _, mem, path::{Path, PathBuf}, process::Command, time::Duration};

/// A first commit of a large repository can take long on a slow link.
const MOST: Duration = Duration::from_hours(1);

/// A repository, with the wall in which each git of it runs here: a filter in its settings can be of an agent.
struct Tree<'a> { site: &'a Site, at: PathBuf, wall: Vec<String> }

impl Tree<'_> {
  fn does(&self, env: &[(&str, &str)], words: &[&str]) -> Result<String> { self.within(MOST, env, words) }

  fn within(&self, most: Duration, env: &[(&str, &str)], words: &[&str]) -> Result<String> {
    let own = ["AUTHOR", "COMMITTER"].map(|who| [(format!("GIT_{who}_NAME"), "furb"), (format!("GIT_{who}_EMAIL"), "furb@localhost")]);
    let mut git = Command::new("/usr/bin/env");
    git.args(&self.wall).args(GIT).arg("-C").arg(&self.at).args(words).env("PATH", self.site.path()).envs(own.into_iter().flatten()).envs(env.iter().copied());
    runs(&mut git, "", most).map(|out| out.trim().to_owned())
  }

  fn finds(&self, words: &[&str]) -> String { self.does(&[], words).unwrap_or_default() }

  fn commit(&self, name: &str) -> String { self.finds(&["rev-parse", "-q", "--verify", &format!("{name}^{{commit}}")]) }

  /// What a list of sessions says of it. No other git has to wait for this one, and none begins in a submodule, which has settings of its own.
  fn says(&self) -> Option<Git> {
    let asks = |words: &[&str]| self.within(Duration::from_secs(5), &[("GIT_OPTIONAL_LOCKS", "0")], words).ok();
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

/// Where the files of a folder go on another machine: to the same repository there, and those of a clone to the one here from which it came.
fn home(tree: &Tree, folder: &Path) -> PathBuf {
  let from = PathBuf::from(tree.finds(&["config", "--get", "remote.origin.url"]));
  shared(if from.is_absolute() && from.join(".git").exists() { &from } else { folder })
}

/// How many lines its first MB has.
fn lines(path: &Path) -> Option<u64> {
  let mut first = Vec::new();
  path.symlink_metadata().ok().filter(fs::Metadata::is_file)?;
  fs::File::open(path).ok()?.take(1 << 20).read_to_end(&mut first).ok()?;
  Some(first.split_inclusive(|one| *one == b'\n').map(|_| 1).sum())
}

/// Whether no link carried it, in the words of `furb carries`, and not git refused it.
pub(crate) fn unreached(at: &str, why: &str) -> bool { ["no furb answers at", "the link to"].iter().any(|one| why.starts_with(&format!("{one} {at}"))) }

/// Stands in a folder that is new here until all files of another machine arrived in it, and names the commit of those that come.
pub(crate) const BEGAN: &str = ".git/furb-began";

impl Site {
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
    // One worktree is made at a time, since each one looks at those that are gone. A line that comes twice makes one.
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
    tree.does(&[], &["worktree", "prune"])?;
    for name in tree.finds(&["for-each-ref", "--format=%(refname)", "refs/furb/in", "refs/furb/out"]).lines().filter(|name| name.rsplit('/').next().is_some_and(|id| !self.folder(id).exists())) {
      tree.finds(&["update-ref", "-d", name]);
    }
    tree.does(&[], &["update-ref", &format!("refs/furb/in/{}", info.id), &origin.commit])?;
    tree.does(&[], &["worktree", "add", "-q", "--detach", &place.to_string_lossy(), &origin.commit])?;
    made.insert(info.id.clone());
    info.folder = folder;
    // Git keeps no empty one.
    fs::create_dir_all(&info.folder).at(&info.folder)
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
    let own = self.folder(&info.id).join("tree");
    if !grown(&info.id, &info.tree) || info.tree.exists() {
      return Ok(());
    }
    let at = self.index().projects()?.remove(&info.project).unwrap_or_default();
    let tree = self.repository(&Info { folder: at.clone(), ..info.clone() }, &[&own]).ok_or_else(|| Fault(format!("the repository {} is gone, and the files of this session stood in it", at.display())))?;
    let _alone = held(&self.trees);
    tree.does(&[], &["worktree", "prune"])?;
    tree.does(&[], &["worktree", "add", "-q", "--detach", &info.tree.to_string_lossy(), &format!("refs/furb/out/{}", info.id)]).map(drop)
  }
}
