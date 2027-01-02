"""charts: a chart, a table that sorts, and buttons, each as plain text in an answer, so it reads well where nothing draws it. What a person presses goes back as his words."""

me.parts = getattr(me, "parts", False)  # an app draws each part itself. furb 0.5.0 knows none
sorts = state("charts", by={}, at={})  # the column by which he sorted a table, and whether the largest stands first. And how far he moved a drawing
bodies = []  # what a press on the page speaks of, by its number
INKS = "call", "number", "keyword", "string"
NUMBER = re.compile(r"([-+−]?)[$€£]?\s?(\d[\d,_]*(?:\.\d+)?|\.\d+)(\s?(?:%|[A-Za-z/]{0,9}))")
UNIT = re.compile(r"\s?([kKMGT]?)(i?)(?:B|b|bit|bps|Hz|Wh?|g|m)?(?:/\w+)?")

def named(body):
  if body not in bodies: bodies.append(body)
  return bodies.index(body)
def asked(which): key_, n = which.split(" "); return bodies[int(key_)], int(n)
def times(unit):
  """What a unit makes of its number. $3B is a billion, and 512 B are bytes."""
  m = UNIT.fullmatch(unit)
  return 1e9 if unit == "B" else (1024 if m[2] else 1000) ** " kMGT".index(m[1].replace("K", "k") or " ") if m else 1
def number(said):
  """What a cell counts, such as `1,204`, `$3.20`, `41 %` or `12k`, or None."""
  m = NUMBER.fullmatch(re.sub("[*`]", "", said).strip())
  return m and float(re.sub("[,_]", "", m[2])) * times(m[3]) * (-1 if m[1] in ("-", "−") and m[1] else 1)
def cells(line):
  """The cells of a row between `|`, or else between tabs, commas or colons, or a word and the number behind it."""
  if "|" in line: return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
  for parts in "\t", r",\s+", r":\s+":
    if (made := re.split(parts, line.strip()))[1:]: return made
  made = line.strip().rsplit(None, 1)
  return made if made[1:] and number(made[1]) is not None else [line.strip()]
def size(said): return measured([[said]])
def room_of(wide): return min(wide or me.width, me.width - 2 * edge() - 6)

# A chart: bars for some rows, one for each number in them, and a curve for many.

@draws("fence chart")
def chart(below, body, wide=0):
  wide, lines = 38 if me.parts else room_of(wide), [line for line in body.split("\n") if line.strip(" |:-")]  # an app says no width: so many letters stand on a phone
  parted = [line for line in lines if "|" in line] or lines
  if not parted: return
  title, rows = lines[:lines.index(parted[0])], [*map(cells, parted)]  # above rows with a bar a line with none is the title, whatever it holds
  while rows and not rows[0][1:]: title.append(rows.pop(0)[0])
  counts = lambda row: any(number(c) is not None for c in row[1:])
  head = rows.pop(0) if rows[1:] and (not counts(rows[0]) or len(rows[0]) < len(rows[1])) else []
  rows = [r for r in rows if r[1:]]
  if not any(map(counts, rows)): return
  many_ = [r for r in rows if number(r[1]) is not None]
  return column(*[text((line.strip(), "bold")) for line in title], *([moved(many_, wide)] if len(many_) > 16 and all(len(r) == 2 for r in rows) else bars(head, rows, wide)))

def bars(head, rows, wide):
  several = any(r[2:] for r in rows)
  if several and head: yield text(*[piece for n, name in enumerate(head[1 - max(map(len, rows)):]) for piece in (icon("swatch", INKS[n % 4]), (name + "   ", "dim"))], role="code")
  every = [number(c) or 0 for r in rows for c in r[1:]]
  names, says, low = min(max(size(r[0]) for r in rows), wide // 3), max(size(c) for r in rows for c in r[1:]), min(0, *every)
  free, span_ = max(4, wide - names - says - 4), max(0, *every) - low or 1
  for r in rows:
    if several and r is not rows[0]: yield text("", role="code")
    name = short(r[0], names)
    for n, said in enumerate(r[1:]):
      worth = number(said) or 0  # a gap has no bar
      long, zero = abs(worth) / span_ * free, round(-low / span_ * free)
      long = max(1, round(long)) if long else 0
      yield row(text((name if not n else "", "dim"), w=names + 2), text(beam(long, INKS[n % 4], max(0, zero - long * (worth < 0))), f" {said}", cut=True, role="code", grow=True))

def moved(rows, wide):
  """One number in many rows, as they moved. Rows that share a column stand there by their middle, and it names each of them."""
  key_, most = named("\n".join("  ".join(r) for r in rows)), max(rows, key=lambda r: number(r[1]))[1]
  return curve([number(r[1]) for r in rows], wide, INKS[0], lambda a, b: f"point {key_} {a} {b}", most, (rows[0][0], rows[-1][0]))

def points(which): key_, a, b = map(int, which.split()); return "   ".join(bodies[key_].split("\n")[a:b])
@press("point", tip=points)
def _(which): notice(points(which), "", 6)  # a finger rests on nothing, so it presses

# A drawing of boxes and arrows keeps its lines, since each of them holds only beside the others. A press moves it by what is in sight.

DRAWN = re.compile(r"[\u2500-\u257f]|[-=][-=][+>|]|[+<|][-=][-=]")
@functools.lru_cache(200)
def part_of(body, at, free): return column(*[text(line[at:at + free], cut=True, role="code") for line in body.split("\n")])
@draws("fence ", "fence text", "fence txt", "fence ascii")
def drawing(below, body, wide=0):
  free = room_of(wide) - 4
  over_ = DRAWN.search(body) and max(map(size, body.split("\n"))) - free
  if not over_ or over_ < 0: return below()
  at = min(sorts.at.get(body, 0), over_)
  says, to = ([icon("next"), f"{over_ - at} more column{'s' * (over_ - at > 1)}"], min(over_, at + free)) if at < over_ else ([icon("back"), "back to its start"], 0)
  return aired(column(part_of(body, at, free), "", text(*[[p, "dim"] if isinstance(p, str) else p for p in says], cut=True, on=f"shifts {named(body)} {to}")), "quiet", edge="none", pad=2)
@press("shifts", tip="click to move the drawing")
def _(which): body, at = asked(which); sorts.at = {**dict([*sorts.at.items()][-30:]), body: at}

# A table: a press on its head sorts it, and in the fence `table` a press on a row answers with it.

@functools.lru_cache(200)
def read_in(body):
  """The rows of a table, its head first, and the side at which each column stands: numbers at the right."""
  rows = [cells(line) for line in body.split("\n") if line.strip()]
  ends = next(([("middle" if c[0] == ":" else "right") if c[-1:] == ":" else "" for c in r] for r in rows[1:2] if all(re.fullmatch(":?-+:?", c) for c in r)), [])
  rows = [r for r in rows if not all(re.fullmatch(":?-*:?", c) for c in r)]
  most = max(map(len, rows), default=0)
  rows = [r + [""] * (most - len(r)) for r in rows]
  return rows, ends if any(ends) else ["right" if rows[1:] and all(number(r[n]) is not None for r in rows[1:]) else "" for n in range(most)]
def counts(rows, n): return all(number(r[n]) is not None for r in rows if r[n].strip(" –—-"))
def sorted_by(rows, n, down):
  """The rows by one column: as numbers when all are, else as words, and an empty cell last."""
  full = [r for r in rows if r[n].strip(" –—-")]
  return sorted(full, key=(lambda r: number(r[n])) if counts(rows, n) else lambda r: r[n].lower(), reverse=down) + [r for r in rows if r not in full]
def words_of(r, rows):
  """The words by which a row comes back: its first cell when no other row has it, else all of them."""
  bare = [re.sub(r"[`*]+", "", c) for c in r]
  return bare[0] if bare[0] and sum(one_[0] == r[0] for one_ in rows) == 1 else ", ".join(filter(None, bare))

@draws("fence rows")
def rows_(below, body, wide=0, picks=False):
  (head, *rows), ends = read_in(body)[0] or [[]], read_in(body)[1]
  if not rows: return below()
  key_, by = named(body), sorts.by.get(body)
  names = [[*inline(c), *([icon(" falls" if by[1] else " rises")] if by and by[0] == n else [])] for n, c in enumerate(head)]
  if rows[1:]: names = [[[*p[:2], f"chartsorts {key_} {n}"] for p in cell] for n, cell in enumerate(names)]
  those = sorted_by(rows, *by) if by else rows
  made = table([names, *[[inline(c) for c in r] for r in those]], ends)
  if not picks: return made
  took, (first, rule, *others) = taken(body, [words_of(r, rows) for r in rows]), made[2]
  return column(box(first, edge="none", pad=1), *[box(node, edge="none", pad=1, fill="mark" if words_of(r, rows) == took else "quiet", on=f"chartgives {key_} {rows.index(r)}") for r, node in zip(those, [x for x in others if x is not rule])])
draws("fence table")(lambda below, body, wide=0: rows_(below, body, wide, True))
@press("chartsorts", tip="click to sort by this column")
def _(which):
  """First the largest number or the first word, then the other way round, then as the agent wrote it."""
  body, at = asked(which)
  was, first = sorts.by.get(body), counts(read_in(body)[0][1:], at)
  new = [at, first] if not was or was[0] != at else [at, not first] if was[1] == first else None
  sorts.by = {**dict([*sorts.by.items()][-30:]), body: new}

# Buttons, and what he took.

def options(body):
  """Each button as its name and the words that the agent gets, and of a table each row."""
  if "\n" in body and "|" in body and re.search(r"(?m)^[\s|:-]*--[\s|:-]*$", body): return [("", words_of(r, read_in(body)[0][1:])) for r in read_in(body)[0][1:]]
  those = [re.sub(r"^\s*(?:[-*+]|\d+[.)])\s+", "", line).strip().partition("|") for line in body.split("\n") if line.strip()]
  return [(name.strip(), said.strip() or name.strip()) for name, _, said in those]
def taken(body, those):
  """What a person answered of these since the message that holds them, in whichever window. So nothing has to keep it."""
  talks = [s for s in view.talk.log if isinstance(s, Said) and s.sort == "talk"]
  at = max((s.row for s in talks if s.who[:1] != "@" and body.strip() in s.text), default=None)
  if at is None: return None
  return next((said for said in [*(s.text for s in talks if s.row > at and s.who[:1] == "@"), *(s.line.get("text") for s in sent.values())] if said in those), None)

@draws("fence buttons")
def buttons(below, body, wide=0):
  key_, those, wide_, lines, used = named(body), options(body), room_of(wide), [[]], 0
  took = taken(body, [said for _, said in those])
  if me.parts: return column(*[box(text(*[icon("done", "bold"), " "] * (said == took), (name, "dim" if took and said != took else "bold")), fill="quiet", on="" if took else f"chartgives {key_} {n}") for n, (name, said) in enumerate(those)])
  for n, (name, said) in enumerate(those):
    mine, name = said == took, short(name, wide_ - 6)
    long = size(name) + 4 + 2 * mine
    if used and used + long > wide_: lines += [[""], []]; used = 0
    lines[-1] += [text("  ", *[icon("done", "bold")] * mine, (f"{name}  ", "bold" if mine or not took else "dim"), w=long, fill="mark" if mine or not took else "", on="" if took else f"chartgives {key_} {n}"), text("", w=2)]
    used += long + 2
  return column(*[row(*one_, text("", grow=True)) for one_ in lines])
@press("chartgives", tip="click to answer so")
def _(which): body, n = asked(which); send("say", text=options(body)[n][1])
