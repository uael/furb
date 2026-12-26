"""What follows the hand, a turn of the wheel, a held key, a drag, a new size, shows in the next picture of the display, also in a long session.

uv run -q --no-project -p 3.14 --with pyte python -B check/smooth.py    each turn alone, in a short session, in a long one and in a crowd: these laws, which hold on a busy machine too
  cost   the processor time of a turn: at most MOST, and in the long session hardly more than in the short one
  crowd  the same MOST beside many agents and many commands that run
  menu   the same MOST from a press or a key to the frame of the menu that it opens, there too
  even   each turn moves the text by as many rows as the others
  waste  one input draws one frame
  rest   once the hand stops nothing moves
.. check/smooth.py --control [LAW]    each law sees the fault that is planted for it
.. check/smooth.py --pace [TURNS] [WIDExHIGH]    what a person sees: the milliseconds until a window shows its talk, and then each action at the pace of a hand, from an input to its frame and between two
  frames, how many of these came more than a picture of a display of 60 Hz late, and what still moves after the last input. A busy machine makes these numbers worse, so no law stands on them
.. check/smooth.py --sample [TURNS]    where the time of a long turn of the wheel goes, by the `sample` of macOS. check/frame.py names the functions of the widgets"""
import collections, concurrent.futures, contextlib, ctypes, os, pathlib, re, statistics, subprocess, sys, time
import motion, play

MAC = sys.platform == "darwin"
MOST = 8.0 if MAC else 24.0  # milliseconds of a processor for one turn or menu: a display of 120 Hz shows a picture every 8.3, and a machine at GitHub is less than half as fast as the one of a person
FIXED = 8.0  # milliseconds of slower() on most machines at GitHub
GROWS = 1.5, 0.5 if MAC else 4.0  # how many times as much a turn may cost in the long session, and so many milliseconds more: where time counts and no instructions, the two sessions meet other moments of the machine
SHORT, LONG = 40, 700  # turns of a session
AGENTS, RUNS = 12, 60  # the crowd: agents, and the commands that they run
SIZE = 200, 57
UP, DOWN = "\x1b[<64;40;15M", "\x1b[<65;40;15M"
MENUS = {"the second button": ("\x1b[<2;40;15M\x1b[<2;40;15m", "All that you can do"), "ctrl+p": ("\x10", "Search commands, sessions and settings"), "/": ("/", "/model +Change the model"), "@": ("@", "≡ a\\.py")}  # what a person does, and what stands in the menu that it opens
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
STREAM = "# slowly\nsay(" + repr("\n\n".join(f"Part {n} of the stream tells of the harbor, and of what stands behind it at number {n * n}." for n in range(1, 60))) + ")"

def work(pid):
  """The milliseconds that a process took of a processor. macOS counts instructions, which other work does not change, and 14 million of them take a millisecond."""
  if not MAC: return sum(int(one.read_text().split()[0]) for one in pathlib.Path(f"/proc/{pid}/task").glob("*/schedstat")) / 1e6
  got = (ctypes.c_uint64 * 64)()
  if ctypes.CDLL(None).proc_pid_rusage(pid, 4, ctypes.byref(got)): raise ProcessLookupError(pid)
  return got[31] / 14e6

def slower():
  """How much longer this machine takes for one fixed work than most at GitHub do. One there took 7 ms for a turn for which another one took 31, so each cost is divided by it. Where instructions are counted it is 1."""
  if MAC: return 1.0
  def took():
    began = time.thread_time(); held = {f"{n} of the harbor": [n] for n in range(20_000)}; "".join(sorted(held, key=lambda one: one[::-1])).count("harbor")
    return time.thread_time() - began
  return min(took() for _ in range(3)) * 1000 / FIXED

@contextlib.contextmanager
def opened(turns, size=SIZE, kit="", crowd=False):
  steps = ("$ mkfifo hold", "window 1", "send go", "holds/60 furb log main | grep 'began say.*ALL IS SAID'", "window 1", "key end", "wait 0.5", "key end", "see/20 ALL IS SAID", *([f"holds/20 test $(pgrep -f 'cat hold' | wc -l) -ge {RUNS}"] if crowd else []), "wait 1.5")  # each command of the crowd waits at the pipe, and ends with the play
  with motion.opened(TURNS % turns + CROWD * crowd + ENDS, STREAM, kit=kit, size=f"{size[0]}x{size[1]}", steps=steps) as (world, w): yield world, w

def turned(w, many, key):
  """Each input alone, and the frames that it brings: (milliseconds of a processor for each, how far the text went at each, frames too many, moves after the last)."""
  film = motion.Film(w)
  began, went, waste = work(w.process.pid), [], 0
  for _ in range(many):
    w.put(key)
    end = time.monotonic() + 5
    while not film.many and time.monotonic() < end: time.sleep(0.002)
    time.sleep(0.01)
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
    began, late, stood = work(w.process.pid), time.monotonic() + 5, 0
    w.put(key)
    while any(re.search(sign, row) for row in film.frames[-1].texts) != there:
      if film.many: stood, film.many = work(w.process.pid), 0  # before the frame is drawn here, since the window goes on meanwhile
      film.looks()
      time.sleep(0.001)
      if time.monotonic() > late: raise play.Red(f"menu: {did} shows nothing:\n{w.brief()}")
    costs[did].append((stood - began) / slow)
    film.ends()
    time.sleep(0.3)
  for _ in range(8):
    slow = slower()
    for name, (key, sign) in MENUS.items(): step(name, key, sign, True); step(f"the way out of {name}", "\x7f" if key.isprintable() else "\x1b", sign, False)
  return {did: statistics.median(took) for did, took in costs.items()}

def played(turns, crowd, kit=""):
  """What a session shows: the cost of a turn, how far each went, the frames too many, the moves after the last, and each menu."""
  with opened(turns, kit=kit, crowd=crowd) as (world, w):
    turned(w, 10, UP)  # what is drawn for the first time costs more
    rounds = [turned(w, 20, UP) for _ in range(3)]
    return min(one[0] for one in rounds), sum((one[1] for one in rounds), []), sum(one[2] for one in rounds), sum(one[3] for one in rounds), opens(w) if crowd else {}

def judged(kit="", plays=((SHORT, False), (LONG, False), (SHORT, True))):
  """Plays the sessions, each as its turns and whether a crowd is there, and gives the laws that broke."""
  broken, costs = [], []
  with concurrent.futures.ProcessPoolExecutor(3) as pool: got = [*pool.map(played, *zip(*plays), [kit] * len(plays))]
  for (turns, crowd), (cost, went, waste, late, menus) in zip(plays, got):
    if not cost or not all(menus.values()): broken.append(f"blind: a cost of nothing was not measured: {cost} {menus}")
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
  "cost": '@draws("top")\ndef slow(below):\n  sum(len(str(a)) for _ in range(9) for a in view.talk.log)\n  return below()\n',
  "crowd": '@draws("top")\ndef slow(below):\n  for _ in range(4000): running()\n  return below()\n',
  "menu": '@on("menu")\ndef slow(*_): sum(n * n for n in range(1_000_000))\n',
  "even": 'count = [0]\n@on("wheel")\ndef uneven(*_):\n  count[0] += 1\n  if count[0] % 3 == 0: holder().wheel(-3)\n',
  "waste": 'late = [0.0]\n@on("wheel")\ndef twice(*_): late[0] = me.now + 0.004\n@draws("foot")\ndef foot(below):\n  if late[0] > me.now: again(0.004); return text("before")\n  return below()\n',
  "rest": 'due = [0.0]\n@on("wheel")\ndef later(*_): due[0] = me.now + 0.2; again(0.2)\n@draws("top")\ndef goes(below):\n  if due[0]:\n    if me.now >= due[0]: due[0] = 0.0; holder().wheel(-3)\n    else: again(due[0] - me.now)\n  return below()\n',
}

# What a person sees, at the pace of a hand.

def paced(w, name, inputs, rate, tail=0.6):
  """Give inputs at so many a second, while the window's own thread notes the moment of each frame."""
  film, sent = motion.Film(w), []
  start = time.monotonic() + 0.05
  for n, one in enumerate(inputs):
    while (left := start + n / rate - time.monotonic()) > 0: time.sleep(left if left > 0.002 else 0)
    sent.append(time.monotonic())
    one() if callable(one) else w.put(one)
  time.sleep(tail)
  frames, _ = film.cut()
  film.ends()
  go = [b for a, b in zip(frames, frames[1:]) if b.at >= sent[0] and a.buffer != b.buffer]
  if len(go) < 3: return print(f"{name:16} {len(go)} frames, so nothing moved")
  part = lambda x, p: sorted(x)[min(len(x) - 1, int(len(x) * p))]
  late = [(next((f.at for f in go if f.at >= at), at) - at) * 1000 for at in sent]
  gaps = [(b.at - a.at) * 1000 for a, b in zip(go, go[1:])]
  after = [f for f in go if f.at > sent[-1]]
  print(f"{name:16}{(len(go) - 1) / (go[-1].at - go[0].at):5.0f}/s of {rate:3}  to frame {part(late, .5):5.1f} {part(late, .99):6.1f} {max(late):6.1f}  between {part(gaps, .5):5.1f} {part(gaps, .99):6.1f}  late {sum(gap > 1000 / rate + 16.7 for gap in gaps):3}  "
    f"{len(after)} after the hand, until {max((f.at - sent[-1]) * 1000 for f in after) if after else 0:4.0f} ms", flush=True)

def pace(world, w, size):
  wide, high = size
  point = lambda x, y, code=0, end="M": f"\x1b[<{code};{x};{y}{end}"
  def fling(way):
    speed, left, made = 50.0, 0.0, []
    while speed > 0.6: left += speed / 8; made.append(way * int(left)); left -= int(left); speed *= 0.97
    return [one for one in made if one]
  paced(w, "wheel up", [UP] * 100, 120); paced(w, "wheel down", [DOWN] * 80, 120)
  paced(w, "fling up", fling(UP), 120); paced(w, "fling down", fling(DOWN), 120)
  paced(w, "page up", ["\x1b[5~"] * 40, 30); paced(w, "page down", ["\x1b[6~"] * 36, 30)
  world.step("key end"); time.sleep(0.5)
  paced(w, "typing", [*"the harbor of the day is told here with some words "], 30)
  paced(w, "arrow left", ["\x1b[D"] * 40, 30); w.put("\x05\x15"); time.sleep(0.3)
  paced(w, "drag", [point(30, 8)] + [point(30 + n % 60, 8 + n * (high - 20) // 100, 32) for n in range(100)] + [point(80, high - 13, 0, "m")], 120); time.sleep(0.3)
  paced(w, "size", [lambda n=n: w.size(f"{wide - n % 20}x{high - n % 8}") for n in range(1, 41)], 60); w.size(f"{wide}x{high}"); time.sleep(0.5)
  w.put("/"); time.sleep(0.4); paced(w, "list", ["\x1b[B"] * 40, 30); world.step("key esc"); w.put("\x15"); time.sleep(0.3)
  w.put("tell more\r"); world.step("see/20 Part 3 of the stream")
  paced(w, "wheel, it writes", ([UP] * 20 + [DOWN] * 20) * 3, 120)

def main(words):
  turns = next((int(one) for one in words if one.isdecimal()), LONG)
  size = next((tuple(map(int, one.split("x"))) for one in words if re.fullmatch(r"\d+x\d+", one)), SIZE)
  if words[:1] == ["--control"]:
    bad = []
    for law, planted in PLANTS.items() if len(words) < 2 else [(words[1], PLANTS[words[1]])]:
      seen = [one for one in judged(planted, ((SHORT, True),) if law in ("crowd", "menu") else ((SHORT, False), (LONG, False))) if one.startswith(law + ":")]
      print(f"{law}: " + (f"sees what was planted: {seen[0][:120]}" if seen else "NOT SEEN, what was planted"), flush=True); bad += [law] * (not seen)
    return bool(bad)
  if words[:1] in (["--pace"], ["--sample"]):
    with opened(turns, size) as (world, w):
      if words[0] == "--sample":
        out = subprocess.Popen(["sample", str(w.process.pid), "3", "1", "-mayDie"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        while out.poll() is None and (film := motion.Film(w)):
          for key in [UP] * 40 + [DOWN] * 40:
            w.put(key)
            while not film.many: time.sleep(0.001)
            film.cut()
          film.ends()
          if w.process.poll() is not None: break
        print(out.stdout.read()[:12000])
        return False
      print(f"{turns} turns at {size[0]}x{size[1]}, a load of {os.getloadavg()[0]:.0f} on {os.cpu_count()} processors. Milliseconds: the median, the 99th of a hundred and the slowest")
      begun = time.monotonic()
      world.step(f"open/0 {size[0]}x{size[1]}")
      world.until(lambda: "ALL IS SAID" in world.face.text(), 20, "a second window never shows the talk")
      print(f"a window shows its talk after {1000 * (time.monotonic() - begun):.0f} ms")
      pace(world, w, size)
    return False
  broken = judged()
  print("\n".join(broken) or "what follows the hand holds")
  return bool(broken)

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
