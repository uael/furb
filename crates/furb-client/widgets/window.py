"""window: what a person sees of furb, in Python that he and a kit can change while it is open.

The page is made from facts: what the daemon says of each session, and what he folded or typed. A kit changes a named part of it by these doors:
  @draws("foot")        def f(below, *x) gives what stands there, and below() is what stands there without it
  @press("word")        does what a press on a thing does whose `on` begins with that word. tip= is what the foot tells of it, and acts=True is for one that sends, stops or answers
  @key("ctrl+f")        a key of the page, for all that the view with the keys does not take
  @command              def name(words) is /name
  @menu("issue")        def f(rest) gives what the right button offers on a thing whose `on` begins with that word, each as [its words, what it does]
  @completes("issue")   def f(word) gives what an argument of that kind can be, each as [name, what it is]
  @on("row")            hears each event of that kind
  class Mine(Sheet)     a view that can have the keys: a list in the place of the talk. Page scrolls one text, and View stands over the input
A fault of a kit shows as one line, and what stood below it stands in. This file holds the nodes, the doors, the sessions and the frame, and draws
nothing itself. A kit sees its names alone."""
import ast, base64, bisect, collections, difflib, functools, inspect, itertools, json, math, posixpath, re, sys, time, traceback, types, unicodedata

me = types.SimpleNamespace(heard=0.0, who="", at="", far=False, may="command", people=[], broken={}, home="", root="", folder="", offset=0, id="", opens="", begins=None, width=80, wide=80, height=24, room=18, now=0.0, due=None, linked=False, why="", since=0.0, began=0.0,
  near=0.0, touched=0.0, spent=0, pace=0.0, drawn=0.0, saved=0.0, told=0.0, focused=True, paper="#16161c", cell=None, parts=False, releases=False, count=0, late=None, seq=0, did=0.0, dirty=False, acting=False, turned=3, rests="", rows=[0], skip=0, hits=0, laid={}, theme=None,
  status=None, back="", asked="", barred="", accounts=[], settings=[], wrong=[], unkept="", kits={}, notes={}, newer="", tries="", own="", marks=False, held=0.0, waits=None, off={}, bare=0.0, drawing="")
out, made, doors, notices = [], [], {}, []
own_kits = {}  # the window.py of each kit that came with this window
loading, files = "furb", {"furb"}  # whose code is read now, and the names of the code that a fault can name

def keeping(most):
  """As functools.lru_cache, for what is made of a text. That takes some hundred times its room, so the bound is on the letters."""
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
  """A text with ~ for the home of the machine of the session. A list [text, style] is drawn as it was written, as code is."""
  return at_home(me.home).sub("~", said) if me.home and me.home in said else said
TEMPS = re.compile(r"(?<![\w.~}/-])(?:(?:/private)?(?:/tmp/|/var/folders/\w+/[\w+]+/T/)(?:tmp[\w.]+/)?|[~\w./-]*/sessions/\w+/tmp/(?:[\w.-]+/)?)(?=\w)")
def rooted(): return posixpath.normpath(str(view.talk.state.get("folder") or me.folder))  # the folder of the session
def stands_off():
  """Where the agent stands while that is another place than the folder of its session: whole and with no `..`. Else nothing."""
  at = str(view.talk.state.get("cwd") or "")
  at = posixpath.normpath(posixpath.join(rooted(), me.home + at[1:] if at[:1] == "~" else at))
  return at if at != rooted() else ""
def whole_path(path, *at): return posixpath.normpath(posixpath.join(*at, me.home + path[1:] if path[:2] == "~/" else path))
def opened(what):
  """What a press opens: an address as it is, and a file by its whole path, from where the agent stands and with no line behind it."""
  if re.match(r"(?!file:)[a-z][\w+.-]+:(?!\d)", what): return what
  path = re.sub(r"(:\d+)+(-\d+)?$|#L\d+.*$", "", what.removeprefix("file://"))
  return whole_path(path, stands_off() or rooted())
def inside(path):
  return homed(str(path)).removeprefix(homed(rooted()).rstrip("/") + "/").removeprefix("./")
def file_of(b):
  """The whole path of what a call read or changed: its agent can stand in a folder below, so one file has several short names."""
  path, at = b.what, (b.words[2:3] if b.kind == "write" else b.words[1:2]) or [""]
  if "://" in path: return path
  return whole_path(path, rooted(), str(at[0] or "")) + "/" * (path[-1:] == "/")
def untemp(said): return TEMPS.sub("", said) if "/tmp/" in said or "/T/" in said else said  # a file is named by what it is
def pieces(x):
  """A text, a (text, style), a (text, style, on) that takes a press, or a list of them, as the pieces of one paragraph."""
  if x is None: return []
  if isinstance(x, str): return [[homed(x), ""]]
  if isinstance(x, tuple): return [[homed(x[0]), *x[1:]]]
  made = []
  for y in x:
    if type(y) is str: made.append([homed(y), ""])
    elif type(y) is tuple: made.append([homed(y[0]), *y[1:]])
    elif type(y) is list and len(y) in (2, 3) and all(isinstance(z, str) for z in y): made.append(y)
    else: made += pieces(y)
  return made
SPIN = "⣇⡏⠟⠻⢹⣸⣴⣦"
def spin():
  """The sign in the place of a line number while that line runs. The window turns it by itself wherever its look says `turns`."""
  each_second()
  return SPIN[0]
def mix(one, two, share):
  """A color between two others, so each shade follows the paper of the terminal."""
  a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (one, two))
  return "#" + "".join(f"{round(x + (y - x) * share):02x}" for x, y in zip(a, b))
def shine(word, look_="ember"):
  """A word that says what goes on, with the light of the page over it. The window draws it by itself, thirty times a second, and leads it from one such word to the next."""
  each_second()
  return [(word, f"{look_} glow")]
def spaced(*x): return [("  ", ""), *x]
def waits_for(name): me.late = [me.now, (name, "")]
def looks_for(said_):
  """That furb looks for something, and which of his keys wait for it."""
  keys_ = [said or f" {keyed(name)} " for name, said in me.late[1:]] if me.late and me.now - me.late[0] > 0.3 else []
  return [*shine("looking for", "dim"), (f" {said_}", ""), (f", then{''.join(keys_)}" * bool(keys_), "dim")]
def text(*x, lead=None, right=None, rest=None, **o):
  """A paragraph. lead stands before its first row and indents the others, right stands at the right end of the first,
  rest=("─", style) fills what is free before it, cut=True keeps one row, on="name" takes a click."""
  if lead: o["lead"] = pieces(lead)
  if right: o["right"] = pieces(right)
  if rest: o["rest"] = pieces(rest)
  return ["t", o, pieces(list(x))]
def nodes(xs): return [text(x) if isinstance(x, (str, tuple)) else x for x in xs if x is not None and x is not False]
def column(*x, **o): return ["c", o, nodes(x)]
def row(*x, **o):
  """Widgets side by side: one with w=20 is that wide, one with grow=True takes the rest, as also in a column."""
  return ["r", o, nodes(x)]
INSET = {"left": 2, "inset": 2}
BARE = {**INSET, "edge": "none"}
def box(x, title=None, foot=None, edge="round", style="", pad=0, **o):
  """A frame around a widget: edge is round, bar, level or none, and pad is the air inside of all but the first. The rows of a level one with pad=1 go from edge to edge."""
  if me.parts: return ["b", {**o, "edge": edge, "ink": style, "title": pieces(title or []), "foot": pieces(foot or [])}, *nodes([x])]
  side = lambda sign, on="": [[sign, style + on + " aside"]]  # ▕ touches the plate, where ┃ lets the page show between
  if edge == "bar": return ["b", dict(o, before=side("▕", " on:none" * ("fill" in o)) + side(" "), after=side(" " * pad)), *nodes([x])]
  if edge != "round": return ["b", {**o, "before": [[" ", "on:none aside"], *side(" " * (pad - 1))] if edge == "level" else side(" " * pad), "after": side(" " * pad * (edge != "level" or pad > 1))}, *nodes([x])]
  rule = lambda start, said, end: text(*pieces(said), lead=(start, style), right=(end, style), rest=("─", style), cut=True)
  return column(rule("╭─", title, "╮"), ["b", {"before": side("│ "), "after": side(" │")}, *nodes([x])], rule("╰─", foot, "╯"), **o)
def aired(x, fill, **o):
  """A box on a paper of its own, with half a row of it above and below, and a whole one beside a bar: no line is half a row high."""
  if me.parts: return box(x, fill=fill, **o)
  ink = (fill[3:] if fill[:3] == "on:" else fill + "-air") + " aside"
  air = lambda sign: row(*[text((" ", "on:none"), w=1)] * (o.get("edge") == "level"), text(rest=(sign, ink)))
  if o.get("edge") == "bar": return box(column("", x, ""), fill=fill, **o)
  return column(air("▄"), box(x, fill=fill, **o), air("▀"), **{k: o[k] for k in ("w", "grow") if k in o})  # a row measures this one
def edge():
  """How far the page stands from each side: two columns, and more where the window is wider than any page."""
  if me.parts: return 0
  return max(2 if me.width >= 50 else 0, (me.width - 160) // 2)
def within(): return me.width - 2 * edge()  # what a row has between them
def paged(x, **o):
  """A widget between the two sides of the page. The room brings its own sides, and any other place of the screen has them."""
  return x and box(x, edge="none", left=edge(), inset=edge(), **o)
def parted(**o): return text(rest=("─", "line"), **o)  # a thin line across
def behind(x): return [x[0], {**x[1], "fill": f"{x[1].get('fill', '')} dimmed".strip()}, *x[2:]] if x else x  # a part of the screen as it stands behind a list
def plate(x, fill="quiet", soft=True, **o):
  """A widget on a paper of its own, as a message or a program stands on one."""
  return (aired if soft else box)(x, **{"edge": "none" if fill == "float" else "level", "pad": 2, "fill": fill, **o})  # level: its paper begins where that of a box with a bar does
WIDE = re.compile("[\u1100-\u115f\u2e80-\ua4cf\uac00-\ud7a3\uf900-\ufaff\ufe30-\ufe6f\uff00-\uff60\uffe0-\uffe6\U0001f300-\U0001faff]")  # the signs that take two columns
def measured(cell): return sum(len(p[0]) + len(WIDE.findall(p[0])) for p in cell)  # how wide these pieces stand in one row
def tall(x, wide):
  """About how many rows a widget takes at that width."""
  match x:
    case ["t", o, cell]: return 1 if o.get("cut") else 1 + max(0, measured(cell) + measured(o.get("lead") or []) - 1) // max(1, wide)
    case ["c", _, those]: return sum(tall(y, wide) for y in those)
    case ["r", _, those]: return max((tall(y, wide) for y in those), default=0)
    case ["b", _, y]: return tall(y, wide - 4)
  return 1
def table(rows, ends=()):
  """Rows of cells, each a list of pieces, the first row as the head. What a column cannot hold goes on below. ends: "right" or "middle"."""
  if me.parts: return ["table", {"ends": [*ends]}, rows]
  wide = [max(1, *map(measured, cells)) + 2 for cells in zip(*rows)]; rule = row(parted(w=sum(wide) - 2))
  head, *rest = [row(*[text(*([p[0], p[1] + " bold" * (n == 0), *p[2:]] for p in cell), w=w, inset=2, end=end) for cell, w, end in zip(cells, wide, [*ends, *[""] * len(wide)])]) for n, cells in enumerate(rows)]
  return column(head, *([y for x in rest for y in (rule, x)] if sum(wide) > 66 else [rule, *rest]))  # long cells wrap
def numbered(n, on_): return (f"{'›' if on_ else ' '} {n + 1}  ", "bold warn" if on_ else "dim")  # the key of a choice
def hasty(q):
  """Whether a press or a key of now was meant for what stood there before this question came."""
  said = bool(state("draft").text)
  at, _ = had = came.setdefault(q.key, [me.now, said])
  had[1] = had[1] and said
  return me.now - at < 0.7
def has_keys(q): return q.talk.id == view.id or q.key == choice.up
def takes_keys(key_):
  """A question of another session is answered here from now on, until esc puts it back. What he had begun to write stays a message."""
  if key_ != choice.up and not key_.startswith(f"{view.id} "): choice.up, came.setdefault(key_, [0, False])[1] = key_, bool(state("draft").text)
def an_order(said): return re.match(r"/([\w:-]+)(\s|$)", said)  # and no path, which can be an answer
def his_own(q): return choice.of == q.key and choice.at == -2  # he turned to his own words, until he lights an answer
def he_lit(q):
  """Whether an answer is lit by an act of his, so what he writes goes with it. Where nobody can undo it his words are an answer of their own, since a program acts on the other one first."""
  return choice.of == q.key and choice.by is not None and not q.form.get("final") and not came.get(q.key, [0, False])[1] and bool(choice.marks if is_many(q) else choice.at >= 0)
def goes_along(q): return state("draft").text if he_lit(q) and not ways_named(q, state("draft").text) else ""
def gives(q):
  """What enter does while this question waits: "answer" gives the lit one, "words" what he wrote, and with all else it stays open."""
  return show("aims", q)[0]
def takes_words(q):
  """Whether what he writes answers it with no press on its line for that. Under a card of another session his words are for the one in view."""
  return not picks(q) or q.talk.id == view.id
def is_many(q): return q.form.get("kind") == "many"
def labelled(o): return str(o.get("label") or told(o["value"]))
def picks(q): return [{"value": True, "label": "yes"}, {"value": False, "label": "no"}] if q.form.get("kind") == "yes" else q.form.get("options") or []
NTH = "first", "second", "third", "fourth", "fifth", "sixth"
def ways_named(q, said):
  """The answers that some words name, each by its number or its own words, with commas between them where several count. When one of them names none, no one is."""
  of = lambda each: next((n for n, o in enumerate(picks(q)) if each.strip().lower() in (str(n + 1), str(o["value"]).lower(), str(o.get("label", "")).lower(), *[f"{the}{nth}{one}" for nth in NTH[n:n + 1] for the in ("", "the ") for one in ("", " one")])), -1)
  got = [*map(of, said.split(","))] if is_many(q) else [of(said) if of(said) >= 0 else of({"y": "yes", "n": "no", "ok": "yes"}.get(said.strip().lower(), said))]
  return [] if -1 in got else got
def named_by(q):
  """Those that his draft names, but not once he lit one himself after its last letter."""
  said = state("draft").text
  return ways_named(q, said) if said.strip() and not his_own(q) and (choice.of, choice.by) != (q.key, said) else []
def stands_at(q):
  """The answer that enter gives, or -1 where he has to choose it himself, since nobody can undo it."""
  if choice.of != q.key: choice.of, choice.at, choice.marks, choice.by = q.key, -1 if q.form.get("final") else 0, [], None
  return (named_by(q) or [choice.at])[0]
def those_marked(q): return named_by(q) or (choice.marks if choice.of == q.key else [])
def could_answer(q):
  """Whether his draft can answer this question of another session, though it goes to the one in view as it stands."""
  draft = state("draft")
  return bool(draft.text.strip()) and draft.text[0] != "/" and not draft.python and not has_keys(q) and bool(q.form.get("free") or not picks(q))
def own_words(q, n, on_=False):
  said, look_ = ("Your own answer", "bold") if on_ else ("Answer with what you wrote", "accent") if could_answer(q) else ("Type your own answer", "faint")
  return text((said, look_), lead=numbered(n, on_), fill="mark" if on_ else "fill", on=f"ownwords {q.key}") if q.form.get("free") else None
def no_way_back(q): return text((q.form["final"], "warn"), lead=icon("notice", "warn")) if q.form.get("final") else None  # why nobody can undo what he takes here
def for_itself(a): return a.kind == "run" and not a.did and bool(re.fullmatch(r"await kits\[.*\]\(.*\)", a.code.strip()))  # what a kit runs for itself, by a verb that only its own files name
def middle(x="", **o): return column(middle(), row(middle(), x, middle()), middle(), grow=True, **o) if x else column(grow=True)
def feed(items, skip=0, **o):
  """Named widgets, one under the other, of which the end is seen. Only this hides rows of a list, and skip says how many of the end."""
  return ["f", {**o, "skip": skip}, items]
ICONS = {n: (glyph, ink) for n, glyph, ink in (one.replace("_", " ").split(":") for one in """failed:✗:bad stopped:■:dim stuck:■:warn
  stop:■:faint asks:?:warn paused:‖:warn done:✓:dim todo:□: unread:◆:accent pinned:▴:faint new:●: notice:●: ticked:[✓]:accent unticked:[_]:dim picked:◉:accent
  unpicked:○:dim folded:▸:faint open:▾:faint rises:▴:accent falls:▾:accent back:←:dim next:→:dim more:↓:faint came:└:faint gave:→:faint
  swaps:↔:faint drop:✕:faint close:×:dim swatch:■: file:≡:call folder:◧:number agent:◇:keyword person:◉:you star:✶:faint""".split())}
def places_of(so, name):
  """Where his letters stand in a name that they found: side by side as far back as can be, else each as far back as it can."""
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
  """What has a name, as each place shows it: the sign and the ink of its sort, the folders before it dim, and the letters by which he seeks it lit."""
  return [icon(sort)] * sign + lettered(name, low, ICONS[sort][1] + " bold" * lit)
def icon(name, ink=None):
  """A sign by what it says, as icon("failed"). Its name in the style lets each client draw its own. " open" has its blank before it."""
  glyph, of = ICONS[name.strip()]
  return f" {glyph}" if name[0] == " " else f"{glyph} ", f"{of if ink is None else ink} aside icon-{name.strip()}"
sure = types.SimpleNamespace(of="", until=0.0)
def is_sure(of):
  """Whether this press on what nobody can take back is the second one within some seconds. The first one asks."""
  second = sure.of == of and sure.until > me.now
  sure.of, sure.until = "" if second else of, me.now + 4
  return second
def stopping(on, what, word="stop"):
  """The press that stops something. After the first one it asks in its place, and names what would end."""
  if sure.of != on or not before(sure.until): return [("  ", "", on), (*icon("stop"), on), (word, "faint", on)]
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
  """A path in so many columns: what is cut is its front, between two folders, so the name of the file stays."""
  kept = path[1 - max(most, 2):]
  return path if len(path) <= most else "…" + kept[max(0, kept.find("/", 0, -1)):]
def short(value, most=200):
  whole = str(value)
  line = " ".join(whole[:most * 20].split())  # a long text is cut first, since each frame asks
  return line if len(line) <= most and len(whole) <= most * 20 else line[:most - 1] + "…"
def phrase(about):
  """What a command or a skill is for, in a list: its first few words, and of a skill all but those with which each begins."""
  if m := re.match(r"Use (?:when|before)(?: you)? (.)(.*)", about.replace("**", ""), re.S): return m[1].upper() + m[2]
  return re.split(r"[,:.;] ", about)[0]
def unmarked(said):
  """A part of a text for one row, with no signs of its Markdown."""
  return re.sub(r"(?m)^\s*(?:#{1,6}\s+|(?:```|~~~).*$|>\s?)+|!?\[([^\]\n]+)\]\([^)\n]*\)|[`*]+", lambda m: m[1] or "", said)
def plain(value):  # nothing that steers a terminal stays, and of a line that was written over, as a progress bar, its last state
  if "\x1b" in value: value = re.sub(r"\x1b(\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(\x07|\x1b\\)|.)", "", value)
  return re.sub(r"(?m)^[^\n]*\r(?=[^\r\n])|\r+$", "", value.replace("\r\n", "\n")) if "\r" in value else value

# Words, code and images.

INLINE = re.compile(r"\\(?P<sign>[!-/:-@\[-`{-~])|(?P<ticks>`+)(?!`)(?P<code>[^\n]+?)(?<!`)(?P=ticks)(?!`)"
  r"|(?P<two>\*\*|(?P<low>(?<![\w/.])__))(?=\*?[^\s*])(?P<bold>(?:`[^`\n]+`|(?(low)(?!__))[^`\n])+?)(?<=\S)(?P=two)(?!\*)(?:(?<=\*)|(?!\w|\.\w|\())"
  r"|(?P<one>(?<![\w*])\*|(?<![\w/.])_)(?=[^\s*_])(?P<italic>(?:`[^`\n]+`|(?!(?P=one))[^`\n])+)(?<=\S)(?P=one)(?!\w)"
  r"|~~(?=\S)(?P<strike>.+?)~~|\[\^(?P<note>\w+)\]|!?\[(?P<label>(?:`[^`\n]+`|\\.|\[[^\[\]\n]*\]|[^\[\]\\`\n])+)\]"
  r"\(<?(?P<link>(?:[^\s()<>]|\([^\s()]*\))+)>?(?:\s+[\"'][^\n)]*)?\)|<?(?P<bare>https?://[^\s<>\]|`]+?)(?:>|(?=[.,;:!?*_'\"…)]*(?:[\s<>\]|`]|$)))")
RAISED = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
def inline(line, base="", on=None):  # what stands in bold, leaning and struck words and in the name of a link is read the same way
  made, at = [], 0
  for m in INLINE.finditer(line):
    how, said = m.lastgroup, m[m.lastgroup]
    ink = base if how == "sign" else f"{base} { {'note': 'faint', 'bare': 'link'}.get(how, how)}".strip()
    made.append([homed(line[at:m.start()]), base, on]); at = m.end()
    if how in ("bold", "italic", "strike"): made += inline(said, ink, on)
    elif how == "link": made += inline(m["label"], ink, f"link {said}")
    else:
      said = said.translate(RAISED) if how == "note" else re.sub(r"^ (.*\S.*) $", r"\1", said)
      file = how == "code" and re.fullmatch(r"(?!\d)[\w./-]*\w\.(\w{1,6})(:\d+)?", said)
      file = file and ("/" in said or file[1] in FILES)  # `me.cwd` is code
      name = how == "code" and re.fullmatch(r"(?=\d*[a-f])(?=[a-f]*\d)[0-9a-f]{7,40}|(?:bash|read|write|files|ask|reply)\d+", said)
      made.append([homed(said), ink, on or (f"link {said}" if how == "bare" else f"file {said}" if file else f"clip {said}" if name else None)])
  return [p if p[-1] else p[:2] for p in [*made, [homed(line[at:]), base, on]] if p[0]]
TRIPLED = r"\"\"\"[\s\S]*?(?:\"\"\"|\Z)|\'\'\'[\s\S]*?(?:\'\'\'|\Z)|"
SLASHED, QUOTED = r"//[^\n]*|/\*[\s\S]*?(?:\*/|\Z)", r"\"(?:\\.|[^\"\\\n])*\"?|'(?:\\.|[^'\\\n])*'?"
GRAMMARS = {
  "python": (r"#[^\n]*", r"[rbf]{0,2}(?:" + TRIPLED + QUOTED + ")", "", "and as assert async await break case class continue def del elif else except finally for from if import in is lambda match not or pass raise return try while with yield None True False"),
  "rust": (r"//[^\n]*|/\*", r"\b(?:b|c)?r(?P<hashes>#*)\"[\s\S]*?(?:\"(?P=hashes)|\Z)|(?:\b[bc])?\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)|(?:\bb)?'(?:\\(?:u\{\w+\}|x\w\w|.)|[^\\'\n])'", r"'\w+|r#\w+", "as async await break const continue crate dyn else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while"),
  "script": (SLASHED, QUOTED + r"|`(?:\\[\s\S]|[^`\\])*(?:`|\Z)|(?<=[=(,:\[!&|?{};])[ \t]*/(?![/*])(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\n\[])+/[a-z]*", "", "abstract as async await break case catch class const continue debugger declare default delete do else enum export extends false finally for from function get if implements import in infer instanceof interface is keyof let namespace new null of private protected public readonly return satisfies set static super switch this throw true try type typeof undefined var void while with yield"),
  "zig": (r"//[^\n]*", r"\\\\[^\n]*|" + QUOTED, "", "align and anyerror anyframe anytype asm async await break callconv catch comptime const continue defer else enum errdefer error export extern false fn for if inline noalias null opaque or orelse packed pub resume return struct suspend switch test threadlocal true try undefined union unreachable usingnamespace var volatile while"),
  "toml": (r"#[^\n]*", TRIPLED + r"\"(?:\\.|[^\"\\\n])*\"?|'[^'\n]*'?", "", "true false inf nan"),
  "shell": (r"(?<![^\s;|&()])#[^\n]*", r"<<-?[ \t]*(?P<mark>['\"]?)(?P<end>\w+)(?P=mark)[\s\S]*?(?:\n[ \t]*(?P=end)\b|\Z)|\$?'[^']*(?:'|\Z)|\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)", r"\\.|\$\{?[\w#@*?!-]+", "case do done elif else esac exec exit export fi for function if in local readonly return select set shift then trap unset until while"),
  "json": (SLASHED, r"\"(?:\\.|[^\"\\\n])*\"?", "", "true false null"),
  "yaml": (r"(?<!\S)#[^\n]*", r"(?<=[\s\[{,(])(?:\"(?:\\[\s\S]|[^\"\\])*(?:\"|\Z)|'[^']*(?:'|\Z))", "", "true false null yes no on off"),
  "markdown": (r"<!--[\s\S]*?(?:-->|\Z)", r"^[ \t]*(?P<fence>```+|~~~+)[\s\S]*?(?:^[ \t]*(?P=fence)[ \t]*$|\Z)|`[^`\n]+`", "", ""),
  "go": (SLASHED, QUOTED + r"|`[^`]*(?:`|\Z)", "", "break case chan const continue default defer else fallthrough false for func go goto if import interface iota map nil package range return select struct switch true type var"),
  "c": (SLASHED, QUOTED, "", "auto bool break case catch char class const constexpr continue default delete do double else enum explicit extern false final float for friend if inline int long namespace new noexcept nullptr operator override private protected public register return short signed sizeof static struct super switch template this throw true try typedef typename union unsigned using var virtual void volatile while package import extends implements interface abstract boolean byte null instanceof throws synchronized"),
  "swift": (r"//[^\n]*|/\*", r"\"\"\"[\s\S]*?(?:\"\"\"|\Z)|\"(?:\\.|[^\"\\\n])*\"?", "", "as async await break case catch class continue default defer deinit do else enum extension false fileprivate final for func guard if import in init inout internal is let mutating nil open override private protocol public repeat return self Self static struct subscript super switch throw throws true try var weak where while fun object when val"),
  "ruby": (r"#[^\n]*", QUOTED, r":\w+", "alias and begin break case class def do else elsif end ensure false for if in module next nil not or redo rescue retry return self super then true undef unless until when while yield"),
  "lua": (r"--\[(?P<long>=*)\[[\s\S]*?(?:\](?P=long)\]|\Z)|--[^\n]*", r"\[(?P<deep>=*)\[[\s\S]*?(?:\](?P=deep)\]|\Z)|" + QUOTED, "", "and break do else elseif end false for function goto if in local nil not or repeat return then true until while"),
  "css": (r"/\*[\s\S]*?(?:\*/|\Z)", QUOTED, r"#\w+", ""),
}
LANGUAGES = {ending: lang for lang, endings in {"python": "py pyi python python3", "diff": "diff patch", "rust": "rs rust", "script": "js jsx mjs cjs ts tsx mts cts javascript typescript", "zig": "zig zon", "toml": "toml", "shell": "sh bash zsh shell console", "json": "json jsonc json5", "yaml": "yaml yml", "markdown": "md markdown mdx",
  "go": "go golang", "c": "c h cc cpp cxx hh hpp java cs", "swift": "swift kt kts kotlin", "ruby": "rb ruby", "lua": "lua", "css": "css scss less"}.items() for ending in endings.split()}
FILES = {*LANGUAGES, *"txt jsonl sql log lock csv html pdf env png jpg jpeg gif webp".split()}  # endings by which a bare name is a file
@functools.lru_cache(20)
def grammar(lang):
  comment, string, other, words_ = GRAMMARS[lang]
  heads = r"^#{1,6}[ \t][^\n]*" if lang == "markdown" else r"^[ \t]*\[[^\n\]]*\]+(?=[ \t]*(?:#|$))" if lang == "toml" else rf"\b(?:{'|'.join(words_.split())})\b" if words_ else r"(?!)"
  number, call = (r"(?!)", r"(?!)") if lang == "markdown" else (r"\b\d[\w.]*", r"[\w.-]+(?=:(?:\s|$))" if lang == "yaml" else r"\w+(?=\()" + r"|\w+!(?=[(\[{ ])" * (lang == "rust"))
  return re.compile(rf"(?P<faint>{comment})|(?P<string>{string})|(?P<plain>{other or '(?!)'})|(?P<keyword>{heads})|(?P<number>{number})|(?P<call>{call})", re.M)
@keeping(200_000)
def code(said, lang=""):
  """The pieces of a text in the colors of its language, by the ending of a file or the word of a fence. Give it all lines at once."""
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
READS = 160  # the most columns of a line of words: those of the page, since a person refused a narrower column of words beside free space
def changed(code):
  """The lines of a diff, each in the color of what it does."""
  return [[l, {"+": "good", "-": "bad", "@": "faint"}.get(l[:1], "")] for l in code.splitlines(True)]
FUSED = {chr(int(whole.split()[1], 16)) for n in range(0x2000) if (whole := unicodedata.decomposition(chr(n)))[:1] not in ("", "<") and " " in whole}  # the marks that stand within a letter
MARKS = [one for one in map(chr, range(0x305, 0x744)) if unicodedata.combining(one) == 230 and not unicodedata.decomposition(one) and one not in FUSED]  # the number of a row or a column of an image, as a terminal reads it: each mark over a letter that never becomes a part of it
shots, painted = {}, {}  # what came of each path, and when each image that the terminal holds was drawn last
alike = types.SimpleNamespace(high=0)  # the rows that an image has at most while several are compared
def picture(path, name="", wide=0, deep=0):
  """A PNG of the machine of the session as the terminal draws it, over its name, which opens it. Until it came the name stands alone."""
  if made := show("picture", path, name, wide): return made  # what a kit draws there, such as a film
  shot = shots.setdefault(path, types.SimpleNamespace(asked=0, sha="", bytes="", size=None, why=""))
  sees_ = me.linked and me.cell
  if sees_ and me.now - shot.asked > 10:
    if shot.asked and not (shot.size or shot.why): shot.why = "has not come yet"
    shot.asked = me.now; send("bytes", then=lambda got, why: arrives(shot, (got or {}).get("data") or "", (got or {}).get("sha", ""), why), path=path, known=shot.sha)
  if sees_ and not shot.size: again(10.1 - me.now + shot.asked)  # nothing else may draw until then, and one that comes later takes its place by itself
  said = text((name or untemp(path), "link", f"file {path}"), (f"  {shot.why or 'loading the image' * bool(sees_ and not shot.size)}", "faint"))
  if me.parts and shot.size: return ["i", {"on": f"file {path}", "size": shot.size}, name or untemp(path), shot.sha]
  if not me.cell or not shot.size: return said
  (across, down), (x, y) = shot.size, me.cell
  wide, high = min(wide or READS, within() - 6, len(MARKS)), min(alike.high or max(4, me.height // 3 - 2), len(MARKS))
  part = min(1, wide * x / across, high * y / down)
  wide, high = max(1, min(wide, round(across * part / x))), max(1, min(high, round(down * part / y)))
  number = int(shot.sha[:6], 16) ^ (wide << 7 | high) or 1  # one that has another size there is another image to the terminal
  if number not in painted: do("act", {"image": [number, wide, high, shot.bytes, "".join(MARKS[:max(wide, high)])]})
  painted[number] = me.now
  return column(*[text((row, f"#{number:06x} aside", f"file {path}"), cut=True) for row in seats(wide, high)], said)
@functools.lru_cache(50)
def seats(wide, high): return ["".join("\U0010eeee" + MARKS[y] + MARKS[x] for x in range(wide)) for y in range(high)]
def arrives(shot, data="", sha="", why=""):
  """What the session gave of an image. What stands on the screen stays, also when its file is gone."""
  if why or not data: shot.why = "" if shot.size else why or "has nothing in it"
  else:
    head = base64.b64decode(data[:32])
    size = [int.from_bytes(head[n:n + 4], "big") for n in (16, 20)]  # one that was cut before its size has none
    shot.sha, shot.bytes, shot.size, shot.why = (sha, data, size, "") if head[:4] == b"\x89PNG" and all(size) else (sha, "", None, "is no PNG, so it opens beside this window")
held_for = types.SimpleNamespace(images=60)  # seconds without being seen, from which on the terminal need not hold an image
def forgets():
  """Let go of what nobody saw for a minute, in the terminal and here."""
  for n in [n for n, at in painted.items() if me.now - at > held_for.images]: del painted[n]; do("act", {"image": [n, 0, 0, "", ""]})
  if not painted and not me.parts: shots.clear()
def by_line(said):  # of a text that was colored as one, since a line inside of a long string says nothing of that by itself
  made = [[]]
  for part_, *look_ in said:
    first, *rest = part_.split("\n")
    made[-1].append([first, *look_]); made += [[[one, *look_]] for one in rest]
  return [[p for p in line if p[0]] for line in made]
@keeping(200_000)
def fenced(said, name, first=1, wide=0):  # a line that is too long goes on below its own indent, and the name stands where the first line leaves room
  made, rows = [], by_line(code(said, name)); high = len(rows) > 1 and name.lower() in LANGUAGES and len(str(first + len(rows) - 1))
  for n, line in enumerate(rows, first):
    if pad := re.match(" {0,24}", line[0][0] if line else "")[0]: line[0][0] = line[0][0][len(pad):]
    lead = [(f"{n:>{high or 1}}  ", "faint aside")] * bool(high) + [(pad, "")]
    label = n == first and name and (not wide or measured([*lead, *line]) + 2 + len(name) <= wide)
    made.append(text(*line, lead=lead, mono=True, right=(f"  {name}", "faint aside") if label else None))
  return column(*made)
def markdown(said, wide=0, base="", deep=0):
  """A text as people and models write it. A row that is ![name](shot.png) shows that image, and a press opens what stands in <details>."""
  if deep > 8: return text(("nested too deep to show", "faint"))
  made, late = marked(said, base), {"picture": picture, "part": part, "quote": quoted, "drawn": by_kit}
  return [*made[:2], [late[x[0]](*x[1:], wide, deep + 1) if x[0] in late else x for x in beside_(made[2], wide or within() - 6)]] if "![" in said or ">" in said or "```" in said or "~~~" in said or "|" in said else made
def by_kit(name, said, below, above, more, wide, deep):  # a kit draws a fence of its name, and "rows" is each table. All words are given
  if made := show(f"fence {name}", said, wide): return column(*[""] * above, made, *[""] * more)
  return below if name == "rows" else aired(fenced(said, name, below, (wide or within() - 6) - 4), "quiet", edge="none", pad=2)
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
  return column(row_, box(markdown(body, wide, "", deep), **BARE)) if open_ else row_
def quoted(head, hue, body, wide=0, deep=0):  # a note has a head and its hue. Each level has a bar of its own
  inside = column(*[text((head, f"bold {hue}".strip()))] * bool(head), markdown(body, wide, "" if head else "dim", deep))
  if me.parts: return box(inside, edge="quote", style=hue)
  return ["b", {"before": [["▎ ", (hue or ("dim" if head else "faint")) + " aside"]]}, inside]
REFERS = re.compile(r"^ {0,3}\[([^\]^\n]+)\]:[ \t]+<?(\S+?)>?(?:[ \t]+[\"'(].*)?(?:\n|\Z)", re.M)
LINKS = re.compile(r"(^[ >]*(```+|~~~+)[\s\S]*?(?:^[ >]*\2|\Z)|`[^`\n]+`)|(?:^ {0,3}\[[^\]^\n]+\]:[ \t]+\S+(?:[ \t]+[\"'(].*)?(?:\n|\Z))+\n*|\[([^\[\]\n]+)\](?:\[([^\[\]\n]*)\])?(?![\[(:])", re.M)  # code stays as it is
@keeping(200_000)  # each frame shows each text again, and nearly all of them stand as they stood
def marked(said, base=""):
  if refs := dict(REFERS.findall(said)):  # a link whose address stands in a line of its own
    said = LINKS.sub(lambda m: m[0] if m[1] else "\n" * (m.string[max(m.start() - 2, 0):m.start()] not in ("", "\n\n")) if not m[3] else f"[{m[3]}]({refs[m[4] or m[3]]})" if (m[4] or m[3]) in refs else m[0], said)
  made, lines = [], said.rstrip().expandtabs(4).split("\n")
  while lines:
    line = lines.pop(0)
    if m := re.match(r"(\s*)(```+|~~~+)\s*(\w*)(?: (\d+)$)?", line):
      inner = []
      while lines and not lines[0].strip().startswith(m[2]): inner.append(re.sub(rf"^ {{0,{len(m[1])}}}", "", lines.pop(0)))
      if lines: lines.pop(0)
      while made and made[-1][0] == "t" and not made[-1][2]: made.pop()  # the plate brings its own air
      while lines and not lines[0].strip(): lines.pop(0)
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
    elif m := re.match(r"(#{1,6})\s+(.*)", line): made.append(text(*inline(m[2], f"{base} bold{' large' if len(m[1]) < 3 else ' dim'}".strip()), *[" "] * (len(m[1]) < 2), rest=("─", "line aside") if len(m[1]) < 2 else None))  # three levels, told apart in grey too
    elif m := re.match(r"\s*\[\^(\w+)\]:\s+(.*)", line): made.append(text(*inline(m[2], "dim"), lead=(m[1].translate(RAISED) + " ", "faint"), measure=READS))
    elif re.match(r"\s*>", line):
      body = [line]
      while lines and re.match(r"\s*>", lines[0]): body.append(lines.pop(0))
      head, *rest = body = [re.sub(r"^\s*> ?", "", one) for one in body]
      kind = "".join(re.findall(r"^\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$", head))
      made.append(["quote", kind.capitalize(), {"WARNING": "warn", "CAUTION": "bad"}.get(kind, ""), "\n".join(rest if kind else body)])
    elif m := re.match(r"(\s*)([-*+]|\d+[.)])\s+(?:\[([ xX])\]\s+)?(.*)", line): made.append(text(*inline(m[4], base), lead=[(m[1], ""), icon("todo" if m[3] == " " else "done")] if m[3] else (m[1] + ("•" if m[2] in "-*+" else m[2]) + " ", "dim"), measure=READS))
    elif re.match(r"\s*\|.*\|\s*$", line):
      rows = [line]
      while lines and re.match(r"\s*\|.*\|\s*$", lines[0]): rows.append(lines.pop(0))
      raw = "\n".join(rows)
      rows = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", r.strip().strip("|"))] for r in rows]
      ends = [("middle" if c[0] == ":" else "right") if c[-1:] == ":" else "" for c in rows[1]] if rows[1:] and all(re.fullmatch(":?-+:?", c) for c in rows[1]) else []
      rows = [r for r in rows if not all(re.fullmatch(":?-*:?", c) for c in r)]
      wide = max(map(len, rows)) if rows else 0
      if rows: made.append(["drawn", "rows", raw, table([[inline(c, base) for c in r + [""] * (wide - len(r))] for r in rows], ends), 0, 0])
    elif re.match(r"\s*([-*_])(\s*\1){2,}\s*$", line): made.append(parted())
    else: made.append(text(*inline(line, base), measure=READS))
  return column(*made)

# The doors of a kit.

def bring(sort, *names, **more):
  """What each door does: it keeps a function by its sort and its name, for as long as the kit stands."""
  def put(f):
    made.extend((loading, sort, name, f, more) for name in names)
    return f
  return put
def draws(*names): return bring("draws", *names)
def press(*names, tip="", acts=False): return bring("press", *names, tip=tip, acts=acts)
def key(*names): return bring("key", *names)
def menu(*names): return bring("menu", *names)
def wheel(*names): return bring("wheel", *names)  # f(rows) turns what bears this name while the pointer is on it. False lets the talk have it
def on(*kinds): return bring("on", *kinds)
def completes(*kinds): return bring("completes", *kinds)
def command(f): return bring("command", f.__name__.strip("_"))(f)

def load(name, code, **given):
  """Take a kit in place of its version before. With no code it goes, and one that raises gives nothing."""
  global loading
  if name == "furb" and made: raise SyntaxError(f"window.py brings {made[0][1:3]} itself, which this load would drop: put it into another file")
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

FAILED = object()
loaded = {}  # what each kit was loaded from
def takes_kit(name, code, settings):
  """Load a kit when its code or its settings changed. The programs that it ran beside the window end then."""
  if loaded.get(name) == [code, settings]: return
  loaded[name] = [code, settings]
  for each in [p for p in beside_it.values() if p.kit == name]: each.end(); del beside_it[each.name]
  load(name, code, settings=settings)
def takes_kits():
  """Give the window what each kit that is on brings. One in whose code a step was cut waits until its code is another one, or until he turned it off and on."""
  for name, each in me.kits.items():
    code = (me.newer and loaded.get(name, [""])[0] or each.get("window", "")) if each["on"] and me.now >= me.bare else ""  # once a newer furb is here a kit stays as it is, since what comes can call what only that one has
    if name in me.off:
      me.off[name] = me.off[name] or code
      if me.off[name] == code: code = ""
      else: del me.off[name]
    guarded(name, "window.py", takes_kit, name, code, each.get("settings") or {})
runs = bytearray([1, 107, 105, 116, 2, *[0] * 59])  # whose code runs now, always at one place of the memory: window.rs reads it there once a step was cut
raised = set()  # what stands in the faults of the home by now, since a drawing raises at each frame
def guarded(kit, name, f, *x):
  """Run a function of furb or of a kit. What it raises shows as one line, and /kits keeps it until the kit changes."""
  was, runs[5:] = runs[5:], kit.encode()[:58].ljust(59, b"\0")
  try: return f(*x)
  except Exception as why:
    me.broken[kit] = said = fault(why)
    line = f"{name} of {kit} failed: {said}"
    if line not in raised and len(raised) < 99: raised.add(line); do("fault", line)
    notice(line + (". /reload takes the newer furb" if me.newer else ". /kits turns it off") * (kit != "furb"), "bad", 20, f"{name} of {kit}")
    return FAILED
  finally: runs[5:] = was

beside_it = {}  # the programs that run beside the window, by name
class Program:
  """A program of a kit where this person sits, kits/<kit>/<file>, for what only his own machine has. Each side writes one JSON to a line. heard(line) gets them, and heard(None) the end, with the reason in .why."""
  why, ends = "", False
  def __init__(self, file, heard, *words):
    kit = heard.__globals__["__name__"]
    me.count += 1  # a name comes once, or the end of an old one would be taken for that of a new one
    self.name, self.kit, self.heard = f"{kit} {file} {me.count}", kit, heard
    beside_it[self.name], self.stands = self, loading != "furb"  # then it begins anew with the window
    do("start", self.name, [*["python3", "-B", f"{me.kits.get(kit, {}).get('folder') or me.root + '/kits/' + kit}/{file}"] * bool(file), *map(str, words)])
  def say(self, **line): do("give", self.name, line)
  def end(self): do("give", self.name)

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

# What a window keeps, and what it does for a person.

def fault(why):
  where = traceback.extract_tb(why.__traceback__)
  line = next((f" at line {t.lineno} of {t.filename}" for t in reversed(where) if t.filename in files), "")
  return f"{type(why).__name__}: {why}{line}"
class State(dict):
  """What a widget keeps, by name and as an attribute. It takes only what JSON can hold."""
  __getattr__ = dict.get
  def __setitem__(self, k, v):
    if self.get(k) == v: return
    if k == "text": self.update(turn=(self.turn or 0) + 1, born=self.born if self.text else me.now)  # each window of his knows a draft by when it began, and by the count of its changes which is the newer one
    super().__setitem__(k, v); me.dirty = True; me.seq += any(kept.get(name) is self for name in of_kits)  # what a row of a kit draws from it shows at once
  __setattr__ = __setitem__
kept, firsts, of_kits = {}, {}, set()  # what the view of a session keeps, what each state holds when nothing was kept, and which ones a kit brought
def state(name, **first):
  """The state of a widget in the session that he sees. The daemon holds it, so each window of his finds it again."""
  if loading != "furb" and name not in firsts: of_kits.add(name)
  firsts[name] = {**firsts.get(name, {}), **first}
  each = kept.setdefault(name, State())
  for k, v in first.items(): each.setdefault(k, v)
  return each
came = state("came")  # by the key of a question that he looks at: since when, and whether what he writes is older than it
def keeps_state():
  """Say what the view keeps to the daemon. While the link is cut the newest word on it waits alone."""
  me.dirty, me.saved = False, me.now
  if not me.linked: [sent.pop(k) for k, s in [*sent.items()] if s.line.get("name") == f"window.{view.id}"]
  if view.id and not is_removed(): me.notes[f"window.{view.id}"] = now_ = json.loads(json.dumps(kept_now())); send("note", name=f"window.{view.id}", value=now_, then=is_kept); waits()  # on this disk before furb has it, or the window after a kill says the older one over it
def kept_now(): return {k: v for k, v in kept.items() if v != firsts.get(k, {})}
def waits():
  """What he said and has no answer stands on this machine too, and what he writes while the link is cut: the window after a kill says it again by the same keys."""
  those = [s.line for s in sent.values() if s.line["do"] in ("say", "ask", "answer", "run", "note") and not s.got]
  if me.linked and all(line["do"] == "note" for line in those): those = [line for line in those if line in (me.waits or ())]  # what stands there goes once furb has it
  if me.waits not in (None, those): me.waits = those; out[:] = [["waits", those, None], *[o for o in out if o[0] != "waits"]]  # in front of what goes to furb, and the last one alone
def is_off(command=""):
  """What stands on the screen as long as kits of the window are off, since a step was cut. With a command only when one of them has it."""
  those = [name for name, each in me.kits.items() if (name in me.off or me.bare) and each["on"] and re.search(rf"(?m)^@command.*\n(?:@.*\n)*def {re.escape(command)}", each.get("window", "")) or not command and name in me.off]
  if command: return f"/{command} is off with the kit {those[0]}. " + (f"It comes back in {seconds(me.bare - me.now)}" if me.bare else "/reload brings it back") if those else ""
  if me.bare: return f"The window computed too long twice, so its kits are off for half a minute. /reload brings them back at once"
  return f"{' and '.join(those)} computed too long, so the window goes on without {'them' if those[1:] else 'it'}. /reload brings {'them' if those[1:] else 'it'} back" if those else ""
def is_kept(got, why):
  """While the disk refuses, one line says so and the window goes on."""
  me.unkept = why
  if why: notice(f"What you write here cannot be kept now: {why}", "bad", 30)
def takes_state(first=False):
  """Put what is kept of the session in view in the place of what stands here."""
  early_ = {k: dict(v) for k, v in kept_now().items()} if first else {}
  had = early_ | (me.notes.get(f"window.{view.id}") or {})
  for name in [name for name in kept if name not in firsts]: del kept[name]
  for name in {*firsts, *had}:
    each = kept.setdefault(name, State())
    each.clear(); each.update(json.loads(json.dumps(firsts.get(name, {}))) | had.get(name, {}))
  me.dirty = bool(early_)  # what he wrote before it stood is kept too
  if first: emit("joins", early_)
COPIES = """tr -d '"' | base64 --decode | if [ "$SSH_CONNECTION" ]; then [ "$TMUX" ] && tmux load-buffer -w -; else LC_CTYPE=UTF-8 pbcopy || wl-copy || xclip -sel c || xsel -ib; fi >/dev/null 2>&1"""
def copy(text):
  do("act", {"copy": (said := base64.b64encode(text.encode()).decode())})
  each = Program("", lambda _: None, "/bin/sh", "-c", COPIES)  # half of all terminals take none from a program
  each.ends = True
  do("give", each.name, said)
  each.end()
  notice(f"copied {len(text):,} character{'s' * (len(text) != 1)}{', if this terminal allows it' * bool(me.far)}: {short(text[:999].strip().split(chr(10))[0], 40)}", "", 3)
def notice(said, style="dim", stay=8, of=""):
  """Say something to this person alone, for some seconds. A newer word of the same cause takes its place, and is_past(of) ends it."""
  notices[:] = [n for n in notices if n[0] != said and (not of or n[3] != of)][-3:] + [[said, style, me.now + stay, of]]
def keeps_notices(fits): notices[:] = filter(fits, notices)
def is_past(of): keeps_notices(lambda n: n[3] != of)
def setting(key_, usual_=None):
  """What a setting is now, or what it is where nobody says one."""
  return next((k["value"] for k in me.settings if k["key"] == key_), usual_)
OPENER = """case $1 in http*) [ "$BROWSER" ] && "$BROWSER" "$1" && exit;; *) [ -e "$1" ] || { echo "there is no $1" >&2; exit 1; };; esac
[ "$(uname)" = Darwin ] && by=open || by=xdg-open; $by "$1" >/dev/null 2>&1 || { echo "nothing here opens $1" >&2; exit 1; }"""  # BROWSER goes first: a terminal that he uses from elsewhere names one there that opens it where he sits
def do(kind, *x):
  """Ask the window for an act. "open" brings an address, or a file of this machine, up beside it, and says so or why not."""
  if kind != "open": return out.append([kind, *x, None, None][:3])
  what = opened(x[0])
  if me.at and what[:4] != "http": return notice(f"{what} stands on {me.at}, and only what is on this machine opens here", "bad")
  def finds(got, _):
    those = [path for path in got or [] if f"/{path}".endswith(name)]
    if len(those) == 1: return do("open", whole_path(those[0], rooted()))
    notice(each.why + f". {len(those)} deeper have this name, and @{name[1:]} lists them" * bool(those), "bad", 30, "open")
  def told(_):
    if each.why[:5] == "there" and "/" not in x[0]: return send("paths", None, finds, word=name[1:], folders=False)
    each.why and (notice(each.why, "bad", 30, "open"), each.why[:7] == "nothing" and copy(what))
  each, name = Program("", told, "/bin/sh", "-c", OPENER, "", what), what[what.rfind("/"):]
  each.ends = True  # it can live as long as a browser, and holds no newer furb back
  notice(f"{tailed(homed(what), 50)} opens beside this window", of="open")
def again(wait):
  me.due = min(me.due or 1e300, me.now + max(wait, 0.03))
def each_second(): again(1 - me.now % 1)
def before(at):
  """Whether that moment is still to come. Who asks is drawn again when it does."""
  if at > me.now: again(at - me.now)
  return at > me.now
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
  """What each word of a command got: in their order, where the last one takes the rest of the line, and by its name, before or behind these."""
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
  """What two lists share, of lines or words. What each holds once leads, and difflib seeks between only while that is small, since it takes the product of what comes again."""
  def many(rows):
    of = {}
    for row in rows: of[row] = of.get(row, 0) + 1
    return of
  short_ = min(len(old), len(new))
  top = next((n for n in range(short_) if old[n] != new[n]), short_)
  low = next((n for n in range(short_ - top) if old[-1 - n] != new[-1 - n]), short_ - top)
  ends = len(old) - low, len(new) - low
  one, two = many(old[top:ends[0]]), many(new[top:ends[1]])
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
  def joins(i, j, n):
    if made[-1][0] + made[-1][2] == i and made[-1][1] + made[-1][2] == j: made[-1][2] += n
    elif n: made.append([i, j, n])
  for i, j in [*reversed(chain), ends]:
    a, b = made[-1][0] + made[-1][2], made[-1][1] + made[-1][2]
    ours, theirs, of = old[a:i], new[b:j], many(new[b:j])
    if ours and theirs and sum(of.get(row, 0) for row in ours) <= 4000:
      for x, y, n in difflib.SequenceMatcher(None, ours, theirs, autojunk=False).get_matching_blocks(): joins(a + x, b + y, n)
    elif ours and theirs:  # too much that comes again, as in a table: each line is held against the one at its place
      for n, (x, y) in enumerate(zip(ours, theirs)): joins(a + n, b + n, x == y)
    joins(i, j, low if (i, j) == ends else 1)
  found = difflib.SequenceMatcher(None, (), ())
  found.matching_blocks = [*[each for each in made if each[2]], [len(old), len(new), 0]]
  return found
def words_changed(old, new):
  """Two versions of a line as pieces, where what differs is marked. Each stands whole and with no mark when they have little in common."""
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
  """What such a key does to a text: the part that goes and what comes there, with the caret behind it. None for any other key."""
  if name in ("type", "paste"): return at, at, new
  if name in TAKES: return *sorted((at, REACHES[TAKES[name]](said, at))), ""
  if name in REACHES: return REACHES[name](said, at), REACHES[name](said, at), ""
def typed_in(said, *key):
  """What the field that has the keys holds after a key."""
  said, at = edit_by(said, max(0, len(said) - keys.back), *key)
  keys.back = len(said) - at
  return said
def edit_by(said, at, *key):
  """A text and its caret after a key, and both as they were when it edits nothing."""
  lo, hi, new = edits(said, at, *key) or (at, at, "")
  return said[:lo] + new + said[hi:], lo + len(new)
def clock(at):
  """When something was or will be: the hour today, with its weekday within six days, then the day and the month, and another year."""
  then, today = (time.localtime(one + me.offset) for one in (at, me.now))
  return time.strftime("%H:%M" if then[:3] == today[:3] else "%a %H:%M" if abs(at - me.now) < 6 * 86400 else f"{then[2]} %b" + " %Y" * (then[0] != today[0]), then)
def when(at): return time.strftime("%H:%M:%S" if clock(at)[2:3] == ":" else "%a %d %b %Y %H:%M:%S", time.localtime(at + me.offset))  # whole

# Who has the keys.

keys = state("keys", on="", back=0)  # the view that has the keys, by its name. With none, or one that stands no more, it is his input. back: so many signs before the end of its field his caret stands
dialogs = state("dialogs")  # what he wrote into a field of a list and did not send
folds = state("folds")  # each thing of the page that he opened or closed, by its key
choice = state("choice", of="", at=0, marks=[], by=None, up="")  # up: the question to which he turned. The answer on which he stands in it, -2 for his own words, those that he marked, and what stood in his draft as he chose it
shuts = []  # what he opened and esc closes, the last one first: (its name, how). `side ..` stands beside the talk, and `row ..` goes once he sends something or goes to another session
def shuts_rows(): shuts[:] = [each for each in shuts if each[0][:4] != "row "]
def opens(name, shut=None):
  """He opened this, or with no way to shut it he closed it."""
  shuts[:] = [(name, shut, view.id)] * bool(shut) + [each for each in shuts if each[::2] != (name, view.id)]
def to_shut(works, beside):
  """How esc closes what he opened last and what is in sight, or None. While work runs it leaves the page as it is, since esc stops the work there."""
  return next((shut for name, shut, id in shuts if (not works if name[:4] == "row " else beside) and id == view.id), None)

class View:
  """What can have the keys. It is never opened or closed: stands() says from the facts whether it is there. Its rows stand over the input."""
  name, kit, room, floats, was, writes = "", "furb", False, False, "", False
  beside, tools, led, field = False, None, (0, ""), None  # for an app. beside: at the right of the talk, which stays. tools: the keys that are for all of it, as buttons. led: to which section he comes, by the time. field: what he writes in it now
  # room: it takes the place of the talk. writes: his input stays below it, and has what this view does not take. floats: it stands over all where it says, and was is the view under it
  def __init_subclass__(cls):
    cls.name, cls.kit = cls.__name__, loading
    if odd := [name for name, made in vars(cls).items() if isinstance(made, types.FunctionType) and not callable(getattr(super(cls, cls), name, made)) and getattr(super(cls, cls), name) is not None]: raise TypeError(f"{cls.name}.{odd[0]} is a method, and for furb it is a value: give it another name")
    if cls.__module__ != "window": bring("view", cls.name)(cls())
  def stands(self): return False
  def seeks(self): """What furb still looks for, so that an enter of now has nothing to take."""; return ""
  def draw(self): """Its rows."""
  def keys(self):
    """Each key that does something now: its name, its word in the foot, or none to stay out of it, and what it does."""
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
    """A field of this view with what he wrote in it, where the arrows and a press move the caret. Its type() takes the keys by typed_in()."""
    return edit(said, max(0, len(said) - keys.back) if here and keys.on == self.name else 1 << 30, of=f" {self.name} {len(said)}", **o)
  def closing(self, word="close"): return [("esc", word, self.ends), ("ctrl+c", "", self.ends)]
  def wheel(self, rows): return False
  def turning(self, **by): return [(name, "", lambda by=by: self.moves(by)) for name, by in (by or {"up": -1, "down": 1}).items()]
def way_out(*more):
  """The right end of the head of a page: what it tells there, and the press that closes it as esc does."""
  return [*more, ("      esc ", "faint", "key esc"), (icon("close")[0].strip(), icon("close")[1], "key esc")]

def headed(left, field, *more):
  """The head of a page in which he seeks: its name, the field, and the way out."""
  left, right = pieces(left), pieces(way_out(*more))
  return row(text(*left, left=2, w=min(5 + measured(left), me.width - 30), cut=True), field, text(*right, w=measured(right)))
class Page(View):
  """A view in the place of the talk that scrolls: body() gives its nodes from the top. show_view("Mine") opens it, and esc goes back."""
  room, title, skip, last = True, "", 0, 1 << 30
  def stands(self): return keys.on == self.name
  def body(self): return []
  def sections(self): return [["", None, rows]] if (rows := self.body()) else []
  def head(self): return text((self.title or self.name, "bold"), right=way_out(), left=2, cut=True)
  def draw(self):
    tall = me.laid.get(f"page {self.name}")
    if tall is not None: self.last = max(0, tall - me.room + 2); self.skip = min(self.skip, self.last)  # before its first frame nobody knows how tall it is
    return self.scrolled(self.skip, [[f"page {self.name}", column(*self.body())]])
  def scrolled(self, skip, rows, **o): return column(paged(self.head()), "", ["f", {"top": skip, "left": edge(), "inset": edge(), **o}, rows], grow=True)
  def moves(self, rows): self.skip = max(0, min(self.skip + rows, self.last))
  def wheel(self, rows): self.moves(rows)
  def keys(self): return self.turning(up=-1, down=1, pageup=-(me.room // 2), pagedown=me.room // 2, home=-1 << 20, end=1 << 20) + self.closing("back")
  def type(self, name, said): return True
  def ends(self): keys.on = ""

def item(name, left, right="", does=(), below=None, find="", said=""):
  """A row of a Sheet: its pieces, what stands at its right, what each key does, as [("enter", "open", f), ("d", "delete", g)], and nodes below it while he stands on it. With no name it is a heading. said: what a list over the talk says of it below its field."""
  called_ = next((p[0].strip().lower() for p in pieces(left) if re.search(r"\w", p[0])), "")
  return types.SimpleNamespace(said=said, name=name, called=called_, left=pieces(left), right=pieces(right), does=[*does], below=below, find=f"{name} {find} {letters(pieces(left))}".lower())
class Sheet(Page):
  """A list in the place of the talk: rows() gives its items. The arrows move, letters find, enter does the first thing of a row."""
  over, first, hint, lines, tells, reads = False, 0, "Type to find", 28, 2, False  # reads: a press only opens what stands below a row. over: it lies over the talk, from the row first. hint: what its field asks for. lines: its rows at most. tells: the rows below its field for what the lit row says
  at, sought, empty, field, heads, opens, seen, places = "", "", "Nothing here", None, 1, 0, None, None  # places: under which heading each row stands, and since when, if it came there while he looked. heads: the rows of its head(). opens: the row where he stands first, -1 for the last. seen: its rows until a key that can change them
  def rows(self): return []
  def seeks(self): return self.sought or "it" if not self.field and not self.here() and any(had["way"] and had["got"] is None and me.now - had["used"] < 1 for had in seen.values()) else ""
  def asks(self, said, then, text=None, those=(), pick=0, hidden=False):
    """Ask something under the row where he stands: a text, one of those, each as (value, words), or with neither a yes by enter. then(value) takes it, and its ValueError says what is wrong. What he did not send stands there again, but for a hidden one, as a key."""
    name = f"{self.name} {self.at} {said}" if text is not None and not hidden else ""
    self.field = types.SimpleNamespace(said=said, then=then, text=dialogs.get(name, text), those=[*those], all=[*those], sought="", pick=pick, name=name, hidden=hidden)
  def takes(self, n=None):
    f, self.field = self.field, None
    try: f.then(f.those[f.pick if n is None else n][0] if f.those else f.text)
    except ValueError as why: self.field = f; return notice(f"not taken: {why}", "bad", 20, "taken")
    is_past("taken")
    if dialogs.pop(f.name, None) is not None: me.dirty = True
  def leaves(self): self.field = None
  def drawn_field(self):
    f = self.field
    head = [text((f.said, "warn" if f.text is None and not f.those else "dim"))] * bool(f.said) + [self.writes_in(f.sought, lead=pieces("  "))] * bool(f.sought)
    lo = max(0, min(f.pick - 4, len(f.those) - 9))
    if f.those: return column(*head, *[text((str(words_), "bold" if n == f.pick else ""), lead="  ", fill="mark" if n == f.pick else "", on=f"field {n}", cut=True) for n, (_, words_) in enumerate(f.those[lo:lo + 9], lo)])
    return column(*head, self.writes_in("•" * len(f.text) if f.hidden else f.text, most=max(3, me.height // 3), lead=pieces(("› ", "accent"))) if f.text is not None else None)
  def found(self):
    """The rows that hold each word of the search: first the one that is named so, then those whose name begins so."""
    those, so = self.rows(), " ".join(self.sought.lower().split())
    for word_ in so.split(): those = [i for i in those if i.name and word_ in i.find]
    return sorted(those, key=lambda i: (so not in (i.called, i.name), not i.called.startswith(so))) if so else those
  def here(self, those=None):
    if self.seen is None or those is not None: self.seen = self.found() if those is None else those
    those = [i for i in self.seen if i.name]
    return next((i for i in those if i.name == self.at), those[self.opens] if those else None)
  def arrives(self, those):
    """Note where each row stands. A search that leaves the headings out moves none."""
    head_, self.places = "", self.places or {}
    for i in those:
      if not i.name: head_ = i.left[0][0] if i.left else ""
      elif head_: was = self.places.get(i.name) or (head_, -9); self.places[i.name] = (head_, was[1] if was[0] == head_ else me.now)
  def ground(self, i, on_):
    """The ground of a row. One that came under another heading is lit there for a moment, so that the eye finds it."""
    share, own = 1 - (me.now - (self.places.get(i.name) or (0, -9))[1]) / 1.2, "mark" if on_ else ""
    if share <= 0 or "accent" not in me.theme or not setting("motion", True): return own
    again(0)
    return f"{own} on:" + mix(me.theme[own or ("fill" if self.over else "quiet")][3:], me.theme["accent"], 0.3 * share)
  def moves(self, by, turns=False):
    """To a row that many further, and with turns from the last one to the first."""
    if each := self.here(): those = [i.name for i in self.seen if i.name]; to = those.index(each.name) + by; self.at = those[to % len(those) if turns else max(0, min(to, len(those) - 1))]
  def wheel(self, rows): self.moves(rows)
  def head(self):
    n = sum(bool(i.name) for i in self.seen or [])
    if self.over: return text((self.title or self.name, "bold"), (f"  {n} found" * bool(self.sought and n), "faint"), right=way_out(*self.counts()), cut=True)
    return headed([(self.title or self.name, "bold")], self.writes_in(self.sought, not self.field, hint="type to find", grow=True), *self.counts())
  def counts(self): return []
  def draw(self):
    self.arrives(those := self.found())
    each, drawn = self.here(those), []
    if self.over: return self.lies(those, each)
    at = next((n for n, i in enumerate(those) if i is each), 0)
    under = [*self.under(each), *([self.drawn_field()] if each and self.field else [])]
    if each and (room_ := me.width - 8 - measured(each.right) - measured(each.left[:-1])) < measured(each.left[-1:]):  # what is cut in the row where he stands goes on below it
      words_ = each.left[-1][0]
      cut_ = words_.rfind(" ", 0, max(0, room_ - 3)) + 1
      under.insert(0, text(("… " * bool(words_[:cut_].strip()) + words_[cut_:].strip(), "dim")))
    under_ = column(*under, most=max(4, me.height // 2))
    lo, hi, left = at, at + 1, me.height - 7 - self.heads - min(under_[1]["most"], tall(under_, me.width - 12))
    needs = lambda n: 1 + (n < len(those) and not those[n].name)  # a heading has an empty row above it, but for the first of all
    while (up := lo > 0 and left >= needs(lo)) or hi < len(those) and left >= needs(hi):  # as many rows as there is room for around the one where he stands
      if up and (at - lo < hi - at or hi == len(those) or left < needs(hi)): left -= needs(lo); lo -= 1
      else: left -= needs(hi); hi += 1
    if at + 1 < hi < len(those) and not those[hi - 1].name: hi -= 1  # a heading whose rows do not show
    for i in those[lo:hi]:
      drawn += [""] * (not i.name and bool(drawn)) + [text(*i.left, right=spaced(*i.right), cut=True, lead="  " if i.name else "", fill=self.ground(i, i is each) if i.name else "", on=f"sheet {i.name}" if i.name else "")]
      if i is each and under: drawn.append(box(under_, edge="none", left=4))
    more = text((f"{lo + 1} to {hi} of {len(those)}", "faint"), left=2) if hi - lo < len(those) else None
    return column(paged(self.head()), "", paged(column(*drawn or [self.none_(left=2)], more)), grow=True)
  def nothing(self): return f"nothing holds “{self.sought}”" if self.sought else self.empty
  def none_(self, **how): return text(*looks_for(self.sought), **how) if self.sought and self.seeks() else text((self.nothing(), "dim"), **how)
  def under(self, each): return each and (each.below() if callable(each.below) else each.below) or []
  def lies(self, those, each):
    """A list over the talk, on one plate that grows up from the input: its title, its rows, the field in which he types, and what is said of the lit row."""
    lines = []
    for i in those: lines += [None] * (not i.name and bool(lines)) + [i]
    room_ = within() - 6
    seen_whole = each and measured(each.left) + measured(each.right) + 4 <= room_ and each.left and each.left[-1][0] == each.said
    said_ = each.said if each and isinstance(each.said, list) else text((short(each.said, self.tells * room_ - 8) if each and not seen_whole else "", "dim"), left=2)
    field = self.drawn_field() if self.field else self.writes_in(self.sought, hint=self.hint, lead=pieces(("› ", "accent")))
    under = self.under(each)
    foot = [*[box(column(*under, most=max(4, me.height // 3)), edge="none", left=2)] * bool(under), parted(), field, said_, *[""] * (1 + self.tells - tall(field, room_) - tall(said_, room_))]  # it keeps its height, so no row moves
    at, high = next((n for n, i in enumerate(lines) if i is each), 0), max(3, min(self.lines, me.height - 12 - tall(column(*foot), room_)))
    if at <= self.first: self.first = at - (at > 0 and bool(lines[at - 1]) and not lines[at - 1].name)  # its heading too
    self.first = max(0, min(max(self.first, at - high + 1), len(lines) - high))
    seen_, more = lines[self.first:self.first + high], sum(bool(i and i.name) for i in lines[self.first + high:])
    if more and seen_[-1] and not seen_[-1].name: seen_[-1] = None  # no heading at the end with nothing below it
    lit = lambda i: [(i.left[0][0], f"{i.left[0][1]} bold", *i.left[0][2:]), *i.left[1:]] if i is each and i.left else i.left
    rows = ["" if i is None else text(*lit(i), right=spaced(*i.right), lead="  ", cut=True, fill=self.ground(i, i is each), on=f"sheet {i.name}") if i.name else text(*i.left, right=i.right, cut=True) for i in seen_]
    return plate(column(self.head(), "", *rows or [self.none_(lead="  ")], text(icon("more"), (f"{more} more", "faint")) if more else "", *foot), "fill", on="tell sheet")
  def keys(self):
    i, f = self.here(), self.field
    if f:
      steps = lambda by: setattr(f, "pick", (f.pick + by) % len(f.those))
      return [("enter", "take it" if f.those else "yes" if f.text is None else "save", self.takes), *[("up", "", lambda: steps(-1)), ("down", "", lambda: steps(1))] * bool(f.those), ("esc", "leave it", self.leaves), ("ctrl+c", "", self.leaves)]
    stays_ = lambda f: lambda: (setattr(self, "at", i.name), f())[1]  # the row on which he acts keeps the light, wherever it goes
    return [("enter", "", lambda: waits_for("enter"))] * bool(self.seeks()) + [(name, word_, f and stays_(f)) for name, word_, f in (i.does if i else []) if len(name) > 1 or not self.sought] + [("up", "", lambda: self.moves(-1, self.over)), ("down", "", lambda: self.moves(1, self.over)), *self.turning(pageup=-9, pagedown=9, home=-1 << 20, end=1 << 20),
      *self.closing("all" if self.sought else "close" if self.over else "back")]
  def type(self, name, said):
    if not self.field: self.sought = typed_in(self.sought, name, said)
    elif self.field.all:  # a few letters narrow what he can choose, and with none left they are what he takes
      f, words_ = self.field, typed_in(self.field.sought, name, said)
      f.sought, f.those, f.pick = words_, [t for t in f.all if all(w in f"{t[0]} {t[1]}".lower() for w in words_.lower().split())], 0
      f.text = None if f.those else words_
    elif self.field.text is not None:
      self.field.text = typed_in(self.field.text, name, said)
      if self.field.name: dialogs[self.field.name] = self.field.text; me.dirty = True
  def ends(self):
    if self.sought: self.sought = ""
    else: keys.on = self.was
def show_view(name, **more):
  """Open a Page or a Sheet by its name, with these of its attributes. One that an agent opens while he writes takes none of his keys: he opens it by a press."""
  if not me.acting and state("draft").text: return
  v = one(name)
  vars(v).clear(); vars(v).update(more)  # it opens as it was made
  view.ahead[:] = [each for each in view.ahead if not each.name]  # it takes the place of those that he went back from
  keys.on = name

def views(): return [those[-1][1] for (sort, _), those in doors.items() if sort == "view"]
def one(name): return next((v for v in views() if v.name == name), None)
def holder():
  v = one(keys.on) if keys.on else None
  return v if v and v.stands() else one("Input")

MOVES = "up", "down", "pageup", "pagedown", "home", "end"
early = []  # the keys from the first on that writes nothing, while no session is there: they may mean the draft that it keeps
def strikes(name, said=""):
  """A key: the view that has the keys takes it, else the input what is typed, else the page."""
  if me.late is not None and emit("held", name, said): return  # an enter before it waits for what the session finds
  if not view.id and name != "ctrl+c" and (early or name not in ("type", "paste")): early.append((name, said)); return
  if emit("strikes", name, said): return  # a kit takes it before any view
  v = holder()
  did = guarded(v.kit, said or name, struck, v, name, said)
  if name not in MOVES: v.seen = None  # these change no row, and a step holds a dozen of a held one
  if did is not FAILED or not keys.on: return
  keys.on = ""  # a view that fails closes, so the window stays, and what he types is not lost
  if name in ("type", "paste"): one("Input").type(name, said)
def struck(v, name, said):
  letter = said if name == "type" else name
  if does := next((does for key_, _, does in v.keys() if key_ == letter and does), None):
    if name not in MOVES: keys.back = 0  # what he does can open another field
    return guarded(v.kit, letter, does)
  if name == "type" or name == "paste" and said or name != "paste" and edits("", 0, name):
    if v.type(name, said) is not False or v.name == "Input": return
    if not v.writes: keys.on = ""
    return one("Input").type(name, said)
  if v.writes: return struck(one("Input"), name, said)
  for kit, f, _ in reversed(doors.get(("key", name), [])):
    if guarded(kit, name, f) is not False: return

STOOD = 0.4  # so many seconds what sends, stops or answers stands in its place before it takes a press: an earlier one was meant for what stood there
def presses(name, *how):
  """A press on a thing: the first word of its name says who takes it, and the third of how for how long it stood there."""
  what, _, rest = name.removeprefix("tell ").partition(" ")
  if keys.on == "Menu" and what != "picks": return one("Menu").ends()  # one beside an open menu closes it and does nothing else
  keys.back = 0
  acts = rest in ("enter", "esc esc", "ctrl+z", "ctrl+d") if what == "key" else any(more.get("acts") for *_, more in doors.get(("press", what), []))
  if acts and how[2:] and how[2] < STOOD: return notice("it has just moved there: press again", "warn", 5)
  if what == "key": return strikes(rest.partition(" ")[0])  # the first one of esc esc
  for kit, f, _ in reversed(doors.get(("press", what), [])):
    if guarded(kit, f"a press on {what}", f, rest) is not False: return

# The sessions.

class Act:
  """What a session did or does: a program, whose kind is reply or run, or a call that one made. end is None while it runs."""
  end = wrote = value = fault = exit = left = ways = None
  error = code = printed = out = thinks = who = did = halted = ""  # did: what his press did, in its words. halted: who stopped it, or True where only its own program says so
  fails = lost = False  # fails: its program heard it as a failure. lost: it was cut or stopped within a text, which stays in the talk
  times = 1  # so many replies that failed before a word, as one row
  known = lines = gone = cause = last = cut = upto = heard = took = 0  # took: so many tokens a reply read. known: so many letters of its code stand in rows. upto: so many bytes of its output are here, the first since heard. last: the row of its end. cut: what is left out of its words, as left is of its value
  def __init__(self, talk, name, kind, by, line, words, at, row):
    self.talk, self.name, self.kind, self.by, self.line, self.words, self.at, self.row, self.key, self.acts, self.parts, self.said, self.runs = talk, name, kind, by, line or 0, words, at, row, name, [], [], [], {}  # said: the keys of what it said
    self.rows, self.ends = [row], {}  # each row of the past that tells of it, and each of its ends: a way back ends what ran at that moment once more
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
  def place(self): return (1 << 60) + self.row if self.end is None and not show("over", self) or any(b.end is None for b in self.acts if b.kind != "furb") else max(self.fault["row"] if self.fault else self.last * (not self.said), self.row, *[b.last for b in self.acts if b.kind != "furb"])
class Said:
  sort, about, to, ask, by, sign, more, on, why, left, cause, names, plain, own, writes, quiet = "talk", "", "", "", "", "notice", "", "", "", 0, 0, (), False, False, False, False  # why: what cut it. writes: its agent still writes it. quiet: and says it to nobody yet
  def __init__(self, talk, row, at, who, text, **more):
    self.talk, self.key, self.row, self.place, self.at, self.who, self.text = talk, str(row), row, row, at, who, text
    vars(self).update(more)

def said_in(r):
  """The words of a row, without what tells the model how to answer."""
  if r["did"] == "said": return re.sub(r"\n\[[^\n]* asks[^\n]*\]\Z", "", r["text"]) if r.get("ask") else r["text"]
  w = r["words"]; return w[2] if r["kind"] == "say" else f"It cannot be done: {w[2]}" if w[2:] else told(w[1])
CONTROLS = {"stop": "Stopped", "pause": "Paused", "resume": "Goes on"}
class Talk:
  """One session as this window follows it: how it stands, and the rows of its past that are here."""
  def __init__(self, id):
    self.id, self.state, self.log, self.acts, self.loose, self.here, self.away, self.open = id, stands.get(id, {}), [], {}, collections.defaultdict(list), set(), [], set()
    self.first = self.last = self.ordered = 0  # ordered: so many things of its log stand in their order
    self.whole = self.asking = self.come = False
    self.half, self.kept = None, {}  # the text that the network cut last, and by the key of one that said it again the key that it took over
    self.orders, self.holds, self.greens = [], {}, {}  # commands from before it knew any, by its name each pause and resume of what runs, and by its program the last check that went well
  @property
  def name(self): return self.state.get("name") or stands.get(self.id, {}).get("name", "")
  def itself(self, ask_):
    """Whom a question names when the agent, or a kit of it, asked itself."""
    return "itself" * bool(re.fullmatch(r"ask\d+", ask_))
  def hear(self, r):
    """A row of its past, in any order: what is told of a call that is not here yet waits for it."""
    row, at, did = r["row"], r["at"], r["did"]
    self.first, self.last = min(self.first or row, row), max(self.last, row)
    if row in self.here: return
    self.here.add(row)
    if s := sent.get(r.get("key")): s.row = row
    if did == "said" and r["who"][:1] == "@": self.half = None
    if did == "said":
      self.log.append(Said(self, row, at, self.name if self.itself(r["who"]) else r["who"], said_in(r), about=r.get("about", ""), to=r.get("to") or self.itself(r["who"]), ask=r.get("ask", ""), left=r.get("left", 0)))
      if s and s.line["do"] == "say": answered(r["key"], None)
    elif did == "call": self.calls(r)
    elif did == "cut": self.log.append(Said(self, row, at, "", "Began anew by /clear" if r["clear"] else "Compacted the context", sort="cut", sign="anew" if r["clear"] else "next", more=r["text"], left=r.get("left", 0)))
    elif did == "back": self.away.append((r["to"], row)); self.notes(row, at, "Went back, and what stood here since then is no part of the past any more", "back"); [self.over(a) for a in self.acts.values() if len(a.ends) > 1]
    elif a := self.acts.get(r["name"]): self.goes(a, r)
    elif did != "told" or re.match(r"(reply|run)\d+$", r["name"]): self.loose[r["name"]].append(r)
    elif r["name"] not in ("first", "past", "names") and r["name"][:4] != "kit " and r["name"][:1] != "@": self.tells(row, at, r["name"], r["text"], r.get("left", 0))
  def latest(self, sort, fits): return next((s for s in self.log[-50:] if is_a(sort, s) and fits(s)), None)
  def notes(self, row, at, text, sign, **more): self.log.append(Said(self, row, at, "", text, sort="note", sign=sign, **more))
  def tells(self, row, at, name, said, left):
    """What furb or a kit tells the agent is for it alone. He reads what failed, and which files and skills it read. A kit whose words are for him too draws them, by draws("told")."""
    had = next((s for s in self.log[:-10:-1] if s.row < row and (is_a("note", s) and s.names or s.who[:1] == "@")), None)
    if name[:6] == "skill " and had and is_a("note", had):  # he named several, which come one after the other, and a program can begin between them
      had.names += name[6:],
      had.text, had.more = f"Read the skills {', '.join(had.names[:-1])} and {had.names[-1]}", ""
    elif name == "fault":
      by_ = next((kit_ for kit_ in reversed(re.findall(r'File "([\w-]+)", line', said)) if kit_ in me.kits), "")
      self.notes(row, at, f"{f'The kit {by_}' if by_ else 'furb'} failed: {short(said.strip().rpartition(chr(10))[2], 160)}", "failed", more=said, left=left)
    elif name[:6] == "skill ": self.notes(row, at, f"Read the skill {name[6:]}", "came", more=said, left=left, names=(name[6:],))
    elif name == "furb" and (of_ := re.match(r"You are (\S+), a copy of (\S+) from here on", said)): self.notes(row, at, f"From here on this is {of_[1]}, a copy of {of_[2]}", "next")
    elif "/" in name: self.notes(row, at, f"Read {'what changed in ' * (said[:11] == 'It changed:')}{'/'.join(inside(name).split('/')[-2:])}", "came", more=said, left=left)
    else: self.log.append(Said(self, row, at, name, said, sort="told"))
  def calls(self, r):
    kind, w, row, at, by = r["kind"], r["words"], r["row"], r["at"], r["by"]
    if kind == "say" and w[1] == "/":  # an agent gives a command to the window that is open on it. What only a person can do is refused there
      self.notes(row, at, f"{self.name} gave this window {short(w[2], 80)}", "gave", on=f"orders {w[2]}")
      return guarded("furb", w[2].split(" ")[0], order, w[2]) if self.come and row == self.last and self.id == view.id else None
    if kind in ("say", "answer"):
      to, about = (w[0], w[1]) if kind == "say" else (self.itself(w[0]) or w[0].rpartition(".")[0].removeprefix("@") and w[0].rpartition(".")[0], "")
      return self.says(Said(self, row, at, self.name, said_in(r), own=True, to=to, about=about, by=by, left=r.get("left", 0)))
    if kind in ("pause", "resume") and w: self.holds.setdefault(w[0], {})[row] = at, kind == "pause"
    if kind in CONTROLS:  # one act of his is one row, whatever it ends
      had = self.latest(kind, lambda s: s.cause == r["cause"])
      if not had: return self.log.append(Said(self, row, at, "", w[0] if w else "", sort=kind, cause=r["cause"], by=by, names=w[:1]))
      if not {*w[:1]} <= {*had.names}: had.text = ""; had.names += w[:1]  # to stop a call ends what waits there too, by the same name
      return
    a = self.acts[r["name"]] = Act(self, r["name"], kind, by, r.get("line"), w, at, row)
    a.cut = r.get("left", 0)
    self.open.add(a.name)
    if kind == "run": a.code, a.who, a.did = [*w, "", ""][:3]
    if kind in ("reply", "run"):
      self.log.append(a)
      a.acts = sorted([b for b in self.acts.values() if b.by == a.name], key=lambda b: b.row)
    elif by in self.acts: self.acts[by].acts = sorted([*[b for b in self.acts[by].acts if b.name != a.name], a], key=lambda b: b.row)
    for each in self.loose.pop(a.name, ()): self.goes(a, each)
  def says(self, s):
    """Words of the agent. Those of a program keep the key that they had while it was written, so nothing that knows them loses them."""
    if a := self.acts.get(s.by):
      self.again(a, 0)
      s.key = show("key", a, s.text) or s.key; a.said.append(s.key)
      if not state("place").key: me.laid.pop(s.key, None)  # the last frame may have had its first line alone, and by that height the page would end where it ends
      if a.kind == "run": s.to = s.to.replace("@people", "")
    self.log.append(s)
  def goes(self, a, r):
    a.rows.append(r["row"])
    match r["did"]:
      case "wrote":
        at, more, left = a.known, r["text"], r.get("left", 0)
        if left and len(live := a.code[at:].encode()) >= (whole := len(more.encode()) + left): more, left = live[:whole].decode(errors="ignore"), 0  # it came whole while it was written
        a.parts.append([r["row"], more, left])
        a.known += len(more)
        if a.code[at:a.known] != more: a.code = a.code[:at] + more
        self.again(a)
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
    if r.get("stopped") == a.name and not a.halted: r = {**r, "stopped": "", "error": "", "fails": False}  # furb let go of an answer whose program raised, or that new words met before its first
    a.error, a.value, a.exit, a.lines, a.gone, a.cause, a.last = r.get("error", ""), r["value"], r["code"], r.get("lines", 0), r.get("gone", 0), r["cause"], r["row"]
    a.left, a.who, a.fails, a.halted = r.get("left") or a.left, r.get("who") or a.who, r["fails"], r.get("stopped") or r.get("error", "")[:28] == "cut: the agent went back to " or len(a.ends) < 2 and a.halted
    a.took = r.get("read", 0)
    if a.exit == 141: a.exit = 0  # who read its pipe had enough, as `yes | head` does
    if had := self.latest("stop", lambda s: a.name in s.names): had.place = r["row"] + 0.5  # it stands below what it ended
    if a.kind == "reply" and a.error[:28] not in ("", "cut: the agent went back to "):
      self.log += (halves := show("lost", a, had)); a.said += [s.key for s in halves]
      if halves and not a.halted: self.half = halves[-1]
    if a.kind in ("reply", "run"): a.wrote = r["at"]
    else:
      a.end = r["at"]
      if (up := self.acts.get(a.by)) and up.end: up.end = max(up.end, a.end)  # one that was stopped ends before its calls do
    if a.kind in ("bash", "write", "look"): me.did = me.now
  def lets_go(self, most, top):
    """Once more than so many are here, let go of the older half, for their keys, but of nothing from the row at which the screen begins. They come again as he goes up. What runs or ended since stays whole."""
    if not top or len(self.log) + sum(bool(a.by) for a in self.acts.values()) <= most: return []  # no top: the screen waits for older rows
    half, gone = int(sorted([each.row for each in self.log] + [a.row for a in self.acts.values() if a.by])[-most // 2]), []
    at = first = max(self.first, min(top, half))
    rests = lambda a, to: a.end is not None and max(a.rows) < to and all(rests(b, to) for b in a.acts)
    def goes(a): gone.append(a); [*map(goes, a.acts)]
    for a in [a for a in self.acts.values() if a.by not in self.acts and rests(a, at)]: goes(a)
    for a in [a for a in self.acts.values() if len(a.acts) > most and not rests(a, at)]:  # a loop that runs for days
      if old := [b for b in a.acts[:-(most // 4)] if rests(b, half)]: first, a.acts = half, [b for b in a.acts if b not in old]; [*map(goes, old)]
    if first == self.first: return []
    for a in gone: self.acts.pop(a.name, None); self.here.difference_update(a.rows)
    gone += (said := [each for each in self.log if isinstance(each, Said) and each.row < at])
    self.here.difference_update(each.row for each in said)
    out_ = {id(each) for each in gone}
    self.log[:], self.first, self.whole, self.ordered = [each for each in self.log if id(each) not in out_], first, False, 0
    return [each.key for each in gone]
  def past(self, row):
    """Whether a row is still a part of the past. Who goes back to a way back has again what that one took, as `Log::line` says it."""
    top = 1 << 60
    for to, at in sorted(self.away, key=lambda way: -way[1]):
      if at > top: continue
      if row >= to: return row >= at
      top = to - 1
    return True
  def grows(self, name, since, more, thinks=False):
    if not (a := self.acts.get(name)): return
    if thinks: a.thinks = (a.thinks + more)[-20000:]
    elif a.kind == "reply": me.seq += show("over", a); a.code = a.code.encode()[:since].decode(errors="ignore") + more; me.seq += self.again(a)
    else:  # what a window that opens gets of a running command can stand here already
      had, a.heard = a.out.encode(), a.heard or me.now
      a.out, a.upto = (had[:max(0, len(had) - a.upto + since) if since <= a.upto else 0].decode(errors="ignore") + more)[-20000:], since + len(more.encode())
  def stand(self, now_=None):
    """Take what the daemon says of it: what runs is what it names, and all else that is as old has ended."""
    was, self.state = self.state, now_ or self.state
    runs = {r["name"]: r for r in self.state.get("runs", ())}  # one that is here before its row, and has no text, waits for that row
    for r in was.get("runs", ()):  # what held a reply up, and holds it no more
      went = r["name"] in runs or (a := self.acts.get(r["name"])) and a.code and not a.error  # it can be over already
      if r.get("stuck") and went and not runs.get(r["name"], {}).get("stuck") and (r["stuck"].get("turn") or me.now - r["since"] >= 2):  # where another account steps in he has to read which one is out
        said = r["stuck"]["why"] if r["stuck"].get("turn") else f"It went on after {seconds(me.now - r['since'])}. What had held it: " + re.sub(r"^/[\w -]+\. | /\w+$", "", r["stuck"]["why"])
        if had := next((x for x in reversed(self.log) if getattr(x, "held", "") == r["name"]), None): had.text = said  # it was held up again since then
        else: self.log.append(Said(self, min([x.row for x in [*self.log, *self.acts.values()] if x.by == r["name"]], default=self.last + 1) - 0.5, me.now, "", said, sort="note", sign="done", held=r["name"]))
    for name, r in runs.items():
      if name not in self.acts and self.come and r["text"]: a = self.acts[name] = Act(self, name, re.match(r"[a-z_]*", name)[0], r["by"], r.get("line"), [r.get("to"), "", r["text"]] if r.get("to") else [r["text"]], r["since"], int(re.search(r"\d+$", name)[0])); self.open.add(name)
      if name in self.acts and self.acts[name].last <= self.state.get("row", 0): self.acts[name].runs, self.acts[name].end = r, None  # a row can have come since that says its end
    for a in [self.acts[name] for name in self.open if name not in runs]:
      if a.end is None and a.row <= self.state.get("row", 0): a.end = max([a.wrote or a.at, *[b.end or a.at for b in a.acts]])
      if a.end is not None: self.open.discard(a.name)

left = set()  # the sessions that it follows no more
talks, stands = {}, {}  # each session that this window follows, and how each one stands that a person has
view = types.SimpleNamespace(id="", talk=None, was=[], ahead=[], older=0)  # the session in view, where he was before, and from where he went back, each by stood(). older: the row of the /clear before which he reads
news = types.SimpleNamespace(live=False, **(NEWS := dict(first="", past="", line="", start="", opens=True)))  # first: the row that comes to the top next. past: the words to whose end he went himself. line: the row that has the line over it. opens: the page of a session comes back to him
view.talk = Talk("")
seen = {}  # what the daemon gave last to each thing that this window asked
sent = {}  # what was said to the daemon and has no answer yet, by its key
def on_way(kind): return [s.line for s in sent.values() if s.line["do"] == kind]
SPEAKS = {"say", "ask", "answer", "run", "back", "end", "remove", "set", "allow", "restart"}

def told(value):
  if isinstance(value, dict):  # its parts that say something, and one alone needs no name
    parts_ = {k: told(v) for k, v in value.items() if v not in ("", [], {}, None)}
    return next(iter(parts_.values())) if len(parts_) == 1 else ", ".join(f"{k}: {v}" for k, v in parts_.items()) or "nothing"
  return ", ".join(map(told, value)) if isinstance(value, list) else {True: "yes", False: "no", None: "done"}[value] if value is None or isinstance(value, bool) else str(value)
def letters(those): return "".join(p[0] for p in those)
def waits_for_it(line, then=None, acted=True): sent[line["key"]] = types.SimpleNamespace(line=line, at=me.now, got=False, row=0, then=then, acted=acted)
def send(do_, to=None, then=None, **words_):
  """Say a line of furb-protocol, which stands here until its answer, so no lost link loses it. then(value, why) hears that. What speaks for this person needs a key or a press of his."""
  if do_ in SPEAKS and not me.acting: raise PermissionError(f"only a key or a press of a person can {do_}")
  if do_ in SPEAKS and me.may == "read": emit("not taken", words_, ""); return notice(f"You can only read here, so nothing was sent. {' or '.join(p['name'] for p in me.people if p['may'] == 'command')} can allow more", "warn")
  if do_ in SPEAKS: view.ahead.clear()
  if do_ in SPEAKS and me.dirty: keeps_state()  # the draft that he sends is over before his words arrive, so a kill between the two leaves no second one
  me.count += 1
  line = {"key": f"{me.id}.{me.count}", "do": do_, **({"in": to} if (to := view.id if to is None else to) else {}), **words_}
  if do_ not in ("close", "here"): waits_for_it(line, then, me.acting)
  if me.linked: do("send", line)
def note(name, value):
  """Keep something for him. Each window of his has it in me.notes, also after a restart."""
  me.notes[name] = value
  send("note", "", name=name, value=value)
def run(code, to=None, then=None, says="", **values):
  """Run a program in the session, in the name of this person. Each {name} of values stands there as Python writes it, and a tuple as a command line with each word quoted, so no text of somebody else is code: run("await bash({line})", line=("git", "switch", branch)). then(value, why) hears its end. says="Pause “Read news”" stands in the talk in place of the program."""
  written = lambda v: repr(" ".join("'" + str(w).replace("'", "'\\''") + "'" for w in v) if isinstance(v, tuple) else v)
  send("run", to, then, did=" ".join(says.split()), code=re.sub(r"\{(\w+)\}", lambda m: written(values[m[1]]) if m[1] in values else m[0], code))
def given(do_, every=10, **words_):
  """What the daemon answers to a line that reads, or None before its first answer. While it shows it is asked again so many seconds after that, so a slow one has its rest too."""
  had = seen.setdefault(json.dumps([do_, view.id, words_]), {"at": -99, "took": 0, "of": words_.get("kit"), "got": None, "way": False, "why": ""})
  had["used"] = me.now
  def takes(got, why):
    known = why == had["why"]
    me.seq -= got in (None, had["got"]) or do_ == "context"  # what no row shows makes none of them new
    if "came" not in had: me.near = me.now  # what was never known shows at once
    had.update(got=got if got is not None else had["got"], why=why, way=False, came=True, took=me.now - had["at"] + min(10 - every, 0) * (got is None and not why))  # one that had no end in its time says nothing
    if do_ == "look" and not known and why: notice(f"{', '.join(sorted({each['of'] for each in seen.values() if each['of'] and each['why'] == why}))} cannot look: {why}", "bad", 20, f"look {why}")  # once for each cause, whoever meets it
  due = had["at"] + had["took"] + (2 if me.did > had["at"] else every)
  if me.linked and not had["way"] and me.now > due: had.update(at=me.now, way=True); send(do_, then=takes, **words_)
  if not had["way"] and due < me.now + 3600: again(due - me.now)  # what shows it may have no other reason to be drawn
  return had["got"]
def look(kit, name, *words_, every=10):
  """What a function in look.py of a kit gives, as given() does it."""
  return given("look", every, kit=kit, name=name, words=[*words_]) if view.id and not is_removed() else None

def follows(id, most=200):
  t = talks.setdefault(id, Talk(id))
  left.discard(id)
  send("open", id, after=t.last or None, most=most)
  return t
def leaves(id):
  left.add(id); del talks[id]
  send("close", id)
def stood(**more):
  """Where he is, for the ways that lead back here: the session, the view over its talk with how it stands, the words that he seeks, and the row that he reads."""
  v = one(keys.on)
  return types.SimpleNamespace(**{"id": view.id, "name": v.name if v else "", "how": dict(vars(v)) if v else {}, "seek": None, "at": None, "older": view.older, "since": me.now} | more)
def in_view(): return stands.get(view.id, {})
def is_removed(): return in_view().get("gone")  # somebody removed the session in view
removed = set()  # what the daemon still named while it took it away
def drops(id):
  """Let go of a session that is no more, and of each way that leads to it."""
  stands.pop(id, None); talks.pop(id, None); removed.add(id)
  view.was[:], view.ahead[:] = ([each for each in those if each.id != id] for those in (view.was, view.ahead))
def session_of(name): return next((s for s in stands.values() if name in (s["id"], s["name"])), None)
def goes_to(id, back=False):
  """Show another session. back says that he goes one of the ways of ways.py."""
  if id == view.id or not id: return
  first, words_ = not view.id, show("left") if is_removed() else ""
  if not first: keeps_state()
  if is_removed(): drops(view.id)
  elif not back and not first: view.was.append(stood())
  if not back: view.ahead[:] = [each for each in view.ahead if each.id != id]
  view.id, view.talk, view.older = id, talks.get(id) or follows(id), 0
  do("session", id)
  if not view.talk.come: follows(id)
  asks_settings()
  takes_state(first)
  if words_: state("past").said = [*state("past").said, words_]  # up brings back what he wrote to one that is gone
  shuts_rows()
  me.seq, choice.up = me.seq + 1, ""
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
  send("past", then=comes, before=t.first, most=200, until=until)
def pages(page_):
  t = talks.setdefault(page_["in"], Talk(page_["in"]))
  if not t.come: me.near = me.now  # what he opened shows at once
  for r in page_["rows"]: guarded("furb", "a row", t.hear, r); emit("row", t, r)
  if any(b.row < a.row for a, b in itertools.pairwise(t.log[max(t.ordered - 1, 0):])): t.log.sort(key=lambda each: each.row)  # an older page comes after a newer one
  t.ordered = len(t.log)
  t.whole = t.whole or page_.get("first", False)
  t.come = t.come or t.whole or bool(page_["rows"])  # of one that asks him from elsewhere only the question came
  t.stand()

def running(t=None): return [a for a in map((t or view.talk).acts.get, (t or view.talk).open) if a and a.end is None]
def shown(a):
  """Whether a person sees it: not what furb and its kits do for themselves, nor what they ask of the daemon, but for an agent that begins or ends."""
  return (a.by or "")[:5] not in ("", "first") and (a.kind != "furb" or a.words[0]["do"] in ("begin", "end"))
def whole_code(a):
  """The code of a program. A row holds 8 kB of it, and what is left out is asked for once he sees it."""
  for part_ in a.parts:
    if part_[2] and (got := given("whole", 1e9, row=part_[0])): part_[1:] = got["text"] or "", 0; a.code = "".join(p[1] for p in a.parts)
  return a.code
def unwritten(a):
  """Why the model wrote nothing for a program, or nothing where it wrote or was stopped."""
  return "" if a.code or a.halted else a.error
def to_him(t): return [q for q in t.state.get("asks", ()) if q["to"] in ("@people", me.who)]
def asks_him(s):
  """Whether a question to people is open in a session. A pause does not end it, and his answer does before furb has it."""
  gone = {w.get("name") for w in on_way("answer") if w.get("in") == s["id"]}
  return bool(s.get("question")) and s["does"] != "ended" and not (gone and gone >= {q["name"] for q in to_him(talks[s["id"]])} if s["id"] in talks else gone)
def questions():
  """Each question to this person in the sessions that he follows, the one to which he turned first, then those of the session in view."""
  those = [types.SimpleNamespace(talk=t, key=f"{t.id} {q['name']}", takes=None, **q) for t in talks.values() for q in to_him(t)]
  gone = {(w.get("in"), w.get("name")) for w in on_way("answer")}
  return show("questions", sorted((q for q in those if (q.talk.id, q.name) not in gone), key=lambda q: (q.key != choice.up, q.talk.id != view.id, q.at))) or []

def on_card():
  """The questions as the card has them. A kit can put one of its own first, as one that is over: its takes() gets the answer, or None when all stays."""
  return show("on card") or []

def still(f):
  """Work something out once for as long as no word came and nothing else asked for the frame. What calls given() or look() takes none of it: only a drawn one asks the daemon again."""
  got = types.SimpleNamespace(at=None, of=None)
  @functools.wraps(f)
  def gives():
    if got.at != (me.seq, view.id): got.at, got.of = (me.seq, view.id), f()
    return got.of
  return gives
def is_a(kind, o): return getattr(o, "kind" if isinstance(o, Act) else "sort", "") == kind
def is_step(each):
  """What stands in one row with the work around it: a program that ended, what furb read for it, and what agents said to each other, but for a question to this one."""
  if isinstance(each, Act): return each.kind == "reply" and each.end is not None and each.place < 1 << 60
  return each.sort == "note" and each.sign in ("came", "gave") or each.sort == "talk" and not each.ask and each.to != "itself" and each.who[:1] != "@" and (not each.own or each.to[:1] not in ("", "@"))
@still
def cleared():
  """The last /clear of a person, or its cut where only that is here: the talk begins anew below it at once, though the past is cut only as the program there ends."""
  asks_ = lambda o: is_a("run", o) and o.code.strip() in ("__builtins__['clear']()", "clear()") and not o.fault
  return max((o for o in view.talk.log if (asks_(o) or getattr(o, "sign", "") == "anew") and view.talk.past(o.row)), key=lambda o: (isinstance(o, Act), o.row), default=None)
def hides(): return (c := cleared()) and view.older < c.row and c  # what stands above it is out of sight until he goes there
def stays(o):
  """Whether a thing of the log is on the page. What ran on through a /clear is, but nothing of the command itself."""
  if not view.talk.past(o.row) or not (c := hides()): return view.talk.past(o.row)
  return o is not c and (o.row > c.row or isinstance(o, Act) and (not o.end or o.end > c.at)) and getattr(o, "sign", "") != "anew"
@still
def settled():
  """The rows of the page in their order, the key of each, and those from the first reply on that is written or runs. What the agent did between two words to a person is one row, a list."""
  rows, bad = [], lambda each: isinstance(each, Act) and bool(unwritten(each))
  log, said, puts, first = [*filter(stays, view.talk.log)], {}, {}, 2 << 60
  for o in reversed(log):  # first: where the first thing stands that came of the next reply
    if is_a("reply", o): first = min(o.place, said.get(o.key, o.place)) if o.code or o.error or o.end is None else first
    elif o.who[:1] == "@" and isinstance(o, Said): puts[o.key] = first, 0
    elif isinstance(o, Said): said[o.by] = o.place
  for each in sorted(log, key=lambda o: puts.get(o.key, (o.place, 1))):  # so what runs stands last, below the words that asked for it
    if isinstance(each, Act) and (each.place < 1 << 60 or for_itself(each)) and show("empty", each) or isinstance(each, Said) and (each.sort in ("told", "stop", "pause", "resume") or each.to == "itself") and show(each.sort, each) is None: continue
    if is_step(each):
      if rows and isinstance(rows[-1], list) and bad(each) == bad(rows[-1][-1]): rows[-1].append(each); continue
      each = [each]
    rows.append(each)
  at = next((n for n, each in enumerate(rows) if is_a("reply", each)), len(rows))
  return rows[:at], [*map(key_of, rows[:at])], rows[at:]
def last_rows(): return [x for each in settled()[2] for x in (show("spread", each) if isinstance(each, Act) else [each])]  # with each word that came since
def page(): return [*settled()[0], *last_rows()]
def key_of(each): return each[0].key if isinstance(each, list) else each.key
def on_page(key_): return next((row_ for row_ in page() if any(s.key == key_ for s in (row_ if isinstance(row_, list) else [row_]))), None)
def page_keys(): return [*settled()[1], *map(key_of, last_rows())]

# What a person writes behind a slash.

def lacks_(c, needs): return f"/{c['name']} needs {' and '.join(needs)}: {c['about']}"
def as_call(c, rest):
  """A command of a session as the program that it is, and the words that it still needs."""
  every = {w["name"]: w for w in c.get("words", [])}
  got, named = parted_words(rest, every)
  def typed_(name, said):
    if said in ("yes", "on", "no", "off") and said not in every[name].get("choices", []): return str(said in ("yes", "on"))
    return said if re.fullmatch(r"-?\d+(\.\d+)?", said) and every[name].get("type") != "str" else repr(said)
  words_ = [*[typed_(*each) for each in got.items()], *[f"{name}={typed_(name, said)}" for name, said in named.items()]]
  return f"{c['name']}({', '.join(words_)})", [name for name, w in every.items() if w.get("must") and name not in {**got, **named}]
def commands(): return view.talk.state.get("commands", [])
def order(line):
  """Do a line that begins with a slash: a command of the window, or one of a kit, which runs in the session."""
  name, _, rest = line[1:].partition(" ")
  deeds = state("deeds", used=[])  # what he does by a command, the newest first: a list with no letters begins with it
  deeds.used = [name, *[n for n in deeds.used if n != name]][:9]
  if own := doors.get(("command", name)):
    got, named = words(own[-1][1], rest)
    return guarded(own[-1][0], f"/{name}", lambda: own[-1][1](*got, **named))
  if not commands(): view.talk.orders.append(line); return notice(f"/{name} waits until the session has begun", "dim")
  if not (c := next((c for c in commands() if c["name"] == name), None)): return notice(f"no command is named /{name}", "warn")
  code_, needs = as_call(c, rest)
  if needs: return notice(lacks_(c, needs), "warn", of="order")
  run(code_)

# What comes in, and what goes out.

def hears(said):
  (kind, x), = said.items()
  match kind:
    case "hello":
      me.who, me.home, me.root, me.offset = x["you"], x["home"].rstrip("/"), x["root"], x["zone"]
      me.own = me.own or me.root
      me.newer = me.root if me.root != me.own else me.newer  # a newer furb was installed below this window. One that it knew of stays, since the daemon names it only after the kits
      me.folder = me.folder or me.home  # on another machine he begins at his home there
      marked.had.clear()
    case "state":
      if x["does"] not in ("works", "waits", stands.get(x["id"], x)["does"]): me.spent = 0  # it shows at once, also where nobody was for long
      stands[x["id"]] = x
      if x["id"] in left: return  # it was on its way
      t = talks.setdefault(x["id"], Talk(x["id"]))
      t.stand(x)
      if x["commands"] and x["id"] == view.id: those, t.orders = t.orders, []; [his(order, line) for line in those]
      if me.opens in (x["id"], x["name"]) and me.opens: me.opens = ""; goes_to(x["id"])
    case "rows" if x["in"] not in left: pages(x)
    case "grows" if x["in"] in talks: talks[x["in"]].grows(x["name"], x["from"], x["text"], x.get("thinks", False))
    case "sessions": lists(x)
    case "notes": me.seq -= all(k.partition(".")[0] in ("window", "seen") for k in x); me.notes.update(x | {w["name"]: w["value"] for w in on_way("note")})  # what he wrote here since then is newer
    case "settings" if x.get("in", "") in ("", view.id):
      me.settings, me.wrong = x["keys"], x["wrong"]
      if had := seen.get(json.dumps(["settings", view.id, {}])): had["got"] = x
      stands_ = {f"{file}:{line} counts as not there: {why}" for file, line, why in me.wrong}
      keeps_notices(lambda n: n[0] in stands_ or " counts as not there: " not in n[0])  # he repaired it
    case "people": me.people, me.may = x, next((p["may"] for p in x if p["name"] == me.who), me.may)
    case "accounts":
      me.accounts = x
      for asked_, had in seen.items():
        if asked_.startswith('["models"'): had["at"] = -99  # who is signed in says which of them are ready
    case "kits":
      for each in x:  # that of a newer furb calls what only its own window has
        if me.root != me.built and each["folder"] == f"{me.root}/kits/{each['name']}": each["window"] = own_kits.get(each["name"], "")
      me.kits.update({each["name"]: each for each in x}); takes_kits()
    case "newer": me.newer = x
    case "removed":
      drops(x)
      if x == view.id and x in [w.get("in") for w in on_way("remove")]: view.id, view.talk, me.begins = "", Talk(""), None; view.was and goes_to(view.was.pop().id, back=True) or asks_all()
      elif x == view.id: stands[x] = {**view.talk.state, "does": "ended", "gone": True, "since": me.now, "runs": [], "asks": [], "held": []}; view.talk.stand(stands[x])  # somebody else did it, so what he reads and writes here stays until he goes
    case "notice": notice(x, "warn", 30)
    case "kept" if s := sent.get(x["key"]):
      s.got, s.row = True, x["row"] and x["row"] + (s.line["do"] == "run")  # his program begins in the row behind the one that asks for it, which no window gets
      if s.line["do"] != "run" and (s.line["do"] not in ("say", "ask") or not (t := talks.get(s.line.get("in"))) or s.row and s.row in t.here): answered(x["key"], None)  # a run is given once more at its end, with what it printed
    case "given": answered(x["key"], x["value"])
    case "refused": why = x["why"].rstrip(); answered(x["key"], x.get("printed") or None, re.sub(r"^(furb\.)?Refused: ", "", why.split("\n")[-1]) if why[:10] == "Traceback " else why)  # of a program that raised its last line is the reason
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
  if s.then: his(s.then, value, why) if s.acted else s.then(value, why)
  elif why: emit("not taken", s.line, why); notice(f"not done: {why}", "bad", 30)
def lists(those):
  """How sessions stand that changed. One that asks him is followed, whatever project is open, so that its question stands here whole."""
  me.seq -= all(stands.get(x["id"], {}).get(k) == v for x in those for k, v in x.items() if k not in ("last", "said", "used", "cached", "written", "lasts", "cost"))
  for x in those:
    if x["id"] not in talks or x["id"] not in stands: stands[x["id"]] = x
    else: stands[x["id"]] = {**stands[x["id"]], **x}
    if x["id"] not in talks and asks_him(stands[x["id"]]): follows(x["id"], 0)
def links():
  """The link stands, for the first time or again: follow each session after the last row that is here, and say again what has no answer."""
  if view.id and me.why and me.now - me.since >= 2: notice(f"The session is here again after {seconds(me.now - me.since)}. What had stopped it: {me.why}", "dim", 20)
  me.linked, me.why, me.told = True, "", 0
  for k, s in [*sent.items()]:
    if s.line["do"] not in ("open", "sessions", "settings"): do("send", s.line)
    else: sent.pop(k)
  for id in talks: follows(id)
  asks_all()
  if view.id: asks_settings()  # a file can have changed while no daemon was there
  if me.opens and not view.id: send("open", me.opens, after=None, most=200, then=lambda got, why: why and do("quit", why))
def asks_all(): send("sessions", "", then=listed_, folder=None, ended=False)
def asks_settings(): send("settings", then=lambda got, why: got and hears({"settings": got}))
def listed_(got, why):
  """The sessions are here. A window with no name takes the one that he had last in this folder, else that of somebody else, and begins one where none is."""
  lists(got or [])
  if view.id or me.opens or me.begins: return
  me.begins = True
  those = [s for s in got or [] if s["folder"] == me.folder and s["by"][:1] == "@" and s["does"] != "ended"]
  if those: goes_to(max(those, key=lambda s: (s["by"] == me.who, max((s.get("said") or {}).get("at", 0), s["born"]), s["last"]))["id"])  # where words came last or what he began last, whatever ended since in another one
  else: begins()
def begins(name="", model="", folder="", then=None):
  """A new session, which is in view as soon as it stands, in the folder of the one that he sees."""
  def stands_(got, why):
    if why: me.barred = why; return notice(f"no session begins: {why}", "bad", 60)
    lists([got]); goes_to(got["id"])
    if then: then()
  send("begin", "", then=stands_, folder=folder or in_view().get("folder") or me.folder, name=name, model=model)

def receive(kind, *x):
  me.acting = kind in ("key", "type", "paste", "click", "menu", "caret", "marked", "bar", "pull", "edited")
  if me.acting or kind in ("wheel", "draft", "seeks", "fills", "spans", "older", "focused", "size", "rest"): me.near = me.touched = me.now
  if me.acting: me.focused, me.marks, me.held, notices[:] = me.focused or not me.parts, kind == "marked", 0.0, [n for n in notices if n[1] != "bad"]  # his next act ends it
  match [kind, *x]:
    case ["open", about]:
      me.__dict__.update({k: about[k] for k in ("id", "folder", "width", "height", "cell")}, wide=about["width"], opens=about.get("session") or "", off=dict.fromkeys(about.get("off") or ()), built=about.get("root"), bare=me.now + about["bare"] if about.get("bare") else 0.0, at=about.get("at") or "", far=about.get("far"), parts=about.get("parts"), began=me.now, since=me.now, heard=me.now, held=me.now + 0.6 if about.get("session") else 0.0, waits=about.get("waits"))
      for line in me.waits or (): waits_for_it(line)
    case ["linked"]: links()
    case ["lost", why]: me.since = me.now if me.linked else me.since; me.linked, me.why = False, why
    case ["told", said]: me.heard = me.now; me.seq += "grows" not in said; guarded("furb", "a line of the session", hears, said)
    case ["size", wide, high]: me.wide, me.height = wide, high; me.laid.clear()
    case ["cell", size]: me.cell = size
    case ["laid", those, skip, rows, hits, *room]:
      if not me.laid: me.near = me.now  # what is measured first moves the bar, so it shows at once
      me.laid.update(those); me.skip, me.rows, me.hits, me.room = skip, rows, hits, *(room or [me.height - 6])
    case ["paper", color]: me.paper = color
    case ["focused", value]: me.focused = bool(value)
    case ["note", said]: notice(said, "bad", 30)
    case ["release" | "releases", *_]: me.releases = True
    case ["key", name]: strikes(name)
    case ["type", said]: strikes("type", said)
    case ["paste", said]: strikes("paste", plain(said.replace("\r\n", "\n").replace("\r", "\n")))
    case ["click", name, *how]: emit("held", "click"); presses(name, *how)
    case ["rest", name, *_]: me.rests = name
    case ["wheel", name, on_, *many]:
      me.turned = (many or [3])[0]
      rows, v = -me.turned if name == "wheelup" else me.turned, holder()
      if not (v.room and v.wheel(rows) is not False) and not any(v.stands() and v.name == on_.removeprefix("tell ").split(" ")[0] and v.wheel(rows) is not False for v in views()) and not any(guarded(kit, name, f, rows) is not False for kit, f, _ in reversed(doors.get(("wheel", on_.removeprefix("tell ").split(" ")[0]), []))): strikes(name)
    case ["goes"]:
      keeps_state()
      if (me.unkept or not me.linked) and (left := show("left")): do("act", {"leaves": left})  # it stands in his terminal then
    case ["line", name, value] if each := beside_it.get(name): guarded(each.kit, name, each.heard, value)
    case ["ended", name, why] if each := beside_it.get(name): each.why, each.ends = why, True; guarded(each.kit, name, each.heard, None)
  if kind != "told": emit(kind, *x)
  me.acting = False

def not_yet():
  """Whether the first page waits for the session that he named, 0.6 s at most. The terminal keeps what stood there, so a new window shows no page that is not his."""
  return not me.began or me.now < me.held and not me.drawn and not (view.talk.come and view.talk.state)
def draw():
  """The page as a tree, or None when nothing changed that must show now: what others write shows five times a second."""
  waits()
  if me.late is not None: again(1); emit("held", "")
  if not_yet(): return again(me.held - me.now)
  if me.linked and me.focused:  # somebody looks, and the daemon counts him as gone 35 seconds after this line
    if not before(me.told + 25): me.told = me.now; send("here", ""); again(25)
  alone_ = not before(max(me.touched, me.began) + 600)
  if (pace_ := 0.1 if me.far or alone_ else 1 / 30) != me.pace: me.pace = pace_; do("pace", pace_)
  rest_ = max(0.2, min(me.spent / 3e7, 20) * alone_)  # so frames that nobody sees take a third of a percent of a core
  if me.now < me.drawn + rest_ and (alone_ or me.near != me.now and not me.dirty): me.due = min(me.due or 1e300, me.drawn + rest_); return None
  keeps_notices(lambda n: n[2] > me.now)
  if me.bare and not before(me.bare): me.bare = 0.0; takes_kits()
  if notices: again(min(n[2] for n in notices) - me.now)
  if (theme := show("theme")) != me.theme:
    me.theme = theme
    do("theme", {**theme, **{f"{name}-air": look_[3:] for name, look_ in theme.items() if look_[:3] == "on:"}})  # each paper is an ink too
  status = show("status")
  if me.parts: show("parts")
  side = None if me.parts else show("side")
  if (wide := me.wide - (side[1].get("w", 0) if side else 0)) != me.width: me.width = wide; me.laid.clear()
  tree = None if me.parts else show("screen") or text("no widget draws the screen")
  if side: tree[1]["grow"] = True; tree = row(tree, behind(side) if keys.on and getattr(one(keys.on), "over", False) else side)
  if painted: forgets()
  if status and status[:2] != me.status:
    me.status = status[:2]
    do("act", {"status": [status[0], base64.b64encode(homed(status[1]).encode()).decode()]})
    do("act", {"title": f"{homed(status[1])} · furb"})
  if view.id != me.back: me.back = view.id; do("act", {"opens": view.id})  # it comes back where the terminal opens its windows again
  if status and status[2:] and status[2] != me.asked:
    me.asked = status[2]
    if not me.focused: do("act", {"notify": status[3]})
  if me.dirty and view.id:
    do("keeps", {"key": f"{me.id}.kept", "do": "note", "name": f"window.{view.id}", "value": kept_now()})  # window.rs has it at once, for a step that is cut before the daemon has it
    if me.now - me.saved >= 0.3: keeps_state()
    else: again(0.3)
  me.drawn = me.now
  return tree
