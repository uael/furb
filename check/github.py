"""github.py: plays stories of the last commit, with your open files, on the machines of the whole run at GitHub, and prints what stood there.

python3 -B check/github.py [--mac] [--times=12 [--alone]] way.name .. [-- PATH ..]     on Linux. --mac only for what Linux cannot say: the account has five
A PATH is also one name of a file, as check/stories.toml:PART.NAME, and what others have open in it stays out.
With --times each plays so often at once on one core of its own, where one falls that waits for nothing, and on Linux sixteen times with --held, where one side alone stands still, so one falls whose two sides can change places. With --alone one after the other on all cores, for a play with a browser or a busy machine. Beside them it plays once on a furb with nobody in it, where a green one is BLIND, and once with --slow, a rest before each act, where a `see` of what stood there already is STALE: both are red.
Beside a change of the product that needs no build each plays once more without it, and one that is green then is named.
python3 -B check/github.py --all -- PATH ..     all that check/needs.py says a PATH can turn red, for a change of what all stand on. What main has red already is not yours, nor what falls by chance there and then holds alone with your files.
With --kills the daemon dies at moments of chance, as each night.
python3 -B check/github.py --commit     what the index still owes, for the hook
It pushes one commit to a branch that goes once its run began, and touches neither the tree nor its index."""
import fcntl, json, os, pathlib, re, signal, subprocess, sys, tempfile, time
import needs, reds
from needs import RUNS
from reds import REPO, ROOT
sys.path.append(ROOT + "/.agents/skills/contribute")
import commit

PLAYED = pathlib.Path.home() / ".cache/furb/played.jsonl"  # what held there, for each clone here
ALL = r"crates/furb-agent/(text/engine|interpreter/\w+)\.py$|kits/providers/(agent|ask)\.py$|check/(maker/|(play|motion|service)\.py$)|apps/(?!.*\.md$)"  # a change of one turns stories of other owners red
# A changed text asks for a new image of the interpreter: the first play makes it for all. $SHARE names those of one machine
PLAYS = """uv run -q --with pyte python -B check/play.py work-day.thin > /dev/null 2>&1 || true
plays() { DEAF > "$RUNNER_TEMP/deaf.$1" & uv run -q --with pyte python -B TIMEScheck/play.py $1 > "$RUNNER_TEMP/$1" 2>&1 || echo "RED $1" >> "$RUNNER_TEMP/$1"; wait $! || { cat "$RUNNER_TEMP/deaf.$1"; echo "RED $1"; } >> "$RUNNER_TEMP/$1"; }
export -f plays; printf '%s\\n' $SHARE | xargs -P SIDE -n 1 bash -c 'plays "$0"'
for one in $SHARE; do echo "### $one"; cat "$RUNNER_TEMP/$one"; done; echo "### end"
for one in BACK; do git checkout -q HEAD^ -- "$one" || rm -f "$one"; done
[ -z "BACK" ] || { again() { uv run -q --with pyte python -B check/play.py $1 > /dev/null 2>&1 && echo "### without $1"; }; export -f again
  again work-day.thin; printf '%s\\n' $SHARE | xargs -P 4 -n 1 bash -c 'again "$0"'; } || true
"""

def ran(*words, stdin=None, fails=False, **env):
  got = subprocess.run([*map(str, words)], input=stdin, capture_output=True, text=True, env={**os.environ, **env}, cwd=ROOT)
  if got.returncode and not fails: sys.exit(f"{' '.join(map(str, words))[:200]}: {got.stderr.strip()[-600:]}")
  return got.stdout.strip()

def marked(rev="", **env): return {name: mark for name, (*_, mark) in needs.stories(rev, **env).items()}

def waits(paths):
  """The stories that wait for words between quotes which the index takes out of these paths: what furb prints is read by stories of other owners too."""
  was, now = ("\n".join(re.findall('"(.+)"', "\n".join(ran("git", "show", f"{rev}:{one}", fails=True) for one in paths))) for rev in ("HEAD", ""))
  here = play = ""
  for part, name, *said in re.findall(r"(?m)^\[([\w-]+)\]$|^([\w-]+) = '|^(?:see|gone|press|point)\S* (.+)|grep [^|']*'([^']+)'", ran("git", "show", ":check/stories.toml")):
    here, play, said = part or here, name or play, max(re.split(r"[^\w ,'-]+", "".join(said)), key=len).strip()  # a pattern has signs of its own
    if len(said) > 9 and said in was and said not in now: yield f"{here}.{play}"

def keeps(**held):
  with open(PLAYED, "a") as file: file.write(json.dumps(held) + "\n")

def reads(yml):
  """A run whose file GitHub cannot read has no job and says nothing. Behind an alias actionlint knows no step, and says `type {}`"""
  got = subprocess.run(["uvx", "-q", "--from", "actionlint-py==1.7.12.24", "actionlint", "-shellcheck=", "-pyflakes=", "-oneline", "-ignore", r"type \{\}", "-"], input=yml, capture_output=True, text=True)
  if got.returncode: sys.exit(f"REFUSED: GitHub cannot read this workflow: {(got.stdout or got.stderr)[:900]}")
  return yml

def owes():
  paths, gone = (ran("git", "diff", "--cached", "--name-only", "--no-renames", "--diff-filter=" + how, "HEAD").split() for how in "dD")
  for one in paths: one.startswith(".github/workflows/") and reads(ran("git", "show", ":" + one))
  held = [json.loads(row) for row in PLAYED.read_text().splitlines()] if PLAYED.exists() else []
  some = any(re.fullmatch(RUNS + r"|check/stories\.toml", one) for one in paths)
  now, was = (marked(rev) if some else {} for rev in ("", "HEAD"))
  other = [name for name, mark in now.items() if mark not in was.values()]
  new = [name for name in other if now[name] not in {one.get("play") for one in held if one.get("times", 0) > 11}]
  own = {path: ran("git", "rev-parse", ":" + path) for path in paths if re.match(ALL, path)}
  paths = [one for path in paths for one in ([f"{path}:{name}" for name in other if now[name][:40] not in "".join(was.values())] * (path == "check/stories.toml") or [path])]
  into = " ".join(["--", *paths, *gone])
  steps = needs.stories() if new else {}
  slow = [name for name in new if re.search(r"/tests/|check/test_", steps[name][1])]  # a program of tests takes a minute alone, so twelve on one core met their end
  for how, those in ("--alone ", slow), ("", [name for name in new if name not in slow]):
    if those: yield f"--times=12 {how}{' '.join(those)} {into}"
  if own and not any(own.items() <= one.get("all", {}).items() for one in held): yield f"--all {into}"
  elif drawn := [one for one in paths if re.match(r"crates/furb-client/widgets/\w+\.py$|kits/[\w-]+/window\.py$", one)]:
    since = max(time.time() - 1800, int(ran("git", "log", "-1", "--format=%ct", "--", *drawn) or 0))  # he may go on with his last lines while they play
    if not any(one.get("whole", 0) > since and {*drawn} <= one["all"].keys() for one in held): yield f"--all {into}"  # its words stand in stories of each owner
  elif not own and (texts := {path: ran("git", "rev-parse", ":" + path) for path in paths if re.match(r"(crates|kits|release)/.*\.(rs|py|sh)$", path)}):
    if lost := {*waits(texts)} - {one.get("name") for one in held if texts.items() <= one.get("beside", {}).items()}: yield f"{' '.join(sorted(lost))} {into}"

def fell(run):
  return {row.partition(":")[0] for rows in reds.reds(reds.gh("run", "view", run, "-R", REPO, "--log-failed"), "").values() for row in rows if row}

def room(many, places=range(18)):
  """All trials of this Mac share 18 of the twenty machines, so two of all go at once beside a search. A lock ends with who holds it."""
  held, said, at = {}, False, PLAYED.with_name("machines")
  at.mkdir(parents=True, exist_ok=True)
  with open(at / f"row{len(places)}", "w") as row:
    many and fcntl.flock(row, fcntl.LOCK_EX)  # who came first begins first. Some need none
    while True:
      for n in reversed(places):
        if len(held) == many: return held
        try: n in held or fcntl.flock(one := open(at / str(n), "w"), fcntl.LOCK_EX | fcntl.LOCK_NB) or held.update({n: one})
        except OSError: pass
      if not said: print(f"It waits for the trials before it, which `lsof {at}/*` names", flush=True)
      said = time.sleep(1) or True

def begins(said, tree, head):
  """The run of a trial, once it ended: the message of its commit is what `plan` says at a push"""
  held = room(min(18, len(said.get("linux") or ()) + (said.get("text", 0) + said.get("year", 0) + len(said.get("hand") or ()) + 1) // 2))  # the short jobs are over after half of the time
  branch = f"trial-{os.environ.get('FURB_NAME', 'hand')}-{time.time_ns()}-{os.getpid()}"  # by it its run and its claims are found, and whose it is
  sha = ran("git", "commit-tree", tree, "-p", head, stdin=json.dumps(said))
  signal.signal(signal.SIGTERM, lambda *_: sys.exit("It was stopped"))
  ran("git", "push", "-q", "origin", f"{sha}:refs/heads/{branch}")
  try:
    for _ in range(40):
      if run := reds.gh("run", "list", "-R", REPO, "--branch", branch, "--limit", 1, "--json", "databaseId", "--jq", ".[].databaseId").strip(): break
      time.sleep(3)
    else: sys.exit("GitHub began no run within two minutes: githubstatus.com says whether it is down")
  finally: ran("git", "push", "-q", "origin", "--delete", branch, fails=True)  # its run goes on by the commit
  try: reds.ends(run)
  except BaseException: ran("gh", "run", "cancel", run, "-R", REPO, fails=True); raise  # who waited for it is gone, and its machines are for others
  if claims := ran("git", "ls-remote", "origin", f"refs/claims/push-{branch}-*").split()[1::2]: ran("git", "push", "-q", "origin", "--delete", *claims)
  return run

def again(*those):
  """Which of these stories are red once more. Where no machine said it the trial ends here, since silence is no green."""
  got = subprocess.run([sys.executable, "-B", __file__, *those], capture_output=True, text=True, cwd=ROOT)
  red = {*re.findall(r"(?m)^RED (\S+)$", got.stdout)}
  if got.returncode and not red: sys.exit(f"Nobody could say whether these fall by chance, {' '.join(those)[:300]}: {got.stderr.strip()[-600:]}")
  return red

def main(words):
  if words == ["--commit"]: sys.exit("\n".join(f"REFUSED: red at GitHub it would stop the commits of everybody, so it plays there first:\n  python3 -B check/github.py {one}" for one in owes()) or 0)
  mac, whole, times = "--mac" in words, "--all" in words, next((one[8:] for one in words if one[:8] == "--times="), "")
  kills = " --kills" * ("--kills" in words)
  words = [one for one in words if one[:6] not in ("--mac", "--all", "--time", "--alon", "--kill")]
  names, paths = (words[:words.index("--")], words[words.index("--") + 1:]) if "--" in words else (words, [])
  if bool(names) == whole: sys.exit(__doc__)
  if not re.search(rf"github\.com[/:]{REPO}(\.git)?$", at := ran("git", "remote", "get-url", "origin").strip()): sys.exit(f"origin names {at}, where GitHub sees no push: git remote set-url origin https://github.com/{REPO}")
  if whole and not (paths or kills): sys.exit("No open file is named, so the last commit alone would play: name yours, as --all -- PATH ..")
  parts, given = [one.split(":") for one in paths if ":" in one], [one.partition(":")[0] for one in paths]
  paths = given and ran("git", "status", "--porcelain", "-uall", "--no-renames", "--", *given).split()[1::2]  # of a folder what is open in it
  if idle := [one for one in given if one != "." and not any((path + "/").startswith(one.rstrip("/") + "/") for path in paths)]: sys.exit(f"Nothing is open at {', '.join(idle)}, so the last commit alone would play")
  head, asked = ran("git", "rev-parse", "HEAD"), [*paths]
  back = [] if any(re.search(r"\.rs$|Cargo", one) for one in paths) else [one for one in paths if re.match(r"(crates|kits)/(?!.*/check\.py$)", one)]  # what needs no build
  with tempfile.TemporaryDirectory() as at:
    env = {"GIT_INDEX_FILE": at + "/index"}
    ran("git", "read-tree", head, **env)
    for one in [one for one in paths if not pathlib.Path(ROOT, one).exists()]: ran("git", "update-index", "--force-remove", one, **env); paths.remove(one)
    for path in paths:
      spans = [commit.spans_of(path, name, {**os.environ, **env}) for one, name in parts if one == path]
      text = commit.mine(path, spans, {**os.environ, **env}).decode() if spans else None  # else as it stands, since an image is no text
      ran("git", "update-index", "--add", "--cacheinfo", f"{100755 if os.access(pathlib.Path(ROOT, path), os.X_OK) else 100644},{ran('git', 'hash-object', '-w', *(['--stdin'] if text else ['--', path]), stdin=text)},{path}", **env)
    if needs.PROVE in paths: reads(pathlib.Path(ROOT, needs.PROVE).read_text())
    own, marks, tree = {path: ran("git", "rev-parse", ":" + path, **env) for path in paths}, marked(**env), ran("git", "write-tree", **env)
    if lost := [one for one in names if one not in marks]: sys.exit(f"No play is named {', '.join(lost)} in the last commit with your paths, so no machine is asked")
    if whole:
      said = needs.asks(lambda job: asked or None, lambda job: needs.reached(asked or None, "", head, **env) if mac or job == "linux" or "interpreter.lock" in str(asked) else {})  # a Mac alone builds one
      said |= {"plays": said["plays"] + kills, "since": dict.fromkeys(("Linux", "macOS"), "HEAD^" * bool(asked))}
    else:
      often, side = (f"check/times.py {times}/{times} taskset -c $SLOT python -B ", "2 --process-slot-var=SLOT") if times and not mac and "--alone" not in sys.argv else (f"check/times.py {times}{'/1' * ('--alone' in sys.argv)} python -B " * bool(times), "1" if times else "4")
      shares = 1 if mac else min(5, -(-len(names) // int(side[0])))
      deaf = "(uv run -q --with pyte python -B check/wall.py $1 --deaf && uv run -q --with pyte python -B check/play.py $1 --slow" + " && uv run -q --with pyte python -B check/times.py 16/2 python -B check/play.py $1 --held" * (not mac) + ")" if times and not kills else "true"
      said = {"mac" if mac else "linux": [" ".join(names[n::shares]) for n in range(shares)], "plays": PLAYS.replace("play.py $1 ", f"play.py $1{kills} ").replace("BACK", " ".join(back)).replace("TIMES", often).replace("SIDE", side).replace("DEAF", deaf)}
  run = begins(said, tree, head)
  print(f"run {run}, on {head[:9]}", flush=True)
  if whole:
    if (how := reds.gh("api", f"repos/{REPO}/actions/runs/{run}", "-q", ".conclusion").strip()) != "success":
      reds.shown({"databaseId": run})
      mine = fell(run) - fell(next(one for one in reds.pushes([]) if one["conclusion"] in ("failure", "success"))["databaseId"])
      if (left := mine & {*marked(head)}) and (chance := again("--times=12", *sorted(left))): mine -= chance - again("--times=3", "--alone", *sorted(chance), *words)  # one core alone can be too few for it on main too
      if mine or how != "failure": sys.exit(f"{how}. Red here and not on main: {', '.join(sorted(mine))}")
    if not kills: keeps(whole=time.time(), all=own)
    return print("Each story holds that holds on main")
  rows = [row.split("\t", 2)[-1][29:] for row in reds.gh("run", "view", run, "-R", REPO, "--log").strip().split("\n")]
  each = re.findall(r"(?ms)^(### (?!without).*?)^### end$", "\n".join(rows))  # what each machine says
  told, came = "".join(each).splitlines(), len(each) == shares
  print(*[row for row in told if not re.match(r"\d+ holds", row)] if came else rows[-60:], sep="\n")
  red = {row.split()[1] for row in told if row.startswith("RED ")}
  for one in {*names} & {*marks} - red if came and not kills else (): keeps(play=marks[one], times=int(times or 1), name=one, beside=own)
  if idle := {row.split()[2] for row in rows if row.startswith("### without ")} & {*names}: print(f"Green without your {' '.join(back)} too, so it shows nothing of that change: {' '.join(sorted(idle))}")
  if red or not came: sys.exit(f"Run {run} is red: {' '.join(one for one in names if one in red) or 'a machine of it said nothing'}")

if __name__ == "__main__": main(sys.argv[1:])
