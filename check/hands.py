"""What a key, a press or a word does: the widgets alone before a small daemon.

uv run -q --no-project -p 3.14 python -B check/hands.py [--all] [--once] [LAW ..]    without planted faults, which GitHub plays each night and --all plays here. A LAW by its name has its own, but for --once

A law takes `h`, a window that just opened, or `hand` to open its own. `h.NAME` is any name of the widgets, and `h.beside()` another window of his. It acts as he does, by `h.key("ctrl+p")`, `h.types("go")` or `h.press("Send").rest()`, and looks at `h.page`, `h.draft` and `h.said`. A change of `h.gives` is asked for after `h.rest(70)` and shows with the rest after it. `setting()` knows what `h.told(settings={"in": "main", "keys": [..], "wrong": []})` said. It is red with each fault over it, `@law(old, new)`. A kit outside plays its own by `hands.prove(LAWS)`."""
import ast, builtins, dis, functools, hashlib, itertools, json, multiprocessing, os, pathlib, random, re, sys, time, tomllib, traceback, types

ROOT = pathlib.Path(os.environ.get("STILL") or pathlib.Path(__file__).resolve().parents[1])
Widgets = "crates/furb-client/widgets"
Input, Views, Parts, Window, Work, Side, News, Stops, Rests, Context, Ways, Tips, App, Settings = (f"{Widgets}/{name}.py" for name in "input views widgets window work side news stops rests context ways tips parts settings".split())
APP = {"opens": {"parts": True}}
PICTURE = {"images shown": {"frames": ["a"]}, "bytes": {"data": "iVBORwAAAAAAAAAAAAAAAAAABiAAAAI2", "sha": "1"}}
Choose, Images, Setup, Providers = (f"kits/{name}/window.py" for name in ("questions", "images", "setup", "providers"))
LAWS, compiles = [], builtins.compile
def drawing(): return [*sorted((ROOT / Widgets).glob("*.py")), *sorted(ROOT.glob("kits/*/window.py"))]  # each file that draws
kept = functools.lru_cache(None)(compiles)  # all hands read the same texts
builtins.compile = lambda text, name, mode="exec", *x, **more: (kept if isinstance(text, str) and not x and not more else compiles)(text, name, mode, *x, **more)

@functools.lru_cache(None)
def text_of(file): return (ROOT / file).read_text() if (ROOT / file).is_file() else ""
def stands(file, old): return text_of(file).count(old)
DRAWS = [str(file.relative_to(ROOT)) for file in drawing()]

def law(*faults, kits=(), **opens):
  """A law, the faults that it alone sees, each old text with its new one, where the last with none and each in a list go, the kits that are on, and what `h` opens with. An old text that stands in two files is named with its own: `(FILE, old, new)`."""
  plain, named = [one for one in faults if isinstance(one, str)], [one if isinstance(one, tuple) else ["", *[x for old in one for x in (old, "")]] for one in faults if not isinstance(one, str)]
  those = [(file or " or ".join(each for each in DRAWS if stands(each, old)) or "any file", old, new) for file, *pairs in (["", *plain], *named) for old, new in itertools.zip_longest(pairs[::2], pairs[1::2], fillvalue="")]
  def put(f): LAWS.append((f if f.__code__.co_varnames[0] == "hand" else functools.wraps(f)(lambda hand: f(hand(**opens))), those, kits)); return f
  return put
def drawn(node, on=""):
  """The rows of a tree of widgets, each as its pieces: a text with the word of its press and its look."""
  match node:
    case ["t", o, cell]: return [[(p[0], p[2] if p[2:] and p[2] else o.get("on") or on, p[1] if p[1:] else "") for p in (*o.get("lead", ()), *cell, *o.get("right", ()))]]
    case ["c", o, those]: return [row for one in those for row in drawn(one, o.get("on") or on)]
    case ["r", o, those]: return [sum(parts, []) for parts in itertools.zip_longest(*(drawn(one, o.get("on") or on) for one in those), fillvalue=[])]
    case ["b", o, one]: return drawn(one, o.get("on") or on)
    case ["f", _, those]: return [row for _, one in those for row in drawn(one)]
    case ["o", _, one]: return drawn(one, on)
    case ["e", o, value, *_]: return [[(value or o.get("hint", ""), o.get("on") or on, "")]]
  return []

def nodes(node, of="t"):
  own = [node] if isinstance(node, list) and len(node) > 1 and node[0] in [*of] and isinstance(node[1], dict) else []
  return own if own and node[0] == "t" else own + [x for one in (node if isinstance(node, list) else node.values() if isinstance(node, dict) else ()) for x in nodes(one, of)]

HELLO = {"you": "@ada", "owner": True, "build": "b", "root": "/furb", "home": "/home/ada", "zone": 0}
NO_FINDS = {"import found": {"those": [], "servers": ".mcp.json", "judge": ""}, "import sessions": []}
class Hand:
  """A window on one session, `main`, whose clock moves by steps, and its daemon, which answers at once but while `deaf`."""
  deaf, first = False, None  # first: its first page
  def __init__(self, change=(), kits=(), notes=None, waits=(), wide=120, high=40, opens={}, late=None, **stands):
    self.change, self.now, self.n, self.row, self.tree, self.said, self.did, self.faults, self.to = change, 1.8e9, 0, 0, None, [], [], [], []
    self.notes, self.rows, self.sessions, self.gives, self.settings, self.others = {"side first": True} if notes is None else notes, {}, {}, {}, [], []
    self.gives["models"] = [{"name": name, "kit": "furb", "efforts": levels, "window": 200000, "version": "", "by": "ada", "why": ""} for name, levels in (("opus", ["low", "medium", "high", "max"]), ("swift", ["low", "high"]), ("tiny", []))]
    self.stands("main", **stands)
    sys.modules["_furb"] = types.SimpleNamespace(library=lambda name: b"")
    self.kernel = sys.modules["kernel"] = types.ModuleType("kernel")
    exec(compile(self.text(f"{Widgets}/kernel.py"), "kernel", "exec"), vars(self.kernel))
    names = sorted((one.name for one in (ROOT / Widgets).glob("*.py") if one.name != "kernel.py"), key=lambda name: (name != "window.py", name != "widgets.py", name))
    self.kernel.begin("".join(f"\f{name}\n{self.text(f'{Widgets}/{name}')}\n" for name in names))
    self.furb = self.kernel.furb
    self.own = next(space for kit, _, _, f, _ in self.furb.made if kit == "furb" and "laid_out" in (space := getattr(f, "__globals__", {})))
    self.step(["open", {"id": f"w{id(self):x}", "session": "", "at": None, "folder": "/home/ada/room", "width": wide, "height": high, "cell": [10, 20], "waits": [*waits], **opens}])
    if late is not None: self.holds("settings")  # his settings come behind all else, or never
    self.links({"kits": [self.kit(pathlib.Path(kit).name.removeprefix("furb-"), self.text(f"{at}/window.py"), settings={name: one["default"] for name, one in tomllib.loads(self.text(f"{at}/kit.toml")).get("settings", {}).items() if "default" in one}) for kit in kits for at in [kit if "/" in str(kit) else f"kits/{kit}"]]})
    if late: self.early = str(self.tree); del self.hears; self.sets(*late)
    self.rest()
  def __getattr__(self, name): return vars(self)["own"][name]  # a name of the widgets
  def beside(self):
    """Another window, which begins with what this one told."""
    one = Hand(self.change, notes={**self.notes}); one.now = self.now; return one
  @staticmethod
  def kit(name, window="", **more): return {"name": name, "title": name.capitalize(), "about": "A kit", "on": True, "window": window, "settings": {}, "folder": ""} | more
  def links(self, *told):
    """The link stands, also again. A kit of a law comes by brings(): nobody hears a door opened by own["draws"]."""
    self.deaf = False
    self.step(["linked"], *(["told", one] for one in ({"hello": {**HELLO, "now": self.now}}, {"notes": self.notes}, {"people": [{"name": "@ada", "may": "command", "here": True, "faces": 1, "gone": 0}]}, *told)))
  def sets(self, *those): self.settings = [*those]; self.told(settings={"in": "main", "keys": self.settings, "wrong": []}); return self
  def brings(self, **kits):
    self.links({"kits": [self.kit(*each) for each in kits.items()]}).rest()
  def text(self, path):
    text = (ROOT / path).read_text()
    for old, new in [(old, new) for file, old, new in self.change if file == path]:
      if text.count(old) != 1: raise LookupError(f"the place of a planted fault stands {text.count(old)} times in {path}: {old}")  # no AssertionError, which would say that a law saw it
      text = text.replace(old, new)
    return text
  def step(self, *events, far=0.12):
    while True:
      self.now, self.n = self.now + far, self.n + 1
      made = json.loads(self.kernel.step(json.dumps([self.now, self.n, events])))
      self.tree = made["page"] or self.tree
      self.first = self.first or made["page"]
      self.faults += [said for said, *_ in self.notices if " failed: " in said and " of bad " not in said and said not in self.faults]
      assert not self.faults, self.faults
      events, far = [["told", one] for kind, one, more in made["calls"] for one in (self.hears(one) if kind == "send" and not self.deaf else self.did.append([kind, one, more]) or ())], 0.01
      if not events: return
  # What he does.
  def wheels(self, way, on="", n=1, around=()): return self.step(["wheel", f"wheel{way}", on, n, [*around]])
  def key(self, *names):
    for name in names: self.step(["key", name])
  def enter(self): self.key("enter")
  def clears(self): self.key("super+a", "backspace")
  def types(self, said):
    for sign in said: self.step(["type", sign])
  def sends(self, said): self.types(said).enter()
  def finds(self, said, n=0, look=False):
    """The word of the press where a text stands on the page, in its nth place, or its look."""
    those = [piece[1 + look] for row in drawn(self.tree) for at in [("".join(one[0] for one in row)).find(said)] if at >= 0 for piece in [next(one for k, one in enumerate(row) if sum(len(x[0]) for x in row[:k + 1]) > at)]]
    assert len(those) > n, f"{said!r} stands nowhere:\n{self.page}"
    return those[n]
  def sees(self, *words, no=()):
    page = self.page; wrong = [w for w in words if w not in page] + [w for w in no if w in page]; assert not wrong, f"{wrong}\n{page}"
  def shows(self, *words, no=()): self.rest().sees(*words, no=no)
  def told(self, **told): self.step(["told", told])
  def looks(self, on=""): self.step(["focused", on])
  def goes(self, name):
    if name not in self.sessions: self.stands(name).state(name)
    self.goes_to(name); self.rest()
  def clicks(self, on, since=1): self.step(["click", on, 1, 1, since])
  def press(self, said, n=0): self.clicks(self.finds(said, n))
  def unders(self): return self.lays(0, [["under", 30], ["under high", 9]]).key("down", "down")
  def drafts(self, said): assert self.draft == said, self.page
  def points(self, on): return self.step(["rest", on, 1, 1])
  def over(self, on): return next(o["over"] for _, o, *_ in nodes(self.tree, "tr") if o.get("on") == on)  # what a row has while the pointer is on it
  def menu(self, on=""): self.step(["menu", on, 5, 5])
  def rest(self, far=1.0):
    me = self.me
    if not me.next and (me.due or 1e300) < self.now + far: self.step(far=max(me.due - self.now, 0.01))
    self.step(far=far / 2).step(far=far / 2)
  def lays(self, skip=0, tall=None, far=1): self.step(["laid", tall or [*self.laid.items()], skip, [0], 0, 34], far=far)
  def lies(self, turns=1):
    """The painter says how tall each part of the talk is, each text in a row of its own: the rows that he then sees."""
    rows = lambda node: "\n".join("".join(one[0] for one in row) for row in drawn(node)).split("\n")
    for _ in range(turns):
      _, o, made = talk = nodes(self.tree, "f")[0]; at = [key for key, _ in made].index(o["first"]) if o["first"] else 0
      below = max(0, len(rows(["f", o, made[at:]])) - 34) if o["first"] else o["skip"]
      self.laid = {key: len(rows(node)) for key, node in [*made, *o["far"], *((one[1]["named"], one) for one in nodes(talk, "c") if "named" in one[1])]}
      self.lays(below)
    return rows(talk)[:-below or None][-34:]
  @property
  def page(self):
    """The page as text, with no row wrapped. What comes by itself stands behind h.rest()."""
    return "\n".join("".join(one[0] for one in row).rstrip() for row in drawn(self.tree)).replace("\u00a0", " ")
  def high(self): return self.tall(self.one("Config").draw(), 82)
  @property
  def feed(self): return nodes(self.tree, "f")[0][1]
  @property
  def foot(self): return self.page.rstrip().rpartition("\n")[2]
  def lit(self):
    return next((node[1].get("on") for node in nodes(self.tree, "tcr") if node[1].get("fill") == "mark"), None)
  @property
  def draft(self): return self.whole()
  def stands(self, name, /, **words):
    self.sessions[name] = {"id": name, "name": name, "project": "p", "folder": "/home/ada/room", "top": words.get("folder", "/home/ada/room"), "by": "@ada", "does": "rests", "why": "", "since": self.now, "began": self.now, "born": self.now, "last": self.now, "first": "", "said": None, "question": "", "model": "opus/high", "used": 1000, "cached": 0,
      "window": 200000, "cost": 0.0, "cwd": "/home/ada/room", "runs": [], "asks": [], "owes": [], "held": [], "clock": None, "commands": [], "row": 0, "read": 1 << 30, "unread": [], "cuts": []} | words
  def knows(self, far=0): self.told(sessions=[self.brief(name) for name in self.sessions]); far and self.rest(far)
  def offers(self, name): self.gives["begin"] = self.brief(name)
  def brief(self, name): return {k: v for k, v in self.sessions[name].items() if k not in ("cwd", "runs", "asks", "owes", "held", "clock", "commands", "row", "read", "unread", "cuts")}
  def state(self, name="main", **words):
    if "asks" in words: words["question"] = "".join(q["text"] for q in words["asks"][:1])
    self.sessions[name].update(words, row=self.row)
    self.step(["told", {"state": self.sessions[name]}], ["told", {"sessions": [self.brief(name)]}])
  def makes(self, did, to="main", **words):
    self.row += 1
    self.rows.setdefault(to, []).append({"row": self.row, "at": self.now, "cause": self.row, "key": "", "left": 0, "did": did, **{k: v.replace("#", str(self.row)) if k == "name" else v for k, v in words.items()}})
    return self.row
  def halts(self, by, **how): return self.makes("call", name="stop#", kind="stop", by=by, **how)
  def tells(self, to="main", last=1): self.told(rows={"in": to, "rows": self.rows[to][-last:]})
  def at_once(self, does, far=1):
    """All of it comes in one step, so a long past costs one page."""
    told = []; self.step = lambda *events, **_: told.extend(events)
    does(); del self.step; self.step(*told, far=far)
  def begin(self, kind="reply", *words, by="", line=1, to="main", text=""):
    row = self.makes("call", to, name=f"{kind}#", kind=kind, by=by, line=line if by else None, words=[*words])
    self.tells(to)
    self.state(to, does="works", since=self.now, began=self.now if (own := self.sessions[to])["does"] == "rests" else own["began"], runs=[*own["runs"], {"name": f"{kind}{row}", "by": by, "since": self.now, "line": line, "text": text or str([*words, ""][0])[:200], "to": "", "limit": None, "usual": None, "stuck": None}])
    return f"{kind}{row}"
  def ends(self, one, value=None, to="main", **words):
    self.makes("ended", to, **{"name": one, "error": "", "value": value, "code": None, "fails": bool(words.get("error")), "stopped": "", "lines": len(value.split("\n")) if one[:4] == "bash" and isinstance(value, str) else 0, "gone": 0, "who": "", **words})
    self.tells(to)
    left = [run for run in self.sessions[to]["runs"] if run["name"] != one]
    self.state(to, runs=left, **({"does": "works"} if left else {"does": "rests", "since": self.now}), asks=[ask for ask in self.sessions[to]["asks"] if ask["name"] != one])
  working = property(lambda self: self.sessions["main"]["runs"])
  kept = property(lambda self: self.notes["window.main"]["drafts"])  # his draft with the daemon
  def stuck(self, why, **more): self.working[0]["stuck"] = why and {"why": why, **more}; self.state().rest()
  def fails(self, one, why): self.prints(one, "", fault={"line": 1, "why": why}); return self.tells()
  def prints(self, one, text, **how): return self.makes("told", name=one, text=text, **how)
  def opens_room(self): self.clicks("project /home/ada/room")
  def sayings(self): return [one["text"] for one in self.of("say")]
  def plays(self, code, did=""): return self.begin("run", code, "@ada", did)
  def files(self, *those): self.gives["paths"] = [*those]
  def in_order(self, *words): at = [*map(self.page.index, words)]; assert at == sorted(at), self.page
  def done(self, one, *value, **words): self.ends(one, *value, **words).rest()
  def takes(self, said, what="review of tests"): return self.types(said).rest().clicks(f"take {what}")
  def falls(self, more): at = self.me.drawn; self.step(["laid", [*self.laid.items()], 0, [0], 0, 34, more], far=0.016); return self.me.drawn > at
  def turned(self, names, n): return self.lays(0, [[name + end, tall] for name in names for end, tall in (("", 9), (" high", 4))], 0.12).wheels("down", "tell card", n)
  def commands(self, code, said): return self.ends(self.begin("run", code, "@ada", said))
  model_ = property(lambda self: self.gives["models"][0])
  def bash(self, command, by, line=1): return self.begin("bash", command, "", 600, ".", None, by=by, line=line)
  def changes(self, path):
    one = self.begin(); self.writes(one, f"await write({path!r}, '1')"); two = self.begin("write", path, "1", by=one); self.ends(two, lines=1).ends(one)
  def writes(self, one, code, to="main"): self.makes("wrote", to, name=one, text=code); self.tells(to)
  def grows(self, name, more, at=0, far=1.0): self.told(grows={"in": "main", "name": name, "from": at, "text": more}).rest(far)
  def replies(self, code):
    one = self.begin(); self.writes(one, code); return one
  def speaks(self, text, to="main", by="", line=1, who="", about=""): return self.makes("call", to, name="say#", kind="say", by=by, line=line if by else None, words=[who, about, text])
  def says(self, text, who="main", to="main", about=""):
    if who[0] == "@": self.makes("said", to, who=who, about=about, text=text, ask="")
    else: self.speaks(text, to)
    self.tells(to)
  def asks(self, text, *options, to="main", kind="", **form):
    """A question to people: its name. Each option is a label, or all that its form has."""
    form = {"kind": kind or ("one" if options else "text"), **({"options": [one if isinstance(one, dict) else {"value": one, "label": one} for one in options]} if options else {}), **form}
    one = f"ask{self.makes('call', to, name='ask#', kind='ask', by='', line=None, words=['@people', 'str', text, form])}"
    self.tells(to)
    self.state(to, does="asks", asks=[*self.sessions[to]["asks"], {"name": one, "to": "@people", "text": text, "at": self.now, "form": form}])
    return one
  def hears(self, line):
    do, key, name = line["do"], line["key"], (line.get("in") or "main").partition("@")[0]
    self.to.append((do, line.get("in")))
    if name not in self.sessions and "@" in line.get("in", ""): return []  # on a machine that nobody has reached yet
    line = {**line, **({"in": name} if line.get("in") else {})}
    given = lambda value: [{"given": {"key": key, "value": value}}]
    noted = lambda row: {"kept": {"key": key, "row": row}}
    last = lambda: [{"rows": {"in": name, "rows": self.rows[name][-1:]}}, {"state": self.sessions[name] | {"row": self.row}}, noted(self.row)]
    if do == "begin": assert all(isinstance(line[k], str) for k in ("folder", "name", "model")), line  # the daemon takes no other
    if do in ("say", "answer", "run", "ask", "set", "back", "begin", "end", "remove", "name", "restart"): self.said.append({k: v for k, v in line.items() if k != "key"})
    match do:
      case "sessions": return given([self.brief(one) for one in self.sessions])
      case "open":
        rows = [row for row in self.rows.get(name, []) if row["row"] > (line["after"] or 0)]
        few = rows if line["after"] else rows[::-1][:line["most"]][::-1]
        return [{"state": self.sessions[name]}, {"rows": {"in": name, "rows": few, "first": len(few) == len(rows)}}, *given(None)]
      case "note": self.notes[line["name"]] = line["value"]; return [noted(0)]
      case "settings": return given({"in": name, "keys": self.settings, "machines": self.others, "wrong": [], "script": self.gives.get("script", "")})
      case "say":
        self.makes("said", name, key=key, who="@ada", about="", text=line["text"], ask=""); own = self.sessions[name]
        if own["does"] == "rests": own |= {"does": "works", "since": self.now, "began": self.now}
        return last()
      case "answer":
        own = self.sessions[name]; own["asks"] = left = [ask for ask in own["asks"] if ask["name"] != line["name"]]
        if not left: own |= {"question": "", "does": "works" if own["runs"] else "rests", "since": self.now}
        self.makes("ended", name, name=line["name"], error=line.get("refused", ""), value=line.get("value"), code=None, fails="refused" in line, lines=0, gone=0, who="@ada")
        return last()
      case "run" | "back" | "name" | "end": self.row += 1; return [noted(self.row)]
      case "set":
        self.settings = [k | ({"value": k["default"], "file": None} if line["value"] is None else {"value": line["value"], "file": ["/home/ada/.furb/furb.toml", 1]}) if k["key"] == line["name"] else k for k in self.settings]
        return given(None)
      case "past":
        rows = [row for row in self.rows.get(name, []) if row["row"] < line["before"]]
        return given({"in": name, "rows": rows[-line["most"]:], "first": len(rows) <= line["most"]})
      case "look": return given(self.gives.get(f"{line['kit']} {line['name']}"))
      case "context": return given([one for n, one in enumerate(self.gives.get(f"{do} {line['upto']}" if line.get("upto") else do, [])) if line.get("part") in (None, n)])
      case _: return given(self.gives.get(do, [] if do in ("sent", "paths", "models") else None))
  def refuses(self, do, why, first=lambda: 0):
    hears = self.hears; self.hears = lambda line: (first(), [{"refused": {"key": line["key"], "why": why}}])[1] if line["do"] == do else hears(line)
  def holds(self, do="begin"):
    """These lines, which nobody answers until `del h.hears`."""
    hears, held = self.hears, []; self.hears = lambda line: held.append(line) or [] if line["do"] == do else hears(line); return held
  def refused(self, line, why="no"): self.told(refused={"key": line["key"], "why": why})
  def begun(self, line, name="new", at="box"): self.stands(name, name=f"main@{at}", at=at).told(given={"key": line["key"], "value": self.brief(name)}); self.rest()
  def machines(self, *names): self.me.machines = self.others = [*names]
  def last(self, did="say"): return self.of(did)[-1]
  def of(self, do): return [line for line in self.said if line["do"] == do]
  def asked(self, what): return [one for kind, one, _ in self.did if kind == what]
  def parts(self):
    all_ = {}
    for one in self.asked("act"): all_ |= one.get("parts", {}) if isinstance(one, dict) else {}
    return {key: said for key, said in all_.items() if said is not None}
  def accounts(self, *limits): self.me.accounts = [{"name": "ada", "limits": limits}]; return self.counts()
  def counts(self): own = self.me.accounts; self.told(accounts=own); self.me.accounts = own; self.rest()
  def sent(self, do): return [line for line in self.asked("send") if line["do"] == do]
  def pages(self, rows, **how): self.own["pages"]({"in": "main", "rows": rows, **how})
  def in_rows(self): return str([said for key, said in self.parts().items() if key[:3] == "row"])
  def line(self, word): return next((r for r in self.page.split("\n") if word in r), "")
  def called(self): return [one["notify"] for one in self.asked("act") if "notify" in one]

def again(f):
  """What an act of his gives is the hand, so the next one goes on from it."""
  return functools.wraps(f)(lambda h, *x, **o: h if (got := f(h, *x, **o)) is None else got)
for name, f in [*vars(Hand).items()]: isinstance(f, types.FunctionType) and name[0] != "_" and name != "lit" and setattr(Hand, name, again(f))

def fault(f, kits, change=()):
  made = []
  try: f(lambda **how: made.append(Hand(change, kits, **how)) or made[-1])
  except Exception as why:
    if type(why) is LookupError: raise
    those = traceback.extract_tb(why.__traceback__); at = ([one for one in those if one.name == f.__name__] or those)[-1]
    return f"{pathlib.Path(at.filename).name}:{at.lineno}: {'' if isinstance(why, AssertionError) else type(why).__name__ + ' '}{str(why) or made and made[-1].page + str(made[-1].said)}"

def twice():
  """Each name that two files of the widgets define or one defines twice, and each press that two files name, of kits too."""
  at, defs = {}, set()
  for file in sorted((ROOT / Widgets).glob("*.py")):
    for node in ast.parse(file.read_text()).body if file.name != "kernel.py" else ():
      if hasattr(node, "name"): defs.add(node.name)
      for name in [node.name] if hasattr(node, "name") else [one.id for to in getattr(node, "targets", ()) for one in ast.walk(to) if isinstance(one, ast.Name) and isinstance(one.ctx, ast.Store)]: at.setdefault(name, []).append(file.name)
  for file in drawing():
    for names in re.findall(r'\bpress\(((?:"[a-z]+"(?:, )?)+)', file.read_text()):
      for name in re.findall("[a-z]+", names): at.setdefault(f"the press {name}", []).append(f"{file.parent.name}/{file.name}")
  return [f"{name} in {' and '.join(sorted(files))}" for name, files in at.items() if name != "_" and len(files) > 1 and (len({*files}) > 1 or name.isupper() and len(name) > 1 or name in defs)]

def early():
  """Where `[x[0]] * bool(x)` reads what `bool(x)` says is not there: Python works the left side out first."""
  return [f"{file.name}:{node.lineno}" for file in drawing() for node in ast.walk(ast.parse(file.read_text())) if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult)
    and isinstance(node.right, ast.Call) and getattr(node.right.func, "id", "") == "bool" and node.right.args and isinstance(x := node.right.args[0], ast.Name) and any(isinstance(one, ast.Subscript) and getattr(one.value, "id", "") == x.id and not isinstance(one.slice, ast.Slice) for one in ast.walk(node.left))]
def unknown(*kits):
  """The names that a file of a window, or the window.py of one of these kits, reads and nobody gives: window.py sees its own, a kit those of window.py, others all."""
  codes = lambda code: [code, *[inner for one in code.co_consts if isinstance(one, types.CodeType) for inner in codes(one)]]
  names = lambda file, *ways: {(one.argval, line) for code in codes(compile(file.read_text(), str(file), "exec")) for line, one in lined(code) if one.opname in ways}
  def lined(code):
    line = 0
    for one in dis.get_instructions(code): line = one.positions.lineno or line; yield line, one
  own = {file: {name for name, _ in names(file, "STORE_NAME", "STORE_GLOBAL")} for file in (*drawing(), *kits) if file.name != "kernel.py"}
  first, all_ = own[ROOT / Window], set().union(*(those for file, those in own.items() if file.parent.name == "widgets"))
  return sorted(f"{name} at {str(file).removeprefix(f'{ROOT}/')}:{line}" for file, those in own.items() for name, line in names(file, "LOAD_NAME", "LOAD_GLOBAL") if name not in (those if file == ROOT / Window else all_ if file.parent.name == "widgets" else first | those) and not hasattr(builtins, name) and name[:2] != "__" and (name, file.name) != ("settings", "window.py"))  # each kit has its own settings

def once(): return "--once" in sys.argv or len(sys.argv) < 2

def judged(n):
  """What breaks the law of this place, or which of its faults it does not see."""
  f, faults, kits = PLAYED[n]
  if why := fault(f, kits): return f"RED {f.__name__} | {f.__doc__}\n{why}"
  blind = [one for one in faults if stands(*one[:2]) != 1] or [one for one in faults if not once() and not fault(f, kits, [one])]
  return f"BLIND {f.__name__}: it does not see {blind or 'any fault, since none is planted'}" if blind or not faults else ""

def prove(laws=LAWS):
  """Plays these laws, or those that the command names, and says of each one that broke what stood there."""
  asked, begun, bad = [one for one in sys.argv[1:] if one[0] != "-"], time.monotonic(), 0
  if both := twice(): sys.exit(f"RED one name for two things: {', '.join(both)}. Whoever calls it gets the later one")
  if at := early(): sys.exit(f"RED what is not there is read all the same at {', '.join(at)}. Write [..] if x else [], in place of [..x[0]..] * bool(x)")
  if lost := unknown(): sys.exit(f"RED nobody gives these names to the file that reads them: {', '.join(lost)}")
  global PLAYED
  if not (PLAYED := [one for one in laws if not asked or one[0].__name__ in asked]): sys.exit(f"no law has the name {asked}: {', '.join(one[0].__name__ for one in laws)}")
  with multiprocessing.get_context("fork").Pool(max(4, os.cpu_count() // 2)) as pool:
    for said in filter(None, pool.imap(judged, range(len(PLAYED)))): bad += 1; print(said, flush=True)
  print(f"{len(PLAYED)} laws of the hand, {'whose faults still have their place' if once() else 'each with its planted faults'}, {bad} red, in {time.monotonic() - begun:.1f} s")
  sys.exit(bool(bad))

# What he writes.

@law('does_ == "words")', '0)', '(shown_ or does_ == "words" or not own_)', "1", (Input, ' else "fill', ' else "'))
def enter_gives(h):
  """While a question waits, card, input and foot agree on what enter gives: the lit answer, or what he wrote since."""
  two = [{"value": one, "label": one, "said": f"It is {one}"} for one in ("red", "blue")]
  h.asks("And now?", *two, free=True); h.rest(); assert nodes(h.tree, "e")[0][3] > 9  # no caret shows beside the lit answer
  assert all(node[1].get("fill") for node in nodes(h.tree, "tcr") if str(node[1].get("on")).split(" ")[0] in ("answer", "ownwords"))  # the whole row takes the press
  h.types("neither"); assert "› 3" in str(nodes(h.tree, "e")[0][1]["lead"])

@law("hasty(q) and not he_lit(q)", "0", "; chosen(q)", "; sends()", " and not marks")
def as_marked(hand):
  """A mark counts at once, as an app shows it. A second tap on Answer gives the next question nothing."""
  for marks in 1, 0:
    h = hand(); one = h.asks("Which?", *[{"value": one, "said": one} for one in "ab"])
    [h.clicks(f"{step} main {one} 2") for step in ("answer", "submits")[not marks:]]
    assert [each["value"] for each in h.of("answer")] == ["b"] * marks

@law('is_many(q) and he_lit(q)', '0', 'is_many(q) and he', 'he')
def kept_marks(hand):
  """What he marked goes out with the remark for which he clicks into the empty input. One tapped to read gives way to his words."""
  for kind, gives in ("many", ["blue"]), ("one", "small"):
    h = hand(); one = h.asks("Which?", *[{"value": each, "label": each, "said": "It is"} for each in ("red", "blue")], kind=kind, free=True); h.rest().clicks(f"answer main {one} 2")
    h.step(["caret", 0, "down"]).step(["caret", 0, "press"]).sends("small"); assert h.of("answer")[0]["value"] == gives, h.of("answer")

@law(' if k[0] != "esc esc"', (Input, "), line", "), *palette_, line"), wide=70, high=55)
def three_keys(h):
  """Below a question stand three keys at most, before he writes and after, and none of them stops the work."""
  h.begin(); h.asks("Which one?", "Postgres", "SQLite", free=True); h.rest()
  for said in ("", "neither of them"): h.types(said); assert "answer" in h.foot and not re.search("stop|palette", h.foot)

@law('plate(column(*told_), soft=False', 'column(*told_', 'sight.over = plate(', 'plate(', "lies_ and fresh_", "0", ["tall(said_, me.width) > ", '" " * bool(draft.text[:draft.caret][-1:].strip()) + ', 'r" +(?=[^\\s#]|$)" if draft.python else '])
def for_whom(h):
  """A press on whom his words go to lists the others first, and keeps what he wrote. With nobody else it says so."""
  h.files("src/", "a.py").says("Hi").clicks("others")
  assert re.search(r'"lift": true.{0,150}"fill": "quiet".{0,300}no other session', json.dumps(h.tree))
  assert "no other session" in json.dumps(over := h.feed["clear"]) and "b" == over[0], over; h.sends("/sessions"); assert 0 < h.page.find("esc ×") < h.page.find("no other session")
  h.key("esc")
  h.stands("judge").knows().types("look at it").clicks("others")
  h.key("enter", "end").press("@ files"); assert h.draft == "@judge look at it @" and "src/" in h.page
  h.key("ctrl+y"); h.fills("@judge\ndef f(): 0"); assert not h.addressed()[0]

@law("of(open_ones())), ", "of(stands.values())), ", 'top_of(s) != top_of', 'project_name(s) != project_name', 're.sub("[()]", "", what)', "what", 'f"session of {stands_in(s)}', '"session', (Side, 'every_session', 'stands.values', "place and ", "0 and "), (Input, 'rsplit', 'split'), [" if borne[end] == 1", ".replace(' ', chr(160))", 'name_of(id) if id in stands else ', 'm["id"] or '])
def like_named(h):
  """Two projects of one name are told apart by the folder above where one is named."""
  for one in "xy": h.stands(one, name="j of k", project=one, top=f"/home/ada/(o of {one})/room")
  h.stands("own", name="j of k")
  h.stands("old", project="old", top="/old/ada/room", does="ended").stands("gone", does="ended")
  h.knows(1); [h.stands(one, top=f"/{one}/app", does="ended") for one in ("one", "two")]
  h.types("@j").sees(*(f"session of {one}/room" for one in ("ada", "(o of x)", "(o of y)"))).press("session of (o of x)/room").types("Go").shows("send to j of k of (o of")
  h.enter(); assert [(one["in"], one["text"][:16]) for one in h.of("say")] == [("x", "@j of k (session")]; h.shows("sent to j of k of (o of x)/room").key("up"); assert h.whole() == h.last()["text"] and h.own["draft"].things, h.whole(); h.key("ctrl+u")
  for on, whom in ("j of k@(o of x)/room", "j of k of (o of x"), ("j of k@/home/ada/(o of y)/room", "j of k of (o of y"), ("j of k", "j of k  "), ("gone", "gone  "): h.state("main", does="waits", on=on).rest(1); assert re.search(rf"Waiting .*for {re.escape(whom)}", h.page), h.page
  h.says("Read @a.py and ask @j of k (session y of o of y/room)", "@ada").rest(); assert h.finds("j of k of (o of y)/room") == "goes y" and h.finds("a.py") == "file a.py"
  h.show_view("Sessions"); h.rest(1).sees("one/app", "two/app")

@law(', where)', ')', (Side, "> 1 ", "> 0 "), ["not where(each).endswith(end), ", 's.get("tree") != own.get("tree"), ', '(?:@{re.escape(stands_in(s))})?'])
def two_crews(h):
  """Two sessions of one name in two worktrees of a project bear the worktree wherever they are named, and the bare name is the one of his own."""
  h.stands("a", name="log").stands("b", name="log", tree="/home/ada/side", born=h.now + 9).stands("tui").knows(1)
  h.types("@log").sees("session of side", "session of room").types(" One").enter().types("@log@side Two").enter()
  assert [one["in"] for one in h.of("say")] == ["a", "b"]; h.state("main", does="waits", on="log@side").rest(1); assert re.search("Waiting .*for log@side", h.page), h.page
  h.state("main", tree="/home/ada/side", on="log@room").rest(1); assert re.search("Waiting .*for log@room", h.page), h.page; h.state("main", tree="").rest(1).show_view("Sessions"); h.shows("log@room", "log@side", no=["tui@"])

@law('or spot', 'or top', 'f"begins {key_}"', '"begins /"', 'those if needs(s))', 'those if 0)', 'me.now - aside.turned < STOOD: return  #', '0: return  #', '{was, *aside.late} & above', 'set()', '  if me.parts: return key_', '  if 0: return key_', '  if me.parts: return turns', '  if 0: return turns', 'aside.late = set()\n', 'pass\n', 'aside.goes else me.rests', 'aside.goes else 0', 'aside.kits = {}  #', 'pass  #', '+ 0.6 * (not name)', '+ 0.6', 'min(at, at + len(parts[all_.index(aside.shows)]) - high)', '0', 'called(s).removesuffix(f"@{s.get(\'at\')}")', 'called(s)', 'called(him).removesuffix(f"@{at}")', 'called(him)', "'stuck'}\"", "'is stuck'}\"", 'key_ * (key_ != was)', 'key_', '(*p, least=8', '(*p, least=99', '  if late: return\n', (Side, 'setdefault(key_,', 'setdefault(me.now,'))
def each_place(hand):
  """Each folder and each worktree is a card, closed it says who asks there. One is open at a time, and what closes above it waits until his pointer left the side. What opens low comes whole into sight. The second press of a double click does nothing. In an app all stand open but what he folds."""
  h = hand(); room, side = "project /home/ada/room", "project /home/ada/side"; h.stands("kid", by="main").stands("wing", tree="/home/ada/side", by="kid"); [h.stands(f"k{n}", by="main", since=h.now - 60) for n in range(6)]
  h.state("k5", does="asks", question="Which port?").knows(1).sees("?  room  k5 asks  ▸", "~/side", no=["kid", "wing"])
  out = lambda: h.step(["rest", "", 3, 3]); inside = lambda on: h.step(["rest", on, 119, 9]).rest(); open_ = lambda: [name for name in ("main", "wing") if f"near {name}'" in str(h.tree)]
  inside(room).clicks(room).clicks(room).shows("?  k5", "more ▸", "▾", no=[" k0"]); assert open_() == ["main"], h.page
  inside(side).clicks(side).rest(9); assert open_() == ["main", "wing"]; out(); inside(side).rest(9); assert open_() == ["main", "wing"]
  out().rest(0.2); assert open_() == ["main", "wing"]; h.step(["rest", "tell card", 3, 3]).rest(0.2); assert open_() == ["wing"] and h.notes["card"] == side[8:]
  h.offers("main"); h.press("New agent"); assert h.last("begin")["folder"] == "/home/ada/side"
  inside(side).clicks(side).rest(); assert open_() == [] and not h.notes["card"]; h.clicks(room).rest().clicks(side).rest().clicks(room).rest(); assert open_() == ["wing"]  # a press folds it at once
  h.stands("far", name="far@mini", at="mini", folder=(long_ := "/home/ada/" + "long" * 30)).knows(1).clicks(f"project mini{long_}").rest(); assert h.page.count("mini") == 1 and re.search(r"\n +mini  ….*\n.*\n +far  ", h.page), h.page
  h.stands("lonely", name="lonely@mini", at="mini", does="halted", why="No model", folder=long_).knows(1).sees("lonely stuck"); assert not re.search("lonely@mini(?! can)", h.page)
  out().rest().clicks(room).state("k0", does="works").rest(); inside(room).state("k0", does="rests", since=h.now).rest(12).sees(" k0").state("k1", does="works").shows("more  1 working ▸", no=[" k1"]).state("k2", does="asks", question="Which?").shows(" k2"); out().shows(" k1")
  h = hand(**APP); h.stands("wing", tree="/home/ada/side").knows(1); shut = lambda: [one["key"] for one in h.parts()["side"] if one["shut"]]; assert not shut(); h.clicks(side).rest(1); assert shut() == [side[8:]]
  h = hand(wide=130).stands("wing", tree="/w").knows(1); h.brings(git='@draws("card")\ndef _(below, s, *x): return [("✕ Builds for macOS on each push.", "bad")] * s.get("open", 1)').shows("✕ Builds for macOS"); says = lambda n: h.state("main", open=n).rest() and str(h.tree).count(room); had = says(1)
  for n in 0, 1: h.sessions["main"]["open"] = n; h.step(["rest", room, 119, 9], ["told", {"state": h.sessions["main"]}]); assert says(n) == had - 2 * n; out().rest(); assert says(n) == had - 2 + 2 * n
  h = hand(high=30); [h.stands(f"p{n}", folder=f"/p/f{n}", project=f"p{n}", born=n) for n in range(20)]; h.knows(1).wheels("down", "tell side", 99).sees("f5  ", "↑ 15 more").clicks("project /p/f0").shows("f0  now  ▾", "p0  ", "New agent", "↑ 16 more", no=["f5  "]).rest().clicks("project /p/f1").key("esc"); assert h.notes["card"] != "/p/f1"

@law('.removeprefix("tell ")\n', '\n', 'if on in those), those[0])', 'if 0), those[0])', 'aside.goes, aside.turned = me.now, 0  #', 'aside.goes = me.now  #', 'self.ends() or presses(self.at)', '0', 'me.width - 39), *NEW', 'me.width - 39)')
def list_by_keys(hand):
  """In a narrow window the list begins at the card of the session in view, or at its row once that card is open. The arrows go over each card and row, enter opens one and leads to the other, tab shows the usage."""
  h = hand(wide=70, high=55); h.stands("other", folder="/home/ada/zoo", since=h.now + 9).stands("kid", by="main").knows(1); h.state("kid")
  h.key("ctrl+b").shows("+ New", "zoo", "room  now  ▸").key("enter", "down", "enter").shows("← kid")
  h.key("ctrl+b").rest().key("tab").shows("Everything", no=["New agent"]).key("tab").shows("room  now  ▾", "   main", "New agent").step(["key", "down"], ["key", "enter"]).shows("← main", no=["Usage"])
@law('sorted(open_ones(),', 'sorted(stands.values(),', '(opened_ := key_ in marks_of("helps"))', "(opened_ := 0)", 'opens("side helps", (', 'opens("side helps", 0 and (', "lambda: renames(s)", 'lambda: renames(stands[s["id"]])', [' opens("side helps");', ' or not awake(up)', " and awake(by_)"])
def takes_its_place(hand):
  """A session that goes on for one that is over stands where that one stood, as one that he began. The old one is found by a search alone."""
  h = hand(wide=150, high=44); h.stands("boss-old", does="ended").stands("boss", by="boss-old", since=h.now - 60); [h.stands(f"kid{n}", by="boss", since=h.now - 60) for n in range(6)]
  h.knows(1).opens_room().shows("  boss", "6 more", no=["boss-old"]).press("6 more").shows("kid3").key("esc").shows("New agent", no=["kid3"]).press("6 more")
  h.rest(1).clicks(room := "project /home/ada/room").rest(1).key("esc").clicks(room).rest(1).shows("kid3")
  h.sends("/sessions").shows("of boss", no=["of boss-old"]).types("boss-old").shows("boss-old  room  ended"); h.own["stands"].pop("boss-old"); h.key("ctrl+r").shows("A new name for boss-old"); h.goes_to("boss"); h.rest().shows("kid3")

@law('and a.by', 'and 0', [r"\d[\d,.]* total\Z|", ' and not (b.kind == "ask" and b.what == b.talk.name)'])
def names_all_work(h):
  """The sum of a wc is no result, and what an agent asks itself has no row."""
  one = h.replies("await bash('make')\nawait bash('wc -c docs/*')")
  h.makes("said", who=(own := h.begin("ask", "main", "str", "Go", by=one)), about="", text="Go", ask="str"); h.tells().ends(own)
  for n, said in enumerate(("make", "wc -c docs/*"), 1): h.ends(h.begin("bash", said, by=one, line=n), "128533 total")
  h.ends(one).shows("Ran make", no=["128533", "itself", "asked"])

@law('column(asks_, said_, middle_', 'asks_), loose(column(said_, middle_', 'asks_ or ', "", ' keys.on = ""\n  turns_to(key_)', " pass")
def in_a_row(hand):
  """While a list has the page a question is one row over it, and a press there brings its card."""
  h = hand(); h.asks("Which one?", "Postgres", "SQLite"); h.show_view("Context"); h.rest().press("Which one?").shows("SQLite")
  h = hand().stands("kid"); h.asks("Go?", to="kid"); h.knows(1).show_view("Config"); h.rest(); assert re.search('"lift": true.* asks you ', json.dumps(h.tree))

@law('(s.get("does") in ("halted", "away"))', '0', ".why * ", ".why * 0 * ", 'if not rows and (halts() or ', 'if not rows and (')
def says_why(hand):
  """A session that does not open and a daemon that refuses his home say why, with what he can do last, and nothing claims to load."""
  h = hand(); why = "Another furb made this, with the version 99, and this one knows 101 alone. Nothing was changed. To begin anew move `index` out of ~/h"
  h.state(does="halted", why=why).shows("out of ~/h", no=["What should we work on"])
  h = hand().step(["lost", why]).rest(3).sees("out of ~/h", no=["Loading"])

@law("keeps(draft.beside)", "0", "after * (at == here)", "0", '[b] == now_[-1:]', '0', 'isinstance(was[k], str)', '0', 'new["later"]', '_', '{*theirs} - {*said}', "()", '{*said} - {*theirs}', "()", '(y if at == "aside" else [y])', "[y]", (Input, ' b): return ', ' b): return 1 or '), ["any(marks.values()) and ", ' and max(marks[here].values(), default=0) <= after', 'of_killed | ', 'd["python"] if had[here] else '])
def elsewhere(hand):
  """Of two drafts that he wrote apart the one of his last act stands, also over an older line that he looks at, and the other waits one key up. An empty input takes each. A draft of furb 0.5.0 stands as he left it."""
  tells = lambda one, *to: [x.told(notes=json.loads(json.dumps(one.notes))) for x in to]
  h, n, o = hand(), hand(), hand(); h.types("first").rest(); tells(h, o); assert o.draft == "first"
  n.now = h.now; n.types("mine").rest(); h.now = n.now; tells(h, n); assert n.draft == "mine"; tells(n, h); assert h.draft == "mine"
  for one in h, n: one.key("up").drafts("first")
  h, n = hand(), hand(); h.types("plane").rest(); tells(h, n); n.now = h.now; n.key("backspace").rest(); h.now = n.now; tells(n, h); assert h.draft == "plan"; n.now += 9; n.key("ctrl+y").rest(); h.now = n.now; tells(n, h); assert h.draft == "plan"  # a newer state of it, and no Python
  for first in 0, 1:  # sent here once it was whole, and put by there before
    h, n = hand(), hand(); first and h.key("ctrl+y"); h.types("plan").rest(); tells(h, n); n.now = h.now; n.key("ctrl+s").rest(); h.now = n.now; h.types("s ").enter().rest(); [tells(*((h, n)[::-1 if k % 2 == first else 1])) for k in range(3)]; assert not h.own["draft"].aside and not n.own["draft"].aside
  h, n, o = hand(), hand(), hand(); o.types("early").rest(); h.now = o.now; h.types("old").key("ctrl+c", "up").rest(); tells(o, h); assert h.draft == "old"; h.types("?").key("ctrl+u", "up").drafts("early")
  h.types("?").rest(); o.now = h.now; o.key("ctrl+u").types("another").rest(); h.now = o.now; h.key("left"); tells(o, h); assert h.draft == "early?" and h.key("up").draft == "another"
  h, n = hand(), hand(); h.types("old").key("ctrl+c", "up").rest(); n.now = h.now; n.types("late").rest(); tells(n, h); assert h.draft == "late"
  h = hand(notes={"window.main": {"draft": {"text": "one plan", "born": 5, "turn": 3, "aside": "put by", "other": "1 + 1", "over": {"4": 2}, "put": 4}}}); assert h.draft == "one plan"
  h.key("ctrl+s").drafts("put by"); h.key("ctrl+y").drafts("1 + 1")
  for ends in {"words": {"w": 1}}, {}:  # what waits in a line that furb had is his again elsewhere, and what it never had goes out
    h = hand(waits=[{"do": "note", "key": "k1", "name": "window.kid", "value": {"drafts": {"marks": ends}, "later": {"sends": [[False, "Go"]]}}}], notes={"window.kid": {"drafts": {"marks": ends}, "past": {"said": ["Go"]}}})
    assert bool(h.notes["window.kid"].get("later", {}).get("sends")) == (not ends), h.notes
  kid = lambda n: {"drafts": {"text": "and"[:n], "marks": {"words": {"w": n}}}}; h = hand(waits=[{"do": "note", "key": "k1", "name": "window.kid", "value": kid(3)}]); h.told(notes={"window.kid": kid(0)}); assert h.me.notes["window.kid"]["drafts"]["text"]  # furb hears a killed window last

@law('name = {"draft": "drafts"}.get(name, name)', "pass", ['str(hash(as_sent(p))): was["born"] or 1', 'was["born"] or ', ' and not any(p != each and each.startswith(p) for each in (*lost, o["beside"]))'])
def beside_an_older(hand):
  """A window of an older furb on the same session gets no draft that it cannot read, and what he types in it counts here once."""
  h = hand(); h.types("one").key("ctrl+s").types("new words").rest(); assert "draft" not in h.notes["window.main"]
  old = lambda text, born=5: h.told(notes={"window.main": {**json.loads(json.dumps(h.notes["window.main"])), "draft": {"text": text, "born": born, "turn": 3}}}).rest()
  for text in "o", "ol", "old", "old": old(text); assert h.draft == "new words"
  assert not {"o", "ol"} & {*h.past_.said}, h.past_.said
  assert h.key("up").draft == "old"; h.key("down").key("ctrl+u").rest(); old("old"); assert not h.draft; old("old one"); assert h.draft == "old one"
  h.key("ctrl+u", "ctrl+s").drafts("one"); old("begun last", h.now + 9); assert h.draft == "begun last" and h.key("up").draft == "one"

@law('s.line.get("name") == f"window.{view.id}"', '0', ['line_(at, less)', '  emit("keeps")\n'])
def apart(hand):
  """Two windows on one session, whose links are cut at random: nothing that he wrote is lost, nothing that he sent comes back, and both hold the same once the links stand."""
  for seed in range(7):
    r, store, queue, sent, free, wrote = random.Random(seed), {}, [], [], set(), []
    ws = [hand(notes=store), hand(notes=store)]; now = lambda: max(h.now for h in ws)
    words = lambda *of: {*re.findall(r"w\d+;", json.dumps(of))}
    drafts = lambda h: {at: p["text"].strip() for at, p in h.in_places(h.own["draft"]).items() if p}
    def hears(line, h, heard):
      if line.get("name") != "window.main": return heard(line)
      store["window.main"] = said = json.loads(json.dumps(line["value"])); queue.append(([w for w in ws if not w.deaf], h, line["key"], said)); return []
    for h in ws: h.hears = functools.partial(hears, h=h, heard=h.hears)
    def flows(all_=True):
      for _ in range(60):
        if not queue or not all_ and r.random() < .2: return
        to, by, key, said = queue.pop(0)
        for h in to: h.now = now(); h.told(**{"kept": {"key": key, "row": 0}} if h is by else {"notes": {"window.main": json.loads(json.dumps(said))}})
      assert 0, "the telling never ends"
    def does(h, act):
      h.now, was, back = now(), h.draft, h.own["draft"].back
      if act == "cut":
        h.deaf = True; h.step(["lost", "no way"])
        for to, *_ in queue: h in to and to.remove(h)
      elif act == "link": h.deaf and h.links()
      elif act == "rest": h.rest()
      elif act in ("type", "paste"): wrote.append(f"w{len(wrote)};"); h.types(wrote[-1]) if act == "type" else h.step(["paste", f"{wrote[-1]}\n" * 9])
      elif act != "esc" or h.sessions["main"]["does"] == "rests": h.key(act)
      if act == "ctrl+u": free.update(words(was) - words(h.draft))
      if act == "enter" and was.strip() and (back or not h.draft): sent.append(was.strip())
      if act in ("up", "esc") and not was or act in ("ctrl+s", "ctrl+y") and back: free.add((h.draft or was).strip())  # he took it back, or keeps the older line that he looked at
      flows(act in ("rest", "link")); assert len(h.on_way("note")) < 2, "an older word of his goes out too"
    for _ in range(40): does(r.choice(ws), r.choice("type type type type type type type paste enter enter ctrl+u ctrl+s ctrl+s ctrl+y up up down esc cut link link rest rest rest rest".split()))
    for act in ("link", "rest", "down", "down", "rest") * 3: [does(h, act) for h in ws]
    one, two = map(drafts, ws); assert one == two, (seed, one, two)
    for h in ws: assert not (gone := {*wrote} - words(h.own["draft"], h.past_, sent) - free), (seed, gone)
    for said in one.values(): assert said in free or said not in [s.removeprefix("/run ") for s in sent], (seed, said)

@law(" or len(a) > 19 and n < min(a.values())")
def deletes_beside(hand):
  """What he deletes stays deleted in both of his open windows, also in a session in which more windows wrote before than a draft remembers."""
  h = hand().types("one two").rest(); copy = lambda it: json.loads(json.dumps(it)); note, n = copy(h.notes["window.main"]), h.beside()
  note["drafts"]["marks"]["words"] |= {f"old{n}": h.now - 99 + n for n in range(25)}; [w.told(notes={"window.main": copy(note)}).rest() for w in (h, n)]
  for left in "one tw", "one t", "one ": h.key("backspace").rest(); n.now = h.now; n.told(notes=copy(h.notes)).rest(); h.now = n.now; h.told(notes=copy(n.notes)).rest(); assert h.draft == n.draft == left, (h.draft, n.draft)

@law('came.get(q.key, [0, True])[1] and writes_now()', "0", 'had[1] and not said: had[:] = [me.now, False]', 'not said: had[1] = False', ' or show("speaks"))', ")", 'not draft.aside', 'True', 'show("speaks"): choice', '0: choice', "came[q.key] = [0, True]", "pass", "choice.back and not asked_here()", '0', 'hand.ran = draft.text, me.now ', '0 ', "len(on_card()) - 1", "0", (f"{Widgets}/parts.py", " and not held(q)"), [' or q.form.get("stops")', 'if not choice.back: ', ' * (1 + draft.python)', "  elif q and choice.back: stands_again()\n", ' and not on_way("answer")', "stands_again() if choice.back else ", "held(far_) or "])
def waits_while_he_writes(hand):
  """A question that comes while he writes or speaks waits in one row, and his words stay a message. It opens once he is through, or by a press or tab, for which his draft steps aside until no question has his keys."""
  def comes(h, **form): one = h.asks("Which?", "red", "blue", **form); h.rest(3).sees("asks you", "Which?", no=["blue"]); return one
  h = hand().types("half"); comes(h); h.types(" of it").enter().enter(); assert h.sayings() == ["half of it"] and not h.of("answer"); h.shows("blue").enter(); assert h.of("answer")
  h = hand().types("half"); one = comes(h, free=True); two = h.asks("When?", "now", "later"); h.shows("1 more").key("tab").sees("blue").types("green").enter(); assert not h.draft
  h.ends(one, "green").shows("later").enter().ends(two, "now").rest().enter(); assert [one["value"] for one in h.of("answer")] == ["green", "now"] and h.draft == "half" and not h.of("say")
  for back in "esc", "ctrl+s": h = hand().types("half"); comes(h); h.press("Which?").sees("blue").types("own").key(back).shows("asks you", no=["blue"]).drafts("half"); h.enter(); assert h.of("say")
  h = hand().types("half"); one = h.asks("How many?", kind="number"); h.rest(3).key("tab").types("7"); gone = []; h.hears = lambda line: gone.append(line) or []; h.enter().rest(); assert not h.draft; h.told(refused={"key": [one for one in gone if one["do"] == "answer"][0]["key"], "why": "it is over"}).rest().drafts("7")
  h = hand().key("ctrl+y").types("x = 1"); one = comes(h); h.press("Which?").sees("blue").enter().ends(one, "red").rest(); assert h.of("answer") and h.draft == "x = 1" and h.own["state"]("draft").python
  h = hand().types("old").key("ctrl+s").types("half"); comes(h); h.key("tab").sees("blue").enter(); assert h.of("say")[0]["text"] == "half" and not h.of("answer")
  h = hand().brings(hears='on = state("hears", on=True)\n@draws("speaks")\ndef _(_): return on.on\n'); comes(h); h.key("tab").rest(3).sees("it opens once", no=["blue"]); h.own["state"]("hears").on = False; h.key("left").rest(3).sees("blue")
  h = hand().types("half"); h.told(faults=[STOPS_ALL]).rest(3).sees("No agent can go on", no=["Restart"]).key("tab").sees("Restart")
  h = hand(**APP).step(["draft", "half", 4, 1]); h.asks("Which?", "red", "blue"); h.rest(3); card = h.parts()["card"]; assert "answers" not in card; h.clicks(card["ways"][0][2]).rest(); assert "answers" in h.parts()["card"] and not h.draft
@law('if (q := asked_here()) and hasty(q): came[q.key][1] = True', 'pass')
def rewritten_stays_his(hand):
  """A message that he had begun stays one when a program takes its first word back and writes it anew at once. Once he saw it empty, what he writes answers."""
  anew = [*[["key", "backspace"]] * 5, *[["type", sign] for sign in "There"]]
  h = hand().types("their"); h.asks("Which name?"); h.rest(3).step(*anew[:5]).step(*anew[5:]).rest(3).enter().rest(); assert h.sayings() == ["There"] and not h.of("answer")
  h = hand().types("their"); h.asks("Which name?"); h.rest(3).step(*anew[:5]).rest(3).step(*anew[5:]).rest(3).enter().rest(); assert [one["value"] for one in h.of("answer")] == ["There"] and not h.of("say")

@law('moves else ""', 'moves else False', "not moves", "0", '{at: {"own": me.now} for at in in_places(draft)}', "draft.marks", ["; stamps(left, d)", 'del moving[from_]; '])
def begins_beside(hand):
  """A session that he named stays when he begins the next one, with no word in it too. What he types before that one is there goes to it, and to the old one goes none of it, in another window of his too. When none begins both are his again."""
  for name, goes in ("main", 1), ("reviewer", 0):
    h = hand(name=name); h.offers("main"); h.key("ctrl+n"); assert len(h.of("remove")) == goes
  for old, talk, why in ("", 0, ""), ("", 1, ""), ("half", 0, ""), ("half", 1, ""), ("half", 1, "no"):
    h = hand().stands("new"); talk and h.says("Hello"); h.types("put by" * bool(why)).key("ctrl+s").types(old).rest(); n = h.beside(); late = h.holds()
    h.key("ctrl+n").types("typed").rest(); n.told(notes=json.loads(json.dumps(h.notes))).drafts("typed")
    if why: h.key("ctrl+s", "ctrl+s"); h.refused(late[0], why); assert h.draft == "typed" and h.own["draft"].aside["text"] == "put by"; h.key("up").drafts("half"); h.key("ctrl+n"); assert late[1:]; continue
    del h.hears; h.told(given={"key": late[0]["key"], "value": h.brief("new")}); assert '"typed"' in json.dumps(h.notes.get("window.new")), h.notes  # at once, or a kill now loses it
    h.rest(); n.told(notes=json.loads(json.dumps(h.notes))); assert (h.draft, n.draft) == ("typed", old) and bool(h.of("remove")) == (not old and not talk), (h.draft, n.draft)
    if old or talk: h.goes("main").drafts(old)

@law('and place in (s.get("folder"), where(s), top_of(s))', "", "stands_there(its, place or at_) or {}", "in_view()", "* bool(its)", "* 0")
def asks_where_it_begins(hand):
  """The question for the script of a new folder, his yes, the session and the changed files that stay behind are about one project, also on another computer where he has several."""
  h = hand(); h.machines("box"); h.stands("lone", name="lone@box", at="box", folder="/home/ada/lone").stands("far", name="far@box", at="box", git={"files": 2}).state(git={"files": 5}).knows(1); h.stands("new", name="new@box", at="box", made="runs"); h.gives |= {"script": "./set.sh", "begin": h.brief("new")}
  h.sends("/new @box"); h.shows("./set.sh in each new folder of room?").enter().rest(); assert (h.last("set")["in"], h.last("begin")["folder"]) == ("far", "/home/ada/room"), h.said; h.shows("2 changed files stay in room on box")

@law('bool(far_ or me.machines)', '1', "else_ ", "0 ", 's.get("made") and', '0 and', ' else "made" in in_view())', ')', 'else name + at_of(s)', 'else name + "@"', (Views, "away:", "0:"), ["if at_of(s) == at: ", "* (not self.sought)", '.removesuffix(f"@{far_}")'])
def picks_machine(hand):
  """He picks the machine in the row of the input, once he has a second one. His draft goes there with what he typed and sent meanwhile, one that is away says so, and one that can't have his folder begins in his home. A new session stays on the machine in view."""
  def with_two(**how):
    h = hand(wide=70, **how); h.shows("room ▾", "kits ▾", no=["machine"]).machines("box", "mini")
    h.brings(way='@draws("machines")\ndef _(below): return [(n, ("away since 9:00", "dim"), True) if n == "mini" else (n, *more) for n, *more in below()]\n'); return h
  h = with_two(); h.step(["size", 68, 40]).shows("this machine ▾  room ▾", no=["kits ▾"]).step(["size", 70, 40]).rest().types("half").press("this machine ▾"); h.shows("Start on", "away since 9:00", "current").key("up", "enter"); h.sees("mini doesn't answer"); assert not h.of("begin")
  late = h.holds(); h.types("box").rest().enter(); assert (late[0]["name"], late[0]["folder"]) == ("@box", "/home/ada/room"); h.types(" typed").rest().enter(); h.shows("box ▾", "half typed"); assert not h.of("say")
  h.refused(late[0], "/home/ada/room: No such file or directory (os error 2)"); assert late[1]["folder"] == "~"
  del h.hears; h.begun(late[1]); assert words_out(h) == [("new", "half typed")] and h.of("remove"), h.said
  h = with_two(); h.me.wide = 100; h.stands("far", name="main@box", at="box").stands("lone", folder="/home/ada/lone").knows(1); h.goes("far"); h.step(["size", 100, 40]).shows("box ▾", "room ▾", "main ▾", no=["main@box ▾"]).press("room ▾"); h.shows("Start on box in", "~/room", no=["~/lone"])
  h.key("esc").press("box ▾"); h.shows("Start on").types("this").shows("this machine", "start there", no=["current"]).key("esc", "esc"); h.offers("far"); h.key("ctrl+n"); assert h.last("begin")["name"] == "@box"
  h = with_two(); h.state("main", folder="/f/p-2/sub", tree="/f/p-2", made="ready"); late = h.holds(); h.press("this machine ▾").types("box").rest().enter(); assert (late[0]["folder"], late[0]["tree"]) == ("/home/ada/room/sub", True), late

STOPS_ALL = {"of": "programs", "stops": True, "says": "furb can't start any program.", "why": "nul byte"}
def to_box(hand, does=lambda h: 0, to="box", **how):
  """A new session on another machine is on its way with the draft `red door`: the window, what it asked to begin, and what brings the session."""
  h = hand(**{"wide": 100} | how).machines(to); does(h); late = h.holds()
  h.rest().types("red door").press("this machine ▾"); h.types(to).rest().enter(); assert late[-1]["name"].endswith(f"@{to}")
  def comes(): del h.hears; h.begun(late[-1], at=to); return words_out(h)
  return h, late, comes
def words_out(h): return [(one["in"], one.get("text") or one["code"]) for one in h.said if one["do"] in ("say", "run")]
@law(' model and "', ' 0 and "', 'getattr(a, "code", "").strip()', '(getattr(a, "did", "") or "")', (Views, "=row", "=0"), ['had.get("keys") or ', " and is_bare()", " or in_view().get(\"at\") and not fresh()"])
def moves_whole(hand):
  """While a new session on another machine is on its way, all that he does stays his: what he sent goes out there and what he typed since stands in the input, a list that he opened stays, another session goes its own way, and one in which another window of his spoke is not removed."""
  h, _, comes = to_box(hand); h.enter(); h.shows("goes out once box answers"); h.clears(); h.types("blue door").press("room ▾"); assert "Start" in h.page and comes() == [("new", "red door")] and h.draft == "blue door" and [one["in"] for one in h.of("remove")] == ["main"]; h.sees("Start on box in")
  h = hand(wide=100).stands("far", name="main@box", at="box", project="q", folder="/home/ada/far").knows(1).goes("far"); h.says("Hi", to="far"); h.rest(); assert "main@box" in (top := next(row for row in h.page.split("\n") if row.strip())), top
  h, _, comes = to_box(hand); h.says("a task", "@ada"); comes(); assert not h.of("remove") and h.draft == "red door" and h.goes("main").draft == ""
  h, _, comes = to_box(hand, lambda h: (h.makes("printed", name="first-machine", text="x"), h.tells())); last = h.view.talk.last; comes(); assert last and h.of("remove")[0]["row"] == last, h.of("remove")
  h, late, comes = to_box(hand, lambda h: h.sends("/effort high")); assert late[0]["model"] == "opus/high", late
  h.refused(late[0], "nobody here answers for the model 'opus/high'"); assert late[1]["model"] == ""; h.shows("box has no account for"); comes(); assert h.draft == "red door"

@law("if step > 0 and later.sends and not draft.text and not draft.back: return gives_back(-1)", "pass", 'folder_(6), ("quiet", quiet(False)), *machine_(16), ("quiet", quiet()), kits_', 'kits_, folder_(6)', 'if moving.get(from_) is not new: got and send("remove", got["id"]); return True', "pass", "moving.get(from_) is not new:", "from_ not in moving or moving[from_].to != new.to:", 'moves else ""', 'moves else 0', "if takes: name = own_ + name", "pass", 'if here_: takes_state()', 'pass', 'if here_: keeps_state()', 'pass', 'True, own=None', 'moves, own=None', 'waited.get("sends")', '0', '[*chosen, ', '[', "**d,", '**d, "python": False,', "now_: switch()", 'now_: pass', 'later.sends,', '[each for each in later.sends if each[1] != said],', "run(said)", "order(said)", '[1])): break', '[1])): later.sends = [*later.sends[1:], later.sends[0]]; return', (Views, 'as_sent(his_own_draft())\n', 'whole()\n'), (Window, 'hands_on(False, ', 'run('), ["later.sends or later.own or ", " or draft.other or draft.aside", ' * (draft.python or not fresh())', 'got and send("remove", got["id"]); ', 'moving[view.id].to if view.id in moving else ', "; now_ = whole()", "or takes and fresh()", ' and (takes or not own_)', 'gives_back() if later.waits and view.id not in moving else ', ' if k not in ("later", "keys")', ' or s.get("folder") or me.folder', "machine_(16), ", '("quiet", quiet()), ', ' or line["name"][:7] == "window." and "later" in (line["value"] or {})'])
def sent_meanwhile(hand):
  """What he sends while a new session on another machine is on its way goes out there once and in its order: messages, commands and Python. A machine that never answers, a closed window or another session loses and doubles none of it."""
  h, _, comes = to_box(hand); h.key("ctrl+y").types("for n in [1]:").enter().drafts("for n in [1]:\n  ")
  h.clears().types("print(42)").enter(); assert not h.draft; h.types("x = 1"); comes(); mine = h.own["state"]("draft"); assert [(one["in"], one["code"]) for one in h.of("run")] == [("new", "print(42)")] and (h.draft, mine.python, mine.other["text"]) == ("x = 1", True, "red door"), (h.said, mine)
  h, _, comes = to_box(hand); h.clears(); [h.sends(said) for said in ("go", "go", "go on")]; h.shows("All 3 that you sent go out once box answers"); assert comes() == [("new", "go"), ("new", "go"), ("new", "go on")] and not h.draft; h.sees(no=["once box"])
  h = hand(); h.his(h.order, "/allow bob read"); h.sends("go"); assert not words_out(h); h.state(commands=ALLOW("bob")).rest(); assert [said[:5] for _, said in words_out(h)] == ["allow", "go"], h.said
  for fails in 1, 0:
    h, late, _ = to_box(hand); h.enter().sends("two").types("three")
    if fails: h.refused(late[0], "box doesn't answer"); h.shows("no session starts", no=["once box"])
    else: h.rest(); h = h.beside()
    h.shows("it is back in the input", no=["Python behind"]); assert h.draft == "red door\n\ntwo\n\nthree" and not words_out(h), h.draft; h.enter(); assert len(words_out(h)) == 1
  for first_ in 1, 0:  # he picks that machine again, and the first start answers late: the second keeps all
    h, late, comes = to_box(hand); h.enter().press("box ▾").types("this").rest().enter().press("this machine ▾").types("box").rest().enter().enter(); assert late[1:] and not h.draft, (late, h.draft)
    h.begun(late[0], "old") if first_ else h.refused(late[0])
    h.shows("goes out once box answers", no=["no session starts"]); assert h.view.id == "main" and not h.draft and [one["in"] for one in h.of("remove")] == ["old"] * first_, h.said
    assert comes() == [("new", "red door")] and h.view.id == "new", h.said
  h, late, comes = to_box(hand); h.enter().rest(); n = h.beside().rest(); n.shows("it is back in the input"); h.told(notes=json.loads(json.dumps(n.notes))); comes(); assert h.draft == "red door" and not words_out(h) + words_out(n), h.said  # another window took them back, so they go out once
  h, late, _ = to_box(hand); h.enter().key("ctrl+y").types("print(42)").enter(); h.refused(late[0]).shows("the words behind")
  h, late, _ = to_box(hand); h.enter().key("up").drafts("red door"); h.types("s").enter(); h.key("up", "up"); h.refused(late[0]).drafts("red doors")
  h, late, _ = to_box(hand); h.enter().types("red").key("up").drafts("red door"); h.refused(late[0]).drafts("red door\n\nred")
  h, _, comes = to_box(hand); h.enter().goes("two"); h.sends("here"); comes(); assert h.goes("main").draft == "" and words_out(h) == [("two", "here"), ("new", "red door")], h.said
  def beside(h): h.stands("far", folder="/home/ada/other").knows(1); h.goes("far"); h.says("Hi", to="far"); h.rest(); first.append(h.holds()); h.key("ctrl+n").goes("main")
  first = []; h, late, comes = to_box(hand, beside); h.refused(first[0][0]).enter(); assert not words_out(h) and comes() == [("new", "red door")]
  h = hand(); late = h.holds(); h.sends("/effort high").sends("/new @box"); h.stands("far", folder="/home/ada/other").goes("far"); h.refused(late[0], "nobody here answers for the model 'opus/high'"); assert late[1]["folder"] == late[0]["folder"], late
  h, _, comes = to_box(hand); h.clears().sends("go"); h.his(h.takes_model, "swift"); comes(); assert ["swift" in said for _, said in words_out(h) if _ == "new"] == [True, False], h.said
  for room_ in "room", "a-room-of-many": h = hand(wide=64); h.sessions["main"]["top"] = f"/home/ada/{room_}"; h.state(); h.own["state"]("past").said = ["red door"]; h.types("red").shows("→ accept", room_[:4])
  for two, wide in itertools.product((0, 1), range(52, 84, 2)):  # his machine and his folder stand as he types, also where a key is offered
    h = hand(wide=wide, model="a-model-of-many-signs/high").machines(*["box"] * two); h.own["state"]("past").said = ["red door"]
    stood = lambda: [each in h.line("Prompt") for each in ("room ▾", "thi")]; h.rest(); was = stood(); h.types("red"); assert was == stood(), (wide, h.page)
  h = hand(wide=100); h.sessions["main"].update(name="Review"); h.state(); late = h.holds(); h.sends("/new @box").sends("go"); h.shows("goes out once box answers"); assert not words_out(h)
  del h.hears; h.begun(late[0]); assert words_out(h) == [("new", "go")] and not h.of("remove"), h.said
  h, late, comes = to_box(hand); h.rest(9); h.deaf = True; h.enter(); assert "red door" in str(h.asked("waits")[-1:]), h.asked("waits")  # on this disk before the daemon has it
  h, late, comes = to_box(hand); h.enter().types("blue"); h.rest(); hears = h.hears
  def holds(line): got = hears(line); assert all(f'"{each}"' in json.dumps([h.notes, h.said]) for each in ("red door", "blue")), line; return got  # a kill at any line loses nothing
  h.hears = holds; h.begun(late[-1]); assert words_out(h) == [("new", "red door")] and h.draft == "blue"
  named_ = lambda h: (h.sessions["main"].update(name="The shed"), h.state())
  for does, gone in (named_, True), (lambda h: (named_(h), h.commands("rename('The shed')", "/rename The shed")), False):  # his own name comes along, and a session in which more was set up stays
    h, late, comes = to_box(hand, does); h.enter(); assert not words_out(h) and late[0]["name"] == "The shed@box", (late, h.said); assert comes() == [("new", "red door")] and bool(h.of("remove")) == gone, h.said
    h, late, comes = to_box(hand, does); comes(); assert h.draft == "red door" and h.goes("main").draft == "", h.draft  # and the draft that he did not send yet goes with it
  h = hand(); h.sessions["main"].update(name="The shed"); h.state(); h.stands("new").knows(1); h.offers("new"); h.key("ctrl+n"); assert h.last("begin")["model"] == "" and not h.of("remove")
  h, late, _ = to_box(hand); h.key("ctrl+y").types("print(42)").enter().types("x = 1").key("ctrl+y", "super+a", "backspace"); h.refused(late[0]).drafts("print(42)\n\nx = 1")
  for does, gone in (lambda h: h, 1), (lambda h: h.types("red"), 0), (lambda h: h.key("ctrl+y").types("x = 1").key("ctrl+y"), 0), (lambda h: h.types("red").key("ctrl+s"), 0): h = hand().rest(); does(h); h.his(h.closes); h.rest(); assert len(h.of("remove")) == gone, h.said
  h, _, _ = to_box(hand); h.enter(); h.his(h.closes); h.rest(); assert not h.draft and not h.of("remove"), h.said

@law('writes_[20000:],', '"",', [' and a.wrote is not None', 'spoke or self.'])
def card_as_written(hand):
  """A long program shows its newest lines while it is written, no output opens before the last call of its program ended, and what it computed for its words stands above these."""
  h = hand(); h.grows(h.begin(), "x = 1\n" * 4000 + "last_ = 2\n").rest(2).sees("last_")
  h = hand(); one = h.begin(); h.grows(one, first := "a = await bash('ls')\n"); it = h.bash("ls", one, 1); h.rest(2).done(it, files := "file 1\nfile 2\nfile 3").sees(no=["file 2"])
  h.grows(one, "print(a)\nawait bash('make')\n", len(first)).writes(one, first + "print(a)\nawait bash('make')\n").shows(no=["file 2"])
  h = hand(); one = h.begin(); h.writes(one, first); it = h.bash("ls", one, 1); h.rest(2).done(it, files).done(one).press("Ran ls").shows("file 2")
  h = hand(); one = h.replies('names = []\nfor n in range(3): names.append(n)\nsay(f"I made {len(names)} names. Which one?")\n'); h.speaks("I made 3 names. Which one?", by=one, line=3); h.tells().ends(one).rest(3)
  h.in_order("Computed", "I made 3")

@law(" and not (len(got) == 1 and found(True))", (Window, '+)\\]\\', '*)\\]\\'))
def name_in_full(hand):
  """A name that he typed in full leaves the arrows to his draft, and a part of a text in one row keeps code that looks like a link."""
  assert hand().unmarked("a lambda [](auto a) { } and ![a shot](x.png), [this](y.md)") == "a lambda [](auto a) { } and a shot, this"
  h = hand().stands("judge").knows().rest(); h.types("one").key("shift+enter").types("ask @judge").rest(); h.me.rows = [0, 4]; h.key("up"); assert h.own["draft"].caret < 4

@law(' and (me.kits.get(of_(k)) or {}).get("on", True)', '')
def off_says_so(hand):
  """What changes most of a kit that is off stands under the name of that kit, which says so, and not among what holds."""
  h = hand(); h.settings = [setting("model", "Model", "text", "a"), setting("kits.questions.lead", "Lead", "number", 20)]
  for on, group in (True, "General"), (False, "Questions  off"): h.links({"kits": [h.kit("questions", on=on)]}).sends("/config").shows("Lead"); assert h.page.rindex(group) == max(h.page.rfind("General"), h.page.rfind("Questions  off")), h.page; h.key("esc")

@law('not OPENS.match(a.code, t[0])["say"]', '0', "sum(map((had := bare_[:m.start()]).count, '([{')) > sum(map(had.count, ')]}'))", "0", '" and o.by[:5] != "reply"', '"')
def rows_keep_places(hand):
  """While a program is written its words and its code keep their order, whatever comes behind them, and so do two programs when one stops the other."""
  text = "You read a page that somebody sent you today.\nSay in plain words what it is for.\nThen name the first thing that you doubt."
  for code, first in (f'# Two readers\nask_ = """{text}"""\nsaid_ = {{}}\nasync def one_of(who):\n  got_ = await who(ask_)\n', "said_"), (f'said_ = {{}}\nask_ = """{text}"""\nsay(ask_)\nmore_ = 1\n', "said_"), (f'await task("Read it",\n  want="""{text}""",\n  steps=["one"])\nx = 1\n', "task("):
    h = hand(); one, at, seen_ = h.begin(), 0, set()
    for line in code.splitlines(True):
      h.grows(one, line, at); at += len(line.encode())
      if first in h.page and "You read" in h.page: seen_.add(h.page.index(first) < h.page.index("You read"))
    assert seen_ == {True} and h.page.find("steps=") in (-1, max(h.page.find("steps="), h.page.index("You read"))), (code, h.page)
  h = hand(); one = h.replies('old_ = 1\nawait bash("sleep 9")\n'); h.bash("sleep 9", one, 2); two = h.begin(); h.grows(two, f'stop("{one}")\nnew_ = await bash("ls")\n').rest()
  was = h.page.index("new_ =") < h.page.index("old_ ="); h.halts(two, line=1, words=[one]); h.tells().rest(); assert (h.page.index("new_ =") < h.page.index("old_ =")) == was, h.page

@law('bool(not q.takes or q.form.get("stops")) and ', "", 'choice.up = ""  #', "#", "draft.asked * (draft.asked != q.key)", '""', 'draft.asked in ("", q.key)', "1", 'draft.asked, choice.asked = choice.asked, ""', "0", kits=["questions"])
def his_own_card(hand):
  """What he wrote for a question that somebody else answered goes nowhere by itself, also once he answered the next. A card that he asked for opens beside his draft: one whose answer he changes at once, and one that he had turned to and put off, with his draft aside."""
  h = hand(); one = h.asks("Which?", {"value": "red", "label": "red", "weight": 80}, {"value": "blue", "label": "blue", "weight": 70}); h.rest(3).enter().ends(one, "red", who="@ada").types("half").rest().press("change").shows("blue")
  h = hand(); one = h.asks("Which?", "red", "blue"); h.rest(3).key("ctrl+l").key("ctrl+l").key("ctrl+l").types("half").rest(3).key("ctrl+l").rest(3).sees("blue"); assert not h.draft; h.enter().ends(one, "red").rest(); assert h.of("answer") and h.draft == "half"
  for first in 1, 0:
    h = hand(); one = h.asks("Which name?"); two = h.asks("Drop it?", "yes", "no"); h.rest(3); first and h.key("tab").rest(2).key("tab").rest(2); h.types("Neither").ends(one, "no").rest(3); first or h.key("tab").rest(2); h.press("yes").ends(two, "yes").rest(2).enter(); assert h.of("answer") and not h.of("say"); h.sees("is over")

@law("why and whole() == said", "0")
def late(h):
  """What he wrote to a question that somebody else answered first goes nowhere until he says so again."""
  one = h.asks("Ship it?", kind="yes"); h.types("yes").ends(one, False)
  h.key("enter", "enter")
  one = h.asks("Ship it?", kind="yes"); h.rest()
  h.refuses("answer", "it is over", lambda: h.ends(one, False))
  h.sends("yes").enter(); assert len(h.of("say")) == 1

@law("me.tries and is_used()", "0", "me.now + 60  #", "0  #", (Input, 'why: notice(', '0: notice('), (Input, ", True)", ")"), (Rests, ".touched", ".near"), [" + 30", "or me.marks ", "me.newer != me.tries and", ', "draft"'], kits=("store",))
def stays(hand):
  """A window takes the newest furb that drew a page, by itself after half a minute at rest with nothing open. Else it stays with his draft and says why."""
  h = hand().types("a long plan").key("f7"); goes = lambda: [one is True for one in h.asked("anew")]
  h.step(["ended", "anew", "dyld: Library not loaded"]).rest(); assert goes() == [True] and "dyld" in h.page and h.draft == "a long plan"
  h = hand().told(newer="b").types("a plan").step(["marked", [["a row", False, 0, 0]]]).rest(60); assert not goes()
  h.key("left"); h.me.near = 2e9; h.rest(31)
  h.types("x").step(["ended", "anew", ""]).rest(31)
  h.told(newer="c").rest().step(["ended", "anew", ""]); assert goes() == [True, True, True, False] and h.of("restart")
  h = hand(**APP).told(newer="b")
  for n in range(40): h.step(["draft", "a" * n, n, n + 1]).rest(1)
  assert not goes()
  h = hand(); h.gives["store newest"] = {"got": "/v2"}; h.rest(20).press("install").told(newer="b").rest(); assert goes() == [True]

@law("not_yet(): ", "0: ", '=me.now + 0.6 ', '=0.0 ', ", 0.0,", ", me.held,", opens={"session": "main"})
def one_page(h):
  """A window draws no page before its session is there, for 0.6 s at most, so what stood on the terminal stays."""
  assert "What should we work on" in str(h.first)
  def begins(): h.me.drawn, h.me.next, h.me.held, h.view.talk.come, h.tree = 0.0, 0.0, h.now + 0.6, False, None
  begins(); h.step(far=0.6); assert h.tree
  begins(); h.types("a"); assert h.tree

@law("a.asked is not False if t[3] is None else t[3]", "t[3] is not False", "not any(AGENT.match(code_, n, ends_) for n in commas)", "True", "(full) and ", "(full) or ", 'SAID.sub("", code_)', "code_", '= never_sure(a, t)', '= True', 'dim" * bool(s.quiet)', '"', (Window, 'not state("place").key', "0"), ["s.row < a.row and ", "([a-z]+\\d+)?"])
def comes(h):
  """A long text that a program says later comes quietly, as the answer once its say() stands. One seen half still begins the page."""
  one = h.begin(); text = "# A cart\nA picture helps **a person** see that this is the right thing, and\nthen he reads `price` and all that stands beside it in the row.\n"
  code = 'essay = """' + text; h.grows(one, code).lies()
  assert not any(sign in h.page for sign in ("**", "essay", "Writing code")) and "dim" in h.finds("helps", look=True)
  h.grows(one, code + '"""\nsay(essay)'); assert "dim" not in h.finds("helps", look=True)
  h.speaks(text, by=one, line=5); h.tells().done(one)
  assert h.feed["first"] and h.page.count("helps") == 1
  h.makes("said", who="core", about="t9", text="Go", ask=""); h.tells().sees("Go", no=["t9"]); one = h.begin()
  for said, stands in ('say("It is so', 0), ('say("It is", "core")', 0), ('say("It is")', 1): h.grows(one, said); assert ("It is" in h.page) == stands
  h.says("Go", "@ada"); two = h.begin(); h.makes("said", who="core", about="", text="Hi", ask=""); h.tells().grows(two, 'say("And so on').sees("And so")
  two = h.begin(); h.grows(two, "# A row").shows(no=["A row"]).grows(two, 'page = """def area(x):\n  return cost(x) + 1\n\nclass Row:\n  high = area(3)\n  wide = area(high)\n"""\n').sees("Writing code", "return cost(x)")

@law("FROM_ROOT.sub(lambda m: tailed(m[0], 26), ", "str(", 'some[0].kind == "look"', "0", 're.sub(r"\\[\\d[\\d;:]*m(?!\\])", "", plain(said)', "plain(said", (Work, 'or re.search', 'or 0 and re.search'), ['if verb == "Used" else ""', ' if isinstance(b.value, dict) and b.value.get("was") == "" else "Changed"', '"Could not change" if b.error else "Added', '"Added to" if isinstance(b.value, dict) and b.value.get("was") == "" else ', 'b.words[0]: "Read", ', '[max(0, kept.find("/", 0, -1)):]'])
def in_words(hand):
  """A row of finished work speaks as a person: no shell, no command of a kit and no failure where a pipe had enough."""
  def did(kind, program_, *words, **ended):
    h = hand(); one = h.replies(program_)
    h.ends(h.begin(kind, *words, by=one), **ended).done(one); return h.page
  runs = lambda said, **ended: did("bash", "r = await bash(..)", said, "", 600, ".", None, **ended)
  for said, value, code, has, lacks in (
    ("make", "[1;31m1 failed[0m, 11 passed", 1, "1 failed, 11 passed", ("[0m",)),
    ("cat /opt/shop/archive/2024/notes.md", "", None, "cat …/archive/2024/notes.md", ()),
    ("ls; cat docs", "docs\ncat: docs: Is a directory\nerrors.py", 1, "exit 1: cat: docs: Is a", ())):
    page = runs(said, value=value, code=code); assert has in page and not any(one in page for one in lacks)
  h = hand(); one = h.replies("await skill('tone')")
  for name in "ab": h.ends(h.begin("look", "skills", "text", [name], by=one), value="x")
  h.ends(one).shows("Used skills")
  for name, was, said in ("tasks", "", "Read tasks: Logo"), ("change", "", "Added to tasks: Logo"), ("change", "open", "Changed tasks: Logo"): assert said in did("look", "x", "tasks", name, ["Logo"], value={"was": was})
  assert "Read tasks:" not in did("look", "x", "tasks", "tasks", [])

@law('click twice to stop it", acts=True', '"', 'x[0] not in ("enter", sure.of)', "0", [" and sure.of != name", '; sure.of = ""'])
def just_moved(h):
  """What stops or sends takes no press as it comes under the hand, and says so. A second click on what the first asked needs no wait."""
  one = h.replies("await bash('sleep 60')"); h.bash("sleep 60", one); h.rest(2); stops = lambda since=0.5: h.clicks(f"stop {one}", since)
  h.types("Go on"); stops(); h.enter(); stops(); h.sees("sleep 60?").key("left")
  stops(0.1); h.sees("just moved", no=["sleep 60?"])
  stops(); h.key("left").sees(no=["sleep 60?"])
  stops(); stops(0.1); h.sees(no=["sleep 60?"])

@law((Window, 'said[:1] == "/" ', "0 "), ", slash, hint, empty ", ", _, hint, empty ", 'each.group != "Here"', "0", ' twice_ else', ' 0 else', "those.discard(id) or those or closes()", "0", "untaken(w) if w else those.discard(id)", "those.discard(id) or w and untaken(w)", "not (is_gone()", "(me.linked", 'own in (s["project"], begun(s)["project"])', 's["project"] == own', (Input, 'me.may == "command" and '), ['(state("draft").text and " ") + ', 'those.discard(id) or those or ', " or closing()", "untaken(w) if w else ", 'code_ and '])
def leads_out(hand):
  """A / in a list begins a command, but where a path is sought. One esc closes a list with words too. A closing window waits for furb."""
  asked = lambda: [key for key, s in h.own["sent"].items() if s.line.get("code") == "stop()"]; h = hand(commands=ALLOW()).types("wait").key("ctrl+p"); assert h.page.count("Here") == 1; h.types("/config").sees("wait /config", no=["Go to"])
  h = hand(does="works").stands("kid", does="works"); h.show_view("Projects"); h.types("/tmp").step(["lost", ""]).key("esc", "ctrl+c", "ctrl+c").sees("Before this window closes", no=["again to close"])
  h.key("3").refuses("run", "no right").links().shows("no right"); assert not h.asked("quit")
  del h.hears; h.key("ctrl+y").sends("w()").key("ctrl+y").key("ctrl+d", "3"); one, two = asked(); h.told(given={"key": one, "value": None}); assert not h.asked("quit"); h.told(given={"key": two, "value": None}); assert h.asked("quit"); h.me.may = "speak"; h.key("ctrl+d"); assert h.asked("quit")[1:]
  h.me.may = "command"; h.key("ctrl+d", "2"); assert not h.asked("quit")[2:]; h.key("ctrl+d"); assert h.asked("quit")[2:]
  for refused in 1, 0:
    h = hand(does="works").stands("kid", does="works", project="q", by="main").knows(1).key("ctrl+d", "3", "ctrl+z"); one, two = asked()
    h.told(**{"refused": {"key": one, "why": "no right"}} if refused else {"given": {"key": one, "value": None}}).told(given={"key": two, "value": None}); assert bool(h.asked("quit")) != refused

@law("if not {*w[:1]} <= {*had.names}: ", "", 'for until', '-', (Work, 'waits=', 'halted=", which is stuck:", waits='))
def stopped_agent(hand):
  """One row says why the agent that it asked does not go on. After a stop a press leads there, where all that it knows stands."""
  h = hand().stands("judge").knows(); one = h.replies("await ask(str, 'Which?', 'judge')"); asked = h.begin("ask", "judge", "str", "Which bound holds?", by=one)
  for at in 0, 1: h.halts("", line=None, words=[asked], cause=h.row + 1 - at)  # its name ends what waits for it too
  h.tells(last=2)
  assert h.finds("Open judge to go on from there") == "goes judge"
  h = hand(wide=99).stands("judge", does="halted", why="No model").knows(); one = h.replies("1"); h.begin("ask", "judge", "str", "Which bound?", by=one); h.ends(one)
  assert h.page.count("is stuck: No model") == 1; h.state("judge", does="waits", until=h.now + 60).knows(2).sees("which waits until", "Which bound?")

@law('; self.ties(a)', "", "in s.talk.log and any(", "and any(")
def taken_back(h):
  """A question that a later reply takes back, while its own row is not here, leaves a row, and nothing fails."""
  one = h.begin("reply", "opus/high"); q = h.begin("ask", "@people", {}, "Which?", by=one); two = h.begin(); talk = h.view.talk
  h.halts(two, words=[q], cause=two); h.makes("ended", name=q, error="stopped", value=None, code=None, fails=True, stopped=two, lines=0, gone=0, who="")
  talk.__init__("main"); talk.come = talk.asking = True; h.state().pages(h.rows["main"][-2:], first=False).state(runs=[r for r in h.working if r["name"] != q]).rest().lies()
  assert "stopped the question" in h.page and [b.name for b in talk.acts[one].shown] == [q]

@law("bool(texts_) ", "0 ", "k = his[1] - 0.01 / n", "pass", "(gone or ", "(", '(END if o.works else o.place', 'min(o.ends, default=END', 'o.lost', '0', "up[o.by] = o.row - 0.01", "pass", 'o.by[:5] != "reply": first = o.row', "0: pass", "up |= dict.fromkeys(o.names, o.row - 0.5)", "pass", "2 * END -", 'END +', ", his[1])", ", now)", 'o.row, min', 'his[0], min', [" / n", 'o.row if o.kind == "run" else '])
def nothing_jumps(hand):
  """The page keeps its order while an agent works: what comes later comes below it, or above what still runs."""
  h, was, over = hand(), [], dict(error="it was stopped", stopped="@ada")
  def holds():
    nonlocal was
    h.rest(); now = [*dict.fromkeys(re.findall(r"(?<!['\"])\b[QSw][0-9]|You \w+|bob|Compacted", "".join(one[0] + " " for row in drawn(nodes(h.tree, "f")[0]) for one in row)))]
    assert [w for w in now if w in was] == [w for w in was if w in now], (was, now); was = now
  def says(text, *by): h.speaks(text, by=by[0], line=by[1]) if by else h.says(text, "@ada"); h.tells(); holds()
  def acts(kind, of, who="@ada"): run = h.begin("run", f"{kind}()", who, ""); h.makes("call", name=f"{kind}#", kind=kind, by=run, words=[of]); h.tells().done(run)
  def works(n, *code): one = h.replies("\n".join([f"# w{n}", *code, f"await bash('w{n}')"])); return one, h.bash(f"w{n}", one, len(code) + 2)
  h.says("Q1", "@ada"); says("S0", h.replies("w0()\nsay('S0')"), 2); one, a = works(1, "say('S1')"); says("S1", one, 2); two, b = works(2); holds(); h.ends(b, "x").done(two); holds(); h.ends(a, "x")
  says("Q2"); says("S2", one, 4); h.done(one)
  two, b = works(3); holds(); acts("stop", two); h.ends(b, **over)
  says("Q3"); acts("pause", two); holds(); run = h.plays("w5()"); h.ends(run); two, b = works(4, "say('S4')"); says("Q4"); h.ends(b, "x").writes(two, '\nsay("S5. It'); holds(); acts("stop", two, "@bob"); h.done(two, **over); holds(); h.bash("ls", run)
  says("Q5"); one, a = works(6); h.ends(one); says("Q9"); h.makes("cut", text="", clear=False); h.tells(); holds(); says("Q6"); says("S6", h.replies("\nsay('S6')"), 2); h.ends(a, "x"); holds()
  one, a = works(7, "say('S7')"); h.ends(one); two, b = works(8); holds(); says("Q7"); says("S7", one, 2); h.ends(b, "x").done(two); holds(); h.ends(a, "x"); holds()
  assert " ".join(was) == "Q1 w0 S0 S1 w2 w1 S2 Q2 w3 You stopped Q3 You paused w5 S4 w4 S5 Q4 bob Q5 w6 Q9 Compacted Q6 S6 S7 w8 w7 Q7"
  for behind in "", "w9()\n":  # an answer that is still written as the past is cut, and is said behind it
    h, was = hand(), []; one = h.begin(); h.grows(one, f"{behind}say('S9')\n").makes("cut", text="", clear=False); h.tells(); holds(); h.writes(one, f"{behind}say('S9')\n"); says("S9", one, 1 + bool(behind)); h.done(one); holds()

@law('f"open {name}|', '"', ':[a-z]+(', ':9(', "itertools.count(1)", "(1, 2, 2)", "bare_(1)", "0", "sorted(parts)", "parts", '(n < len(those)))', '0)', '" " in m[2].strip()', "1", '.strip() or not m', ' or not m', 'node[2][1:]', 'node[2]', "said[:1].lower()", "said[:1]", "(failed", "(0", 'within() - 18', '99', (Work, "[:-1] ", " "), ['took >= 1 and ', ' if bare_(n) <= room', " if rank != 1 or lines_ <= room - bare_(n)", " + 2 * (n < len(those))", ' if path[n] == "/"', " - 5 - measured(spelled(words_[:1], 0))", '*over("below")', "said[m.end(1):m.start(2)].rstrip() + "])
def one_row(hand):
  """All work between two answers is one row: its purpose or first words, what ran and what came last. A failed one leads on."""
  h = hand()
  def works(program_, run, ok=None, **ended):
    one = h.replies(program_); h.ends(h.begin("bash", run, "", 600, ".", ok, by=one, line=2), **ended).done(one)
  works("r = 0\nr = await bash('ls nowhere')", "ls nowhere", [0], fails=True, value="no such folder", code=1); works("r = 0\nr = await bash('ls nowhere .')", "ls nowhere .", value="a.py", code=0); h.says("It is here")
  h.press("Ran 2 commands", 0).press("retried"); assert h.lit() == h.finds("ls nowhere .")
  assert h.page[h.page.rindex("retried"):h.page.rindex("Ran ls")].count("\n") == 2
  works("# Build it\nr = await bash('make')", "make", value=""); works("# Try it\nr = await bash('make test')", "make test", value="7 passed")
  works("# Put it in\nr = await bash('git')", "git commit -m 'fix: one' -m 'By: a b'; git commit -m \"c $i\"; git commit -m 'fix: the price holds the tax'", value=""); assert "The price holds the tax   ran make, make test and git commit" in h.page.replace("make test, git", "make test and git")
  h = hand(wide=40); one = h.replies("t = await read('a')"); h.ends(h.begin("read", "/opt/shop/letters/AGENTS.md", ".", by=one), value="# Rule\n" * 50).done(one).sees("/AGENTS.md", no=["/opt"]).press("/AGENTS.md").sees("40  # Rule", "10 lines below")
  h = hand(wide=60); one = h.replies("# The quotes of all shipped skills are read anew\nawait write('a')"); h.ends(h.begin("write", "quote_all_skills.py", "x", ".", "", by=one, line=2)).done(one); assert len(h.line("quote_all_skills.py")) <= 54 and not re.search(r"  0(\.\d+)?s", h.page) and "   changed quote_all" in h.page
  for name, no in ("src/configuration_file.json", ["+1"]), ("src/settings.json", ["zz"]): h = hand(wide=40); one = h.replies("await write(t)"); h.ends(h.begin("write", name, "b", ".", "a", by=one), lines=1, gone=1).done(one).sees(name[4:], *["+1 −1"] * (no == ["zz"]), no=no)
  h = hand(); one = h.replies("")
  call = lambda kind, *words, **ended: (h.ends(made := h.begin(kind, *words, by=one), **ended), h.view.talk.acts[made])[1]
  reads, change = lambda *paths: [call("read", path, ".") for path in paths], lambda path, more, less: call("write", path, "b", ".", "a", lines=more, gone=less)
  ran = lambda said: [call("bash", said, "", 600, ".", None)]; ran_, two = [*ran("make all the things today"), *reads("a-very-long-name.txt")], [change("agents/SKILL.md", 20, 11), change("brief/SKILL.md", 3, 0)]
  for shown, room_, those in (("Read …/abcdef/gh/notes.txt", 28, reads("日本語/abcdef/gh/notes.txt")), ("Read …/extraordinarily-long-folder/", 35, reads("src/extraordinarily-long-folder/")), ("Read mac/config/a.py, ios/config/a.py", 99, reads("apps/mac/config/a.py", "apps/ios/config/a.py")),
      ("Changed agents/SKILL.md +20 −11 …", 40, [*two, *ran_]), ("Read a.py", 7, reads("a.py")), ("Ran git log -C blog -3", 40, ran("git -C blog log -3")), ("Ran git log, make", 40, ran("git log; make")), ("Ran git log -C blog -3", 40, [call("bash", "git fetch; git -C blog log -3", "", 600, ".", None, code=1)]), ("Ran make all the things…", 26, ran_), ("Changed agents/SKILL.md, brief/SKILL.md", 49, two), ("Changed agents/SKILL.md +20 −11, brief/SKILL.md +3", 50, two),
      ("You answered, changed c.py +1 −1", 40, [call("ask", "@people", "str", "Which?", value="blue as the sea is", who="@ada"), change("c.py", 1, 1)])): assert (got := h.letters(h.spelled(h.summed(those), room_))) == shown, got

@law('tall(all_ := column(*small_), within(', 'bool(all_ := column(*small_', "some.pop()", "break", "None or agent_of(b)", "None", "asked_[1:]", "0", "(len(asked_) == ROLLS + 1)", "0", "* bool(asked_[most:])", "* 0", "if last_line(those[-1]) else []", "* 0", "all(b.exit == 0 for b in runs_)", "0", '/|[', '[', r"(?::|\s+[–—-])\s+", r"\W+", r"(?::|\s+[–—-])\s+", ":::", 'open_ or bad ', 'open_ ', "|holds", '?|holds', "n < last_", "0", "short(name_of(who), most)", "name_of(who)", 'OPTIONS.sub("", code_)', "code_", "(map(asks_me, those)", '(b.kind == "ask" for b in those', (Work, '"))[1', '"))[0', "one_ or"), [', "raise Refused("', "(b.error or way_(b) not in known_) and ", " or one_.cut", "not FAILS.search(said) and", '(?<!/)', r"(?=[.,:;!)]*(?:\s|\Z))", "p.code or ", r"|[:=] ?0\b", "(\\})?", r"You owe \{"], wide=70)
def says_itself(h):
  """A closed row shows a small change whole, what each agent found and how far a stopped command came. A failure is red until its agent goes on."""
  one = h.replies("t = await read('a.py')\nawait write(t)"); h.ends(h.begin("read", "a.py", ".", by=one), value="x")
  two = h.begin("write", "a.py", "one\nnew\n\n", ".", "one\nold\n\n", by=one, line=2); h.ends(two, lines=1, gone=1); act = h.view.talk.acts[two]; act.cut = 9; h.done(one).sees("Changed a.py", no=["new"])
  act.cut = 0; h.says("So").shows("2 − old", "2 + new", no=["read a.py", "\n3"]); act.words[1] = "new " * 999; h.says("On").shows(no=["+ new"])
  a, b = (h.begin("ask", who, "str", f"Look at the {who}", by=one) for who in ("door" + "-top" * 9, "roof")); h.ends(one).sees("Waiting for 2 agents", "Look at the door", no=["? "]); c = h.bash("echo", one); h.ends(a, value=f"door{'-top' * 9}: It holds").shows("-top-t…", "It holds", "Look at the roof", no=[": It"]).ends(c, code=0)
  h.ends(b, value="roof leaks").press("roof leaks")
  [h.ends(h.bash(f"echo {n}", one), value="else: pass", code=0) for n in range(4)]; h.done(one).sees("ran 5 comma", "all ok").ends(h.bash("echo", one), value="FAILED a.py::tax - 3 == 4", code=0).sees(no=["all ok"]).ends(h.bash("ls", one), value="a very long name of a folder/errors.py", code=0).sees("all ok"); [(h.ends(h.bash("ls", one), value=said, code=0), h.sees("all ok")) for said in ("errors/mod.rs", "src/errors")]; assert not h.OUTCOME.match("7 nothing_moves") and not h.FAILS.search("Errors: 0")
  h.ends(h.bash("count", one), value="list 1\nlist 2", error="it was stopped", stopped="@ada").sees("list 2").says("Now")
  one = h.replies("raise Refused('No program')"); [h.ends(h.bash(n, one), value="", code=0) for n in "ab"]; h.fails(one, "No program").done(one)
  for look in "bad", "dim": assert look in h.finds("✗", look=True) and "all ok" not in (h.line("No program") or "all ok"); two = h.replies("say('On', 'judge')"); h.speaks("On", by=two, who="judge"); h.tells().done(two)
  one = h.replies(f"say('I go on')\nawait bash('{'echo a; ' * 20}', ok=None)"); h.bash("echo a", one, 2); h.ends(one).rest(2).sees("echo a", no=["say(", "ok="])
  assert not next(node for node in nodes(h.tree, "t") if "echo a; " in json.dumps(node))[1].get("cut")
  for owed, said in ("", "nobody waits for"), ("'ask5': 'str'", "does not fit the"): one = h.replies("answer(1, 'ask5')"); h.ends(h.bash("ls", one), value="a", code=0).fails(one, f"furb.Refused: You owe {{{owed}}}: 1 is no answer to ask5").done(one).shows(said, no=["You owe"])
  for many in 8, 9: h.says("Next"); one = h.replies("1"); [h.ends(h.begin("ask", f"n{n}", "str", "", by=one), value="x") for n in range(many)]; h.done(one).shows(*["n7"] * (many == 8), *["2 more"] * (many == 9), no=["n8", "1 more"])
@law(", not me.touched", ", True", "a.at < me.began - ")
def went_on(hand):
  """A window that opens while an agent works says that nothing was lost once a step from before runs on. One with a newer furb says nothing."""
  for old, touched in (60, 0), (0, 0), (60, 1.8e9):
    h = hand(opens={"touched": touched}, does="waits"); one = h.bash("make", h.replies("await bash('make')")); h.view.talk.acts[one].at -= old; h.rest(3); assert ("nothing is lost" in h.page) == (old > touched)

@law(' getattr(x, "held", "") == r["name"]', " 0", 'me.now - r["since"] >= 2', "1", "[\\w -]+", ".*?", '] + more', '] + more; self.again(a)', 'not dry_in(s.talk)', '1', '* bool(a.talk.half)', '* 0', (Parts, 'a.runs.get("stuck")', "0"), [', "unnamed", "rename"', " * (not open_)"])
def held_once(hand):
  """What had held a reply up is one row, its reason behind a press, only where he waited for it, and gone while it is held again."""
  h = hand(); one = h.begin()
  held = lambda: [h.stuck(why) for why in ("/login signs in, and /kits too. None is here", None)]
  held(); h.grows(one, "x = 1").sees(no=["It went on"])
  held(); held(); h.press("It went on after"); assert h.page.count("/login signs in") == 1
  h.stuck("No network").sees(no=["It went on"])
  h = hand(); one = h.begin(); h.grows(one, "say('''Half of it. ").done(one, error="cut: it broke off"); two = h.begin(); h.stuck("No network. Go on by /model", until=h.now + 40).sees("Half", "above broke off", no=["It broke off"])
  h.press("furb tries again"); assert h.page.count("another model") == 1
  asked = []; h.view.talk.again = lambda *a: asked.append(a); [h.makes("wrote", name=two, text="x\n") for _ in "abc"]; h.tells(last=3); assert len(asked) == 1
  h.done(h.replies("if unnamed(): rename('A')")).sees(no=["Computed"])

@law("(put_away | stands)", "stands", wide=150)
def sum_stays(h):
  """What all sessions of a project cost counts those that ended before this window began."""
  h.sessions["old"] = h.sessions["main"] | {"id": "old", "cost": 2.5}; h.put_away.clear(); h.knows_costs(""); h.shows("$2.50")

@law(": return halted_by(b)", ": return 'stopped'", "(each.exit or each.fails)", "each.exit", 'b.last == a.fault["cause"]', "0", r're.sub(r"\A\s*\n", "", said.replace("\r\n", "\n"))', "said", 'b.halted not in (True, "furb")', '0', [' by.who if by and by.kind == "run" and by.who else', "-most:])], why_", ' and a.kind in PROGRAMS'])
def ends_so(hand):
  """A failed command shows its output like any other, with the reason below it where furb ended it. A stopped one says by whom."""
  def works(h, **ended):
    one = h.replies("await bash('make')"); two = h.begin("bash", "make", "", 600, ".", [0], by=one); h.ends(two, **ended)
    said = ended.get("error") or str(ended.get("value") or "It wrote nothing"); h.prints(one, said, fault={"line": 1, "why": f"furb.Refused: {said}".rpartition("\n")[2]}); h.rows["main"][-1]["cause"] = h.row - 1; h.tells().done(one); return one
  h = hand(); works(h, value="\n\nfirst of it\nerror: no rule", code=2, fails=True)
  h.press("Ran make"); assert "bad" not in h.finds("first of it", look=True) and h.page.count("no rule") == 2 and "└  first" in h.page
  works(h, value="", code=3, fails=True); h.sees(no=["wrote nothing"])
  for by, said in ("", "you"), ("@bob", "@bob"), ("reply1", "main"):
    h = hand(); by = by or h.plays("stop('bash1')"); works(h, value="half of it", error="it was stopped", stopped=by); h.press("Ran make").shows(f"stopped by {said}", "half of it")
  h.ends(h.replies("x"), stopped="@ada").done(h.begin("bash", "x")); assert "Stopped" in h.foot
  for by, word in ("@ada", "Stopped"), ("lead", "Stopped"), ("", "Done"): h = hand().says("Go"); one = h.replies("bash('make')"); two = h.begin("bash", "make", by=one); h.done(one).rest().ends(two, error="stopped", stopped=by or one).state(does="rests").rest(); assert word in h.foot, h.foot  # what ran on behind its reply

@law('mine.get(k) != me.had.get(k)', '1', '{*mine, *me.had}', 'mine', ["me.had = as_kept(kept_now()); ", "  me.had = {k: v for k, v in as_kept(kept_now()).items() if k not in early_}\n"])
def opened_in_one(hand):
  """A part of the side that he opened or folded in one window stands so in the next one, whatever an older window of his still shows as it closes."""
  h = hand(wide=150).types("a").rest(); n = h.beside(); parts_, saves = lambda one: (one.notes["window.main"].get("drawers") or {}).get("open"), lambda one: (one.own["keeps_state"](), one.rest())
  h.turns_drawer("accounts"); saves(h); assert parts_(h) == ["accounts"]; n.told(notes=h.notes); saves(n); assert parts_(n) == ["accounts"]
  assert h.beside().own["drawers"].open == ["accounts"]; n.turns_drawer("context"); saves(n); assert parts_(n) == ["context"]; h.told(notes=n.notes); saves(h); assert parts_(h) == ["context"]
  n = h.beside(); n.drawers.open = []; saves(n); h.told(notes=n.notes); saves(h); assert not parts_(h)

@law("a.end is None and controls_of(key_, s)", "0", "; self.open.add(name)")
def on_its_way(hand):
  """A pause counts until its program ends."""
  for late in (True, False):
    h = hand(); h.deaf = late; h.key("ctrl+z"); late or h.plays("pause()"); h.key("ctrl+z"); late and h.links(); h.plays("resume()"); late or h.key("ctrl+z"); assert [one["code"] for one in h.of("run")] == ["pause()", "resume()"] + ["pause()"] * (not late)
  h = hand(); one = h.plays("pause()"); runs = h.working; h.ends(one).state(runs=runs).sends("/resume"); assert h.last("run")["code"] == "resume()"  # a new session runs it again

@law("all_rows * unsure()", '0', '- said_', '- len(seen_)', 'named_so.wide,', '0,', ["long_so or ", "or named_so.open ", '0 if is_first() else '])
def held_open(hand):
  """The list behind @ has its height before the files come, so no row moves then. Late ones stand before all sessions."""
  h = hand().stands("judge").knows().changes("docs/a.md").says("Go")
  row = lambda name="≡ docs/a.md", said="@": (rows := [r.strip() for r in h.page.split("\n")]).index(said) - max(n for n, r in enumerate(rows) if name in r)
  comes = lambda *those: h.told(given={"key": h.sent("paths")[-1]["key"], "value": [*those]})
  h.deaf = True; h.types("@"); was = row()
  h.rest(0.4).sees("looking for files"); assert row() == was
  h.now += 1; comes(*(f"docs/{n}.md" for n in range(20)))
  assert row() == was and row("docs/0.md") == was - 1
  h.types("ju").rest(); was = row("◇ judge", "@ju"); comes(); assert row("◇ judge", "@ju") == was
  h = hand(high=40).types("/"); wide = lambda: next(o["w"] for _, o, cell in nodes(h.tree, "t") if cell[:1] == [["/", "bold"]]); was = wide(); h.types("quit"); assert wide() == was and h.named_so.rows == 1
  h = hand().stands("judge").knows(); h.deaf = True; h.types("@"); assert h.named_so.rows == 1  # below the input nothing moves, so no row waits for them

@law("draft.born == sight.low", "0")
def one_place(h):
  """The first page stays for who wrote before his session stood, and his words stay in their row."""
  talk, row_ = h.view.talk, lambda: h.page[:h.page.index("Python")].count("\n"); talk.come = False; h.types("a"); was = row_(); talk.come = True; h.types("b").sees("What should we work on"); assert row_() == was

@law("None in (those, lone)", "those is None", "begun is False", "0", ' is_new() or', (Setup, '(4 ', '(3 '), kits=("setup", "providers"))
def keeps_aim(hand):
  """No row of the first page moves under his press, in whatever order its offers come."""
  known = ("models", []), ("setup offers", [*"abcd"]), ("providers here", {"claude": ""})
  for order, at in itertools.product(itertools.permutations(known), ("/room", "")):
    h, spots = hand(cwd="/home/ada" + at, wide=80), {}  # with no sidebar, whose words in the same row hide a move
    for name, value in ("models", None), *order:
      h.gives[name] = value; h.seen.clear(); h.knows(1)
      assert all(spots.setdefault(row, n) == n for n, row in enumerate(h.page.split("\n")) if row.strip()), h.page

@law('emit("held", name, said)', "0", "bool(self.seeks())", "0", 'me.now - since_ < 10', "1", ' waits_ and key_[0] in ("enter", "tab")', " 0", ")) if unsure(1e9)", ")) if unsure()", 'given("models", 60) is None', "0", '[-1:] not in ("", " ")')
def waits_in_order(hand):
  """Enter or tab behind a name that furb still seeks waits for it, as do the next keys. With no answer it says so and keeps his letters."""
  def cut(level): h = hand(model="opus"); h.seen.clear(); h.deaf = True; h.sends(f"/effort {level}"); return h
  h = cut("wild"); h.links(); assert not h.of("run")
  h = cut("high"); h.rest(11).sees("so enter did nothing", no=["delivered"]).enter().shows("sending")
  for name in "tab", "enter":
    h = hand(); h.files("src/other.py"); h.deaf = True
    h.types("@oth").rest(3).key(name).types("now")
    h.links().drafts("@src/other.py now")
  h.key("ctrl+c"); h.deaf = True
  for ends in (lambda: h.rest(11), lambda: h.key("esc")):
    h.sends("@zz").types("y"); ends()
    h.enter(); assert h.sent("say")[-1]["text"] == "@zz y" and not h.draft
  h = hand(); h.gives |= {"paths": ["/home/ada/beside/"], "begin": h.brief("main")}; h.press("room ▾"); h.deaf = True; h.sends("besi")
  h.links(); assert h.last("begin")["folder"] == "/home/ada/beside"

@law("[*(w for w in named_so.seen if sign != \"/\" or command_of(w[0])), *(w for w in got if tuple(w[:2]) not in names_)]", "got", ' if sign != "/" or command_of(w[0])', "")
def seen_still(hand):
  """What a list shows for a word stays while the session reads it anew, but for a command that is gone: enter takes the lit name and sends nothing."""
  has = lambda *names: h.state(commands=[{"name": n, "about": "", "kit": "x", "words": []} for n in names]).rest()
  h = hand(); has("goal", "goal2"); h.types("/goa").rest(1); h.shows("/goal2"); has("goal"); h.sees("/goal", no=["/goal2"])
  h = hand()
  h.files("src/notes.md").types("@not"); h.files().rest(24)
  h.enter(); assert h.draft.strip() == "@src/notes.md" and not h.said
@law("is_guess(*named_so.seen[0])", "0", "min(3, fit - 1)", "3", " or is_name(s.who)", (Window, "log[::-", "log[:-3:-"))
def comes_late(hand):
  """A command that comes late goes before one that only holds his letters, and what a program did between two skills parts them not."""
  has = lambda *names: (h.state(commands=[{"name": n, "about": "", "kit": "x", "words": []} for n in names]), h.rest())
  h = hand(high=14); has("bleak", "gleam", "pleat", "sleat"); h.types("/lea").key(*["down"] * 4).shows("/sleat")
  h = hand()
  has("clear"); h.types("/lea").shows("No match for"); has("clear", "learn"); h.sees("/learn", no=["No match for"])
  told = lambda name: (h.makes("told", name=f"skill {name}", text="Do so."), h.tells()); told("tone"); one = h.begin(); h.says("One"); told("look"); h.ends(one).says("Go", "@ada"); told("last"); h.shows("Read the skill last")
@law('THINKS.get(each, "")', '""', 'basename(low) == ".."', "0", '(from_ := show("brings", name))', "0", "known_now() and not names_: return NO_LEVELS", "0: pass", ['low == "~" or ', ' sign != "@" and as_path(low) != low or', ' and not not_here(low)', ' not_here(name[1:]) or', '(NO_LEVELS, "warn")', ', "setting"'])
def offers_what_fits(hand):
  """What each choice gives, which level is none, what a folder holds, and which kit brings a command."""
  h = hand(); offers = lambda said, *words: (h.key("ctrl+u"), h.types(said), h.rest(), h.sees(*words))
  words, hears = [], h.hears; h.hears = lambda line: words.append(line.get("word")) or hears(line)
  for said in ("@..", "@~", "@../src/.."): offers(said); assert f"{said[1:]}/" in words
  h.settings = [setting("model.first", "Where it begins", "text", "")]; offers("/config begins", "model.first")
  h.brings(near='@draws("brings")\ndef _(below, name): return ["/clar comes with the kit clar. Get it with ", "/install ada/clar"] if name == "clar" else below()\n')
  h.state(commands=[{"name": "clear", "about": "", "kit": "x", "words": []}]); offers("/clar", "comes with the kit clar", "/install ada/clar")
  h = hand(); h.files("../yard/").sends("/cd .."); assert "yard" not in str(h.said) and h.said
  h.types("/effort ").sees("Thinks a while, takes longer")
  h = hand(model="tiny").types("/effort ").sees("This model has no levels").sends("high"); assert not h.of("run")

@law('draft.python or not', 'not', "n < many_ or n in enter_ + ends", "1", "k[0] == \"enter\"", '0', '[*parted[:n], "   "]', 'parted[:n]', 'aside")] * long', 'aside")]', '(caret >= len(said))', '1', "min(len(those_), room_)", "len(those_)", "(free", "(999", (Window, "=4,", "=1,", " if one != name"), (Choose, "n, 0", "n, 14"), [' or "no model" * view.talk.come', 'me.width - 4 if isinstance(v, Sheet) else ', "*[says_(n, 999) for n in ends], ", "*[says_(n, 4, 4) for n in enter_], ", ' or k[0] == "esc esc"', "*who_(12) * bool(to)", ', by_(base, least=4, most=16)', " and measured(made) <= left", 'fitting(letters(pieces(left)), "bold", least=4, pre="  ", post="  "), ', ' - measured(said)', " - (caret >= len(said))", "*machine_(4), "], kits=["questions"])
def rows_have_room(hand):
  """In a window of each width from 30 to 160 columns the head of a list, that of a question, the row of the input and the foot hold no more than their room, and what matters most stands there first, with names in Japanese too."""
  long, japan = "acp/opencode/opencode/deepseek-v4.1-flash-free-of-charge", "日本語の長い名前のエージェント"
  h = hand(model=long); h.told(accounts=[{"name": "ada", "limits": [], "who": "ada"}]); none = hand(); none.gives["models"] = []; none.told(accounts=[]).rest(70); far = hand(model=long).machines("box"); asks = hand(); asks.begin(); wide_ = h.measured; whole = lambda node: "".join(p[0] for row in drawn(node) for p in row)
  for text in ["Which color should the door of the room have?", japan + "はどれですか", "Which port?"] * 3: asks.asks(text, "red", "blue")
  asks.rest(2)
  for wide in range(30, 161):
    for each in (h, asks, none): each.step(["size", wide, 40])
    under = whole(none.goes_out("main", None)); assert wide_(under) <= none.within() - 4 and (wide < 34 or "no " in under) and (wide < 40 or "no model" in under), (wide, under)
    for name in ("main", japan):
      under = whole(h.goes_out(name, None)); assert wide_(under) <= h.within() - 4, (wide, under)
      far.step(["size", wide, 40]); under_ = whole(far.goes_out(name, None)); assert "room ▾" not in under_ or "thi" in under_, (wide, under_)
      assert (wide < 34 or "dee" in under) and (wide < 70 or name != "main" or "1 kit ▾" in under and "room ▾" in under), (wide, under)
    for stands in ([], [("Working", "dim"), (" 7m", "faint"), ("  8 to review", "warn", "view model"), (japan, "accent", "file plan.md")]):
      for does in "send", f"use {long[:26]}":
       for before in [], [("esc esc", "stop")]:  # no key behind one with no room, or its place would say that it is the next: but enter and the way out
        foot = whole(h.hints([*before, ("enter", does), ("/", "all commands"), ("@", "files"), ("esc", "back")], stands)).rstrip(); assert not re.search(r"\w(enter|esc)", foot), (wide, foot); assert wide_(foot) <= h.within() and "esc" in foot and "enter" in foot and (not before or wide < 48 or "stop" in foot) and ("files" not in foot or "commands" in foot), (wide, foot)
    for said, at in ("", 0), (japan[:wide // 6], 0), (japan[:wide // 6], 99):
      left, _, right = h.headed([("設定 Settings", "bold")], h.edit(said, at), wide - 6, ("  3 changed", "accent"), ("  " + japan, "faint"))[2]
      free = wide - 6 - left[1]["w"] - wide_(said) - (at >= len(said)) - right[1]["w"]; assert (free in (0, 1) or free > 0 and left[1]["w"] in (2, 17)) and left[1]["w"] not in range(3, 7), (wide, said, at, left, right)
      assert "esc" in whole(right) and ("changed" not in whole(right) or left[1]["w"] >= 4 + 13), (wide, left, right)
    head = next((row for row in asks.page.split("\n") if re.match(r"\W*1  (Which|2 3)", row)), ""); assert head and wide_(head) <= wide and all(f"{n}" in head for n in range(1, 10)) and (wide < 38 or "Which" in head), (wide, asks.page)
  for aside in 0, 1:
    if aside: h.says("Hi", "@ada"); h.types("half").key("ctrl+s")
    for wide in range(40, 161): h.step(["size", wide, 40]); under = whole(h.goes_out("main", {"name": "researcher", "says": ["x"]})); assert ("to re" if aside and wide < 80 else "to researcher" if wide >= 46 else "to rese") in under and wide_(under) <= h.within() - 4, (wide, under)
  h = hand(wide=36); h.key("ctrl+y").types("x").key("ctrl+s").shows("⌃S")
  h = hand(); h.settings = [setting("names", "Names", "list of text", [f"name {n}" for n in range(2000)])]; asked, some_ = [], h.some_of; h.own["some_of"] = lambda those, n: asked.append(n) or some_(those, n); h.sends("/config").rest().shows("name 0"); assert 0 < len(asked) < 1500, len(asked)
  h = hand(wide=46); h.settings = [setting("model", "Model", "text", "a", file="furb.toml")]; h.sends("/config").shows("enter change   delete reset", no=["details"])
  for many in range(1, 10):
    for room in range(4, 161): made = h.in_room(room, *((n, japan[:n + 3] * 2, japan[:n + 1]) for n in range(many))); assert [*made] == [*range(many)] and sum(map(wide_, made.values())) <= room and (made[0] or room < 2), (room, made)

@law('bool(me.far)', '0', "by * by != 1 or by != was[2]", "1", 'puts_here("")', "0", (Input, "1 - "))
def of_a_mac(h):
  """The keys of a Mac cut and mark what he writes, take back an edit and bring it again. Letters typed one by one are one."""
  h.me.far = True; h.step(["paste", "red"]).types(" door").key("super+a", "super+x").sees("copied 8 characters, if this terminal allows it"); assert not h.draft
  for key, left in ("super+z", "red door"), ("super+z", "red"), ("super+shift+z", "red door"): h.key(key).drafts(left)
@law("each.why and not", "not", "not (me.parts or ", "not (", "parts or me.far)", "parts)")
def no_clipboard(h):
  """A copy that no clipboard took says so. Over ssh nobody can know, and an app takes it itself."""
  for h.me.far, h.me.parts, why, says in (0, 0, "", 0), (1, 0, "1", 0), (0, 1, "1", 0), (0, 0, "1", 1): h.copy("a", True); h.wrote([*h.beside_it][-1], None, why); assert says == len(h.notices), why

@law("me.turned = many", "me.turned = 3", " settles()\n  skip", " skip")
def silent(hand):
  """A row below what he reads goes in silence, since all that he sees stands: the next frame and his wheel go on there."""
  for turns in (False, True):
    h = hand().sends("Go"); one = h.replies("say(" + repr("\n".join(f"- row {n} of it" for n in range(90))) + ")"); h.rest()
    first = h.feed["first"]
    for _ in range(2): h.lays(60, [[first, 92], [one, 2]])
    h.ends(one)
    if turns: h.wheels("up")
    else: h.rest()
    assert (told := h.feed)["skip"] == 60 + turns and told["still"] != turns

@law('starts(those) in me.laid', '0', "way_ and lacks() and me.linked", "0", "(sure_", "(0", ' "" if lacks() else')
def opens_at_new(h):
  """A session with many new rows opens where they begin and says how much is below, with over a window of them at the end."""
  
  def comes(name, n):
    h.stands(name, by="main"); said = lambda word: h.speaks(word, name)
    seen = said("Old"); [said(f"Word {k}") for k in range(n)]
    h.notes[f"window.{name}"] = {"place": {"seen": seen}}; h.told(notes=h.notes); h.goes_to(name); h.rest(); return str(seen + 1)
  more = lambda: int((re.search(r"(\d+) more lines", h.page) or "00")[1])
  first = comes("kid", 900); assert h.feed["first"] == first
  h.lies(20); assert more() == 884
  h.key("pagedown").lies(); assert 870 < more() < 880
  h.lets.most = 300; first = comes("far", 900); assert not h.feed["first"]
  h.lies(20); assert re.search(r"↑ over \d{3} new lines", h.page)
  h.press("new lines").rest(); assert h.feed["first"] == first

@law("those[a:b]) / (b - a)", "those[a:a + 1])", "max(measured(most), measured(least))", "measured(most)", "(n + 1) * free // n_ - n * free // n_", "1")
def curves(hand):
  """A curve ends at the edge of its room, each of its numbers is named by one click, and those of one column stand by their middle."""
  curve = hand().own["curve"]
  for those, wide in ([*range(1, 21)], 70), ([0, 48] * 60, 64), ([1, -12345678], 30):
    *steps, foot = drawn(curve(those, wide, "call", lambda a, b: f"at {a} {b}", str(max(those)), ("first", "last")))
    assert len(steps) == 6 and {sum(len(p[0]) for p in one) for one in [*steps, foot]} == {wide}, steps
    seen = [p[1].split()[1:] for p in steps[0] if p[1]]; assert [n for a, b in seen for n in range(int(a), int(b))] == [*range(len(those))]
    if wide == 64: assert {p[0] for p in steps[3] if p[1]} == {"█"} and {p[0].strip() for p in steps[2] if p[1]} == {""}, steps

@law("(least > high or most + tall < low)", "0", " sight.parts.get(key_) != part_", " 0", "- me.height, skip + 2 * me.height)", "+ 9, skip + 9)", " tall and tall", " (tall or 0)")
def near_alone(h):
  """Of a message of 1,200 rows a page holds those near the screen, and all that he sees."""
  many = lambda n, said="": "".join(f"- row {k}{said}\n" for k in range(n))
  def sees(row="", turns=1): seen = h.lies(turns); assert row in "\n".join(seen) and all(any(seen[n:n + 4]) for n in range(31)) and len(json.dumps(nodes(h.tree, "f"))) < 50_000
  h.says(f"{many(900)}<details open><summary>A fold</summary>\n\n{many(99, ' inside')}</details>\n{many(200, ' behind')}"); sees()
  h.key("end").lies(4); high = h.laid[(one := str(h.row))]
  h.folds[f"part {one} 900 A fold"] = True; sees("row 199 behind", 2); assert h.laid[one] == high - 99

@law(" t.last and", "", "if t and t.last", "if 0", " <= t.had) else", " < 0) else", (Window, "return again(rest_)", "return"), (Window, 'any(line["in"] != view.id for line in on_way("past"))', 'on_way("past")'), (Window, "follows(id), 0, True", "follows(id), 0, False"), (Parts, "(view.id, key_), lambda", "key_, lambda"), (Parts, "sight.stood.get(view.id)", "sight.keys"), (Window, "}, t.last)  # no", "}, 0)  # no"), (Window, " and len(rows_in(t.log)[0]) < me.height // 2", " and 0"), (Window, "if to == view.id and had", "if 0 and had"), (Window, "if late_ else 0.1)", "if late_ else 0)"), (Window, "view.shown == view.since and ", ""), (Window, "x.end is None for x in in_row(a)", "(x.works or x.end is None) for x in in_row(a)"), (Window, "left.add(id); aside_[id] = t", "left.add(id); t"), "s.talk.id, row", "row")
def at_hand(h):
  """The sessions around him are here before his click: each shows at once, with what ended long ago as ended, and waits a tenth of a second at most for what it does now. One that he left shows as it stood. A job of hours holds no row behind it."""
  h.says("Here"); h.stands("kid").stands("other", project="q"); aside = h.aside_
  def fills():
    h.says("Early words", to="kid"); h.makes("call", "kid", name="reply#", kind="reply", by="", line=None, words=[]); one = h.begin(to="kid"); h.writes(one, "make()", to="kid")
    for _ in range(300): h.ends(h.begin("bash", "make", by=one, to="kid"), value="built", to="kid")
    h.ends(one, to="kid"); h.makes("said", "kid", who="ask9", about="", text="Half", ask="", left=9); h.says("Late words", to="kid")
  h.gives["whole"] = {"did": "said", "text": "Half of it"}; h.at_once(fills); h.talks.pop("kid", None); h.own["stands"]["kid"].pop("row", None); aside.clear()
  h.own["waits_for_it"]({"key": "old", "do": "past", "in": "main"})
  h.me.due, h.me.touched = None, h.me.now; h.own["warms"](); assert h.me.due
  h.rest(700)
  for _ in range(4): h.rest(2)
  assert [*aside] == ["kid"] and aside["kid"].whole and all(a.end for a in aside["kid"].acts.values()) and ("context", "kid") in h.to
  assert [to for do, to in h.to if do == "whole"] == ["kid"], h.to  # the rest of a long row comes from its own session
  held = h.holds("open")
  for _ in "ab":
    h.points("").goes_to("kid"); h.step(far=0.05); h.sees(no=["Late words"]); h.step(far=0.06); h.sees("Early words", "Ran make 300 times", "Late words"); assert held[-1]["after"] == h.row
    rows_ = {at: kept for at, kept in h.sight.drawn.items() if at[0] == "kid"}; assert rows_ and (_ == "a" or all(was[at] is kept for at, kept in rows_.items()))
    h.rest(); was = {**h.sight.drawn}; h.goes_to("main"); h.rest(); t = h.talks["kid"]; h.leaves("kid"); assert aside["kid"] is t; h.rest(700)
  del h.hears; aside.clear(); h.stands("born").knows(2); h.knows(2); h.speaks("Early words", "born"); h.sessions["born"] |= {"does": "asks", "question": "Which?", "last": h.now}; h.knows(2); h.goes("born"); h.sees("Early words").goes("main"); one = h.replies("x = bash('make')"); job = h.begin("bash", "make", by=one); h.says("Also", "@ada"); h.ends(one)
  for n in range(5): h.says(f"Ask {n}", "@ada"); h.done(h.replies("make()")); h.says(f"Step {n}")
  assert len(h.settled()[1]) > 4, h.settled()[1]

@law("leaves(t.id)", "0", "self.here.difference_update(a.rows)", "None", "min(top, half)", "half", "size > most ", "0 ", "acts) > most ", "acts) > 1e9 ", ' if x["in"] not in left', (Parts, "-400", "0"), (Window, "most:", "1e9:"))
def lets(h):
  """Beside many agents and after many rows it holds what is near to where he looks, and the rest comes again as he goes there."""
  h.lets.most = 80; many_ = [f"kid{n}" for n in range(9)]
  def works(n, to="main", no=0): one = h.begin("reply", to=to); h.writes(one, f"x = {n}", to=to); two = h.begin("bash", f"make {n}", by=one, to=to); h.ends(two, value=f"built {n}", to=to).ends(one, to=to); no or h.says(f"Step {n} holds", to=to)
  for name in many_:
    h.stands(name, by="main"); works(0, name); h.knows(1)
  h.knows()
  h.aside_.clear(); h.says("More", to="kid0"); assert [*h.talks] == ["main"]
  for n in range(60): h.at_once(lambda: works(n))
  h.says("Now"); t = h.view.talk
  one = h.replies("while True: await bash('make')")
  h.at_once(lambda: [h.ends(h.begin("bash", "make", by=one), value="built") for n in range(90)])
  for n in range(60): h.at_once(lambda: works(n, no=1))
  h.says("Still"); assert len(t.acts[one].acts) <= 80 and h.running()
  for _ in range(40): h.key("pageup")
  h.sees("Step 9 holds")
  h.ends(one)
  for n in range(500): h.given("whole", 1e9, row=n)
  h.rest(12).says("Then"); assert len(h.seen) < 430
  acts = [a for a in t.acts.values() if a.kind == "bash"]
  assert len(acts) == 210 and len(t.log) == len({one.key for one in t.log}) == 184
  for n in range(300): h.code(f"x = {n}  # " + "word " * 300, "py")
  assert len(h.code.had) < 160

@law("acts) > most ", "acts) > most // 4 ", "not top or")
def fills(hand):
  """A screen that needs thousands of old rows gets them however long each page takes, and asks for none twice."""
  for calls, most in (30, 4), (90, 8):
    h, g, asks, late = hand(), hand(), [], []; h.step = lambda *_, **more: None  # the past alone, not drawn
    hears, g.rows, g.sessions, g.lets.most = g.hears, h.rows, h.sessions, 80
    def runs(n): one = h.replies("make()"); [h.ends(h.begin("bash", "make", by=one), value="built") for _ in range(n)]; h.ends(one)
    for _ in range(60): runs(1); h.says("Done")
    for n in calls, *[1] * 60: runs(n)
    g.hears = lambda line: hears(line) if line["do"] != "past" else asks.append(line["before"]) or late.append(line) or []
    g.follows("main"); g.view.talk.whole = False
    for high in 40, 70:
      g.step(["size", 120, high])
      for _ in range(30): g.knows(11); late and g.step(*[["told", x] for x in hears(late.pop())])
    assert (g.view.talk.top or g.view.talk.whole) and len(asks) < most

# What stands over it.

ALLOW = lambda *who: [{"name": "allow", "kit": "people", "about": "Give a person a right", "words": [{"name": "who", "type": "str", "must": True, "choices": [*who]}, {"name": "may", "type": "", "must": True, "choices": ["read", "read all", "github:"]}]}]
@law(["and not is_guess(*got[0])", " not to and hand.pick <", ". Did you mean"])
def refused(h):
  """A command that cannot run stays and says why, or lists what it needs. A mistyped one names the near one, which enter never writes."""
  h.state(commands=ALLOW())
  def kept(said, why):
    h.sends(said); assert h.draft.rstrip() == said and why in h.page
    h.key("ctrl+c")
  kept("/modle opus", "Did you mean /model?")
  h.types("/odel").key("enter", "enter", "tab"); assert h.draft == "/odel" and not h.said
  h.key("down", "enter").drafts("/model ")

@law('low[-1:] == " "', "0", "sends(True)", "sends()", "if draft.text == left_ and me.now < at + 1.5: return", "pass", 'lit_ >= 0', '1', [', says=f"/effort {level}"', 'and name[-1:] not in "/:"'])
def runs_once(h):
  """Enter on the last word of a command runs it once: the next does nothing, also to a question that waits."""
  ran = lambda: [one["code"] for one in h.said if one["do"] == "run"]
  h.asks("Which?", "red", "blue"); h.rest(3).types("/effort ").key("down", "enter", "enter").rest(1); assert "/effort low" in h.page and len(ran()) == 1 and not [one for one in h.said if one["do"] == "answer"]
  h.types("/model "); assert "bold" not in h.finds("opus", look=True)
  h.key("down", "down", "enter")
  h.state(commands=ALLOW("bob", "eve")); many = len(ran()); h.sends("/allow ")
  h.key("down", "down", "enter"); assert h.draft == "/allow bob github:" and len(ran()) == many
  h.key("ctrl+c").sends("/allow bob "); assert "read" in ran()[-1] and "all" not in ran()[-1].replace("allow", "")
@law("(when(float", "(clock(float", "room_ - len(does) < (len(fact) if path else min(len(fact), 40))", "0", 'known.get("by") ', "0 ", "file[1] in FILES", "1", (Window, ' conf'), ["because_of(b) if wrong(b) or failing(b) else", r"|(?:~|\$[A-Z_]+)/[\w./-]+", ' or how == "bare" and said[0] in "~/"', r"|~/[\w./-]*[\w/]", r'(?<!@\")', ' and not at_(keys_)', " or at_(stands_)"])
def tells(h):
  """The foot says what the pointer rests on, then what a press does, and keeps a word of its own on which it rests."""
  h.gives["models"][0]["version"] = "Opus 9"
  foot = lambda name: h.points(name).foot.strip()
  h.says('See [the plan](docs/plan.md) and https://example.com/a/door', who="@ada")
  one = h.begin(); h.ends(h.bash("sh test.sh", one, 2), value="1 failed\nsee above", code=1).ends(one)
  assert not any(piece[2:] for piece in h.inline("`me.cwd` at 1/2.5 and /24.5")) and h.inline("`httpd.conf`")[0][2] == "file httpd.conf"
  assert [piece[2] for piece in h.inline("`~/a_b/c-1.md`, `$TMPDIR/it`, `a.py:3-9`, ~/a_b_c.md. Or (/tmp/a.py:3)") if piece[2:]] == ["file ~/a_b/c-1.md", "file $TMPDIR/it", "file a.py:3-9", "file ~/a_b_c.md", "file /tmp/a.py:3"]
  assert [piece[2] for piece in h.inline('See ~/it/Makefile, ~/it/, ~/ and @"~/it/a.md b.md" or /it/Makefile') if piece[2:]] == ["file ~/it/Makefile", "file ~/it/"]
  hour = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("tell when")); assert re.search(r"\d\d:\d\d:\d\d   \d+s ago", said := foot(hour))
  assert re.search(r"\d\d:\d\d:\d\d   exit 1: 1 failed   click to open it", said := foot(f"open {one}|2"))
  assert foot("view model").startswith("opus   effort high   Opus 9   by ada   click to")
  long = foot("file " + "a_folder/" * 9 + "plan.md"); assert long.startswith("…") and long.endswith("/plan.md") and "click" not in long
  h.brings(way='@draws("standing")\ndef _(below): return [("Go on", "accent", "view model")]\n'); assert foot("view model").startswith("Go on   opus   ")
  h.brings(way='@draws("hints")\ndef _(below): return [("ctrl+x", "models", "view model")]\n'); assert "click" not in foot("view model")
@law('*foot_words(stands_)', '("  ", ""), *stands_', ' " * (len("Preparing") - len(word_))', '"', (Input, ' " ", l', ' "", l'))
def foot_keeps(hand):
  """A word of the foot under the pointer, and all before it, stays in its column, and what a press does stands behind. So does what it offers as Thinking becomes Working."""
  h = hand(); keys_ = lambda word: (row := h.foot, row.index("esc esc"))[1] if word in h.foot else word
  one = h.begin(); at = {keys_("Thinking")}; h.writes(one, "await bash('make')"); at.add(keys_("Working")); h.rest(3); at.add(keys_("3s")); assert len(at) == 1, at
  for wide in (150, 70):
    h = hand(wide=wide).says("Go").rest(); h.brings(way='@draws("standing")\ndef _(below): return [("Waiting", "dim"), (" 7m", "faint"), ("  8 to review", "warn", "view model"), ("Go on", "accent", "file plan.md")]\n')
    bare = h.foot; upto = bare[:bare.index("Go on") + 5]; assert "7m  " in upto and "review  " in upto
    for name in ("view model", "file plan.md"): said = h.points(name).foot; assert said.startswith(upto) and said != bare, (upto, said)
@law('range(max(0, spot - 1), min(wide, spot + 2))', '[spot]', 'mark and show("compacts tip", at)', "0", (Context, ' and not mark'), kits=["compact"])
def says_where_it_compacts(hand):
  """The mark in the bar of the context, and each cell beside it, says what begins there by the words of the kit that sets it, and a press opens the context there too."""
  h = hand(wide=150, used=50000).says("Go").rest(); said = lambda name: h.points(name).foot.strip()
  assert "".join(piece[0] for row in drawn(h.tree) for piece in row if piece[1:2] == ("context mark",)) == "━┿━" and said("context mark").startswith("auto-compact begins at 120k tokens   click to show")
  assert said("context").startswith("50k of 200k   compacts at 120k   click to"); h.clicks("context mark").rest(); assert "Context ▾" in h.page
  h = Hand(wide=150, used=50000).says("Go").rest(); assert "┿" not in h.page and "compact" not in said("context")
@law('if "://" in path: return cut_off(path, most)', "pass", "m.end() >= most", "0", r'|\([^\s<>()|`\"…]*\)', "", 'cut_off(fact, most)', 'fact[:most - 1] + "…"', "cut_off(u, (me.height - 9) * 24)", "u", 'short(said := " ".join(p["text"].split()), 300)', '(said := " ".join(p["text"].split()))[:300]', 'short(line', '(line')
def whole_links(hand):
  """An address stands whole, or its site for it, since a part opens another page. What came cut is no link."""
  h, url = hand(), "https://a.example/" + "door/" * 30 + "x_(y)"; on = "link " + url
  def holds(*words): h.shows(*words); assert not re.search(r"//a\.\S*…|/x_|\)  ", h.page.replace(url, "")), h.page
  h.says(f"See {url}, not https://b.example/do…", "@ada"); holds(url); assert h.finds("https://a") == on and not h.finds("b.example")
  h.points(on); holds("a.example")
  h.clicks(on); holds("a.example opens")
  h.menu(on); assert h.page.count(url) == 2; holds(); h.menu(on + "z" * 999); holds("a.example esc")
  one = h.replies("x"); h.ends(h.bash(f"open {url}", one), value=f"no page at {url}", code=1).done(one); holds("open a.example")
  for list_ in "Turns", "History": h = hand(); h.gives["sent"] = [{"text": url * 2, "at": 1, "in": "main", "row": 1}]; h.show_view(list_); h.shows("a.example", no=["https:"])

@law("self.past *= bool(field)", "pass", " else self.moves(by)", " else 0", " or self.sought else", " else", (Window, '**{"from": self.past}'), [' self.field: self.past = read_on("under", self.past, by)\n    elif', " if lines[1:] or self.sought else me.height - 15", '; self.sought = ""'], kits=["providers"], wide=55, high=24)
def reads_on(h):
  """The arrows and the wheel show what has no room under a row whose field is open."""
  h.show_view("Accounts"); h.rest(); v = h.one("Accounts"); at = lambda name="from": max(node[1].get(name, 0) for node in nodes(h.tree, "c"))
  v.rows = lambda: [h.item("a", "A", below=[["t", {}, [["b" * 2900, ""]]]])]; v.asks("Paste it", print, text=""); h.rest()
  h.unders(); assert at() == 2 and at("most") == 9; h.wheels("down", "", 3); assert at() == 5; h.key(*["pagedown"] * 9); assert at() == 22; h.key("up"); assert at() == 21; v.field = None; h.key("up"); assert not at()
  v.rows = lambda: [h.item("a", "A"), h.item("b", "B")]; h.types("a"); assert at("most") == 8; v.begins("codex"); assert not v.sought

@law("me.height - me.around - tall(column(*head_, *foot), me.width - 4)", "99", '"clip " + one', '"clip x"', (Providers, ', "link"', '[:40] + "…", "link"', 'read_on("under", self.past, by)', '0'), ['if not self.doing or self.field: ', '(self.step, "dim")'], kits=["providers"])
def signs_in(hand):
  """The address of a sign-in stands whole at each width, with its copy, and leaves the row of the code in sight. What he types while nothing is asked seeks nothing behind it."""
  url = "https://a.example/" + "door/" * 60 + "end"
  for wide, high in (45, 20), (55, 40), (70, 40):
    h = hand(wide=wide, high=high).says("Go").rest(); h.show_view("Accounts"); h.rest(); v = h.one("Accounts"); v.doing = types.SimpleNamespace(at="openrouter", key="", page=f"Sign in on {url}", other="", offer="", says=""); v.asks("Its code", print, text=""); h.types("typed").rest()
    assert [url] == [p[0] for t in nodes(h.tree) for p in t[2] if p[1:2] == ["link"]] and h.finds("copy the address") == f"clip {url}"; h.sees("Its code", "•" * 5, no=["…", "typed"])
    under = lambda: next(o for _, o, _ in nodes(h.tree, "c") if o.get("named") == "under"); assert 3 <= under()["most"] <= high - 8, under()
    h.unders(); assert under()["from"] == 2
    v.field, v.step = None, "1 of 5"; h.types("zz").shows("1 of 5"); assert not v.sought

@law(' or self.sought:', ':', "self.at = at or key_", "pass", '("", i.name)', "('',)", ['if key_ not in shut or i.name == key_: ', ' * (those[0] not in had)'])
def folds_its_groups(hand):
  """A press on a heading, or a key on a row of its group, folds it to one row that counts them, in each window. A search finds what it holds."""
  h = settled(hand, *numbers(2)); h.press("General").shows("▸ General", no=["Number 1"]).types("number 1").shows("General", "Number 1", no=["▸ General"]); h = hand(high=44)
  h.gives["models"] += [{**h.gives["models"][0], "name": f"acme/{n}"} for n in ("one", "two")]; h.rest(70).key("f2").shows("▾ Acme", "⇧tab fold")
  shut = lambda one: one.shows("▸ Acme", no=["  one", "  two"])
  h.press("Acme").rest(); shut(h).shows("enter open", no=["⇧tab"]); assert re.search("Acme.* 2$", h.line("Acme").rstrip()) and h.holder().at == "Model Acme", h.page
  other = h.beside(); other.gives["models"] = h.gives["models"]; other.rest(70).key("f2").rest(); shut(other).types("two").shows("acme/two")
  h.enter().shows("▾ Acme", "  one"); assert h.holder().at == "acme/one"
  h.key("down", "shift+tab").rest(); shut(h).press("Acme").shows("▾ Acme", "  two"); assert h.notes["shut"] == []

@law('bool(ables())', '0', 'lambda: show_view("Model") if self.picks() else self.ends()', "self.ends", 'NAMES.get(of, of)', 'of', 'service_of(m) ', 'm["kit"] ', 'accounts) > 1', 'accounts) > 0', "(alone ", "(0 ", 'partition("/")[2] or m["name"]', 'removeprefix(f"{group.lower()}/")', (Views, '"version"), ', '"version") or '), ['and not view.talk.state.get("model")', 'NAMES.get(name) or ', ' and "/" in m["name"]', ' or by_ != service_of(m)', "tailed(name, room_ - 6) if slim else ", '" " * (room_ - 4 - measured(name_)) if slim else ', 'bar"] if slim else shown["'], kits=["providers"])
def picks_a_model(hand):
  """A key that he pays by use leads from its sign-in to the models, and where one answers already back to the page. Each maker has the name that it gives itself."""
  h = hand(model="", high=44); v = h.one("Accounts"); h.gives["models"] = [h.model_ | {"name": "openai/one", "by": "openai"}, h.model_ | {"name": "zai/two", "by": "zai"}]; h.told(accounts=[{"name": "openai", "of": "openai", "limits": []}])
  h.show_view("Accounts"); v.new = True; h.seen.clear(); h.shows("Choose a model", "OpenAI ").key("home").enter().shows("Change the model", "OpenAI", "Z.ai", no=["zai/two"])
  h.gives["models"] += [h.model_ | {"name": "small", "by": "openai", "kit": "providers"}]; h.rest(61).shows("small", no=["account"]); h.gives["models"] += [h.model_ | {"name": "tall", "by": "work", "version": "Quill 9", "kit": "providers"}]; h.told(accounts=[{"name": name, "of": "openai", "limits": []} for name in ("openai", "work")]).rest(61).shows("small", "account openai", "Quill 9, account work", no=["Providers"]).types("small").shows("small", "OpenAI", no=["tall"])
  near = hand(); near.gives["models"] = [near.gives["models"][0] | {"name": "local/qwen", "by": "local"}, near.gives["models"][0] | {"name": "cheap", "version": "local/qwen", "by": "local"}]; near.told(accounts=[{"name": "local", "of": "local", "limits": []}]); near.show_view("Accounts"); near.rest().shows("1 model", no=["2 models"])
  long = hand(wide=50); long.gives["models"].append(long.gives["models"][-1] | {"name": "quill-of-a-very-long-family-name-large-thinking-preview", "efforts": ["low", "medium", "high"]}); long.rest(70).key("f2").types("preview").rest(); long.shows("-family-name-large-thinking-preview", "effort"); assert "effort" not in long.line("-family-name-large"), long.page
  h.key("esc", "esc").state(model="openai/one").show_view("Accounts"); v.new = True; h.shows("Continue", no=["Choose a model"]).key("home").enter().shows(no=["Accounts, in this order", "Change the model"])
@law('came and all(', 'all(', 'came and a.get', 'a.get', '(kit, ("", "", 0))', 'item()[1]', 'model = level = ""', "pass", 'is_a("reply", a) and a.code', "0", [' if m.get("kit") and not m.get("why")', "{m.get('called') or ''} "], kits=["providers"])
def lacks_an_account(h):
  """An account that is not signed in is found by the name that its row bears. The sign-in behind a kit waits for that kit, whatever else comes first. With nobody signed in no model stands at the input, and before the models are known no list asks him to sign in."""
  out = {"name": "codex", "of": "codex", "limits": [], "why": "not signed in to ChatGPT. /login codex"}; h.told(accounts=[out])
  h.holds("models"); h.seen.clear(); h.key("f2").shows("Looking for models", no=["Sign in to use", "ChatGPT"]).key("esc"); del h.hears; h.seen.clear(); h.key("f2").types("chatgpt models").shows("ChatGPT models", "not signed in yet").key("esc", "esc")
  h.gives |= {"providers here": {"claude": ""}, "models": [h.model_ | {"name": "opus", "kit": "", "by": ""}]}; h.sets(setting("kits.store.on", "Store", "yes or no", True)).rest(70).shows("no model yet", no=["opus"])
  one = h.begin(); h.writes(one, "say('So')\n"); h.rest().shows("opus", no=["no model yet"]); h.ends(one)
  h.show_view("Accounts"); h.one("Accounts").begins("claude"); h.emit("took", "mcp", True); assert not h.one("Accounts").doing; h.emit("took", "claude-cli", True); assert h.one("Accounts").doing.at == "claude"

@law('"/.furb/furb.toml" in file', "0", 'not self.goes', '1', "if why: self.goes = None", "pass", 'f"import {here()}" ', '"import" ', ' "in use here") if', ') if', kits=["import", "setup"])
def brings_over(h):
  """What he turns on for the servers of another tool is on for him alone where his project shares that it is off. What stands in use is not called imported. A second enter brings nothing over twice, and what he skipped in one folder is new in the next one."""
  h.gives |= NO_FINDS; h.seen.clear(); h.me.kits["mcp"] = h.kit("mcp", on=False)
  has = lambda value, file: [{"key": "kits.mcp.on", "type": "yes or no", "default": True, "value": value, "about": "", "file": [file, 1]}]
  for file, place in ("/home/ada/room/.furb/furb.toml", "private"), ("/home/ada/.furb/home/furb.toml", "person"):
    h.sets(*has(False, file)); h.show_view("Import"); h.shows("MCP servers in .mcp.json", "off").enter(); assert h.last("set")["place"] == place, h.of("set"); h.key("esc")
  h.sets(*has(True, file)); h.show_view("Setup"); h.shows("1 in use here", no=["imported"]).key("esc")
  rules = lambda taken: {"those": [{"id": "rules", "title": "Rules in .cursorrules", "why": "", "shows": ["+ a: b"], "taken": taken}], "servers": "", "judge": ""}
  h.gives["import found"] = rules(False); kept = ["import", "import /home/ada/other"]; h.told(notes={"onboard": kept}); h.rest(70).show_view("Setup"); h.shows("not imported yet"); h.told(notes={"onboard": [*kept, f"import {h.view.talk.state.get('cwd') or h.me.folder}"]}); h.shows("skipped: Rules in .cursorrules").key("esc")
  hears = h.hears; h.refuses("run", "no room"); h.show_view("Import"); h.shows("Rules in .cursorrules").key("home").enter().shows(no=["importing"]); h.hears = hears
  h.enter().enter(); assert len(h.of("run")) == 1, h.of("run"); h.shows("importing"); h.gives["import found"] = rules(True); h.rest(70).shows("imported", no=["importing"])

@law('not known():', '0:', 'look("fleet", "stands", every=2) is not None', "1", ["not before(steps.since + 8) or ", 'show("begins") is not False and ', 'given("models", 60) is not None and ', 'me.settings and '], kits=["setup", "providers", "import", "fleet"])
def stands_still(hand):
  """The first page of /onboard comes once all that it tells is known, or after eight seconds, so no row of it moves."""
  known = {"models": [], "providers here": {"claude": ""}, **NO_FINDS, "fleet stands": {"on": False, "devices": []}}
  for late in (*known, "settings", ""):
    h = hand(model=""); h.settings = [setting("sidebar", "Sidebar", "text", "left")]; h.gives |= known | ({late: None} if late in known else {}); h.seen.clear()
    h.told(settings={"in": "main", "keys": h.settings * (late != "settings"), "wrong": []}); h.sends("/onboard").rest(1)
    if late: h.shows("Looking at what this machine has", no=["Sidebar on"]).rest(9)
    h.shows("Sidebar on the left", no=["Looking at what"])

@law("whole_[lo - 1][2]", '""', (Views, 'now_, "', '"", "', '(those) > 1 ', '(those) > 3 '), ['("effort ", "dim"), ', ' * (not m.get("effort"))'], wide=70)
def thinks(h):
  """How much a model can think begins at the level of now, also one that it took itself. The default has its name where furb knows it. A long name stays whole beside the one level that then has room, and what lies beside that is a press."""
  long_ = "a-very-very-very-very-very-long-one-"
  h.gives["models"].append(h.gives["models"][-1] | {"name": "one-of-a-longer-name-too"}); h.gives["models"][1]["effort"] = "low"; h.rest(70); row = h.line
  h.key("f2"); assert "current" in row("effort default low"); h.key("down"); assert row("effort low high")
  h.key("esc"); h.gives["models"].append(h.model_ | {"name": long_ + "name"}); h.rest(70).key("f2"); h.types(long_).shows(long_ + "name", "effort … high …").press("… ").shows("effort … medium …")

def high(node):
  """How many rows a tree of widgets takes, before a narrow window breaks them. What floats takes none."""
  match node:
    case "" | ["t", *_]: return 1
    case ["c", _, those]: return sum(map(high, those))
    case ["r", _, those]: return max(map(high, those), default=0)
    case ["b", _, one]: return high(one)
  return 0
@law("me.next = me.was ", "pass ", "min(me.was, me.now // 1 + 1)", "me.next", "me.late is None ", "0 ", ".seq - 1", ".seq", "me.seq -= 1  # as", "0  # as", "me.seq -= not ", "not ", [" or me.near != me.now", " or bool(skip) != bool(me.skip)"])
def at_rest(hand):
  """A window that nobody touches draws no page for the same answer, and one a second at most for others."""
  h = hand(); was = h.me.seq; h.knows(70); assert h.me.seq < was + 2
  h = hand(wide=150).stands("kid", does="works").knows(70).opens_room().sends("/sessions").rest(70)
  assert len({h.step(far=0.5).me.drawn for _ in range(200)}) < 16
  assert len({h.sessions["kid"].update(since=h.now) or h.knows().step(far=0.07).me.drawn for _ in range(25)}) < 12
  h = hand().says("a"); h.lies(); h.wheels("up"); at = h.now; h.step(["laid", [], 0, [0], 0, 34]); assert h.me.drawn == at; h.step(["laid", [], 3, [0], 0, 34], far=0.01); assert h.me.drawn == h.now

@law('![\\s,:;]', '=\\w', (Input, "(0, at", "(0, 0"), (Parts, '[\\s,:;]', '\\s'), [r"|(?<![\s,:;])@", '" " in name or ', "text_ = ", " if sessions_named(called_ := what.rpartition(' of ')[0])[1:] else called_", 's.get("project") != own.get("project"), '])
def words_of_a_name(h):
  """A session whose name has several words goes with its id when he picks it in a sentence, reaches whom the row under the input names, comes back whole with the arrow up, and one word that two projects have means the session of his own."""
  h.stands("z", name="review of tests").knows(1).takes("Ask @rev").types("now").enter(); assert "Ask @review of tests (session z of " in h.last()["text"], h.of("say")
  h.stands("far", name="log", project="far", top="/far/ada/room", born=h.now + 9).stands("near", name="log").knows(1).types("@log One").enter(); assert h.last()["in"] == "near", h.last()
  h.stands("judge").knows(1)
  h.takes("Ask @rev").types("again").enter(); said = h.last()["text"]; h.key("up").rest(); assert h.whole() == said and "Ask @review of tests again" in h.page.replace("\u00a0", " "), h.page
  h.stands("y", name="review of tests").knows(1); assert "Ask @review of tests of home/ada/room again" in h.page.replace("\u00a0", " "), h.page; h.stands("y", name="other").knows(1)
  h.key("ctrl+u").stands("afar", name="review notes@v2!@box", at="box", top="/far/ada/room").knows(1).takes("@review", "review notes@v2!@box").types("look").enter(); said = h.last(); h.key("up").rest(); assert said["in"] == "afar" and h.whole() == said["text"] and h.own["draft"].things[0][1][:20] == "review notes@v2!@box", (said, h.own["draft"].things)
  h.key("ctrl+u").takes("@rev").types("Two").rest().clicks("others"); assert h.whole() == "@ Two", h.whole()
  for gap in ",:": h.key("end", "ctrl+u").step(["paste", f"@judge{gap}@review of tests (session z of home/room) go"]).enter(); assert [one["in"] for one in h.of("say")[-2:]] == ["judge", "z"], (gap, h.of("say")[-2:])

@law(' {1}", "{0', '", "{0} {1', 'each[0] == "@"', '0', '.startswith(what)', ' == what', 'any(s["name"].startswith(what)', '0 and any(s["name"]', 'bool(SORTS.get(about.partition(" ")[0]))', "0")
def picked_file_gets_nothing(h):
  """A file that he picked gets no copy of his words, though an agent has its name, and a name that he picked at the end of a word goes out with a blank before it."""
  h.stands("z", name="review of tests").stands("t", name="todo.md").stands("judge").knows(1); h.files("todo.md")
  h.takes("@judge @todo", "todo.md file").takes("@rev").types("read it").enter()
  assert [(one["in"], one["text"].partition(" (session")[0]) for one in h.of("say")] == [("judge", '@judge @"todo.md" @review of tests')], h.of("say")
  h.takes("Ask @rev").types("now").key("home", *["right"] * 4, "backspace").enter(); assert "Ask @review of tests (session z of " in h.last()["text"]
  h.stands("n", name="notes.md review").knows(1); h.files("notes.md").types("@notes").rest(); assert "take notes.md file" in str(h.tree); h.clicks("take notes.md file").types("review it").enter(); assert words_out(h)[-1] == ("main", '@"notes.md" review it')
  h.stands("f", name="notes.md file").knows(1).types("@notes").rest().step(["click", "take notes.md file", 1, 1]).types("Read this").enter(); assert words_out(h)[-1] == ("main", '@"notes.md" Read this')

@law('kit_now() ==', 'keys.on and', [" and not (me.focused and me.drawn < me.quick <= me.now)", ' == holder().kit != "furb"', 'me.quick if me.focused and me.drawn < me.quick else ', 'alone_ or '])
def plays_a_game(hand):
  """A page of a kit that has the keys is drawn as soon as it asks. One of furb is not, though a kit asks as often, nor any that nobody looked at for ten minutes."""
  clock = '@draws("status")\ndef _(below): again(0.12); return below()\n'
  h = hand().brings(game='class Game(Page):\n  def body(self): again(0.12); return [text("It runs")]\nclass Still(Page):\n  def body(self): return [text("It stands")]\n', clock=clock)
  frames = lambda name: h.show_view(name) or h.rest() and len({h.step(far=0.04).me.drawn for _ in range(50)})
  assert frames("Game") > 13 and frames("Still") < 12 and frames("Sessions") < 12
  h.show_view("Game"); h.rest().step(far=1); assert h.me.drawn == h.now; h.step(["told", {"sessions": [h.brief("main") | {"model": "swift"}]}], far=0.05); assert 0.11 < h.me.due - h.me.drawn < 0.13
  h.show_view("Game"); h.rest(700); h.me.spent = 9e7; assert len({h.step(far=0.04).me.drawn for _ in range(50)}) < 4

@law('draft.python: return puts', '0: return puts', '"new line" if does_', '"run" if does_', 'thing_at(sign, p)', 'ord(sign) >= SIGN', 'thing_at(draft.text[n])', 'ord(draft.text[n]) >= SIGN', ['"session" if m[0][1:] in names else ', "hand.down == at_ and ", "hand.down = None; ", '[1:2].isspace()', ' if kind == "paste" else "$"', " + draft.text[hi:hi + 1].isspace()"])
def chips(h):
  """The foot names a thing in his draft, a press opens it or makes a paste text again, and the second button removes it."""
  h.stands("kid").knows(); said = "\n".join(f"line {n}" for n in range(9)); hits = lambda at: (h.step(["caret", at, "down"]), h.step(["caret", at, "press"]))
  h.step(["paste", said]).types("and ").step(["paste", "/tmp/door.png"]).types("now, @kid and $review it"); whole_ = h.draft
  shown_ = h.laid_out()[0]; at = lambda word: shown_.index(word)
  h.points(f"caret {at('@kid')}").shows("click to go there")
  h.step(["caret", at("image-1"), "down"]).menu(f"caret {at('image-1')}")
  hits(at("image-1")); assert "Remove it" not in h.page and "start" not in [did[0] for did in h.did] and h.draft == whole_
  hits(at("image-1"))
  h.menu(f"caret {at('image-1')}").press("Remove it"); assert "door.png" not in h.draft and " and now, @kid" in h.draft
  hits(h.laid_out()[0].index("$review")); assert h.draft.endswith("@kid and $ it")
  hits(at("≡"))
  h.clears().step(["paste", "/tmp/door.png"]).step(["paste", "🎉 <pasted lines=\"1\">\nx\n</pasted>"]); assert "🎉" in h.draft, h.draft  # no sign of a letter is a thing
  h.clears().types("@ki🎉s").key("left", "left").rest().key("tab").rest(); assert h.draft.rstrip() == "@kid", h.draft; h.clears().key("ctrl+y").step(["paste", "if 1:" + "\n  f()" * 8]).enter(); assert h.last("run")["code"][-3:] == "f()"; h.types("if 1:").enter().types("f()").shows("enter new line").enter().shows("enter run").enter(); assert len(h.of("run")) == 2

@law('"file" if re', '"" if re', '.rpartition("/")[2] and', '.strip("./") and', r"?)(?!\.)", "?)", '[/.~$]', '[/.$]', [' and path.strip("./")', '"./" * ("/" not in path) + ', r"|(?:~|\.\.?)(?!\.)"])
def typed_paths(h):
  """A path has its color as he types, dots at an end none."""
  h.sends("At home"); h.types("At @../a/ @.. @. @~ @..."); own = lambda: nodes(h.tree, "e")[-1][1]
  assert [h.laid_out()[0][lo:hi] for lo, hi, _ in own()["inks"]] == ["@../a/", "@..", "@.", "@~"]
  h.enter(); assert h.finds("@~", look=True) == "chip-file"
  h.files("../a").types("At").rest(); assert "@~" in own()["rest"]
  h.clears().sends("Go on").sends("Go @.env").types("Go").rest(); assert own()["rest"] == " on"  # a name of dots alone is no file, and .env is one
  h.files("./.env").clears().types("Go").rest(61).rest(); assert own()["rest"] == " @.env"  # by its folder, since git leaves out what it ignores

@law('kept_back.later != q.key', "1", 'w["stops"] and w["why"] ', "0 ", (Side, 'r.get("stuck")', "0"), (Stops, '.get("does")', '["does"]'), ["as many agents", "not card and ", 'not q.form.get("stops") and ', " stops_here() or"])
def stops_all(hand):
  """What stops several agents stands once over his input: whom, since when and why. What stops this one is a card with his ways."""
  h = hand(wide=100); why = "a: OAuth token has expired. /login claude a"; names = [f"kid{n}" for n in range(4)]; [h.begin("reply", to=name) for name in names if h.stands(name, by="main") and 1]
  for name in names: h.sessions[name]["why"] = why
  h.stands("late", does="works", why="as many agents work as the settings allow")
  h.begin(); h.stuck(why).state(why=why).knows(6).sees("doesn't answer", "kid3, kid2 and 2 more wait too", "1  /login claude a", no=["can't go on"])
  h.state(last=h.now).press("Choose another model").sees("Another model for 5 sessions").key("esc", "esc")
  breaks = lambda h: (h.told(faults=[STOPS_ALL]), h.rest(3))
  h.own["stands"].pop("main"); breaks(h)
  h.key("esc").press("open")
  h = hand().says("Go", "@ada"); h.done(h.replies("x = 1")); breaks(h); h.sees("No agent", no=["Done"])

@law('if "away" in s: s["does"] = "away"', "pass", 'if x not in [w["says"] for w in me.faults]', "if 1", "if s['away'] else", "if 0 else", '("halted", "away")', '("halted",)', 'if how == "away": return "waits", at', "pass", 'unreached(s).replace(" is", ",", 1)', "s.get('at')", 'is_past(was["why"]', '(was["why"]', 'why * (not s["away"])', '""', ' if s.get("at") and not fault else', ' if 0 else', "not s.got and unreached(", "0 and unreached(", ["not unreached(s) and ", " or unreached(s) for s in those", 's if s["id"] in stands else '], wide=100)
def far_asleep(h):
  """A machine that sleeps is no session that can't go on: the card says so once, with the way home."""
  lost = lambda why: f"no furb answers at mini: {why}. furb tries again by itself"
  def far(away): h.sessions["far"].update(does="halted", why=lost(away or "[Errno 60] Operation timed out"), away=away); h.knows(1)
  def back(): h.sessions["far"].update(does="idle", why=""); del h.sessions["far"]["away"]; h.knows(1); return h
  h.stands("far", name="far@mini", at="mini", does="works", since=h.now - 600).knows(1); h.says("Go", to="far"); h.rest(6); far(""); h.rest(6).sees("1 waiting", no=["can't go on", "Errno", "working"]).goes("far").rest(6)
  h.sees("mini is asleep or offline", "once mini is back", "Show your sessions", "Waiting", no=["Errno", "Restart", "can't go on", "Stuck", "loading"]).press("See what happened").sees("Errno 60")
  h.sessions["far"]["last"] = h.now - 9000; far("/fleet is off there"); h.sees("mini is out of reach", "/fleet is off there", no=["asleep", "None"]).sends("/sessions").rest(1).sees("far@mini  waits for mini, out of reach", no=["Waits for you", "quiet"])
  h.key("esc"); h.goes("main").told(notice=lost("one")); h.told(notice=lost("two")); h.rest(1).sees("two", no=["one. furb"]); h.told(faults=[{"of": "machine", "stops": False, "says": lost("three"), "why": ""}]); h.told(notice=lost("three")); h.told(faults=[]); h.rest(1).sees("two", no=["three"]); far(""); h.told(notice=lost("four")); h.rest(1).sees("four"); back().rest(1).sees(no=["four"]); far(""); back().goes("main").sends("/sessions").key("esc")
  far(""); h.told(notice=lost("five")); h.sends("/sessions").rest(1).sees("five").menu("goes far"); h.press("Archive").sees("Archive far").key("esc", "esc").goes("far")
  h.deaf = True; h.sends("Still here?").rest(1).sees("waits for mini", no=["sending"]); h.deaf = False
  h.stands("new", name="new@mini", at="mini", does="halted", why=lost("x"), away="").knows(1).goes("new").rest(1).sees("mini is asleep", no=["What should we work on"])

@law(', led(line))', ', line)', ', whole_id(id)', ', id', "at: ats", "0: ats", ', whole_id(x["id"])')
def waits_by_machine(hand):
  """Each line to a session of another machine names that too, so after a new start of furb on either side it waits for the machine: a name alone was refused as one that no session has."""
  h = hand(); h.stands("far", at="mini").knows(1).goes("far").rest(3); h.deaf = True; h.sends("Still here?").rest(1); kept = [one for kind, one, _ in h.did if kind == "waits"][-1]
  assert ("open", "far@mini") in h.to and any(act[:2] == ["session", "far@mini"] for act in h.did) and [line["in"] for line in kept if line["do"] == "say"] == ["far@mini"]
  new = hand(waits=kept, opens={"session": "far@mini"}); assert ("open", "far@mini") in new.to
  new.hears = lambda line: []; new.stands("far", at="mini").state("far").rest(3).sees("Still here?"); assert new.view.id == "far"

@law("*map(json.dumps, json.loads(x))", "x", ' if w["of"] != "setting"', (Parts, "not those[1:] ", "1 "))
def many_wrong(h):
  """Several mistakes in his settings are one row: how many, in which file, and the way to all. What he put away stays away."""
  h.told(settings={"in": "", "keys": h.settings, "wrong": [["/a/furb.toml", line, "no kit"] for line in (2, 5)]})
  h.told(faults=[{"of": "setting", "stops": False, "says": "a line", "why": ""}, {"of": "path", "stops": False, "says": "zsh is silent. It asks again", "why": "exit 1"}])
  h.shows("2 settings aren't used", "/a/furb.toml", "It asks again", no=["no kit", "a line", "exit 1"]).press("hide").sees(no=["aren't used"])

@law("    at = each.at\n", "", 'on" if stuck_', 'on" if 1', "/model$", "x", (Rests, "600", "1e9"), wide=150)
def goes_on_itself(h):
  """A session at a limit waits and is not stuck. Its time counts on at his next word, and a long wait calls him."""
  at = h.now + 3600; limit, hour = {"why": "a: at its 5-hour limit. Go on by /model", "until": at, "turn": False}, h.clock(at)
  def waits(name="main"):
    one = h.begin("reply", to=name); h.sessions[name]["runs"][-1]["stuck"] = limit; h.state(name, why=limit["why"], until=at, last=h.now)
    return one
  one = waits(); h.rest(8).sends("Are you there?").ends(one); waits(); h.rest(3); assert int(re.search(r"Waiting (\d+)s", h.page)[1]) > 10
  for name in ("kid1", "kid2"): h.stands(name, by="main"); waits(name)
  h.knows(6); assert re.search(rf"((kid\d|main),? ){{3}}go on at {hour}", h.page) and h.finds("another model for all").startswith("mends")
  h.looks().rest(6); assert f"goes on at {hour}: a: at its 5-hour limit" in str(h.called())
  h.goes("kid"); assert h.page.count("another model") == 1

@law("is_removed(): drops(view.id)", "0: pass", "view.was and goes_to(view.was.pop().id, back=True)", "0", (Window, "words_: ", "0: "))
def removed(h):
  """A session that he removes gives way to the one before it. When another did it the page and his draft stay, and his words go nowhere."""
  lost = lambda name: (h.told(removed=name), h.rest())
  h.goes("kid"); h.me.acting = True; h.send("remove"); lost("kid")
  h.goes("two"); lost("one")
  h.types("half a word"); lost("two"); h.enter()
  h.goes_back(); assert h.view.id == "main" and not h.view.ahead
  h.key("up").sees("half a word")

CLEARS = "clear()"
@law('getattr(o, "sign", "") == "anew"', "0", "asks_(o) or ", "", "if past_of() == int(row_): return shows_older(0)", "pass")
def begins_anew(hand):
  """After /clear a new talk stands at once, but for what runs on. One step back leads to the old one, one forward to now."""
  h = hand(wide=150, high=50).says("Blue", "@ada")
  one = h.replies("make()"); h.plays(CLEARS)
  h.says("Green it is")
  h.key("back").sends("red").shows(no=["Blue"])
  h.state(cuts=[[h.row, h.now]]).key("f4").press("Earlier contexts").press("until").press("until").shows("Green", no=["Blue"])
  h = hand().says("Blue", "@ada"); one = h.replies("make()"); h.ends(one).makes("cut", text="A person began anew here by /clear.", clear=True); h.tells().shows(no=["Blue", "Done"])  # its command is not here

@law("to.at and not to.name and to.seek is None", "0", "vars(v).clear(); vars(v).update(to.how); ", (Ways, "draft.text ", "0 "))
def to_and_fro(hand):
  """The side buttons, and alt with an arrow in an empty input, close what lies over the talk, open it again, and go between sessions."""
  h = hand().goes("kid").key("f1").types("pal"); had = h.page
  h.key("back")
  h.key("forward"); assert h.page == had
  h.key("back").types("two words").key("alt+left", "alt+left")
  [h.says(f"word {n}", to="kid") for n in range(9)]; keys = h.page_keys(); h.place.key = keys[6]; h.leaps(keys[2])
  h.place.key = keys[3]; h.key("back"); assert h.place.key == keys[6] and h.view.id == "kid"
  h = hand().stands("kid").key("f1").types("pal").goes("kid").key("f1").types("wheel").key("esc", "esc", "back").shows("pal", no=["wheel"])

@law('keys.on == "Menu" and what != "picks"', "0", 'if keys.on == "Menu": hand.down = None; return one("Menu").ends()', "pass", (Parts, '"], *', '"] * (not floats), *'), 'on_[:6] == "picks "', "1", "if v.floats:", "if 0:", wide=70)
def beside(h):
  """A press beside an open menu closes it and does nothing else, in his draft too. The wheel moves within it alone. Over a whole page it moves no row."""
  h.types("abc").menu()
  h.press("opus").sees(no=["swift"])
  h.menu().wheels("down", "picks 0").wheels("down"); assert h.one("Menu").pick == 2; h.step(["caret", 0, "down"]).types("x"); assert h.draft == "abcx" and "Copy the last answer" not in h.page
  h.clears().sends("/context"); was = high(h.tree); h.menu(); assert "Copy the last answer" in h.page and high(h.tree) == was > 2

# What fills the context.

def part_in(name, text): return {"name": name, "text": text, "head": text[:120], "size": len(text)}
def filled(hand, wide=150):
  """A window on a session that read some files, whose context stands open: at the side, or as a page where there is no side."""
  h = hand(wide=wide, high=60)
  row = lambda who, said: (who, f'history.append([{who!r}, r"""{said}"""])')
  read_ = lambda n, path, code: row(f"read{n}", f"{path}, 2 of 2 lines\n{code}")
  h.gives["context"] = [part_in(*one) for one in [("furb", "# furb: you.\n# Work in small steps.\nclass Engine: pass"), ("program first-kits", "# My setup: what follows\nfor name in kits: 0"), ("first-kits", '"""two-agents: others beside you."""\ndef fork(): ...'), ("first-kits", '"""web"""'), row("first-machine", "$ uname -srm\nTRS-80"), ("first-folder", 'known_skills = """tone: how to sound\nlook: how to look"""'),
    row("first-folder", "/home/ada/room/AGENTS.md, 1 of 1 lines\nEach price is in cents."), ("first-now", 'me.name, me.model = ("main", "opus")'), row("@ada", "Repair the total"), ("program reply1", "await read(\"src/cart.py\")"),
    *(read_(n, "src/cart.py", f"def total{n}(items):\n  return {n}") for n in (2, 3, 4)), read_(5, "src/tax.py", "def tax(price):\n  return 7" + " # by country" * 20), row("bash6", "$ pytest\n12 passed")]]
  h.state(used=20000, cached=15000).key("f4").rest()
  return h

@law('me.bare:', '0:', "if me.bare and not before(me.bare): me.bare = 0.0; takes_kits()", "pass", 'off, me.bare = {}, 0.0; do("off", {})', 'bare = 0.0', "in (None, code)", "is None", 'code and me.', 'me.', 'if me.off != off: do("off", me.off)', "pass", 'if why := letters(not_here(name)): return why', "pass", ": runs[5:] = was", ": pass", "else me.newer", 'else ""', ["; brings_back()", "  brings_back()\n"])
def kits_come_back(hand):
  """A kit that cut a step goes off alone, with its way back, and all go off for a while where none did it twice."""
  tried = lambda more="": {name: f'@command\ndef {name}_it():\n  """Do it"""\n  notice("{name} did it{more}")\n' for name in ("bad", "good")}
  h = hand(opens={"off": {"bad": None}}); h.told(kits=[h.kit("idle", on=False)] + [h.kit(*each) for each in tried().items()]).brings(**tried())
  assert h.asked("off") == [{"bad": tried()["bad"]}]; h.sends("/bad_it")
  h.brings(**tried(" anew")).enter().sees("bad did it anew")
  h.told(newer="b").brings(**tried(" later")).sends("/good_it").sees("good did it anew")
  h = hand(opens={"bare": 30.0}).brings(**tried()).shows("its kits are off").sends("/good_it")
  h.rest(40).enter().sees("good did it")
  for own in [], [h.kit("store", h.text("kits/store/window.py"), settings={"looks": False})]:
    h = hand(opens={"off": {"bad": None}, "bare": 30.0 * (not own)}); h.told(kits=own).brings(**tried()); h.sends("/update").sends("/bad_it").sees("bad did it"); assert h.asked("off")[-1] == {}
  h.guarded("bad", "it", lambda: h.guarded("good", "it", lambda: None) or h.said.append(bytes(h.runs[5:]).rstrip(b"\0"))); assert h.said[-1] == b"bad" and not any(h.runs[5:])

@law("file and (me.at", "(me.at", "far and not here", "far", 'me.at or in_v', "in_v", "= whole_id(view.id)", "= view.id", ', "line"}', '}', 'case "kept": me.seq -= 1', 'case "kept": 0', "it.pop if", "it.get if", ["; ends_far(why)", "ends_far(me.why); "])
def programs_far(hand):
  """A program of a kit begins where the session runs, and one with no file where he sits. It ends with the link, and no line makes a row new."""
  for opens, at, to in ({"at": "mini"}, "", "main"), ({}, "mini", "main@mini"):
    h = hand(opens=opens, at=at).brings(ear='def heard(line): me.got.append(line)\n@command\ndef hear(file="hear.py", here=""):\n  """Hear"""\n  me.got, me.its = [], Program(file, heard, 1, here=bool(here))\n')
    held, said = h.holds("program"), h.holds("types"); h.guarded("ear", "", h.Program, "", lambda _: 0); h.step(); assert not held
    begins = lambda: h.sends("/hear") and held[-1]; one = begins(); assert [one[k] for k in ("in", "kit", "file", "words")] == [to, "ear", "hear.py", ["1"]]
    h.stands("two").goes_to("two"); h.rest(); its = h.me.its; its.say(n=1); h.step(); assert [said[-1][k] for k in ("in", "of", "text")] == [to, one["key"], '{"n": 1}']
    was = h.me.seq; h.told(line={"key": one["key"], "line": 2}).told(kept={"key": "x", "row": 0}); assert h.me.got == [2] and h.me.seq == was
    h.refused(one, "no"); h.told(line={"key": one["key"], "line": 3}); assert h.me.got == [2, None] and its.why == "no"
    h.goes_to("main"); begins(); h.step(["lost", "gone"]); assert h.me.its.why == "gone"; begins(); h.links(); assert h.me.its.ends; n = len(held); h.sends("/hear ear.py here"); assert len(held) == n and any(["own", "ear", "ear.py", "1"] in one for one in h.did), h.did

@law('loading != "furb":', '0:', "inspect.unwrap(heard)", "heard", '(s.kit', '("furb"', ', ours(f)', ', f', 'ours(then)', 'then', ' and as_kit(kit_, act)')
def names_who_computes(h):
  """What a kit gives furb to call runs under its name, so one that computes without end goes off."""
  h.brings(bad='''class Tells(View):
  def stands(self): me.whose = bytes(runs[5:8]); return False
  def hears(self, line): 0
@command
def bad_it():
  """Tell it"""
  send("look", then=lambda *_: 1 / 0, kit="bad", name="it", words=[])
@menu("context")
def _(rest): return [["Say who", lambda: setattr(me, "who", bytes(runs[5:8]))]]
class Rows(Sheet):
  def rows(self): return [item("a", "a", "", [("enter", "go", lambda: setattr(me, "who", bytes(runs[5:7]))), ("x", "ask", lambda: self.asks("Which?", lambda one: setattr(me, "who", one + bytes(runs[5:7])), those=[(b"1", "one")]))])]
'''); assert h.me.whose == b"bad" and h.Program("", h.one("Tells").hears).kit == "bad"
  h.sends("/bad_it").shows("an answer of bad failed").menu("context").press("Say who"); assert h.me.who == b"bad"
  h.show_view("Rows"); h.shows("ask").clicks("sheet a"); assert h.me.who == b"ba"; h.key("x").clicks("field 0"); assert h.me.who == b"1ba"

@law("[*map(chipped, those)]", "pass", '= chipped(x)', '= x', ".ljust(slashes)", (Views, 'chipped(s)', 's'), wide=150)
def lists_in_line(h):
  """What somebody pasted into a session stands in a list as its chip, and all commands in one column."""
  h.brings(far='@command\ndef far(where: "title" = ""): pass\n'); h.sessions.clear() or h.stands("kid", first='<pasted lines="30">'); h.sessions["kid"]["name"] = ""; h.knows()
  h.stands("old", first='<pasted lines="7">'); h.sessions["old"]["name"] = ""; h.sends("/sessions").shows("≡ 30 lines", "≡ 7 lines")
  h.goes("kid").types("/far ").shows("≡ 30 lines").key("ctrl+u", "ctrl+p").shows("/config         f6", "/help           f1")

@law((Context, "if callable(title) else", "if 0 else"), 'what == "history.append"', '0', "[each[0][:2000], *each[1:]] ", "(each[0][:2000], *each[1:]) ", (Context, '[\\w-]', '\\w'))
def shows_python(hand):
  """Each part of the context stands there under the name of what it is: a program as Python, and what somebody said with no Python around it."""
  h = filled(hand); h.known.got = None; parts = h.parts_read(); assert any("title" not in vars(p) for p in parts); [h.said_of(p) for p in parts]; h.rest()
  for p in parts: p.lang is None and ast.parse(h.said_of(p))
  assert "Its x" in h.told_as("program first-x", "") and [p.title for p in parts][:9] == ["How to work in furb", "Built-in tools", "Its setup", "Tools of the kit two-agents", "Tools of the kit web", "$ uname -srm", "Known skills", "~/room/AGENTS.md", "Its variables"]
  h.clicks("kind Everything").shows("for name in kits: 0", "Repair the total", "/home/ada/room", no=["history.append(['@"])

@law((Context, ' else NAMED_AS.sub(r"\\2", p.nums[0][2]) if p.nums and NAMED_AS.match(p.nums[0][2])', ""), 'name=f"said{x.row}", ', "")
def opens_that_one(hand):
  """A press on a message in the context opens that very one, also once the past before it went or a reply took it."""
  h = filled(hand); rest = h.gives["context"][0]; row = lambda n: part_in("@ada", f"history.append(['@ada', said{n} := 'Order {n}'])")
  def lists(*those): h.gives["context"] = [rest, *map(row, those)]; h.state(used=h.now).rest(4); [h.said_of(p) for p in h.parts_read()]; h.rest()
  def opens(at, n): h.clicks(f"reading {at}").shows(f"Order {n}", no=[f"Order {n - 1}", f"Order {n + 1}"]).key("esc")
  last = lambda: h.parts_read()[-1].at
  lists(7, 8, 9); at = last(); lists(8, 9); opens(at, 9); h.state(read=h.row); h.says("Order 0", "@ada"); at, n = last(), h.view.talk.log[-1].row; lists(9, n, n + 1); opens(at, n)

@law('name == "names"', '1', 'name, "", None', 'name, "", ""', r're.match(r"\(?said\d+ := ", rest_)', '0', '], "", "md"', '], "", None', 'ast.literal_eval(said[row_.start(2):].rstrip("])"))', "row_[4].rpartition(row_[3])[0]", '(legible', '(str', "not p.said.strip()", '0', (Context, '(), "", None', '(), "", "md"', 'r"\\(?said', 'r"said', "(]", "", '.rstrip(".")'), [' or name[:1] == "@"', ' or about_ and rest_ == head', ' and rest_ == head', ' and head[:15] != "history.append("', r"(?:said\d+ := |\(said\d+ := me\.said\d+\) and )?", r"|forget\([\[(].*?[\])], "])
def inks_what_it_binds(hand):
  """What furb binds has the ink of a Python string to its last line, what somebody said stands there as he said it, in the colors of its own language."""
  h = filled(hand).stands("notes", name="./Review notes").knows(1); said_ = '"""# Each `price`\nis in cents"""'; own = h.own
  h.gives["context"] = [h.gives["context"][0], *[part_in("first-machine", f"{name} = {said_}") for name in ("machine", "known_skills")], *[part_in("first-folder", f"history.append(['first-folder', {said_.replace('#', of + chr(10) + '#')}])") for of in ("/home/ada/room/AGENTS.md, 1 of 1 lines", "The skill tone, /a")],
    *[part_in(name, f"history.append([{name!r}, {said_}])") for name in ("turn", "rules", "@ada", "docs/a.md", "bash9", "./Review notes about a.md")],
    *[part_in(name, f"history.append([{name!r}, said7 := {said_}])") for name in ("main.ask7", "Review notes@shop.ask7", "Shell notes.", "program review.ask7", "core@~/shop", "furb", "look about src/a.py", "tone about " + "long words " * 20)],
    part_in("door keeper", f"history.append(['door keeper', (said8 := me.said8) and {said_}])"), part_in("@bob", f"history.append(['@bob', said41 := {said_}])"), part_in("@cyd", f"history.append(['@cyd', (said52 := me.said52) and {said_}])"), part_in("program past", f"forget(('reply7',), {said_})"), part_in("bash8", "history.append(['bash8', '1%\\r2%\\x1b[1m Each'])"), part_in("@eve", "history.append(['@eve', 'It\\'s \"Each\" (a[0])'])")]
  h.state(used=21000); [h.said_of(p) for p in h.parts_read()]; h.rest(); parts = h.parts_read()[2:]
  looks = {p.title: next(look for line in h.inked((h.said_of(p),), p.lang) for word, look, *_ in line if "Each" in word) for p in parts}
  assert looks["docs/a.md"] not in ("", "string") and [title for title in looks if looks[title] == "string"] == ["Machine", "Known skills", "rules"] and parts[-1].said == 'It\'s "Each" (a[0])'
  those = "main.ask7", "Review notes@shop.ask7", "Shell notes", "program review.ask7", "core@~/shop", "furb", "look", "tone"
  assert [title for title in looks if looks[title] == looks["docs/a.md"]] == ["~/room/AGENTS.md", "The skill tone", "Whose turn it is", "@ada", "docs/a.md", "Review notes about a.md", *those, "door keeper", "@bob", "@cyd", "Summary of the earlier past"]
  assert {p.kind for p in parts if p.title in ("@ada", "@cyd", *those)} == {"Messages"} and {p.kind for p in parts if p.title.endswith("a.md")} == {"Memory files"} and next(p.how for p in parts if p.title == "look") == "  about src/a.py"
  assert next(p.said for p in parts if p.name == "bash8") == "1%\n2%\u241b[1m Each"  # what a terminal writes over or hides, the model reads
  h.gives["context"][1:] = [part_in("bash7", "history.append(['bash7', ''])")]; h.state(used=22000).rest(4); [h.said_of(p) for p in h.parts_read()]; h.clicks("kind Results").shows("no words in it")

@law("said is sight.above and bisect.bisect(unknown, first_) < bisect.bisect(unknown, at) or ", (News, "me.drawn = -1.0", "pass"))
def stays_above(h):
  """His words above the page stay behind an answer that no frame measured whole, and go once they stand on it."""
  h.says("Go", "@ada"); one = h.begin(); two = ["\n\n".join(f"Part {n}" for n in range(many)) for many in (11, 9)]; above = lambda: "asked_above" in json.dumps(h.tree)
  h.speaks(two[0], by=one); h.tells().grows(one, f'say("""{two[1]}', at=len(two[0]) + 13).lies(2); assert above()
  h.speaks(two[1], by=one, line=40); h.tells().step(far=0.2); assert above()
  h.lays(0, [[key, 3] for key, _ in nodes(h.tree, "f")[0][2]], 0.01); assert not above()

@law("sight.up = None, False", "_ = None, 0", "any(falls)", "0", "(running() or me.falls)", "running()", (Parts, 'not setting("motion", True)', 'False'), ['me.falls or ', ' or rows > 0 and me.falls', "up=sight.up, "])
def holds_as_it_closes(h):
  """A turn of the wheel up while the page closes over empty rows holds it where he reads, though it was shorter than they are. The next session follows what is said. Each picture of it comes at once, and with no motion wanted it closes in one."""
  h.says("Go", "@ada"); one = h.replies("say(it)"); h.speaks("\n\n".join(f"Part {n}" for n in range(60)), by=one); h.tells().done(one)
  h.lies(3); h.key("ctrl+end"); h.falls(True); assert not h.feed["stay"]; h.wheels("up"); h.falls(True); h.falls(False); assert h.feed["stay"] and h.feed["up"]
  h.goes("kid").says("a", to="kid").lies(3); assert not h.feed["stay"]; h.falls(True); h.wheels("up"); assert h.feed["stay"], h.feed; h.wheels("down"); assert not h.feed["stay"]
  h.falls(False); assert h.falls(True) and h.falls(True) and not h.falls(False) and not h.feed["calm"]
  h.me.settings[:] = [{"key": "motion", "value": False}]; h.falls(True); assert h.feed["calm"]

@law("tall[-1 - each[0]] > foot", "each[0] <= at", 'letters(inline', 'str(', (News, '(words_', '(said.text', '[:2]'), ["part if n % 2 else ", "(?!\\w+__)"])
def asked_there(h):
  """While he reads an older answer the question for it stands above the page, and not one that comes below."""
  above = lambda: "asked_above" in json.dumps(h.tree)
  for asks, says in ('<pasted lines="2">\nA fault\nx\n</pasted> Which `*` is __init__?\n> ```\n2**8+2**9\n> ```', "\n\n".join(f"Part {n}" for n in range(60))), ("And then?", "Done"): h.says(asks, "@ada"); one = h.replies("say(it)"); h.speaks(says, by=one); h.tells().done(one)
  h.lies(3); assert not above(); h.lays(40)
  for _ in "abc": h.lies(); assert above() and "<pasted" not in h.line("Which * is __init__? 2**8+2**9") != "" and "`" not in h.page and '"pasted 0' not in json.dumps(h.tree)

@law('*live("Running" if runs_ else "Waiting")', '("Running" if runs_ else "Waiting", "dim")', '[*live("Waiting")', '[("Waiting", "dim")', 'glowing(commands_)', "' glow'", '(b.by or "")[:5] not in ("", "first"', "shown(b", 'why[:6] not in ("until ", "waits ")', "0", (Input, "faint glow", "faint"), (Work, "faint glow", "faint", '+ " glow', '+ "'), [" and not not_going(those[0])", "len(those) == 1 and going_of", ' + " glow" * lit_'])
def times_glow(hand):
  """What goes on glows with its own time. The sum over several, and what is held, stand still. A command that just ended is no wait."""
  glow = lambda: [those for row in drawn(h.tree) if (those := [p[0].strip() for p in row if "glow" in p[2] and "1 working" not in p[0]])]
  h = hand().stands("judge").stands("scout", does="paused").knows().opens_room(); one = h.replies("1"); [h.begin("ask", name, "str", "Look", by=one) for name in ("judge", "scout")]; h.ends(one).rest(4); assert glow() == [["Waiting"], ["judge", "4s"], ["main", "5s"], ["Working", "5s"]], h.page
  h = hand(); one = h.replies("1"); h.bash("make", one); h.ends(one).rest(4).press("Running").rest(); assert glow() == [["Running", ""], ["5s"], ["Working", "6s"]], h.page; h.bash("ls", one); h.tells().rest(2); assert glow()[0] == ["Running"], glow()
  h = hand(); h.begin(); h.plays("x()"); h.state().rest(4); assert ["Thinking", "4s"] in glow() and ["Running", "4s"] in glow(), h.page
  h.state(does="waits", why="sleep 2").rest(); assert "Waiting" not in h.page and "sleep 2" in h.page and ["Running", "5s"] in glow(), h.page
  h.state(does="asks", question="Which?").rest(); assert ["Waiting", "6s"] in glow(), h.page
  one = h.replies("1"); h.begin("furb", {"do": "send"}, by=one); h.ends(one).state(does="waits", why="x").rest(); assert ["Waiting", "1s"] in glow(), h.page

@law(', "alt+f", "ctrl+right"', ",", (Input, "[^\\W_]", "\\w"))
def next_word(h):
  """Of what he wrote before these keys take one word at a time, as in fish, and the rest stays in grey."""
  words = "fast", "er", "/", "strong", "_", "er", " now"; h.own["state"]("past").said = ["".join(words) + " ?"]; h.types("fast")
  for n, name in enumerate(["alt+right", "alt+f", "ctrl+right"] * 2, 2): assert h.key(name).shows("→ accept").draft == "".join(words[:n]), h.draft
  assert h.key("ctrl+w").shows("→ accept").draft == "faster/strong_er " and h.key("right").draft == h.own["state"]("past").said[0]

@law((Work, '_), default=0', "_)"))
def begins_with_words(h):
  """A program whose first lines came as words shows the others while it runs."""
  one = h.replies("say('I go')\nsay(f\"It is {await bash('sleep 9')}\")\n" + "\n".join(f"x{n} = {n}" for n in range(9))); h.bash("sleep 9", one, 2); runs = h.working; h.ends(one).state(runs=runs).shows("x0 = 0")

@law(": context_()", ': 0', '= paid + ', '= paid or ', '(KINDS | CACHE)[kind][0]', '"dim"', 'if not most: return [("━" * wide, "line")]', "most = most or 200_000")
def unfolds(hand):
  """The context opens at the side, above its own row, and a press on it again moves no row under the pointer. Closed too its bar has the ink of each kind, and no share where the limit is unknown."""
  h = filled(hand); at = lambda word: next((n for n, row in enumerate(h.page.split("\n")) if word in row), -1)
  below = lambda word: at("Context ▾") - at(word); far = below("■ Memory files"); h.sees("Everything", no=["Parts", "Cache"]).press("Memory files"); assert below("■ Memory files") == far
  far = below("Parts"); h.press("Cache"); assert below("Parts") == far
  h.press("Context ▾").sees(no=["Parts"]); assert {"rose", "good", "warn"} <= {p[2] for row in drawn(h.tree) for p in row if p[0][:1] == "━"}
  h = filled(hand); h.state(model="far/away", window=0, used=30000); h.sees("30k", no=["%"]); assert h.context_bar(10) == [("━" * 10, "line")]

@law("if name not in MOVES: v.", "v.")
def held_arrow(h):
  """A step holds all arrows that came during the one before, and in the longest list they cost no more than one."""
  h.gives["models"] = [{"name": f"m{n}", "kit": "furb", "efforts": ["low", "high"], "window": 9000, "version": "", "by": "ada", "why": ""} for n in range(500)]; h.key("f2").rest(61).rest()
  ran = []; sys.setprofile(lambda frame, kind, _: kind == "call" and ran.append(frame.f_code.co_name))
  h.step(*[["key", "down"]] * 40); sys.setprofile(None); assert "sheet m" in h.lit() and ran.count("found") < 4

@law('[str(met[own_]), *own_]', '[str(made_.index(p))]', "if all_: self.part = None", "pass")
def part_stays(hand):
  """The part that he opened stays open when a newer list gives it another place, and one that is gone there leads back to them all."""
  h = filled(hand); h.press("Messages").press("@ada").sees("1 part ", "Repair the total")
  first, rest = h.gives["context"][:2], h.gives["context"][2:]
  h.gives["context"] = [*first, part_in("first-kits", '"""kit: more."""'), *rest]; h.state(used=21000).rest(4).sees("1 part ", "Repair the total")
  h.gives["context"] = [*first, part_in("past", "It is repaired")]; h.state(used=3000).rest(4).sees("It is repaired", "Messages of", no=["Repair the total"])

@law("_ - 1}", "_}", "before(lasts)", "1", "0 if past_of() == int(row_) else ")
def earlier_ones(hand):
  """What the model read before a compact opens from its row, and closes by a second press. The cache says what it took and until when."""
  h = filled(hand); h.gives["context 4"], h.gives["context 8"] = [part_in("@ada", "history.append(['@ada', 'Paint it green'])")], [part_in("@ada", "history.append(['@ada', 'Paint it blue'])")]
  h.state(used=30000, cached=20000, written=6000, lasts=h.now + 600, cuts=[[5, h.now - 7200], [9, h.now - 3600]])
  h.clicks("past 9").shows("Paint it blue", "  from ", no=["Repair the total", "Cache"])
  h.clicks("past 5").clicks("past 5")
  h.press("Cache")
  h.rest(700).sees("The cache ended at")

@law("bygone.first += 1 if rows > 0 else -1", "pass", "] if breadth()", '] if 0', 'me.moved, me.urgent = me.moved + 1, False', '0', (Context, 'if not open_', 'if 0', '_, nth', '_, 0 and nth', '[::-1]'))
def earlier_list(hand):
  """The contexts of before are one row with their count. A press opens them, the newest first, that row stays where it is, and the wheel and the keys reach each."""
  h = filled(hand); h.state(cuts=[[n, h.now - 86400 * (20 - n)] for n in range(1, 9)]).rest()
  at = lambda: next(n for n, row in enumerate(reversed(drawn(h.show("filling", 36)))) if any("Earlier contexts" in each[0] for each in row))
  has = lambda: [int(each[1][5:]) for row in drawn(h.tree) for each in row if each[1][:5] == "past " and each[0][:5] == "until"]
  h.sees("Earlier contexts", no=["kept for you", "until"]); was = at()
  h.press("Earlier contexts"); assert has() == [8, 7, 6, 5, 4] and at() == was; h.sees("3 more")
  for _ in range(4): h.wheels("down", "past 6", 3)
  assert has() == [5, 4, 3, 2, 1] and at() == was
  h.clicks("past 1").key("right", "right", "right", "right", "right").rest(); assert has() == [6, 5, 4, 3, 2]
  h.wheels("down", "past 6", 3); assert has() == [5, 4, 3, 2, 1]
  h.press("Earlier contexts"); assert not has()
@law((Context, " rows:", " rows and getattr(self, 'shown', 0):"), ['Nothing yet. ', ", cut_.row if cut_ else 0"])
def after_a_cut(hand):
  """Right after a compact the context shows what stayed, as the next reply reads it, and nothing of what went."""
  h = filled(hand); h.state(used=30000, read=h.row).clicks("kind Everything")
  was, h.gives["context"] = h.gives["context"], []; h.state(used=1).shows("Nothing yet").key("end")
  h.gives["context"] = was; h.state(used=2).rest(); h.in_order("12 passed", "Work in small steps")
  h.gives["context"] = [h.gives["context"][0], part_in("past", "history.append(['past', 'Paint it blue'])"), part_in("@ada", "history.append(['@ada', 'Keep the door'])")]
  h.makes("cut", text="Paint it blue", clear=False); h.tells().state(cuts=[[h.row, h.now]]).rest()
  h.sees("Keep the door", no=["Repair the total"])

@law('v.writes: return struck(one("Input"), name, said)', "0: return", "keys.on if holder().writes else ")
def writes_on(hand):
  """With the context open he writes on below it, and ctrl+f seeks in the page."""
  h = filled(hand); h.press("Files").types("then tax").types("the ")
  h.step(["caret", 4, ""]).shows("3 times")
  h = filled(hand); h.press("Files").types("/mod").key("tab"); assert h.own["draft"].text[:6] == "/model"

# The side.

# The settings and the kits.

def setting(key, title, sort, value, **more): return {"key": key, "title": title, "type": sort, "value": value, "default": value, "about": f"About {title}", "words": {}, "fields": None, "file": None} | more
def numbers(most, long=9, least=0): return [setting(f"n{n}", f"Number {n}.", "number", 7, about="Long words. " * long * (least or n % 3)) for n in range(most)]
def settled(hand, *those, **how):
  h = hand(**how); h.settings = [*those]; h.own["USUAL"] = [k["key"] for k in those]; h.sends("/config").rest()
  return h

@law("whole_ and questions()", '0', "min(me.width, 84)", "me.width", 'self.above ', '0 ', 'self.free + 2', '999', "< room_ - 12", "< 999", 'two_sides(i.left, "")[0]', "i.left", (Views, 'v.over', '0'), ["behind if middle_ else ", "or me.height < 40", ' or holder().over'])
def over_talk(hand):
  """A list stands in place of the input, as wide as the page, below his newest block and what asks him."""
  def opens(high):
    h = hand(wide=160, high=high); h.settings = numbers(40, 30, 1)
    h.says("Hi").lies(); h.asks("Which one?", "A", "B"); h.show_view("Config"); h.rest(3); return h
  h = opens(44); h.shows("Which one?"); assert "dimmed" in str(h.feed) and max(map(len, h.page.split("\n"))) < 2 * 170; h.menu("sheet n1").shows("Number 1. esc"); assert h.feed["yields"]
  assert [opens(n).page.count("Number ") for n in (39, 40)] == [19, 15]
  h = opens(30); h.enter(); assert h.tall(h.tree, 160) < 32
  h = opens(44); h.holder().room = False; h.rest(); assert h.page.count("  tab ") == 1
  for wide in (90, 40):
    h = hand(wide=wide, high=30); h.links({"kits": [*map(h.kit, "ab")]}).sends("/kits").rest()
    assert "2 on" in h.page and ("↑ ↓ move" in h.page) == (wide > 44)
    h.types("a").step(["size", 30, 40]); assert len(h.line("esc ×").strip()) <= 26; h.key("esc").step(["size", wide, 30])
    h.holder().room = False; h.key("down"); assert h.page.count(" move") < 2 and ("'inset': 3" in str(h.tree)) == (wide == 90)

@law("str(w[1])", "w[1]", '1]).rstrip("/")', '1])', "not me.acting and isinstance(why, PermissionError)", "0", ' w[2][:1] ==')
def says_to_window(h):
  """An agent that says plain words about "/" is read as in any other message. A command that only a person may give waits for his press."""
  for about, said in ("/", "/theme"), ("/", "The new look is there"), (7, "It holds"): h.speaks(said, about=about); h.tells().rest()
  h.sees("gave this window /theme", "The new look is there", "It holds", no=["window The", "about /", "failed"])
  h.speaks("/model opus/high", about="/"); h.tells().rest(); assert not h.of("run"); h.sees("press its row", no=["failed"]).press("gave this window /model"); assert h.of("run")

@law('list_at(), int(', '0, int(', "height - 2 -", "height -", 'read_on("usage", self.past, by)', "0", '*= about == self.about', '= 0', ' breadth() else one', " keys.on != 'Beside' else one", "self.past *= about == self.about; ", "", "tell ground", "tell sheet", "(self.sought and self.firm)", "self.sought", "in letters(left_)", "0", ' ".join(lines)', '"', (Window, ' and not self.sought'))
def in_reach(hand):
  """The arrows bring each session of a narrow list into sight. What he sent opens as high as it is, the lit one whole."""
  h = hand(wide=70, high=24); [h.stands(f"s{n}.") for n in range(20)]; h.knows(1).opens_room().key("ctrl+b"); beside = h.holder()
  for _ in range(21): h.key("up"); assert f"{beside.at}'" in str(h.tree), h.page
  assert "'mark'" in str(h.tree) and h.tall(beside.draw(), 70) < 21
  assert beside.at == "project /home/ada/room"; h.key("down"); was = beside.at; h.menu(was).sees("Archive"); assert re.search(rf"'mark'[^\[]*{was}'", str(h.tree)), str(h.tree)[:3000]; h.key("esc").clicks("tell ground"); assert beside.at == was and "tell ground" in str(h.tree)
  h.key("tab").sees("Everything").me.laid.update({"usage": 40, "usage high": 10}); h.key("pagedown"); assert beside.past == 8 and "'from': 8" in str(h.tree); h.key("up"); assert beside.past == 7; h.key("tab", "tab"); assert not beside.past; h.key("down").clicks("about Usage"); assert beside.past == 1; h.clicks("about Sessions").clicks("about Usage"); assert not beside.past  # what has no room there scrolls
  h = hand(); h.gives["sent"] = None; h.types("fix 0").key("ctrl+r"); h.gives["sent"] = [{"text": f"fix {n}." + " more" * 20 * (n < 1) + " end", "at": n, "in": "main"} for n in range(9)]; h.rest(24)
  h.key("backspace", "backspace"); assert h.page.count("fix 0.") == 2 and "fix 8." in h.page; h.key("down"); assert h.page.count("fix 1.") == 1

@law("self.low - has", "0", "self.high - below_", "free", 'not (self.sought and self.firm) and (len(lines) >', '(len(lines) !=', "max(self.full, len(lines))", "self.full", (Window, 'min(rows', 'max(rows', 'i.below ', '0 ', '(?!\\S)'), ['len(lines) > self.full or ', " or needs_ > self.low", "None if self.field or not self.deep else "])
def still_rows(hand):
  """No row of a list moves as he goes down or changes one, whatever the lit one says, which stays in sight."""
  h = settled(hand, *numbers(9), setting("n9", "Number 9.", "red or blue or green", "red"), *numbers(40)[10:])
  at = lambda: [h.page.split("\n").index(h.line(one)) for one in ("Number 4.", " more")]; was = at()
  for _ in range(9): h.key("down"); assert at() == was
  h.enter(); assert at()[0] == was[0]; h.shows("green\n\n  ↑ ↓")
  h = settled(hand, *numbers(7), wide=118); was = h.high()  # as wide as the column of the first page, since high() draws it alone
  for _ in range(6): h.key("down"); assert h.high() == was
  h.key("up", "enter"); assert h.high() == was; h.key("esc").types("number 3"); assert h.high() == was
  h = hand(); h.show_view("Config", rows=lambda: [h.item(str(n), f"Row {n}", below=[["t", {}, [["Long. " * 999 * (n == 2), ""]]]]) for n in range(40)]); h.rest(); assert h.page.count("Row ") == 12
  lists = lambda h, *who: (c := {**ALLOW(*who)[0], "about": ""}, h.show_view("Words", of=c), h.rest(3))[0]
  h = hand(); lists(h, "ann"); h.types("an").shows("ann", "Use “an” as typed"); assert h.tall(["t", {}, [["abcde fghij klmno", ""]]], 10) == 3
  h = hand(high=30); c = lists(h, "ann"); c["words"][0]["choices"] += [f"bob{n}" for n in range(8)]; h.key("up").shows("ann", "bob7"); c["about"] = "Some words"; h.key("up").shows("ann", "bob7", "Some words")

@law(' filed() *', ' [] *', "(LookupError, TypeError)", "NameError", ', sought=one("Config").sought', (Settings, ']), ""', ']), self.sought', "6 ", "8 "))
def saved_form(hand):
  """A form that he saves stands as he wrote it, also when the settings came anew before the yes. Once another window took it away its list stands. A value has the row up to its end."""
  settled(hand, setting("own", "Own.", "list", ["y" * 74]), wide=100).enter().shows("y" * 74)
  h = settled(hand, setting("own", "Own.", "list of tables", [], fields={"name": {"type": "text", "about": ""}})); hears = h.hears; held = h.holds("set")
  h.enter().types("na").key("esc").shows("add one", no=["“na”"]).key("enter", "ctrl+s").rest(25).step(*(["told", one] for one in hears(held[0]))).shows("Own. ▸ 1", "name", no=["not saved"])
  h.settings[0]["value"] = []; h.rest(25).key("esc").types("own").key("enter", "esc", "esc").shows("1 found")

@law('off" * (', '" * (', "short(name_(k), me.width - 20)", "name_(k)", '= high else ', ' high else ', 'until = max((', 'until = until or max((', 'room_ - 7 - len(cut_)', '999', "lo, head", "0, head", ' lo >= until', ' lo >= self.first + high', '"bold" in p[1]', "1", '[""] * (high - len(rows))', "[]", 'lines[n] is None', '0', "min(high * 4 // 5, high - 2)", "high - 2", 'if lies_ and is_first() else', '*', ' 6 +', ' 6 or', (Parts, 'and is_first() '), ['kit_(k) == "Advanced", ', ' " …"'])
def all_open(hand):
  """Each setting stands in one list with its value: first what changes most, last what is of no kit. The row below counts what follows and names its groups, that of the last row too. A group of which few rows fit begins below, and over the first page the list stands in its column."""
  h = hand(high=22); kits_ = {"paint": 4} | dict.fromkeys("cut draw reader rewind tasks threads voice web yarn".split(), 1)
  h.settings = [setting("model", "Model", "text", "a"), *[setting(f"kits.{kit}.{n}", f"{kit} {n}" + "!" * 99 * (kit == "paint"), "number", n + 40) for kit, many in kits_.items() for n in range(many)], *[setting(f"m{n}", f"Memory {n}", "number", n) for n in range(2)]]
  h.links({"kits": [h.kit(name, on=name != "paint") for name in kits_]}).sends("/config")
  h.shows("Model", "cut 0  40\n  ↓ 14 more rows   Draw, Paint, Reader, Rewind, Tasks, Threads, Voice, Web …\n\nAbout"); was = h.high()
  for way in [*["down"] * 6, "end", *["up"] * 16]: h.key(way); assert h.high() == was and not re.search(r"\n. [A-Z]\w+(  off)?\n+  ↓", h.page)
  h.key("home", *["down"] * 6).shows("Paint  off", "!…  42").key("end").shows("Advanced\n  Memory 0  0\n  Memory 1  1\n\n", no=[" more"])
  h.told(settings={"in": "", "keys": h.settings, "wrong": [["/a.toml", 2, "no kit " * 20]]}).key("home", "home").shows("These lines are ignored"); assert h.tall(h.tree, 120) < 25 and h.high() < was and h.page.index("isn't used") < h.page.index("esc ×")
  h = settled(hand, *numbers(9, 1, 1), high=23); h.shows("Number 8.  7", no=[" more"])
  for high in 21, 22:  # each row has a second one below it, and the cut meets one of both
    h = hand(high=high, wide=50); h.settings = [*[setting(f"kits.paint.{n}", f"paint {n}!", "text", "word " * 9) for n in range(30)], setting("kits.zed.1", "zed 1", "number", 1)]; h.links({"kits": [h.kit("paint"), h.kit("zed")]}).sends("/config").rest()
    said = re.search(r"↓ (\d+) more rows   (.*)", h.page); assert said[2] == "Paint, Zed" and int(said[1]) + len({*re.findall(r"paint \d+!", h.page)}) == 31, h.page
  h = hand(high=12).stands("a").stands("b").stands("one", project="x", top="/x/build").stands("two", project="y", top="/y/build").knows().sends("/sessions").shows(" more rows   Today, build, build")
  h = hand(high=28, wide=108); h.settings = [setting(f"kits.{kit}.{n}", f"{kit} {n}!", "number", n) for kit, many in (("aa", 9), ("bb", 4), ("cc", 20)) for n in range(many)]; h.links({"kits": [h.kit(kit) for kit in ("aa", "bb", "cc")]}).sends("/config").shows("aa 8!", "24 more rows   Bb, Cc", no=["bb 0!"])
  assert str(h.tree).count("'left': 12") > 1; h.says("So").rest(); assert "'left': 12" not in str(h.tree)

@law('value == ways_[0]', '0', "flips_to({}, sort, value)", '"change"', 'pressed.get(k["key"], k["value"])', 'k["value"]', (Settings, ' 2 or', ' 9 or', 'change"', 'turn it"', "14", "99"), [" or value is None", ' or place == "person" and at_of(stands.get(id) or {}) == at_of(in_view())', 'k["value"] == "" and '])
def one_of_two(hand):
  """Of two values enter takes the other, says before which one, and never opens a list. Of three it does. Two presses before an answer count both."""
  h = settled(hand, setting("bars", "Bars", "wide or thin", "wide", words={"thin": "very thin", "wide": "wide as a door"}), setting("many", "Many", "red or blue or green", "red"), setting("bits", "Bits", "list of yes or no", [True]), setting("model", "Model", "model", ""))
  hears = h.hears; held = h.holds("set"); holds = h.hears; h.enter().enter(); assert [one["value"] for one in held] == ["thin", "wide"]
  h.step(*(["told", one] for one in hears(held[0]))).rest(1).sees("change to very thin").refused(held[1], "no room").rest(1).sees("no room", "enter to wide as a door  "); h.hears = hears
  h.key("down").sees("enter change  ").enter().sees("blue").key("esc", "down", "enter").sees("turn off").enter(); assert h.settings[2]["value"] == [False]
  h.key("esc", "esc"); h.hears = holds; [h.goes(name).sends(f"/model {one['name']}") for name, one in zip(("main", "kid"), h.gives["models"])]; assert len(held) == 3
  for sort, takes in ("red or blue", "blue"), ("yes or no", False): h = settled(hand, setting("list", "List", f"list of {sort}", [])); h.enter(); assert not h.settings[0]["value"]; h.key("down").enter(); assert h.settings[0]["value"] == [takes]  # the first of a list is chosen

@law("not first: me.filed = False", "0: pass", [" and at_of(stands.get(id) or {}) == at_of(in_view())", " and holds_here(id, place)"])
def own_settings(hand):
  """What he sets on one machine changes nothing on another, before its answer and behind it."""
  def far_(): h = settled(hand, setting("model", "Model", "model", "")); return h.key("esc").stands("far", at="mini").state("far").knows(1)
  for answers in False, True:
    h = far_(); held, hears, far = [], h.hears, []
    h.hears = lambda line: held.append(line) or [] if line["do"] == "set" else [] if far and line["do"] == "settings" else hears(line); one, two = (each["name"] for each in h.gives["models"][:2])
    h.sends(f"/model {one}").goes("far")
    if answers: told_ = hears(held[0]); h.settings[0]["value"] = ""; far.append(1); h.step(*(["told", each] for each in told_))  # its own come later than that answer
    h.sends(f"/model {two}"); assert [each["value"].partition("/")[0] for each in held] == [each.partition("/")[0] for each in (one, two)], held
  h = far_(); h.holds("settings"); h.me.settings = h.settings
  h.goes("far").sends("/config").sees("Loading the settings")

@law("right = i.ways", "0", 'each == value else "', '0 else "', 'told(each) == value', '0', "* bool(many)", "* 0", "'picked", "'unpicked", (Settings, '_ else "', '_ else "" if k.get("file") else "', 'True, False'), ['said if n < 2 else ', ' and of.get("type") != "secret"', 'and not is_list(k["type"]) '])
def says_its_ways(hand):
  """The lit setting shows each value that it can take, and a press or an arrow takes it. A list of tables reads as words, and no secret stands there."""
  text_ = {"type": "text", "about": ""}; h = settled(hand, setting("list", "List", "list of tables", [{"key": "k9", "what": "/", "why": "No limit yet", "in": "~/b"}, {"what": "~/a"}], fields={"key": text_ | {"type": "secret"}, "what": text_, "why": text_, "in": text_}), setting("bars", "Bars", "wide or thin", "wide", file=["/a.toml", 1]), setting("bit", "Bit", "yes or no", True), setting("trio", "Trio", "run or ask or refuse", "run"))
  h.shows("List  /, ~/a", no=["k9"]); looks = [p[1] for node in nodes(h.tree, "t") for p in node[1].get("right") or [] if p[0] in ("wide", "yes")]; assert looks[0] == looks[1], looks
  h.enter().shows("/   No limit yet, in: ~/b", no=["what:", "why:", "k9"]).key("esc", "down").shows("◉ wide   ○ thin", no=["choose"]); assert [p[0] for node in nodes(h.tree, "t") for p in node[1].get("right") or [] if p[1] == "bold accent"] == ["◉ wide"]
  h.key("down").shows("◉ yes   ○ no").clicks("sets bit no"); assert h.settings[2]["value"] is False; h.key("left"); assert h.settings[2]["value"] is True
  h.key("down").shows("enter change", "← → choose").clicks("key left right"); assert h.settings[3]["value"] == "ask"
  settled(hand, setting("hosts", "Hosts", "list of yes or no", [])).shows("Hosts", no=["list of yes"])

@law('JOINED.sub("", said)', 'said', 'while measured', 'while 0 and measured', 'measured("".', 'len("".', '"\\1" in said', '0', ' measured(line)', ' len(line)', '(wide or within() - 6) - 4,', 'wide,', "(wide or within() - 6) - 2", "wide", "within() - 11", "0", (Choose, "within() - 9", "0"), [', "Cf"', "\\U00020000-\\U0003fffd", "\\u1160-\\u11ff", "(?<!\\1.)", "  wide = wide or within() - 6\n"], kits=["questions"])
def narrow_within(h):
  """What a kit draws in a quote or an opened part hears the width that it has there."""
  one = "```wide\nx\n```"; h.brings(way='@draws("fence wide")\ndef _(below, said, wide): return text(f"{wide} columns")\n')
  h.says("\n\n".join([one, "> " + one.replace("\n", "\n> "), "> > " + one.replace("\n", "\n> > "), f"<details open><summary>All of it</summary>\n\n{one}\n\n</details>"]), "main").rest()
  wide = [int(n) for n in re.findall(r"(\d+) columns", h.page)]; assert wide[0] > 50 and [n - wide[0] for n in wide] == [0, -2, -4, -4], h.page
  asked = h.asks(f"Which?\n\n{one}", *[{"value": name, "label": name, "weight": 80, "said": one} for name in ("red", "blue")]); h.ends(asked, "red", who="@ada"); assert re.findall(r"(\d+) columns", str(h.detail(h.view.talk.acts[asked]))) == [str(wide[0] - by) for by in (3, 5, 5)]
  assert [h.measured([[said, ""]]) for said in ("Café", "Cafe\u0301", "👩\u200d👧", "👍🏽", "漢字", "1\ufe0f\u20e3", "✅", "⚡\ufe0f", "❤\ufe0f", "👁\ufe0f", "🧔\u200d♂\ufe0f", "🇫🇷", "⚡\ufe0e", "✔\ufe0e", "𠮷𠮷", "\u1100\u1161\u1102\u1161", "👁", "a\u200b", "שָׁ")] == [4, 4, 2, 2, 4, *[2] * 7, 1, 1, 4, 4, 1, 1, 1]
  ga = "\u1100\u1161"; assert h.wraps(f"{ga * 3} 👍🏽👍🏽👍🏽 e\u0301te\u0301", 6) == [ga * 3, "👍🏽👍🏽👍🏽", "e\u0301te\u0301"] and h.short(ga * 3, 6) == ga * 3 and h.short("𠮷" * 4, 6) == "𠮷𠮷…"
  assert h.tailed("a/日本語/日本語.py", 14) == "…/日本語.py" and h.cell("日本", 6)[0] == "日本  "
  for said in ("日本語の設定" * 60, "of the words " * 60): assert len(rows := h.wraps(h.fitted(said, 3), h.me.width - 8)) == 3 and h.measured(rows[2]) > h.me.width - 24, rows

@law("name != other and me.now - since_ < STOOD", "0", "not isinstance(v := holder(), Sheet)", "not (v := holder())", '+ ".from', '+ ".at', "far(part[1][0])", "0", "{2}[", "[", "share <= 0 ", "1 ", (Window, '.removesuffix(".")'), ["a row has just moved: ", "(?=[^a-z])"])
def grouped(h):
  """Each kit stands in its group, the one that he types first. One turned or failed goes to the other at once, still lit."""
  row = lambda word: h.page.index(word) if word in h.page else 9 ** 9; sets = lambda **on: [{"key": f"kits.{name}.on", "type": "yes or no", "about": "", "value": now} for name, now in on.items()]
  h.settings = [*sets(paint=True, draw=False, cut=True, bad=True), setting("kits.paint.from", "From", "text", "/a", file=["/h/sessions/main/furb.toml", 1])]; h.links({"kits": [h.kit("paint", about="Inks rows."), h.kit("draw", on=False), h.kit("cut", about="It can draw, e.g. Tom vs. me. Or not."), h.kit("bad", "1/0")]}).sends("/kits")
  h.sees("ZeroDivisionError", "2 on", "Tom vs. me")
  h.types("draw"); assert row("Draw  ") < row("Cut  "); h.key("ctrl+u")
  h.sends("paint"); assert [h.last("set")[k] for k in ("name", "place")] == ["kits.paint.on", "session"] and row("Off") < row("Paint  ") and not h.lit()
  h.key("ctrl+u").press("Cut  ").sees("just moved")
  h.rest(3); assert h.lit() == "sheet paint" and h.page.count("Inks rows") == 1
  h.key("esc").step(["click", "sheet cut", 1, 1])

@law('(f"   {self.step}" * bool(self.step), "dim', '("", "', 'column(head_, says_)', 'head_', '(full, high)[self.stays]', 'full', ['show("leads", self, those) or ', 'min(most, Sheet.lines) - over_ if self.stays else ', '1 << 30 if self.stays else ', ' * (not self.stays)'], high=44)
def led_through(h):
  """A kit leads him through lists by subject and step, each as high as the last. A word finds the others, and esc goes back."""
  guide = """@draws("leads")
def _(below, v, those):
  if v.name == "Kits": return below()
  v.stays, v.was, v.title, v.says, v.step = True, "Kits", "Look here", "Which one? " * len(v.name) ** 2, "2 of 3"
  return those if v.sought else [item("go", "Keep it"), *sorted(those, key=lambda i: i.name != "n7")]
class Long(Sheet):
  def rows(self): return [item(f"n{n}" * (n < 9), f"Number {n}.") for n in range(90)]
class Few(Long):
  def rows(self): return super().rows()[:8:7]
"""; stood = []
  h.settings = numbers(9, 1, 1); h.own["USUAL"] = [k["key"] for k in h.settings]; h.brings(guide=guide)
  for view in "Config", "Long", "Few":
    if stood[1:]: h.says("Hi  \n" * 20, "@ada").rest().lies()
    h.show_view(view); h.knows().shows("Look here", "Which one?", "2 of 3", "Number 0."); page = h.page
    assert page.index("Keep it") < page.index("Number 7.") < page.index("Number 0.") and high(h.tree) <= 44; stood.append(h.tall(h.one(view).draw(), 80))
  assert len({*stood}) == 1, stood


@law("those = kits_in(size) if", "those = kits_in('normal') if", 'bool(k["on"]) != (name in those)', 'name in those', "if lacks_: run", "if 0: run", 'steps.size = ""; passes()', "0", " + \"  now\" * (size == now_)", "", "size_now(), lambda: []", "size_now(), v.counts", kits=["setup"])
def three_sizes(h):
  """He picks one of three sizes, sees in a session above them what each brings, and has these kits on then. The next step waits until they are so."""
  comes = ["providers", "rules", "skills", "compact", "images", "store", "git", "agents", "questions", "fleet", "logos", "theme"]
  def has(*off): h.told(kit_list=[h.kit(name, on=name not in off, folder=f"/furb/kits/{name}") for name in comes]); h.rest()
  h.gives |= {"models": [], "providers here": {"claude": ""}, **NO_FINDS, "fleet stands": {"on": False, "devices": []}}; has()
  h.sends("/onboard").rest(9); h.press("Kits").rest().shows("Changed cart.py", "13 kits  now", "■  room  on fix-total", "Logos", "Colors that", no=["This session cost", "13 on", "dictation"])
  h.key("down").shows("This session cost", "Changed cart.py", "Apple silicon").key("up", "up").shows("image-1.png", "■  room  on fix-total", no=["Changed cart.py", "Logos", "Colors that", "dictation"])
  h.enter(); assert {line["name"]: line["value"] for line in h.of("set")} == {f"kits.{name}.on": False for name in comes[6:]}, h.said
  h.rest().shows("How much furb"); has(*comes[6:]); h.shows(no=["How much furb"])
  h.press("Kits").rest().shows("Small").key("down", "down").enter(); assert "'guard'" in h.last("run")["code"], h.said

@law((Window, "me.now < whole_by()", "False"), "me.filed is not None and ", "", "if me.filed is None", "if 0", (Window, "0.5 if late_", "9 if late_"))
def side_at_once(hand):
  """No picture shows the sidebar before his settings say where it stands, and the talk waits half a second at most for them."""
  for side, at in ("◧", "left"), ("◨", "right"):
    h = hand(wide=150, late=[setting("sidebar", "Sidebar", "left or right", at)])
    assert "starting" in h.early and not re.search("[◧◨]", h.early) and re.findall("[◧◨]", str(h.tree)) == [side], h.early
  h = hand(wide=150, late=()); assert "starting" not in h.page and not re.search("[◧◨]|Context", h.page), h.page  # they never came

@law('value != "hidden"', "True", 'many and', '0 and', (Side, ', show("side at"))', ")", 'if breadth() or keys.on == "Beside" else "dim"', 'else "dim"'.replace("else", "if 1 else"), 'left_ else "', 'not left_ else "', 'breadth() and show("side at")', '0', 'if fresh() and not (', 'if is_first() and not (', 'int(side_at() == "left")', '0', 'if view.talk.come: aside', 'if 1: aside', 'open_ and knows', 'knows', 'show("side at") or ', "", '"side first" if fresh() and not (aside.now == "side" and open_) else ', "", ' or open_ and knows("does") == "halted"', "", ' and not (aside.now == "side" and open_)'), (Window, 'show("side at") or'), (Parts, 'view.since', 'me.began'))
def sign_of_the_side(hand):
  """One sign closes and opens the sidebar on both sides, wide and narrow, and a setting hides it, for him alone. At the left it stands one column further from the talk. Beside the logo it begins closed, also once a lost link is back, and never where no model answers."""
  hand(wide=150, notes={}).state(does="halted", why="No model").rest().shows("Sessions").goes("new").rest().shows("What should we", no=["Sessions"])
  hand(wide=150, notes={"side": False}).state(does="halted", why="No model").rest().shows("No model", no=["Sessions"])
  h, late, _ = to_box(hand, wide=150, notes={}); held = h.holds("open"); h.begun(late[-1]); assert held and "Context" not in h.page
  del h.hears; [h.step(["told", one]) for line in held for one in h.hears(line)]; h.shows("red door", "Work continues after", no=["Context"])
  h = hand(wide=150, notes={}).rest(); beside_ = lambda: "Context" in h.page; h.step(["lost", "gone"]).rest(5); h.links(); assert [beside_(), *[h.press("◨").rest() and beside_() for _ in "ab"], h.says("Go").rest() and beside_(), (h.goes("new"), beside_())[1]] == [False, True, False, True, True], h.page
  for wide, side in itertools.product((70, 150), ("left", "right")):
    h = hand(wide=wide); h.sets(setting("sidebar", "Sidebar", "left or right", side)).says("Go").rest(); sign, open_ = "◧" if side == "left" else "◨", wide > 100
    if open_: assert f"'inset': {2 + (side == 'left')}" in str(h.tree[2][-(side == "right")]), h.tree
    for _ in range(5): assert h.page.count(sign) == 1 and (("Context" if wide > 100 else "Usage") in h.page) == open_ == (f"'{sign}', 'faint" in str(h.tree)), h.page; h.press(sign).rest(); open_ ^= 1
    h.press(sign).rest().sends("/config sidebar").rest().key(side).shows("◉ hidden", "← → choose", no=[f"to {side}"]).enter().shows("Sidebar", side).key("enter", "enter", side).shows("Sidebar", "hidden").key("esc", "esc").rest(); assert h.me.notes["side"] is False and "Context" not in h.page and h.settings[0]["value"] == side
    if wide > 100: h.me.at = "left"; h.brings(shows='@draws("side at")\ndef _(below): return me.at\n').rest(); assert h.me.notes["side"] is False and "Your agents" in h.page and "'◧', 'faint" in str(h.tree); h.press("◧").shows("stays open for this step"); assert h.me.notes["side"] is False; h.me.at = "right"; h.key("down").rest(3).shows("◨")

@law('{"row ": not works, "side": beside}.get(name[:4], True)', "1", 'opens("side card", (lambda: turns_card(key_)) if key_ != was else None)', "None", 'opens("row side", shows_side if shown else None)', "None", ' or re.search(r"/projects/[0-9a-f]{12}/", path)', wide=150, high=60)
def esc_closes(h):
  """esc closes what he opened last by a key, a command or a press, and that alone: while work runs, only what stands beside the talk."""
  one = h.replies("await asyncio.gather(..)")
  for path in (*(f"{n}.py" for n in range(6)), "/h/projects/0123456789ab/a.md"): h.gives.setdefault("paths", []).append(str(pathlib.Path("/home/ada/room", path))); h.ends(h.begin("write", path, "x", "/home/ada/room", "", by=one), lines=1)
  h.ends(one); stood = lambda: (re.sub(r" *(\d+[smh]|\bnow\b)( ago)?", "", h.page.rpartition("\n")[0]), h.view.id, h.draft)
  h.types("half"); start = stood()
  for name in "f1 f3 f4 ctrl+f ctrl+p ctrl+y".split():
    h.key(name); assert stood() != start
    h.key("esc"); assert stood() == start
  h.key("ctrl+b"); closed = stood(); h.key("ctrl+b"); assert stood() == start; h.key("esc"); assert stood() == closed
  h.key("ctrl+b").key(*["backspace"] * 4).sends("/context").sees("+6").press("room  now").press("Changed 7 files")
  opened = lambda: (h.is_open("context"), "near main'" in str(h.tree), any(h.folds.values()))
  one = h.begin(); h.key("esc"); assert opened() == (True, False, True)
  h.ends(one).key("esc", "esc"); assert opened() == (False, False, False)

@law(" if open_ else (*those,)", wide=120, high=34)
def asks_below(h):
  """A closed card that has no room in the list still says at its end that somebody there asks him, one press away."""
  for n in range(12): h.stands(f"s{n}", folder=f"/home/ada/f{n}", last=h.now + n)
  h.stands("s11", folder="/home/ada/f11", does="asks", question="Which port?").knows(1).rest()
  assert "s11 asks" not in h.page and h.finds("1 asks you", 1) == "near s11", h.page

@law('one("Beside").at = f"project {key_}"', "0", wide=70, high=40)
def mark_goes_along(h):
  """Over the page the mark of the keys goes to the card that he pressed, so enter does next to that one."""
  h.stands("far", folder="/home/ada/other").knows(1).key("ctrl+b").rest().clicks("project /home/ada/other"); h.rest()
  assert h.holder().at == "project /home/ada/other", h.holder().at

@law('opens("away", shuts_away if away.rows else None)', "0", '; opens("away")', "0", ' * (name != "away")', wide=150)
def note_closes_first(h):
  """What ended while he was away came after the card that he opened, so esc closes that note first, also while work runs, and then the card."""
  h.says("Go").rest(); h.stands("far", folder="/home/ada/other").knows(1).clicks("project /home/ada/other"); h.rest()
  h.begin(); h.looks(""); h.rest(5)
  h.state("far", since=h.now, last=h.now, said={"who": "far", "text": "The red door", "at": h.now}); h.looks("x"); h.goes("far").shows("While you were away", "The red door")
  stood = lambda: [name for name, *_ in h.shuts]
  h.key("esc").shows(no=["While you were away"]); assert stood() == ["side card"], stood()
  h.goes("main").key("esc"); assert not stood(), stood()

@law("w[1] * of_rows", "''", "all(is_held(b.name) for b in those)", "0", ["controls_of(key_, s) or ", " len(going_) !=", "ENDS if is_ending(going_[0].name) else"])
def acts_at_once(h):
  """What he asked for stands in his words before the session has done it, a command by its words, and its line says that it stands still."""
  one = h.replies("bash('sleep 60')\nawait bash('sleep 61')"); h.bash("sleep 60", one); h.bash("sleep 61", one, 2)
  h.sends("/pause 60").shows("You paused sleep 60", "‖  bash", no=["pause('"])
  h.press("■ stop")
  h.press("■", 1).press("sleep 60?").shows("stopping", no=["stopped", "/stop"])

@law('= by and by.kind == "run"', "= None", 'by.who == "furb"', "0", "(of or of_)", "of", 're.fullmatch(r"\\w+\\d", s.text)', "0", " way_ or row", " row", " isinstance(each, Said) and each.sort in CONTROLS", " 0", (Parts, "[True", "[2"))
def no_kit_pause(hand):
  """Calls that a kit holds for a moment have no row, nor the end of what no row names. His own pause has, and is no news to him."""
  h = hand(); one = h.replies("await write('a.py', 'x')"); held = h.begin("write", "a.py", "x", "/home/ada/room", "", by=one); two = h.begin("write", "b.py", "", "", "", by=one)
  acts = lambda kind, by, of=held: (h.makes("call", name=f"{kind}#", kind=kind, by=by, words=[of], cause=by), h.tells(), h.rest())
  acts("pause", one); acts("pause", one, two); acts("resume", one); acts("stop", one, "job3"); h.sees(no=["aused", "oes on", "job3"])
  h.deaf = True; h.sends("/pause a.py"); acts("pause", h.plays("pause()")); assert not h.unseen()
  assert h.page.count("You paused") == 1
  h = hand(); acts("stop", h.begin("run", "stop()", "furb", ""), ""); h.sees(no=["stopped"])

@law('*= is_asked(had.text)', '= ""', 'control_of(by)', '0', (Window, '"if', '"no'), (Input, 'is_control', 'for_itself'), ['not is_name(a.who) and ', " and not is_asked(s.text)"])
def ended_from_elsewhere(hand):
  """An agent stops what it asked of this one: the page and its foot say so, with no code that furb writes for that."""
  for word, code in ("stop", 'if "lead.ask5" in asks:\n  stop("lead.ask5")\n  if not asks:\n    stop()'), ("pause", 'if "lead.run5" not in held:\n  for k in ["lead.run5"]: pause(k)'):
    h = hand().says("Go"); one = h.replies("bash('sleep 60')"); two = h.bash("sleep 60", one); run = h.begin("run", code, "lead", "")
    for of in ("lead.ask5", two) * (word == "stop"): h.halts(run, line=3, words=[of], cause=run); h.tells()
    h.done(run)
    if word == "stop": h.ends(two, error="stopped", stopped=run, who="lead").done(one).sees("lead stopped its question", "Stopped")
    h.sees(no=["lead.", " in held"])
    h = hand().says("Go"); h.done(h.replies("bash('make')")).done(h.begin("run", code, "lead", "")).sees("Done", no=["Stopped"]).done(h.plays(code)).sees(code.split("\n")[0], "Done", no=["Stopped"])  # it was over already

@law("me.now - b.at < 0.5:", "0:", "key_ not in me.laid: continue", "0: 0", 'key_ not in me.laid', '1', "waits_ = key_ in folded_", "pass", "key_ in folded_", "0", '" and (busy ', '" and (busy and lately(each) ', 'is_his(x) and x.row > s["row"]', "False", (Side, '"rests") ', '"") '), [' if b.lasted >= 0.3 or again(0.3)', ' or never_sure(a, t) and t[4] != "yet"'])
def no_blink(hand):
  """What is over in a moment lights no line, folds no answer and puts no word over a draft. What he said is work until its end shows."""
  lit = lambda: "live" in [one[1].get("fill") for one in nodes(h.tree, "t")]
  h = hand(); h.done(h.replies("await bash('make')")).says("Go", "@ada"); assert "Done" not in h.foot
  one = h.begin(); h.state(does="rests").rest(); assert "Done" not in h.foot; h.grows(one, "await bash('ls')\nawait bash('ps')\nsay('It holds')\n"); two = h.bash("ls", one); h.sees(no=["Will say", "It holds"]); assert not lit()
  h.rest(2).lies(); h.at_once(lambda: [h.ends(two), h.bash("ps", one, 2)], 0.3).sees("Will say", "It holds").ends(f"bash{h.row}").sees("It holds", no=["Will say"])
  h.done(one); one = h.replies("await bash('ls')\nsay('It is blue')\n"); h.lies(); two = h.bash("ls", one); h.sees("It is blue", no=["Will say"])
  h.ends(two).done(one); one = h.begin(); h.grows(one, "await bash('ls')\nif 1:\n  say('It is a page.')\n"); two = h.bash("ls", one); h.rest(2).sees(no=["is a page"]).grows(two, "a row", far=0.1).sees(no=["a row"])

@law('*at, path', 'posixpath.join(*at, path),', ['"~": me.home, ', '"$FURB_HOME": me.furb_home, ', ', "$FURB_ROOT": me.root', ', "$TMPDIR": f"{me.furb_home}/sessions/{view.id}/tmp"', 'x.get("furb_home") or '])
def opens_what_an_agent_names(hand):
  """A file whose place an agent names by a word, as the image that he pasted, opens there, and one that only begins like it stands in the folder."""
  h = hand(); assert [*map(h.opened, ("~/a.png", "$FURB_HOME/images/1.png:3", "$FURB_ROOT/kits", "$FURB_HOMES/a"))] == ["/home/ada/a.png", "/home/ada/.furb/home/images/1.png", "/furb/kits", "/home/ada/room/$FURB_HOMES/a"]
  h.links({"hello": {**HELLO, "furb_home": "/kept", "now": h.now}}); assert h.opened("$FURB_HOME/a") == "/kept/a"
  assert h.opened("$TMPDIR/a.png") == f"/kept/sessions/{h.view.id}/tmp/a.png"; one = h.begin("write", "a.py", "x", "~/b"); assert h.file_of(h.view.talk.acts[one]) == "/home/ada/b/a.py"
@law("TEMPS.match(path)", "0", "n > 40 ", "1 ", 'f":{line}" * (line > 1)', '""', "b and b.cut", "0", 'goes_to(newest(those', 'print(newest(those', '[(*arrow, f"drawer {name}")]', "[arrow]", (Side, '_)) or', '_)) and'), ['show("change of", path) or ', 'on="changes", ', '  if not me.parts: return None  # a card says it\n', '* bool(rows) '])
def what_changed(hand):
  """An app names each file of the project, no scratch, that a write changed and that still stands. A press opens the changed line. In a terminal the card of the folder counts their lines, and leads to them."""
  h = hand(**APP).brings(reader='@press("file")\ndef _(where): notice(f"at {where}")'); rows = lambda: drawn(h.show("work", 60)); page = lambda: "\n".join("".join(p[0] for p in row) for row in rows())
  def sees(*words, no=()): assert all(w in page() for w in words) and not any(w in page() for w in no), page()
  def press(said): h.clicks(next(p[1] for row in rows() for p in row if said in p[0])).rest()
  def writes(path, new="1", old=""): one = h.replies("x"); two = h.begin("write", path, new, "", old, by=one); h.ends(two, lines=1).done(one); return h.view.talk.acts[two]
  h.files("/home/ada/room/a.py", "/home/ada/far.py", "/tmp/scratch.txt"); old = "1\n" * 90 + "2"
  h.gives["whole"] = {"words": ["a.py", old + "\n3", "", old]}
  writes("gone.py"); writes("/tmp/scratch.txt"); writes("/home/ada/far.py"); writes("a.py", old[:9], old[:9]).cut = 1
  sees("Changed ▸  2 files", no=["far.py"]); press("▸"); sees("Changed ▾  2 files", "far.py", no=["gone.py", "scratch"]); press("a.py"); assert "at ~/room/a.py:92" in str(h.parts()), h.parts()
  h.brings(git='@draws("change of")\ndef _(below, path): return f"shown {path}"\n@press("shown")\ndef _(path): notice(f"The change of {path}")\n@draws("change")\ndef _(below, room): return [icon("branch"), ("main", "")], [("  #12", "dim", "link x")], [text("Adds two")]'); press("a.py"); assert "The change of ~/room/a.py" in str(h.parts()); sees("⎇ main ▾  #12", "Adds two")
  press("▾"); sees("⎇ main ▸  #12", no=["Adds two", "far.py"]); press("main"); assert "No kit shows here what changed" in str(h.parts()); h.key("esc")
  h.brings(git='@draws("altered")\ndef _(below): return {}\n@draws("change")\ndef _(below, room): return [("main", "")], [("  2 open here", "dim")], []').rest(); sees("main  2 open here", no=["▾  2", "▸  2"])
  h = hand(); h.files("/home/ada/room/a.py"); one = h.replies("x"); h.ends(h.begin("write", "a.py", "1", "", "", by=one), lines=1).done(one); h.brings(reader='@press("file")\ndef _(where): notice(f"at {where}")').sees("+1", no=["Changed ▸"]).clicks("sees changes main").shows("No kit shows here what changed").press("≡ a.py").sees("at ~/room/a.py").key("esc")
  h.stands("far", folder="/home/ada/far", git={"branch": "main", "added": 3, "gone": 1}).knows(1).press("+3").shows("No kit shows here what changed"); assert h.view.id == "far"

@law(" * bool(turned and raw)", " * 0", "min(10 - every, 0)", "0", 'own and to != view.id', '0', "own and to !", "to !", ['] + had["took"', "not known and ", ', f"look {why}"', ' and had["every"] < 3600', " and not (own and unreached(in_view()))"])
def late_look(h):
  """What a late look left stands and is asked again soon. All that fail for one reason say so once. What holds for an hour waits."""
  asked, hears = {}, h.hears; h.hears = lambda line: asked.setdefault(line["kit"], []).append(line["key"]) or [] if line["do"] == "look" else hears(line)
  gives = lambda kit, how, **told: (h.step(["told", {how: {"key": asked[kit][-1], **told}}]), h.rest(0.2))
  h.brings(**{kit: f'@draws("foot")\ndef _(below): return column(below(), text(look("{kit}", "says", every={every}) or "{kit} still looks"))' for kit, every in (("slow", 600), ("old", 5), ("rare", 3600))})
  gives("rare", "given", value="1"); gives("slow", "refused", why="it had no end")
  h.rest(11); assert len(asked["slow"]) == 2
  for kit in "slow", "old": gives(kit, "refused", why="no door")
  h.press("why").sees("no door")
  h.ends(h.begin("bash", "make")).rest(25); gives("old", "refused", why="no door"); h.sees(no=["may be old"]); assert len(asked["rare"]) == 1
  h.stands("new"); h.rest(30); was = asked["old"][-1]; h.goes("new"); asked["old"].append(was); gives("old", "refused", why="main is put away"); h.sees(no=["may be old"])
  h.stands("off", at="mini", does="halted", why="no", away="").goes("off").rest(30); gives("old", "refused", why="no way"); h.sees(no=["may be old"])
  h.goes("main").rest(30); gives("old", "refused", why="main is put away"); h.sees("Old may be old")
  h.brings(far='@draws("foot")\ndef _(below): return column(below(), text(look("far", "says", to="kid") or "far still looks"))').rest(1); gives("far", "refused", why="no way there"); h.sees("Far may be old")

# Once nothing runs.

@law("before(rested.at + 2)", "0", " any(not still(s) for s in works_here()", " works_here(", 'if looks(): rested.called = False', 'pass', ["or rested.called", 'unreached(in_view()) and knows("runs") or '])
def calls_him(h):
  """Once all work ended or none can go on while he looks elsewhere, the terminal calls him once with the last words."""
  called = h.called
  def works(said): h.looks(); one = h.begin("bash", "make"); h.says(said).state(said={"who": "main", "text": said, "at": h.now}).ends(one)
  works("The roof is **blue**"); assert not called()
  h.rest(6)
  h.begin("bash", "make"); h.ends(h.working[-1]["name"]).rest(6)
  h.looks("1"); works("It is shut"); h.rest(6); assert called()[1:] == ["furb is done: It is shut"]
  h.looks("1").looks(); one = h.begin("bash", "make"); h.state(at="mini", does="halted", why="no", away="").rest(6); assert len(called()) == 2; h.sessions["main"].update(at="", why=""); del h.sessions["main"]["away"]; h.ends(one)
  h.looks("1").looks().state(does="works", last=h.now, why="Not logged in").rest(6).rest(6); assert "main can't go on: Not logged in" in called()[-1]

@law(["unsent() or ", " not held_now() and", " or unheard()", 'a.kind != "reply" or '])
def calls_late(hand):
  """He is called for the end of what he sent once a cut link stands again, and not before a slow reply."""
  for held, quick in ([], True), ([], False), ([""], True):
    h = hand().state(held=held, does="paused" if held else "rests"); hears = h.hears; h.deaf = True; h.sends("Paint it").looks()
    h.makes("said", who="@ada", about="", text="Paint it", ask="", key=h.on_way("say")[0]["key"])
    h.hears = lambda line: [{"kept": {"key": line["key"], "row": h.row - quick}}] if line["do"] == "say" else hears(line)
    if not quick: h.links().ends(h.begin("bash", "ls"), []).rest(6)
    h.makes("call", name="reply#", kind="reply", by="", line=None, words=["", 0, ""]); h.sessions["main"]["said"] = {"who": "main", "text": "The roof is blue", "at": h.now}
    if quick: h.links()
    else: h.tells().state()
    h.rest(6); assert h.called() == ["furb is done: The roof is blue"] * (not held)

@law('keys.on == "Sessions"', "0", " view.id != ", " view.id and not ")
def leaves_the_list(h):
  """The list of sessions is over once he goes to one beside it, and lies over no talk to which he returns. His terminal hears each that stands in the window."""
  h.goes("blue").sends("/sessions").goes("main").goes("blue").sees(no=["Search sessions"])
  assert [one["opens"] for one in h.asked("act") if "opens" in one] == ["main", "blue"] * 2

@law([" offered[1]()", "not draft.text and (offered", 'or now_of(in_view())[0] == "works"'])
def twice_esc(h):
  """Esc twice while nothing runs does what a kit offers. One that emptied his draft counts for none, and behind a message they stop."""
  h.brings(back='@draws("esc twice")\ndef _(below): return "go back to the start", lambda: run("went()")'); went = lambda: len(h.of("run"))
  h.key("esc")
  h.rest(6).key("esc"); assert not went(); h.key("esc"); assert went() == 1
  h.types("Hel").key("esc", "esc"); assert went() == 1
  h.sends("Go").key("esc", "esc"); assert h.said[-1]["code"] == "stop()"

@law([" and not (v.reads and i.below)", '.replace("@people", "")', 'or a.did '])
def reads_first(h):
  """Where a row has something to read a press opens that alone, and enter acts. What that ran stands in the talk, its answer below."""
  h.brings(doors='class Doors(Sheet):\n  reads = True\n  def rows(self): return [item(name, f"{name} door", does=[("enter", "open it", lambda name=name: run("opens({it})", it=name, says=f"Open the {name} door"))], below=[text(f"It {is_}")]) for name, is_ in (("red", "is shut"), ("blue", "sticks"))]\n@command\ndef doors():\n  """The doors"""\n  show_view("Doors")')
  h.sends("/doors").press("blue door"); assert "It sticks" in h.page and not h.of("run")
  h.enter(); ran = h.last("run"); assert ran["code"] == "opens('blue')"; h.key("esc")
  h.says("Hi"); one = h.plays(ran["code"], ran["did"]); h.speaks("It is blue", by=one, who="@people"); h.ends(one).tells(last=2).shows(no=["everyone", "opens(", "#"]); assert h.page.index("Open the") < h.page.index("It is blue") and h.finds("Open the blue door", 0, True) == "dim"

@law([' and x["row"] + (s.line["do"] == "run")', " and not each_second()"])
def program_once(hand):
  """A program that he sent stands once with its seconds, whether its row or the word that it was received comes first."""
  for first in (False, True):
    h = hand().key("ctrl+y"); h.deaf = True; h.sends("make()"); key = h.sent("run")[0]["key"]
    h.row += 1; kept = ["told", {"kept": {"key": key, "row": h.row}}]
    if first: h.step(kept)
    h.plays("make()")
    if not first: h.step(kept)
    h.rest(3).rest(2).sees("Running 5s"); assert h.page.count("make()") == 1

@law("(foot ", "(0 ", 'presses(name.split("\\t", 2)[2])', "0", ", stays=mends", ", stays=[box(x, edge='none', left=2) for x in mends]", "left_() < 9 and made.get(part := of_(name)): squeezed.append(name);", 'part := 0:', "wide -= 3", "0", 'n for n in drawers.open if n != name] + [name] * (not is_open(name))', '] if is_open(name) else [*drawers.open, name]', '_ and most[2] ', '_ ', 'sum(bool(fullest(a) or show("account", a, wide)) for a in me.accounts)', "len(those)", 'and till', 'and not own and till', "a and till(a)", "0", "if mends and not those[1:]: return column(\"\", mends[0])", "0", '[z for y in x[2] for z in rows_(y)] if x[0] == "c" else [x]', "x[2]", (Side, '1800 ', '1e9 ', 'lone:', '0:', 'lone:', 'not those[1:]:', 'not those[1:] ', '0 ', ', yields=True'), [' * (measured(name_) + measured(most[0]) + 18 <= wide)', "if name in parts_ else next((part for part, node in made.items() if f\"'drawer {name}'\" in str(node)), \"\")", "if x not in mends", 'f"until {clock(until)}", "bad") if until else (', " * bool(most[2] and not old)", ", stays=mends", "*mark_of(of), ", ' if a else [(str(sum(bool(fullest(a) or show("account", a, wide)) for a in me.accounts)), "faint")]', " or min(filter(till, me.accounts), key=till, default=None)", ' or a is not own and a.get("until")', "a is not own and ", 'each[1] >= 1 and each[2] or ', '1] >= 1 and each[', 'not mends_(show("account", a, wide)) and ', " and (name != \"accounts\" or \"'orders \" not in str(made[name]))"], kits=("providers",))
def accounts_in_a_row(hand):
  """The account in use is one row, below each that he has to mend. A press opens all above that row, so one more folds them. Where two open parts have no room the older one folds."""
  says = r"Accounts ▸  ▪  ada  week   50%[^$]*day 6 of 7 *resets \S+ \d\d:\d\d\n"
  for wide, high in (150, 40), (112, 18):
    h = hand(wide=wide, high=high); one = lambda name, *used, **more: {"name": name, "of": "claude", "who": name, "limits": [["week", share, h.now + 90000] for share in used], **more}
    h.me.accounts = [one("ada", 0.5), one("eve", 0.25), one("bob", why="/login claude")]; h.says("Go").rest(); below = lambda word: h.page.partition(word)[2].count("\n") - h.page.partition("Accounts")[2].count("\n")
    h.sees("not signed in", no=["eve"]); was = below("no price"); assert below("bob") == 1 and re.search(says, h.page), h.page
    until_ = lambda: re.search(r"Accounts ▸  ▪  ada[^$]*until \S+ \d\d:\d\d *\n", h.page)
    ada = h.me.accounts[0]["limits"][0]; ada[1] = 1.0; h.counts(); assert until_() and "resets" not in h.page, h.page
    ada[1] = 0.5; h.me.accounts[0]["until"] = h.now + 60; h.counts(); assert re.search(says, h.page), h.page
    del h.me.accounts[0]["until"]; h.me.accounts[0]["limits"][:] = ["5h", 0, None], ["free reset", 0, h.now + 9e6]; h.counts(); assert re.search(r"ada +5h +0%", h.page) and "resets" not in h.page, h.page
    h.me.accounts[0]["limits"][:] = [ada]; h.counts().clicks("pace claude ada\tweek\tdrawer accounts").sees("eve", "Accounts ▾"); assert all(sum("left" in b[1] for b in nodes(h.tree, "b") if f"account {n}" in str(b)) < 1 for n in ("eve", "bob")), "further in"; assert h.page.count("resets ") == h.page.count("ada") == 1, h.page; assert below("no price") == was and below("bob") == 1 and h.page.count("bob") == 1
    h.me.accounts[0]["told"] = h.now - 1900; h.counts(); assert "as of " in h.page and "resets" not in h.page and "day " not in h.page and "pace claude ada" not in str(h.tree), h.page; del h.me.accounts[0]["told"]
    h.press("Context").sees("Context ▾"); assert ("eve" in h.page) == (high == 40)
    h.press("Accounts"); assert ("Context ▾" in h.page) == (high == 40) == ("eve" not in h.page)
    h.press("Accounts"); h.step(["size", 112, 16]).sees("Context ▾", "not signed in") if high == 18 else h.press("Accounts")
  def has(*those): h.me.accounts = [*those]; return h.counts()
  h.step(["size", 112, 22]).press("Context").state(model="far/away").shows("Accounts ▸3")
  has(one("ada"), one("eve"), one("bob", who="", why="/login claude")).sees("Accounts ▸2").press("Accounts").sees("Accounts ▾").press("Accounts")
  for more in {}, {"limits": [["5h", 1.0, h.now + 60], ["week", 1.0, h.now + 90000]]}: has(*[one(name, **more or {"until": h.now + 90000, "why": "full"}) for name in ("ada", "eve")]); assert until_(), h.page
  has(one("bob", 1.0, why="/login claude", limits=[["week", 1.0, h.now + 60]]), one("ada", 1.0), one("eve", 0.5)).sees("bob", "Accounts ▸  ▪  ada")
  has(one("ada", 0.5), one("eve", who="", why="/login claude")).sees("Accounts  ▪  ada")
  has(one("bob", why="/login claude")).sees("bob", "not signed in", no=["Accounts"])
  g = hand(wide=150).says("Go").rest().brings(jobs='@draws("work")\ndef _(below, wide): return column(drawer("jobs", "Jobs", [text(f"job {n}") for n in range(6)], [], down=True), below())\n').rest().press("Jobs").press("Context").sees("job 5", "Context ▾")
  g.step(["size", 150, 20]).sees("Jobs ▸", "Context ▾", no=["job 5"]).press("Context").sees("Jobs ▾"); assert "'grow': True, 'yields': True" in str(g.tree)  # the empty part takes no row from the others
  h.brings(way='@draws("accounts")\ndef _(below, wide): return column(below(), text("spent $3"))\n').shows("Accounts ▸").press("Accounts").sees("bob", "spent $3")
  head_ = lambda name: next(r[2] for r in nodes(h.tree, "r") if f"['{name}'," in str(r[2][0])); long_ = lambda: sum(t[1].get("w") or len("".join(s[0] for s in t[2])) for t in head_("eve"))
  has(one("bob", why="/login claude"), one("ada", 0.5), one("eve", 0.25), one("kim", 0.5, of="x")); was = long_()
  h.brings(signs='draws("logo")(lambda below, top: top == "claude" and ("@ ", ""))\n').key("right").shows("@  bob", "@  eve", "▪  kim"); assert long_() == was == 30
  has(one("ada", 1.0), one("eve", 0.5)).sees("Accounts ▾  @  ada")
  h = hand(wide=112); h.me.accounts = [one("ada", limits=[["week of each model", 0.5, h.now + 90000]]), one("eve", 0.25)]; h.says("Go").rest(); assert re.search(r"Accounts ▸  ▪  ada +50%", h.page), h.page

@law(': 168', ': 24', 'limit[0]] ==', '"week"] ==', '== name.split("\\t")[', '[1:] == name.split("\\t")[1', (Side, '1 - (', '('), ["|week", 'limit or '], kits=["providers"])
def how_far(hand):
  """The bar of each limit bears a mark at the pace of its time and says there how much of that is over. One whose length nobody knows has none."""
  for name, left, says in ("week", 156, "day 1 of 7, 7% of the week is over"), ("5 h", 3, "hour 3 of 5, 40% of the time is over"), ("Opus", 1, ""), ("week", 0, ""), ("5h", 9, ""):
    h = hand(wide=150).says("Go"); h.me.accounts = [{"name": "ada", "of": "claude", "who": "ada", "limits": [[name, 0.5, left and h.now + left * 3600]]}]; h.counts()
    mark = f"pace claude ada\t{name}\taccount ada"; assert any(mark in piece for row in drawn(h.tree) for piece in row) == bool(says) and says in h.points(mark).page, (name, left, h.page)
  h.me.accounts[0]["limits"] = [["5h", 0.2, h.now + 3 * 3600], ["week", 0.5, h.now + 156 * 3600]]; h.me.accounts = [{**h.me.accounts[0], "of": "codex", "limits": [["week", 0.5, h.now + 60]]}, h.me.accounts[0]]; h.show_view("Accounts"); h.key("down").rest()
  for name, says in ("5h", "hour 3 of 5"), ("week", "day 1 of 7"): mark = f"pace claude ada\t{name}\tsheet claude ada {name}"; assert any(mark in piece for t in nodes(h.tree) for piece in t[2]) and says in h.points(mark).foot, h.foot

@law('if lit_', "if 0", "any(m or s for _, m, s in those)", "1", "*counted(alive(), wide", "*counted([s for s in alive() if not is_here(s)], wide", ', *unsent()])', '])', (Parts, " if not is_here(s)"), (Input, " fresh() or"), [' and not (s.get("on") or s.get("until"))', "  if not used and not open_ and fresh(): return None\n"])
def says_what_is_new(hand):
  """The side leaves out an empty past and the only account, the foot a program with no row. The head of the cards counts all that works, and the top of a small window what else works."""
  h = hand(used=0).accounts(); h.done(h.plays("away()")).sees("What should we", no=["Done", "Context", "Accounts"])
  h.stands("b", does="works").knows(1).sees("Sessions  1 working", "room  1 working").opens_room(); h.begin(); h.sees("Sessions  2 working", "room  2 working").stands("kid", does="waits", on="b").knows(1).sees("2 working", no=["3 working"]); assert ("b", "near b", "ink glow") in [p for row in drawn(h.tree) for p in row]
  hand(used=0).says("Go").shows("Context", "0 of 200k  0%", "fills with the next reply")  # its card stands before the first reply ends, and moves none above it
  h = hand(wide=70).stands("b", does="works").knows(1); h.begin(); h.sees("1 working", no=["2 working"])
  for goes in ("sends", "says"): h = hand(used=0, notes={}); getattr(h, goes)("Go"); assert h.me.width < h.me.wide
  h = hand(used=0).accounts(["week", 0.5, 0]).shows("What should we", "Accounts")

@law('show("frame")["page', '["head", "talk", "input", "bar', 'in frame["beside"]', 'in ("sessions", "accounts", "context")', 'frame["goes"]', "()", 'show("frame")["bar"]', '("model", "effort")', "one in goes and len(goes) - goes.index(one)", "0", 'show("frame").get("beside", [])', 'made', '  yield "frame", show("frame")\n')
def one_frame(hand):
  """A kit says for each face what stands where, and what goes first where room is short."""
  kit = '@draws("frame")\ndef _(below): return {"page": ["input", "talk"], "beside": ["context", "accounts"], "bar": ["effort", "model"], "goes": ["context", "model"]}'
  def turned(**how): h = hand(**how).accounts(["week", 0.5, 0]).brings(kit=kit); return h
  h = turned(); h.says("Go").rest(); at = h.page.index; assert at("Context") < at("Accounts") and at("Message main") < h.page.rindex("Go") and "high  opus" in h.page
  turned(high=11).sees("Accounts", no=["Context"]); assert (under := turned(wide=34).line("Python")) and "high" in under and "opus" not in under and (app := turned(**APP).parts())["frame"]["goes"] and re.search("Context.*Accounts", str(app["beside"]))

@law("(sight.turned or me.now)", "me.now", 'sight.turned = me.now', '0', 'luma(me.paper) < 0.18,', 'True,', "at <= high", "0", (Parts, 'or me.now', 'or me.began'), [' if setting("motion", True) and looks() else 0', ' if me.ground else []', 'None if me.ground is None else '])
def logo_of_the_theme(hand):
  """The logo turns as the window opens and by a press, in the inks of the theme, and rests with nobody there or behind a view."""
  h = hand(high=55); logo = lambda: nodes(h.tree, "s")[0]
  begun = logo()[4]; h.rest(); assert logo()[4] == begun; h.clicks("logo"); assert logo()[4] > begun and not logo()[5]; h.step(["paper", "#ffffff"]).rest(); assert h.luma(logo()[3][1][2]) < 0.2 and logo()[5]
  h.looks(); assert not logo()[4]; left = h.now; h.looks(True); assert logo()[4] > left
  h.step(["paper", "#101018"]).rest(); assert logo()[5]; h.step(["few", ""], ["paper", "#101018"]).rest(); assert not logo()[5]  # its light would stand as blocks
  assert "What should we" not in str(hand(high=28).opening(lambda: dict.fromkeys(range(16), ""), [], []))

@law("at = max(0, min(at, room_(list_)))", "0", 'at <= high', "whole().strip()", "not is_first() or sight.below > fit + 2", "1", (Parts, ' 1 - ', ' '), ['or list_ ', "sight.below - 4 if is_first() else "])
def greeting_stays(hand):
  """The logo, the question and what the first page offers keep their rows while he writes, and a list lies below the input. Only a window too low for both gives the list their place."""
  for wide, high in (120, 40), (80, 24), (70, 28), (70, 55), (80, 16):
    h = hand(wide=wide, high=high); stands = lambda: [n for n, row in enumerate(h.page.split("\n")) if "What should" in row]; was = stands(); assert was
    for said in "a", "Make a plan", "", "/", "/zzz", "/modle":
      h.key("ctrl+u").types(said).rest(); assert stands() == (was if high > 16 or said != "/" else []), (wide, high, said)
      assert h.tall(h.tree, wide) + sum(o["rows"] - 1 for _, o, *_ in nodes(h.tree, "s")) <= high, (wide, high, said)

@law('mark + 11', '0', 'sight.first or at', 'min(sight.first or at, free - 10)', 'sight.first or ', (Parts, " whole().strip()", ' 0'))
def first_still(h):
  """The input of the first page keeps its row while the start brings what to do there, and as he begins to write or takes that back."""
  at = lambda: h.sight.first; was = at(); brings = lambda many: h.brings(kit=f'@draws("welcome")\ndef _(below): return column(below(), *["to do"] * {many})')
  brings(6); h.sees("to do"); assert at() == was
  h.types("a"); brings(9); assert at() == was
  h.key("backspace"); was = at(); h.types("b"); assert at() == was
  for high in 18, 20: h.step(["size", 100, high]).key("ctrl+u").rest(); was = at(); h.types("c"); assert at() == was

@law("takes.get(first, 2) > 1", "0", 'first, 2', 'first, 0', "a.lasted < 0.3)", "0)", 'show("quiet", each)', '0', (Work, "a.printed.strip() or ", "", '][::-1]', ']'), (Parts, '0 <= me', 'me'), [" and takes.get(first, 2) > 1", ' and (keyed or verb_of(a.code)[:3] == "me.")', ' <= me.now - s.at < 0.3'])
def sets_in_one_line(h):
  """What he only sets is one quiet line with the last value of each, from its first moment on, and opens to all. An answer or a fault keeps its card."""
  def did(line, says="", code="me.x = 1", **more):
    one = h.plays(code, line); assert "bold" not in h.finds(line, look=True)
    if says or more: h.prints(one, says, **more)
    h.tells().ends(one).rest()
  h.says("Hi", "@ada"); did("/effort high"); did("/model opus"); did("/effort low"); h.sees("▸ /effort low   /model opus", no=["/effort high"])
  h.press("/model opus").shows("/effort high", "/effort low", "▾").press("/effort high").state(commands=[*ALLOW("bob", "eve"), {"name": "name", "about": "", "words": [{"name": "to", "type": "str"}]}])
  for line in ("/name blue moon", "/name red sun", "/allow bob read", "/allow eve read", "/gone a 1", "/gone b 2"): did(line)
  h.sees("▸ /gone b 2   /gone a 1   /allow eve read   /allow bob read   /name red sun", no=["blue"]); did("/add web", code="add('web')"); did("/add mcp", code="add('mcp')"); h.sees("▸ /add mcp   /add web"); did("/recap", "All is well"); h.sees("All is well"); assert "bold" in h.finds("/recap", look=True)
  did("/tone x", fault={"line": 1, "why": "No such tone"}); h.sees("No such tone"); did("/effort max"); h.plays("me.x = 1", "/sync"); assert "bold" not in h.finds("/sync", look=True)
  h.rest(2).sees("/effort max", "Running"); assert "bold" in h.finds("/sync", look=True)
  h.deaf = True; h.sends("/effort high").key("b").sees(no=["/effort high"]).rest(1).sees("/effort high", "sending").rest(9).sees("isn't responding", "/effort high")

@law('any(c["name"] == name for c in commands())', '1', "_, =", "_, *_ =", 'isinstance(row_, list):', 'those[1:]:', "a.row < first_said()", "1", 'not only_sets(a)', '0', ', *gave_him(a))', ')', 'a.end else None', '0', '(at < 16 or ', '(', (Window, 'any(b.kind =', '0 and any(b.kind ='), (Work, "min((", "max(("), (Views, "a.fault or ", "", 'a.key ', '0 ', 'not a.fault and ', "", ' = a.key'), ['name[:3] == "me." or ', '.value if isinstance(call, ast.Await) else call', "read_ or ", 'first[0] == "/" and ', " or to_read(those[0])", " or me.height < 16", 'did=s.line.get("did", ""), ', 'code=s.line.get("code", ""), '])
def stays_first(hand):
  """The first page stays while he sets things up, and says over the input what went wrong. His first words open the talk, with all of it."""
  one_ = lambda: hand().state(commands=[{"name": "rename", "about": "", "kit": "furb", "words": []}]); h = one_(); first = lambda *said, no=(): h.shows("What should we", *said, no=no)
  h.deaf = True; h.sends("/effort low"); first("/effort low"); h.sends("/rename"); first("/rename", "sending")
  h.brings(way='@command\ndef grow():\n  """Grows"""\n  run("await adds()", says="Add it")\n').sends("/grow"); first("Add it"); h = one_()
  h.commands("me.model = 'a'", "/effort high"); first(no=["/effort"])
  one = h.plays("rename('')"); h.fails(one, "No such name").ends(one); first("/rename", "No such name", "esc close")
  h.key("esc"); first(no=["No such name"])
  h.says("Hi").shows("/effort high", "No such name", "Hi", no=["What should we"])
  h = one_(); h.commands("make()", "").shows("make()", no=["What should we"])
  h = one_(); h.commands("me.model = 'a'", ""); first(no=["me.model"])
  for _ in range(70): one = h.plays("cd('/no')", "/cd /no"); h.fails(one, "No such file").ends(one)
  h.view.talk.whole = False; first("No such file")
  h = one_(); h.step(["size", 80, 15]); h.commands("me.model = 'a'", "/effort high").shows("/effort high", "esc close", "Describe a task")
  def adds(kit):
    one = h.plays(f"await adds('{kit}')", f"Add the kit {kit}"); h.ends(h.begin("ask", "@people", {}, "Add it?", by=one), value="yes").tells(); h.prints(one, f"{kit} is on"); h.tells().ends(one)
  h = one_(); adds("dew"); h.says("Hi").shows("▸ Add the kit dew", no=["dew is on", "Add it?"]).press("Add the kit dew"); h.shows("Add it?", "dew is on").press("Add the kit dew").shows(no=["dew is on"]).key("ctrl+f"); h.types("dew is").shows("1 of 1", "dew is on")
  h = one_(); adds("dew"); h.commands("make()", ""); adds("fog"); h.commands("make()", ""); h.says("Hi").shows("fog is on", no=["dew is on"])
  h = one_(); one = h.plays("await rename('a')"); h.prints(one, "It has a name"); h.tells().ends(one); h.says("Hi").shows("▸ /rename a", no=["It has a name"])
  for code, acts in ("rename('a'); print(1)", 0), ("rename('b')", 1):
    h = one_(); one = h.plays(code); acts and h.ends(h.begin("ask", "reader", {}, "Why?", by=one), value="So"); h.prints(one, "So it is"); h.tells().ends(one); h.says("Hi").shows("So it is")
  h = one_(); adds("dew"); adds("fog"); h.says("Hi").shows("Add the kit fog   Add the kit dew", no=["is on"]); adds("mist"); h.shows("mist is on")
  for fault in None, {"line": 1, "why": "No network"}:  # a press that asks him and says how it went
    h = one_(); one = h.plays("await adds('dew')", "Add the kit dew"); h.ends(h.begin("ask", "@people", {}, "Add Dew?", by=one), value="yes").tells()
    h.prints(one, "All is on", **{"fault": fault} if fault else {}); h.tells()
    h.ends(one); first("Add the kit dew", *["All is on"] * (not fault)); h.one("Answer").passes(); h.types("a").key("backspace"); first(*["No network"] * bool(fault), no=["All is on", *["Add the kit", "Add Dew?"] * (not fault)])

@law('(s.get("last") or me.now)', 's["last"]', "_room(wide,", "_room(999,", "wide - 18)", "wide - 9)", ", him,", ', f"{him} you",', 'f"needs {him[', 'f"near {him[', (Parts, "], left", "]"))
def counts_whole(hand):
  """The head of the sessions names each count whole or not at all, beside the sign that shuts the side. Each count comes before the word that says whom one asks, or a session with news stays unseen."""
  for wide, row, says in ((120, "Sessions", "1 asks you"), (140, "Sessions", "1 asks  1 unread"), (180, "Sessions", "1 asks you  1 unread"), (54, "room  1", "1 asks  1 unread  1 working")):
    h = hand(wide=wide).stands("a", does="asks", question="Which port?"); h.stands("b", said={"who": "b", "text": "red", "at": h.now + 1}).stands("c", does="works", last=0).knows(1).opens_room()
    assert h.line(row).replace("+ New", "").rstrip(" ◨").endswith(says) and "quiet" not in h.page
    assert wide < 120 or h.finds("a asks") == "needs a"  # no sign of a row covers its end

ASIDE = 'class Aside(Page):\n  beside = True\n  def body(self): return [text("It stands beside")]\n@command\ndef aside():\n  """A page beside the talk"""\n  show_view("Aside")\n'

@law(" else me.sided", " else 0", [" and v.name != stands_by.away", '  if keys.on == name: keys.on = ""\n'], **APP)
def app_beside(h):
  """What stands beside the talk of an app stays while he writes, and goes once he closes it. A kit knows its side."""
  h.brings(aside=ASIDE).step(["draft", "/aside", 6, 1]).enter()
  h.step(["holds", "Input"]); assert h.parts()["view Aside"]
  h.step(["holds", "Aside"], ["beside", "1"]).step(["leaves", "Aside"]); assert "view Aside" not in h.parts() and h.me.wide > h.me.width

@law('look_ + " found" * (n % 2)', "look_", 'ways_[1:]', '1', ': self.shown(m)', ': ""', 'press("renames")', 'press("names")', (Settings, ', next', ', 0 and next'), ['"on": bool(value)', ' if self.deep else k["about"].partition(". ")[0]', "if me.parts: made.append(self.in_app(m)); continue"])
def app_rows(hand):
  """A row of a list in an app bears what he changes there, a switch, a menu or a button, and below its name what it does. The widgets take each press that an app names."""
  h = settled(hand, setting("motion", "Motion", "yes or no", True, about="Lights move. Or none"), setting("bars", "Bars", "wide or thin", "wide"), setting("many", "Many", "number", 7), **APP)
  rows = lambda: {one[0]: one[4] for key, those in h.parts().items() if key[:5] == "rows " for one in those}
  assert rows()["motion"] == {"about": "Lights move", "on": True}
  h.clicks(rows()["bars"]["picks"][1][2]); assert rows()["bars"]["picked"] == "thin"
  assert rows()["many"]["ways"] == [["7", "", "sheet many"]]
  h.gives["models"].append({**h.gives["models"][2], "name": "lone", "why": "No key. /login acme"}); h.sends("/model")
  assert rows()["swift"]["picked"] == "high effort" and "200k" in rows()["swift"]["about"] and (one := rows()["lone"])["ways"] == [["/login acme", "", "sheet lone"]] and one["about"] == "No key"
  h.types("lon"); assert " found" in str(h.parts()["rows Model"])
  assert {("press", name) for at in (ROOT / "apps").rglob("*.swift") for name in re.findall(r'(?:presses\(|says\("click", )"(\w+)', at.read_text())} <= {*h.doors}

@law("behind_ -", 'at + 1 -', "all_ and ", "0 and ", '("now", (now_, "accent"))] * (not slim)', '] * (not slim), ("now", (now_, "accent"))', (Window, "not is_slim()", '1'), (Parts, ' * (not name)'), ["(name_(k), me.width - 8) if is_slim() else ", " * (me.width >= 42)"])
def slim_rows(hand):
  """In a narrow window what a row of a list says stands below its name, whole, so in the last row too, and in each row of a table once one has no room."""
  settled(hand, setting("best", "Choose the best answer for me", "text", "if alone or 20 points ahead"), wide=50).sees("best answer for me\n", "if alone or 20 points ahead\n")
  h = hand(wide=50, high=28).sends("/help"); h.sees("shift+enter\n").key("end").sees("Running work continues\n")
  hand(wide=46).sends("/model").sees("low medium high max")
  hand(wide=40).says("Hi", "@ada").says("Yes").stands("kid").stands("far").knows(1).sees("main     3 sessions   0%")
  hand(wide=48).says("Hi", "@ada").says("Yes").key("up").sees("  nothing sent yet")

@law('"bold accent" in (*one[1:2], *two[1:2])', "0", 're.sub("[\\0\\1]", "", row)', "row", 'long <= room_:', '0:', '*ink)', "'')")
def slim_names(hand):
  """In a narrow window a long name keeps its letters, those of Japanese too, and what a search lit in it, and it breaks for nothing that stands behind it."""
  h = hand(wide=50); sheet = h.Sheet(); row = lambda left, *right: [[[p[:2] for p in one.left if p[0].strip()], one.right] for one in sheet.parts(types.SimpleNamespace(name="a", left=left, right=[*right]), 46, False)]
  lit = [("Re", "text"), ("pair", "bold accent"), (" the total of the cart, which is wrong", "text")]
  assert row(lit) == [[[("Re", "text"), ("pair", "bold accent"), (" the total of the cart, which is", "text")], []], [[("wrong", "text")], []]], row(lit)
  assert "".join(p[0] for left, _ in row([("合計を直す " * 6, "text")]) for p in left).replace(" ", "") == "合計を直す" * 6
  assert row([("a-name-of-thirty-letters-in-all", "text")], ("behind it by a day", "dim")) == [[[("a-name-of-thirty-letters-in-all", "text")], []], [[("behind it by a day", "dim")], []]]

@law("measured(last) >= most", "0", "(room_ - 1", "(999", ' and " " not in last', "", '=ended_(', '=short(', '" " in s.about', '0', (Settings, 'THINKS', "()", '12 ', '8 '))
def cut_values(hand):
  """A value longer than its row keeps what tells it: an address its site, a model its end, a list how many more it has."""
  lite, far = "openrouter/google/gemini-3.5-flash-lite", " of each folder that he works in"; high = lambda name: setting("model", name, "model", lite + "/high")
  h = settled(hand, setting("many", "Many" + far, "list of models", [lite[:-4] + str(n) for n in range(3)]), setting("small", "Small" + far, "model", lite), setting("at", "Address" + far, "text", "https://openrouter.ai/api/v1/chat/all"), setting("near", "Near" + far, "text", "https://a.b/c"), high("Model" + far), wide=38 + len(far))
  assert re.search(r"works in +gemini\S+/high", h.page), h.page; h.sees("-0 and 2 more", " gemini-3.5-flash-lite\n", " openrouter.ai\n", "https://a.b/c")
  h = settled(hand, high("Model")); h.key("esc", "ctrl+p").types("model").sees("gemini-3.5-flash-l…/high")
  h = hand().says("Go", "@ada", about="Is I/O slow? " * 9).shows("about Is I/O")

@law("lettered(last", "lettered(name", 'basename(word()[1])', '""', (App, "[icon(sort)", '[("", "")'), **APP)
def app_names(h):
  """A file that he can name in an app has its sign, the matching letters lit, and its folder beside it."""
  h.files("src/cart.py").step(["draft", "@car", 4, 1])
  _, does, shown, folder = h.parts()["draft"]["names"][0]; assert (does, folder) == ("take src/cart.py file", "src") and [one[0] for one in shown][1:] == ["car", "t.py"] and shown[0][0].strip()

@law('me.parts and word_ == "Stopped"', "0", '= me.parts', '= 0', '(runs_ and open_)', 'runs_', " and not me.parts)", ")", "rows and at_work()", "0", ['speaks Go on', "if me.parts and not place.key: return []", ' * (not me.parts or name[:5] != "reply")', '"another model" if to == "/model" else', ' until |'])
def app_once(hand):
  """An app says in one row what goes on, from his enter on. Its one stop stands where he writes, and a reason names a press."""
  h = hand(**APP).sends("Go"); assert h.parts()["talk"]["rows"][-1] == "thinks"
  one = h.begin(); h.rest(9)
  assert not h.parts()["head"]["stands"] and "stop reply" not in h.in_rows() and h.reasons("Take /model")[-1][0] == "another model"
  h.stuck(f"Full until {h.own['clock'](9)}", until=9); assert "until" not in str(h.parts()); h.stuck(None)
  h.grows(one, "door = 1\n"); assert "Writing code" in (said := h.in_rows()) and "door" not in said
  h.bash("make", one); h.ends(one).rest(3); assert "  3s" in (said := h.in_rows()) and "door" not in said
  h = hand(**APP).says("Go"); h.done(h.replies("x"), stopped="@ada").clicks(h.parts()["head"]["stands"][0][2]); assert h.of("say")

@law(("crates/furb-client/widgets/news.py", 'e(page()', 'e(settled()[0]'), 'mine and me.parts', '0', 'LINKS.sub("", said)', 'said', (Window, " or me.parts"), ["(first > 1 or not me.parts) and ", ', lead=re.match(" *", line)[0]'], **APP)
def app_reads(h):
  """In an app his hour stands beside his words, a quote is not paler, no number stands beside code, and a plus marks no list."""
  h.says("### Head\n\n> Told\n\n- a\n  b\n\n```python\na = 1\nb = 2\n+ c\n```", "@ada"); said = h.in_rows(); assert h.parts()["talk"]["asked"]
  assert re.search(r"'right': \[\[.*?'ink': 'you'", said) and "•" in said and "['Told', '']" in said and "  ', '']]}, [['b'" in said and "'lead': [['', '']]}, [['b = '" in said

@law("(self.part is None", "(0", 'used or view.talk.log', '1', ", free, ", ", _, ", (App, 'if share '))
def app_full(hand):
  """The side of an app says what is used of each limit and the context, and nothing before a word. The page Context begins with it."""
  h = hand(used=0, **APP); side = lambda: str(h.parts()["beside"]["rows"]); assert side() == "[]"
  h.accounts(["week", 0.93, 9], ["free", 0, 9]).says("Go").rest(); assert "93%" in side() and "fills with" in side() and "free" not in side()
  h = hand(used=100000, **APP).sends("/context"); assert "50% full" in str(h.parts()) and "50% of 200k" in side(); h.sends("/sessions")

@law('is_bare() and (', '1 and (', ' and (folder or not whole().strip())')
def makes_place(hand):
  """A new session takes the place of one in which nobody spoke, but for one that holds his draft."""
  for said, row in ("", ""), ("half", ""), ("", "Go"):
    h = hand(used=0); h.offers("main"); row and h.says(row); h.types(said).key("ctrl+n"); assert bool(h.of("remove")) == (not said + row)
  h = hand().says("Go"); h.stands("new"); h.offers("new"); h.types("red door").key("ctrl+s", "ctrl+n"); h.rest(); assert h.view.id == "new" and not h.own["draft"].aside and h.goes("main").own["draft"].aside["text"] == "red door", h.page  # what he put aside stays with its words
  h = hand().says("Go"); h.holds(); h.key("ctrl+n").sends("Next"); assert not h.of("say"), h.page; h.shows("goes out once")  # what he sends after it is for the new one, as what he types

@law((App, "seen and", "0 and"), ["app.wrote if seen == app.seen else ", " seen and", "app.seen == app.turn or "], **APP)
def app_draft(h):
  """What he dictates stays, whatever he types in an app, and a text that begins as the one sent just now."""
  draft = h.own["draft"]; draft.text = "Go"; h.step(["draft", "Go", 2, 1]); seen = h.parts()["draft"]["turn"]; draft.text = "Go now"
  for typed in (" a", " at"): h.step(["draft", "Go" + typed, 2, 2, seen]); assert draft.text == "Go now" + typed
  draft.text = ""; h.rest().step(["draft", "yes", 3, 3, h.app.turn], ["key", "enter"]).step(["draft", "yes please", 10, 4, h.app.turn]); assert draft.text == "yes please", draft.text

@law('folds != sight.folds', '0', (App, "not view.talk.come", "0"), ["= app.saw ", "max(app.most, int(n)) if n else"], **APP)
def app_place(h):
  """What he reads in an app stays where he left it, and work opens there. A newer furb gets as many rows, and says that its session is away."""
  for n in range(150): h.says(f"row {n}", "@ada")
  talk = lambda: h.parts()["talk"]
  goes = talk()["goes"]; h.step(["sees", talk()["rows"][40]]).says("one more", "@bob").rest(); assert talk()["goes"] == goes and "one more" in str(h.parts())
  h.changes("a").rest(); said = h.in_rows(); h.clicks(f'open {talk()["rows"][-1]}|'); assert h.in_rows() != said
  h.view.talk.come = 0; h.step(["older", "140"]); assert len(talk()["rows"]) == 140 and h.parts()["head"]["away"]

@law((Views, "if not me.parts: "), ['"" if me.parts else ', ' if show("usable", c["name"]) is not None'], **APP)
def app_words(h):
  """An app names no key of a terminal, and nothing that only a terminal does or that is nothing there."""
  h.brings(aside=ASIDE + '@draws("usable")\ndef _(below, name): return None if name == "aside" else below').step(["draft", "/", 1, 1]); assert "aside" not in str(h.parts()["draft"]["names"])
  h.step(["draft", "/help", 5, 2]).enter(); those = h.in_rows()
  assert len(those) > 500 and not any(word in those for word in ("⌃", "ctrl+", "$EDITOR", "sidebar"))

@law("    if whole_: said", "    if 0: said", '(q.talk.id != view.id)', '0', '"later", "", "key ctrl+l', '"", "', "v.none_()[2]", "[v.nothing()]", 'me.parts else unmarked', '0 else unmarked', "has_keys(q) or not page()", "1", (App, "_()\n", "_() if v.seen is None else v.seen\n"), kits=("questions", "images"), **APP)
def app_card(h):
  """An app shows pictures, its card turns to each question and puts one off, and an open list takes what comes."""
  h.gives |= PICTURE
  h.says("![A](a)").asks("b"); h.asks("c"); h.step(["click", "view projects"]).stands("b").knows(1); assert "2 sessions" in str(h.parts()); h.deaf = True; h.step(["seeks", "besi"]); said = str(h.parts()); assert all(one in said for one in ("['i', ", "turns main ask3", "key ctrl+l", "looking for besi"))
  h.goes("two"); card = lambda: h.parts()["card"]; assert "near main" in str(card())
  h.says("Go", to="two"); assert "answers" not in card(); h.clicks(card()["ways"][0][2]); assert "answers" in card()
  h.asks("d", to="two"); assert "'two" in str(card()["tabs"]) and "main: c" in str(card()["tabs"])

@law("(within() - 6) // fit - 2", "24", "if shots_ else None", "if 0 else None", "sent or [thing", "[thing", 'sent else unseen', '0 else unseen', '(sent or me.', '(me.', (Images, " // 5"), [' + tall(column(show("with words")), within() - 4)', 'show("with words"), '], kits=("questions", "images"), wide=100, high=34)
def answers_with_picture(h):
  """A picture stands whole on the paper of his words, right above them, as large as it has room. In his answer the card gives way, and a message keeps it once it is sent, by anybody and in a low window too."""
  h.gives |= PICTURE; cells = lambda part: [n for row in drawn(h.show(part)) if (n := sum(p[0].count("\U0010eeee") for p in row))]
  h.brings(words='@draws("model now")\ndef _(below): return {"name": "words", "takes": []}')
  h.asks("Which?\n\nOne\n\nTwo\n\nThree", *[{"value": n, "label": n, "weight": 50, "said": "why"} for n in "abcd"], free=True); h.rest(3); h.step(["paste", "/a.png"]).types("odd"); h.rest(3); h.rest(3)
  assert cells("input") == [33] * 6 and h.tall(h.show("question", h.on_card()[0], 1), 100) < 12, h.page
  h.says("![b.png](/b.png) Hi", "@bob"); h.clears(); h.step(["size", 100, 24]).rest(3).rest(3).sees("⊡ b.png Hi", no=["sees no images"]); assert cells("room") == [22] * 4 and h.page.index("bob") < h.page.index("\U0010eeee") < h.page.index("⊡")

@law('painted[had["image"]] = 0', '0', kits=("images",), wide=100, high=34)
def keeps_a_picture(h):
  """A picture in a session at rest stays on the screen: nothing draws its row anew, so the terminal let go of it after a minute."""
  h.gives |= PICTURE; h.says("![b.png](/b.png) Hi", "@bob"); one = h.replies("1"); h.says("Ok"); h.done(one).state(does="rests"); h.rest(9); h.hears = lambda line: []
  for _ in range(99): h.step(far=1); assert h.painted

@law("me.focused or not me.parts", "True", 's["said"]["at"]', "0", (App, " questions()", " questions()[:1]"), (Rests, 's.get("id")', "view.id"), [') or q.form.get("final"', " and rested.at", ' and not (s.get("on") or s.get("until"))'], **APP)
def app_calls(h):
  """What calls for him stands in an app until it is answered or more begins, under its session, with no answer where nobody can undo it."""
  h.goes("two").looks(); calls = lambda: {one["says"][:12]: one.get("answers") for one in h.parts()["calls"]}
  one = h.begin(); h.asks("Ship it?", kind="yes", to="two"); last = h.asks("Drop it all?", kind="yes", final=True); assert [len(calls()[said]) for said in ("Ship it?", "Drop it all?")] == [2, 0]
  h.step(["click", calls()["Ship it?"][0][1]])
  [h.state(id, said={"text": id, "at": h.now - ago}) for id, ago in (("main", 0), ("two", 9))]; h.ends(last, value=True).ends(one).rest(20); assert [*calls()] == ["furb is done"] and h.parts()["calls"][0]["from"] == "main"
  h.begin(); h.rest(); assert not calls()
  for more, how in ({}, "works"), ({"on": "two"}, "waits"), ({"until": h.now + 60}, "waits"): h.state("main", does="waits", **more); assert h.parts()["session main"]["how"] == how; h.state("main", on="", until=None)

@law('sorted(t.loose.pop(name), key=lambda r: r["row"])', "t.loose.pop(name)", ") and emit", "); emit")
def older_half(h):
  """A program whose first lines come with an older page has each call on its own line, and a kit hears each row once."""
  h.brings(ear='@on("row")\ndef _(t, r): t.heard = vars(t).get("heard", 0) + 1\n'); one = h.replies("a = 1\nb = 2\n"); h.writes(one, "await bash('make')\n").view.talk.__init__("main")
  for last in 1, 2, 3: h.pages(h.rows["main"][-last:], first=last > 2)
  h.tells().shows("1  a = 1", "2  b = 2", "make"); assert h.view.talk.heard == 6

@law("is_one = skill_ and", "is_one = 0 and", 'edits_to(draft.text.replace("/", "$", 1), draft.caret)', 'fills("$" + said[1:])', "hand.pick < 0 and not (at and", "not (at and", 'if (not got and at and at[1] or skill_)', "if 0", ['not (at and at[0] != "/" and takes_it()) and ', "and not command_of(m[1])"])
def slash_is_skill(hand):
  """A skill sent with / becomes $ in his box, also where its name is an older word of a command or has a dot, and a file in his words stays one. A command of that very name, and a row that he lit, go first. An enter before the skills are known waits for them."""
  kit = '@draws("skills")\ndef _(_): return [[name, "x"] for name in look("skills", "skills", "") or ()]\n@draws("brings")\ndef _(below, name): return [f"/{name} is a skill, written ", f"${name}"]\n'
  def box(known=("learn", "models", "hail.v2", "model")): h = hand(); h.brings(skills=kit); h.gives["skills skills"] = {name: 1 for name in known} if known else None; return h
  for said in "/learn it all", "/models", "/hail.v2 notes": h = box().types(said).rest(2).enter().rest(); assert h.draft == "$" + said[1:] and "is a skill" in h.page and not h.of("say"), h.page; h.enter().rest(); assert h.sayings() == ["$" + said[1:]]
  h = box().types("/learn "); h.edits_to(h.own["draft"].text + h.puts_in("file", "a.md"), 8); h.enter().rest(); assert h.own["draft"].text[0] == "$" and h.own["draft"].text[-1] >= chr(h.SIGN) and h.draft == "$learn @a.md", h.draft
  h = box(); h.files("report.md").types("/learn @rep").rest(3).enter().rest(); assert h.draft.strip() == "/learn @report.md", h.draft; h.enter().rest(); assert h.draft.strip() == "$learn @report.md", h.draft
  h = box().types("/models").rest().key("down").enter().rest(); assert "$" not in h.draft
  h = box().types("/model").rest(2).enter().rest(); assert "$" not in h.draft
  h = box(); h.deaf = True; h.step(["paste", "/learn it"]).enter(); assert h.draft == "/learn it" and "no command" not in h.page; h.links().rest(); assert h.draft == "$learn it", h.page

@law((Window, "after=[*in_, none_])", "after=ends)"))
def ends_alike(hand):
  """The lit row of the command menu ran a cell past the box of the input, where each other ground ends."""
  h = hand().says("Hello").types("/mo"); h.shows("/model")
  those = [o for _, o, *_ in nodes(h.tree, "b") if o.get("before") and "on:none" in o["before"][0][1]]
  assert len(those) > 2 and all("on:none" in o["after"][-1][1] for o in those), those

@law("id(self) in read_ and ", "", "if me.drawing: read_.add(id(self))", "pass", "@framed\ndef places", "def places")
def types_fast(hand):
  """A letter draws no row anew where a kit keeps something at each one, as a dictation does. A row that reads it shows it at once, and a frame sorts the sessions once."""
  for reads in 0, 1:
    h = hand(); h.brings(ear=f'ear = state("ear", n=0)\n@on("type")\ndef _(*_): ear["n"] = ear.n + 1\n@draws("program")\ndef _(below, a): a.drawn = vars(a).get("drawn", 0) + 1; return column(below(), text(f"{{ear.n}} letters" if {reads} else "no letters"))\n')
    one = h.replies("a = 1\nawait bash('make')\n"); h.done(one).rest(); a = h.view.talk.acts[one]; h.types("a"); had = a.drawn  # the first letter of a draft may
    sorts, groups = [], h.in_groups; h.own["in_groups"] = lambda: sys._getframe(1).f_code.co_name == "places" and sorts.append(h.n) or groups(); h.types("bc")
    assert len({*sorts}) == len(sorts) > 1 and h.draft == "abc" and (("3 letters" in h.page) if reads else a.drawn == had), (a.drawn, had, sorts, h.page)

@law("any(had[\"got\"] is not one for had, one in those)", "0", '"used"] = me.now\n    if', '"used"] = 0\n    if', "+ 0.2: got", "+ 9: got", "had_on == on and me.urgent and", "0 and", "me.slow or me.now // 1 + 1, min", "0.0, min", "me.moved + me.slowed", "me.moved")
def kept_is_true(hand):
  """A row and the side stay as they were only while it is true: an answer shows, and the news of a session a second later. While he types a row waits, but not for long."""
  h = hand(wide=150).says("Go"); h.brings(ear='@draws("program")\ndef _(below, a): a.n = vars(a).get("n", 0) + 1; return text(f"heard {look(\'ear\', \'n\')}")\n@draws("card")\ndef _(below, s, *x): return [(f"on {s.get(\'cost\')}", "")]')
  h.gives["ear n"] = 1; h.replies("1"); h.state(since=h.now - 9e5).rest(9).shows("heard 1"); h.gives["ear n"] = 2; h.rest(9).shows("heard 2").types("b").rest(3).types("b").gives["ear n"] = 3; h.rest(6).rest(6).sees("heard 3")
  s = h.sessions["main"]; s["cost"] = 7; h.knows(2); h.sees("on 7")
  a = [*h.view.talk.acts.values()][-1]; h.types("a"); had = a.n
  for _ in range(9): h.step(["type", "a"], ["told", {"state": s}])
  assert had < a.n < had + 9

@law('if s.get("made") and', "if 0 and", 'and at != s.get("at", "")')
def made_here(hand):
  """No other computer has the folder that furb made here, so a new session there begins in the folder of the project. One here begins where he is."""
  made = "/home/ada/trees/room-2"
  for line, folder in ("/new @box", "/home/ada/room/src"), ("/new", f"{made}/src"):
    h = hand(); h.sessions["main"].update(folder=f"{made}/src", tree=made, top="/home/ada/room", made=True); h.state(); late = h.holds(); h.sends(line); assert late[0]["folder"] == folder, late

@law("me.spent = 0 ", "pass ", "me.now > me.began + 2", "1", (Window, "600)", "1e9)"), [" or alone_", " and acts_here()", ', "strikes"'])
def untouched(hand):
  """A window untouched for ten minutes, an app too, draws less often the more a frame takes. A question and his acts show at once."""
  for opens in ({"touched": 1}, {"parts": True}):
    h = hand(opens=opens); h.n, me = 10**9, h.me; h.begin(); h.looks(True).rest(610 * ("parts" in opens) or 1); at = me.drawn; h.rest(15); assert me.drawn == at and h.asked("pace")[-1] == 0.1
    for f in (lambda: h.asks("Which?"), lambda: h.key("down")): at = me.drawn; f(); assert me.drawn > at
    h.rest(610); at = me.told; h.state(said={"who": "main", "text": "Done", "at": h.now}); assert me.told == at and "seen.main" not in me.notes
    h.key("down"); assert me.told > at and "seen.main" in me.notes

@law(" and b.words[1:]", (Work, 'late ', 'no '))
def mended_late(h):
  """A check that went green counts as green too where its call comes with an older page than its end. A look heard before its row draws too."""
  one = h.replies("await bash('make')"); h.ends(h.bash("make", one), code=0, value="ok").done(one); t = h.view.talk; t.__init__("main"); rows = h.rows["main"]; at = next(n for n, r in enumerate(rows) if r["did"] == "ended")
  for some in rows[at:], rows[:at]: h.pages(some)
  assert t.greens; two = h.begin(); h.state(runs=[*h.working, {**h.working[0], "name": "look99", "by": two, "text": "providers"}]).rest(2)

@law(') and not found(True) ', ') ', ' "", was', ' 1, was', ' and got[0][0] != word()[1]')
def whole_word(h):
  """A whole word that begins a longer one: enter says what the command still needs, and one down goes to the longer one."""
  h.types("/mod").key("ctrl+c", "super+z").sees("/model").key("ctrl+c")
  h.state(commands=ALLOW("bob", "bobby")).sends("/allow bob").sees("/allow needs").key("down", "tab"); assert h.draft.rstrip() == "/allow bobby"

@law('folded() or ', 'folded() * 0 or ', ['whole=True', 'self.at = self.hid = '])
def reads_everything(hand):
  """The menu of the context opens all of it, and a tip says so where a narrow page shows its sum. Home on an empty page holds."""
  h = filled(hand, 100); foot = lambda: h.points("kind Everything").foot; assert "open it" in foot()
  h.key("esc").menu("context").press("Read everything").shows("Repair the total"); assert "go back" in foot()
  h = filled(hand); h.clicks("kind Everything").key("down", "down", "down", "pagedown"); was, h.gives["context"] = h.gives["context"], []; h.state(used=1).rest().key("home"); h.gives["context"] = was; h.state(used=2).rest(); assert not h.one("Context").at

@law('emit("leaving"); ', (Views, '"used', '"cost'))
def read_there(h):
  """What he read is no news in the list once he left, though he only moved the pointer. It says a session's size with no price too."""
  h.stands("kid").rest(700).state(said={"who": "main", "text": "Done", "at": h.now}); notes = h.me.notes; assert "seen.main" not in notes
  h.step(["rest", "x"]).goes("kid"); assert "seen.main" in notes; h.sends("/sessions").shows("1k tokens")

@law('each["name"] == "choose"', '0')
def older_names(h):
  """A kit that a daemon of 0.5.0 calls by its older name has its window."""
  h.own_kits["questions"] = '@command\ndef it_():\n  """Do it"""\n  notice("did it")\n'; h.told(kits=[h.kit("choose", folder="/furb/kits/choose")]).sends("/it").sees("did it")

@law(")[:1] != '@'", ") != '@people'", "in ('works', 'waits')", "== 'works'", (Window, 'not in PROGRAMS', "== 'bash'"), ['a.kind not in PROGRAMS and ', " and str(*a.words[:1])[:1] != '@'"])
def only_waited(hand):
  """A session that waited for him while the link was cut says of no work that it went on."""
  back = lambda h, *these, **no: (h.step(["lost", "gone"]), h.rest(5), h.links(), h.shows("is back after", *these, **no))
  h = hand(); h.begin(); one = h.asks("Which?", "a", "b"); h.state(runs=[*h.working, {"name": one, "by": "", "since": h.now, "line": 1, "text": ""}]); back(h, no=["went on"])
  h = hand(); h.begin("ask", "@ada", "str", "Which?", by=h.begin()); h.state(does="asks"); back(h, no=["went on"])
  for kind, *words in ("bash", "make", "", 600, ".", None), ("ask", "judge", "str", "Is it right?", {}):
    h = hand(); h.begin(kind, *words, by=h.begin()); h.asks("Which?", "a", "b"); back(h, "went on")
  back(hand(does="waits"), "went on")

@law("aimed()[1:]", "aims()", "q, does_, to = aimed()", "q, (does_, to) = asked_here(), aims()", 'q and draft.text and draft.asked in ("", q.key)', '0', (Input, ', "answer")', ",)"), [' * (does_ in ("words", "answer"))', ' * (draft.asked != q.key)'])
def for_the_one_in_view(hand):
  """Words for the session in view go there, also once the question of another one, never answered, is over."""
  drop = "Drop it?", "yes", "no"
  def over(to="main"): h.ends(one, "no", to=to).enter(); assert not h.of("say"); h.sees("is over")
  h = hand().stands("kid"); one = h.asks(*drop, to="kid", final="All goes"); h.knows(1).key("down").types("Tell kid").ends(one, "no", to="kid").enter(); assert h.of("say")
  h = hand().stands("kid"); one = h.asks(*drop, to="kid", final="All goes", free=True); h.knows(3).key("down").types("yes"); over("kid")
  h = hand(); one = h.asks(*drop, free=True); h.asks("Which name?"); h.rest(3).types("Neither").ends(one, "no").rest(2).enter(); assert not h.of("answer"); h.sees("is over")
  h = hand(); one = h.asks(*drop, free=True); h.rest(3).types("half").press("yes").ends(one, "yes").rest(2).enter(); assert h.of("answer") and h.of("say")
  h = hand(**APP); one = h.asks("Which name?"); h.rest(3).step(["draft", "Neither", 7, 1]).rest().ends(one, "no").enter(); assert not h.of("say")

@law(' or bool(turn.those)', ' or True', 'went.update(dict.fromkeys([*parts][1:], 0)', 'reads(-1 << 9, [*parts][1:]', 'any(hidden[2:])', '"preview" in hidden[2:]', 'rows) != read_to(name', '1', ['[went.pop(name) for name in [*went] if name[:6] == "names " and name != f"names {q.key} {at}"]; ', ' and not state("place").key', ', "reads"', "if me.now - turn.at > 0.5 or not parts.keys() & turn.those: ", " or not parts.keys() & turn.those"], kits=("questions",))
def reads_all(hand):
  """What a card in a low window hides comes by the wheel and a tap. With no room for a reason pgdn opens it."""
  way = lambda n: {"value": f"c{n}", "label": f"c{n}", "weight": 90 - n, "said": f"why{n} " * 60}
  h = hand(high=20); h.asks("Which?", *map(way, range(9))); h.shows(no=["why0"]); h.own["state"]("place").key = "up"; h.key("pagedown").shows(no=["why0"]); h.own["state"]("place").key = ""; h.key("pagedown").shows("why0")
  h = hand(high=20); one = f"names {h.view.talk.id} {h.asks('Which?', *map(way, range(14)))} "; h.rest()
  def at(kind="names"): return next(node[1]["from"] for node in nodes(h.tree, "c") if node[1].get("named", "")[:5] == kind)
  def laid(): h.lays(0, [[f"{one}{n}{end}", tall] for n in (0, 1) for end, tall in (("", 14), (" high", 5))], 0.12)
  def tap(): laid(); h.clicks("reads"); return at()
  assert [tap() for _ in range(5)] == [3, 6, 9, 10, 0]
  laid(); h.wheels("down", "reads"); assert at() == 1
  for to in 1, 10:  # a turn ends with the question, and the next one goes on
    h.rest()
    for _ in range(8): laid(); h.turned([one.replace("names", "asked").strip()], 9)
    assert at() == to, at()
  h.key("down", "up"); assert at() < 0
  h = hand(high=20); both = [f"asked {h.view.talk.id} {h.asks(word * 90, *map(way, range(2)))}" for word in ("one ", "two ")]; h.rest(3)
  turns = lambda: (h.turned(both, 3), at("asked"))[1]
  assert turns() == 2; h.key("tab"); assert turns() == 2, "the second question stood still while the wheel went on"
  h = hand(); h.says("a").asks("Which?", "b"); h.rest(3); h.lies(); h.falls(True); h.wheels("up", "tell card"); assert h.feed["stay"]

@law('+ 1 or', '* 0 or', 'bare(a.code).rfind("say(", t[1], t[5])', 't[5]', '[5]].', '[0]].', 'is_late(a, t))', '0)', 'each[1] == one[1] <', 'one[1] >', 'm["f"]', '0', 'bare_[c.', 'code_[c.', 'or len(code_)', 'or at', "(?:[^{}]|\\{[^{}]*\\})*+", "[^{}]*", "not bare_[m.start():at].strip()", '0', (Work, '"[^\\n]', '"\\Z', '?)?', '?)'), ['t[4] == "yet" or ', "or awaits(a, t)", ' and each[0] in said', r"(?<!\blen\()", ' and t[4] != "yet"', " and not deep_"])
def said_later(hand):
  """Words written before a command and said behind it stand as not said until then, and in the place where they come."""
  h = hand(); text = "All done. The build is fixed and the tests pass, nothing else left to do."
  one = h.replies(f'report = """{text}"""\nawait bash("make")\nsay(report)\n'); h.lies(); two = h.bash("make", one, 2); h.rest(2).shows("Will say", "All done")
  h.ends(two).rest(2).shows(no=["Will say"]); h.in_order("bash(", "All done")
  for work, late in ("await it\nsay(report)", 1), ('say("Now the tests, then the report.")\nawait it\nsay(report)', 1), ("await it\nif 1:\n  say(report)", 1), ("await it\nfor r in [report]: say(r)", 1), ('say(f"It has {len(report)} letters.")\nawait it\nsay(report)', 1), ("if 1: say(report)", 0), ('say(f"So: {report}")', 0):
    h = hand(); one = h.replies(f'report = """{text}"""\n{work}\nawait bash("sleep 60")\n'); h.speaks("So: " + text, by=one, line=3); h.tells().bash("sleep 60", one, 6); h.rest(2); assert (h.page.index("bash(") < h.page.index("All done")) == late and "So: …" not in h.page, h.page
  h = hand(); one = h.begin(); h.grows(one, f'report = """{text}"""\nawait bash("make")\n').bash("make", one, 2); h.rest(2).shows("Will say")
  h = hand(); one = h.replies(f'report = """{text}"""\nsay(f"It has {{size(report)}} letters.")\nawait bash("make")\nsay(report)\n'); h.speaks("It has 9 letters.", by=one, line=2); h.tells().bash("make", one, 3); h.rest(2).shows("All done")
  h = hand().says("Go", "@ada"); one = h.begin(); code = ""
  for more in f'report = """{text * 3}"""\n', "count = 1", "\nsay(report)\n": h.grows(one, more, len(code)); code += more; h.rest(1); assert (h.page + "count = 1").index("All done") > h.page.find("count = 1")
  h.shows("count = 1")
  h = hand().says("Go", "@ada"); one = h.begin(); h.grows(one, f'report = """{text}"""\nsay(\n  report\n)\nawait bash("make")\n').bash("make", one, 5); h.rest(2); h.in_order("All done", "make")
  h = hand().says("Go", "@ada"); one = h.begin(); h.grows(one, f'await bash("make")\nsay("{text}")\n').bash("make", one, 1); h.rest(2); h.in_order("make", "All done")
  for said in 'say("The sum is " + (await it).strip())', 'say(f"The sum is. {await it}")', 'await it\nsay("The sum is " + str(round(total, 2)))', 'await it\nsay(f"The sum is. {", ".join(f"{x}" for x in those)}")':
    h = hand(); h.bash("make", h.replies(said + "\n"), 1); h.rest(2).shows("Will say", "The sum is")
  h = hand(); h.begin("write", "a.py", "x", by=h.replies('await write("a.py", """\nsay("It stands in a file")\n""")\n')); h.rest(2).shows('say("It stands', no=["Will say"])

@law('(w > 24)', '1', '(w > 0)', '1', 'if letters(cells[at]).strip()', '', 'wide[n] > least[n]', '1', (Window, 'below, wide)', 'below)', 'says and', '0 and', '.split(" "))', '.split())'))
def tables_have_room(hand):
  """In a narrow window a column of sentences stands below each row of a table, with its head, so no name is broken in two."""
  for wide in (40, 120):
    h = hand(wide=wide).says("| Package | Left out |\n|---|---|\n| compression | it rejects the route of the server and one more |\n| dotenv | |\n| marked | |", "main").rest(2)
    assert ("Left out" in h.line("Package")) == (wide > 99) and h.page.count("Left out") == 1, h.page
  h = hand(wide=46).says("| Function | Input | Was | Now |\n|---|---|---|---|\n| naturalsize | 999999 | 1000.0 kB | 1.0 MB |\n| metric | 999.9999 | 1000 V | 1.00 kV |\n| ordinal | -1, which is a less common input | -1th | -1st |", "main").rest(2); assert "999999" in h.line("naturalsize"), h.page
  cells = lambda row: [cell[1]["w"] for cell in next(r for r in nodes(h.tree, "r") if row in str(r))[2]]; wide = cells("metric"); assert wide[0] > 12 and sum(wide) < 43, wide
  h = hand(wide=40).says("| Amount | | Notes |\n|---|---|---|\n| 123\u202f456\u202f789\u202f012 | | needs a quick review |", "main").rest(2); assert cells("review")[0] > 16, h.page

@law("by_itself.difference_update(", "list(", "folds.setdefault(name, True)", "0", "files_.keys() - {path}", "0", "files_.keys() - {path}", "1", 'summed(calls_, key_', 'summed(calls_', "*summed(those, a.key)", "*summed(those)", (Work, ' folds ', ' () '))
def names_open(hand):
  """A press on a file that a closed row names opens what that work changed in it, another folds it, and one beside the name opens the row. A small change that stands there by itself folds too."""
  def writes(h, *paths, says="So"):
    one = h.replies("x")
    for path in paths: h.ends(h.begin("write", path, f"new {path}\n" + "same\n" * 9 + f"end {path}\n", ".", "old\n" + "same\n" * 9, by=one), lines=2, gone=1)
    h.done(one)
    if says: h.says(says).rest(2)
  h = hand(); writes(h, "src/a.py", "b.py"); h.sees("Changed a.py +2 −1, b.py", no=["new src"])
  h.press("a.py").shows("src/a.py +2 −1 ▾", "+ new src/a.py", "+ end src/a.py", no=["+ new b.py", "1  x"]).press("b.py", 0).shows("+ new src/a.py", "+ new b.py").press("a.py").shows("+ new b.py", no=["+ new src/a.py"]).press("Changed").shows("1  x")
  h = hand(); writes(h, "src/a.py"); once = h.shows("+ new src/a.py").page.count("src/a.py"); h.press("a.py").shows(no=["+ new", "1  x"]).press("a.py").shows("+ new src/a.py", no=["1  x"]); assert h.page.count("src/a.py") == once
  h = hand(); writes(h, "c.py", says=""); writes(h, "d.py"); h.press("c.py").shows("+ new c.py", no=["1  x", "+ new d.py"])
  h = hand(); one = h.replies("x"); h.ends(h.begin("write", "g.py", ("long " * 20 + "\n") * 6, ".", "", by=one), lines=6).done(one).shows("+ long").step(["size", 44, 40]).shows(no=["+ long"]).press("g.py").shows("+ long")  # too narrow for it to stand there by itself

@law('string="#a5d6ff"', 'string="#a5d6fe"', 'string="#0a3069"', 'string="#0a306a"')
def default_was_chosen(h):
  """No default colors go in that were never laid beside the theme that its person uses."""
  mark = hashlib.sha256(json.dumps([h.inks(None, dark) for dark in (True, False)]).encode()).hexdigest()[:8]
  assert f"- `{mark}`: " in (ROOT / "docs/site/DESIGN.md").read_text(), f"docs/site/DESIGN.md has no verdict on the colors {mark}: lay them beside that theme first"

@law('[^\\n]+", lambda', '[^\\n]", lambda', [" if len(code_) < 200_000 else None", 'said.startswith(s["name"], 1) and '])
def long_program(hand):
  """A program of a million letters, which a model wrote as it repeated itself, ended each window that opened on it: each frame read it letter by letter, a hundred times. So did an @name among 1,300 sessions."""
  for code in 'say("""' + "**\u200b" * 40_000, "x = 1; " * 40_000, 'print(await bash("a"))\n' * 40 + ("# " + "*" * 300 + "\n") * 900:
    h = hand(); calls = 0
    for n in range(1300): h.stands(f"s{n}", name=f"back{n}", does="ended")
    one = h.knows(1).types("@back7 ").begin()
    def counts(f, kind, _): nonlocal calls; calls += kind == "call" and 1 + sum(len(x) for x in f.f_locals.values() if isinstance(x, str)) // 500  # a pattern reads letters with no call
    for act in lambda: h.writes(one, code), lambda: h.types("a"), lambda: h.done(one), lambda: h.key("ctrl+o"):
      calls = 0; sys.setprofile(counts)
      try: act()
      finally: sys.setprofile(None)
      assert calls < 100_000, f"{calls} calls for one act"

if __name__ == "__main__": prove()

