"""Look at the window of furb: plays steps of check/play.py on the real program, in a home of its own, and prints the screen at each `look` and at the end. `png /tmp/a.png` keeps it as an image too, as a person sees it: look at that before you call a view good. `film /tmp/f.png`
behind `open` and in front of the steps judges how it goes from one image to the next, up to the next `film`, and `diff /tmp/d.png` what differs from the last look, png or diff.

uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/look.py [KIT] 'open 70x28' 'wait 1' look 'type /branches' 'key enter' 'png /tmp/a.png' past
KIT is a folder with a kit.toml, wherever it lies: it is on beside the kits of furb. `past` prints what the model read last. The steps stand at the top of check/play.py, and the model says "heard: .." unless a step `model` gives its program."""
import functools, os, pathlib, pwd, re, sys, time
import motion, play

FONTS = "~/.cache/furb/fonts/JetBrainsMono-{}.ttf ~/Library/Fonts/JetBrainsMono-{}.ttf /Library/Fonts/JetBrainsMono-{}.ttf /System/Library/Fonts/Menlo.ttc /usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf".split()
REST = ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Apple Symbols.ttf", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"]
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"
NAMED = dict(zip("black red green brown blue magenta cyan white".split(), "1d1f21 cc6666 b5bd68 f0c674 81a2be b294bb 8abeb7 c5c8c6".split()))

@functools.cache
def font(at, size=50, weight=0):
  """The first font of the machine for at=0, and those that lend it a sign after it. 50 gives JetBrains Mono cells of whole pixels, so its boxes meet."""
  from PIL import ImageFont
  if at: return ImageFont.truetype(REST[at - 1], size)
  path = next(one for one in (one.replace("~", pwd.getpwuid(os.getuid()).pw_dir).format(("Regular", "Bold", "Italic")[weight]) for one in FONTS) if os.path.exists(one))  # the home of the person, since that behind the door is new
  return ImageFont.truetype(path, size, index=weight if path.endswith("ttc") else 0)

@functools.cache
def lent(sign):
  """Which font has a sign: -1 for one in colors, None for one that none has."""
  has = lambda at: any(mask := bytes(font(at).getmask(sign))) and mask != bytes(font(at).getmask("\U0010ffff"))
  return -1 if ord(sign[0]) in range(0x1f300, 0x1fb00) and os.path.exists(EMOJI) else next((at for at in range(len(REST) + 1) if (not at or os.path.exists(REST[at - 1])) and has(at)), None)

def drawn(face, screen=None):
  """The screen of a window as an image, drawn twice as large and then halved. A sign that no font has is an empty box, and so is the cell of an image."""
  from PIL import Image, ImageDraw, ImageFont
  screen, wide, (up, down) = screen or motion.kept(face.screen), round(font(0).getlength("M")), font(0).getmetrics()
  high, color = up + down, lambda name, other: "#" + (NAMED.get(name.removeprefix("bright"), name) if name != "default" else other)
  made = Image.new("RGB", (screen.columns * wide, screen.lines * high), "#" + face.paper)
  draw, signs = ImageDraw.Draw(made), []
  for y in range(screen.lines):
    for x in range(screen.columns):
      cell, many = screen.buffer[y][x], 1 + (x + 1 < screen.columns and not screen.buffer[y][x + 1].data)
      ink, paper = (color(cell.fg, face.ink), color(cell.bg, face.paper))[::-1 if cell.reverse else 1]
      if cell.blink: ink = "#" + "".join(f"{(int(ink[n:n + 2], 16) + int(paper[n:n + 2], 16)) // 2:02x}" for n in (1, 3, 5))  # play.py: half as bright
      box = [x * wide, y * high, (x + many) * wide - 1, (y + 1) * high - 1]
      if cell.data and paper != "#" + face.paper: draw.rectangle(box, fill=paper)
      if cell.underscore: draw.rectangle([box[0], box[1] + up + 6, box[2], box[1] + up + 8], fill=ink)
      if cell.strikethrough: draw.rectangle([box[0], box[1] + up - 18, box[2], box[1] + up - 16], fill=ink)
      if cell.data.strip(): signs.append((cell, ink, box))
  for cell, ink, (x, y, right, low) in signs:
    room, at = right - x + 1, lent(cell.data)
    if "\u2800" < cell.data < "\u2900":  # a terminal draws these itself, each dot as far from the next as the cells allow
      for nth, (across, down) in enumerate([(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]):
        left, top = x + room * (2 * across + 1) // 4, y + high * (2 * down + 1) // 8
        if ord(cell.data) >> nth & 1: draw.rectangle([left - room // 8, top - room // 8, left + room // 8, top + room // 8], fill=ink)
    elif at is None: draw.rectangle([x + 3, y + 3, right - 3, low - 3], outline=ink)
    elif at < 0:
      one = Image.new("RGBA", (220, 220))
      ImageDraw.Draw(one).text((10, 10), cell.data, font=ImageFont.truetype(EMOJI, 160), embedded_color=True)
      one = one.crop(one.getbbox() or (0, 0, 1, 1)).resize((room - 4, room - 4))
      made.paste(one, (x + 2, y + (high - room) // 2 + 2), one)
    elif at: draw.text((x + room / 2, y + up), cell.data, fill=ink, anchor="ms", font=font(at, min(50, int(50 * room / max(1, font(at).getlength(cell.data))))))
    else: draw.text((x, y + up), cell.data, fill=ink, anchor="ls", font=font(0, 50, 1 if cell.bold else 2 if cell.italics else 0))
  if not screen.cursor.hidden: draw.rectangle([screen.cursor.x * wide, screen.cursor.y * high, screen.cursor.x * wide + 4, (screen.cursor.y + 1) * high - 1], fill="#" + face.ink)
  return made.resize((made.width // 2, made.height // 2), Image.BOX)

# How it goes from one image to the next.

WAYS = {code: name for name, code in play.KEYS.items()}
def did(text):
  if m := re.match(r"\x1b\[<(\d+);(\d+);(\d+)", text): return {0: "press", 2: "menu", 32: "drag", 35: "point", 64: "wheel up", 65: "wheel down"}.get(int(m[1]), "mouse") + f" {m[2]},{m[3]}"
  return WAYS.get(text) or (f"ctrl+{chr(ord(text) + 96)}" if len(text) == 1 and text < " " else f"\u2018{text[:30]}\u2019")
def around(those):
  cells = [(x, y) for a, b in zip(those, those[1:]) if a.size == b.size for y, (old, new) in enumerate(zip(a.buffer, b.buffer)) if old is not new for x, (one, two) in enumerate(zip(old, new)) if one != two]
  if not cells or len({one.size for one in those}) > 1: return None
  (left, right), (top, low) = ((min(one), max(one) + 1) for one in zip(*cells))
  return max(0, left - 4), max(0, top - 2), min(those[0].columns, max(right + 4, left + 44)), min(those[0].lines, low + 2)
def sheet(face, those, path):
  """Frames below each other or side by side, each cut to where they differ and with its words above it. More than 1,568 pixels of a side a model sees only smaller."""
  from PIL import Image, ImageDraw
  area, cell, tiles = around([one for one, _ in those]), (round(font(0).getlength("M")) / 2, sum(font(0).getmetrics()) / 2), []
  for one, words in those:
    shot = drawn(face, one)
    if area: shot = shot.crop(tuple(round(n * cell[k % 2]) for k, n in enumerate(area)))
    tile = Image.new("RGB", (shot.width + 16, shot.height + 40), "#ffb84d")
    ImageDraw.Draw(tile).text((8, 2), words, fill="#101010", font=font(0, 24))
    tile.paste(shot, (8, 32)); tiles.append(tile)
  wide, high = max(one.width for one in tiles), max(one.height for one in tiles)
  many = min(range(1, len(tiles) + 1), key=lambda n: max(wide * n, high * -(-len(tiles) // n)))
  made = Image.new("RGB", (wide * many, high * -(-len(tiles) // many)), "#404040")
  for n, one in enumerate(tiles): made.paste(one, (n % many * wide, n // many * high))
  made.thumbnail((1568, 1568)); made.save(pathlib.Path(path).expanduser())
def judged(film, path):
  """What jumps, flashes or comes late from the first step of a film to its last, as rows of text, and the frames that tell it as one image."""
  time.sleep(0.35)
  (frames, keys), face = film.cut(), film.w
  film.ends()
  acts = [(at, did(key)) for at, key in keys if not re.match(r"\x1b(\[[?<\d;]*[cRunm]|\[\?|[\]P])", key)]  # what the terminal answers by itself is no act, nor is a button that goes up
  since = lambda n: f"{frames[n].at - frames[0].at:.2f} s"
  jumped = {n: made for n, (a, b) in enumerate(zip(frames, frames[1:]), 1) if (made := motion.moves(a, b))}
  flashed = motion.flashes(frames, acts)
  came = {next((n for n, one in enumerate(frames) if one.at >= at), 0): (word, at) for at, word in reversed(acts)}
  took = sorted(((frames[n].at - at, n, word) for n, (word, at) in came.items() if n), reverse=True)
  print(f"-- a film of {len(frames)} frames in {frames[-1].at - frames[0].at:.1f} s: {len(jumped)} move rows, {len(flashed)} flash" + (f", and what he did shows after {1000 * took[len(took) // 2][0]:.0f} ms in the middle and {1000 * took[0][0]:.0f} at most, on {took[0][2]}" if took else ""))
  for n, made in [*jumped.items()][:12]: print(f"   {since(n)}: {', '.join(f'{len(those)} rows go {abs(by)} {chr(100) if by > 0 else chr(117)}{chr(111) + chr(119) + chr(110) if by > 0 else chr(112)}, as {those[0].strip()[:40]!r}' for by, those in made.items())}" + (f"  after {came[n][0]}" if n in came else ""))
  for n, (cells, row) in flashed.items(): print(f"   {since(n)}: FLASH of {cells} cells at {row!r}")
  for ago, n, word in took:
    if ago > motion.LATE: print(f"   {since(n)}: LATE by {1000 * ago:.0f} ms after {word}")
  those = sorted({0, len(frames) - 1, *[n + k for n in [*flashed][:3] for k in (-1, 0)], *[*jumped][:3], *[n for n in came if n][:4]})
  sheet(face, [(frames[n], f"{since(n)} {came[n][0] if n in came else ''}") for n in those if n >= 0], path)
def differs(face, was, path):
  now = motion.kept(face.screen)
  if not was or was.size != now.size: return print("-- the first look of this size: the next diff tells what differs from it")
  those = [y for y in range(now.lines) if was.buffer[y] != now.buffer[y]]
  for y in those: print(f"{y + 1:>3} {was.texts[y].strip()[:90]!r} -> {now.texts[y].strip()[:90]!r}" if was.texts[y] != now.texts[y] else f"{y + 1:>3} {now.texts[y].strip()[:90]!r} in another look")
  sheet(face, [(was, "before"), (now, "after")], path) if those else print("-- nothing differs")

def shown(world): return "\n".join(f"{n:>3} {row}" for n, row in enumerate(world.face.text().split("\n"), 1)) if world.face else "No window is open: begin with the step open"

class Looked(play.World):
  """A step that is given no seconds is red once the words of the window stood still: who looks wants to see what stands there, and while furb works its clock moves."""
  def step(self, line):
    self.plain = line.split(" ")[0] in ("see", "once", "press", "menu", "point", "wheel", "drag")
    super().step(line)
  def until(self, holds, seconds, why):
    stood, since = "", 0
    def looks():
      nonlocal stood, since
      if got := holds(): return got
      if not self.plain or not self.face or isinstance(self.face, play.Link): return
      if (now := re.sub(r"\W", "", self.face.text())) != stood: stood, since = now, time.monotonic()  # the light on the logo never rests
      elif now and time.monotonic() - since > 3 * self.pace: raise play.Red(f"{why() if callable(why) else why}\nIts words stood still. To wait longer give the step its seconds, as see/20")
    return super().until(looks, seconds, why)

def main(steps):
  kits = [one for one in steps[:1] if (pathlib.Path(one).expanduser() / "kit.toml").exists()]
  print(play.which_furb())
  world, bad, films, was = Looked(kits=kits), False, [], None
  try:
    for step in play.steps_of("\n".join(["look", *steps[len(kits):], "wait 0.3", "look"]))[1]:
      begun = time.monotonic()
      what, _, path = step.partition(" ")
      if films: films[0][0].looks()
      try:
        if what == "png": drawn(world.face).save(pathlib.Path(path).expanduser())
        elif what == "film":
          while films: judged(*films.pop())
          films.append((motion.Film(world.face), path))
        elif what == "diff": differs(world.face, was, path)
        elif step not in ("look", "past"): world.step(step)
      except (play.Red, OSError) as why: bad = f"RED at `{step}`: {why}"
      print(bad or f"-- {step}" + f", {1000 * (time.monotonic() - begun):.0f} ms" * (step not in ("look", "past")))
      if step == "past": print(world.given())
      if step == "look" or bad: print(shown(world))
      if world.face and what in ("look", "png", "diff") and hasattr(world.face, "screen"): was = motion.kept(world.face.screen)
      if bad: break
    for one in films: judged(*one)
    faults = world.home / "faults"
    if faults.exists() and faults.stat().st_size: print("-- the daemon says\n" + faults.read_text()[-3000:])
    print(*(f"-- {one}" for one in world.told[-5:]), *(f"-- the window ended with {code}: {one.wrote[-300:]!r}" for one in world.windows if (code := one.process.poll()) is not None), sep="\n")
  finally: world.end()
  return bool(bad)

if __name__ == "__main__":
  sys.stdout.reconfigure(line_buffering=True)  # what it saw stands there too when a limit ends it
  sys.exit(main(sys.argv[1:]))
