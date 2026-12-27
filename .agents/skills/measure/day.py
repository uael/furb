"""day.py: how the work in this repository goes, once a day and with no model: how long people wait, how much of the work only waits for a command, what is repaired, what a change costs, what they came back to, and how large the whole is.

uv run -q .agents/skills/measure/day.py          counts the last 24 hours, keeps them as a row of $FURB_PROJECT/days.jsonl, and says only what got worse than on the day before
uv run -q .agents/skills/measure/day.py --show   says each row
uv run -q .agents/skills/measure/day.py --grew   says how many tokens each owner added or took out, and changes nothing

A number that nobody could count is null, and `missing` says why. It is no zero, and is compared with nothing."""
# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken", "python-minifier==3.4.0"]
# ///
import collections, glob, json, os, pathlib, re, sqlite3, statistics, subprocess, sys, time, tomllib

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "check"))
import reds
HOME, PROJECT = os.environ["FURB_HOME"], os.environ["FURB_PROJECT"].rstrip("/")
DAY, MOST = 86400, 1.1  # a number of one day moves by chance, so only a tenth more is worse
BASE = "e9faaca6"  # since this commit each owner takes out what he adds, or the bound of all files would stop a repair
SAYS = {"wait": "minutes from a wish until it works", "again": "of 100 wishes, those that a person came back to", "faults": "defects that a person found before any of you", "repairs": "of 100 commits of three days, those that repair",
  "red": "of 100 whole runs on main, those that were red, where 8 are the most", "idle": "of 100 minutes of work, those in which an agent only waited for a command",
  "tokens": "new tokens for each commit", "past": "tokens of the past read again for each commit", "whole": "tokens of the repository and of the kits beside it"}

def titles(since):
  got = subprocess.run(["git", "log", "--no-merges", f"--since={int(since)}", "--format=%s"], cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True)
  return got.stdout.splitlines()

def opened(path):
  if not os.path.getsize(path): raise ValueError("it is empty")
  return sqlite3.connect(f"file:{path}?mode=ro" + "&immutable=1" * (not os.path.exists(path + "-wal")), uri=True, timeout=5)

def ran(log, since):
  """Seconds in which a reply or a command of one ran, and those of them in which only a command did. What never ended, as a server, is left out."""
  began, ends, runs, works, waits, last = {}, [], {"reply": 0, "bash": 0}, 0, 0, 0
  for row, at, kind, by, said in log.execute("select row, at, kind, by, substr(said, 1, 60) from log where at >= ? and kind in ('reply', 'bash', 'done') order by row", (since,)):
    if kind == "done":
      if one := began.pop(said.split('"')[3], None): ends += [(one[0], one[1], 1), (at, one[1], -1)]
    elif kind == "reply" or (by or "").startswith("reply"): began[f"{kind}{row}"] = at, kind
  for at, kind, step in sorted(ends):
    if runs["reply"] or runs["bash"]: works, waits = works + at - last, waits + (at - last) * (not runs["reply"])
    runs[kind], last = runs[kind] + step, at
  return works, waits

def used(since, missing):
  """The tokens of all replies of this project that ended since then, those that were new and those of the past, when the first of its sessions was born, and what ran() says of all. A copy holds the rows of its first one too, from before it was born."""
  new, past, first, works, waits = 0, 0, time.time(), 0, 0
  for path in glob.glob(HOME + "/sessions/*/log"):
    try:
      log = opened(path)
      own, _ = json.loads(log.execute("select said from stands").fetchone()[0])
      if own["project"] != os.path.basename(PROJECT): continue
      first = min(first, own["born"])
      worked, waited = ran(log, max(since, own["born"]))
      works, waits = works + worked, waits + waited
      for (said,) in log.execute("""select said from log where kind = 'done' and at >= ? and said like '["done","reply%'""", (max(since, own["born"]),)):
        one = json.loads(said)[2]
        if isinstance(one, dict): new, past = new + sum(one.get(key) or 0 for key in ("new", "written", "out")), past + (one.get("read") or 0)
    except (sqlite3.Error, ValueError, TypeError, KeyError) as why: missing.append(f"the log of {path.split('/')[-2]}: {why}")
  return new, past, first, works, waits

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
  made, near, grew = {}, [], {}
  for folder in [str(ROOT), *sorted(os.path.dirname(path) for path in glob.glob(HOME + "/kits/*/.git"))]:
    os.chdir(folder)
    held = bounds.held(files := bounds.tree("HEAD"))
    made["furb" if folder == str(ROOT) else os.path.basename(folder)] = sum(held["all, tokens"].values())
    if folder == str(ROOT):
      most = bounds.bounds(files)
      near = [f"{key} ({left:,} left) of {'each' if key[:4] == 'all,' else owned(files, held[key]).most_common(1)[0][0]}" for key, top in most.items() if (left := top - sum(held[key].values())) < top / 100]
      now, was = owned(files, held["all, tokens"]), owned(old := bounds.tree(BASE), bounds.held(old)["all, tokens"])
      grew = {who: round(now[who] - was[who]) for who in sorted({*now, *was}) if round(now[who] - was[who])}
  return made, near, grew

def count(now):
  missing, since = [], now - DAY
  tasks = [json.loads(row) for (row,) in opened(PROJECT + "/tasks").execute("select row from task")] if os.path.exists(PROJECT + "/tasks") else []
  done = [one for one in tasks if one["state"] == "done" and one["ended"] >= since and one.get("from")]  # what an agent lists for itself is no wish
  (new, past, first, works, waits), (parts, near, grew) = used(since, missing), sizes()
  last, landed = titles(now - 3 * DAY), len(titles(max(since, first)))  # what was committed before these sessions cost them nothing
  if not done: missing.append("wait and again: no wish of the list ended")
  if not works: missing.append("idle: no reply ran")
  if not landed or not new: missing.append(f"tokens and past: {landed} commits since the first session here began, and {new} new tokens")
  each = lambda n: round(n / landed) if landed and new else None
  try: whole = [one["conclusion"] for one in reds.pushes([], 500) if one["conclusion"] in ("success", "failure") and one["startedAt"] > time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(since))]
  except (subprocess.CalledProcessError, OSError) as why: whole = missing.append(f"red: {why}") or []
  return {"at": round(now), "hour": time.strftime("%Y-%m-%d %H:%M", time.localtime(now)), "wait": round(statistics.median(one["ended"] - one["at"] for one in done) / 60) if done else None,
    "again": round(100 * sum(one.get("again", 0) > 0 for one in done) / len(done)) if done else None, "faults": sum(int(one.get("faults") or 0) for one in tasks if one["at"] >= since), "repairs": round(100 * sum(one[:5] == "fix: " for one in last) / len(last)) if last else None,
    "red": round(100 * whole.count("failure") / len(whole)) if whole else None, "idle": round(100 * waits / works) if works else None, "tokens": each(new), "past": each(past), "whole": sum(parts.values()), "of": {"wishes": len(done), "commits": landed, "repository": parts["furb"], "kits": len(parts) - 1}, "near": near, "grew": grew, "missing": missing}

def worse(rows):
  """What to look at now, in words."""
  *rows, now = rows
  told = [one.split(" (")[0] for row in rows[-1:] for one in row["near"]]
  full = [one for one in now["near"] if one.split(" (")[0] not in told]
  room = ["{2} has hardly any room left in {0}, and takes something out today".format(*one.rpartition(" of ")) for one in full]
  room += [f"{who} added {more:,} tokens since {BASE}, and takes out as much today" for who, more in now["grew"].items() if more > 300]  # less is a repair on its way
  before = lambda one: next((row for row in reversed(rows) if row["at"] <= one["at"] - DAY / 2), None)  # a count by hand is no day of its own
  if not (last := before(now)): return room
  said = room + [f"{now[key]:,} {what}, and {last[key]:,} on {last['hour']}" for key, what in SAYS.items() if key != "whole" and None not in (now[key], last.get(key)) and now[key] > last[key] * MOST]
  if (first := before(last)) and now["whole"] > last["whole"] > first["whole"]: said.append(f"The whole grew two days in a row: {first['whole']:,}, {last['whole']:,}, {now['whole']:,} tokens")
  return said + [f"not counted any more: {SAYS[key]}" for key in SAYS if now[key] is None and last.get(key) is not None]

if __name__ == "__main__":
  path = pathlib.Path(PROJECT, "days.jsonl")
  rows = [json.loads(row) for row in path.read_text().splitlines()] if path.exists() else []
  if sys.argv[1:] == ["--show"]: sys.exit(print(*(json.dumps(row) for row in rows), sep="\n"))
  if sys.argv[1:] == ["--grew"]: sys.exit(print(json.dumps(sizes()[2])))
  rows.append(count(time.time()))
  with path.open("a") as file: file.write(json.dumps(rows[-1]) + "\n")
  print(*worse(rows), sep="\n", end="")
