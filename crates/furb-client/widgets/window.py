"""The page is made from facts: what the daemon says of each session, and what he folded or typed."""
import ast, base64, bisect, collections, difflib, functools, inspect, itertools, json, math, posixpath, re, sys, time, traceback, types, unicodedata

me = types.SimpleNamespace(filed=None, was=0.0, next=0.0, heard=0.0, who="", at="", far=False, may="command", people=[], stopped=None, broken={}, home="", furb_home="", root="", folder="", offset=0, id="", opens="", begins=None, width=80, wide=80, height=24, room=18, sided=0, now=0.0, due=None, linked=False, why="", since=0.0, began=0.0,
  near=0.0, touched=0.0, spent=0, pace=0.0, tight=0, drawn=0.0, quick=0.0, saved=0.0, told=0.0, focused=True, paper="#16161c", ground="", cell=None, parts=False, releases=False, count=0, late=None, seq=0, frame=None, did=0.0, dirty=False, acting=False, turned=3, rests="", rows=[0], skip=0, falls=False, hits=0, laid={},
  theme=None, status=None, back="", asked="", barred="", accounts=[], settings=[], machines=[], wrong=[], faults=[], unkept="", had={}, kits={}, notes={}, newer="", tries="", own="", marks=False, held=0.0, waits=None, off={}, left=(), bare=0.0, drawing="", gap="", moved=0, grew=0, slowed=0, slow=0.0, urgent=None)
out, made, doors, notices, basename = [], [], {}, [], posixpath.basename
own_kits, all_kits = {}, {}  # the window.py of each kit beside this window, and each kit by its name and the session that made it
loading, files = "furb", {"furb", "window.py"}  # whose code is read now, and the names of the code that a fault can name

def keeping(most):
  """As functools.lru_cache, with a bound on the letters: what is made of a text takes some hundred times its room."""
  def wraps(f):
    had, size = {}, 0
    @functools.wraps(f)
    def kept_of(said, *x, **o):
      nonlocal size
      key_ = (said, *x, *o.items())
      if key_ in had: had[key_] = got = had.pop(key_); return got
      had[key_] = got = f(said, *x, **o); size += len(said)
      while size > most and len(had) > 1: size -= len(next(iter(had))[0]); del had[next(iter(had))]
      return got
    kept_of.had = had
    return kept_of
  return wraps

# What a widget is made of. Rust lays it out, and it alone knows how wide a text is.

@functools.lru_cache(9)
def at_home(home): return re.compile(rf"(?<![\w./~-]){re.escape(home)}(?=$|[/\s'\"`:;,)\]}}>|…!?*]|\.(?!\w))")
def homed(said):
  """A text with ~ for the home of the session's machine. A list [text, style] is drawn as written, as code is."""
  return at_home(me.home).sub("~", said) if me.home and me.home in said else said
TEMPS = re.compile(r"(?<![\w.~}/-])(?:(?:/private)?(?:/tmp/|/var/folders/\w+/[\w+]+/T/)(?:tmp[\w.]+/)?|[~\w./-]*/sessions/\w+/tmp/(?:[\w.-]+/)?)(?=\w)")
def rooted(): return posixpath.normpath(str(knows("folder") or me.folder))
def stands_off():
  """Where the agent stands while that is not the folder of its session, else nothing."""
  at = whole_path(str(knows("lies") or knows("cwd") or ""), rooted())
  return at if at != rooted() else ""
def whole_path(path, *at):
  """A path of an agent, as the machine takes it: he and his kits name four places by a word, also for the folder in which he stands."""
  places = {"~": me.home, "$FURB_HOME": me.furb_home, "$FURB_ROOT": me.root, "$TMPDIR": f"{me.furb_home}/sessions/{view.id}/tmp"}
  return posixpath.normpath(posixpath.join(*[places.get(first, first) + slash + rest_ for first, slash, rest_ in (one.partition("/") for one in (*at, path))]))
def opened(what):
  """What a press opens: an address as it is, and a file by its whole path without its line."""
  if re.match(r"(?!file:)[a-z][\w+.-]+:(?!\d)", what): return what
  path = re.sub(r"(:\d+)+(-\d+)?$|#L\d+.*$", "", what.removeprefix("file://"))
  return whole_path(path, stands_off() or rooted())
def inside(path):
  return homed(str(path)).removeprefix(homed(rooted()).rstrip("/") + "/").removeprefix("./")
def file_of(b):
  """The whole path of what a call read or changed: an agent in a folder below gives one file several names."""
  path, at = b.what, (b.words[2:3] if b.kind == "write" else b.words[1:2]) or [""]
  if "://" in path: return path
  return whole_path(path, rooted(), str(at[0] or "")) + "/" * (path[-1:] == "/")
def untemp(said): return TEMPS.sub("", said) if "/tmp/" in said or "/T/" in said else said  # a file is named by what it is
def pieces(x):
  """A text, a (text, style), or with on, which takes a press, or a list of them, as pieces of one paragraph."""
  if x is None: return []
  if isinstance(x, str): return [[homed(x), ""]]
  if isinstance(x, tuple): return [[homed(x[0]), *x[1:]]]
  made = []
  for y in x:
    if type(y) is list and len(y) in (2, 3) and all(isinstance(z, str) for z in y): made.append(y)
    else: made += pieces(y)
  return made
SPIN = "⣇⡏⠟⠻⢹⣸⣴⣦"
def spin():
  """The sign in place of the number of a line that runs. The window turns it where its look says `turns`, with no page."""
  return SPIN[0]
def mix(one, two, share):
  """A color between two others, so each shade follows the paper of the terminal."""
  a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (one, two))
  return "#" + "".join(f"{round(x + (y - x) * share):02x}" for x, y in zip(a, b))
def shine(word, look_="ember"):
  """A word that says what goes on, under the light of the page."""
  return [(word, look_ + " glow" * setting("motion", True))]
def looking(word):
  """What a view says before its first answer: that it looks, or why none can come."""
  if off := unreached(in_view()): return [(f"{off}. This fills once it is back", "warn")]
  return [("Nothing comes while this session can't go on", "warn")] if halts() else shine(word)
def spaced(*x): return [("  ", ""), *x] if any(y and y[0] for y in x) else []
def waits_for(name): me.late = [me.now, (name, "")]
def looks_for(said_):
  """That furb looks for something, and which of his keys wait for it."""
  keys_ = [said or f" {keyed(name)} " for name, said in me.late[1:]] if me.late and me.now - me.late[0] > 0.3 else []
  return looking("") if halts() else [*shine("looking for", "dim"), (f" {said_}", ""), (f", then{''.join(keys_)}" * bool(keys_), "dim")]
def text(*x, lead=None, right=None, rest=None, **o):
  """A paragraph. lead stands before its first row and indents the others, right at the end of the first,
  rest=("─", style) fills what is free there, cut=True keeps one row, on="name" takes a click."""
  if lead: o["lead"] = pieces(lead)
  if right: o["right"] = pieces(right)
  if rest: o["rest"] = pieces(rest)
  return ["t", o, pieces(list(x))]
def nodes(xs): return [text(x) if isinstance(x, (str, tuple)) else x for x in xs if x is not None and x is not False]
def column(*x, **o): return ["c", o, nodes(x)]
def row(*x, **o):
  """Widgets side by side: w=20 is that wide, grow=True takes the rest, as also in a column."""
  return ["r", o, nodes(x)]
INSET = {"left": 2, "inset": 2}
BARE = {**INSET, "edge": "none"}
def box(x, title=None, edge="round", style="", pad=0, **o):
  """A frame: edge is round, bar, level or none, and pad the air inside. Rows of level with pad=1 reach both edges."""
  framed = lambda **more: ["b", {**o, **more}, *nodes([x])]
  if me.parts: return framed(edge=edge, ink=style, title=pieces(title))
  side = lambda sign, on="": [[sign, style + on + " aside"]]  # ▕ touches the plate, where ┃ lets the page show between
  air = side(" " * pad)
  none_, in_ = [" ", "on:none aside"], side(" " * (pad - 1))
  ends = [*in_, none_] if pad > 1 else in_  # where the bar of the feed stands
  if edge == "bar": return framed(before=side("▕", " on:none" * ("fill" in o)) + side(" "), after=ends)
  if edge == "level": return framed(before=[none_, *in_], after=[*in_, none_])
  if edge == "none": return framed(before=air, after=air)
  rule = lambda start, said, end: text(*pieces(said), lead=(start, style), right=(end, style), rest=("─", style), cut=True)
  return column(rule("╭─", title, "╮"), ["b", {"before": side("│ "), "after": side(" │")}, *nodes([x])], rule("╰─", None, "╯"), **o)
def aired(x, fill, under=True, **o):
  """A box on its own paper, with an empty row of it above and below, so that each gap on the page is one row."""
  if not me.parts: x = column("", loose(x, **{k: o.pop(k) for k in ("most", "named", "from") if k in o}), *[""] * under)
  return box(x, fill=fill, **o)
def edge(): return 0 if me.parts else 2  # where words with no plate begin
def within(): return me.width
def loose(x, **o): return x and box(x, edge="none", **o)
def paged(x): return loose(x, inset=edge())
def parted(**o): return text(rest=("─", "line"), **o)
def rim(top, wide, ground, **o):
  """The half row above or below a card."""
  return text((("▄" if top else "▀") * wide, me.theme[ground][3:]), cut=True, **o)
def behind(x): return [x[0], {**x[1], "fill": f"{x[1].get('fill', '')} dimmed".strip(), "bar": []}, *x[2:]] if x else x
def plate(x, fill="quiet", soft=True, **o):
  """A widget on a paper of its own, as a message or a program stands on one."""
  return (aired if soft else box)(x, **{"edge": "none" if fill == "float" else "level", "pad": 2, "fill": fill, **o})  # level: as by a bar
def edged(ink): return {"style": ink, "edge": "bar" if ink not in ("you", "line") or setting("edge", True) else "level"}  # his by a setting
def signs_of(ranges, takes): return "".join(one for ends in ranges for one in map(chr, range(*ends)) if takes(one))
WIDE = re.compile("(?=[\u1100-\U0003fffd])[" + signs_of(((0x2300, 0x2c00), (0x3000, 0x3300), (0x1f000, 0x1fb00)), lambda one: unicodedata.east_asian_width(one) in "WF") + "\u1100-\u115f\u2e80-\u2fff\u3300-\ua4cf\ua960-\ua97c\uac00-\ud7a3\uf900-\ufaff\ufe10-\ufe19\ufe30-\ufe6f\uff00-\uff60\uffe0-\uffe6\U00016fe0-\U0001b2fb\U0001d300-\U0001d376\U00020000-\U0003fffd](?<!\1.)(?!\ufe0e)")  # \ufe0e makes a sign narrow, and behind \1 stands one of no width. The first range alone turns most signs away, a hundred times as fast
JOINED = re.compile("\u200d.\ufe0f?|[" + signs_of(((0x300, 0x1e00), (0x2000, 0x2100), (0x2de0, 0x3100), (0xa600, 0xac00)), lambda one: unicodedata.category(one) in ("Mn", "Me", "Cf")) + f"\u1160-\u11ff\u3164\ud7b0-\ud7ff\ufeff\U0001f3fb-\U0001f3ff\U000e0000-\U000e0fff]|\ufe0f(?<={WIDE.pattern}\ufe0f)")  # these stand in the cells of the sign before them, where a narrow one gets its second by \ufe0f
def measured(cell):
  """How wide a text or these pieces stand in one row."""
  those = [said if said.isascii() else JOINED.sub("", said) for said in ([cell] if isinstance(cell, str) else [p[0] for p in cell])]
  return sum(len(said) - said.count("\ufe0e") + len(WIDE.findall(said)) for said in those)
def wraps(said, wide):
  """As the painter, where a wide sign takes two cells and what joins it none."""
  if not said.isascii(): said = WIDE.sub("\\g<0>\0", JOINED.sub(lambda m: "".join("\1" + sign for sign in m[0]), said))
  one = "(?:[^\1\n](?:\1.)*)" if "\1" in said else "."
  return [re.sub("[\0\1]", "", row) for row in re.findall(rf"(?=\S){one}{{1,{max(1, wide)}}}(?!\S)|(?:(?=\S){one}){{{max(1, wide)}}}", said)]
def laid_rows(cell, wide, first=0):
  """These pieces in rows of that width, or of another for the first, each with its ink."""
  said, inks, at, rows = letters(cell), [p[1:] for p in cell for _ in p[0]], 0, []
  top = wraps(said, first)[:1] if first else []
  for row in top + wraps(said[said.find(top[0]) + len(top[0]):] if top else said, wide):
    at = said.index(row, at); some = zip(row, inks[at:]); at += len(row)
    rows.append([("".join(sign for sign, _ in each), *ink) for ink, each in itertools.groupby(some, key=lambda one: one[1])])
  return rows
def fitted(said, high):
  """As much of it as so many rows below a list hold."""
  rows = wraps(short(said, 999), me.width - 8)
  return short(said, measured("".join(rows[:high])) if rows[high:] else 999)
def tall(x, wide):
  """About how many rows a widget takes at that width."""
  wide -= measured([*x[1].get("before", ()), *x[1].get("after", ())]) + x[1].get("left", 0) + x[1].get("inset", 0); rows = 1
  match x:
    case ["t", o, cell]: rows = 1 if o.get("cut") else max(1, len(wraps("".join(p[0] for p in cell), wide - measured(o.get("lead") or []))))
    case ["c", _, those]: rows = sum(tall(y, wide) for y in those)
    case ["r", _, those]: rows = max((tall(y, wide) for y in those), default=0)
    case ["b", _, y]: rows = tall(y, wide)
    case ["e", o, said, *_]: rows = sum(max(1, len(wraps(line, wide - measured(o.get("lead") or [])))) for line in said.split("\n"))
  return min(rows, x[1].get("most") or rows)
def read_on(name, at, by=0):
  """From which row a named part shows once he read so many further. One row of what he saw stays."""
  tall_, high = (me.laid.get(name + x, 0) for x in ("", " high")); step, last = max(1, high - 2), tall_ - high + 1 if tall_ > high else 0
  return max(0, min(max(0, min(at, last)) + max(-step, min(by, step)), last))
def table(rows, ends=(), room=0):
  """Rows of cells, each a list of pieces, the first as the head. ends: "right" or "middle". With a room, a column of sentences that would get fewer than 24 cells of it stands below each row."""
  if me.parts: return ["table", {"ends": [*ends]}, rows]
  wide = [max(1, *map(measured, cells)) + 2 for cells in zip(*rows)]; stay = [*range(len(wide))]; long = sum(wide) > 66
  says = [n for n, cells in enumerate(zip(*rows)) if n and sum((w > 24) * 3 - (w > 0) for w in map(measured, cells[1:])) > 0]  # a number with one long cell is no sentence
  over = lambda: room and sum(wide[n] for n in stay) - 2 - room
  while over() > 0 and says and wide[widest := max(says, key=wide.__getitem__)] - over() < 26: stay.remove(widest); says.remove(widest)
  least = [max(0, *map(measured, " ".join(map(letters, cells)).split(" "))) + 2 for cells in zip(*rows)]
  while over() > 0 and (those := [n for n in stay if wide[n] > least[n]]): wide[max(those, key=wide.__getitem__)] -= 1  # no word breaks while another column can wrap
  below = [n for n in range(len(wide)) if n not in stay]; rule = parted() if below else row(parted(w=sum(wide) - 2))
  head, *rest = [row(*[text(*([p[0], p[1] + " bold" * (n == 0), *p[2:]] for p in cells[at]), w=wide[at], inset=2, end=[*ends, *[""] * len(wide)][at]) for at in stay]) for n, cells in enumerate(rows)]
  if below: rest = [column(x, *[text((letters(rows[0][at]) + "  ", "dim"), *cells[at], lead="  ") for at in below if letters(cells[at]).strip()]) for x, cells in zip(rest, rows[1:])]
  return column(head, *([y for x in rest for y in (rule, x)] if long else [rule, *rest]))  # long cells wrap
def beam(long, look="", inset=0):
  """A bar so many cells long, as a piece of a text with role="code"."""
  return [" " * inset + "▆" * long, look]
def curve(those, wide, look="", on=lambda a, b: "", most="", ends=("", "")):
  """A number as it moved, in six rows of steps, with `most`, its largest one in words, before them and its first and last name below. Numbers that share a column stand there by their middle, and on(a, b) names a click on those[a:b]."""
  low = min(0, *those); least = f"{low:g}"; left = max(measured(most), measured(least)) + 2
  free, span_ = max(1, wide - left), max(0, *those) - low or 1; n_ = min(len(those), free)
  parts = [(n * len(those) // n_, (n + 1) * len(those) // n_, (n + 1) * free // n_ - n * free // n_) for n in range(n_)]  # some have a cell more, so it ends at the edge
  high = [(sum(those[a:b]) / (b - a) - low) / span_ * 48 for a, b, _ in parts]
  rows = [text(*[(" ▁▂▃▄▅▆▇█"[max(0, min(8, round(h - 8 * y)))] * w, look, on(a, b)) for h, (a, b, w) in zip(high, parts)], lead=({5: most, 0: least}.get(y, "").rjust(left - 2) + "  ", "dim aside"), cut=True, role="code") for y in range(5, -1, -1)]
  first, last = ends; room = wide - measured(first) - measured(last)
  return column(*rows, text((first + " " * max(2, room - left) + last, "dim"), lead=" " * max(0, min(left, room - 2)), cut=True, role="code"))
def numbered(n, on_): return (f"{'›' if on_ else ' '} {n + 1}  ", "bold warn" if on_ else "dim")
def writes_now(): return bool(state("draft").text or show("speaks"))  # a kit that hears him says so
def hasty(q):
  """Whether a press or a key of now was meant for what stood there before this question came."""
  said = writes_now()
  had = came.setdefault(q.key, [me.now * (not me.parts or me.now > me.began + 5), said])  # an app had nothing before its first page
  if had[1] and not said: had[:] = [me.now, False]  # it opens only now
  return me.now - had[0] < 0.7
def held(q):
  """Whether he wrote or spoke as it came, and has since: it waits in one row until he is through or turns to it. What his own press brought never does."""
  return q.key != choice.up and bool(not q.takes or q.form.get("stops")) and came.get(q.key, [0, True])[1] and writes_now()
def has_keys(q): return (q.talk.id == view.id or q.key == choice.up) and not held(q)
def takes_keys(key_):
  """A question of another session is answered here until esc puts it back. What he had begun to write stays a message."""
  if key_ != choice.up and not key_.startswith(f"{view.id} "): choice.up, came.setdefault(key_, [0, 0])[1] = key_, writes_now()
def an_order(said): return re.match(r"/([\w:-]+)(\s|$)", said)  # and no path, which can be an answer
def his_own(q): return choice.of == q.key and choice.at == -2  # he turned to his own words, until he lights an answer
def he_lit(q):
  """Whether he lit an answer, so his words go with it. Where nobody can undo it they are the answer."""
  return choice.of == q.key and choice.by is not None and not q.form.get("final") and not came.get(q.key, [0, False])[1] and bool(choice.marks if is_many(q) else choice.at >= 0)
def goes_along(q): return state("draft").text if he_lit(q) and not ways_named(q, state("draft").text) else ""
def gives(q):
  """What enter does now: "answer" gives the lit one, "words" what he wrote, else the question stays open."""
  return show("aims", q)[0]
def takes_words(q):
  """Whether what he writes answers it with no press for that. Under a card of another session his words are for the one in view."""
  return not picks(q) or q.talk.id == view.id and not q.form.get("stops")
def is_many(q): return q.form.get("kind") == "many"
def labelled(o): return str(o.get("label") or told(o["value"]))
picks = lambda q: [dict(value=w == "yes", label=w) for w in ("yes", "no")] if q.form.get("kind") == "yes" else q.form.get("options") or []
def ways_named(q, said):
  """The answers that some words name, each by number or words, with commas between. When one names none, no one is."""
  of = lambda each: next((n for n, o in enumerate(picks(q)) if each.strip().lower() in (str(n + 1), str(o["value"]).lower(), str(o.get("label", "")).lower(), *[f"{the}{nth}{one}" for nth in "first second third fourth fifth sixth".split()[n:n + 1] for the in ("", "the ") for one in ("", " one")])), -1)
  got = [*map(of, said.split(","))] if is_many(q) else [of(said) if of(said) >= 0 else of({"y": "yes", "n": "no", "ok": "yes"}.get(said.strip().lower(), said))]
  return [] if -1 in got else got
def named_by(q):
  """Those that his draft names, but not once he lit one himself after its last letter."""
  said = state("draft").text
  return ways_named(q, said) if said.strip() and not his_own(q) and (choice.of, choice.by) != (q.key, said) else []
def stands_at(q):
  """The answer that enter gives, or -1 where he has to choose it himself."""
  if choice.of != q.key: choice.of, choice.at, choice.marks, choice.by = q.key, -1 if q.form.get("final") else 0, [], None
  return (named_by(q) or [choice.at])[0]
def those_marked(q): return named_by(q) or (choice.marks if choice.of == q.key else [])
def could_answer(q):
  draft = state("draft")
  return bool(draft.text.strip() and draft.text[0] != "/" and not draft.python and not has_keys(q) and not held(q) and (q.form.get("free") or not picks(q)))
def writes_own(q):
  """Whether the input itself is the row for his own answer, below those of the card."""
  return bool(q.form.get("free") and picks(q)) and has_keys(q) and (takes_words(q) or his_own(q)) and gives(q) in ("answer", "words")
def own_words(q, n):
  said = ("Answer with your draft", "accent") if could_answer(q) else ("Type your own answer", "faint")
  return text(said, lead=numbered(n, False), fill="fill", on=f"ownwords {q.key}") if q.form.get("free") and not writes_own(q) else None
def no_way_back(q): return text((q.form["final"], "warn"), lead=icon("notice", "warn")) if q.form.get("final") else None  # why for good
CONTROL = r"(?:if '' in held: )?(stop|pause|resume|tell)\(.*\)(?:\nstop\(\))?"
FAR = r"if \".+\" (?:not )?in (?:asks|held):\n[\s\S]*?\b(stop|pause|resume)\([\s\S]*"
def control_of(a):
  """What a program does that is one act on the work, also as furb writes it for an agent that waits elsewhere."""
  return m[1] if a.kind == "run" and (m := re.fullmatch(CONTROL, a.code.strip()) or not is_name(a.who) and re.fullmatch(FAR, a.code.strip())) else ""
def is_control(a): return for_itself(a) or bool(control_of(a)) and not a.fault
def for_itself(a): return a.kind == "run" and a.who == a.talk.name  # a command of the agent or a kit did: its output says what came of it
def middle(x="", **o): return column(middle(), row(middle(), x, middle()), middle(), grow=True, **o) if x else column(grow=True)
def feed(items, skip=0, **o):
  """Named widgets, one under the other, of which the end is seen. skip says how many rows of the end are hidden."""
  return ["f", {**o, "skip": skip}, items]
ICONS = {n: (glyph, ink) for n, glyph, ink in (one.replace("_", " ").split(":") for one in """failed:✗:bad stopped:■:dim stuck:■:bad
  warns:!:bold_warn stop:■:faint asks:?:warn paused:‖:dim done:✓:dim todo:□: waits:·:dim unread:◆:accent pinned:▴:faint new:●: notice:●: ticked:[✓]:accent unticked:[_]:dim picked:◉:accent
  unpicked:○:dim folded:▸:faint open:▾:faint rises:▴:accent falls:▾:accent back:←:dim next:→:dim more:↓:faint less:↑:faint came:└:faint gave:→:faint
  swaps:↔:faint drop:✕:faint close:×:dim branch:⎇:dim swatch:■: file:≡:faint folder:/:faint agent:◇:faint person:◉:faint star:✶:faint""".split())}
def places_of(so, name):
  """Where his letters stand in a name that they found: side by side, else each, as far back as can be."""
  so, name = so.lower(), name.lower()
  base = so.rfind("/") + 1
  if not name.startswith(so[:base]): base = 0  # a folder that he wrote whole needs no mark
  so = so[base:]
  if (at := base if name.startswith(so, base) else name.rfind(so, base)) >= 0: return range(at, at + len(so))
  at, places = len(name), []
  for sign in reversed(so):
    if (at := name.rfind(sign, base, at)) < 0: return []
    places.append(at)
  return places
def lettered(name, so, look, folder="dim"):
  """The pieces of a name with his letters lit, or with those at these places. folder is the look before its last part."""
  end, lit = name[:-1].rfind("/") + 1, so if isinstance(so, set) else {*places_of(so, name)} if so else ()
  inks = ["bold accent" if n in lit else folder if n < end else look for n in range(len(name))]
  return [("".join(name[n] for n, _ in some), ink) for ink, some in itertools.groupby(enumerate(inks), key=lambda one: one[1])]
def named(name, sort="file", low="", lit=False, sign=True):
  """What has a name: the sign and the ink of its sort, the folders before it dim, and the letters that he seeks lit."""
  return [icon(sort)] * sign + lettered(name, low, "bold" * lit)
def icon(name, ink=None):
  """A sign by what it says, as icon("failed"). Its name in the style lets each client draw its own."""
  glyph, of = ICONS[name.strip()]
  return f" {glyph}" if name[0] == " " else f"{glyph} ", f"{of if ink is None else ink} aside icon-{name.strip()}"
sure = types.SimpleNamespace(of="")
def is_sure(of):
  """Whether this press on what nobody can take back is the second one. The first one asks, until he does something else."""
  sure.of = of * (not (second := sure.of == of))
  return second
def stopping(on, what, word="stop"):
  """The press that stops something. After the first one it asks in its place, and names what would end."""
  if sure.of != on: return [("  ", "", on), (*icon("stop"), on), (word, "faint", on)]
  return [("  ", "", on), (*icon("stop", "bad"), on), (f"stop {what}?", "bad", on)]
def keyed(name):
  if " " in name: return " ".join(map(keyed, name.split()))
  if "+" not in name: return dict(pageup="pgup", pagedown="pgdn", up="↑", down="↓", left="←", right="→").get(name, name)
  if name == "shift+enter": return name  # few fonts draw the signs of these two well
  *held, last = name.split("+")
  return "".join(dict(ctrl="⌃", shift="⇧", alt="⌥").get(k, k + "+") for k in held) + (last.upper() if len(last) == 1 else keyed(last))
def above(x, y, node, w=40):
  """A widget that stands over the others, at a column and a row."""
  return ["o", {"x": x, "y": y, "w": w}, node]
def edit(value, caret, **o): return ["e", o, value, caret]
def seconds(s):
  s = max(0, s)
  if s < 0.95: return f"{s:.1f}s"
  s = round(s)  # before it is parted, or a minute ends with 60 seconds
  if s < 60: return f"{s:.0f}s"
  return f"{s // 60:.0f}m {s % 60:02.0f}s" if s < 3600 else f"{s // 3600:.0f}h {s % 3600 // 60:02.0f}m"
def size(n): return f"{n:,.0f}" if n < 1000 else (f"{n / 1000:.1f}" if n < 9950 else f"{n / 1000:.0f}").removesuffix(".0") + "k" if n < 999_500 else f"{n / 1e6:.1f}".removesuffix(".0") + "M"
def nth(those, one, none=0): return those.index(one) if one in those else none
def many(n, one): return f"{n:,} {one}" + "s" * (n != 1)
def tailed(path, most):
  """A path in so many columns, cut at its front between two folders, so the name of the file stays."""
  if "://" in path: return cut_off(path, most)
  if measured(path) < most + 1: return path
  kept = path[1 - max(most, 2):]
  while measured(kept) >= max(most, 2): kept = kept[1:]
  return "…" + kept[max(0, kept.find("/", 0, -1)):]
URL = r"https?://(?:[^\s<>()\[\]|`\"…]|\([^\s<>()|`\"…]*\)|\[[^\s<>\[\]|`\"…]*\])+"  # with each bracket that it opens
def short(value, most=200):
  whole = str(value)
  return cut_off(" ".join(whole[:most * 20].split()) + "…" * (len(whole) > most * 20), most)  # cut first, since each frame asks
def cut_off(line, most):
  """A line in so many cells. For an address with no room stands its site, since a part of one opens another page."""
  while len(line) > most and (m := next((m for m in re.finditer(URL, line) if m.end() >= most), 0)): line = line[:m.start()] + re.split("[/?#]", m[0])[2] + line[m.end():]
  if line.isascii(): return line if len(line) <= most else line[:most - 1] + "…"
  return line if measured(line) <= most else line[:bisect.bisect(range(len(line)), most - 1, key=lambda n: measured(line[:n])) - 1] + "…"
def phrase(about):
  """What a command or a skill is for, in its first few words: of a skill without those with which each begins."""
  if m := re.match(r"Use (?:when|before)(?: you)? (.)(.*)", about.replace("**", ""), re.S): return m[1].upper() + m[2]
  return re.split(r"[,:.;] ", about)[0]
@functools.lru_cache(200)
def unmarked(said):
  """A part of a text for one row, with no signs of its Markdown."""
  marks_ = r"(?m)^\s*(?:#{1,6}\s+|>\s?)+|!\[([^\]\n]*)\]\([^)\n]*\)|\[([^\]\n]+)\]\([^)\n]*\)"  # between two fences stands code
  return "".join(part if n % 2 else letters(inline(re.sub(marks_, lambda m: m[1] or m[2] or "", part))) for n, part in enumerate(re.split(r"(?m)^(?:[ \t>]|[-*] |\d+[.)] )*(?:```|~~~).*$", said)))
def plain(value):  # nothing that steers a terminal stays, and of a line written over, as a progress bar, its last state
  if "\x1b" in value: value = re.sub(r"\x1b(\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(\x07|\x1b\\)|.)", "", value)
  return re.sub(r"(?m)^[^\n]*\r(?=[^\r\n])|\r+$", "", value.replace("\r\n", "\n")) if "\r" in value else value


INLINE = re.compile(r"\\(?P<sign>[!-/:-@\[-`{-~])|(?P<ticks>`+)(?!`)(?P<code>[^\n]+?)(?<!`)(?P=ticks)(?!`)"
  r"|(?P<two>\*\*|(?P<low>(?<![\w/.])__(?!\w+__)))(?=\*?[^\s*])(?P<bold>(?:`[^`\n]+`|(?(low)(?!__))[^`\n])+?)(?<=\S)(?P=two)(?!\*)(?:(?<=\*)|(?!\w|\.\w|\())"
  r"|(?P<one>(?<![\w*])\*|(?<![\w/.])_)(?=[^\s*_])(?P<italic>(?:`[^`\n]+`|(?!(?P=one))[^`\n])+)(?<=\S)(?P=one)(?!\w)"
  r"|~~(?=\S)(?P<strike>.+?)~~|\[\^(?P<note>\w+)\]|!?\[(?P<label>(?:`[^`\n]+`|\\.|\[[^\[\]\n]*\]|[^\[\]\\`\n])+)\]"
  r"\(<?(?P<link>(?:[^\s()<>]|\([^\s()]*\))+)>?(?:\s+[\"'][^\n)]*)?\)|<?(?P<bare>" + URL + r"?|(?<![\w/.~$:-])(?<!@\")(?:~?/[\w./-]*\w\.(?=\d*[a-z])\w{1,6}|~/[\w./-]*[\w/])(?::\d+(?:-\d+)?)?)(?:>|(?=[.,;:!?*_'\")]*(?:[\s<>\]|`]|$)))")
RAISED = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
def inline(line, base="", on=None):  # words in bold, leaning, struck and in the name of a link are read the same way
  made, at = [], 0
  for m in INLINE.finditer(line):
    how, said = m.lastgroup, m[m.lastgroup]
    ink = base if how == "sign" else f"{base} { {'note': 'faint', 'bare': 'link'}.get(how, how)}".strip()
    made.append([homed(line[at:m.start()]), base, on]); at = m.end()
    if how in ("bold", "italic", "strike"): made += inline(said, ink, on)
    elif how == "link": made += inline(m["label"], ink, f"link {said}")
    else:
      said = said.translate(RAISED) if how == "note" else re.sub(r"^ (.*\S.*) $", r"\1", said)
      file = how == "code" and re.fullmatch(r"(?:(?!\d)[\w./-]*\w\.(\w{1,6})|(?:~|\$[A-Z_]+)/[\w./-]+)(:\d+(-\d+)?)?", said)
      file = file and ("/" in said or file[1] in FILES)  # `me.cwd` is code
      name = how == "code" and re.fullmatch(r"(?=\d*[a-f])(?=[a-f]*\d)[0-9a-f]{7,40}|(?:bash|read|write|files|ask|reply)\d+", said)
      made += [homed(said), ink, on or (f"file {said}" if file or how == "bare" and said[0] in "~/" else f"link {said}" if how == "bare" else f"clip {said}" if name else None)],
  return [p if p[-1] else p[:2] for p in [*made, [homed(line[at:]), base, on]] if p[0]]
TRIPLED = r"\"\"\"[\s\S]*?(?:\"\"\"|\Z)|\'\'\'[\s\S]*?(?:\'\'\'|\Z)|"
SLASHED, QUOTED, DIGITS = r"//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)", (DOUBLED := r'"(?:\\.|[^"\\\n])*"?') + r"|'(?:\\.|[^'\\\n])*'?", r"\b\d[\w.]*"
GRAMMARS = {
  "python": (r"#[^\n]*", r"[rbf]{0,2}(?:" + TRIPLED + QUOTED + ")", "", "and as assert async await break case class continue def del elif else except finally for from if import in is lambda match not or pass raise return try while with yield None True False"),
  "rust": (r"//[^\n]*|/\*", r"\b(?:b|c)?r(?P<hashes>#*)\"[\s\S]*?(?:\"(?P=hashes)|\Z)|(?:\b[bc])?\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)|(?:\bb)?'(?:\\(?:u\{\w+\}|x\w\w|.)|[^\\'\n])'", r"'\w+|r#\w+", "as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while", DIGITS, r"\w+(?=\(|![(\[{ ])!?"),
  "javascript": (SLASHED, QUOTED + r"|`(?:\\[\s\S]|[^`\\])*(?:`|\Z)|(?<=[=(,:\[!&|?{};])[ \t]*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*", "", "abstract as async await break case catch class const continue debugger declare default delete do else enum export extends false finally for from function get if implements import in infer instanceof interface is keyof let namespace new null of private protected public readonly return satisfies set static super switch this throw true try type typeof undefined var void while with yield"),
  "zig": (r"//[^\n]*", r"\\\\[^\n]*|" + QUOTED, "", "align and anyerror anyframe anytype asm async await break callconv catch comptime const continue defer else enum errdefer error export extern false fn for if inline noalias null opaque or orelse packed pub resume return struct suspend switch test threadlocal true try undefined union unreachable usingnamespace var volatile while"),
  "toml": (r"#[^\n]*", TRIPLED + DOUBLED + r"|'[^'\n]*'?", "", r"^[ \t]*\[[^\n\]]*\]+(?=[ \t]*(?:#|$))"),
  "shell": (r"(?<![^\s;|&()])#[^\n]*", r"<<-?[ \t]*(?P<mark>['\"]?)(?P<end>\w+)(?P=mark)[\s\S]*?(?:\n[ \t]*(?P=end)\b|\Z)|\$?'[^']*(?:'|\Z)|\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)", r"\\.|\$\{?[\w#@*?!-]+", "case do done elif else esac exec exit export fi for function if in local readonly return select set shift then trap unset until while"),
  "json": (SLASHED, DOUBLED, "", "true false null"),
  "yaml": (r"(?<!\S)#[^\n]*", r"(?<=[\s\[{,(])(?:\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)|'[^']*(?:'|\Z))", "", "true false null yes no on off", DIGITS, r"[\w.-]+(?=:(?:\s|$))"),
  "markdown": (r"<!--[\s\S]*?(?:-->|\Z)", r"^[ \t]*(?P<fence>```+|~~~+)[\s\S]*?(?:^[ \t]*(?P=fence)[ \t]*$|\Z)|`[^`\n]+`", "", r"^#{1,6}[ \t][^\n]*", "(?!)", "(?!)"),
  "go": (SLASHED, QUOTED + r"|`[^`]*(?:`|\Z)", "", "break case chan const continue default defer else fallthrough false for func go goto if import interface iota map nil package range return select struct switch true type var"),
  "c": (SLASHED, QUOTED, "", "auto bool break case catch char class const constexpr continue default delete do double else enum explicit extern false final float for friend if inline int long namespace new noexcept nullptr operator override private protected public register return short signed sizeof static struct super switch template this throw true try typedef typename union unsigned using var virtual void volatile while package import extends implements interface abstract boolean byte null instanceof throws synchronized"),
  "swift": (r"//[^\n]*|/\*", TRIPLED + DOUBLED, "", "as async await break case catch class continue default defer deinit do else enum extension false fileprivate final for func guard if import in init inout internal is let mutating nil open override private protocol public repeat return self Self static struct subscript super switch throw throws true try var weak where while fun object when val"),
  "ruby": (r"#[^\n]*", QUOTED, r":\w+", "alias and begin break case class def do else elsif end ensure false for if in module next nil not or redo rescue retry return self super then true undef unless until when while yield"),
  "lua": (r"--\[(?P<long>=*)\[[\s\S]*?(?:\](?P=long)\]|\Z)|--[^\n]*", r"\[(?P<deep>=*)\[[\s\S]*?(?:\](?P=deep)\]|\Z)|" + QUOTED, "", "and break do else elseif end false for function goto if in local nil not or repeat return then true until while"),
  "css": (r"/\*[\s\S]*?(?:\*/|\Z)", QUOTED, r"#\w+", "(?!)"),
  "html": (r"<!--[\s\S]*?(?:-->|\Z)", rf"(?<==)(?:{QUOTED})", r"(?<=>)[^<]+", r"(?<=<)/?[\w:.-]+", DIGITS, r"[\w:@.-]+(?==)"),
}
LANGUAGES = {one: lang for lang, those in {"python": "py pyi python3", "diff": "patch", "rust": "rs", "javascript": "js jsx mjs cjs ts tsx mts cts typescript", "zig": "zon", "toml": "", "shell": "sh bash zsh console", "json": "jsonc json5", "yaml": "yml", "markdown": "md mdx",
  "go": "golang", "c": "h cc cpp cxx hh hpp java cs", "swift": "kt kts kotlin", "ruby": "rb", "lua": "", "css": "scss less", "html": "htm xml svg vue svelte astro"}.items() for one in (lang, *those.split())}
FILES = {*LANGUAGES, *"txt jsonl sql log lock conf cfg ini plist csv pdf env png jpg jpeg gif webp".split()}  # endings by which a bare name is a file
@functools.lru_cache(20)
def grammar(lang):
  comment, string, other, words_, *own = GRAMMARS[lang]
  heads = words_ if words_[0] in "^(" else rf"\b(?:{'|'.join(words_.split())})\b"
  number, call = own or (DIGITS, r"\w+(?=\()")
  return re.compile(rf"(?P<dim>{comment})|(?P<string>{string})|(?P<plain>{other or '(?!)'})|(?P<keyword>{heads})|(?P<number>{number})|(?P<call>{call})", re.M)
@keeping(200_000)
def code(said, lang=""):
  """A whole text as pieces in the colors of its language, by the ending of a file or the word of a fence."""
  lang = LANGUAGES.get(lang.lower())
  if lang == "diff": return changed(said)
  if not lang: return [[said, ""]]
  made, at, seek, find = [], 0, 0, grammar(lang)
  while m := find.search(said, seek):
    end = m.end()
    if m[0] == "/*":  # in these languages one comment can hold another
      deep = 1
      for one in re.compile(r"/\*|\*/").finditer(said, end):
        deep += 1 if one[0] == "/*" else -1
        if not deep: end = one.end(); break
      else: end = len(said)
    if m.lastgroup != "plain": made += [[said[at:m.start()], ""], [said[m.start():end], m.lastgroup]]; at = end
    seek = end
  return [p for p in [*made, [said[at:], ""]] if p[0]]
def python(said): return code(said, "py")
def changed(code):
  return [[l, {"+": "good", "-": "bad", "@": "faint"}.get(l[:1], "")] for l in code.splitlines(True)]
FUSED = {chr(int(whole.split()[1], 16)) for n in range(0x2000) if (whole := unicodedata.decomposition(chr(n)))[:1] not in ("", "<") and " " in whole}  # the marks that stand within a letter
MARKS = [one for one in map(chr, range(0x305, 0x744)) if unicodedata.combining(one) == 230 and not unicodedata.decomposition(one) and one not in FUSED]  # the numbers of the rows and columns of an image to a terminal: marks over a letter that never join it
shots, painted = {}, {}  # what came of each path, and when each image that the terminal holds was drawn last
alike = types.SimpleNamespace(high=0)  # the most rows of an image while several are compared
def picture(path, name="", wide=0, deep=0):
  """A PNG of the machine of the session, over its name, which opens it and stands alone until it came."""
  if made := show("picture", path, name, wide): return made  # what a kit draws there, such as a film
  shot = shots.setdefault(path, types.SimpleNamespace(asked=0, sha="", bytes="", size=None, why=""))
  sees_ = me.linked and me.cell
  if sees_ and me.now - shot.asked > 10:
    if shot.asked and not (shot.size or shot.why): shot.why = "hasn't arrived yet"
    shot.asked = me.now; send("bytes", then=lambda got, why: arrives(shot, (got or {}).get("data") or "", (got or {}).get("sha", ""), why), path=path, known=shot.sha)
  if sees_ and not shot.size: again(10.1 - me.now + shot.asked)  # nothing else may draw until then, and a later one takes its place
  said = text((name or untemp(path), "link" * (name != " "), f"file {path}"), (f"  {shot.why or 'loading the image' * bool(sees_ and not shot.size)}", "faint"))
  if me.parts and shot.size: return ["i", {"on": f"file {path}", "size": shot.size}, name or untemp(path), shot.sha]
  if not me.cell or not shot.size: return said
  (across, down), (x, y) = shot.size, me.cell
  wide, high = min(wide or within(), within() - 6, len(MARKS)), min(alike.high or max(4, me.height // 3 - 2), len(MARKS))
  part = min(1, wide * x / across, high * y / down)
  wide, high = max(1, min(wide, round(across * part / x))), max(1, min(high, round(down * part / y)))
  number = int(shot.sha[:6], 16) ^ (wide << 7 | high) or 1  # one that has another size there is another image to the terminal
  if number not in painted: do("act", {"image": [number, wide, high, shot.bytes, "".join(MARKS[:max(wide, high)])]})
  painted[number] = 0; asked_.append({"got": None, "image": number})
  return column(*[text((row, f"#{number:06x} aside", f"file {path}"), cut=True) for row in seats(wide, high)], said)
@functools.lru_cache(50)
def seats(wide, high): return ["".join("\U0010eeee" + MARKS[y] + MARKS[x] for x in range(wide)) for y in range(high)]
def arrives(shot, data="", sha="", why=""):
  """What the session gave of an image. What stands on the screen stays, also when its file is gone."""
  if why or not data: shot.why = "" if shot.size else why or "is empty"
  else:
    head = base64.b64decode(data[:32])
    size = [int.from_bytes(head[n:n + 4], "big") for n in (16, 20)]  # one that was cut before its size has none
    shot.sha, shot.bytes, shot.size, shot.why = (sha, data, size, "") if head[:4] == b"\x89PNG" and all(size) else (sha, "", None, "isn't a PNG, so it opens outside this window")
def forgets(after=60):
  """Let go of what no page showed for a minute, in the terminal and here."""
  for n, at in [*painted.items()]:
    if not at: painted[n] = me.now
    elif me.now - at > after: del painted[n]; me.seq += 1; do("act", {"image": [n, 0, 0, "", ""]})
  if not painted and not me.parts: shots.clear()
def by_line(said):  # of a text colored as one, since a line within a long string says nothing of that
  made = [[]]
  for part_, *look_ in said:
    first, *rest = part_.split("\n")
    made[-1].append([first, *look_]); made += [[[one, *look_]] for one in rest]
  return [[p for p in line if p[0]] for line in made]
@keeping(200_000)
def fenced(said, name, first=1, wide=0):  # a long line goes on below its own indent, and the name stands where the first line leaves room
  made, rows = [], by_line(code(said, name)); high = len(rows) > 1 and (first > 1 or not me.parts) and name.lower() in LANGUAGES and len(str(first + len(rows) - 1))
  for n, line in enumerate(rows, first):
    if pad := re.match(" {0,24}", line[0][0] if line else "")[0]: line[0][0] = line[0][0][len(pad):]
    lead = [(f"{n:>{high or 1}}  ", "faint aside")] * bool(high) + [(pad, "")]
    label = n == first and name and (not wide or measured([*lead, *line]) + 2 + len(name) <= wide)
    made.append(text(*line, lead=lead, mono=True, right=(f"  {name}", "faint aside") if label else None))
  return column(*made)
def markdown(said, wide=0, base="", deep=0):
  """Markdown. A row ![name](shot.png) shows that image, and a press opens what stands in <details>."""
  if deep > 8: return text(("nested too deep to show", "faint"))
  made, late = marked(said, base), {"picture": picture, "part": part, "quote": quoted, "drawn": by_kit}
  return [*made[:2], [late[x[0]](*x[1:], wide, deep + 1) if x[0] in late else x for x in beside_(made[2], wide or within() - 6)]]
def by_kit(name, said, below, above, more, wide, deep):  # a kit draws a fence of its name, and "rows" is each table. All words are given
  wide = wide or within() - 6
  if made := show(f"fence {name}", said, wide): return column(*[""] * above, made, *[""] * more)
  return table(*below, wide) if name == "rows" else aired(fenced(said, name, below, wide - 4), "quiet", edge="none", pad=2)
def beside_(those, wide):
  """Pictures with nothing but empty rows between them stand side by side, while each of them has 24 columns."""
  made, held = [], []
  for x in [*those, None]:
    if x and (x[0] == "picture" or held and x[0] == "t" and not x[2]): held.append(x); continue
    shots_ = [one for one in held if one[0] == "picture"]
    share = wide // max(1, len(shots_)) - 2
    if len(shots_) > 1 and me.cell and share >= 24: held = [row(*[column(picture(*s[1:], share), w=share + 2) for s in shots_]), text("")]
    made += [*held, x] if x else held
    held = []
  return made
def part(at, shown, head, body, wide=0, deep=0):
  key = f"part {me.drawing} {at} {head}"
  open_ = shown != state("folds").get(key, False)
  row_ = text(*inline(head), lead=icon("open" if open_ else "folded"), cut=True, on=key)
  return column(row_, box(markdown(body, (wide or within() - 6) - 4, "", deep), **BARE)) if open_ else row_
def quoted(head, hue, body, wide=0, deep=0):  # each level has a bar of its own
  inside = column(*[text((head, f"bold {hue}".strip()))] * bool(head), markdown(body, (wide or within() - 6) - 2, "" if head or me.parts else "dim", deep))
  if me.parts: return box(inside, edge="quote", style=hue)
  return ["b", {"before": [["▎ ", (hue or ("dim" if head else "faint")) + " aside"]]}, inside]
REFERS = re.compile(r"^ {0,3}\[([^\]^\n]+)\]:[ \t]+<?(\S+?)>?(?:[ \t]+[\"'(].*)?(?:\n|\Z)", re.M)
LINKS = re.compile(r"(^[ >]*(```+|~~~+)[\s\S]*?(?:^[ >]*\2|\Z)|`[^`\n]+`)|(?:^ {0,3}\[[^\]^\n]+\]:[ \t]+\S+(?:[ \t]+[\"'(].*)?(?:\n|\Z))+\n*|\[([^\[\]\n]+)\](?:\[([^\[\]\n]*)\])?(?![\[(:])", re.M)  # code stays as it is
@keeping(200_000)  # each frame shows each text again, and nearly all stand as they stood
def marked(said, base=""):
  if refs := dict(REFERS.findall(said)):  # a link whose address stands in its own line
    said = LINKS.sub(lambda m: m[0] if m[1] else "\n" * (m.string[max(m.start() - 2, 0):m.start()] not in ("", "\n\n")) if not m[3] else f"[{m[3]}]({refs[m[4] or m[3]]})" if (m[4] or m[3]) in refs else m[0], said)
  made, lines = [], said.rstrip().expandtabs(4).split("\n")
  sign = {"+": ("+ ", "good"), "-": ("- ", "bad")} if "\n+ " in "\n" + LINKS.sub("", said) else dict.fromkeys("-*+", ("• ", "dim"))  # pros
  def those_like(form):
    got = []
    while lines and re.match(form, lines[0]): got.append(lines.pop(0))
    return got
  while lines:
    line = lines.pop(0)
    if m := re.match(r"(\s*)(```+|~~~+)\s*(\w*)(?: (\d+)$)?", line):
      inner = [re.sub(rf"^ {{0,{len(m[1])}}}", "", one) for one in those_like(rf"(?!\s*{m[2]})")]
      if lines: lines.pop(0)
      while made and made[-1][0] == "t" and not made[-1][2]: made.pop()  # the plate brings its own air
      those_like(r"\s*$")
      made.append(["drawn", m[3], "\n".join(inner), int(m[4] or 1), bool(made and (made[-1][0] != "drawn" or made[-1][1] == "rows")), bool(lines)])
    elif m := re.match(r"\s*<details( open)?[^>]*>", line):
      body, level = [line[m.end():]], line.count("<details") - line.count("</details>")
      while lines and level > 0: body.append(lines.pop(0)); level += body[-1].count("<details") - body[-1].count("</details>")
      whole = "\n".join(body)
      body, _, after = whole.rpartition("</details>") if "</details>" in whole else (whole, "", "")
      if after.strip(): lines.insert(0, after)
      head = re.match(r"\s*<summary[^>]*>([\s\S]*?)(</summary>|$)", body)
      made.append(["part", len(made), bool(m[1]), short(re.sub(r"</?\w[^>]*>", "", head[1]) if head else "Details"), body[head.end() if head else 0:].strip("\n")])
    elif m := re.fullmatch(r"\s*!\[([^\]]*)\]\(([^)]+)\)\s*", line): made.append(["picture", m[2], m[1]])
    elif m := re.match(r"(#{1,6})\s+(.*)", line): made.append(text(*inline(m[2], f"{base} bold{' large' if len(m[1]) < 3 else ' large less' if me.parts else ' italic'}".strip()), *[" "] * (len(m[1]) < 2), rest=("─", "line aside") if len(m[1]) < 2 else None))
    elif m := re.match(r"\s*\[\^(\w+)\]:\s+(.*)", line): made.append(text(*inline(m[2], "dim"), lead=(m[1].translate(RAISED) + " ", "faint")))
    elif re.match(r"\s*>", line):
      head, *rest = body = [re.sub(r"^\s*> ?", "", one) for one in [line, *those_like(r"\s*>")]]
      kind = "".join(re.findall(r"^\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$", head))
      made.append(["quote", kind.capitalize(), {"WARNING": "warn", "CAUTION": "bad"}.get(kind, ""), "\n".join(rest if kind else body)])
    elif m := re.match(r"(\s*)([-*+]|\d+[.)])\s+(?:\[([ xX])\]\s+)?(.*)", line): made.append(text(*inline(m[4], base), lead=[(m[1], ""), icon("todo" if m[3] == " " else "done") if m[3] else sign.get(m[2], (m[2] + " ", "dim"))]))
    elif re.match(r"\s*\|.*\|\s*$", line):
      rows = [line, *those_like(r"\s*\|.*\|\s*$")]
      raw = "\n".join(rows)
      rows = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
      ends = [("middle" if c[0] == ":" else "right") if c[-1:] == ":" else "" for c in rows[1]] if rows[1:] and all(re.fullmatch(":?-+:?", c) for c in rows[1]) else []
      rows = [r for r in rows if not all(re.fullmatch(":?-*:?", c) for c in r)]
      wide = max(map(len, rows)) if rows else 0
      if rows: made.append(["drawn", "rows", raw, [[[inline(c, base) for c in r + [""] * (wide - len(r))] for r in rows], ends], 0, 0])
    elif re.match(r"\s*([-*_])(\s*\1){2,}\s*$", line): made.append(parted())
    else: made.append(text(*inline(line.lstrip(), base), lead=re.match(" *", line)[0]))
  return column(*made)


def bring(sort, *names, **more):
  """What each door does: it keeps a function by its sort and name while the kit stands."""
  def put(f):
    made.extend((loading, sort, name, f, more) for name in names)
    return f
  return put
draws, key, menu, wheel, on, completes = (functools.partial(bring, sort) for sort in ("draws", "key", "menu", "wheel", "on", "completes"))  # wheel: f(rows) turns what bears this name under the pointer, whole in me.over. False lets the talk have it
def press(*names, tip="", acts=False): return bring("press", *names, tip=tip, acts=acts)
def command(f): return bring("command", f.__name__.strip("_"))(f)

def load(name, code, **given):
  """Take a kit in place of its version before. With no code it goes, and one that raises gives nothing."""
  global loading
  if name == "furb" and made: raise SyntaxError(f"window.py brings {made[0][1:3]} itself, which this load drops: put it into another file")
  was = [m for m in made if m[0] != name]
  loading, made[:] = name, was
  space = {**{k: v for k, v in globals().items() if k[0] != "_"}, "__name__": name, **given}
  try:
    for file, said in (code if isinstance(code, dict) else {f"{name}/window.py": code}).items():
      files.add(file)
      exec(compile(said, file, "exec"), space)
    me.broken.pop(name, None)
    is_past(f"window.py of {name}")
  except Exception: made[:] = was; raise
  finally:
    loading = "furb"
    doors.clear()
    for each in sorted(made, key=lambda m: m[0] != "furb"): doors.setdefault(each[1:3], []).append((each[0], *each[3:]))

FAILED = []  # as nothing, and no other value is this one
loaded = {}  # what each kit was loaded from
def takes_kit(name, code, settings):
  """Load a kit when its code or its settings changed. The programs that it ran beside the window end then."""
  if loaded.get(name) == [code, settings]: return
  loaded[name] = [code, settings]
  for each in [p for p in beside_it.values() if p.kit == name]: each.end(); del beside_it[each.name]
  load(name, code, settings=settings)
def takes_kits():
  """Bring each kit that is on, that of an agent in its session alone. One whose code cut a step waits for other code or for off and on."""
  was, off, me.kits = me.kits, {**me.off}, {name: each for (name, of), each in all_kits.items() if of in ("", view.id)}
  for name, each in {**dict.fromkeys(was, {}), **me.kits}.items():
    code = (me.newer and loaded.get(name, [""])[0] or each.get("window", "")) if each.get("on") else ""  # a kit stays beside a newer furb
    if code and me.off.get(name, "") in (None, code): me.off[name], code = code, ""
    elif each: me.off.pop(name, None)
    guarded(name, "window.py", takes_kit, name, code if me.now >= me.bare else "", each.get("settings") or {})
  me.kits = {name: each for name, each in me.kits.items() if each["settings"] is not None}  # one whose folder is gone leaves the list
  if me.off != off: do("off", me.off)
def brings_back():
  """Each kit that took too long is on here again at once, so what he types behind /update finds it."""
  me.off, me.bare = {}, 0.0; do("off", {}); takes_kits()
runs = bytearray([1, 107, 105, 116, 2, *[0] * 59])  # whose code runs now. It keeps its place, where window.rs reads it once a step was cut
raised = set()  # what the faults of the home have, since a drawing raises at each frame
def as_kit(kit, f):
  def does(*x, **o):
    was, runs[5:] = runs[5:], kit.encode()[:58].ljust(59, b"\0")
    try: return f(*x, **o)
    finally: runs[5:] = was
  return does
def kit_now(): return runs[5:].decode().rstrip("\0") or "furb"  # whose code runs now
def ours(f): return f and as_kit(kit_now(), f)  # what furb calls later, for the kit whose code runs now
def guarded(kit, name, f, *x):
  """Run a function of furb or of a kit. What it raises shows as one line, kept in /kits until the kit changes."""
  try: return as_kit(kit, f)(*x)
  except Exception as why:
    if name[:1] == "/" and not me.acting and isinstance(why, PermissionError): return notice(f"{name} waits for you: press its row to do it", "warn", 20)  # an agent's
    me.broken[kit] = said = fault(why)
    line = f"{name} of {kit} failed: {said}"
    if line not in raised and len(raised) < 99: raised.add(line); do("fault", line)
    notice(line + (". /update first" if me.newer else ". /kits turns it off") * (kit != "furb"), "bad", 20, f"{name} of {kit}")
    return FAILED

beside_it = {}  # what runs beside it, by name
class Program:
  """A program of a kit, kits/<kit>/<file>, where the session in view runs, or with no file a command on his machine, as with here=True the copy of this kit there. heard(line) gets each JSON of it, then None, the reason in .why."""
  why, ends, to = "", False, None
  def __init__(self, file, heard, *words, here=False):
    kit = inspect.unwrap(heard).__globals__["__name__"]
    self.name, self.kit, self.heard = new_key(), kit, heard
    beside_it[self.name], self.stands = self, loading != "furb"  # then it begins anew with the window
    far = file and (me.at or in_view().get("at"))
    if far and not here: self.to = whole_id(view.id); self.tells(self.name, "program", kit=kit, file=file, words=[*map(str, words)])
    else: do("start", self.name, [*(["own", kit, file] if far else ["python3", "-B", f"{me.kits.get(kit, {}).get('folder') or me.root + '/kits/' + kit}/{file}"] * bool(file)), *map(str, words)])
  def tells(self, key_, do_, **more): do("send", {"key": key_, "do": do_, "in": self.to, **more})  # send() would say it again
  def say(self, **line):
    do("give", self.name, line or None) if self.to is None else self.tells(new_key(), "types", of=self.name, text=line and json.dumps(line) or "")
  end = say
def wrote(name, line, *why):
  if not (each := (beside_it.pop if why else beside_it.get)(name, None)): return
  if why: each.why, each.ends = why[0], True
  guarded(each.kit, "a program", each.heard, line)
def ends_far(why): [wrote(name, None, why) for name, each in [*beside_it.items()] if each.to is not None]

def show(name, *x):
  """What a named part of the page shows now, through each kit that changes it."""
  layers = doors.get(("draws", name), [])
  def at(n):
    if n < 0: return None
    got = guarded(layers[n][0], name, layers[n][1], lambda: at(n - 1), *x)
    return at(n - 1) if got is FAILED else got
  return at(len(layers) - 1)

def emit(kind, *x):
  """Give an event to each function that asked for its kind, and say whether one of them took it by True."""
  return any([guarded(kit, kind, f, *x) is True for kit, f, _ in doors.get(("on", kind), [])])


def fault(why):
  where = traceback.extract_tb(why.__traceback__)
  line = next((f" at line {t.lineno} of {t.filename}" for t in reversed(where) if t.filename in files), "")
  return f"{type(why).__name__}: {why}{line}"
class State(dict):
  """What a widget keeps, by name and as an attribute. It takes only what JSON can hold."""
  def get(self, k, other=None):
    if me.drawing: read_.add(id(self))
    return dict.get(self, k, other)
  __getattr__ = get
  def __getitem__(self, k): self.get(k); return dict.__getitem__(self, k)
  def __setitem__(self, k, v):
    if self.get(k) == v: return
    if k == "text": self.update({} if self.text else {"born": me.now}); me.saved *= bool(v)  # an end is told at once
    super().__setitem__(k, v); me.dirty = True
    if id(self) in read_ and any(kept.get(name) is self for name in of_kits): me.seq, me.urgent = me.seq + 1, False  # a kept row that read it shows it at once
  __setattr__ = __setitem__
kept, firsts, of_kits, read_ = {}, {}, set(), set()  # what the view of a session keeps, what each state holds with nothing kept, which a kit brought, and which a kept row read
def as_kept(value): return json.loads(json.dumps(value))  # as it comes back from the daemon
def state(name, **first):
  """The state of a widget in the session that he sees. The daemon holds it, so each window of his has it."""
  name = {"draft": "drafts"}.get(name, name)  # so a note bears it, and a window of an older furb finds no draft there in a form that it cannot read
  if loading != "furb" and name not in firsts: of_kits.add(name)
  each, firsts[name] = kept.setdefault(name, State()), {**firsts.get(name, {}), **as_kept(first)}
  for k, v in as_kept(first).items(): each.setdefault(k, v)  # two copies, or a list that grows in place is its own first value and never kept
  return each
came = state("came")  # by the key of a question that he looks at: since when, and whether what he writes is older than it
def keeps_state():
  """Say what the view keeps to the daemon. While the link is cut the newest word on it waits alone."""
  me.dirty, me.saved = False, me.now
  [sent.pop(k) for k, s in [*sent.items()] if s.line.get("name") == f"window.{view.id}"]  # furb may have it, and gets this one anyway: none of them goes out twice
  if view.id and not is_removed(): me.notes[f"window.{view.id}"] = now_ = whole_note(); me.had = as_kept(kept_now()); hands_over(now_); send("note", name=f"window.{view.id}", value=now_, then=is_kept); waits()  # on this disk first, or the window after a kill says the older one over it
def hands_over(now_): do("keeps", {"key": f"{me.id}.kept", "do": "note", "name": f"window.{view.id}", "value": now_})  # window.rs holds it
def kept_now(): return {k: v for k, v in kept.items() if v != firsts.get(k, {})}
def whole_note():
  """The note of this session: what this window changed since it took or said the note last, else what another window of his said. His draft and what he sent are joined where they are told."""
  emit("keeps")
  mine, there = as_kept(kept_now()), me.notes.get(f"window.{view.id}") or {}
  own_ = {k for k in {*mine, *me.had} if k in ("drafts", "past") or mine.get(k) != me.had.get(k)}
  return {k: v for k, v in there.items() if k not in own_} | {k: v for k, v in mine.items() if k in own_}
def waits():
  """What has no answer stands on this disk too, with what he writes over a cut link: the window after a kill says it again by its keys."""
  those = [led(s.line) for s in sent.values() if s.line["do"] in ("say", "ask", "answer", "run", "note") and not s.got]
  if me.linked and all(line["do"] == "note" for line in those): those = [line for line in those if line in (me.waits or ()) or line["name"][:7] == "window." and "later" in (line["value"] or {})]  # kept, but what he sent and no session has yet
  if me.waits not in (None, those): me.waits = those; out[:] = [["waits", those, None], *[o for o in out if o[0] != "waits"]]  # goes first
def is_off(command=""):
  """What the screen says while kits of the window are off. With a command only when one of them has it."""
  those = [name for name, each in me.kits.items() if (name in me.off or me.bare) and each["on"] and re.search(rf"(?m)^@command.*\n(?:@.*\n)*def {re.escape(command)}", each.get("window", "")) or not command and name in me.off]
  if command: return f"/{command} is off with the kit {those[0]}. " + (f"It comes back in {seconds(me.bare - me.now)}" if me.bare else "/update brings it back") if those else ""
  if me.bare: return f"The window took too long twice, so its kits are off for half a minute. /update brings them back at once"
  them = "them" if those[1:] else "it"
  return f"{' and '.join(those)} took too long, so the window goes on without {them}. /update brings {them} back" if those else ""
def is_kept(got, why):
  me.unkept = why
  if why: notice(f"Your draft can't be saved right now: {why}", "bad", 30)
  elif not me.dirty: do("keeps")
def takes_state(first=False):
  """Put what is kept of the session in view in the place of what stands here."""
  early_ = {k: dict(v) for k, v in kept_now().items()} if first else {}
  had = early_ | (me.notes.get(f"window.{view.id}") or {})
  for name in [name for name in kept if name not in firsts]: del kept[name]
  for name in {*firsts, *had}:
    each = kept.setdefault(name, State())
    each.clear(); each.update(as_kept(firsts.get(name, {})) | had.get(name, {}))
  me.had = {k: v for k, v in as_kept(kept_now()).items() if k not in early_}
  me.dirty = bool(early_)  # what he wrote before it stood is kept too
  if first: emit("joins", early_)
COPIES = """tr -d '"' | base64 --decode | if [ "$SSH_CONNECTION" ]; then [ "$TMUX" ] && tmux load-buffer -w -; else LC_CTYPE=UTF-8 pbcopy || wl-copy || xclip -sel c || xsel -ib; fi >/dev/null 2>&1"""
def copy(text, lit=False):
  """What he marked is `lit` on the page, and all else told."""
  do("act", {"copy": (said := base64.b64encode(text.encode()).decode())})
  each = Program("", lambda _: each.why and not (me.parts or me.far) and notice("no clipboard program took it, so only this terminal may have it", "warn", of="copy"), "/bin/sh", "-c", COPIES)  # half of all terminals take none from a program
  each.ends = True
  do("give", each.name, said)
  each.end()
  if not lit: notice(f"copied {many(len(text), 'character')}{', if this terminal allows it' * bool(me.far)}", "", 3, "copy")
def untaken(why): notice(f"not taken: {why}", "bad", 60, "taken")
def notice(said, style="dim", stay=8, of="", raw=""):
  """Tell him for some seconds what happened, why, and raw one press away. A newer one of its cause or is_past(of) ends it."""
  notices[:] = [n for n in notices if n[0] != said and (not of or n[3] != of)][-3:] + [[said, style, me.now + stay, of, raw]]
def keeps_notices(fits): notices[:] = filter(fits, notices)
def is_past(of): keeps_notices(lambda n: n[3] != of)
def side_at(): return show("side at") or setting("sidebar")  # a kit can show it at a side for a while
def setting(key_, usual_=None):
  return next((k["value"] for k in me.settings if k["key"] == key_), usual_)
OPENER = """case $1 in http://*|https://*) [ "$BROWSER" ] && "$BROWSER" "$1" && exit;; *) [ -e "$1" ] || { echo "there is no $1" >&2; exit 1; };; esac
[ "$(uname)" = Darwin ] && by=open || by=xdg-open; $by "$1" >/dev/null 2>&1 || { echo "nothing here opens $1" >&2; exit 1; }"""  # BROWSER goes first: a terminal used from elsewhere names one there that opens it where he sits
def do(kind, *x):
  """Ask the window for an act. "open" brings an address, or a file of this machine, up beside it."""
  if kind != "open": return out.append([kind, *x, None, None][:3])
  what = opened(x[0])
  if me.at and not re.match("https?://", what): return notice(f"{what} is on {me.at}, and only files on this machine open here", "bad")
  def finds(got, _):
    those = [path for path in got or [] if f"/{path}".endswith(name)]
    if len(those) == 1: return do("open", whole_path(those[0], rooted()))
    notice(each.why + f". {len(those)} in other folders have this name: @{name[1:]} lists them" * bool(those), "bad", 30, "open")
  def told(_):
    if each.why[:5] == "there" and "/" not in x[0]: return send("paths", None, finds, word=name[1:], folders=False)
    each.why and (notice(each.why, "bad", 30, "open"), each.why[:7] == "nothing" and copy(what))
  each, name = Program("", told, "/bin/sh", "-c", OPENER, "", what), what[what.rfind("/"):]
  each.ends = True  # it can live as long as a browser, and holds no newer furb back
  notice(f"{tailed(homed(what), 50)} opens outside this window", of="open")
def again(wait):
  me.due = min(me.due or 1e300, me.now + max(wait, 0.03))
  if wait < 0.2 and kit_now() == holder().kit != "furb": me.quick = me.due  # as a game asks that has the keys
def each_second(): again(1 - me.now % 1)
def before(at):
  """Whether that moment is still to come. Who asks is drawn again when it does."""
  if at > me.now: again(at - me.now)
  return at > me.now
asked_ = []  # what the part that is drawn now asked the daemon for
def worked_out(f, *x):
  """What f gives, when it is due again, and what the daemon had answered to what it asked, for a cache that says both once more."""
  due, those, me.due, asked_[:] = me.due, [*asked_], None, []
  try: return f(*x), me.due, [(had, had["got"]) for had in asked_]
  finally: me.due, asked_[:] = due, those
def notes_again(due, those):
  me.due = min(filter(None, (me.due, due)), default=None)
  for had, _ in those:
    asked_.append(had); had["used"] = me.now
    if "image" in had: painted[had["image"]] = 0
def as_before(kept_, key_, f, seq, *on, live=0):
  """What f draws, as an earlier frame had it, until a word comes, an answer or one of `on` changes, or it is due. What is new comes right behind a letter or a turn of his, within a fifth of a second, so these wait for nothing else."""
  on, got, moved = (view.id, me.width, me.height, *on), kept_.get(key_), me.moved + live
  was, had_on, late, at, node, due, those = got or (None, None, 0, 0, None, None, ())
  over_ = due and due <= me.now
  if (was, had_on) != (seq, on) or over_ or due and at != moved or any(had["got"] is not one for had, one in those):  # what tells a time can also show what he just did
    if had_on == on and me.urgent and me.now < (late or me.now) + 0.2: got[2] = late or me.now; again(0.05)
    else: node, due, those = worked_out(f); kept_[key_] = [seq, on, 0, moved, node, due, those]; over_ = 0
  notes_again(None if over_ else due, those)
  return node
def acts_here(): return before((me.touched or me.began) + 600)  # he did something in this window within ten minutes
def looks(): return me.focused and acts_here()  # somebody looks. The focus alone says where the keys go, also overnight
def as_typed(p, said):
  """A word of a command as the type of its parameter, or of what stands there without it, as an agent gets it."""
  kind = type(p.default) if p.annotation is p.empty else p.annotation
  if kind is bool and said in ("yes", "on", "true", "True", "no", "off", "false", "False"): return said in ("yes", "on", "true", "True")
  return kind(said) if kind in (int, float) else said.removeprefix("@") if kind in ("path", "folder") else said
def next_word(rest, last):
  """The next word of a command, and what stands behind it. A path with a blank is one, as the input writes it."""
  if (m := re.match(r'@"([^"]+)"(?:\s+|$)', rest)) and (not last or m.end() == len(rest)): return m[1], rest[m.end():]
  return (rest, "") if last else (rest.split(None, 1) + [""])[:2]
def parted_words(rest, names, only=()):
  """What each word of a command got: in their order, the last one with the rest of the line, or by its name."""
  got, named, any_ = {}, {}, "|".join(names) or "\0"
  while m := re.match(rf"\s*({any_})=(\S+)", rest) or re.search(rf"\s({any_})=(\S+)\s*$", rest): named[m[1]] = m[2]; rest = rest[:m.start()] + rest[m.end():]
  those = [name for name in names if name not in named and name not in only]
  for name in those:
    if rest := rest.strip(): got[name], rest = next_word(rest, name == those[-1])
  return got, named
def words(f, rest):
  """The words after a command, each in the type that the signature gives."""
  every = {p.name: p for p in inspect.signature(f).parameters.values() if p.kind is not p.VAR_KEYWORD}
  got, named = parted_words(rest, every, [name for name, p in every.items() if p.kind is p.KEYWORD_ONLY])
  return [as_typed(every[name], said) for name, said in got.items()], {name: as_typed(every[name], said) for name, said in named.items()}
def aligned(old, new):
  """What two lists of lines or words share: what each holds once, then, where the rest is small, by slow difflib."""
  short_ = min(len(old), len(new))
  top = next((n for n in range(short_) if old[n] != new[n]), short_)
  low = next((n for n in range(short_ - top) if old[-1 - n] != new[-1 - n]), short_ - top)
  ends = len(old) - low, len(new) - low
  one, two = collections.Counter(old[top:ends[0]]), collections.Counter(new[top:ends[1]])
  place = {new[j]: j for j in range(top, ends[1]) if two[new[j]] == 1}
  last, before_ = [], {}  # the longest chain of such lines that keep their order: its end for each length, and what stands before each
  for i in range(top, ends[0]):
    if one[old[i]] != 1 or (j := place.get(old[i])) is None: continue
    at = bisect.bisect_left(last, j, key=lambda pair: pair[1])
    before_[i, j] = last[at - 1] if at else None
    last[at:at + 1] = [(i, j)]
  chain, pair = [], last[-1] if last else None
  while pair: chain.append(pair); pair = before_[pair]
  made = [[0, 0, top]]
  def reached(): i, j, n = made[-1]; return i + n, j + n
  def joins(i, j, n):
    if reached() == (i, j): made[-1][2] += n
    elif n: made.append([i, j, n])
  for i, j in [*reversed(chain), ends]:
    a, b = reached()
    ours, theirs = old[a:i], new[b:j]
    if ours and theirs and sum(map(collections.Counter(theirs).__getitem__, ours)) <= 4000:
      for x, y, n in difflib.SequenceMatcher(None, ours, theirs, autojunk=False).get_matching_blocks(): joins(a + x, b + y, n)
    elif ours and theirs:  # too much that comes again, as in a table: each line is held against the one at its place
      for n, (x, y) in enumerate(zip(ours, theirs)): joins(a + n, b + n, x == y)
    joins(i, j, low if (i, j) == ends else 1)
  found = difflib.SequenceMatcher(None, (), ())
  found.matching_blocks = [*[each for each in made if each[2]], [len(old), len(new), 0]]
  return found
def words_changed(old, new):
  """Two versions of a line as pieces, with what differs marked, and no mark when they have little in common."""
  a, b = (re.findall(r"\w+|\s+|[^\w\s]", said) for said in (old, new))
  found = aligned(a, b)
  if 4 * sum(n for _, _, n in found.matching_blocks) < len(a) + len(b): return [(old, "")], [(new, "")]
  steps = [("".join(a[i:j]), "".join(b[k:l]), op != "equal") for op, i, j, k, l in found.get_opcodes()]
  return [(was, "minusword" * on) for was, _, on in steps if was], [(now_, "plusword" * on) for _, now_, on in steps if now_]
def joined(c): return c in "\u200d\ufe0f\u20e3" or "\u0300" <= c <= "\u036f" or "\U0001f3fb" <= c <= "\U0001f3ff"
def beside(text, at, step):
  """The place one sign before or after another. A sign can hold several characters, as some emoji do."""
  at += step
  while 0 < at < len(text) and (joined(text[at]) or text[at - 1] == "\u200d"): at += step
  return min(max(at, 0), len(text))
def jump(text, at, step):
  for in_word in (False, True):
    while 0 <= at - (step < 0) < len(text) and text[at - (step < 0)].isalnum() == in_word: at += step
  return at
REACHES = {"left": lambda said, at: beside(said, at, -1), "right": lambda said, at: beside(said, at, 1),
  "alt+left": lambda said, at: jump(said, at, -1), "alt+right": lambda said, at: jump(said, at, 1),
  "home": lambda said, at: said.rfind("\n", 0, at) + 1, "end": lambda said, at: (said + "\n").find("\n", at)}
for to_, names_ in {"alt+left": "ctrl+left alt+b", "alt+right": "ctrl+right alt+f", "home": "ctrl+a super+left", "end": "ctrl+e super+right"}.items():
  REACHES |= dict.fromkeys(names_.split(), REACHES[to_])
TAKES = {"backspace": "left", "shift+backspace": "left", "delete": "right", "ctrl+u": "home", "super+backspace": "home", "ctrl+k": "end",
  **dict.fromkeys(("alt+backspace", "ctrl+w", "ctrl+backspace"), "alt+left"), **dict.fromkeys(("alt+delete", "alt+d"), "alt+right")}
def edits(said, at, name, new="", *_):
  """What a key does to a text: the part that goes, what comes, and the caret, or None."""
  if name in ("type", "paste"): return at, at, new
  if name in TAKES: return *sorted((at, REACHES[TAKES[name]](said, at))), ""
  if name in REACHES: return *[REACHES[name](said, at)] * 2, ""
def typed_in(said, *key):
  said, at = edit_by(said, max(0, len(said) - keys.back), *key)
  keys.back = len(said) - at
  return said
def edit_by(said, at, *key):  # kits call it
  lo, hi, new = edits(said, at, *key) or (at, at, "")
  return said[:lo] + new + said[hi:], lo + len(new)
def clock(at):
  """When something was or will be: the hour today, the weekday within six days, else the day, month and another year."""
  then, today = (time.localtime(one + me.offset) for one in (at, me.now))
  return time.strftime("%H:%M" if then[:3] == today[:3] else "%a %H:%M" if abs(at - me.now) < 6 * 86400 else f"{then[2]} %b" + " %Y" * (then[0] != today[0]), then)
def when(at): return time.strftime("%H:%M:%S" if clock(at)[2:3] == ":" else "%a %d %b %Y %H:%M:%S", time.localtime(at + me.offset))  # whole


keys = state("keys", on="", back=0)  # the view with the keys, else his input. back: the signs between his caret and the end of its field
dialogs = state("dialogs")  # what he wrote into a field of a list and did not send
folds = state("folds")  # by its key what he opened or closed
choice = state("choice", of="", at=0, marks=[], by=None, up="", next="", back=0, asked="")  # up: the question to which he turned, and next while he still spoke. back: his draft stepped aside for one, of Python with 2, and asked: for which one it had been. Where he stands in it, -2 for his own words, what he marked, and his draft of before
shuts = []  # what esc closes, the last one first: (its name, how). `side ..` is beside the talk, `row ..` goes as he sends or leaves
def shuts_rows(): shuts[:] = [each for each in shuts if each[0][:4] != "row "]
def opens(name, shut=None):
  """He opened this, or with no way to shut it he closed it."""
  id = view.id * (name != "away")
  shuts[:] = [(name, shut, id)] * bool(shut) + [each for each in shuts if each[::2] != (name, id)]
def to_shut(works, beside):
  """How esc closes what he opened last and sees, or None. While work runs esc stops that, and leaves the page."""
  return next((shut for name, shut, id in shuts if {"row ": not works, "side": beside}.get(name[:4], True) and id in ("", view.id)), None)

drawers = state("drawers", open=[])  # the parts of the side that he opened, the last one last
squeezed = []  # those of them for which there is no room now
def is_open(name): return name in drawers.open and name not in squeezed
def drawer(name, title, rows, *facts, stays=(), foot=(), on="", open_=None, down=False):
  """A part of the side as one row with its facts, closed and open alike, below what stays and above its foot, such as a bar. Open, its rows stand above that row, so one more press there folds it. down: in the upper half they stand below, and its arrow folds it where the row leads elsewhere."""
  open_ = is_open(name) if open_ is None else open_
  rows, arrow, less = [*rows], icon(" open" if open_ else " folded"), me.tight + 1
  if open_ and me.tight > 0 and rows[1:]:  # else the painter takes the end of the part, where another one can stand
    while rows[1:] and less > 0: last_ = rows.pop(); less -= tall(last_, 36)
    rows.append(text(("more", "faint"), lead=[("  ", ""), ("… ", "faint")], on=on or last_[1].get("on", "")))  # where the title leads, all of them stand
  way, rows = [(*arrow, f"drawer {name}")] * bool(rows) if down else [arrow], rows * open_
  head = text(*([(title, "bold" * open_)] if isinstance(title, str) else title), *way, *facts[:-1], right=facts[-1] if facts else None, cut=True, on=on or f"drawer {name}")
  return column("", *[*rows, ""] * (bool(rows) and not down), *stays, head, *rows * down, *foot)

class View:
  """What can have the keys, for as long as stands() says so."""
  name, kit, room, over, floats, was, writes = "", "furb", False, False, False, "", False
  beside, tools, led, field = False, None, (0, ""), None  # for an app. beside: the talk. tools: its keys. led: a section, by the time
  # room: in place of the talk. writes: his input stays, for what this does not take. floats: over all. was: the view under it
  def __init_subclass__(cls):
    if odd := [name for name, made in vars(cls).items() if isinstance(made, types.FunctionType) and not callable(getattr(super(cls, cls), name, made)) and getattr(super(cls, cls), name) is not None]: raise TypeError(f"{cls.__name__}.{odd[0]} is a method, and for furb it is a value: give it another name")
    cls.name, cls.kit = cls.__name__, loading
    if loading != "furb": [setattr(cls, name, functools.wraps(made)(as_kit(loading, made))) for name, made in [*vars(cls).items()] if isinstance(made, types.FunctionType)]  # furb calls them itself
    if cls.__module__ != "window": bring("view", cls.name)(cls())
  first = 0  # from which row it shows where the screen cuts it
  def stands(self): return False
  def seeks(self): """What furb still looks for, so that an enter of now has nothing to take."""; return ""
  def draw(self): """Its rows."""
  def keys(self):
    """Each key that does something now: its name, its word in the foot or none, and what it does."""
    return []
  def type(self, name, said):
    """A letter, a paste or a key that edits. False lets it fall to the input."""
    return False
  def sections(self):
    """What stands in it, for an app: of each part its name, its head and its rows."""
    return []
  def fills(self, said):
    if self.field: self.field.text = said
  def spans(self, first, last):
    """He pressed the number of a line in an app, or drew over some."""
  def writes_in(self, said, here=True, **o):
    """A field of this view with what he wrote, where arrows and a press move the caret. Its type() takes the keys by typed_in()."""
    return edit(said, max(0, len(said) - keys.back) if here and keys.on == self.name else 1 << 30, of=f" {self.name} {len(said)}", **o)
  def closing(self, word="close"): return [("esc", word, self.ends), ("ctrl+c", "", self.ends)]
  def wheel(self, rows): return False
  def turning(self, **by): return [(name, "", lambda by=by: self.moves(by)) for name, by in (by or {"up": -1, "down": 1}).items()]
def in_room(room, *parts):
  """What of a row has room, as {name: pieces}. A part is a name and its forms, the longest first, what matters most before the rest. A form that is a function gets the room that is left. A name that comes again gets more, once those between have theirs."""
  shown = {}
  for name, *forms in parts:
    left = room - sum(measured(x) for one, x in shown.items() if one != name)
    shown[name] = next((made for form in forms if (made := pieces(form(left) if callable(form) else form)) and measured(made) <= left), shown.get(name, []))
  return shown
def way_out(*more):
  return [*more, ("   esc ", "faint", "key esc"), (icon("close")[0].strip(), icon("close")[1], "key esc")]

def fitting(said, look="", *on, least=1, most=999, pre=None, post=None, by=short):
  """A form for in_room(): a text cut to its room, and to most, between what stands before and behind it. With room for less than least of it, nothing."""
  around = measured(pieces(pre)) + measured(pieces(post))
  return lambda left: [*pieces(pre), [by(said, min(left - around, most)), look, *on], *pieces(post)] if said and left - around >= min(least, measured(said)) else []
def headed(left, field, wide, *more):
  """The head of a list, so wide. What he types stands there first, and the way out, then the title, then each more that has room. A longer title is cut."""
  _, _, said, caret = field
  shown = in_room(wide - measured(way_out()) - measured(said) - (caret >= len(said)), ("title", ["  ", *pieces(left), "  "], fitting(letters(pieces(left)), "bold", least=4, pre="  ", post="  "), "  "), *enumerate(more))
  right = way_out(*[p for n in range(len(more)) for p in shown[n]])
  return row(text(*shown["title"], w=measured(shown["title"])), field, text(*right, w=measured(right)))
class Page(View):
  """A view in place of the talk that scrolls: body() gives its nodes from the top. show_view("Mine") opens it."""
  room, title, skip, last = True, "", 0, 1 << 30
  def stands(self): return keys.on == self.name
  def body(self): return []
  def sections(self): return [["", None, rows]] if (rows := self.body()) else []
  def head(self): return text((self.title or self.name, "bold"), right=way_out(), left=2, cut=True)
  def draw(self):
    tall = me.laid.get(f"page {self.name}")
    if tall is not None: self.last = max(0, tall - me.room + 2); self.skip = min(self.skip, self.last)  # known from its first frame on
    return self.scrolled(self.skip, [[f"page {self.name}", column(*self.body())]])
  def scrolled(self, skip, rows, **o): return column(paged(self.head()), "", ["f", {"top": skip, **o}, rows], grow=True)
  def moves(self, rows): self.skip = max(0, min(self.skip + rows, self.last))
  def wheel(self, rows): self.moves(rows)
  def keys(self): return self.turning(up=-1, down=1, pageup=-(me.room // 2), pagedown=me.room // 2, home=-1 << 20, end=1 << 20) + self.closing("back")
  def type(self, name, said): return True
  def ends(self): keys.on = self.was

def cell(name, wide, look=""):
  """The first words of a row of a Sheet, in so much room that what comes behind them stands in one column."""
  return (name + " " * (wide - measured(name)), look)
def item(name, left, right="", does=(), below=None, find="", said="", **app):
  """A row of a Sheet, with no name a heading. does: its keys, [("enter", "open", f)]. Once lit, below: nodes under it, said: what it means. app: `about` it, a switch `on`, a menu of `picks` at `picked`, `ways` as buttons."""
  called_ = next((p[0].strip().lower() for p in pieces(left) if re.search(r"\w", p[0])), "")
  return types.SimpleNamespace(app=app, group="", said=said, name=name, called=called_, left=pieces(left), right=pieces(right), does=[(key_, what, ours(f)) for key_, what, f in does], below=below, find=f"{name} {find} {letters(pieces(left))}".lower())
def is_slim(): return me.width < 65
def head_of(i): return next((p[0] for p in i.left if "bold" in p[1]), i.left[0][0]).strip()  # of a heading
class Sheet(Page):
  """A list in place of the input: rows() gives its items. The arrows move, letters find, enter does the first of a row."""
  over, first, full, sized, hint, lines, tells, reads, slash, stays, alone = True, 0, 0, None, "Type to find", 28, 2, False, False, False, ()  # stays: with all in it as high as lines says, in each step of a kit. full: its rows as it opened, firm: with no search. alone: for its question. reads: a press only opens. slash: seeks a path. first: its top row. lines: how many at most. tells: those for the lit one
  at, sought, empty, field, opens, seen, places, says, step, free, past = "", "", "Nothing here", None, 0, None, None, "", "", 99, 0  # says, step: a kit leads. past: how far he read below his row. places: heading of each row, when. opens: lit first. seen: its rows until a key
  def rows(self): return []
  def seeks(self): return self.sought or "it" if not self.field and not self.here() and any(had["way"] and had["got"] is None and me.now - had["used"] < 1 for had in seen.values()) else ""
  def asks(self, said, then, text=None, those=(), pick=0, hidden=False):
    """Ask under his row: a text, one of those (value, words), or a yes by enter. then(value) takes it, or raises ValueError(why). What he did not send comes back, unless hidden."""
    name = f"{self.name} {self.at} {said}" if text is not None and not hidden else ""
    self.field = types.SimpleNamespace(said=said, then=ours(then), text=dialogs.get(name, text), those=[*those], all=[*those], sought="", pick=pick, name=name, hidden=hidden)
  def takes(self, n=None):
    f, self.field = self.field, None
    try: f.then(f.those[f.pick if n is None else n][0] if f.those else f.text)
    except ValueError as why: self.field = f; return untaken(why)
    is_past("taken")
    if dialogs.pop(f.name, None) is not None: me.dirty = True
    if self.alone: self.ends()
  def leaves(self): self.field = None; self.alone and self.ends()
  def drawn_field(self, each=None):
    f = self.field
    head = [text((f.said, "warn" if f.text is None and not f.those else "dim"), lead="  ")] * (bool(f.said) and not (each and f.said.lower() == each.called)) + [self.writes_in(f.sought, lead=pieces("  "))] * bool(f.sought)
    lo = max(0, min(f.pick - 4, len(f.those) - 9))
    if f.those: return column(*head, *[text((str(words_), "bold" if n == f.pick else ""), lead="  ", fill="mark" if n == f.pick else "", on=f"field {n}", cut=True) for n, (_, words_) in enumerate(f.those[lo:lo + 9], lo)])
    return column(*head, self.writes_in("•" * len(f.text) if f.hidden else f.text, most=max(3, me.height // 3), lead=pieces(("› ", "accent"))) if f.text is not None else None)
  def found(self):
    """The rows that hold each word of the search: first the one that is named so, then those whose name begins so."""
    those, so = self.rows(), " ".join(self.sought.lower().split())
    for word_ in so.split(): those = [i for i in those if i.name and word_ in i.find]
    return sorted(those, key=lambda i: (so not in (i.called, i.name), not i.called.startswith(so))) if so else those
  def all_(self):
    """Its rows, or those of a kit that leads him by @draws("leads") and sets its title, `says` and `step`."""
    those = self.found()
    return show("leads", self, those) or self.folded(those)
  def folded(self, those):
    """Its rows, and of each group that he folded one that counts them. A search finds all."""
    shut, made, key_ = marks_of("shut"), [], ""
    if me.parts or self.sought: return those
    for n, i in enumerate(those):
      if not i.name:
        rows_ = [*itertools.takewhile(lambda each: each.name, those[n + 1:])]; key_ = f"{self.name} {head_of(i)}" if i.left and rows_ else ""
        if key_ in shut: i.name, i.right, i.does = key_, [*i.right, (str(len(rows_)), "faint")], [("enter", "open", lambda key_=key_, at=rows_[0].name: self.folds(key_, at))]
      i.group = key_
      if key_ not in shut or i.name == key_: made.append(i)
    return made
  def folds(self, key_, at=""):
    """Fold a group in each window of his, or open it `at` its first row."""
    self.at = at or key_; turns_marks("shut", key_)
  def leads(self, **o): return column(*[text((self.says, "dim"), **o), ""] * bool(self.says))
  def here(self, those=None):
    if self.seen is None or those is not None: self.seen = self.all_() if those is None else those
    those = [i for i in self.seen if i.name]
    return next((i for i in those if i.name == self.at), those[self.opens] if those else None)
  def arrives(self, those):
    """Note where each row stands. A search that leaves the headings out moves none."""
    head_, self.places = "", self.places or {}
    for i in those:
      if not i.name: head_ = i.left[0][0] if i.left else ""
      elif head_: was = self.places.get(i.name) or (head_, -9); self.places[i.name] = (head_, was[1] if was[0] == head_ else me.now)
  def ground(self, i, on_):
    """The ground of a row. One that came under another heading is lit for a moment, so the eye finds it."""
    share, own = 1 - (me.now - (self.places.get(i.name) or (0, -9))[1]) / 1.2, "mark" if on_ and not self.field else ""
    if share <= 0 or "accent" not in me.theme or not setting("motion", True): return own
    again(0)
    return f"{own} on:" + mix(me.theme[own or "panel"][3:], me.theme["accent"], 0.3 * share)
  def moves(self, by, turns=False):
    if self.field: self.past = read_on("under", self.past, by)
    elif each := self.here(): those = [i.name for i in self.seen if i.name]; to = those.index(each.name) + by; self.at = those[to % len(those) if turns else max(0, min(to, len(those) - 1))]
  def head(self):
    n, high, called_ = sum(bool(i.name) for i in self.seen or []), me.height >= 32, (self.title or self.name, "bold")
    self.free = me.width - 21 - measured([called_])
    those = self.counts()
    shown = in_room(self.free + 2, ("step", (f"   {self.step}" * bool(self.step), "dim")), ("counts", those and [("  ", ""), *those]), ("found", (f"  {n} found" * bool(self.sought and n), "faint")))
    field = self.writes_in(self.sought, not self.field, hint=self.hint, grow=True, lead=pieces("  " * high))
    if high: return column(text(called_, *shown["found"], lead="  ", right=[*way_out(*shown["counts"], *shown["step"]), "  "], cut=True), "", field)
    return box(headed([called_], field, me.width - 6, shown["counts"], shown["step"]), edge="none", left=0, inset=2)
  def counts(self): return []
  def drawn_item(self, i, lit):
    left, right = i.left, [*spaced(*i.right), *["  "] * bool(i.right)]  # all ends stand below the way out
    if not i.name: return text(*left, right=right, lead=icon("open") if i.group else "  ", cut=True, on=f"folds {i.group}" if i.group else "")
    if lit and left: left = [(left[0][0], f"{left[0][1]} bold", *left[0][2:]), *left[1:]]
    return text(*left, right=right, lead=icon("folded") if i.name == i.group else "  ", cut=True, fill=self.ground(i, lit), on=f"sheet {i.name}")
  def draw(self):
    return plate(self.lies(), me.theme["panel"], on="tell ground")
  def nothing(self): return f"no matches for “{self.sought}”" if self.sought else self.empty
  def names(self, i):
    """From where to where the name of a row stands in its pieces, of which a search lights some."""
    at = next((n for n, p in enumerate(i.left) if re.search(r"\w", p[0]) or len(p[0]) > 3), 0); end = at + 1
    while end < len(i.left):
      one, two = i.left[end - 1:end + 1]; gap = len(one[0]) - len(one[0].rstrip()) + len(two[0]) - len(two[0].lstrip())
      if "fills" in one[1] or gap > ("bold accent" in (*one[1:2], *two[1:2])): break
      end += 1
    return at, end
  def roomy(self, i): return measured(i.left) + measured(i.right) + 10 <= me.width
  def parts(self, i, wide, all_):
    """A row, and in a narrow window below it what it has no room for. Of a table each row stands so once one does: all_."""
    at, end = self.names(i)
    if not i.name or not is_slim() or self.roomy(i) and not (all_ and i.left[end - 1][0][-1:] == " "): return [i]
    called_, rest, right, lead_ = i.left[at:end], i.left[end:], i.right, measured(i.left[:at])
    long, room_ = measured(letters(called_).rstrip()), wide - 6 - lead_
    if long <= room_ - measured(right):
      if not letters(rest).strip(): return [i]
      below = laid_rows(rest, wide - 4 - lead_)
    elif long <= room_: right, below = [], laid_rows([*rest, ("  ", ""), *right], wide - 4 - lead_)  # so no name breaks for it
    else: called_, *below = laid_rows(called_, wide - 6 - lead_, room_ - measured(right)); below = [[("  ", ""), *row_] for row_ in below] + laid_rows(rest, wide - 4 - lead_)
    return [types.SimpleNamespace(**vars(i) | {"left": [*i.left[:at], *called_], "right": right}), *[types.SimpleNamespace(name=i.name, left=[(" " * lead_, ""), *row_], right=[], under=True, group="") for row_ in below]]
  def none_(self, **how): return text(*(looks_for(self.sought) if self.sought and self.seeks() else [(self.nothing(), "dim")]), **how)
  def under(self, each): return [*(each and (each.below() if callable(each.below) else each.below) or [])]
  def lies(self):
    """Its rows. It keeps the height with which it opened, so no search moves what he types nor the talk above it."""
    self.arrives(those := self.all_())
    each, lines, spots, says_, air = self.here(those), [], [], self.leads(left=2), [""] * (me.height >= 36)  # spots: of each row its name, its first line, the one behind its last, and its group
    head_, room_, field = self.head(), me.width - 4, ["", self.drawn_field(each)] if self.field else []
    group = 0, ""
    all_ = any(i.name and (end := self.names(i)[1]) < len(i.left) and i.left[end - 1][0][-1:] == " " and not self.roomy(i) for i in those)
    for i in those:
      head = i.name in ("", i.group); lines += [None] * (head and bool(lines)); lo = len(lines); lines += self.parts(i, room_, all_)
      if head and i.left: group = lo, head_of(i)
      if i.name: spots.append((i.name, lo, len(lines), group))
    self.past *= bool(field)
    third, low = max(4, me.height // 3 if lines[1:] or self.sought else me.height - 15), lambda i: box(column(*self.under(i), most=third, named="under" * bool(field), **{"from": self.past}), **BARE)  # a row alone has the page
    needs_ = (1 + self.tells) * any(i.said or not self.roomy(i) for i in those)
    at, behind_ = next(((lo, hi) for name, lo, hi, _ in spots if each and name == each.name), (0, 1))
    anew = self.sized != (now_ := (me.width, me.height, view.talk.come)) or not (self.sought and self.firm) and (len(lines) > self.full or needs_ > self.low)
    if anew:
      self.sized, self.full, self.above, self.low, self.firm = now_, len(lines), me.above, needs_, each and not self.sought
      for i in those:
        if i.below and self.low < third: self.low = max(self.low, 1 + tall(low(i), room_))  # so no row goes later
    left_ = each.left if each else []
    told_ = each and ((each.said() if callable(each.said) else each.said) or letters(left_[-1:]) * (not self.under(each)))  # cut in his row
    said_ = told_ if isinstance(told_, list) else text(fitted(told_, self.tells), **INSET) if told_ and not (told_.removesuffix(".") in letters(left_) and (is_slim() or self.roomy(each))) else None
    low_ = column(low(each), said_)
    self.low, has = max(self.low, (n := tall(low_, room_)) + (n > 0)), tall(low_ := column(low_, *field), room_)  # never lower again
    foot = ["", low_, *[""] * max(has > 0, self.low - has), show("foot")]
    below_, more_ = tall(column(*foot), room_), 1 + len(air)  # more_: the row of how many more
    most, over_ = me.height - me.around - self.above * (not self.stays), tall(column(head_, says_), room_) + below_
    free = max(3, min(most, Sheet.lines) - over_ if self.stays else min(self.lines, most - over_))
    if anew:
      high = 1 << 30 if self.stays else min(len(lines), free - more_ * (len(lines) > free))
      if 3 < high < len(lines): high = next((n for n in range(high, min(high * 4 // 5, high - 2) - 1, -1) if lines[n] is None), high)  # a group of which few rows fit begins below
      self.high = high + more_ * (high < len(lines)) + below_
    high = max(3, min(self.high - below_, free))  # a field takes its rows from the list
    high = (full, high)[self.stays] if (full := max(self.full, len(lines))) <= high else high - more_
    if at <= self.first: self.first = at - (at > 0 and bool(lines[at - 1]) and not lines[at - 1].name)  # its heading too
    self.first = max(0, min(max(self.first, behind_ - high), len(lines) - high))
    self.first = next((hi for _, lo, hi, _ in spots if lo < self.first < hi <= at), self.first); until = self.first + high  # no row begins without its name
    if spots and spots[-1][1] >= until: until = max((hi for _, _, hi, _ in spots if self.first < hi <= until), default=until)  # no heading stands last
    ahead_ = [group for _, lo, _, group in spots if lo >= until]; more = len(ahead_)  # what stands below, with the group of each, also of one that began above
    names_ = [name for _, name in dict.fromkeys(ahead_) if name]
    for cut_ in "", " …":  # one that is too long takes none of the others with it
      shown_ = in_room(room_ - 7 - len(cut_), ("more", many(more, "more row")), *enumerate(f", {name}" for name in names_)); named_ = letters(p for n in range(len(names_)) for p in shown_[n])[2:]
      if all(shown_.values()): break
    rows = ["" if i is None else (Sheet if hasattr(i, "under") else type(self)).drawn_item(self, i, bool(each) and i.name == each.name) for i in lines[self.first:until]] or [self.none_(lead="  ")]
    says_more = [*air, text(icon("more"), (many(more, "more row") + f"   {named_}{cut_}" * bool(named_), "dim"), lead="  ") if more else ""] * (full > high)
    return column(head_, "", says_, *rows, *[""] * (high - len(rows)), *says_more, *foot)
  def keys(self):
    i, f = self.here(), self.field
    if f:
      steps = lambda by: setattr(f, "pick", (f.pick + by) % len(f.those)) if f.those else self.moves(by)
      return [("enter", "choose" if f.those else "yes" if f.text is None else "save", self.takes), ("up", "", lambda: steps(-1)), ("down", "", lambda: steps(1)), *self.turning(pageup=-9, pagedown=9), ("esc", "cancel", self.leaves), ("ctrl+c", "", self.leaves)]
    stays_ = lambda f: lambda: (setattr(self, "at", i.name), f())[1]  # the row on which he acts keeps the light, wherever it goes
    return [("enter", "", lambda: waits_for("enter"))] * bool(self.seeks()) + [(name, word_, f and stays_(f)) for name, word_, f in (i.does if i else []) if len(name) > 1 or not self.sought] + [("shift+tab", "fold", lambda: self.folds(i.group))] * bool(i and i.group not in ("", i.name)) + [("up", "", lambda: self.moves(-1, True)), ("down", "", lambda: self.moves(1, True)), *self.turning(pageup=-9, pagedown=9, home=-1 << 20, end=1 << 20),
      *self.closing("back" if self.was else "")]
  def type(self, name, said):
    if said[:1] == "/" and not (self.slash or self.sought or self.field): keys.on = ""; return one("Input").type(name, (state("draft").text and " ") + said)
    if not self.field: self.sought = typed_in(self.sought, name, said)
    elif self.field.all:  # a few letters narrow what he can choose, and with none left they are what he takes
      f, words_ = self.field, typed_in(self.field.sought, name, said)
      f.sought, f.those, f.pick = words_, [t for t in f.all if all(w in f"{t[0]} {t[1]}".lower() for w in words_.lower().split())], 0
      f.text = None if f.those else words_
    elif self.field.text is not None:
      self.field.text = typed_in(self.field.text, name, said)
      if self.field.name: dialogs[self.field.name] = self.field.text; me.dirty = True
def show_view(name, **more):
  """Open a Page or a Sheet by its name, with these attributes. One that an agent opens while he writes takes none of his keys."""
  if not me.acting and state("draft").text: return
  v = one(name)
  vars(v).clear(); vars(v).update({"since": me.now} | more)  # it opens as it was made
  view.ahead[:] = [each for each in view.ahead if not each.name]  # it takes the place of those that he went back from
  keys.on = name

def views(): return [those[-1][1] for (sort, _), those in doors.items() if sort == "view"]
def one(name): return next((v for v in views() if v.name == name), None)
def holder():
  v = one(keys.on) if keys.on else None
  return v if v and v.stands() else one("Input")

MOVES = "up", "down", "pageup", "pagedown", "home", "end"
early = []  # his keys while no session is there, from the first that writes nothing: they may mean the draft that it keeps
def strikes(name, said=""):
  """A key: the view that has the keys takes it, else the input what is typed, else the page."""
  if me.late is not None and emit("held", name, said): return  # an enter before it waits for what the session finds
  if not view.id and name != "ctrl+c" and (early or name not in ("type", "paste")): early.append((name, said)); return
  if emit("strikes", name, said): return  # a kit takes it before any view
  v = holder()
  did = guarded(v.kit, said or name, struck, v, name, said)
  if name not in MOVES: v.seen = None  # these change no row, and a step holds a dozen of a held one
  if did is not FAILED or not keys.on: return
  keys.on = ""  # a view that fails closes, so what he types is not lost
  if name in ("type", "paste"): one("Input").type(name, said)
def struck(v, name, said):
  letter = said if name == "type" else name
  if does := letter[:5] != "wheel" and next((does for key_, _, does in v.keys() if key_ == letter and does), None):
    if name not in MOVES: keys.back = 0  # what he does can open another field
    return guarded(v.kit, letter, does)
  if name == "type" or name == "paste" and said or name != "paste" and edits("", 0, name):
    if v.type(name, said) is not False or v.name == "Input": return
    if not v.writes: keys.on = ""
    return one("Input").type(name, said)
  if v.writes: return struck(one("Input"), name, said)
  for kit, f, _ in reversed(doors.get(("key", name), [])):
    if guarded(kit, name, f) is not False: return

STOOD = 0.4  # seconds before what sends, stops or answers takes a press: an earlier one was meant for what stood there
def presses(name, *how):
  """A press on a thing: the first word of its name says who takes it, and the third of how for how long it stood there."""
  what, _, rest = name.removeprefix("tell ").partition(" ")
  if keys.on == "Menu" and what != "picks": return one("Menu").ends()  # one beside an open menu closes it and does nothing else
  keys.back = 0
  acts = rest in ("enter", "esc esc", "ctrl+z", "ctrl+d") if what == "key" else any(more.get("acts") for *_, more in doors.get(("press", what), []))
  if acts and how[2:] and how[2] < STOOD and sure.of != name: return notice("it just moved there: click again", "warn", 5)
  if what == "key": return strikes(rest.rpartition(" ")[2])  # of a pair, as up down, the one that goes on
  for kit, f, _ in reversed(doors.get(("press", what), [])):
    got = guarded(kit, f"a press on {what}", f, rest)
    if got == "menu" and how[1:]: emit("menu", name, *how[:2])  # the same as the second button opens there
    if got is not False: return


class Act:
  """A program (its kind is reply or run) or a call that one made. end is None while it runs."""
  end = wrote = value = fault = exit = left = ways = asked = None
  error = code = printed = out = thinks = who = did = halted = ""  # halted: who stopped it, or True where only its own program says so
  fails = lost = False  # fails: its program heard it as a failure. lost: it was cut or stopped within a text, which stays in the talk
  times, folded = 1, ()  # so many replies that failed before a word, as one row, and the keys of its texts that wait
  spoke = 0  # the last row before its end, where its words were the last that it did: these stay below it
  known = lines = gone = cause = last = cut = upto = heard = took = 0  # took: tokens that a reply read. known: letters of its code in rows. upto: bytes of its output here, the first since heard. last: the row of its end. cut: what its words lack, as left of its value
  def __init__(self, talk, name, kind, by, line, words, at, row):
    self.talk, self.name, self.kind, self.by, self.line, self.words, self.at, self.row, self.key, self.acts, self.parts, self.said, self.runs = talk, name, kind, by, line or 0, words, at, row, name, [], [], [], {}  # said: the keys of what it said
    self.rows, self.ends = [row], {}  # each row of the past that tells of it, and each end: a way back ends what ran then once more
  def question(self, most=80): return short(unmarked(str(self.words[2])), most)
  @property
  def stood(self):
    all_, since, end = 0, None, self.end or me.now
    for _, (at, held_) in sorted(self.talk.holds.get(self.name, {}).items()):
      if held_: since = since or at
      elif since: all_, since = all_ + at - since, None
    return all_ + (max(0, end - since) if since else 0)
  @property
  def shown(self): return [b for b in self.acts if shown(b)]
  @property
  def what(self): return str(self.words[0])
  @property
  def lasted(self): return (self.end or me.now) - self.at - self.stood
  @property
  def works(self): return self.end is None and not show("over", self) or any(b.end is None for b in self.acts if b.kind != "furb")
  @property
  def place(self): return max(self.fault["row"] if self.fault else self.spoke or self.last, self.row, *[b.last for b in self.acts if b.kind != "furb"])
class Said:
  sort, about, to, ask, of, by, sign, more, on, why, left, cause, names, plain, own, writes, quiet, late, lost = "talk", "", "", "", "", "", "notice", "", "", "", 0, 0, (), False, False, False, False, False, False  # of: the ask that it is or answers. why: what cut it. late: its program says it behind work. writes: its agent still writes it. quiet: and says it to nobody yet
  def __init__(self, talk, row, at, who, text, **more):
    self.talk, self.key, self.row, self.at, self.who, self.text = talk, str(row), row, at, who, text
    vars(self).update(more)

def said_in(r):
  """The words of a row, without what tells the model how to answer."""
  if r["did"] == "said": return re.sub(r"\n\[[^\n]* asks[^\n]*\]\Z", "", r["text"]) if r.get("ask") else r["text"]
  w = r["words"]; return w[2] if r["kind"] == "say" else f"It can't be done: {w[2]}" if w[2:] else told(w[1])
END = 1e9  # the place behind all that is over
def is_asked(name): return bool(re.fullmatch(r".+\.ask\d+", name))
CONTROLS = {"stop": "Stopped", "pause": "Paused", "resume": "Resumed"}
class Talk:
  """One session as this window follows it: how it stands, and the rows of its past that are here."""
  def __init__(self, id):
    self.id, self.state, self.log, self.acts, self.loose, self.here, self.away, self.open = id, stands.get(id, {}), [], {}, collections.defaultdict(list), set(), [], set()
    self.first = self.last = self.ordered = self.had = 0; self.top = 1 << 60  # top: from which row on the page needs it, or none while it waits for older ones. had: when it was here last. ordered: so many things of its log stand in their order
    self.whole = self.asking = self.come = False
    self.half, self.kept = None, {}  # the text that the network cut last, and by the key of one that said it again the key it took over
    self.holds, self.greens = {}, {}  # pauses by name, the last good check by program
  @property
  def name(self): return self.state.get("name") or stands.get(self.id, {}).get("name", "")
  def itself(self, ask_):
    """Whom a question names when the agent, or a kit of it, asked itself."""
    return "itself" * bool(re.fullmatch(r"ask\d+", ask_))
  def inside(self, ask_): return (a := self.acts.get(ask_)) and a.by
  def hear(self, r):
    """A row of its past, in any order: what is told of a call that is not here yet waits for it."""
    row, at, did = r["row"], r["at"], r["did"]
    self.first, self.last = min(self.first or row, row), max(self.last, row)
    if row in self.here: return
    self.here.add(row)
    if s := sent.get(r.get("key")): s.row = row
    if did == "said":
      if is_name(r["who"]): self.half = None
      if not self.inside(r["who"]): self.adds(row, at, self.name if self.itself(r["who"]) else r["who"], said_in(r), about=r["about"], to=r.get("to") or self.itself(r["who"]), ask=r["ask"], of=r["who"], left=r["left"])
      if s and s.line["do"] == "say": answered(r["key"], None)
    elif did == "call": self.calls(r)
    elif did == "cut": self.adds(row, at, "", "Started fresh with /clear" if r["clear"] else "Compacted the context", sort="cut", sign="anew" if r["clear"] else "next", more=r["text"], left=r["left"])
    elif did == "back": self.away.append((r["to"], row)); self.notes(row, at, "Went back. What came after that is no longer in the context", "back"); [self.over(a) for a in self.acts.values() if len(a.ends) > 1]
    elif a := self.acts.get(r["name"]): self.goes(a, r)
    elif did != "told" or re.match(r"(reply|run)\d+$", r["name"]): self.loose[r["name"]].append(r)
    elif r["name"] not in ("first", "past", "names") and r["name"][:4] != "kit " and not is_name(r["name"]): self.tells(row, at, r["name"], r["text"], r["left"])
    return True
  def latest(self, sort, fits): return next((s for s in self.log[-50:] if is_a(sort, s) and fits(s)), None)
  def adds(self, *of, **more): self.log.append(Said(self, *of, **more))
  def notes(self, row, at, text, sign, **more): self.adds(row, at, "", text, sort="note", sign=sign, **more)
  def tells(self, row, at, name, said, left):
    """What furb or a kit tells the agent alone. He sees failures, and which files and skills it read. A kit draws its by draws("told")."""
    had = name[:6] == "skill " and next((s for s in self.log[::-1] if s.row < row and (is_a("note", s) and s.names or is_name(s.who))), 0)
    if had and is_a("note", had):  # he named several, which come one by one, and a program can begin between them
      had.names += name[6:],
      had.text, had.more = f"Read the skills {', '.join(had.names[:-1])} and {had.names[-1]}", ""
    elif name == "fault":
      by_ = next((kit_ for kit_ in reversed(re.findall(r'File "([\w-]+)", line', said)) if kit_ in me.kits), "")
      self.notes(row, at, f"{f'The kit {by_}' if by_ else 'furb'} failed: {short(said.strip().rpartition(chr(10))[2], 160)}", "failed", more=said, left=left)
    elif name[:6] == "skill ": self.notes(row, at, f"Read the skill {name[6:]}", "came", more=said, left=left, names=(name[6:],))
    elif name == "furb" and (of_ := re.match(r"You are (\S+), a copy of (\S+) from here on", said)): self.notes(row, at, f"From here on this is {of_[1]}, a copy of {of_[2]}", "next")
    elif "/" in name: self.notes(row, at, f"Read {'what changed in ' * (said[:11] == 'It changed:')}{'/'.join(inside(name).split('/')[-2:])}", "came", more=said, left=left)
    else: self.adds(row, at, name, said, sort="told")
  def calls(self, r):
    kind, w, row, at, by = r["kind"], r["words"], r["row"], r["at"], r["by"]
    if kind == "say" and w[1] == w[2][:1] == "/":  # an agent gives a command to the window open on it. What only a person can do is refused there
      self.notes(row, at, f"{self.name} gave this window {short(w[2], 80)}", "gave", on=f"orders {w[2]}")
      return guarded("furb", w[2].split(" ")[0], order, w[2]) if self.come and row == self.last and self.id == view.id else None
    if kind in ("say", "answer"):
      if self.inside(w[0]): return
      to, about = (w[0], str(w[1]).rstrip("/")) if kind == "say" else (self.itself(w[0]) or w[0].rpartition(".")[0].removeprefix("@") and w[0].rpartition(".")[0], "")
      return self.says(Said(self, row, at, self.name, said_in(r), own=True, to=to, about=about, of=w[0], by=by, left=r["left"]))
    if kind in ("pause", "resume") and w: self.holds.setdefault(w[0], {})[row] = at, kind == "pause"
    if kind in CONTROLS:  # one act of his is one row, whatever it ends
      had = self.latest(kind, lambda s: s.cause == r["cause"])
      if not had: return self.adds(row, at, "", w[0] if w else "", sort=kind, cause=r["cause"], by=by, names=w[:1])
      if not {*w[:1]} <= {*had.names}: had.text *= is_asked(had.text); had.names += w[:1]  # to stop a call ends what waits there too, by the same name
      return
    a = self.acts[r["name"]] = Act(self, r["name"], kind, by, r.get("line"), w, at, row)
    a.cut = r["left"]
    self.open.add(a.name)
    if kind == "run": a.code, a.who, a.did = [*w, "", ""][:3]
    if kind in PROGRAMS:
      self.log.append(a)
      a.acts = sorted([b for b in self.acts.values() if b.by == a.name], key=lambda b: b.row)
    else: self.ties(a)
  def ties(self, a):
    if up := self.acts.get(a.by): up.acts = sorted([*[b for b in up.acts if b.name != a.name], a], key=lambda b: b.row)
  def says(self, s):
    """Words of the agent. Those of a program keep the key that they had while it was written."""
    if a := self.acts.get(s.by):
      self.again(a, 0)
      s.key, late_ = show("key", a, s.text) or (s.key, "await" in a.code); a.said.append(s.key)
      s.late = a.kind == "run" or late_
      if not state("place").key: me.laid.pop(s.key, None)  # the last frame may have its first line alone, and the page would end there
      if a.kind == "run": s.to = s.to.replace("@people", "")
    self.log.append(s)
  def goes(self, a, r):
    a.rows.append(r["row"])
    match r["did"]:
      case "wrote":
        at, more, left = a.known, r["text"], r["left"]
        if left and len(live := a.code[at:].encode()) >= (whole := len(more.encode()) + left): more, left = live[:whole].decode(errors="ignore"), 0
        a.parts.append([r["row"], more, left])
        a.known += len(more)
        if a.code[at:a.known] != more: a.code = a.code[:at] + more
      case "told":
        a.printed += r["text"] + "\n"
        a.halted = a.halted or r["text"][:7] == "stopped"
        if r.get("fault"): a.fault = {**r, **r["fault"]}
      case "ended": a.ends[r["row"]] = r; self.over(a)
  def again(self, a, more=1):
    """The half that the network cut gives its place to the answer that says it again, once that one is longer."""
    if not self.half or not (key_ := show("again", a, more)): return False
    self.kept[key_], self.log[:], self.half = self.half.key, [each for each in self.log if each is not self.half], None
    return True
  def over(self, a):
    """How it ended, by the last of its ends that is part of the past."""
    r = a.ends[max(filter(self.past, a.ends), default=max(a.ends))]
    if r.get("stopped") == a.name and not a.halted: r = {**r, "stopped": "", "error": "", "fails": False}  # new words met it, or a fault
    a.error, a.value, a.exit, a.lines, a.gone, a.cause, a.last = [r[of] for of in "error value code lines gone cause row".split()]
    a.spoke = max(row for row in a.rows if row not in a.ends) if a.said and show("over", a) else 0
    a.took, back_ = r.get("read", 0), a.error[:28] == "cut: the agent went back to "
    a.left, a.who, a.fails, a.halted = r.get("left") or a.left, r.get("who") or a.who, r["fails"], r.get("stopped") or back_ or len(a.ends) < 2 and a.halted
    if a.exit == 141: a.exit = 0  # who read its pipe had enough, as `yes | head` does
    if a.kind == "reply": self.again(a)
    if a.kind == "reply" and a.error and not back_:
      self.log += (halves := show("lost", a, self.latest("stop", lambda s: a.name in s.names))); a.said += [s.key for s in halves]
      if halves and not a.halted: self.half = halves[-1]
    if a.kind in PROGRAMS: a.wrote = r["at"]
    else:
      a.end = r["at"]
      if (up := self.acts.get(a.by)) and up.end: up.end = max(up.end, a.end)  # one that was stopped ends before its calls do
    if a.kind in ("bash", "write", "look"): me.did = me.now
  def lets_go(self, most, top):
    """Above so many, let go of the older half by their keys, but of nothing from the screen on. What runs or ended since stays whole."""
    if not top or len(self.log) + sum(bool(a.by) for a in self.acts.values()) <= most: return []  # no top: the screen waits for older rows
    half, gone = int(sorted([each.row for each in self.log] + [a.row for a in self.acts.values() if a.by])[-most // 2]), []
    at = first = max(self.first, min(top, half))
    rests = lambda a, to: a.end is not None and max(a.rows) < to and all(rests(b, to) for b in a.acts)
    def goes(a): gone.append(a); [*map(goes, a.acts)]
    for a in [a for a in self.acts.values() if a.by not in self.acts and rests(a, at)]: goes(a)
    for a in [a for a in self.acts.values() if len(a.acts) > most and not rests(a, at)]:  # a loop that runs for days
      if old := [b for b in a.acts[:-(most // 4)] if rests(b, half)]: first, a.acts = half, [b for b in a.acts if b not in old or goes(b)]
    if first == self.first: return []
    for a in gone: self.acts.pop(a.name, None); self.here.difference_update(a.rows)
    gone += (said := [each for each in self.log if isinstance(each, Said) and each.row < at])
    self.here.difference_update(each.row for each in said)
    out_ = {id(each) for each in gone}
    self.log[:], self.first, self.whole, self.ordered = [each for each in self.log if id(each) not in out_], first, False, 0
    return [each.key for each in gone]
  def past(self, row):
    """Whether a row is still part of the past. Who goes back has again what that way took, as `Log::line` says."""
    top = 1 << 60
    for to, at in sorted(self.away, key=lambda way: -way[1]):
      if at > top: continue
      if row >= to: return row >= at
      top = to - 1
    return True
  def grows(self, name, since, more, thinks=False):
    if not (a := self.acts.get(name)): return
    me.grew += 1
    if thinks: a.thinks = (a.thinks + more)[-20000:]
    elif a.kind == "reply": me.seq += show("over", a); a.code = a.code.encode()[:since].decode(errors="ignore") + more; me.seq += self.again(a)
    else:  # what a window that opens gets of a running command can stand here already
      had, a.heard = a.out.encode(), a.heard or me.now
      a.out, a.upto = (had[:max(0, len(had) - a.upto + since) if since <= a.upto else 0].decode(errors="ignore") + more)[-20000:], since + len(more.encode())
  def stand(self, now_=None):
    """Take what the daemon says of it: what runs is what it names, and all else that is as old has ended."""
    was, self.state = self.state, now_ or self.state
    runs = {r["name"]: r for r in self.state.get("runs", ())}  # one that is here before its row, and has no text, waits for that row
    for r in was.get("runs", ()):
      went = r["name"] in runs or (a := self.acts.get(r["name"])) and a.code and not a.error  # it can be over already
      if r.get("stuck") and went and not runs.get(r["name"], {}).get("stuck") and (r["stuck"].get("turn") or me.now - r["since"] >= 2):  # where another account steps in he has to read which one is out
        said, why_ = (r["stuck"]["why"], "") if r["stuck"].get("turn") else (f"It went on after {seconds(me.now - r['since'])}", re.sub(r"^/[\w -]+\. |(\. [^.]*)? /\w+$", "", r["stuck"]["why"]))
        if had := next((x for x in reversed(self.log) if getattr(x, "held", "") == r["name"]), None): had.text, had.more = said, why_
        else: self.notes(min([x.row for x in [*self.log, *self.acts.values()] if x.by == r["name"]], default=self.last + 1) - 0.5, me.now, said, "done", held=r["name"], more=why_)
    for name, r in runs.items():
      if name not in self.acts and self.come and r["text"]: a = self.acts[name] = Act(self, name, re.match(r"[a-z_]*", name)[0], r["by"], r.get("line"), [r.get("to"), "", r["text"]] if r.get("to") else [r["text"]], r["since"], int(re.search(r"\d+$", name)[0])); self.ties(a)
      if name in self.acts and self.acts[name].last <= self.state.get("row", 0): self.acts[name].runs, self.acts[name].end = r, None; self.open.add(name)  # a row can have come since that says its end
    self.ends_but(runs, self.state.get("row", 0))
  def ends_but(self, runs, upto):
    for a in [self.acts[name] for name in self.open if name not in runs]:
      if a.end is None and a.row <= upto: a.end = max([a.wrote or a.at, *[b.end or a.at for b in a.acts]])
      if a.end is not None: self.open.discard(a.name)

left = set()  # the sessions that it follows no more
warm = types.SimpleNamespace(at=0.0)  # its last look at what it could bring
aside_ = {}  # the last sessions that it follows no more, as they stood: each shows at once when he is back, and its news come behind
talks, stands = {}, {}  # each session that this window follows, and how each one stands that a person has
view = types.SimpleNamespace(id="", talk=Talk(""), was=[], ahead=[], older=0, since=0.0, shown=0.0)  # was, ahead: places by stood(). older: he reads before it. since: when he came to it. shown: whose since its page shows
news = types.SimpleNamespace(live=False, **(NEWS := dict(first="", past="", line="", start="", opens=True)))  # first: the row at the top next. past: the words to whose end he went. line: the row with the line over it. opens: he comes back
seen = {}  # what the daemon gave last to each thing that this window asked
sent = {}  # what was said to the daemon and has no answer yet, by its key
def new_key():  # it comes once, or a program would get the end of an old one
  me.count += 1; return f"{me.id}.{me.count}"
def on_way(kind): return [s.line for s in sent.values() if s.line["do"] == kind]
SPEAKS, PROGRAMS = {"say", "ask", "answer", "run", "back", "end", "remove", "set", "allow", "restart"}, ("reply", "run")

def told(value):
  if isinstance(value, dict):  # its parts that say something, and one alone needs no name
    parts_ = {k: told(v) for k, v in value.items() if v not in ("", [], {}, None)}
    return next(iter(parts_.values())) if len(parts_) == 1 else ", ".join(f"{k}: {v}" for k, v in parts_.items()) or "nothing"
  return ", ".join(map(told, value)) if isinstance(value, list) else {True: "yes", False: "no", None: "done"}[value] if value is None or isinstance(value, bool) else str(value)
def title_of(kit): return (me.kits.get(kit) or {}).get("title") or kit
def some_of(those, most): return ", ".join(those[:most]) + f" and {len(those) - most} more" * (len(those) > most)
def letters(those): return "".join(p[0] for p in those)
def waits_for_it(line, then=None, acted=True): sent[line["key"]] = types.SimpleNamespace(line=line, at=me.now, got=False, row=0, then=then, acted=acted, kit=kit_now())
def send(do_, to=None, then=None, **words_):
  """Say a line of the protocol, kept over a lost link until then(value, why) hears its answer. Speaking for him needs a key or press."""
  if do_ in SPEAKS:
    if not me.acting: raise PermissionError(f"only a key or a press of a person can {do_}")
    if me.may == "read": emit("not taken", words_, ""); return notice(f"You can only read here, so nothing was sent. {' or '.join(p['name'] for p in me.people if p['may'] == 'command')} can give you more rights", "warn")
    view.ahead.clear(); sure.of = ""
    if me.dirty: keeps_state()  # the draft he sends ends before his words arrive, so a kill between leaves no second one
  line = {"key": new_key(), "do": do_, **({"in": to} if (to := view.id if to is None else to) else {}), **words_}
  if do_ not in ("close", "here"): waits_for_it(line, then, me.acting)
  if me.linked: do("send", led(line))
ats = {}  # the machine of a session, as long as no row says it
def whole_id(id):
  """How a line names a session: one of another machine by that too, so it waits for it also where nobody knows its list yet."""
  at = stands.get(id, {}).get("at") or ats.get(id)
  return f"{id}@{at}" if at else id
def led(line): return {**line, "in": whole_id(line["in"])} if line.get("in") else line
def marks_of(name): return me.notes.get(name) or []
def turns_marks(name, *those):
  had = marks_of(name); note(name, [each for each in had if each not in those] + [*those] * (those[0] not in had))
def note(name, value):
  """Keep something for him. Each window of his has it in me.notes, also after a restart."""
  me.notes[name] = value
  send("note", "", name=name, value=value)
def run(code, to=None, then=None, says="", **values):
  """Run a program in his name. Each {name} of values becomes a literal, a tuple a command line: none is code. then(value, why) hears it."""
  written = lambda v: repr(" ".join("'" + str(w).replace("'", "'\\''") + "'" for w in v) if isinstance(v, tuple) else v)
  send("run", to, then, did=" ".join(says.split()), code=re.sub(r"\{(\w+)\}", lambda m: written(values[m[1]]) if m[1] in values else m[0], code))
def given(do_, every=10, to=None, **words_):
  """What the daemon answers to a line that reads, or None before that. While it shows it is asked again so many seconds after each."""
  own = to is None
  had = seen.setdefault(json.dumps([do_, to := view.id if own else to, words_]), dict(at=-99, took=0, of=words_.get("kit"), got=None, way=False, why=""))
  had["every"] = min(every, had["every"]) if had.get("used") == me.now else every
  had["used"] = me.now; asked_.append(had)
  def takes(got, why):
    if why[:13] == "it had no end" or why and own and to != view.id: why = had["why"]  # he hears of it once he is back there
    known = why == had["why"]
    me.seq -= 1  # as_before() knows who showed it
    if "came" not in had: me.near = me.now  # what was never known shows at once
    elif known and got in (None, had["got"]) and do_ != "context": me.next = me.was  # no page for an answer that is the same
    had.update(got=got if got is not None else had["got"], why=why, way=False, came=True, took=me.now - had["at"] + min(10 - every, 0) * (got is None))
    if do_ == "look" and not known and why and not (own and unreached(in_view())): notice(f"What comes from {some_of(sorted({title_of(each['of']) for each in seen.values() if each['of'] and each['why'] == why}), 3)} may be old. furb tries again", "warn", 20, f"look {why}", why)  # once for each cause, whoever meets it
  had["asks"] = lambda: send(do_, to, takes, **words_)
  asks_anew(had)
  return had["got"]
def asks_anew(had):
  """Ask for something again once it is time, and give when that is."""
  due = had["at"] + had["took"] + (2 if me.did > had["at"] and had["every"] < 3600 else had["every"])
  if me.linked and not had["way"] and me.now > due: had.update(at=me.now, way=True); had["asks"]()
  return due if me.linked and not had["way"] else 1e300
def asks_on():
  """Ask again for what the last page showed, which draws no page."""
  me.due = min([me.next, *[asks_anew(had) for had in seen.values() if had["used"] == me.drawn]])
def look(kit, name, *words_, every=10, to=None):
  """What a function in look.py of a kit gives, as given() does it."""
  return given("look", every, to, kit=kit, name=name, words=[*words_]) if to not in (None, view.id) or view.id and not is_removed() else None
def lives_here():
  """A session on this machine, the one in view first. What a line asks goes to the machine of its session."""
  return next((s["id"] for s in (in_view(), *stands.values()) if s and not s.get("at") and not s.get("gone")), view.id)

def follows(id, most=200):
  t = aside_.pop(id, None)
  t = talks.setdefault(id, t if t and t.last and (me.now - t.had < 600 or stands.get(id, {}).get("last", 1e300) <= t.had) else Talk(id))  # all that came since would come at once
  left.discard(id)
  if t.had: t.state = stands.get(id, {})
  send("open", id, after=t.last or None, most=most)
  return t
def leaves(id):
  left.add(id); aside_[id] = t = talks.pop(id); t.had = me.now; t.lets_go(800, t.top)
  for old in [*aside_][:-8]: del aside_[old]
  send("close", id)
def warms():
  """Bring the last rows of the sessions around him, one after the other, so a first click shows one at once too."""
  if not me.linked or not view.talk.come or any(line["in"] != view.id for line in on_way("past")): return
  own = in_view().get("project")
  for s in sessions_named()[:9]:
    t = aside_.get(s["id"])
    if s["id"] in talks or s.get("project") != own or s["does"] in ("ended", "away") or (s.get("last", 0) <= t.had or me.now - t.had < (120 if acts_here() else 500) if t else len(aside_) >= 8): continue
    if (rest_ := max(warm.at, me.touched) + 1 - me.now) > 0: return again(rest_)
    warm.at = me.now
    def comes(got, why, s=s, id=s["id"]):
      warm.at = 0.0
      if id in talks or not got: return
      t = aside_.get(id)
      if not t or got["rows"] and got["rows"][0]["row"] > t.last: t = aside_[id] = Talk(id)  # more came than one page
      t.had = me.now; pages(got)
      last = max((a.row for a in running(t) if a.kind == "reply"), default=0) * (s["does"] in ("works", "waits"))
      t.ends_but({a.name for a in running(t) if a.row == last or a.kind != "reply"}, t.last)  # no page says which programs ended
      if got["rows"] and not t.whole and len(t.here) < 6000 and len(rows_in(t.log)[0]) < me.height // 2: return send("past", id, then=comes, before=t.first, most=400, until=None)  # long work folds into one row
      for key_, had in [*seen.items()]:  # what the page here asks of its session, it will ask there
        do_, to, words_ = json.loads(key_)
        if to == view.id and had["used"] == me.drawn and do_ not in ("whole", "paths"): given(do_, had["every"], id, **words_)
      warms()
    return send("past", s["id"], then=comes, before=1 << 53, most=200 if t else 400, until=None)
def stood(**more):
  """Where he is, for the ways back: the session, its view, the words that he seeks, and the row that he reads."""
  v = one(keys.on)
  return types.SimpleNamespace(**{"id": view.id, "name": v.name if v else "", "how": dict(vars(v)) if v else {}, "seek": None, "at": None, "older": view.older, "since": me.now} | more)
def in_view(): return stands.get(view.id, {})
def unreached(s): return f"{s['at']} is {'out of reach' if s['away'] else 'asleep or offline'}" if s.get("does") == "away" else ""  # furb asks that machine again by itself
def halts():
  """Why nothing goes on here until he acts, whole: its last words say what he can do."""
  s = view.talk.state
  return s.get("why", "") * (s.get("does") in ("halted", "away")) if me.linked else me.why * (me.now - (me.since or me.began) >= 2)
def knows(name, other=None): return view.talk.state.get(name, other)
def is_here(s): return s["id"] == view.id
def is_name(who): return who[:1] == "@"
def is_removed(): return in_view().get("gone")  # somebody removed the session in view
removed = set()  # what the daemon still named while it took it away
def drops(id):
  stands.pop(id, None); talks.pop(id, None); aside_.pop(id, None); removed.add(id)
  view.was[:], view.ahead[:] = ([each for each in those if each.id != id] for those in (view.was, view.ahead))
def sessions_named(name=None):
  """The sessions that he can name, or of one name: of this worktree first, then of this project, then the newest."""
  own = in_view()
  return sorted((s for s in stands.values() if s["name"] and name in (None, s["name"])), key=lambda s: (s.get("project") != own.get("project"), s.get("tree") != own.get("tree"), s["does"] == "ended", -s.get("born", 0)))
def session_of(name): return stands.get(name) or next(iter(sessions_named(name)), None)
def goes_to(id, back=False):
  if id == view.id or not id: return
  first, words_ = not view.id, show("left") if is_removed() else ""
  if keys.on == "Sessions": keys.on = ""  # it led him there, by a press beside it too
  if not first: emit("leaving"); keeps_state()
  if is_removed(): drops(view.id)
  elif not back and not first: view.was.append(stood())
  if not back: view.ahead[:] = [each for each in view.ahead if each.id != id]
  view.since = me.began if first else me.now
  view.id, view.talk, view.older, me.urgent = id, t if (t := talks.get(id)) and t.come else follows(id), 0, True
  do("session", whole_id(id))
  if not first: me.filed = False  # whether its settings came, None before any did: those of before are of another session
  asks_settings(); takes_kits(); takes_state(first)
  if words_: state("past").said = [*state("past").said, words_]  # up brings back what he wrote to one that is gone
  shuts_rows(); me.seq, choice.up = me.seq + 1, ""
  emit("view", id)
  early[:], those = [], [*early]
  for key_ in those: his(strikes, *key_)
def older(until=None, then=None):
  """Ask for what stands before the page, when the session has more, down to a row."""
  t = view.talk
  if not me.linked or t.asking or t.whole or not t.first: return
  t.asking = True
  def comes(got, why):
    t.asking = False
    if got: pages(got)
    if got and then: then()
  send("past", then=comes, before=t.first, most=min(800, max(200, len(t.here))), until=until)  # as much again as is here: a program folds to one row
def pages(page_):
  t = aside_.get(page_["in"]) or talks.setdefault(page_["in"], Talk(page_["in"]))
  if not t.come: me.near = me.now
  for r in page_["rows"]: guarded("furb", "a row", t.hear, r) and emit("row", t, r)
  for name in {*t.loose} & {*t.acts}: [(guarded("furb", "a row", t.goes, t.acts[name], r), emit("late row", t, r)) for r in sorted(t.loose.pop(name), key=lambda r: r["row"])]  # its call came with an older page
  if any(b.row < a.row for a, b in itertools.pairwise(t.log[max(t.ordered - 1, 0):])): t.log.sort(key=lambda each: each.row)
  [t.again(a) for a in running(t) if a.parts]; t.ordered = len(t.log)  # once for a page: a program of 80 kB comes in hundreds of pieces
  t.whole = t.whole or page_.get("first", False)
  t.come = t.come or t.whole or bool(page_["rows"])  # of one that asks him from elsewhere only the question came
  t.stand()

def running(t=None): return [a for a in map((t or view.talk).acts.get, (t or view.talk).open) if a and a.end is None]
def shown(a):
  """Whether a person sees it: what furb and its kits do for themselves only where an agent begins or ends."""
  return (a.by or "")[:5] not in ("", "first") and (a.kind != "furb" or a.words[0]["do"] in ("begin", "end"))
def whole_code(a):
  """The code of a program. A row holds 8 kB of it, and the rest comes once he sees it."""
  for part_ in a.parts:
    if part_[2] and (got := given("whole", 1e9, row=part_[0])): part_[1:] = got["text"] or "", 0; a.code = "".join(p[1] for p in a.parts)
  return a.code
def unwritten(a):
  return "" if a.code or a.halted else a.error
def answers_to(id): return {w.get("name") for w in on_way("answer") if w.get("in") == id}
def to_him(t):
  """The questions of a session that wait for this person. His answer ends one before furb has it."""
  return [q for q in t.state.get("asks", ()) if q["to"] in ("@people", me.who) and q["name"] not in answers_to(t.id)]
def asks_him(s):
  """Whether a question to people is open in a session. A pause ends none."""
  return bool(s.get("question")) and s["does"] != "ended" and (not answers_to(s["id"]) or s["id"] in talks and bool(to_him(talks[s["id"]])))
def framed(f):
  """Work it out once in each frame. Between two, where a press changes what it reads, each call is a new one."""
  @functools.wraps(f)
  def gives(*x):
    if me.frame is None: return f(*x)
    if (f, x) not in me.frame: me.frame[f, x] = worked_out(f, *x)
    got, *more = me.frame[f, x]; notes_again(*more)
    return got
  return gives
@framed
def questions():
  """The questions to this person where he follows: the one to which he turned, then those of the session in view."""
  those = [types.SimpleNamespace(talk=t, key=f"{t.id} {q['name']}", takes=None, **q) for t in talks.values() for q in to_him(t)]
  return show("questions", sorted(those, key=lambda q: (q.key != choice.up, q.talk.id != view.id, q.at))) or []

@framed
def on_card():
  """The questions as the card has them. A kit can put one that is over first: its takes() gets the answer, or None when all stays."""
  return show("on card") or []

def still(f):
  """Work it out once until a word comes or a frame is asked for. Not for what calls given() or look(): only a drawn one asks again."""
  got = types.SimpleNamespace(at=None, of=None)
  @functools.wraps(f)
  def gives():
    if got.at != (me.seq, view.id):
      was, me.drawing = me.drawing, me.drawing or "still"
      try: got.at, got.of = (me.seq, view.id), f()
      finally: me.drawing = was
    return got.of
  return gives
def is_a(kind, o): return getattr(o, "kind" if isinstance(o, Act) else "sort", "") == kind
def is_step(each):
  """What stands in one row with work around it: an ended program, what furb read, and words between agents."""
  if isinstance(each, Act): return each.kind == "reply" and each.end is not None and not each.works
  return each.sort == "note" and each.sign in ("came", "gave") or each.sort == "talk" and not each.ask and each.to != "itself" and not is_name(each.who) and (not each.own or each.to[:1] not in ("", "@"))
@still
def cleared():
  """The last /clear of a person, or its cut: the talk begins anew below it, before the past is cut."""
  asks_ = lambda o: is_a("run", o) and o.code.strip() in ("__builtins__['clear']()", "clear()") and not o.fault
  return max((o for o in view.talk.log if (asks_(o) or getattr(o, "sign", "") == "anew") and view.talk.past(o.row)), key=lambda o: (isinstance(o, Act), o.row), default=None)
def hides(): return (c := cleared()) and view.older < c.row and c  # what stands above it is out of sight until he goes there
def stays(o):
  """Whether a thing of the log is on the page. What ran on through a /clear is, but nothing of that itself."""
  if not view.talk.past(o.row) or not (c := hides()): return view.talk.past(o.row)
  return o is not c and (o.row > c.row or isinstance(o, Act) and (not o.end or o.end > c.at)) and getattr(o, "sign", "") != "anew"
def rows_in(log, live=False):
  """The rows of the page: words where they were said, work above the next ones, what runs last. live: with texts that grow."""
  rows, made, at, up, cut, said = [], [*log], {}, {}, collections.defaultdict(list), {}  # up: above which row a program stays
  first, his, n, gone = 0, [2 * END] * 2, 0, 0  # where the replies behind it begin, his next message or a cut with the place that none before it passes, how many programs ran then, and a cut behind it
  for o in reversed(log):
    now = END + o.row
    if isinstance(o, Act):
      k = o.row if o.kind == "run" else up.get(o.key, 2 * END - o.row if o.works else o.place)
      if kept := o.kind == "reply" and (END if o.works else o.place) > his[0] and k > his[1]: n += 1; k = his[1] - 0.01 / n
      if o not in (those := show("spread", o) if live else [o]): made.remove(o)
      words = [x for x in those if x is not o]; made += words; words += cut[o.key]
      for x in words: at[x.key] = now if x.writes and (gone or x.late and o.key in up and not kept) else k + 0.002 if x.late else min(now, k - 0.002)
      at[o.key] = k
      if o.kind != "run" and (o.code or o.error or o.end is None): first = min(first or k, k, said.get(o.key, k), *[at[x.key] for x in words])
    elif o.sort == "talk" and is_name(o.who) and o.by[:5] != "reply": n, his = 0, (o.row, at.setdefault(o.key, min(first or now, his[1]) - 0.02))
    else:
      at[o.key] = said[o.by] = o.row
      if o.sort == "cut": n, his, gone = 0, (o.row, min(his[1], o.row)), o.row
      if o.lost: cut[o.by].append(o)
      elif o.late: up[o.by] = o.row - 0.01
      if o.sort in CONTROLS and o.by[:5] != "reply": first = o.row
      if o.sort == "stop" and o.by[:5] != "reply": up |= dict.fromkeys(o.names, o.row - 0.5)
  kin = lambda each: ("step", isinstance(each, Act) and bool(unwritten(each))) if is_step(each) else ("sets", each.who) if show("quiet", each) else None
  for each in sorted(made, key=lambda o: at[o.key]):
    if isinstance(each, Act) and (not each.works or for_itself(each)) and show("empty", each) or isinstance(each, Said) and (each.sort in {"told", *CONTROLS} or each.to == "itself") and show(each.sort, each) is None: continue
    if like := kin(each):
      if rows and isinstance(rows[-1], list) and like == kin(rows[-1][-1]): rows[-1].append(each); continue
      each = [each]
    rows.append(each)
  return rows, at
@still
def settled():
  """The rows of the page that stay as they are, their keys, and what of the log stands below them."""
  rows, at = rows_in(log := [*filter(stays, view.talk.log)])
  n = next((n for n, a in enumerate(rows) if at[key_of(a)] >= END or any(isinstance(x, Act) and x.end is None for x in in_row(a))), len(rows))
  return rows[:n], [*map(key_of, rows[:n])], [o for o in log if at[o.key] >= at[key_of(rows[n])]] if n < len(rows) else []
@framed
def last_rows(): return rows_in(settled()[2], True)[0]
def page(): return [*settled()[0], *last_rows()]
def in_row(row_): return row_ if isinstance(row_, list) else [row_]
def key_of(each): return in_row(each)[0].key
@functools.lru_cache(4096)
def verb_of(code_):
  """What a program of one statement calls, as `install`, or the `me.model` that it sets. Any other program has none."""
  try: one_, = ast.parse(code_.strip()).body
  except (SyntaxError, ValueError): return ""
  if isinstance(one_, ast.Assign): return to if (to := ast.unparse(one_.targets[0]))[:3] == "me." else ""
  call = getattr(one_, "value", None); call = call.value if isinstance(call, ast.Await) else call
  return ast.unparse(call.func).removeprefix("__builtins__['").removesuffix("']") if isinstance(call, ast.Call) else ""
def only_sets(each):
  """Whether it is a command or a press of a person, on its way too: it asks no agent anything."""
  if is_a("reply", each) or any(b.kind == "ask" and not is_name(str(b.words[0])) for b in getattr(each, "acts", ())): return False
  name = verb_of(getattr(each, "code", ""))
  return bool(getattr(each, "did", "") or name[:3] == "me." or name and (not commands() or any(c["name"] == name for c in commands())))
def talked(rows): return not all(only_sets(each) for row_ in rows for each in in_row(row_))  # before that the first page stays
def on_page(key_): return next((row_ for row_ in page() if any(s.key == key_ for s in in_row(row_))), None)
def page_keys(): return [*settled()[1], *map(key_of, last_rows())]
laid_ = [None] * 3
def heights(keys_=None):
  """Where each row stands, how tall the last n are together, and which ones nothing measured. A turn of the wheel asks six times."""
  keys_ = keys_ or page_keys()
  if laid_[:2] != [keys_, len(me.laid)]:
    laid_[:] = keys_, len(me.laid), ({k: n for n, k in enumerate(keys_)}, [0, *itertools.accumulate(me.laid.get(k, 4) for k in reversed(keys_))], [n for n, k in enumerate(keys_) if k not in me.laid])
  return laid_[2]


def as_call(c, rest):
  """A command of a session as the program that it is, and the words that it still needs."""
  every = {w["name"]: w for w in c.get("words", [])}
  got, named = parted_words(rest, every)
  def typed_(name, said):
    if said in ("yes", "on", "no", "off") and said not in every[name].get("choices", []): return str(said in ("yes", "on"))
    return said if re.fullmatch(r"-?\d+(\.\d+)?", said) and every[name].get("type") != "str" else repr(said)
  words_ = [*[typed_(*each) for each in got.items()], *[f"{name}={typed_(name, said)}" for name, said in named.items()]]
  return f"{c['name']}({', '.join(words_)})", [name for name, w in every.items() if w.get("must") and name not in {**got, **named}]
moving = {}  # by session: the new one that he asked for there, and `to`, the machine on which it starts. It gets what he writes and sends from then on
later = state("later", sends=[], waits=False, own=None)  # what he sent and its session can't take yet, each as whether it is Python and its words, whether it waits for a new session, and the draft that stays here then
def hands_on(python, said):
  """What he sends goes out in its order. It waits while its session is on its way, or behind a command that no session knows yet."""
  later.sends = [*later.sends, [python, said]]
  goes_next()
def tells_held():
  n, to = len(later.sends), view.id in moving and moving[view.id].to; is_past("sends"); first_ = n and short(" ".join(later.sends[0][1].split()), 30)
  if n or later.own and to: notice((f"All {n} that you sent go" if n > 1 else f"{first_ or 'What you send now'} goes") + f" out once {to or me.at or 'this machine'} answers" if later.waits else f"{first_} waits until the session has started", "dim", 1e9 if later.waits else 8, "sends")
def goes_next():
  while later.sends and not later.waits:
    python, said = later.sends[0]
    name = not python and an_order(said)
    if name and not commands() and not doors.get(("command", name[1])): break
    later.sends = later.sends[1:]
    run(said) if python else order(said) if name else send("say", text=said)
  tells_held()
def commands(): return knows("commands", [])
def order(line):
  """Do a line with a slash: a command of the window, or of a kit, which runs in the session."""
  name, _, rest = line[1:].partition(" ")
  deeds = state("deeds", used=[])  # what he does by a command, the newest first: a list with no letters begins with it
  deeds.used = [name, *[n for n in deeds.used if n != name]][:9]
  if own := doors.get(("command", name)):
    got, named = words(own[-1][1], rest)
    return guarded(own[-1][0], f"/{name}", lambda: own[-1][1](*got, **named))
  if not commands(): return hands_on(False, line)
  if why := show("lacks", line): return notice(why, "warn", of="order")
  run(as_call(next(c for c in commands() if c["name"] == name), rest)[0])


def hears(said):
  (kind, x), = said.items()
  match kind:
    case "hello":
      me.who, me.home, me.furb_home, me.root, me.build, me.offset = x["you"], x["home"].rstrip("/"), x.get("furb_home") or x["home"] + "/.furb/home", x["root"], x.get("build", ""), x["zone"]
      me.own = me.own or not me.at and me.built or me.root
      me.newer = me.root if me.root != me.own else me.newer  # installed below this window. The daemon names it only after the kits
      me.folder = me.folder or me.home  # on another machine he begins at his home there
      marked.had.clear()
    case "state":
      if x["does"] not in ("works", "waits", stands.get(x["id"], x)["does"]): me.spent = 0  # it shows at once, also where nobody was long
      stands[x["id"]] = chipped(x)
      if x["id"] in left: return  # it was on its way
      t = talks.setdefault(x["id"], Talk(x["id"]))
      t.stand(x)
      if x["commands"] and is_here(x): his(goes_next)
      if me.opens in (x["id"], x["name"], whole_id(x["id"])) and me.opens: me.opens = ""; goes_to(x["id"])
    case "rows" if x["in"] not in left: pages(x)
    case "grows" if x["in"] in talks: talks[x["in"]].grows(x["name"], x["from"], x["text"], x.get("thinks", False))
    case "sessions": lists(x)
    case "notes": me.seq -= all(k.partition(".")[0] in ("window", "seen") for k in x); me.notes.update(x | {w["name"]: w["value"] for w in on_way("note")})  # what he wrote here since then is newer
    case "settings" if x.get("in", "") in ("", view.id):
      me.settings, me.machines, me.wrong, me.filed = x["keys"], x.get("machines", []), x["wrong"], True
      if had := seen.get(json.dumps(["settings", view.id, {}])): had["got"] = x
    case "people": me.people, me.may = x, next((p["may"] for p in x if p["name"] == me.who), me.may)
    case "accounts":
      me.accounts = x
      for had in [had for asked_, had in seen.items() if asked_.startswith('["models"')]: had["at"] = -99
    case "kit_list" | "kits":  # the second from a daemon of 0.5.0 on another machine
      for each in x:  # that of a newer furb calls what only its own window has
        if me.root != me.built and each["folder"] == f"{me.root}/kits/{each['name']}": each["window"] = own_kits.get("questions" if each["name"] == "choose" else each["name"], "")
        all_kits[each["name"], *re.findall(r"/sessions/(\w{16})/kits/", each["folder"]) or [""]] = each
      takes_kits()
    case "newer": me.newer = x
    case "removed":
      drops(x)
      if x == view.id and x in [w.get("in") for w in on_way("remove")]: view.id, view.talk, me.begins = "", Talk(""), None; view.was and goes_to(view.was.pop().id, back=True) or asks_all()
      elif x == view.id: stands[x] = {**view.talk.state, "does": "ended", "gone": True, "since": me.now, "runs": [], "asks": [], "held": []}; view.talk.stand(stands[x])  # somebody else did it, so what he reads and writes here stays until he goes
    case "faults": me.faults, me.stopped = x, next((w | {"at": (me.stopped or {}).get("at", me.now)} for w in x if w["stops"] and w["why"]), None)
    case "notice" if x not in [w["says"] for w in me.faults]: notice(x, "warn", 30, x.partition(":")[0])  # else a row that stays says it
    case "kept" if s := sent.get(x["key"]):
      s.got, s.row = True, x["row"] and x["row"] + (s.line["do"] == "run")  # the row before it asks for his program, and no window gets it
      if s.line["do"] != "run" and (s.line["do"] not in ("say", "ask") or not (t := talks.get(s.line.get("in"))) or s.row and s.row in t.here): answered(x["key"], None)  # a run is given once more at its end, with what it printed
    case "kept": me.seq -= 1  # nothing here waited for it
    case "line": return wrote(x["key"], x["line"])
    case "given" | "refused" if x["key"] in beside_it: wrote(x["key"], None, x.get("why", ""))
    case "given": answered(x["key"], x["value"])
    case "refused": why = x["why"].rstrip(); answered(x["key"], x.get("printed") or None, re.sub(r"^(furb\.)?Refused: ", "", why.split("\n")[-1]) if why[:10] == "Traceback " else why)
  emit(kind, x)
def his(f, *x):
  """Do what a key or a press of his asked for and what could not come at once. It speaks for him."""
  was, me.acting = me.acting, True
  try: return f(*x)
  finally: me.acting = was
def answered(key_, value, why=""):
  s = sent.pop(key_, None)
  me.seq -= not s or s.line["do"] == "note"
  if not s: return
  if s.then: guarded(s.kit, "what follows an answer", lambda: his(s.then, value, why) if s.acted else s.then(value, why))
  elif why: emit("not taken", s.line, why); s.got and s.line["do"] == "run" and s.line.get("in", view.id) == view.id or why[:10] == "stopped at" or notice(f"That didn't work: {why}", "bad", 30)  # else the row of his command says it
def chipped(s):
  """A session as it came, with a chip in its first and last words for what somebody pasted there. One whose machine gives no answer is `away`, which no older window reads."""
  if "away" in s: s["does"] = "away"
  elif unreached(was := stands.get(s["id"], {})): is_past(was["why"].partition(":")[0])
  for of, name in (s, "first"), (s.get("said") or {}, "text"):
    if of.get(name): of[name] = re.sub(r'<pasted lines="(\d+)">', lambda m: f"≡ {many(int(m[1]), 'line')}", of[name])
  return s
def lists(those):
  """How sessions stand that changed. One that asks him is followed in any project, so its question stands here whole."""
  [*map(chipped, those)]
  if all(stands.get(x["id"], {}).get(k) == v for x in those for k, v in x.items() if k not in ("last", "since", "why", "said", "used", "cached", "written", "lasts", "cost", "git")): me.seq, me.slow, me.next = me.seq - 1, me.slow or me.now // 1 + 1, min(me.was, me.now // 1 + 1)  # no new row, and these show a second later
  for x in those:
    if x["id"] not in talks or x["id"] not in stands: stands[x["id"]] = x
    else: stands[x["id"]] = {**stands[x["id"]], **x}
    if x["id"] not in talks and asks_him(stands[x["id"]]): follows(x["id"], 0)
def links():
  """The link stands: follow each session after its last row here, and say again what has no answer."""
  if view.id and me.why and me.now - me.since >= 2: notice(f"The session is back after {seconds(me.now - me.since)}{', and its work went on' * (knows('does') in ('works', 'waits') or any(a.kind not in PROGRAMS and str(*a.words[:1])[:1] != '@' for a in running()))}. What stopped it: {me.why}", "dim", 20)
  me.linked, me.why, me.told = True, "", 0
  for k, s in [*sent.items()]:
    if s.line["do"] not in ("open", "sessions", "settings"): do("send", led(s.line))
    else: sent.pop(k)
  for id in talks: follows(id)
  asks_all()
  if view.id: asks_settings()  # a file can have changed while no daemon was there
  if me.opens and not view.id: send("open", me.opens, after=None, most=200, then=lambda got, why: why and do("quit", why))
def asks_all(): send("sessions", "", then=listed_, folder=None, ended=False)
def asks_settings(): send("settings", then=lambda got, why: got and hears({"settings": got}))
def listed_(got, why):
  """The sessions are here. A window with no name takes his last one in this folder, else that of another person, or begins one, and none in which it failed again and again."""
  lists(got or [])
  if view.id or me.opens or me.begins: return
  me.begins = True
  those = [s for s in got or [] if s["folder"] == me.folder and is_name(s["by"]) and s["does"] != "ended" and not {s["id"], s["name"]} & {*me.left}]
  if those: goes_to(max(those, key=lambda s: (s["by"] == me.who, max((s.get("said") or {}).get("at", 0), s["born"]), s["last"]))["id"])
  else: begins()
def begins(name="", model="", folder="", then=lambda got, why: None, tree=False):
  """Begin a session and go there, but where then(got, why) says True. tree: in a new folder of that project."""
  def stands_(got, why):
    if then(got, why): return
    if why: me.barred = why; return notice(f"no session starts: {why}", "bad", 60)
    lists([got]); goes_to(got["id"])
  send("begin", "", then=stands_, folder=folder or in_view().get("folder") or me.folder, name=name, model=model, tree=tree)

def receive(kind, *x):
  me.was, me.frame, me.next = me.next, None, 0.0  # now, unless what came brings nothing new
  me.acting = kind in ("key", "type", "paste", "click", "menu", "caret", "marked", "bar", "pull", "edited")
  if me.acting or kind in ("wheel", "draft", "seeks", "fills", "spans", "older", "size", "rest", "holds", "leaves") or kind == "focused" and me.now > me.began + 2: me.near = me.touched = me.now
  if me.acting: me.focused, me.marks, me.held, notices[:] = me.focused or not me.parts, kind == "marked", 0.0, [n for n in notices if n[1] != "bad"]  # his next act ends it
  light = not sure.of and (kind == "wheel" or holder().name == "Input" and (kind == "type" or kind == "key" and bool(edits("", 0, x[0]))) or kind == "key" and x[0] in ("up", "down", "pageup", "pagedown") and keys.on != "Sessions")
  if me.acting and x[0] not in ("enter", sure.of): sure.of = ""
  if kind not in ("told", "laid", "rest"): me.urgent = light and me.urgent is not False
  me.moved += not light and kind not in ("laid", "rest", "told") or kind == "told" and bool({"line", "notes"} & x[0].keys())
  match [kind, *x]:
    case ["open", about]:
      me.built, me.opens = about.pop("root", None), about.pop("session", None) or ""
      vars(me).update({k: v for k, v in about.items() if v is not None}, wide=about["width"], off=about.get("off") or {}, bare=me.now + about["bare"] if about.get("bare") else 0.0, began=me.now, since=me.now, heard=me.now, held=me.now + 0.6 if me.opens else 0.0)
      for line in me.waits or ():
        id, _, at = line.get("in", "").partition("@")
        if at: ats[id], line = at, {**line, "in": id}
        waits_for_it(line)
    case ["linked"]: ends_far(me.why); links()  # one begun meanwhile never came there
    case ["lost", why]: me.since = me.now if me.linked else me.since; me.linked, me.why = False, why; ends_far(why)
    case ["told", said]: me.heard = me.now; me.seq += not {"grows", "line"} & said.keys(); guarded("furb", "a line of the session", hears, said)
    case ["size", wide, high]: me.wide, me.height = wide, high; me.laid.clear()
    case ["cell", size]: me.cell = size
    case ["beside", open_]: me.sided = len(open_)  # of an app: so a kit knows it as in a terminal
    case ["laid", those, skip, rows, hits, room, *falls]:
      if not me.laid or bool(skip) != bool(me.skip): me.drawn = -1.0  # its bar and foot are wrong, so the next one shows at once
      if any(me.laid.get(k) != n for k, n in those): me.laid.update(those); laid_[0] = None
      me.skip, me.rows, me.hits, me.room, me.falls = skip, rows, hits, room, any(falls)
    case ["paper", color]: me.paper, me.ground = color, None if me.ground is None else color
    case ["few", _]: me.ground = None  # 256 colors have none as near to the ground as the light around the logo
    case ["focused", value]: me.focused = bool(value)
    case ["note", said]: notice(said, "bad", 30)
    case ["release" | "releases", *_]: me.releases = True
    case ["key", name]: strikes(name)
    case ["type", said]: strikes("type", said)
    case ["paste", said]: strikes("paste", plain(said.replace("\r\n", "\n").replace("\r", "\n")))
    case ["click", name, *how]: emit("held", "click"); presses(name, *how)
    case ["rest", name, *_]: me.rests = name
    case ["wheel", name, on_, many, around]:
      me.turned = many
      rows, v = -me.turned if name == "wheelup" else me.turned, holder()
      def turned(over):
        me.over, what = over, over.removeprefix("tell ").split(" ")[0]
        return any(v.name == what and v.stands() and v.wheel(rows) is not False for v in views()) or any(guarded(kit, name, f, rows) is not False for kit, f, _ in reversed(doors.get(("wheel", what), [])))
      if v.floats: on_[:6] == "picks " and v.moves(1 if rows > 0 else -1)
      elif any(map(turned, (on_, *around))): me.moved, me.urgent = me.moved + 1, False
      elif not (v.room and v.wheel(rows) is not False): strikes(name)  # a list at the side turns beside a page too
    case ["goes"]:
      keeps_state()
      if (me.unkept or not me.linked) and (left := show("left")): do("act", {"leaves": left})  # it stands in his terminal then
    case ["line", name, value]: wrote(name, value)
    case ["ended", name, why]: wrote(name, None, why)
  if kind != "told": emit(kind, *x)
  me.acting = False

def not_yet():
  """Whether the first page waits for the session that he named, so none shows that is not his."""
  return not me.began or me.now < me.held and not me.drawn and not (view.talk.come and view.talk.state) or me.now < whole_by()
def whole_by():
  """Until when a page waits for what would move it: where the sidebar stands, or what runs in a session to which he comes back."""
  late_ = not me.parts and view.since == me.began and (me.filed is None or not view.talk.come)
  return view.since + (0.5 if late_ else 0.1) if me.linked and (late_ or view.talk.had and "row" not in view.talk.state) else 0.0
def draw():
  """The page as a tree, or None when nothing changed that must show now: what others write shows five times a second."""
  waits()
  if me.late is not None: again(1); emit("held", "")
  if not_yet(): return again((whole_by() or me.held) - me.now)
  if me.linked and looks():  # the daemon counts him as gone 35 seconds after this line
    if not before(me.told + 25): me.told = me.now; send("here", ""); again(25)
  alone_ = not acts_here()
  if (pace_ := 0.1 if me.far or alone_ else 1 / 120) != me.pace: me.pace = pace_; do("pace", pace_)
  if me.late is None and me.now < me.next: me.next = min(me.next, me.due or 1e300); return asks_on()
  rest_ = max(0.2, min(me.spent / 3e7, 20) * alone_)  # so frames that nobody sees take a third of a percent of a core
  if me.now < me.drawn + rest_ and (alone_ or me.near != me.now and view.shown == view.since and not (me.focused and me.drawn < me.quick <= me.now)): again(min(me.drawn + rest_, me.quick if me.focused and me.drawn < me.quick else 1e300) - me.now); return None
  me.frame = {}; asked_.clear()
  if me.slow and me.slow <= me.now: me.slowed, me.slow = me.slowed + 1, 0.0
  keeps_notices(lambda n: n[2] > me.now)
  if me.bare and not before(me.bare): me.bare = 0.0; takes_kits()
  if notices: again(min(n[2] for n in notices) - me.now)
  if (theme := show("theme")) != me.theme:
    me.theme = theme
    do("theme", theme)
  status = show("status")
  if me.parts: show("parts")
  side = None if me.parts else show("side")
  if (wide := me.wide - (side[1].get("w", 0) if side else me.sided)) != me.width: me.width = wide; me.laid.clear()
  tree = None if me.parts else show("screen") or text("no widget draws the screen")
  if side: tree[1]["grow"] = True; tree = row(*[tree, behind(side) if holder().over and not show("side at") else side][::-1 if side_at() == "left" else 1])
  if painted: forgets()
  warms()
  if status and status[:2] != me.status:
    me.status = status[:2]
    do("act", {"status": [status[0], base64.b64encode(homed(status[1]).encode()).decode()]})
    do("act", {"title": f"{homed(status[1])} · furb"})
  if view.id != me.back: me.back = view.id; do("act", {"opens": view.id})  # it comes back where the terminal opens its windows again
  if status and status[2:] and status[2] != me.asked:
    me.asked = status[2]
    if not looks(): do("act", {"notify": status[3]})
  if me.dirty and view.id: keeps_state() if me.now - me.saved >= 0.3 else (hands_over(whole_note()), again(0.3))
  me.frame, me.drawn, me.next, me.urgent = None, me.now, me.due or 1e300, None
  asks_on()
  if view.talk.had and me.now < view.since + 0.1 and any(had.get("way") and "came" not in had for had in asked_): return again(view.since + 0.1 - me.now)  # what comes a moment later would push the page
  view.shown = view.since
  return tree
