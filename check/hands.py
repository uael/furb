"""hands: what a key, a press or a word of a person does in the window, in a second: the widgets alone in front of a small daemon, with no window, no session and no build.

uv run -q --no-project -p 3.14 python -B check/hands.py [--once] [LAW ..]    --once plays no planted fault, and says which one lost its place

A law acts as he does, `h.key("ctrl+p")`, `h.types("go")`, `h.press("Send")` for a text that he sees, and looks at `h.page`, `h.draft` and `h.said`. What `h.gives` holds is asked once and kept for its time: after a change of it `h.rests(70)`. It holds on the widgets as they are, and is
played again with each fault that stands over it, as `@law((FILE, old, new))`: one that is green then proves nothing. A story of check/stories.toml says that the whole furb does a thing, and a law
here that a key at a wrong moment does no harm. A kit outside plays its own by `hands.prove(LAWS)` in its check.py."""
import ast, builtins, dis, functools, itertools, json, os, pathlib, re, sys, time, tomllib, traceback, types

ROOT = pathlib.Path(os.environ.get("STILL") or pathlib.Path(__file__).resolve().parents[1])
WIDGETS = "crates/furb-client/widgets"
INPUT, VIEWS, PARTS, WINDOW, WORK, SIDE, NEWS, STOPS, RESTS = (f"{WIDGETS}/{name}.py" for name in ("input", "views", "widgets", "window", "work", "side", "news", "stops", "rests"))
CHOOSE, CONTEXT, WAYS, TIPS = "kits/choose/window.py", f"{WIDGETS}/context.py", f"{WIDGETS}/ways.py", f"{WIDGETS}/tips.py"
LAWS, compiles = [], builtins.compile
kept = functools.lru_cache(None)(compiles)  # each hand reads the same texts, but for the one that a fault changed
builtins.compile = lambda text, name, mode="exec", *x, **more: (kept if isinstance(text, str) and not x and not more else compiles)(text, name, mode, *x, **more)

def law(*faults, kits=()):
  """A law with the faults that it has to see, and the kits that are on in it: those of the tree by name, any other by its folder."""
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
    self.links({"kits": [{"name": pathlib.Path(kit).name.removeprefix("furb-"), "title": "", "about": "A kit", "on": True, "window": self.text(f"{kit if '/' in str(kit) else f'kits/{kit}'}/window.py"), "settings": {name: one["default"] for name, one in tomllib.loads(self.text(f"{kit if '/' in str(kit) else f'kits/{kit}'}/kit.toml")).get("settings", {}).items() if "default" in one}, "folder": ""} for kit in kits]})
    self.rests()
  def links(self, *told):
    """The link stands, for the first time or again. A kit of a law comes by brings(): a door that a law opens by own["draws"] is heard by nobody."""
    self.deaf = False
    self.step(["linked"], *(["told", one] for one in ({"hello": {"you": "@ada", "owner": True, "build": "b", "root": "/furb", "home": "/home/ada", "now": self.now, "zone": 0}}, {"notes": self.notes}, {"people": [{"name": "@ada", "may": "command", "here": True, "faces": 1, "gone": 0}]}, *told)))
  def brings(self, **kits):
    """Kits of a law, each by its code."""
    self.links({"kits": [{"name": name, "title": "", "about": "", "on": True, "window": code, "settings": {}, "folder": ""} for name, code in kits.items()]}); self.rests()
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
      self.faults += [said for said, *_ in self.furb.notices if " failed: " in said and said not in self.faults]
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
  def press(self, said, n=0): self.step(["click", self.finds(said, n), 1, 1])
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
    """The page as text, with nothing laid out: no row wraps here, so a law on a height asks h.own["tall"](node, columns). What no act of his brought is drawn five times a second at most, as a rest of the pointer or what another session does: h.rests() stands before it."""
    return "\n".join("".join(one[0] for one in row).rstrip() for row in drawn(self.tree)).replace("\u00a0", " ")
  def lit(self):
    """The press of the row that is lit, since he leapt to it."""
    return next((node[1].get("on") for node in nodes(self.tree, "tcr") if node[1].get("fill") == "mark"), None)
  @property
  def draft(self): return self.own["whole"]()
  # What the daemon knows.
  def stands(self, name, **words):
    self.sessions[name] = {"id": name, "name": name, "project": "p", "folder": "/home/ada/room", "top": "/home/ada/room", "by": "@ada", "does": "rests", "why": "", "since": self.now, "born": self.now, "last": self.now, "first": "", "said": None, "question": "", "model": "opus/high", "used": 1000, "cached": 0,
      "window": 200000, "cost": 0.0, "cwd": "/home/ada/room", "runs": [], "asks": [], "owes": [], "held": [], "clock": None, "commands": [], "row": 0, "read": 1 << 30, "unread": [], "cuts": []} | words
  def knows(self): self.step(["told", {"sessions": [self.brief(name) for name in self.sessions]}])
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
  def begins(self, kind, *words, by="", line=None, to="main", text=""):
    """A program or a call that runs from now on: its name."""
    row = self.makes("call", to, name=f"{kind}#", kind=kind, by=by, line=line, words=[*words])
    self.tells(to)
    self.state(to, does="works", since=self.now, runs=[*self.sessions[to]["runs"], {"name": f"{kind}{row}", "by": by, "since": self.now, "line": line, "text": text or str([*words, ""][0])[:200], "to": "", "limit": None, "usual": None, "stuck": None}])
    return f"{kind}{row}"
  def ends(self, one, value=None, to="main", **words):
    self.makes("ended", to, **{"name": one, "error": "", "value": value, "code": None, "fails": bool(words.get("error")), "stopped": "", "lines": 0, "gone": 0, "who": "", **words})
    self.tells(to)
    left = [run for run in self.sessions[to]["runs"] if run["name"] != one]
    self.state(to, runs=left, does="works" if left else "rests", asks=[ask for ask in self.sessions[to]["asks"] if ask["name"] != one])
  def bash(self, command, by, line=1): return self.begins("bash", command, "", 600, ".", None, by=by, line=line)
  def changes(self, path):
    one = self.begins("reply"); self.writes(one, f"await write({path!r}, '1')"); two = self.begins("write", path, "1", by=one, line=1); self.ends(two, lines=1); self.ends(one)
  def writes(self, one, code, to="main"): self.makes("wrote", to, name=one, text=code); self.tells(to)
  def replies(self, code):
    one = self.begins("reply"); self.writes(one, code); return one
  def speaks(self, text, to="main", by="", line=None): return self.makes("call", to, name="say#", kind="say", by=by, line=line, words=["", "", text])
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
        self.row = row
        return [{"rows": {"in": name, "rows": self.rows[name][-1:]}}, {"kept": {"key": key, "row": row}}]
      case "answer":
        self.sessions[name]["asks"] = [ask for ask in self.sessions[name]["asks"] if ask["name"] != line["name"]]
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

def fault(f, kits, change=()):
  try: f(lambda **how: Hand(change, kits, **how))
  except Exception as why:
    if type(why) is LookupError: raise  # a planted fault that lost its place
    at = [one for one in traceback.extract_tb(why.__traceback__) if one.name == f.__name__][-1]
    return f"{pathlib.Path(at.filename).name}:{at.lineno}: {'' if isinstance(why, AssertionError) else type(why).__name__ + ' '}{str(why) or 'it does not hold'}"

def twice():
  """The names that two files of the widgets define, and each constant or def that stands twice in one: in one space the later one takes the place of the other for all who call it. So does a press of one name in two files, of kits too."""
  at, defs = {}, set()
  for file in sorted((ROOT / WIDGETS).glob("*.py")):
    for node in ast.parse(file.read_text()).body if file.name != "kernel.py" else ():
      if hasattr(node, "name"): defs.add(node.name)
      for name in [node.name] if hasattr(node, "name") else [one.id for to in getattr(node, "targets", ()) for one in ast.walk(to) if isinstance(one, ast.Name)]: at.setdefault(name, []).append(file.name)
  for file in [*(ROOT / WIDGETS).glob("*.py"), *ROOT.glob("kits/*/window.py")]:
    for names in re.findall(r'\bpress\(((?:"[a-z]+"(?:, )?)+)', file.read_text()):
      for name in re.findall("[a-z]+", names): at.setdefault(f"the press {name}", []).append(f"{file.parent.name}/{file.name}")
  return [f"{name} in {' and '.join(sorted(files))}" for name, files in at.items() if name != "_" and len(files) > 1 and (len({*files}) > 1 or name.isupper() and len(name) > 1 or name in defs)]

def early():
  """Where `[x[0]] * bool(x)` reads what `bool(x)` says is not there: Python works the left side out first."""
  return [f"{file.name}:{node.lineno}" for file in [*sorted((ROOT / WIDGETS).glob("*.py")), *sorted(ROOT.glob("kits/*/window.py"))] for node in ast.walk(ast.parse(file.read_text())) if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult)
    and isinstance(node.right, ast.Call) and getattr(node.right.func, "id", "") == "bool" and node.right.args and isinstance(x := node.right.args[0], ast.Name) and any(isinstance(one, ast.Subscript) and getattr(one.value, "id", "") == x.id and not isinstance(one.slice, ast.Slice) for one in ast.walk(node.left))]
def unknown():
  """The names that a file of a window reads and nobody gives it: window.py sees its own alone, a kit those of window.py, and the other files of furb all of them. Such a line fails only once it is drawn."""
  codes = lambda code: [code, *[inner for one in code.co_consts if isinstance(one, types.CodeType) for inner in codes(one)]]
  names = lambda file, *ways: {(one.argval, line) for code in codes(compile(file.read_text(), str(file), "exec")) for line, one in lined(code) if one.opname in ways}
  def lined(code):
    line = 0
    for one in dis.get_instructions(code): line = one.positions.lineno or line; yield line, one
  own = {file: {name for name, _ in names(file, "STORE_NAME", "STORE_GLOBAL")} for file in [*(ROOT / WIDGETS).glob("*.py"), *ROOT.glob("kits/*/window.py")] if file.name != "kernel.py"}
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

@law((WINDOW, 'if one_.strip().lower() in (str(n + 1), ', 'if one_.strip().lower() in ('), (WINDOW, "return [] if -1 in got else got", "return [n for n in got if n >= 0]"))
def digit(hand):
  """A message that begins with the number of a choice stays his own words, and the number alone chooses."""
  h = hand(); h.asks("Which one?", "Postgres", "SQLite", kind="many", free=True); h.rests()
  h.sends("2"); assert h.of("answer")[-1]["value"] == ["SQLite"] and not h.draft, (h.said, h.draft)
  h.asks("Which ones?", "Postgres", "SQLite", kind="many", free=True); h.rests(); h.sends("2, both of them"); assert h.of("answer")[-1]["value"] == ["2, both of them"], h.said
  h.asks("Which one?", "Postgres", "SQLite", free=True); h.rests()
  h.sends("2 of the tests fail"); assert h.of("answer")[-1]["value"] == "2 of the tests fail", h.said

@law((INPUT, 'if said.count("\\n") + 1 >= WIDTH[0]', 'if 0'), (INPUT, 'else f"![{t[2]}]({t[1]})" if t[0] == "picture"', 'else "" if t[0] == "picture"'))
def pasted(hand):
  """A long paste is one sign in the draft, and goes out whole, also after it came back by the arrow up."""
  h, long = hand(), "\n".join(f"line {n}" for n in range(40))
  h.types("fix "); h.step(["paste", long]); assert "line 7" not in h.page and "40 lines" in h.page, h.page
  h.key("ctrl+c", "up"); h.step(["paste", "/tmp/a b.png".replace(" ", "\\ ")]); h.key("enter")
  assert "line 7" in h.said[-1]["text"] and "](/tmp/a b.png)" in h.said[-1]["text"], h.said

@law((INPUT, "def joins(early_):", "def joins(early_):\n  return"), (WINDOW, 'if view.id: me.notes', 'if 0: me.notes'))
def anew(hand):
  """The draft of a window that closed stands in the next one, and what he types there before the session stands goes on in it."""
  h = hand(); h.types("a long plan"); h.rests(); h.step(["goes"])
  n = hand(notes=h.notes); assert n.draft == "a long plan", n.draft
  own = Hand.links
  try:
    Hand.links = lambda self, *told: (self.types(", and more"), own(self, *told))
    n = hand(notes=h.notes)
  finally: Hand.links = own
  assert n.draft == "a long plan, and more", n.draft

@law((INPUT, 'text("  ", icon(kind), w=4)', 'text("", w=4)'), (INPUT, "if not low: paths = ", "if 0: paths = "), (INPUT, 'o = {"fill": "mark" if on_ else "", ', 'o = {'))
def signs(hand):
  """Behind @ each name has the sign and the color of its kind, the file that the agent changed last stands first, then the folders, and the row where he stands is lit."""
  h = hand(); h.gives["paths"] = ["b.md", "docs/", "a.md"]
  h.changes("docs/a.md")
  h.types("@"); h.rests(); rows = [those for row in drawn(h.tree) if (those := [p for p in row if p[1][:5] == "take "])]
  assert ["".join(p[0] for p in row).split()[:2] for row in rows] == [["≡", "docs/a.md"], ["◧", "docs/"], ["≡", "a.md"], ["≡", "b.md"]], h.page
  assert [next(p[2] for p in row if p[0].strip() and "aside" not in p[2]).split()[0] for row in rows] == ["dim", "number", "call", "call"], rows
  assert '"fill": "mark"' in json.dumps(h.tree), "no row is lit"

@law((WORK, 'if b.kind == "bash" and b.end is None else []', "if 0 else []"), (WORK, "\", failed\" if those else f\"Failed at line {bad[0]}\"", '"Computed"'))
def came_out(hand):
  """A command that failed says so in color, also where its program goes on from it, and a search that found nothing does not. What runs shows its last three rows, and a program that raised says at which line."""
  h = hand(); one = h.replies("await asyncio.gather(..)")
  two, three = h.bash("make test", one), h.bash("grep -c x a", one)
  h.ends(two, value="2 failed", code=1, lines=1); h.ends(three, value="", code=1); h.ends(one); h.rests()
  assert h.finds("exit 1", look=True) == "warn" and "Ran make test, ran grep" in h.page, h.page  # what failed stands first
  h.says("So"); one = h.replies("x = 1\ny = z"); h.makes("told", name=one, text="", fault={"line": 2, "why": "NameError: z"}); h.tells(); h.ends(one); h.rests()
  assert "Failed at line 2" in h.page and "NameError: z" in h.page, h.page
  one = h.replies("await bash('make')"); two = h.begins("bash", "make", by=one, line=1)
  h.step(["told", {"grows": {"in": "main", "name": two, "from": 0, "text": "row one\nrow two\nrow three\nrow four\n"}}]); h.rests()
  assert "row one" not in h.page and all(f"row {n}" in h.page for n in ("two", "three", "four")), h.page

@law((WINDOW, 'if not said or (choice.of, choice.by) == (q.key, said) or', 'if not said or'), (WINDOW, 'return "message" if hasty(q) or came[q.key][1] else', 'return'), (INPUT, 'own_words(q, len(those), gives(q) == "words")', "own_words(q, len(those))"), (INPUT, '"answer" if q and gives(q) != "message" else', '"answer" if q else'), (INPUT, '("  the question stays open" if', '("" if'), (INPUT, 'fill="mark" if n == at else "fill"', 'fill="mark" if n == at else ""'))
def enter_gives(hand):
  """What enter does while a question waits is one thing in the card, under the input and in the foot. What he began before it came is a message. An answer that he lights then is his answer, and his draft stays. What he writes after it came are his own words."""
  h = hand(); two = [{"value": one, "label": one, "said": f"It is {one}"} for one in ("red", "blue")]
  h.types("half"); one = h.asks("Which one?", *two, free=True); h.rests()
  assert "the question stays open" in h.page and "send" in h.page.split("\n")[-1] and "Submit" not in h.page and not h.lit(), h.page
  h.press("blue"); assert h.lit() == f"answer main {one} 2" and "with blue, your message stays here" in h.page and "answer" in h.page.split("\n")[-1] and "Submit" in h.page, h.page
  h.types("x"); assert "the question stays open" in h.page and not h.lit(), h.page
  h.key("backspace", "enter"); assert h.of("answer")[-1]["value"] == "blue" and h.draft == "half" and not h.of("say"), h.said
  h.key("ctrl+c"); one = h.asks("And now?", *two, free=True); h.rests(); assert h.lit() == f"answer main {one} 1", h.page
  assert all(node[1].get("fill") for node in nodes(h.tree, "tcr") if str(node[1].get("on")).split(" ")[0] in ("answer", "ownwords")), h.tree  # the whole row takes the press
  h.types("neither"); assert h.lit() == f"ownwords main {one}" and "Your own answer" in h.page and "Submit" in h.page, h.page
  h.key("enter"); assert h.of("answer")[-1]["value"] == "neither", h.said

@law((WINDOW, " or he_lit(q)", ""), (INPUT, "if along: send(", "if 0: send("), (WINDOW, " or an_order(said)", ""), (WINDOW, 'not q.form.get("final") and ', ""), (INPUT, " and not goes_along(q): return", ": return"), (INPUT, "if q and not slash:", 'if q and said[0] != "/":'))
def words_go_along(hand):
  """An answer that he lit stays lit as he writes on, and his words go right behind it. An order and words for another session are none of these. Where nobody can undo it his words, also a path, are an answer of their own."""
  h = hand(); two = [{"value": one, "label": one, "said": f"It is {one}"} for one in ("red", "blue")]
  one = h.asks("Which one?", *two, free=True); h.rests(); h.press("blue"); h.types("but tiny")
  assert h.lit() == f"answer main {one} 2" and "with blue and your words" in h.page, h.page
  h.key("enter"); assert h.of("answer")[-1]["value"] == "blue" and (h.of("say")[-1]["text"], h.of("say")[-1]["about"]) == ("but tiny", "Which one? blue") and not h.draft, h.said
  one = h.asks("And now?", *two, free=True); h.rests(); h.press("It is blue"); h.types("/help"); assert "the question stays open" in h.page and not h.lit(), h.page
  h.key("ctrl+c"); h.stands("far"); h.knows(); h.types("@far go on"); h.key("enter"); assert len(h.of("answer")) == 1, h.said
  h.press("It is blue"); h.key("enter"); assert len(h.of("answer")) == 2 and len(h.of("say")) == 2, h.said
  h.asks("Gone for good?", *two, free=True, final="It is gone"); h.rests(3); h.press("It is blue"); h.types("/tmp/x"); assert (h.lit() or "").startswith("ownwords"), h.page
  h.key("enter"); assert h.of("answer")[-1]["value"] == "/tmp/x", h.said

@law((INPUT, "short(name, max(8, left_))", "name"), (INPUT, "pays() * (measured(pieces(goes_)) + measured(pieces(pays())) <= beside_ways())", "pays()"))
def names_the_model(hand):
  """The row under the input names the model and how much it thinks before all else. In a narrow window the account goes first, and then the name of the session is cut."""
  for wide, name, held in (70, "How furb works in all of its parts", ("to How furb", "…", "opus", "high")), (100, "Doors", ("to Doors", "opus", "high", "account ada")):
    h = hand(wide=wide); h.step(["told", {"accounts": [{"name": "ada", "of": "claude", "who": "", "why": "", "until": None, "limits": []}]}]); h.sessions["main"]["name"] = name; h.says("Hi", "@ada"); h.state(); h.rests()
    row = next(row for row in h.page.split("\n") if "Prompt" in row); assert all(one in row for one in held) and len(row) <= wide - 4 and ("account" in row) == (wide > 70), row

@law((INPUT, "[*first * (not q), *own_", "[*first, *own_"), (INPUT, "column(hints(shown_, stands_), hints(", 'column(hints(shown_, [("  ", "")]), hints('))
def keys_in_order(hand):
  """Below a question the key that stops the work is the last one, before he writes and after, and both rows of keys begin at one column."""
  h = hand(wide=70, high=55); h.begins("reply"); h.asks("Which one?", "Postgres", "SQLite", free=True); h.rests()
  for said in ("", "neither of them"):
    h.types(said); rows = h.page.split("\n")[-2:]; keys_ = " ".join(rows)
    assert keys_.find("answer") < keys_.find("stop"), rows
    if said: assert all(len(row) - len(row.lstrip()) == 2 for row in rows), rows

@law((INPUT, "if not callable_(): return notice(", "if 0: return notice("), (INPUT, "if low or hand.whom else 0", "if low else 0"), (PARTS, 'plate(column(*told_), "fill", soft=False)', "column(*told_)"), (PARTS, "sight.over = None if middle_ else told_", "sight.over = None"), (INPUT, '" " * bool(draft.text[:draft.caret][-1:].strip()) + sign_', "sign_"))
def for_whom(hand):
  """A press on whom his words go to lists the others first, and keeps what he wrote. With nobody else it says so, and writes nothing."""
  h = hand(); h.gives["paths"] = ["src/", "a.py"]; h.says("Hi"); h.step(["click", "others", 1, 1]); assert "Nobody else is here yet" in h.page and not h.draft, h.page
  assert re.search(r'"lift": true.{0,150}"fill": "fill".{0,300}Nobody else', json.dumps(h.tree)), "it stands on no ground of its own"
  assert "Nobody else" in json.dumps(nodes(h.tree, "f")[0][1].get("clear")), "the page does not give way to it"
  h.stands("judge"); h.knows(); h.types("look at it"); h.step(["click", "others", 1, 1]); h.rests(); assert 0 < h.page.find("◇ judge") < h.page.find("src/"), h.page
  h.key("enter"); assert h.draft == "@judge look at it", h.draft
  h.key("end"); h.press("@ files"); h.rests(); assert h.draft == "@judge look at it @" and "src/" in h.page, (h.draft, h.page)

@law((WORK, "if for_loop(command): return", "if 0: return"), (WORK, "not for_loop(plain(first)) else", "1 else"), (WORK, r"(?!\d[\d,.]* total\Z)", ""), (WORK, 'if TOTAL.match(last) and', "if 0 and"))
def names_all_work(hand):
  """A loop that only prints and waits is named beside the test that ran with it, since the time of the row is that of both, and the sum of a wc is no result of what the row names."""
  loop = 'for i in $(seq 1 70); do echo "line $i"; sleep 1; done'
  h = hand(); one = h.replies("await asyncio.gather(bash(loop), bash('python3 test_shop.py'))"); a, b = [h.begins("bash", said, by=one, line=1) for said in (loop, "python3 test_shop.py")]
  h.ends(b, "OK"); h.state(does="waits"); h.rests(9); assert "a loop with echo" in h.page, h.page
  h.ends(a, "line 70"); h.ends(one); h.rests(); assert "Ran a loop with echo, test_shop.py" in h.page, h.page
  h.says("So"); one = h.replies("await bash('ls -la . docs; wc -c docs/*')"); a = h.begins("bash", "ls -la . docs; wc -c docs/*", by=one, line=1); h.ends(a, " 4000 docs/a.md\n 128533 total"); h.ends(one); h.rests()
  assert "Ran ls" in h.page and "128533" not in h.page, h.page
  h.says("So"); one = h.replies("await bash('make')\nawait bash('wc -c docs/*')")
  for n, said in enumerate(("make", "wc -c docs/*"), 1): h.ends(h.begins("bash", said, by=one, line=n), "128533 total")
  h.ends(one); h.rests(); assert "Ran make" in h.page and "128533" not in h.page, h.page

@law((WINDOW, "return me.now - at < 0.7", "return False"))
def too_soon(hand):
  """A press in the moment in which a question comes was meant for what stood there before, and so was what he had begun to write."""
  h = hand(); h.asks("Which one?", "Postgres", "SQLite", free=True); h.press("SQLite"); assert not h.said and "press again" in h.page, (h.said, h.page)
  h.rests(); h.press("SQLite"); assert h.of("answer")[-1]["value"] == "SQLite", h.said
  h.types("go on"); h.asks("Which one?", "Postgres", "SQLite", free=True); h.rests(); h.key("enter")
  assert [one["text"] for one in h.of("say")] == ["go on"] and len(h.of("answer")) == 1, h.said

@law((INPUT, "return bool(questions() or faster())", "return bool(questions())"), (INPUT, "if a := faster(): del came", "if a := None: del came"))
def outpaced(hand):
  """A question that another person answered first says so, and stays until he goes on."""
  h = hand(); one = h.asks("Ship it?", kind="yes"); h.rests(); h.ends(one, True, who="@bob"); h.rests()
  assert "bob answered" in h.page and "Ship it?" in h.page, h.page
  h.press("go on"); h.rests(); assert "bob answered" not in h.page, h.page

@law((PARTS, 'paged(show("asks in a row", questions()[0])) if questions() else ""', '""'), (INPUT, '  keys.on = ""\n  takes_keys(key_)', "  pass"))
def in_a_row(hand):
  """While a list has the page a question is one row over it, and a press there brings its card."""
  h = hand(); h.asks("Which one?", "Postgres", "SQLite"); h.rests(); h.furb.show_view("Context"); h.rests()
  assert "Which one?" in h.page and "SQLite" not in h.page, h.page
  h.press("Which one?"); h.rests(); assert "SQLite" in h.page, h.page

@law((CHOOSE, "  if not (those := below()): nums.clear()", "  those = below(); nums.clear()"), kits=("choose",))
def number(hand):
  """A question keeps its number while others are open, since he may just write the answer to it."""
  h = hand(); one, *_ = [h.asks(f"Is {n} right?", "it is", "no way") for n in "ABC"]; h.rests()
  h.ends(one, "it is"); h.rests(); assert "2  Is B right?" in h.page and "3  Is C right?" in h.page, h.page

@law((WINDOW, 'if s.line["do"] not in ("open", "sessions"): do("send", s.line)', "if 0: pass"), (INPUT, 'fills(sent.pop(held_).line["text"])', 'fills(sent[held_].line["text"])'))
def called(hand):
  """What he sent with no link goes out once it stands again, and esc takes it back before that, alone."""
  h = hand(); h.step(["lost", "the daemon is gone"]); h.deaf = True
  h.sends("delete it"); h.sends("no, keep it"); h.key("esc"); assert h.draft == "no, keep it", h.draft
  h.key("ctrl+c"); h.links(); h.rests()
  assert [line["text"] for line in h.said] == ["delete it"], h.said

@law(("crates/furb-client/widgets/widgets.py", '(s.get("does") == "halted")', "0"), ("crates/furb-client/widgets/widgets.py", "else me.why * (", "else me.why * 0 * ("), ("crates/furb-client/widgets/widgets.py", '"" if halts() else show(', "show("))
def says_why(hand):
  """A session that does not open and a daemon that refuses his home say why whole, with what he can do at the end, and nothing claims to load."""
  h = hand(); why = "Another furb made this, with the version 99, and this one knows 101 alone. Nothing was changed. To begin anew move `index` out of ~/h"
  h.state(does="halted", why=why); h.rests(); assert "out of ~/h" in h.page and "What shall we do" not in h.page, h.page
  h = hand(); h.own["view"].talk.come = False; h.step(["lost", why]); h.deaf = True; h.rests(3); assert "out of ~/h" in h.page and "Loading" not in h.page, h.page

@law((WINDOW, 'out.insert(0, ["waits", those, None])', "pass"), (WINDOW, "in me.waits or ()", "in ()"), (WINDOW, "if me.dirty and view.id:", "if me.dirty and me.linked:"))
def waits(hand):
  """What he sent and wrote with no link stands on this machine, so the window after a killed one says it once, in his order, and has his draft."""
  h = hand(); h.step(["lost", "the daemon is gone"]); h.deaf = True
  h.sends("keep the first"); h.sends("then the second"); h.types("and this"); h.rests()
  held = lambda h: ([one for kind, one, _ in h.did if kind == "waits"] or [[]])[-1]
  n = hand(notes=h.notes, waits=held(h)); n.rests()
  assert [line["text"] for line in n.said] == ["keep the first", "then the second"] and n.draft == "and this" and held(n) == [], (n.said, n.draft)

@law((WINDOW, "if do_ in SPEAKS and me.dirty: keeps_state()", "if 0: pass"), (INPUT, "return dict.update(draft, other_)", "return"), (INPUT, 'if other_["turn"] <= draft.turn: return', "pass"), (INPUT, "said_ * (not draft.text.startswith(said_))", "said_ or draft.beside"), (INPUT, 'dict.__setitem__(draft, "beside", said_', 'draft.__setitem__("beside", said_'), (INPUT, "if me.notes[at] is there: ", ""))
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

@law((INPUT, "if draft.asked and draft.asked not in", "if 0 and draft.asked not in"), (INPUT, "if why and whole() == said: draft.asked", "if 0: draft.asked"))
def late(hand):
  """What he wrote to a question that somebody else answered first goes nowhere until he says so once more."""
  h = hand(); one = h.asks("Ship it?", kind="yes"); h.rests(); h.types("yes"); h.ends(one, False)
  h.key("enter"); assert not h.said and h.draft == "yes" and "is over" in h.page, (h.said, h.page)
  h.key("enter"); assert h.of("say")[-1]["text"] == "yes", h.said
  one = h.asks("Ship it?", kind="yes"); h.rests()
  h.hears = lambda line, hears=h.hears: h.ends(one, False) or [{"refused": {"key": line["key"], "why": "it is over"}}] if line["do"] == "answer" else hears(line)
  h.sends("yes"); h.key("enter"); assert len(h.of("say")) == 1, h.said

@law((INPUT, "if to and to[\"id\"] != view.id:", "if 0:"), (INPUT, 'not in [p["name"] for p in me.people]', "not in []"))
def named(hand):
  """Words that begin with the name of an agent go to that one, and he reads where they went. The name of a person, of nobody or of this session leaves them here."""
  h = hand(); h.stands("judge"); h.stands("ada"); h.state("judge"); h.state("ada")
  h.sends("@judge stop that"); assert h.said[-1]["in"] == "judge" and "sent to judge, and not to main" in h.page, (h.said, h.page)
  for said in "@ada look", "@main go on", "@judges are here", "judge it": h.sends(said); h.key("esc"); assert h.said[-1]["text"] == said and h.said[-1]["in"] == "main", h.said

@law((WINDOW, """f"__builtins__['{c['name']}']({""", """f"{c['name']}({"""), (PARTS, """r"\\1(", code_)""", """r"\\g<0>", code_)"""))
def bound(hand):
  """A command stays the one of its kit when the agent binds its name, and it stands in the past as he wrote it."""
  h = hand(); h.state(commands=[{"name": "skills", "about": "Which are on", "words": [{"name": "find", "type": "str", "must": False, "choices": []}]}]); h.rests()
  h.sends("/skills git"); assert h.of("run")[-1]["code"] == "__builtins__['skills']('git')", h.said
  h.begins("run", h.of("run")[-1]["code"], "@ada", ""); assert "/skills git" in h.page and "__builtins__" not in h.page, h.page

@law((INPUT, 'if why: notice(f"The newest furb', 'if 0: notice(f"The newest furb'), (INPUT, 'do("anew", True)', 'do("anew")'), (RESTS, "+ 30 - me.now", "- me.now"), (RESTS, "found() or questions()", "found()"), (RESTS, "or me.marks or", "or"), (RESTS, "me.newer != me.tries and", ""), (INPUT, "if me.tries and is_used()", "if 0"))
def stays(hand):
  """A window takes the newest furb only once that one has drawn a page, and else it stays with his draft and says why. By itself it does so once he let it be for half a minute with nothing open, and it tries none twice."""
  h = hand(); h.types("a long plan"); h.key("f7"); goes = lambda: [one for kind, one, _ in h.did if kind == "anew"]
  h.step(["ended", "anew", "dyld: Library not loaded"]); assert goes() == [True] and "dyld" in h.page and h.draft == "a long plan", (goes(), h.page)
  h.key("f7"); h.step(["ended", "anew", ""]); assert goes() == [True, True, None], goes()
  h = hand(); h.step(["told", {"newer": "b"}]); h.asks("Which one?", "red", "blue"); h.rests(60); assert not goes(), goes()
  h.key("ctrl+c"); h.types("a plan"); h.rests(20); h.step(["marked", [["a row", False, 0, 0]]]); h.rests(60); assert not goes(), goes()
  h.key("left"); h.rests(31); assert goes() == [True], goes()
  h.types("x"); h.step(["ended", "anew", ""]); h.rests(20); assert goes() == [True], goes()
  h.rests(11); h.step(["ended", "anew", "torn"]); h.rests(60); assert goes() == [True, True] and h.draft == "a plaxn", (goes(), h.draft)
  h.step(["told", {"newer": "c"}]); h.rests(1); h.step(["ended", "anew", ""]); assert goes() == [True, True, True, None] and h.of("restart"), goes()

@law((WINDOW, "if not_yet(): return", "if 0: return"), (WINDOW, 'held=me.now + 0.6 if', "held=0.0 if"), (WINDOW, "me.now < me.held and", ""), (WINDOW, 'kind == "marked", 0.0, [', 'kind == "marked", me.held, ['))
def one_page(hand):
  """A window that begins on a session draws no page before that one is there, so what stood on the terminal stays. It waits 0.6 s at most, and never once he types."""
  h = hand(opens={"session": "main"}); assert "What shall we do" in str(h.first), h.first
  def begins(): h.furb.me.drawn, h.furb.me.held, h.furb.view.talk.come, h.tree = 0.0, h.now + 0.6, False, None; h.step(far=0.1); assert not h.tree, h.page
  begins(); h.step(far=0.6); assert h.tree
  begins(); h.types("a"); assert h.tree

@law((INPUT, 'startswith(draft.text.lower())]', 'startswith(draft.text.lower()[:1])]'), (INPUT, "fault_in(a) for a in reversed", "None for a in reversed"), (INPUT, "any(got is not None and path not in", "any(0 and path not in"))
def grey(hand):
  """The grey rest is what followed the last time that he began so, but for a command that failed or a file that is gone. The arrow to the right takes it."""
  h = hand(); h.gives["sent"] = [{"who": "@ada", "text": one, "at": 1} for one in ("play the wall", "play the rest", "paint", "see @gone.md too", "see @old.md first", "/away forever", "/away for now")]; h.rests(20)
  h.gives["paths"] = ["old.md"]
  h.types("play the r"); assert "est" in h.own["rest"](), h.own["rest"]()
  h.key("right"); assert h.draft == "play the rest", h.draft
  h.key("ctrl+u"); h.types("pr"); assert not h.own["rest"](), h.own["rest"]()
  h.key("ctrl+u"); h.types("see "); h.rests(); assert h.own["rest"]() == "@old.md first", h.own["rest"]()
  h.state(commands=[{"name": "away", "about": "Away", "words": [{"name": "task", "type": "str"}], "kit": "x"}])
  one = h.begins("run", "away('forever')", "@ada", ""); h.writes(one, "away('forever')"); h.makes("told", name=one, text="No", fault={"line": 1, "why": "Refused: nobody is there"}); h.tells(); h.ends(one)
  h.key("ctrl+u"); h.types("/away "); h.key("esc"); h.rests(); assert h.own["rest"]() == "for now", h.own["rest"]()

@law((WORK, "elif not is_prose(said) or len(said) < 60: continue", "elif True: continue"), (WORK, "return bool(full) and len(", "return bool(full) or len("), (PARTS, 'base="dim" * bool(s.quiet)', 'base=""'), (WORK, "waits_ = any(b.end", "waits_ = True or any(b.end"), (WORK, "bool(texts_) and", "0 and"))
def comes(hand):
  """A long text that a program builds and says afterwards comes as the words that it is, quietly, and as the answer once its say() stands there. A file of code comes as code."""
  h = hand(); one = h.begins("reply"); text = "# A cart\nA picture helps **a person** see that this is the right thing, and\nthen he reads `price` and all that stands beside it in the row.\n"
  grows = lambda name, more, at=0: (h.step(["told", {"grows": {"in": "main", "name": name, "from": at, "text": more}}]), h.rests())
  code = 'essay = """' + text; grows(one, code)
  assert "helps a person see" in h.page and not any(sign in h.page for sign in ("**", "essay", "Writing code")) and "dim" in h.finds("helps", look=True), h.page
  grows(one, code + '"""\nsay(essay)'); assert "say(" not in h.page and "dim" not in h.finds("helps", look=True) and "Not said yet" not in h.page, h.page
  h.writes(one, code + '"""\nsay(essay)'); h.speaks(text, by=one, line=5); h.tells(); h.ends(one); h.rests()
  assert h.page.count("helps") == 1 and "Computed" not in h.page, h.page
  two = h.begins("reply"); grows(two, 'page = """def area(x):\n  return cost(x) + 1\n\nclass Row:\n  high = area(3)\n  wide = area(high)\n"""\n'); assert "Writing code" in h.page and "return cost(x)" in h.page, h.page
  h = hand(); h.speaks("Blue", by=h.replies('make()\nsay("Blue")'), line=2); h.tells(); assert h.page.index("make") < h.page.index("Blue"), h.page

@law((WINDOW, "if a.exit == 141: a.exit = 0", "pass"), (WORK, '"=" not in name and name not in SHELL', '"=" not in name'), (WORK, 'if by_ := by_command(b): return f"{verb} {by_}"', "pass"), (WORK, 'elif some[0].kind == "look"', "elif 0"), (WORK, "return next((r for r in reversed(rows) if NAMES_IT.search(r)", "return next((r for r in reversed(rows) if (r)"), (WORK, "or re.search(rf", "or 0 and re.search(rf"), (WORK, '"Could not change " if b.kind == "write" and b.error else ', ""), (WORK, " and k not in held_", ""), (WORK, 're.sub(r"\\[\\d[\\d;:]*m(?!\\])", "", plain(said))', "plain(said)"), (WORK, 'key=lambda s: s[0][0] not in ("Decided for you", "Changed", "Could not change")', "key=lambda s: 0"), (WORK, 'said = BEFORE.sub(r"\\1", said)', "pass"))
def in_words(hand):
  """The row of finished work says what was done in the words of a person: no word of the shell, no command that a kit ran for itself, no failure where a pipe had enough, no change that was refused, and of a failure the line that names it."""
  def did(kind, program_, *words, **ended):
    h = hand(); h.state(commands=[{"name": "recap", "about": "What happened", "words": [], "kit": "agents"}]); one = h.replies(program_)
    h.ends(h.begins(kind, *words, by=one, line=1), **ended); h.ends(one); h.rests(); return h.page
  runs = lambda said, **ended: did("bash", "r = await bash(..)", said, "", 600, ".", None, **ended)
  page = runs("yes | head -3", value="y", code=141); assert "Ran yes | head -3" in page and "141" not in page and "✗" not in page, page
  page = runs("for f in a b; do echo $f; done", value="a"); assert "Ran a loop with echo" in page and "done" not in page, page
  page = runs("cat notes; for f in a b; do echo $f; done; git ls-files | head; grep -q zzz notes && false", value="# Shop\nRun the tests: python3 -m x", code=1); assert "exit 1" in page and "for" not in page and "Run the tests" not in page, page
  page = runs("git init -q . && git add -A && git -c user.name=a commit -qm one", value=""); assert "Ran git init, git add, git commit" in page, page
  h = hand(); one = h.replies('t = """one\n  # and more"""\nawait bash("make")\n')
  h.ends(h.bash("make", one, 3), value="y"); h.ends(one); h.rests(); assert "Ran make" in h.page and "and more" not in h.page, h.page
  page = runs("make", fails=True, value="[1;31m1 failed[0m, 11 passed", code=1); assert "1 failed, 11 passed" in page and "[0m" not in page, page
  h = hand(); one = h.replies("t = await read('b.md')\nawait write('a.md', t)")
  h.ends(h.begins("read", "b.md", ".", by=one, line=1), value="x"); h.ends(h.begins("write", "a.md", "x", ".", "", by=one, line=2), value="x", lines=1); h.ends(one); h.rests()
  assert "Changed a.md" in h.page and h.page.index("a.md") < h.page.index("b.md"), h.page
  h = hand(); one = h.replies("await skill('tone')")
  for name in "ab": h.ends(h.begins("look", "skills", "text", [name], by=one, line=1), value="x")
  h.ends(one); h.rests(); assert "Used skills" in h.page, h.page
  page = runs("make", value="one\nerror: no rule\nsee the notes", code=2); assert "exit 2: error: no rule" in page, page
  page = runs("cat README.md; false", value="- it fails, such as an error or a timeout\nIt must hold", code=1); assert "exit 1" in page and "timeout" not in page, page
  page = runs("ls; cat docs", value="docs\ncat: docs: Is a directory\nerrors.py", code=1); assert "exit 1: cat: docs: Is a" in page, page
  page = did("bash", "print(await recap())", "{ git status --short | cut -c4-; git log; }", value=""); assert "Ran /recap" in page and "git" not in page, page
  page = did("write", "await write('a.md', t)", "a.md", "x", ".", "", error="Refused: no\na.md stands there already", lines=11); assert "Could not change a.md" in page and "+11" not in page and "stands there already" in page, page
  page = runs("python3 big.py", fails=True, error="it was ended for the memory that it held, as its last line says", value="furb ended this command, 2 of its 2 processes: with all that it started it held 9.4 GB of memory, and it may hold 8.0 GB of the 36.0 GB of this machine, by the setting memory."); assert "may hold 8.0 GB" in " ".join(page.split()) and "by the setting memory" in " ".join(page.split()), page

@law((WINDOW, "if acts and how[2:] and", "if 0 and"), (WORK, 'tip="click twice to stop it", acts=True', 'tip=""'), (INPUT, '@press("answer", tip="click to answer so", acts=True)', '@press("answer", tip="")'))
def just_moved(hand):
  """What would stop, send or answer something takes no press in the moment when it came under the hand, and says so. What only opens takes it at once."""
  h = hand(); one = h.replies("await bash('sleep 60')"); h.bash("sleep 60", one); h.rests(2)
  h.step(["click", f"stop {one}", 1, 1, 0.1]); assert "has just moved" in h.page and "sleep 60?" not in h.page, h.page
  h.step(["click", f"open {one}|", 1, 1, 0.1]); h.step(["click", f"stop {one}", 1, 1, 0.5]); assert "sleep 60?" in h.page, h.page
  h.asks("Which color?", "red", "blue"); h.rests(); on = h.finds("blue")
  h.step(["click", on, 1, 1, 0.1]); assert not h.of("answer"), h.said
  h.step(["click", on, 1, 1, 0.5]); assert h.of("answer"), (on, h.said)

@law((PARTS, "  if agent: then", "  if 0: then"), (PARTS, '*[f"goes {agent}"] * bool(agent)', ""), (WINDOW, "if not {*w[:1]} <= {*had.names}: ", ""))
def stopped_agent(hand):
  """After a stop its row names the agent that it was about, and a press on it leads there, where all that this one knows still stands."""
  h = hand(); h.stands("judge"); h.knows(); one = h.replies("await ask(str, 'Which?', 'judge')"); asked = h.begins("ask", "judge", "str", "Which bound holds?", by=one, line=1); h.rests(2)
  for at in 0, 1: h.makes("call", name="stop#", kind="stop", by="", line=None, words=[asked], cause=h.row + 1 - at)  # it ends by its own name what waits for it too
  h.tells(last=2); h.ends(asked, error="it was stopped", stopped="@ada"); h.ends(one, error="it was stopped", stopped="@ada"); h.rests()
  assert "stopped judge  Open" in h.page and h.finds("Open judge to go on from there") == "goes judge", h.page

@law((WORK, "those[-1] in acts_[-1:]", "those[-1] is acts_[-1]"))
def only_words(hand):
  """A stretch in which agents only wrote to each other, with no work of this one between, is one row too."""
  h = hand()
  for said_ in "Which bound holds?", "It is the second one": h.makes("said", who="judge", about="", text=said_, ask=""); h.tells()
  h.rests(); assert "Talked with judge" in h.page, h.page

@law((WINDOW, "if rows and isinstance(rows[-1], list) and bad(one_)", "if 0 and bad(one_)"), (WORK, 'return (next_.key, "retried" if same else "went on") if next_ else None', "return None"), (WORK, "  folds[f\"{name}|\"] = True\n  leaps", "  leaps"), (WORK, 'f"open {name}|")', '"")'), (f"{WIDGETS}/widgets.py", "if folds != sight.folds:", "if 0:"), (WORK, "*([] if open_ else outcome(calls_))", "*[]"))
def one_row(hand):
  """All work between two answers is one row: what it was for, then what ran, and what its last command said. One that failed leads to the program that went on."""
  h = hand()
  def works(program_, run, ok=None, **ended):
    one = h.replies(program_); h.ends(h.begins("bash", run, "", 600, ".", ok, by=one, line=2), **ended); h.ends(one); h.rests()
  works("r = 0\nr = await bash('ls nowhere')", "ls nowhere", [0], fails=True, value="no such folder", code=1); works("r = 0\nr = await bash('ls nowhere .')", "ls nowhere .", value="a.py", code=0); h.says("It is here")
  h.press("Ran ls", 0); h.rests(); h.deaf = True; h.press("retried"); assert "'ls nowhere .'" in h.page, h.page; h.deaf = False; h.rests(); assert h.lit() == h.finds("ls nowhere ."), (h.lit(), h.page)
  works("# Build it\nr = await bash('make')", "make", value=""); works("# Try it\nr = await bash('make test')", "make test", value="7 passed")
  assert "Build it, then try it   ran make, make test" in h.page and "7 passed" in h.page, h.page
  works("# Put it in\nr = await bash('git')", "git commit -m 'The price holds the tax'", value=""); assert "The price holds the tax   ran make, make test and git commit" in h.page.replace("make test, git", "make test and git"), h.page

@law((WORK, "      hue, bold = turned(", "      0 and turned("), (WORK, "marks_[at + k], marks_[at + len(went) + k] = ", "_ = "))
def in_color(hand):
  """What a command wrote keeps its colors, each as an ink of this window, and a change shows its lines by their numbers, with the words that differ on a stronger ground."""
  h = hand(); one = h.replies("r = await bash('make')"); h.ends(h.bash("make", one), value="\x1b[31m1 failed\x1b[0m, \x1b[38;5;40m11 passed\x1b[0m"); h.ends(one); h.rests()
  h.press("Ran make"); h.rests(); assert (h.finds("1 failed", look=True), h.finds("11 passed", look=True)) == ("bad", "good"), h.page
  rows = [("".join(p[0] for p in r), r) for r in drawn(h.own["column"](*h.own["drawn_change"]("a = 1\ntotal = price\n", "a = 1\ntotal = price * tax\n", "py")))]
  assert any("2 − total = price" in said for said, _ in rows) and any("2 + total = price * tax" in said for said, _ in rows) and any("plusword" in piece[2] for _, r in rows for piece in r), rows

@law((VIEWS, 'in ENDING else ""', 'in () else ""'), (WORK, '"its path"), ("add it to my message", lambda: adds(f', '"its path"), ("add it to my message", lambda: str(f'), (WORK, 'copies(str(b.words[0]), "the command")', 'copies("", "the command")'))
def offers(hand):
  """The second button names the thing that it is about, offers what fits it, and what ends something is red."""
  h = hand(); one = h.replies("r = await bash('make')"); two = h.bash("make", one); h.rests()
  at = lambda said: h.step(["menu", h.finds(said), 5, 5])
  at("await bash"); assert h.page.count("Ran make") == 1 and h.finds("Stop it", look=True) == "bad" and h.finds("Pause it", look=True) == "", h.page
  h.key("esc"); h.ends(two, value="3 built"); h.ends(one); h.says("See @src/a.py", who="@ada"); h.rests()
  at("Ran make"); h.press("Copy the command"); assert any("bWFrZQ" in json.dumps(did) for did in h.did), h.did
  at("@src/a.py"); h.press("Add it to my message"); assert h.draft == "@src/a.py ", h.draft

@law((PARTS, 'any(x.strip() and x in cut_.more for x in gave_.text.splitlines())', 'gave_.text == cut_.more'))
def one_cut(hand):
  """What an agent asks itself before a cut of its past, and what it answers, is the row of that cut alone, whatever the kit writes around the answer. An answer that no cut followed stays."""
  h = hand(); h.says("Shorten it", who="@ada"); gives = lambda n, said: (h.makes("said", who=f"ask{n}", about="", text="What stays?", ask=f"ask{n}"), h.tells(), h.makes("call", name="answer#", kind="answer", by="", line=None, words=[f"ask{n}", said]), h.tells())
  gives(41, "keep: first\nThe doors are red"); h.makes("cut", text="What people said is done.\nThe doors are red", clear=False); h.tells(); h.rests()
  assert "past was cut" in h.page and "What stays" not in h.page and "The doors" not in h.page, h.page
  gives(42, "The roof is blue"); h.rests(); assert "The roof is blue" in h.page, h.page

@law((PARTS, 'word_ = [f"{icon(', 'word_ = [f"{str('), (PARTS, 'lead=("── ", "line")', 'lead="   "'))
def signed(hand):
  """The name of a session in a message has the sign of one, and a press goes there. Where a past was cut a line goes across the page."""
  h = hand(); h.stands("judge"); h.state("judge"); h.says("Ask @judge (session judge of room) about it", who="@ada"); h.rests()
  assert h.finds("◇ judge") == "goes judge" and "(session" not in h.page, h.page
  h.makes("cut", text="It keeps the plan", clear=False); h.tells(); h.rests(); assert "past was cut" in h.page and "It keeps the plan" not in h.page and "── " in h.page, h.page

@law((PARTS, "if a.row < s.row", "if a.last < s.row"), (PARTS, "if a.row > s.row", "if a.last > s.row"))
def sizes_of_a_cut(hand):
  """The line of a cut says how much the replies asked before and behind it read."""
  h = hand(); h.says("Go on", who="@ada"); h.ends(h.begins("reply"), read=70000); late = h.begins("reply"); h.makes("cut", text="It keeps the plan", clear=False); h.tells()
  h.ends(late, read=90000); h.rests(); assert "past was cut" in h.page, h.page
  h.ends(h.begins("reply"), read=20000); h.rests(); assert "The past went from 90k to 20k tokens" in h.page, h.page

@law((WINDOW, 'if getattr(x, "held", "") == r["name"]', "if 0"), (WINDOW, 'me.now - r["since"] >= 2', "1"), (WINDOW, r"^(/[\w -]+|", "^(/.*?|"))
def held_once(hand):
  """What had held a reply up is said once and whole, and only where he waited for it."""
  h = hand(); h.begins("reply"); run = h.sessions["main"]["runs"][0]
  held = lambda: [h.state(runs=[run | {"stuck": why and {"why": why}}]) for why in ("/login signs in, and /kits too. None is here", None)]
  held(); assert "It went on" not in h.page, h.page
  h.rests(9); held(); held(); h.rests(); assert h.page.count("What had held it: /login signs in") == 1, h.page

@law((INPUT, "if asks_last() else", "if 0 else"))
def closes_so(hand):
  """The first ctrl+c says what the second one does."""
  h = hand(); h.key("ctrl+c"); assert "again to close." in h.page and "work" not in h.page, h.page
  h.rests(9); h.begins("reply"); h.key("ctrl+c"); assert "what becomes of the work" in h.page, h.page

@law((CONTEXT, "(put_away | stands)", "stands"))
def sum_stays(hand):
  """What all sessions of a project cost counts those that ended before this window began."""
  h = hand(wide=150); h.sessions["old"] = h.sessions["main"] | {"id": "old", "cost": 2.5}; h.own["put_away"].clear(); h.own["knows_costs"](""); h.rests(); assert "$2.50" in h.page, h.page

@law((WORK, "def passed(a): return ", "def passed(a): return 0 and "))
def passed(hand):
  """A fault is red until its agent went on."""
  h = hand(); one = h.replies("await bash('make')"); two = h.begins("bash", "make", by=one, line=1); h.ends(two, value="no rule", code=2, fails=True); h.makes("told", name=one, text="", fault={"line": 1, "why": "no rule"}); h.tells(); h.ends(one); h.rests()
  assert h.finds("exit 2: no rule", look=True) == "bad", h.page
  h.writes(h.begins("reply"), "x = 1"); h.rests(); assert h.finds("exit 2: no rule", look=True) == "dim", h.page

@law((WORK, "if stopped(b): return halted_by(b)", "if stopped(b): return 'stopped'"), (WORK, 'who = by.who if by and by.kind == "run" and by.who else', "who ="), (WORK, 'if why_ and b.kind != "bash": return why_', 'if wrong(b): return text((b.error or str(b.value), "bad"))'), (WORK, "in_inks(rows[-most:])], why_)", "in_inks(rows[-most:])])"), (WORK, "and not (one_.exit or one_.fails) else gave(", "and not one_.exit else gave("), (WORK, 'else b.last == a.fault["cause"]', "else 0"))
def ends_so(hand):
  """He opens a command that failed and reads its output as that of one that went well, with the reason below it where furb ended it. One that was stopped says by whom: him, another one or its own agent."""
  def works(h, **ended):
    one = h.replies("await bash('make')"); two = h.begins("bash", "make", "", 600, ".", [0], by=one, line=1); h.ends(two, **ended); h.rows["main"][-1]["cause"] = h.row
    said = ended.get("error") or str(ended.get("value") or "It wrote nothing"); h.makes("told", name=one, text=said, fault={"line": 1, "why": f"furb.Refused: {said}".rpartition("\n")[2]}); h.rows["main"][-1]["cause"] = h.row - 1; h.tells(); h.ends(one); h.rests(); return one
  h = hand(); one = works(h, value="first of it\nerror: no rule", code=2, fails=True); assert h.finds("exit 2: error: no rule", look=True) == "bad" and "first of it" not in h.page, h.page
  h.press("Ran make"); h.rests(); assert "bad" not in h.finds("first of it", look=True) and h.page.count("no rule") == 2, h.page
  h = hand(); works(h, value="", code=3, fails=True); assert h.page.count("exit 3") == 1 and "wrote nothing" not in h.page, h.page
  h = hand(); works(h, value="a long file", error="it was ended, since it wrote more than 1 GB"); assert "it was ended, since" in h.page, h.page
  h.press("Ran make"); h.rests(); assert h.page.index("a long file") < h.page.rindex("more than 1 GB"), h.page
  for by, said in ("@ada", "you"), ("@bob", "@bob"), ("core", "core"), ("reply1", "main"), ("", "you"):
    h = hand(); by = by or h.begins("run", "stop('bash1')", "@ada", ""); works(h, value="half of it", error="it was stopped", stopped=by); assert f"stopped by {said}" in h.page and "✗" not in h.page and "Failed" not in h.page, (by, h.page)
    h.press("Ran make"); h.rests(); assert f"stopped by {said}" in h.page and "half of it" in h.page, (by, h.page)

@law((WINDOW, "return m[1], rest[m.end():]", "return (rest.split(None, 1) + [''])[:2]"), (WINDOW, "return m[1], rest[m.end():]", "return m[1], ''"))
def blank(hand):
  """A path with a blank is one word of a command, and what stands behind it is the next one."""
  h = hand(); h.state(commands=[{"name": "film", "about": "Film", "words": [{"name": "path", "type": "path", "must": True}, {"name": "times", "type": "int"}], "kit": "x"}])
  h.sends('/film @"a day.png" 3'); h.rests(); assert h.of("run")[-1]["code"] == "__builtins__['film']('a day.png', 3)", h.said
  h.sends('/cd @"my room"'); assert (h.of("run")[-1]["did"], h.of("run")[-1]["code"]) == ("/cd my room", "await bash(\"cd 'my room'\"); me.cwd = 'my room'"), h.said
  h.sends("/cd ~/room"); assert "cd ~/'room'" in h.of("run")[-1]["code"], h.said
@law((INPUT, "return [path for path in named_so.got if not low or places_of(low, path)] if named_so.of == view.id else []", "return []"), (INPUT, 'if not got and at and at[1] and unsure(): return waits_for("enter")', "if 0: return"))
def outruns(hand):
  """The list of files stays open while the session looks for his next letter, and an enter before its answer takes the name and sends nothing."""
  h = hand(); h.gives["paths"] = ["src/notes.md", "src/other.py"]; h.types("@no"); h.rests(); h.deaf = True; h.types("te")
  assert "notes.md" in h.page and "other.py" not in h.page and "looking" not in h.page and "select" in h.page, h.page
  h.key("enter"); assert h.draft.strip() == "@src/notes.md" and not h.said, (h.draft, h.said)
  h = hand(); h.gives["paths"] = ["src/notes.md"]; h.deaf = True; h.types("@not"); h.key("enter"); assert not h.did[-1][1].get("text") and "looking for not" in h.page, (h.did, h.page)
  h.links(); assert h.draft.strip() == "@src/notes.md" and not h.said, (h.draft, h.said)

@law((WINDOW, "of_kits.add(name)", "pass"))
def of_a_kit(hand):
  """What a row draws from the state of a kit shows at his press, before any word of the session."""
  h = hand(); h.brings(sorts='own = state("sorts", up=False)\n@draws("talk")\ndef _(below, s): return column(below(), text("last first" if own.up else "first first", on="sorts"))\n@press("sorts")\ndef _(_): own.up = not own.up')
  h.says("Rows"); h.rests(); h.deaf = True; h.press("first first"); assert "last first" in h.page, h.page

@law((INPUT, "way_[-1].then = lambda", "_ = lambda"), (INPUT, 'if s.sort in ("pause", "resume"): those', "if 0: those"), (PARTS, "controls_of(key_, s) and view", "0 and view"))
def on_its_way(hand):
  """The key up brings back a message on its way, and a pause counts until its program ends."""
  h = hand(); h.state(read=0); h.deaf = True; h.sends("Later"); h.key("up", "up"); assert not h.draft; h.links(); assert h.draft == "Later" and len(h.of("back")) == 1, h.said
  for late in (True, False):
    h = hand(); h.deaf = late; h.key("ctrl+z"); late or h.begins("run", "pause()", "@ada"); h.key("ctrl+z"); late and h.links(); assert [one["code"] for one in h.of("run")] == ["pause()", "resume()"], h.said

@law((INPUT, "(named_so.rows if low else fit + 1) * unsure()", "0"))
def held_open(hand):
  """The list behind @ has its height before the files are there, so what he sees first stays in its row."""
  h = hand(); h.gives["paths"] = [f"docs/{n}.md" for n in range(20)]
  h.changes("docs/a.md")
  row = lambda: (rows := [r.strip() for r in h.page.split("\n")]).index("@") - max(n for n, r in enumerate(rows) if "≡ docs/a.md" in r)
  h.deaf = True; h.types("@"); was = row(); assert "docs/0.md" not in h.page, h.page
  h.links(); h.rests()
  assert row() == was and "docs/0.md" in h.page, (was, h.page)

@law((INPUT, "key_for(name) or (command_of(name)", "(command_of(name)"), (INPUT, 'if not guess and not any(', 'if not any('), (INPUT, 'return all(one_ in rest_ for one_ in low)', 'return False'))
def guessed(hand):
  """A command tells its key, and letters that lie apart in its name find it: an arrow lights it, enter then only writes it, and runs it once he read it."""
  h = hand(); h.state(commands=ALLOW()); h.types("/mod"); assert "f2" in next(row for row in h.page.split("\n") if "/model" in row), h.page
  h.key("ctrl+u"); h.types("/cg"); assert "/config" in h.page, h.page
  h.key("ctrl+u"); h.types("/mdl"); assert "/model" in h.page, h.page
  h.key("down", "enter"); assert h.draft.strip() == "/model" and not h.said and "type to filter" not in h.page.lower(), (h.draft, h.page)
  h.key("enter"); assert "type to filter" in h.page.lower() and "swift" in h.page, h.page

@law((WINDOW, 'and show(one_.sort, one_) is None', "and 0"))
def unspoken(hand):
  """What furb tells the agent alone leaves a new session as it was: it asks what he wants done, and he chooses its model and kits."""
  h = hand(); had = h.page; h.makes("told", name="memory", text="Two rules", left=0); h.tells(); h.rests(); assert "kits" in had and h.page == had, h.page
@law((WINDOW, "return at if at != rooted() else \"\"", "return \"\""), (PARTS, "homed(rooted()).rstrip(\"/\").rpartition(\"/\")", "homed(str(view.talk.state.get('cwd'))).rstrip('/').rpartition('/')"))
def rooted(hand):
  """The top names the folder of the session wherever its agent stands, and says that beside it. A file behind @ is named so that the agent finds it from there."""
  h = hand(); h.gives["paths"] = ["shop/README.md"]; h.state(cwd="/home/ada/room/../clock"); h.rests(); top = h.page.split("\n")[0]
  assert "~/room" in top and "in ~/clock" in top and ".." not in top, top
  h.types("@READ"); h.rests(); h.key("enter"); assert h.draft.strip() == "@~/room/shop/README.md", h.draft
  h.state(cwd="/home/ada/room/shop"); h.rests(); assert "in shop" in h.page.split("\n")[0], h.page
@law((INPUT, "return [*named_so.seen, *(w for w in got if tuple(w[:2]) not in names_)]", "return got"))
def seen_still(hand):
  """What a list shows for a word stays while the session reads it anew, so enter takes the lit name and sends nothing."""
  h = hand(); h.gives["paths"] = ["src/notes.md"]; h.types("@not"); h.rests(); h.gives["paths"] = []; h.rests(24); h.rests()
  assert "notes.md" in h.page, h.page
  h.key("enter"); assert h.draft.strip() == "@src/notes.md" and not h.said, (h.draft, h.said)
@law((INPUT, "(short(model, max(8, room_ - measured(who_)))", "(model"), (INPUT, 'model = model.rpartition("/")[2]', "pass"), (INPUT, "if elsewhere_ or left_ >= min(8, len(name)) else []", "if 1 else []"))
def all_six(hand):
  """The row in which he chooses where a new session works and with what shows each of them, however long the name of its model is."""
  for wide in (150, 100, 70):
    h = hand(wide=wide); h.state(model="acp/opencode/opencode/deepseek-v4.1-flash-free-of-charge"); h.rests(); under = next(row for row in h.page.split("\n") if "Python" in row)
    assert "deepseek" in under and "kits ▾" in under and "room ▾" in under and len(under.rstrip()) <= min(wide, 84) - 8, h.page
@law((PARTS, "if (place.key, place.skip) == sight.place:", "if 0:"), (PARTS, "  settles()\n  at, skip", "  at, skip"))
def silent(hand):
  """A row below what he reads goes, and the painter says nothing, since all that he sees stands as it did: the next frame and his wheel go on from there."""
  for turns in (False, True):
    h = hand(); feed = lambda node: nodes(node, "f")[0]
    h.sends("Go"); h.says("Go", who="@ada"); one = h.replies("say(" + repr("\n".join(f"- row {n} of it" for n in range(90))) + ")"); h.rests()
    first = feed(h.tree)[1]["first"]; assert first, h.page[-900:]
    for _ in range(2): h.step(["laid", [[first, 92], [one, 2]], 60, [0], 0, 34], far=1)
    h.ends(one)
    if turns: h.key("wheelup")
    else: h.rests()
    assert (told := feed(h.tree)[1])["skip"] == 60 + 3 * turns and told["still"] != turns, told

@law((PARTS, "if news.opens and reaches(", "if 0 and reaches("), (NEWS, 'return "" if lacks() else news.start', "return news.start"), (NEWS, "if way_ and lacks() and me.linked:", "if 0:"), (PARTS, "[*unknown_, *(", "[*unknown_[:9], *("), (NEWS, "else high_ - 1)", "else high_)"), (NEWS, "'over ' * (sure_ and", "'over ' * (0 and"))
def opens_at_new(hand):
  """A session in which hundreds of rows came opens where that begins which he has not seen, and says how much of it is below him, less as he reads. Where it is more than a window holds it opens at the end and says that too, and one press leads there."""
  h = hand(); own = h.own; first_ = lambda: nodes(h.tree, "f")[0][1]["first"]
  def comes(name, n):
    h.stands(name, by="main"); h.knows(); said = lambda word: h.speaks(word, name)
    seen = said("Old"); [said(f"Word {k}") for k in range(n)]
    h.notes[f"window.{name}"] = {"place": {"seen": seen}}; h.step(["told", {"notes": h.notes}]); own["goes_to"](name); h.rests(); return str(seen + 1)
  more = lambda: int((re.search(r"(\d+) more lines", h.page) or "00")[1])
  first = comes("kid", 900); assert first_() == first, h.page[:900]
  h.lies(20); assert more() == 884, h.page[-900:]
  h.key("pagedown"); h.lies(); assert 870 < more() < 880, h.page[-900:]
  own["lets"].most = 300; first = comes("far", 900); assert not first_(), h.page[:900]
  h.lies(20); assert re.search(r"↑ over \d{3} new lines", h.page), h.page[-900:]
  h.press("new lines"); h.rests(); assert first_() == first, h.page[:900]

@law((PARTS, "(least > high or most + tall < low)", "0"), (PARTS, "if sight.parts.get(key_) != part_: me", "if 0: me"), (PARTS, "(skip - me.height, skip + 2 * me.height)", "(skip + 9, skip + 9)"), (PARTS, "one_ if tall and tall <= 3 * me.height else afar(one_,", "one_ if (tall or 0) <= 3 * me.height else afar(one_,"))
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
  def works(n, to="main"): one = h.begins("reply", to=to); h.writes(one, f"x = {n}", to=to); two = h.begins("bash", f"make {n}", by=one, line=1, to=to); h.ends(two, value=f"built {n}", to=to); h.ends(one, to=to); h.says(f"Step {n} holds", to=to)
  for name in many_:
    h.stands(name, by="main"); works(0, name); h.asks(f"What of {name}?", to=name); h.knows(); h.rests()
  assert len(own["talks"]) == 10, [*own["talks"]]
  for name in many_: h.state(name, asks=[], does="rests")
  h.knows(); h.rests(12); h.knows(); assert [*own["talks"]] == ["main"]
  h.step(["told", {"rows": {"in": "kid3", "rows": h.rows["kid3"]}}]); assert [*own["talks"]] == ["main"], [*own["talks"]]
  for n in range(60): works(n)
  h.rests(12); h.says("Now"); t, asked = own["view"].talk, len(h.of("past")); h.rests(40); assert len(h.of("past")) == asked and len(t.log) <= 70 and "Step 59 holds" in h.page and "Step 2 holds" not in h.page, h.page
  one = h.replies("while True: await bash('make')")
  for n in range(90): h.ends(h.begins("bash", "make", by=one, line=1), value="built")
  h.rests(12); h.says("Still"); assert len(t.acts) < 80 and h.own["running"](), len(t.acts)
  h.ends(one)
  for n in range(300): own["given"]("whole", 1e9, row=n)
  h.rests(12); h.says("Then"); assert len(own["seen"]) < 230, len(own["seen"])
  own["pages"]({"in": "main", "rows": h.rows["main"], "first": True}); acts = [a for a in t.acts.values() if a.kind == "bash"]
  assert [a.value for a in sorted(acts, key=lambda a: a.row)] [:60] == [f"built {n}" for n in range(60)] and len(acts) == 150 and len(t.log) == len({one.key for one in t.log}) == 124, (len(acts), len(t.log))
  for n in range(300): own["python"](f"x = {n}  # " + "word " * 300)
  assert len(own["python"].had) < 160, len(own["python"].had)
@law((WINDOW, "itertools.pairwise(t.log[max(t.ordered - 1, 0):])", "()"), (WINDOW, "itertools.pairwise(t.log[max(t.ordered - 1, 0):])", "[(t.log[-1], t.log[0])]"))
def many_rows(hand):
  """However many rows come at once, each is taken in without a look at all others, and an older page goes above them."""
  h = hand(); h.says("Go", who="@ada"); old = h.rows["main"][-1:]
  for n in range(300): h.speaks(f"Step {n}")
  asked, was, Said = [], h.own["Said"], h.own["Said"]
  class Counts(Said):
    @property
    def row(self): asked.append(1); return self.at_
    @row.setter
    def row(self, n): self.at_ = n
  h.own["Said"] = Counts; new = h.rows["main"][-300:]
  h.step(*[["told", {"rows": {"in": "main", "rows": [row]}}] for row in new[150:]]); few = len(asked); assert few < 5000, few
  h.step(["told", {"rows": {"in": "main", "rows": new[:150]}}]); t = h.own["view"].talk; assert [s.row for s in t.log] == sorted(s.row for s in t.log), h.page

# What stands over it.

ALLOW = lambda *who: [{"name": "allow", "kit": "people", "about": "Give a person a right", "words": [{"name": "who", "type": "str", "must": True, "choices": [*who]}, {"name": "may", "type": "", "must": True, "choices": ["read", "read all", "github:"]}]}]
@law((INPUT, "and not is_guess(*got[0])", ""), (INPUT, "if not to and hand.pick < 0 and is_guess", "if 0 and is_guess"), (INPUT, "if slash and (why := why_not(said)):", "if 0:"), (INPUT, "difflib.get_close_matches(low, [w[0] for w in those], 2)", "()"), (INPUT, 'f". Did you mean', 'f"'), (INPUT, 'if said == slash[0] and command_of(slash[1]): fills(f"{said} ")', "pass"), (INPUT, "if names_ and said_ not in", "if 0 and said_ not in"))
def refused(hand):
  """A command that cannot run as he wrote it stays in the input and says why, or opens the list of what it needs. One that he mistyped names the one that is near, and enter never puts that in its place."""
  h = hand(); h.state(commands=ALLOW())
  def kept(said, why):
    h.sends(said); assert h.draft.rstrip() == said and why in h.page, (h.draft, h.page)
    h.key("ctrl+c"); h.rests(9)
  kept("/effort", "medium"); kept("/effort hihg", "hihg is no level: default, low, medium, high, max"); kept("/cd", "/cd needs folder: Work in another folder"); kept("/modle opus", "Did you mean /model?")
  kept("/allow", "/allow needs who and may: Give a person a right"); kept("/allow bob", "/allow needs may"); kept("/allow bob reed", "reed is no may: read, read all, github:"); assert not h.said, h.said
  h.types("/modle"); h.key("enter", "enter"); assert "Change the model" in h.page and "nothing is named /modle. ↓" in h.page and "enter" not in h.page and h.draft == "/modle" and not h.said, (h.draft, h.page)
  h.key("down", "enter"); assert h.draft == "/model ", h.draft
  h.key("ctrl+c"); h.types("/odel"); h.key("enter", "enter", "tab"); assert h.draft == "/odel" and not h.said, (h.draft, h.said)
  h.key("ctrl+c"); h.sends("/allow bob read"); assert "allow" in h.said[-1]["code"] and not h.draft, h.said
@law((INPUT, "len(got) - lo - fit", "0"), (INPUT, "max(lit_name(), 0) + rows", "0"), (INPUT, 'else lo} more"', 'else 0} more"'))
def reaches_all(hand):
  """Behind a bare / the arrows and the wheel reach every command, and the last row counts those that no row shows."""
  h = hand(); h.types("/"); those = h.own["found"](); more = len(those) - 8; assert f"↓ {more} more" in h.page, h.page
  h.key("up"); assert f"↑ {more} more" in h.page and those[-1][0] in h.page, h.page
  for _ in those: h.step(["wheel", "wheelup", "tell take"])
  assert f"↓ {more} more" in h.page and h.own["lit_name"]() == 0; h.step(["wheel", "wheeldown", "tell take"]); assert h.own["lit_name"]() == 3, h.page

@law((INPUT, 'low[-1:] == " " or', "0 or"), (INPUT, "sends(True)", "sends()"), (INPUT, ', says=f"/effort {level}"', ""), (INPUT, "if draft.text == left_ and me.now < at + 1.5: return", "pass"), (INPUT, "hand.pick >= 0 or not found(True)", "not found(True)"), (INPUT, "on_ = n == at and lit_ >= 0", "on_ = n == at"), (INPUT, 'and name[-1:] not in "/:")', ")"))
def runs_once(hand):
  """Enter on a choice of the last word of a command runs it, once: the enter behind it does nothing, also to a question that waits. A command that can do without its word lights none until he moves."""
  h = hand(); h.says("Hi"); h.rests(); ran = lambda: [one["code"] for one in h.said if one["do"] == "run"]
  h.asks("Which?", "red", "blue"); h.rests(); h.types("/effort "); h.key("down", "enter", "enter"); h.rests(); assert "/effort low" in h.page and len(ran()) == 1 and not [one for one in h.said if one["do"] == "answer"], h.said
  h.types("/model "); assert "bold" not in h.finds("opus", look=True), h.page
  h.key("down", "down", "enter"); assert "swift" in ran()[-1], h.said
  h.state(commands=ALLOW("bob", "eve")); many = len(ran()); h.types("/allow "); h.key("enter"); assert h.draft == "/allow bob " and len(ran()) == many, h.draft
  h.key("down", "down", "enter"); assert h.draft == "/allow bob github:" and len(ran()) == many, h.draft
  h.key("ctrl+c"); h.types("/allow bob "); h.key("enter"); assert "read" in ran()[-1] and "all" not in ran()[-1].replace("allow", ""), ran()
@law((TIPS, "return in_one(when(float(at))", "return in_one(clock(float(at))"), (WINDOW, "path, stands_off() or rooted()", "path, ''"), (WINDOW, '*(map(opened, x) if kind == "open" else x)', "*x"), (INPUT, "tip=lambda url: f\"{homed(opened(url))}   ", "tip=lambda url: f\""), (TIPS, "because_of(b) if wrong(b) or failing(b) else", ""), (TIPS, "why[2]).strip() if why", "why[2]).strip() if 0"), (TIPS, "short(first, max(20, me.width - 40))", '""'), (TIPS, "if room_ - len(does) < (len(fact) if path else min(len(fact), 40))", "if 0"), (TIPS, 'known.get("by") and', "0 and"))
def tells(hand):
  """What the pointer rests on says in the foot what it is before what a press does: a file its whole path, a link its address, an hour its date, work when it ran, by whom and why, a line what came of it, a paste its first line and the model who pays for it."""
  h = hand(); h.gives["models"][0]["version"] = "Opus 9"
  def foot(name): h.step(["rest", name, 1, 1]); said = h.page.rstrip().rpartition("\n")[2].strip(); h.step(["rest", "", 0, 0]); return said
  h.says('See [the plan](docs/plan.md) and https://example.com/a/door\n\n<pasted lines="3">\nTraceback of it\nb\nc\n</pasted>', who="@ada")
  one = h.begins("reply", "opus/high"); h.writes(one, "# Prove it\nr = await bash('sh test.sh')"); h.ends(h.bash("sh test.sh", one, 2), value="1 failed\nsee above", code=1); h.ends(one); h.rests(5)
  assert foot(h.finds("the plan")).startswith("~/room/docs/plan.md   click to open it"), foot(h.finds("the plan"))
  h.press("the plan"); assert ["open", "/home/ada/room/docs/plan.md", None] in h.did, h.did
  h.own["presses"]("file ~/a b.py:12"); h.own["presses"]("link https://example.com/a:8"); h.rests(); assert [one[1] for one in h.did if one[0] == "open"][1:] == ["/home/ada/a b.py", "https://example.com/a:8"], h.did
  assert foot("link https://example.com/a/door") == "https://example.com/a/door   click to open it", foot("link https://example.com/a/door")
  hour = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("tell when")); assert re.search(r"\d\d:\d\d:\d\d   \d+s ago", foot(hour)), foot(hour)
  assert re.search(r"opus/high   \d\d:\d\d:\d\d.*began after you said “See the plan", foot(f"open {one}|")), foot(f"open {one}|")
  assert re.search(r"\d\d:\d\d:\d\d   exit 1: 1 failed   click to open it", foot(f"open {one}|2")), foot(f"open {one}|2")
  paste = next(piece[1] for row in drawn(h.tree) for piece in row if piece[1].startswith("pasted")); assert foot(paste).startswith("Traceback of it   click to open it"), foot(paste)
  assert foot("view model").startswith("opus   effort high   Opus 9   by ada   click to"), foot("view model")
  h.step(["size", 60, 28]); long = foot("file " + "a_folder/" * 9 + "plan.md"); assert long.startswith("…") and long.endswith("/plan.md") and "click" not in long, long
@law((VIEWS, 'key("ctrl+p")(lambda', 'key("ctrl+1")(lambda'), (VIEWS, "one_.lit, one_.group = {n for _, places_ in each for n in places_}", "one_.lit, one_.group = set()"), (VIEWS, 'made.append(item("as typed"', '0 and made.append(item("as typed"'))
def goes_to(hand):
  """One list holds all that he can do, each with its command and its key. A few letters narrow it and are light in what they fit, and enter does the thing: what needs a word asks for it in a list too."""
  h = hand(); h.types("a draft"); h.key("ctrl+p"); row = lambda name: next((r for r in h.page.split("\n") if name in r), "")
  assert "f2" in row("/model") and "f3" in row("/effort") and "/copy" in h.page, h.page
  h.types("thin"); h.rests(); assert "/effort" in h.page and "/copy" not in h.page and "accent" in h.finds("thinks", look=True), h.page
  h.key("enter"); assert "Thinks hard" in h.page and "current" in row("Thinks hard"), h.page
  h.types("ultra"); assert "as typed" in h.page, h.page
  h.key("esc", "esc"); assert "Go to" in h.page, h.page
  h.key("esc", "esc"); assert h.draft == "a draft" and "Go to" not in h.page, (h.draft, h.page)
@law((VIEWS, "history_(said if said and any(", "history_(said if 0 and any("), (VIEWS, 'of_ = stands.get(p.get("in", ""))', "of_ = None"), (VIEWS, "line = max(lines, key=lambda one_: sum(w in one_.lower() for w in words_))", "line = lines[0]"), (VIEWS, "lit = {n for w in words_", "lit = {n for w in ()"))
def sought(hand):
  """The search in what he sent begins with his draft, shows of each the line that fits with its words lit, how many lines it has besides and from which session it is, and enter puts it in."""
  h = hand(); h.stands("kid"); h.state("kid"); h.gives["sent"] = [{"who": "@ada", "text": "Look at this:\nplay the wall\nand rest", "at": 2, "in": "kid"}, {"who": "@ada", "text": "paint", "at": 1, "in": "main"}]; h.types("wall"); h.rests(20)
  h.key("ctrl+r"); h.rests(); row = next(r for r in h.page.split("\n") if "play the wall" in r)
  assert "2 lines more" in row and "kid" in row and "paint" not in h.page and any("accent" in h.finds("wall", n, look=True) for n in (0, 1)), h.page
  h.key("enter"); assert h.draft.startswith("Look at this:") and "Messages" not in h.page, (h.draft, h.page)
  h.key("esc"); h.key("ctrl+u"); h.key("ctrl+r"); assert "paint" in h.page, h.page
@law((INPUT, 'return ["default", *those]', 'return [*those]'), (INPUT, 'level if level != "default" else ""', "level"), (VIEWS, "self.at = self.at or now_ or \"\"", "pass"), (VIEWS, "(beside, \"accent\"), ", ""))
def thinks(hand):
  """The list of how much a model can think begins at what holds now, also when that is what the model takes by itself, and beside the levels of a model it stands that it is the current one, in a narrow window too."""
  h = hand(wide=70); h.gives["models"].append(h.gives["models"][-1] | {"name": "one-of-a-longer-name-too"}); h.rests(70); row = lambda name: next((r for r in h.page.split("\n") if name in r), ""); h.rests()
  h.key("f3"); h.rests(); assert "current" in row("Thinks hard") and h.own["one"]("Words").here().name == "high", h.page
  h.key("up", "up", "up", "enter"); h.rests(); assert "opus" in json.dumps(h.said) and "opus/" not in json.dumps(h.said), h.said
  h.key("f2"); h.rests(); assert "current" in row("default low"), h.page
@law((WINDOW, "to % len(those) if turns else ", ""), (WINDOW, "len(those) - 1))]\n  def wheel(self, rows): self.moves(rows)", "len(those) - 1))]\n  def wheel(self, rows): self.moves(1)"), (VIEWS, "44 if room_ >= 86 and one_.slash else", "44 if room_ >= 86 else"), (VIEWS, '*[("tab", "edit", one_.edits)] * bool(one_.edits)', ""))
def edited(hand):
  """In the list of all that he can do the arrow goes from the first row to the last and the wheel three rows on, a setting shows its value whole, and tab asks a command for the words that it can do without."""
  h = hand(wide=150); h.settings = [{"key": "kits.x.wait", "title": "Ask again if a model is silent for", "type": "text", "value": "all of these four words", "default": "", "about": "So long"}]
  h.state(commands=[{"name": "recap", "about": "What happened", "words": [{"name": "since", "type": "str", "must": False}], "kit": "x"}]); h.rests()
  lit = lambda: h.own["one"]("Palette").here().name
  h.key("ctrl+p"); h.rests(); first, those = lit(), [i.name for i in h.own["one"]("Palette").seen if i.name]
  h.key("up"); assert lit() == those[-1] != first, lit(); h.key("down"); assert lit() == first, lit()
  h.step(["wheel", "wheeldown", "tell sheet"]); assert lit() == those[3], lit()
  h.types("silent"); h.rests(); assert "all of these four words" in h.page, h.page
  h.key("esc"); h.types("recap"); h.key("tab"); h.types("noon"); h.key("enter"); h.rests(); assert "['recap']('noon')" in json.dumps(h.said), (h.said, h.page)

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
  h = hand(); h.stands("far"); h.knows(); h.rests(70); was = h.own["me"].seq
  h.sessions["far"]["last"] += 9; h.knows(); h.rests(70); assert h.own["me"].seq < was + 2

@law((INPUT, "hand.down == at_ and presses_on", "presses_on"), (INPUT, 'hand.down = None; return one("Menu")', 'return one("Menu")'), (INPUT, 'what if kind == "paste" else "$"', "what"), (INPUT, 'lambda at_: of_thing(at_)', '""'), (WORK, "hi + draft.text[hi:hi + 1].isspace()", "hi"), (INPUT, 'if m[0][0] == "$" or m[0][1:] in names', 'if m[0][0] == "$"'))
def chips(hand):
  """A thing in his draft is one like on the page: the foot says what it is, a press opens it or turns a paste back into its text, and the second button names it, copies it and takes it out. A press beside an open menu does none of that."""
  h = hand(); h.stands("kid"); h.knows(); said = "\n".join(f"line {n}" for n in range(9)); hits = lambda at, down=None: (h.step(["caret", at if down is None else down, "down"]), h.step(["caret", at, "press"]))
  h.types("Look at "); h.step(["paste", said]); h.types("and "); h.step(["paste", "/tmp/door.png"]); h.types("now, @kid and $review it"); whole_ = h.draft
  shown_ = h.own["laid_out"]()[0]; at = lambda word: shown_.index(word)
  h.step(["rest", f"caret {at('image-1')}", 1, 1]); assert "/tmp/door.png   click to open it" in h.page, h.page
  h.step(["rest", f"caret {at('≡')}", 1, 1]); h.rests(); assert "line 0   click to turn it back into text" in h.page, h.page
  h.step(["rest", f"caret {at('@kid')}", 1, 1]); h.rests(); assert "click to go there" in h.page, h.page
  h.step(["rest", "caret 2", 1, 1]); h.rests(); assert "click to" not in h.page, h.page
  hits(at("image-1"), 2); assert "open" not in [did[0] for did in h.did], h.did
  h.step(["caret", at("image-1"), "down"]); h.step(["menu", f"caret {at('image-1')}", 5, 5]); assert "Copy its path" in h.page and "Take it out" in h.page, h.page
  hits(at("image-1")); assert "Copy its path" not in h.page and "open" not in [did[0] for did in h.did] and h.draft == whole_, h.did
  hits(at("image-1")); assert ["open", "/tmp/door.png"] in [[*did[:2]] for did in h.did], h.did
  h.step(["menu", f"caret {at('image-1')}", 5, 5]); h.press("Take it out"); assert "door.png" not in h.draft and " and now, @kid" in h.draft, h.draft
  hits(h.own["laid_out"]()[0].index("$review")); assert h.draft.endswith("@kid and $ it"), h.draft
  hits(at("≡")); assert "<pasted" not in h.draft and "line 8 and now" in h.draft, h.draft

@law((SIDE, 'in (None, "", TURN)', 'in (None, "")'), (SIDE, "return wait <= 0", "return True"), (SIDE, "sum(map(cannot, those))", "0"), (STOPS, 'if any(s["id"] != view.id for s in those)}', "}"), (STOPS, "if not seen_: rows", "if 1: rows"), (VIEWS, "for id in those or [view.id]: run", "for id in [view.id]: run"), (PARTS, "counted([s for s, _ in near()])]", "counted(others_)]"))
def stops_all(hand):
  """What stops several agents stands once over his input: whom, since when and why, and one press leads all of them to another model. What stops the one in view alone stands in its talk."""
  h = hand(wide=100); why = "a: OAuth token has expired. /login claude a"; h.says("It stands"); names = [f"kid{n}" for n in range(4)]; begun = [h.begins("reply", to=name) for name in names if h.stands(name, by="main") or 1]
  h.knows(); h.rests(); assert "cannot go on" not in h.page, h.page
  for name in names: h.sessions[name]["why"] = why
  h.stands("late", does="works", why="as many agents work as the settings allow"); h.knows(); h.rests(); assert "cannot go on" not in h.page and "5 working" in h.page, h.page
  h.rests(6); assert "4 stuck  1 working" in h.page, h.page
  assert h.page.count("OAuth token has expired") == 1 and "kid3, kid2, kid1 and 1 more cannot go on" in h.page and "late cannot" not in h.page and h.finds("/login claude a").startswith("orders"), h.page
  h.sessions["main"] |= {"does": "works", "why": why}; h.knows(); h.rests(6); assert "OAuth token has expired" not in h.page and "2 more cannot go on" in h.page and "5 stuck" in h.page, h.page
  for name in names[1:]: h.sessions[name]["why"] = ""
  h.sessions["kid0"]["why"] = ""; h.knows(); h.rests(); assert "cannot go on" not in h.page, h.page
  h.sessions["kid1"]["why"] = h.sessions["kid2"]["why"] = why; h.knows(); h.rests(6); h.press("another model for all"); h.rests(); assert "Another model for 3 sessions" in h.page, h.page
  h.key("enter"); assert sorted(one["in"] for one in h.said if one["do"] == "run" and "me.model" in one["code"]) == ["kid1", "kid2", "main"], h.said

@law((SIDE, 'and not s.get("until")', ""), (SIDE, "- stuck_ - late_", "- stuck_"), (WORK, "    at = one_.at\n  return at", "  return at"), (RESTS, "- me.now > 600", "- me.now > 1e9"), (STOPS, "if cannot(those[0]) else [", "if 1 else ["))
def goes_on_itself(hand):
  """A session whose account is at a limit waits until an hour, and is not stuck. Its time counts on when he sends a word, another model is one press away, and where it takes long the terminal calls him."""
  h = hand(wide=150); at = h.now + 3600; limit, hour = {"why": "a: at its 5-hour limit", "until": at, "turn": False}, h.own["clock"](at)
  def waits(name="main"):
    one = h.begins("reply", to=name); h.sessions[name]["runs"][-1]["stuck"] = limit; h.state(name, why=limit["why"], until=at, last=h.now)
    return one
  one = waits(); h.rests(8)
  assert "stuck" not in h.page.lower() and "1 waiting" in h.page and "working" not in h.page and f"until {hour}" in h.page and "go on at" not in h.page, h.page
  h.sends("Are you there?"); h.ends(one); waits(); h.rests(3); assert int(re.search(r"Waiting (\d+)s", h.page)[1]) > 10 and re.search(r"nothing is lost.*1\ds", h.page), h.page
  for name in ("kid1", "kid2"): h.stands(name, by="main"); waits(name)
  h.knows(); h.rests(6); assert f"kid2, kid1, main go on at {hour}" in h.page.replace("kid1, kid2", "kid2, kid1").replace("main, kid2, kid1", "kid2, kid1, main") and "3 waiting" in h.page and h.finds("another model for all").startswith("mends"), h.page
  h.step(["focused", ""]); h.rests(6); h.rests(6); assert f"goes on at {hour}: a: at its 5-hour limit" in str([one for kind, one, _ in h.did if kind == "act" and "notify" in one]), h.did

@law((WINDOW, "view.was and goes_to(view.was.pop().id, back=True) or", "0 or"))
def removed(hand):
  """The session in view that somebody removes gives way to the one from which he came."""
  h = hand(); h.stands("kid"); h.state("kid"); h.own["goes_to"]("kid"); h.rests(); h.step(["told", {"removed": "kid"}]); h.rests()
  assert h.own["view"].id == "main", h.own["view"].id

CLEARS = "__builtins__['clear']()"
@law((WINDOW, "not (c := hides()): return", "(c := hides()) or 1: return"), (WINDOW, "(not o.end or o.last > c.row)", "0"), (WINDOW, ' and getattr(o, "sign", "") != "anew"', ""), (WINDOW, 'getattr(o, "sign", "") == "anew")', "0)"), (WINDOW, "(asks_(o) or ", "("), (WAYS, "  elif to_older(): goes_older()\n", ""), (INPUT, "  shows_older(0)\n", ""), (INPUT, "isinstance(a, Act) and stays(a)]", "isinstance(a, Act)]"), (CONTEXT, "  if anew_at(row_):", "  if 0:"), (CONTEXT, "if past_of() == int(row_): return shows_older(0)", "pass"))
def begins_anew(hand):
  """After /clear the talk is that of a new session at once, but for what runs on and what that says. One step back leads to what stood there, and esc, a word of his or the step forward to what is now."""
  h = hand(wide=150, high=50); h.says("Blue it is", "@ada"); old = h.replies('say("Old")'); h.ends(old); h.rests(3); assert "Done" in h.page, h.page
  one = h.replies("make()"); run = h.begins("run", CLEARS, "@ada", ""); h.ends(run); h.rests(); assert "Blue" not in h.page and "/clear" not in h.page and "make" in h.page, h.page
  h.says("Green it is"); h.ends(one); h.makes("cut", text="A person began anew here by /clear.", clear=True); h.tells(); h.rests(); assert "Green" in h.page and "Blue" not in h.page and "anew" not in h.page and "Done" in h.page, h.page
  h.key("back"); assert "Blue" in h.page and "Green" not in h.page, h.page
  h.key("forward"); h.rests(); assert "Blue" not in h.page, h.page
  h.key("back"); h.rests(); h.key("esc"); h.rests(); assert "Blue" not in h.page, h.page
  h.key("back"); h.rests(); assert "Blue" in h.page, h.page; h.sends("red"); h.rests(); assert "Blue" not in h.page, h.page
  h.state(cuts=[[h.row, h.now]]); h.key("f4"); h.rests(); h.press("until"); h.rests(); assert "Blue" in h.page and "as it stood" in h.page, h.page; h.press("until"); h.rests(); assert "Blue" not in h.page and "Green" in h.page, h.page
  h = hand(); h.says("Blue it is", "@ada"); one = h.replies("make()"); h.ends(one); h.makes("cut", text="A person began anew here by /clear.", clear=True); h.tells(); h.rests(); assert "Blue" not in h.page and "Done" not in h.page, h.page  # its command is not here

@law((WAYS, 'if isinstance(v, Page) or v.name in ("Input", "Search"): view.ahead', "if 0: view.ahead"), (WINDOW, "if do_ in SPEAKS: view.ahead.clear()", "if 0: view.ahead.clear()"))
def forward(hand):
  """Who went back finds the way forward beside it, until he says something."""
  h = hand(); h.stands("kid"); h.state("kid"); h.own["goes_to"]("kid"); h.rests()
  h.step(["click", "back", 1, 1]); h.rests(); assert h.own["view"].id == "main"
  h.step(["click", "ahead", 1, 1]); h.rests(); assert h.own["view"].id == "kid", h.own["view"].id
  h.step(["click", "back", 1, 1]); h.sends("stay"); h.rests(); assert "ahead" not in [on for _, on, _ in drawn(h.tree)[0]], drawn(h.tree)[0]

@law((WAYS, "vars(v).clear(); vars(v).update(to.how); ", ""), (WAYS, 'if v.name not in ("Input", "Search"): keys.on = v.was', "if 0: pass"), (WAYS, "draft.text if (v := holder())", "0 if (v := holder())"), (WAYS, "to.at and not to.name and to.seek is None: place.key", "0: place.key"))
def to_and_fro(hand):
  """The side buttons of a mouse, and alt with an arrow while he writes nothing, close what lies over the talk and open it again as he left it, and go on to the session before and back."""
  h = hand(); h.stands("kid"); h.state("kid"); h.own["goes_to"]("kid"); h.key("f1"); h.types("pal"); h.rests(); had = h.page; assert "Search keys" not in had and "pal" in had, had
  h.key("back"); h.rests(); assert "Help" not in h.page and h.own["view"].id == "kid", h.page
  h.key("back"); h.rests(); assert h.own["view"].id == "main"
  h.key("alt+right"); h.rests(); assert h.own["view"].id == "kid" and "Help" not in h.page, h.page
  h.key("forward"); h.rests(); assert h.page == had, h.page
  h.key("back"); h.types("two words"); h.key("alt+left", "alt+left"); h.types("x"); assert h.draft == "xtwo words" and h.own["view"].id == "kid", h.draft
  h.key("ctrl+c"); [h.says(f"word {n}", to="kid") for n in range(9)]; h.rests(); keys = h.own["page_keys"](); h.own["place"].key = keys[6]; h.own["leaps"](keys[2]); h.rests(); lit = json.dumps(h.tree).count('"fill": "mark"'); h.rests(9)
  assert lit == 1 and '"fill": "mark"' not in json.dumps(h.tree), lit
  h.own["place"].key = keys[3]; h.key("back"); assert h.own["place"].key == keys[6] and h.own["view"].id == "kid", h.own["place"].key
  h = hand(); h.stands("kid"); h.state("kid"); h.key("f1"); h.types("pal"); h.own["goes_to"]("kid"); h.key("f1"); h.types("wheel"); h.key("esc", "esc"); h.key("back"); h.rests(); assert h.own["view"].id == "main" and "pal" in h.page and "wheel" not in h.page, h.page

@law((WINDOW, 'if keys.on == "Menu" and what != "picks": return', "if 0: return"), (INPUT, 'if keys.on == "Menu": hand.down = None; return one("Menu").ends()', "pass"))
def beside(hand):
  """A press beside an open menu closes it and does nothing else, in his draft too."""
  h = hand(); h.says("It stands"); h.types("abc"); h.step(["menu", "", 5, 5]); assert "Copy the last answer" in h.page, h.page
  h.press("opus"); assert "Copy the last answer" not in h.page and "swift" not in h.page, h.page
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
@law((CONTEXT, 'if wide >= 20 and 0 < (at', 'if 0 and 0 < (at'), ("kits/compact/window.py", "0.6 * (holds", "0.3 * (holds"), kits=("compact",))
def shrinks(hand):
  """The bar of the context bears a mark where the agent makes its past shorter by itself: at its setting, or at 0.6 of what its model reads."""
  h = filled(hand); row = next(row for row in h.page.split("\n") if "┿" in row or "━" in row).strip(); assert abs(row.find("┿") / len(row) - 0.6) < 0.03, row

@law((WINDOW, 'if me.off[name] == code: code = ""', "if 0: pass"), (WINDOW, "elif me.bare: me.bare = 0.0; takes_kits()", "elif 0: pass"), (WINDOW, "[name] = me.off[name] or code", "[name] = code"), (INPUT, "if why := is_off(name): return why", "pass"), ("crates/furb-client/widgets/widgets.py", "enumerate((is_off(), halts()))", 'enumerate(("", halts()))'), (WINDOW, "finally: runs[5:] = was", "finally: pass"))
def kits_come_back(hand):
  """A kit in whose code a step was cut goes off alone, and the window says so and what brings it back until its code is another one. When no kit did it twice, all are off for a while and come back by themselves."""
  tried = lambda more="": {"kits": [{"name": name, "title": "", "about": "", "on": True, "settings": {}, "folder": "", "window": f'@command\ndef {name}_it():\n  """Do it"""\n  notice("{name} did it{more}")\n'} for name in ("bad", "good")]}
  h = hand(opens={"off": ["bad"]}); h.links(tried()); h.rests(); assert "bad computed too long" in h.page and "good" not in h.page, h.page
  h.sends("/good_it"); assert "good did it" in h.page; h.types("/bad_"); assert "/bad_ is off with the kit bad" in h.page, h.page
  h.types("it"); h.key("enter"); h.rests(60); assert h.draft == "/bad_it" and "bad did it" not in h.page and "bad computed too long" in h.page, h.page
  h.links(tried(" anew")); h.rests(); assert "computed too long" not in h.page; h.key("enter"); assert "bad did it anew" in h.page, h.page
  h = hand(opens={"bare": 30.0}); h.links(tried()); h.rests(); assert "its kits are off" in h.page; h.sends("/good_it"); assert "comes back in" in h.page.lower() and "good did it" not in h.page, h.page
  h.rests(40); assert "kits are off" not in h.page; h.key("enter"); assert "good did it" in h.page, h.page
  h.furb.guarded("bad", "it", lambda: h.furb.guarded("good", "it", lambda: None) or h.said.append(bytes(h.furb.runs[5:]).rstrip(b"\0"))); assert h.said[-1] == b"bad" and not any(h.furb.runs[5:]), h.furb.runs
@law((CONTEXT, 'if re.fullmatch(r"\\w+ = \\{\\}", head)', "if 0"), (CONTEXT, '"r" * ("\\\\" in said) + ', ""), (CONTEXT, "whole_ = '\"\"\"' not in said and", "whole_ ="), (CONTEXT, "[[one_[0][:2000], *one_[1:]] for one_", "[(one_[0][:2000], *one_[1:]) for one_"))
def shows_python(hand):
  """Each part of the context stands there as the Python that the model gets, under the name of what it is, and so does what comes with the next reply."""
  h = filled(hand); said_ = 'It is """so""" still', "a\\nd"; [h.says(one, who="@ada") for one in said_]; h.state(read=0); h.rests(); own = h.own; parts = own["parts_read"](); [own["said_of"](p) for p in parts]; h.rests()
  for p in parts: ast.parse(own["said_of"](p)); assert own["said_of"](p).split() == " ".join("".join(piece[0] for piece in line) for line in own["inked"](p.texts, p.lang)).split(), p
  assert [p.title for p in parts][:7] == ["How to work in furb", "The engine", "Where it works", "The kit agents", "Known skills", "~/room/AGENTS.md", "Its own names"], [p.title for p in parts]
  h.press("Everything"); h.rests(); assert "known_rules = {}" in h.page and 'history.append([\'@ada\', r"""Repair the total"""])' in h.page and "/home/ada/room" in h.page and [ast.parse(p.said).body[0].value.args[0].elts[1].value for p in parts[-2:]] == [*said_], h.page

@law((CONTEXT, 'capitalize(), "", None', 'capitalize(), "", "md"'), (CONTEXT, '"md" if name == "past" else None', '"md"'), (CONTEXT, 'return "Engine", name, "", None', 'return "Engine", name, "", ""'), (CONTEXT, 're.match(r"[^/]*@", first)', 'first[:1] == "@"'), (CONTEXT, 're.sub(r"\\.ask\\d+$", "", first)', "first"), (CONTEXT, 'if key_ and "skill" in what: return "Skills", f"The skill {key_}", "", "md"', 'if key_ and "skill" in what: return "Skills", f"The skill {key_}", "", None'), (CONTEXT, r"(?:said\d+ := |\(said\d+ := me\.said\d+\) and )?", ""))
def inks_what_it_binds(hand):
  """What furb binds or says itself has the ink of a string of Python to its last line. A file, a skill that is on and what somebody said have the colors of their own language inside of their quotes."""
  h = filled(hand); said_ = '"""# Each `price`\nis in cents"""'; own = h.own
  h.gives["context"] = [h.gives["context"][0], *[part_in("first", f"{name} = {said_}") for name in ("machine", "known_models", "known_skills", "crew_pages", "known_rules['/home/ada/room/AGENTS.md']", "skills_on['tone']")],
    *[part_in(name, f"history.append([{name!r}, {said_}])") for name in ("turn", "memory", "@ada", "main.ask7", "core@~/shop", "past", "docs/a.md", "bash9")],
    part_in("@bob", f"history.append(['@bob', said41 := {said_}])"), part_in("@cyd", f"history.append(['@cyd', (said52 := me.said52) and {said_}])")]
  h.state(used=21000); h.rests(); [own["said_of"](p) for p in own["parts_read"]()]; h.rests(); parts = own["parts_read"]()[2:]
  looks = {p.title: next(look for line in own["inked"]((own["said_of"](p),), p.lang) for word, look, *_ in line if "Each" in word) for p in parts}
  assert looks["docs/a.md"] not in ("", "string") and [title for title in looks if looks[title] == "string"] == ["Machine", "Known models", "Known skills", "Crew pages", "Whose turn it is", "memory"], looks
  assert [title for title in looks if looks[title] == looks["docs/a.md"]] == ["~/room/AGENTS.md", "The skill tone", "@ada", "main.ask7", "core@~/shop", "Summary of the earlier past", "docs/a.md", "@bob", "@cyd"], looks

@law((WINDOW, 'me.back = view.id; do("act"', 'me.back = view.id; 0 and do("act"'), (WINDOW, "if view.id != me.back:", "if view.id and not me.back:"))
def says_what_comes_back(hand):
  """His terminal hears which session stands in the window, and anew once he goes to another one."""
  h = hand(); h.stands("kid"); h.state("kid"); h.rests(); h.own["goes_to"]("kid"); h.rests(); h.rests()
  assert [one["opens"] for kind, one, _ in h.did if kind == "act" and "opens" in one] == ["main", "kid"], h.did

def looks_of(h, on): return [look for row in drawn(h.tree) for _, word, look in row if word == on]

@law((CONTEXT, "*(panel(wide) if open_ else [])", "*[]"), (CONTEXT, "rows += paid + [", "rows += paid or ["))
def unfolds(hand):
  """The context opens in its place at the side, above its own row, and a press on its switch or on it again moves no row that stands under the pointer."""
  h = filled(hand); at = lambda word: next((n for n, row in enumerate(h.page.split("\n")) if word in row), -1)
  assert all(word in h.page for word in ("Everything", "Engine", "Memory files  1", "Files  2", "Free")) and at("Kind") < at("Context ▾") == at("no price known") - 2, h.page
  far = at("Context ▾") - at("Kind"); h.press("Cache"); assert "From the cache" in h.page and at("Context ▾") - at("Kind") == far, h.page
  h.press("Context ▾"); assert "Kind" not in h.page and at("Context ▸") == at("no price known") - 2, h.page

@law((CONTEXT, 'v.opens("") if kind else v.ends()', "None"), (CONTEXT, '(kind, "bold" if on_ else "")', '(kind, "")'), (CONTEXT, "some = [p for p in all_ if self.kind in", "some = [p for p in all_ if '' in"))
def turns(hand):
  """A press on a kind shows all of that kind in the place of the talk, with its row lit. The same press again leads to everything, and then to the talk."""
  h = filled(hand); h.says("It holds"); h.press("Results"); h.rests()
  assert "12 passed" in h.page and "Repair the total" not in h.page and "bold" in looks_of(h, "kind Results") and "Largest in Results" in h.page, h.page
  h.step(["click", "kind Results", 1, 1]); h.rests(); assert "Repair the total" in h.page and "12 passed" in h.page and "bold" not in looks_of(h, "kind Results"), h.page
  h.step(["click", "kind Everything", 1, 1]); h.rests(); assert "It holds" in h.page and "12 passed" not in h.page, h.page

@law((VIEWS, "self.does(m, now), said", "self.does(m), said"), (WINDOW, 'if name not in ("up", "down", "pageup", "pagedown", "home", "end"): v.seen = None', "v.seen = None"))
def held_arrow(hand):
  """A step holds all arrows that came during the one before it, and in the longest list they cost it no more than one."""
  h = hand(); h.gives["models"] = [{"name": f"m{n}", "kit": "furb", "efforts": ["low", "high"], "window": 9000, "version": "", "by": "ada", "why": ""} for n in range(500)]; h.key("f2"); h.rests(61); h.rests()
  ran = []; sys.setprofile(lambda frame, kind, _: kind == "call" and ran.append(frame.f_code.co_name))
  h.step(*[["key", "down"]] * 40); sys.setprofile(None); assert "sheet m" in h.lit() and ran.count("found") < 4 and ran.count("model_now") < 20, (h.lit(), ran.count("found"), ran.count("model_now"))
@law((CONTEXT, "[:6], key=lambda p: p.at)", "[:6], key=lambda p: -p.tokens)"), (CONTEXT, '(p.kind, p.title) if p.kind == "Files" else p.at', "p.at"), (CONTEXT, "(lambda: self.opens(part=then.at)) if then else self.steps", "self.steps"), (CONTEXT, "self.kind, self.sought, self.at, self.hid = self.came;", "self.kind = '';"))
def one_file(hand):
  """A file that was read three times is one row, a press opens each reading of it below one name, tab goes to the next one, and esc back to where he was."""
  h = filled(hand); h.press("Files"); h.rests(); assert h.page.count("src/cart.py  3 times") == 1 and "total2" not in h.page, h.page
  assert [said for row in drawn(h.tree) for said, *_ in row if said[:4] == "src/"] == ["src/tax.py", "src/cart.py", "src/cart.py", "src/tax.py"], h.page
  h.press("src/cart.py  3 times"); h.rests(); assert all(f"total{n}" in h.page for n in (2, 3, 4)) and "def tax" not in h.page and "Next  src/tax.py" in h.page, h.page
  h.key("tab"); h.rests(); assert "def tax" in h.page and "total2" not in h.page, h.page
  h.key("esc"); h.rests(); assert "3 times" in h.page and "def tax" not in h.page and "Output of a program" not in h.page, h.page

@law((CONTEXT, "if self.low: self.at, self.hid, rows = last, high(last), 0", "if self.low: self.at, self.hid, rows = last, 0, 0"), (CONTEXT, "if rows <= -1 << 20: self.at = self.hid = rows = 0", "if rows <= -1 << 20: rows = 0"))
def far(hand):
  """In a long context one key goes to its last row and one to its first, with the page full of rows at once, and only the parts near the screen are drawn."""
  h = filled(hand); h.gives["context"] += [part_in(f"bash{n}", f"history.append(['bash{n}', '$ echo part {n}'])") for n in range(10, 400)]; h.gives["context"][-1]["text"] += "\n" * 90 + "'the end'"
  h.state(used=30000); h.rests(30); h.press("Everything"); h.rests(); assert "Repair the total" in h.page and "part 399" not in h.page, h.page
  h.key("end"); h.rests(); v = h.own["one"]("Context"); assert "part 399" in h.page and "Repair the total" not in h.page and v.at == len(v.shown) - 1 and v.hid > 0, (v.at, len(v.shown), v.hid)
  h.key("home"); h.rests(); assert "Repair the total" in h.page and "part 399" not in h.page, h.page

@law((CONTEXT, 'if not most: return [("━" * wide, "line")]', "most = most or 200_000"))
def of_no_limit(hand):
  """While nobody knows how much the model can hold the context names its size, and its bar shows no share."""
  h = filled(hand); h.state(model="far/away", window=0, used=30000); h.rests()
  assert h.own["context_bar"](10) == [("━" * 10, "line")] and "30k" in h.page and "%" not in h.page, h.page

@law((CONTEXT, 'own_ = "" if n else how_', "own_ = how_"))
def in_its_first_seconds(hand):
  """In the first seconds of a session the engine is not the first thing that the model reads, and its text is not here yet: the side says what there is."""
  h = filled(hand); h.gives["context"] = [part_in("@ada", "history.append(['@ada', 'Hi'])"), {"name": "furb", "head": "", "size": 90, "text": "How to\nclass Engine: pass"}]
  h.state(used=40000); h.rests(30); h.rests(); assert "Engine" in h.page and "Talk" in h.page, h.page

@law((CONTEXT, "row_ - 1} if row_", "row_} if row_"), (CONTEXT, 'part=n, **up_to(past_of()))', "part=n)"), (CONTEXT, "if row_ != self.past: self.past = row_;", "if row_ != self.past:"), (CONTEXT, "0 if past_of() == int(row_) else int(row_)", "int(row_)"), (CONTEXT, '"Added to it": added', '"Added to it": 0'), (CONTEXT, 'if lasts > me.now else f"The cache ended', 'if 1 else f"The cache ended'))
def earlier_ones(hand):
  """What the model read before a compact opens whole from its row, left and right go from one past to the next, and a second press leads back. The cache says what it took and until when it holds."""
  h = filled(hand); h.gives["context 4"], h.gives["context 8"] = [part_in("@ada", "history.append(['@ada', 'Paint it green'])")], [part_in("@ada", "history.append(['@ada', 'Paint it blue'])")]
  h.state(used=30000, cached=20000, written=6000, lasts=h.now + 600, cuts=[[5, h.now - 7200], [9, h.now - 3600]]); h.rests()
  h.step(["click", "past 9", 1, 1]); h.rests(); assert "Paint it blue" in h.page and "Repair the total" not in h.page and "as it stood from" in h.page and "Cache" not in h.page, h.page
  h.key("left"); h.rests(); assert "Paint it green" in h.page and "Paint it blue" not in h.page and "as it stood until" in h.page, h.page
  h.key("right", "right"); h.rests(); assert "Repair the total" in h.page and "Paint it" not in h.page, h.page
  h.step(["click", "past 5", 1, 1]); h.rests(); h.step(["click", "past 5", 1, 1]); h.rests(); assert "Repair the total" in h.page and "Paint it" not in h.page, h.page
  h.press("Cache"); assert all(re.search(said, h.page) for said in ("From the cache *20k", "Added to it *6k", "Not cached *4k", "The cache ends at")), h.page
  h.rests(700); assert "The cache ended at" in h.page, h.page

@law((CONTEXT, 's.get("read"), cut_.row if cut_ else 0\n', 's.get("read")\n'))
def after_a_cut(hand):
  """Right after a compact the context shows what stayed, as the next reply will read it, and nothing of what went."""
  h = filled(hand); h.says("It holds"); h.state(used=30000, read=h.row); h.rests(); h.press("Everything"); h.rests(); assert "Repair the total" in h.page, h.page
  h.gives["context"] = [h.gives["context"][0], part_in("past", "history.append(['past', 'Paint it blue'])"), part_in("@ada", "history.append(['@ada', 'Keep the door'])")]
  h.makes("cut", text="Paint it blue", clear=False); h.tells(); h.state(cuts=[[h.row, h.now]]); h.rests(); h.rests()
  assert h.page.count("Summary of the earlier past") == 2 and "Keep the door" in h.page and "Repair the total" not in h.page, h.page

@law((WINDOW, 'max((s.get("said") or {}).get("at", 0), s["born"]), s["last"]', 's["last"]'), (WINDOW, 'max((s.get("said") or {}).get("at", 0), s["born"])', '(s.get("said") or {}).get("at", 0)'))
def comes_back(hand):
  """A window that opens in a folder shows the session where words came last, or the one that he began last, and no other one in which only something ended since."""
  h = hand(); h.stands("loop", last=h.now + 9); h.stands("prices", last=h.now, said={"who": "@ada", "text": "First", "at": h.now + 1}); own = h.own
  def opened(): own["view"].id, own["me"].begins = "", None; own["listed_"]([h.brief(name) for name in h.sessions], ""); h.rests(); return own["view"].id
  assert opened() == "prices"
  h.sessions["twin"] = h.sessions["loop"] | {"id": "twin", "name": "twin", "born": h.now + 5, "last": h.now}; assert opened() == "twin"

@law((WINDOW, 'elif name == "furb" and (of_', 'elif 0 and (of_'))
def copied(hand):
  """In the view of a copy one row says where it begins, and of which session it is one."""
  h = hand(); h.says("The red door", who="@ada"); h.makes("told", name="furb", text="You are twin, a copy of main from here on, made by @ada. What ran there goes on there", fault=None); h.tells(); h.rests()
  assert "a copy of main" in h.page and "What ran there" not in h.page, h.page

@law((CONTEXT, "writes, finds = True, False", "writes, finds = False, False"), (CONTEXT, "if not self.finds: return False", "if 0: return False"), (WINDOW, 'if v.writes: return struck(one("Input"), name, said)', "if 0: return"), (WINDOW, 'if not v.writes: keys.on = ""', 'keys.on = ""'), (INPUT, 'keys.on if holder().writes else ""', '""'), (CONTEXT, 'def sends(self): keys.on = ""; sends()', "def sends(self): sends()"))
def writes_on(hand):
  """With the context open he goes on writing below it, and what he sends brings the talk back. ctrl+f seeks in the page, and his words stand there after it."""
  h = filled(hand); h.says("It holds"); h.press("Files"); h.rests(); h.types("then tax"); h.key("left", "left", "left"); h.types("the "); h.rests(); assert "3 times" in h.page and "then the tax" in h.page, h.page
  h.step(["caret", 4, ""]); h.rests(); assert "3 times" in h.page, h.page
  h.key("ctrl+f"); h.types("tax"); h.rests(); assert "src/tax.py" in h.page and "3 times" not in h.page and "then the tax" in h.page, h.page
  h.key("esc"); h.rests(); assert "3 times" in h.page and "then the tax" in h.page, h.page
  h.key("enter"); h.rests(); assert [one["text"] for one in h.of("say")] == ["then the tax"] and "3 times" not in h.page and "It holds" in h.page, h.page
  h = filled(hand); h.press("Files"); h.types("/mod"); h.rests(); h.key("tab"); assert h.own["draft"].text[:6] == "/model", h.page

@law((CONTEXT, 'if not breadth() and not alone_: made_.append', 'if 0: made_.append'), (CONTEXT, 'elif self.finds: self.finds, self.sought, self.at, self.hid = False, "", 0, 0', 'elif 0: pass'))
def narrow(hand):
  """In a narrow window the page begins with the same rows as the side of a wide one, letters find a part by what it says, and esc takes one step back at a time."""
  h = filled(hand, 70); assert "Kind" in h.page and "Files  2" in h.page and "Work in small steps." in h.page, h.page
  h.key("ctrl+f"); h.types("tax"); h.rests(); assert "def tax" in h.page and "Repair the total" not in h.page, h.page
  h.key("esc"); h.rests(); assert "Repair the total" in h.page, h.page
  h.key("esc"); h.rests(); assert "Kind" not in h.page, h.page

# The side.

@law((SIDE, "return [x for x in those if needs(x[0])] +", "return"), (SIDE, 'aside.first += 1 if rows > 0 else -1\n@wheel("changed")', 'pass\n@wheel("changed")'), (SIDE, "if s[\"id\"] in opened: rows +=", "if 0: rows +="))
def crowd(hand):
  """Of many agents who needs him keeps a row, then those that work. One row counts the rest and opens them in place, where the wheel turns the list."""
  h = hand(); h.stands("red-door", by="main", does="asks", question="Which port?", since=h.now - 900)
  for n in range(40): h.stands(f"kid-{n:02}", by="main", does="works" if n in (3, 4) else "rests", since=h.now - 900)
  h.knows(); h.rests()
  assert "red-door" in h.page and "kid-03" in h.page and "38 more" in h.page and "kid-20" not in h.page, h.page
  h.press("38 more"); assert "kid-00" in h.page and "kid-39" not in h.page and "red-door" in h.page, h.page
  for _ in range(40): h.step(["wheel", "wheeldown", "side"])
  assert "kid-39" in h.page and "red-door" not in h.page, h.page

@law((SIDE, "if closed and s is not own and not needs(s) and not must: continue", "if 0: continue"), (SIDE, "def needs(s): return ", "def needs(s): return 0 and "), (SIDE, " != project_name(stands.get(view.id, s))", " is None"))
def folds(hand):
  """A press on a project folds its sessions, and one that needs him stays in sight. The next press opens it."""
  h = hand()
  for name in ("prices", "checkout"): h.stands(name, project="shop", top="/home/ada/shop", folder="/home/ada/shop", since=h.now - 900)
  h.knows(); h.rests(); assert "prices" in h.page, h.page
  h.press("shop"); assert "prices" not in h.page and "checkout" not in h.page and "shop" in h.page, h.page
  h.state("prices", does="asks", question="Which one?"); h.rests(); assert "prices" in h.page and "checkout" not in h.page, h.page
  h.state(does="waits", on="checkout"); h.press("shop"); assert "for checkout of shop" in h.page, h.page

@law((SIDE, "right=tools if pointed() == id else", "right="), (SIDE, 'said = [called(s), s.get("model") or "no model", ', "said = [called(s), "), (SIDE, "if me.now - aside.left >= 0.3: aside.id = \"\"", "if 0: pass"))
def pointed(hand):
  """The pointer on a session tells its model and who began it, and brings a sign for a new name and one that puts it away, which go again behind it."""
  h = hand(wide=160); h.stands("kid", by="main", since=h.now - 900, model="swift/low", first="Paint the door"); h.knows(); h.rests()
  h.step(["rest", "near kid", 5, 5]); assert "¶" in h.page and "swift/low" in h.page and "main began it" in h.page and "Paint the door" in h.page, h.page
  h.step(["rest", "", 50, 20]); assert "¶" in h.page, h.page
  h.rests(); assert "¶" not in h.page, h.page
  h.step(["rest", "near kid", 5, 5]); h.press("×"); assert h.of("end")[-1]["in"] == "kid", h.said

@law((SIDE, 'else: show_view("Beside")', "else: pass"), (SIDE, 'setattr(self, "about", other)', "None"), (SIDE, "strikes_at(self.at)), (\"up\"", "None), (\"up\""))
def sheet(hand):
  """In a narrow window one key opens the sessions over the page, the arrows and enter go to one, and tab turns to what is used up."""
  h = hand(wide=70); h.stands("kid", since=h.now - 900); h.knows(); h.rests(); assert "Sessions" not in h.page, h.page
  h.key("ctrl+b"); assert "Usage" in h.page and "kid" in h.page, h.page
  h.key("tab"); assert "Context" in h.page and "kid" not in h.page, h.page
  h.key("tab", "up", "enter"); h.rests(); assert "Usage" not in h.page and h.own["view"].id == "kid", (h.did[-3:], h.page)

@law((PARTS, ' or len(near()) > 1', ""))
def which(hand):
  """The head says in which session he is as soon as the project has two, also where no side tells it, and the folder gives way first."""
  h = hand(wide=70); h.rests(); assert "main" not in h.page.split("\n")[0], h.page
  h.stands("kid", since=h.now - 900); h.knows(); h.rests(); assert "main" in h.page.split("\n")[0], h.page

@law((SIDE, "if busy(s) and begun(s) is s else", "if busy(s) else"), (SIDE, "if busy(s) and begun(s) is s else", "if 0 else"))
def lit(hand):
  """The light goes over the name of a session at work, and over none of the agents that it began."""
  h = hand(); h.stands("shed", does="works", since=h.now - 60); h.stands("kid", by="main", does="works", since=h.now - 60); h.knows(); h.rests()
  assert "glow" in h.finds("shed", look=True) and "glow" not in h.finds("kid", look=True), (h.finds("shed", look=True), h.finds("kid", look=True), h.page)

@law((SIDE, 'if p.line["do"] == "say": aside.said', "if 0: aside.said"), (SIDE, "else wrote + 2", "else began"))
def at_once(hand):
  """The session to which he just wrote is at work in the side from that key on, before the daemon says so."""
  h = hand(); h.state(first="Paint"); h.rests(5); h.deaf = True; turns = lambda: [row for row in drawn(h.tree) if any(p[2].startswith("accent turns") for p in row) and any("main" in p[0] for p in row)]
  assert not turns(), h.page
  h.sends("Go"); assert turns(), h.page

# The settings and the kits.

SETTINGS = f"{WIDGETS}/settings.py"
def setting(key, title, sort, value, **more): return {"key": key, "title": title, "type": sort, "value": value, "default": value, "about": f"About {title}", "words": {}, "fields": None, "file": None} | more
def settled(hand, *those, **how):
  """A window whose /config stands open with these settings."""
  h = hand(**how); h.settings = [*those]; h.sends("/config"); h.rests()
  return h
@law((SETTINGS, "+ 3, (me.width - 2 * edge() - 4) * 5 // 8)", "* 0 + 3, 99)"), (SETTINGS, 'for n, one_ in value.items() if isinstance(value, dict) else enumerate(value or []):', "for n, one_ in ():"))
def valued(hand):
  """The values stand in one column behind their names, those of a list or a table each in a row below it, and one more goes into a table by its name."""
  h = settled(hand, setting("model", "Model", "model", "opus"), setting("own", "Names for models", "table", {"cheap": "tiny"}), setting("files", "Files with rules", "list", ["RED.md", "BLUE.md"]))
  rows = [row for row in h.page.partition("\nfurb\n")[2].split("\n") if "by itself" not in row and any(word in row for word in (" opus", "1   add one", "tiny", "2   add one", "RED.md", "BLUE.md"))]
  assert len(rows) == 6 and len({min(row.find(word) for word in ("opus", "1   add", "tiny", "2   add", "RED.md", "BLUE.md") if word in row) for row in rows}) == 1, h.page
  h.press("Names for models"); h.types("best = opus"); h.key("enter"); h.rests(); assert h.of("set")[-1]["value"] == {"cheap": "tiny", "best": "opus"} and "best" in h.page, h.page

@law((SETTINGS, 'else lasts(value) if sort == "seconds" else', "else"), (SETTINGS, 'said = lasts(value) if k["type"] == "seconds" else', "said ="), (SETTINGS, '"*")).replace("*", said))', '"*")))'))
def united(hand):
  """A value says its unit, and he changes a time by the same words."""
  h = settled(hand, setting("rest", "End one after", "seconds", 600), setting("lead", "It leads by", "number", 20, words={"*": "* points of 100"}), setting("deep", "How deep", "number", 1, words={"*": "* levels"}), setting("limit", "Shrink above", "number", 250000, words={"*": "* tokens"}), setting("once", "After", "seconds", 60), setting("day", "Kept", "seconds", 86400))
  for words in ("10 minutes", "20 points of 100", "1 level\n", "250k tokens", "60 seconds", "1 day"): assert words in h.page, (words, h.page)
  h.press("10 minutes"); assert "10 minutes▏" in h.page, h.page
  h.key(*["backspace"] * 10); h.types("2 hours"); h.key("enter"); h.rests(); assert h.of("set")[-1]["value"] == 7200 and "2 hours" in h.page, h.page
  h.press("250k tokens"); h.key(*["backspace"] * 6); h.types("90k"); h.key("enter"); h.rests(); assert h.of("set")[-1]["value"] == 90000 and "90k tokens" in h.page, h.page

@law((WINDOW, "(1 + self.tells - tall(field, room_) - tall(said_, room_))", "0"), (WINDOW, "min(max(self.first, at - high + 1), ", "min(self.first, "), (SETTINGS, "None if self.field else text(", "text("))
def still_rows(hand):
  """No row of the settings moves as he goes down, whatever there is to say of the lit one, nor as he changes one, and the lit row stays in sight."""
  h = settled(hand, *[setting(f"n{n}", f"Number {n}.", "red or blue or green" if n == 9 else "number", "red" if n == 9 else 7, about="Long words. " * (n % 3 * 9)) for n in range(40)])
  at = lambda: h.page.split("\n").index(next(row for row in h.page.split("\n") if "Number 4." in row)); was = at()
  for _ in range(9): h.key("down"); assert at() == was, h.page
  h.key("enter"); assert at() == was and "Number 9." in h.page and "green" in h.page, h.page
  h.types("bl"); h.key("enter"); h.rests(); assert h.of("set")[-1]["value"] == "blue" and at() == was, h.page
  h.key("right"); h.rests(); assert h.of("set")[-1]["value"] == "green", h.said
  h.key("end"); assert "Number 39." in h.page, h.page
  h = settled(hand, *[setting(f"n{n}", f"Number {n}.", "number", 7, about="Long words. " * (n % 3 * 9)) for n in range(7)]); high = lambda: h.own["tall"](h.own["one"]("Config").draw(), 110); was = high()  # it grows up from the input, so its height moves its rows
  for _ in range(6): h.key("down"); assert high() == was, h.page
  h.key("up", "enter"); assert "Number 5.\n" in h.page and high() == was, h.page

@law((WINDOW, 'setattr(self, "at", i.name), ', "0, "), (WINDOW, "if share <= 0 or", "if 1 or"), (WINDOW, 'had["got"] = x', "pass"), (VIEWS, "name != other and me.now - since_ < STOOD", "0"), (SETTINGS, ', *((name, why) for name, (_, why) in loads.last.items()), *me.broken.items()]', "]"), (WINDOW, "    me.broken[name] = fault(why)\n", ""))
def grouped(hand):
  """Each kit stands in the group of what it is now, with how many are on in the head. One that he turns goes there at once, lit and with him on it, and so does one that another window turned or that failed, there with the reason."""
  h = hand(); row = lambda word: h.page.index(word) if word in h.page else 9 ** 9; sets = lambda **on: [{"key": f"kits.{name}.on", "type": "yes or no", "about": "", "value": now} for name, now in on.items()]
  kit = lambda name, on, window="": {"name": name, "title": name.capitalize(), "about": f"Does {name}", "on": on, "window": window, "settings": {}, "folder": ""}
  h.settings = sets(paint=True, draw=False, cut=True, bad=True); h.links({"kits": [kit("paint", True), kit("draw", False), kit("cut", True), kit("bad", True, "1/0")]}); h.sends("/kits"); h.rests()
  assert row("could not be loaded") < row("Bad  ") < row("On here") < row("Cut  ") < row("Paint  ") < row("Draw  ") and "ZeroDivisionError" in h.page and "2 on" in h.page, h.page
  h.types("paint"); h.key("enter"); assert h.of("set")[-1]["name"] == "kits.paint.on" and row("Off") < row("Paint  ") and "On here" not in h.page and "1 on" in h.page and not h.lit(), h.page
  h.key("esc"); h.press("Cut  "); assert len(h.of("set")) == 1 and "just moved" in h.page and row("Cut  ") < row("Draw  ") < row("Paint  "), h.page
  h.rests(3); assert h.lit() == "sheet paint", h.lit()
  h.key("enter"); h.rests(3); assert row("Cut  ") < row("Paint  ") < row("Draw  ") and "2 on" in h.page and h.lit() == "sheet paint", h.page
  h.settings = sets(paint=True, draw=False, cut=False, bad=True); h.step(["told", {"settings": {"keys": h.settings, "wrong": []}}]); h.rests(3); assert row("Paint  ") < row("Cut  ") < row("Draw  ") and "1 on" in h.page and h.lit() == "sheet paint", h.page

@law(("kits/skills/window.py", ' and ("command", m[1]) not in doors', ""), kits=("skills",))
def command_before_skill(hand):
  """/kits opens the kits also where a skill bears that name, and that of any other skill goes to the agent."""
  h = hand(); h.gives["skills skills"] = {name: ["a.md", "About it", 9] for name in ("kits", "tone")}; h.types("/tone"); h.key("enter"); h.types("/kits"); h.key("enter"); h.rests()
  assert "Search kits" in h.page and [one["text"] for one in h.of("say")] == ["/tone"], (h.page, h.said)

@law(("kits/providers/window.py", 'f"orders {way[0]}"', '""'), (SIDE, "    if says: silent", "    if says and not most: silent"), kits=("providers",))
def not_signed_in(hand):
  """An account whose sign-in is missing or over is one row at the side, whatever its limits were, and a press on its command signs it in."""
  h = hand(wide=150); account = lambda name, why, *limits: {"name": name, "of": "claude", "who": "", "why": why, "until": None, "limits": [*limits]}
  h.step(["told", {"accounts": [account("a", "nobody is signed in to Claude there. /login claude a"), account("b", "OAuth token has expired. /login claude b", ["week", 0.4, None]), account("c", "", ["week", 0.3, None])]}]); h.rests()
  rows = [row.strip() for row in h.page.split("\n") if "/login" in row or "30%" in row]; assert len(rows) == 3 and sum("not signed in" in row for row in rows) == 2 and "40%" not in h.page, h.page
  assert h.finds("/login", 1) == "orders /login claude b", h.page

# What he opened, and how the work came out.

@law((INPUT, "elif shut_ := to_shut(at_work(), breadth()): shut_()", "elif 0: pass"), (WINDOW, "shuts[:] = [(name, shut)] * bool(shut) + [one_ for one_ in shuts if one_[0] != name]", "shuts[:] = [one_ for one_ in shuts if one_[0] != name] + [(name, shut)] * bool(shut)"), (WINDOW, 'if (not works if name[:4] == "row " else beside)', "if 1"),
  (CONTEXT, 'opens("side context", context_ if reads.open else None)', "None"), (SIDE, 'opens("side changed", (lambda: presses("changed")) if aside.files else None)', "None"), (PARTS, 'opens(f"row {name}", (lambda: holds(key_, name)) if folds[name] else None)', "None"), (SIDE, 'opens("row side", shows_side if shown else None)', "None"), (INPUT, 'opens("row python", switch if draft.python else None)', "None"), (SIDE, " or KEPT.search(file_of(a))", ""))
def esc_closes(hand):
  """esc closes what he opened last by a key, a command or a press, and that alone: the session, his draft and the page stay. While work runs it closes only what stands beside the talk."""
  h = hand(wide=150, high=60); h.stands("kid"); h.knows(); h.own["goes_to"]("kid"); h.own["goes_to"]("main"); h.says("Change them", "@ada")
  one = h.replies("await asyncio.gather(..)")
  for path in (*(f"{n}.py" for n in range(6)), "/h/projects/0123456789ab/a.md"): h.ends(h.begins("write", path, "x", "/home/ada/room", "", by=one, line=1), lines=1)
  h.ends(one); h.says("They are changed"); h.rests(20); stood = lambda: (re.sub(r" *(\d+[smh]|\bnow\b)( ago)?", "", h.page.rpartition("\n")[0]), h.own["view"].id, h.draft)
  h.types("half"); h.rests(); start = stood()
  for name in ("f1", "f2", "f3", "f4", "f6", "ctrl+f", "ctrl+p", "ctrl+r", "ctrl+y"):
    h.key(name); h.rests(); assert stood() != start, name
    h.key("esc"); h.rests(9); assert stood() == start, (name, [x for x in zip(stood()[0].split(chr(10)), start[0].split(chr(10))) if x[0] != x[1]], stood()[1:], start[1:])
  h.key("ctrl+b"); h.rests(); closed = stood(); h.key("ctrl+b"); h.rests(); assert stood() == start; h.key("esc"); h.rests(9); assert stood() == closed, h.page
  h.key("ctrl+b"); h.key(*["backspace"] * 4); h.sends("/context"); h.types("half"); h.rests(); h.press("Changed  6 files"); h.press("Changed 7 files"); h.rests()
  opened = lambda: (h.own["reads"].open, h.own["aside"].files, any(h.own["folds"].values()), h.own["view"].id, h.draft); assert opened() == (True, True, True, "main", "half"), (opened(), h.page)
  one = h.begins("reply"); h.rests(); h.key("esc"); assert opened()[:3] == (True, False, True), opened()
  h.ends(one); h.rests(9); h.key("esc"); assert opened()[:3] == (True, False, False), opened()
  h.key("esc"); assert opened() == (False, False, False, "main", "half"), opened()

@law((PARTS, "controls_of(key_, s) or Said", "Said"), (WORK, "(not name or r[\"by\"] in those)", "(not name)"), (INPUT, "w[1] * of_rows", "''"), (WORK, "if all(is_held(b.name) for b in those)", "if 0"))
def acts_at_once(hand):
  """What he asked for stands in his words before the session has done it, and no code that he never wrote. He names a command by its words, and its line says that it stands still."""
  h = hand(); one = h.replies("await bash('sleep 60')"); h.makes("ended", name=one, value=None, code=None, fails=False, lines=0, gone=0, who="second"); h.tells(); h.begins("bash", "sleep 60", "", 600, ".", by=one, line=1); h.rests(2)
  h.sends("/pause 60"); h.rests(); assert "You paused sleep 60" in h.page and "pause('" not in h.page and "‖  await" in h.page, h.page
  h.press("■ stop"); h.rests(1); h.press("stop"); h.rests(); assert "You stopped sleep 60" in h.page and "/stop" not in h.page, h.page

@law((PARTS, 'if of and s.sort != "stop" and not his: return None', "if 0: return None"), (PARTS, 'his = by and by.kind == "run"', "his = None"), (NEWS, "if isinstance(one_, Said) and one_.sort in CONTROLS: one_ =", "if 0: one_ ="), (PARTS, 'by.who == "furb": return None', "0: return None"))
def no_kit_pause(hand):
  """A call that a kit holds for a moment, as until its rules came, has no row that says who paused it. One that he paused himself has, and is no news to him. An agent that was put away has none for what never ran."""
  h = hand(); one = h.replies("await write('a.py', 'x')"); h.makes("ended", name=one, value=None, code=None, fails=False, lines=0, gone=0, who="second"); held = h.begins("write", "a.py", "x", "/home/ada/room", "", by=one, line=1)
  acts = lambda kind, by: (h.makes("call", name=f"{kind}#", kind=kind, by=by, line=1, words=[held]), h.tells(), h.rests())
  acts("pause", one); acts("resume", one); assert "aused" not in h.page and "second" not in h.page and "oes on" not in h.page, h.page
  at = h.row; acts("pause", h.begins("run", "pause()", "@ada", "")); h.own["place"].seen = at; assert "You paused" in h.page and not h.own["unseen"](), h.page
  h = hand(); acts("stop", h.begins("run", "stop()", "furb", "")); assert "stopped" not in h.page, h.page

@law((WINDOW, "*at): return", "*at): return path or"))
def once_each(hand):
  """A file that the agent changed from two folders, once by a path from the folder of the session and once from one below it, is one file at the side and in the row of the talk."""
  h = hand(wide=150); one = h.replies("await write(..)")
  for path, at in (("shop/cart.py", "/home/ada/room"), ("cart.py", "/home/ada/room/shop"), ("/home/ada/room/shop/cart.py", "/home/ada")): h.ends(h.begins("write", path, "x", at, "", by=one, line=1), lines=2, gone=1)
  h.ends(one); h.rests(); assert "Changed  1 file" in h.page and h.page.count("cart.py") == 2 and h.page.count("+6 −3") == 3, h.page

@law((INPUT, '(" " * (len("Preparing") - len(word_)), "")', '("", "")'), (INPUT, 'me.now - at >= 1 else " ", "faint")', 'me.now - at >= 1 else "", "faint")'))
def foot_still(hand):
  """What the foot offers keeps its place while the word before it goes from Thinking to Working and gets its seconds."""
  h = hand(); keys_ = lambda: (row := h.page.rstrip().rpartition("\n")[2], row.index("esc esc"))
  one = h.begins("reply"); h.rests(0.1); thinks = keys_(); h.writes(one, "await bash('make')"); h.rests(0.1); works = keys_(); h.rests(3); counts = keys_()
  assert "Thinking" in thinks[0] and "Working" in works[0] and re.search(r"\d+s", counts[0]) and len({thinks[1], works[1], counts[1]}) == 1, (thinks, works, counts)

@law((INPUT, 'how = "Stopped" if halted_(last_) else', "how ="), (INPUT, '"Failed" if wrong(those[0]) or fault_in(those[0]) else "Done"', '"Done"'), (INPUT, "return begun + waited_,", "return begun,"), (INPUT, "if (held_ := [", "if 0 and (held_ := ["))
def how_ended(hand):
  """The foot says how the work ended: done, stopped or failed, and that he paused it, also while its model still writes. The time in which it waited for him is none of its own."""
  h = hand(); foot = lambda: h.page.rstrip().rpartition("\n")[2]
  def works(code, **ended):
    one = h.replies(code); h.rests(5)
    return one
  one = works("await bash('make')"); h.ends(one); h.rests(); assert "Done in" in foot(), foot()
  h.rests(5); one = works("await bash('make')"); h.makes("told", name=one, text="stopped by run9", left=0); h.tells(); h.ends(one); h.rests(); assert "Stopped after" in foot() and "Done" not in foot(), foot()
  h.rests(5); one = works("await bash('make')"); h.makes("told", name=one, text="ValueError: no", left=0, fault={"why": "ValueError: no", "line": 1}); h.tells(); h.ends(one); h.rests(); assert "Failed after" in foot(), foot()
  h.rests(5); one = works("await ask(..)"); q = h.begins("ask", "@people", "str", "Which one?", {}, by=one, line=1); h.rests(40); h.ends(q, value="red", who="@ada"); h.ends(one); h.rests(); assert re.search(r"Done in [4-9]s", foot()), foot()
  h.rests(5); one = works("say('It is"); h.state(held=[one]); h.rests(); assert "Paused" in foot() and "Working" not in foot(), foot()

@law((WORK, 'return "nothing found", "faint"', "pass"), (WORK, "== [None] and still_red(b))", "== [None])"), (WORK, "== [None] and still_red(b))", "== [None] and 0)"))
def only_tried(hand):
  """A search that found nothing and a check that was red before the repair are no failure. A check that stays red is one."""
  h = hand(); one = h.replies("await bash(..)")
  bad = lambda: "✗" in h.page or [look for row in drawn(h.tree) if "Ran " in "".join(piece[0] for piece in row) for said, _, look in row if said and look.split()[:1] in (["bad"], ["warn"])]
  runs = lambda what, ok, by, **end: h.ends(h.begins("bash", what, "", 600, ".", ok, by=by, line=1), **end)
  runs("grep -n zebra a.py", [0], one, value="", code=1); h.ends(one); h.rests(); assert not bad() and "nothing found" in h.page, (bad(), h.page)
  h.says("It is not there"); one = h.replies("await bash(..)"); runs("python3 -m unittest", None, one, value="FAILED (failures=1)", code=1); h.ends(one); h.rests(); assert bad(), h.page
  one = h.replies("await bash(..)"); runs("python3 -m unittest", None, one, value="OK", code=0); runs("ls nowhere", None, one, value="no such folder", code=1); h.ends(one); h.says("It holds"); h.rests(); assert not bad(), (bad(), h.page)

@law((INPUT, 'str(o["said"])', '""'), (INPUT, "final = no_way_back(q)", "final = None"), (INPUT, "if kit_ else", "if 0 else"), (INPUT, 'if does == "asks" and left_', 'if does == "asks"'))
def says_what_it_means(hand):
  """An answer with no weight says beside its name what it means, what nobody can undo stands above them, and the head names the kit that asks and leads to its settings. Once he gave it the foot says that the work goes on."""
  h = hand(); h.writes(h.begins("reply"), "await bash(..)"); h.asks("May it go?", {"value": "yes", "label": "Run it", "said": "this once"}, {"value": "no", "label": "Refuse it", "said": "or say why"}, free=True, final="It is gone for good", kit="low"); h.rests()
  assert "The kit low asks in main" in h.page and "● It is gone for good" in h.page and "1  Run itthis once" in h.page and "2  Refuse itor say why" in h.page, h.page
  h.rests(20); h.types("1"); h.key("enter"); h.rests(1); assert h.of("answer")[-1]["value"] == "yes" and "put off" not in h.page and "Working" in h.page, h.page

@law((INPUT, "and (q := far_one()) and not draft.text", "and 0"), (INPUT, '*[-2] * bool(q.form.get("free"))], stands_at(q)', '], stands_at(q)'), (INPUT, "next_way(q, step) if q and picks(q)", "next_way(q, step) if 0"))
def reaches_own_words(hand):
  """The arrows go on through a card with his own words standing there, which stay, and tab answers a question of another session with what he wrote."""
  h = hand(); two = [{"value": one, "label": one} for one in ("red", "blue")]; h.stands("apps")
  h.asks("Which one?", *two, free=True, to="apps"); h.knows(); h.rests(); h.key("up"); h.types("green"); h.key("up"); h.rests(); assert "with blue" in h.page and h.draft == "green", h.page
  h.key("down", "enter"); assert h.of("answer")[-1]["value"] == "green", h.said
  h.asks("Which door?", *two, free=True, to="apps"); h.knows(); h.rests(20); h.types("oak"); h.key("tab"); h.rests(); h.key("enter"); assert h.of("answer")[-1]["value"] == "oak" and not h.of("say"), h.said

@law((WINDOW, 'had["at"] + had["took"] + (2', 'had["at"] + (2'), (WINDOW, "not known and why", "why"), (WINDOW, '20, f"look {why}")', "20)"))
def late_look(hand):
  """A look that is late leaves what stood there, says nothing, and is asked again its seconds after that. One that fails says so once, and all that fail for one reason stand in one line."""
  h = hand(); asked, hears = {}, h.hears; h.hears = lambda line: asked.setdefault(line["kit"], []).append(line["key"]) or [] if line["do"] == "look" else hears(line)
  gives = lambda kit, how, **told: (h.step(["told", {how: {"key": asked[kit][-1], **told}}]), h.rests(0.2))
  h.brings(**{kit: f'@draws("foot")\ndef _(below): return column(below(), text(look("{kit}", "says", every=5) or "{kit} still looks"))' for kit in ("slow", "old")})
  h.rests(11); gives("slow", "given", value=None); assert "slow still looks" in h.page and "cannot look" not in h.page, h.page
  h.rests(3); assert len(asked["slow"]) == 1, asked
  h.rests(3); assert len(asked["slow"]) == 2, asked
  for kit in asked: gives(kit, "refused", why="no door")
  assert "old, slow cannot look: no door" in h.page and h.page.count("no door") == 1, h.page
  h.rests(25); gives("slow", "refused", why="no door"); assert "cannot look" not in h.page, h.page

# Once nothing runs.

@law((RESTS, 'or rested.called: return []', ': return []'), (RESTS, 'if me.now - rested.at < 2:', 'if 0:'), (RESTS, 'if any(not still(s) for s in works_here()):', 'if works_here():'), (RESTS, 'if me.focused: rested.called = False', 'pass'))
def calls_him(hand):
  """When all work ended while he looks elsewhere the terminal calls him once, with what was said last, and also when none of it can go on. Not between two replies, not while he looks here, and not again before he looked."""
  h = hand(); called = lambda: [one["notify"] for kind, one, _ in h.did if kind == "act" and "notify" in one]
  def works(said, away=True): h.step(["focused", "" if away else "1"]); one = h.begins("bash", "make"); h.rests(); h.says(said); h.state(said={"who": "main", "text": said, "at": h.now}); h.ends(one)
  works("The doors are **red**", away=False); h.rests(6); assert not called(), called()
  works("The roof is **blue**"); h.rests(); assert not called(), called()
  h.rests(6); assert called() == ["furb is done: The roof is blue"], called()
  h.begins("bash", "make"); h.ends(h.sessions["main"]["runs"][-1]["name"]); h.rests(6); assert len(called()) == 1, called()
  works("It is open"); h.rests(1); h.step(["focused", "1"]); works("It is shut"); h.rests(6); assert called()[1:] == ["furb is done: It is shut"], called()
  h.step(["focused", "1"]); h.step(["focused", ""]); h.state(does="works", last=h.now, why="Not logged in"); h.rests(6); h.rests(6); assert "main cannot go on: Not logged in" in called()[-1], called()

@law((RESTS, 'if hand.twice > me.now: hand.twice = 0.0; return offered[1]()', 'if hand.twice > me.now: hand.twice = 0.0; return'), (RESTS, 'if draft.text or not', 'if not'), (INPUT, 'if hand.twice > me.now and (offered', 'if 0 and (offered'))
def twice_esc(hand):
  """Esc twice while nothing runs does what a kit offers there, and the foot says it after the first. One press alone does nothing, nor does one that let go of his draft."""
  h = hand(); h.brings(back='@draws("esc twice")\ndef _(below): return "go back to the start", lambda: run("went()")'); went = lambda: len(h.of("run"))
  h.key("esc"); assert "Press esc again to go back to the start" in h.page and not went(), h.page
  h.rests(6); assert "again to go back" not in h.page, h.page
  h.key("esc"); assert not went(); h.key("esc"); assert went() == 1, h.said
  h.types("Hel"); h.key("esc", "esc"); assert went() == 1 and "again to go back" not in h.page, h.page

@law((VIEWS, " and not (v.reads and i.below)", ""), (WINDOW, 'did=" ".join(says.split())', 'did=""'), (PARTS, "if did: return did", "pass"), (WINDOW, "bool(self.fault or not self.said)", "1"), (WINDOW, 's.to.replace("@people", "")', "s.to"), (WORK, " or a.did", ""))
def reads_first(hand):
  """In a list where something stands to be read a press opens that alone, also the second one, and enter acts. What that ran stands in the talk in his words, with no line of code, and below it what it says."""
  h = hand(); h.brings(doors='class Doors(Sheet):\n  reads = True\n  def rows(self): return [item(name, f"{name} door", does=[("enter", "open it", lambda name=name: run("opens({it})", it=name, says=f"Open the {name} door"))], below=[text(f"It {is_}")]) for name, is_ in (("red", "is shut"), ("blue", "sticks"))]\n@command\ndef doors():\n  """The doors"""\n  show_view("Doors")')
  h.sends("/doors"); h.rests(); assert "It is shut" in h.page and "It sticks" not in h.page, h.page
  h.press("blue door"); h.press("blue door"); h.rests(); assert "It sticks" in h.page and not h.of("run"), (h.page, h.said)
  h.key("enter"); ran = h.of("run")[-1]; assert ran["code"] == "opens('blue')" and h.key("esc") is None, ran
  one = h.begins("run", ran["code"], "@ada", ran["did"]); h.makes("call", name="say#", kind="say", by=one, words=["@people", "", "It is blue"]); h.ends(one); h.tells(last=2); h.rests(); assert h.page.index("Open the") < h.page.index("It is blue") and "everyone" not in h.page and h.finds("Open the blue door", 0, True) == "dim" and "opens(" not in h.page and "#" not in h.page, h.page

@law((WINDOW, 'x["row"] and x["row"] + (s.line["do"] == "run")', 'x["row"]'))
def program_once(hand):
  """A program that he sent stands once on the page while it runs, whichever comes first, its row or the word that it was received."""
  for first in (False, True):
    h = hand(); h.says("Good morning"); h.key("ctrl+y"); h.deaf = True; h.sends("make()"); key = next(one["key"] for kind, one, _ in h.did if kind == "send" and one["do"] == "run")
    h.row += 1; kept = ["told", {"kept": {"key": key, "row": h.row}}]
    if first: h.step(kept)
    h.begins("run", "make()", "@ada")
    if not first: h.step(kept)
    h.rests(3); assert h.page.count("make()") == 1, h.page

if __name__ == "__main__": prove()
