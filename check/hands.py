"""hands: what a key, a press or a word of a person does in the window: the widgets alone in front of a small daemon, with no session or build.

uv run -q --no-project -p 3.14 python -B check/hands.py [--once] [LAW ..]    --once plays no planted fault, and says which one lost its place

A law acts as he does, `h.key("ctrl+p")`, `h.types("go")`, `h.press("Send")` for a text that he sees, and looks at `h.page`, `h.draft` and `h.said`. What `h.gives` holds is asked once and kept for its time: after a change of it `h.rest(70)`. With each
fault that stands over it, as `@law((FILE, old, new))`, it is red. A story says that the whole furb does a thing, and a law that a key at a wrong moment does no harm. A kit outside plays its own by `hands.prove(LAWS)` in its check.py."""
import ast, builtins, dis, functools, itertools, json, multiprocessing, os, pathlib, re, sys, time, tomllib, traceback, types

ROOT = pathlib.Path(os.environ.get("STILL") or pathlib.Path(__file__).resolve().parents[1])
WIDGETS = "crates/furb-client/widgets"
INPUT, VIEWS, PARTS, WINDOW, WORK, SIDE, NEWS, STOPS, RESTS = (f"{WIDGETS}/{name}.py" for name in ("input", "views", "widgets", "window", "work", "side", "news", "stops", "rests"))
CHOOSE, CONTEXT, WAYS, TIPS, APP, IMAGES = "kits/choose/window.py", f"{WIDGETS}/context.py", f"{WIDGETS}/ways.py", f"{WIDGETS}/tips.py", f"{WIDGETS}/parts.py", "kits/images/window.py"
LAWS, compiles = [], builtins.compile
def drawing(): return [*sorted((ROOT / WIDGETS).glob("*.py")), *sorted(ROOT.glob("kits/*/window.py"))]  # each file that draws
kept = functools.lru_cache(None)(compiles)  # each hand reads the same texts, but for the one that a fault changed
builtins.compile = lambda text, name, mode="exec", *x, **more: (kept if isinstance(text, str) and not x and not more else compiles)(text, name, mode, *x, **more)

def law(*faults, kits=()):
  """A law, the faults that it has to see, without those that a day of check/stories.toml sees, and the kits that are on: those of the tree by name, any other by its folder."""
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
    self.rest()
  @staticmethod
  def kit(name, window="", **more): return {"name": name, "title": name.capitalize(), "about": "A kit", "on": True, "window": window, "settings": {}, "folder": ""} | more
  def links(self, *told):
    """The link stands, for the first time or again. A kit of a law comes by brings(): a door that a law opens by own["draws"] is heard by nobody."""
    self.deaf = False
    self.step(["linked"], *(["told", one] for one in ({"hello": {"you": "@ada", "owner": True, "build": "b", "root": "/furb", "home": "/home/ada", "now": self.now, "zone": 0}}, {"notes": self.notes}, {"people": [{"name": "@ada", "may": "command", "here": True, "faces": 1, "gone": 0}]}, *told)))
  def brings(self, **kits):
    self.links({"kits": [self.kit(*each) for each in kits.items()]}); self.rest()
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
    page = self.page; wrong = [w for w in words if w not in page] + [w for w in no if w in page]; assert not wrong, f"{wrong}\n{page}"
  def shows(self, *words, no=()): self.rest(); self.sees(*words, no=no)
  def goes(self, name):
    if name not in self.sessions: self.stands(name); self.state(name)
    self.own["goes_to"](name); self.rest()
  def clicks(self, on, since=1): self.step(["click", on, 1, 1, since])
  def press(self, said, n=0): self.clicks(self.finds(said, n))
  def rest(self, far=1.0): self.step(far=far / 2); self.step(far=far / 2)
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
    """The page as text, where no row wraps: a law on a height asks h.own["tall"](node, columns). What no act of his brought, as a rest of the pointer, is drawn five times a second at most: h.rest() stands before it."""
    return "\n".join("".join(one[0] for one in row).rstrip() for row in drawn(self.tree)).replace("\u00a0", " ")
  @property
  def feed(self): return nodes(self.tree, "f")[0][1]
  @property
  def foot(self): return self.page.rstrip().rpartition("\n")[2]
  def lit(self):
    return next((node[1].get("on") for node in nodes(self.tree, "tcr") if node[1].get("fill") == "mark"), None)
  @property
  def draft(self): return self.own["whole"]()
  # What the daemon knows.
  def stands(self, name, **words):
    self.sessions[name] = {"id": name, "name": name, "project": "p", "folder": "/home/ada/room", "top": "/home/ada/room", "by": "@ada", "does": "rests", "why": "", "since": self.now, "began": self.now, "born": self.now, "last": self.now, "first": "", "said": None, "question": "", "model": "opus/high", "used": 1000, "cached": 0,
      "window": 200000, "cost": 0.0, "cwd": "/home/ada/room", "runs": [], "asks": [], "owes": [], "held": [], "clock": None, "commands": [], "row": 0, "read": 1 << 30, "unread": [], "cuts": []} | words
  def knows(self, far=0): self.step(["told", {"sessions": [self.brief(name) for name in self.sessions]}]); far and self.rest(far)
  def brief(self, name): return {k: v for k, v in self.sessions[name].items() if k not in ("cwd", "runs", "asks", "owes", "held", "clock", "commands", "row", "read", "unread", "cuts")}
  def state(self, name="main", **words):
    if "asks" in words: words["question"] = "".join(q["text"] for q in words["asks"][:1])
    self.sessions[name].update(words, row=self.row)
    self.step(["told", {"state": self.sessions[name]}], ["told", {"sessions": [self.brief(name)]}])
  def makes(self, did, to="main", **words):
    self.row += 1
    self.rows.setdefault(to, []).append({"row": self.row, "at": self.now, "cause": self.row, "key": "", "left": 0, "did": did, **{k: v.replace("#", str(self.row)) if k == "name" else v for k, v in words.items()}})
    return self.row
  def tells(self, to="main", last=1): self.step(["told", {"rows": {"in": to, "rows": self.rows[to][-last:]}}])
  def begin(self, kind, *words, by="", line=1, to="main", text=""):
    row = self.makes("call", to, name=f"{kind}#", kind=kind, by=by, line=line if by else None, words=[*words])
    self.tells(to)
    self.state(to, does="works", since=self.now, began=self.now if self.sessions[to]["does"] == "rests" else self.sessions[to]["began"], runs=[*self.sessions[to]["runs"], {"name": f"{kind}{row}", "by": by, "since": self.now, "line": line, "text": text or str([*words, ""][0])[:200], "to": "", "limit": None, "usual": None, "stuck": None}])
    return f"{kind}{row}"
  def ends(self, one, value=None, to="main", **words):
    self.makes("ended", to, **{"name": one, "error": "", "value": value, "code": None, "fails": bool(words.get("error")), "stopped": "", "lines": len(value.split("\n")) if one[:4] == "bash" and isinstance(value, str) else 0, "gone": 0, "who": "", **words})
    self.tells(to)
    left = [run for run in self.sessions[to]["runs"] if run["name"] != one]
    self.state(to, runs=left, **({"does": "works"} if left else {"does": "rests", "since": self.now}), asks=[ask for ask in self.sessions[to]["asks"] if ask["name"] != one])
  def done(self, one, *value, **words): self.ends(one, *value, **words); self.rest()
  def bash(self, command, by, line=1): return self.begin("bash", command, "", 600, ".", None, by=by, line=line)
  def changes(self, path):
    one = self.begin("reply"); self.writes(one, f"await write({path!r}, '1')"); two = self.begin("write", path, "1", by=one); self.ends(two, lines=1); self.ends(one)
  def writes(self, one, code, to="main"): self.makes("wrote", to, name=one, text=code); self.tells(to)
  def grows(self, name, more, at=0): self.step(["told", {"grows": {"in": "main", "name": name, "from": at, "text": more}}]); self.rest()
  def replies(self, code):
    one = self.begin("reply"); self.writes(one, code); return one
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
    all_ = {}
    for one in self.asked("act"): all_ |= one.get("parts", {}) if isinstance(one, dict) else {}
    return {key: said for key, said in all_.items() if said is not None}
  def line(self, word): return next((r for r in self.page.split("\n") if word in r), "")
  def gave(self, do): return self.of(do)[-1]["value"]

def fault(f, kits, change=()):
  made = []
  try: f(lambda **how: made.append(Hand(change, kits, **how)) or made[-1])
  except Exception as why:
    if type(why) is LookupError: raise  # a planted fault that lost its place
    at = [one for one in traceback.extract_tb(why.__traceback__) if one.name == f.__name__][-1]
    return f"{pathlib.Path(at.filename).name}:{at.lineno}: {'' if isinstance(why, AssertionError) else type(why).__name__ + ' '}{str(why) or made and made[-1].page + str(made[-1].said)}"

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
  """The names that a file of a window reads and nobody gives it, which would fail only once drawn: window.py sees its own, a kit those of window.py, the other files of furb all."""
  codes = lambda code: [code, *[inner for one in code.co_consts if isinstance(one, types.CodeType) for inner in codes(one)]]
  names = lambda file, *ways: {(one.argval, line) for code in codes(compile(file.read_text(), str(file), "exec")) for line, one in lined(code) if one.opname in ways}
  def lined(code):
    line = 0
    for one in dis.get_instructions(code): line = one.positions.lineno or line; yield line, one
  own = {file: {name for name, _ in names(file, "STORE_NAME", "STORE_GLOBAL")} for file in drawing() if file.name != "kernel.py"}
  first, all_ = own[ROOT / WINDOW], set().union(*(those for file, those in own.items() if file.parent.name == "widgets"))
  return sorted(f"{name} at {file.relative_to(ROOT)}:{line}" for file, those in own.items() for name, line in names(file, "LOAD_NAME", "LOAD_GLOBAL") if name not in (those if file == ROOT / WINDOW else all_ if file.parent.name == "widgets" else first | those) and not hasattr(builtins, name) and name[:2] != "__" and (name, file.name) != ("settings", "window.py"))  # each kit has its own settings

def judged(n):
  """What breaks the law of this place, or which of its faults it does not see."""
  (f, faults, kits), once = PLAYED[n], "--once" in sys.argv
  if why := fault(f, kits): return f"RED {f.__name__} | {f.__doc__}\n{why}"
  blind = [one for one in faults if (one[1] not in (ROOT / one[0]).read_text() if once else not fault(f, kits, [one]))]
  return f"BLIND {f.__name__}: it does not see {blind or 'any fault, since none is planted'}" if blind or not faults else ""

def prove(laws=LAWS):
  """Plays these laws, or those that the command names, and says of each one that broke what stood there."""
  asked, begun, bad, once = [one for one in sys.argv[1:] if one[0] != "-"], time.monotonic(), 0, "--once" in sys.argv
  if both := twice(): sys.exit(f"RED one name for two things: {', '.join(both)}. Whoever calls it gets the later one")
  if at := early(): sys.exit(f"RED what is not there is read all the same at {', '.join(at)}. Write [..] if x else [], in place of [..x[0]..] * bool(x)")
  if lost := unknown(): sys.exit(f"RED nobody gives these names to the file that reads them: {', '.join(lost)}")
  global PLAYED
  if not (PLAYED := [one for one in laws if not asked or one[0].__name__ in asked]): sys.exit(f"no law has the name {asked}: {', '.join(one[0].__name__ for one in laws)}")
  with multiprocessing.get_context("fork").Pool(4) as pool:  # no law needs what another one left, and on a Mac a fork costs what it saves
    for said in filter(None, (pool.imap if sys.platform == "linux" and not once else map)(judged, range(len(PLAYED)))): bad += 1; print(said, flush=True)
  print(f"{len(PLAYED)} laws of the hand, {'whose faults still have their place' if once else 'each with its planted faults'}, {bad} red, in {time.monotonic() - begun:.1f} s")
  sys.exit(bool(bad))

# What he writes.

@law((INPUT, 'draft.text or fills(said)', 'pass'))
def refused(hand):
  """An answer that the session refuses comes back into the input, and never over what he writes by then."""
  h = hand(); h.asks("Which name?"); h.rest()
  h.hears = lambda line, hears=h.hears: [{"refused": {"key": line["key"], "why": "somebody answered first"}}] if line["do"] == "answer" else hears(line)
  h.sends(" Lantern")
  assert h.draft.strip() == "Lantern" and "somebody answered first" in h.page

@law((INPUT, ', gives(q) == "words"', ""), (INPUT, ' else "fill', ' else "'))
def enter_gives(hand):
  """While a question waits, the card, the input and the foot agree on what enter does: send what he began before it, give a lit answer and keep his draft, or give the words that he wrote after it."""
  h = hand(); two = [{"value": one, "label": one, "said": f"It is {one}"} for one in ("red", "blue")]
  h.types("half"); one = h.asks("Which one?", *two, free=True); h.rest()
  h.sees("the question stays open", no=["Submit"]); assert "send" in h.foot and not h.lit()
  h.press("blue"); h.sees("with “blue”, your message stays here", "Submit"); assert "answer" in h.foot
  h.types("x"); h.sees("the question stays open"); assert not h.lit()
  h.key("backspace", "enter"); assert h.gave("answer") == "blue" and h.draft == "half" and not h.of("say")
  h.key("ctrl+c"); one = h.asks("And now?", *two, free=True); h.rest()
  assert all(node[1].get("fill") for node in nodes(h.tree, "tcr") if str(node[1].get("on")).split(" ")[0] in ("answer", "ownwords"))  # the whole row takes the press
  h.types("neither"); h.sees("Your own answer", "Submit")
  h.key("enter"); assert h.gave("answer") == "neither"

@law((INPUT, "if hasty(q) and not marks:", "if hasty(q):"), (INPUT, "if hasty(q) and not he_lit(q)", "if 0"), (INPUT, "; chosen(q)\n@press", "; sends()\n@press"))
def as_marked(hand):
  """A mark counts at once, as an app shows it. A second tap on Answer gives the next question nothing."""
  for marks in 1, 0:
    h = hand(); one = h.asks("Which?", *[{"value": one, "said": one} for one in "ab"])
    [h.clicks(f"{step} main {one} 2") for step in ("answer", "submits")[not marks:]]
    assert [each["value"] for each in h.of("answer")] == ["b"] * marks

@law((INPUT, ' if k[0] != "esc esc"', ""), (INPUT, '"tab"), line_] if q', '"tab"), *palette_, line_] if q'))
def three_keys(hand):
  """Below a question stand three keys at most, before he writes and after, and none of them stops the work."""
  h = hand(wide=70, high=55); h.begin("reply"); h.asks("Which one?", "Postgres", "SQLite", free=True); h.rest()
  for said in ("", "neither of them"): h.types(said); assert "answer" in h.foot and not re.search("stop|palette", h.foot)

@law((PARTS, 'plate(column(*told_), "fill", soft=False)', "column(*told_)"), (PARTS, 'column("", told_) if told_ and not middle_ else None', "None"), (PARTS, "middle_, told_ = both_, None", "pass"), (INPUT, '" " * bool(draft.text[:draft.caret][-1:].strip()) + ', ""), (INPUT, 'r" +(?=[^\\s#]|$)" if draft.python else ', ""))
def for_whom(hand):
  """A press on whom his words go to lists the others first, and keeps what he wrote. With nobody else it says so, and writes nothing. A decorator names nobody."""
  h = hand(); h.gives["paths"] = ["src/", "a.py"]; h.says("Hi"); h.clicks("others"); assert not h.draft
  assert re.search(r'"lift": true.{0,150}"fill": "fill".{0,300}no other session', json.dumps(h.tree))
  assert "no other session" in json.dumps(h.feed.get("clear")); h.sends("/sessions"); assert 0 < h.page.find("no other session") < h.page.find("esc ×")
  h.key("esc")
  h.stands("judge"); h.knows(); h.types("look at it"); h.clicks("others"); assert 0 < h.page.find("◇ judge") < h.page.find("src/")
  h.key("enter", "end"); h.press("@ files"); assert h.draft == "@judge look at it @" and "src/" in h.page
  h.key("ctrl+y"); assert not h.own["addressed"]("@judge\ndef f(): 0")[0]

@law((WORK, r"(?!\d[\d,.]* total\Z)", ""))
def names_all_work(hand):
  """The sum of a wc is no result of what the row names."""
  h = hand(); one = h.replies("await bash('make')\nawait bash('wc -c docs/*')")
  for n, said in enumerate(("make", "wc -c docs/*"), 1): h.ends(h.begin("bash", said, by=one, line=n), "128533 total")
  h.ends(one); h.shows("Ran make", no=["128533"])

@law((PARTS, 'paged(show("asks in a row", questions()[0])) if questions() else ', ""), (INPUT, ' keys.on = ""\n  takes_keys(key_)', " pass"))
def in_a_row(hand):
  """While a list has the page a question is one row over it, and a press there brings its card."""
  h = hand(); h.asks("Which one?", "Postgres", "SQLite"); h.furb.show_view("Context"); h.rest()
  h.sees("Which one?", no=["SQLite"])
  h.press("Which one?"); h.shows("SQLite")

@law(("crates/furb-client/widgets/widgets.py", '(s.get("does") == "halted")', "0"), ("crates/furb-client/widgets/widgets.py", "else me.why * (", "else me.why * 0 * ("), ("crates/furb-client/widgets/widgets.py", '"" if halts() else show(', "show("))
def says_why(hand):
  """A session that does not open and a daemon that refuses his home say why whole, with what he can do at the end, and nothing claims to load."""
  h = hand(); why = "Another furb made this, with the version 99, and this one knows 101 alone. Nothing was changed. To begin anew move `index` out of ~/h"
  h.state(does="halted", why=why); h.shows("out of ~/h", no=["What should we work on"])
  h = hand(); h.furb.view.talk.come = False; h.step(["lost", why]); h.deaf = True; h.rest(3); h.sees("out of ~/h", no=["Loading"])

@law((INPUT, 'if other_["turn"] <= draft.turn: return', "pass"), (INPUT, 'if not mine["text"].startswith(said_): ', ""), (INPUT, 'dict.__setitem__(mine, "', 'mine.__setitem__("'), (INPUT, "if me.notes[at] is there: ", ""), (INPUT, "draft.text and (", "0 and ("), (INPUT, "not draft.text or (other", "(other"), (INPUT, ", me.touched)", ", 0)"), (INPUT, "max(draft.born, ", "max(0, "), (WINDOW, "; me.saved *= bool(v)", ""))
def elsewhere(hand):
  """His draft stands in each open window and is over in each, before the words arrive that it became. Of two apart the one that he began after his last act in a window goes on there, and the other waits one key up."""
  tells = lambda notes, *to: [one.step(["told", {"notes": notes}]) for one in to]
  h, o, p = hand(), hand(), hand(); h.types("one plan"); h.rest(); was = {**h.notes}; o.now = h.now; o.key("left"); tells(was, o)
  n = hand(notes={**was}); assert n.draft == o.draft == "one plan"
  n.types(", and more"); n.rest(); tells(n.notes, h); tells(was, h); assert h.draft == "one plan, and more"
  h.types("!"); h.key("enter"); tells(h.notes, n, o); o.key("up"); assert (n.draft, o.draft) == ("", "one plan, and more!")
  n.rest(); n.types("my own"); n.rest(); was = {**n.notes}; h.now = n.now; h.types("another"); tells(h.notes, n, o); assert n.draft == "another" and n.notes == was
  tells(was, h, o); assert "my own" in str(h.notes) and o.draft == "another"
  p.types("an"); tells(p.notes, n); n.key("up"); assert n.draft == "my own"
  n.types("!"); h.types("?"); h.key("ctrl+u"); assert not h.notes["window.main"]["draft"]["text"]; h.types("late"); h.rest(); n.now = h.now; n.types("?"); tells(h.notes, n); assert n.draft == "my own!?"
  n = hand(notes={**h.notes}); n.types("??"); n.rest(); h.deaf = True; h.types("!"); tells(n.notes, h); assert h.draft == "late!"

@law((INPUT, "why and whole() == said", "0"))
def late(hand):
  """What he wrote to a question that somebody else answered first goes nowhere until he says so once more."""
  h = hand(); one = h.asks("Ship it?", kind="yes"); h.rest(); h.types("yes"); h.ends(one, False)
  h.key("enter"); assert not h.said and h.draft == "yes" and "is over" in h.page
  h.key("enter"); assert h.of("say")[-1]["text"] == "yes"
  one = h.asks("Ship it?", kind="yes"); h.rest()
  h.hears = lambda line, hears=h.hears: h.ends(one, False) or [{"refused": {"key": line["key"], "why": "it is over"}}] if line["do"] == "answer" else hears(line)
  h.sends("yes"); h.key("enter"); assert len(h.of("say")) == 1

@law((INPUT, 'why: notice(f"The ', '0: notice(f"The '), (INPUT, ", True)", ")"), (RESTS, " + 30", ""), (RESTS, ".touched", ".near"), (RESTS, "or me.marks ", ""), (RESTS, "me.newer != me.tries and", ""), (INPUT, "me.tries and is_used()", "0"), (WINDOW, ', "draft"', ""), ("kits/store/window.py", "me.now + 60  #", "0  #"), kits=("store",))
def stays(hand):
  """A window takes the newest furb once that drew a page, else it stays with his draft and says why: by itself after half a minute untouched with nothing open, and none twice."""
  h = hand(); h.types("a long plan"); h.key("f7"); goes = lambda: [one is True for one in h.asked("anew")]
  h.step(["ended", "anew", "dyld: Library not loaded"]); assert goes() == [True] and "dyld" in h.page and h.draft == "a long plan"
  h = hand(); h.step(["told", {"newer": "b"}]); h.types("a plan"); h.step(["marked", [["a row", False, 0, 0]]]); h.rest(60); assert not goes()
  h.key("left"); h.furb.me.near = 2e9; h.rest(31)
  h.types("x"); h.step(["ended", "anew", ""]); h.rest(31); h.step(["ended", "anew", "torn"]); assert goes() == [True, True] and h.draft == "a plaxn"
  h.step(["told", {"newer": "c"}]); h.rest(); h.step(["ended", "anew", ""]); assert goes() == [True, True, True, False] and h.of("restart")
  h = hand(opens={"parts": True}); h.step(["told", {"newer": "b"}])
  for n in range(40): h.step(["draft", "a" * n, n, n + 1]); h.rest(1)
  assert not goes()  # what he types in an app is his hand too
  h = hand(); h.gives["store newest"] = {"got": "/v2"}; h.rest(20); h.press("install"); h.step(["told", {"newer": "b"}]); h.rest(); assert goes() == [True]

@law((WINDOW, "not_yet(): ", "0: "), (WINDOW, "=me.now + 0.6 ", "=0.0 "), (WINDOW, ", 0.0,", ", me.held,"))
def one_page(hand):
  """A window draws no page before its session is there, so what stood on the terminal stays. It waits 0.6 s at most, and never once he types."""
  h = hand(opens={"session": "main"}); assert "What should we work on" in str(h.first)
  def begins(): h.furb.me.drawn, h.furb.me.held, h.furb.view.talk.come, h.tree = 0.0, h.now + 0.6, False, None; h.step(far=0.1); assert not h.tree
  begins(); h.step(far=0.6); assert h.tree
  begins(); h.types("a"); assert h.tree

@law((WORK, "(full) and ", "(full) or "), (PARTS, 'dim" * bool(s.quiet)', '"'), (WORK, "= never_sure(a, t)", "= True"), (WORK, "bool(texts_) and", "0 and"), (WINDOW, 'not state("place").key', "0"))
def comes(hand):
  """A long text that a program says later comes as its words, quietly, and as the answer once its say() stands there. Where he saw but half of it the page begins with it still. Code comes as code."""
  h = hand(); h.sends("Go"); one = h.begin("reply"); text = "# A cart\nA picture helps **a person** see that this is the right thing, and\nthen he reads `price` and all that stands beside it in the row.\n"
  code = 'essay = """' + text; h.grows(one, code); h.lies()
  assert not any(sign in h.page for sign in ("**", "essay", "Writing code")) and "dim" in h.finds("helps", look=True)
  h.grows(one, code + '"""\nsay(essay)'); h.sees(no=["say(", "Not said yet"]); assert "dim" not in h.finds("helps", look=True)
  h.writes(one, code + '"""\nsay(essay)'); h.speaks(text, by=one, line=5); h.tells(); h.done(one)
  assert h.feed["first"] and h.page.count("helps") == 1
  two = h.begin("reply"); h.grows(two, 'page = """def area(x):\n  return cost(x) + 1\n\nclass Row:\n  high = area(3)\n  wide = area(high)\n"""\n'); h.sees("Writing code", "return cost(x)")
  h = hand(); h.speaks("Blue", by=h.replies('make()\nsay("Blue")'), line=2); h.tells(); assert h.page.index("make") < h.page.index("Blue")

@law((WORK, "FROM_ROOT.sub(lambda m: tailed(m[0], 26), ", "str("), (WINDOW, '[max(0, kept.find("/", 0, -1)):]', ""), (WORK, 'some[0].kind == "look"', "0"), (WORK, "or re.search", "or 0 and re.search"), (WORK, 're.sub(r"\\[\\d[\\d;:]*m(?!\\])", "", plain(said))', "plain(said)"))
def in_words(hand):
  """A row of finished work says it in the words of a person: no shell, no command of a kit for itself and no failure where a pipe had enough."""
  def did(kind, program_, *words, **ended):
    h = hand(); one = h.replies(program_)
    h.ends(h.begin(kind, *words, by=one), **ended); h.done(one); return h.page
  runs = lambda said, **ended: did("bash", "r = await bash(..)", said, "", 600, ".", None, **ended)
  for said, value, code, has, lacks in (
    ("make", "[1;31m1 failed[0m, 11 passed", 1, "1 failed, 11 passed", ("[0m",)),
    ("cat /opt/shop/archive/2024/notes.md", "", None, "cat …/archive/2024/notes.md", ()),
    ("ls; cat docs", "docs\ncat: docs: Is a directory\nerrors.py", 1, "exit 1: cat: docs: Is a", ())):
    page = runs(said, value=value, code=code); assert has in page and not any(one in page for one in lacks)
  h = hand(); one = h.replies("t = await read('b.md')\nawait write('a.md', t)")
  h.ends(h.begin("read", "b.md", ".", by=one), value="x"); h.ends(h.begin("write", "a.md", "x", ".", "", by=one, line=2), value="x", lines=1); h.done(one)
  h.sees("Changed a.md"); assert h.page.index("a.md") < h.page.index("b.md")
  h = hand(); one = h.replies("await skill('tone')")
  for name in "ab": h.ends(h.begin("look", "skills", "text", [name], by=one), value="x")
  h.ends(one); h.shows("Used skills")

@law((WORK, 'click twice to stop it", acts=True', '"'), (WINDOW, " and sure.of != name", ""), (WINDOW, 'x[0] not in ("enter", sure.of)', "0"))
def just_moved(hand):
  """What would stop or send something takes no press in the moment when it came under the hand, and says so. A second click on what the first one asked about needs no wait, and it asks until he does something else."""
  h = hand(); one = h.replies("await bash('sleep 60')"); h.bash("sleep 60", one); h.rest(2)
  h.clicks(f"stop {one}", 0.1); h.sees("just moved", no=["sleep 60?"])
  h.clicks(f"stop {one}", 0.5); h.key("left"); h.sees(no=["sleep 60?"])
  h.clicks(f"stop {one}", 0.5); h.rest(9); h.sees("sleep 60?"); h.clicks(f"stop {one}", 0.1); h.sees(no=["sleep 60?"])

@law((WINDOW, 'said[:1] == "/" and', "0 and"), (WINDOW, '(state("draft").text and " ") + ', ""), (VIEWS, "over, slash, hint, empty = ", "over, _, hint, empty = "), (INPUT, 'hand.quit = "Closing", 0, 0', 'hand.quit = "Closing", 0, me.now + 2'))
def leads_out(hand):
  """A / in a list begins a command, behind what his draft holds, but where a path is sought. One esc closes a list that has words in it too, and the foot says how he answers what a closing window asks."""
  h = hand(); h.types("wait"); h.key("ctrl+p"); h.types("conf"); h.key("esc"); h.sees("wait", no=["Go to"])
  h.key("ctrl+p"); h.types("/config"); h.sees("wait /config", no=["Go to"])
  h = hand(does="works"); h.own["show_view"]("Projects"); h.types("/tmp"); h.sees("Start in"); h.key("esc"); h.key("ctrl+c"); h.key("ctrl+c"); h.sees("Before this window closes", no=["again to close"])

@law((WINDOW, "if not {*w[:1]} <= {*had.names}: ", ""))
def stopped_agent(hand):
  """After a stop its row names the agent that it was about, and a press leads there, where all that it knows still stands."""
  h = hand(); h.stands("judge"); h.knows(); one = h.replies("await ask(str, 'Which?', 'judge')"); asked = h.begin("ask", "judge", "str", "Which bound holds?", by=one)
  for at in 0, 1: h.makes("call", name="stop#", kind="stop", by="", line=None, words=[asked], cause=h.row + 1 - at)  # it ends by its own name what waits for it too
  h.tells(last=2); h.done(one, error="it was stopped", stopped="@ada")
  assert h.finds("Open judge to go on from there") == "goes judge"

@law((WORK, 'f"open {name}|")', '"")'), (WORK, "\\A[a-z]+", "9"), (WORK, "whole_ - room) > 0", "0)"), (WORK, " - 5 - len(name_)", ""), (WORK, "(closer(node)", "(node"),
  (WORK, 'begun_by(those[0], most) if those else ""', '""'), (WORK, "if s and rows[at - 1] is not s", "if s"))
def one_row(hand):
  """All work between two answers is one row: its purpose, or the words that began it where they do not stand right above, what ran, and what the last command said. One that failed leads to the next try, which opens with as much air above it as below."""
  h = hand()
  def works(program_, run, ok=None, **ended):
    one = h.replies(program_); h.ends(h.begin("bash", run, "", 600, ".", ok, by=one, line=2), **ended); h.done(one)
  works("r = 0\nr = await bash('ls nowhere')", "ls nowhere", [0], fails=True, value="no such folder", code=1); works("r = 0\nr = await bash('ls nowhere .')", "ls nowhere .", value="a.py", code=0); h.says("It is here")
  h.press("Ran 2 commands", 0); h.deaf = True; h.press("retried"); h.deaf = False; assert h.lit() == h.finds("ls nowhere .")
  assert h.page[h.page.rindex("retried"):h.page.rindex("Ran ls")].count("\n") == 2
  works("# Build it\nr = await bash('make')", "make", value=""); works("# Try it\nr = await bash('make test')", "make test", value="7 passed")
  h.sees("Build it, then try it   ran make, make test", "7 passed")
  works("# Put it in\nr = await bash('git')", "git commit -m 'fix: the price holds the tax'", value=""); assert "The price holds the tax   ran make, make test and git commit" in h.page.replace("make test, git", "make test and git")
  h = hand(wide=40); one = h.replies("t = await read('a')"); h.ends(h.begin("read", "/opt/shop/letters/AGENTS.md", ".", by=one), value="x"); h.done(one); h.sees("/AGENTS.md", no=["/opt"])
  h = hand(wide=60); one = h.replies("# The quotes of all shipped skills are read anew\nawait write('a')"); h.ends(h.begin("write", "quote_all_skills.py", "x", ".", "", by=one, line=2)); h.done(one); assert len(h.line("quote_all_skills.py")) <= 54
  h = hand(); h.says("Paint the door", "@ada"); works("r = await bash('ls')", "ls", value="a.py"); h.sees("Ran ls", no=["“"]); h.says("I look"); works("r = await bash('make')", "make", value=""); h.sees("“Paint the door”   ran make")

@law((WORK, "if b.error or way_(b) not in known_", ""), (WORK, " and not wrote_[0].cut", ""), (WORK, "some.pop()\n", "break\n"), (WORK, " or agent_of(b)]", "]"), (WORK, "if asked_[1:]", "if 0"), (WORK, "if last_line(those[-1]) else []", "* 0"), (WORK, "all(b.exit == 0 for b in runs_)", "0"),
  (WORK, 'any(map(shown, p.acts)) for p', "1 for p"), (WORK, "n < last_ and", "0 and"), (WORK, 'OPTIONS.sub("", code_)', "code_"), (WORK, "cut=not (one_ or", "cut=not ("), (WORK, "all(map(asks_me, those))", 'all(b.kind == "ask" for b in those)'))
def says_itself(hand):
  """A closed row needs no press: it shows a small change once it is here whole, what each of several agents found, whether all went well and how far a stopped command came. What failed is red until its agent does more than speak, and what runs is read whole, without the words that stand above it."""
  h = hand(wide=70); one = h.replies("t = await read('a.py')\nawait write(t)"); h.ends(h.begin("read", "a.py", ".", by=one), value="x")
  two = h.begin("write", "a.py", "one\nnew\n\n", ".", "one\nold\n\n", by=one, line=2); h.ends(two, lines=1, gone=1); act = h.own["view"].talk.acts[two]; act.cut = 9; h.done(one); h.sees("Changed a.py", no=["new"])
  act.cut = 0; h.says("So"); h.shows("2 − old", "2 + new", no=["read a.py", "\n3"])
  one = h.replies("await both()"); a, b = (h.begin("ask", who, "str", f"Look at the {who}", by=one) for who in ("door", "roof")); h.ends(one); h.rest(); h.sees("Waiting for 2 agents", "Look at the door", no=["?  "]); h.ends(a, value="It holds"); h.shows("It holds", "Look at the roof")
  h.ends(b, value="It leaks"); h.rest(); h.sees(no=["Look at the"]); h.press("It leaks"); h.sees("Look at the roof")
  one = h.replies("await all_()"); [h.ends(h.bash(f"echo {n}", one), value="x", code=0) for n in range(4)]; h.done(one); h.sees("ran 4 commands", "all ok")
  one = h.replies("await bash('count')"); h.ends(h.bash("count", one), value="list 1\nlist 2", error="it was stopped", stopped="@ada"); h.done(one, error="it was stopped", stopped="@ada"); h.sees("list 2")
  h.says("So"); one = h.replies("await bash('make')"); h.ends(h.bash("make", one), value="it broke", code=1, fails=True); h.done(one); h.ends(h.replies("say('It fails')")); h.says("It fails"); assert "bad" in h.finds("✗", look=True)
  one = h.replies(f"say('I go on')\nawait bash('{'echo a; ' * 20}', ok=None)"); h.bash("echo a", one, 2); h.ends(one); h.rest(2); h.sees("echo a", no=["say(", "ok="]); assert h.finds("exit 1", look=True) == "dim"
  assert not next(node for node in nodes(h.tree, "t") if "echo a; " in json.dumps(node))[1].get("cut")
@law((VIEWS, "= True, not me.touched", "= True, True"), (VIEWS, "a.at < me.began - 1", "1"))
def went_on(hand):
  """A window that opens while an agent works says that nothing was lost once a step from before it still runs, and one that only took a newer furb says nothing."""
  for old, touched in (60, 0), (0, 0), (60, 1.8e9):
    h = hand(opens={"touched": touched}, does="waits"); one = h.bash("make", h.replies("await bash('make')")); h.own["view"].talk.acts[one].at -= old; h.rest(3); assert ("nothing is lost" in h.page) == (old > touched)

@law((WINDOW, 'if getattr(x, "held", "") == r["name"]', "if 0"), (WINDOW, 'me.now - r["since"] >= 2', "1"), (WINDOW, "[\\w -]+", ".*?"), (PARTS, '(a.runs or {}).get("stuck")', "0"))
def held_once(hand):
  """What had held a reply up is one row with its reason behind a press, only where he waited for it, and gone while it is held up again."""
  h = hand(); one = h.begin("reply"); run = h.sessions["main"]["runs"][0]
  held = lambda: [h.state(runs=[run | {"stuck": why and {"why": why}}]) for why in ("/login signs in, and /kits too. None is here", None)]
  held(); h.grows(one, "x = 1"); h.sees(no=["It went on"])
  h.rest(9); held(); held(); assert h.page.count("It went on after") == 1; h.press("It went on after"); assert h.page.count("/login signs in") == 1
  h.state(runs=[run | {"stuck": {"why": "No network"}}]); h.rest(); h.sees(no=["It went on"])

@law((CONTEXT, "(put_away | stands)", "stands"))
def sum_stays(hand):
  """What all sessions of a project cost counts those that ended before this window began."""
  h = hand(wide=150); h.sessions["old"] = h.sessions["main"] | {"id": "old", "cost": 2.5}; h.own["put_away"].clear(); h.own["knows_costs"](""); h.shows("$2.50")

@law((WORK, ": return halted_by(b)", ": return 'stopped'"), (WORK, ' by.who if by and by.kind == "run" and by.who else', ""), (WORK, "-most:])], why_", ""), (WORK, "(each.exit or each.fails)", "each.exit"), (WORK, 'b.last == a.fault["cause"]', "0"), (WORK, r're.sub(r"\A\s*\n", "", said.replace("\r\n", "\n"))', "said"))
def ends_so(hand):
  """A command that failed shows its output like any other, with the reason below it where furb ended it. One that was stopped says by whom: him, another one or its own agent."""
  def works(h, **ended):
    one = h.replies("await bash('make')"); two = h.begin("bash", "make", "", 600, ".", [0], by=one); h.ends(two, **ended)
    said = ended.get("error") or str(ended.get("value") or "It wrote nothing"); h.makes("told", name=one, text=said, fault={"line": 1, "why": f"furb.Refused: {said}".rpartition("\n")[2]}); h.rows["main"][-1]["cause"] = h.row - 1; h.tells(); h.done(one); return one
  h = hand(); one = works(h, value="\n\nfirst of it\nerror: no rule", code=2, fails=True); h.sees("error: no rule", no=["first of it", "exit 2"]); assert "bad" in h.finds("✗", look=True)
  h.press("Ran make"); assert "bad" not in h.finds("first of it", look=True) and h.page.count("no rule") == 2 and "└  first" in h.page
  h = hand(); works(h, value="", code=3, fails=True); h.sees(no=["wrote nothing"]); assert h.page.count("exit 3") == 1
  h = hand(); works(h, value="a long file", error="it was ended, since it wrote more than 1 GB"); h.press("Ran make"); assert h.page.index("a long file") < h.page.rindex("more than 1 GB")
  for by, said in ("@ada", "you"), ("@bob", "@bob"), ("reply1", "main"), ("", "you"):
    h = hand(); by = by or h.begin("run", "stop('bash1')", "@ada", ""); works(h, value="half of it", error="it was stopped", stopped=by); h.sees(no=["✗", "Failed"])
    h.press("Ran make"); h.shows(f"stopped by {said}", "half of it")

@law((PARTS, "controls_of(key_, s) and view", "0 and view"), (WINDOW, "= r, None; self.open.add(name)", "= r, None"))
def on_its_way(hand):
  """The key up brings back a message on its way, and a pause counts until its program ends."""
  h = hand(); h.state(read=0); h.deaf = True; h.sends("Later"); h.key("up", "up"); assert not h.draft; h.links(); assert h.draft == "Later" and len(h.of("back")) == 1
  for late in (True, False):
    h = hand(); h.deaf = late; h.key("ctrl+z"); late or h.begin("run", "pause()", "@ada"); h.key("ctrl+z"); late and h.links() or h.begin("run", "resume()", "@ada"); late or h.key("ctrl+z"); assert [one["code"] for one in h.of("run")] == ["pause()", "resume()"] + ["pause()"] * (not late)
  h = hand(); one = h.begin("run", "pause()", "@ada"); runs = h.sessions["main"]["runs"]; h.ends(one); h.state(runs=runs); h.sends("/resume"); assert h.of("run")[-1]["code"] == "resume()"  # a session that began anew runs it again

@law((INPUT, "* (long_so or unsure())", "* unsure()"), (INPUT, "(named_so.rows if low or long_so else fit + 1)", "0"), (INPUT, "or named_so.open ", ""))
def held_open(hand):
  """The list behind @ has its height before the files are there, so no row moves as they come, nor when he had time to aim and nothing comes. Late ones stand before all sessions."""
  h = hand(); h.stands("judge"); h.knows(); h.changes("docs/a.md")
  row = lambda name="≡ docs/a.md", said="@": (rows := [r.strip() for r in h.page.split("\n")]).index(said) - max(n for n, r in enumerate(rows) if name in r)
  comes = lambda *those: h.step(["told", {"given": {"key": [one["key"] for one in h.asked("send") if one["do"] == "paths"][-1], "value": [*those]}}])
  h.deaf = True; h.types("@"); was = row(); h.rest(); h.sees("looking for files", no=["docs/0.md"])
  h.now += 1; comes(*(f"docs/{n}.md" for n in range(20)))
  assert row() == was and row("docs/0.md") == was - 1
  h.types("ju"); h.rest(); was = row("◇ judge", "@ju"); comes(); assert row("◇ judge", "@ju") == was

@law((PARTS, "draft.born == sight.low", "0"))
def one_place(hand):
  """The first page stands as it was for who wrote before his session stood."""
  h = hand()
  h.brings(x='@draws("welcome")\ndef w(below): return column(below(), "", "one", "two")')
  talk = h.furb.view.talk; h.key("ctrl+u"); talk.come = False; h.types("a"); talk.come = True; h.types("b"); h.sees("What should we work on"); h.key("ctrl+u"); h.sees("two", "Work continues")

@law((WINDOW, 'emit("held", name, said)', "0"), (WINDOW, "* bool(self.seeks())", "* 0"), (INPUT, 'me.now - since_ < 10', "1"), (INPUT, 'if waits_ and key_[0] in ("enter", "tab")', "if 0"), (INPUT, ")) if unsure(1e9)", ")) if unsure()"), (INPUT, ' and given("models", 60) is None', " and 0"))
def waits_in_order(hand):
  """An enter or a tab behind a name or a level that furb still seeks waits for it, and what he types next comes after it, in a list too. With no answer, or at an esc, it says so and keeps his letters."""
  h = hand(model="opus"); h.own["seen"].clear(); h.deaf = True; h.types("/effort wild"); h.key("enter"); h.links(); h.sees("wild is no"); assert not h.of("run")
  for name in "tab", "enter":
    h = hand(); h.gives["paths"] = ["src/other.py"]; h.deaf = True
    h.types("@oth"); h.rest(3); h.key(name); h.types("now"); h.sees(f"looking for oth, then {name} now")
    h.links(); assert h.draft == "@src/other.py now"
  h.key("ctrl+c"); h.deaf = True
  for ends in (lambda: h.rest(11), lambda: h.key("esc")):
    h.types("@zz"); h.key("enter"); h.types("y"); ends(); h.sees("still looking for zz")
    h.key("enter"); assert [one["text"] for one in h.asked("send") if one["do"] == "say"][-1] == "@zz y" and not h.draft
  h = hand(); h.gives |= {"paths": ["/home/ada/beside/"], "begin": h.brief("main")}; h.press("room ▾"); h.deaf = True; h.types("besi"); h.key("enter")
  h.links(); assert h.of("begin")[-1]["folder"] == "/home/ada/beside"

@law((INPUT, "[*named_so.seen, *(w for w in got if tuple(w[:2]) not in names_)]", "got"))
def seen_still(hand):
  """What a list shows for a word stays while the session reads it anew, so enter takes the lit name and sends nothing."""
  h = hand(); h.gives["paths"] = ["src/notes.md"]; h.types("@not"); h.gives["paths"] = []; h.rest(24)
  h.key("enter"); assert h.draft.strip() == "@src/notes.md" and not h.said
@law((INPUT, "is_guess(*named_so.seen[0])", "0"), (WINDOW, "log[::-1]", "log[:-3:-1]"), (WINDOW, ' or s.who[:1] == "@")', ")"))
def comes_late(hand):
  """A command that comes late goes before one that only holds his letters, and what a program did between two skills parts them not."""
  h = hand(); has = lambda *names: (h.state(commands=[{"name": n, "about": "", "kit": "x", "words": []} for n in names]), h.rest())
  has("clear"); h.types("/lea"); h.sees("No match for"); has("clear", "learn"); h.sees("/learn", no=["No match for"])
  h = hand(); told = lambda name: (h.makes("told", name=f"skill {name}", text="Do so."), h.tells()); told("tone"); one = h.begin("reply"); h.says("One"); h.says("Two"); told("look"); h.ends(one); h.sees("Read the skills tone and look"); h.says("Go", "@ada"); told("last"); h.sees("Read the skill last")
@law((INPUT, 'THINKS.get(each, "")', '""'), (INPUT, 'low == "~" or ', ""), (INPUT, 'low.rpartition("/")[2] == ".."', "0"), (INPUT, 'return sign != "@" and as_path(low) != low or any', "return any"), (INPUT, ' and not show("brings", low)', ""), (INPUT, '(from_ := show("brings", name[1:]))', "(from_ := None)"), (INPUT, 'or "".join(show("brings", name) or [])', ""), (INPUT, "known_now() and not names_: return NO_LEVELS", "0: pass"), (INPUT, '[(NO_LEVELS, "warn")]', "[]"), (INPUT, ', "setting")', ")"))
def offers_what_fits(hand):
  """What each choice gives, which level is none, what a folder holds, and which kit brings a command."""
  h = hand(); offers = lambda said, *words: (h.key("ctrl+u"), h.types(said), h.rest(), h.sees(*words))
  words, hears = [], h.hears; h.hears = lambda line: words.append(line.get("word")) or hears(line)
  for said in ("@..", "@~", "@../src/.."): offers(said); assert f"{said[1:]}/" in words
  h.settings = [setting("model.first", "Where it begins", "text", "")]; offers("/config begins", "model.first")
  h.brings(near='@draws("brings")\ndef _(below, name): return ["/clar comes with the kit clar. Get it with ", "/install ada/clar"] if name == "clar" else below()\n')
  h.state(commands=[{"name": "clear", "about": "", "kit": "x", "words": []}]); offers("/clar", "comes with the kit clar", "/install ada/clar"); h.types(" red"); h.key("enter"); h.sees("/install ada/clar"); assert not h.said; h.key(*["backspace"] * 4)
  h.press("/install"); assert "/install ada/clar" in h.draft
  h = hand(); h.gives["paths"] = ["../yard/"]; h.types("/cd .."); h.sees("../yard/"); h.key("enter"); assert "yard" not in str(h.said) and h.said
  h = hand(model="opus"); h.types("/effort "); h.sees("Thinks hard, takes long")
  h = hand(model="tiny"); h.types("/effort "); h.sees("This model has no levels"); h.types("high"); h.key("enter"); assert not h.of("run")

@law((INPUT, "(short(model, max(8, room_ - measured(who_)))", "(model"))
def all_six(hand):
  """The row in which he chooses where a new session works and with what shows each of them, however long the name of its model is."""
  for wide in (150, 100, 70):
    h = hand(wide=wide); h.state(model="acp/opencode/opencode/deepseek-v4.1-flash-free-of-charge"); h.rest(); under = h.line("Python")
    assert "deepseek" in under and "kits ▾" in under and "room ▾" in under and len(under.rstrip()) <= min(wide, 84) - 8
@law((INPUT, "by * by != 1 or by != was[2]", "1"), (INPUT, 'puts_here("")', "0"), (INPUT, "1 - ", ""))
def of_a_mac(hand):
  """The keys of a Mac cut and mark what he writes, take back an edit and bring it again. Letters typed one by one are one. Over ssh nobody knows whether a copy came."""
  h = hand(); h.own["me"].far = True; h.step(["paste", "red"]); h.types(" door"); h.key("super+a", "super+x"); h.sees("copied 8 characters, if this terminal"); assert not h.draft
  for key, left in ("super+z", "red door"), ("super+z", "red"), ("super+shift+z", "red door"): h.key(key); assert h.draft == left
@law((WINDOW, "(many or [3])[0]", "3"), (PARTS, " settles()\n  at", " at"))
def silent(hand):
  """A row below what he reads goes, and the painter says nothing, since all that he sees stands: the next frame and his wheel go on from there."""
  for turns in (False, True):
    h = hand(); h.sends("Go"); one = h.replies("say(" + repr("\n".join(f"- row {n} of it" for n in range(90))) + ")"); h.rest()
    first = h.feed["first"]
    for _ in range(2): h.step(["laid", [[first, 92], [one, 2]], 60, [0], 0, 34], far=1)
    h.ends(one)
    if turns: h.step(["wheel", "wheelup", "", 1])
    else: h.rest()
    assert (told := h.feed)["skip"] == 60 + turns and told["still"] != turns

@law((NEWS, ' "" if lacks() else', ""), (NEWS, "way_ and lacks() and me.linked", "0"), (NEWS, "(sure_", "(0"))
def opens_at_new(hand):
  """A session with many new rows opens where they begin, and says how much is still below. When they fill more than a window it opens at the end and says so, and one press leads there."""
  h = hand(); own = h.own
  def comes(name, n):
    h.stands(name, by="main"); h.knows(); said = lambda word: h.speaks(word, name)
    seen = said("Old"); [said(f"Word {k}") for k in range(n)]
    h.notes[f"window.{name}"] = {"place": {"seen": seen}}; h.step(["told", {"notes": h.notes}]); own["goes_to"](name); h.rest(); return str(seen + 1)
  more = lambda: int((re.search(r"(\d+) more lines", h.page) or "00")[1])
  first = comes("kid", 900); assert h.feed["first"] == first
  h.lies(20); assert more() == 884
  h.key("pagedown"); h.lies(); assert 870 < more() < 880
  own["lets"].most = 300; first = comes("far", 900); assert not h.feed["first"]
  h.lies(20); assert re.search(r"↑ over \d{3} new lines", h.page)
  h.press("new lines"); h.rest(); assert h.feed["first"] == first

@law((PARTS, "(least > high or most + tall < low)", "0"), (PARTS, " sight.parts.get(key_) != part_", " 0"), (PARTS, "- me.height, skip + 2 * me.height)", "+ 9, skip + 9)"), (PARTS, " tall and tall", " (tall or 0)"))
def near_alone(hand):
  """Of a message of 1,200 rows a page holds those near the screen alone, and each that he sees: at its beginning, its end, on the way up, and once a far part changed."""
  h = hand(); many = lambda n, said="": "".join(f"- row {k}{said}\n" for k in range(n))
  def sees(row="", turns=1): seen = h.lies(turns); assert row in "\n".join(seen) and all(any(seen[n:n + 4]) for n in range(31)) and len(json.dumps(nodes(h.tree, "f"))) < 50_000
  h.sends("Go"); h.says(f"{many(900)}<details open><summary>A fold</summary>\n\n{many(99, ' inside')}</details>\n{many(200, ' behind')}"); h.rest(); sees("row 9")
  h.key("end"); sees("row 199 behind", 4); high = h.laid[(one := str(h.row))]
  h.own["folds"][f"part {one} 900 A fold"] = True; sees("row 199 behind", 2); assert h.laid[one] == high - 99
  for _ in range(14): h.key("pageup"); sees()

@law((PARTS, "leaves(t.id)", "0"), (PARTS, "-200", "0"), (WINDOW, "most:", "1e9:"), (WINDOW, "self.here.difference_update(a.rows)", "None"), (WINDOW, "min(top, half)", "half"), (WINDOW, ' if x["in"] not in left', ""), (WINDOW, "size > most and", "0 and"), (WINDOW, ") > most ", ") > 1e9 "))
def lets(hand):
  """Beside many agents and after many rows it holds what is near to where he looks, and all else comes again as he goes to it."""
  h = hand(); own = h.own; own["lets"].most = 80; many_ = [f"kid{n}" for n in range(9)]
  def works(n, to="main", no=0): one = h.begin("reply", to=to); h.writes(one, f"x = {n}", to=to); two = h.begin("bash", f"make {n}", by=one, to=to); h.ends(two, value=f"built {n}", to=to); h.ends(one, to=to); no or h.says(f"Step {n} holds", to=to)
  for name in many_:
    h.stands(name, by="main"); works(0, name); h.asks(f"What of {name}?", to=name); h.knows(1)
  for name in many_: h.state(name, asks=[], does="rests")
  h.knows(12); h.knows(); assert [*own["talks"]] == ["main"]
  h.step(["told", {"rows": {"in": "kid3", "rows": h.rows["kid3"]}}]); assert [*own["talks"]] == ["main"]
  for n in range(60): works(n)
  h.says("Now"); t, asked = own["view"].talk, len(h.of("past")); assert len(h.of("past")) == asked and len(t.log) <= 70
  one = h.replies("while True: await bash('make')")
  for n in range(90): h.ends(h.begin("bash", "make", by=one), value="built")
  for n in range(60): works(n, no=1)
  h.says("Still"); assert len(t.acts[one].acts) <= 80 and own["running"]()
  for _ in range(40): h.key("pageup")
  h.sees("Step 9 holds")
  h.ends(one)
  for n in range(300): own["given"]("whole", 1e9, row=n)
  h.rest(12); h.says("Then"); assert len(own["seen"]) < 230
  own["pages"]({"in": "main", "rows": h.rows["main"], "first": True}); acts = [a for a in t.acts.values() if a.kind == "bash"]
  assert len(acts) == 210 and len(t.log) == len({one.key for one in t.log}) == 184
  for n in range(300): own["code"](f"x = {n}  # " + "word " * 300, "py")
  assert len(own["code"].had) < 160

@law((WINDOW, ") > most ", ") > most // 4 "), (WINDOW, "not top or", ""), (WINDOW, " row, row)", " row, row) if row not in self.here else self.first"))
def fills(hand):
  """A screen that needs thousands of old rows gets them however long each page of them takes, and asks for none again and again."""
  for calls, most in (30, 4), (90, 8):
    h, g, asks, late = hand(), hand(), [], []; hears, g.rows, g.sessions, g.own["lets"].most = g.hears, h.rows, h.sessions, 80
    def runs(n): one = h.replies("make()"); [h.ends(h.begin("bash", "make", by=one), value="built") for _ in range(n)]; h.ends(one)
    for _ in range(60): runs(1); h.says("Done")
    for n in calls, *[1] * 60: runs(n)
    g.hears = lambda line: hears(line) if line["do"] != "past" else asks.append(line["before"]) or late.append(line) or []
    g.own["follows"]("main"); g.own["view"].talk.whole = False
    for high in 40, 70:
      g.step(["size", 120, high])
      for _ in range(30): g.knows(11); late and g.step(*[["told", x] for x in hears(late.pop())])
    assert g.own["sight"].top and len(asks) < most

# What stands over it.

ALLOW = lambda *who: [{"name": "allow", "kit": "people", "about": "Give a person a right", "words": [{"name": "who", "type": "str", "must": True, "choices": [*who]}, {"name": "may", "type": "", "must": True, "choices": ["read", "read all", "github:"]}]}]
@law((INPUT, "and not is_guess(*got[0])", ""), (INPUT, " not to and hand.pick <", ""), (INPUT, ". Did you mean", ""))
def refused(hand):
  """A command that cannot run as he wrote it stays and says why, or opens the list of what it needs. A mistyped one names the near one, and enter never puts that in its place."""
  h = hand(); h.state(commands=ALLOW())
  def kept(said, why):
    h.sends(said); assert h.draft.rstrip() == said and why in h.page
    h.key("ctrl+c")
  kept("/modle opus", "Did you mean /model?")
  kept("/allow", "/allow needs who and may   Give a person a right")
  h.types("/modle"); h.key("enter", "enter"); assert h.draft == "/modle" and not h.said
  h.key("down", "enter"); assert h.draft == "/model "
  h.key("ctrl+c"); h.types("/odel"); h.key("enter", "enter", "tab"); assert h.draft == "/odel" and not h.said

@law((INPUT, 'low[-1:] == " "', "0"), (INPUT, "sends(True)", "sends()"), (INPUT, ', says=f"/effort {level}"', ""), (INPUT, "if draft.text == left_ and me.now < at + 1.5: return", "pass"), (INPUT, " and lit_ >= 0", ""), (INPUT, 'and name[-1:] not in "/:")', ")"))
def runs_once(hand):
  """Enter on a choice of a command's last word runs it once: the next enter does nothing, also to a question that waits. A command that can do without that word lights none until he moves."""
  h = hand(); ran = lambda: [one["code"] for one in h.said if one["do"] == "run"]
  h.asks("Which?", "red", "blue"); h.types("/effort "); h.key("down", "enter", "enter"); assert "/effort low" in h.page and len(ran()) == 1 and not [one for one in h.said if one["do"] == "answer"]
  h.types("/model "); assert "bold" not in h.finds("opus", look=True)
  h.key("down", "down", "enter"); assert "swift" in ran()[-1]
  h.state(commands=ALLOW("bob", "eve")); many = len(ran()); h.types("/allow "); h.key("enter"); assert h.draft == "/allow bob " and len(ran()) == many
  h.key("down", "down", "enter"); assert h.draft == "/allow bob github:" and len(ran()) == many
  h.key("ctrl+c"); h.types("/allow bob "); h.key("enter"); assert "read" in ran()[-1] and "all" not in ran()[-1].replace("allow", "")
@law((TIPS, "(when(float", "(clock(float"), (WINDOW, "file[1] in FILES", "1"), (TIPS, "because_of(b) if wrong(b) or failing(b) else", ""), (TIPS, "room_ - len(does) < (len(fact) if path else min(len(fact), 40))", "0"), (TIPS, 'known.get("by") and', "0 and"))
def tells(hand):
  """The foot says what the pointer rests on, then what a press does: a path, an address, a date, when and why work ran, what came of a line, the first line of a paste, who pays for the model."""
  h = hand(); h.gives["models"][0]["version"] = "Opus 9"
  def foot(name): h.step(["rest", name, 1, 1]); return h.foot.strip()
  h.says('See [the plan](docs/plan.md) and https://example.com/a/door\n\n<pasted lines="3">\nTraceback of it\nb\nc\n</pasted>', who="@ada")
  one = h.begin("reply", "opus/high"); h.ends(h.bash("sh test.sh", one, 2), value="1 failed\nsee above", code=1); h.ends(one)
  assert not any(piece[2:] for piece in h.own["inline"]("`me.cwd`"))
  hour = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("tell when")); assert re.search(r"\d\d:\d\d:\d\d   \d+s ago", said := foot(hour))
  assert re.search(r"opus/high   \d\d:\d\d:\d\d.*began after you said “See the plan", said := foot(f"open {one}|"))
  assert re.search(r"\d\d:\d\d:\d\d   exit 1: 1 failed   click to open it", said := foot(f"open {one}|2"))
  paste = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("pasted")); assert (said := foot(paste)).startswith("Traceback of it   click to open it")
  assert (said := foot("view model")).startswith("opus   effort high   Opus 9   by ada   click to")
  long = foot("file " + "a_folder/" * 9 + "plan.md"); assert long.startswith("…") and long.endswith("/plan.md") and "click" not in long
@law((VIEWS, "(beside, \"accent\"), ", ""))
def thinks(hand):
  """The list of how much a model can think begins at the level that holds now, also when the model took it by itself, and marks it as the current one, in a narrow window too."""
  h = hand(wide=70); h.gives["models"].append(h.gives["models"][-1] | {"name": "one-of-a-longer-name-too"}); h.rest(70); row = h.line
  h.key("f3"); assert "current" in row("Thinks hard") and h.own["one"]("Words").here().name == "high"
  h.key("up", "up", "up", "enter")
  h.key("f2"); assert "current" in row("default low")

def high(node):
  """How many rows a tree of widgets takes, before a narrow window breaks them. What floats takes none."""
  match node:
    case "" | ["t", *_]: return 1
    case ["c", _, those]: return sum(map(high, those))
    case ["r", _, those]: return max(map(high, those), default=0)
    case ["b", _, one]: return high(one)
  return 0
@law((PARTS, '(told_ or [""]), *floats)', 'told_, *floats) if told_ or floats else ""'))
def rests_under(hand):
  """A menu over a whole page moves no row of it."""
  h = hand(wide=70); h.types("/context"); h.key("enter")
  was = high(h.tree); h.step(["menu", "", 5, 5]); assert "Copy the last answer" in h.page and high(h.tree) == was > 2

@law((WINDOW, "me.seq -= all(stands", "0 and all(stands"), (WINDOW, "me.seq -= got in ", "0 and "), (WINDOW, "me.seq -= not ", "not "))
def others_words(hand):
  """What another session said last, and an answer that is the same, draw no row anew."""
  h = hand(); h.stands("far"); h.knows(70); was = h.own["me"].seq
  h.sessions["far"]["last"] += 9; h.knows(70); assert h.own["me"].seq < was + 2

@law((INPUT, "hand.down == at_ and ", ""), (INPUT, "hand.down = None; ", ""), (INPUT, ' if kind == "paste" else "$"', ""), (WORK, " + draft.text[hi:hi + 1].isspace()", ""), (INPUT, " or m[0][1:] in names", ""))
def chips(hand):
  """The foot names a thing in his draft, a press opens it or turns a paste back into text, and the second button names, copies or removes it. No press beside an open menu does."""
  h = hand(); h.stands("kid"); h.knows(); said = "\n".join(f"line {n}" for n in range(9)); hits = lambda at: (h.step(["caret", at, "down"]), h.step(["caret", at, "press"]))
  h.types("Look at "); h.step(["paste", said]); h.types("and "); h.step(["paste", "/tmp/door.png"]); h.types("now, @kid and $review it"); whole_ = h.draft
  shown_ = h.own["laid_out"]()[0]; at = lambda word: shown_.index(word)
  h.step(["rest", f"caret {at('image-1')}", 1, 1]); h.sees("/tmp/door.png   click to open it")
  h.step(["rest", f"caret {at('@kid')}", 1, 1]); h.shows("click to go there")
  h.step(["rest", "caret 2", 1, 1]); h.shows(no=["click to"])
  h.step(["caret", at("image-1"), "down"]); h.step(["menu", f"caret {at('image-1')}", 5, 5])
  hits(at("image-1")); assert "Remove it" not in h.page and "start" not in [did[0] for did in h.did] and h.draft == whole_
  hits(at("image-1")); assert "/tmp/door.png" in [did[2][-1] for did in h.did if did[0] == "start"]
  h.step(["menu", f"caret {at('image-1')}", 5, 5]); h.press("Remove it"); assert "door.png" not in h.draft and " and now, @kid" in h.draft
  hits(h.own["laid_out"]()[0].index("$review")); assert h.draft.endswith("@kid and $ it")
  hits(at("≡")); assert "<pasted" not in h.draft and "line 8 and now" in h.draft

@law((SIDE, ", TURN", ""), (STOPS, "not card and any(", "any("), (STOPS, 'kept_back.later != q.key', "1"), (SIDE, 'if r.get("stuck")', "if 0"), (STOPS, 's.get("does")', 's["does"]'), (PARTS, 'if w["stops"] and w["why"] else', "if 0 else"), (INPUT, 'not q.form.get("stops") and any(', "any("), (INPUT, "if stops_here() or not (last", "if not (last"))
def stops_all(hand):
  """What stops several agents stands once over his input: whom, since when and why. What stops the one in view is a card with what he can do, until he acts or puts it away."""
  h = hand(wide=100); why = "a: OAuth token has expired. /login claude a"; names = [f"kid{n}" for n in range(4)]; begun = [h.begin("reply", to=name) for name in names if h.stands(name, by="main") or 1]
  h.knows()
  for name in names: h.sessions[name]["why"] = why
  h.stands("late", does="works", why="as many agents work as the settings allow"); h.knows(); h.shows("5 working", no=["can't go on"])
  h.rest(6); h.sees("kid3, kid2, kid1 and 1 more can't go on", no=["late can't"])
  h.begin("reply"); h.sessions["main"]["runs"][0]["stuck"] = {"why": why}; h.state(why=why); h.knows(6); h.sees("doesn't answer", "kid3, kid2 and 2 more wait too", "1  /login claude a", no=["can't go on"])
  h.state(last=h.now); h.rest(); h.press("Choose another model"); h.sees("Another model for 5 sessions"); h.key("esc"); h.key("esc")
  for name in names: h.sessions[name]["why"] = ""
  h.knows(); h.shows(no=["can't go on"])
  breaks = lambda h: (h.step(["told", {"faults": [{"of": "programs", "stops": True, "says": "furb can't start any program.", "why": "nul byte"}]}]), h.rest(3))
  h.own["stands"].pop("main"); breaks(h); h.sees("No agent can go on", "Restart furb", no=["nul byte"])
  h.press("See what happened"); h.sees("nul byte"); h.key("esc"); h.sees("furb can't start", no=["Restart"]); h.press("open"); h.sees("Restart furb"); h.step(["told", {"faults": []}]); h.shows(no=["No agent"])
  h = hand(); h.done(h.replies("say('It holds')")); h.says("It holds"); h.rest(2); h.sees("Done"); breaks(h); h.sees("No agent", no=["Done"])

@law((PARTS, " if w[\"of\"] != \"setting\"", ""), (PARTS, "if not those[1:] else", "if 1 else"), (PARTS, "*map(json.dumps, json.loads(those_))", "those_"))
def many_wrong(hand):
  """Several mistakes in his settings are one row: how many, in which file, and the way to all of them. What he put away stays away."""
  h = hand(); h.step(["told", {"settings": {"in": "", "keys": h.settings, "wrong": [["/a/furb.toml", line, "no kit"] for line in (2, 5)]}}])
  h.step(["told", {"faults": [{"of": "setting", "stops": False, "says": "a line", "why": ""}, {"of": "path", "stops": False, "says": "zsh is silent. It asks again", "why": "exit 1"}]}])
  h.shows("2 settings aren't used", "/a/furb.toml", "It asks again", no=["no kit", "a line", "exit 1"]); h.press("hide"); h.sees(no=["aren't used"])

@law((WORK, "    at = each.at\n", ""), (RESTS, "600", "1e9"), (STOPS, "go on\" if stuck_", "go on\" if 1"))
def goes_on_itself(hand):
  """A session whose account is at a limit waits until an hour, and is not stuck. Its time counts on at his next word, another model is one press away, and a long wait calls him."""
  h = hand(wide=150); at = h.now + 3600; limit, hour = {"why": "a: at its 5-hour limit", "until": at, "turn": False}, h.own["clock"](at)
  def waits(name="main"):
    one = h.begin("reply", to=name); h.sessions[name]["runs"][-1]["stuck"] = limit; h.state(name, why=limit["why"], until=at, last=h.now)
    return one
  one = waits(); h.rest(8); h.sends("Are you there?"); h.ends(one); waits(); h.rest(3); assert int(re.search(r"Waiting (\d+)s", h.page)[1]) > 10
  for name in ("kid1", "kid2"): h.stands(name, by="main"); waits(name)
  h.knows(6); h.sees("2 waiting"); assert f"kid2, kid1, main go on at {hour}" in h.page.replace("kid1, kid2", "kid2, kid1").replace("main, kid2, kid1", "kid2, kid1, main") and h.finds("another model for all").startswith("mends")
  h.step(["focused", ""]); h.rest(6); assert f"goes on at {hour}: a: at its 5-hour limit" in str([one for one in h.asked("act") if "notify" in one])

@law((WINDOW, "is_removed(): drops(view.id)", "0: pass"), (WINDOW, "words_: ", "0: "), (WINDOW, "view.was and goes_to(view.was.pop().id, back=True)", "0"))
def removed(hand):
  """A session that he removes gives way to the one before it. When somebody else did it the page and his draft stay, his words go to no other agent, and no way leads back."""
  h = hand(); own = h.own; lost = lambda name: (h.step(["told", {"removed": name}]), h.rest())
  h.goes("kid"); own["me"].acting = True; own["send"]("remove"); lost("kid"); assert h.furb.view.id == "main"
  h.goes("one"); h.goes("two"); lost("one"); assert [w.id for w in h.furb.view.was] == ["main"]
  h.types("half a word"); lost("two"); h.key("enter"); h.sees("half a word", "two was removed", "Removed"); assert h.furb.view.id == "two" and not h.of("say")
  own["goes_back"](); h.shows(no=["half a word"]); assert h.furb.view.id == "main" and not h.furb.view.ahead
  h.key("up"); h.sees("half a word")

CLEARS = "clear()"
@law((WINDOW, 'getattr(o, "sign", "") == "anew")', "0)"), (WINDOW, "(asks_(o) or ", "("), (CONTEXT, "if past_of() == int(row_): return shows_older(0)", "pass"))
def begins_anew(hand):
  """After /clear a new talk stands at once, but for what runs on and what that says. One step back leads to the old one, and esc, a word or the step forward to now."""
  h = hand(wide=150, high=50); h.says("Blue it is", "@ada"); old = h.replies('say("Old")'); h.ends(old)
  one = h.replies("make()"); run = h.begin("run", CLEARS, "@ada", ""); h.ends(run); h.shows("make", no=["Blue", "/clear"])
  h.says("Green it is"); h.ends(one); h.shows("Green", "Done", no=["Blue"])
  h.key("back"); h.sees("Blue", no=["Green"])
  h.key("forward"); h.shows(no=["Blue"])
  h.key("back"); h.key("esc"); h.shows(no=["Blue"])
  h.key("back"); h.sends("red"); h.shows(no=["Blue"])
  h.state(cuts=[[h.row, h.now]]); h.key("f4"); h.press("until"); h.shows("Blue", "as it stood"); h.press("until"); h.shows("Green", no=["Blue"])
  h = hand(); h.says("Blue it is", "@ada"); one = h.replies("make()"); h.ends(one); h.makes("cut", text="A person began anew here by /clear.", clear=True); h.tells(); h.shows(no=["Blue", "Done"])  # its command is not here

@law((WAYS, "vars(v).clear(); vars(v).update(to.how); ", ""), (WAYS, "draft.text ", "0 "), (WAYS, "to.at and not to.name and to.seek is None", "0"))
def to_and_fro(hand):
  """The side buttons of a mouse, and alt with an arrow in an empty input, close what lies over the talk, open it again as he left it, and go to the session before and back."""
  h = hand(); h.stands("kid"); h.state("kid"); h.own["goes_to"]("kid"); h.key("f1"); h.types("pal"); had = h.page
  h.key("back"); h.shows(no=["Help"])
  h.key("back")
  h.key("alt+right"); h.shows(no=["Help"])
  h.key("forward"); assert h.page == had
  h.key("back"); h.types("two words"); h.key("alt+left", "alt+left"); h.types("x"); assert h.draft == "xtwo words" and h.furb.view.id == "kid"
  h.key("ctrl+c"); [h.says(f"word {n}", to="kid") for n in range(9)]; keys = h.own["page_keys"](); h.own["place"].key = keys[6]; h.own["leaps"](keys[2]); h.rest()
  h.own["place"].key = keys[3]; h.key("back"); assert h.own["place"].key == keys[6] and h.furb.view.id == "kid"
  h = hand(); h.stands("kid"); h.state("kid"); h.key("f1"); h.types("pal"); h.own["goes_to"]("kid"); h.key("f1"); h.types("wheel"); h.key("esc", "esc"); h.key("back"); h.shows("pal", no=["wheel"]); assert h.furb.view.id == "main"

@law((WINDOW, 'keys.on == "Menu" and what != "picks"', "0"), (INPUT, 'if keys.on == "Menu": hand.down = None; return one("Menu").ends()', "pass"))
def beside(hand):
  """A press beside an open menu closes it and does nothing else, in his draft too."""
  h = hand(); h.says("It stands"); h.types("abc"); h.step(["menu", "", 5, 5]); h.sees("Copy the last answer")
  h.press("opus"); h.sees(no=["Copy the last answer", "swift"])
  h.step(["menu", "", 5, 5]); h.step(["caret", 0, "down"]); h.types("x"); assert h.draft == "abcx" and "Copy the last answer" not in h.page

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
  h.state(used=20000, cached=15000); h.key("f4"); h.rest()
  return h

@law((WINDOW, "if me.bare and not before(me.bare): me.bare = 0.0; takes_kits()", "pass"), (WINDOW, " me.off[name] or", ""), (INPUT, 'if why := is_off(name) or "".join(show("brings", name) or []): return why', "pass"), (WINDOW, ": runs[5:] = was", ": pass"), (WINDOW, "else me.newer", 'else ""'))
def kits_come_back(hand):
  """A kit in whose code a step was cut goes off alone, and the window says what brings it back. When no kit did it twice, all go off for a while. Once a newer furb is here each stays as it is, over a cut link too."""
  tried = lambda more="": {name: f'@command\ndef {name}_it():\n  """Do it"""\n  notice("{name} did it{more}")\n' for name in ("bad", "good")}
  h = hand(opens={"off": ["bad"]}); h.brings(**tried()); h.shows("bad took too long", no=["good"])
  h.sends("/good_it"); h.sees("good did it"); h.types("/bad_it"); h.key("enter"); h.sees("bad took too long", no=["bad did it"]); assert h.draft == "/bad_it"
  h.brings(**tried(" anew")); h.key("enter"); h.sees("bad did it anew")
  h.step(["told", {"newer": "b"}]); h.brings(**tried(" later")); h.sends("/good_it"); h.sees("good did it anew")
  h = hand(opens={"bare": 30.0}); h.brings(**tried()); h.shows("its kits are off"); h.sends("/good_it"); h.sees(no=["good did it"]); assert "comes back in" in h.page.lower()
  h.rest(40); h.sees(no=["kits are off"]); h.key("enter"); h.sees("good did it")
  h.furb.guarded("bad", "it", lambda: h.furb.guarded("good", "it", lambda: None) or h.said.append(bytes(h.furb.runs[5:]).rstrip(b"\0"))); assert h.said[-1] == b"bad" and not any(h.furb.runs[5:])
@law((CONTEXT, 're.fullmatch(r"\\w+ = \\{\\}", head)', "0"), (CONTEXT, "[each[0][:2000], *each[1:]] ", "(each[0][:2000], *each[1:]) "))
def shows_python(hand):
  """Each part of the context stands there as the Python that the model gets, under the name of what it is, as does what comes with the next reply."""
  h = filled(hand); [h.says(one, who="@ada") for one in ('It is """so""" still', "a\\nd")]; h.state(read=0); own = h.own; parts = own["parts_read"](); [own["said_of"](p) for p in parts]; h.rest()
  for p in parts: ast.parse(own["said_of"](p))
  assert [p.title for p in parts][:7] == ["How to work in furb", "Built-in tools", "Its variables", "Tools of the kit agents", "Known skills", "~/room/AGENTS.md", "Its variables"]
  h.press("Everything"); h.shows("known_rules = {}", 'history.append([\'@ada\', r"""Repair the total"""])', "/home/ada/room")

@law((CONTEXT, 'capitalize(), "", None', 'capitalize(), "", "md"'), (CONTEXT, ' if name == "past" else None', ""), (CONTEXT, ', name, "", None', ', name, "", ""'), (CONTEXT, 're.match(r"[^/]*@", first)', 'first[:1] == "@"'), (CONTEXT, 're.sub(r"\\.ask\\d+$", "", first)', "first"), (CONTEXT, '_}", "", "md"', '_}", "", None'), (CONTEXT, r"(?:said\d+ := |\(said\d+ := me\.said\d+\) and )?", ""), (CONTEXT, 'name == "first" and (kept', "0 and (kept"))
def inks_what_it_binds(hand):
  """What furb binds or says has the ink of a string of Python to its last line. A file, a skill and what somebody said have the colors of their own language inside the quotes."""
  h = filled(hand); said_ = '"""# Each `price`\nis in cents"""'; own = h.own
  h.gives["context"] = [h.gives["context"][0], *[part_in("first", f"{name} = {said_}") for name in ("machine", "known_models", "known_skills", "crew_pages", "known_rules['/home/ada/room/AGENTS.md']", "skills_on['tone']")],
    *[part_in(name, f"history.append([{name!r}, {said_}])") for name in ("turn", "memory", "@ada", "main.ask7", "core@~/shop", "past", "docs/a.md", "bash9")],
    part_in("@bob", f"history.append(['@bob', said41 := {said_}])"), part_in("@cyd", f"history.append(['@cyd', (said52 := me.said52) and {said_}])"), part_in("first", f"history.append(['@eve', {said_}])")]
  h.state(used=21000); h.rest(); [own["said_of"](p) for p in own["parts_read"]()]; h.rest(); parts = own["parts_read"]()[2:]
  looks = {p.title: next(look for line in own["inked"]((own["said_of"](p),), p.lang) for word, look, *_ in line if "Each" in word) for p in parts}
  assert looks["docs/a.md"] not in ("", "string") and [title for title in looks if looks[title] == "string"] == ["Machine", "Known models", "Known skills", "Crew pages", "Whose turn it is", "memory"]
  assert [title for title in looks if looks[title] == looks["docs/a.md"]] == ["~/room/AGENTS.md", "The skill tone", "@ada", "main.ask7", "core@~/shop", "Summary of the earlier past", "docs/a.md", "@bob", "@cyd", "@eve"]

@law((WINDOW, " view.id != ", " view.id and not "))
def says_what_comes_back(hand):
  """His terminal hears which session stands in the window, and anew once he goes to another one."""
  h = hand(); h.stands("kid"); h.state("kid"); h.own["goes_to"]("kid"); h.rest()
  assert [one["opens"] for one in h.asked("act") if "opens" in one] == ["main", "kid"]

def looks_of(h, on): return [look for row in drawn(h.tree) for _, word, look in row if word == on]

@law((CONTEXT, "= paid + ", "= paid or "))
def unfolds(hand):
  """The context opens in its place at the side, above its own row, and a press on it again moves no row under the pointer."""
  h = filled(hand); at = lambda word: next((n for n, row in enumerate(h.page.split("\n")) if word in row), -1)
  assert at("Parts") < at("Context ▾") == at("no price known") - 2
  far = at("Context ▾") - at("Parts"); h.press("Cache"); h.sees("From cache"); assert at("Context ▾") - at("Parts") == far
  h.press("Context ▾"); h.sees(no=["Parts"])

@law((VIEWS, ", now), ", "), "), (WINDOW, "if name not in MOVES: v.", "v."))
def held_arrow(hand):
  """A step holds all arrows that came during the one before it, and in the longest list they cost it no more than one."""
  h = hand(); h.gives["models"] = [{"name": f"m{n}", "kit": "furb", "efforts": ["low", "high"], "window": 9000, "version": "", "by": "ada", "why": ""} for n in range(500)]; h.key("f2"); h.rest(61); h.rest()
  ran = []; sys.setprofile(lambda frame, kind, _: kind == "call" and ran.append(frame.f_code.co_name))
  h.step(*[["key", "down"]] * 40); sys.setprofile(None); assert "sheet m" in h.lit() and ran.count("found") < 4 and ran.count("model_now") < 20

@law((CONTEXT, 'if not most: return [("━" * wide, "line")]', "most = most or 200_000"))
def of_no_limit(hand):
  """While nobody knows how much the model can hold the context names its size, and its bar shows no share."""
  h = filled(hand); h.state(model="far/away", window=0, used=30000); h.rest()
  h.sees("30k", no=["%"]); assert h.own["context_bar"](10) == [("━" * 10, "line")]

@law((CONTEXT, "_ - 1}", "_}"), (CONTEXT, "0 if past_of() == int(row_) else ", ""), (CONTEXT, "before(lasts)", "1"))
def earlier_ones(hand):
  """What the model read before a compact opens whole from its row, left and right go from past to past, and a second press leads back. The cache says what it took and until when it holds."""
  h = filled(hand); h.gives["context 4"], h.gives["context 8"] = [part_in("@ada", "history.append(['@ada', 'Paint it green'])")], [part_in("@ada", "history.append(['@ada', 'Paint it blue'])")]
  h.state(used=30000, cached=20000, written=6000, lasts=h.now + 600, cuts=[[5, h.now - 7200], [9, h.now - 3600]])
  h.clicks("past 9"); h.shows("Paint it blue", "as it stood from", no=["Repair the total", "Cache"])
  h.key("left"); h.shows("Paint it green", "as it stood until", no=["Paint it blue"])
  h.key("right", "right"); h.shows("Repair the total", no=["Paint it"])
  h.clicks("past 5"); h.clicks("past 5"); h.shows("Repair the total", no=["Paint it"])
  h.press("Cache"); assert all(re.search(said, h.page) for said in ("From cache *20k", "Added to cache *6k", "Not cached *4k", "The cache ends at"))
  h.rest(700); h.sees("The cache ended at")

@law((CONTEXT, ", cut_.row if cut_ else 0", ""))
def after_a_cut(hand):
  """Right after a compact the context shows what stayed, as the next reply will read it, and nothing of what went."""
  h = filled(hand); h.says("It holds"); h.state(used=30000, read=h.row); h.press("Everything"); h.shows("Repair the total")
  h.gives["context"] = [h.gives["context"][0], part_in("past", "history.append(['past', 'Paint it blue'])"), part_in("@ada", "history.append(['@ada', 'Keep the door'])")]
  h.makes("cut", text="Paint it blue", clear=False); h.tells(); h.state(cuts=[[h.row, h.now]]); h.rest()
  h.sees("Keep the door", no=["Repair the total"]); assert h.page.count("Summary of the earlier past") == 2

@law((WINDOW, 'v.writes: return struck(one("Input"), name, said)', "0: return"), (INPUT, "keys.on if holder().writes else ", ""))
def writes_on(hand):
  """With the context open he goes on writing below it, and what he sends brings the talk back. ctrl+f seeks in the page and leaves his words there."""
  h = filled(hand); h.says("It holds"); h.press("Files"); h.types("then tax"); h.key("left", "left", "left"); h.types("the "); h.shows("3 times", "then the tax")
  h.step(["caret", 4, ""]); h.shows("3 times")
  h.key("ctrl+f"); h.types("tax"); h.shows("src/tax.py", "then the tax", no=["3 times"])
  h.key("esc", "enter"); h.shows("It holds", no=["3 times"]); assert [one["text"] for one in h.of("say")] == ["then the tax"]
  h = filled(hand); h.press("Files"); h.types("/mod"); h.key("tab"); assert h.own["draft"].text[:6] == "/model"

# The side.

# The settings and the kits.

SETTINGS = f"{WIDGETS}/settings.py"
def setting(key, title, sort, value, **more): return {"key": key, "title": title, "type": sort, "value": value, "default": value, "about": f"About {title}", "words": {}, "fields": None, "file": None} | more
def settled(hand, *those, **how):
  h = hand(**how); h.settings = [*those]; h.sends("/config"); h.rest()
  return h

@law((WINDOW, "(1 + self.tells - tall(field, room_) - tall(said_, room_))", "0"), (SETTINGS, "None if self.field or not self.deep else ", ""))
def still_rows(hand):
  """No row of the settings moves as he goes down or changes one, whatever there is to say of the lit one, which stays in sight."""
  h = settled(hand, *[setting(f"n{n}", f"Number {n}.", "red or blue or green" if n == 9 else "number", "red" if n == 9 else 7, about="Long words. " * (n % 3 * 9)) for n in range(40)])
  at = lambda: h.page.split("\n").index(h.line("Number 4.")); was = at()
  for _ in range(9): h.key("down"); assert at() == was
  h.key("enter"); h.sees("Number 9.", "green"); assert at() == was
  h.types("bl"); h.key("enter"); assert h.gave("set") == "blue" and at() == was
  h.key("end"); h.sees("Number 39.")
  h = settled(hand, *[setting(f"n{n}", f"Number {n}.", "number", 7, about="Long words. " * (n % 3 * 9)) for n in range(7)]); high = lambda: h.own["tall"](h.own["one"]("Config").draw(), 110); was = high()  # it grows up from the input, so its height moves its rows
  for _ in range(6): h.key("down"); assert high() == was
  h.key("up", "enter"); assert high() == was

@law((SETTINGS, " *settings_()", ""), (SETTINGS, "(LookupError, TypeError)", "NameError"))
def saved_form(hand):
  """A form that he saves stands as he wrote it, also when the settings came anew before the yes. Once another window took it away its list stands there."""
  h = settled(hand, setting("own", "Own.", "list of tables", [], fields={"name": {"type": "text", "about": ""}})); held, hears = [], h.hears; h.hears = lambda line: held.append(line) or [] if line["do"] == "set" else hears(line)
  h.key("enter", "ctrl+s"); h.rest(25); h.step(*(["told", one] for one in hears(held[0]))); h.shows("Own. ▸ 1", "name", no=["not saved"])
  h.settings[0]["value"] = []; h.rest(25); h.shows("Own.", "add one", no=["▸ 1"])

@law((WINDOW, "share <= 0 ", "1 "), (VIEWS, "name != other and me.now - since_ < STOOD", "0"), (VIEWS, "not isinstance(v := holder(), Sheet)", "not (v := holder())"), (f"{WIDGETS}/settings.py", "far(part[1][0])", "0"))
def grouped(hand):
  """Each kit stands in its group, with how many are on in the head. The one whose name he types comes first, so enter turns no other. One that he turns goes to the other at once, still lit, as does one that failed, with the reason."""
  h = hand(); row = lambda word: h.page.index(word) if word in h.page else 9 ** 9; sets = lambda **on: [{"key": f"kits.{name}.on", "type": "yes or no", "about": "", "value": now} for name, now in on.items()]
  h.settings = sets(paint=True, draw=False, cut=True, bad=True); h.links({"kits": [h.kit("paint"), h.kit("draw", on=False), h.kit("cut", about="It can draw"), h.kit("bad", "1/0")]}); h.sends("/kits")
  h.sees("ZeroDivisionError", "2 on"); assert row("Failed") < row("Bad  ") < row("On") < row("Cut  ")
  h.types("draw"); assert row("Draw  ") < row("Cut  "); h.key("ctrl+u")
  h.types("paint"); h.key("enter"); h.sees("1 on", no=["On\n"]); assert h.of("set")[-1]["name"] == "kits.paint.on" and row("Off") < row("Paint  ") and not h.lit()
  h.key("ctrl+u"); h.press("Cut  "); h.sees("just moved")
  h.rest(3); assert h.lit() == "sheet paint"
  h.key("esc"); h.step(["click", "sheet cut", 1, 1]); h.sees(no=["failed"])

@law((WINDOW, 'show("leads", self, those) or those', "those"), (WINDOW, '(f"   {self.step}", "dim")', '("", "")'), (WINDOW, "- tall(says_, me.width - 4) ", ""))
def led_through(hand):
  """A kit that leads him through a list says there what it is about and which step this is, with its own rows first. A word finds the others, no row falls off a full page, and esc goes back."""
  guide = """@draws("leads")
def _(below, v, those):
  if v.name not in ("Config", "Long"): return below()
  v.was, v.title, v.says, v.step = "Kits", "Look here", "Which one? " * 40, "2 of 3"
  return those if v.sought else [item("go", "Keep it"), *sorted(those, key=lambda i: i.name != "n7")]
class Long(Sheet):
  def rows(self): return [item(f"n{n}", f"Number {n}.") for n in range(90)]
"""
  h = hand(high=30); h.settings = [setting(f"n{n}", f"Number {n}.", "number", 7) for n in range(9)]; h.brings(guide=guide)
  for view in "Config", "Long":
    h.own["show_view"](view); h.shows("Look here", "Which one?", "2 of 3", "Number 0."); page = h.page
    assert page.index("Keep it") < page.index("Number 7.") < page.index("Number 0.") and high(h.tree) <= 30
    h.types("ber 8"); h.shows("Number 8.", no=["Keep it"]); h.key("ctrl+u"); h.shows("Keep it"); h.key("esc"); assert h.own["keys"].on == "Kits"

# What he opened, and how the work came out.

@law((WINDOW, '(not works if name[:4] == "row " else beside)', "1"), (SIDE, 'opens("row side", shows_side if shown else None)', "None"), (SIDE, """ or re.search(r"/projects/[0-9a-f]{12}/", path)""", ""))
def esc_closes(hand):
  """esc closes what he opened last by a key, a command or a press, and that alone. While work runs it closes only what stands beside the talk."""
  h = hand(wide=150, high=60); h.stands("kid"); h.knows(); h.own["goes_to"]("kid"); h.own["goes_to"]("main"); h.says("Change them", "@ada")
  one = h.replies("await asyncio.gather(..)")
  for path in (*(f"{n}.py" for n in range(6)), "/h/projects/0123456789ab/a.md"): h.gives.setdefault("paths", []).append(str(pathlib.Path("/home/ada/room", path))); h.ends(h.begin("write", path, "x", "/home/ada/room", "", by=one), lines=1)
  h.ends(one); stood = lambda: (re.sub(r" *(\d+[smh]|\bnow\b)( ago)?", "", h.page.rpartition("\n")[0]), h.furb.view.id, h.draft)
  h.types("half"); start = stood()
  for name in ("f1", "f2", "f3", "f4", "f6", "ctrl+f", "ctrl+p", "ctrl+r", "ctrl+y"):
    h.key(name); assert stood() != start
    h.key("esc"); assert stood() == start
  h.key("ctrl+b"); closed = stood(); h.key("ctrl+b"); assert stood() == start; h.key("esc"); assert stood() == closed
  h.key("ctrl+b"); h.key(*["backspace"] * 4); h.sends("/context"); h.types("half"); h.press("Changed  6 files"); h.press("Changed 7 files")
  opened = lambda: (h.own["reads"].open, h.own["aside"].files, any(h.own["folds"].values()), h.furb.view.id, h.draft)
  one = h.begin("reply"); h.key("esc"); assert opened()[:3] == (True, False, True)
  h.ends(one); h.key("esc"); assert opened()[:3] == (True, False, False)
  h.key("esc"); assert opened() == (False, False, False, "main", "half")

@law((PARTS, "controls_of(key_, s) or ", ""), (INPUT, "w[1] * of_rows", "''"), (WORK, "all(is_held(b.name) for b in those)", "0"), (WORK, " len(going_) !=", ""), (WORK, "ENDS if is_ending(going_[0].name) else", ""))
def acts_at_once(hand):
  """What he asked for stands in his words before the session has done it, with no code. He names a command by its words, and its line says that it stands still."""
  h = hand(); one = h.replies("bash('sleep 60')\nawait bash('sleep 61')"); h.makes("ended", name=one, value=None, code=None, fails=False, lines=0, gone=0, who="second"); h.tells(); h.bash("sleep 60", one); h.bash("sleep 61", one, 2)
  h.sends("/pause 60"); h.shows("You paused sleep 60", "‖  bash", no=["pause('"])
  h.press("■ stop"); h.sees("sleep 60, sleep 61?")
  h.press("■", 1); h.press("sleep 60?"); h.shows("stopping", no=["stopped", "/stop"])

@law((PARTS, '= by and by.kind == "run"', "= None"), (NEWS, " isinstance(each, Said) and each.sort in CONTROLS", " 0"), (PARTS, 'by.who == "furb"', "0"), (PARTS, "[True", "[2"), (PARTS, "if way_ or row", "if row"))
def no_kit_pause(hand):
  """A call that a kit holds for a moment has no row that says who paused it. His own pause has, and is no news to him. An agent that was put away has none for what never ran."""
  h = hand(); one = h.replies("await write('a.py', 'x')"); held = h.begin("write", "a.py", "x", "/home/ada/room", "", by=one)
  acts = lambda kind, by: (h.makes("call", name=f"{kind}#", kind=kind, by=by, words=[held]), h.tells(), h.rest())
  acts("pause", one); acts("resume", one); h.sees(no=["aused", "oes on"])
  h.deaf = True; h.sends("/pause a.py"); at = h.row; acts("pause", h.begin("run", "pause()", "@ada", "")); h.own["place"].seen = at; h.sees("You paused"); assert not h.own["unseen"]()
  acts("pause", h.begin("run", "pause()", "@ada", "")); assert h.page.count("You paused") == 1
  h = hand(); acts("stop", h.begin("run", "stop()", "furb", "")); h.sees(no=["stopped"])

@law((INPUT, 'those += [""] * any(', "those += [] * any("))
def still_pauses(hand):
  """The program of a pause can outlive its furb, and the session then names nothing that is held: it is paused all the same, and /resume lets it go on."""
  h = hand(); h.begin("run", "pause()", "@ada", ""); h.sends("/resume"); assert [one["code"] for one in h.of("run")] == ["resume()"]

@law((INPUT, ' " * (len("Preparing") - len(word_))', '"'), (INPUT, ' " ", "', ' "", "'))
def foot_still(hand):
  """What the foot offers keeps its place while the word before it goes from Thinking to Working and gets its seconds."""
  h = hand(); keys_ = lambda: (row := h.foot, row.index("esc esc"))
  one = h.begin("reply"); thinks = keys_(); h.writes(one, "await bash('make')"); h.rest(0.1); works = keys_(); h.rest(3); counts = keys_()
  assert "Thinking" in thinks[0] and "Working" in works[0] and re.search(r"\d+s", counts[0]) and len({thinks[1], works[1], counts[1]}) == 1

@law((WORK, " and (b.lasted >= 0.3 or again(0.3))", ""), (PARTS, ' if (b := awaited(s.talk)) and (me.now - b.at >= 0.5 or again(0.5)) else ""', ""), (SIDE, 'is_his(x) and x.row > s["row"]', "False"))
def no_blink(hand):
  """What is over in a moment lights no line and puts no word over a draft. What he said is work before the state of the session knows of it."""
  lit = lambda: "live" in [one[1].get("fill") for one in nodes(h.tree, "t")]
  h = hand(); h.done(h.replies("await bash('make')")); h.says("Go", "@ada"); h.rest(0.4); assert "Done" not in h.foot
  one = h.begin("reply"); h.grows(one, "await bash('ls')\nsay('It holds')\n"); h.bash("ls", one); h.step(far=0.01); h.sees("It holds", no=["Will say"]); assert not lit()
  h.rest(2); h.sees("Will say"); assert lit()

@law((SIDE, "TEMPS.match(path)", "0"), (SIDE, "n > 40 ", "1 "), (SIDE, 'f":{line}" * (line > 1)', '""'), (SIDE, "b and b.cut", "0"))
def what_changed(hand):
  """The side names the files of the project, no scratch, that a write changed and that are still there, and a press opens one at the changed line."""
  h = hand(); h.brings(reader='@press("file")\ndef _(where): notice(f"at {where}")')
  def writes(path, new="1", old=""): one = h.replies("x"); two = h.begin("write", path, new, "", old, by=one); h.ends(two, lines=1); h.done(one); return h.furb.view.talk.acts[two]
  h.gives["paths"] = ["/home/ada/room/a.py", "/home/ada/far.py", "/tmp/scratch.txt"]; old = "1\n" * 90 + "2"
  h.gives["whole"] = {"words": ["a.py", old + "\n3", "", old]}
  writes("gone.py"); writes("/tmp/scratch.txt"); writes("/home/ada/far.py"); writes("a.py", old[:9], old[:9]).cut = 1
  h.sees("Changed  2 files", "far.py", no=["gone.py  ", "scratch"]); h.press("≡ a.py"); h.shows("at ~/room/a.py:92")

@law((WINDOW, "); waits(", ""), (WINDOW, "line in (me.waits or ())", "0"), (WINDOW, "do_ in SPEAKS and me.dirty: keeps_state()", "0: pass"))
def draft_on_disk(hand):
  """A draft stands on this disk before furb has it, while a message has no answer or the link was cut: else the window after a kill says the older one over it."""
  two = lambda x: '"text": "two"' in json.dumps(x)
  for cut in 0, 1:
    h, those = hand(), []
    def hears(line, heard=h.hears):
      if line["do"] == "note" and two(line): those.append(two(h.asked("waits")[-1:]))
      if line["do"] == "say": assert not h.notes["window.main"]["draft"]["text"]; return []
      return heard(line)
    h.hears = hears; h.step(["lost", ""]) if cut else h.sends("One"); h.types("two"); h.rest(); cut and h.links(); assert those and those[0]

@law((WINDOW, '] + had["took"', ""), (WINDOW, "not known and ", ""), (WINDOW, "min(10 - every, 0)", "0"), (WINDOW, ', f"look {why}"', ""))
def late_look(hand):
  """A late look leaves what stood there, says nothing, and is asked again soon, even a rare one. One that fails says so once, and all that fail for one reason stand in one line."""
  h = hand(); asked, hears = {}, h.hears; h.hears = lambda line: asked.setdefault(line["kit"], []).append(line["key"]) or [] if line["do"] == "look" else hears(line)
  gives = lambda kit, how, **told: (h.step(["told", {how: {"key": asked[kit][-1], **told}}]), h.rest(0.2))
  h.brings(**{kit: f'@draws("foot")\ndef _(below): return column(below(), text(look("{kit}", "says", every={5 if kit == "old" else 600}) or "{kit} still looks"))' for kit in ("slow", "old")})
  gives("slow", "given", value=None); h.sees("slow still looks", no=["may be old"])
  h.rest(11); assert len(asked["slow"]) == 2
  for kit in asked: gives(kit, "refused", why="no door")
  assert h.page.count("may be old") == 1; h.press("why"); h.sees("no door")
  h.rest(25); gives("old", "refused", why="no door"); h.sees(no=["may be old"])

# Once nothing runs.

@law((RESTS, "or rested.called", ""), (RESTS, "before(rested.at + 2)", "0"), (RESTS, " any(not still(s) for s in works_here()", " works_here("), (RESTS, 'if looks(): rested.called = False', 'pass'))
def calls_him(hand):
  """Once all work ended or none can go on while he looks elsewhere, the terminal calls him once with what was said last, and never between two replies."""
  h = hand(); called = lambda: [one["notify"] for one in h.asked("act") if "notify" in one]
  def works(said, away=True): h.step(["focused", "" if away else "1"]); one = h.begin("bash", "make"); h.says(said); h.state(said={"who": "main", "text": said, "at": h.now}); h.ends(one)
  works("The doors are **red**", away=False); assert not called()
  works("The roof is **blue**"); assert not called()
  h.rest(6); assert called() == ["furb is done: The roof is blue"]
  h.begin("bash", "make"); h.ends(h.sessions["main"]["runs"][-1]["name"]); h.rest(6); assert len(called()) == 1
  works("It is open"); h.step(["focused", "1"]); works("It is shut"); h.rest(6); assert called()[1:] == ["furb is done: It is shut"]
  h.step(["focused", "1"]); h.step(["focused", ""]); h.state(does="works", last=h.now, why="Not logged in"); h.rest(6); h.rest(6); assert "main can't go on: Not logged in" in called()[-1]

@law((RESTS, "(unsent() or ", "("), (RESTS, " or not held_now() and (", " or ("), (RESTS, " or unheard()", ""), (RESTS, 'a.kind != "reply" or ', ""))
def calls_late(hand):
  """What he sent is work until its answer: he is called for its end once a cut link stands again, and not before a slow reply began. A word to a paused session is none."""
  for held, quick in ([], True), ([], False), ([""], True):
    h = hand(); h.state(held=held, does="paused" if held else "rests"); hears = h.hears; h.step(["lost", ""]); h.deaf = True; h.sends("Paint it"); h.step(["focused", ""])
    called = lambda: [one["notify"] for one in h.asked("act") if "notify" in one]; h.makes("said", who="@ada", about="", text="Paint it", ask="", key=h.own["on_way"]("say")[0]["key"])
    h.hears = lambda line: [{"kept": {"key": line["key"], "row": h.row - quick}}] if line["do"] == "say" else hears(line)
    if not quick: h.links(); h.ends(h.begin("bash", "ls"), []); h.tells(); h.rest(6); assert not called()
    h.makes("call", name="reply#", kind="reply", by="", line=None, words=["", 0, ""]); h.sessions["main"]["said"] = {"who": "main", "text": "The roof is blue", "at": h.now}
    if quick: h.links()
    else: h.tells(); h.state()
    h.rest(6); assert called() == ["furb is done: The roof is blue"] * (not held)

@law((WINDOW, 'if keys.on == "Sessions"', "if 0"))
def leaves_the_list(hand):
  """The list of the sessions is over once he goes to one beside it too, and lies over no talk to which he comes back."""
  h = hand(); h.goes("blue"); h.sends("/sessions"); h.shows("Search sessions"); h.goes("main"); h.goes("blue"); h.sees(no=["Search sessions"])

@law((RESTS, " offered[1]()", ""), (RESTS, " draft.text or", ""), (INPUT, 'or now_of(in_view())[0] == "works"', ""))
def twice_esc(hand):
  """Esc twice while nothing runs does what a kit offers, and the foot says so after the first. One alone does nothing, nor one that let go of his draft. Behind a message they stop it."""
  h = hand(); h.brings(back='@draws("esc twice")\ndef _(below): return "go back to the start", lambda: run("went()")'); went = lambda: len(h.of("run"))
  h.key("esc"); h.sees("Press esc again to go back to the start"); assert not went()
  h.rest(6); h.key("esc"); assert not went(); h.key("esc"); assert went() == 1
  h.types("Hel"); h.key("esc", "esc"); assert went() == 1
  h.state(read=0); h.sends("Go"); h.key("esc", "esc"); assert h.said[-1]["code"] == "stop()"

@law((VIEWS, " and not (v.reads and i.below)", ""), (WINDOW, " * (not self.said)", ""), (WINDOW, '.replace("@people", "")', ""), (WORK, " or a.did", ""))
def reads_first(hand):
  """Where a row has something to read a press opens that alone, and enter acts. What that ran stands in the talk in his words, with no code, and below it what it says."""
  h = hand(); h.brings(doors='class Doors(Sheet):\n  reads = True\n  def rows(self): return [item(name, f"{name} door", does=[("enter", "open it", lambda name=name: run("opens({it})", it=name, says=f"Open the {name} door"))], below=[text(f"It {is_}")]) for name, is_ in (("red", "is shut"), ("blue", "sticks"))]\n@command\ndef doors():\n  """The doors"""\n  show_view("Doors")')
  h.sends("/doors"); h.shows("It is shut", no=["It sticks"])
  h.press("blue door"); h.press("blue door"); assert "It sticks" in h.page and not h.of("run")
  h.key("enter"); ran = h.of("run")[-1]; assert ran["code"] == "opens('blue')" and h.key("esc") is None
  one = h.begin("run", ran["code"], "@ada", ran["did"]); h.makes("call", name="say#", kind="say", by=one, words=["@people", "", "It is blue"]); h.ends(one); h.tells(last=2); h.shows(no=["everyone", "opens(", "#"]); assert h.page.index("Open the") < h.page.index("It is blue") and h.finds("Open the blue door", 0, True) == "dim"

@law((WINDOW, ' and x["row"] + (s.line["do"] == "run")', ""))
def program_once(hand):
  """A program that he sent stands once on the page while it runs, whichever comes first, its row or the word that it was received."""
  for first in (False, True):
    h = hand(); h.says("Good morning"); h.key("ctrl+y"); h.deaf = True; h.sends("make()"); key = next(one["key"] for one in h.asked("send") if one["do"] == "run")
    h.row += 1; kept = ["told", {"kept": {"key": key, "row": h.row}}]
    if first: h.step(kept)
    h.begin("run", "make()", "@ada")
    if not first: h.step(kept)
    h.rest(3); assert h.page.count("make()") == 1

@law((SIDE, '(s.get("last") or me.now)', 's["last"]'), (SIDE, "while all_[1:] and measured(sum(all_, [])) > wide: all_.pop()", "pass"), (SIDE, ' if measured(counts_) + measured([(key_, "")]) < wide else None', ""), (PARTS, ", room_ - len(last) - 2", ""))
def counts_whole(hand):
  """The head of the sessions names each count whole or not at all, and its key goes before the last of them. So does the first row of a narrow window, before the folder loses its name."""
  for wide, row in ((120, "Sessions"), (54, "/room")):
    h = hand(wide=wide); h.stands("a", does="asks", question="Which port?"); h.stands("b", said={"who": "b", "text": "red", "at": h.now + 1}); h.stands("c", does="works", last=0); h.knows(1)
    assert h.line(row).rstrip().endswith("1 asks you  1 unread") and "quiet" not in h.page

ASIDE = 'class Aside(Page):\n  beside = True\n  def body(self): return [text("It stands beside")]\n@command\ndef aside():\n  """A page beside the talk"""\n  show_view("Aside")\n'

@law((APP, " and v.name != stands_by.away", ""), (APP, '  if keys.on == name: keys.on = ""\n', ""))
def app_beside(hand):
  """What stands beside the talk of an app stays while he writes, and goes once he closes it."""
  h = hand(opens={"parts": True}); h.brings(aside=ASIDE); h.step(["draft", "/aside", 6, 1]); h.key("enter")
  h.step(["holds", "Input"]); h.step(["draft", "Hello", 5, 2]); assert h.parts()["view Aside"]
  h.step(["holds", "Aside"]); h.step(["leaves", "Aside"]); assert "view Aside" not in h.parts()

@law((APP, "if seen and", "if 0 and"), (APP, "app.wrote if seen == app.seen else ", ""), (APP, "if seen and", "if"))
def app_draft(hand):
  """What he dictates stays, whatever he types in an app."""
  h = hand(opens={"parts": True}); draft = h.own["draft"]; draft.text = "Go"; h.step(["draft", "Go", 2, 1]); seen = h.parts()["draft"]["turn"]; draft.text = "Go now"
  for typed in (" a", " at"): h.step(["draft", "Go" + typed, 2, 2, seen]); assert draft.text == "Go now" + typed

@law((APP, "= app.saw ", ""), (APP, "max(app.most, int(n)) if n else", ""))
def app_place(hand):
  """What he reads in an app stays where his hand left it as more comes, and a newer furb gets as many rows as the app shows."""
  h = hand(opens={"parts": True})
  for n in range(150): h.says(f"row {n}", "@ada")
  talk = lambda: h.parts()["talk"]
  goes = talk()["goes"]; h.step(["sees", talk()["rows"][40]]); h.says("one more", "@bob"); h.rest(); assert talk()["goes"] == goes and "one more" in str(h.parts())
  h.step(["older", "140"]); assert len(talk()["rows"]) == 140

@law((VIEWS, '"" if me.parts else ', ""), (VIEWS, "if not me.parts: ", ""), (INPUT, ' if show("usable", c["name"]) is not None', ""))
def app_words(hand):
  """An app names no key of a terminal, nothing that only a terminal does and no command that is nothing there."""
  h = hand(opens={"parts": True}); h.brings(aside=ASIDE + '@draws("usable")\ndef _(below, name): return None if name == "aside" else below'); h.step(["draft", "/", 1, 1]); assert "aside" not in str(h.parts()["draft"]["names"])
  h.step(["draft", "/help", 5, 2]); h.key("enter"); those = str([v for k, v in h.parts().items() if k.startswith("rows ")])
  assert len(those) > 500 and not any(word in those for word in ("⌃", "ctrl+", "$EDITOR", "sidebar"))

@law((CHOOSE, '"later", "", "key ctrl+l', '"", "'), (APP, "v.none_()[2]", "[v.nothing()]"), (APP, "v.all_()\n", "v.all_() if v.seen is None else v.seen\n"), kits=("choose", "images"))
def app_card(hand):
  """An app shows pictures, its card turns to each question and puts one off, and an open list takes what comes and says that furb looks."""
  h = hand(opens={"parts": True}); h.gives |= {"images shown": {"frames": ["a"]}, "bytes": {"data": "iVBORw0KGgoAAAANSUhEUgAAAAEAAAAB"}}
  h.says("![A](a)"); h.asks("b"); h.asks("c"); h.step(["click", "view projects"]); h.stands("b"); h.knows(1); assert "2 sessions" in str(h.parts()); h.deaf = True; h.step(["seeks", "besi"]); said = str(h.parts()); assert all(one in said for one in ("['i', ", "turns main ask3", "key ctrl+l", "looking for besi"))

@law((WINDOW, "me.focused or not me.parts", "True"), (APP, ') or q.form.get("final"', ""), (APP, " questions()", " questions()[:1]"), (APP, " and rested.at", ""))
def app_calls(hand):
  """What calls for him stands in an app until somebody answered it, with no answer where nobody can undo it, and that all work ended until he looks or more begins."""
  h = hand(opens={"parts": True}); h.goes("two"); h.goes("main"); h.step(["focused", ""]); calls = lambda: {one["says"][:12]: one.get("answers") for one in h.parts()["calls"]}
  one = h.begin("reply", "opus/high"); h.asks("Ship it?", kind="yes", to="two"); last = h.asks("Drop it all?", kind="yes", final=True); assert [len(calls()[said]) for said in ("Ship it?", "Drop it all?")] == [2, 0]
  h.step(["click", calls()["Ship it?"][0][1]]); assert h.gave("answer") is True and [*calls()] == ["Drop it all?"]
  h.ends(last, value=True); h.ends(one); h.rest(20); assert [*calls()] == ["furb is done"]
  h.begin("reply", "opus/high"); assert not calls()

@law((WORK, " and b.words[1:]", ""))
def look_early(hand):
  """A look of a kit that the window hears of before its row draws as any other work, and no part of the window fails."""
  h = hand(); h.says("Go", "@ada"); one = h.begin("reply")
  h.state("main", runs=[*h.sessions["main"]["runs"], {"name": "look99", "by": one, "since": h.now, "line": 1, "text": "providers", "to": "", "limit": None, "usual": None, "stuck": None}])
  h.rest(); assert "failed" not in h.page

@law((WINDOW, "+ 600)", "+ 1e9)"), (WINDOW, "me.spent = 0 ", "pass "), (WINDOW, " or alone_", ""), (WINDOW, "me.now > me.began + 2", "1"), (WINDOW, "me.focused and acts_here()", "me.focused"), (SIDE, '"focused", "strikes"', '"focused"'))
def untouched(hand):
  """A window untouched for ten minutes draws the more seldom the more a frame takes, an app too, and nobody looks at it. A question and each act of his show at once."""
  for opens in ({"touched": 1}, {"parts": True}):
    h = hand(opens=opens); h.n, me = 10**9, h.furb.me; h.begin("reply"); h.step(["focused", True]); h.rest(610 * ("parts" in opens) or 1); at = me.drawn; h.rest(15); assert me.drawn == at and h.asked("pace")[-1] == 0.1
    h.rest(9); assert me.drawn > at
    for f in (lambda: h.asks("Which?"), lambda: h.key("down")): at = me.drawn; f(); assert me.drawn > at
    h.rest(610); at = me.told; h.state(said={"who": "main", "text": "Done", "at": h.now}); h.rest(60); assert me.told == at and "seen.main" not in me.notes
    h.key("down"); assert me.told > at and "seen.main" in me.notes

if __name__ == "__main__": prove()
