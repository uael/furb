"""What follows the hand, a turn of the wheel, a held key, a drag, a new size, shows in the next picture of the display, also in a long session.

uv run -q --no-project -p 3.14 --with pyte python -B check/smooth.py    each turn alone, in a short session, in a long one and in a crowd: these laws, which hold on a busy machine too. FURB_PLAYED names an installed furb, since one of a plain cargo build takes three times as long
  cost   the processor time of a turn: at most MOST, and in the long session hardly more than in the short one
  crowd  the same MOST beside many agents and many commands that run
  menu   the same MOST from a press or a key to the frame of the menu that it opens, there too
  even   each turn moves the text by as many rows as the others
  waste  one input draws one frame
  rest   once the hand stops nothing moves
.. check/smooth.py --control [LAW ..]    each law sees the fault that is planted for it"""
import collections, concurrent.futures, contextlib, ctypes, io, os, re, statistics, sys, time
import motion, play

MAC = sys.platform == "darwin"
MOST = 8.0 if MAC else 24.0  # milliseconds of a processor for one turn or menu: a display of 120 Hz shows a picture every 8.3, and a machine at GitHub is less than half as fast as the one of a person
FIXED = 8.0  # milliseconds of slower() on most machines at GitHub
GROWS = 1.5, 0.5 if MAC else 4.0  # how many times as much a turn may cost in the long session, and so many milliseconds more: where time counts and no instructions, the two sessions meet other moments of the machine
SHORT, LONG = 40, 700  # turns of a session
AGENTS, RUNS = 12, 60  # the crowd
SIZE = 200, 57
UP = "\x1b[<64;40;15M"
MENUS = {"the second button": ("\x1b[<2;40;15M\x1b[<2;40;15m", "All commands"), "ctrl+p": ("\x10", "Search commands, sessions and settings"), "/": ("/", "/model +Change the model"), "@": ("@", "≡ a\\.py")}  # what a person does, and what stands in the menu that it opens
TURNS = '''for turn in range(%d):
  say(f"""## Part {turn}

The harbor of day {turn} is told here with **some words** and `code{turn}.py`, long enough that it takes a second row in the window of a person who reads it at this width, as most do.

- one thing of {turn}
- another thing of {turn}

```python
def f{turn}(a, b):
  return a + b + {turn}
```""")
  if turn %% 10 == 0: await bash(f"echo the command of {turn}")'''
ENDS = '\nsay("ALL IS" + " SAID")'
CROWD = f'''
for n in range({AGENTS}): await start_agent(f"hand{{n}}", first="for _ in range({RUNS // AGENTS}): bash('cat hold', timeout=3600)")'''

def work(pid):
  """The milliseconds that a process took of a processor. macOS counts instructions, which other work does not change, and 14 million of them take a millisecond."""
  if not MAC: return time.clock_gettime_ns(~pid << 3 | 2) / 1e6  # the clock of a process, by the number that clock_getcpuclockid makes. It keeps what a thread did once it ended
  got = (ctypes.c_uint64 * 64)()
  if ctypes.CDLL(None).proc_pid_rusage(pid, 4, ctypes.byref(got)): raise ProcessLookupError(pid)
  return got[31] / 14e6

def slower():
  """How much longer this machine takes for one fixed work than most at GitHub do, of which some take four times as long as others: each cost is divided by it. Where instructions are counted it is 1."""
  if MAC: return 1.0
  def took():
    began = time.thread_time(); held = {f"{n} of the harbor": [n] for n in range(20_000)}; "".join(sorted(held, key=lambda one: one[::-1])).count("harbor")
    return time.thread_time() - began
  return min(took() for _ in range(3)) * 1000 / FIXED

@contextlib.contextmanager
def opened(turns, kit="", crowd=False):
  hold = f"hold{os.getpid()}"
  steps = (f"$ mkfifo {hold}", "window 1", "send go", "holds/60 furb log main | grep 'began say.*ALL IS SAID'", "window 1", "key end", "wait 0.5", "key end", "wait 0.1", "see/20 ALL IS SAID", *([f"holds/20 test $(pgrep -f 'cat {hold}' | wc -l) -ge {RUNS}"] if crowd else []), "wait 1.5")  # a pipe of its own, since another crowd can wait beside it
  with motion.opened(TURNS % turns + CROWD.replace("cat hold", f"cat {hold}") * crowd + ENDS, kit=kit, size=f"{SIZE[0]}x{SIZE[1]}", steps=steps) as (world, w): yield world, w

def turned(w, many, key):
  """Each input alone, and the frames that it brings: (milliseconds of a processor for each, how far the text went at each, frames too many, moves after the last)."""
  film = motion.Film(w)
  began, went, waste = work(w.process.pid), [], 0
  for _ in range(many):
    w.put(key)
    end = time.monotonic() + 5
    while not film.many and time.monotonic() < end: time.sleep(0.002)
    time.sleep(0.04)  # a second frame comes a thirtieth of a second after the first at the soonest
    frames, _ = film.cut()
    far = {down for a, b in zip(frames, frames[1:]) for down in motion.moves(a, b)}
    went.append(max(far, key=abs) if far else 0)
    waste += max(len(frames) - 2, 0)
  cost = (work(w.process.pid) - began) / many / slower()
  time.sleep(0.5)
  frames, _ = film.cut()
  film.ends()
  return cost, went, waste, sum(bool(motion.moves(a, b)) for a, b in zip(frames, frames[1:]))  # a time of the session that goes on moves no text

def opens(w):
  """Each menu opened and shut eight times: the milliseconds of a processor until the frame that shows it stands, in the middle of all, by what a person did."""
  costs = collections.defaultdict(list)
  def step(did, key, sign, there):
    film = motion.Film(w)
    shown = lambda: any(re.search(sign, row) for row in film.frames[-1].texts) == there
    if shown(): raise play.Red(f"menu: what shows {did} stands before it:\n{w.brief()}")
    began, late, stood = work(w.process.pid), time.monotonic() + 5, 0
    w.put(key)
    while not shown():
      if film.many: stood, film.many = work(w.process.pid), 0  # before the frame is drawn here, since the window goes on meanwhile
      film.looks()
      time.sleep(0.001)
      if time.monotonic() > late: raise play.Red(f"menu: {did} shows nothing:\n{w.brief()}")
    if film.many: stood = work(w.process.pid)  # the frame that shows it came between the two looks
    costs[did].append((stood - began) / slow)
    film.ends()
    time.sleep(0.3)
  for _ in range(8):
    slow = slower()
    for name, (key, sign) in MENUS.items(): step(name, key, sign, True); step(f"the way out of {name}", "\x7f" if key.isprintable() else "\x1b", sign, False)
  return {did: statistics.median(took) for did, took in costs.items()}

def played(turns, crowd, kit=""):
  with opened(turns, kit=kit, crowd=crowd) as (world, w):
    turned(w, 10, UP)  # what is drawn for the first time costs more
    rounds = [turned(w, 20, UP) for _ in range(3)]
    return min(one[0] for one in rounds), sum((one[1] for one in rounds), []), sum(one[2] for one in rounds), sum(one[3] for one in rounds), opens(w) if crowd else {}

def judged(kit="", plays=((SHORT, False), (LONG, False), (SHORT, True))):
  broken, costs = [], []
  with concurrent.futures.ProcessPoolExecutor(3) as pool: got = [*pool.map(played, *zip(*plays), [kit] * len(plays))]
  for (turns, crowd), (cost, went, waste, late, menus) in zip(plays, got):
    if min(cost, *menus.values(), 1) <= 0: broken.append(f"blind: a cost of nothing was not measured: {cost} {menus}")
    usual = statistics.mode(went)
    print(f"  {turns} turns{f', {AGENTS} agents and {RUNS} commands' * crowd} at {SIZE[0]}x{SIZE[1]}: {cost:.1f} ms of a processor for each turn of the wheel, {usual} rows down at each, {waste} frames too many, {late} moves after the last, on a machine that takes {slower():.2f} of the usual time")
    if menus: print("  a menu there: " + ", ".join(f"{one:.1f} ms for {name}" for name, one in menus.items()))
    broken += [f"menu: {name} takes {one:.1f} ms of a processor, and {MOST:.0f} are there" for name, one in menus.items() if one > MOST]
    if crowd:  # its spinner and its seconds move by themselves, so the laws on what moves say nothing here
      if cost > MOST: broken.append(f"crowd: a turn takes {cost:.1f} ms of a processor beside {AGENTS} agents and {RUNS} commands, and {MOST:.0f} are there")
      continue
    costs.append(cost)
    if not usual or sum(far != usual for far in went) > len(went) // 20: broken.append(f"even: the text went {sorted(set(went))} rows at a turn, and {usual} is usual")
    if waste > len(went) // 20: broken.append(f"waste: {waste} frames for {len(went)} turns came beside another")  # the session says something by itself now and then
    if late: broken.append(f"rest: the text moves {late} times after the last turn")
  if len(costs) > 1:
    if costs[1] > MOST: broken.append(f"cost: a turn takes {costs[1]:.1f} ms of a processor, and {MOST:.0f} are there")
    if costs[1] > costs[0] * GROWS[0] + GROWS[1]: broken.append(f"cost: a turn takes {costs[0]:.1f} ms with {SHORT} turns and {costs[1]:.1f} with {LONG}, so it grows with the past")
  return broken

PLANTS = {  # each fault as the window.py of a kit
  "cost": '@draws("top")\ndef slow(below):\n  sum(len(str(a)) for _ in range(80) for a in view.talk.log)\n  return below()\n',
  "crowd": '@draws("top")\ndef slow(below):\n  for _ in range(60_000): running()\n  return below()\n',
  "menu": '@on("menu")\ndef slow(*_): sum(n * n for n in range(1_000_000))\n',
  "even": 'count = [0]\n@on("wheel")\ndef turns(*_): count[0] += 1\n@draws("foot")\ndef uneven(below): return column(below(), text("one row more")) if count[0] // 3 % 2 else below()\n',
  "waste": 'late = [0]\nclass Twice(dict):\n  def update(self, *those):\n    dict.update(self, *those)\n    if late[0]: me.drawn = -1.0\nme.laid = Twice(me.laid)\n@on("wheel")\ndef twice(*_): late[0] = 2\n@draws("top")\ndef top(below):\n  late[0] = max(late[0] - 1, 0)\n  return column(below(), text("before")) if late[0] else below()\n',
  "rest": 'due, more = [0.0], [0]\n@on("wheel")\ndef later(*_): due[0] = me.now + 0.2; again(0.2)\n@draws("top")\ndef goes(below):\n  if due[0] and me.now >= due[0]: due[0] = 0.0; more[0] ^= 1\n  elif due[0]: again(due[0] - me.now)\n  return column(below(), text("one row more")) if more[0] else below()\n',
}

def sees(law):
  with contextlib.redirect_stdout(io.StringIO()): broken = judged(PLANTS[law], ((SHORT, law in ("crowd", "menu")), (LONG, False))[:1 + (law == "cost")])
  seen = [one for one in broken if one.startswith(law + ":")]
  return f"{law}: " + (f"sees what was planted: {seen[0][:120]}" if seen else "NOT SEEN, what was planted")

def main(words):
  if words[:1] == ["--control"]:
    with concurrent.futures.ProcessPoolExecutor(4) as pool: got = [*pool.map(sees, words[1:] or PLANTS)]
    print(*got, sep="\n")
    return "NOT SEEN" in str(got)
  broken = judged()
  print("\n".join(f"RED {one}" for one in broken) or "what follows the hand holds")
  return bool(broken)

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
