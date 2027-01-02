@press("sheet", tip=lambda name: "click to read it" if any(i.name == name and i.below for i in getattr(holder(), "seen", None) or ()) and holder().reads else "click for what enter does there")
def _(name):
  """A press on a row does what enter does there, or only opens what there is to read before."""
  if not isinstance(v := holder(), Sheet): return
  if any(name != other and me.now - since_ < STOOD for other, (_, since_) in (v.places or {}).items()): return notice("a row has just moved: press again", "warn", 5)  # it was meant for what stood there before
  v.at, v.field = name, None
  if (i := v.here()) and i.name == name and i.does and not (v.reads and i.below): i.does[0][2]()
press("folds", tip="click to fold it")(lambda key_: holder().folds(key_))
press("field", tip="click to choose it")(lambda n: holder().field and holder().takes(int(n)))


def asks_at(those, /, *what, **more):
  """Ask about these sessions. With no list open yet they stand there alone, and the question ends it."""
  show_view("Sessions", at=those[0]["id"], alone=[s["id"] for s in those if keys.on != "Sessions"]); one("Sessions").asks(*what, **more)
def renames(s): asks_at([s], f"A new name for {called(s)}", lambda new: new.strip() and send("name", s["id"], name=new.strip()), text=s.get("name", ""))
press("renames")(lambda id: renames(stands[id]))  # from the menu of an app
def named_all(those): return called(those[0]) if len(those) == 1 else f"these {len(those)}"
def removes(those):
  asks_at(those, f"Remove {named_all(those)}, with all that was said there? Its files go to the trash", lambda _: [send("remove", s["id"]) for s in those])
def archives(those):
  """One at work asks once, since its work ends with it."""
  def goes(_=None): [send("end", s["id"]) for s in those]
  if any(busy(s) or unreached(s) for s in those): asks_at(those, f"Archive {named_all(those)}? Anything still running there stops", goes)
  else: goes()
def groups_(those):
  """Put sessions under a name of his own, or with no name back under their projects."""
  had, ids = in_groups(), [s["id"] for s in those]
  puts = lambda said: note("groups", {k: v for k, v in {**in_groups(), **dict.fromkeys(ids, said.strip())}.items() if v})
  asks_at(those, f"A group for {named_all(those)}, or no name for none" + (f". So far: {', '.join(dict.fromkeys(had.values()))}" if had else ""), puts, text=had.get(ids[0], ""))
def pauses(those, held_): [goes_on_with(s) if held_ else run("pause()", s["id"]) for s in those if held_ or does(s) != "paused"]
def acts_on(s, chosen=()):
  those = [*chosen] or [s]
  open_, some = [each for each in those if each["does"] != "ended"], f" {len(those)}" * (len(those) > 1)
  held_ = does(s) == "paused"
  return [("enter", "open", lambda: (setattr(keys, "on", ""), goes_to(s["id"]))), *[("ctrl+r", "rename", lambda: renames(s))] * (not some),
    *[("ctrl+k", ("go on" if held_ else "pause") + some, lambda: pauses(open_, held_)), ("ctrl+e", "archive" + some, lambda: archives(open_))] * bool(open_),
    ("ctrl+t", ("unpin" if s["id"] in pinned() else "pin") + some, lambda: turns_marks("pins", *(x["id"] for x in those))), ("ctrl+g", "group" + some, lambda: groups_(those)), ("ctrl+x", "remove" + some, lambda: removes(those))]
@menu("goes", "near", "needs", "acts")
def _(name):
  s = session_of(name)
  acts_, last = [(what, f) for _, what, f in acts_on(s)], ("archive", "remove")  # what ends it
  return [*[each for each in acts_ if each[0] not in last], ("new agent there", lambda: begins_in(where(s), at_of(s))), *[each for each in acts_ if each[0] in last]]
@menu("project")
def _(key_):
  those = places().get(key_) or []
  held_ = all(does(s) == "paused" for s in those)
  return those and [(stands_in(those[0]) if key_ == spot_of(those[0]) else key_, None), ("new session there", lambda: begins_apart(where(those[0]), at_of(those[0]))),
    ("go on with all" if held_ else "pause all", lambda: pauses(those, held_)), ("close" if card_open(key_) else "open", lambda: turns_card(key_))]
def every_session():
  those = {s["id"]: s if s["id"] in stands else chipped(s) for s in given("sessions", 20, folder=None, ended=True) or [] if s["id"] not in removed}
  return [*(those | {k: {**those.get(k, {}), **s} for k, s in stands.items()}).values()]
def last_of(s): return " ".join((s.get("said") or {}).get("text", "").split())
def top_words(top, look_, at=""): return [(basename(top) or "/", look_), (f"  {homed(top)}", "faint"), (f"  {at}" * bool(at), "dim")]
def at_of(s): return "@" + s.get("at", "")  # behind the name of a session that begins on the machine of this one
class Sessions(Sheet):
  hint, empty, chosen = "Search sessions", "No other session yet", ()
  def counts(self): return counted(alive(), self.free)
  def rows(self):
    """Who waits for him, this project by day, his groups, other projects, each with the pinned, what works, then the newest."""
    all_, places = [s for s in every_session() if (s["id"] in self.alone if self.alone else not is_here(s) or not fresh())], {}
    by, groups, made = lambda s: (s.get("project"), s.get("at", "")), in_groups(), []  # two machines can each have that folder
    chosen = [s for s in all_ if s["id"] in self.chosen]
    day_of = lambda s: next((word_ for ago, word_ in enumerate(("Today", "Yesterday")) if clock((s["last"] or s["born"]) + ago * 86400)[2:3] == ":"), "Earlier")
    for s in all_: places.setdefault((4, "Archived") if s["does"] == "ended" else (0, "Waits for you") if needs(s) else (2, groups[s["id"]]) if s["id"] in groups else (3, " ".join(by(s))) if by(s) != by(in_view()) else (1, "Pinned" if s["id"] in pinned() else day_of(s)), []).append(s)
    for (sort, title), some in sorted(places.items(), key=lambda p: (p[0][0], p[0][1] != "Pinned", -max(s["last"] for s in p[1]))):
      top, at = top_of(some[0]), some[0].get("at", "")
      made.append(item("", [*mark_of(top), *top_words(top, "bold", at)], ("new session", "accent", f"apart {at}{top}")) if sort == 3 else item("", [(title, "bold" if sort else "bold warn")]))
      made += [self.row(s, sort not in (1, 3), chosen) for s in sorted(some, key=lambda s: (s["id"] not in pinned(), s["does"] not in ("works", "opens", "waits"), -s.get("last", 0)))]
    return made
  def row(self, s, away_, chosen):
    said, top = last_of(s), top_of(s)
    words_ = self.words(s)
    place_ = [project_name(s)] * away_ + [basename(s["folder"])] * (s["folder"] != top)
    return item(s["id"], [icon("ticked") if s in chosen else sign(s), " ", (told_apart(s), "bold" if is_here(s) else ""), *[(" ", ""), icon("pinned")] * (s["id"] in pinned()), ("  ", ""), (f"of {called(by_)}  " if (by_ := stands.get(s["by"])) and awake(by_) else "", "faint"), ("/".join(place_) + "  " * bool(place_), "faint"), *show("session", s), (unmarked(words_), "dim")],
      (since(s), "warn" if since(s)[:5] == "quiet" else "dim"),
      [*acts_on(s, chosen), ("tab", "choose", lambda: self.chooses(s["id"])), ("ctrl+n", "new session there", lambda: begins_apart(top, at_of(s)))], lambda: self.told(s), find=f"{s.get('first', '')} {said} {s['folder']} {s['does']}")
  def words(self, s):
    """What it does, or its first words where its title says nothing of them."""
    name, first_ = s.get("name", ""), s.get("first", "")
    return doing(s) or ("" if any(w in first_.lower() for w in re.findall(r"\w{4,}", name.lower())) else name and first_ or last_of(s))
  def told(self, s):
    first_ = " ".join(s.get("first", "").split())
    more_ = [w for w in {first_: 0, last_of(s): 0} if w and w not in (" ".join(self.words(s).split()), first_ * (not s.get("name")))]
    return [*[text((f"“{unmarked(w)}”", "dim"), cut=True) for w in more_], None if me.parts and self.sought else text((in_one(f"{name_of(s['by'])} started it {clock(s['born'])}", homed(s["folder"]) * (s["folder"] != s.get("top")), s["model"], s.get("used") and f"{size(s['used'])} tokens", paid(s)), "faint"), cut=True)]
  def chooses(self, id):
    self.chosen = [k for k in self.chosen if k != id] + [id] * (id not in self.chosen)
    self.at = id; self.moves(1)
  def ends(self):
    if self.chosen: self.chosen = ()
    else: super().ends()
@command
def sessions_(words_=""):
  """Search your sessions, and open or rename one."""
  show_view("Sessions", sought=words_)
@command
def new_(name=""):
  """Start a new session in a new folder of this project, and keep the current one."""
  begins_apart("", name, "~" * ("@" in name))
key("ctrl+n")(lambda: begins_apart())


def fresh(): return bool(view.id and view.talk.come and (view.talk.whole or hides()) and not talked([*page(), *unsent()]))  # to him
def chose(a): return m[2] if (m := re.fullmatch(r"me\.model = (['\"])(.+)\1", getattr(a, "code", "").strip())) else ""  # the model that he took by this, with how much it thinks
def is_bare(): return fresh() and all(chose(a) or (did := getattr(a, "did", "")) and did == setting("worktree") for a in view.talk.log) and knows("by") == me.who  # his, with nothing in it but the model that he chose and the setup of its folder
def called_by_him(): return "" if re.fullmatch(r"main\d*", name := view.talk.name.partition("@")[0]) else name
class Answer(View):
  """What his last command on the first page says or waits for, over the input until esc or the next one"""
  def of(self):
    a = next((in_row(row_)[-1] for row_ in [*page(), *unsent()][::-1]), None) if is_first() else None
    if isinstance(a, Said): return a if show("marks", a) else None  # on its way
    return a if a and a.key != state("answer", read="").read and (a.end is None and a.lasted >= 0.3 or a.fault or a.printed.strip() or me.height < 16) else None
  def shut(self): return a if isinstance(a := self.of(), Act) and a.end else None  # what esc can put away
  def passes(self, since=0):
    """What went well is over with the page on which he did it, which opened then."""
    if (a := self.shut()) and not a.fault and a.at >= since: state("answer").read = a.key
  def stands(self): return bool(self.of())
  def draw(self): return column(drawn_row(self.of()), "")
def gives_back(n=0):
  """What he sent from the nth on, and what can't go out, stands in the input again before what he wrote since."""
  those, later.sends = later.sends[n:], later.sends[:n]
  tells_held(); now_ = as_sent(his_own_draft())
  if those and those[-1][0] != draft.python and not now_: switch(); now_ = whole()
  for python in {each[0] for each in those}:
    joined = lambda had: "\n\n".join([*[said for of, said in those if of == python], *[had] * bool(had)])
    if python == draft.python: fills(joined(now_))
    else: draft.other = piece_of(joined(as_sent(draft.other)))
  if n: return
  if later.own: meets({"drafts": draft, "past": past_}, {"drafts": later.own})  # as the draft of another window
  later.update(waits=False, own=None); me.dirty = True
  if those: notice("What you sent did not go out, so it is back in the input" + f", the {'words' if draft.python else 'Python'} behind {keyed('ctrl+y')}" * (len({each[0] for each in those}) > 1), "warn", 20)
@on("view")
def _(_): gives_back() if later.waits and view.id not in moving else his(goes_next)
def there_for(folder, name):
  """The name with its machine, that machine, and the folder there. No other machine has one that furb made."""
  s = in_view(); name = name if "@" in name else name + at_of(s); at = name.rpartition("@")[2]; folder = folder or s.get("folder") or me.folder
  return name, at, folder.replace(s["tree"], top_of(s), 1) if s.get("made") and at != s.get("at", "") else folder
def stands_there(at, place): return next((s for s in [in_view(), *every_session()] if s and s.get("at", "") == at and place in (s.get("folder"), where(s), top_of(s))), None)
def begins_apart(folder="", name="", other=""):
  """Begin in a new folder of that project, set up by its script once he said yes."""
  to, at, place = there_for(folder, name)
  s = stands_there(at, place)
  goes = lambda: begins_in(folder, to, other, tree=True, place=place)
  def asks_(script):
    if not script: return goes()
    def sets(does_): send("set", s["id"], lambda _, why: notice(why, "bad") if why else goes(), name="worktree", value=does_, place="private")
    asks_at([s], f"Run {script} in each new folder of {project_name(s)}?", sets, those=[(script, "yes, it sets up each one"), ("", "no")])
  if not s or view.id in moving: goes()
  else: send("settings", s["id"], lambda got, why: asks_((got or {}).get("script")))
@draws("standing")
def _(below):
  new = moving.get(view.id)
  return [("Making a new folder", "dim")] if new and new.tree and not before(new.at + 0.3) else below()
def begins_in(folder="", name="", other="", takes=False, tree=False, place=""):
  """One in view with no word yet makes place, and his draft and his model come along. What he types from now on is for the new one. other: where it begins when that machine can't have this one. takes: he chose a place for the one in view, so it goes there with its name, or stays when more was set up in it and only his words go."""
  keys.on = ""
  if view.id in moving: return notice(f"A session on {moving[view.id].to or own_machine()} is starting already", "warn")
  name, its, at_ = there_for(folder, name); name = name.removesuffix("@"); own_, left_ = called_by_him(), stands_there(its, place or at_) or {}
  if takes: name = own_ + name
  from_, was, there_ = view.id, is_bare() and (takes or not own_), name.rpartition("@")[2] or own_machine()
  chosen_ = lambda: next(filter(None, map(chose, [*view.talk.log, *unsent()][::-1])), "")
  moves = bool(was and (folder or not whole().strip()) or takes and fresh())
  model = (chosen_() or state("along", model="").model) if was or moves else ""
  is_past("machine"); moving[from_] = new = types.SimpleNamespace(to=name.rpartition("@")[2], tree=tree, at=me.now); later.update(waits=True, own=None)
  if not moves:  # his draft waits beside what he writes now
    later.own = {**as_kept(draft), "marks": {at: {"own": me.now} for at in in_places(draft)}}  # apart from that end
    lays(None, other=None, aside=None)
  tells_held()
  def comes(got, why, at, else_=""):
    """The new one has all before this one lets it go, or a kill between the two loses it."""
    nonlocal model
    if moving.get(from_) is not new: got and send("remove", got["id"]); return True  # he picked another machine since
    if model and "nobody here answers for the model" in why: notice(f"{there_} has no account for {basename(model)}, so furb starts there with its own model", "warn", 20, "machine", why); model = ""; return goes(at, else_)
    if else_ and re.search("os error 2|no repository of git", why): notice(f"{homed(at)} isn't on {there_}, so furb starts in {homed(else_)} there", "warn", 20, "machine", why); return goes(else_)
    del moving[from_]; here_ = view.id == from_; gone = here_ and moves and is_bare(); row = view.talk.last  # another window of his can have spoken there
    if why: here_ and gives_back(); return
    if here_: keeps_state()
    had = as_kept(me.notes.get(f"window.{from_}") or {}); d, waited = whole_draft(had), had.get("later") or {}
    chosen = [[False, f"/model {chosen_()}"]] * (here_ and chosen_() not in ("", model))
    note(f"window.{got['id']}", {"drafts": {**d, "marks": {"words": {me.id: me.now}}, "beside": ""}, "keys": had.get("keys") or {}, "along": {"model": model}, "later": {"sends": [*chosen, *(waited.get("sends") or [])]}})
    left = {**(waited.get("own") or as_kept(firsts["drafts"])), "marks": d["marks"]}; stamps(left, d)
    note(f"window.{from_}", {**{k: v for k, v in had.items() if k not in ("later", "keys")}, "drafts": left})
    if here_: takes_state()
    if got.get("made") and (left := (left_.get("git") or {}).get("files")): notice(f"This folder begins from the last commit. {many(left, 'changed file')} stay{'s' * (left == 1)} in {stands_in(left_)}{f' on {its}' * bool(its)}", "dim", 20)
    if gone: send("remove", from_, lambda _, why: why and notice(f"The session before this one is still there: {why}"), row=row)
  def goes(at, else_=""): begins(name, model, at, lambda got, why: comes(got, why, at, else_), tree); return True
  goes(place or at_, other)
def own_machine(): return me.at or "this machine"
draws("machines")(lambda below: [(name, ("", ""), False) for name in (given("settings", 60, "") or {}).get("machines", [])])  # his others: the name of each, what it does, and whether it is away. A kit knows the last two
class Machines(Sheet):
  title, hint = "Start on", "Search machines"
  def rows(self):
    own_ = in_view().get("at", ""); at_, those = moving[view.id].to if view.id in moving else own_, [("", ("", ""), False), *show("machines")]
    self.opens = next((n for n, (name, *_) in enumerate(those) if name == at_), 0) * (not self.sought)
    wide = min(max(measured(name or own_machine()) for name, *_ in those) + 3, me.width // 2)
    def picks(name, says, away):
      if name == at_: keys.on = ""
      elif away: notice(f"{name} doesn't answer: {says[0]}", "warn", of="machine")
      else:
        if new := moving.pop(view.id, None): gives_back()  # the one that he waited for begins for nobody
        if name == own_: keys.on = ""
        else: begins_in("", f"@{name}", "~" if name else me.folder, True, new.tree if new else "made" in in_view())
    return [item(f"@{name}", [cell(short(name or own_machine(), wide - 2), wide, "dim" if away else ""), ("current  " * (name == at_), "accent"), says], does=[("enter", "" if away else "start there" if name != at_ else "keep it", lambda each=(name, says, away): picks(*each))]) for name, says, away in those]
parts_ = lambda to: (to[(n := max(0, to.find("/"))):], "@" + to[:n].removeprefix("@"))  # the name of a machine can stand before the folder
press("begins", tip="click to start an agent there")(lambda to: begins_in(*parts_(to)))
press("apart", tip="click to start a session in a new folder there")(lambda to: begins_apart(*parts_(to)))
class Projects(Sheet):
  title, slash, hint, empty = "Start in", True, "Search, or type a path", "No folder has a session yet. Type a path"
  def rows(self):
    at, tops, now_ = at_of(in_view()), {}, top_of(in_view()) if in_view() else me.folder
    self.title = f"Start on {at[1:]} in" if at[1:] else type(self).title
    for s in every_session():
      if at_of(s) == at: tops.setdefault(top_of(s), []).append(s["last"])
    row_ = lambda top, says, **o: item(top, top_words(top, "bold" if top == now_ else ""), (says, "faint"), [("enter", "start there", lambda: begins_in(top, at, takes=True))], **o)
    made = [row_(top, f"{many(len(ends), 'session')}  {clock(max(ends))}") for top, ends in sorted(tops.items(), key=lambda t: -max(t[1]))]
    near_ = "" if self.sought[:1] in "/~." else homed(rooted()).rpartition("/")[0] + "/"  # a name means a folder beside this one
    typed_ = [path[:-1].replace("~", me.home, 1) for path in self.sought and given("paths", word=near_ + self.sought, folders=True) or []]
    return made + [row_(top, "folder", find=self.sought) for top in typed_ if top not in tops]
def works_where():
  """For the row of the input, where and with what a session with no word yet works. The machine and the folder go before what a key brings, or they came and went as he types."""
  if not fresh(): return []
  goes_ = view.id in moving; far_ = moving[view.id].to if goes_ else in_view().get("at", "")
  one_ = lambda name, said, least=1, most=999, look_="": (name, fitting(said, look_, f"view {name}", least=least, most=most, pre="  ", post=(" ▾", "faint", f"view {name}")))
  machine_ = lambda most=999: [one_("machines", far_ or own_machine(), 4, most, "ember glow" if goes_ else "")] * bool(far_ or me.machines)
  folder_, kits_ = lambda most=999: one_("projects", project_name(view.talk.state), 6, most), one_("kits", many(sum(bool(k["on"]) for k in me.kits.values()), "kit"), 999)
  session_ = lambda most=999: [one_("sessions", view.talk.name.removesuffix(f"@{far_}"), 12, most)] * (me.width >= 84)
  return [*machine_(4), folder_(6), ("quiet", quiet(False)), *machine_(16), ("quiet", quiet()), kits_, *session_(12), *machine_(), folder_(), *session_()]
class History(Sheet):
  title, empty, slash, hint, began = "Messages", "You haven't sent anything in this project yet", True, "Search what you sent in this project", ""  # began: what his draft held. It goes when nothing that he sent does
  def found(self):
    """What he sent that holds each word of the search, the newest first, by the line that has most of them."""
    words_, seen_, made, all_ = self.sought.lower().split(), set(), [], given("sent", 20, most=500)
    for p in all_ or []:
      said = p["text"].removeprefix("/run ") if draft.python else p["text"]
      if said in seen_ or draft.python and said == p["text"] or any(w not in said.lower() for w in words_): continue
      seen_.add(said)
      lines = [" ".join(line.split()) for line in said.splitlines() if line.strip()] or [""]
      line = max(lines, key=lambda each: sum(w in each.lower() for w in words_))
      line = short(line if (at := min([n for w in words_ if (n := line.lower().find(w)) >= 0] or [0])) < 41 else "…" + line[at - 20:], 300)
      of_ = stands.get(p.get("in", ""))
      right = [(many(len(lines) - 1, "line") + " more", "faint")] * (len(lines) > 1) + ([(f"   {short(called(of_), 20)}", "dim")] if of_ and not is_here(of_) else [])
      lit = {n for w in words_ for m in re.finditer(re.escape(w), line.lower()) for n in range(*m.span())}
      made.append(item(str(p["at"]), lettered(line, lit, "", ""), right, [("enter", "use it", lambda said=p["text"]: brings(said))], said=" ".join(lines)))
    if made or all_ is None or not words_ or self.sought != self.began: return made
    self.sought = ""
    return self.found()
class Turns(Sheet):
  title, empty, hint = "What you wrote here", "You haven't written here yet", "Find in this session"
  def rows(self): return [item(str(p["row"]), short(said := " ".join(p["text"].split()), 300), (clock(p["at"]), "dim"), [("enter", "go there", lambda row=p["row"]: jumps(row))], said=said) for p in given("sent", 20, most=500) or [] if p["in"] == view.id and p.get("row")]
  def type(self, *said): seeks(); one("Search").type(*said)
def opens_sent(name, **more):
  seen.pop(json.dumps(["sent", view.id, {"most": 500}]), None)  # lacks what he sent since
  show_view(name, **more)
def brings(said):
  """esc brings his draft back."""
  keys.on = ""
  if said.startswith("/run ") != bool(draft.python): switch()
  lays(piece_of(said.removeprefix("/run ")), back=1, held=his_own_draft())
@command
def history_(words_=""):
  """Search what you sent in this project, and use it again."""
  opens_sent("History", sought=words_)
@key("ctrl+r")
def _():
  """It begins with what he wrote, when something that he sent holds that."""
  said = " ".join(as_sent(his_own_draft()).split())
  opens_sent("History", sought=said, began=said)


@framed
def model_now(named=None):
  """The model of the session, and how much it thinks. The name of a model can hold a slash itself."""
  whole_ = knows("model", "") if named is None else named
  name = max((m["name"] for m in models() if whole_ == m["name"] or whole_.startswith(m["name"] + "/")), key=len, default=whole_)
  return name, whole_[len(name) + 1:]
def models(): return given("models", 60) or []
@draws("unsigned")
def unsigned(_=None):
  """Whether nobody is signed in and no model answers here, None before that is known. A name such as cheap can stand in the list for what is not there."""
  got, of = given("models", 60), knows("model", "").partition("/")[0]
  return not any(a.get("who") for a in me.accounts) and (None if got is None else of not in {m["name"].partition("/")[0] for m in got if m.get("kit") and not m.get("why")})
@framed
def known_now():
  """All that is known of the model of the session, sought here alone: the list can hold hundreds."""
  name, _ = model_now()
  return next((m for m in models() if m["name"] == name), {})
draws("model now")(lambda below: known_now())  # for a kit
draws("maker")(lambda below, name: name.capitalize())  # a kit knows how each writes itself
def takes_model(name, level="", those=(), new=False, says=""):
  """The next reply takes it, at once after one that failed, and new sessions by new, or while he has set none."""
  whole_, k = name + f"/{level}" * bool(level), setting_("model") or {"key": "model", "value": None}
  if new or k["value"] == "" and model_now(whole_)[0] in [m["name"] for m in models() if not m.get("why")]: sets(k, whole_, "person", lambda: notice(f"New sessions and agents use {whole_} too. Change that in /config"))
  for id in those or [view.id]: run("me.model = {name}", id, says=says or f"/model {whole_}", name=whole_)
  keys.on = ""
  if those: return notice(f"{many(len(those), 'session')} now {'asks' if len(those) == 1 else 'ask'} {name}")
  last = next((a for a in reversed(view.talk.log) if is_a("reply", a)), None)
  if not last or not last.error or last.code or stopped(last) or last.end is None: return
  if (q := next(iter(questions()), None)) and q.talk.id == view.id: answers(q, "Go on")
  else: send("say", text="Go on")
class Finds(Sheet):
  """A list where what he types lights the first row."""
  def type(self, name, said):
    was = self.sought; super().type(name, said); self.at *= self.sought == was
class Model(Finds):
  title, empty, levels, now, hint = "Change the model", "Looking for models", {}, ("", ""), "Search models"
  those = ()  # the sessions for which he chooses, or none for the one in view
  def level(self, m):
    name, level = self.now
    return self.levels.get(m["name"], level if m["name"] == name or level in m["efforts"] else "")
  def shown(self, m): return self.level(m) or m.get("effort") or "default"
  def steps(self, m, by):
    those = levels_of(m)
    sets_level(f"{m['name']} {those[max(0, min(those.index(self.shown(m)) + by, len(those) - 1))]}")
  def found(self):
    those, now, parts = models(), model_now(), re.split(r"[/\s]+", self.sought.lower().strip("/ ")); self.now = now
    came = given("models", 60) is not None; ways_ = show("no model") or [] if came and all(m.get("why") for m in those) else []  # with no model that answers, how he gets one
    those = [*those, *({**a, "efforts": [], "called": (show("called", a["of"]) or a["name"]).partition(",")[0] + " models"} for a in me.accounts if came and a.get("why") and (a.get("who") or not ways_) and (a["of"] == "local" or a["name"] not in {m.get("by") for m in those}))]  # an account with which nobody can sign in yet names no model
    those = [{**m, "called": "Model for small jobs"} if m["name"] == "cheap" and m.get("version") else m for m in those]
    if those and now[0] and now[0] not in [m["name"] for m in those]: those.append({"name": now[0], "kit": "", "efforts": []})
    of_ = lambda m: "More models" if m.get("why") else maker_of(m)
    if self.sought.strip():
      seek = re.compile(".*?".join(map(re.escape, parts)))
      those = sorted((m for m in those if seek.search(f"{m['name']} {m.get('called') or ''} {m.get('version') or ''}".lower())), key=lambda m: (not m["name"].lower().startswith(parts[0]), not basename(m["name"].lower()).startswith(parts[-1]), len(m["name"])))
    else:
      those.sort(key=lambda m: m["name"] != now[0])
      heads = [*dict.fromkeys(map(of_, those))]
      those.sort(key=lambda m: (bool(m.get("why")), heads.index(of_(m)), m["name"] != now[0], m["name"].count("/")))
    called = lambda m: m.get("called") or (m["name"] if self.sought.strip() or m.get("why") else m["name"].partition("/")[2] or m["name"])
    room_, made, group, shared, slim = within() - 8, [], None, [], is_slim()  # shared: what is true of all models of a group stands at its head alone
    at = self.at if self.at in [m["name"] for m in those] else those[0]["name"] if those else ""
    broad = min(max([n for m in those if (n := len(m["name"])) <= 24] or [22]) + 2, room_ * 3 // 5)
    for m in those:
      if not self.sought.strip() and of_(m) != group:
        group = of_(m)
        shared = () if me.parts or m.get("why") and sum(of_(each) == group for each in those) == 1 else set.intersection(*[{*facts_of(each)} for each in those if of_(each) == group])
        made.append(item("", [(group, "dim"), (f"  {', '.join(f for f in facts_of(m) if f in shared)}", "faint")]))
      if me.parts: made.append(self.in_app(m)); continue
      lit, name = m["name"] == at, called(m)
      told_, now_ = ", ".join(facts_ := [f for f in facts_of(m, self.sought.strip()) if f not in shared]), "current  " * (m["name"] == now[0])
      bar_ = lambda left: self.bar(m, lit, left)
      shown = in_room(room_ - 4, *[("bar", bar_(0)), ("name", fitting(name, post="  ", by=tailed)), ("now", (now_, "accent"))] * (not slim), ("bar", bar_), *[("pad", cell("", broad - 2 - measured(name)))] * (not slim),
        ("facts", *[(", ".join(facts_[:n]), "dim") for n in range(len(facts_), 0, -1)], *[fitting(told_, "dim", least=15)] * (not lit)))
      name_ = lettered(tailed(name, room_ - 6) if slim else letters(shown["name"])[:-2], self.sought.strip(), "", "")
      made += item(m["name"], [*name_, (" " * (room_ - 4 - measured(name_)) if slim else "  " + letters(shown["pad"]), "fills"), *(shown["bar"] if slim else shown["now"]), ("  ", ""), *shown["facts"]], [(now_.strip(), "accent")] * bool(now_) if slim else shown["bar"], self.does(m), said=told_ + " per million tokens at list price" * ("$" in told_)),  # a narrow window has the levels of each below its name, so none moves as they open
    return made + ways_ * (not self.sought.strip())
  def in_app(self, m):
    to, facts_ = READY.search(m.get("why") or ""), ", ".join(facts_of(m, self.sought.strip()))
    ways_ = {"ways": [[(show("way", f"orders {to[0]}") or to)[0], "", f"sheet {m['name']}"]]} if to else {"picks": [[each + " effort", "", f"model {m['name']} {each * (each != 'default')}"] for each in levels_of(m)], "picked": self.shown(m) + " effort"} if m["efforts"] else {}
    return item(m["name"], [m.get("called") or m["name"], (" ", "fills"), ("current" * (m["name"] == self.now[0]), "accent")], "", self.does(m), about=m["why"].replace(to[0], "").strip(" .") if to else facts_ + " per million tokens" * ("$" in facts_), **ways_)
  def bar(self, m, lit, room_):
    """How much a model can think: while it is lit each level is a button."""
    if m.get("why") or not m["efforts"]: return []
    has = self.shown(m)
    if not lit: return [(f"  {has} effort", "dim", f"level {m['name']} {has}")]
    pad = " " * (me.width >= 80)
    those = whole_ = [(f"{pad}{each} ", "bold tab" if each == has else "", f"level {m['name']} {each}") for each in levels_of(m)]
    while len(those) > 1 and measured(those) + 7 + 4 * (those != whole_) > room_:  # those near the lit one stay
      those = those[:-1] if 2 * next((k for k, each in enumerate(those) if each[1]), 0) < len(those) else those[1:]
    lo = whole_.index(those[0]); hi = lo + len(those)
    return [("effort ", "dim"), *[("… ", "faint", whole_[lo - 1][2])] * (lo > 0), *those, *[("… ", "faint", (whole_[hi:] or whole_)[0][2])] * (hi < len(whole_))]
  def does(self, m):
    if m.get("why"): return [("enter", "sign in" if signs_in(m) else f"run {to[0]}" if (to := READY.search(m["why"])) else "say why", lambda: self.readies(m))]
    whole_ = "/".join(filter(None, (m["name"], self.level(m))))
    takes = lambda *new_: takes_model(m["name"], self.level(m), self.those, *new_)
    return [("enter", f"use {short(whole_, 30)}", takes), *[("left right", "effort", lambda: self.steps(m, 1)), ("left", "", lambda: self.steps(m, -1)), ("right", "", lambda: self.steps(m, 1))] * bool(m["efforts"]),
      ("ctrl+s", "also for new sessions", lambda: takes(True))]
  def readies(self, m):
    """What makes a model ready stands as a command in the reason why it is not."""
    if to := READY.search(m["why"]): keys.on = ""; order(to[0])
    else: notice(f"{m['name']}: {m['why']}", "warn", 30)
@press("level", tip="click to set this effort")
def sets_level(to):
  v, (name, _, level_) = one("Model"), to.rpartition(" ")
  v.at, v.levels = name, {**v.levels, name: level_ * (level_ != "default")}
def levels_of(m): return ["default"] * (not m.get("effort")) + m["efforts"]  # or it has its name
READY = re.compile(r"/[a-z_]+( [\w-]+)*")
def account_of(m): return next((a for a in me.accounts if a["name"] == m.get("by")), {})
def service_of(m): return account_of(m).get("of", m["kit"])
def maker_of(m): return show("maker", m["name"].split("/")[0] if "/" in m["name"] else service_of(m) or "yours")
def signs_in(m): return "called" in m and m["why"][:13] == "not signed in" and READY.search(m["why"])
def facts_of(m, alone=False):
  """What a list says of a model: what its short name means now and what it holds, or needs first. alone: no heading names its maker."""
  if m.get("why"): return ["not signed in yet" if signs_in(m) else f"not ready: {m['why']}"]
  by_ = m.get("by") or m["kit"]
  return [*filter(None, (maker_of(m) * bool(alone and (of := service_of(m)) and of not in m["name"] and "/" not in m["name"]), ("named cheap, now " if "called" in m else "the model for small jobs, now ") * (me.width >= 60) + basename(m["version"]) if m["name"] == "cheap" and m.get("version") else m.get("version"), f"account {by_}" * bool(by_ and by_ not in m["name"].split("/") and (sum(a["of"] == by_ for a in me.accounts) > 1 or by_ != service_of(m))), f"{size(m['window'])} context" if m.get("window") else "", "${:g} in, ${:g} out".format(*m["price"]) if any(m.get("price") or ()) else ""))]
@press("model", tip="click to use this one")
def _(rest_): takes_model(*rest_.split(" "), those=one("Model").those if keys.on == "Model" else ())
@command
def model_(name: "model" = ""):
  """Change the model, and how much it thinks."""
  takes_model(name) if name else show_view("Model")
key("f2")(model_)


away = types.SimpleNamespace(rows=[], asked=False, tells=False)
@on("goes")
def leaves_it(*_):
  """He looks elsewhere or closes this window: what each session cost by now tells later what it did meanwhile."""
  note("left", {"at": me.now, "cost": {s["id"]: s.get("cost", 0) for s in stands.values()}})
def comes_back():
  """What ended meanwhile and he saw in no other window, the largest work first."""
  if not (had := me.notes.get("left")): return
  size_ = lambda s: (s.get("cost", 0) - had["cost"].get(s["id"], 0), s["last"] - max(s["born"], had["at"]))
  away.rows = sorted((s for s in stands.values() if s["does"] in ("rests", "ended") and unread(s) and s["since"] > had["at"]), key=size_, reverse=True)
  opens("away", shuts_away if away.rows else None)
def shuts_away():
  away.rows = []; opens("away")
on("focused")(lambda here_: comes_back() if here_ else leaves_it())
@on("view")
def _(id):
  if not away.asked: away.asked, away.tells = True, not me.touched; comes_back()
class Returned(View):
  """What ended while he was away stands over the input until he sends something or presses esc."""
  def stands(self):
    if away.tells and not before(me.began + 2):  # what a kill took along has ended by then
      away.tells = False
      if works_here() and one_face() and any(a.at < me.began - 1 for a in running()): notice("The work went on while no window was open, and nothing is lost", "dim", 12)
    return bool(away.rows)
  def draw(self):
    fit = max(3, me.height // 6)
    row_ = lambda s: text((name_of(s["id"]), ""), (f"  {short(unmarked((s.get('said') or {}).get('text', '')), me.width)}", "dim"), lead=icon("done"), right=(f"  {clock(s['since'])}", "faint"), cut=True, on=f"goes {s['id']}")
    return column(plate(column(text(("While you were away", "bold"), (f"  {many(len(away.rows), 'session')} ended", "dim"), right=("esc", "faint", "key esc")), *[row_(s) for s in away.rows[:fit]], text((f"{len(away.rows) - fit} more", "dim"), on="view sessions") if len(away.rows) > fit else None), "quiet", edge="bar", style="dim"), "")


HELP = """Write
enter|Send, or answer the question above
shift+enter|Start a new line
up|Earlier messages, or edit a waiting one
right|Accept the gray suggestion
tab|Complete the selected name
ctrl+y|Write Python instead of a message
ctrl+s|Put the draft aside, or bring it back
ctrl+g|Edit the draft in your editor
/|Run a command
@|Mention a file or a session
$|Use a skill
Scroll and search
pageup|Scroll up half a page
end|Go to the latest message
ctrl+f|Find in this session
ctrl+r|Search what you sent
Navigate
ctrl+p|Search commands, sessions and settings
esc|Close what's open
alt+left|Go back, like the back button of a mouse
alt+right|Go forward. As you write, accept the next gray word
ctrl+n|Start a new session
ctrl+b|Show or hide the sidebar
Control the agent
esc esc|Stop everything that's running
ctrl+z|Pause the agent, or let it continue
ctrl+c|Dismiss the question or clear the draft. Twice closes the window
f2|Change the model
f4|See what's in the context
f6|Change the settings
f7|Update this window to the latest version
ctrl+d|Close this window. Running work continues"""
def begins_command(c, was=""):
  was, keys.on = was or keys.on, ""
  if any(w["must"] for w in c["words"]): show_view("Words", of=c, was=was)
  else: order(f"/{c['name']}")
key("f3")(lambda: begins_command(command_of("effort")))
SIGNS = (("asks", "Waiting for your answer"), ("paused", "Paused"), ("failed", "Failed"), ("stuck", "Stuck, and needs you"), ("warns", "Works, but not as you set it"), ("stop", "Click to stop"), ("done", "Done"), ("unread", "Has something you haven't read"), ("folded", "Click to open or close a row"), ("close", "Click to close"))
class Help(Sheet):
  title, hint, lines = "Help", "Search keys and commands", 99
  def rows(self):
    made, known = [], set()
    row_ = lambda name, what: item(name, [(f"{keyed(name):<15}", ""), (f"  {what}", "dim")], does=[("enter", "use it", lambda: (setattr(keys, "on", ""), [strikes("type", name) if len(name) == 1 else strikes(each) for each in name.split()]))])
    for line in HELP.split("\n"):
      name, _, what = line.partition("|")
      known.add(name)
      made.append(row_(name, what) if what else item("", (name, "bold")))
    own = [(name, those[-1][1].__doc__) for (sort, name), those in doors.items() if sort == "key" and name not in (*known, "paste") and those[-1][0] != "furb" and those[-1][1].__doc__]
    if own: made += [item("", ("From kits", "bold")), *[row_(name, what.splitlines()[0].rstrip(chr(46))) for name, what in own]]
    made += [item("", ("Signs", "bold")), item("sign runs", [(spin(), "accent turns aside"), (f"{'':<14}  Working", "dim")]), *[item(f"sign {name}", [(f"{icon(name)[0].strip():<15}", f"fills {icon(name)[1]}"), (f"  {what}", "dim")]) for name, what in SIGNS]]
    kits_of = {}
    for c in all_commands(): kits_of.setdefault(c.get("kit", ""), []).append(c)
    for kit_, those in kits_of.items(): made += [item("", (title_of(kit_) if kit_ else "Commands", "bold")), *[item(f"/{c['name']}", [(f"/{c['name']:<14}", ""), (f"  {c['about']}", "dim")], (" ".join(f"{w['name']}" if w["must"] else f"[{w['name']}]" for w in c["words"]), "faint"), [("enter", "do it", lambda c=c: begins_command(c))]) for c in sorted(those, key=lambda c: c["name"])]]
    return made
@command
def help_(words_=""):
  """See every key and command."""
  show_view("Palette" if me.parts else "Help", sought=words_)  # the menus of an app say its keys
key("f1")(help_)
@draws("deeds")
def deeds(below):
  made = [deed(f"Answer {q.talk.name}", lambda q=q: goes_to(q.talk.id), about=short(unmarked(q.text)), group="Waits for you", says="open") for q in {q.talk.id: q for q in questions()[::-1]}.values()][::-1]
  stands_, own_ = dict(zip(("model", "effort"), model_now())), {name for sort, name in doors if sort == "command"}
  every = sorted(all_commands(), key=lambda c: (c["name"] not in own_, nth(FIRST, c["name"], 99), c.get("kit") or "furb", c["name"]))
  for c in every:
    if show("usable", c["name"]) is False or me.parts and c["name"] == "help": continue
    made.append(deed(phrase(c["about"]), lambda c=c: begins_command(c, "Palette"), f"/{c['name']}", c["about"], key_for(c["name"]), "Here" if c["name"] in own_ else "More", stands_.get(c["name"], ""), edits=c["words"] and (lambda c=c: show_view("Words", of=c, was="Palette"))))  # tab asks for the words that it can do without
    if c["name"] == "cd" and not me.parts: made.append(deed("Hide the sidebar" if breadth() else "Show the sidebar", lambda: doors["key", "ctrl+b"][-1][1](), about="Sessions, accounts and context", key="⌃B"))
  if not me.parts: made.append(deed("Edit the draft in your editor", lambda: do("editor", whole()), about="Opens it in $EDITOR. Save and close to bring it back", key="⌃G"))
  if place.key: made.insert(len(questions()), deed("Go to the latest message", lambda: doors["key", "ctrl+end"][-1][1](), about="Scroll to the end", key=keyed("ctrl+end")))
  others = [deed(told_apart(s), lambda s=s: goes_to(s["id"]), about=f"Session in {homed(s['folder'])}   {doing(s)}", group="Sessions", now_=HOW.get(does(s), ""), says="open", sign=sign(s)) for s in stands.values() if not is_here(s) and s["does"] != "ended"]
  at = next((n for n, each in enumerate(made) if each.group == "More"), len(made))
  return [*made[:at], *others, *made[at:]]
@draws("usable")
def usable(below, name):
  """Whether a command would do something now, None for one that this window lacks, which no list then names."""
  return at_work() if name == "stop" else bool(held_now()) if name == "resume" else name != "pause" or not is_held("")
def deed(name, does, slash="", about="", key="", group="Here", now_="", says="run", sign=None, edits=None):
  """A row of ctrl+p."""
  return types.SimpleNamespace(name=name, does=does, slash=slash, about=about, key="" if me.parts else key, group=group, now=now_, says=says, sign=sign, edits=edits, lit=set())
def fits_word(word_, each):
  """How well his word fits a thing, 0 for best, and where in its name, or None."""
  low, own_ = each.name.lower(), re.escape(word_)
  m, more_ = re.search(rf"\b{own_}", low), bool(each.slash)  # the name of a command counts before what stands in the text on it
  if each.slash[1:].lower().startswith(word_): return 0, range(*m.span()) if m else ()
  if m: return more_ + m.start() / 100, range(*m.span())
  if any(old.startswith(word_) and new == each.slash[1:] for old, new in OLDER.items()): return 0.7, ()
  if (at := low.find(word_)) >= 0: return 1 + more_ / 2, range(at, at + len(word_))
  if word_ in each.slash.lower(): return 1.6, ()
  if re.search(rf"\b{own_}", f"{each.about} {each.now}".lower()): return 3, ()
  if len(word_) > 1 and (m := re.search(r"\b" + "(?:.*?)".join(f"({re.escape(c)})" for c in word_), low)): return 4 + (m.end() - m.start()) / 100, [m.start(k) for k in range(1, len(word_) + 1)]
class Palette(Finds):
  title, over, hint = "Go to", True, "Search commands, sessions and settings"
  def arrives(self, those): self.places = {}  # its heads come from his letters, so no row moves
  def found(self):
    every, said = show("deeds") or [], self.sought.strip()
    if not said:
      last = [each for name in used.used[:4] for each in every if each.slash == f"/{name}"]
      for each in last: each.group = "Recent"
      return self.drawn_rows(sorted(every, key=lambda each: (each.group != "Waits for you", nth(last, each, 9), each.group != "Here")))
    words_, got = said.lower().split(), []
    every += [deed(k.get("title") or k["key"], lambda k=k: show_view("Config", sought=k["key"]), "", f"{k['key']}  {k['about'].split(chr(10))[0]}", group="Settings", now_=ended_(in_words(k, k["value"]), 24)) for k in settings_()]
    for each in every:
      fits = [fits_word(w, each) for w in words_]
      if None in fits or each.slash == "/find" and not "find".startswith(words_[0]): continue  # the row at the end finds these very words
      each.lit, each.group = {n for _, places_ in fits for n in places_}, "Commands" if each.group in ("Here", "More") else each.group
      got.append((sum(score for score, _ in fits) + 2 * (each.group == "Settings") - 0.3 * (each.slash[1:] in FIRST) - 0.5 * (each.slash[1:] in used.used), max(score for score, _ in fits), each))
    near_, other, loose = [sorted((g for g in got if (g[1] >= 2) + (g[1] >= 4) == n), key=lambda g: g[0]) for n in range(3)]
    got = [each for _, _, each in sorted([*near_, *other[:max(0, 5 - len(near_))]], key=lambda g: g[0])]  # words of `about` bring a crowd
    kinds = [*dict.fromkeys(each.group for each in got)]
    got.sort(key=lambda each: kinds.index(each.group))
    got += deed(f"Find “{short(said, 30)}” in this session", lambda: find_(said), "/find", "Search from the end", "⌃F", "With these words"),
    if not draft.text: got.append(deed(f"Write “{short(said, 30)}” to {view.talk.name or 'furb'}", lambda: fills(said), "", "Puts it into the input without sending it", "", "With these words"))
    for _, _, each in loose[:max(0, 5 - len(near_) - len(other))]: each.group = "Similar"; got.append(each)
    for path, _ in values({"type": "path"}, said)[:3] if len(said) > 1 else []:
      got.append(deed(tailed(path, min(30, me.width - 20)), lambda path=path: adds(f"@{path} "), about=f"Mentions {path} in your message", group="Files", says="mention it"))
      got[-1].lit = {*places_of(said, got[-1].name)}
    return self.drawn_rows(got)
  def drawn_rows(self, those):
    room_, made, group = within() - 8, [], None
    slashes = 0 if is_slim() else min(15, max((len(each.slash) for each in those), default=0) + 2)
    for each in those:
      if each.group != group: group = each.group; made.append(item("", (group, "warn" if group == "Waits for you" else "dim")))
      wide = room_ - slashes * bool(each.slash) - (6 if is_slim() else 13) - 2 * bool(each.sign)  # with none its value has it all
      now_ = short(each.now, max(6, wide - measured(each.name) - 2))
      name_ = lettered(short(each.name, wide - (measured(now_) + 2) * bool(now_)), each.lit, "", "") + [(f"  {now_}", "dim")] * bool(now_)
      does_ = lambda each=each: (setattr(keys, "on", ""), each.does())
      made.append(item(each.slash or each.name, [each.sign, *name_], [(each.slash.ljust(slashes) * bool(each.slash), "faint"), (f"{each.key:>7}", "faint")] * (not is_slim()), [("enter", each.says, does_), *[("tab", "edit", each.edits)] * bool(each.edits)], said=f"{each.about} {each.slash} {each.key}".strip() if is_slim() else each.about))  # a narrow row is all name
    return made
THINKS = {"default": "The model decides", "none": "No thinking, answers right away", "minimal": "Barely thinks, answers fastest", "low": "Thinks a little, answers quickly", "medium": "Thinks a while, takes longer", "high": "Thinks hard, takes long", "xhigh": "Thinks harder, takes much longer", "max": "Thinks as much as it can, slowest"}
class Words(Sheet):
  """What a command can be told: what completes its word, or his own words."""
  slash, of = True, None
  def found(self):
    c, said = self.of, self.sought.strip()
    self.title, w = phrase(c["about"]), c["words"][0]
    those = [g for g in values(w, self.sought) if said.lower() in g[0].lower()][:200]
    self.hint = Sheet.hint if those or said else "Type a value, then press enter"
    now_ = (model_now()[1] or "default") if c["name"] == "effort" else None
    self.at = self.at or now_ or ""
    wide = min(max((measured(g[0]) for g in those), default=0), me.width // 2) + 2
    made = [item(name, [*lettered(short(name, wide - 2), said, ""), (" " * max(2, wide - measured(name)), ""), ("current  " * (name == now_), "accent"), (about, "dim")], "", [("enter", "select", lambda name=name: self.gives(name))], said=c["about"]) for name, about in those]
    if said and said not in [g[0] for g in those]: made.append(item("as typed", f"Use “{short(said, 40)}” as typed", "", [("enter", "select", lambda: self.gives(said))], said=c["about"]))
    self.empty = NO_LEVELS if now_ is not None else "Type a value, then press enter"
    return made
  def gives(self, value): keys.on = ""; order(f"/{self.of['name']} {value}")
key("ctrl+p")(lambda: show_view("Palette"))

class Menu(View):
  floats, those, pick, was, over = True, [], 0, "", property(lambda self: (v := one(self.was)) and v.over)
  def stands(self): return bool(self.those) and keys.on == "Menu"
  def draw(self):
    """What has no act is the name of the thing, and lies over that. What stops or removes is red."""
    wide = min(64, me.wide, max(measured(what) for what, _ in self.those) + 8)
    x, y = self.at
    rows = [text((what[:1].upper() + what[1:] if f else what, "dim" if not f else "bad" if what.split(" ")[0].lower() in "stop remove retire drop end delete archive".split() else ""), right=[(" esc  ", "dim")] if not f else None, lead="  ", cut=bool(f), fill="mark" if n == self.pick else "", on=f"picks {n}" if f else "") for n, (what, f) in enumerate(self.those)]
    return above(max(0, min(x, me.wide - wide)), max(0, min(y + bool(self.those[0][1]), me.height - tall(column(*rows), wide) - 2)), plate(column(*rows), "float", soft=False, pad=0), wide)
  def keys(self): return [("enter", "do it", lambda: self.picks(self.pick)), *self.turning(up=-1, down=1, wheelup=-1, wheeldown=1), *self.closing()]
  def moves(self, by):
    self.pick = (self.pick + by) % len(self.those)
    if not self.those[self.pick][1]: self.moves(by)
  def type(self, name, said): self.ends(); return False
  def picks(self, n):
    for _, f in self.those[n:n + 1]: self.ends(); f()  # or it is gone
  def ends(self): self.those, keys.on = [], self.was
press("picks")(lambda n: one("Menu").picks(int(n)))
@on("menu")
def _(name, x, y):
  """What a kit or furb offers on a thing, and in a list what the keys do with that row."""
  sort, _, rest_ = name.removeprefix("tell ").partition(" ")
  m = one("Menu")
  if m.stands(): m.ends()
  those = [(what, act and as_kit(kit_, act)) for kit_, f, _ in doors.get(("menu", sort), []) for what, act in guarded(kit_, f"the menu of {sort}", f, rest_) or []]
  i = sort == "sheet" and isinstance(v := holder(), Sheet) and next((i for i in v.rows() if i.name == rest_), None)
  if i: v.at = rest_; those += [(what, f) for _, what, f in i.does if what]
  titled_ = called(s) if sort in ("goes", "near", "needs", "acts", "sheet") and (s := session_of(rest_)) else short(letters(two_sides(i.left, "")[0]).strip().partition("  ")[0], 40) if i else ""
  if any(f for _, f in those): those = [(titled_, None)] * bool(titled_ and those[0][1]) + those
  else: those = [(view.talk.name or "This session", None), ("copy the last answer", copy_), ("find in this session", seeks), ("what's in the context", context_), ("all commands", lambda: show_view("Palette"))]
  m.was, m.those, m.pick, m.at = keys.on, those, next(n for n, (_, f) in enumerate(those) if f), (x, y)
  keys.on = "Menu"
