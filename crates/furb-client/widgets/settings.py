def filed(): return (given("settings", 20) or {}).get("keys") or me.settings * me.filed
def settings_(on=False):
  """Each setting as it is now, with what he pressed until the daemon answered. The folder of a kit stands here only where a file names it."""
  pressed = {line["name"]: line["value"] for line in on_way("set") if holds_here(line.get("in"), line["place"])}
  those = [{**k, "value": k["default"] if (now_ := pressed.get(k["key"], k["value"])) is None else now_} for k in filed() if (k["key"][-3:] == ".on") == on and (k["key"][-5:] != ".from" or k.get("file")) and (k["key"] not in ("sidebar", "edge") or not me.parts)]  # an app has the side of its system
  return [sided(k) if k["key"] == "sidebar" else k for k in those]
def holds_here(id, place): return id == view.id or place == "person" and at_of(stands.get(id) or {}) == at_of(in_view())  # each machine has settings of its own
def sided(k): return {**k, "about": f"{k['about']}. Hidden, or in a narrow window, {keyed('ctrl+b')} shows it", "type": k["type"] + " or hidden", "value": "hidden" if me.notes.get("side") is False else k["value"], "of": k}  # that is a note of each person
UNITS = {"day": 86400, "hour": 3600, "minute": 60, "second": 1}
def lasts(n):
  """In the largest unit that holds them whole, but 60 seconds."""
  return next(many(int(n // of) if of > 1 else n, word_) for word_, of in UNITS.items() if of == 1 or n >= of and not n % of and n != 60)
def in_words(k, value):
  """A value as its row says it, with its unit. `words` of a setting names single values, all others by `*`."""
  if k["type"] == "secret": return "set" if value else "none"
  if isinstance(value, (list, dict)): return told(value) if value else "none"
  if type(value) is bool: said = "yes" if value else "no"
  elif value in (None, ""): said = "none"
  else: said = lasts(value) if k["type"] == "seconds" else size(value) if type(value) is int and value >= 10_000 and not value % 1000 else str(value)
  words_ = {} if value is None else k.get("words", {})
  return re.sub(r"^1 (\w+)s\b", r"1 \1", words_.get(str(value).lower(), words_.get("*", "*")).replace("*", said))
def whole_in(those, room): return letters(in_room(room - 1, ("names", *(some_of(those, n) for n in range(min(len(those), room), 0, -1))))["names"]) or some_of(those, 1) * bool(those)  # none cut
def ended_(said, most):
  """An address by its site, a path or a model by its last part."""
  if "/" not in said or ", " in said or "://" in said: return short(said, most)
  if (last := basename(said)) in THINKS: return ended_(said[:-len(last) - 1], most - len(last) - 1) + "/" + last
  return short(last, most) if measured(last) >= most and " " not in last else tailed(said, most)
def undrafts(name): form.drafts = {k: v for k, v in form.drafts.items() if k != name}
def sets(k, value, place="", holds_=lambda: None):
  """Change a setting in the file that gives it now, or in his own."""
  if k["key"] == "sidebar":
    note("side", value != "hidden"); opens("row side")
    if value == "hidden": return None
    k = k["of"]
  name = k["key"]; k["value"] = now_ = k.get("default") if value is None else value  # for one more press in this step
  id = view.id
  def comes(got, why):
    for one_ in filed() * (not why and holds_here(id, place)):
      if one_["key"] == name: one_.update(got or {"value": now_})
    if why: return notice(f"{name}: {why}", "bad", 30, name)
    is_past(name); undrafts(name); me.did = me.now
    holds_()
  path = (k.get("file") or (setting_(name.rpartition(".")[0] + ".from") or {}).get("file") or [""])[0]  # beside its kit
  place = place or ("session" if view.id in path else "private" if re.search(r"/projects/\w{12}/furb", path) else "project" if "/.furb/furb.toml" in path and path.startswith(me.folder) else "person")
  send("set", then=comes, name=name, value=value, place=place)
def read_as(sort, said):
  said = said.strip()
  if sort in ("number", "seconds"):
    units = r"s\w*|m(?:in\w*)?|h\w*|d\w*" if sort == "seconds" else "k|m"
    if not (got := re.fullmatch(rf"(-?\d+(?:\.\d+)?)\s*({units})?", said.lower())): raise ValueError("enter a time, such as 30 seconds or 2 hours" if sort == "seconds" else "enter a number, such as 20 or 250k")
    n = float(got[1]) * ({"k": 1000, "m": 10**6} if sort == "number" else {w[0]: of for w, of in UNITS.items()}).get((got[2] or " ")[0], 1)
    return int(n) if n == int(n) else n
  if sort == "secret" and said[:1] == "{": return json.loads(re.sub(r"(\w+)\s*=", r'"\1":', said))  # where it stands, as { env = "NAME" }
  return said
def one_of(k):
  return k["type"].removeprefix("list of ").removesuffix("s") if k["type"] != "list" else "text"
def is_list(sort): return sort == "table" or sort[:4] == "list"
def setting_(name): return next((k for k in settings_(name[-3:] == ".on") if k["key"] == name), None)
def facts_in(k): return f"{k['key']}   {k['type']}, default {in_words(k, k['default'])}"
def values_of(k): return [True, False] if k["type"] == "yes or no" else k["type"].split(" or ") if " or " in k["type"] and not is_list(k["type"]) else []
def ways_in(k, value, room):
  """Each value that a setting can take, the one of now with its own sign, where all of them have room."""
  made = [p for each in values_of(k) for p in (("   ", ""), (f"{icon('picked' if each == value else 'unpicked')[0]}{in_words(k, each)}", "bold accent" if each == value else "", f"sets {k['key']} {told(each)}"))][1:]
  return made if measured(made) <= room else []
def parts_in(k, value):
  """A table of a list in words: what it is about, what it says of it, then each other part by its name. No secret stands there."""
  fields = k.get("fields") or dict.fromkeys(value, {})
  those = [(name, told(value[name])) for name, of in fields.items() if value.get(name) not in ("", [], {}, None) and of.get("type") != "secret"]
  return [said if n < 2 else f"{name}: {said}" for n, (name, said) in enumerate(those)] or ["nothing yet"]
def drafted(k): return form.drafts.get(k["key"], k["value"])
def copied(value, f):
  now_ = json.loads(json.dumps(value))
  f(now_)
  return now_
def named_value(said):
  name, _, value = (x.strip() for x in said.partition("="))
  if not name or not value: raise ValueError("enter a name and a value, such as opus = 300000")
  try: return name, json.loads(value)
  except ValueError: return name, value
def placed(n): return str(n + 1 if type(n) is int else n)
def other(k, sort, value):
  """Of two, or None where there are more or none stands there yet. The sidebar has two sides, and hidden it comes back where it stood."""
  if "of" in k: sort, value = k["of"]["type"], [*{*k["of"]["type"].split(" or ")} - {k["of"]["value"]}][0] if value == "hidden" else value
  ways_ = sort.split(" or ")
  return None if len(ways_) != 2 or value is None else not value if sort == "yes or no" else ways_[value == ways_[0]]
def flips_to(k, sort, value):
  """What enter does to a value, so nobody presses blind. A long word would push other keys out of the foot."""
  got = other(k, sort, value); to = in_words({**k, "type": sort}, got)
  return ("turn off", "turn on")[got] if type(got) is bool else "change" if got is None else f"{'change ' * (len(to) < 14)}to {to}"
class Values(Sheet):
  lines = 99
  def room_of(self, names): return min(max(map(measured, names), default=0) + 3, (me.width - 4) * 5 // 8)  # all values have one column
  def found(self):
    parts, words_ = [], self.sought.lower().split()
    for i in self.rows():
      if not i.name or not parts: parts.append(([], []))
      if not i.name or all(w in i.find for w in words_): parts[-1][bool(i.name)].append(i)
    far = lambda i: not all(re.search(rf"\b{re.escape(w)}", i.called) for w in words_)  # its text alone speaks of what he types
    parts = [(head_, sorted(those, key=far)) for head_, those in parts if those]
    return [i for head_, those in sorted(parts, key=lambda part: far(part[1][0])) for i in head_ + those]
  def asks_for(self, said, k, sort, value, then):
    if (got := other(k, sort, value)) is not None: return then(got)
    those = [m["name"] + "/" * bool(e) + e for m in models() for e in ("", *m["efforts"])] if sort == "model" else values_of({"type": sort})
    if those: return self.asks(said, then, those=[(each, in_words({**k, "type": sort}, each)) for each in those], pick=nth(those, value))
    self.asks(said, lambda typed: then(read_as(sort, {w: v for v, w in k.get("words", {}).items()}.get(typed, typed))), text="" if value is None or sort == "secret" else lasts(value) if sort == "seconds" else str(value), hidden=sort == "secret")
USUAL = "model", "kits.theme.colors", "sidebar", "motion", "edge", "kits.providers.accounts", "kits.providers.fallback", "kits.questions.lead", "kits.store.looks"
class Config(Values):
  title, hint, empty, tells, deep = "Settings", "Search settings", "Loading the settings", property(lambda self: 3 + 2 * self.deep), False
  def rows(self):
    those = [k for k in settings_() if k["key"][-6:] != ".shown" or self.sought or k.get("file")]  # what each kit has comes with a search
    of_ = lambda k: k["key"].split(".")[1] if k["key"][:5] == "kits." else "Advanced"
    kit_ = lambda k: "General" if k["key"] in USUAL and (me.kits.get(of_(k)) or {}).get("on", True) else of_(k)  # of a kit that is off it says so
    name_ = lambda k: k.get("title") or k["key"].rpartition(".")[2].replace("_", " ").capitalize()
    those.sort(key=lambda k: (kit_(k) != "General", kit_(k) == "Advanced", title_of(kit_(k)).lower(), nth(USUAL, k["key"], 0)))
    made, of = [], None
    if me.wrong: made += [item("", ("These lines are ignored", "bold warn")), *[item(f"{file}:{line}", [(tailed(f"{homed(file)}:{line}", me.width // 2), ""), ("  ", ""), (why, "warn")], does=[("enter", "open it", lambda file=file, line=line: do("open", f"{file}:{line}"))], said=why) for file, line, why in me.wrong]]
    for k in those:
      if of == "General" != kit_(k): made.append(item("version", [("Version", "fills"), (me.build, "dim")], does=[("enter", "copy", lambda: copy(f"furb {me.build}"))], said=lambda: text(("The furb that runs here, by its number, its commit and its day", "dim"), left=2, inset=2)))
      if kit_(k) != of: of = kit_(k); made.append(item("", [(title_of(of), "bold dim fills"), ("off" * (not (me.kits.get(of) or {}).get("on", True)), "faint")]))
      name, room_ = (name_(k), me.width - 8) if is_slim() else (short(name_(k), me.width - 20), me.width - 12 - measured(name_(k)))
      value, waits_ = drafted(k), k["key"] in form.drafts
      those_ = [parts_in(k, v)[0] if isinstance(v, dict) else told(v) for v in value] if isinstance(value, list) else []
      said = "not saved" if waits_ else whole_in(those_, room_) or in_words(k, value)
      ways_ = values_of(k) and k["type"].split(" or ") or [k["type"]]
      app_ = {} if not me.parts else {"on": bool(value)} if ways_[0] == "yes" else {"picks": [[in_words(k, each), "", f"sets {k['key']} {each}"] for each in ways_], "picked": in_words(k, value)} if ways_[1:] else {"ways": [[ended_(said, room_), "", f"sheet {k['key']}"]]}
      says_ = f"{k['about']}\n{facts_in(k)}" if self.deep else k["about"].partition(". ")[0]
      made.append(item(k["key"], [(name, "fills"), (ended_(said, max(8, room_)) * (not app_), "warn" if waits_ else "dim")], "", [*self.does(k, name), ("tab", "details", lambda: setattr(self, "deep", not self.deep))], said=self.told(k), find=f"{k['key']} {name} {k['about']} {value}", about=says_, **app_))
      made[-1].ways = ways_in(k, value, me.width - 10 - measured([(name_(k), "")]))
    return made
  def drawn_item(self, i, lit):
    left, right = two_sides(i.left, i.right)
    if lit and not self.field and getattr(i, "ways", 0): right = i.ways
    return super().drawn_item(types.SimpleNamespace(**vars(i) | {"left": left, "right": right}), lit)
  def told(self, k):
    file = k.get("file")
    about_, most = k["about"], len(said_ := k["about"] if self.deep else fitted(k["about"], 3))
    return column(text((about_ if len(about_) <= most else about_[:about_.rfind(". ", 0, most) + 1] or said_, "dim"), left=2, inset=2), None if self.field or not self.deep else text((facts_in(k), "faint"), *[(f"   {homed(file[0])}:{file[1]}", "faint", f"file {file[0]}:{file[1]}")] if file else [], left=2, cut=True))
  def does(self, k, name):
    those = values_of(k)
    turns, many = lambda by: sets(k, those[(those.index(k["value"]) + by) % len(those)]), those[2:] and k["value"] in those
    return [("enter", "" if many and other(k, k["type"], k["value"]) is not None else flips_to(k, k["type"], k["value"]) if not is_list(k["type"]) else "open" if drafted(k) else "add one", lambda: self.changes(k, name)), *[("left right", "choose", lambda: turns(1))] * bool(many), *[("delete", "reset", lambda: sets(k, None))] * bool(k.get("file") or k["key"] in form.drafts), *[("left", "", lambda: turns(-1)), ("right", "", lambda: turns(1))] * (k["value"] in those[:-1] + those[1:])]
  def changes(self, k, name):
    if is_list(k["type"]):
      form.of, form.path = k["key"], []
      show_view("Form")
      if not drafted(k): one("Form").adds()
    else: self.asks_for(name, k, k["type"], k["value"], lambda value: sets(k, value))
@press("sets")
def _(to):
  name, _, value = to.partition(" ")
  k = setting_(name); sets(k, next((each for each in values_of(k) if told(each) == value), value))
@command
def config_(words_: "setting" = ""):
  """Change a setting, or see what each one does."""
  show_view("Config", sought=words_)
key("f6")(config_)

form = state("form", of="", path=[], drafts={})  # the list that he sees, the way down into it, and each one not saved
class Form(Values):
  """A list or a table, a row for each value. What has parts in its parts waits here until he saves it."""
  hint = "Search its parts"
  def k(self): return setting_(form.of)
  def whole(self): return form.drafts.get(form.of, (self.k() or {}).get("value"))
  def part(self, of=None):
    of = self.whole() if of is None else of
    try: return functools.reduce(lambda v, step: v[step], form.path, of)
    except (LookupError, TypeError): form.path = []; return of  # another window took it away
  def fields(self): return (self.k().get("fields") or {}) if len(form.path) == 1 and "tables" in self.k()["type"] else {}
  def head(self):
    self.title = "".join([(self.k() or {}).get("title", "Setting"), *(f" ▸ {placed(step)}" for step in form.path)])
    return super().head()
  def counts(self): return [("not saved yet", "warn")] * (form.of in form.drafts)
  def changes(self, f):
    k, value = self.k(), copied(self.whole(), lambda now_: f(self.part(now_)))
    if form.path or form.of in form.drafts or "tables" in k["type"]: form.drafts = {**form.drafts, form.of: value}
    else: sets(k, value)
  def does(self, those, n, sort, value):
    def puts(f, at): self.changes(f); self.at = str(at)
    many_ = isinstance(those, list) and len(those) > 1
    return [("enter", "open" if is_list(sort) else flips_to({}, sort, value), lambda: self.takes_up(n, value, sort)), ("delete", "remove", lambda: puts(lambda v: v.pop(n, None) if isinstance(v, dict) else v.pop(n), n and n - 1 if many_ else None)), *[("alt+up", "move up", lambda: puts(lambda v: v.insert(n - 1, v.pop(n)), n - 1))] * bool(many_ and n)]
  def holds_at(self, n, value): self.changes(lambda v: v.__setitem__(n, value))
  def rows(self):
    if not self.k(): return []
    part_, fields, made = self.part(), self.fields(), []
    those = {**dict.fromkeys(fields), **part_} if isinstance(part_, dict) else dict(enumerate(part_))
    called_ = [*map(placed, those)]
    wide = self.room_of(called_)
    for name, (n, value) in zip(called_, those.items()):
      sort = fields.get(n, {}).get("type") or (one_of(self.k()) if isinstance(part_, list) and not form.path else {bool: "yes or no", int: "number", float: "number", list: "list", dict: "table"}.get(type(value), "text"))
      first, *rest = parts_in(self.k(), value) if isinstance(value, dict) and not form.path else [in_words({"type": sort}, value)]
      made.append(item(str(n), [cell(name, wide, "fills"), (ended_(first, me.width - 6 - wide), "" if value is not None else "faint"), ("   " * bool(rest) + ", ".join(rest), "faint")], "", self.does(part_, n, sort, value), said=fields.get(n, {}).get("about", "") or ", ".join(rest)))
    return made + [item("+", [("add one", "dim")], does=[("enter", "add", self.adds)])] * (not fields)
  def takes_up(self, n, value, sort):
    if is_list(sort):
      if value is None: self.holds_at(n, [] if sort[:4] == "list" else {})
      form.path, self.at, self.sought = [*form.path, n], "", ""
    else: self.at = str(n); self.asks_for(placed(n), {}, sort, value, lambda got: self.holds_at(n, got))
  def adds(self):
    self.at = "+"
    if isinstance(self.part(), dict): self.asks("A name and a value, such as opus = 300000", lambda said: self.holds_at(*named_value(said)), text="")
    elif one_of(self.k()) == "table" and not form.path: n = len(self.part()); self.changes(lambda v: v.append({})); form.path = [n]
    else: self.asks_for("One more", {}, "text" if form.path else one_of(self.k()), None, lambda got: self.changes(lambda v: v.append(got)))
  def closing(self, _): return super().closing("back")
  def keys(self):
    those = super().keys()
    if self.field or form.of not in form.drafts: return those
    return [*those[:1], ("ctrl+s", "save", lambda: sets(self.k(), self.whole())), ("ctrl+z", "reset", lambda: (setattr(form, "path", []), undrafts(form.of))), *those[1:]]
  def ends(self):
    if form.path: self.at, self.sought, form.path = str(form.path[-1]), "", form.path[:-1]
    else: show_view("Config", at=form.of, sought=one("Config").sought)

loads = state("loads", last={})  # by kit the last row on how its agent.py was loaded, or why not
@on("row")
def _(t, r):
  failed = re.match(r"the kit (\S+) is off: (.*)", r.get("text") or "", re.S) if r["did"] == "said" else None
  name = failed[1] if failed else r["name"][4:] if r["did"] == "told" and r["name"][:4] == "kit " else ""
  if name and t is view.talk and r["row"] > loads.last.get(name, [0])[0]: loads.last = {**loads.last, name: [r["row"], failed[2].strip().split("\n")[-1] if failed else ""]}
@draws("broken")
def _(below):
  return {name: why for name, why in [*((name, "It took too long, so it's off in this window. /update turns it on again") for name in me.off), *((name, why) for name, (_, why) in loads.last.items()), *me.broken.items()] if why and (me.kits.get(name) or {}).get("on")}
class Kits(Values):
  hint, tells, on_, more_ = "Search kits", 3, 0, 0
  def counts(self): return [(f"{self.on_} on", "dim"), (f"   {self.more_} to install" * (0 < self.more_ and self.free > 20), "faint")]
  def rows(self):
    those, failed, far = {name: {"key": f"kits.{name}.on", "value": kit["on"]} for name, kit in me.kits.items()} | {k["key"].split(".")[1]: k for k in settings_(True)}, show("broken"), show("strangers") or ()
    stands_ = {name: "off" if not those[name]["value"] else "failed" if name in failed else "on" for name in sorted(those, key=lambda name: (name in far, title_of(name).lower()))}
    self.on_, made = [*stands_.values()].count("on"), []
    wide = 32 if me.parts else 20
    for group in ("failed", "on", "off"):
      if group in stands_.values(): made.append(item("", (group.capitalize(), "warn" if group == "failed" else "dim")))
      for name, now_ in stands_.items():
        if now_ != group: continue
        k = those[name]
        about = failed[name] if now_ == "failed" else (me.kits.get(name) or {}).get("about") or k.get("about", "")
        right, does, from_ = show("kit", self, name) or ("", [], None)
        made.append(self.kit_row(name, title_of(name), about, wide, "warn" if now_ == "failed" else "faint" if now_ == "off" else "dim",
          right, [("enter", "turn on" if now_ == "off" else "turn off", lambda k=k: sets(k, not k["value"])), ("ctrl+s", "its settings", lambda name=name: show_view("Config", sought=f"kits.{name}.")), *does], from_))
    others = show("kits of others", self, wide) or []
    self.more_ = sum(bool(i.name and i.does) for i in others)
    return made + others
  def kit_row(self, name, title, about, wide, look_, right, does, from_=None):
    """A row. Its first sentence says what a kit is for. from_: a node below while he stands there."""
    return item(name, [cell(short(title, wide - 1), wide), (re.split(r"(?<=[^\s.]{2}[.!?]) (?=[^a-z])", about)[0].removesuffix("."), look_)], right, does, find=about, said=(lambda: column(text((fitted(about, 2), "dim"), left=2, inset=2), from_() if callable(from_) else from_)) if from_ else about)
@command
def kits_(words_=""):
  """See what each kit does, and turn it on or off."""
  show_view("Kits", sought=words_)
