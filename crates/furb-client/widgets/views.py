"""views: what stands beside the talk and in its place: the sessions, the model, what fills the context, the settings, the kits, the help, and the list of all that he can do."""

def reads_on(name): return (i := next((i for i in holder().seen or () if i.name == name), None)) and holder().reads and i.below
@press("sheet", tip=lambda name: "click to read it" if reads_on(name) else "click for what enter does there")
def _(name):
  """A press on a row of a list does what enter does there, or opens alone what there is to read before."""
  v = holder()
  if any(name != other and me.now - since_ < STOOD for other, (_, since_) in (v.places or {}).items()): return notice("a row has just moved: press again", "warn", 5)  # it was meant for what stood there before
  v.at, v.field = name, None
  if (i := v.here()) and i.name == name and i.does and not (v.reads and i.below): i.does[0][2]()
press("field", tip="click to choose it")(lambda n: holder().takes(int(n)))

# The sessions.

def renames(s):
  show_view("Sessions", at=s["id"])
  one("Sessions").asks(f"A new name for {called(s)}", lambda said: said.strip() and send("name", s["id"], name=said.strip()), text=s.get("name", ""))
def named_all(those): return called(those[0]) if len(those) == 1 else f"these {len(those)}"
def removes(those):
  show_view("Sessions", at=those[0]["id"])
  one("Sessions").asks(f"Remove {named_all(those)}, with all that was said there? Its files go to the trash", lambda _: [send("remove", s["id"]) for s in those])
def pins_(those):
  """Keep sessions at the top of their list, or let them go from there."""
  ids, pins = [s["id"] for s in those], me.notes.get("pins") or []
  note("pins", [id for id in pins if id not in ids] + ids * (ids[0] not in pins))
def groups_(those, name=None):
  """Put sessions under a name of his own, or with no name back under their projects."""
  had = me.notes.get("groups") or {}
  if name is not None: return note("groups", {**{k: v for k, v in had.items() if k not in [s["id"] for s in those]}, **({s["id"]: name.strip() for s in those} if name.strip() else {})})
  show_view("Sessions", at=those[0]["id"])
  one("Sessions").asks(f"A group for {named_all(those)}, or no name for none" + (f". So far: {', '.join(dict.fromkeys(had.values()))}" if had else ""), lambda said: groups_(those, said), text=had.get(those[0]["id"], ""))
def acts_on(s, chosen=()):
  """What he can do with a session or with all those that he chose, in its row and by the right button."""
  those = [*chosen] or [s]
  open_, some = [one_ for one_ in those if one_["does"] != "ended"], f" {len(those)}" * (len(those) > 1)
  held_ = s["does"] == "paused"
  return [("enter", "open", lambda: (setattr(keys, "on", ""), goes_to(s["id"]))), *[("ctrl+r", "rename", lambda: renames(s))] * (not some),
    *[("ctrl+k", ("go on" if held_ else "pause") + some, lambda: [run("resume()" if held_ else "pause()", one_["id"]) for one_ in open_]), ("ctrl+e", "archive" + some, lambda: [send("end", one_["id"]) for one_ in open_])] * bool(open_),
    ("ctrl+t", ("unpin" if s["id"] in (me.notes.get("pins") or []) else "pin") + some, lambda: pins_(those)), ("ctrl+g", "group" + some, lambda: groups_(those)), ("ctrl+x", "remove" + some, lambda: removes(those))]
@menu("goes", "near")
def _(name):
  s = next(s for s in stands.values() if name in (s["id"], s["name"]))
  return [*[(what, f) for _, what, f in acts_on(s)], ("new session there", lambda: begins_in(top_of(s)))]
@menu("project")
def _(key_):
  """A project in the side, by its name: what he does there with all of its sessions at once."""
  heads = places().get(key_) or []
  those = [one_ for s in heads for one_ in (s, *(k for k, _ in below_of(s)))]
  held_ = all(s["does"] == "paused" for s in those)
  return heads and [(project_name(heads[0]) if key_ == heads[0]["project"] else key_, None), ("new session there", lambda: begins_in(top_of(heads[0]))),
    ("go on with all" if held_ else "pause all", lambda: [run("resume()" if held_ else "pause()", s["id"]) for s in those if held_ or s["does"] != "paused"]), ("open" if key_ in (me.notes.get("shut") or []) else "fold", lambda: turns("shut", key_))]
def top_of(s): return str(s.get("top") or s["folder"])
def every_session():
  """Those of all projects, the archived too."""
  those = {s["id"]: s for s in given("sessions", 20, folder=None, ended=True) or []}
  return [*(those | {k: {**those.get(k, {}), **s} for k, s in stands.items()}).values()]
class Sessions(Sheet):
  over, hint, empty, chosen = True, "Search sessions", "No other session yet", ()
  def counts(self): return counted([s for s, _ in near()])
  def rows(self):
    """By his groups and by project, this one first. In each those that he pinned come first, then those that ask, then those that work."""
    all_, places, made = every_session(), {}, []
    own, groups = stands.get(view.id, {}).get("project"), me.notes.get("groups") or {}
    chosen = [s for s in all_ if s["id"] in self.chosen]
    for s in all_: places.setdefault((2, "Archived") if s["does"] == "ended" else (0, groups[s["id"]]) if s["id"] in groups else (1, s["project"]), []).append(s)
    for (sort, title), some in sorted(places.items(), key=lambda p: (p[0][0] == 2, p[0] != (1, own), p[0][0], -max(s["last"] for s in p[1]))):
      top = top_of(some[0])
      made.append(item("", [(title, "bold")] if sort != 1 else [(top.rpartition("/")[2] or "/", "bold"), (f"  {homed(top)}", "faint")], ("new session", "accent", f"begins {top}") if sort == 1 else ""))
      made += [self.row(s, sort != 1, chosen) for s in sorted(some, key=ranked)]
    return made + self.elsewhere()
  def elsewhere(self):
    """Those of his other machines, which a kit knows. One that sleeps says so."""
    made = []
    for one_ in show("elsewhere"):
      made.append(item("", [(one_["machine"], "bold"), (f"  {one_['why']}" * bool(one_.get("why")), "warn")]))
      made += [item(f"{one_['machine']} {s['id']}", [sign(s), (called(s), ""), (f"  {s['folder']}", "faint")], (since(s), "dim"), [("enter", "open", lambda s=s, one_=one_: do("becomes", ["furb", "--at", one_["machine"], s["id"]]))]) for s in one_["sessions"]]
    return made
  def row(self, s, away_, chosen):
    said, top = " ".join((s.get("said") or {}).get("text", "").split()), top_of(s)
    words_ = self.words(s)
    place_ = [top.rpartition("/")[2]] * away_ + [s["folder"].rstrip("/").rpartition("/")[2]] * (s["folder"] != top)
    return item(s["id"], [icon("ticked") if s in chosen else sign(s), (called(s), "bold" if s["id"] == view.id else ""), *[(" ", ""), icon("pinned")] * (s["id"] in (me.notes.get("pins") or [])), (f"  of {called(stands[s['by']])}" if s["by"] in stands else "", "faint"), ("  " + "/".join(place_) if place_ else "", "faint"), *show("session", s), (f"  {unmarked(words_)}", "dim")],
      [(f"{size(s['used'])}  " if s.get("used") else "", "faint"), (since(s), "warn" if since(s)[:5] == "quiet" else "dim")],
      [*acts_on(s, chosen), ("tab", "choose", lambda: self.chooses(s["id"])), ("ctrl+n", "new session there", lambda: begins_in(top))], lambda: self.told(s), find=f"{s.get('first', '')} {said} {s['folder']} {s['does']}")
  def words(self, s):
    """What its row says of it: what it does now, else its first words, or its last ones where the first are its name."""
    return doing(s) or (s.get("first", "") if s.get("name") else "") or " ".join((s.get("said") or {}).get("text", "").split())
  def told(self, s):
    """What its row does not say yet: its first words, the last ones, who began it, and where it works on which model."""
    who = called(stands[s["by"]]) if s["by"] in stands else "you" if s["by"] == me.who else s["by"]
    said, seen = s.get("said") or {}, [self.words(s), *[s.get("first", "")] * (not s.get("name"))]
    more_ = [w for w in dict.fromkeys(" ".join(w.split()) for w in (s.get("first", ""), said.get("text", ""))) if w and w not in map(lambda w: " ".join(w.split()), seen)]
    return [*[text((f"“{unmarked(w)}”", "dim"), cut=True) for w in more_], text((f"{who} began it {clock(s['born'])}" + f"   {homed(s['folder'])}" * (s["folder"] != s.get("top")) + f"   {s['model']}" + f"   ${s['cost']:,.2f}" * bool(s.get("cost")), "faint"), cut=True)]
  def chooses(self, id):
    """One more of those for which the next key counts, or one less."""
    self.chosen = [k for k in self.chosen if k != id] + [id] * (id not in self.chosen)
    self.at = id; self.moves(1)
  def ends(self):
    if self.chosen: self.chosen = ()
    else: super().ends()
@command
def sessions_(words_=""):
  """Search your sessions: open one, or give it another name."""
  show_view("Sessions", sought=words_)
@command
def new_(name=""):
  """Begin a new session in this folder. The one that you leave stays as it is."""
  begins(name)
key("ctrl+n")(lambda: begins())
@command
def pin_():
  """Keep this session at the top of its list, or let it go from there."""
  pins_([view.talk.state])
@command
def group_(name=""):
  """Put this session into a group, by its name. With no name it leaves its group."""
  groups_([view.talk.state], name)

# Where a new session works.

def fresh(): return bool(view.id and view.talk.come and (view.talk.whole or hides()) and not page())  # what furb or a kit told the agent alone is no row there
def begins_in(folder):
  """Begin a session in another folder. One in view that has no word yet makes place for it, and his draft comes along."""
  keys.on = ""
  was, said = (view.id, whole()) if fresh() and not cleared() else ("", "")
  begins(folder=folder, then=lambda: was and (fills(said), send("remove", was)))
press("begins", tip="click to begin a session there")(begins_in)
class Projects(Sheet):
  title, over, hint, empty = "Begin in", True, "Type to find, or the path of a folder", "No folder has a session yet. Type the path of one"
  def rows(self):
    tops = {}
    for s in every_session(): tops.setdefault(top_of(s), []).append(s["last"])
    made = [item(top, [(top.rpartition("/")[2] or "/", "bold" if top == me.folder else ""), (f"  {homed(top)}", "faint")], (f"{many(len(those), 'session')}  {clock(max(those))}", "faint"), [("enter", "begin there", lambda top=top: begins_in(top))]) for top, those in sorted(tops.items(), key=lambda t: -max(t[1]))]
    typed_ = given("paths", word=self.sought, folders=True) or [] if self.sought[:1] in ("/", "~", ".") and self.sought else []
    return made + [item(path, path, ("folder", "faint"), [("enter", "begin there", lambda path=path: begins_in(path.replace("~", me.home, 1)))], find=self.sought) for path in typed_]
@draws("place")
def _(below):
  """Where a session with no word yet works and with what, in the row of the input. Each is a press away from another one. In a narrow window its name stands in the first row alone."""
  if not fresh(): return []
  on_ = sum(bool(k["on"]) for k in me.kits.values())
  those = [("this machine", "sessions")] * bool(show("elsewhere")) + [(top_of(view.talk.state).rpartition("/")[2] or "/", "projects"), *[(view.talk.name, "sessions")] * (me.width > 90), (many(on_, "kit"), "kits")]
  return [one_ for word_, name in those for one_ in (("  ", ""), (word_, "", f"view {name}"), (" ▾", "faint", f"view {name}"))]

# What he sent before.

class History(Sheet):
  title, empty, over, hint = "Messages", "You sent nothing in this project yet", True, "Search what you sent in this project"
  def found(self):
    """What he sent that holds each word of the search, the newest first: the line that has most of them, how many lines more, and from which session it is."""
    words_, seen_, made = self.sought.lower().split(), set(), []
    for p in given("sent", 20, most=500) or []:
      said = p["text"].removeprefix("/run ") if draft.python else p["text"]
      if said in seen_ or draft.python and said == p["text"] or any(w not in said.lower() for w in words_): continue
      seen_.add(said)
      lines = [" ".join(line.split()) for line in said.splitlines() if line.strip()] or [""]
      line = max(lines, key=lambda one_: sum(w in one_.lower() for w in words_))
      if (at := min((n for w in words_ if (n := line.lower().find(w)) >= 0), default=0)) > 40: line = "…" + line[at - 20:]
      of_ = stands.get(p.get("in", ""))
      right = [(many(len(lines) - 1, "line") + " more", "faint")] * (len(lines) > 1) + ([(f"   {short(called(of_), 20)}", "dim")] if of_ and of_["id"] != view.id else [])
      lit = {n for w in words_ for m in re.finditer(re.escape(w), line.lower()) for n in range(*m.span())}
      made.append(item(str(p["at"]), lettered(line[:300], lit, "", ""), right, [("enter", "put it in", lambda said=p["text"]: brings(said))], said=" ".join(lines) if len(lines) > 1 else ""))
    return made
def brings(said):
  """Put what he sent into the input. esc brings his draft back."""
  keys.on = ""
  if said.startswith("/run ") != bool(draft.python): switch()
  said, draft.held = said.removeprefix("/run "), whole()
  fills(said)
  draft.back = 1
@command
def history_(words_=""):
  """Search what you sent, in this project, and put it into the input."""
  show_view("History", sought=words_)
@key("ctrl+r")
def _():
  """It begins with what he wrote, when something that he sent holds that."""
  said = " ".join((draft.held if draft.back else draft.text).lower().split())
  history_(said if said and any(all(w in p["text"].lower() for w in said.split()) for p in given("sent", 20, most=500) or []) else "")

# The model.

def model_now(named=None):
  """The model of the session, and how much it thinks. The name of a model can hold a slash itself."""
  whole_ = view.talk.state.get("model", "") if named is None else named
  name = max((m["name"] for m in given("models", 60) or [] if whole_ == m["name"] or whole_.startswith(m["name"] + "/")), key=len, default=whole_)
  return name, whole_[len(name) + 1:]
def known_now():
  """All that is known of the model of the session. It is asked for at each key, and with the key of a service there are hundreds of models: so one way through the list, and no other place seeks in it."""
  name, _ = model_now()
  return next((m for m in given("models", 60) or [] if m["name"] == name), {})
def takes_model(name, level="", those=(), new=False):
  """The next reply takes it, and one that has said nothing yet begins anew with it. After one that failed the agent goes on with it at once. those are other sessions that take it in place of this one.
  New sessions take it too when he says so by new, or while he has set none for them: else each of them, and each agent, begins with one that he never chose."""
  whole_, k = name + f"/{level}" * bool(level), next((k for k in me.settings if k["key"] == "model"), {"key": "model", "value": None})
  if new or k["value"] == "" and model_now(whole_)[0] in [m["name"] for m in given("models", 60) or [] if not m.get("why")]: sets(k, whole_, "person", lambda: notice(f"New sessions and agents take {whole_} too. /config changes that"))
  for id in those or [view.id]: run("me.model = {name}", id, says=f"/model {whole_}", name=whole_)
  keys.on = ""
  if those: return notice(f"{many(len(those), 'session')} now {'asks' if len(those) == 1 else 'ask'} {name}")
  last = next((a for a in reversed(view.talk.log) if isinstance(a, Act) and a.kind == "reply"), None)
  if not last or not last.error or last.code or stopped(last) or last.end is None: return
  if (q := asked_here()) and q.talk.id == view.id: answers(q, "Go on")
  else: send("say", text="Go on")
class Model(Sheet):
  """The models by who serves them, the one in use first, with how much the lit one can think as buttons at the end of its row."""
  title, empty, over, hint, levels = "Change the model", "Looking which models there are", True, "Type to filter", {}
  those = ()  # the sessions for which he chooses, or none for the one in view
  def level(self, m, now=None):
    now_, level = now or model_now()
    return self.levels.get(m["name"], level if m["name"] == now_ or level in m["efforts"] else "")
  def steps(self, m, by):
    those = ["", *m["efforts"]]
    self.levels = {**self.levels, m["name"]: those[max(0, min(those.index(self.level(m)) + by, len(those) - 1))]}
  def type(self, name, said):
    was = self.sought
    super().type(name, said)
    if self.sought != was: self.at = ""
  def found(self):
    those, now, parts = given("models", 60) or [], model_now(), re.split(r"[/\s]+", self.sought.lower().strip("/ "))
    those = [*those, *({**a, "efforts": [], "window": 0} for a in me.accounts if a.get("why") and a["name"] not in {m.get("by") for m in those})]  # an account with which nobody can sign in yet names no model
    if those and now[0] and now[0] not in [m["name"] for m in those]: those.append({"name": now[0], "kit": "", "efforts": [], "window": 0})  # one that he wrote by hand
    of_ = lambda m: "More models" if m.get("why") else (m["name"].split("/")[0] if "/" in m["name"] else m["kit"] or "yours").capitalize()
    if self.sought.strip():
      seek = re.compile(".*?".join(map(re.escape, parts)))
      those = sorted((m for m in those if seek.search(f"{m['name']} {m.get('version') or ''}".lower())), key=lambda m: (not m["name"].lower().startswith(parts[0]), not m["name"].lower().rpartition("/")[2].startswith(parts[-1]), len(m["name"])))
    else:
      those.sort(key=lambda m: m["name"] != now[0])
      heads = [*dict.fromkeys(map(of_, those))]
      those.sort(key=lambda m: (bool(m.get("why")), heads.index(of_(m)), m["name"] != now[0], m["name"].count("/")))
    room_, made, group = me.width - 2 * edge() - 4, [], None
    at = self.at if self.at in [m["name"] for m in those] else those[0]["name"] if those else ""
    broad = min(max([n for m in those if (n := len(m["name"])) <= (24 if room_ < 86 else 44)] or [22]) + 2, room_ * 12 // 20)
    for m in those:
      if not self.sought.strip() and of_(m) != group: group = of_(m); made.append(item("", (group, "dim")))
      lit, name = m["name"] == at, m["name"].removeprefix(f"{(group or '').lower()}/")
      bar_ = self.bar(m, lit, now, room_ - len(name) - 2)
      wide = broad if len(name) + 2 <= broad else min(len(name) + 2, room_ - measured(bar_) - 2)
      told_ = about_model(m, now[0])
      now_, left_ = "current  " * (m["name"] == now[0]), room_ - wide - measured(bar_) - 2
      beside = "  current" * bool(now_ and left_ <= 8 and len(name) + 11 <= wide)  # the levels took the place where it stands else
      name_ = lettered(tailed(name, wide - 2), self.sought.strip(), "", "")
      made.append(item(m["name"], [*name_, (beside, "accent"), (" " * (wide - measured(name_) - len(beside)), ""), (now_ * (left_ > 8), "accent"), (short(told_, max(1, left_ - len(now_))) * (left_ > 15), "" if lit else "dim")], bar_, self.does(m, now), said=told_))
    return made
  def bar(self, m, lit, now, room_):
    """How much a model can think: each level a button while it is lit, else the one that it has."""
    if m.get("why") or not m["efforts"]: return []
    has = self.level(m, now)
    if not lit: return [("  " + (has or "default" * (m["name"] in self.levels) or "effort"), "dim", f"level {m['name']} {has or 'default'}")]
    pad = " " * (me.width >= 80)
    those = whole_ = [(f"{pad}{one_} ", "bold tab" if one_ == (has or "default") else "", f"level {m['name']} {one_}") for one_ in ("default", *m["efforts"])]
    while len(those) > 3 and measured(those) + 4 * (those != whole_) > room_:  # those near the lit one stay
      those = those[:-1] if 2 * next((k for k, one_ in enumerate(those) if one_[1]), 0) < len(those) else those[1:]
    return [("… ", "faint")] * (those[0] != whole_[0]) + those + [("… ", "faint")] * (those[-1] != whole_[-1])
  def does(self, m, now=None):
    if m.get("why"): return [("enter", f"run {to[0]}" if (to := READY.search(m["why"])) else "say why", lambda: self.readies(m))]
    whole_ = "/".join(filter(None, (m["name"], self.level(m, now))))
    return [("enter", f"use {short(whole_, 30)}", lambda: takes_model(m["name"], self.level(m), self.those)), *[("left right", "effort", lambda: self.steps(m, 1)), ("left", "", lambda: self.steps(m, -1)), ("right", "", lambda: self.steps(m, 1))] * bool(m["efforts"]),
      ("ctrl+s", "and for new sessions", lambda: takes_model(m["name"], self.level(m), self.those, True))]
  def readies(self, m):
    """What makes a model ready stands as a command in the reason why it is not."""
    if to := READY.search(m["why"]): keys.on = ""; order(to[0])
    else: notice(f"{m['name']}: {m['why']}", "warn", 30)
@press("level", tip="click for so much effort")
def _(to):
  v, (name, _, level_) = one("Model"), to.rpartition(" ")
  v.at, v.levels = name, {**v.levels, name: level_ * (level_ != "default")}
READY = re.compile(r"/[a-z_]+( [\w-]+)*")
def about_model(m, now_=""):
  """What a list says of a model: which one a short name means now and what it holds, or what it needs first."""
  if m.get("why"): return f"not ready: {m['why']}"
  by_ = m.get("by") or m["kit"]
  return ", ".join(filter(None, (m.get("version") or f"by {by_}" * bool(by_ and by_ not in m["name"].split("/")), f"{size(m['window'])} context" if m.get("window") else "")))
@press("model", tip="click to take this one")
def _(rest_): takes_model(*rest_.split(" "), those=one("Model").those if keys.on == "Model" else ())
@command
def model_(name: "model" = ""):
  """Change the model, and how much it thinks."""
  takes_model(name) if name else show_view("Model")
key("f2")(model_)

# What came while he was away.

away = types.SimpleNamespace(rows=[], asked=False)
@on("goes")
def leaves_it(*_):
  """He looks elsewhere, or closes this window: what each session had cost until now tells later how much it did meanwhile."""
  note("left", {"at": me.now, "cost": {s["id"]: s.get("cost", 0) for s in stands.values()}})
def comes_back():
  """What ended meanwhile, the largest work first."""
  if not (had := me.notes.get("left")): return
  size_ = lambda s: (s.get("cost", 0) - had["cost"].get(s["id"], 0), s["last"] - max(s["born"], had["at"]))
  those = [s for s in stands.values() if s["does"] in ("rests", "ended") and s.get("first") and s["since"] > had["at"]]
  away.rows = sorted(those, key=size_, reverse=True) if any(s["id"] != view.id for s in those) else []
on("focused")(lambda here_: comes_back() if here_ else leaves_it())
@on("view")
def _(id):
  if not away.asked: away.asked = True; comes_back()
class Returned(View):
  """What ended while he was away stands over the input until he sends something or presses esc."""
  def stands(self): return bool(away.rows)
  def draw(self):
    fit = max(3, me.height // 6)
    row_ = lambda s: text((called(s), ""), (f"  {short(unmarked((s.get('said') or {}).get('text', '')), 120)}", "dim"), lead=icon("done"), right=(f"  {clock(s['since'])}", "faint"), cut=True, on=f"goes {s['id']}")
    return column(plate(column(text(("While you were away", "bold"), (f"  {many(len(away.rows), 'session')} ended", "dim"), right=("esc", "faint", "key esc")), *[row_(s) for s in away.rows[:fit]], text((f"{len(away.rows) - fit} more", "dim"), on="view sessions") if len(away.rows) > fit else None), "quiet", edge="bar", style="dim"), "")

# All that he can do.

HELP = """Write
enter|Send, or answer the question above
shift+enter|Begin a new line
up|What you sent before, or back to a message that still waits
right|Take the line in grey
tab|Take the name that is lit
ctrl+y|Write Python in place of words
ctrl+s|Put the draft away, and bring it back
ctrl+g|Write the draft in your editor
/|Give a command
@|Name a file or a session
$|Name a skill
Look back
pageup|Half a screen up
end|Go to the newest row
ctrl+f|Find in this session
ctrl+r|Find what you sent before
Go
ctrl+p|Find all that you can do
esc|Close what is open, or go back to the session before
alt+left|Back to what you saw before, as by the side button of a mouse
alt+right|Forward again, with what you had open there
ctrl+n|Begin a session beside this one
ctrl+b|Show or hide what stands beside the talk
Steer the work
esc esc|Stop all that runs here
ctrl+z|Hold the agent, and let it go on
ctrl+c|Refuse the question, let the draft go, or close this window at the second press
f2|Choose the model
f4|See what fills the context
f6|Change the settings
f7|Take the newest furb
ctrl+d|Close this window. What runs goes on"""
def begins_command(c, was=""):
  """A command that needs words goes into the input, and any other runs."""
  was, keys.on = was or keys.on, ""
  if any(w["must"] for w in c["words"]): show_view("Words", of=c, was=was)
  else: order(f"/{c['name']}")
key("f3")(lambda: begins_command(command_of("effort")))
def command_rows(those): return [item(f"/{c['name']}", [(f"/{c['name']:<14}", ""), (f"  {c['about']}", "dim")], (" ".join(f"{w['name']}" if w["must"] else f"[{w['name']}]" for w in c["words"]), "faint"), [("enter", "do it", lambda c=c: begins_command(c))]) for c in sorted(those, key=lambda c: c["name"])]
SIGNS = (("asks", "Asks you"), ("paused", "Paused until you resume it"), ("failed", "Failed"), ("stuck", "Cannot go on by itself"), ("stop", "Press it to stop the work"), ("done", "Done"), ("unread", "Wrote something that you did not read yet"), ("folded", "Press it to open a row, and again to fold it"), ("close", "Press it to close a view"))
class Help(Sheet):
  title, over, hint = "Help", True, "Search keys and commands"
  def rows(self):
    made, known = [], set()
    presses_ = lambda name: (setattr(keys, "on", ""), [strikes("type", name) if len(name) == 1 else strikes(one_) for one_ in name.split()])
    for line in HELP.split("\n"):
      name, _, what = line.partition("|")
      known.add(name)
      made.append(item(name, [(f"{keyed(name):<15}", ""), (f"  {what}", "dim")], does=[("enter", "press it", lambda name=name: presses_(name))]) if what else item("", (name, "bold")))
    own = [(name, those[-1][1].__doc__) for (sort, name), those in doors.items() if sort == "key" and name not in (*known, "paste") and those[-1][0] != "furb" and those[-1][1].__doc__]
    if own: made += [item("", ("From kits", "bold")), *[item(name, [(f"{name:<15}", ""), (f"  {what.splitlines()[0]}", "dim")], does=[("enter", "press it", lambda name=name: presses_(name))]) for name, what in own]]
    made += [item("", ("Signs", "bold")), item("sign runs", [(spin(), "accent turns aside"), (f"{'':<14}  Works on something", "dim")]), *[item(f"sign {name}", [(f"{icon(name)[0].strip():<15}", icon(name)[1]), (f"  {what}", "dim")]) for name, what in SIGNS]]
    kits_of = {}
    for c in all_commands(): kits_of.setdefault(c.get("kit", ""), []).append(c)
    for kit_, those in kits_of.items(): made += [item("", (f"Commands of {me.kits.get(kit_, {}).get('title') or kit_}" if kit_ else "Commands", "bold")), *command_rows(those)]
    return made
@command
def help_(words_=""):
  """See what you can do: each key and each command."""
  show_view("Help", sought=words_)
key("f1")(help_)
@draws("deeds")
def deeds(below):
  """All that he can do now, as its group, its name in plain words, what it does, its command, all that is said of it, its key and how it stands."""
  made = [deed(f"Answer {q.talk.name}", lambda q=q: goes_to(q.talk.id), about=short(unmarked(q.text)), group="Waits for you", says="open") for q in questions()]
  stands_, own_ = dict(zip(("model", "effort"), model_now())), {name for sort, name in doors if sort == "command"}
  every = sorted(all_commands(), key=lambda c: (c["name"] not in own_, FIRST.index(c["name"]) if c["name"] in FIRST else 99, c.get("kit") or "furb", c["name"]))
  for c in every:
    made.append(deed(phrase(c["about"]), lambda c=c: begins_command(c, "Palette"), f"/{c['name']}", c["about"], key_for(c["name"]), "Here" if c["name"] in own_ else "More", stands_.get(c["name"], ""), edits=c["words"] and (lambda c=c: show_view("Words", of=c, was="Palette"))))  # tab asks for the words that it can do without
    if c["name"] == "cd": made.append(deed("Hide the sidebar" if breadth() else "Show the sidebar", lambda: doors["key", "ctrl+b"][-1][1](), about="Sessions, accounts and context", key="⌃B"))
  made.append(deed("Write in your own editor", lambda: do("editor", whole()), about="Opens your message in $EDITOR, and takes it back once you save and close", key="⌃G"))
  if place.key: made.insert(len(questions()), deed("Go to the latest message", lambda: doors["key", "ctrl+end"][-1][1](), about="The newest message and work", key=keyed("ctrl+end")))
  others = [deed(called(s), lambda s=s: goes_to(s["id"]), about=f"Session in {homed(s['folder'])}   {doing(s)}", group="Sessions", now_=HOW.get(does(s), ""), says="open", sign=sign(s)) for s in stands.values() if s["id"] != view.id and s["does"] != "ended"]
  at = next((n for n, one_ in enumerate(made) if one_.group == "More"), len(made))
  return [*made[:at], *others, *made[at:]]
def deed(name, does, slash="", about="", key="", group="Here", now_="", says="run", sign=None, edits=None):
  """One thing that he can do, as the list of ctrl+p shows it. A kit adds its own: draws("deeds")(lambda below: [*below, deed("Review the changes", review, key="f5")])."""
  return types.SimpleNamespace(name=name, does=does, slash=slash, about=about, key=key, group=group, now=now_, says=says, sign=sign, edits=edits, lit=set())
def fits_word(word_, one_):
  """How well a word that he typed fits a thing, 0 for best, with the places in its name that fit. None when it does not."""
  low, own_ = one_.name.lower(), re.escape(word_)
  if m := re.search(rf"\b{own_}", low): return m.start() / 100, range(m.start(), m.end())
  if one_.slash[1:].lower().startswith(word_): return 0.6, ()
  if any(old.startswith(word_) and new == one_.slash[1:] for old, new in OLDER.items()): return 0.7, ()
  if (at := low.find(word_)) >= 0: return 1, range(at, at + len(word_))
  if word_ in one_.slash.lower(): return 1.5, ()
  if re.search(rf"\b{own_}", f"{one_.about} {one_.now}".lower()): return 3, ()
  if len(word_) > 1 and (m := re.search(r"\b" + "(?:.*?)".join(f"({re.escape(c)})" for c in word_), low)): return 4 + (m.end() - m.start()) / 100, [m.start(k) for k in range(1, len(word_) + 1)]
class Palette(Sheet):
  """All that he can do, found by a few letters: enter or a press does the thing."""
  title, over, hint = "Go to", True, "Search commands, sessions and settings"
  def type(self, name, said):
    was = self.sought
    super().type(name, said)
    if self.sought != was: self.at = ""  # a word that he types lights the first
  def found(self):
    every, said = show("deeds") or [], self.sought.strip()
    if not said:
      last = [one_ for name in used.used[:4] for one_ in every if one_.slash == f"/{name}"]
      for one_ in last: one_.group = "Lately"
      return self.drawn_rows(sorted(every, key=lambda one_: (one_.group != "Waits for you", one_ not in last, last.index(one_) if one_ in last else 0)))
    words_, got = said.lower().split(), []
    every += [deed(k.get("title") or k["key"], lambda k=k: show_view("Config", sought=k["key"]), "", f"{k['key']}  {k['about'].split(chr(10))[0]}", group="Settings", now_=short(in_words(k, k["value"]), 24)) for k in settings_() if k["key"][-3:] != ".on"]
    for one_ in every:
      each = [fits_word(w, one_) for w in words_]
      if None in each or one_.slash == "/find" and not "find".startswith(words_[0]): continue  # the row at the end finds these very words
      one_.lit, one_.group = {n for _, places_ in each for n in places_}, "Commands" if one_.group in ("Here", "More") else one_.group
      got.append((sum(score for score, _ in each) + 2 * (one_.group == "Settings") - 0.3 * (one_.slash[1:] in FIRST) - 0.5 * (one_.slash[1:] in used.used), max(score for score, _ in each), one_))
    near_, other, loose = [sorted((g for g in got if (g[1] >= 2) + (g[1] >= 4) == n), key=lambda g: g[0]) for n in range(3)]
    got = [one_ for _, _, one_ in sorted([*near_, *other[:max(0, 5 - len(near_))]], key=lambda g: g[0])]  # a word that only what a thing is for has brings a crowd, so it fills what few names leave
    kinds = [*dict.fromkeys(one_.group for one_ in got)]
    got.sort(key=lambda one_: kinds.index(one_.group))
    got.append(deed(f"Find “{short(said, 30)}” in this session", lambda: find_(said), "/find", "Search from the end", "⌃F", "With these words"))
    if not draft.text: got.append(deed(f"Write “{short(said, 30)}” to {view.talk.name or 'furb'}", lambda: fills(said), "", "It goes into the input and is not sent yet", "", "With these words"))
    for _, _, one_ in loose[:max(0, 5 - len(near_) - len(other))]: one_.group = "Similar"; got.append(one_)  # letters that lie apart are a guess, so they come last
    for path, _ in values({"type": "path"}, said)[:3] if len(said) > 1 else []:
      got.append(deed(tailed(path, min(30, me.width - 20)), lambda path=path: one("Input").type("type", f"@{path} "), about=f"Names {path} in your message", group="Files", says="put it in"))
      got[-1].lit = {*places_of(said, got[-1].name)}
    return self.drawn_rows(got)
  def drawn_rows(self, those):
    """Each thing as a row, under the head of its group: what it does, its command and its key in columns."""
    room_, made, group = me.width - 2 * edge() - 4, [], None
    slashes = min(20 if room_ >= 86 else 15, max((len(one_.slash) for one_ in those), default=0) + 2)
    at = self.at if self.at in [one_.slash or one_.name for one_ in those] else those[0].slash or those[0].name if those else ""
    for one_ in those:
      lit = (one_.slash or one_.name) == at
      if one_.group != group: group = one_.group; made.append(item("", (group, "warn" if group == "Waits for you" else "dim")))
      sign_ = 2 * bool(one_.sign)
      wide = (44 if room_ >= 86 and one_.slash else room_ - slashes * bool(one_.slash) - 11) - 2 - sign_  # with no command its value takes that room
      now_ = short(one_.now, max(6, wide - len(one_.name) - 2)) if one_.now else ""
      name_ = lettered(short(one_.name, wide - (len(now_) + 2) * bool(now_)), one_.lit, "", "") + [(f"  {now_}", "" if lit else "dim")] * bool(now_)
      slash_ = one_.slash + " " * (slashes - len(one_.slash))
      left = [*([one_.sign] if one_.sign else []), *name_, *([(" " * max(1, 42 - sign_ - measured(name_)), ""), (slash_, "" if lit else "faint")] if room_ >= 86 and one_.slash else [])]
      does_ = lambda one_=one_: (setattr(keys, "on", ""), one_.does())
      made.append(item(one_.slash or one_.name, left, [*[(slash_, "" if lit else "faint")] * (room_ < 86 and bool(one_.slash)), (f"{one_.key:>7}", "" if lit else "faint")], [("enter", one_.says, does_), *[("tab", "edit", one_.edits)] * bool(one_.edits)], said=one_.about))
    return made
THINKS = {"default": "As much as the model takes by itself", "none": "Answers at once with no thought", "minimal": "Hardly thinks, answers soonest", "low": "Thinks little, answers soon", "medium": "Thinks a while, takes longer", "high": "Thinks hard, takes long", "xhigh": "Thinks harder, takes much longer", "max": "Thinks all it can, slowest of all"}
class Words(Sheet):
  """What a command can be told: what completes its word, or his own words."""
  over, of = True, None
  def found(self):
    c, said = self.of, self.sought.strip()
    self.title, w = phrase(c["about"]), c["words"][0]
    those = [g for g in values(w, self.sought) if said.lower() in g[0].lower()][:200]
    self.hint = "Type to filter" if those or said else "Type a value, then press enter"
    now_ = (model_now()[1] or "default") if c["name"] == "effort" else None
    self.at = self.at or now_ or ""
    wide = min(max((len(g[0]) for g in those), default=0), me.width // 2) + 2
    made = [item(name, [*lettered(short(name, wide - 2), said, ""), (" " * max(2, wide - len(name)), ""), ("current  " * (name == now_), "accent"), (THINKS.get(name, about) if now_ is not None else about, "dim")], "", [("enter", "select", lambda name=name: self.gives(name))], said=c["about"]) for name, about in those]
    if said and said not in [g[0] for g in those]: made.append(item("as typed", f"Use “{short(said, 40)}” as typed", "", [("enter", "select", lambda: self.gives(said))], said=c["about"]))
    self.empty = "This model has no levels to choose from" if now_ is not None else "Type a value, then press enter"
    return made
  def gives(self, value): keys.on = ""; order(f"/{self.of['name']} {value}")
  def ends(self):
    if self.sought: self.sought = ""
    else: keys.on = self.was
key("ctrl+p")(lambda: show_view("Palette"))

ENDING = "stop", "remove", "retire", "drop", "end", "delete", "archive"  # the first word of what ends something
class Menu(View):
  """What the right button offers on a thing. It stands over the page, where he pressed."""
  floats, those, pick, was = True, [], 0, ""
  def stands(self): return bool(self.those) and keys.on == "Menu"
  def draw(self):
    """What has no act is the name of the thing, and lies over that. What stops or removes is red."""
    wide = max(measured(what) for what, _ in self.those) + 8
    x, y = self.at
    rows = [text((what[:1].upper() + what[1:] if f else what, "dim" if not f else "bad" if what.split(" ")[0].lower() in ENDING else ""), right=[(" esc", "faint")] if not f else None, lead="  ", cut=True, fill="mark" if n == self.pick else "", on=f"picks {n}" if f else "") for n, (what, f) in enumerate(self.those)]
    return above(max(0, min(x, me.wide - wide)), max(0, min(y + bool(self.those[0][1]), me.height - len(self.those) - 2)), plate(column(*rows), "float", soft=False, pad=0), wide)
  def keys(self): return [("enter", "do it", lambda: self.picks(self.pick)), *[(name, "", lambda by=by: self.moves(by)) for name, by in (("up", -1), ("down", 1), ("wheelup", -1), ("wheeldown", 1))], ("esc", "close", self.ends), ("ctrl+c", "", self.ends)]
  def moves(self, by):
    self.pick = (self.pick + by) % len(self.those)
    if not self.those[self.pick][1]: self.moves(by)
  def type(self, name, said): self.ends(); return False
  def picks(self, n):
    f = self.those[n][1]
    self.ends(); f()
  def ends(self): self.those, keys.on = [], self.was
press("picks", tip="click to do it")(lambda n: one("Menu").picks(int(n)))
@on("menu")
def _(name, x, y):
  """The right button on a thing: what a kit or furb offers there, and in a list what the keys do with that row."""
  sort, _, rest_ = name.removeprefix("tell ").partition(" ")
  v = holder()
  those = [pair for kit_, f, _ in doors.get(("menu", sort), []) for got in [guarded(kit_, f"the menu of {sort}", f, rest_)] if got and got is not FAILED for pair in got]
  if sort == "sheet" and isinstance(v, Sheet) and (i := next((i for i in v.rows() if i.name == rest_), None)): v.at = rest_; those += [(what, f) for _, what, f in i.does if what]
  titled_ = next((called(s) for s in stands.values() if sort in ("goes", "near") and rest_ in (s["id"], s["name"])), "") or (short(rest_, 40) if sort == "sheet" else "")
  if any(f for _, f in those): those = [(titled_, None)] * bool(titled_ and those[0][1]) + those
  else: those = [(view.talk.name or "This session", None), ("copy the last answer", copy_), ("find in this session", seeks), ("what fills the context", context_), ("all that you can do", lambda: show_view("Palette"))]
  m = one("Menu")
  m.was, m.those, m.pick, m.at = "" if keys.on == "Menu" else keys.on, those, next(n for n, (_, f) in enumerate(those) if f), (x, y)
  keys.on = "Menu"
