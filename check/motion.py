"""What moves in the window, judged on each frame that the program drew. Between two good images a block can jump, a line can flash and a key can wait, and no play sees that.

uv run -q --no-project -p 3.14 --with pyte python -B check/motion.py [SCENARIO ..]    streams, resizes, wheels, hovers, reads, ends
uv run -q --no-project -p 3.14 --with pyte python -B check/motion.py --control [SCENARIO ..]    each sees the fault that is planted for it

  jump   rows of text that change their place, where the scenario lets none move that way
  flash  cells that change and come back within 0.3 s with no key between
  late   the time from a key, a turn of the wheel, a move of the pointer or a new size to the frame that shows it

`Film` is for your own scenario too: it keeps each frame of a window of check/play.py whole, with the moment at which it came and with each key before it."""
import collections, concurrent.futures, contextlib, copy, os, pathlib, random, re, sys, tempfile, time, types
import play

END = b"\x1b[?2026l"
SPIN = set("⣇⡏⠟⠻⢹⣸⣴⣦")  # what shows that work goes on is made to change
BACK = 0.3  # seconds within which a cell that comes back was a flash
NEAR = 1  # rows below the last one that went up: the lower edge of a plate
CELLS = 12  # the fewest cells of a flash: a word that goes to the next row as the text grows is shorter
LATE = 0.05  # seconds from an input to its frame, three frames of a display

def kept(screen, at=0, last=None):
  """A frame: each cell as it stood then, and the text of each row without the bar beside the room, whose place changes while the row stays. A row that nothing wrote to is that of the last frame."""
  size = screen.columns, screen.lines
  same = last and last.size == size
  rows = [last.buffer[y] if same and y not in screen.dirty else tuple(screen.buffer[y][x] for x in range(size[0])) for y in range(size[1])]
  if last: screen.dirty.clear()
  return types.SimpleNamespace(at=at, size=size, columns=size[0], lines=size[1], buffer=rows, cursor=copy.copy(screen.cursor), texts=[last.texts[y] if same and last.buffer[y] is row else "".join(c.data for c in row).rstrip(" ▐") for y, row in enumerate(rows)])

class Film:
  """Each frame that a window draws from now on. What comes lies on a tape with its time, and is drawn once somebody looks at the window, so a slow drawing here makes no frame late."""
  def __init__(self, w):
    self.w, self.stream, self.puts, self.tape, self.frames, self.keys, self.loose, self.many = w, w.stream, w.put, collections.deque(), [kept(w.screen, time.monotonic())], [], 0, 0
    w.stream, w.put = self, self.put
    for name in ("text", "now", "at", "size"): setattr(w, name, lambda *x, did=getattr(w, name): (self.looks(), did(*x))[1])
  def feed(self, got):
    self.tape.append((time.monotonic(), got))
    self.many += got[-len(END):] == END
  def put(self, text):
    self.keys.append((time.monotonic(), text))
    self.puts(text)
  def looks(self):
    """Draw what lies on the tape, for all frames until now."""
    while self.tape:
      at, got = self.tape.popleft()
      self.loose += got.count(b"\x1b[2J")  # a screen that is emptied shows nothing until all of it is drawn again
      self.stream.feed(got)
      if got[-len(END):] == END: self.frames.append(kept(self.w.screen, at, self.frames[-1]))
    return self.frames
  def cut(self):
    """What was filmed until now, and a new film from here on, which begins with the last frame."""
    frames, keys = self.looks(), self.keys
    self.frames, self.keys, self.many = frames[-1:], [], 0
    return frames, keys
  def ends(self):
    self.looks()
    self.w.stream, self.w.put = self.stream, self.puts
    for name in ("text", "now", "at", "size"): delattr(self.w, name)

def moves(a, b):
  """Which rows of a frame stand in another place in the next one, as {how far down: [their text]}. A row counts by its text when it stands once in each."""
  if a.size != b.size: return {}
  old, new, made = collections.Counter(a.texts), {}, collections.defaultdict(list)
  for y, text in enumerate(b.texts): new.setdefault(text, []).append(y)
  for y, text in enumerate(a.texts):
    if len(re.findall(r"\w", text)) > 9 and old[text] == 1 and len(new.get(text, ())) == 1 and new[text][0] != y: made[new[text][0] - y].append(text)
  return made

def jumps(frames, may=lambda down: False):
  """The rows that moved in a way that nobody asked for, as (seconds, how far down, how many rows, one of them)."""
  return [(round(b.at - frames[0].at, 2), down, len(rows), rows[0].strip()[:40]) for a, b in zip(frames, frames[1:]) for down, rows in moves(a, b).items() if not may(down)]

def soft(one, two):
  """Whether the ink of a letter goes a small step, as under a light that passes over a word. A flash is a leap."""
  if one[0] != two[0] or one[2:] != two[2:] or not all(re.fullmatch("[0-9a-f]{6}", cell[1]) for cell in (one, two)): return False
  return max(abs(int(one[1][i:i + 2], 16) - int(two[1][i:i + 2], 16)) for i in (0, 2, 4)) <= 96

def flashes(frames, keys):
  """The frames in which cells came back that had changed with no key between, as {their number: (how many cells, the row where most of them stand)}."""
  made, was = {}, {}  # a cell to each value that it left a moment ago, with when that was
  for nth, (a, b) in enumerate(zip(frames, frames[1:]), 1):
    if a.size != b.size: was.clear(); continue
    # Rows that scroll pass other rows by, which is no flash. One that is short, that grows or that gets its time as it goes begins as it did.
    far = [0, *moves(a, b)]  # what grows between two rows moves the one above it further than the one below
    if moved := [y for down in range(min(far), max(far) + 1) if down for y, text in enumerate(a.texts) if re.search(r"\w", text) and 0 <= y + down < len(b.texts) and b.texts[y + down].startswith(text.rstrip()) for y in (y, y + down)]:
      was = {at: had for at, had in was.items() if at[0] > max(moved) + NEAR}
    back = collections.Counter()
    for y, (old, new) in enumerate(zip(a.buffer, b.buffer)):
      if old is new or old == new: continue
      for x, (one, two) in enumerate(zip(old, new)):
        if one == two or one[0] in SPIN or two[0] in SPIN or soft(one, two): continue
        left = [(had, at) for had, at in was.get((y, x), ()) if b.at - at < BACK] + [(one, b.at)]
        # one that came back over several others was gone for a moment too, unless a key began it, but a light that goes over a word changes its ink alone
        if any(had == two and (n == len(left) - 2 or any((other[0], other[2]) != (two[0], two[2]) for other, _ in left[n + 1:])) and not any(at - LATE * (n < len(left) - 2) <= t <= b.at for t, _ in keys) for n, (had, at) in enumerate(left[:-1])): back[y] += 1
        if not moved or y > max(moved) + NEAR: was[y, x] = left
    if back.total() >= CELLS: y = back.most_common(1)[0][0]; made[nth] = back.total(), f"{a.texts[y].strip()[:70]!r} -> {b.texts[y].strip()[:70]!r}"
  return made

def waits(frames, inputs):
  """The seconds from each input to the first frame that shows it, where inputs is [(seconds, what a frame must show)]."""
  return [next((f.at - at for f in frames if f.at >= at and shows(f)), 99) for at, shows in inputs]

def judged(name, frames, keys, took, may=lambda down: False, loose=0):
  """Hold the three laws on a film, and give what they counted and each one that broke."""
  if len(frames) < 6: return f"{name} proves nothing: it drew {len(frames)} frames", ["blind: too few frames"]
  jumped, flashed, took = jumps(frames, may), flashes(frames, keys), sorted(took)
  rows, half, free, broken = sum(n for _, _, n, _ in jumped), took[len(took) // 2] * 1000, os.getloadavg()[0] < os.cpu_count(), []
  if jumped:  # with the page before and after the first one, since a time and a row name no cause
    a, b = next((a, b) for a, b in zip(frames, frames[1:]) if any(not may(down) for down in moves(a, b)))
    broken.append("\n".join([f"jump: {rows} rows moved where none may, as (seconds, rows down, how many, one of them): {jumped[:6]}", "it was", *filter(str.strip, a.texts), "it became", *filter(str.strip, b.texts)]))
  if flashed or loose: broken.append(f"flash: cells changed and came back, as (seconds, how many, their row): {[(round(frames[n].at - frames[0].at, 2), *one) for n, one in flashed.items()][:6]}, and the screen was emptied {loose} times")
  if half >= LATE * 1000 * (1 if free else 4) or free and sum(t > 2 * LATE for t in took) > len(took) // 20:  # a busy machine is late by itself
    broken.append(f"late: {half:.0f} ms at the median, and the slowest {[round(t * 1000) for t in took[-5:]]} ms")
  return f"{name}: {len(frames)} frames, {rows} rows jump, {sum(n for n, _ in flashed.values())} cells flash, {len(took)} inputs show after {half:.1f} ms at the median and {took[-1] * 1000:.1f} ms at most", broken

SOME = "amber basin cedar delta ember fjord grove harbor island jasper kettle lantern meadow nickel orchard pepper quarry ribbon saddle timber umber valley willow yarrow zephyr anchor bridge candle dagger engine feather garnet hammer indigo jungle".split()
def parts(many, of="answer"):
  """Paragraphs of which no two rows are alike, since rows that repeat look as if they moved."""
  some = random.Random(of)
  return "\n\n".join(f"Part {n} of the {of} tells of " + ", ".join(some.choice(SOME) + " " + some.choice(SOME) for _ in range(12)) + "." for n in range(1, many + 1))
SLOW = """
whole = reply
def reply(ask):
  slow = False
  yield 0.5  # no real one begins sooner, and a block that goes as the next one comes would be a flash
  for one in whole(ask):
    slow = slow or str(one).startswith("# slowly")
    for at in range(0, len(one), 9) if slow and isinstance(one, str) else (): yield one[at:at + 9]; yield 0.02
    if not (slow and isinstance(one, str)): yield one
"""

@contextlib.contextmanager
def opened(*programs, kit="", size="120x40", steps=()):
  """A window on a session whose model writes these programs, one for each reply, and the first word is said."""
  with tempfile.TemporaryDirectory() as at:
    (planted := pathlib.Path(at, "planted")).mkdir()
    (planted / "kit.toml").write_text('about = "A planted fault"\n')
    (planted / "window.py").write_text(kit)
    world = play.World(kits=[planted] * bool(kit))
    (world.model / "model.py").write_text(play.MODEL + SLOW)
    try:
      for n, code in enumerate(programs, 1): (world.model / f"next{n:03}").write_text(code + "\n")
      world.programs = len(programs)
      try:
        for step in (f"open {size}", "see/20 Describe a task", *steps): world.step(step)
      except play.Red as why: raise play.Red(f"at `{step}`: {why}\n{world.face.brief()}") from None
      yield world, world.face
    finally: world.end()

def streams(kit=""):
  """While an answer streams, text goes up alone, nothing flashes, and what is typed shows at once: from the message through a program that is written and runs to the last word."""
  begins = f"say({parts(3, 'start')!r})"
  runs = "# slowly\n# Look at what stands here before the answer\none = await bash('sleep 0.4; echo the first command of the program is done')\n# Then look once more\nprint(await bash('sleep 0.4; echo the second command of the program is done'))"
  with opened(begins, runs, f"# slowly\nsay({parts(8)!r})", kit=kit, steps=("send go", "see/20 Part 3 of", "see/20 Done", "wait 1.5")) as (world, w):
    film, typed, n, end = Film(w), [], 0, time.monotonic() + 60
    w.put("tell me what is there\r")
    while "Part 8 of the answer" not in w.text() or film.frames[-1].at > time.monotonic() - 0.6:
      if time.monotonic() > end: raise play.Red(f"the answer never ended:\n{w.brief()}")
      time.sleep(0.15)
      if n < 40:
        n += 1
        typed.append((time.monotonic(), lambda f, n=n: any("z" * n in line for line in f.texts)))
        w.put("z")
    frames, keys = film.cut()
    return judged("streams", frames, keys, waits(frames, typed), may=lambda down: down < 0, loose=film.loose)

ENDS = "got = await bash('echo one; echo two')\nsay('All is said, in a line that is long enough to take two rows once the window is narrow, as most lines of an answer do.')"
def resizes(kit=""):
  """A new size shows in one step: what it drew first is what stands when all rests."""
  with opened(ENDS, kit=kit, steps=("send go", "see/20 All is said", "see/20 Done", "type a draft", "wait 1.5")) as (world, w):
    film, took, all_, keys_ = Film(w), [], [], []
    bare = lambda f: [re.sub(r"\d+(\.\d+)?s\b", "", line) for line in f.texts]
    for size in "90x30 70x30 60x24 60x16 80x20 120x40 118x40 116x38 114x36 100x30".split():
      film.cut()
      at, _ = time.monotonic(), w.size(size)
      time.sleep(0.7)
      frames, keys = film.cut()
      those = [f for f in frames if f"{f.size[0]}x{f.size[1]}" == size and f.at >= at]
      if not those: return "resizes: 0 frames", [f"late: nothing was drawn for {size}"]
      last = bare(those[-1])
      took += waits(those, [(at, lambda f: bare(f) == last)])
      all_ += those; keys_ += keys
    return judged("resizes", all_, keys_, took, loose=film.loose)

def wheels(kit=""):
  """The wheel moves the text its own way alone, three rows for a turn, and each turn shows at once. The input and the foot stay."""
  told, broke = [], []
  with opened(f"say({parts(99)!r})", kit=kit, steps=("send go", "see/40 Done", "key end", "see Part 99 of", "wait 1")) as (world, w):
    for name, way in ("up", 1), ("down", -1):
      film, turns, went, far = Film(w), [], {}, 0
      for n in range(1, 41):
        turns.append((time.monotonic(), lambda f, n=n: went[f.at] >= 3 * n))  # its own three rows, and not those of a turn before it
        world.step(f"wheel {name} 1")
        time.sleep(0.03)
      time.sleep(0.5)
      frames, keys = film.cut()
      film.ends()
      for a, b in zip(frames[:1] + frames, frames):
        if made := moves(a, b): far += way * max(made, key=lambda down: len(made[down]))
        went[b.at] = far
      said, bad = judged(f"wheels {name}", frames, keys, waits(frames, turns), may=lambda down: down * way > 0 and down % 3 == 0, loose=film.loose)
      told.append(said); broke += bad
  return "\n".join(told), broke

def hovers(kit=""):
  """The pointer lights what it is on at once, and moves nothing."""
  with opened(ENDS, kit=kit, steps=("send go", "see/20 All is said", "see/20 Done", "wait 1.5")) as (world, w):
    x, y = w.at("Ran echo one")
    film, moved = Film(w), []
    rest = tuple(c[1:3] for c in film.frames[-1].buffer[y - 1])
    for n in range(20):
      lit = n % 2 == 0
      moved.append((time.monotonic(), lambda f, lit=lit: (tuple(c[1:3] for c in f.buffer[y - 1]) != rest) == lit))
      w.put(f"\x1b[<35;{x + n % 5};{y if lit else 1}M")
      time.sleep(0.12)
    w.put(f"\x1b[<35;{x};{y}M")
    time.sleep(1.2)  # a rest shows a tip
    frames, keys = film.cut()
    return judged("hovers", frames, keys, waits(frames, moved), loose=film.loose)

def reads(kit=""):
  """An answer that comes while he reads further up moves no row there. One that is taller than the screen goes up until its first row is at the top, and stays so."""
  said = lambda of: f'# slowly\nsay("""{parts(9, of)}""")'
  with opened(said("first"), said("second"), said("third"), kit=kit, size="70x28", steps=("send go", "see/20 of the first tells", "see/20 Done", "key end", "see Part 9 of the first", "send more", "see/20 of the second tells", "key end", "wheel up 9", "wait 0.5")) as (world, w):
    told, broke, film = [], [], Film(w)
    world.step("see/40 Done")
    frames, keys = film.cut()
    a, b = judged("reads further up", frames, keys, [0.0], loose=film.loose)
    told.append(a); broke += b
    for step in ("key end", "see Part 9 of the second", "wait 0.5"): world.step(step)
    film.cut()
    for step in ("send again", "see/40 Part 1 of the third", "see/40 Done"): world.step(step)
    frames, keys = film.cut()
    a, b = judged("reads from the first row", frames, keys, [0.0], lambda down: down < 0, film.loose)
    stood = [next((y for y, text in enumerate(f.texts) if "Part 1 of the third" in text), 0) for f in frames]
    if not all(stood[next(n for n, y in enumerate(stood) if y):]) or not 0 < stood[-1] < 9: b.append("jump: the first row of the answer went off the screen, or does not stand at its top:\n" + "\n".join(frames[-1].texts))
    return "\n".join([*told, a]), broke + b

def ends(kit=""):
  """The end of a reply moves no row that he reads, and takes none away: an answer behind a command, before one, and two with one between them, on each screen."""
  long = lambda of, many: f'say("""{parts(many, of)}""")'
  told, broke = [], []
  for size, many in (("70x55", 14), ("70x28", 9), ("150x45", 20)):
    ways = {"first": f"# slowly\ngot = await bash('echo one; sleep 4')\n{long('first', many).replace('Part 7', 'pause 2.5' + chr(10) + 'Part 7')}", "second": f"# slowly\ngot = await bash('echo one')\n{long('second', many)}\nmore = await bash('sleep 1; echo two')", "third": f"# slowly\n{long('third', many)}\nmore = await bash('sleep 1; echo two')\n{long('fourth', 3)}", "last": long("last", many)}
    with opened(f"say({parts(many, 'start')!r})", *ways.values(), kit=kit, size=size, steps=("send go", "see/20 Part 1 of the start", "see/20 Done", "wait 1.5")) as (world, w):
      film = Film(w)
      for way in ways:
        for step in ("key end", "wait 0.5"): world.step(step)
        film.cut()
        for step in ("send more", f"see/40 Part 1 of the {way}", "wait 1", "see/40 Done", "wait 0.5"): world.step(step)
        frames, keys = film.cut()
        a, b = judged(f"the end of the {way} at {size}", frames, keys, [0.0], lambda down: down < 0, film.loose)
        stood = [any(f"Part 1 of the {way}" in text for text in f.texts) for f in frames]
        if gone := [n for n in range(stood.index(True), len(stood)) if not stood[n]]: b.append(f"jump: its first row was gone after {frames[gone[0]].at - frames[0].at:.2f} s, in {len(gone)} of {len(frames)} frames:\n" + "\n".join(filter(str.strip, frames[gone[0]].texts)))
        # An answer that comes whole can outgrow the screen in the step in which its reply ends.
        if len(feet := {f.texts[-1] for f, there in zip(frames, stood) if there and "Done" in f.texts[-1]}) > 1: b.append(f"flash: the foot said {feet}")
        told.append(a); broke += [f"{way} at {size}: {one}" for one in b]
  return "\n".join(told), broke

SCENARIOS = {f.__name__: f for f in (streams, resizes, wheels, hovers, reads, ends)}
GROWS = '@draws("top")\ndef grows(below): return column(below(), text("one row more")) if running() and int(me.now * 2) % 2 else below()\n'
PLANTS = {  # each fault as the window.py of a kit, and the law that must see it
  **dict.fromkeys(("streams", "reads", "ends"), ("jump", GROWS)),  # a part above the room that comes and goes
  "resizes": ("jump", 'seen = []\n@draws("top")\ndef twice(below):\n  if not seen or seen[-1][0] != me.width: seen.append((me.width, me.now))\n  if me.now - seen[-1][1] < 0.15: again(0.05); return column(below(), text("one row too many"))\n  return below()\n'),
  "wheels": ("late", 'were = []\n@draws("screen")\ndef old(below):\n  were.append((me.now, below())); again(0.02)\n  while len(were) > 1 and were[1][0] <= me.now - 0.25: were.pop(0)\n  return were[0][1]\n'),
  "hovers": ("flash", '@draws("foot")\ndef blinks(below):\n  again(0.1); n = int(me.now * 10) % 4\n  return text("") if n == 1 else text("something else that stands there for a moment") if n == 2 else below()\n'),
}

def plays(name, kit=""):
  try: return SCENARIOS[name](kit)
  except (play.Red, OSError) as why: return f"{name} fell", [f"red: {why}"]

def main(words):
  control, names = "--control" in words, [one for one in words if one[0] != "-"] or [*SCENARIOS]
  with concurrent.futures.ProcessPoolExecutor(2) as pool: got = [*pool.map(plays, names, [PLANTS[name][1] if control else "" for name in names])]
  bad = 0
  for name, (said, broken) in zip(names, got):
    law = PLANTS[name][0]
    seen = [one for one in broken if law + ": " in one]
    print(said)
    if control: print(f"  {law} sees what was planted: {seen[0][:140]}" if seen else f"  NOT SEEN by {law}, what was planted: {broken}")
    else: print(*(f"RED {one}" for one in broken), sep="\n", end="\n" * bool(broken))
    bad += not seen if control else bool(broken)
  return bool(bad)

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
