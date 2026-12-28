"""hands: what a key, a press or a word of a person does in the window: the widgets alone in front of a small daemon, with no session or build.

uv run -q --no-project -p 3.14 python -B check/hands.py [--once] [LAW ..]    --once plays no planted fault, and says which one lost its place

A law acts as he does, `h.key("ctrl+p")`, `h.types("go")`, `h.press("Send")` for a text that he sees, and looks at `h.page`, `h.draft` and `h.said`. What `h.gives` holds is asked once and kept for its time: after a change of it `h.rests(70)`. With each
fault that stands over it, as `@law((FILE, old, new))`, it is red. A story says that the whole furb does a thing, and a law that a key at a wrong moment does no harm. A kit outside plays its own by `hands.prove(LAWS)` in its check.py."""
import ast, builtins, dis, functools, itertools, json, os, pathlib, re, sys, time, tomllib, traceback, types

ROOT = pathlib.Path(os.environ.get("STILL") or pathlib.Path(__file__).resolve().parents[1])
WIDGETS = "crates/furb-client/widgets"
INPUT, VIEWS, PARTS, WINDOW, WORK, SIDE, NEWS, STOPS, RESTS = (f"{WIDGETS}/{name}.py" for name in ("input", "views", "widgets", "window", "work", "side", "news", "stops", "rests"))
CHOOSE, CONTEXT, WAYS, TIPS, APP, IMAGES = "kits/choose/window.py", f"{WIDGETS}/context.py", f"{WIDGETS}/ways.py", f"{WIDGETS}/tips.py", f"{WIDGETS}/parts.py", "kits/images/window.py"
LAWS, compiles = [], builtins.compile
def drawing(): return [*sorted((ROOT / WIDGETS).glob("*.py")), *sorted(ROOT.glob("kits/*/window.py"))]  # each file that draws
kept = functools.lru_cache(None)(compiles)  # each hand reads the same texts, but for the one that a fault changed
builtins.compile = lambda text, name, mode="exec", *x, **more: (kept if isinstance(text, str) and not x and not more else compiles)(text, name, mode, *x, **more)

def law(*faults, kits=()):
  """A law with the faults that it has to see, but for those that a day of check/stories.toml sees, and the kits that are on in it: those of the tree by name, any other by its folder."""
  def put(f): LAWS.append((f, faults, kits)); return f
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
  """Each text of a tree of widgets, or each node of these kinds."""
  own = [node] if isinstance(node, list) and len(node) > 1 and node[0] in [*of] and isinstance(node[1], dict) else []
  return own if own and node[0] == "t" else own + [x for one in (node if isinstance(node, list) else node.values() if isinstance(node, dict) else ()) for x in nodes(one, of)]

class Hand:
  """A window on one session, `main`, whose clock moves with each step. It is its daemon too, which keeps rows, notes and questions, and answers each line at once, or not while `deaf`."""
  deaf, first = False, None  # first: the first page that it drew
  def __init__(self, change=(), kits=(), notes=None, waits=(), wide=120, high=40, opens={}, **stands):
    self.change, self.now, self.n, self.row, self.tree, self.said, self.did, self.faults = change, 1.8e9, 0, 0, None, [], [], []
    self.notes, self.rows, self.sessions, self.gives, self.settings = {} if notes is None else notes, {}, {}, {}, []
    self.gives["models"] = [{"name": name, "kit": "furb", "efforts": levels, "window": 200000, "version": "", "by": "ada", "why": ""} for name, levels in (("opus", ["low", "medium", "high", "max"]), ("swift", ["low", "high"]), ("tiny", []))]
    self.stands("main", **stands)
    sys.modules["_furb"] = types.SimpleNamespace(library=lambda name: b"")
    self.kernel = sys.modules["kernel"] = types.ModuleType("kernel")
    exec(compile(self.text(f"{WIDGETS}/kernel.py"), "kernel", "exec"), vars(self.kernel))
    names = sorted((one.name for one in (ROOT / WIDGETS).glob("*.py") if one.name != "kernel.py"), key=lambda name: (name != "window.py", name != "widgets.py", name))
    self.kernel.begin("".join(f"\f{name}\n{self.text(f'{WIDGETS}/{name}')}\n" for name in names))
    self.furb = self.kernel.furb
    self.own = next(space for kit, _, _, f, _ in self.furb.made if kit == "furb" and "laid_out" in (space := getattr(f, "__globals__", {})))
    self.step(["open", {"id": f"w{id(self):x}", "session": "", "at": None, "folder": "/home/ada/room", "width": wide, "height": high, "cell": [10, 20], "waits": [*waits], **opens}])
    self.links({"kits": [self.kit(pathlib.Path(kit).name.removeprefix("furb-"), self.text(f"{at}/window.py"), settings={name: one["default"] for name, one in tomllib.loads(self.text(f"{at}/kit.toml")).get("settings", {}).items() if "default" in one}) for kit in kits for at in [kit if "/" in str(kit) else f"kits/{kit}"]]})
    self.rests()
  @staticmethod
  def kit(name, window="", **more): return {"name": name, "title": name.capitalize(), "about": "A kit", "on": True, "window": window, "settings": {}, "folder": ""} | more
  def links(self, *told):
    """The link stands, for the first time or again. A kit of a law comes by brings(): a door that a law opens by own["draws"] is heard by nobody."""
    self.deaf = False
    self.step(["linked"], *(["told", one] for one in ({"hello": {"you": "@ada", "owner": True, "build": "b", "root": "/furb", "home": "/home/ada", "now": self.now, "zone": 0}}, {"notes": self.notes}, {"people": [{"name": "@ada", "may": "command", "here": True, "faces": 1, "gone": 0}]}, *told)))
  def brings(self, **kits):
    """Kits of a law, each by its code."""
    self.links({"kits": [self.kit(*each) for each in kits.items()]}); self.rests()
  def text(self, path):
    text = (ROOT / path).read_text()
    for old, new in [(old, new) for file, old, new in self.change if file == path]:
      if text.count(old) != 1: raise LookupError(f"the place of a planted fault stands {text.count(old)} times in {path}: {old}")  # no AssertionError, which would say that a law saw it
      text = text.replace(old, new)
    return text
  def step(self, *events, far=0.12):
    """Give events to the widgets, and to them what the daemon answers."""
    while True:
      self.now, self.n = self.now + far, self.n + 1
      made = json.loads(self.kernel.step(json.dumps([self.now, self.n, events])))
      self.tree = made["page"] or self.tree
      self.first = self.first or made["page"]
      self.faults += [said for said, *_ in self.furb.notices if " failed: " in said and " of bad " not in said and said not in self.faults]
      assert not self.faults, self.faults
      events, far = [["told", one] for kind, one, more in made["calls"] for one in (self.hears(one) if kind == "send" and not self.deaf else self.did.append([kind, one, more]) or ())], 0.01
      if not events: return
  # What he does.
  def key(self, *names):
    for name in names: self.step(["key", name])
  def types(self, said):
    for sign in said: self.step(["type", sign])
  def sends(self, said): self.types(said); self.key("enter")
  def finds(self, said, n=0, look=False):
    """The word of the press where a text stands on the page, in its nth place, or its look."""
    those = [piece[1 + look] for row in drawn(self.tree) for at in [("".join(one[0] for one in row)).find(said)] if at >= 0 for piece in [next(one for k, one in enumerate(row) if sum(len(x[0]) for x in row[:k + 1]) > at)]]
    assert len(those) > n, f"{said!r} stands nowhere:\n{self.page}"
    return those[n]
  def sees(self, *words, no=()):
    """The page has each of these words, and none of those."""
    page = self.page; wrong = [w for w in words if w not in page] + [w for w in no if w in page]; assert not wrong, f"{wrong}\n{page}"
  def shows(self, *words, no=()): self.rests(); self.sees(*words, no=no)
  def goes(self, name):
    """He goes to a session, a new one too."""
    if name not in self.sessions: self.stands(name); self.state(name)
    self.own["goes_to"](name); self.rests()
  def clicks(self, on, since=1): self.step(["click", on, 1, 1, since])
  def press(self, said, n=0): self.clicks(self.finds(said, n))
  def rests(self, far=1.0): self.step(far=far / 2); self.step(far=far / 2)
  def lies(self, turns=1):
    """The painter says how tall each part of the talk is, where each text has a row of its own: the rows that he then sees."""
    rows = lambda node: "\n".join("".join(one[0] for one in row) for row in drawn(node)).split("\n")
    for _ in range(turns):
      _, o, made = talk = nodes(self.tree, "f")[0]; at = [key for key, _ in made].index(o["first"]) if o["first"] else 0
      below = max(0, len(rows(["f", o, made[at:]])) - 34) if o["first"] else o["skip"]
      self.laid = {key: len(rows(node)) for key, node in [*made, *o["far"], *((one[1]["named"], one) for one in nodes(talk, "c") if "named" in one[1])]}
      self.step(["laid", [*self.laid.items()], below, [0], 0, 34], far=1)
    return rows(talk)[:-below or None][-34:]
  @property
  def page(self):
    """The page as text, where no row wraps: a law on a height asks h.own["tall"](node, columns). What no act of his brought, as a rest of the pointer, is drawn five times a second at most: h.rests() stands before it."""
    return "\n".join("".join(one[0] for one in row).rstrip() for row in drawn(self.tree)).replace("\u00a0", " ")
  @property
  def feed(self): return nodes(self.tree, "f")[0][1]
  @property
  def foot(self): return self.page.rstrip().rpartition("\n")[2]
  def lit(self):
    """The press of the row that is lit, since he leapt to it."""
    return next((node[1].get("on") for node in nodes(self.tree, "tcr") if node[1].get("fill") == "mark"), None)
  @property
  def draft(self): return self.own["whole"]()
  # What the daemon knows.
  def stands(self, name, **words):
    self.sessions[name] = {"id": name, "name": name, "project": "p", "folder": "/home/ada/room", "top": "/home/ada/room", "by": "@ada", "does": "rests", "why": "", "since": self.now, "began": self.now, "born": self.now, "last": self.now, "first": "", "said": None, "question": "", "model": "opus/high", "used": 1000, "cached": 0,
      "window": 200000, "cost": 0.0, "cwd": "/home/ada/room", "runs": [], "asks": [], "owes": [], "held": [], "clock": None, "commands": [], "row": 0, "read": 1 << 30, "unread": [], "cuts": []} | words
  def knows(self, far=0): self.step(["told", {"sessions": [self.brief(name) for name in self.sessions]}]); far and self.rests(far)
  def brief(self, name): return {k: v for k, v in self.sessions[name].items() if k not in ("cwd", "runs", "asks", "owes", "held", "clock", "commands", "row", "read", "unread", "cuts")}
  def state(self, name="main", **words):
    """How a session stands from now on."""
    if "asks" in words: words["question"] = "".join(q["text"] for q in words["asks"][:1])
    self.sessions[name].update(words, row=self.row)
    self.step(["told", {"state": self.sessions[name]}], ["told", {"sessions": [self.brief(name)]}])
  def makes(self, did, to="main", **words):
    """A row of the past of a session, and its number."""
    self.row += 1
    self.rows.setdefault(to, []).append({"row": self.row, "at": self.now, "cause": self.row, "key": "", "left": 0, "did": did, **{k: v.replace("#", str(self.row)) if k == "name" else v for k, v in words.items()}})
    return self.row
  def tells(self, to="main", last=1): self.step(["told", {"rows": {"in": to, "rows": self.rows[to][-last:]}}])
  def begins(self, kind, *words, by="", line=1, to="main", text=""):
    """A program or a call that runs from now on: its name."""
    row = self.makes("call", to, name=f"{kind}#", kind=kind, by=by, line=line if by else None, words=[*words])
    self.tells(to)
    self.state(to, does="works", since=self.now, began=self.now if self.sessions[to]["does"] == "rests" else self.sessions[to]["began"], runs=[*self.sessions[to]["runs"], {"name": f"{kind}{row}", "by": by, "since": self.now, "line": line, "text": text or str([*words, ""][0])[:200], "to": "", "limit": None, "usual": None, "stuck": None}])
    return f"{kind}{row}"
  def ends(self, one, value=None, to="main", **words):
    self.makes("ended", to, **{"name": one, "error": "", "value": value, "code": None, "fails": bool(words.get("error")), "stopped": "", "lines": len(value.split("\n")) if one[:4] == "bash" and isinstance(value, str) else 0, "gone": 0, "who": "", **words})
    self.tells(to)
    left = [run for run in self.sessions[to]["runs"] if run["name"] != one]
    self.state(to, runs=left, **({"does": "works"} if left else {"does": "rests", "since": self.now}), asks=[ask for ask in self.sessions[to]["asks"] if ask["name"] != one])
  def done(self, one, *value, **words): self.ends(one, *value, **words); self.rests()
  def bash(self, command, by, line=1): return self.begins("bash", command, "", 600, ".", None, by=by, line=line)
  def changes(self, path):
    one = self.begins("reply"); self.writes(one, f"await write({path!r}, '1')"); two = self.begins("write", path, "1", by=one); self.ends(two, lines=1); self.ends(one)
  def writes(self, one, code, to="main"): self.makes("wrote", to, name=one, text=code); self.tells(to)
  def grows(self, name, more, at=0): self.step(["told", {"grows": {"in": "main", "name": name, "from": at, "text": more}}]); self.rests()
  def replies(self, code):
    one = self.begins("reply"); self.writes(one, code); return one
  def speaks(self, text, to="main", by="", line=1): return self.makes("call", to, name="say#", kind="say", by=by, line=line if by else None, words=["", "", text])
  def says(self, text, who="main", to="main"):
    if who[0] == "@": self.makes("said", to, who=who, about="", text=text, ask="")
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
    """What the daemon answers to a line of the window."""
    do, key, name = line["do"], line["key"], line.get("in") or "main"
    given = lambda value: [{"given": {"key": key, "value": value}}]
    if do in ("say", "answer", "run", "ask", "set", "back", "begin", "end", "remove", "name", "restart"): self.said.append({k: v for k, v in line.items() if k != "key"})
    match do:
      case "sessions": return given([self.brief(one) for one in self.sessions])
      case "open":
        rows = [row for row in self.rows.get(name, []) if row["row"] > (line["after"] or 0)]
        few = rows if line["after"] else rows[-line["most"]:]
        return [{"state": self.sessions[name]}, {"rows": {"in": name, "rows": few, "first": len(few) == len(rows)}}, *given(None)]
      case "note": self.notes[line["name"]] = line["value"]; return [{"kept": {"key": key, "row": 0}}]
      case "settings": return given({"in": name, "keys": self.settings, "wrong": []})
      case "say":
        self.rows.setdefault(name, []).append({"row": (row := self.row + 1), "at": self.now, "cause": row, "key": key, "left": 0, "did": "said", "who": "@ada", "to": "", "about": "", "text": line["text"], "ask": ""})
        self.row, own = row, self.sessions[name]
        if own["does"] == "rests": own |= {"does": "works", "since": self.now, "began": self.now}
        return [{"rows": {"in": name, "rows": self.rows[name][-1:]}}, {"state": own | {"row": row}}, {"kept": {"key": key, "row": row}}]
      case "answer":
        own = self.sessions[name]; own["asks"] = left = [ask for ask in own["asks"] if ask["name"] != line["name"]]
        if not left: own |= {"question": "", "does": "works" if own["runs"] else "rests", "since": self.now}
        self.makes("ended", name, name=line["name"], error=line.get("refused", ""), value=line.get("value"), code=None, fails="refused" in line, lines=0, gone=0, who="@ada")
        return [{"rows": {"in": name, "rows": self.rows[name][-1:]}}, {"state": self.sessions[name] | {"row": self.row}}, {"kept": {"key": key, "row": self.row}}]
      case "run" | "back" | "name" | "end": self.row += 1; return [{"kept": {"key": key, "row": self.row}}]
      case "set":
        self.settings = [k | ({"value": k["default"], "file": None} if line["value"] is None else {"value": line["value"], "file": ["/home/ada/.furb/furb.toml", 1]}) if k["key"] == line["name"] else k for k in self.settings]
        return given(None)
      case "past":
        rows = [row for row in self.rows.get(name, []) if row["row"] < line["before"]]
        return given({"in": name, "rows": rows[-line["most"]:], "first": len(rows) <= line["most"]})
      case "look": return given(self.gives.get(f"{line['kit']} {line['name']}"))
      case "context": return given([one for n, one in enumerate(self.gives.get(f"{do} {line['upto']}" if line.get("upto") else do, [])) if line.get("part") in (None, n)])
      case _: return given(self.gives.get(do, [] if do in ("sent", "paths", "models") else None))
  def of(self, do): return [line for line in self.said if line["do"] == do]
  def asked(self, what): return [one for kind, one, _ in self.did if kind == what]
  def parts(self):
    """What an app holds by now, of all the parts that came."""
    all_ = {}
    for one in self.asked("act"): all_ |= one.get("parts", {}) if isinstance(one, dict) else {}
    return {key: said for key, said in all_.items() if said is not None}
  def line(self, word): return next((r for r in self.page.split("\n") if word in r), "")
  def gave(self, do): return self.of(do)[-1]["value"]

def fault(f, kits, change=()):
  try: f(lambda **how: Hand(change, kits, **how))
  except Exception as why:
    if type(why) is LookupError: raise  # a planted fault that lost its place
    at = [one for one in traceback.extract_tb(why.__traceback__) if one.name == f.__name__][-1]
    return f"{pathlib.Path(at.filename).name}:{at.lineno}: {'' if isinstance(why, AssertionError) else type(why).__name__ + ' '}{str(why) or 'it does not hold'}"

def twice():
  """Each name that two files of the widgets define or one defines twice, and each press that two files name, of kits too: in one space the later one wins."""
  at, defs = {}, set()
  for file in sorted((ROOT / WIDGETS).glob("*.py")):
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
def unknown():
  """The names that a file of a window reads and nobody gives it: window.py sees its own alone, a kit those of window.py, the other files of furb all. Such a line fails only once it is drawn."""
  codes = lambda code: [code, *[inner for one in code.co_consts if isinstance(one, types.CodeType) for inner in codes(one)]]
  names = lambda file, *ways: {(one.argval, line) for code in codes(compile(file.read_text(), str(file), "exec")) for line, one in lined(code) if one.opname in ways}
  def lined(code):
    line = 0
    for one in dis.get_instructions(code): line = one.positions.lineno or line; yield line, one
  own = {file: {name for name, _ in names(file, "STORE_NAME", "STORE_GLOBAL")} for file in drawing() if file.name != "kernel.py"}
  first, all_ = own[ROOT / WINDOW], set().union(*(those for file, those in own.items() if file.parent.name == "widgets"))
  return sorted(f"{name} at {file.relative_to(ROOT)}:{line}" for file, those in own.items() for name, line in names(file, "LOAD_NAME", "LOAD_GLOBAL") if name not in (those if file == ROOT / WINDOW else all_ if file.parent.name == "widgets" else first | those) and not hasattr(builtins, name) and name[:2] != "__" and (name, file.name) != ("settings", "window.py"))  # each kit has its own settings

def prove(laws=LAWS):
  """Plays these laws, or those that the command names, and says of each one that broke what stood there."""
  asked, begun, bad, once = [one for one in sys.argv[1:] if one[0] != "-"], time.monotonic(), 0, "--once" in sys.argv
  if both := twice(): sys.exit(f"RED one name for two things: {', '.join(both)}. Whoever calls it gets the later one")
  if at := early(): sys.exit(f"RED what is not there is read all the same at {', '.join(at)}. Write [..] if x else [], in place of [..x[0]..] * bool(x)")
  if lost := unknown(): sys.exit(f"RED nobody gives these names to the file that reads them: {', '.join(lost)}")
  if not (those := [one for one in laws if not asked or one[0].__name__ in asked]): sys.exit(f"no law has the name {asked}: {', '.join(one[0].__name__ for one in laws)}")
  for f, faults, kits in those:
    why = fault(f, kits)
    blind = [] if why else [one for one in faults if (one[1] not in (ROOT / one[0]).read_text() if once else not fault(f, kits, [one]))]
    if why or blind or not faults: bad += 1; print(f"RED {f.__name__} | {f.__doc__}\n{why}" if why else f"BLIND {f.__name__}: it does not see {blind or 'any fault, since none is planted'}")
  print(f"{len(those)} laws of the hand, {'whose faults still have their place' if once else 'each with its planted faults'}, {bad} red, in {time.monotonic() - begun:.1f} s")
  sys.exit(bool(bad))

# What he writes.

@law((INPUT, 'draft.text or fills(said)', 'pass'))
def refused(hand):
  """An answer that the session refuses comes back into the input, and never over what he writes by then."""
  h = hand(); h.asks("Which name?"); h.rests()
  h.hears = lambda line, hears=h.hears: [{"refused": {"key": line["key"], "why": "somebody answered first"}}] if line["do"] == "answer" else hears(line)
  h.sends("Lantern")
  assert h.draft == "Lantern" and "somebody answered first" in h.page, (h.draft, h.page)

@law((INPUT, 'own_words(q, len(those), gives(q) == "words")', "own_words(q, len(those))"), (INPUT, 'fill="mark" if n == at else "fill"', 'fill="mark" if n == at else ""'))
def enter_gives(hand):
  """While a question waits the card, the input and the foot say alike what enter does: what he began before it is a message, an answer that he lights is given while his draft stays, and what he writes after it are his own words."""
  h = hand(); two = [{"value": one, "label": one, "said": f"It is {one}"} for one in ("red", "blue")]
  h.types("half"); one = h.asks("Which one?", *two, free=True); h.rests()
  h.sees("the question stays open", no=["Submit"]); assert "send" in h.foot and not h.lit(), h.page
  h.press("blue"); h.sees("with “blue”, your message stays here", "Submit"); assert h.lit() == f"answer main {one} 2" and "answer" in h.foot, h.page
  h.types("x"); h.sees("the question stays open"); assert not h.lit(), h.page
  h.key("backspace", "enter"); assert h.gave("answer") == "blue" and h.draft == "half" and not h.of("say"), h.said
  h.key("ctrl+c"); one = h.asks("And now?", *two, free=True); h.rests(); assert h.lit() == f"answer main {one} 1", h.page
  assert all(node[1].get("fill") for node in nodes(h.tree, "tcr") if str(node[1].get("on")).split(" ")[0] in ("answer", "ownwords")), h.tree  # the whole row takes the press
  h.types("neither"); h.sees("Your own answer", "Submit"); assert h.lit() == f"ownwords main {one}", h.page
  h.key("enter"); assert h.gave("answer") == "neither", h.said

@law((INPUT, "[*first * (not q), *own_", "[*first, *own_"), (INPUT, "column(hints(shown_, stands_), hints(", 'column(hints(shown_, [("  ", "")]), hints('))
def keys_in_order(hand):
  """Below a question the key that stops the work is the last one, before he writes and after, and both rows of keys begin at one column."""
  h = hand(wide=70, high=55); h.begins("reply"); h.asks("Which one?", "Postgres", "SQLite", free=True); h.rests()
  for said in ("", "neither of them"):
    h.types(said); rows = h.page.split("\n")[-2:]; keys_ = " ".join(rows)
    assert keys_.find("answer") < keys_.find("stop"), rows
    if said: assert all(len(row) - len(row.lstrip()) == 2 for row in rows), rows

@law((PARTS, 'plate(column(*told_), "fill", soft=False)', "column(*told_)"), (PARTS, "sight.over = None if middle_ else told_", "sight.over = None"), (INPUT, '" " * bool(draft.text[:draft.caret][-1:].strip()) + sign_', "sign_"))
def for_whom(hand):
  """A press on whom his words go to lists the others first, and keeps what he wrote. With nobody else it says so, and writes nothing."""
  h = hand(); h.gives["paths"] = ["src/", "a.py"]; h.says("Hi"); h.clicks("others"); h.sees("Nobody else is here yet"); assert not h.draft, h.page
  assert re.search(r'"lift": true.{0,150}"fill": "fill".{0,300}Nobody else', json.dumps(h.tree)), "it stands on no ground of its own"
  assert "Nobody else" in json.dumps(h.feed.get("clear")), "the page does not give way to it"
  h.stands("judge"); h.knows(); h.types("look at it"); h.clicks("others"); h.rests(); assert 0 < h.page.find("◇ judge") < h.page.find("src/"), h.page
  h.key("enter"); assert h.draft == "@judge look at it", h.draft
  h.key("end"); h.press("@ files"); h.rests(); assert h.draft == "@judge look at it @" and "src/" in h.page, (h.draft, h.page)

@law((WORK, r"(?!\d[\d,.]* total\Z)", ""))
def names_all_work(hand):
  """The sum of a wc is no result of what the row names."""
  h = hand(); one = h.replies("await bash('make')\nawait bash('wc -c docs/*')")
  for n, said in enumerate(("make", "wc -c docs/*"), 1): h.ends(h.begins("bash", said, by=one, line=n), "128533 total")
  h.ends(one); h.shows("Ran make", no=["128533"])

@law((PARTS, 'paged(show("asks in a row", questions()[0])) if questions() else ""', '""'), (INPUT, '  keys.on = ""\n  takes_keys(key_)', "  pass"))
def in_a_row(hand):
  """While a list has the page a question is one row over it, and a press there brings its card."""
  h = hand(); h.asks("Which one?", "Postgres", "SQLite"); h.rests(); h.furb.show_view("Context"); h.rests()
  h.sees("Which one?", no=["SQLite"])
  h.press("Which one?"); h.shows("SQLite")

@law(("crates/furb-client/widgets/widgets.py", '(s.get("does") == "halted")', "0"), ("crates/furb-client/widgets/widgets.py", "else me.why * (", "else me.why * 0 * ("), ("crates/furb-client/widgets/widgets.py", '"" if halts() else show(', "show("))
def says_why(hand):
  """A session that does not open and a daemon that refuses his home say why whole, with what he can do at the end, and nothing claims to load."""
  h = hand(); why = "Another furb made this, with the version 99, and this one knows 101 alone. Nothing was changed. To begin anew move `index` out of ~/h"
  h.state(does="halted", why=why); h.shows("out of ~/h", no=["What shall we do"])
  h = hand(); h.furb.view.talk.come = False; h.step(["lost", why]); h.deaf = True; h.rests(3); h.sees("out of ~/h", no=["Loading"])

@law((WINDOW, "if do_ in SPEAKS and me.dirty: keeps_state()", "if 0: pass"), (INPUT, 'if other_["turn"] <= draft.turn: return', "pass"), (INPUT, "said_ * (not draft.text.startswith(said_))", "said_ or draft.beside"), (INPUT, 'dict.__setitem__(draft, "beside", said_', 'draft.__setitem__("beside", said_'), (INPUT, "if me.notes[at] is there: ", ""))
def elsewhere(hand):
  """A draft that stands in two windows goes on in both, and is over in both before the words arrive that it became, or once he deleted it. What he wrote in one alone, or with no link, stays there."""
  same = lambda notes: json.loads(json.dumps(notes))
  tells = lambda notes, *to: [one.step(["told", {"notes": same(notes)}]) for one in to]
  h, o = hand(), hand(); h.types("one plan"); h.rests(); was = same(h.notes); tells(was, o)
  n = hand(notes=same(was)); assert (n.draft, o.draft) == ("one plan", "")
  n.types(", and more"); n.rests(); tells(n.notes, h); tells(was, h); assert h.draft == "one plan, and more", h.draft
  h.types("!"); h.key("enter"); tells(h.notes, n, o); o.key("up"); assert (n.draft, o.draft) == ("", "one plan, and more!"), (n.draft, o.draft)
  n.rests(); n.types("my own"); n.rests(); was = same(n.notes); h.types("another"); h.rests(); tells(h.notes, n); n.rests(); assert n.draft == "my own" and n.notes == was
  n.key("up"); assert n.draft == "another", n.draft
  n = hand(notes=same(h.notes)); n.types("??"); n.rests(); h.deaf = True; h.types("!"); h.rests(); tells(n.notes, h); assert h.draft == "another!"

@law((INPUT, "if why and whole() == said: draft.asked", "if 0: draft.asked"))
def late(hand):
  """What he wrote to a question that somebody else answered first goes nowhere until he says so once more."""
  h = hand(); one = h.asks("Ship it?", kind="yes"); h.rests(); h.types("yes"); h.ends(one, False)
  h.key("enter"); assert not h.said and h.draft == "yes" and "is over" in h.page, (h.said, h.page)
  h.key("enter"); assert h.of("say")[-1]["text"] == "yes", h.said
  one = h.asks("Ship it?", kind="yes"); h.rests()
  h.hears = lambda line, hears=h.hears: h.ends(one, False) or [{"refused": {"key": line["key"], "why": "it is over"}}] if line["do"] == "answer" else hears(line)
  h.sends("yes"); h.key("enter"); assert len(h.of("say")) == 1, h.said

@law((INPUT, 'if why: notice(f"The newest furb', 'if 0: notice(f"The newest furb'), (INPUT, 'do("anew", True)', 'do("anew")'), (RESTS, "me.began) + 30)", "me.began))"), (RESTS, "(me.touched", "(me.near"), (RESTS, "found() or on_card()", "found()"), (RESTS, "or me.marks or", "or"), (RESTS, "me.newer != me.tries and", ""), (INPUT, "if me.tries and is_used()", "if 0"), (WINDOW, '"wheel", "draft",', '"wheel",'))
def stays(hand):
  """A window takes the newest furb once that has drawn a page, else it stays with his draft and says why: by itself after half a minute in which he let it be with nothing open, and none twice."""
  h = hand(); h.types("a long plan"); h.key("f7"); goes = lambda: h.asked("anew")
  h.step(["ended", "anew", "dyld: Library not loaded"]); assert goes() == [True] and "dyld" in h.page and h.draft == "a long plan", (goes(), h.page)
  h.key("f7"); h.step(["ended", "anew", ""]); assert goes() == [True, True, None], goes()
  h = hand(); h.step(["told", {"newer": "b"}]); h.asks("Which one?", "red", "blue"); h.rests(60); assert not goes(), goes()
  h.key("ctrl+c"); h.types("a plan"); h.rests(20); h.step(["marked", [["a row", False, 0, 0]]]); h.rests(60); assert not goes(), goes()
  h.key("left"); h.furb.me.near = 2e9; h.rests(31); assert goes() == [True], goes()
  h.types("x"); h.step(["ended", "anew", ""]); h.rests(20); assert goes() == [True], goes()
  h.rests(11); h.step(["ended", "anew", "torn"]); h.rests(60); assert goes() == [True, True] and h.draft == "a plaxn", (goes(), h.draft)
  h.step(["told", {"newer": "c"}]); h.rests(); h.step(["ended", "anew", ""]); assert goes() == [True, True, True, None] and h.of("restart"), goes()
  h = hand(opens={"parts": True}); h.step(["told", {"newer": "b"}])
  for n in range(40): h.step(["draft", "a" * n, n, n + 1]); h.rests(1)
  assert not goes(), goes()  # what he types in an app is his hand too

@law((WINDOW, "if not_yet(): return", "if 0: return"), (WINDOW, 'held=me.now + 0.6 if', "held=0.0 if"), (WINDOW, 'kind == "marked", 0.0, [', 'kind == "marked", me.held, ['))
def one_page(hand):
  """A window that begins on a session draws no page before that one is there, so what stood on the terminal stays. It waits 0.6 s at most, and never once he types."""
  h = hand(opens={"session": "main"}); assert "What shall we do" in str(h.first), h.first
  def begins(): h.furb.me.drawn, h.furb.me.held, h.furb.view.talk.come, h.tree = 0.0, h.now + 0.6, False, None; h.step(far=0.1); assert not h.tree, h.page
  begins(); h.step(far=0.6); assert h.tree
  begins(); h.types("a"); assert h.tree

@law((WORK, "return bool(full) and len(", "return bool(full) or len("), (PARTS, 'base="dim" * bool(s.quiet)', 'base=""'), (WORK, "waits_, said_ = never_sure(a, t)", "waits_, said_ = True"), (WORK, "bool(texts_) and", "0 and"), (WINDOW, 'if not state("place").key: me.laid', "if 0: me.laid"))
def comes(hand):
  """A long text that a program builds and says afterwards comes as the words that it is, quietly, and as the answer once its say() stands there. Where he saw but half of it the page begins with it still. A file of code comes as code."""
  h = hand(); h.sends("Go"); one = h.begins("reply"); text = "# A cart\nA picture helps **a person** see that this is the right thing, and\nthen he reads `price` and all that stands beside it in the row.\n"
  code = 'essay = """' + text; h.grows(one, code); h.lies()
  h.sees("helps a person see"); assert not any(sign in h.page for sign in ("**", "essay", "Writing code")) and "dim" in h.finds("helps", look=True), h.page
  h.grows(one, code + '"""\nsay(essay)'); h.sees(no=["say(", "Not said yet"]); assert "dim" not in h.finds("helps", look=True), h.page
  h.writes(one, code + '"""\nsay(essay)'); h.speaks(text, by=one, line=5); h.tells(); h.done(one)
  h.sees(no=["Computed"]); assert h.feed["first"] and h.page.count("helps") == 1, h.page
  two = h.begins("reply"); h.grows(two, 'page = """def area(x):\n  return cost(x) + 1\n\nclass Row:\n  high = area(3)\n  wide = area(high)\n"""\n'); h.sees("Writing code", "return cost(x)")
  h = hand(); h.speaks("Blue", by=h.replies('make()\nsay("Blue")'), line=2); h.tells(); assert h.page.index("make") < h.page.index("Blue"), h.page

@law((WORK, "FROM_ROOT.sub(lambda m: tailed(m[0], 26), ", "str("), (WINDOW, 'kept[max(0, kept.find("/", 0, -1)):]', "kept"), (WORK, 'elif some[0].kind == "look"', "elif 0"), (WORK, "or re.search(rf", "or 0 and re.search(rf"), (WORK, 're.sub(r"\\[\\d[\\d;:]*m(?!\\])", "", plain(said))', "plain(said)"))
def in_words(hand):
  """The row of finished work says what was done in the words of a person: no shell, no command of a kit for itself and no failure where a pipe had enough."""
  def did(kind, program_, *words, **ended):
    h = hand(); one = h.replies(program_)
    h.ends(h.begins(kind, *words, by=one), **ended); h.done(one); return h.page
  runs = lambda said, **ended: did("bash", "r = await bash(..)", said, "", 600, ".", None, **ended)
  for said, value, code, has, lacks in (
    ("make", "[1;31m1 failed[0m, 11 passed", 1, "1 failed, 11 passed", ("[0m",)),
    ("cat /opt/shop/archive/2024/notes.md", "", None, "cat …/archive/2024/notes.md", ()),
    ("ls; cat docs", "docs\ncat: docs: Is a directory\nerrors.py", 1, "exit 1: cat: docs: Is a", ())):
    page = runs(said, value=value, code=code); assert has in page and not any(one in page for one in lacks), page
  h = hand(); one = h.replies("t = await read('b.md')\nawait write('a.md', t)")
  h.ends(h.begins("read", "b.md", ".", by=one), value="x"); h.ends(h.begins("write", "a.md", "x", ".", "", by=one, line=2), value="x", lines=1); h.done(one)
  h.sees("Changed a.md"); assert h.page.index("a.md") < h.page.index("b.md"), h.page
  h = hand(); one = h.replies("await skill('tone')")
  for name in "ab": h.ends(h.begins("look", "skills", "text", [name], by=one), value="x")
  h.ends(one); h.shows("Used skills")

@law((WORK, 'tip="click twice to stop it", acts=True', 'tip=""'))
def just_moved(hand):
  """What would stop or send something takes no press in the moment when it came under the hand, and says so. What only opens takes it at once."""
  h = hand(); one = h.replies("await bash('sleep 60')"); h.bash("sleep 60", one); h.rests(2)
  h.clicks(f"stop {one}", 0.1); h.sees("has just moved", no=["sleep 60?"])
  h.clicks(f"open {one}|", 0.1); h.clicks(f"stop {one}", 0.5); h.sees("sleep 60?")

@law((WINDOW, "if not {*w[:1]} <= {*had.names}: ", ""))
def stopped_agent(hand):
  """After a stop its row names the agent that it was about, and a press on it leads there, where all that this one knows still stands."""
  h = hand(); h.stands("judge"); h.knows(); one = h.replies("await ask(str, 'Which?', 'judge')"); asked = h.begins("ask", "judge", "str", "Which bound holds?", by=one); h.rests(2)
  for at in 0, 1: h.makes("call", name="stop#", kind="stop", by="", line=None, words=[asked], cause=h.row + 1 - at)  # it ends by its own name what waits for it too
  h.tells(last=2); h.ends(asked, error="it was stopped", stopped="@ada"); h.done(one, error="it was stopped", stopped="@ada")
  h.sees("stopped judge  Open"); assert h.finds("Open judge to go on from there") == "goes judge", h.page

@law((WORK, 'f"open {name}|")', '"")'), (WORK, r'"\A[a-z]+(', '"9('), (WORK, "(over_ := whole_ - room) > 0", "(over_ := 0)"), (WORK, "room - 5 - len(name_)", "room"), (WORK, 'box(closer(node), edge="none", left=2)', 'box(node, edge="none", left=2)'))
def one_row(hand):
  """All work between two answers is one row: what it was for, then what ran, and what its last command said. One that failed leads to the program that went on, which opens with as much air above it as below."""
  h = hand()
  def works(program_, run, ok=None, **ended):
    one = h.replies(program_); h.ends(h.begins("bash", run, "", 600, ".", ok, by=one, line=2), **ended); h.done(one)
  works("r = 0\nr = await bash('ls nowhere')", "ls nowhere", [0], fails=True, value="no such folder", code=1); works("r = 0\nr = await bash('ls nowhere .')", "ls nowhere .", value="a.py", code=0); h.says("It is here")
  h.press("Ran ls", 0); h.rests(); h.deaf = True; h.press("retried"); h.sees("'ls nowhere .'"); h.deaf = False; h.rests(); assert h.lit() == h.finds("ls nowhere ."), (h.lit(), h.page)
  assert h.page[h.page.rindex("retried"):h.page.rindex("Ran ls")].count("\n") == 2, h.page
  works("# Build it\nr = await bash('make')", "make", value=""); works("# Try it\nr = await bash('make test')", "make test", value="7 passed")
  h.sees("Build it, then try it   ran make, make test", "7 passed")
  works("# Put it in\nr = await bash('git')", "git commit -m 'fix: the price holds the tax'", value=""); assert "The price holds the tax   ran make, make test and git commit" in h.page.replace("make test, git", "make test and git"), h.page
  h = hand(wide=40); one = h.replies("t = await read('a')"); h.ends(h.begins("read", "/opt/shop/letters/AGENTS.md", ".", by=one), value="x"); h.done(one); h.sees("/AGENTS.md", no=["/opt"])
  h = hand(wide=60); one = h.replies("# The quotes of all shipped skills are read anew\nawait write('a')"); h.ends(h.begins("write", "quote_all_skills.py", "x", ".", "", by=one, line=2)); h.done(one); h.sees("The quotes of"); assert len(h.line("quote_all_skills.py")) <= 54, h.page

@law((WINDOW, 'if getattr(x, "held", "") == r["name"]', "if 0"), (WINDOW, 'me.now - r["since"] >= 2', "1"), (WINDOW, r"^/[\w -]+\.", r"^/.*?\."))
def held_once(hand):
  """What had held a reply up is said once and whole, and only where he waited for it."""
  h = hand(); h.begins("reply"); run = h.sessions["main"]["runs"][0]
  held = lambda: [h.state(runs=[run | {"stuck": why and {"why": why}}]) for why in ("/login signs in, and /kits too. None is here", None)]
  held(); h.sees(no=["It went on"])
  h.rests(9); held(); held(); h.rests(); assert h.page.count("What had held it: /login signs in") == 1, h.page

@law((CONTEXT, "(put_away | stands)", "stands"))
def sum_stays(hand):
  """What all sessions of a project cost counts those that ended before this window began."""
  h = hand(wide=150); h.sessions["old"] = h.sessions["main"] | {"id": "old", "cost": 2.5}; h.own["put_away"].clear(); h.own["knows_costs"](""); h.shows("$2.50")

@law((WORK, "if stopped(b): return halted_by(b)", "if stopped(b): return 'stopped'"), (WORK, 'who = by.who if by and by.kind == "run" and by.who else', "who ="), (WORK, "in_inks(rows[-most:])], why_)", "in_inks(rows[-most:])])"), (WORK, "not (each.exit or each.fails)", "not each.exit"), (WORK, 'else b.last == a.fault["cause"]', "else 0"), (WORK, r're.sub(r"\A\s*\n", "", said.replace("\r\n", "\n"))', "said"))
def ends_so(hand):
  """A command that failed shows its output as one that went well does, with the reason below it where furb ended it. One that was stopped says by whom: him, another one or its own agent."""
  def works(h, **ended):
    one = h.replies("await bash('make')"); two = h.begins("bash", "make", "", 600, ".", [0], by=one); h.ends(two, **ended); h.rows["main"][-1]["cause"] = h.row
    said = ended.get("error") or str(ended.get("value") or "It wrote nothing"); h.makes("told", name=one, text=said, fault={"line": 1, "why": f"furb.Refused: {said}".rpartition("\n")[2]}); h.rows["main"][-1]["cause"] = h.row - 1; h.tells(); h.done(one); return one
  h = hand(); one = works(h, value="\n\nfirst of it\nerror: no rule", code=2, fails=True); h.sees(no=["first of it"]); assert h.finds("exit 2: error: no rule", look=True) == "bad", h.page
  h.press("Ran make"); h.rests(); assert "bad" not in h.finds("first of it", look=True) and h.page.count("no rule") == 2 and "└  first" in h.page, h.page
  h = hand(); works(h, value="", code=3, fails=True); h.sees(no=["wrote nothing"]); assert h.page.count("exit 3") == 1, h.page
  h = hand(); works(h, value="a long file", error="it was ended, since it wrote more than 1 GB"); h.sees("it was ended, since")
  h.press("Ran make"); h.rests(); assert h.page.index("a long file") < h.page.rindex("more than 1 GB"), h.page
  for by, said in ("@ada", "you"), ("@bob", "@bob"), ("reply1", "main"), ("", "you"):
    h = hand(); by = by or h.begins("run", "stop('bash1')", "@ada", ""); works(h, value="half of it", error="it was stopped", stopped=by); h.sees(f"stopped by {said}", no=["✗", "Failed"])
    h.press("Ran make"); h.shows(f"stopped by {said}", "half of it")

@law((PARTS, "controls_of(key_, s) and view", "0 and view"))
def on_its_way(hand):
  """The key up brings back a message on its way, and a pause counts until its program ends."""
  h = hand(); h.state(read=0); h.deaf = True; h.sends("Later"); h.key("up", "up"); assert not h.draft; h.links(); assert h.draft == "Later" and len(h.of("back")) == 1, h.said
  for late in (True, False):
    h = hand(); h.deaf = late; h.key("ctrl+z"); late or h.begins("run", "pause()", "@ada"); h.key("ctrl+z"); late and h.links(); assert [one["code"] for one in h.of("run")] == ["pause()", "resume()"], h.said

@law((INPUT, "* (long_so or unsure())", "* unsure()"), (INPUT, "(named_so.rows if low or long_so else fit + 1)", "0"), (INPUT, "or named_so.open or", "or"))
def held_open(hand):
  """The list behind @ has its height before the files are there, so what he sees first stays in its row, and those that come late stand before all sessions. No row moves either when he had time to aim at it and nothing more comes."""
  h = hand(); h.stands("judge"); h.knows(); h.changes("docs/a.md")
  row = lambda name="≡ docs/a.md", said="@": (rows := [r.strip() for r in h.page.split("\n")]).index(said) - max(n for n, r in enumerate(rows) if name in r)
  comes = lambda *those: h.step(["told", {"given": {"key": [one["key"] for one in h.asked("send") if one["do"] == "paths"][-1], "value": [*those]}}])
  h.deaf = True; h.types("@"); was = row(); h.rests(); h.sees("looking for files", no=["docs/0.md"])
  h.now += 1; comes(*(f"docs/{n}.md" for n in range(20)))
  assert row() == was and row("docs/0.md") == was - 1, (was, h.page)
  h.types("ju"); h.rests(); was = row("◇ judge", "@ju"); comes(); h.rests(9); assert row("◇ judge", "@ju") == was, h.page

@law((PARTS, "high - tall(asks_, me.width)", "high"), (PARTS, "draft.born == sight.low", "0"))
def one_place(hand):
  """What a kit offers on the first page comes late, and moves the input by no row. Nor does the session, when he wrote before it stood."""
  h = hand(); at = lambda: h.page.split("\n").index(h.line("Python")); h.types("/"); h.rests(); was = at()
  h.brings(x='@draws("welcome")\ndef w(below): return column(below(), "", "one", "two")'); h.sees("two"); assert at() == was, h.page
  talk = h.furb.view.talk; talk.come = False; h.types("a"); h.rests(); talk.come = True; h.types("b"); h.sees(no=["Work continues"]); h.key("ctrl+u"); h.sees("Work continues")

@law((WINDOW, 'and emit("held", name, said)', "and 0"), (WINDOW, "* bool(self.seeks())", "* 0"), (INPUT, 'me.now - since_ < 10', "1"), (INPUT, 'if waits_ and key_[0] in ("enter", "tab")', "if 0"), (INPUT, 'waits_for("tab")) if unsure(1e9)', 'waits_for("tab")) if unsure()'))
def waits_in_order(hand):
  """An enter or a tab behind a name that furb still seeks waits for it, however long furb is silent, and what he types behind it comes after it. When no answer comes, or at an esc, it says that it did nothing and keeps his letters. In a list it waits too."""
  for name in "tab", "enter":
    h = hand(); h.gives["paths"] = ["src/other.py"]; h.deaf = True
    h.types("@oth"); h.rests(3); h.key(name); h.types("now"); h.rests(4); h.sees(f"looking for oth, then {name} now"); assert h.draft == "@oth" and not h.said, h.draft
    h.links(); h.rests(); assert h.draft == "@src/other.py now", h.draft
  h.key("ctrl+c"); h.deaf = True
  for ends in (lambda: h.rests(11), lambda: h.key("esc")):
    h.types("@zz"); h.key("enter"); h.types("y"); ends(); h.sees("still looks for zz"); assert h.draft == "@zz y", h.draft
    h.key("enter"); assert [one["text"] for one in h.asked("send") if one["do"] == "say"][-1] == "@zz y" and not h.draft, h.draft
  h = hand(); h.gives |= {"paths": ["/home/ada/beside/"], "begin": h.brief("main")}; h.press("room ▾"); h.deaf = True; h.types("besi"); h.key("enter"); h.rests(); h.sees("looking for besi, then enter")
  h.links(); h.rests(); assert h.of("begin")[-1]["folder"] == "/home/ada/beside", h.said

@law((INPUT, "return [*named_so.seen, *(w for w in got if tuple(w[:2]) not in names_)]", "return got"))
def seen_still(hand):
  """What a list shows for a word stays while the session reads it anew, so enter takes the lit name and sends nothing."""
  h = hand(); h.gives["paths"] = ["src/notes.md"]; h.types("@not"); h.rests(); h.gives["paths"] = []; h.rests(24); h.rests()
  h.sees("notes.md")
  h.key("enter"); assert h.draft.strip() == "@src/notes.md" and not h.said, (h.draft, h.said)
@law((INPUT, "and is_guess(*named_so.seen[0]): return got", "and 0: return got"), (WINDOW, "in self.log[-9:] if", "in self.log[-3:] if"))
def comes_late(hand):
  """A command that comes late goes before one that only holds his letters, and what a program did between two skills parts them not."""
  h = hand(); has = lambda *names: (h.state(commands=[{"name": n, "about": "", "kit": "x", "words": []} for n in names]), h.rests())
  has("clear"); h.types("/lea"); h.rests(9); h.sees("nothing is named"); has("clear", "learn"); h.sees("/learn", no=["nothing is named"])
  h = hand(); told = lambda name: (h.makes("told", name=f"skill {name}", text="Do so."), h.tells()); told("tone"); one = h.begins("reply"); h.says("One"); h.says("Two"); told("look"); h.ends(one); h.rests(); h.sees("Read the skills tone and look")
@law((INPUT, "(short(model, max(8, room_ - measured(who_)))", "(model"))
def all_six(hand):
  """The row in which he chooses where a new session works and with what shows each of them, however long the name of its model is."""
  for wide in (150, 100, 70):
    h = hand(wide=wide); h.state(model="acp/opencode/opencode/deepseek-v4.1-flash-free-of-charge"); h.rests(); under = h.line("Python")
    assert "deepseek" in under and "kits ▾" in under and "room ▾" in under and len(under.rstrip()) <= min(wide, 84) - 8, h.page
@law((INPUT, "by * by != 1 or by != was[2]", "1"), (INPUT, 'puts_here("")', "0"), (INPUT, "[1 - n].append(", "[n].append("))
def of_a_mac(hand):
  """The keys of a Mac cut and mark what he writes, take back an edit and bring it again. Letters typed one by one are one. Over ssh nobody knows whether a copy came."""
  h = hand(); h.own["me"].far = True; h.step(["paste", "red"]); h.types(" door"); h.key("super+a", "super+x"); h.sees("copied 8 characters, if this terminal"); assert not h.draft
  for key, left in ("super+z", "red door"), ("super+z", "red"), ("super+shift+z", "red door"): h.key(key); assert h.draft == left, h.draft
@law((WINDOW, "(many or [3])[0]", "3"), (PARTS, "  settles()\n  at, skip", "  at, skip"))
def silent(hand):
  """A row below what he reads goes, and the painter says nothing, since all that he sees stands as it did: the next frame and his wheel go on from there."""
  for turns in (False, True):
    h = hand(); h.sends("Go"); h.says("Go", who="@ada"); one = h.replies("say(" + repr("\n".join(f"- row {n} of it" for n in range(90))) + ")"); h.rests()
    first = h.feed["first"]; assert first, h.page[-900:]
    for _ in range(2): h.step(["laid", [[first, 92], [one, 2]], 60, [0], 0, 34], far=1)
    h.ends(one)
    if turns: h.step(["wheel", "wheelup", "", 1])
    else: h.rests()
    assert (told := h.feed)["skip"] == 60 + turns and told["still"] != turns, told

@law((NEWS, 'return "" if lacks() else news.start', "return news.start"), (NEWS, "if way_ and lacks() and me.linked:", "if 0:"), (NEWS, "'over ' * (sure_ and", "'over ' * (0 and"))
def opens_at_new(hand):
  """A session in which hundreds of rows came opens where what he has not seen begins, and says how much is below, less as he reads. Where that is more than a window holds it opens at the end and says so, and one press leads there."""
  h = hand(); own = h.own
  def comes(name, n):
    h.stands(name, by="main"); h.knows(); said = lambda word: h.speaks(word, name)
    seen = said("Old"); [said(f"Word {k}") for k in range(n)]
    h.notes[f"window.{name}"] = {"place": {"seen": seen}}; h.step(["told", {"notes": h.notes}]); own["goes_to"](name); h.rests(); return str(seen + 1)
  more = lambda: int((re.search(r"(\d+) more lines", h.page) or "00")[1])
  first = comes("kid", 900); assert h.feed["first"] == first, h.page[:900]
  h.lies(20); assert more() == 884, h.page[-900:]
  h.key("pagedown"); h.lies(); assert 870 < more() < 880, h.page[-900:]
  own["lets"].most = 300; first = comes("far", 900); assert not h.feed["first"], h.page[:900]
  h.lies(20); assert re.search(r"↑ over \d{3} new lines", h.page), h.page[-900:]
  h.press("new lines"); h.rests(); assert h.feed["first"] == first, h.page[:900]

@law((PARTS, "(least > high or most + tall < low)", "0"), (PARTS, "if sight.parts.get(key_) != part_: me", "if 0: me"), (PARTS, "(skip - me.height, skip + 2 * me.height)", "(skip + 9, skip + 9)"), (PARTS, "each if tall and tall <= 3 * me.height else afar(each,", "each if (tall or 0) <= 3 * me.height else afar(each,"))
def near_alone(hand):
  """A page holds of a message of 1,200 rows those near the screen alone, and each that he sees: at its beginning, its end, on the way up, and once a part far away changed."""
  h = hand(); many = lambda n, said="": "".join(f"- row {k}{said}\n" for k in range(n))
  def sees(row="", turns=1): seen = h.lies(turns); assert row in "\n".join(seen) and all(any(seen[n:n + 4]) for n in range(31)) and len(json.dumps(nodes(h.tree, "f"))) < 50_000, seen
  h.sends("Go"); h.says(f"{many(900)}<details open><summary>A fold</summary>\n\n{many(99, ' inside')}</details>\n{many(200, ' behind')}"); h.rests(); sees("row 9")
  h.key("end"); sees("row 199 behind", 4); high = h.laid[(one := str(h.row))]
  h.own["folds"][f"part {one} 900 A fold"] = True; h.rests(); sees("row 199 behind", 2); assert h.laid[one] == high - 99, h.laid[one]
  for _ in range(14): h.key("pageup"); sees()

@law((PARTS, "leaves(t.id)", "0"), (PARTS, "[:-200]: del", "[:0]: del"), (WINDOW, "if len(self.log) + sum(bool(a.by) for a in self.acts.values()) <= most: return []", "return []"), (WINDOW, "self.here.difference_update(a.rows)", "None"), (WINDOW, "min(top, half)", "half"), (WINDOW, 'case "rows" if x["in"] not in left', 'case "rows"'), (WINDOW, "size > most and", "0 and"), (WINDOW, "if len(a.acts) > most // 4 and not rests(a, at)]", "if 0]"))
def lets(hand):
  """Beside many agents and after many rows it holds what is near to where he looks, and all else comes again as he goes to it."""
  h = hand(); own = h.own; own["lets"].most = 80; many_ = [f"kid{n}" for n in range(9)]
  def works(n, to="main"): one = h.begins("reply", to=to); h.writes(one, f"x = {n}", to=to); two = h.begins("bash", f"make {n}", by=one, to=to); h.ends(two, value=f"built {n}", to=to); h.ends(one, to=to); h.says(f"Step {n} holds", to=to)
  for name in many_:
    h.stands(name, by="main"); works(0, name); h.asks(f"What of {name}?", to=name); h.knows(1)
  for name in many_: h.state(name, asks=[], does="rests")
  h.knows(12); h.knows(); assert [*own["talks"]] == ["main"]
  h.step(["told", {"rows": {"in": "kid3", "rows": h.rows["kid3"]}}]); assert [*own["talks"]] == ["main"]
  for n in range(60): works(n)
  h.rests(12); h.says("Now"); t, asked = own["view"].talk, len(h.of("past")); h.rests(40); assert len(h.of("past")) == asked and len(t.log) <= 70, h.page
  one = h.replies("while True: await bash('make')")
  for n in range(90): h.ends(h.begins("bash", "make", by=one), value="built")
  h.rests(12); h.says("Still"); assert len(t.acts) < 80 and h.own["running"](), len(t.acts)
  h.ends(one)
  for n in range(300): own["given"]("whole", 1e9, row=n)
  h.rests(12); h.says("Then"); assert len(own["seen"]) < 230, len(own["seen"])
  own["pages"]({"in": "main", "rows": h.rows["main"], "first": True}); acts = [a for a in t.acts.values() if a.kind == "bash"]
  assert len(acts) == 150 and len(t.log) == len({one.key for one in t.log}) == 124, len(t.log)
  for n in range(300): own["code"](f"x = {n}  # " + "word " * 300, "py")
  assert len(own["code"].had) < 160, len(own["code"].had)

# What stands over it.

ALLOW = lambda *who: [{"name": "allow", "kit": "people", "about": "Give a person a right", "words": [{"name": "who", "type": "str", "must": True, "choices": [*who]}, {"name": "may", "type": "", "must": True, "choices": ["read", "read all", "github:"]}]}]
@law((INPUT, "and not is_guess(*got[0])", ""), (INPUT, "if not to and hand.pick < 0 and is_guess", "if 0 and is_guess"), (INPUT, 'f". Did you mean', 'f"'))
def refused(hand):
  """A command that cannot run as he wrote it stays in the input and says why, or opens the list of what it needs. One that he mistyped names the near one, and enter never puts that in its place."""
  h = hand(); h.state(commands=ALLOW())
  def kept(said, why):
    h.sends(said); assert h.draft.rstrip() == said and why in h.page, (h.draft, h.page)
    h.key("ctrl+c"); h.rests(9)
  kept("/effort", "medium"); kept("/cd", "/cd needs folder: Work in another folder"); kept("/modle opus", "Did you mean /model?")
  kept("/allow", "/allow needs who and may: Give a person a right"); kept("/allow bob", "/allow needs may"); kept("/allow bob reed", "reed is no may: read, read all, github:"); assert not h.said, h.said
  h.types("/modle"); h.key("enter", "enter"); assert h.draft == "/modle" and not h.said, (h.draft, h.said)
  h.key("down", "enter"); assert h.draft == "/model ", h.draft
  h.key("ctrl+c"); h.types("/odel"); h.key("enter", "enter", "tab"); assert h.draft == "/odel" and not h.said, (h.draft, h.said)
  h.key("ctrl+c"); h.sends("/allow bob read"); assert "allow" in h.said[-1]["code"] and not h.draft, h.said

@law((INPUT, 'low[-1:] == " " or', "0 or"), (INPUT, "sends(True)", "sends()"), (INPUT, ', says=f"/effort {level}"', ""), (INPUT, "if draft.text == left_ and me.now < at + 1.5: return", "pass"), (INPUT, "on_ = n == at and lit_ >= 0", "on_ = n == at"), (INPUT, 'and name[-1:] not in "/:")', ")"))
def runs_once(hand):
  """Enter on a choice of the last word of a command runs it, once: the enter behind it does nothing, also to a question that waits. A command that can do without its word lights none until he moves."""
  h = hand(); h.says("Hi"); h.rests(); ran = lambda: [one["code"] for one in h.said if one["do"] == "run"]
  h.asks("Which?", "red", "blue"); h.rests(); h.types("/effort "); h.key("down", "enter", "enter"); h.rests(); assert "/effort low" in h.page and len(ran()) == 1 and not [one for one in h.said if one["do"] == "answer"], h.said
  h.types("/model "); assert "bold" not in h.finds("opus", look=True), h.page
  h.key("down", "down", "enter"); assert "swift" in ran()[-1], h.said
  h.state(commands=ALLOW("bob", "eve")); many = len(ran()); h.types("/allow "); h.key("enter"); assert h.draft == "/allow bob " and len(ran()) == many, h.draft
  h.key("down", "down", "enter"); assert h.draft == "/allow bob github:" and len(ran()) == many, h.draft
  h.key("ctrl+c"); h.types("/allow bob "); h.key("enter"); assert "read" in ran()[-1] and "all" not in ran()[-1].replace("allow", ""), ran()
@law((TIPS, "return in_one(when(float(at))", "return in_one(clock(float(at))"), (WINDOW, "file[1] in FILES", "1"), (TIPS, "because_of(b) if wrong(b) or failing(b) else", ""), (TIPS, "if room_ - len(does) < (len(fact) if path else min(len(fact), 40))", "if 0"), (TIPS, 'known.get("by") and', "0 and"))
def tells(hand):
  """The foot says what the pointer rests on, then what a press does: a file by its path, a link by its address, an hour by its date, work by when and why it ran, a line by what came of it, a paste by its first line, the model by who pays."""
  h = hand(); h.gives["models"][0]["version"] = "Opus 9"
  def foot(name): h.step(["rest", name, 1, 1]); said = h.foot.strip(); h.step(["rest", "", 0, 0]); return said
  h.says('See [the plan](docs/plan.md) and https://example.com/a/door\n\n<pasted lines="3">\nTraceback of it\nb\nc\n</pasted>', who="@ada")
  one = h.begins("reply", "opus/high"); h.writes(one, "# Prove it\nr = await bash('sh test.sh')"); h.ends(h.bash("sh test.sh", one, 2), value="1 failed\nsee above", code=1); h.ends(one); h.rests(5)
  assert not any(piece[2:] for piece in h.own["inline"]("`me.cwd`"))
  assert (said := foot("link https://example.com/a/door")) == "https://example.com/a/door   click to open it", said
  hour = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("tell when")); assert re.search(r"\d\d:\d\d:\d\d   \d+s ago", said := foot(hour)), said
  assert re.search(r"opus/high   \d\d:\d\d:\d\d.*began after you said “See the plan", said := foot(f"open {one}|")), said
  assert re.search(r"\d\d:\d\d:\d\d   exit 1: 1 failed   click to open it", said := foot(f"open {one}|2")), said
  paste = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("pasted")); assert (said := foot(paste)).startswith("Traceback of it   click to open it"), said
  assert (said := foot("view model")).startswith("opus   effort high   Opus 9   by ada   click to"), said
  h.step(["size", 60, 28]); long = foot("file " + "a_folder/" * 9 + "plan.md"); assert long.startswith("…") and long.endswith("/plan.md") and "click" not in long, long
@law((VIEWS, "(beside, \"accent\"), ", ""))
def thinks(hand):
  """The list of how much a model can think begins at what holds now, also when the model takes that by itself, and beside its levels stands that it is the current one, in a narrow window too."""
  h = hand(wide=70); h.gives["models"].append(h.gives["models"][-1] | {"name": "one-of-a-longer-name-too"}); h.rests(70); row = h.line; h.rests()
  h.key("f3"); h.rests(); assert "current" in row("Thinks hard") and h.own["one"]("Words").here().name == "high", h.page
  h.key("up", "up", "up", "enter"); h.rests(); assert "opus" in json.dumps(h.said) and "opus/" not in json.dumps(h.said), h.said
  h.key("f2"); h.rests(); assert "current" in row("default low"), h.page

def high(node):
  """How many rows a tree of widgets takes, before a narrow window breaks them. What floats takes none."""
  match node:
    case "" | ["t", *_]: return 1
    case ["c", _, those]: return sum(map(high, those))
    case ["r", _, those]: return max(map(high, those), default=0)
    case ["b", _, one]: return high(one)
  return 0
@law((PARTS, 'column(*(told_ or [""]), *floats)', 'column(*told_, *floats) if told_ or floats else ""'))
def rests_under(hand):
  """A menu over a whole page moves no row of it."""
  h = hand(wide=70); h.says("It stands"); h.types("/context"); h.key("enter"); h.rests()
  was = high(h.tree); h.step(["menu", "", 5, 5]); assert "Copy the last answer" in h.page and high(h.tree) == was > 2, (high(h.tree), was, h.page)

@law((WINDOW, "me.seq -= all(stands", "0 and all(stands"), (WINDOW, "me.seq -= got in (None", "0 and (None"), (WINDOW, "me.seq -= not s or", "not s or"))
def others_words(hand):
  """What another session said last, and an answer that is the same, draw no row anew."""
  h = hand(); h.stands("far"); h.knows(70); was = h.own["me"].seq
  h.sessions["far"]["last"] += 9; h.knows(70); assert h.own["me"].seq < was + 2

@law((INPUT, "hand.down == at_ and presses_on", "presses_on"), (INPUT, 'hand.down = None; return one("Menu")', 'return one("Menu")'), (INPUT, 'what if kind == "paste" else "$"', "what"), (WORK, "hi + draft.text[hi:hi + 1].isspace()", "hi"), (INPUT, 'if m[0][0] == "$" or m[0][1:] in names', 'if m[0][0] == "$"'))
def chips(hand):
  """The foot names a thing in his draft, a press opens it or turns a paste back into its text, and the second button names, copies or takes it out. A press beside an open menu does none of that."""
  h = hand(); h.stands("kid"); h.knows(); said = "\n".join(f"line {n}" for n in range(9)); hits = lambda at, down=None: (h.step(["caret", at if down is None else down, "down"]), h.step(["caret", at, "press"]))
  h.types("Look at "); h.step(["paste", said]); h.types("and "); h.step(["paste", "/tmp/door.png"]); h.types("now, @kid and $review it"); whole_ = h.draft
  shown_ = h.own["laid_out"]()[0]; at = lambda word: shown_.index(word)
  h.step(["rest", f"caret {at('image-1')}", 1, 1]); h.sees("/tmp/door.png   click to open it")
  h.step(["rest", f"caret {at('≡')}", 1, 1]); h.shows("line 0   click to turn it back into text")
  h.step(["rest", f"caret {at('@kid')}", 1, 1]); h.shows("click to go there")
  h.step(["rest", "caret 2", 1, 1]); h.shows(no=["click to"])
  hits(at("image-1"), 2); assert "start" not in [did[0] for did in h.did], h.did
  h.step(["caret", at("image-1"), "down"]); h.step(["menu", f"caret {at('image-1')}", 5, 5]); h.sees("Copy its path", "Take it out")
  hits(at("image-1")); assert "Copy its path" not in h.page and "start" not in [did[0] for did in h.did] and h.draft == whole_, h.did
  hits(at("image-1")); assert "/tmp/door.png" in [did[2][-1] for did in h.did if did[0] == "start"], h.did
  h.step(["menu", f"caret {at('image-1')}", 5, 5]); h.press("Take it out"); assert "door.png" not in h.draft and " and now, @kid" in h.draft, h.draft
  hits(h.own["laid_out"]()[0].index("$review")); assert h.draft.endswith("@kid and $ it"), h.draft
  hits(at("≡")); assert "<pasted" not in h.draft and "line 8 and now" in h.draft, h.draft

@law((SIDE, 'in (None, "", TURN)', 'in (None, "")'), (STOPS, 'if any(s["id"] != view.id for s in those)}', "}"))
def stops_all(hand):
  """What stops several agents stands once over his input: whom, since when and why. What stops the one in view alone stands in its talk."""
  h = hand(wide=100); why = "a: OAuth token has expired. /login claude a"; h.says("It stands"); names = [f"kid{n}" for n in range(4)]; begun = [h.begins("reply", to=name) for name in names if h.stands(name, by="main") or 1]
  h.knows(); h.shows(no=["cannot go on"])
  for name in names: h.sessions[name]["why"] = why
  h.stands("late", does="works", why="as many agents work as the settings allow"); h.knows(); h.shows("5 working", no=["cannot go on"])
  h.rests(6); h.sees("4 stuck  1 working")
  h.sees("kid3, kid2, kid1 and 1 more cannot go on", no=["late cannot"]); assert h.page.count("OAuth token has expired") == 1 and h.finds("/login claude a").startswith("orders"), h.page
  h.sessions["main"] |= {"does": "works", "why": why}; h.knows(6); h.sees("2 more cannot go on", "5 stuck", no=["OAuth token has expired"])
  for name in names[1:]: h.sessions[name]["why"] = ""
  h.sessions["kid0"]["why"] = ""; h.knows(); h.shows(no=["cannot go on"])

@law((WORK, "    at = each.at\n  return at", "  return at"), (RESTS, "- me.now > 600", "- me.now > 1e9"), (STOPS, "if cannot(those[0]) else [", "if 1 else ["))
def goes_on_itself(hand):
  """A session whose account is at a limit waits until an hour, and is not stuck. Its time counts on when he sends a word, another model is one press away, and where it takes long the terminal calls him."""
  h = hand(wide=150); at = h.now + 3600; limit, hour = {"why": "a: at its 5-hour limit", "until": at, "turn": False}, h.own["clock"](at)
  def waits(name="main"):
    one = h.begins("reply", to=name); h.sessions[name]["runs"][-1]["stuck"] = limit; h.state(name, why=limit["why"], until=at, last=h.now)
    return one
  one = waits(); h.rests(8)
  h.sees("1 waiting", f"until {hour}", no=["working", "go on at"]); assert "stuck" not in h.page.lower(), h.page
  h.sends("Are you there?"); h.ends(one); waits(); h.rests(3); assert int(re.search(r"Waiting (\d+)s", h.page)[1]) > 10 and re.search(r"nothing is lost.*1\ds", h.page), h.page
  for name in ("kid1", "kid2"): h.stands(name, by="main"); waits(name)
  h.knows(6); h.sees("3 waiting"); assert f"kid2, kid1, main go on at {hour}" in h.page.replace("kid1, kid2", "kid2, kid1").replace("main, kid2, kid1", "kid2, kid1, main") and h.finds("another model for all").startswith("mends"), h.page
  h.step(["focused", ""]); h.rests(6); h.rests(6); assert f"goes on at {hour}: a: at its 5-hour limit" in str([one for one in h.asked("act") if "notify" in one]), h.did

@law((WINDOW, "  if is_removed(): drops(view.id)\n", "  if 0: pass\n"), (WINDOW, "  if words_: state", "  if 0: state"), (WINDOW, "view.was and goes_to(view.was.pop().id, back=True) or", "0 or"))
def removed(hand):
  """A session that he removes gives way to the one before it. When somebody else did it the page and his draft stay, his words go to no other agent, and no way leads back once he left."""
  h = hand(); own = h.own; lost = lambda name: (h.step(["told", {"removed": name}]), h.rests())
  h.goes("kid"); own["me"].acting = True; own["send"]("remove"); lost("kid"); assert h.furb.view.id == "main", h.furb.view.id
  h.goes("one"); h.goes("two"); lost("one"); assert [w.id for w in h.furb.view.was] == ["main"], h.furb.view.was
  h.types("half a word"); lost("two"); h.key("enter"); h.sees("half a word", "two was removed", "Removed"); assert h.furb.view.id == "two" and not h.of("say"), h.did
  own["goes_back"](); h.shows(no=["half a word"]); assert h.furb.view.id == "main" and not h.furb.view.ahead, h.furb.view.ahead
  h.key("up"); h.sees("half a word")

CLEARS = "clear()"
@law((WINDOW, 'getattr(o, "sign", "") == "anew")', "0)"), (WINDOW, "(asks_(o) or ", "("), (CONTEXT, "if past_of() == int(row_): return shows_older(0)", "pass"))
def begins_anew(hand):
  """After /clear the talk is that of a new session at once, but for what runs on and what that says. One step back leads to what stood there, and esc, a word or the step forward to now."""
  h = hand(wide=150, high=50); h.says("Blue it is", "@ada"); old = h.replies('say("Old")'); h.ends(old); h.rests(3); h.sees("Done")
  one = h.replies("make()"); run = h.begins("run", CLEARS, "@ada", ""); h.ends(run); h.shows("make", no=["Blue", "/clear"])
  h.says("Green it is"); h.ends(one); h.makes("cut", text="A person began anew here by /clear.", clear=True); h.tells(); h.shows("Green", "Done", no=["Blue", "anew"])
  h.key("back"); h.sees("Blue", no=["Green"])
  h.key("forward"); h.shows(no=["Blue"])
  h.key("back"); h.rests(); h.key("esc"); h.shows(no=["Blue"])
  h.key("back"); h.shows("Blue"); h.sends("red"); h.shows(no=["Blue"])
  h.state(cuts=[[h.row, h.now]]); h.key("f4"); h.rests(); h.press("until"); h.shows("Blue", "as it stood"); h.press("until"); h.shows("Green", no=["Blue"])
  h = hand(); h.says("Blue it is", "@ada"); one = h.replies("make()"); h.ends(one); h.makes("cut", text="A person began anew here by /clear.", clear=True); h.tells(); h.shows(no=["Blue", "Done"])  # its command is not here

@law((WAYS, "vars(v).clear(); vars(v).update(to.how); ", ""), (WAYS, "draft.text if (v := holder())", "0 if (v := holder())"), (WAYS, "to.at and not to.name and to.seek is None: place.key", "0: place.key"))
def to_and_fro(hand):
  """The side buttons of a mouse, and alt with an arrow while he writes nothing, close what lies over the talk and open it again as he left it, and go on to the session before and back."""
  h = hand(); h.stands("kid"); h.state("kid"); h.own["goes_to"]("kid"); h.key("f1"); h.types("pal"); h.rests(); had = h.page; assert "Search keys" not in had and "pal" in had, had
  h.key("back"); h.shows(no=["Help"]); assert h.furb.view.id == "kid", h.page
  h.key("back"); h.rests(); assert h.furb.view.id == "main"
  h.key("alt+right"); h.shows(no=["Help"]); assert h.furb.view.id == "kid", h.page
  h.key("forward"); h.rests(); assert h.page == had, h.page
  h.key("back"); h.types("two words"); h.key("alt+left", "alt+left"); h.types("x"); assert h.draft == "xtwo words" and h.furb.view.id == "kid", h.draft
  h.key("ctrl+c"); [h.says(f"word {n}", to="kid") for n in range(9)]; h.rests(); keys = h.own["page_keys"](); h.own["place"].key = keys[6]; h.own["leaps"](keys[2]); h.rests(); lit = json.dumps(h.tree).count('"fill": "mark"'); h.rests(9)
  assert lit == 1 and '"fill": "mark"' not in json.dumps(h.tree), lit
  h.own["place"].key = keys[3]; h.key("back"); assert h.own["place"].key == keys[6] and h.furb.view.id == "kid", h.own["place"].key
  h = hand(); h.stands("kid"); h.state("kid"); h.key("f1"); h.types("pal"); h.own["goes_to"]("kid"); h.key("f1"); h.types("wheel"); h.key("esc", "esc"); h.key("back"); h.shows("pal", no=["wheel"]); assert h.furb.view.id == "main", h.page

@law((WINDOW, 'if keys.on == "Menu" and what != "picks": return', "if 0: return"), (INPUT, 'if keys.on == "Menu": hand.down = None; return one("Menu").ends()', "pass"))
def beside(hand):
  """A press beside an open menu closes it and does nothing else, in his draft too."""
  h = hand(); h.says("It stands"); h.types("abc"); h.step(["menu", "", 5, 5]); h.sees("Copy the last answer")
  h.press("opus"); h.sees(no=["Copy the last answer", "swift"])
  h.step(["menu", "", 5, 5]); h.step(["caret", 0, "down"]); h.types("x"); assert h.draft == "abcx" and "Copy the last answer" not in h.page, (h.draft, h.page)

# What fills the context.

def part_in(name, text): return {"name": name, "text": text, "head": text[:120], "size": len(text)}
def filled(hand, wide=150):
  """A window on a session that read some files, whose context stands open: at the side, or as a page where there is no side."""
  h = hand(wide=wide, high=60)
  row = lambda who, said: (who, f'history.append([{who!r}, r"""{said}"""])')
  read_ = lambda n, path, code: row(f"read{n}", f"{path}, 2 of 2 lines\n{code}")
  h.gives["context"] = [part_in(*one) for one in [("furb", json.dumps("Work in small steps.") + "\nclass Engine: pass"), ("first", 'me.cwd, me.zone = "/home/ada/room", 3600'), ("first", '"""agents: others beside you."""\ndef fork(): ...'), ("first", 'known_skills = """tone: how to sound\nlook: how to look"""'),
    ("first", "known_rules = {}"), ("first", 'known_rules[\'/home/ada/room/AGENTS.md\'] = r"""Each price is in cents."""'), ("names", 'me.name = "main"'), row("@ada", "Repair the total"), ("program reply1", "await read(\"src/cart.py\")"),
    *(read_(n, "src/cart.py", f"def total{n}(items):\n  return {n}") for n in (2, 3, 4)), read_(5, "src/tax.py", "def tax(price):\n  return 7" + " # by country" * 20), row("bash6", "$ pytest\n12 passed")]]
  h.state(used=20000, cached=15000); h.key("f4"); h.rests()
  return h

@law((WINDOW, "if me.bare and not before(me.bare): me.bare = 0.0; takes_kits()", "pass"), (WINDOW, "[name] = me.off[name] or code", "[name] = code"), (INPUT, "if why := is_off(name): return why", "pass"), (WINDOW, "finally: runs[5:] = was", "finally: pass"), (WINDOW, "else me.newer", 'else ""'))
def kits_come_back(hand):
  """A kit in whose code a step was cut goes off alone, and the window says so and what brings it back until its code changes. When no kit did it twice, all go off for a while and come back by themselves. Once a newer furb is here each stays as it is, over a cut link too."""
  tried = lambda more="": {name: f'@command\ndef {name}_it():\n  """Do it"""\n  notice("{name} did it{more}")\n' for name in ("bad", "good")}
  h = hand(opens={"off": ["bad"]}); h.brings(**tried()); h.shows("bad computed too long", no=["good"])
  h.sends("/good_it"); h.sees("good did it"); h.types("/bad_"); h.sees("/bad_ is off with the kit bad")
  h.types("it"); h.key("enter"); h.rests(60); h.sees("bad computed too long", no=["bad did it"]); assert h.draft == "/bad_it", h.page
  h.brings(**tried(" anew")); h.shows(no=["computed too long"]); h.key("enter"); h.sees("bad did it anew")
  h.step(["told", {"newer": "b"}]); h.brings(**tried(" later")); h.sends("/good_it"); h.sees("good did it anew")
  h = hand(opens={"bare": 30.0}); h.brings(**tried()); h.shows("its kits are off"); h.sends("/good_it"); h.sees(no=["good did it"]); assert "comes back in" in h.page.lower(), h.page
  h.rests(40); h.sees(no=["kits are off"]); h.key("enter"); h.sees("good did it")
  h.furb.guarded("bad", "it", lambda: h.furb.guarded("good", "it", lambda: None) or h.said.append(bytes(h.furb.runs[5:]).rstrip(b"\0"))); assert h.said[-1] == b"bad" and not any(h.furb.runs[5:]), h.furb.runs
@law((CONTEXT, 'if re.fullmatch(r"\\w+ = \\{\\}", head)', "if 0"), (CONTEXT, "[[each[0][:2000], *each[1:]] for each", "[(each[0][:2000], *each[1:]) for each"))
def shows_python(hand):
  """Each part of the context stands there as the Python that the model gets, under the name of what it is, and so does what comes with the next reply."""
  h = filled(hand); [h.says(one, who="@ada") for one in ('It is """so""" still', "a\\nd")]; h.state(read=0); h.rests(); own = h.own; parts = own["parts_read"](); [own["said_of"](p) for p in parts]; h.rests()
  for p in parts: ast.parse(own["said_of"](p)); assert own["said_of"](p).split() == " ".join("".join(piece[0] for piece in line) for line in own["inked"](p.texts, p.lang)).split(), p
  assert [p.title for p in parts][:7] == ["How to work in furb", "The engine", "Its own names", "The kit agents", "Known skills", "~/room/AGENTS.md", "Its own names"], [p.title for p in parts]
  h.press("Everything"); h.shows("known_rules = {}", 'history.append([\'@ada\', r"""Repair the total"""])', "/home/ada/room")

@law((CONTEXT, 'capitalize(), "", None', 'capitalize(), "", "md"'), (CONTEXT, '"md" if name == "past" else None', '"md"'), (CONTEXT, 'return "Engine", name, "", None', 'return "Engine", name, "", ""'), (CONTEXT, 're.match(r"[^/]*@", first)', 'first[:1] == "@"'), (CONTEXT, 're.sub(r"\\.ask\\d+$", "", first)', "first"), (CONTEXT, 'if key_ and "skill" in what: return "Skills", f"The skill {key_}", "", "md"', 'if key_ and "skill" in what: return "Skills", f"The skill {key_}", "", None'), (CONTEXT, r"(?:said\d+ := |\(said\d+ := me\.said\d+\) and )?", ""), (CONTEXT, 'if name == "first" and (kept_', "if 0 and (kept_"))
def inks_what_it_binds(hand):
  """What furb binds or says itself has the ink of a string of Python to its last line. A file, a skill that is on and what somebody said have the colors of their own language inside their quotes."""
  h = filled(hand); said_ = '"""# Each `price`\nis in cents"""'; own = h.own
  h.gives["context"] = [h.gives["context"][0], *[part_in("first", f"{name} = {said_}") for name in ("machine", "known_models", "known_skills", "crew_pages", "known_rules['/home/ada/room/AGENTS.md']", "skills_on['tone']")],
    *[part_in(name, f"history.append([{name!r}, {said_}])") for name in ("turn", "memory", "@ada", "main.ask7", "core@~/shop", "past", "docs/a.md", "bash9")],
    part_in("@bob", f"history.append(['@bob', said41 := {said_}])"), part_in("@cyd", f"history.append(['@cyd', (said52 := me.said52) and {said_}])"), part_in("first", f"history.append(['@eve', {said_}])")]
  h.state(used=21000); h.rests(); [own["said_of"](p) for p in own["parts_read"]()]; h.rests(); parts = own["parts_read"]()[2:]
  looks = {p.title: next(look for line in own["inked"]((own["said_of"](p),), p.lang) for word, look, *_ in line if "Each" in word) for p in parts}
  assert looks["docs/a.md"] not in ("", "string") and [title for title in looks if looks[title] == "string"] == ["Machine", "Known models", "Known skills", "Crew pages", "Whose turn it is", "memory"], looks
  assert [title for title in looks if looks[title] == looks["docs/a.md"]] == ["~/room/AGENTS.md", "The skill tone", "@ada", "main.ask7", "core@~/shop", "Summary of the earlier past", "docs/a.md", "@bob", "@cyd", "@eve"], looks

@law((WINDOW, "if view.id != me.back:", "if view.id and not me.back:"))
def says_what_comes_back(hand):
  """His terminal hears which session stands in the window, and anew once he goes to another one."""
  h = hand(); h.stands("kid"); h.state("kid"); h.rests(); h.own["goes_to"]("kid"); h.rests(); h.rests()
  assert [one["opens"] for one in h.asked("act") if "opens" in one] == ["main", "kid"], h.did

def looks_of(h, on): return [look for row in drawn(h.tree) for _, word, look in row if word == on]

@law((CONTEXT, "rows += paid + [", "rows += paid or ["))
def unfolds(hand):
  """The context opens in its place at the side, above its own row, and a press on its switch or on it again moves no row that stands under the pointer."""
  h = filled(hand); at = lambda word: next((n for n, row in enumerate(h.page.split("\n")) if word in row), -1)
  assert all(word in h.page for word in ("Everything", "Engine", "Memory files  1", "Files  2", "Free")) and at("Kind") < at("Context ▾") == at("no price known") - 2, h.page
  far = at("Context ▾") - at("Kind"); h.press("Cache"); h.sees("From the cache"); assert at("Context ▾") - at("Kind") == far, h.page
  h.press("Context ▾"); h.sees(no=["Kind"]); assert at("Context ▸") == at("no price known") - 2, h.page

@law((VIEWS, "self.does(m, now), said", "self.does(m), said"), (WINDOW, 'if name not in MOVES: v.seen = None', "v.seen = None"))
def held_arrow(hand):
  """A step holds all arrows that came during the one before it, and in the longest list they cost it no more than one."""
  h = hand(); h.gives["models"] = [{"name": f"m{n}", "kit": "furb", "efforts": ["low", "high"], "window": 9000, "version": "", "by": "ada", "why": ""} for n in range(500)]; h.key("f2"); h.rests(61); h.rests()
  ran = []; sys.setprofile(lambda frame, kind, _: kind == "call" and ran.append(frame.f_code.co_name))
  h.step(*[["key", "down"]] * 40); sys.setprofile(None); assert "sheet m" in h.lit() and ran.count("found") < 4 and ran.count("model_now") < 20, (h.lit(), ran.count("found"), ran.count("model_now"))

@law((CONTEXT, 'if not most: return [("━" * wide, "line")]', "most = most or 200_000"))
def of_no_limit(hand):
  """While nobody knows how much the model can hold the context names its size, and its bar shows no share."""
  h = filled(hand); h.state(model="far/away", window=0, used=30000); h.rests()
  h.sees("30k", no=["%"]); assert h.own["context_bar"](10) == [("━" * 10, "line")], h.page

@law((CONTEXT, "row_ - 1} if row_", "row_} if row_"), (CONTEXT, "0 if past_of() == int(row_) else int(row_)", "int(row_)"), (CONTEXT, 'if before(lasts) else f"The cache ended', 'if 1 else f"The cache ended'))
def earlier_ones(hand):
  """What the model read before a compact opens whole from its row, left and right go from past to past, and a second press leads back. The cache says what it took and until when it holds."""
  h = filled(hand); h.gives["context 4"], h.gives["context 8"] = [part_in("@ada", "history.append(['@ada', 'Paint it green'])")], [part_in("@ada", "history.append(['@ada', 'Paint it blue'])")]
  h.state(used=30000, cached=20000, written=6000, lasts=h.now + 600, cuts=[[5, h.now - 7200], [9, h.now - 3600]]); h.rests()
  h.clicks("past 9"); h.shows("Paint it blue", "as it stood from", no=["Repair the total", "Cache"])
  h.key("left"); h.shows("Paint it green", "as it stood until", no=["Paint it blue"])
  h.key("right", "right"); h.shows("Repair the total", no=["Paint it"])
  h.clicks("past 5"); h.rests(); h.clicks("past 5"); h.shows("Repair the total", no=["Paint it"])
  h.press("Cache"); assert all(re.search(said, h.page) for said in ("From the cache *20k", "Added to it *6k", "Not cached *4k", "The cache ends at")), h.page
  h.rests(700); h.sees("The cache ended at")

@law((CONTEXT, 's.get("read"), cut_.row if cut_ else 0\n', 's.get("read")\n'))
def after_a_cut(hand):
  """Right after a compact the context shows what stayed, as the next reply will read it, and nothing of what went."""
  h = filled(hand); h.says("It holds"); h.state(used=30000, read=h.row); h.rests(); h.press("Everything"); h.shows("Repair the total")
  h.gives["context"] = [h.gives["context"][0], part_in("past", "history.append(['past', 'Paint it blue'])"), part_in("@ada", "history.append(['@ada', 'Keep the door'])")]
  h.makes("cut", text="Paint it blue", clear=False); h.tells(); h.state(cuts=[[h.row, h.now]]); h.rests(); h.rests()
  h.sees("Keep the door", no=["Repair the total"]); assert h.page.count("Summary of the earlier past") == 2, h.page

@law((WINDOW, 'if v.writes: return struck(one("Input"), name, said)', "if 0: return"), (INPUT, 'keys.on if holder().writes else ""', '""'))
def writes_on(hand):
  """With the context open he goes on writing below it, and what he sends brings the talk back. ctrl+f seeks in the page, and his words stand there after it."""
  h = filled(hand); h.says("It holds"); h.press("Files"); h.rests(); h.types("then tax"); h.key("left", "left", "left"); h.types("the "); h.shows("3 times", "then the tax")
  h.step(["caret", 4, ""]); h.shows("3 times")
  h.key("ctrl+f"); h.types("tax"); h.shows("src/tax.py", "then the tax", no=["3 times"])
  h.key("esc"); h.shows("3 times", "then the tax")
  h.key("enter"); h.shows("It holds", no=["3 times"]); assert [one["text"] for one in h.of("say")] == ["then the tax"], h.page
  h = filled(hand); h.press("Files"); h.types("/mod"); h.rests(); h.key("tab"); assert h.own["draft"].text[:6] == "/model", h.page

# The side.

# The settings and the kits.

SETTINGS = f"{WIDGETS}/settings.py"
def setting(key, title, sort, value, **more): return {"key": key, "title": title, "type": sort, "value": value, "default": value, "about": f"About {title}", "words": {}, "fields": None, "file": None} | more
def settled(hand, *those, **how):
  """A window whose /config stands open with these settings."""
  h = hand(**how); h.settings = [*those]; h.sends("/config"); h.rests()
  return h

@law((WINDOW, "(1 + self.tells - tall(field, room_) - tall(said_, room_))", "0"), (SETTINGS, "None if self.field else text(", "text("))
def still_rows(hand):
  """No row of the settings moves as he goes down, whatever there is to say of the lit one, nor as he changes one, and the lit row stays in sight."""
  h = settled(hand, *[setting(f"n{n}", f"Number {n}.", "red or blue or green" if n == 9 else "number", "red" if n == 9 else 7, about="Long words. " * (n % 3 * 9)) for n in range(40)])
  at = lambda: h.page.split("\n").index(h.line("Number 4.")); was = at()
  for _ in range(9): h.key("down"); assert at() == was, h.page
  h.key("enter"); h.sees("Number 9.", "green"); assert at() == was, h.page
  h.types("bl"); h.key("enter"); h.rests(); assert h.gave("set") == "blue" and at() == was, h.page
  h.key("right"); h.rests(); assert h.gave("set") == "green", h.said
  h.key("end"); h.sees("Number 39.")
  h = settled(hand, *[setting(f"n{n}", f"Number {n}.", "number", 7, about="Long words. " * (n % 3 * 9)) for n in range(7)]); high = lambda: h.own["tall"](h.own["one"]("Config").draw(), 110); was = high()  # it grows up from the input, so its height moves its rows
  for _ in range(6): h.key("down"); assert high() == was, h.page
  h.key("up", "enter"); assert high() == was, h.page

@law((SETTINGS, "in (k, *settings_()):", "in (k,):"), (SETTINGS, "except (LookupError, TypeError)", "except NameError"))
def saved_form(hand):
  """A form that he saves stands as he wrote it, also when the settings came anew before the daemon said yes. Once another window took it away its list stands there."""
  h = settled(hand, setting("own", "Own.", "list of tables", [], fields={"name": {"type": "text", "about": ""}})); held, hears = [], h.hears; h.hears = lambda line: held.append(line) or [] if line["do"] == "set" else hears(line)
  h.key("enter", "ctrl+s"); h.rests(25); h.step(*(["told", one] for one in hears(held[0]))); h.shows("Own. ▸ 1", "name", no=["not saved"])
  h.settings[0]["value"] = []; h.rests(25); h.shows("Own.", "add one", no=["▸ 1"])

@law((WINDOW, "if share <= 0 or", "if 1 or"), (VIEWS, "name != other and me.now - since_ < STOOD", "0"))
def grouped(hand):
  """Each kit stands in the group of what it is now, with how many are on in the head. One that he turns goes there at once, lit and with him on it, as does one that failed, with the reason."""
  h = hand(); row = lambda word: h.page.index(word) if word in h.page else 9 ** 9; sets = lambda **on: [{"key": f"kits.{name}.on", "type": "yes or no", "about": "", "value": now} for name, now in on.items()]
  h.settings = sets(paint=True, draw=False, cut=True, bad=True); h.links({"kits": [h.kit("paint"), h.kit("draw", on=False), h.kit("cut"), h.kit("bad", "1/0")]}); h.sends("/kits"); h.rests()
  h.sees("ZeroDivisionError", "2 on"); assert row("These failed") < row("Bad  ") < row("On here") < row("Cut  ") < row("Paint  ") < row("Draw  "), h.page
  h.types("paint"); h.key("enter"); h.sees("1 on", no=["On here"]); assert h.of("set")[-1]["name"] == "kits.paint.on" and row("Off") < row("Paint  ") and not h.lit(), h.page
  h.key("esc"); h.press("Cut  "); h.sees("just moved");
  h.rests(3); assert h.lit() == "sheet paint", h.lit()

# What he opened, and how the work came out.

@law((WINDOW, 'if (not works if name[:4] == "row " else beside)', "if 1"), (SIDE, 'opens("row side", shows_side if shown else None)', "None"), (SIDE, """ or re.search(r"/projects/[0-9a-f]{12}/", path)""", ""))
def esc_closes(hand):
  """esc closes what he opened last by a key, a command or a press, and that alone: the session, his draft and the page stay. While work runs it closes only what stands beside the talk."""
  h = hand(wide=150, high=60); h.stands("kid"); h.knows(); h.own["goes_to"]("kid"); h.own["goes_to"]("main"); h.says("Change them", "@ada")
  one = h.replies("await asyncio.gather(..)")
  for path in (*(f"{n}.py" for n in range(6)), "/h/projects/0123456789ab/a.md"): h.gives.setdefault("paths", []).append(str(pathlib.Path("/home/ada/room", path))); h.ends(h.begins("write", path, "x", "/home/ada/room", "", by=one), lines=1)
  h.ends(one); h.says("They are changed"); h.rests(20); stood = lambda: (re.sub(r" *(\d+[smh]|\bnow\b)( ago)?", "", h.page.rpartition("\n")[0]), h.furb.view.id, h.draft)
  h.types("half"); h.rests(); start = stood()
  for name in ("f1", "f2", "f3", "f4", "f6", "ctrl+f", "ctrl+p", "ctrl+r", "ctrl+y"):
    h.key(name); h.rests(); assert stood() != start, name
    h.key("esc"); h.rests(9); assert stood() == start, name
  h.key("ctrl+b"); h.rests(); closed = stood(); h.key("ctrl+b"); h.rests(); assert stood() == start; h.key("esc"); h.rests(9); assert stood() == closed, h.page
  h.key("ctrl+b"); h.key(*["backspace"] * 4); h.sends("/context"); h.types("half"); h.rests(); h.press("Changed  6 files"); h.press("Changed 7 files"); h.rests()
  opened = lambda: (h.own["reads"].open, h.own["aside"].files, any(h.own["folds"].values()), h.furb.view.id, h.draft); assert opened() == (True, True, True, "main", "half"), (opened(), h.page)
  one = h.begins("reply"); h.rests(); h.key("esc"); assert opened()[:3] == (True, False, True), opened()
  h.ends(one); h.rests(9); h.key("esc"); assert opened()[:3] == (True, False, False), opened()
  h.key("esc"); assert opened() == (False, False, False, "main", "half"), opened()

@law((PARTS, "controls_of(key_, s) or Said", "Said"), (INPUT, "w[1] * of_rows", "''"), (WORK, "if all(is_held(b.name) for b in those)", "if 0"), (WORK, "[] if len(going_) != 1 or", "[] if 1 or"), (WORK, "ENDS if is_ending(going_[0].name) else", ""))
def acts_at_once(hand):
  """What he asked for stands in his words before the session has done it, and no code that he never wrote. He names a command by its words, and its line says that it stands still."""
  h = hand(); one = h.replies("bash('sleep 60')\nawait bash('sleep 61')"); h.makes("ended", name=one, value=None, code=None, fails=False, lines=0, gone=0, who="second"); h.tells(); h.bash("sleep 60", one); h.bash("sleep 61", one, 2); h.rests(2)
  h.sends("/pause 60"); h.shows("You paused sleep 60", "‖  bash", no=["pause('"])
  h.press("■ stop"); h.rests(); h.sees("sleep 60, sleep 61?")
  h.press("■", 1); h.rests(); h.press("sleep 60?"); h.shows("stopping", no=["stopped", "/stop"])

@law((PARTS, 'his = by and by.kind == "run"', "his = None"), (NEWS, "if isinstance(each, Said) and each.sort in CONTROLS: each =", "if 0: each ="), (PARTS, 'by.who == "furb": return None', "0: return None"), (PARTS, "[-1:] == [True]", "[-1:] == [2]"), (PARTS, "if way_ or row", "if row"))
def no_kit_pause(hand):
  """A call that a kit holds for a moment has no row that says who paused it. One that he paused himself has, and is no news to him. An agent that was put away has none for what never ran."""
  h = hand(); one = h.replies("await write('a.py', 'x')"); held = h.begins("write", "a.py", "x", "/home/ada/room", "", by=one)
  acts = lambda kind, by: (h.makes("call", name=f"{kind}#", kind=kind, by=by, words=[held]), h.tells(), h.rests())
  acts("pause", one); acts("resume", one); h.sees(no=["aused", "oes on"])
  h.deaf = True; h.sends("/pause a.py"); at = h.row; acts("pause", h.begins("run", "pause()", "@ada", "")); h.own["place"].seen = at; h.sees("You paused"); assert not h.own["unseen"](), h.page
  acts("pause", h.begins("run", "pause()", "@ada", "")); assert h.page.count("You paused") == 1, h.page
  h = hand(); acts("stop", h.begins("run", "stop()", "furb", "")); h.sees(no=["stopped"])

@law((INPUT, '(" " * (len("Preparing") - len(word_)), "")', '("", "")'), (INPUT, 'me.now - at >= 1 else " ", "faint")', 'me.now - at >= 1 else "", "faint")'))
def foot_still(hand):
  """What the foot offers keeps its place while the word before it goes from Thinking to Working and gets its seconds."""
  h = hand(); keys_ = lambda: (row := h.foot, row.index("esc esc"))
  one = h.begins("reply"); h.rests(0.1); thinks = keys_(); h.writes(one, "await bash('make')"); h.rests(0.1); works = keys_(); h.rests(3); counts = keys_()
  assert "Thinking" in thinks[0] and "Working" in works[0] and re.search(r"\d+s", counts[0]) and len({thinks[1], works[1], counts[1]}) == 1, (thinks, works, counts)

@law((WORK, " and (b.lasted >= 0.3 or again(0.3))", ""), (PARTS, " and (b := awaited(s.talk)) and (me.now - b.at >= 0.5 or again(0.5))", ""), (SIDE, 'is_his(x) and x.row > s["row"]', "False"))
def no_blink(hand):
  """What is over in a moment lights no line and puts no word over a draft. What he said is work before the state of the session knows of it."""
  lit = lambda: "live" in [one[1].get("fill") for one in nodes(h.tree, "t")]
  h = hand(); h.done(h.replies("await bash('make')")); h.says("Go", "@ada"); h.rests(0.4); assert "Done" not in h.foot, h.foot
  one = h.begins("reply"); h.grows(one, "await bash('ls')\nsay('It holds')\n"); h.bash("ls", one); h.step(far=0.01); h.sees("It holds", no=["A draft"]); assert not lit(), h.page
  h.rests(2); h.sees("A draft"); assert lit(), h.page

@law((INPUT, 'or now_of(in_view())[0] == "works"', ""))
def one_clock(hand):
  """What he sent is work from that key on, though furb has not answered, and the foot, the row at the side and the count say so with one time."""
  h = hand(wide=150); h.ends(h.replies("await bash('make')")); h.rests(9); h.hears = lambda line, hears=h.hears: [] if line["do"] == "say" else hears(line)
  h.sends("Go on"); h.rests(0.1); assert "Preparing" in h.foot and "esc esc" in h.foot and not re.search(r"\d+s", h.foot), h.foot
  h.rests(4); assert "Preparing 4s" in h.foot and re.search(r"main .*4s", h.page) and "1 working" in h.page, h.page

@law((SIDE, "TEMPS.match(path) or", "0 or"), (SIDE, "if n > 40 or not lacks_it", "if 1 or not lacks_it"), (SIDE, 'f":{line}" * (line > 1)', '""'), (SIDE, "if b and b.cut:", "if 0:"))
def what_changed(hand):
  """The side names the files of the project that a write changed and that are still there, no scratch of an agent, and a press opens one at the line that changed."""
  h = hand(); h.brings(reader='@press("file")\ndef _(where): notice(f"at {where}")')
  def writes(path, new="1", old=""): one = h.replies("x"); two = h.begins("write", path, new, "", old, by=one); h.ends(two, lines=1); h.done(one); return h.furb.view.talk.acts[two]
  h.gives["paths"] = ["/home/ada/room/a.py", "/home/ada/far.py", "/tmp/scratch.txt"]; old = "1\n" * 90 + "2"
  h.gives["whole"] = {"words": ["a.py", old + "\n3", "", old]}
  writes("gone.py"); writes("/tmp/scratch.txt"); writes("/home/ada/far.py"); writes("a.py", old[:9], old[:9]).cut = 1; h.rests(5)
  h.sees("Changed  2 files", "far.py", no=["gone.py  ", "scratch"]); h.press("≡ a.py"); h.shows("at ~/room/a.py:92")

@law((WINDOW, "then=is_kept); waits()", "then=is_kept)"))
def draft_on_disk(hand):
  """A draft stands on this disk before furb has it, while a message has no answer: else the window after a kill says the older one over it."""
  h, those, two = hand(), [], lambda x: '"text": "two"' in json.dumps(x)
  def hears(line, heard=h.hears):
    if line["do"] == "note" and two(line): those.append(two(h.asked("waits")))
    return [] if line["do"] == "say" else heard(line)
  h.hears = hears; h.sends("One"); h.types("two"); h.rests(); assert those and those[0], (those, h.asked("waits"))

@law((WINDOW, 'had["at"] + had["took"] + (2', 'had["at"] + (2'), (WINDOW, "not known and why", "why"), (WINDOW, 'min(10 - every, 0) *', '0 *'), (WINDOW, '20, f"look {why}")', "20)"))
def late_look(hand):
  """A look that is late leaves what stood there, says nothing, and is asked again soon, however seldom it is asked. One that fails says so once, and all that fail for one reason stand in one line."""
  h = hand(); asked, hears = {}, h.hears; h.hears = lambda line: asked.setdefault(line["kit"], []).append(line["key"]) or [] if line["do"] == "look" else hears(line)
  gives = lambda kit, how, **told: (h.step(["told", {how: {"key": asked[kit][-1], **told}}]), h.rests(0.2))
  h.brings(**{kit: f'@draws("foot")\ndef _(below): return column(below(), text(look("{kit}", "says", every={5 if kit == "old" else 600}) or "{kit} still looks"))' for kit in ("slow", "old")})
  h.rests(11); gives("slow", "given", value=None); h.sees("slow still looks", no=["cannot look"])
  h.rests(8); assert len(asked["slow"]) == 1, asked
  h.rests(3); assert len(asked["slow"]) == 2, asked
  for kit in asked: gives(kit, "refused", why="no door")
  h.sees("old, slow cannot look: no door"); assert h.page.count("no door") == 1, h.page
  h.rests(25); gives("old", "refused", why="no door"); h.sees(no=["cannot look"])

# Once nothing runs.

@law((RESTS, 'or rested.called: return []', ': return []'), (RESTS, 'if before(rested.at + 2):', 'if 0:'), (RESTS, 'if any(not still(s) for s in works_here()):', 'if works_here():'), (RESTS, 'if me.focused: rested.called = False', 'pass'))
def calls_him(hand):
  """Once all work ended or none can go on while he looks elsewhere, the terminal calls him with what was said last: one time until he looks, and never between two replies."""
  h = hand(); called = lambda: [one["notify"] for one in h.asked("act") if "notify" in one]
  def works(said, away=True): h.step(["focused", "" if away else "1"]); one = h.begins("bash", "make"); h.rests(); h.says(said); h.state(said={"who": "main", "text": said, "at": h.now}); h.ends(one)
  works("The doors are **red**", away=False); h.rests(6); assert not called(), called()
  works("The roof is **blue**"); h.rests(); assert not called(), called()
  h.rests(6); assert called() == ["furb is done: The roof is blue"], called()
  h.begins("bash", "make"); h.ends(h.sessions["main"]["runs"][-1]["name"]); h.rests(6); assert len(called()) == 1, called()
  works("It is open"); h.rests(); h.step(["focused", "1"]); works("It is shut"); h.rests(6); assert called()[1:] == ["furb is done: It is shut"], called()
  h.step(["focused", "1"]); h.step(["focused", ""]); h.state(does="works", last=h.now, why="Not logged in"); h.rests(6); h.rests(6); assert "main cannot go on: Not logged in" in called()[-1], called()

@law((RESTS, 'if hand.twice > me.now: hand.twice = 0.0; return offered[1]()', 'if hand.twice > me.now: hand.twice = 0.0; return'), (RESTS, 'if draft.text or not', 'if not'), (INPUT, 'or now_of(in_view())[0] == "works"', ""))
def twice_esc(hand):
  """Esc twice while nothing runs does what a kit offers there, and the foot says it after the first. One press alone does nothing, nor does one that let go of his draft. Behind a message they stop it."""
  h = hand(); h.brings(back='@draws("esc twice")\ndef _(below): return "go back to the start", lambda: run("went()")'); went = lambda: len(h.of("run"))
  h.key("esc"); h.sees("Press esc again to go back to the start"); assert not went(), h.page
  h.rests(6); h.sees(no=["again to go back"])
  h.key("esc"); assert not went(); h.key("esc"); assert went() == 1, h.said
  h.types("Hel"); h.key("esc", "esc"); h.sees(no=["again to go back"]); assert went() == 1, h.page
  h.state(read=0); h.sends("Go"); h.key("esc", "esc"); assert h.said[-1]["code"] == "stop()", h.said

@law((VIEWS, " and not (v.reads and i.below)", ""), (WINDOW, "self.last * (not self.said)", "self.last"), (WINDOW, 's.to.replace("@people", "")', "s.to"), (WORK, " or a.did", ""))
def reads_first(hand):
  """Where a row of a list has something to read each press opens that alone, and enter acts. What that ran stands in the talk in his words, with no code, and below it what it says."""
  h = hand(); h.brings(doors='class Doors(Sheet):\n  reads = True\n  def rows(self): return [item(name, f"{name} door", does=[("enter", "open it", lambda name=name: run("opens({it})", it=name, says=f"Open the {name} door"))], below=[text(f"It {is_}")]) for name, is_ in (("red", "is shut"), ("blue", "sticks"))]\n@command\ndef doors():\n  """The doors"""\n  show_view("Doors")')
  h.sends("/doors"); h.shows("It is shut", no=["It sticks"])
  h.press("blue door"); h.press("blue door"); h.rests(); assert "It sticks" in h.page and not h.of("run"), (h.page, h.said)
  h.key("enter"); ran = h.of("run")[-1]; assert ran["code"] == "opens('blue')" and h.key("esc") is None, ran
  one = h.begins("run", ran["code"], "@ada", ran["did"]); h.makes("call", name="say#", kind="say", by=one, words=["@people", "", "It is blue"]); h.ends(one); h.tells(last=2); h.shows(no=["everyone", "opens(", "#"]); assert h.page.index("Open the") < h.page.index("It is blue") and h.finds("Open the blue door", 0, True) == "dim", h.page

@law((WINDOW, 'x["row"] and x["row"] + (s.line["do"] == "run")', 'x["row"]'))
def program_once(hand):
  """A program that he sent stands once on the page while it runs, whichever comes first, its row or the word that it was received."""
  for first in (False, True):
    h = hand(); h.says("Good morning"); h.key("ctrl+y"); h.deaf = True; h.sends("make()"); key = next(one["key"] for one in h.asked("send") if one["do"] == "run")
    h.row += 1; kept = ["told", {"kept": {"key": key, "row": h.row}}]
    if first: h.step(kept)
    h.begins("run", "make()", "@ada")
    if not first: h.step(kept)
    h.rests(3); assert h.page.count("make()") == 1, h.page

@law((SIDE, '(s.get("last") or me.now)', 's["last"]'), (SIDE, "while all_[1:] and measured(sum(all_, [])) > wide: all_.pop()", "pass"), (SIDE, ' if measured(counts_) + measured([(key_, "")]) < wide else None', ""), (PARTS, "those, room_ - len(last) - 2", "those"))
def counts_whole(hand):
  """The head of the sessions names each count whole or not at all, and its key goes before the last of them. So does the first row of a narrow window, before the folder loses its name."""
  for wide, row in ((120, "Sessions"), (54, "/room")):
    h = hand(wide=wide); h.stands("a", does="asks", question="Which port?"); h.stands("b", said={"who": "b", "text": "red", "at": h.now + 1}); h.stands("c", does="works", last=0); h.knows(1)
    assert h.line(row).rstrip().endswith("1 asks you  1 unread") and "quiet" not in h.page, h.page

ASIDE = 'class Aside(Page):\n  beside = True\n  def body(self): return [text("It stands beside")]\n@command\ndef aside():\n  """A page beside the talk"""\n  show_view("Aside")\n'

@law((APP, " and v.name != stands_by.away", ""), (APP, '  if keys.on == name: keys.on = ""\n@on("lacks")', '@on("lacks")'))
def app_beside(hand):
  """What stands beside the talk of an app stays while he writes, and goes once he closes it."""
  h = hand(opens={"parts": True}); h.brings(aside=ASIDE); h.step(["draft", "/aside", 6, 1]); h.key("enter"); h.rests()
  h.step(["holds", "Input"]); h.step(["draft", "Hello", 5, 2]); h.rests(); assert h.parts()["view Aside"]
  h.step(["holds", "Aside"]); h.step(["leaves", "Aside"]); h.rests(); assert "view Aside" not in h.parts()

@law((APP, "place.key, place.skip = app.saw = key_, 0", "place.key, place.skip = key_, 0"), (APP, "max(app.most, int(n)) if n else", ""))
def app_place(hand):
  """What he reads in an app stays where his hand left it as more comes, and a newer furb gets as many rows as the app shows."""
  h = hand(opens={"parts": True})
  for n in range(150): h.says(f"row {n}", "@ada")
  h.rests(); talk = lambda: h.parts()["talk"]
  h.step(["older"]); h.rests(); assert len(talk()["rows"]) == 120
  goes = talk()["goes"]; h.step(["sees", talk()["rows"][40]]); h.rests(); h.says("one more", "@bob"); h.rests(); assert talk()["goes"] == goes and "one more" in str(h.parts())
  h.step(["older", "140"]); h.rests(); assert len(talk()["rows"]) == 140

@law((VIEWS, 'key="" if me.parts else key', "key=key"), (VIEWS, 'if not me.parts: made.append(deed("Write in', 'made.append(deed("Write in'), (INPUT, ' if show("usable", c["name"]) is not None', ""))
def app_words(hand):
  """An app names no key of a terminal, nothing that only a terminal does and no command that is nothing there."""
  h = hand(opens={"parts": True}); h.brings(aside=ASIDE + '@draws("usable")\ndef _(below, name): return None if name == "aside" else below'); h.step(["draft", "/", 1, 1]); h.rests(); assert "aside" not in str(h.parts()["draft"]["names"])
  h.step(["draft", "/help", 5, 2]); h.key("enter"); h.rests(); those = str([v for k, v in h.parts().items() if k.startswith("rows ")])
  assert len(those) > 500 and not any(word in those for word in ("⌃", "ctrl+", "$EDITOR", "sidebar"))

@law((IMAGES, "if me.cell else {", "if 0 else {"), (CHOOSE, '("later", "", "orders /later")', '("", "")'), (APP, "v.none_()[2]", "[v.nothing()]"), kits=("choose", "images"))
def app_card(hand):
  """An app shows pictures, its card turns to each question and puts one off, and a list says that furb looks."""
  h = hand(opens={"parts": True}); h.gives |= {"images shown": {"frames": ["a"]}, "bytes": {"data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB"}}
  h.says("![A](a)"); h.asks("b"); h.asks("c"); h.step(["click", "view projects"]); h.rests(5); h.deaf = True; h.step(["seeks", "besi"]); said = str(h.parts()); assert all(one in said for one in ("['i', ", "turns main ask3", "orders /later", "looking for besi")), said

@law((WINDOW, "me.focused or not me.parts", "True"), (APP, 'is_many(q) or q.form.get("final")', "is_many(q)"), (APP, "for q in questions():", "for q in questions()[:1]:"), (APP, "rested.called and rested.at", "rested.called"))
def app_calls(hand):
  """What calls for him stands in an app until somebody answered it, with no answer where nobody can undo it, and that all work ended until he looks or more begins."""
  h = hand(opens={"parts": True}); h.goes("two"); h.goes("main"); h.step(["focused", ""]); calls = lambda: {one["says"][:12]: one.get("answers") for one in h.parts()["calls"]}
  one = h.begins("reply", "opus/high"); h.asks("Ship it?", kind="yes", to="two"); last = h.asks("Drop it all?", kind="yes", final=True); h.rests(); assert [len(calls()[said]) for said in ("Ship it?", "Drop it all?")] == [2, 0]
  h.step(["click", calls()["Ship it?"][0][1]]); h.rests(); assert h.gave("answer") is True and [*calls()] == ["Drop it all?"]
  h.ends(last, value=True); h.ends(one); h.rests(20); h.rests(20); assert [*calls()] == ["furb is done"]
  h.begins("reply", "opus/high"); h.rests(); assert not calls()

@law((WORK, 'if b.kind == "look" and b.words[1:]:', 'if b.kind == "look":'))
def look_early(hand):
  """A look of a kit that the window hears of before its row draws as any other work, and no part of the window fails."""
  h = hand(); h.says("Go", "@ada"); one = h.begins("reply"); h.rests()
  h.state("main", runs=[*h.sessions["main"]["runs"], {"name": "look99", "by": one, "since": h.now, "line": 1, "text": "providers", "to": "", "limit": None, "usual": None, "stuck": None}])
  h.rests(); assert "failed" not in h.page, h.page

@law((WINDOW, "+ 600)", "+ 1e9)"), (WINDOW, "me.spent = 0  # it", "pass  # it"), (WINDOW, "min(me.spent / 3e7, 20)", "0"), (WINDOW, "0.1 if me.far or alone_", "0.1 if me.far"))
def untouched(hand):
  """A window that nobody touched for ten minutes draws the more seldom the more a frame takes, that of an app too. A question and each act of his show at once."""
  for parts in (False, True):
    h = hand(opens={"parts": parts}); h.n, me = 10**9, h.furb.me; h.begins("reply"); h.rests(610); at = me.drawn; h.rests(15); assert me.drawn == at and h.asked("pace")[-1] == 0.1
    h.rests(9); assert me.drawn > at
    for f in (lambda: h.asks("Which?"), lambda: h.key("down")): h.rests(0.2); at = me.drawn; f(); assert me.drawn > at

if __name__ == "__main__": prove()
