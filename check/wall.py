"""The wall: each story of check/stories.toml is red until its play ran green on the real program.

uv run -q --no-project -p 3.14 --with pyte python -B check/wall.py OWNER or STORY .. [--red] [--kills | --deaf]     with no name GitHub plays all, and --here does it on this machine

It builds furb, plays all and the check.py of each kit outside, and prints for each owner how many are green, red and without a play, then the first reds in the order in which he meets them. A play that was not red like that at the last wall
goes once more with less beside it, so a loaded machine makes no red, and the wall says why it was red at first. target/wall.jsonl keeps each count with its hour, and target/wall.json why each red is red. --red plays what was red there. --kills ends the daemon at moments of chance while each play goes on.
--deaf plays them on a furb with nobody in it, where each play that is green is blind. --part=2/8 is the share of the second of eight machines, as in prove.yml."""
import concurrent.futures, collections, contextlib, fcntl, itertools, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, tomllib
if "--deaf" in sys.argv: os.environ["FURB_PLAYED"] = str(pathlib.Path(__file__).resolve().parent / "deaf/furb")
import door, play

EXPERTS = "knowledge", "engine", "core", "client", "kits", "dx"
PLACES = int(os.environ.get("WALL", 9))  # how many plays and checks of kits run at once on a machine of 14 cores, for all walls together
FIRST = {"real": "work-day.thin", "window": "work-day.window"}  # without these no other play of that kind can hold, and each would wait for its time

def owner(story): return story.who if story.who in EXPERTS or (play.root / "kits" / story.who).is_dir() else "kits outside"

@contextlib.contextmanager
def place():
  """One of the places of this machine, which all walls share: so the wall of one kit goes at once between the plays of a whole one."""
  def takes(one):
    try: return fcntl.flock(one, fcntl.LOCK_EX | fcntl.LOCK_NB) is None
    except OSError: return False
  (at := play.root / "target/places").mkdir(parents=True, exist_ok=True)
  those = [open(at / str(n), "w") for n in range(PLACES)]
  try:
    while not any(map(takes, those)): time.sleep(0.2)
    yield
  finally:
    for one in those: one.close()

def judged(story, kills=0):
  try:
    with place(): return play.play(story, kills)
  except Exception as fault: return f"the play itself: {fault!r}", ""

def timed(story, kills=0):
  begun = time.time()
  return judged(story, kills), time.time() - begun

TOOK = json.loads(at.read_text()) if (at := play.root / "target/took.json").exists() else {}  # the seconds of each play at the last green run, which prove.yml lays there

def weight(story):
  """About how many seconds a play takes, so the longest begin first and no machine ends long after the others: what it took at the last green run, or a new one what it waits for, a check that it begins, and each step a little."""
  return TOOK.get(story.name) or sum(float(least or 0) + float(most or 0) / 3 + 15 * bool(re.search(r"check/|/check\.py|clients\.py|furb repair", step)) + 0.2 for step in story.steps for least, most in [re.match(r"(?:wait ([\d.]+)|\S+?/([\d.]+) )?", step).groups()])

def mine(plays, n, of, how=""):
  """What the machine n of so many plays. All cut the same row, the longest plays first, into pieces of about as many seconds, and each takes a free one by a ref at GitHub, which only one can make: so a slow machine takes fewer. With no CLAIMS, as for a stranger, who may make none, the pieces are dealt."""
  pieces, most = [[]], sum(map(weight, plays)) / of / 9
  for one in plays:
    if sum(map(weight, pieces[-1])) >= most: pieces.append([])
    pieces[-1].append(one)
  if not (claims := os.environ.get("CLAIMS")) or "--deaf" in sys.argv:
    for piece in pieces[n - 1::of]: yield from piece
    return
  env = {**os.environ, **door.apart(play.root)}
  git = lambda *words, said="": subprocess.run(["git", *words], cwd=play.root, env=env, input=said, capture_output=True, text=True)
  claims, me = claims + how, git("hash-object", "-w", "--stdin", said=f"{claims} {n}").stdout.strip()
  held, done, vain, said = {}, set(), 0, ""
  while vain < 9:
    before, rows = len(held), git("ls-remote", "origin", f"{claims}/*").stdout.splitlines()
    held |= {int(row.rpartition("/")[2]): row.split()[0] for row in rows}
    if new := [at for at in held if held[at] == me and at not in done]:  # what GitHub says and not how a push ended, so no piece is left by both
      vain = done.update(new) or 0
      for at in new: yield from pieces[at]
      continue
    if not (free := [at for at in range(len(pieces)) if at not in held]): return
    time.sleep(max(0, (vain := 0 if len(held) > before else vain + 1) - 1))
    said = git("push", "-q", "origin", f"{me}:{claims}/{free[(n - 1) % len(free)]}").stderr
  sys.exit(f"RED: GitHub gives out no plays: {said[-400:]}")

def told(kit):
  """The stories of a kit outside, each with why it is red: its lines `KIT way hour | words` in check.py, by what play.tells() printed of them. One of which nothing is printed never ran."""
  name, check, root = play.named(kit), kit / "check.py", os.environ.get("STILL", str(play.root))
  env = os.environ | {"PYTHONPATH": f"{root}/check", "FURB_ROOT": root, "PYTHONDONTWRITEBYTECODE": "1", "ALL_LAWS": "1"}
  with place(), tempfile.TemporaryFile("w+") as out:
    ran = subprocess.Popen(["uv", "run", "-q", "--no-project", "-p", "3.14", "--with", "pyte", "--with", "python-minifier", check], cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
    try: ended = f"check.py ended with {ran.wait(1200)}"
    except subprocess.TimeoutExpired: ended = "check.py took over 20 minutes"
    with contextlib.suppress(OSError): os.killpg(ran.pid, 9)
    out.seek(0)
    said = out.read()
  lines = {words.strip(): hour for hour, words in re.findall(r"[\w.-]+ (?:real|window|model) (\d+) \| ([^\"\\\n{]{9,})", check.read_text())}
  parts, those = re.split(r"(?m)^(holds:|RED|BLIND|not played:) ([^|\n]+) \| (.*)\n?", said), []
  for how, one, words, why in zip(*(parts[n::4] for n in (1, 2, 3, 4))):
    first, _, shown = why.partition("\n")
    those.append((play.Story(f"{name}.{one}", f"{name} real {next((hour for line, hour in lines.items() if words.startswith(line)), 9)} | {words}"), None if how == "holds:" else how != "not played:" and (f"{how} {first}", shown[-4000:])))
  for line, hour in lines.items():
    if not any(words.startswith(line) for words in parts[3::4]): those.append((play.Story(f"{name}.{line[:40]}", f"{name} real {hour} | {line}"), (f"no line says how it stands, and {ended}: {' '.join(said.split())[-90:]}", said[-4000:])))
  if ran.returncode and not any(why for _, why in those): those.append((play.Story(f"{name}.laws", f"{name} real 9 | Each law of its check.py holds"), (f"{ended}: {' '.join(said.split())[-90:]}", said[-4000:])))
  return those

def laws():
  """Which laws of check/laws.toml, uses of check/uses.toml and criteria of check/criteria.toml nothing holds, and which name a holder that is gone. What a kit outside holds is looked up where its repository lies beside this one."""
  plays, says = {one.name for one in play.stories() if one.steps}, []
  tests = "".join(one.read_text() for where in ("check/engine.py", "kits/*/check.py", "crates/*/src/**/*.rs", "crates/*/tests/**/*.rs") for one in play.root.glob(where))
  outside = {f"furb-{play.named(kit)}": (kit / "check.py").read_text() for kit in play.beside() if (kit / "check.py").exists()}
  for file in ("laws", "uses", "criteria"):
    held = [by for part in tomllib.loads((play.root / f"check/{file}.toml").read_text()).values() for by in part.values()]
    gone = [by for by, (how, _, words) in ((by, by.partition(": ")) for by in held) if words not in (plays if how == "story" else tests if how in ("engine", "kit", "rust") else outside.get(how, words))]
    says.append(f"{len(held)} {file}, {held.count('')} that nothing holds yet" + f"\nRED: a holder is gone: {gone}" * bool(gone))
  return "\n".join(says)
def main():
  with contextlib.suppress(PermissionError): os.nice(10)  # a command of an agent stands at the lowest place already
  begun, asked, kills = time.time(), [one for one in sys.argv[1:] if one[0] != "-"], 5 * ("--kills" in sys.argv)
  last = json.loads(kept.read_text()) if (kept := play.root / "target/wall.json").exists() else {}
  if "--red" in sys.argv: asked = [*last]
  if not asked and not {"--here", "--deaf", "CI"} & {*sys.argv, *os.environ} and not any(one[:7] == "--part=" for one in sys.argv): sys.exit("GitHub plays all of it in 5 minutes, where this machine takes 45 from everybody: push main to its branch tmp, then `python3 -B check/reds.py HEAD` waits for it and tells what is red. Name an owner, a way or a kit to play that here, or say --here")
  kits = [kit for kit in play.beside() if (kit / "check.py").exists() and (not asked or any(word.partition(".")[0] in ("kits", play.named(kit)) for word in asked))]
  fits = lambda word, one: word in (owner(one), one.who) or one.name.startswith(word)
  those = [one for one in play.stories() if not asked or any(fits(word, one) for word in asked)]
  plays, all_, why = [one for one in those if one.steps and (one.way != "model" or "FURB_ACCOUNTS" in os.environ)], {one.name: one for one in play.stories()}, {}
  plays.sort(key=lambda one: (-weight(one), one.name))
  if part := next(([*map(int, one[7:].split("/"))] for one in sys.argv if one[:7] == "--part="), None): plays = [one for one in plays if not any(re.search(r"check/(engine|year|test_bounds)\.py", step) for step in one.steps)]  # prove.yml plays the engine, the year and the bounds beside it, since they say the same on each machine
  if "--red" not in sys.argv and (idle := [word for word in asked if not any(fits(word, one) for one in plays) and word.partition(".")[0] not in ("kits" * bool(kits), *map(play.named, kits))]):
    sys.exit(f"RED: nothing plays for {', '.join(idle)}. It is no owner, no story and no kit whose folder stands beside this one, or none of its stories has a play here")
  while built := "FURB_PLAYED" not in os.environ and subprocess.run(["cargo", "build", "-q", "-p", "furb"], cwd=play.root, env={**os.environ, "CARGO_BUILD_WARNINGS": "warn"}, capture_output=True, text=True):
    if not built.returncode: break
    print(f"{time.strftime('%H:%M')} It does not build:", *re.findall(r"(?m)^error.*(?:\n +-->.*)?", built.stderr)[:3], sep="\n", flush=True)
    if time.time() - begun > 600: break  # so what was built last plays with the texts of now
    time.sleep(30)
  if "--deaf" in sys.argv:
    if part: plays = [*mine(plays, *part)]
    with concurrent.futures.ProcessPoolExecutor(PLACES) as pool: blind = [one.name for one, got in zip(plays, pool.map(judged, plays)) if not got and one.way != "count" and (one.who != "dx" or any(re.search(r"^(?!\$|file|see|gone|once)|\bfurb [a-z]", step) for step in one.steps))]  # one of dx that calls no furb plays check/ itself
    print(f"{len(plays) - len(blind)} plays are red on a furb with nobody in it", *(f"{one.hour} {one.who} {one.name}: BLIND, it is green on a furb with nobody in it" for one in plays if one.name in blind), sep="\n")
    sys.exit(bool(blind))
  kept.parent.mkdir(exist_ok=True)
  still = pathlib.Path(tempfile.mkdtemp(prefix="fw"))
  if built:  # the program and its texts as they stand now, whatever others write or build meanwhile
    shutil.copytree(play.root, still, symlinks=True, ignore=shutil.ignore_patterns("target", ".git"), dirs_exist_ok=True)
    (still / ".git").write_text(f"gitdir: {play.root}/.git")
    (still / "interpreter").unlink(missing_ok=True)
    shutil.copytree(pathlib.Path.home() / ".cache/furb/interpreter", still / "interpreter", ignore=lambda _, names: {*names} - {"interpreter.wasm", "library.json"})  # where a release has it
    (still / "target/debug").mkdir(parents=True)
    play.FURB = pathlib.Path(shutil.copy2(play.FURB, still / "target/debug/furb"))
    os.environ |= {"FURB_PLAYED": str(play.FURB), "STILL": str(still)}
  copies = {kit: pathlib.Path(shutil.copytree(kit, still / kit.name, symlinks=True, ignore=play.LEFT)) for kit in (play.beside() if kits else ())}  # all of them, since one may use what stands beside it
  kits = [copies[kit] for kit in kits]
  ready = play.Story("ready", "dx real 1 | A new interpreter is compiled once\nsay Hello\nsee/150 heard: Hello")
  fell = judged(ready) and judged(ready)
  dead = dict.fromkeys(FIRST, fell[0]) if fell else {way: got[0] for way, name in FIRST.items() if not part and any(one.way == way for one in plays) and (got := judged(all_[name]) and judged(all_[name]))}
  dead |= {"window": dead["real"]} if "real" in dead else {}
  why |= {one.name: (f"{FIRST[one.way]} is red {dead[one.way]}", "") for one in plays if one.way in dead}
  go, took, on = [one for one in plays if one.way not in dead], {}, {}
  left = mine(go, *part, "-kills" * bool(kills)) if part else iter(go)
  with concurrent.futures.ProcessPoolExecutor(PLACES) as pool:
    runs = [pool.submit(told, kit) for kit in kits]
    while on.update({pool.submit(timed, one, kills): one.name for one in itertools.islice(left, PLACES + 2 - len(on))}) or on:
      for run in concurrent.futures.wait(on, return_when="FIRST_COMPLETED").done: name = on.pop(run); why[name], took[name] = run.result()
    its = {kit: run.result() for kit, run in zip(kits, runs)}
  if part: those = plays = [one for one in plays if one.name in why]
  new = lambda one, got: got and got[0] != last.get(one.name, [""])[0]
  again, fell = [one for one in go if new(one, why.get(one.name))], [kit for kit in kits if any(new(*one) for one in its[kit])]
  first = [(one, why[one.name]) for one in again] + [pair for kit in fell for pair in its[kit] if new(*pair)]
  print(f"{time.strftime('%H:%M')} Once more, with less beside them:", *(f"\n{'::warning::' * bool(part)}{one.name} was red: {got[0][:300]}" + f"\n::group::what stood there\n{got[1][-4000:]}\n::endgroup::" * bool(part) for one, got in first), flush=True)  # a play that is red by chance is repaired by its page alone
  with concurrent.futures.ProcessPoolExecutor(3) as pool:
    runs = [pool.submit(told, kit) for kit in fell]
    for one, got in zip(again, pool.map(judged, again, [kills] * len(again))): why[one.name] = got
    its |= {kit: run.result() for kit, run in zip(fell, runs)}
  for one, got in (pair for kit in kits for pair in its[kit]):
    those.append(one)
    if got is not False: why[one.name] = got  # else it wants a real model
  stand = {*EXPERTS, *map(play.named, play.beside())}
  why |= {one.name: (f"nobody holds it: {one.who} is no owner and no kit that stands", "") for one in those if one.who not in stand and owner(one) != one.who}
  those.sort(key=lambda one: one.hour)
  counts = collections.defaultdict(lambda: [0, 0, 0])
  for one in those: counts[owner(one)][2 if one.name not in why else 1 if why[one.name] else 0] += 1
  print(f"{time.strftime('%H:%M')}, {time.time() - begun:.0f} s\n{'':14}{'green':>6}{'red':>6}{'no play':>9}")
  for name, row in sorted(counts.items(), key=lambda one: EXPERTS.index(one[0]) if one[0] in EXPERTS else 9): print(f"{name:14}{row[0]:>6}{row[1]:>6}{row[2]:>9}")
  print(f"{'all':14}" + "".join(f"{sum(column):>{wide}}" for column, wide in zip(zip(*counts.values()), (6, 6, 9))))
  print("The longest, in seconds:", ", ".join(f"{name} {took[name]:.0f}" for name in sorted(took, key=took.get, reverse=True)[:None if part else 12]))
  print(held := "" if asked or part and part[0] > 1 else laws())
  reds = [one for one in those if why.get(one.name)]
  for one in reds[:22]: print(f"{one.hour} {one.who} {one.name}: {'with kills, ' * bool(kills)}{why[one.name][0][:150]}")
  fcntl.flock(turn := open(kept.with_suffix(".lock"), "w"), fcntl.LOCK_EX)
  last = json.loads(kept.read_text()) if kept.exists() else {}  # another wall may have ended meanwhile
  kept.write_text(json.dumps({name: got for name, got in last.items() if name not in {one.name for one in those} and name.partition(".")[0] not in map(play.named, kits)} | {one.name: why[one.name] for one in reds}, indent=1))
  if part: (play.root / "target/took.json").write_text(json.dumps({name: round(seconds, 1) for name, seconds in took.items()}))
  if not asked and not part:
    with (play.root / "target/wall.jsonl").open("a") as file: file.write(json.dumps({"at": time.strftime("%F %T"), "kills": bool(kills), **counts}) + "\n")
  sys.exit(bool(reds) or "RED" in held)

if __name__ == "__main__": main()
