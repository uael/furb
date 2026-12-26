"""Brings what is committed into the furb of this person, as a stranger gets it. A job with no model runs it every five minutes, so nobody has to.

run="uv run -q --no-project -p 3.14 --with pyte python -B release/ready.py"
$run                       the newest commit that was green at GitHub, as the job `packs` of prove.yml packed and played it. Nothing is built here, and no story is played
$run --open                a trial of what lies open in the tree, built, packed and played here. Once git holds a file of it, the next green commit takes its place
$run --plays NEW [OLD]     what that job plays: FIRST and OVER on a release of release/make.py, and on the one before
With --anew one comes whose log has another VERSION, once `index` and `sessions` were moved out of $FURB_HOME by the word of this person: they open in no other furb.

It is held against his last sessions by check/lives.py, and comes by install.sh, which keeps the one before. Each kit in $FURB_HOME/kits whose origin is a folder of this machine comes from its HEAD
once its check.py holds, one after the other. What is red says why, reaches nobody and is tried again after an hour, or once something newer stands there: target/ready/red.json keeps it."""
import concurrent.futures, fcntl, json, os, pathlib, platform, re, shutil, subprocess, sys, tarfile, time

OPEN, REPO = "--open" in sys.argv, "uael/furb2"  # by its name, since the tree can have no remote
TREE = pathlib.Path(__file__).resolve().parents[1]
READY, AT, OUT, STILL = (TREE / "target/ready" / name for name in ("", "tree", "out", "still"))
KITS = pathlib.Path(os.environ.get("FURB_HOME") or "~/.furb/home").expanduser() / "kits"
SHIPS = "crates", "kits", "Cargo.*", ".cargo", "rust-toolchain.toml", "LICENSE*", "README.md"
TARGET = platform.machine().replace("arm64", "aarch64") + {"Darwin": "-apple-darwin", "Linux": "-unknown-linux-musl"}[platform.system()]
# Without these he stands before a closed door.
FIRST = "work-day.thin", "work-day.window", "comes-back.place", "comes-back.build", "never-lost.newest", "hands-on.writes", "makes-it-his.tried"
OVER = """daemon real 1 | Who works in the furb of before goes on in this one, and a home of another form stays as it is and says what to do
$ old="env -u FURB_ROOT OLD"; $old begin one; $old run one 'kept = 41; b = bash("sleep 6; echo it ended")'; furb restart; said=$(furb run one 'print("it kept", kept + 1)' 2>&1; furb ask one "What is it?" 2>&1; furb run one 'print(await b)' 2>&1; furb log one 2>&1); case "$said" in *"it kept 42"*"heard: What is it?"*"it ended"*) echo "it went on";; *"Nothing was changed. To begin anew with your settings, move"*) $old run one 'print("it kept", kept + 1)' | grep -q "it kept 42" && echo "it is as it was";; *) echo "neither: $said";; esac
see it
gone neither"""

# In a program of its own, since what plays goes behind the door of check/door.py, from where nothing reaches his furb. Twice: a full machine is slow
PLAYS = """import concurrent.futures, play, sys
those = [one for one in play.stories() if one.name in sys.argv[2:]] + [play.Story("goes-over", one) for one in sys.argv[1:2] if one]
twice = lambda one: play.play(one) and play.play(one)
with concurrent.futures.ThreadPoolExecutor(5) as pool: whys = [twice(those[0]), *pool.map(twice, those[1:])]  # the first one compiles the interpreter for all
sys.exit("\\n".join("\\n".join([f"RED {one.name}", *why]) for one, why in zip(those, whys) if why) or 0)"""

def git(at, *words, fails=False, **env):
  got = subprocess.run(["git", "-C", at, *words], capture_output=True, text=True, env=os.environ | env)
  if got.returncode and not fails: sys.exit(f"git {' '.join(map(str, words))} in {at}: {got.stderr.strip()}")
  return None if got.returncode else got.stdout.strip()

def ran(*words, **more): return subprocess.run([*map(str, words)], capture_output=True, text=True, **more)

def green():
  """The newest commit that was green at GitHub, and its run. It is one question of the 5,000 that all here share in an hour."""
  got = ran("gh", "api", f"repos/{REPO}/actions/workflows/prove.yml/runs?event=push&status=success&per_page=1", "-q", ".workflow_runs[0] | .head_sha, .id")
  if got.returncode: sys.exit(f"GitHub gives no answer: {got.stderr.strip()}")
  return got.stdout.split()

def takes(source, at, what="HEAD"):
  """A clone at what is committed there. What did not change keeps its time, so cargo builds only the rest."""
  if not at.exists(): git(TREE, "clone", "-q", source if source[:1] == "/" else TREE, at)
  git(at, "fetch", "-q", source, what)
  git(at, "reset", "-q", "--hard", "FETCH_HEAD")

def lies():
  """What lies in the tree, as a commit that no branch names. The index of the others stays as it is."""
  own = {"GIT_INDEX_FILE": str(READY / "index")}
  git(TREE, "add", "-A", **own)
  return git(TREE, "commit-tree", git(TREE, "write-tree", **own), "-p", "HEAD", "-m", "What lay open in the tree")

def changed(*between): return git(AT, "diff", "--name-only", *between, "--", *SHIPS, fails=True)

def form(commit): return "".join(re.findall(r"const VERSION: i64 = (\d+)", git(AT, "show", f"{commit}:crates/furb-log/src/lib.rs", fails=True) or ""))

def unpacks(out, to):
  shutil.rmtree(to, ignore_errors=True)
  with tarfile.open(out / f"furb-{TARGET}.tar.gz") as tar: tar.extractall(to)
  return to

def plays(at, still, old=""):
  """Why FIRST or OVER is red on a furb as it was packed, by the stories of the tree `at`."""
  got = ran(sys.executable, "-B", "-c", PLAYS, OVER.replace("OLD", str(old)) if old else "", *FIRST, cwd=at, env=os.environ | {"PYTHONPATH": str(at / "check"), "FURB_PLAYED": str(still / "furb"), "STILL": str(still)})
  return got.returncode and got.stderr[-9000:]

def packed(run, now):
  """Lays the furb of AT into OUT, as an archive with its installer, and unpacked into STILL. It says what is red."""
  page = ran(sys.executable, "-B", AT / "check/lives.py")
  if page.returncode: return (page.stdout + page.stderr).strip()[-3000:]
  print(page.stdout.strip()[-3000:], flush=True)
  shutil.rmtree(OUT, ignore_errors=True); shutil.rmtree(READY / "parts", ignore_errors=True)
  make = "nice", "-n", "10", sys.executable, "-B", AT / "release/make.py"
  for words in [(*make, "part", TARGET, READY / "parts" / TARGET), (*make, "join", READY / "parts", OUT, f"file://{OUT}")] if OPEN else [("gh", "run", "download", run, "-R", REPO, "-n", "packed", "-D", OUT)]:
    if (made := ran(*words)).returncode: return made.stderr.strip()[-3000:]
  script = OUT / "install.sh"
  text = re.sub("(?m)^FROM='[^']*'", f"FROM='file://{OUT}'", script.read_text())
  script.write_text(re.sub("(NEW='[^']+)", r"\1-open", text, count=1) if OPEN else text)
  unpacks(OUT, STILL)
  return OPEN and plays(AT, STILL, now)

def comes_from(at):
  """The folder of this machine from which a kit comes, and what is committed there."""
  source = not at.is_symlink() and (at / ".git").exists() and git(at, "config", "remote.origin.url", fails=True) or ""
  return source[:1] == "/" and (head := git(source, "rev-parse", "HEAD", fails=True)) and (source, head)

def holds(kit, still):
  """A kit as it is committed, where no session reads it, and why it cannot come."""
  new = READY / f"furb-{kit}"
  if all(one.endswith(".md") for one in (git(new, "diff", "--name-only", git(KITS / kit, "rev-parse", "HEAD"), "HEAD", fails=True) or "?").split()): return ""  # a page alone changes nothing that runs
  got = ran("nice", "-n", "10", "uv", "run", "-q", "--no-project", "-p", "3.14", "--with", "pyte", "--with", "python-minifier", new / "check.py", cwd=AT, env=os.environ | {"PYTHONPATH": str(AT / "check"), "FURB_ROOT": str(still), "FURB_PLAYED": str(still / "furb"), "STILL": str(still), "ALL_LAWS": "1"})
  return got.returncode and (got.stderr + got.stdout).strip()[-2000:]

def main():
  READY.mkdir(parents=True, exist_ok=True)
  lock, page, bad = open(READY / "lock", "w"), READY / "red.json", {}
  try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
  except BlockingIOError: print("Another one is at work. This one goes on after it", flush=True); fcntl.flock(lock, fcntl.LOCK_EX)
  reds = json.loads(page.read_text()) if page.exists() else {}
  def red(name, head, why):
    """Why this very commit cannot come: as it was said within the last hour, or by a new trial."""
    was_ = reds.get(name) or ["", 0, ""]
    if was_[0] != head or time.time() - was_[1] > 3600 or OPEN: was_ = [head, time.time(), why()]
    if was_[2]: reds[name], bad[f"{name} {head[:9]}"] = was_, was_[2]; page.write_text(json.dumps(reds))
    return was_[2]
  sha, run = (lies(), "") if OPEN else green()
  if git(AT, "rev-parse", "HEAD", fails=True) != sha: takes(str(TREE) if OPEN else f"https://github.com/{REPO}.git", AT, sha)
  now = (pathlib.Path.home() / ".local/bin/furb").resolve()
  has = now.parent.name if now.parents[1].name == "furb" else ""
  was = has.removesuffix("-open").rpartition("-")[2] or "none"
  core = changed(was, "HEAD") != "" and git(AT, "merge-base", "--is-ancestor", "HEAD", was, fails=True) is None  # he can have a newer one, by a trial
  if core and not OPEN and has[-5:] == "-open" and (lost := {one for one in changed(f"{was}^", was).split() if (TREE / one).exists()} - {*git(AT, "log", "--format=", "--name-only", f"{was}^..HEAD").split()}):
    core, bad[f"furb {sha[:9]}"] = False, f"he has a trial, and this one would take from him what no commit holds: commit it, or bring it by --open. {' '.join(sorted(lost))}"
  if core and "--anew" not in sys.argv and form(was) not in ("", form("HEAD")):
    core, bad[f"furb {sha[:9]}"] = False, f"its log has the form {form('HEAD')}, and his sessions the form {form(was)}, which opens in no other furb. Only his word moves `index` and `sessions` out of {KITS.parent}, and then it comes by --anew"
  core = core and not red("furb", sha, lambda: packed(run, now if has else ""))
  still, those = STILL if core else now.parent, sorted(KITS.glob("*"))
  shipped = [at for at in those if core and (AT / "kits" / at.name / "kit.toml").exists()]
  from_ = {at.name: one for at in those if at not in shipped and (one := comes_from(at))}
  kits = [kit for kit, (_, head) in from_.items() if head != git(KITS / kit, "rev-parse", "HEAD")]
  if not core and not kits and not bad: return print(f"Nothing new: {has} stays")
  if kits:  # each of them, since the check of one may need another beside it
    with concurrent.futures.ThreadPoolExecutor(8) as pool: [*pool.map(lambda kit: takes(from_[kit][0], READY / f"furb-{kit}"), from_)]
  kits = [kit for kit in kits if not red(f"the kit {kit}", from_[kit][1], lambda: holds(kit, still) and holds(kit, still))]  # twice, since a full machine is slow
  if core and subprocess.run(["sh", OUT / "install.sh"]).returncode: sys.exit(1)
  for at in shipped: bad[f"the kit {at.name}"] = f"furb ships it now, and {at} still stands before that one: end it by /uninstall {at.name}"
  for kit in kits:
    git(KITS / kit, "fetch", "-q", READY / f"furb-{kit}", "HEAD")
    if git(KITS / kit, "merge", "-q", "--ff-only", "FETCH_HEAD", fails=True) is None: bad[f"the kit {kit} {from_[kit][1][:9]}"] = f"somebody changed it in {KITS / kit}, and /upgrade {kit} brings both together"
    else: print(f"The kit {kit} is new:\n" + git(KITS / kit, "log", "--format=- %s", "ORIG_HEAD..HEAD"))
  if kits and (size := ran("uv", "run", "-q", "check/bounds.py", "--kits", *(KITS / kit for kit in kits), cwd=AT)).returncode: print(size.stderr.strip())
  if bad: sys.exit("\n".join(f"RED {what} stays away: {why}" for what, why in bad.items()))

if "--plays" in sys.argv:
  new, *old = map(pathlib.Path, sys.argv[sys.argv.index("--plays") + 1:])
  sys.exit(plays(TREE, unpacks(new, STILL), unpacks(old[0], READY / "old") / "furb" if old and (old[0] / f"furb-{TARGET}.tar.gz").exists() else ""))
main()
