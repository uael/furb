"""/changes is what the work changed, line by line, with what was said there."""
me.parts = getattr(me, "parts", False)  # an app draws each part itself, and the window of a terminal the page
try: edged
except NameError: edged = lambda ink: {"style": ink, "edge": "bar"}  # furb 0.5.0, which has none
own = state("changes", at="", mark="", folded={}, order="path", notes={}, since="HEAD", field=None, leads="", chosen=[])  # folded: whether, for each file that he folded or opened. leads: the place to which he goes
talk_ = state("talks", settled={}, of={})  # each place whose talk he settled, with its last row by then, and each open one as placed() has it
made = types.SimpleNamespace(key=None, got=None, by=None, files={}, all=types.SimpleNamespace(more=0, less=0), lines=[], at={}, top="", prefix="")  # the page as lines, worked out once for each look at git
WHOLE, HALF = 3000, 60  # so many lines stand open by themselves, and the columns that each of two sides needs
ORDERS = {"path": lambda f: 0, "size": lambda f: -f.more - f.less, "newest": lambda f: -f.at}
SIGNS, LETTERS = {"+": "good", "-": "bad"}, {"A": "good", "D": "bad", "R": "accent", "M": "dim"}

def folder_(): return view.talk.state.get("cwd") or me.folder
def seen():
  """What git says of the folder of the session. Where no git holds that, as in a folder of many projects, of the one in which it wrote last."""
  own_ = folder_()
  for at in [own_, *wrote_in()]:
    got = look("git", "changed", at, own.since, every=30)
    if got is None or "not a git" not in got.get("why", ""): return got
  return {"why": f"No git holds {homed(own_)}. What the agent changes in a repository below it shows here"}
@still
def wrote_in(): return [*dict.fromkeys(file_of(a).rpartition("/")[0] for a in reversed(view.talk.acts.values()) if a.kind == "write" and a.words and a.end and not a.error)][:40]  # also of what is there no more
def across(): return me.width - 2 * edge()
def several(): return len(made.files) > 1
def listed(): return max(32, across() // 4) if across() >= 92 and several() else 0
def shut(path): return own.folded.get(path, made.all.more + made.all.less > WHOLE)
def paths_(): return [*made.files]
def chosen(): return [path for path in paths_() if path in own.chosen]

def row_(sign, path, key, number=0, said="", old=0, side="", nth=0, mate=None, node=None, file=None): return types.SimpleNamespace(**locals())

@functools.lru_cache(400)
def rows_of(path, body):
  """The rows of a file. Each line knows the side of the hunk that it stands in, since a comment or a text can hold several lines, and one that was only changed what stood there before."""
  rows = []
  for hunk in re.split(r"(?m)^(?=@@ )", body)[1:]:
    head, *lines = hunk.rstrip("\n").split("\n")
    old, new, said = re.match(r"@@ -(\d+)\S* \+(\d+)\S* @@ ?(.*)", head).groups()
    lines, old, new = [one or " " for one in lines if one[:1] != "\\"], int(old), int(new)
    if rows or not lines: rows.append(row_("…", path, f"{path} gap {new}", 0, said))
    before, after = ("\n".join(one[1:] for one in lines if one[0] in signs) for signs in (" -", " +"))
    was, now, begun = 0, 0, len(rows)
    for one in lines:
      if one[0] == "-": rows.append(row_("-", path, f"{path}:{old + was} before", old + was, one[1:], side=before, nth=was))
      else: rows.append(row_(one[0], path, f"{path}:{new + now}", new + now, one[1:], old=old + was, side=after, nth=now))
      was, now = was + (one[0] != "+"), now + (one[0] != "-")
    for left, right in pairs(rows[begun:]):
      if left and right and left is not right: left.mate, right.mate = right.said, left.said
  return rows
def pairs(rows):  # the two sides
  got = []
  for same, those in itertools.groupby(rows, lambda one: one.sign in "… "):
    those = [*those]
    got += [(one, one) for one in those] if same else itertools.zip_longest(*([one for one in those if one.sign == sign] for sign in "-+"))
  return got

def lines():
  got = seen()
  if got and "why" not in got and (got is not made.got or not made.by):
    made.top, made.prefix = got["top"], got["prefix"] if homed(folder_() + "/").startswith(homed(got["top"] + "/")) else "\0"  # no path begins so: each is named whole
    talk_.of = {s.about: talk_.of.get(s.about) or placed(s.about, got) for s in still_open() if s.about in talk_.of or got["now"] > s.at}  # a number of the agent holds in the first look behind it
    own.notes = {key_: placed(f["place"], got) | f for key_, f in own.notes.items()}
    own.field = own.field and placed(own.field["place"], got) | own.field
    if None in [went(f, n, to, got) for f in [*own.notes.values(), *talk_.of.values(), own.field] if f and f["place"] for n in parted(f["place"])[1:] for to in {False, f["red"]}]: got = made.got if ours() else None  # the page of before stands until git said where each line went
    else:
      made.got, made.by = got, [view.id, own.since]
      made.files = {one["path"]: types.SimpleNamespace(**one) for one in got["files"]}
      made.all = types.SimpleNamespace(**{word: sum(one[word] for one in got["files"]) for word in ("more", "less")})
  if got is None or "why" in got: made.key, made.by, made.files, made.lines, made.at = None, None, {}, [], {}; return []
  two = across() - listed() >= 2 * HALF and not me.parts
  if made.key != (key_ := (id(got), two, listed(), own.order, str(own.folded))):
    made.key, made.lines, made.files = key_, [], dict(sorted(made.files.items(), key=lambda one: (ORDERS[own.order](one[1]), one[0])))
    for f in made.files.values():
      made.lines.append((row_("f", f.path, f.path, said=f.name, file=f),))
      if shut(f.path): continue
      if f.kind: made.lines.append((row_(f.kind, f.path, f"{f.path} gap 0", said=f.kind),))
      made.lines += pairs(rows_of(f.path, f.body)) if two else [(one,) for one in rows_of(f.path, f.body)]
    made.at = {one.key: n for n, line in enumerate(made.lines) for one in line if one}
    if own.field: marks_()
  return made.lines

def ours(): return made.by == [view.id, own.since]
def texts(path, got): return next((one["of"] for one in got["files"] if one["path"] == path), [f"{got['base']}:{path}"] * 2)
def placed(at, got):
  """A place for as long as it is open: its number holds in this text of before, with red, or in this one of now."""
  return {"key": at, "place": at, "red": False, "of": at and texts(parted(at)[0], got)}
def went(f, n, to=False, got=None):
  """The number of its line now, or in the text of before, and whether it is that line still. None while git is asked for a look to come."""
  old, new = f["of"][not f["red"]], texts(parted(f["place"])[0], got or made.got)[not to]
  return [n, True] if old == new else look("git", "went", made.top, old, new, n, every=1e9) or (None if got else [n, False])
def place_of(f):
  """Where that stands now which he writes, as the agent names it. An answer stands at its question."""
  if not f["quote"] or not parted(f["place"])[1]: return f["place"]
  path, *ends = parted(f["place"])
  return spot(place(path), *[went(f, n)[0] for n in ends])
def rows_on(f):
  """The rows where it begins and ends. One that shows nowhere stands at its file."""
  path, *ends = parted(f["place"])
  file = next((name for name in made.files if name == path or name.startswith(path + "/")), "")
  was = lambda n: f"{path}:{went(f, n, True)[0]} before" if f["red"] and went(f, n, True)[1] else ""
  return [next((key_ for key_ in (was(n), f"{path}:{went(f, n)[0]}") if key_ in made.at), file) for n in ends]
def marks_():
  if own.field["place"]: own.mark, own.at = rows_on(own.field)
def spot(path, *ends): return f"{path}:" + "-".join(map(str, sorted({min(ends), max(ends)})))
def place(path): return path.removeprefix(made.prefix) if path.startswith(made.prefix) else f"{made.top}/{path}"  # as the agent names it
def parted(about):
  """The file of a place, as git names it, with its first line and its last."""
  path, first, last = re.fullmatch(r"(.+?)(?::(\d+)(?:-(\d+))?)?/?", about, re.S).groups()
  return (path if path[0] == "/" else f"{folder_()}/{path}" if made.prefix == "\0" else made.prefix + path).removeprefix(made.top + "/"), int(first or 0), int(last or first or 0)
def key_at(about): return rows_on(talk_.of.get(about) or placed(about, made.got))[1] if ours() else ""

@still
def spoken(): return [s for s in view.talk.log if isinstance(s, Said) and s.sort == "talk" and s.about.strip("/")]
def kept():
  """Each open talk as (its place now, its messages, what settles it, the text of its line) of the kit that keeps them for all, or None."""
  return kept_in(me.now)
kept_in = functools.lru_cache(1)(lambda now: show("talks"))  # asked in each frame, or nothing asks again
def kept_at(s):
  """The place of the talk that has this message, "" once that is settled, or None when nobody keeps it yet."""
  if kept() is None: return None
  return next((at for at, those, *_ in kept() if any(one_.text[:len(s.text)] == s.text and abs(one_.at - s.at) < 60 for one_ in those)), None if me.now - s.at < 20 else "")
def settled(s): return s.row <= (talk_.settled.get(s.about) or 0) if (at := kept_at(s)) is None else not at
def still_open():
  going = [Said(view.talk, 1 << 60, s.at, me.who, s.line["text"], about=s.line["about"]) for s in sent.values() if s.line["do"] == "say" and s.line.get("about") and s.line.get("in") == view.id]
  return [s for s in [*spoken(), *going] if kept_at(s) is None and not settled(s)]
def talks_at():
  """What was said at each row and is not settled: {its key: {place: those}}."""
  found = {}
  for at, those, *_ in kept() or []:
    if key_ := key_at(at): found.setdefault(key_, {})[at] = [*those]
  for s in still_open():
    if key_ := key_at(s.about): found.setdefault(key_, {}).setdefault(s.about, []).append(s)
  return found

def by_whom(s): return "You" if s.who == me.who else s.who.lstrip("@")
def bare(said): return re.sub(r"\A(> .*\n)+\n", "", said)  # without the lines of which it speaks
def cards(about, those, left=6, acts=False):
  """What was said at a place, with its name where that is not the row above."""
  left *= not me.parts
  if about != place(key_ := key_at(about)) and (":" not in key_ or re.search(r":\d+-\d+$", about)): yield text((about, "faint"), left=left)
  for s in those:
    whole_ = s.left and given("whole", 1e9, row=s.row)  # a row holds 8 kB of it
    said = bare((whole_.get("text") or whole_["words"][2]) if whole_ else s.text)
    yield box(column(text((by_whom(s), "bold" + " you" * (s.who == me.who)), right=("  " + clock(s.at), "faint")), markdown(said)), **edged("you" if s.who == me.who else "line"), left=left)
  if not s.row or settled(s): return
  if s.who[:1] == "@": yield text(*(shine(f"{view.talk.name or 'the agent'} is working on it") if view.talk.state.get("does") in ("works", "waits") else [("no answer here yet", "dim")]), left=left + 2)
  elif me.parts or acts: yield text(("Answer", "accent", f"answers {about}"), ("    ", ""), ("Settle", "accent", f"settles {about}"), left=left + 2)

@draws("talk")
def one_row(below, s):
  """What is said at a place is one row in the page, where the last word of it stands. A press leads there, and unfolds what is settled."""
  if not re.search(r"[/.]", s.about.strip("/")): return below()
  those = [one_ for one_ in spoken() if one_.about == s.about]
  if those and those[-1] is not s: return None
  done, wide = settled(s), folds.get(f"more {s.key}")
  right = [("  ", ""), (many(len(those), "comment") + "  ", "dim"), *[icon("done"), ("settled  ", "dim")] * done, (clock(s.at), "faint")]
  head = text((s.about, "dim" if done else "bold"), (f"  {by_whom(s)}", "dim"), (f"  {short(unmarked(bare(s.text)), 300)}", "dim" if done else ""), lead=icon("open" if wide else "folded"), right=right, cut=True, on=f"more {s.key}" if done or wide else f"talked {s.about}")
  return column("", box(column(head, *cards(s.about, those, 2) if wide else []), edge="none", left=2, inset=2))
def stands(key_):
  """Where he presses, he stands. A comment stays at its line, a message goes along."""
  one("Changes").parks(); own.at, own.mark = key_, ""; return one("Changes")
press("answers")(lambda about: stands(key_at(about)).asks(True, about))
press("settles")(lambda about: stands(key_at(about)).settles(about))
@press("talked", "listed", tip="click to go there")
def _(about): one("Changes").parks(); own.leads = about; show_view("Changes")

@functools.lru_cache(300)
def inked(said, lang): return by_line(code(said, lang))
marks_of = functools.lru_cache(2000)(words_changed)
def pieces_of(one):
  if one.sign == "…": return [(one.said, "dim")]
  inks, look_ = inked(one.side, one.path.rpartition(".")[2])[one.nth], SIGNS.get(one.sign, "")
  if not look_: return [(said, ink or "dim") for said, ink in inks]
  marks = [] if one.mate is None else marks_of(one.said, one.mate)[0] if one.sign == "-" else marks_of(one.mate, one.said)[1]
  if len(marks) < 2: return [(said, f"{look_} {ink}".strip()) for said, ink in inks]
  new = itertools.chain.from_iterable([bool(mark)] * len(said) for said, mark in marks)
  return [("".join(those), f"{look_} bold" if on_ else ink) for said, ink in inks for on_, those in itertools.groupby(said, lambda _: next(new, False))]
def code_row(one, on_, old=False, **more):
  if not one: return text("", **more)
  number, sign = one.old if old and one.sign == " " else one.number, {"-": "−"}.get(one.sign, one.sign)
  return text(*pieces_of(one), lead=[(f"{number or '':>5} ", "accent aside" if on_ else "faint aside"), (sign + " ", SIGNS.get(one.sign, "dim") + " aside")], role="code", cut=not on_, most=max(3, me.height // 4),
    fill="mark" if on_ else {"+": "plus", "-": "minus"}.get(one.sign, ""), on=f"change {one.key}", **more)
def counts(f):
  return [(f"  +{f.more:,}" if f.more else "", "good"), (f"  −{f.less:,}" if f.less else "", "bad")]

def now_of(line): return line[-1] or line[0]
def side_of(line): return own.at[-7:] == " before" and line[0] or now_of(line)
def named(f, lit=True, far=0): *at, name = f.path.split("/"); return [(name, "bold" * lit), ("  " + "/".join(at[far:]), "faint")]

def noted(draft):
  _, key_, note = draft
  return box(column(text(("You", "bold"), right=("not sent yet", "accent")), text((note["text"], ""))), edge="bar", style="warn", left=6, on=f"noted {key_}")

class Changes(Page):
  first, tall, lit, rolled, beside, tools, field = 0, [], "", [[0], 0], True, ("s", "c", "p", "/", "o"), property(lambda self: own.field)
  def here(self): return made.at.get(own.at, made.at.get(re.sub(r":\d+( before)?$| gap \d+$", "", own.at), 0))
  def one(self): return side_of(lines()[self.here()])
  def drafts(self): return [(rows_on(f)[1], key_, f) for key_, f in own.notes.items() if key_ != (own.field or {}).get("key")]
  def said(self): return talks_at().get(self.one().key, {})
  def goes(self, n, top=False):
    if not made.lines: return
    own.at = side_of(made.lines[(n := max(0, min(n, len(made.lines) - 1)))]).key
    if top: self.first, own.mark, self.led = n, "", [me.now, self.one().path]
  def moves(self, by, wide=False):
    if wide and self.one().sign == "f":
      paths, own.mark = paths_(), ""
      to = paths[max(0, min((n := paths.index(self.one().path)) + by, len(paths) - 1))]
      own.chosen = [*{*own.chosen, paths[n], to}]
      return self.goes(made.at[to])
    own.mark = (own.mark or own.at or self.one().key) if wide else ""
    self.goes(self.here() + by)
  def picked(self):
    """The lines that the next word is about: the one where he stands, or all from the mark to it."""
    at, mark = self.here(), made.at.get(own.mark, self.here())
    return [one for one in map(side_of, made.lines[min(at, mark):max(at, mark) + 1]) if one.path == self.one().path and one.number] or [self.one()]

  def draw(self):
    if not lines(): return middle(self.none())
    if own.leads: self.leads()
    rows, at, high, said = lines(), self.here(), max(3, me.room), talks_at(); all_ = len(rows)
    tall = lambda n: me.laid.get(f"changes {now_of(rows[n]).key}", 1)
    self.first = min(self.first, at)
    while self.first < at and sum(map(tall, range(self.first, min(at + 3, all_)))) > high: self.first += 1
    while self.first and sum(map(tall, range(self.first - 1, min(self.first + high, all_)))) <= high: self.first -= 1  # nothing stays empty below the last one
    end, used = self.first, 0
    while end < len(rows) and used < high: used += tall(end); end += 1
    marked = {one.key for one in self.picked()} if own.mark else {self.one().key}
    drawn = [[f"changes {now_of(line).key}", self.line(n, line, marked, said, n == at)] for n, line in enumerate(rows[self.first:end], self.first)]
    if self.tall != (now_ := [*map(tall, range(self.first, end))]): self.tall = now_; again(0.05)  # the painter has said how tall they are
    beside_ = [self.files(high), text("", w=2)] if listed() else []
    return column(paged(self.head()), "", row(*beside_, ["f", {"top": 0, "grow": True}, drawn], left=edge(), inset=edge(), grow=True), grow=True)
  def none(self):
    had = seen()
    why = had and had.get("why")
    if not (why or made.by): return text(*shine("Looking at what changed"))
    wrote = [text(homed(path), cut=True, on=f"changed {path}") for path in show("altered") or {} if why or not path.startswith(had["top"] + "/")]
    said = "The changes do not show." if why else f"Nothing changed in {had['top'].rpartition('/')[2]} since {self.begun()}{', but elsewhere:' if wrote else '.'}"
    return column(text((said, "bold")), "", *[text((why or "", "dim")), ""] * bool(why), *map(noted, [] if why else self.drafts()), self.written() if own.field else column(*wrote[:me.height // 2]), w=me.width - 4)
  def head(self):
    head_ = text(("Changes  " * (not me.parts), "bold"), (many(len(made.files), "file"), "dim", "key /" * (several())), *counts(made.all), (f"  in {homed(made.top)}" * (made.prefix == "\0") or f"  since {self.begun()}" * (me.width >= 80), "faint"),
      right=way_out((f"{self.here() + 1} of {len(made.lines)}", "faint")), lead="  ", cut=True)
    return column(head_, "", self.sorts()) if several() and not listed() and not me.parts else head_
  def sections(self):
    if not lines(): return [["", None, [self.none()]]]
    if own.leads: self.leads(); self.lit, self.led = own.at, [me.now, self.one().path]
    at, said, where = made.lines[self.here()], talks_at(), own.field and own.field["place"]
    marked = {one.key for one in self.picked()} if where else {self.lit}
    there, all_ = {own.at, *said, *(at for at, *_ in self.drafts())}, [["", None, [self.written()]]] if where == "" else []
    for n, line in enumerate(lines()):
      one, = line
      if one.key in marked or one.key in there: one.node, node = None, self.line(n, line, marked, said, line is at and bool(where))
      else: node = one.node = one.node or self.line(n, line, marked, said, False)
      if one.sign == "f": all_.append([one.path, node, []])
      else: all_[-1][2].append(node)
    return all_
  def fills(self, said): own.field = own.field and own.field | {"text": said}
  def spans(self, first, last): stands(last); own.mark = first * (first != last); self.asks(False)
  def begun(self): return "the last commit" if own.since == "HEAD" or (made.got or {}).get("file") else own.since

  def line(self, n, line, marked, said, here):
    one, half = now_of(line), (across() - listed() - 4) // 2
    keys_ = dict.fromkeys(side.key for side in line if side)
    on_ = marked.intersection(keys_)
    fill_ = "mark" if on_ else ""
    if one.file:
      f, closed, (folder, _, name) = one.file, shut(one.path), one.said.rpartition("/")
      talks_ = closed * len(said.get(f.path, ()))
      node = text((folder + "/" * bool(folder), "dim"), (name, "bold"), (f"  {many(talks_, 'talk')}" * bool(talks_), "dim"), right=counts(f), lead=icon("picked" if f.path in own.chosen else "unpicked") if chosen() else icon("folded" if closed else "open", "accent" if on_ else "faint"), cut=True, fill=fill_, on=f"change {one.key}")
    elif one.sign == "image": node = row(text("      … ", w=8, on=f"change {one.key}", fill=fill_), box(picture(f"{made.top}/{one.path}", "open the image"), edge="none", grow=True))
    elif len(line) == 2: node = row(code_row(line[0], line[0] and line[0].key in marked, old=True, w=half), text("", w=2), code_row(line[1], line[1] and line[1].key in marked, w=half))
    else: node = code_row(one, bool(on_))
    most = max(6, me.room - 8 if here else me.room // 3)
    told_ = [x for key_ in keys_ for place_, those in said.get(key_, {}).items() for x in cards(place_, those, acts=len(said[key_]) > 1)]
    notes = [noted(one_) for one_ in self.drafts() if one_[0] in keys_]
    below = [column(*told_, most=most, tail=True)] * bool(told_) + notes + ([self.written()] if here and own.field else [])
    air = [""] * bool(not one.file and n + 1 < len(made.lines) and now_of(made.lines[n + 1]).file)
    return column(node, *below, *air)
  def written(self):
    f = own.field
    return box(column(text((f["title"].replace(f["place"], place_of(f)), "bold")), edit(f["begun" if me.parts else "text"], f["caret"], hint=f["hint"], most=max(3, me.height // 3))), edge="bar", style="accent", left=6)
  def sorts(self):
    return text(*[(f"  {name.capitalize()}  ", "bold tab" if name == own.order else "dim", f"sorts {name}") for name in ORDERS])
  def sorts_by(self, name): self.parks(); own.order = name; lines(); self.goes(0, top=True)
  def files(self, high):
    path, high = self.one().path, high - 2
    at = paths_().index(path)
    if self.rolled[0] != (now_ := [high, at, own.order]): self.rolled = [now_, max(at - high + 1, min(self.rolled[1], at))]  # his file shows
    self.rolls(0)
    return column(self.sorts(), "", *[text(*named(f, f.path == path, -1), lead=(f.letter + " ", LETTERS[f.letter]), right=counts(f), cut=True, fill="mark" if f.path == path else "", on=f"listed {place(f.path)}")
      for f in [*made.files.values()][self.rolled[1]:][:high]], w=listed() - 2, on="tell listed")
  def rolls(self, by): self.rolled[1] = max(0, min(self.rolled[1] + by, len(made.files) - self.rolled[0][0]))

  def asks(self, ask, about=""):
    """A field at the row where he stands. What he asks goes at once, and a comment waits until he sends all of them."""
    if own.field: return notice("send or leave this first", "warn", 4)
    if ask and not about and (paths := [*map(place, chosen())]): return self.begins(f"Ask about {many(len(paths), 'file')}", "", paths[0], quote=f"About {', '.join(paths)}:")
    those, said = self.picked(), self.said()
    new = [one for one in those if one.sign in "+ "] or those
    path, red = place(new[0].path), new[0].sign == "-"
    if not ask and (had := next((key_ for key_, f in own.notes.items() if rows_on(f) == [new[0].key, new[-1].key]), "")): return presses(f"noted {had}")
    at = about or ask and not own.mark and max(said, key=lambda one_: said[one_][-1].at, default="") or (spot(path, *[one.number for one in new]) if new[0].number else path)
    own.at, own.mark = those[-1].key, those[0].key
    quote = "" if ask and (about or at in said) else "\n".join(f"> {'− ' * (one.sign == '-')}{one.said[:200]}" for one in those[:24])
    self.begins(f"{'Answer' if at in said else 'Ask'} at {at}" if ask else f"About {at}", "" if ask else "Say what should change", at,
      {} if quote else talk_.of.get(at, {}), ask=ask, red=bool(quote) and red, quote=quote)
  def begins(self, title, hint, at="", known={}, **more): own.field = placed(at, made.got) | known | dict(key=str(me.now), ask=True, quote="", text="", begun="", caret=0, order=None, title=title, hint=hint or "It is sent at once, and the answer stands here") | more
  def commits(self):
    paths = [*map(place, chosen())]
    self.orders(f"Commit {', '.join(paths) or 'all of these changes'}", "message", f"Commit these {len(paths)} files" if paths[1:] else "")
  def requests(self): self.orders("Push and open a pull request", "title")
  def orders(self, what, word, short_=""): self.begins(f"{short_ or what}. With what {word}?", "Nothing lets the agent write it", order=[what, word])
  def takes(self):
    if not own.field["ask"]: return self.parks()
    f, said = own.field, own.field["text"].strip()
    if f["order"]: what, word = f["order"]; send("say", text=f"{what} with this {word}: {said}" if said else f"{what}, with a {word} that says what it is for."); keys.on = ""
    elif said: self.says(f)
    own.field, own.mark, own.chosen = None, "", []
  def parks(self):
    if (f := own.field) and not (f["order"] and f["text"].strip()):
      own.field, own.mark, own.notes = None, "", {k: v for k, v in (own.notes | {f["key"]: f}).items() if v["text"].strip()}
  def says(self, one):
    at = place_of(one)
    if one["quote"]: talk_.of = talk_.of | {at: placed(at, made.got)}
    send("say", text=f"{one['quote']}\n\n" * bool(one["quote"]) + one["text"].strip("\n").rstrip(), about=at)  # the lines, since a repair above moves them
  def sends(self):
    """Each comment as a message at its place. All in one step wake the agent once."""
    for note in sorted(own.notes.values(), key=lambda note: made.at.get(rows_on(note)[1], 0)): self.says(note)
    notice(f"sent {many(len(own.notes), 'comment')}", "good", 4)
    own.notes, keys.on = {}, ""
  def settles(self, about=""):
    said, ends = self.said(), {at: settle for at, _, settle, _ in kept() or []}
    for at in [about] if about else said: ends.get(at, bool)(); talk_.settled = talk_.settled | {at: min(said[at][-1].row, view.talk.last)}
  def folds(self, path): own.folded, own.at = own.folded | {path: not shut(path)}, path
  def chooses(self, path): own.chosen, own.at = [*{*own.chosen} ^ {path}], path
  def files_by(self, by):
    paths = paths_()
    self.goes(made.at[paths[(paths.index(self.one().path) + by) % len(paths)]], top=True)
  def seeks(self, by):
    if by > 0 and shut(self.one().path): self.folds(self.one().path)
    rows, own.mark = lines(), ""
    changed_ = lambda n: any(one and one.sign in "+-" for one in rows[n])
    n = next((n for n in range(self.here() + by, len(rows) if by > 0 else -1, by) if changed_(n) and not changed_(n - 1) or (one := now_of(rows[n])).file and shut(one.path)), None)
    if n is None: notice(f"no change {'below' if by > 0 else 'above'} this one", "dim", 3)
    else: self.goes(n)
  def leads(self):
    """To the place of a talk that he pressed in the page. What the changes hold no more unfolds there."""
    about, own.leads = own.leads, ""
    s = next((s for s in reversed(spoken()) if s.about == about), None)
    at = s and kept_at(s) or about
    if path := re.sub(r":\d+$", "", key_at(at)):
      if shut(path): self.folds(path); lines()
      own.at = key_at(at)
      if own.at == path: self.goes(made.at[path], top=True)
    elif s: keys.on, folds[f"more {s.key}"] = "", True
  def crosses(self, n): own.at = (lines()[self.here()][n] or self.one()).key
  def ends(self):
    if own.field: own.field, own.mark = None, ""
    elif own.mark or chosen(): own.mark, own.chosen = "", []
    else: keys.on = ""
  def keys(self):
    if own.field: return [("enter", "send it" if own.field["ask"] else "comment", self.takes), ("shift+enter", "", lambda: self.type("type", "\n")), *self.closing("leave it")]
    ends = [("r", "look again", self.again), *self.closing("back")]
    if not lines(): return [*[("p", "pull request", self.requests)] * ("files" in (seen() or {})), *[("s", f"send {many(len(own.notes), 'comment')}", self.sends)] * bool(own.notes), *ends]
    one, said = self.one(), self.said()
    head, in_, files_ = one.sign == "f", one.path in own.chosen, f" {many(len(chosen()), 'file')}" * bool(chosen())
    next_ = [*ORDERS][[*ORDERS].index(own.order) - 2]
    acts = [("a", "ask about them" if files_ else "answer" if said else "ask here", lambda: self.asks(True)), ("c", f"commit{files_}", self.commits)]
    return [*acts * bool(files_), ("enter", "open" if shut(one.path) else "fold", lambda: self.folds(one.path)) if head else ("enter", "comment", lambda: self.asks(False)), *[("s", f"send {many(len(own.notes), 'comment')}", self.sends)] * bool(own.notes),
      *[(name, word, lambda: self.chooses(one.path)) for name, word in (("space", "take out" if in_ else "choose"), (" ", ""))] * head,
      *[("/", "find a file", lambda: show_view("ChangedFiles", at=one.path)), ("o", f"order by {next_}", lambda: self.sorts_by(next_))] * (several()), *[*acts, ("p", "pull request", self.requests)] * (not files_), *[("d", "settle", self.settles)] * bool(said),
      ("shift+down", "choose more", lambda: self.moves(1, True)), ("shift+up", "", lambda: self.moves(-1, True)), *[("m", "comment", lambda: self.asks(False))] * head,
      ("tab", "next file" * (several()), lambda: self.files_by(1)), ("shift+tab", "", lambda: self.files_by(-1)), ("]", "next change", lambda: self.seeks(1)), ("[", "", lambda: self.seeks(-1)), *[(name, "", lambda n=n: self.crosses(n)) for name, n in (("left", 0), ("right", -1))],
      *self.turning(up=-1, down=1, pageup=3 - me.room, pagedown=me.room - 3, home=-1 << 20, end=1 << 20), *ends]
  def again(self): me.did = me.now
  def type(self, name, said):
    if f := own.field: own.field = f | dict(zip(("text", "caret"), edit_by(f["text"], f["caret"], name, said)))
    return True

class ChangedFiles(Sheet):
  title = "Changed files"
  def rows(self): return lines() and [item(f.path, named(f), [*counts(f), (f"  {f.letter}", LETTERS[f.letter])], [("enter", "go there", lambda path=f.path: presses(f"talked {place(path)}"))]) for f in made.files.values()]
  def ends(self): super().ends(); keys.on = keys.on or "Changes"

def way(key_):
  if key_ not in made.files: return "click picks the line, and again writes there"
  return "click to choose it or take it out" if chosen() else "click to open or fold it"
@press("change", tip=way)
def _(key_):
  was, v = own.at, stands(key_)
  if v.one().sign == "f": (v.chooses if chosen() else v.folds)(key_)
  elif was == key_: v.asks(False)
@press("noted", tip="click to change it")
def _(at):
  f = own.notes[at]
  v = stands(rows_on(f)[1])
  if own.field: return v.asks(False)
  own.field = f | {"key": at, "begun": f["text"], "ask": False}; marks_()
@menu("change")
def _(key_):
  v = stands(key_)
  return [[word, does] for name, word, does in v.keys() if word and name != "esc"] + [["choose all files", lambda: setattr(own, "chosen", paths_())]] * (v.one().sign == "f") + [["copy its path", lambda: copy(place(v.one().path))]]
wheel("listed")(lambda rows: one("Changes").rolls(rows))
@menu("talked", "listed")
def _(path):
  return [["open it", lambda: do("open", path)], ["copy its path", lambda: copy(path)], ["add it to my message", lambda: one("Input").type("type", f'@"{path}" ' if " " in path else f"@{path} ")]]
@draws("change of")  # `changed` is of the window
def _(below, path):
  return f"talked {path}" if seen() is None or lines() and path.removeprefix(made.top + "/") in made.at else below()
press("sorts", tip="click to put the files in this order")(lambda name: one("Changes").sorts_by(name))
@command
def changes(since=""):
  """Read what the work changed, line by line, and talk about it there"""
  one("Changes").parks()
  own.leads, own.since = since, since or "HEAD"
  show_view("Changes")
press("changes", tip="click to see what changed")(lambda *_: changes())
