"""needs.py: what a change can turn red, so that a push asks no machine for the rest.

The job `plan` of prove.yml runs it: for each job it takes the paths that changed since the commit at which that job held last, which a blob at refs/held/BRANCH names, and says which jobs begin and on how many machines. check/wall.py plays the stories that `touched` gives, and check/github.py asks for a trial by its PATHs. What nobody can know plays whole, and each night all does, so a path that is wrong here shows within a day."""
import hashlib, json, os, pathlib, re, subprocess
import reds

ROOT = pathlib.Path(__file__).resolve().parents[1]
RUNS = r"(?:check|release|kits/[\w-]+/tests)/[\w/-]+\.(?:py|sh)"  # what a story runs is a part of it
PROVE = ".github/workflows/prove.yml"
SHIPS = rf"crates/|Cargo|\.cargo/|rust-toolchain|{PROVE}$"
BUILT = rf"({SHIPS})(?!.*(AGENTS|needs)\.md$)"
JOBS = {  # by which paths a job turns red. `control` is the judges of `hand` on what is planted for them
  "year": BUILT + r"|kits/|check/(year\.py|scripted/)",
  "hand": BUILT + r"|kits/[\w-]+/window\.py|check/(play|steps|motion|smooth)\.py",
  "control": rf"check/(play|steps|motion|smooth)\.py|{PROVE}$",
  "crates": BUILT + r"|apps/|check/(door|test_door|year)\.py|check/scripted/",
  "app": r"apps/|release/make",  # furb alone meets it at night
  "packs": SHIPS + r"|kits/|apps/|release/|LICENSE|README\.md",
}
SETS = re.compile(rf"kits/(?!([\w-]+/)?(check\.py|tests/|[A-Z]+\.md))|check/(sets|play)\.py|{PROVE}$")  # by which paths a set of kits can break: check/sets.py plays them all
WALL = "uv run -q --with pyte python check/wall.py --since=$SINCE --part=$SHARE/$OF"  # what a machine plays, but for a trial of single stories
PLAYER = re.compile(r"check/((play|door)\.py|scripted/|deaf/)")  # each play stands on it
WINDOW = re.compile(r"crates/furb-(client|tui)/|kits/[\w-]+/window\.py$")  # only a play with a window meets it
BESIDE = re.compile(r"(docs|\.agents|apps|release|check|\.github)/|kits/[\w-]+/(check\.py$|tests/)|(.*/)?(AGENTS|README|PROVIDER|needs|LICENSE)[\w.]*$|\.git")  # only a play that names its folder meets it
SYSTEM = re.compile(r"uname|pgrep|lsof|mkfifo|\b(ps|kill) -(?!STOP|CONT)")  # what each system does its own way

def git(*words, stdin=None, **env):
  got = subprocess.run(["git", *words], cwd=ROOT, input=stdin, capture_output=True, text=True, env=os.environ | env)
  return None if got.returncode else got.stdout

def stories(rev="", **env):
  """Each play of check/stories.toml in this commit, or in the index: {its name: (its way, its steps, a mark of its owner, of these and of each program that they run)}. The python3 of a Mac reads no TOML. The year on a disk builds Rust, which the job `crates` alone can."""
  blobs = {path: blob for blob, path in re.findall(r"(\w{40})(?: 0)?\t(.+)", git(*(("ls-tree", "-r", rev) if rev else ("ls-files", "-s")), **env))}
  exec(git("show", rev + ":check/steps.py", **env), its := {})  # its own words, so a changed one reaches each story that spells it
  those = {}
  for part, rows in re.findall(r"(?ms)^\[([\w-]+)\]$(.*?)(?=^\[[\w-]+\]$|\Z)", git("show", rev + ":check/stories.toml", **env)):
    for name, play in re.findall(r"(?ms)^([\w-]+) = (.*?)(?=^[\w-]+ = |\Z)", rows):
      head, steps = its["steps_of"](play.strip().strip("'"))
      if (said := "\n".join(steps)) and "year.py --disk" not in said: those[f"{part}.{name}"] = head.split()[1], said, hashlib.sha1(f"{head}\n{said}".encode()).hexdigest() + "".join(blobs.get(one, "") for one in sorted({*re.findall(RUNS, said)}))
  return those

def reaches(path, way, steps):
  if PLAYER.match(path): return True
  if WINDOW.match(path): return way == "window" or bool(re.search(r"(?m)^(open|go)\b|check/(look|windows)|fleet/tests", steps))
  if path == "check/stories.toml": return False  # by its own steps
  parts = path.split("/")
  if re.match(r"check/(maker/|service)|kits/providers/check", path) and (way == "wire" or "\ntry " in "\n" + steps): return True
  return not BESIDE.match(path) or "/".join(parts[:1 + (parts[0] == "kits")]) in steps

def reached(paths, rev="HEAD", since="HEAD^", mac=False, **env):
  """The steps of each story that these paths can turn red, or that changed itself, and of those that a Mac plays behind a push. With None for the paths it is all."""
  now, was = stories(rev, **env), {} if paths is None else stories(since)
  return {name: steps for name, (way, steps, mark) in now.items() if (mark not in was.get(name, ()) or any(reaches(one, way, steps) for one in paths)) and (not mac or on_mac(steps, paths))}

def changed(since): return git("diff", "--name-only", "--no-renames", since, "HEAD").split() if since and git("cat-file", "-e", since + "^{commit}") is not None else None

def touched(since, mac=False): return reached(changed(since), since=since, mac=mac)

def on_mac(steps, paths): return bool(SYSTEM.search(steps)) or any(one.startswith(its) for its in re.findall(r"((?:kits/)?[\w-]+/)tests/", steps) for one in paths or [its])  # a browser is the same on both, so its long plays go there with their own kit

def asks(paths, reach, night=False):
  """What `plan` says: each job that begins, with its machines or judges. paths(job) changed since it held, None when nobody knows, and the stories of reach(job) play."""
  said = {job: (those := paths(job)) is None or any(re.match(sign, one) for one in those) for job, sign in JOBS.items()}
  judges = [name + how for how, job in (("", "hand"), (" --control", "control")) if said[job] for name in ("smooth.py", "motion.py")]
  judged = laws(paths("laws"))
  window = any(re.search(r"(?m)^(from|import)\b.*\bplay\b", (ROOT / one.split()[0]).read_text()) for one in judged if one[:5] == "kits/")
  sets = (those := paths("linux")) is None or any(map(SETS.match, those))
  linux = min(5, max(-(-len(reach("linux")) // 118), 3 * sets or bool(judges or window)))  # the first one gives furb to a judge and to the laws of a window too, and all sets take one machine four minutes
  return said | {"text": True, "plays": WALL, "sets": sets, "crates": said["crates"] and ["ubuntu-latest"] + ["macos-26"] * night, "laws": judged or "", "window": window, "hand": judges or "", "linux": [*range(1, linux + 1)] or "", "mac": [*range(1, 1 + (3 if night else min(2, -(-len(reach("mac")) // 40))))] or ""}

def laws(paths):
  """The judges of the job `text` that these paths can turn red, the long ones first: by the files that each of them opens. A planted fault proves the check, so it plays where that changed, and each night, with None for the paths. So do the walks from 500 on: they alone saw 2 of 537 planted faults."""
  agent, view = r"crates/furb-agent/(text|interpreter)/|check/(engine\.py|scripted/)", r"crates/furb-client/widgets/|kits/[\w-]+/window\.py"
  those = {f"check/engine.py {n}:{n + 500}": agent + r"|kits/README" for n in range(0, 3000 if paths is None else 500, 500)}
  those |= {"check/hands.py": view + r"|kits/[\w-]+/kit\.toml|check/hands", "check/test_bounds.py": r"check/(hooks/|\w*bounds|public|kept|door)|docs/check\.py|README\.md"}
  for one in sorted(ROOT.glob("kits/*/check.py"), key=lambda one: -one.stat().st_size):
    beside = "|".join(sorted({one.parent.name, *re.findall(r"(?:kits|parent) ?/ ?'?([\w-]+)", one.read_text())}))  # a law can need a second kit
    those[f"kits/{one.parent.name}/check.py"] = rf"kits/({beside})/|{agent}|check/(kit|door|kept|touched)\.py|check/maker/"
  those |= {"check/patterns.py": view + r"|check/(patterns|inks)", "check/inks.py": ""}  # the last one reads each file
  met = {judge: [one for one in paths or () if re.match(rf"{PROVE}$|{sign}", one)] for judge, sign in those.items()}
  return [judge + (" --once" if all([its, "check" not in str(its), re.search("kits|hands", judge)]) else " --all" * ("hands" in judge)) for judge, its in met.items() if its or paths is None]

def held(branch):
  """The commit at which each job held last on this branch, once the run before this one is counted."""
  at, ended = f"refs/held/{branch}", {}
  those = {} if git("fetch", "-q", "origin", at) is None else json.loads(git("cat-file", "blob", "FETCH_HEAD"))
  for run in [one for one in json.loads(reds.gh("run", "list", "-w", "prove.yml", "-b", branch, "-e", "push", "-s", "completed", "-L", 30, "--json", "databaseId,headSha,conclusion")) if one["conclusion"] in ("success", "failure")][:1]:
    for job in json.loads(reds.gh("run", "view", run["databaseId"], "--json", "jobs"))["jobs"]:
      name = "control" if "--control" in job["name"] else job["name"].partition(" ")[0].removeprefix("plays-").replace("text", "laws")
      ended[name] = ended.get(name, True) and job["conclusion"] == "success"
    those |= {name: run["headSha"] for name, good in ended.items() if good}
  git("push", "-q", "-f", "origin", git("hash-object", "-w", "--stdin", stdin=json.dumps(those)).strip() + ":" + at)
  return those

if __name__ == "__main__":
  event = os.environ["GITHUB_EVENT_NAME"]
  try: since = held(os.environ["GITHUB_REF_NAME"]) if event == "push" else dict.fromkeys([*JOBS, "laws", "linux", "mac"], os.environ["BASE"])
  except (AttributeError, ValueError, SystemExit) as fault: since = print(f"::warning::All of it plays, since nobody can say what held: {fault!r}") or {}
  said = asks(lambda job: changed(since.get(job)), lambda job: touched(since.get(job), job == "mac"), event not in ("push", "pull_request")) | {"since": {"Linux": since.get("linux", ""), "macOS": since.get("mac", "")}}
  print(*(f"{job}, since {since.get(job, '')[:9] or 'ever'}: {how}" for job, how in said.items()), sep="\n")
  with open(os.environ["GITHUB_OUTPUT"], "a") as out: print(f"all={json.dumps(said)}", file=out)
