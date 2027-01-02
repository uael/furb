"""The logo of each project and of each service as two images of one row, for the sign before its name: one for dark paper and one for light. It only reads. It runs on the python3 of the machine, 3.9 on macOS."""
import base64, concurrent.futures, hashlib, itertools, os, pathlib, re, shutil, struct, subprocess, tempfile, zlib

FOLDERS = ".furb", ".", "assets", "docs", "public"  # looked at in any case, and behind them what git holds deeper
NAMES = "logo", "icon", "appicon", "ic_launcher-playstore", "apple-touch-icon", "apple-icon", "logomark", "mark", "favicon"
KINDS = ".png", ".svg", ".ico", ".jpg", ".jpeg", ".webp", ".icns"
OTHERS = re.compile(r"(^|/)(\.(?!github/)|tests?/|fixtures?/|vendor/|third[-_]party/|node_modules/|examples?/|skills/|plugins/)", re.I)  # what stands there is the logo of something else
GROUND = re.compile(r"(?:^|[-_.])(?:on[-_])?(dark|light)(?:[-_]?(?:mode|theme))?(?=$|[-_.])")  # the paper for which a file is, by its name: mark-dark.svg, logo_light.png, logo.dark.svg
PAPERS = "dark", "light"
INKS = {"dark": (232, 230, 227), "light": (31, 29, 27)}  # what is read on each paper, as inks() of the window has it
LARGE = 8 << 20
MARKS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "marks")  # lobehub/lobe-icons, MIT (c) 2023 LobeHub
SAME = {"codex": "openai", "chatgpt": "openai", "togetherai": "together"}

def ranked(path):
  """How likely a file is the logo by its name, the lowest first: which name it has, which kind, and for which paper it is. None for any other."""
  stem, kind = os.path.splitext(os.path.basename(path).lower())
  paper = GROUND.search(stem)
  stem = re.sub(r"-\d+x\d+$", "", GROUND.sub("", stem, count=1).strip("-_.")).replace("app-icon", "appicon").replace("logo-mark", "logomark")
  return (NAMES.index(stem), KINDS.index(kind), paper[1] if paper else "") if stem in NAMES and kind in KINDS else None

def found(folder):
  """The files that can be its logo, the likeliest first. `.furb/logo.png` is one that somebody put there for this."""
  if "/" not in folder: folder = os.path.join(MARKS, SAME.get(folder, folder))  # a service, such as claude: the kit brings its mark
  for where in FOLDERS:
    try: here = [one.path for one in os.scandir(os.path.join(folder, where)) if ranked(one.name) is not None and one.is_file() and 0 < one.stat().st_size < LARGE]
    except OSError: continue
    yield from sorted(here, key=ranked)
  try: names = subprocess.run(["git", "ls-files", "-z"], cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=5).stdout.decode(errors="replace").split("\0")
  except (OSError, subprocess.SubprocessError): return
  deep = [name for name in names if ranked(name) is not None and 1 < name.count("/") < 6 and not OTHERS.search(name)]
  yield from (os.path.join(folder, name) for name in sorted(deep, key=lambda name: (name.count("/"), ranked(name)[0], os.path.dirname(name), ranked(name), name)))

def chunk(kind, data): return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
def png(rows, wide): return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", wide, len(rows), 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(row) for row in rows), 9)) + chunk(b"IEND", b"")

def pixels(data):
  """The rows of a PNG, four bytes a pixel, or None for a kind that is not read here."""
  if data[:8] != b"\x89PNG\r\n\x1a\n": return None
  wide, high, depth, kind, _, _, woven = struct.unpack(">IIBBBBB", data[16:29])
  if depth != 8 or woven or kind not in (0, 2, 3, 4, 6) or wide * high > 1 << 18: return None
  at, parts, colors, clear = 8, [], b"", b""
  while at < len(data):
    long, name = struct.unpack(">I4s", data[at:at + 8]); body = data[at + 8:at + 8 + long]; at += long + 12
    if name == b"IDAT": parts.append(body)
    elif name == b"PLTE": colors = body
    elif name == b"tRNS": clear = body
  each, raw, before, rows = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[kind], zlib.decompress(b"".join(parts)), None, []
  before = bytearray(wide * each)
  for y in range(high):
    how, row = raw[y * (wide * each + 1)], bytearray(raw[y * (wide * each + 1) + 1:(y + 1) * (wide * each + 1)])
    for x in range(len(row)) if how else ():
      a, b, c = row[x - each] if x >= each else 0, before[x], before[x - each] if x >= each else 0
      p = a + b - c
      row[x] = row[x] + (a if how == 1 else b if how == 2 else (a + b) // 2 if how == 3 else a if abs(p - a) <= abs(p - b) and abs(p - a) <= abs(p - c) else b if abs(p - b) <= abs(p - c) else c) & 255
    before = row
    if kind == 6: rows.append(row); continue
    made = bytearray()
    for x in range(0, len(row), each):
      one = row[x]
      made += row[x:x + 3] + b"\xff" if kind == 2 else colors[3 * one:3 * one + 3] + (clear[one:one + 1] or b"\xff") if kind == 3 else bytes((one, one, one, row[x + 1] if kind == 4 else 255))
    rows.append(made)
  return rows

def small(rows, part):
  """At most so many pixels on each side: each is the mean of those in its place."""
  high, wide = len(rows), len(rows[0]) // 4
  share = min(1, part / max(high, wide))
  if share == 1: return rows
  made = []
  for y in range(max(1, round(high * share))):
    own = rows[int(y / share):max(int(y / share) + 1, min(high, int((y + 1) / share)))]
    line = bytearray()
    for x in range(max(1, round(wide * share))):
      those = [row[at:at + 4] for row in own for at in range(4 * int(x / share), 4 * max(int(x / share) + 1, min(wide, int((x + 1) / share))), 4)]
      seen = sum(one[3] for one in those)
      line += bytes([*(sum(one[n] * one[3] for one in those) // max(seen, 1) for n in range(3)), seen // max(len(those), 1)])
    made.append(line)
  return made

def lighter(path, side):
  """The file as a PNG of so many pixels, by what the machine has for that, or as it stands."""
  with tempfile.TemporaryDirectory() as folder:
    to = os.path.join(folder, "logo.png")
    tools = {"sips": ["-s", "format", "png", "-Z", str(side), path, "--out", to], "rsvg-convert": ["-a", "-w", str(side), "-h", str(side), "-o", to, path], "magick": ["-background", "none", path + "[0]", "-resize", f"{side}x{side}", "PNG32:" + to], "convert": ["-background", "none", path + "[0]", "-resize", f"{side}x{side}", "PNG32:" + to]}
    for name, words in tools.items():
      if not shutil.which(name) or name == "rsvg-convert" and not path.lower().endswith(".svg"): continue
      try: subprocess.run([name, *words], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
      except (OSError, subprocess.SubprocessError): continue
      if os.path.exists(to): return pathlib.Path(to).read_bytes()
  return pathlib.Path(path).read_bytes()

def drawn(path, part):
  """The rows of a file at that size, or None for one that is not read here or is far from square, which would be a line."""
  try: rows = pixels(lighter(path, 4 * part))
  except (OSError, ValueError, IndexError, struct.error, zlib.error): return None
  return small(rows, part) if rows and 0.6 < len(rows) / (len(rows[0]) / 4) < 1.7 and any(any(row[3::4]) for row in rows) else None

def inked(rows): return [(row[x:x + 3], row[x + 3]) for row in rows for x in range(0, len(row), 4) if row[x + 3]]
def bright(color): return sum(share * (c / 255) ** 2.2 for share, c in zip((0.2126, 0.7152, 0.0722), color))
def clear(rows, paper):
  """Whether a logo is seen on a paper: it has a ground of its own, or at most a quarter of its ink is as dark or as light as that paper."""
  those = inked(rows)
  much = sum(a for _, a in those)
  return much >= 230 * len(rows) * len(rows[0]) / 4 or 4 * sum(a for color, a in those if (bright(color) < 0.08 if paper == "dark" else bright(color) > 0.62)) <= much

def turned(rows, paper):
  """One that is not seen on a paper, made for it: a logo of one ink takes the ink of that paper, and one of several colors a ground of that ink."""
  those, ink = inked(rows), bytes(INKS[paper])
  much = sum(a for _, a in those)
  mean = [sum(color[n] * a for color, a in those) / much for n in range(3)]
  if 33 * sum(a for color, a in those if max(abs(c - m) for c, m in zip(color, mean)) > 48) <= much: return [bytearray(b"".join(ink + row[x + 3:x + 4] for x in range(0, len(row), 4))) for row in rows]
  return [bytearray(b"".join(bytes([*((c * row[x + 3] + i * (255 - row[x + 3])) // 255 for c, i in zip(row[x:x + 3], ink)), 255]) for x in range(0, len(row), 4))) for row in rows]

def laid(rows, part, wide, tall):
  """The logo at the left of a clear image, in the middle of its height. What is left at its right parts it from the name."""
  high, own = len(rows), len(rows[0]) // 4
  above, left, blank = (tall - high) // 2, (part - own) // 2, bytearray(4 * wide)
  return [blank] * above + [bytearray(4 * left) + row + bytearray(4 * (wide - own - left)) for row in rows] + [blank] * (tall - high - above)

def logo(folder, cell):
  """For dark and for light paper [a name of six digits, the PNG in base64], or None. An image has just the pixels of its two cells, since a terminal that makes one smaller blurs it.
  Files that differ only by dark, light or their kind are one logo: each paper takes the one named for it, unless only another one is seen there."""
  wide, tall = 2 * cell[0], cell[1]
  part = max(8, min(64, round(min(wide, tall) / 10) * 8))  # some 8 of 10, and a multiple of 8, since a logo drawn on 16 squares is sharp so
  for _, files in itertools.islice(itertools.groupby(found(folder), key=lambda path: (os.path.dirname(path), ranked(path)[0])), 6):
    those, made = {}, []
    for path in itertools.islice(files, 6):
      if (own := ranked(path)[2]) not in those and (rows := drawn(path, part)): those[own] = rows
    if not those: continue
    for paper, other in zip(PAPERS, PAPERS[::-1]):
      fit = [those[own] for own in (paper, "", other) if own in those]
      data = png(laid(next((rows for rows in fit if clear(rows, paper)), None) or turned(fit[0], paper), part, wide, tall), wide)
      made.append([hashlib.sha256(data).hexdigest()[:6], base64.b64encode(data).decode()])
    return made

def logos(folders, cell):
  with concurrent.futures.ThreadPoolExecutor(8) as many: return {folder: one for folder, one in zip(folders, many.map(lambda folder: logo(folder, cell), folders)) if one}
