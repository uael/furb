"""chaos.py SEED SESSIONS WORDS KINDS ROOT:PROGRAM ..: two faces speak to each session, one of them half as many WORDS. Is each word of a person heard once and in order, its command run once and each name kept, while chance strikes?
KINDS with commas: kill the daemon; hang, it stands still for seconds; keep, the supervisor of a command dies; fill, the disk of the home is nearly full, and full, it has no byte left while the daemon lives on; tear, a saved memory, a spare or the tail of a log
is torn while nobody serves; warm, the later furbs compiled their interpreter before, as a release has it; drop, a link is gone before its answer, and the same line comes again; pause, a person pauses a session at work, furb can die then, and he lets it go on; copy, all the while a session is copied at work, the copy answers and is removed, and comes never back; update, the next furb of the list. Furb served once before chance strikes, since a first start compiles for longer than any kill waits. It ends with 1 when something is BAD, and leaves the home then. SEED + 100000 is the same life once more, in a folder of its own.
The dice are the last five digits of a seed: 672559 and 2072559 are one walk, played twice. `chaos_said.py FILE` beside this says what a file of lives holds."""
import collections, contextlib, fcntl, json, os, pathlib, random, re, select, shutil, signal, sqlite3, subprocess, sys, threading, time, traceback
seed, sessions, words, kinds, furbs = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(","), [[str(pathlib.Path(one).resolve()) for one in row.split(":")] for row in sys.argv[5:]]
dice, mac, at = random.Random(seed % 100_000), sys.platform == "darwin", pathlib.Path(f"/tmp/fn-chaos{seed}")
if mac and (gone := [row[0] for row in furbs if not (pathlib.Path(row[0]) / "interpreter/interpreter.wasm").exists()]): sys.exit(f"{gone} lacks the link `interpreter`: ln -s ~/.cache/furb/interpreter there")
home, count, faults, over, version = at / "h", collections.Counter(), [], False, 0
def does(*words, **more): return subprocess.run([*map(str, words)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", **more).stdout
def daemon():
  try: pid = int.from_bytes((home / "lock").read_bytes()[:4], "little")
  except OSError: return 0
  return pid if pid > 1 and " serve" in does("ps", "-o", "command=", "-p", pid) else 0
def strike(sign):
  if pid := daemon():
    try: os.kill(pid, sign)
    except OSError: return 0
  return pid
def clears():
  if strike(signal.SIGTERM): time.sleep(1)
  if os.path.ismount(home): does("hdiutil", "detach", "-force", home) if mac else does("sudo", "umount", "-l", home)
  shutil.rmtree(at, ignore_errors=True)
clears()
for one in ("h", "p", "u", "m"): (at / one).mkdir(parents=True)
if {"fill", "full"} & {*kinds}:
  if mac: does("hdiutil", "create", "-size", "1500m", "-fs", "APFS", "-volname", f"chaos{seed}", at / "disk.dmg"); print(does("hdiutil", "attach", "-nobrowse", "-mountpoint", home, at / "disk.dmg")[-90:].strip())
  else: does("truncate", "-s", "1500M", at / "disk"); does("mkfs.ext4", "-q", "-E", f"root_owner={os.getuid()}:{os.getgid()}", at / "disk"); print(does("sudo", "mount", "-o", "loop", at / "disk", home))
  assert os.path.ismount(home), "no disk of its own"
(at / "m/model.py").write_text(pathlib.Path(__file__).with_name("chaos_model.py").read_text().replace("SESSIONS", str(sessions)))
(home / "furb.toml").write_text(f'model = "scripted/{at}/m/model.py"\n[kits.scripted]\nfrom = "{os.environ.get("SCRIPTED") or furbs[-1][0]}/check/scripted"\n')
bare = {k: v for k, v in os.environ.items() if not k.startswith("FURB")} | {"HOME": str(at / "u"), "FURB_HOME": str(home)}
def now(): root, program = furbs[version]; return program, dict(cwd=at / "p", env=bare | {"FURB_ROOT": root})
def furb(*words, limit=100):
  program, more = now()
  try: return does(program, *words, timeout=limit, **more)
  except subprocess.TimeoutExpired: return f"NO END after {limit} s: furb {' '.join(words)[:80]}"
if "warm" in kinds:  # as a release, which brings its interpreter compiled: each later furb serves once in another home of the same person
  (at / "w").mkdir(); shutil.copy(home / "furb.toml", at / "w"); (at / "wp").mkdir()
  for root, program in furbs[1:]:
    began_, more = time.time(), dict(cwd=at / "wp", env=bare | {"FURB_ROOT": root, "FURB_HOME": str(at / "w")})
    print(does(program, "begin", "warm", **more)[:300], does(program, "ask", "warm", "Hello", **more)[:300]); count["warm took"] = round(time.time() - began_)
    try: os.kill(int.from_bytes((at / "w/lock").read_bytes()[:4], "little"), signal.SIGKILL)
    except (OSError, ValueError): pass
def hang():
  if pid := strike(signal.SIGSTOP):
    time.sleep(dice.uniform(0.5, 9))
    try: os.kill(pid, signal.SIGCONT)
    except OSError: pass
def keep():
  those = [int(row.split()[0]) for row in does("ps", "-axo", "pid=,command=").split("\n") if " keep " in row and f"chaos{seed}/h/" in row and "/jobs/bash" in row]
  if those: os.kill(dice.choice(those), signal.SIGKILL); count["keeps that died"] += 1
def fill():
  leave, big = dice.choice([0, 0, 1, 20, 63, 200]) << 20, home / "filler"
  try:
    with open(big, "wb", buffering=0) as file:
      while (free := shutil.disk_usage(home).free) > leave: file.write(bytes(min(free - leave, 32 << 20) or 1))
  except OSError: count["full to the last byte"] += 1
  time.sleep(dice.uniform(0.3, 6))
  if dice.random() < 0.4: strike(signal.SIGKILL)
  time.sleep(dice.uniform(0, 2)); big.unlink(missing_ok=True)
def full():
  try:
    with open(home / "filler", "wb", buffering=0) as file:
      for size in (32 << 20, 1 << 20, 4096, 1):
        while True:
          try: file.write(bytes(size))
          except OSError: break
    time.sleep(dice.uniform(2, 7))
  finally: (home / "filler").unlink(missing_ok=True)
def tear():
  with open(home / "lock", "r+b") as lock:
    for _ in range(400):
      try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); break
      except OSError: strike(signal.SIGKILL); time.sleep(0.01)
    else: count["tear never got the lock"] += 1; return
    those = [one for one in [*home.glob("sessions/*/heap"), *home.glob("sessions/*/log-wal"), *home.glob("spares/*")] if one.is_file()]
    for one in dice.sample(those, min(len(those), 2)):
      size = one.stat().st_size
      count[f"torn {'spare' if one.parent.name == 'spares' else one.name}"] += 1
      with open(one, "r+b") as file:
        if one.name == "log-wal": file.seek(0, 2); file.write(dice.randbytes(dice.randrange(1, 9000)))
        elif dice.random() < 0.5: file.truncate(dice.randrange(size + 1))
        else: file.seek(dice.randrange(size + 1)); file.write(bytes(dice.randrange(1, 70000)))
def update():
  global version
  if version + 1 == len(furbs): return
  version += 1; count["updates"] += 1; strike(signal.SIGKILL)
  furb("begin", f"warm{version}")  # a new build compiles its interpreter once, for longer than any kill waits
def pause():
  furb("pause", name := f"t{dice.randrange(sessions)}", limit=20); time.sleep(dice.uniform(0, 2))
  if dice.random() < 0.5: strike(signal.SIGKILL); time.sleep(dice.uniform(0, 1))
  furb("resume", name, limit=60)
def tells(key, limit=150, **line):
  """Says one line as a window does, by the same key on a new link until its answer comes: what was given, why it was refused, or None."""
  until = time.time() + limit
  while time.time() < until:
    program, more = now()
    link, left, asked = subprocess.Popen([program, "link"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **more), b"", time.time()
    try:
      link.stdin.write(json.dumps({"key": key, **line}).encode() + b"\n"); link.stdin.flush()
      while time.time() < asked + 45:
        if not select.select([link.stdout], [], [], 1)[0]: continue
        if not (came := os.read(link.stdout.fileno(), 1 << 16)): raise OSError
        *whole, left = (left + came).split(b"\n")
        for what, told in [[*json.loads(row).items()][0] for row in whole if row.startswith((b'{"given"', b'{"refused"', b'{"kept"'))]:
          if told.get("key") != key: continue
          if what == "given": return told["value"]
          if what == "refused" and re.search("disk|No space", told["why"]): raise OSError
          if what == "refused": return "refused: " + told["why"]
          if line["do"] in ("remove", "end"): return ""
    except OSError: time.sleep(0.5)
    finally: link.kill(); link.wait(); link.stdout.close()
def reads(file, words, *by):
  """The rows of a file of SQLite, which is closed at once: by a look every half second a life of nine minutes had no file left to open."""
  with contextlib.closing(sqlite3.connect(f"file:{file}?mode=ro", uri=True, timeout=5)) as db: return db.execute(words, by).fetchall()
copied, gone, ended = [], [], {}
def held_open(id=""):
  """How the daemon holds the index and the log of a session, since one that it could open to be read alone refuses each write for as long as that daemon lives: `r` or `rw` by its flags, with what lies on the disk beside it."""
  pid, held = daemon(), []
  for fd in [*pathlib.Path(f"/proc/{pid}/fd").glob("*")] if pid else []:
    try: at_, flags = os.readlink(fd), int(re.search(r"flags:\s*(\d+)", pathlib.Path(f"/proc/{pid}/fdinfo/{fd.name}").read_text())[1], 8)
    except (OSError, TypeError): continue
    if re.search(rf"/(index|sessions/{id or '-'}/log)", at_): held.append(f"{at_[len(str(home)):]} {'r' if flags & 3 == 0 else 'rw'}")
  stands = does("sh", "-c", f"ls -lai {home}/index* {home}/sessions/{id or '-'}/log* 2>&1").split("\n")
  serves = os.path.realpath(f"/proc/{pid}/exe") if pid else ""  # an older furb can serve for a moment behind an update, and what that one says wrong is no fault of now
  return {"daemon": str(pid), "serves": serves, "open": sorted(held), "stands": stands, "free": shutil.disk_usage(home).free >> 20, "before": [word for _, word in [*story][-14:]], "faults": (home / "faults").read_text(errors="replace")[-600:] if (home / "faults").exists() else ""}
def shown(id):
  """What stands on the disk of a copy that erred: its files with their sizes, and its last rows."""
  own = home / "sessions" / id
  try: rows = [f"{row} {kind} {text[:150]}" for row, kind, text in reads(own / "log", "select row, kind, said from log order by row desc limit 24")][::-1]
  except Exception as why: rows = [repr(why)]
  return {"files": {one.name: one.stat().st_size for one in own.glob("log*")}, "daemon": (home / "faults").read_text(errors="replace")[-600:] if (home / "faults").exists() else "", "before": [word for _, word in [*story][-12:]], "rows": rows}
def began_by(id):
  """Each command `echo b N` of a session: its row, its moment, and whether a job of it stands there."""
  own = home / "sessions" / id
  try: return [f"{row} {at - began:.1f} {'job' if (own / 'jobs' / f'bash{row}').exists() else 'no job'} {text[:60]}" for row, at, text in reads(own / "log", "select row, at, said from log where kind = 'bash' and said like '%echo b %' order by row")]
  except Exception as why: return [repr(why)]
kin = {}
def id_of(name):
  try: return reads(f"{home}/index", f"select id from session where name = '{name}'")[0][0]
  except Exception: return ""
def copies():
  some = random.Random(seed % 100_000 + 7)
  while not over:
    time.sleep(some.uniform(0, 3))
    if version + 1 < len(furbs): continue  # what the release does wrong stays there: 26 of 31 reds of one night were its own
    copied.append(of := f"t{some.randrange(sessions)}"); n = len(copied); notes(f"copy {n} of {of}")
    knew = {*known.get(of, ())}
    made = tells(f"copy{n}", do="begin", folder=str(at / "p"), name=f"c{n}", copy=[of, None])
    if not isinstance(made, dict):
      if "no session" not in str(made): faults.append((f"c{n}", 0, f"no copy of {of}: {made}", held_open(id_of(of))))  # it is not born yet
      continue
    asked = time.time()  # it first works off what its source had heard and not done, by commands that sleep, so 150 s were too few for four of a night
    if (got := tells(f"asks{n}", 400, do="ask", type="str", text="what is 7?", **{"in": made["id"]})) != "it is 7": faults.append((f"c{n}", 7, f"a copy of {of} answers {got!r} after {time.time() - asked:.0f} s", shown(made["id"])))
    count["longest wait for a copy"] = max(count["longest wait for a copy"], round(time.time() - asked))
    try: holds = " ".join(text for text, in reads(f"{home}/sessions/{made['id']}/log", "select said from log where kind = 'say'"))
    except Exception as why: holds = repr(why)
    if lacks := [one for one in sorted(knew) if not re.search(rf"{re.escape(one)}(?!\d)", holds)]: faults.append((f"c{n}", 0, f"a copy of {of} lacks what that kept before: {lacks} of {len(knew)}, {holds[-90:]}"))
    count["what copies had to know"] += len(knew)
    kin[f"c{n} of {of}"] = began_by(made["id"])
    ended[made["name"]] = said = tells(f"ends{n}", do="end" if mac else "remove", **{"in": made["id"]})
    if str(said).startswith("refused"): faults.append((f"c{n}", 0, f"it could not be removed: {said}", held_open(made["id"]))); continue
    gone.append(made["name"]); notes(f"copy {n} is gone"); count["copies"] += 1  # on a Mac its files would go into the trash of who plays this
ways = dict(pause=pause, kill=lambda: strike(signal.SIGKILL), hang=hang, keep=keep, fill=fill, full=full, tear=tear, update=update)
def cut():
  """How often in a row an open of a session was cut. Each daemon waits longer then, anew from its start, so kills within that wait would let none open ever again."""
  try: return reads(f"{home}/index", "select max(busy) from session")[0][0] or 0
  except Exception: return 0
story, quiet = collections.deque(maxlen=900), []
def notes(word): story.append((round(time.time() - began, 1), word))
def watches():
  """Which daemon served when, and how often in a row the opening of each session was cut."""
  was, stood, n = None, None, 0
  while not over:
    time.sleep(0.1); n += 1
    try: pid = int.from_bytes((home / "lock").read_bytes()[:4], "little"); os.kill(pid, 0)
    except OSError: pid = 0
    if pid != was: was = pid; notes(f"daemon {pid}" if pid else "no daemon")
    if n % 5: continue
    try: now_ = reads(f"{home}/index", "select group_concat(name || ' ' || busy, ', ') from session")[0][0]
    except Exception as why: now_ = repr(why)[:60]
    if now_ != stood: stood = now_; notes(f"busy {now_}")
def strikes():
  while not over:
    time.sleep(dice.uniform(0.1, 3))
    if cut() > 4 or time.time() > began + 60 and not known: count["waits for an open"] += 1; continue  # a first start takes longer than the time between two kills on a slow machine: once none was born in 905 s and 376 kills
    kind = dice.choice([one for one in kinds if one not in ("drop", "warm", "copy")] or ["drop"]); count[kind] += 1; notes(kind)
    try: kind == "drop" or ways[kind](); notes(f"{kind} is over"); kind == "full" and time.sleep(6)  # room for one reply, or 20 in a row are cut and the agent rightly asks people
    except Exception as why: count[f"{kind} itself failed: {why!r:.90}"] += 1
def silent(name, links, got):
  """Nobody took a word of this session for long. It says how it stands in the index and in its log, how old the daemon is, and what the last links got."""
  told = dict(at=round(time.time() - began), cuts=cut(), links=links, got=got[-3:], daemon=does("ps", "-o", "pid=,stat=,etime=,time=", "-p", daemon() or 1).strip(), room=shutil.disk_usage(home).free >> 20)
  try:
    (sid, busy, stand), = reads(f"{home}/index", "select id, busy, stand from session where name = ?", name); told |= dict(busy=busy, stand=stand[:300])
    told["log"] = [f"{row} {time.time() - at:.0f} s ago {kind} {text[:90]}" for row, at, kind, text in reads(f"{home}/sessions/{sid}/log", "select row, at, kind, said from log order by row desc limit 5")]
  except Exception as why: told["why"] = repr(why)
  told["now"] = next((str({k: v for k, v in one.items() if v}) for one in json.loads((re.search(r"(?s)\[\{.*\]", furb("sessions", "--json", limit=20)) or ["[]"])[0]) if one["name"] == name), "no session")
  return told
def speaks(name, todo, chance):
  """Says these lines as a window does: some at once before an answer, all on one link, and when that goes each one with no answer again on the next, in their order and by the same key."""
  waits, link, left, heard, asked, links, got = [], None, b"", time.time(), 0, 0, []  # links and got: since it heard last
  def send(those): link.stdin.write("".join(json.dumps({"key": f"{name}-{n}", "in": name} | ({"do": "ask", "type": "str", "text": f"what is {n}?"} if n in asked_ else {"do": "say", "text": f"do {n}"})) + "\n" for n in those).encode()); link.stdin.flush()
  while todo or waits:
    if time.time() > heard + 60 and (name, heard) not in [one[:2] for one in quiet] and len(quiet) < 4:
      quiet.append((name, heard)); quiet[[one[:2] for one in quiet].index((name, heard))] += (round(heard - began), silent(name, links, got), " | ".join(f"{at} {word}" for at, word in [*story] if at > heard - began - 8)[-6000:])
    if time.time() > heard + 150: faults.append((name, (waits + todo)[0], "nobody took it in 150 s", silent(name, links, got))); break
    try:
      if not link:
        program, more = now()
        link, left, asked = subprocess.Popen([program, "link"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **more), b"", time.time(); links += 1; got.append([round(asked - began), ""]); send(waits)
      if todo and len(waits) < 4 and chance.random() < 0.6: some, todo = todo[:(size := chance.randint(1, 3))], todo[size:]; waits += some; asked = time.time(); send(some)
      if "drop" in kinds and waits and chance.random() < 0.15: time.sleep(chance.uniform(0, 0.3)); count["links that went"] += 1; raise OSError
      if waits and time.time() > asked + 45: count["links with no word"] += 1; raise OSError
      if not select.select([link.stdout], [], [], chance.uniform(0.02, 0.6))[0]: continue
      if not (came := os.read(link.stdout.fileno(), 1 << 16)): raise OSError
      got[-1][1] = (got[-1][1] + " | ".join(row[:70].decode(errors='replace') for row in came.split(b"\n")))[-600:]
      *whole, left = (left + came).split(b"\n")
      for row in whole:
        if not (found := re.match(rb'\{"(kept|refused|given)":\{"key":"' + name.encode() + rb'-(\d+)"(?:,"why":"([^"]*))?', row)) or int(found[2]) not in waits: continue
        count["longest silence"] = max(count["longest silence"], round(time.time() - heard))
        n, heard, links, got = int(found[2]), time.time(), 0, got[-1:]
        if found[1] != b"refused": known.setdefault(name, set()).add(f"what is {n}?" if n in asked_ else f"do {n}")
        took.setdefault(name, []).append(f"{time.time() - began:.1f} {n} {found[1].decode()} furb {version} {(found[3] or b'').decode()[:60]}")
        if found[1] == b"kept": n in asked_ or waits.remove(n)
        elif found[1] == b"given": waits.remove(n); given.setdefault(name, {})[n] = json.loads(row)["given"]["value"]
        elif re.search(b"disk|No space", found[3]): count["said no: " + found[3].decode()[:50]] += 1; late.add(name); time.sleep(1); send([n])
        else: faults.append((name, n, found[3].decode()[:200])); waits.remove(n)
    except OSError:
      link.kill(); link.wait(); link.stdout.close(); link = time.sleep(chance.uniform(0, 0.2))
      continue
  if link: link.kill(); link.wait()
total, given, took, known = words + words // 2, {}, {}, {}
asked_, late = {n for n in range(words + 1, total + 1) if n % 2 == 0}, set()  # the second face asks each other time and waits for the answer.
#  # late: who was refused for a full disk, so a later line can come first
born = threading.Barrier(sessions)  # each asks another one
def works(k):
  name = f"t{k}"
  while time.time() < began + 200:
    said = furb("begin", name)
    if re.search(rf"(?m)^{name} [0-9a-f]{{16}}\s*$", said) or f'"{name}"' in furb("sessions", "--json"): break
    print("@@" + json.dumps(dict(seed=seed, name=name, at=round(time.time() - began), unborn=said[:240])), flush=True); time.sleep(1)
  else: faults.append((name, 0, "it was never born")); return born.abort()
  born.wait()
  two = [threading.Thread(target=speaks, args=(name, [*range(*those)], random.Random(seed % 100_000 * 100 + k * 2 + n))) for n, those in enumerate(((1, words + 1), (words + 1, total + 1)))]
  [one.start() for one in two]; [one.join() for one in two]
def rests(name):
  furb("run", name, "pass")  # behind its birth, which looks like rest
  stood, end = "gone", time.time() + 100
  while time.time() < end:
    try: stood = {one["name"]: one for one in json.loads(re.search(r"(?s)\[\{.*\]", furb("sessions", "--json"))[0])}[name]["does"]
    except Exception: pass
    if stood in ("rests", "asks"): break
    time.sleep(1)
  return stood
def tells_late(*_):
  """Its time is over. It says what each of its threads waits for and what stands in furb, since a machine at GitHub goes away with it."""
  frames, pid, logs, stacks = sys._current_frames(), daemon(), {}, pathlib.Path(__file__).with_name("bt.py")
  waits = {one.name: [f"{call.name}:{call.lineno}" for call in traceback.extract_stack(frames[one.ident])][-4:] for one in threading.enumerate() if one.ident in frames}
  for log in home.glob("sessions/*/log"):
    try: logs[log.parent.name[:6]] = [f"{row} {kind} {text[:160]}" for row, kind, text in reads(f"{log}", "select row, kind, said from log order by row desc limit 7")]
    except Exception as why: logs[log.parent.name[:6]] = [repr(why)]
  told = (home / "faults").read_text(errors="replace")[-1500:] if (home / "faults").exists() else ""
  threads = "" if mac or not pid else does("sudo", "-n", "bash", "-c", f"readlink /proc/{pid}/exe; for t in /proc/{pid}/task/*; do echo $(cat $t/comm) $(cat $t/wchan) $(cut -d' ' -f3 $t/stat) $(cat $t/syscall) / $(sed 's/.* //; s/+.*//' $t/stack | head -6); done | sort | uniq -c")
  print("@@" + json.dumps(dict(seed=seed, late=True, waits=waits, daemon=does("ps", "-o", "stat=,etime=,time=", "-p", pid).strip() if pid else "none", stacks=does("sudo", "-n", "python3", stacks, pid)[-5000:] if pid and stacks.exists() and not mac else "",
    sessions=furb("sessions", "--json", limit=20)[-1800:], faults=faults[:5], told=told, logs=logs, threads=threads[-5000:], count=count, room=shutil.disk_usage(home).free >> 20)), flush=True)
  os._exit(3)
signal.signal(signal.SIGUSR1, tells_late)
began = time.time()
threading.excepthook = lambda it: faults.append((it.thread.name, 0, f"this judge fell and no furb: {it.exc_value!r} at {traceback.extract_tb(it.exc_traceback)[-1]}"))
furb("begin", "warm"); print("@@" + json.dumps(dict(seed=seed, first_birth=round(time.time() - began, 1))), flush=True)
those, chance = [threading.Thread(target=works, args=(k,)) for k in range(sessions)], threading.Thread(target=strikes)
threading.Thread(target=watches, daemon=True).start()
twin = threading.Thread(target=copies)
chance.start(); [one.start() for one in those]; "copy" in kinds and twin.start(); [one.join() for one in those]
stood = [rests(f"t{k}") for k in range(sessions)] if dice.random() < 0.5 else []
over = True; chance.join(); "copy" in kinds and twin.join(); strike(signal.SIGCONT); (home / "filler").unlink(missing_ok=True); version + 1 < len(furbs) and update()  # the last word is of the newest
stood, want, bad = [rests(f"t{k}") for k in range(sessions)], [n for n in range(1, total + 1) if n not in asked_], 0
right = {n: f"it is {n}" if n % 3 == 1 else str(n) for n in want if n % 3}
for k in range(sessions):
  name, file = f"t{k}", at / "p" / f"t{k}.txt"
  wrote = [one.split() for one in file.read_text().split("\n") if one] if file.exists() else []
  said = furb("run", name, "import json; print('HELD', json.dumps([sorted(did_), sorted(got_.items()), lost_, sum(len(globals()[f'blob{n}']) for n in did_)]))")
  try: did, got, lost, size = json.loads(re.search(r"HELD (\[.*\])", said)[1])
  except Exception:
    did, got, lost, size = said[-500:], [], [], 0
    disk, big = os.statvfs(home), does("sh", "-c", f"du -sm {home}/* {home}/sessions/*/* | sort -rn | head -9").split("\n")
    count["stood at " + name] = dict(free=disk.f_bavail * disk.f_frsize >> 20, big=big, faults=(home / "faults").read_text()[-500:] if (home / "faults").exists() else "", shows=does("sh", "-c", f"ps -Ao pid,etime,time,stat,command | grep -F chaos{seed}/ | grep -v grep | cut -c1-170 | head -12"))
  ids = {one["name"]: one["id"] for one in json.loads((re.search(r"(?s)\[\{.*\]", furb("sessions", "--json")) or ["[]"])[0])}
  try:
    rows = reads(f"{home}/sessions/{ids[name]}/log", "select row, kind, said from log order by row")
    heard = [int(re.search(r"do (\d+)", text)[1]) for _, kind, text in rows if kind == "say" and re.match(r'\["say","@[^"]*","do \d', text)]
    asks = sorted(int(re.search(r"what is (\d+)", text)[1]) for _, kind, text in rows if kind == "say" and re.match(r'\["say","@[^"]*","what is \d', text))
  except Exception as why: rows, heard, asks = [], [repr(why)], []
  spared, got = {n for n, why in lost if re.search("killed from outside|disk|room|No space", why)}, dict(got)
  def once(kind): return sorted(those := [int(n) for one, n in wrote if one == kind]) == sorted({*those}) and {*want} - spared <= {*those} <= {*want}  # one that furb refused for a cause never began
  laws = {"heard once": sorted(heard, key=str) == sorted(want, key=str), "in order": name in late or sorted(heard, key=lambda n: n > words if isinstance(n, int) else 2) == want, "began once": once("b"), "ended once": once("e"), "asked once, and answered": asks == sorted(asked_) and given.get(name) == {n: f"it is {n}" for n in asked_}, "names stand": did == want and size == 4000 * sum(want),
    "answers and files": all(got.get(n) == v for n, v in right.items() if n not in spared), "refused for a cause alone": all(n in spared for n, _ in lost), "it rests": stood[k] == "rests"}
  broken = [law for law, holds in laws.items() if not holds]
  bad += bool(broken); count["refused for a cause"] += len(spared)
  print("@@" + json.dumps(dict(seed=seed, kinds=",".join(kinds), name=name, good=not broken, broken=broken, stood=stood[k], **(dict(ran=[began_by(ids[name]), kin, [word for word in story if re.search("copy|daemon|fill|full|kill|update", word[1])][:160]] if "began once" in broken else [], heard=heard, asks=asks, given=given.get(name), took=took.get(name), wrote=wrote, did=did, got=got, lost=lost, last=[f"{row} {kind} {text[:110]}" for row, kind, text in rows[-30:]]) if broken else {}))), flush=True)
if back := [*{*gone} & {*ids}]: faults.append((back[0], 0, f"removed, and there again: {back}", {"answers": {one: ended.get(one) for one in back}} | held_open()))
bad += bool(faults)
if quiet: count["quiet"] = quiet
print("@@" + json.dumps(dict(seed=seed, kinds=",".join(kinds), took=round(time.time() - began), bad=bad, count=count, faults=faults[:5], told=sorted(set(((home / "faults").read_text() if (home / "faults").exists() else "").split("\n")))[-8:])))
strike(signal.SIGTERM); time.sleep(0.5)
if not bad: clears()
elif os.path.ismount(home): subprocess.run(["cp", "-R", str(home), str(at / "h-kept")], stderr=subprocess.DEVNULL); does("hdiutil", "detach", "-force", home) if mac else does("sudo", "umount", "-l", home)
sys.exit(bad > 0)
