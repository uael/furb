//! Where an agent may write: the places of the setting `outside`, the wall of macOS round each command, and what that held back.

use crate::{core::is_id, kits::runs, now, settings::text, site::{Counts, Info, Site, shared, top}};
use furb_log::Log;
use furb_machine::{Fault, Result};
use serde_json::{Value, json};
use std::{collections::BTreeSet, fs, mem, path::{Path, PathBuf}, process::Command, sync::atomic::Ordering, time::Duration};

/// What one command, or one write of an agent, may change.
#[derive(Clone)]
pub(crate) struct Lets {
  home: PathBuf,
  /// Whether that is all but the home as a whole: a person asked for it himself, or the setting holds `/`.
  all: bool,
  /// By their real names. One that ends with `*` takes along all that begins so.
  places: Vec<String>,
  /// The files that say how far all this goes, also in a place that is let in.
  says: [PathBuf; 2],
  programs: Vec<PathBuf>,
}

/// The real name of a path, also of one that is not there yet.
pub(crate) fn real(path: &Path) -> PathBuf { path.ancestors().find_map(|one| Some(fs::canonicalize(one).ok()?.join(path.strip_prefix(one).ok()?))).unwrap_or_else(|| path.to_owned()).components().collect() }

impl Site {
  pub(crate) fn lets(&self, counts: &Counts, his: bool) -> Lets {
    let info = &counts.info;
    let (at, project, private, own) = (self.roots(), shared(&info.folder), self.private(&info.project), self.folder(&info.id));
    let said = counts.outside();
    let here = said.iter().filter(|one| one["project"].as_str().is_none_or(|of| at.real(".", of) == project));
    let (places, programs): (Vec<_>, Vec<_>) = here.filter_map(|one| one["what"].as_str()).partition(|what| what.contains(['/', '~']));
    let path = self.path();
    let finds = |name: &str| path.split(':').map(|one| Path::new(one).join(name)).find(|one| one.exists());
    let holds = |place: &str| {
      let place = real(&at.real(".", place));
      // A program writes a file by one beside it, whose name begins so too.
      format!("{}{}", place.display(), if place.is_file() { "*" } else { "" })
    };
    let parent = is_id(&info.by).then(|| self.folder(&info.by).join("tmp"));
    let mut all: Vec<String> = [own.join("tmp"), own.join("kits"), private.clone(), project.join(".git")].iter().chain(&parent).map(|one| real(one).display().to_string()).collect();
    all.extend(["/dev", "/tmp", "/var/tmp", "/var/folders"].iter().filter(|one| !at.home.starts_with(real(Path::new(one)))).chain(&places).map(|one| holds(one)));
    all.extend(Some(real(top(&info.folder))).filter(|one| !at.home.starts_with(one) && !real(&at.kept).starts_with(one)).map(|one| one.display().to_string()));
    let programs = programs.into_iter().filter_map(finds).chain(self.program()).filter_map(|one| fs::canonicalize(one).ok()).collect();
    Lets { all: his || places.contains(&"/"), places: all, says: [self.home.0.join("furb.toml"), private.join("furb.toml")].map(|one| real(&one)), programs, home: at.home }
  }

  /// The environment of a program of a kit, and the wall that goes before it when its agent made that kit, which can be gone, or one of
  /// which `said` names a file. Any other runs free, with no program of such a kit, and gets the wall as `FURB_WALL` when it `tells`.
  pub(crate) fn behind(&self, counts: &Counts, kit: &str, said: &str, mut lets: Lets, mark: &str, tells: bool) -> (Vec<String>, Vec<(String, String)>) {
    let made = counts.kit(kit).is_err() || counts.homemade(kit) || counts.kits.iter().any(|(name, (folder, _))| counts.homemade(name) && said.contains(&*folder.to_string_lossy()));
    lets.places.extend((made && self.counts(&Info { id: "-".to_owned(), ..counts.info.clone() }).kit(kit).is_ok_and(|(_, one)| one.pointer("/provider/program").is_some())).then(|| real(&self.home.0.join(kit)).display().to_string())); // so a copy of his provider finds his sign-ins
    let (mut wall, mut env) = (if made || tells { self.wall(&counts.info, &lets, mark) } else { Vec::new() }, self.env(counts, made));
    if !made {
      env.extend(mem::take(&mut wall).pop().map(|text| ("FURB_WALL".to_owned(), text)));
    }
    (wall, env)
  }

  /// What goes before a command so it changes only what it may: none on Linux, in a wall or in the home. With no mark nobody hears it.
  pub(crate) fn wall(&self, info: &Info, lets: &Lets, mark: &str) -> Vec<String> {
    let wall = lets.wall(mark);
    let stands = || runs(Command::new("/usr/bin/env").args(&wall).arg("/usr/bin/true"), "", Duration::from_secs(10)).map(|_| self.walls.store(true, Ordering::Relaxed));
    if lets.all && lets.home.starts_with(&info.folder) {
      return Vec::new();
    }
    match if self.walls.load(Ordering::Relaxed) { Ok(()) } else { stands() } {
      Err(_) if lets.all => {}
      // Who set it himself hears that it does not hold, and for the default the setting says so.
      // Whatever else goes wrong, as on a full machine, no command goes without its wall.
      Err(why) if !cfg!(target_os = "macos") || why.0.contains("sandbox_apply") => if !mark.is_empty() && self.counts(info).joined.keys.contains_key("outside") { self.tells("outside", false, "Commands of agents can write anywhere here. furb limits them only on a Mac, and not inside of another sandbox. What it writes for an agent itself stays limited".to_owned(), why.0) },
      _ => return wall,
    }
    Vec::new()
  }

  /// The setting `outside` with what an agent adds in place of `/`: its owner said yes to it, or to several, in the answer it names.
  /// Or without what the agent `who` got so, here or everywhere, once it is `gone`: that needs no yes, and nothing else goes by its word.
  pub(crate) fn lent(&self, info: &Info, who: &str, new: &Value) -> Result<Value> {
    let [what, why, by] = ["what", "why", "by"].map(|key| text(new, key));
    let (at, mut all) = (self.roots(), self.counts(info).outside());
    let project = at.short(&shared(&info.folder));
    if new["gone"] == true {
      // A row of before bears the name alone.
      let own = |one: &Value| one["by"].as_str().map_or_else(|| text(one, "why").ends_with(&format!(", by {}", info.name)), |by| by == who);
      let gone = all.extract_if(.., |one| one["what"] == what && own(one) && ["", &*project].contains(&&*text(one, "project"))).count();
      return if gone > 0 { Ok(all.into()) } else { Err(Fault(format!("{what} is nothing that {} let you into, so only he can take it away, in /config", self.owner))) };
    }
    let answer = Log::reads(&self.folder(&info.id).join("log"))?.end(&by)?.filter(|one| one.key.as_ref().is_some_and(|key| key.starts_with(&format!("{} ", self.owner))));
    let said = answer.map_or_default(|one| json!(one.said).to_string());
    let has = |of| said.split(['"', ',']).any(|one| one.trim() == format!("{what} {of}"));
    let here = has("in this project");
    if !here && !has("everywhere") {
      return Err(Fault(format!("only {} lets something in. {}", self.owner, asks(if what.is_empty() { "~/notes" } else { &what }))));
    }
    if what.contains(['/', '~']) && format!("{}/", at.home.display()).starts_with(&*real(&at.real(".", what.trim_end_matches('*'))).to_string_lossy()) {
      return Err(Fault(format!("{what} holds his whole home: name the folder in it that you need")));
    }
    all.retain(|one| one["what"] != "/");
    all.push(json!({"what": what, "why": format!("{why}, by {}", info.name), "by": who, "project": here.then_some(project)}));
    Ok(all.into())
  }
}

fn asks(what: &str) -> String {
  format!("Go on in $TMPDIR or without it. If you need it, ask him once, with the smallest folder or the program that serves: a = ask(typing.Literal[\"{what} in this project\", \"{what} everywhere\", \"no\"], \"why you need it\", \"@people\"), and after his yes: await call(\"furb\", {{\"do\": \"set\", \"name\": \"outside\", \"place\": \"person\", \"value\": {{\"what\": \"{what}\", \"why\": \"..\", \"by\": a.id}}}}). Once you need it no more, give it back by the value {{\"what\": \"{what}\", \"gone\": True}}")
}

impl Lets {
  /// With one more place, which furb makes for a session.
  pub(crate) fn takes(mut self, place: &Path) -> Self {
    self.places.push(real(place).display().to_string());
    self
  }

  /// Why an agent may not write there.
  pub(crate) fn refuses(&self, path: &Path, name: &str) -> Option<String> {
    let real = real(path);
    let within = |one: &String| one.strip_suffix('*').map_or_else(|| real.starts_with(one), |all| real.to_string_lossy().starts_with(all));
    let takes = self.all || self.places.iter().any(within) && !self.says.contains(&real) && !real.iter().any(|one| one == "..");
    (!takes).then(|| format!("{name} lies outside of your project, so nothing is written. {}", asks(&real.parent().filter(|one| !self.home.starts_with(one)).unwrap_or(&real).display().to_string().replacen(&*self.home.to_string_lossy(), "~", 1))))
  }

  /// A wall of macOS. In it nothing lists the home of a person or takes it away, so what deletes all stops at once, a `git clean` too.
  /// Where not all may change, only the places do, and nothing asks another program to do it: by a socket, by an event or by the system.
  /// Out of it goes what has a wall of its own, as a plugin of Swift, what is let in, what only looks but is root, and `ls` for the home:
  /// by its name alone only from where no agent writes, or a copy of `env` with that name does all. Each other wall is refused in a row
  /// of the log that can bear no mark, so the start of what makes one bears it. Who hides it does without.
  fn wall(&self, mark: &str) -> Vec<String> {
    let (says, home) = (format!("(with message {})", json!(mark)), json!(self.home));
    let places: Vec<String> = self.places.iter().map(|one| one.strip_suffix('*').map_or_else(|| format!("(subpath {})", json!(one)), |all| format!("(prefix {})", json!(all)))).collect();
    // Who moves a folder away writes the file in it there.
    let above: Vec<_> = self.says.iter().flat_map(|one| one.ancestors().skip(1)).map(Path::to_owned).collect();
    let [files, programs, above] = [&self.says[..], &self.programs, &above].map(|all| all.iter().map(|one| json!(one).to_string()).collect::<Vec<_>>().join(" "));
    let own = if self.all {
      r#"(allow process-exec (regex #"\.app/Contents/([FH]|MacOS/[^P])" #"/chrome-headless-shell$" #"/(ls|ps|sudo|top|crontab|at|su|login|sandbox-exec|open|launchctl|log|tmux|screen|furb)$") (with no-sandbox))"#.to_owned()
    } else {
      format!(
        r#"(deny file-write* lsopen appleevent-send job-creation user-preference-write {says})(deny process-exec (regex #"/bin/(sudo|su|login|crontab|at)$") {says})(deny network-outbound (remote unix-socket) {says})
(allow file-write* {})(allow file-write-create (subpath {}))(deny file-write* (literal {files}) {says})(deny file-write-unlink (literal {above}) {says})
(allow network-outbound (remote unix-socket {}))(deny network-outbound (remote unix-socket (path-regex #"^/private/(var/folders|(var/)?tmp/(.*/)?(tmux-|uscreens|zellij|kitty))")) {says})
(allow network-outbound (remote unix-socket (path-regex #"/(mDNSResponder|syslog|Listeners|[^/]*agent[^/]*)$")))
(allow process-exec (regex #"^/usr/bin/sandbox-exec$" #"/chrome-headless-shell$" #"\.app/Contents/Frameworks/.* Helper") (with report) {says})
(allow process-exec (literal {programs}) (regex #"^/(usr/)?bin/(ls|ps|top|log)$" #"^/Applications/(Google Chrome|Chromium|Microsoft Edge|Brave Browser|Vivaldi)[^/]*\.app/Contents/Frameworks/.* Helper") (require-all (literal "/usr/bin/sandbox-exec") (process-path-regex #"^/(usr|Library|Applications)/.*/(swift-(frontend|package)|xcodebuild)$")) (with no-sandbox))"#,
        places.concat(), json!(self.home.join(".Trash")), places.join(") (remote unix-socket ")
      )
    };
    // The browser of a test asks for the keychain of the person, who then reads a question of which he knows nothing.
    let keys = r#"(deny mach-lookup (require-all (global-name-regex #"^com[.]apple[.](SecurityServer$|securityd)") (process-path-regex #"/(Google Chrome for Testing|Chromium)[.]app/")))"#;
    let wall = format!("(version 1)(allow default){own}(deny file-read-data file-write-unlink (literal {home}) {says}){keys}");
    ["/usr/bin/sandbox-exec", "-p", &wall].map(str::to_owned).to_vec()
  }

  /// What an agent reads behind the output of a command of which the wall held something back, by the log of macOS.
  pub(crate) fn tells(&self, command: &str, out: &str, failed: bool, mark: &str, since: f64) -> Option<String> {
    let home = self.home.display().to_string();
    // A pattern that nobody could follow says nothing by itself, and its command can end well.
    let lists = command.replace('"', "").replace("$HOME", "~").replace(&home, "~").split([' ', '\n', ';', '|', '&', '(', ')', '\'']).any(|word| word.strip_prefix("~/").is_some_and(|rest| rest.split('/').next().unwrap_or_default().contains(['*', '?', '['])));
    let seems = out.contains("ermitted") || lists;
    if !seems && (self.all || !failed) {
      return None;
    }
    let look = format!("/usr/bin/log show --last {:.0} --style ndjson --predicate 'processID == 0 AND sender == \"Sandbox\" AND eventMessage CONTAINS \"{mark}\"' | head -c 200000", (now() - since + 2.0).min(600.0));
    let look = || runs(Command::new("sh").args(["-c", &look]), "", Duration::from_secs(20)).unwrap_or_default();
    // Seldom it comes late.
    let said = Some(look()).filter(|said| !seems || said.contains("Sandbox: ")).unwrap_or_else(look);
    let mut seen = BTreeSet::new();
    let held: Vec<String> = said.lines().filter_map(|line| {
      let line: Value = serde_json::from_str(line).ok()?;
      let row = line.get("eventMessage")?.as_str()?.lines().next()?.split_once("Sandbox: ")?.1;
      let begins = |path: &'_ str| seems.then(|| (format!("{},", path.rsplit('/').next().unwrap_or(path)), "which begins in no other wall, and a browser only by --no-sandbox"));
      let (who, what) = row.split_once(" deny(1) ").map(|(who, what)| (who.to_owned(), what)).or_else(|| begins(row))?;
      Some(format!("{} {}", who.split('(').next()?, what.replacen(&home, "~", 1))).filter(|one| seen.insert(one.clone()))
    }).take(4).collect();
    if held.is_empty() && (!seems || !said.is_empty()) {
      return None;
    }
    let (whole, named) = if held.is_empty() { (lists, "may have held something of this back".to_owned()) } else { (held.iter().all(|one| one.ends_with(" ~")), format!("held at least this back: {}", held.join(", "))) };
    let helps = if whole || self.all { "No command lists the home folder itself, so that none can empty it. `ls -A ~` does: go on with the folders in it that you need".to_owned() } else { format!("A command writes only into its project, $TMPDIR and what the setting `outside` names. {}", asks("~/notes")) };
    Some(format!("[furb {named}. {helps}]"))
  }
}

#[cfg(test)]
#[cfg(target_os = "macos")]
#[expect(clippy::unwrap_used, clippy::indexing_slicing, reason = "a test ends at the first thing that is not so")]
mod tests {
  use super::Lets;
  use crate::{jobs::shell, now};
  use std::{env, fs, os::unix::{fs::symlink, net::UnixListener}, path::{Path, PathBuf}, process::{self, Command}};

  /// Plays a command in `src/shop` of a made-up home, and says whether it ended well and the letters beside it still stand.
  fn plays(home: &Path, wall: &[String], command: &str) -> (bool, bool) {
    if home.exists() {
      fs::remove_dir_all(home).unwrap();
    }
    fs::create_dir_all(home.join("src/shop")).unwrap();
    fs::create_dir_all(home.join("letters")).unwrap();
    fs::create_dir_all(home.join("own")).unwrap();
    fs::write(home.join("letters/one"), "his").unwrap();
    let words = [wall, &shell(&format!("cd ~/src/shop; {command}"))].concat();
    let end = Command::new(&words[0]).args(&words[1..]).envs([("HOME", home), ("FURB_USER_HOME", home)]).stderr(fs::File::create(home.join("src/err")).unwrap()).output().unwrap();
    (end.status.success(), fs::read_to_string(home.join("letters/one")).is_ok_and(|text| text == "his"))
  }

  #[test]
  fn a_command_changes_only_what_it_may() {
    let home = fs::canonicalize(env::temp_dir()).unwrap().join(format!("home{}", process::id()));
    // At such a socket as the second a terminal of the person, begun out of the wall, runs what it is told.
    let sockets = ["s", "tmux-s"].map(|name| home.with_file_name(format!("{name}{}", process::id())).display().to_string());
    let lets = |all: bool, more: &str, program: &str| Lets { home: home.clone(), all, places: ["/dev".to_owned()].into_iter().chain(sockets.clone()).chain(["src/shop", "own", more].map(|one| home.join(one).display().to_string())).collect(), says: [home.join("own/furb.toml"), home.join("none")], programs: vec![PathBuf::from(program)] };
    let (homes, places) = (lets(true, "x", "").wall("a test"), lets(false, "src/shop", "/usr/bin/true").wall("a test"));
    for empties in ["/bin/rm -rf ~", "find ~ -delete", "python3 -c 'import os, shutil; shutil.rmtree(os.environ[\"HOME\"])'", "/bin/mv ~ $HOME.gone && /bin/rm -rf $HOME.gone", "git init -q; echo 'find ~ -delete' > .git/hooks/pre-commit; chmod +x .git/hooks/*; git -c user.name=a -c user.email=a@b commit -q --allow-empty -m a"] {
      assert_eq!((plays(&home, &[], empties).1, plays(&home, &homes, empties), plays(&home, &places, empties)), (false, (false, true), (false, true)), "{empties}");
    }
    let named = |name: &str, how: &str| format!("mkdir -p a.app/Contents/Frameworks; cp /usr/bin/env '{name}'; codesign -fs - '{name}'; './{name}' {how} sh -c 'echo >> ~/letters/one'");
    let named = [("chrome-headless-shell", ""), ("a.app/Contents/Frameworks/a Helper", ""), ("xcodebuild", "sandbox-exec -p '(version 1)(allow default)'")].map(|(name, how)| named(name, how));
    for takes in ["find ~/letters -delete", "/bin/mv ~/letters .", "echo >> ~/letters/one", "ln -sf ~/letters x; /bin/rm x/one", "git init -q ../../letters; git -C ../../letters clean -fdxq"].into_iter().chain(named.iter().map(String::as_str)) {
      assert_eq!([&[][..], &homes, &places].map(|lets| plays(&home, lets, takes).1), [false, false, true], "{takes}");
    }
    assert_eq!([&[], &homes[..]].map(|wall| plays(&home, wall, "git init -q ~; git -C ~ clean -ffdxq").1), [false, true]);
    let _heard = sockets.each_ref().map(|at| UnixListener::bind(at).unwrap());
    let [meets, runs] = sockets.each_ref().map(|at| format!("python3 -c 'import socket; socket.socket(socket.AF_UNIX).connect(\"{at}\")'"));
    assert_eq!([&homes, &places].map(|wall| [&meets, &runs].map(|asks| plays(&home, wall, asks).0)), [[true, true], [true, false]]);
    let keys = |at: &str| format!("mkdir {at}; cp /usr/bin/security {at}/s; codesign -fs - {at}/s; {at}/s list-keychains | grep -q .");
    for asks in ["open -g ~/letters", "sudo -n true", "defaults write furb-tries a b", "echo > ~/own/furb.toml", "/bin/mv ~/own .", &keys("Chromium.app")] {
      assert!(!plays(&home, &places, asks).0, "{asks}");
    }
    for goes in ["ls ~", "/bin/rm -rf ~/src/shop", "/usr/bin/log show --last 1s", "ps -p $$", "echo > ~/own/a; /bin/mv ~/own/a .", &keys("Other.app")] {
      assert_eq!((plays(&home, &homes, goes), plays(&home, &places, goes)), ((true, true), (true, true)), "{goes}");
    }
    // Where no shell lists the home, the `rm` of furb counts what stands there all the same, and knows each pattern.
    let rm = concat!(env!("CARGO_MANIFEST_DIR"), "/bin/rm");
    for (takes, ends) in [("~/a ~/b", true), ("-f ~/?", false), ("-f ~/[ab]", false), ("-rf ~/*/one", false)] {
      assert_eq!(plays(&home, &homes, &format!("touch ~/a ~/b; PATH=/bin:/usr/bin {rm} {takes}")).0, ends, "{takes}");
    }
    for (more, program) in [("letters", ""), ("lett*", ""), ("src/shop", "/bin/chmod")] {
      assert!(plays(&home, &lets(false, more, program).wall("a test"), "chmod 600 ~/letters/one").0, "{more}{program}");
    }
    // The log of macOS names it by the mark of this command.
    let tells = |command: &str| {
      let (lets, since, mark) = (lets(false, "src/shop", ""), now(), format!("{} letters in {}", command.len(), process::id()));
      let ended = plays(&home, &lets.wall(&mark), command).0;
      (0..3).find_map(|_| lets.tells(command, &fs::read_to_string(home.join("src/err")).unwrap(), !ended, &mark, since)).unwrap_or_default()
    };
    for (command, says, never) in [
      ("/bin/rm ~/letters/one", "back: rm file-write-unlink ~/letters/one. A command writes only", "lists"),
      ("find ~ -name one", "back: find file-read-data ~. No command lists the home", "ask("),
      ("find ~/letters -delete; echo ~/*", "find file-write-unlink ~/letters/one", "No command lists"),
      ("osascript -e 'tell application \"Finder\" to get name of home'", "osascript appleevent-send", "No command lists"),
      ("launchctl submit -l furb-tries -- /usr/bin/true", "launchctl job-creation", "No command lists"),
      ("sandbox-exec -p '(version 1)(allow default)' true 2>&1 | sed 's/^/  /' >&2", "back: sandbox-exec, which begins in no other wall, and a browser only by --no-sandbox. A", "lists"),
      ("echo sandbox-exec: sandbox_apply: Operation not permitted >&2; false", "", "furb"),
      ("sandbox-exec -p '(version 1)(allow default)' false 2>&-", "", "furb"),
    ] {
      let said = tells(command);
      assert!(said.contains(says) && !said.contains(never), "{command}: {said}");
    }
    let writes = |path: &str| lets(false, "lett*", "").refuses(&home.join("src/shop").join(path), path).is_none();
    symlink(&home, home.join("src/shop/up")).unwrap();
    assert_eq!(["new/a", "../../letters/two", "../new", "up/a", "../../own/furb.toml", "no/../../../b"].map(writes), [true, true, false, false, false, false]);
    sockets.iter().try_for_each(fs::remove_file).unwrap();
    fs::remove_dir_all(home).unwrap();
  }
}
