"""reds.py COMMIT: waits until the run at GitHub that plays this commit has ended, and writes each story that is red there, with its owner and what stood there, and what fell as the site was laid with it. It ends with 0 when all is green.
reds.py [FILE]: what the last push that was played whole by prove.yml turned red, and each job that fell since in one that still plays, and the last run of pages.yml, as {owner: [rows]}. It prints nothing while all of it holds.

reds.py --chance: what fell at its first try in two runs of a day, as {owner: [rows]}.

reds.py --comes: the newest commit of main that may come to people: GitHub packed it, and nothing is red of it that can cost somebody his work. ready.py of its keeper and release.yml ask this, so another red holds no change away.

FILE is a kept log in place of the one at GitHub."""
import concurrent.futures, itertools, json, os, re, subprocess, sys, time

REPO = "uael/furb"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOLDS = r"(never-lost|comes-back|past-fits)\.|text: RED: kits/compact/|crates .*\.\.\. FAILED"  # what a session, a log, a kill or a long past stands on
FAULT = r"##\[error\]|^error|^Traceback|\bRED\b|BLIND|FAULT|FAILED|REFUSED|panicked|never came"
if "--help" in sys.argv: sys.exit(sys.modules["__main__"].__doc__)  # check/github.py takes it from here too

def gh(*words):
  """What GitHub answers. Now and then it refuses a log that it gives a moment later. All here share 5,000 asks an hour, and behind them it refuses everything until a moment that it names."""
  rests = [3, 20]
  while True:
    got = subprocess.run(["gh", *map(str, words)], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not got.returncode: return got.stdout.decode(errors="replace")
    if b"rate limit" in got.stderr:
      opens = re.search(r"(?is)x-ratelimit-remaining: 0\b.*?x-ratelimit-reset: (\d+)", asked("?per_page=1"))
      rest = max(1, int(opens[1]) + 1 - time.time()) if opens else 60
      print(f"GitHub answers this account no more until {time.strftime('%H:%M:%S', time.localtime(time.time() + rest))}, and this waits for it", file=sys.stderr, flush=True)
    elif rests: rest = rests.pop(0)
    else: sys.exit(f"gh {' '.join(map(str, words))[:200]}: {got.stderr.decode(errors='replace').strip()[-600:]}")
    time.sleep(rest)

def asked(path, mark=""): return subprocess.run(["gh", "api", "-i", f"repos/{REPO}/actions/runs{path}", "-H", f"If-None-Match: {mark}"], stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode(errors="replace")

def ends(run):
  """Waits for the end of a run. An ask with the mark of the last answer costs nothing while that stays."""
  mark = ""
  while not re.search(r'"status": ?"completed"', said := asked(f"/{run}", mark)):
    mark = (re.search(r"(?im)^etag: (\S+)", said) or ["", mark])[1]
    time.sleep(6)

def runs(flow, *how): return json.loads(gh("run", "list", "-R", REPO, "--workflow", flow, *how, "--json", "databaseId,conclusion,event,headSha,url,status,startedAt,updatedAt"))

def pushes(status, limit=30): return runs("prove.yml", "--event", "push", "--branch", "main", *status, "--limit", limit)

LAWS = {r"^site ": "designer", r"motion|check/(faces|hands|windows|lives)\.py": "client", r"check/engine\.py|^year |kits/(agents|compact|rules|skills)/": "engine", r"kits/": "kits"}
def whose(said): return next((who for form, who in LAWS.items() if re.search(form, said)), "dx")  # what has no story: its judge fell, or it broke before its plays

def fell(rows):
  """What a job with no story says of its end: each file whose law fell, with the law, else its last faults."""
  said = [row for row in rows if re.search(FAULT, row) and "xargs" not in row]  # and not the step that prints them
  laws = [f"{row}, {next((one for one in said[:n][::-1] if one[:4] == 'RED '), '')[:200]}" for n, row in enumerate(said) if row[:5] == "RED: "]
  laws += [f"RED: check/faces.py, {row[:200]}" for row in rows if re.match(r"\S+:\d+  \d+ more of ", row)]
  return laws or said[-5:] or ["it says no cause"]

def reds(log, where):
  """The rows `9 core comes-back.build: why` of check/wall.py."""
  mine, jobs = {}, {} if log.strip() else {"": []}
  for row in log.splitlines():  # `gh run view --log` puts the job and the step before each row
    job, text = re.match(r"(?:([^\t]+)\t[^\t]+\t(?=\ufeff?\d))?(?:\ufeff?\d\S+Z )?(.*)", row).groups("")
    jobs.setdefault(job, []).append(text)
  for job, rows in jobs.items():
    those = re.findall(r"(?m)^\d ([\w-]+|kits outside) ([\w-]+\.[^:\n]+: .+)$", "\n".join(rows))
    if not those and (len(jobs) == 1 or any("##[error]" in row for row in rows)): those = [(whose(f"{job} {row}"), f"{job}: {row}".removeprefix(": ")) for row in fell(rows)]
    for who, row in those:
      if row not in mine.setdefault(who, [where]): mine[who].append(row)
  return mine

def fallen(run):
  """The log of each job of a run that fell, in the form of `gh run view --log`. That one gives nothing before the run ends, up to 8 minutes behind its first red."""
  jobs = json.loads(gh("run", "view", run["databaseId"], "-R", REPO, "--json", "jobs"))["jobs"]
  return "".join(re.sub("(?m)^(?=.)", f"{job['name']}\tit\t", gh("api", f"repos/{REPO}/actions/jobs/{job['databaseId']}/logs")) for job in jobs if job["conclusion"] in ("failure", "timed_out"))

def newest():
  """A story that is red in two runs stands once, by the newer one."""
  told, met = {}, set()
  for run in pushes([], 60):
    if run["conclusion"] in ("cancelled", "skipped"): continue  # a push that waited gives its place to the next
    if run["conclusion"] == "success": break
    log = fallen(run)
    for who, rows in reds(log, f"{run['headSha'][:9]} {run['url']}").items() if log or run["status"] == "completed" else ():
      for row in rows[1:]:
        if (name := row.partition(": ")[0] if re.match(r"[\w-]+\.", row) else row) not in met: met.add(name); told.setdefault(who, rows[:1]).append(row)
    if run["status"] == "completed": break
  try:
    for page in pages():
      for who, (where, *rows) in reds(fallen(page), f"{page['headSha'][:9]} {page['url']}").items():
        first = told.setdefault(who, [where])[0]
        told[who] += [row + f", in {page['url']}" * (first != where) for row in rows]
  except SystemExit as why: told.setdefault("dx", ["HEAD"]).append(f"pages.yml: {why}")  # and what the plays turned red is told all the same
  return told

def pages():
  """The red runs of pages.yml that stand: the last, and the last that laid the site, since one behind a release only reads what is online."""
  over = [run for run in runs("pages.yml", "--limit", 20) if run["conclusion"] in ("success", "failure")]
  last, laid = over[:1], [run for run in over if run["event"] != "release"][:1]
  return [run for run in last + laid * (laid != last) if run["conclusion"] == "failure"]

def git(*words): return subprocess.run(["git", "-C", ROOT, *words], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)

def within(commit, later): return not git("merge-base", "--is-ancestor", commit, later).returncode

def ended(commit):
  """The first push that holds this commit and was not cancelled, once GitHub has played it."""
  since = time.time()
  if not (sha := git("rev-parse", "--verify", commit + "^{commit}").stdout.strip()): sys.exit(f"{commit} is no file and no commit")
  for limit in itertools.chain([300], itertools.repeat(30)):  # that of an older commit first, else a later push answers for it
    held = [run for run in pushes([], limit)[::-1] if run["conclusion"] not in ("cancelled", "skipped") and within(sha, run["headSha"])]
    if held and held[0]["status"] == "completed": return held[0]
    if held: since = time.time()  # between the end of one push and the list of the next none stands there
    if not held and time.time() - since > 60: sys.exit(f"No push to GitHub holds {sha[:9]}, so nothing plays it: push it")
    ends(held[0]["databaseId"]) if held else time.sleep(15)

def around(log):
  rows = [row for row in log.splitlines() if not re.match(r"##\[(end)?group\]", row)]
  return "\n".join([*(row[:300] for row in rows if row[:3] == "RED"), ""]) + "\n".join(rows[n] for n in sorted({m for n, row in enumerate(rows) if re.search(FAULT, row) for m in range(max(n - 16, 0), min(n + 10, len(rows)))}))

def shown(run):
  """Each red story of this run with what stood there, once, and the faults of a job that fell with none."""
  seen = set()
  for job in json.loads(gh("run", "view", run["databaseId"], "-R", REPO, "--json", "jobs"))["jobs"]:
    if job["conclusion"] != "failure": continue
    log = re.sub(r"(?m)^\ufeff?\S+Z ", "", gh("api", f"repos/{REPO}/actions/jobs/{job['databaseId']}/logs")).split("Post job cleanup.")[0]
    who = {row.partition(":")[0]: owner for owner, rows in reds(log, "").items() for row in rows}
    stories = [one.partition("\n") for one in re.split(r"(?m)^### ", log)[1:]] or [(job["name"], "", around(log))]
    for name, _, page in stories:
      stood = page.partition("\n##[group]")[0].strip()[:2500]
      if name not in seen: print(f"RED {who.get(name) or whose(name)} {name}, in {job['name']}\n{stood}\n")
      seen.add(name)

def chances():
  """No verdict shows it, since what holds at its second try is green."""
  who, way, name, met, told, its = {}, "", "", {}, {}, {}
  for row in open(os.path.join(ROOT, "check/stories.toml")):
    if one := re.match(r"\[([\w-]+)\]$|([\w-]+) = \W+([\w-]+) ", row): way = one[1] or way; name = f"{way}.{one[2]}"; who[name] = one[3]
    its.setdefault(name, []).append(row.strip("'\n"))
  day = time.strftime(">%FT%TZ", time.gmtime(time.time() - 86400))
  runs = [run for run in pushes(["-s", "completed", "--created", day], 300) if run["conclusion"] in ("success", "failure")]
  with concurrent.futures.ThreadPoolExecutor(16) as pool: logs = [*pool.map(lambda run: gh("run", "view", run["databaseId"], "-R", REPO, "--log"), runs)]
  for run, log in zip(runs, logs):
    for system, name, why in re.findall(r"(?m)^plays-(\w+).*?([\w-]+\.[\w-]+) was red: (.+)", log):
      if f" {name}: " not in log: met.setdefault(name, []).append((system, run["databaseId"], why))  # else it fell at its second try too, and `reds` tells it
  # A step that its play lacks by now was repaired since. One with a `\` is written in another way there.
  stands = lambda name, why: "\\" in (step := why.partition("at `")[2].partition("`: ")[0]) or not step or step in its.get(name, [])
  for name, all_ in sorted(met.items(), key=lambda one: -len(one[1])):
    if (those := [one for one in all_ if stands(name, one[2])])[1:]: told.setdefault(who.get(name, "dx"), []).append(f"{name} fell first {len(those)} times in {len(runs)} runs, on {' and '.join(sorted({one[0] for one in those}))}, last in run {those[0][1]}: {those[0][2][:160]}")
  return told

def comes():
  for run in pushes(["-s", "completed"]):
    if run["conclusion"] == "success": return run["headSha"]
    if run["conclusion"] != "failure": continue
    bad = [job["name"] for job in json.loads(gh("run", "view", run["databaseId"], "-R", REPO, "--json", "jobs"))["jobs"] if job["name"].startswith("packs") and job["conclusion"] not in ("success", "skipped")]
    red = [row for rows in reds(gh("run", "view", run["databaseId"], "-R", REPO, "--log-failed"), "").values() for row in rows if row]
    holds = bad + [one for one in red if re.match(HOLDS, one)]
    print(f"{run['headSha'][:9]} {'stays away for ' + ', '.join(holds) if holds else 'may come, though red: ' + ', '.join(red)}"[:400], file=sys.stderr, flush=True)
    if not holds: return run["headSha"]
  sys.exit("None of the last 30 pushes may come")

def main():
  if sys.argv[1:] == ["--comes"]: return print(comes())
  if sys.argv[1:] == ["--chance"]: return print(json.dumps(chances(), indent=1))
  if sys.argv[1:] and not os.path.exists(sys.argv[1]):
    run, site, why = ended(sys.argv[1]), [], ""
    try: site = [page for page in pages() if within(sys.argv[1], page["headSha"]) and within(page["headSha"], run["headSha"])]
    except SystemExit as refused: why = f"Whether the site is red is not known: {refused}"  # and what the plays said is told all the same
    bad = [run] * (run["conclusion"] != "success") + site
    for one in bad: shown(one)
    took = [time.mktime(time.strptime(run[at], "%Y-%m-%dT%H:%M:%SZ")) for at in ("startedAt", "updatedAt")]
    print(f"{run['conclusion']} in {took[1] - took[0]:.0f} s: {run['headSha'][:9]} {run['url']}", *(f"The site is red: {page['url']}" for page in bad if page != run), sep="\n")
    sys.exit(why or bool(bad))
  if told := reds(open(sys.argv[1]).read(), sys.argv[1]) if sys.argv[1:] else newest(): print(json.dumps(told, indent=1))

if __name__ == "__main__": main()
