"""The settings of furb and of its kits: /config with a row for each value, the form of one that has parts, and /kits."""

def settings_():
  """Each setting as it is now, the one that he changed too. The folder of a kit stands here only where a file names it."""
  return [k for k in (given("settings", 20) or {}).get("keys") or me.settings if k["key"][-5:] != ".from" or k.get("file")]
UNITS = {"day": 86400, "hour": 3600, "minute": 60, "second": 1}
def lasts(n):
  """So many seconds in the largest unit that holds them whole. One minute stands as 60 seconds."""
  return next(many(int(n // of) if of > 1 else n, word_) for word_, of in UNITS.items() if of == 1 or n >= of and not n % of and n != 60)
def in_words(k, value):
  """A value as it stands in its row, with its unit. `words` of a setting names single values, and all others by a `*`."""
  if k["type"] == "secret": return "set" if value else "none"
  if isinstance(value, list): return ", ".join(told(v) for v in value) or "none"
  if isinstance(value, dict): return told(value) or "none"
  if type(value) is bool: said = "yes" if value else "no"
  elif value in (None, ""): said = "none"
  else: said = lasts(value) if k["type"] == "seconds" else size(value) if type(value) is int and value >= 10_000 and not value % 1000 else str(value)
  words_ = {} if value is None else k.get("words") or {}
  return re.sub(r"^1 (\w+)s\b", r"1 \1", words_.get(str(value).lower(), words_.get("*", "*")).replace("*", said))
def ended_(said, most):
  """A value cut to its row. A path or a model tells more by its end."""
  return short(said, most) if "/" not in said or ", " in said else tailed(said, most)
def undrafts(name): form.drafts = {k: v for k, v in form.drafts.items() if k != name}
def sets(k, value, place="", holds_=lambda: None):
  """Change a setting in the file that gives it now, or in his own. It shows at once, and as before when the daemon says no."""
  was, k["value"] = k["value"], k.get("default") if value is None else value
  def comes(got, why):
    if why: k["value"] = was; return notice(f"{k['key']}: {why}", "bad", 30, k["key"])
    is_past(k["key"])
    undrafts(k["key"]); me.did = me.now
    for one_ in (k, *settings_()):  # the settings can have come anew since he pressed
      if one_["key"] == k["key"]: one_.update(got or {"value": value})
    holds_()
  path = (k.get("file") or [""])[0]
  send("set", then=comes, name=k["key"], value=value, place=place or ("session" if view.id in path else "project" if "/.furb/furb.toml" in path and path.startswith(me.folder) else "person"))
def read_as(sort, said):
  """What he typed, as the type that it takes."""
  said = said.strip()
  if sort in ("number", "seconds"):
    units = r"s(?:ec(?:ond)?s?)?|m(?:in(?:ute)?s?)?|h(?:ours?)?|d(?:ays?)?" if sort == "seconds" else "k|m"
    if not (got := re.fullmatch(rf"(-?\d+(?:\.\d+)?)\s*({units})?", said.lower())): raise ValueError("it takes a time, as 30 seconds, 10 minutes or 2 hours" if sort == "seconds" else "it takes a number, as 20 or 250k")
    n = float(got[1]) * ({"k": 1000, "m": 1_000_000} if sort == "number" else {word_[0]: of for word_, of in UNITS.items()}).get((got[2] or " ")[0], 1)
    return int(n) if n == int(n) else n
  if sort == "yes or no": return said.lower() in ("yes", "true", "on")
  if sort == "secret" and said[:1] == "{": return json.loads(re.sub(r"(\w+)\s*=", r'"\1":', said))  # where it stands, as { env = "NAME" }
  if sort[:4] != "list" and sort != "table": return said
  if sort[:4] == "list" and said[:1] != "[": return [each.strip() for each in said.split(",") if each.strip()]
  try: return json.loads(said)
  except ValueError: raise ValueError("it takes a value as JSON writes it") from None
def type_of(value): return "yes or no" if type(value) is bool else "number" if type(value) in (int, float) else "list" if isinstance(value, list) else "table" if isinstance(value, dict) else "text"
def one_of(k):
  """The type of each value of a list."""
  return k["type"].removeprefix("list of ").removesuffix("s") if k["type"] != "list" else "text"
def drafted(k): return form.drafts.get(k["key"], k["value"])
def copied(value, f):
  """What f makes of a copy of a value."""
  now_ = json.loads(json.dumps(value))
  f(now_)
  return now_
def named_value(said):
  """What he adds to a table, as its name and its value."""
  name, _, value = (x.strip() for x in said.partition("="))
  if not name or not value: raise ValueError("write its name and its value, as opus = 300000")
  try: return name, json.loads(value)
  except ValueError: return name, value
def title_of(kit): return (me.kits.get(kit) or {}).get("title") or kit or "furb"
def room_of(names): return min(max(map(len, names), default=0) + 3, (within() - 4) * 5 // 8)  # how wide the names of a list stand, so that all values have one column
class Values(Sheet):
  """A list of names, each with its value in one column behind them. What he seeks stands under the heading of its group."""
  over, lines = True, 99
  def edits(self, those, n, sort, drops, takes, puts):
    """What the keys do with one value of a list or a table. puts changes them all, and stands on a row then."""
    many_ = isinstance(those, list) and len(those) > 1
    return [("enter", "open" if sort[:4] == "list" or sort[:5] == "table" else "change", takes), ("delete", drops, lambda: puts(lambda v: v.pop(n, None) if isinstance(v, dict) else v.pop(n), n and n - 1 if many_ else None)), *[("alt+up", "move up", lambda: puts(lambda v: v.insert(n - 1, v.pop(n)), n - 1))] * bool(many_ and n)]
  def found(self):
    made, words_ = [], self.sought.lower().split()
    for i in self.rows():
      if i.name and not all(w in i.find for w in words_): continue
      if made and not i.name and not made[-1].name: made.pop()
      made.append(i)
    return made[:-1] if made and not made[-1].name else made
  def asks_for(self, said, k, sort, value, then):
    """Ask for a value of that type: one of those that it can be, or a word of his."""
    those = [m["name"] + "/" * bool(e) + e for m in models() for e in ("", *m["efforts"])] if sort == "model" else sort.split(" or ") if " or " in sort else []
    if those: return self.asks(said, then, those=[(each, in_words({**k, "type": sort}, each)) for each in those], pick=nth(those, value))
    self.asks(said, lambda typed: then(read_as(sort, typed)), text="" if value is None or sort == "secret" else lasts(value) if sort == "seconds" else str(value), hidden=sort == "secret")
class Config(Values):
  title, hint, empty, tells = "Settings", "Search settings", "Loading the settings", 4
  def rows(self):
    kit_of = lambda k: k["key"].split(".")[1] if k["key"][:5] == "kits." else ""
    those = sorted((k for k in settings_() if not re.fullmatch(r"kits\.[^.]+\.on", k["key"])), key=lambda k: (kit_of(k) != "", title_of(kit_of(k)).lower()))  # /kits has what is on
    names, made, of = [self.called(k) for k in those], [], None
    wide = room_of(names)
    if me.wrong: made += [item("", ("These lines count as not there", "bold warn")), *[item(f"{file}:{line}", [(f"{homed(file)}:{line}", ""), (f"  {why}", "warn")], does=[("enter", "open it", lambda file=file, line=line: do("open", f"{file}:{line}"))]) for file, line, why in me.wrong]]
    for k, name in zip(those, names):
      if (kit := kit_of(k)) != of: of = kit; made.append(item("", [(f"{title_of(kit):<{wide + 2}}", "bold fills"), ("off" * bool(kit and not (me.kits.get(kit) or {}).get("on", True)), "faint")]))
      made += [item(key, [(f"{'  ' * deep}{short(said, wide - 1 - 2 * deep):<{wide - 2 * deep}}", "dim fills" if deep else "fills"), (ended_(value, within() - 5 - wide), look_), (more, "faint")], "", does, said=self.told(k), find=f"{k['key']} {name} {k['about']} {value}") for key, deep, said, value, look_, more, does in self.values(k, name)]
    return made
  def called(self, k): return k.get("title") or k["key"].rpartition(".")[2].replace("_", " ").capitalize()
  def told(self, k):
    file, wide = k.get("file"), within() - 6
    return column(text((short(k["about"], 3 * wide - 8), "dim"), left=2), None if self.field else text((f"{k['key']}   {k['type']}, by itself {in_words(k, k['default'])}", "faint"), (f"   {homed(file[0])}:{file[1]}" if file else "", "faint", f"file {file[0]}:{file[1]}" if file else ""), left=2, cut=True))
  def values(self, k, name):
    """The rows of a setting, each as its key, depth, name and value, how that looks, a word behind it and what the keys do: itself, and each value of a list or a table below it."""
    value, look_, back = drafted(k), "accent" if k.get("file") else "", [("delete", "as it was", lambda: sets(k, None))] * bool(k.get("file") or k["key"] in form.drafts)
    if k["type"][:4] != "list" and k["type"] != "table":
      turns = lambda by: sets(k, (those := k["type"].split(" or "))[(those.index(k["value"]) + by) % len(those)])
      return [(k["key"], 0, name, in_words(k, value), look_, "", [("enter", "change", lambda: self.changes(k, name)), *back, *[("left", "", lambda: turns(-1)), ("right", "", lambda: turns(1))] * (" or " in k["type"] and k["type"] != "yes or no" and value in k["type"].split(" or "))])]
    made = [(k["key"], 0, name, "not saved" if k["key"] in form.drafts else str(len(value)) if value else "none", "warn" if k["key"] in form.drafts else look_, "   add one", [("enter", "add one", lambda: self.adds(k, name)), *back])]
    for n, each in value.items() if isinstance(value, dict) else enumerate(value or []):
      made.append((f"{k['key']} {n}", 1, str(n + 1 if isinstance(value, list) else n), in_words({"type": type_of(each)}, each), look_, "", self.edits(value, n, type_of(each), "take it away", lambda n=n, each=each: self.takes_up(k, name, n, each), functools.partial(self.puts, k))))
    return made
  def puts(self, k, f, at=None):
    """Change one value of a list or a table, and stand on the row at then, or on the setting itself."""
    sets(k, copied(drafted(k), f), holds_=lambda: setattr(self, "at", k["key"] if at is None else f"{k['key']} {at}"))
  def changes(self, k, name):
    if k["type"] == "yes or no": sets(k, not k["value"])
    else: self.asks_for(name, k, k["type"], k["value"], lambda value: sets(k, value))
  def takes_up(self, k, name, n, value):
    if isinstance(value, (dict, list)): form.of, form.path = k["key"], [n]; return show_view("Form")
    self.asks_for(f"{name}, {n + 1 if isinstance(n, int) else n}", k, one_of(k) if isinstance(n, int) else type_of(value), value, lambda got: self.puts(k, lambda v: v.__setitem__(n, got), n))
  def adds(self, k, name):
    if k["type"] == "list of tables": form.of, form.path = k["key"], []; show_view("Form"); one("Form").adds()
    elif k["type"] == "table": self.asks(f"{name}: a name and its value, as opus = 300000", lambda said: self.puts(k, lambda v: v.__setitem__(*named_value(said)), named_value(said)[0]), text="")
    else: self.asks_for(f"{name}, one more", k, one_of(k), None, lambda got: self.puts(k, lambda v: v.append(got), len(k["value"] or [])))
@command
def config_(words_=""):
  """Change a setting, or see what each one is for."""
  show_view("Config", sought=words_)
key("f6")(config_)

form = state("form", of="", path=[], drafts={})  # the setting whose parts he sees, the way down into it, and each one that he changed and did not save
class Form(Values):
  """A setting that has parts in its parts, as a rule or an account: a row for each. What he did not save waits here."""
  hint = "Search its parts"
  def k(self): return next((k for k in settings_() if k["key"] == form.of), None)
  def whole(self): return form.drafts.get(form.of, (self.k() or {}).get("value"))
  def part(self, of=None):
    of = self.whole() if of is None else of
    try: return functools.reduce(lambda v, step: v[step], form.path, of)
    except (LookupError, TypeError): form.path = []; return of  # another window took it away
  def fields(self): return (self.k().get("fields") or {}) if len(form.path) == 1 and "tables" in self.k()["type"] else {}
  def head(self):
    self.title = "".join([(self.k() or {}).get("title", "Setting"), *(f" ▸ {int(step) + 1 if type(step) is int else step}" for step in form.path)])
    return super().head()
  def counts(self): return [("not saved yet", "warn")] * (form.of in form.drafts)
  def changes(self, f):
    """Change the part in view, in a copy of the whole that waits until he saves it."""
    form.drafts = {**form.drafts, form.of: copied(self.whole(), lambda now_: f(self.part(now_)))}
  def holds_at(self, n, value): self.changes(lambda v: v.__setitem__(n, value))
  def rows(self):
    if not self.k(): return []
    part_, fields, made = self.part(), self.fields(), []
    names_ = [*fields, *(n for n in part_ if n not in fields)] if isinstance(part_, dict) else [*range(len(part_))]
    called_ = [str(n + 1 if isinstance(n, int) else n) for n in names_]
    wide = room_of(called_)
    for n, name in zip(names_, called_):
      value = part_.get(n) if isinstance(part_, dict) else part_[n]
      sort = fields.get(n, {}).get("type") or (one_of(self.k()) if isinstance(part_, list) and not form.path else type_of(value))
      does = self.edits(part_, n, sort, "remove", lambda n=n, value=value, sort=sort: self.takes_up(n, value, sort), lambda f, at: (self.changes(f), setattr(self, "at", str(at))))
      made.append(item(str(n), [(f"{name:<{wide}}", "fills"), (ended_(in_words({"type": sort}, value), within() - 5 - wide), "" if value is not None else "faint")], "", does, said=fields.get(n, {}).get("about", "")))
    return made + [item("+", [("add one", "dim")], does=[("enter", "add", self.adds)])] * (not fields)
  def takes_up(self, n, value, sort):
    if sort[:5] == "table" or sort[:4] == "list":
      if value is None: self.holds_at(n, [] if sort[:4] == "list" else {})
      form.path, self.at, self.sought = [*form.path, n], "", ""
    elif sort == "yes or no": self.holds_at(n, not value)
    else: self.at = str(n); self.asks_for(str(n + 1 if isinstance(n, int) else n), {}, sort, value, lambda got: self.holds_at(n, got))
  def adds(self):
    self.at = "+"
    if isinstance(self.part(), dict): self.asks("Its name and its value, as opus = 300000", lambda said: self.holds_at(*named_value(said)), text="")
    elif one_of(self.k()) == "table" and not form.path: n = len(self.part()); self.changes(lambda v: v.append({})); form.path = [n]
    else: self.asks("One more", lambda said: self.changes(lambda v: v.append(read_as("text" if form.path else one_of(self.k()), said))), text="")
  def keys(self):
    those = super().keys()
    if not self.field: those = [("esc", "all" if self.sought else "back", self.ends) if each[0] == "esc" else each for each in those]
    if self.field or form.of not in form.drafts: return those
    return [*those[:1], ("ctrl+s", "save", lambda: sets(self.k(), self.whole())), ("ctrl+z", "as it was", lambda: (setattr(form, "path", []), undrafts(form.of))), *those[1:]]
  def ends(self):
    if self.sought: self.sought = ""
    elif form.path: self.at, form.path = str(form.path[-1]), form.path[:-1]
    else: show_view("Config", at=form.of)

loads = state("loads", last={})  # the last row of each kit that says how its agent.py was loaded, and why it was not
@on("row")
def _(t, r):
  failed = re.match(r"the kit (\S+) is off: (.*)", r.get("text") or "", re.S) if r["did"] == "said" else None
  name = failed[1] if failed else r["name"][4:] if r["did"] == "told" and r["name"][:4] == "kit " else ""
  if name and t is view.talk and r["row"] > loads.last.get(name, [0])[0]: loads.last = {**loads.last, name: [r["row"], failed[2].strip().split("\n")[-1] if failed else ""]}
@draws("broken")
def _(below):
  """Each kit that is on and failed, here or for the agent, with the reason."""
  return {name: why for name, why in [*((name, "It computed too long, so it is off in this window. /reload brings it back") for name in me.off), *((name, why) for name, (_, why) in loads.last.items()), *me.broken.items()] if why and (me.kits.get(name) or {}).get("on")}
class Kits(Values):
  """Each kit in the group of what it is now. One that he turns goes there at once, and he with it."""
  hint, on_ = "Search kits by name or by what they are for", 0
  def counts(self): return [(f"{self.on_} on", "dim")]
  def rows(self):
    those, failed = {k["key"].split(".")[1]: k for k in settings_() if re.fullmatch(r"kits\.[^.]+\.on", k["key"])}, show("broken")
    stands_ = {name: "off" if not (those[name]["value"] if name in those else me.kits[name]["on"]) else "failed" if name in failed else "on" for name in sorted({*those, *me.kits}, key=lambda name: title_of(name).lower())}
    self.on_ = [*stands_.values()].count("on")
    long_ = sorted(map(len, map(title_of, stands_))) or [0]
    wide = min(long_[-1 if me.width >= 90 else len(long_) * 3 // 4] + 3, (within() - 4) // 2)  # on a phone the few longest are cut, so that what each is for has its room
    made = [item("", ("From others", "dim")), *[item(f"/{name}", [(f"{name:<{wide}}", ""), (about, "dim")], does=[("enter", "open", f)], said=about) for name, about, f in some]] if (some := show("kits of others")) else []
    for group, head_ in (("failed", "These failed"), ("on", "On here"), ("off", "Off")):
      if group in stands_.values(): made.append(item("", (head_, "warn" if group == "failed" else "dim")))
      for name, now_ in stands_.items():
        if now_ != group: continue
        k = those.get(name) or {"key": f"kits.{name}.on", "type": "yes or no", "value": now_ != "off"}
        about = failed[name] if now_ == "failed" else (me.kits.get(name) or {}).get("about") or k.get("about", "")
        made.append(item(name, [(f"{short(title_of(name), wide - 1):<{wide}}", ""), (about, "warn" if now_ == "failed" else "faint" if now_ == "off" else "dim")], "",
          [("enter", "turn on" if now_ == "off" else "turn off", lambda k=k: sets(k, not k["value"])), ("ctrl+s", "its settings", lambda name=name: show_view("Config", sought=f"kits.{name}."))], said=about))
    return made
@command
def kits_(words_=""):
  """See what each kit is for, and turn it on or off."""
  show_view("Kits", sought=words_)
