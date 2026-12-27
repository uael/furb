"""day.py: whether the work in this repository gets better, keeps to what people want, and ends, by numbers of each day and with no model.

uv run -q .agents/skills/measure/day.py --table  answers that for a person who asks: each number of the last 24 hours beside the day before, from any folder and in ten seconds

uv run -q .agents/skills/measure/day.py          counts the last 24 hours, keeps them as a row of $FURB_PROJECT/days.jsonl, and says only what got worse than on the day before
uv run -q .agents/skills/measure/day.py --show   says each row
uv run -q .agents/skills/measure/day.py --grew   says how many tokens each owner added or took out, and changes nothing

A number that nobody could count is null, and `missing` says why. It is no zero, and is compared with nothing."""
# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken", "python-minifier==3.4.0"]
# ///
import calendar, collections, concurrent.futures, glob, json, os, pathlib, re, sqlite3, statistics, subprocess, sys, time, tomllib

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "check"))
import reds
HOME, DAY, MOST = os.environ["FURB_HOME"], 86400, 1.1  # a number of one day moves by chance, so only a tenth more is worse
BASE = "e9faaca6"  # since this commit each owner takes out what he adds, or the bound of all files would stop a repair
ASKED = {"Does it get better?": {"wait": "Minutes from a wish until it works", "again": "Of 100 wishes, those that a person came back to", "faults": "Defects that a person found before any of you", "repairs": "Of 100 commits, those that repair",
    "rework": "Of 100 lines that a repair replaced, those that another repair had written within a day", "red": "Of 100 whole runs on main, those that were red, where 8 are the most", "proof": "Minutes of a whole run on main",
    "answers": "Minutes until one owner has the answer of another, in nine of ten asks", "idle": "Of 100 minutes of work, those in which an agent only waited for a command", "usd": "Dollars at list price for each commit", "week": "Of 100 of a week of one account, what all sessions used in a day", "whole": "Tokens of the repository and of the kits beside it"},
  "Does it keep to what people want?": {"gives": "Of 100 commits, those that bring something new into what they use"}, "Does it end?": {"open": "Works that are open", "came": "Works that came", "ended": "Works that ended or were taken back"}}
SAYS, UP = {key: what for part in ASKED.values() for key, what in part.items()}, ("gives", "ended")  # of these more is better

def opened(path):
  if not os.path.getsize(path): raise ValueError("it is empty")
  return sqlite3.connect(f"file:{path}?mode=ro" + "&immutable=1" * (not os.path.exists(path + "-wal")), uri=True, timeout=5)

PROJECT = f"{HOME}/projects/{opened(HOME + '/index').execute('select id from project where folder = ?', (str(ROOT),)).fetchone()[0]}"  # the one of this folder, also for who asks from another

def git(*words): return subprocess.run(["git", *words], cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout.decode(errors="replace")

def used_by_people(path): return path.startswith(("crates/", "kits/", "clients/")) and not re.search(r"(\.md|\.lock|\.min\.py|/check\.py|/try\.py)$|/tests/", path)

def commits(since, until):
  """Each commit of a time: its letters, its second, its title and the files that it changed."""
  got = git("log", "--no-merges", f"--since={int(since)}", f"--until={int(until)}", "--name-only", "--format=%x00%H %ct %s").split("\0")[1:]
  return [(*(head := one.split("\n")[0].split(" ", 2))[:1], int(head[1]), head[2], one.split("\n")[2:-1]) for one in got]

def rework(since, until):
  """Of 100 lines that the repairs of a time replaced in what people use, those that another repair had written within the day before it, and the files that hold most of them. A line that comes back so often says that its idea is wrong."""
  fixes = [one for one in commits(since - DAY, until) if one[2][:5] == "fix: "]
  when = {sha: at for sha, at, *_ in fixes}
  def judged(one):
    sha, at, path = one
    gone = [f"-L{m[1]},+{m[2] or 1}" for m in re.finditer(r"(?m)^@@ -(\d+)(?:,(\d+))? ", git("diff", "-U0", "--no-renames", f"{sha}^", sha, "--", path)) if m[2] != "0"]
    wrote = re.findall(r"(?m)^\^?(\w{40}) \d+ \d+", git("blame", "--porcelain", f"--since={at - DAY}", *gone, f"{sha}^", "--", path)) if gone else []
    return path, len(wrote), sum(when.get(by, 0) >= at - DAY for by in wrote)
  with concurrent.futures.ThreadPoolExecutor(8) as pool: got = [*pool.map(judged, [(sha, at, path) for sha, at, _, paths in fixes if at >= since for path in paths if used_by_people(path)])]
  heavy = collections.Counter()
  for path, _, twice in got: heavy[path] += twice
  return round(100 * sum(heavy.values()) / whole) if (whole := sum(n for _, n, _ in got)) else None, [f"{path} {n}" for path, n in heavy.most_common(3) if n]

def bills(since, until):
  """The dollars that this project used at list price, and how much of a week of an account all sessions did, by the kit spending."""
  db = opened(HOME + "/spending/replies")
  (usd,), took = db.execute("select sum(usd) from reply join log on id = log where at >= ? and at < ? and json_extract(said, '$.project') = ?", (since, until, os.path.basename(PROJECT))).fetchone(), {}
  for who, at, share, ends in db.execute("select account, at, share, ends from share where kind = 'week' and at < ? order by at", (until,)):  # each week that began goes from what it had to its most
    low, high = took.get(one := (who, round(ends / 3600)), (share, share))
    took[one] = (max(low, share), max(high, share)) if at < since else (low, max(high, share))
  return usd, round(100 * sum(high - low for low, high in took.values())) if usd else None

def ran(log, since, until):
  """Seconds in which a reply or a command of one ran, and those of them in which only a command did. What never ended, as a server, is left out."""
  began, ends, runs, works, waits, last = {}, [], {"reply": 0, "bash": 0}, 0, 0, 0
  for row, at, kind, by, said in log.execute("select row, at, kind, by, substr(said, 1, 60) from log where at >= ? and at < ? and kind in ('reply', 'bash', 'done') order by row", (since, until)):
    if kind == "done":
      if one := began.pop(said.split('"')[3], None): ends += [(one[0], one[1], 1), (at, one[1], -1)]
    elif kind == "reply" or (by or "").startswith("reply"): began[f"{kind}{row}"] = at, kind
  for at, kind, step in sorted(ends):
    if runs["reply"] or runs["bash"]: works, waits = works + at - last, waits + (at - last) * (not runs["reply"])
    runs[kind], last = runs[kind] + step, at
  return works, waits

def used(since, until, missing):
  """The tokens of all replies of this project that ended in this time, those that were new and those of the past, when the first of its sessions was born, what ran() says of all, and how many seconds each ask of one agent to another waited, with who asked what. A copy holds the rows of its first one too, from before it was born."""
  new, past, first, works, waits, asked = 0, 0, time.time(), 0, 0, []
  for path in glob.glob(HOME + "/sessions/*/log"):
    try:
      log = opened(path)
      own, _ = json.loads(log.execute("select said from stands").fetchone()[0])
      if own["project"] != os.path.basename(PROJECT): continue
      first, since_ = min(first, own["born"]), max(since, own["born"])
      worked, waited = ran(log, since_, until)
      works, waits = works + worked, waits + waited
      for (said,) in log.execute("""select said from log where kind = 'done' and at >= ? and at < ? and said like '["done","reply%'""", (since_, until)):
        one = json.loads(said)[2]
        if isinstance(one, dict): new, past = new + sum(one.get(key) or 0 for key in ("new", "written", "out")), past + (one.get("read") or 0)
      asks = {f"ask{row}": (at, f"{own['name']} for {json.loads(said)[1]}: {json.loads(said)[3][:90]!r}") for row, at, said in log.execute("""select row, at, said from log where kind = 'ask' and at >= ? and at < ? and by != '' and said not like '["ask","@%' and said not like ?""", (since_, until, f'["ask","{own["name"]}"%'))}
      asked += [(at - asks[id][0], asks[id][1]) for at, said in log.execute("""select at, substr(said, 1, 30) from log where kind = 'done' and at >= ? and said like '["done","ask%'""", (since_,)) if (id := said.split('"')[3]) in asks]
    except (sqlite3.Error, ValueError, TypeError, KeyError) as why: missing.append(f"the log of {path.split('/')[-2]}: {why}")
  return new, past, first, works, waits, asked

def owned(files, sizes):
  """What each owner has of these sizes of files, by the line `Owns:` of the pages in $FURB_PROJECT/owners. A story counts for the owner that it names."""
  whose, of = {at: page.stem for page in pathlib.Path(PROJECT, "owners").glob("*.md") for row in page.read_text().splitlines() if row[:6] == "Owns: " for at in re.findall("`(.+?)`", row)}, collections.Counter()
  for path, tokens in sizes.items():
    told = [text for part in tomllib.loads(files[path].decode()).values() if isinstance(part, dict) for text in part.values() if isinstance(text, str)] if path == "check/stories.toml" else []
    for text in told: of[who if (who := text.split()[0]) in whose.values() else whose.get(f"kits/{who}/", "nobody")] += tokens * len(text) / sum(map(len, told))
    if not told: of[next((whose[at] for at in sorted(whose, key=len, reverse=True) if path.startswith(at)), "nobody")] += tokens
  return of

def sizes():
  """The whole of what git holds: this repository, whose bounds see nothing beside it, and each kit in a repository of its own. Then each bound with less than 1 % of its room left, and who has most of what it counts: he takes something out, since no bound goes up."""
  import bounds
  made, near, grew, nobody = {}, [], {}, []
  for folder in [str(ROOT), *sorted(os.path.dirname(path) for path in glob.glob(HOME + "/kits/*/.git"))]:
    os.chdir(folder)
    held = bounds.held(files := bounds.tree("HEAD"))
    made["furb" if folder == str(ROOT) else os.path.basename(folder)] = sum(held["all, tokens"].values())
    if folder == str(ROOT):
      most = bounds.bounds(files)
      near = [f"{key} ({left:,} left) of {'each' if key[:4] == 'all,' else owned(files, held[key]).most_common(1)[0][0]}" for key, top in most.items() if (left := top - sum(held[key].values())) < top / 100]
      nobody = [path for path in files if path in held["all, tokens"] and "nobody" in owned(files, {path: 1}) and path != "check/stories.toml"]
      now, was = owned(files, held["all, tokens"]), owned(old := bounds.tree(BASE), bounds.held(old)["all, tokens"])
      grew = {who: round(now[who] - was[who]) for who in sorted({*now, *was}) if round(now[who] - was[who])}
  return made, near, grew, nobody

def count(now):
  missing, since, second = [], now - DAY, lambda text: calendar.timegm(time.strptime(text, "%Y-%m-%dT%H:%M:%SZ"))
  def tried(what, f, none):
    try: return f()
    except (subprocess.CalledProcessError, OSError, sqlite3.Error, ValueError) as why: return missing.append(f"{what}: {why}") or none
  tasks = [one for (row,) in opened(PROJECT + "/tasks").execute("select row from task") if (one := json.loads(row))["at"] < now] if os.path.exists(PROJECT + "/tasks") else []
  over = [one for one in tasks if one["state"] != "open" and since <= (one["ended"] or one["changed"]) < now]
  done = [one for one in over if one["state"] == "done" and one.get("from")]  # what an agent lists for itself is no wish
  (new, past, first, works, waits, asked), (parts, near, grew, nobody) = used(since, now, missing), sizes()
  made = commits(since, now)
  landed = sum(at >= first for _, at, *_ in made)  # what was committed before these sessions cost them nothing
  if not done: missing.append("wait and again: no wish of the list ended")
  if not works: missing.append("idle: no reply ran")
  if not landed or not new: missing.append(f"tokens and past: {landed} commits since the first session here began, and {new} new tokens")
  each, of_100 = lambda n: round(n / landed) if landed and new else None, lambda n, whole: round(100 * n / whole) if whole else None
  runs = tried("red and proof", lambda: [one for one in reds.pushes([], 500) if one["conclusion"] in ("success", "failure") and since <= second(one["startedAt"]) < now], [])
  (twice, heavy), (usd, week) = tried("rework", lambda: rework(since, now), (None, [])), tried("usd and week", lambda: bills(since, now), (None, None))
  return {"at": round(now), "hour": time.strftime("%Y-%m-%d %H:%M", time.localtime(now)), "wait": round(statistics.median(one["ended"] - one["at"] for one in done) / 60) if done else None,
    "again": of_100(sum(one.get("again", 0) > 0 for one in done), len(done)), "faults": sum(int(one.get("faults") or 0) for one in tasks if one["at"] >= since), "repairs": of_100(sum(one[2][:5] == "fix: " for one in made), len(made)),
    "rework": twice, "red": of_100(sum(one["conclusion"] == "failure" for one in runs), len(runs)), "proof": round(statistics.median(second(one["updatedAt"]) - second(one["startedAt"]) for one in runs) / 60) if runs else None,
    "answers": round(statistics.quantiles([took for took, _ in asked], n=10)[-1] / 60) if len(asked) > 1 else None, "idle": of_100(waits, works), "usd": round(usd / landed, 2) if usd and landed else None, "week": week, "tokens": each(new), "past": each(past), "whole": sum(parts.values()),
    "gives": of_100(sum(one[2][:5] != "fix: " and any(map(used_by_people, one[3])) for one in made), len(made)), "open": sum(one["state"] == "open" or (one["ended"] or one["changed"]) >= now for one in tasks), "came": sum(one["at"] >= since for one in tasks), "ended": len(over),
    "of": {"wishes": len(done), "commits": landed, "repository": parts["furb"], "kits": len(parts) - 1}, "heavy": heavy, "waited": [f"{took / 60:.0f} minutes, {what}" for took, what in sorted(asked)[-3:] if took > 40 * 60], "nobody": nobody, "near": near, "grew": grew, "missing": missing}

def before(rows, now): return next((row for row in reversed(rows) if row["at"] <= now["at"] - DAY / 2), None)  # a count by hand is no day of its own
def is_worse(key, now, was): return now * MOST < was if key in UP else now > was * MOST

def table(rows, now):
  """The answer to whoever asks: each number beside the day before."""
  was, cell = before(rows, now) or {}, lambda n: "" if n is None else f"{n:,}"
  said = [f"| | {was.get('hour', 'the day before')} | {now['hour']} | |", "|---|--:|--:|---|"]
  for asks, part in ASKED.items():
    said.append(f"| **{asks}** | | | |")
    for key, what in part.items():
      a, b = was.get(key), now[key]
      said.append(f"| {what} | {cell(a)} | {cell(b)} | {'' if None in (a, b) else 'worse' if is_worse(key, b, a) else 'better' if is_worse(key, a, b) else 'the same'} |")
  return "\n".join(said + [f"\nWhat repairs replace most often: {', '.join(now['heavy'])}"] * bool(now["heavy"]) + [f"Not counted: {'; '.join(now['missing'])}"] * bool(now["missing"]))

def worse(rows):
  """What to look at now, in words."""
  *rows, now = rows
  told = [one.split(" (")[0] for row in rows[-1:] for one in row["near"]]
  full = [one for one in now["near"] if one.split(" (")[0] not in told]
  room = ["{2} has hardly any room left in {0}, and takes something out today".format(*one.rpartition(" of ")) for one in full]
  room += [f"{who} added {more:,} tokens since {BASE}, and takes out as much today" for who, more in now["grew"].items() if more > 300]  # less is a repair on its way
  room += [f"An owner waited long: {one}" for one in now["waited"]] + [f"No page names an owner of {', '.join(now['nobody'][:9])}"] * bool(now["nobody"])
  if not (last := before(rows, now)): return room
  said = room + [f"{now[key]:,} {what}, and {last[key]:,} on {last['hour']}{', most in ' * (key == 'rework')}{', '.join(now['heavy'] * (key == 'rework'))}" for key, what in SAYS.items() if key != "whole" and None not in (now[key], last.get(key)) and is_worse(key, now[key], last[key])]
  if (first := before(rows, last)) and now["whole"] > last["whole"] > first["whole"]: said.append(f"The whole grew two days in a row: {first['whole']:,}, {last['whole']:,}, {now['whole']:,} tokens")
  return said + [f"not counted any more: {SAYS[key]}" for key in SAYS if now.get(key) is None and last.get(key) is not None]

if __name__ == "__main__":
  path = pathlib.Path(PROJECT, "days.jsonl")
  rows = [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []
  if sys.argv[1:] == ["--show"]: sys.exit(print(*(json.dumps(row) for row in rows), sep="\n"))
  if sys.argv[1:] == ["--table"]: sys.exit(print(table(rows, count(time.time()))))
  if sys.argv[1:] == ["--grew"]: sys.exit(print(json.dumps(sizes()[2])))
  rows.append(count(time.time()))
  with path.open("a") as file: file.write(json.dumps(rows[-1]) + "\n")
  print(*worse(rows), sep="\n", end="")
