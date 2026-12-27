"""One real run of furb as docs/window.svg: records its window and draws each row for the time that it stood there, so the film is text and stays sharp.

LENDS=docs FURB_ACCOUNTS=<a furb.toml with an account and a model> uv run -q --no-project -p 3.14 --with pyte python -B docs/film.py FOLDER 120x32 'what a person says' [OUT.svg]
It asks a real model, so each film needs the yes of who pays. Its words leave no question open, else the model asks and the film never ends.
It plays on a copy of FOLDER behind the door of check/door.py, which lets it write into docs alone. FURB_PLAYED names another furb than that of the last build."""
import collections, functools, html, pathlib, shutil, sys, time
root = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "check"))
import play

WIDE, HIGH = 10, 22
SHAPES = {"▄": (0, .5, 1, .5), "▀": (0, 0, 1, .5), "▐": (.5, 0, .5, 1), "▕": (.8, 0, .2, 1), "█": (0, 0, 1, 1), "━": (0, .46, 1, .08), "─": (0, .47, 1, .05)}

def row(face, y):
  """The cells of a row as (column, letters, ink, paper, bold)."""
  cells = []
  for x in range(face.wide):
    cell = face.screen.buffer[y][x]
    ink, paper = (face.ink if cell.fg == "default" else cell.fg, face.paper if cell.bg == "default" else cell.bg)[::-1 if cell.reverse else 1]
    cells.append((x, cell.data, ink, paper, cell.bold))
  return cells

def joined(cells):
  """Cells of one look as runs. A sign beyond ASCII stands alone, since the font that lends it has its own width."""
  runs = []
  for x, text, *look in cells:
    if runs and runs[-1][2:] == look and ((text + runs[-1][1][-1]).isascii() or text[:1] in SHAPES and text[0] == runs[-1][1][-1]): runs[-1][1] += text
    else: runs.append([x, text, *look])
  return tuple(map(tuple, runs))

def record(folder, size, words, most=150):
  """Each second a few looks at the window, from before the words until the answer stands, as [(time, rows)]."""
  world = play.World("model")
  world.folder = pathlib.Path(shutil.copytree(folder, world.at / "u" / pathlib.Path(folder).resolve().name, symlinks=True))  # as ~/NAME, which the window shows
  face, looks = play.Window(world, size), []
  time.sleep(5)
  begun, typed, sent, done = time.monotonic(), 0, False, 0
  while (now := time.monotonic() - begun) < most:  # each look more often than this doubles the file
    looks.append((now, [row(face, y) for y in range(face.high)]))
    if typed < len(words):
      face.put(words[typed:typed + 12])
      typed += 12
    elif not sent:
      sent = done = now
      face.put("\r")
    elif face.text().split("\n")[-1].strip()[:4] != "Done": done = now
    elif now > done + 2: break
    time.sleep(0.2 if not sent else 0.6)
  else: sys.exit(f"no answer stood there after {most} s:\n{face.text()}")
  face.process.terminate()
  return looks, face

def still(cells): return "".join("⣿" if "⠀" <= one[1] <= "⣿" else one[1] for one in cells)

def film(looks, face, rest=6):
  """Each run of letters and each paper once, together with all that stands at the same times. Where nothing moves pictures, the last look stands. A shade that a light throws on a word for a moment is drawn as the nearest color that stays: each letter of it would cost as much as a row."""
  end, stands = looks[-1][0] + rest, collections.defaultdict(list)
  inks = collections.Counter()
  for _, rows in looks[::5]: inks.update({one[2]: len(one[1]) for cells in rows for one in cells if one[1].strip()})
  calm = [ink for ink, _ in inks.most_common(11)]
  near = functools.cache(lambda ink: min(calm, key=lambda one: sum((int(one[n:n + 2], 16) - int(ink[n:n + 2], 16)) ** 2 for n in (0, 2, 4))))
  looks = [(now, [joined((x, text, near(ink), *rest) for x, text, ink, *rest in cells) for cells in rows]) for now, rows in looks]
  for y in range(face.high):
    kept, since, went = looks[0][1][y], 0, []
    for now, rows in looks[1:]:
      if rows[y] == kept or still(rows[y]) == still(kept) and now - since < 0.9: continue
      went.append((since, now, kept))
      kept, since = rows[y], now
    for since, now, cells in [*went, (since, end, kept)]:
      papers = []
      for x, text, _, paper, _ in cells:
        if papers and papers[-1][2] == paper: papers[-1][1] += len(text)
        else: papers.append([x, len(text), paper])
      for one in [(0, y, *paper) for paper in papers if paper[2] != face.paper] + [(1, y, x, text, ink, bold) for x, text, ink, _, bold in cells if text.strip()]:
        if (times := stands[one]) and times[-1][1] == since: times[-1] = (times[-1][0], now)
        else: times.append((since, now))
  classes, groups = collections.defaultdict(lambda: f"c{len(classes)}"), collections.defaultdict(list)
  for (front, y, x, what, *look), times in stands.items():
    if not front: made = f'<path class="{classes[look[0], False]}" d="M{x * WIDE} {y * HIGH}h{what * WIDE}v{HIGH}H{x * WIDE}z"/>'
    elif what[0] in SHAPES:
      a, b, w, h = SHAPES[what[0]]
      w += len(what) - 1
      made = f'<path class="{classes[look[0], False]}" d="M{(x + a) * WIDE:g} {(y + b) * HIGH:g}h{w * WIDE:g}v{h * HIGH:g}H{(x + a) * WIDE:g}z"/>'
    else:
      short, at = what.strip(), x + len(what) - len(what.lstrip())
      wide = f' textLength="{len(short) * WIDE}"' if len(short) > 3 else ""
      made = f'<text x="{at * WIDE}" y="{y * HIGH + 16}" class="{classes[tuple(look)]}"{wide}>{html.escape(short, quote=False)}</text>'
    groups[front, tuple(times)].append(made)
  made = []
  for (_, times), parts in sorted(groups.items(), key=lambda one: one[0][0]):
    body = "".join(parts)
    if times != ((0, end),):
      last = times[-1][1] == end
      spans = [(a, b) for a, b in zip([0, *[b for _, b in times]], [a for a, _ in times]) if a < b] if last else times
      body = f'<g opacity="{int(last)}">{body}{"".join(f"""<set attributeName="opacity" to="{int(not last)}" begin="t.begin+{a:.1f}" dur="{b - a:.1f}"/>""" for a, b in spans)}</g>'
    made.append(body)
  style = "text{font:16.6px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}path{shape-rendering:crispEdges}" + "".join(f".{name}{{fill:#{ink}{';font-weight:700' if bold else ''}}}" for (ink, bold), name in classes.items())
  wide, high = face.wide * WIDE, face.high * HIGH
  return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 {wide + 24} {high + 24}"><style>{style}</style><rect x="-12" y="-12" width="{wide + 24}" height="{high + 24}" rx="10" fill="#{face.paper}"/><animate id="t" attributeName="x" from="-12" to="-12" begin="0;t.end" dur="{end:.1f}"/>' + "\n".join(made) + "</svg>\n"

if __name__ == "__main__":
  folder, size, words, *out = sys.argv[1:]
  looks, face = record(folder, size, words)
  path = pathlib.Path(out[0]) if out else root / "docs/window.svg"
  path.write_text(film(looks, face))
  print(f"{path}: {looks[-1][0]:.0f} s, {len(looks)} looks, {path.stat().st_size:,} bytes")
