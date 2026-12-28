"""Brings what is committed into the furb of this person, as a stranger gets it. A job with no model runs it every five minutes.

run="uv run -q --no-project -p 3.14 --with pyte python -B release/ready.py"
$run                       the newest commit that was green at GitHub, as the job `packs` of prove.yml packed and played it, and one that changes only what the window draws with no run
$run --open                a trial of what lies open in the tree, built, packed and played here, until a green commit holds it
$run --plays NEW [OLD]     what that job and release.yml play: FIRST on a release of release/make.py, and OVER from OLD and from each release that people can have

check/lives.py holds it against his last sessions, and OVER against his furb. Each kit in $FURB_HOME/kits whose origin is a folder of this machine comes from its HEAD once its check.py holds.
What is red says why, and is tried again after an hour or once it or furb is newer."""
import fcntl, json, os, pathlib, platform, re, shutil, subprocess, sys, tarfile, time

OPEN, REPO = "--open" in sys.argv, "uael/furb"  # a clone can have no remote
TREE = pathlib.Path(__file__).resolve().parents[1]
READY, AT, OUT, STILL = (TREE / "target/ready" / name for name in ("", "tree", "out", "still"))
KITS = pathlib.Path(os.environ.get("FURB_HOME") or "~/.furb/home").expanduser() / "kits"
SHIPS = "crates", "apps", "kits", "Cargo.*", ".cargo", "rust-toolchain.toml", "LICENSE*", "README.md"
TARGET = platform.machine().replace("arm64", "aarch64") + {"Darwin": "-apple-darwin", "Linux": "-unknown-linux-musl"}[platform.system()]
FIRST = "work-day.thin", "work-day.window", "comes-back.place", "comes-back.build", "never-lost.newest", "hands-on.writes", "makes-it-his.tried", "any-client.remote"  # else he stands before a closed door
OVER = """daemon real 1 | Who works in OLD goes on in this one, with each name that his session holds
$ old="env -u FURB_ROOT OLD"; echo Whisper > AGENTS.md; $old begin one; $old run one 'def twice(n): return 2 * n'; $old run one 'text = await read("AGENTS.md"); many = {"a": [1, {2: 3}]}; kept = 41; b = bash("sleep 6; echo $((42 + 1))")'; furb restart; echo Shout >> AGENTS.md; { furb run one 'forget([], "cut")'; furb ask one "What is it?"; furb run one 'print("it kept", twice(kept), text.path[-9:], many["a"][1], await b)'; furb log one; } 2>&1
see/1 it kept 82 AGENTS.md {2: 3} 43
see heard: What is it?
gone Traceback
$ old="env -u FURB_ROOT OLD"; furb run one 'late = twice(4)'; furb restart; $old run one 'print("back", twice(kept), late)'; $old ask one "And here?"; $old restart; furb run one 'print("forth", twice(kept), late)'
see back 82 8
see heard: And here?
see forth 82 8

client window 1 | In a window of OLD he answers a question, opens each view and writes on, under this one
$ ln -s OLD ../now; printf '#!/bin/sh\\nexec env -u FURB_ROOT $P/../now "$@"' > ../furb; chmod +x ../furb
model say("so " + await choose("Which color?", $WAYS))
open
send Go
see/20 Which color?
$ ln -sfn $R/furb ../now; furb restart
window 1
see/20 is here
wait 1
press red
key enter
see/20 so red
""" + "".join(f"type /{one}\nkey enter\nwait 1\nkey esc\n" for one in "config context decisions help history kits model sessions skills store usage".split()) + """send Hello
see/20 heard: Hello"""

# Its own program, since what plays goes behind check/door.py
PLAYS = """import concurrent.futures, play, sys
those = [one for one in play.stories() if one.name in sys.argv[2:]] + [play.Story("goes-over", one) for one in sys.argv[1].split("\\n\\n") if one]
twice = lambda one: play.play(one) and play.play(one)
with concurrent.futures.ThreadPoolExecutor(5) as pool: whys = [*pool.map(twice, those)]
sys.exit("\\n".join("\\n".join([f"RED {one.name} | {one.says}", *why]) for one, why in zip(those, whys) if why) or 0)"""

def git(at, *words, fails=False, **env):
  got = ran("git", "-C", at, *words, env=os.environ | env)
  if got.returncode and not fails: sys.exit(f"git {' '.join(map(str, words))} in {at}: {got.stderr.strip()}")
  return None if got.returncode else got.stdout.strip()

def ran(*words, **more): return subprocess.run([*map(str, words)], capture_output=True, text=True, **more)

def green():
  """The newest green commit of main, and its run."""
  return asks("api", f"repos/{REPO}/actions/workflows/prove.yml/runs?event=push&branch=main&status=success&per_page=1", "-q", ".workflow_runs[0] | .head_sha, .id")

def drawn(was):
  """The last commit of main, where since his furb only texts that the window draws changed. The hook let each in once every story held with it, and nothing has to be built, so it waits for no run."""
  git(AT, "fetch", "-q", f"https://github.com/{REPO}.git", "main")
  texts = (changed(was, "FETCH_HEAD") or "").split()
  if not any("/widgets/" in one for one in texts) or not all(re.fullmatch(r"crates/furb-client/widgets/\w+\.py|.+\.md", one) for one in texts): return
  reds = asks("api", f"repos/{REPO}/actions/workflows/prove.yml/runs?event=push&branch=main&status=failure&per_page=20", "-q", ".workflow_runs[].head_sha")
  return not {*reds} & {*git(AT, "rev-list", f"{was}..FETCH_HEAD").split()} and [git(AT, "rev-parse", "FETCH_HEAD"), ""]

def published():
  """The archive of each release that people can have, since none may lose a session."""
  for tag in asks("release", "list", "-R", REPO, "-L", "99", "--exclude-drafts", "--json", "tagName", "-q", '.[].tagName | select(startswith("v"))'):
    asks("release", "download", tag, "-R", REPO, "-p", f"furb-{TARGET}.tar.gz", "-D", READY / "published" / tag, "--clobber")
    yield READY / "published" / tag

def asks(*words):
  got = ran("gh", *words)
  return sys.exit(f"GitHub gives no answer: {got.stderr.strip()}") if got.returncode else got.stdout.split()

def takes(source, at, what="HEAD"):
  """A clone at what is committed there. What did not change keeps its time, so cargo builds only the rest."""
  if not at.exists(): git(TREE, "clone", "-q", source if source[:1] == "/" else TREE, at)
  git(at, "fetch", "-q", source, what)
  git(at, "reset", "-q", "--hard", "FETCH_HEAD")

def lies():
  """What lies in the tree, as a commit that no branch names."""
  own = {"GIT_INDEX_FILE": str(READY / "index")}
  git(TREE, "add", "-A", **own)
  return git(TREE, "commit-tree", git(TREE, "write-tree", **own), "-p", "HEAD", "-m", "What lay open in the tree")

def changed(*between): return git(AT, "diff", "--name-only", *between, "--", *SHIPS, fails=True)

def unpacks(out, to):
  shutil.rmtree(to, ignore_errors=True)
  with tarfile.open(out / f"furb-{TARGET}.tar.gz") as tar: tar.extractall(to)
  return to

def tried(at, still, *words, **env):
  """A check of `at` on a packed furb."""
  return ran(*words, cwd=at, env=os.environ | {"PYTHONPATH": str(at / "check"), "FURB_PLAYED": str(still / "furb"), "STILL": str(still)} | env)

def plays(at, still, olds=(), first=FIRST):
  """Why FIRST is red on a packed furb, or OVER from one of the older ones, by the stories of `at`."""
  got = tried(at, still, sys.executable, "-B", "-c", PLAYS, "\n\n".join(OVER.replace("OLD", str(one)) for one in olds), *first)
  return got.returncode and got.stderr[-9000:]

def packed(run, now, kits):
  """Lays the furb of AT into OUT, with its installer, and unpacked into STILL, or says what is red."""
  shutil.rmtree(OUT, ignore_errors=True); shutil.rmtree(READY / "parts", ignore_errors=True)
  make, parts = ("nice", sys.executable, "-B", AT / "release/make.py"), READY / "parts" / TARGET
  join = *make, "join", READY / "parts", OUT, f"file://{OUT}"
  for words in [(*make, "part", TARGET, parts), join] if OPEN else [("gh", "run", "download", run, "-R", REPO, "-n", "packed", "-D", OUT)] if run else [("mkdir", "-p", parts), ("cp", "-R", *(now.parent / one for one in ("furb", "interpreter", "furb.app") if (now.parent / one).exists()), parts), join]:
    if (made := ran(*words)).returncode: return made.stderr.strip()[-3000:]
  page = ran(sys.executable, "-B", AT / "check/lives.py")
  if page.returncode: return (page.stdout + page.stderr).strip()[-3000:]
  print(page.stdout.strip(), flush=True)
  script = OUT / "install.sh"
  text = re.sub("(?m)^FROM='[^']*'", f"FROM='file://{OUT}'", script.read_text())
  script.write_text(re.sub("(NEW='[^']+)", r"\1-open", text, count=1) if OPEN else text)
  unpacks(OUT, STILL)
  return (OPEN or now) and (plays(AT, STILL, [now] if now else [], FIRST if OPEN else ()) or tried(AT, STILL, sys.executable, "-B", AT / "check/kits_draw.py", *kits).stderr[-9000:])

def comes_from(at):
  """The folder here of which a kit comes, and its commit."""
  source = not at.is_symlink() and (at / ".git").exists() and git(at, "config", "remote.origin.url", fails=True) or ""
  return source[:1] == "/" and (head := git(source, "rev-parse", "HEAD", fails=True)) and (source, head)

def holds(kit, still):
  """Why a committed kit cannot come."""
  got = tried(AT, still, *"nice uv run -q --no-project -p 3.14 --with pyte --with python-minifier".split(), READY / f"furb-{kit}" / "check.py", FURB_ROOT=str(still), ALL_LAWS="1")
  said = (got.stderr + got.stdout).strip()
  return got.returncode and ("\n".join(row[:300] for row in said.split("\n") if re.search("RED|FAULT|Error", row)) or said)[-2000:]

def main():
  READY.mkdir(parents=True, exist_ok=True)
  lock, page, bad = open(READY / "lock", "w"), READY / "red.json", {}
  try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
  except BlockingIOError: print("It waits for another one", flush=True); fcntl.flock(lock, fcntl.LOCK_EX)
  reds = json.loads(page.read_text()) if page.exists() else {}
  def red(name, head, why):
    """Why this commit cannot come, as said within the last hour or by a new trial."""
    was_ = reds.get(name, ["", 0, ""])
    if was_[0] != head + sha or time.time() - was_[1] > 3600 or OPEN: was_ = [head + sha, time.time(), why()]
    if was_[2]: reds[name], bad[f"{name} {head[:9]}"] = was_, was_[2]; page.write_text(json.dumps(reds))
    return was_[2]
  now = (pathlib.Path.home() / ".local/bin/furb").resolve()
  has = now.parent.name if now.parents[1].name == "furb" else ""
  was = has.removesuffix("-open").rpartition("-")[2] or "none"
  first = [lies(), ""] if OPEN else green()
  sha, run = not OPEN and AT.exists() and drawn(was) or first
  if git(AT, "rev-parse", "HEAD", fails=True) != sha: takes(str(TREE) if OPEN else f"https://github.com/{REPO}.git", AT, sha)
  core = changed(was, "HEAD") != "" and git(AT, "merge-base", "--is-ancestor", "HEAD", was, fails=True) is None  # he can have a newer one, by a trial
  if core and not OPEN and has[-5:] == "-open" and (lost := {one for one in changed(f"{was}^", was).split() if (TREE / one).exists()} - {*git(AT, "log", "--format=", "--name-only", f"{was}^..HEAD").split()}):
    core, bad[f"furb {sha[:9]}"] = False, f"he has a trial, and this one would take from him what no commit holds: commit it, or bring it by --open. {' '.join(sorted(lost))}"
  those = sorted(KITS.glob("*"))
  shipped = [at for at in those if core and (AT / "kits" / at.name / "kit.toml").exists()]
  from_ = {at.name: one for at in those if at not in shipped and (one := comes_from(at))}
  kits = {kit: head for kit, (_, head) in from_.items() if git(KITS / kit, "merge-base", "--is-ancestor", head, "HEAD", fails=True) is None}  # what he changed there himself can be ahead
  for kit, (source, _) in from_.items() if kits else (): takes(source, READY / f"furb-{kit}")  # each of them, since the check of one may need another beside it
  his = [READY / f"furb-{at.name}" if at.name in kits else at for at in those]  # one that was mended for this furb comes with it
  core = core and not red("furb", sha + "".join(kits.values()), lambda: packed(run, now if has else "", his))
  still = STILL if core else now.parent
  if not core and not kits and not bad: return print(f"Nothing new: {has} stays")
  if core and subprocess.run(["sh", OUT / "install.sh"]).returncode: sys.exit(1)
  for at in shipped if core else (): bad[f"the kit {at.name}"] = f"furb ships it now, and {at} still stands before that one: end it by /uninstall {at.name}"
  for kit, head in kits.items():
    if {*(git(READY / f"furb-{kit}", "diff", "--name-only", git(KITS / kit, "rev-parse", "HEAD"), "HEAD", fails=True) or "?").split()} - {"README.md", "LICENSE"}:  # furb reads neither of them, and a check takes a minute
      if not OPEN and (drawn(was) or green()) != [sha, run]: print("A newer furb goes before the other kits"); break
      if red(f"the kit {kit}", head, lambda: holds(kit, still) and holds(kit, still)): continue
    git(KITS / kit, "fetch", "-q", READY / f"furb-{kit}", "HEAD")
    if git(KITS / kit, "merge", "-q", "--ff-only", "FETCH_HEAD", fails=True) is None: bad[f"the kit {kit} {head[:9]}"] = f"somebody changed it in {KITS / kit}, and /upgrade {kit} brings both together"
    else: print(f"The kit {kit} is new:\n" + git(KITS / kit, "log", "--format=- %s", "ORIG_HEAD..HEAD"))
  if bad: sys.exit("\n".join(f"RED {what} stays away: {why}" for what, why in bad.items()))

if "--plays" in sys.argv:
  new, *olds = map(pathlib.Path, sys.argv[sys.argv.index("--plays") + 1:])
  those = [one for one in olds if (one / f"furb-{TARGET}.tar.gz").exists()]  # the run before can have left none
  sys.exit(plays(TREE, unpacks(new, STILL), [unpacks(one, READY / "olds" / one.name) / "furb" for one in [*those, *published()]]))
main()
