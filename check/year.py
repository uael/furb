"""A year of one agent in one run, under the real engine with no furb. The time is a value of each event, so a year takes minutes.
Each day a person speaks some twelve times. The model works in programs that bind names, commands end late or fail, a kit watches by the clock, and the kit compact cuts the past once it is long.
A bound holds on every day, so what grows with the days breaks one: each line shows its worst in every quarter, of a time what three days of it took.
uv run -q --no-project -p 3.14 python -B check/year.py [--disk] [days] [seed]
--disk plays it in the closed Python of furb, with its log on the disk, and kills it each ten days."""
import collections, contextlib, ctypes, gc, json, os, pathlib, random, re, resource, sqlite3, subprocess, sys, tempfile, time, tomllib, types
import door, engine

DAY, KIT = 86400, engine.HOME.parent.parent / "kits/compact"
SETTINGS = {name: one["default"] for name, one in tomllib.loads((KIT / "kit.toml").read_text())["settings"].items()}
engine.KITS = {"watch": engine.KITS["watch"], "compact": (KIT / "agent.py").read_text()}
BOUNDS = {  # the worst that a day may show, in this Python: that of the closed box takes some three times as long
  "past after a compact, characters": 120_000,  # the story past-fits.first allows 60,000 tokens, some 150,000 of them. No setting of the kit that is judged here moves it
  "what crosses into a new memory, bytes": 6_000_000,
  "log that a start plays, bytes": 12_000_000,
  "steps that a start plays": 6_000,
  "a new memory, ms": 400,
  "one step, ms": 40,
  "memory, MB": 400,
}
BEAT = 5.0  # what beat() says on the quickest machine of GitHub, on which each time above is meant. It said 4.7 to 8.7 there on eight of them, and one step then took 20 to 26 of its ms on each, where the clock had said 20 to 44
DISK = {
  "a start with no saved memory, ms": 4_000,
  "one step, ms": 150,
  "a new memory, ms": 2_500,
  "memory, MB": 200,
  "what a day adds to the disk, kB": 14_000,
}

def beat():
  """The quickest of five rounds of what a step mostly does, in ms of the processor: a machine of GitHub is twice as slow as another."""
  def round_():
    begun, those = time.process_time(), {f"name{n}": ["bash", f"make part{n}", n] for n in range(4000)}
    for name, one in json.loads(json.dumps(those)).items(): re.sub(r"(\w+) part(\d+)", r"\2 \1", one[1]).split(); those[name] = one
    return (time.process_time() - begun) * 1000
  return min(round_() for _ in range(5))

class Year(engine.World):
  def __init__(self, seed):
    self.chance, self.worst, self.day, self.count, self.beat = random.Random(seed), collections.defaultdict(lambda: collections.defaultdict(float)), 0, 0, beat()
    self.read_ = 0
    made = engine.heap
    def heap(kits=()):
      begun, one = time.process_time(), made(kits)  # of the processor, so what runs beside it counts for nothing
      inner, self.birth = one.step, True
      def step(data):
        gc.disable()  # its round over the whole heap falls into any step, and `memory, MB` bounds that heap
        begun = time.process_time()
        calls = inner(data)
        took = (time.process_time() - begun) * 1000
        gc.enable()
        if self.read_ and not one.furb.me.sent: self.sees("past after a compact, characters", self.long())  # what comes later was read since
        self.read_ = one.furb.me.sent
        self.sees("a new memory, ms" if '["begin"' in data[:80] or b'["begin"' in calls else "one step, ms", took)  # what packs an agent for his new memory belongs to it
        return calls
      one.step = step
      return one
    engine.heap = heap
    super().__init__()
  def loads(self, name, code): return f"load({name!r}, {code!r}, settings={ {'shown': True} | (SETTINGS if name == 'compact' else {})!r})"
  def sees(self, what, much):
    if what[-2:] == "ms": much *= BEAT / self.beat
    self.worst[what][self.day] = max(self.worst[what][self.day], much)
  def born(self, *state):
    self.log.clear()
    if state: self.sees("what crosses into a new memory, bytes", len(json.dumps(state)))
    super().born(*state)
    gc.collect()  # the heap before: that of the closed box goes whole
  def long(self): return sum(len(text) for _, text in self.heap.furb.transcript)
  def end(self, id, value=None, error=None):
    kind, what, *_ = self.open[id]
    if value is None and not error:
      if kind == "bash" and self.chance.random() < 0.05: value = [f"$ {what}, exit 1", "no rule to make it", 1, True]
      elif kind == "bash": value = [f"$ {what}, exit 0", "".join(f"{self.chance.random()} of {what}\n" for _ in range(self.chance.choice([1, 5, 40, 300]))), 0]
      elif kind == "ask" and what != "main": value = "Go on"
    super().end(id, value, error)
  def program(self):
    self.count += 1
    n = self.count
    self.step("set", f"me.used, me.window = {self.long() * 2 // 5}, 1000000")
    text = f"Until day {self.day}: {'what was decided. ' * 200}"
    owed = "".join(f"answer({text if 'str' in str(self.heap.furb.asks[id]) else True!r}, {id!r})\n" for id in self.state["asks"])
    return owed + self.chance.choice([
      f"out{n} = await bash('make part{n}')\nprint(out{n})\n",
      f"out = await bash('make part{n}')\nprint(out[-2000:])\nsay('Part {n} is made')\n",
      f"def part{n}(x):\n  'Part {n} of the work.'\n  return x + {n}\nprint(part{n}(1))\n",
      f"rows{n} = [*range({n % 500})]\nprint(len(rows{n}))\n",
      f"a, b = await asyncio.gather(bash('look {n}'), read('src/{n % 40}.py', span()))\n",
      f"t = await read('src/{n % 40}.py')\nawait write(t.replace('x = ', 'x{n} = ', 0))\n",
      f"bash('slow {n}')\nsay('It runs')\n",
      f"await asyncio.sleep({n % 900})\nprint('later {n}')\n",
      f"1/0 + {n}\n",
      f"say('Done {n}')\n",
      f"say('Done {n}')\n",
    ])
  def settle(self, slow=False):
    while self.open:
      if self.replies() and (text := self.program()) and self.replies(): self.reply(text)  # it can stop a reply that wrote nothing yet
      elif ids := [id for id, (kind, what, *_) in self.open.items() if slow or "slow" not in what]: self.end(self.chance.choice(ids))
      else: break
      self.now += self.chance.choice([1, 5, 30])
  def until(self, moment):
    while (due := self.state["clock"]) and due <= moment:
      self.now = max(self.now, due)
      self.step("clock")
      assert self.state["clock"] != due, f"the clock of day {self.day} stands"
      self.settle()
    self.now = max(self.now, moment)
  def lives(self, days, begins=1_790_000_000):
    self.now = begins
    self.settle()
    self.step("run", "watch('date', 60)")
    for self.day in range(days):
      self.beat = beat()
      for moment in sorted(self.chance.randrange(8 * 3600, 23 * 3600) for _ in range(12)):
        self.until(begins + self.day * DAY + moment)
        self.say(f"Day {self.day}: " + "look at this part and say what is so. " * self.chance.choice([1, 3, 12]))
        self.settle()
      self.settle(slow=True)
      self.read, self.said = "", []
      self.sees("log that a start plays, bytes", sum(len(a) + len(b) for a, b in filter(None, self.log)))
      self.sees("steps that a start plays", len(self.log))
      self.sees("memory, MB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << (20 if sys.platform == "darwin" else 10)))

def used(pid):
  """The milliseconds of the processor that a process took, and the bytes of memory that are its own."""
  if sys.platform != "darwin":
    at = pathlib.Path(f"/proc/{pid}")
    return sum(map(int, (at / "stat").read_text().rpartition(")")[2].split()[11:13])) * 1000 / os.sysconf("SC_CLK_TCK"), (int((held := (at / "statm").read_text().split())[1]) - int(held[2])) * os.sysconf("SC_PAGE_SIZE")  # without the pages of files, which a Mac leaves out too
  told = (ctypes.c_uint64 * 12)()
  ctypes.CDLL(None).proc_pid_rusage(pid, 0, told)  # behind two words of its name: user, system, .., footprint
  return (told[2] + told[3]) / 24_000, told[9]

class Disk(Year):
  """The same year in a test of furb-daemon, which answers each event on stderr with what came of it."""
  def __init__(self, seed):
    self.gone = tempfile.TemporaryDirectory(prefix="fy")
    self.home, self.child, self.row, self.again, self.size, self.cuts, self.looks = pathlib.Path(self.gone.name), None, 0, 0, 0, 0, {}
    self.root = engine.HOME.parent.parent
    made = subprocess.run(["cargo", "test", "-q", "--no-run", "--workspace", "--lib", "--message-format=json"], cwd=self.root, check=True, stdout=-1).stdout  # with `-p furb-daemon` wasmtime bears other features, and 23 crates compile again for 80 s
    self.plays = next(one["executable"] for one in map(json.loads, made.splitlines()) if one.get("executable") and one["target"]["name"] == "furb_daemon"), "--ignored", "--nocapture", "a_year"
    (kit := self.home / "kits/watch").mkdir(parents=True)
    (kit / "agent.py").write_text(engine.KITS["watch"])
    (kit / "kit.toml").write_text('title = "Watch"\nabout = "It looks again by the clock."\n')
    os.environ |= {"FURB_INTERPRETER": str(pathlib.Path.home() / ".cache/furb/interpreter")} | os.environ | {"FURB_HOME": str(self.home), "FURB_ROOT": str(self.root), "FURB_KITS": str(self.home / "kits/watch"), "FURB_PROJECT": str(self.home / "projects/one"), "FURB_OWNER": "@ada", "FURB_SESSION": "one", "FURB_NAME": "one", "FURB_TOP": str(self.root)}  # for each look.py too, which plays in here and can read them as it loads
    for path in (self.root / "kits").glob("*/look.py"):
      self.looks[path.parent.name] = one = types.ModuleType(path.parent.name)
      one.__file__ = str(path)
      sys.path.insert(0, str(path.parent))
      exec(compile(path.read_text(), str(path), "exec"), vars(one))
      del sys.path[0]
    super().__init__(seed)
  def born(self): self.heap = types.SimpleNamespace(furb=types.SimpleNamespace(transcript=[], asks={}))
  def starts(self):
    if self.child: self.child.kill(), self.child.wait()
    if not self.child: subprocess.run(self.plays, env=os.environ | {"YEAR": str(self.home / "first")}, input=json.dumps([self.now, ["say", "@ada", "Hello"]]).encode(), stdout=subprocess.DEVNULL, check=True)  # it compiles the interpreter, which a release brings
    self.child, self.spent, self.again = subprocess.Popen(self.plays, env=os.environ | {"YEAR": str(self.home)}, stdin=-1, stdout=subprocess.DEVNULL, stderr=-1), 0, self.day + 10
    size = sum(one.stat().st_size for one in (self.home / "sessions").rglob("*") if one.is_file())
    if self.day: self.sees("what a day adds to the disk, kB", (size - self.size) / 10240)
    self.size = size
  def step(self, *event):
    if new := self.day >= self.again: self.starts()
    self.child.stdin.write(json.dumps([self.now, event]).encode() + b"\n")
    self.child.stdin.flush()
    said = json.loads(next(row for row in self.child.stderr if row[:1] == b"{" or print(row.decode(), end="", file=sys.stderr)))  # a note of the daemon and a panic stand there too, and go on to who plays this
    assert not said["why"], f"{event}: {said['why']}"
    (spent, memory), was, self.cuts = used(self.child.pid), self.cuts, len(said["stand"]["cuts"])
    self.sees("a start with no saved memory, ms" if new else "a new memory, ms" if self.cuts > was else "one step, ms", spent - self.spent)
    self.sees("memory, MB", memory / (1 << 20))
    stand = said["stand"]
    self.spent, self.state = spent, {"asks": stand["owes"], "clock": stand["clock"]}
    with contextlib.closing(sqlite3.connect(self.home / "sessions/0123456789abcdef/log")) as log:
      calls = [(row, json.loads(re.sub(r'{"the text":"(\w{64})"}', lambda one: json.dumps(*log.execute("select text from text where sha = ?", one.groups()).fetchone()), call))) for row, call in log.execute("select row, said from log where row > ? and by is not null order by row", [self.row])]
    self.row = stand["row"]
    for row, (kind, *words) in calls:
      if str(row) in stand["open"]: self.open[f"{kind}{row}"] = [kind, *words]
      if kind == "ask": self.heap.furb.asks[f"ask{row}"] = words
      if kind == "reply": self.heap.furb.transcript[words[1]:] = words[2]
    for id in [id for id in self.open if re.search(r"\d+", id)[0] not in stand["open"]]: del self.open[id]
    for id, (kind, *words) in [*self.open.items()]:
      if kind != "look" or id not in self.open: continue
      try: said = getattr(self.looks[words[0]], words[1])(*words[2]), None
      except (OSError, SystemExit) as why: said = None, f"{type(why).__name__}: {why}"  # no daemon is at its socket here, a look may refuse, and a real daemon says a fault so too
      self.step("done", id, *said)
  def lives(self, days):
    self.step("say", "@ada", "Hello")
    super().lives(days)
    self.child.kill()

if __name__ == "__main__":
  days, seed = ([int(one) for one in sys.argv[1:] if one != "--disk"] + [365, 1][len(sys.argv) - 1 - ("--disk" in sys.argv):])[:2]
  one, begun = (Disk if "--disk" in sys.argv else Year)(seed), time.perf_counter()
  one.lives(days)
  print(f"{days} days, {one.count} replies, {one.row} rows, {time.perf_counter() - begun:.0f} s. The worst of each quarter:")
  red = 0
  for what, most in (DISK if "--disk" in sys.argv else BOUNDS).items():
    quarters = [(sorted(much for day, much in one.worst[what].items() if day * 4 // days == n)[-3 if what[-2:] == "ms" else -1:] or [0])[0] for n in range(4)]  # a time counts once three days of a quarter took it, since a single step can meet a pause of the machine
    red += (bad := max(quarters) > most)
    print(f"{'RED  ' if bad else 'green'} {what:40} {' '.join(f'{much:12,.0f}' for much in quarters)}   at most {most:,}")
  sys.exit(red > 0)
