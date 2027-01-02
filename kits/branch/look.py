"""What git says of the branch of a folder, and GitHub of its pull request."""
import hashlib, json, os, re, subprocess, sys, time

def run(folder, *words, need=True, most=None, **env):
  got = subprocess.run(words, timeout=most, cwd=os.path.expanduser(folder), capture_output=True, text=True, errors="replace", input="", env={**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GH_PROMPT_DISABLED": "1", **env})
  if got.returncode and need: sys.exit(got.stderr.strip() or f"{words[0]} ended with {got.returncode}")
  return got.stdout
def git(folder, *words, **more): return run(folder, "git", "-c", "core.quotePath=off", *words, **more)

def checks(rows):
  """How a pull request stands: the checks that failed with their pages, else whether some still run. One that ran again counts by its last try."""
  last = {}
  for one in rows or []:
    how = one.get("conclusion") if one.get("status") == "COMPLETED" else one.get("state")
    last[one.get("workflowName"), one.get("name") or one.get("context")] = how or "PENDING", one.get("detailsUrl") or one.get("targetUrl") or ""
  bad = [[name, page] for (_, name), (how, page) in last.items() if how not in ("PENDING", "EXPECTED", "SUCCESS", "NEUTRAL", "SKIPPED", "STALE")]
  return {"bad": bad, "run": sum(how in ("PENDING", "EXPECTED") for how, _ in last.values()), "all": len(last)}

def view(folder, *which, most=None):
  got = json.loads(run(folder, "gh", "pr", "view", *which, "--json", "number,title,url,state,isDraft,mergeable,headRefOid,baseRefName,statusCheckRollup", most=most))
  got["checks"] = checks(got.pop("statusCheckRollup"))
  return got

def kept(url):
  os.makedirs(os.environ["FURB_PROJECT"], exist_ok=True)
  return f'{os.environ["FURB_PROJECT"]}/git-repair-{hashlib.sha256(url.encode()).hexdigest()[:12]}'

def counts(url, tries):
  """The count of repairs that its agent leaves for the window."""
  with open(kept(url), "w") as file: file.write(str(tries))

def merge(folder, url, head):
  """Merge by the press of a person, the commit that was looked at and no other."""
  got = view(folder, url)
  if got["checks"]["bad"] or got["checks"]["run"]: sys.exit(f"not merged: {'a check fails' if got['checks']['bad'] else 'checks still run'}")
  how = json.loads(run(folder, "gh", "repo", "view", url.rsplit("/", 2)[0], "--json", "viewerDefaultMergeMethod"))["viewerDefaultMergeMethod"]
  run(folder, "gh", "pr", "merge", url, f"--{how.lower()}", "--match-head-commit", head)
  return "merged"

def repairs(url):
  """Of an agent that looked in the last quarter of an hour."""
  try:
    path = kept(url)
    if time.time() - os.path.getmtime(path) > 900: return 0
    with open(path) as file: return int(file.read())
  except (OSError, ValueError): return 0

def pull(folder, branch):
  """The pull request of the branch, which GitHub is asked once a minute at most for all windows. Where it is slow the last answer stands, since furb ends a look after 10 seconds and the branch would go with it."""
  os.makedirs(os.environ["FURB_PROJECT"], exist_ok=True)
  path = f'{os.environ["FURB_PROJECT"]}/git-pull-{hashlib.sha256(folder.encode()).hexdigest()[:12]}.json'  # a project can hold several repositories with one name of a branch in all
  was = None
  try:
    with open(path) as file: had = json.load(file)
    if had["branch"] == branch: was = had["pull"]
    if had["branch"] == branch and time.time() - had["at"] < 60: return had["pull"] and {**had["pull"], "repairs": repairs(had["pull"]["url"])}
  except (OSError, ValueError): pass
  try: got = view(folder, most=5)
  except subprocess.TimeoutExpired: got = was
  except (OSError, ValueError, SystemExit): got = None  # no gh, nobody signed in, or no pull request: the branch stands there all the same
  with open(path + str(os.getpid()), "w") as file: json.dump({"branch": branch, "at": time.time(), "pull": got}, file)
  os.replace(file.name, path)
  return got and {**got, "repairs": repairs(got["url"])}

def fresh(top):
  """Each file that no commit has ever had, as [path, its lines, 0]."""
  made = []
  for path in git(top, "ls-files", "--others", "--exclude-standard").splitlines()[:500]:
    try:
      with open(os.path.join(top, path), "rb") as file: text = file.read(1 << 20)
      made.append([path, text.count(b"\n") + (text[-1:] not in (b"", b"\n")), 0])  # as git and the side count a last row with no end
    except OSError: pass  # a link to nowhere, or gone by now
  return made

def stands(folder):
  """The branch, how many lines differ from its last commit, and its pull request."""
  rows = git(folder, "status", "--porcelain=v2", "--branch", "--untracked-files=all", "--ignore-submodules", need=False).splitlines()
  if not rows: return None
  head = dict(row[2:].split(" ", 1) for row in rows if row[:1] == "#")
  born = head["branch.oid"] != "(initial)"
  lines = [row.split("\t")[:2] for row in git(folder, "diff", "--no-ext-diff", "--numstat", *["HEAD"] * born).splitlines()]
  more, less = (sum(int(n) for n in side if n.isdigit()) for side in (zip(*lines) if lines else ((), ())))
  if any(row[:1] == "?" for row in rows): more += sum(lines for _, lines, _ in fresh(git(folder, "rev-parse", "--show-toplevel").strip()))
  branch = head["branch.head"] if head["branch.head"][0] != "(" else head["branch.oid"][:9]
  return {"branch": branch, "files": sum(row[:1] != "#" for row in rows), "more": more, "less": less, "ahead": head.get("branch.ab", ""), "pull": pull(folder, branch) if "branch.upstream" in head else None}

def altered(folder):
  """The top of the repository, and each file that no commit has yet, also one that a command changed, as [path, lines that came, lines that went], the last one first."""
  top = git(folder, "rev-parse", "--show-toplevel", need=False).strip()
  if not top: return None
  born = git(top, "rev-parse", "--verify", "-q", "HEAD", need=False)
  made = [[path, *(int(n) if n.isdigit() else 0 for n in counts)] for *counts, path in (row.split("\t") for row in git(top, "diff", "--no-ext-diff", "--no-renames", "--ignore-submodules", "--numstat", *["HEAD"] * bool(born)).splitlines())]
  made += fresh(top)
  def when(one):
    try: return os.stat(os.path.join(top, one[0])).st_mtime
    except OSError: return 0
  return [top, [[os.path.join(top, path), *counts] for path, *counts in sorted(made, key=when, reverse=True)[:500]]]

def branches(folders):
  """The branch of each folder, read from its files, since a git for each session would be many processes."""
  made = {}
  for folder in folders:
    at = os.path.expanduser(folder)
    while at != os.path.dirname(at) and not os.path.exists(os.path.join(at, ".git")): at = os.path.dirname(at)
    try:
      own = os.path.join(at, ".git")
      if os.path.isfile(own):
        with open(own) as file: own = os.path.join(at, file.read().partition("gitdir:")[2].strip())
      with open(os.path.join(own, "HEAD")) as file: head = file.read().strip()
    except OSError: continue
    if head[:16] == "ref: refs/heads/": made[folder] = head[16:]
  return made

def back(folder, at):
  """What moved here since a time, and what is not committed, or nothing."""
  moved = [row for row in git(folder, "reflog", "--date=unix", "--format=%gd %h %gs", "-30", need=False).splitlines() if int((re.search(r"@\{(\d+)", row) or [0, 0])[1]) > at]
  if not moved: return ""
  return "While you were away HEAD moved, the newest first:\n" + "\n".join(re.sub(r"^\S+ ", "", row) for row in moved) + "\n" + "\n".join(git(folder, "status", "--short", "--branch").splitlines()[:20])
