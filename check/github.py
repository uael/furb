"""github.py: plays stories of the last commit, with your open files, on the machines of the whole run at GitHub, and prints what stood there.

python3 -B check/github.py [--mac] [--times=12 [--alone]] way.name .. [-- PATH ..]     on Linux. --mac only for what Linux cannot say: the account has five
A PATH is also one name of a file, as check/stories.toml:PART.NAME, and what others have open in it stays out.
With --times each plays so often at once on one core of its own, where a play falls that goes on before the act before it has ended. With --alone one after the other on all cores, for a play with a browser or a busy machine. Beside them it plays once on a furb with nobody in it, where a green one is BLIND, and once with --slow, a rest before each act, where a `see` of what stood there already is STALE: both are red.
Beside a change of the product that needs no build each plays once more without it, and one that is green then is named.
python3 -B check/github.py --all -- PATH ..     every story, the laws of the job `text` and what `ALSO` names for a PATH, for a change of what all stand on. What main has red already is not yours.
With --kills the daemon dies at moments of chance, as each night.
python3 -B check/github.py --commit     what the index still owes, for the hook
It pushes one commit to a branch that goes once its run began, and touches neither the tree nor its index."""
import hashlib, json, os, pathlib, re, subprocess, sys, tempfile, time
import reds
from reds import REPO, ROOT
from steps import steps_of
sys.path.append(ROOT + "/.agents/skills/contribute")
import commit

PLAYED = pathlib.Path.home() / ".cache/furb/played.jsonl"  # what held there, for each clone here
RUNS = r"(?:check|release|kits/[\w-]+/tests)/[\w/-]+\.(?:py|sh)"  # what a story runs is a part of it
ALSO = {"hand": r"crates/furb-(client|tui)/|check/(play|steps|motion|smooth)\.py$", "app": r"apps/(?!.*\.md$)"}  # the jobs that `--all` adds for these paths, and `text` for each
ALL = r"crates/furb-agent/(text/engine|interpreter/\w+)\.py$|kits/providers/(agent|ask)\.py$|check/(maker/|(play|steps|motion|service)\.py$)|" + ALSO["app"]  # a change of one turns stories of other owners red
# A changed text asks for a new image of the interpreter: the first play makes it for all
PLAYS = """uv run -q --with pyte python -B check/play.py work-day.thin > /dev/null 2>&1 || true
          plays() { DEAF > "$RUNNER_TEMP/deaf.$1" & uv run -q --with pyte python -B TIMEScheck/play.py $1 > "$RUNNER_TEMP/$1" 2>&1 || echo "RED $1" >> "$RUNNER_TEMP/$1"; wait $! || { cat "$RUNNER_TEMP/deaf.$1"; echo "RED $1"; } >> "$RUNNER_TEMP/$1"; }
          export -f plays; printf '%s\\n' NAMES | xargs -P SIDE -n 1 bash -c 'plays "$0"'
          for one in NAMES; do echo "### $one"; cat "$RUNNER_TEMP/$one"; done; echo "### end"
          for one in BACK; do git checkout -q HEAD^ -- "$one" || rm -f "$one"; done
          [ -z "BACK" ] || { again() { uv run -q --with pyte python -B check/play.py $1 > /dev/null 2>&1 && echo "### without $1"; }; export -f again
            again work-day.thin; printf '%s\\n' NAMES | xargs -P 4 -n 1 bash -c 'again "$0"'; } || true
"""

def ran(*words, stdin=None, fails=False, **env):
  got = subprocess.run([*map(str, words)], input=stdin, capture_output=True, text=True, env={**os.environ, **env}, cwd=ROOT)
  if got.returncode and not fails: sys.exit(f"{' '.join(map(str, words))[:200]}: {got.stderr.strip()[-600:]}")
  return got.stdout.strip()

def plays(text, tree=""):
  """Each play of check/stories.toml by its name, with a mark of its steps, then of each program that they run. The python3 of a Mac reads no TOML. The year on a disk builds Rust, which the job `crates` alone can."""
  marks, blobs = {}, {path: blob for blob, path in re.findall(r"(\w{40})(?: 0)?\t(.+)", tree)}
  for part, rows in re.findall(r"(?ms)^\[([\w-]+)\]$(.*?)(?=^\[[\w-]+\]$|\Z)", text):
    for name, play in re.findall(r"(?ms)^([\w-]+) = (.*?)(?=^[\w-]+ = |\Z)", rows):
      steps = steps_of(play.strip().strip("'"))[1]
      if steps and "year.py --disk" not in "".join(steps): marks[f"{part}.{name}"] = hashlib.sha1("\n".join(steps).encode()).hexdigest() + "".join(blobs.get(one, "") for one in sorted({*re.findall(RUNS, "\n".join(steps))}))
  return marks

def waits(paths):
  """The stories that wait for words between quotes which the index takes out of these paths: what furb prints is read by stories of other owners too."""
  was, now = ("\n".join(re.findall('"(.+)"', "\n".join(ran("git", "show", f"{rev}:{one}", fails=True) for one in paths))) for rev in ("HEAD", ""))
  here = play = ""
  for part, name, *said in re.findall(r"(?m)^\[([\w-]+)\]$|^([\w-]+) = '|^(?:see|gone|press|point)\S* (.+)|grep [^|']*'([^']+)'", ran("git", "show", ":check/stories.toml")):
    here, play, said = part or here, name or play, max(re.split(r"[^\w ,'-]+", "".join(said)), key=len).strip()  # a pattern has signs of its own
    if len(said) > 11 and said in was and said not in now: yield f"{here}.{play}"

def marked(rev="", **env):  # one way for the trial and for the hook, or what held is asked for again
  return plays(ran("git", "show", rev + ":check/stories.toml", **env), ran("git", *(("ls-tree", "-r", rev) if rev else ("ls-files", "-s")), **env))

def keeps(**held):
  with open(PLAYED, "a") as file: file.write(json.dumps(held) + "\n")

def owes():
  paths = ran("git", "diff", "--cached", "--name-only", "--diff-filter=d", "HEAD").split()
  held = [json.loads(row) for row in PLAYED.read_text().splitlines()] if PLAYED.exists() else []
  some = any(re.fullmatch(RUNS + r"|check/stories\.toml", one) for one in paths)
  now, was = (marked(rev) if some else {} for rev in ("", "HEAD"))
  other = [name for name, mark in now.items() if mark not in was.values()]
  new = [name for name in other if now[name] not in {one.get("play") for one in held if one.get("times", 0) > 11}]
  own = {path: ran("git", "rev-parse", ":" + path) for path in paths if re.match(ALL, path)}
  paths = [one for path in paths for one in ([f"{path}:{name}" for name in other if now[name][:40] not in "".join(was.values())] * (path == "check/stories.toml") or [path])]
  if new: yield f"--times=12 {'--alone ' * any(re.match('kits/.*/tests/', one) for one in paths)}{' '.join(new)} -- {' '.join(paths)}"
  if own and not any(own.items() <= one.get("all", {}).items() for one in held): yield f"--all -- {' '.join(paths)}"
  elif drawn := [one for one in paths if re.match(r"crates/furb-client/widgets/\w+\.py$|kits/[\w-]+/window\.py$", one)]:
    since = max(time.time() - 1800, int(ran("git", "log", "-1", "--format=%ct", "--", *drawn) or 0))  # he may go on with his last lines while they play
    if not any(one.get("whole", 0) > since and {*drawn} <= one["all"].keys() for one in held): yield f"--all -- {' '.join(paths)}"  # its words stand in stories of each owner
  elif not own and (texts := {path: ran("git", "rev-parse", ":" + path) for path in paths if re.match(r"(crates|kits|release)/.*\.(rs|py|sh)$", path)}):
    if lost := {*waits(texts)} - {one.get("name") for one in held if texts.items() <= one.get("beside", {}).items()}: yield f"{' '.join(sorted(lost))} -- {' '.join(paths)}"

def fell(run):
  return {row.partition(":")[0] for rows in reds.reds(reds.gh("run", "view", run, "-R", REPO, "--log-failed"), "").values() for row in rows if row}

def main(words):
  if words == ["--commit"]: sys.exit("\n".join(f"REFUSED: red at GitHub it would stop the commits of everybody, so it plays there first:\n  python3 -B check/github.py {one}" for one in owes()) or 0)
  job, whole, times = "plays-mac" if "--mac" in words else "plays-linux", "--all" in words, next((one[8:] for one in words if one[:8] == "--times="), "")
  kills = " --kills" * ("--kills" in words)
  words = [one for one in words if one[:6] not in ("--mac", "--all", "--time", "--alon", "--kill")]
  names, paths = (words[:words.index("--")], words[words.index("--") + 1:]) if "--" in words else (words, [])
  if bool(names) == whole: sys.exit(__doc__)
  if not re.search(rf"github\.com[/:]{REPO}(\.git)?$", at := ran("git", "remote", "get-url", "origin").strip()): sys.exit(f"origin names {at}, where GitHub sees no push: git remote set-url origin https://github.com/{REPO}")
  if whole and not (paths or kills): sys.exit("No open file is named, so the last commit alone would play: name yours, as --all -- PATH ..")
  parts, given = [one.split(":") for one in paths if ":" in one], [one.partition(":")[0] for one in paths]
  paths = given and ran("git", "status", "--porcelain", "-uall", "--no-renames", "--", *given).split()[1::2]  # of a folder what is open in it
  if idle := [one for one in given if one != "." and not any((path + "/").startswith(one.rstrip("/") + "/") for path in paths)]: sys.exit(f"Nothing is open at {', '.join(idle)}, so the last commit alone would play")
  if whole: job = "|".join([job, "text", *(one for one, sign in ALSO.items() if any(re.match(sign, path) for path in paths))])
  prove, head, branch = ".github/workflows/prove.yml", ran("git", "rev-parse", "HEAD"), f"try-{time.time_ns()}"  # new for each, since its run and its claims are found by it
  yml = re.sub(rf"(?m)^(  (?!{job}|packs)[\w-]+:.*\n)(?=    )", r"\1    if: false\n", pathlib.Path(ROOT, prove).read_text().replace("branches: [main]", f"branches: [{branch}]").replace("uv run -q check/bounds.py", "true"))  # the hook judges the bounds
  back = [] if any(re.search(r"\.rs$|Cargo", one) for one in paths) else [one for one in paths if re.match(r"(crates|kits)/(?!.*/check\.py$)", one)]  # what needs no build
  if whole:
    yml = yml.replace("strategy.job-total }}\n", "strategy.job-total }}" + kills + "\n")
    if any("apps/mac/tests/" in one for one in paths): yml = yml.replace("run: python3 -B apps/mac", "run: for n in 1 2 3; do yes > /dev/null & done; python3 -B apps/mac")  # where a play that holds by chance falls
  else:
    often, side = (f"check/times.py {times}/{times} taskset -c $SLOT python -B ", "4 --process-slot-var=SLOT") if times and job == "plays-linux" and "--alone" not in sys.argv else (f"check/times.py {times}{'/1' * ('--alone' in sys.argv)} python -B " * bool(times), "1" if times else "4")
    shares = 1 if job == "plays-mac" else min(5, -(-len(names) // int(side[0])))
    those = PLAYS.replace("play.py $1 ", f"play.py $1{kills} ").replace("NAMES", "${{ matrix.share }}").replace("BACK", " ".join(back)).replace("TIMES", often).replace("SIDE", side).replace("DEAF", "(uv run -q --with pyte python -B check/wall.py $1 --deaf && uv run -q --with pyte python -B check/play.py $1 --slow)" if times and not kills else "true")
    yml = re.sub(r'share: (\[.*?\]|"\$.*?")', "share: " + json.dumps([" ".join(names[n::shares]) for n in range(shares)]), re.sub(r"uv run .*check/wall\.py --part=.*job-total \}\}\n", lambda _: those, yml))
  with tempfile.TemporaryDirectory() as at:
    env = {"GIT_INDEX_FILE": at + "/index"}
    ran("git", "read-tree", head, **env)
    for one in [one for one in paths if not pathlib.Path(ROOT, one).exists()]: ran("git", "update-index", "--force-remove", one, **env); paths.remove(one)
    for path in {*paths, prove}:
      spans = [commit.spans_of(path, name, {**os.environ, **env}) for one, name in parts if one == path]
      text = yml if path == prove else commit.mine(path, spans, {**os.environ, **env}).decode() if spans else None  # as it stands, since an image is no text
      ran("git", "update-index", "--add", "--cacheinfo", f"100644,{ran('git', 'hash-object', '-w', *(['--stdin'] if text else ['--', path]), stdin=text)},{path}", **env)
    own, marks = {path: ran("git", "rev-parse", ":" + path, **env) for path in paths}, marked(**env)
    if lost := [one for one in names if one not in marks]: sys.exit(f"No play is named {', '.join(lost)} in the last commit with your paths, so no machine is asked")
    sha = ran("git", "commit-tree", ran("git", "write-tree", **env), "-p", head, "-m", "Stories play on a machine of their own")
  ran("git", "push", "-q", "origin", f"{sha}:refs/heads/{branch}")
  try:
    for _ in range(40):
      if run := ran("gh", "run", "list", "-R", REPO, "--branch", branch, "--limit", 1, "--json", "databaseId", "--jq", ".[].databaseId"): break
      time.sleep(3)
    else: sys.exit("GitHub began no run within two minutes: githubstatus.com says whether it is down")
  finally: ran("git", "push", "-q", "origin", "--delete", branch, fails=True)  # its run goes on by the commit, so who is killed as he waits leaves no branch
  while ran("gh", "api", f"repos/{REPO}/actions/runs/{run}", "-q", ".status", fails=True) != "completed": time.sleep(6)  # `gh run watch` asks four things each time, and all agents here share 5,000 an hour
  if claims := ran("git", "ls-remote", "origin", f"refs/claims/push-{branch}-*").split()[1::2]: ran("git", "push", "-q", "origin", "--delete", *claims)
  print(f"run {run}, on {head[:9]}", flush=True)
  if whole:
    if (how := ran("gh", "api", f"repos/{REPO}/actions/runs/{run}", "-q", ".conclusion")) != "success":
      reds.shown({"databaseId": run})
      mine = fell(run) - fell(next(one for one in reds.pushes([]) if one["conclusion"] in ("failure", "success"))["databaseId"])
      if mine or how != "failure": sys.exit(f"{how}. Red here and not on main: {', '.join(sorted(mine))}")
    if not kills: keeps(whole=time.time(), all=own)
    return print("Each story holds that holds on main")
  rows = [row.split("\t", 2)[-1][29:] for row in ran("gh", "run", "view", run, "-R", REPO, "--log").split("\n")]
  each = re.findall(r"(?ms)^(### (?!without).*?)^### end$", "\n".join(rows))  # what each machine says
  told, came = "".join(each).splitlines(), len(each) == shares
  print(*[row for row in told if not re.match(r"\d+ holds", row)] if came else rows[-60:], sep="\n")
  red = {row.split()[1] for row in told if row.startswith("RED ")}
  for one in {*names} & {*marks} - red if came and not kills else (): keeps(play=marks[one], times=int(times or 1), name=one, beside=own)
  if idle := {row.split()[2] for row in rows if row.startswith("### without ")} & {*names}: print(f"Green without your {' '.join(back)} too, so it shows nothing of that change: {' '.join(sorted(idle))}")
  sys.exit(bool(red) or not came)

if __name__ == "__main__": main(sys.argv[1:])
