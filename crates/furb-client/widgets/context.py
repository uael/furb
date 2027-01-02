KINDS = {  # each kind of what the model reads, in its order, with its ink and what it is
  "System prompt": ("dim", "how to work in furb, and what is so on this machine"),
  "Tools": ("rose", "what the model can call, from furb and its kits"),
  "Skills": ("keyword", "how to do one kind of work, from its files"),
  "Memory files": ("ember", "AGENTS.md and files like it"),
  "Messages": ("call", "your messages, its replies, and summaries of earlier contexts"),
  "Results": ("good", "the output of its programs"),
  "Files": ("warn", "the files that it read and changed"),
}
CACHE = {  # each way in which the last reply was paid
  "From cache": ("good", "still cached by the provider, at about a tenth of the price"),
  "Added to cache": ("accent", "what the next reply can read from it"),
  "Not cached": ("warn", "read again at full price"),
}
reads = state("reads", tab="Parts", earlier=False)  # the panel at the side. earlier: each past of before has a row
bygone = types.SimpleNamespace(first=0, seen=0)  # from which of those its list goes, and for which it was turned last
texts = {}  # what each part says, by its session, the past of which it is, its place and its size
known = types.SimpleNamespace(got=None, of=None, parts=[], at=None, rate=1 / 3)  # rate: how many tokens a letter takes, by the last reply

def cuts_of(): return knows("cuts") or []
def past_of():
  return one("Context").past if one("Context").stands() else cut_at(view.older)
def cut_at(row_):
  return next((at for at, _ in cuts_of() if at >= row_), 0) if row_ else 0
def up_to(row_): return {"upto": row_ - 1} if row_ else {}  # a cut stands at the first row of what comes after it
def text_at(n, size_, head_=""):
  """All that a part of the past says, or None while only its time of asking stands there."""
  key_ = view.id, past_of(), n, size_, head_
  def comes(got, why): texts[key_] = got[0].get("text", "") if got else ""; me.seq += 1
  if key_ not in texts: texts[key_] = me.now; send("context", then=comes, part=n, **up_to(past_of()))
  return texts[key_] if isinstance(texts[key_], str) else None

FILE = re.compile(r"(?!\$ |https?:)([^\s,]*[./][^\s,]*), (\d+ of )?\d+ lines")
ROW = re.compile(r'''(history\.append\(\[(?:'.*?'|".*?"), (?:said\d+ := |\(said\d+ := me\.said\d+\) and )?|[\w.]+(?:\[.*?\])? = |forget\([\[(].*?[\])], )(r?("""|\'\'\'|"|'))(.*)''', re.S)  # a row of the past as Python: what stands before its words, with the name that it gives them, the quotes, and they
NAMED_AS = re.compile(r"(?s)history\.append\(\[(['\"]).*?\1, \(?(said\d+) := .*")  # a message has one name for good
def says_in(head): return row_[4] if (row_ := ROW.match(head)) else head  # the words of a row, out of the first line of its Python
def row_says(said):
  """All words of a row, as somebody said them or a program gave them: who it was stands above."""
  if not (row_ := ROW.match(said)): return said
  try: return ast.literal_eval(said[row_.start(2):].rstrip("])"))
  except (ValueError, SyntaxError): return row_[4].rpartition(row_[3])[0] or row_[4]
def told_as(name, head):
  """The kind of a part, its name for a person, what it did and its language: None for Python to its end."""
  first, at = name.split(" ")[0], lambda each: f"  {clock(view.talk.acts[each].at)}" if each in view.talk.acts else ""
  (from_, _, about_), rest_ = name.partition(" about "), head.removeprefix(f"history.append([{name!r}, ")
  if re.match(r"\(?said\d+ := ", rest_) or name[:1] == "@" or about_ and rest_ == head: return "Messages", from_.rstrip("."), f"  about {short(about_, 60)}" * bool(about_), "md"  # the engine gives each message such a name, whatever he who said it is called. A long about leaves no room for it in the head
  if of_ := re.match(r'"""([\w-]+)[:"]', head) or re.fullmatch("kit (.+)", name): return "Tools", f"Tools of the kit {of_[1]}", "", None
  if name[:13] == "program first": return "System prompt", re.match(r"[^\n:]*", head[2:])[0].replace("My ", "Its ") if head[:2] == "# " else "Program", "", None  # by what it says of itself
  if re.fullmatch("first(-(kits|machine|folder|agent|now|text|first|here|mine))?", name):
    what, said = re.match(r"[\w., ]*", head)[0].strip(), says_in(head)
    if of_ := FILE.match(said): return "Memory files" if of_[1].endswith(".md") else "Files", homed(of_[1]), "", of_[1].rpartition(".")[2]
    if what == "history.append": return ("Skills", said.partition(",")[0], "", "md") if said[:10] == "The skill " else ("Results", said.partition("\n")[0], "", "")
    return "Skills" if "skill" in what else "System prompt", "Its variables" if what[:3] == "me." else (what or head[2:]).replace("_", " ").capitalize(), "", None
  if first in ("skill", "skills"): return "Skills", f"The skill {name[6:]}", "", "md"
  if by_ := re.match(r"by the hand of (\S+), not yours", name): return "Messages", f"{by_[1]} ran", "", None
  if of_ := {"turn": "Whose turn it is", "names": "Its variables", "past": "Summary of the earlier past"}.get(name.removeprefix("program ")): return "Messages", of_, "", None if name == "names" else "md"
  if first == "program": return "Messages", "Program", at(name[8:]), None
  if re.fullmatch(r"[a-z_]+\d+", first): return ("Files", file_[1], at(first), file_[1].rpartition(".")[2]) if (file_ := FILE.match(says_in(head))) else ("Results", lambda: output_of(first, says_in(head).partition("\n")[0]), at(first), "")
  if "/" in name or re.search(r"\.\w+$", name): return "Memory files" if name.endswith(".md") else "Files", homed(inside(name)), "", name.rpartition(".")[2]
  return "System prompt", name, "", None
@functools.lru_cache(60)
def inked(texts_, lang):
  """These texts in their inks, each in the colors of its language."""
  return [[[each[0][:2000], *each[1:]] for each in line] for said in texts_ for line in by_line(code(said.strip("\n"), "py" if lang is None else lang))]

def output_of(name, first=""):
  """The name of an output: the command that wrote most of it, else what its program did, or its first line."""
  a = view.talk.acts.get(name)
  ran_ = [b for b in a.acts if b.kind == "bash" and b.lines] if a else []
  those = [max(ran_, key=lambda b: b.lines)] if ran_ else [] if not a else a.shown if a.kind in PROGRAMS else [a]
  return letters(spelled(summed(those), 999)) if those else first or "Output of a program"
def legible(said):
  """All of a text as the model reads it: nothing that a terminal would write over or hide goes, each such sign has its picture."""
  return re.sub(r"[\0-\x08\x0b-\x1f]", lambda m: chr(0x2400 + ord(m[0])), re.sub(r"\r\n?", "\n", said))
class Part(types.SimpleNamespace):
  """To name an output costs most, so it waits for a reader."""
  @functools.cached_property
  def title(self): return self.names()
def part_of(kind, title, how, lang, said=None, size_=0, nums=(), name="", late=False):
  said = said and legible(said)
  return Part(**{"names" if callable(title) else "title": title}, kind=kind, how=how, lang=lang, said=said, texts=(said,), size=size_ or len(said or ""), nums=[*nums], name=name, late=late, tokens=0.0, at=0)
def said_of(p):
  """All that a part says, or None while a piece of it is on its way."""
  if p.said is None:
    those = [text_at(*each) for each in p.nums]
    if None not in those: p.texts = (*map(legible, those if p.lang is None else map(row_says, those)),); p.said = "\n".join(p.texts)
  return p.said
def parts_read():
  """Each part of what the model reads, in order, then what comes with the next reply."""
  past_ = past_of()
  s, cut_ = {} if past_ else view.talk.state, None if past_ else fresh_cut()
  now_ = view.id, past_, s.get("used"), s.get("read"), cut_.row if cut_ else 0
  got = given("context", 3000 if now_ == known.at else 0, **up_to(past_)) or ()
  if me.linked: known.at = now_
  how_ = re.match(r"(#.*\n)+|.*\n?", text_at(0, got[0]["size"], got[0].get("head", "")) or "")[0] if got else ""  # the instructions
  of = *now_, len(view.talk.log), len(how_)
  if known.got is got and known.of == of: return known.parts
  made_, met = [], collections.Counter()
  for n, each in enumerate(got):
    name, head, size_ = each["name"], each.get("head", ""), each["size"]
    at_ = n, size_, head  # behind a cut another text can have the place and the size of an older one
    if name == "furb" and head[:15] != "history.append(":
      own_ = "" if n else how_  # in the first seconds of a session something else is the first part
      if own_: made_.append(part_of("System prompt", "How to work in furb", "", None, own_))
      made_ += part_of("Tools", "Built-in tools", "", None, text_at(*at_)[len(own_):] if own_ else None, size_ - len(own_), [at_]),
      continue
    kind, title, how, lang = told_as(name, head)
    last = made_[-1] if made_ and made_[-1].name == name else None
    if last and (name[:13] == "program first" and head[:2] != "# " or kind == "Results" == last.kind or kind == "Files" == last.kind and last.title == title and not (FILE.match(says_in(head)) or {2: 0})[2]): last.nums.append(at_); last.size += size_; continue
    if kind == "Files" and name in view.talk.acts:
      acts_ = [b.kind for b in view.talk.acts[name].acts if b.kind in ("read", "write") and b.what.endswith(title)]
      how = ("  changed" if "write" in acts_[met[name, title]:met[name, title] + 1] else "  read") + how; met[name, title] += 1
    made_.append(part_of(kind, title, how, lang, None, size_, [at_], name))
  used, whole_ = 0 if cut_ else s.get("used", 0), sum(p.size for p in made_)
  if used and whole_: known.rate = used / whole_
  for x in view.talk.log if not past_ else ():
    if x.row <= (cut_.row if cut_ else s.get("read", 0)): continue
    if isinstance(x, Act): made_ += [part_of("Messages", "Program", f"  {clock(x.at)}", None, x.code, name=f"program {x.name}", late=True)] + [part_of("Results", lambda x=x: output_of(x.name), f"  {clock(x.at)}", "", x.printed.rstrip(), name=x.name, late=True)] * bool(x.printed)
    elif x.sort == "talk" and not x.own: made_.append(part_of("Messages", x.who, "", "md", x.text, name=f"said{x.row}", late=True))
  for p in made_:  # named by what it is, since a newer list gives its place to another
    own_ = p.kind, p.title if p.kind != "Results" else "", "" if p.kind in FILED else NAMED_AS.sub(r"\2", p.nums[0][2]) if p.nums and NAMED_AS.match(p.nums[0][2]) else p.name
    met[own_] += 1
    p.at, p.tokens = " ".join([str(met[own_]), *own_]), p.size * (used / whole_ if used and whole_ and not past_ else known.rate)
  known.got, known.of, known.parts = got, of, made_
  return made_
worked = types.SimpleNamespace(of=None, wide=0, got={})
def once(key_, f):
  if worked.of is not known.parts or worked.wide != me.width or len(worked.got) > 400: worked.of, worked.wide, worked.got = known.parts, me.width, {}
  if key_ not in worked.got: worked.got[key_] = f()
  return worked.got[key_]
def filling():
  those = parts_read()
  return those, once("counts", lambda: {kind: n for kind in KINDS if (n := sum(p.tokens for p in those if p.kind == kind and not p.late))})
@still
def fresh_cut():
  """The cut from which the agent began anew, with no reply asked since."""
  for x in reversed(view.talk.log):
    if x.row <= knows("read", 0): return None
    if is_a("cut", x) and any(r[0] >= x.row for r in cuts_of()): return x
def filled():  # the daemon's count until its parts are here
  return sum(filling()[1].values()) or knows("used", 0) * (not known.parts), most_()
def most_():
  """How many tokens the past can hold with the next model."""
  s = view.talk.state
  return known_now().get("window") or s.get("window") or 0 if s.get("model") else 0
def context_bar(wide, of=None):
  all_, most = of or filling()[1], most_()
  if not most: return [("━" * wide, "line")]  # a share of what nobody knows would be a guess
  return gauge(bar([(n, (KINDS | CACHE)[kind][0]) for kind, n in all_.items()], wide, most), wide, compacts_at() / most, "context mark")
def paid_by():
  s, used = {} if fresh_cut() else view.talk.state, filled()[0]
  cached = min(used, s.get("cached", 0))
  added = min(used - cached, s.get("written", 0))
  return {"From cache": cached, "Added to cache": added, "Not cached": used - cached - added}
def compacts_at():
  return show("compacts", knows("model") or "", most_()) or 0
def full(share): return "bad" if share >= 0.9 else "warn" if share >= 0.7 else ""
@draws("filled")
def _(below):
  used, most = filled()
  if not used: return []
  if not most: return [(f"  {size(used)}", "faint", "context")]
  return [("  " + "context " * (me.width >= 80), "faint", "context"), *[(*each, "context") for each in context_bar(8 if me.width >= 80 else 5)] * (me.width >= 42), (f" {used / most:.0%}", full(used / most) or "dim", "context")]

FILED = "Files", "Memory files"
def by_file(those):
  got = {}
  for p in those: got.setdefault((p.kind, p.title) if p.kind in FILED else p.at, []).append(p)
  return [Part(**{**vars(ps[0]), "tokens": sum(p.tokens for p in ps), "how": f"  {len(ps)} times" * (len(ps) > 1)}) for ps in got.values()]
def read_around(row_):
  read_ = [(a.row, a.took) for a in view.talk.log if isinstance(a, Act) and a.took]
  return next((n for at, n in reversed(read_) if at < row_), 0), next((n for at, n in read_ if at > row_), 0)
def kind_line(said, on_, name, right, *more, lead="  "): return text((said, "bold" if on_ else ""), *more, lead=lead, right=right, cut=True, fill="mark" if on_ else "", on=name)
def earlier(cuts_, past_):
  """The pasts before this one, the newest first, as one row until he opens it. At the side they stand above that row, and on a page below it."""
  those, most, open_ = cuts_[::-1], 5 if breadth() else len(cuts_), reads.earlier
  head = text(("Earlier contexts", "dim"), icon(" open" if open_ else " folded"), right=(str(len(those)), "faint"), cut=True, on="earlier")
  if not open_: return [head]
  if bygone.seen != past_:
    bygone.seen, at = past_, nth([row_ for row_, _ in those], past_, 0)
    bygone.first = min(max(bygone.first, at - most + 1), at)
  bygone.first = max(0, min(bygone.first, len(those) - most))
  under = len(those) - most - bygone.first
  rows = [text((f"until {clock(at)}", "bold" if row_ == past_ else "dim"), lead="  ", right=(size(n_), "faint") if (n_ := read_around(row_)[0]) else "", cut=True, fill="mark" if row_ == past_ else "", on=f"past {row_}") for row_, at in those[bygone.first:bygone.first + most]]
  rows += [text(icon("more" if under > 0 else "less"), (f"{under if under > 0 else bygone.first} more", "faint"), lead="  ", on="tell earlier")] * (len(those) > most)
  return [*rows, head] if breadth() else [head, *rows]
def panel(wide, whole=False):
  """What fills it, by its kinds. whole: also how to read it, beside the page that shows it."""
  s, v, (those, all_) = view.talk.state, one("Context"), filling()
  used, whole_, here = sum(all_.values()), most_(), v.stands()
  cuts_, past_ = cuts_of(), past_of()
  right = lambda n: [(size(n and max(1, n)), "dim"), (f"{n / whole_:>7.1%}" if whole_ else "", "faint")]
  rows = v.largest(wide) if here and breadth() else []
  way = lambda name: (f"  {name}  ", "bold tab" if past_ or reads.tab == name else "dim", f"by {name}")
  if whole: rows += [text(way("Parts"), *[way("Cache")] * (not past_)), ""]
  if past_ or reads.tab == "Parts" or not whole:
    count_ = lambda kind: once(("count", kind), lambda: len({p.title for p in those if p.kind == kind})) if kind in ("Skills", "Memory files", "Files") else 0
    for kind, n in {"Everything": 0, **all_}.items():
      on_, many_ = here and (v.kind or "Everything" * (v.part is None and not v.folded())) == kind, count_(kind)
      rows.append(kind_line(kind, on_, f"kind {kind}", right(n) if kind != "Everything" else None, (f"  {many_}" * bool(many_), "faint"), lead=icon("swatch", KINDS.get(kind, ["dim"])[0])))
  else:
    paid = [text(kind, lead=icon("swatch", CACHE[kind][0]), right=[(size(n), "dim"), (f"{n / (used or 1):>7.1%}", "faint")], cut=True, on=f"paid {kind}") for kind, n in paid_by().items() if n >= 1]
    if lasts := 0 if fresh_cut() else s.get("lasts", 0):
      paid.append(text((f"The cache ends at {clock(lasts)}" if before(lasts) else f"The cache ended at {clock(lasts)}", "dim"), cut=True))
    rows += paid + [""] * (1 + len(all_) - len(paid))  # the switch stays under the pointer
  return [*rows, *["", *earlier(cuts_, past_)] * bool(cuts_)]
def hours_of(row_):
  """From when to when a past was the one that the model read."""
  cuts_ = cuts_of()
  n = nth([at for at, _ in cuts_], row_)
  return (f"from {clock(cuts_[n - 1][1])} to " if n else "until ") + clock(cuts_[n][1])
put_away = {}  # each session as this window began, ended ones too: their cost stays in the sum
@on("view")
def knows_costs(id):
  if not put_away: send("sessions", then=lambda got, _: put_away.update({each["id"]: each for each in got or []}), folder=None, ended=True)
def costs(wide):
  """What this session cost at list price, and at the right what all of its project did."""
  s, own = view.talk.state, knows("project")
  mine, all_ = s.get("cost") or 0, sum(each.get("cost") or 0 for each in (put_away | stands).values() if each.get("project") == own)
  own_, right_ = f"${mine:,.2f}" if mine else (f"{size(s.get('tokens', 0))} tokens, " * bool(s.get("tokens")) + "no price known" if filled()[0] else "fills with the next reply"), f"  all {'sessions ' * (wide > 34)}${all_:,.2f}" * (all_ > mine)
  return text((own_, "dim" if mine else "faint"), (" at list price" * (mine > 0 and len(own_ + right_) + 14 <= wide), "faint"), right=(right_, "faint"), cut=True, on="orders /usage" * bool(own_ or right_))
@draws("filling")
def _(below, wide, whole=False):
  """Its share, its bar and its cost, below what fills it while it is open. whole: all of it, with no side."""
  (_, all_), open_ = filling(), is_open("context") or whole
  used, whole_ = filled()
  if not used and not open_ and fresh(): return None
  reads_ = whole or one("Context").stands()
  mine = paid_by() if open_ and reads_ and reads.tab == "Cache" and not fresh_cut() and not past_of() else all_
  made = drawer("context", "Context", panel(wide, reads_) if open_ else [], [(f"{size(used)}" if used or whole_ else "", "dim"), (f" of {size(whole_)}  " if whole_ else "", "faint"), (f"{'≈ ' * bool(fresh_cut() or past_of())}{used / whole_:.0%}" if whole_ else "", full(used / whole_) if whole_ else "")], foot=[text(*context_bar(wide, mine), cut=True, on="context"), costs(wide)], on="context", open_=open_)
  return column(*made[2][1:]) if whole else made


ROWS, MOST = 60, 40  # the rows of each piece of a long part alone, and of one among others
class Context(Page):
  """What the model reads: all of it, one kind or one part. What he sends below it brings the talk back."""
  writes, finds = True, False  # finds: what he types is what he seeks here
  kind, sought, part, at, hid, low, came, past, whole = "", "", None, 0, 0, False, (), 0, False  # whole: all texts, no side. past: where the past that he reads ended, 0 for now. at: the top item, hid: its rows above. low: at the end. came: from where he opened a part
  def those(self):
    all_ = parts_read()
    if one_ := next((p for p in all_ if p.at == self.part), None): return [p for p in all_ if p is one_ or p.kind in FILED and (p.kind, p.title) == (one_.kind, one_.title)]
    if all_: self.part = None
    some = [p for p in all_ if self.kind in ("", p.kind)]
    words_, self.waits = self.sought.lower().split(), 0
    if words_:
      for p in reversed(some): self.waits += self.waits < 20 and said_of(p) is None  # so many at a time, until all of it is here
    def holds():
      holds_ = lambda said: all(w in said.lower() for w in words_)
      those = [p for p in some if holds_(f"{p.title} {p.name}")] or [p for p in some if holds_(p.said or "")]  # by name, or else by words
      return sorted(by_file(those), key=lambda p: -p.tokens) if self.kind == "Files" else those  # names alone, so the largest is first
    return once((self.kind, self.sought, bool(words_) and sum(p.said is None for p in some)), holds)
  def folded(self): return not (breadth() or me.parts or self.kind or self.sought or self.whole or self.past or self.part is not None)  # a narrow page says first how full it is, and no text
  def items(self):
    those, alone_, made_ = self.those(), self.part is not None, []
    if not breadth() and not me.parts and not alone_: made_.append((f"panel {reads.tab}{self.kind}", lambda wide=within() - 5: box(column(*self.says(wide), *panel(wide, True), "", *self.largest(wide) * (self.kind != "Files")), edge="none", left=2, inset=2)))
    if self.folded(): return made_
    if (self.kind == "Files" or me.parts) and not alone_: return made_ + [(f"file {p.at}", lambda p=p: self.head_of(p)) for p in those]
    for p in those[-8:]: said_of(p)  # the end is here before he goes there
    for n, p in enumerate(those):
      said = said_of(p) if alone_ else p.said
      many_ = max(1, -(-(said.count("\n") + 1) // ROWS)) if alone_ and said else 1
      late = p.late and not (n and those[n - 1].late)
      made_ += [(f"part {alone_} {p.at}.{k} {said is None}", lambda p=p, k=k, late=late: self.drawn(p, k, late)) for k in range(many_)]
    if alone_ and (then := self.next()): made_.append(("next", lambda: column("", text(("Next  ", "dim"), (then.title, ""), (then.how, "dim"), right=(f"  {size(then.tokens)}", "dim"), cut=True, on=f"reading {then.at}"))))
    return made_
  def sections(self): return [["full", None, self.says(60)]] * (self.part is None and not (self.kind or self.sought)) + super().sections()
  def says(self, wide):
    """What no side says here: how full it is, what the session cost and how much of each limit is used."""
    used, whole_ = filled()
    return [*([text((f"{used / whole_:.0%} full", full(used / whole_)), (f", {size(max(0, whole_ - used))} of {size(whole_)} tokens left", "dim"))] if whole_ else []), costs(wide), *["", show("accounts", wide)] * (not me.parts)]
  def largest(self, wide):
    those = once(("largest", self.kind), lambda: sorted(by_file(p for p in parts_read() if self.kind in ("", p.kind) and not p.late), key=lambda p: -p.tokens)[:6])
    return [text((f"Largest{' in ' * bool(self.kind)}{self.kind}", "dim")), *[kind_line(tailed(p.title, wide - 10) if p.kind in FILED else p.title, p.at == self.part, f"reading {p.at}", (size(p.tokens), "dim")) for p in those], ""]
  def next(self):
    rest_ = itertools.dropwhile(lambda p: p.at != self.part, parts_read()); one_ = next(rest_, None)
    return next((p for p in rest_ if self.kind in ("", p.kind) and (p.kind not in FILED or p.title != one_.title)), None)
  def head_of(self, p): return text((p.title, "bold"), (p.how, "dim"), lead=icon("swatch", KINDS[p.kind][0]), right=(f"  {size(max(1, p.tokens))}", "dim"), cut=True, on=f"reading {p.at}")
  def drawn(self, p, k, late):
    said, alone_ = said_of(p), self.part is not None
    head = [text(("Comes with the next reply", "bold")), ""] * late + [self.head_of(p), ""] if not k else []
    if said is None:
      asks_ = max(at for n_ in p.nums if isinstance(at := texts[view.id, past_of(), *n_], (int, float)))
      return column(*head, text(*([""] if before(asks_ + 0.4) else shine("loading", "dim")), lead="  "), "")  # or it blinks
    return once((p.at, k, late, alone_), lambda: self.written(p, k, head))
  def written(self, p, k, head):
    """The same once its text is there, with the number of each line."""
    alone_, rows = self.part is not None, inked(p.texts, p.lang)
    if not p.said.strip(): return column(*head, text(("no words in it", "faint"), lead="  "), "")
    lo = k * ROWS
    hi = lo + ROWS if alone_ else MOST if len(rows) > MOST + 3 else len(rows)  # no row says that one more follows
    more_ = [text((many(len(rows) - hi, "more line"), "accent"), lead="  ", on=f"reading {p.at}")] if not alone_ and len(rows) > hi else []
    return column(*head, *[text(*inks_, lead=(f"{n:>5}  ", "faint aside"), fill="quiet", role="code", inset=2) for n, inks_ in enumerate(rows[lo:hi], lo + 1)], *more_, *[""] * (hi >= len(rows) or not alone_))
  def head(self):
    those = self.those()
    name = those[0].title if self.part is not None and those else self.kind or "Everything"
    left = [("Context", "bold")] if self.folded() else [(name, "bold"), (f" of {view.talk.name}" * bool(view.talk.name) * (me.width >= 100), "dim"), (f"  {hours_of(self.past)}" if self.past else "", "warn"), (f"  {many(len(those), 'part')}  {size(sum(p.tokens for p in those))} tokens", "dim")]
    return headed(left, self.writes_in(self.sought, hint="type to find", grow=True), within() - edge()) if self.finds else text(*left, right=way_out(), left=2, cut=True)
  def body(self): return [draws_() for _, draws_ in self.items()]  # for an app, which scrolls by itself
  def tall(self, n): return me.laid.get(self.shown[n][0])
  def draw(self):
    self.shown = those = self.items()
    if not those: return column(paged(self.head()), "", text(("searching" if self.waits else f"no matches for “{self.sought}”" if self.sought else "Nothing yet. It fills with the first reply.", "dim"), left=2), grow=True)
    self.at = min(self.at, len(those) - 1)
    self.moves(0)
    made_, high, n = [], -self.hid, self.at
    while n < len(those) and high < me.height * 2: node = those[n][1](); made_.append([those[n][0], node]); high += self.tall(n) or tall(node, me.width); n += 1
    far, up, n = [], 0, self.at - 1
    while n >= 0 and up < me.height * 2:  # those above the screen are laid out below it, so the way up knows how tall they are
      if self.tall(n) is None: far.append([those[n][0], those[n][1]()])
      up += self.tall(n) or 4; n -= 1
    if far: made_ += [["air", column(*[""] * me.height)], *far]
    rows = [self.tall(n) or 4 for n in range(len(those))]
    return self.scrolled(self.hid, made_, bar=[sum(rows[:self.at]) + self.hid, me.room, sum(rows)])
  def moves(self, rows):
    """Down by so many rows, to the last one at most, where it stays while more text comes in."""
    if rows: self.low = rows >= 1 << 20
    if rows <= -1 << 20: self.at = self.hid = rows = 0
    if not getattr(self, "shown", None): return
    last, high = len(self.shown) - 1, lambda n, _=0: self.tall(n) or tall(self.shown[n][1](), me.width)  # what no frame showed is measured
    if self.low: self.at, self.hid, rows = last, high(last), 0
    self.at, hid = walks(self.at, self.hid + rows, last, high, me.room - 1)
    self.hid = max(0, hid)
  def opens(self, kind=None, part=None):
    if part is not None and self.part is None: self.came = self.kind, self.sought, self.at, self.hid
    self.kind, self.part, self.at, self.hid, self.low = self.kind if kind is None else kind, part, 0, 0, False
    if part is None: self.sought, self.finds = "", False
  def turns(self, by_):
    ways = [*(row_ for row_, _ in cuts_of()), 0]
    self.goes_past(ways[max(0, min(len(ways) - 1, nth(ways, self.past, len(ways) - 1) + by_))])
  def goes_past(self, row_):
    if row_ != self.past: self.past = row_; self.came = (); self.opens(self.kind)
  def steps(self):
    those = ["", *filling()[1]]
    self.opens(those[(those.index(self.kind) + 1) % len(those)] if self.kind in those else "")
  def keys(self):
    then, esc, finds = self.next(), ("esc", "all" if self.finds else "back", self.ends), [("ctrl+f", "find", self.seeks)] * (not self.finds)
    if not self.finds and found(): return []  # the list over his input has them
    if draft.text and not self.finds: return [*[each for each in super().keys() if each[0][:4] == "page"], ("enter", "send", self.sends), *finds, esc]
    turns_ = [("left", "earlier context", lambda: self.turns(-1)), ("right", "later one" * bool(self.past), lambda: self.turns(1))] if self.part is None and not self.sought and knows("cuts") else []
    return [*super().keys()[:-2], *turns_, ("enter", "", lambda: None), *finds, ("tab", "next part" if then else "one kind", (lambda: self.opens(part=then.at)) if then else self.steps), esc, ("ctrl+c", "", self.ends)]
  def seeks(self):
    if self.part is not None: self.ends()
    self.finds = True
  def sends(self): keys.on = ""; sends()
  def type(self, name, said):
    if not self.finds: return False
    self.sought, self.at, self.hid, self.low = typed_in(self.sought, name, said), 0, 0, False
  def ends(self):
    if self.part is not None and self.came: self.part = None; self.kind, self.sought, self.at, self.hid = self.came; self.came = ()
    elif self.finds: self.opens()
    else: keys.on = ""
def shows_context(kind="", part=None, whole=False):
  """Open the page, or turn it to another kind or part. The same one again leads back a step."""
  v = one("Context")
  if not v.stands(): show_view("Context", kind=kind, part=part, whole=whole, past=cut_at(view.older))
  elif part is not None: v.ends() if v.part == part else v.opens(v.kind, part)
  elif v.part is None and v.kind == kind and (kind or breadth()): v.opens("") if kind else v.ends()
  else: v.whole = whole or not kind and (v.kind != "" or not v.whole); v.opens(kind)
@press("kind", tip=lambda kind: f"{KINDS[kind][1] if kind in KINDS else 'everything the model reads, from start to end'}   click to " + ("open it" if (v := one("Context")).folded() or not v.stands() or v.kind != kind.replace("Everything", "") else "go back"))
def _(kind): shows_context("" if kind == "Everything" else kind)
@press("reading", tip="click to show only this, and again to go back")
def _(n): shows_context(part=n)
@press("by", tip=lambda name: "what's in the context" if name == "Parts" else "what the last reply read from the cache")
def _(name): reads.tab = name
press("paid", tip=lambda name: CACHE[name][1])(lambda _: None)
@press("earlier", tip=lambda _: f"what the model read before it compacted   click to {'fold' if reads.earlier else 'show'} them")
def turns_earlier(_=""):
  reads.earlier = not reads.earlier
  opens("side earlier", turns_earlier if reads.earlier else None)
@wheel("past", "earlier")
def _(rows):
  if not (reads.earlier and breadth() and len(cuts_of()) > 5): return False
  bygone.first += 1 if rows > 0 else -1
def anew_at(row_): return not one("Context").stands() and (c := hides()) and cut_at(c.row) == int(row_)  # beside the talk it leads there
@press("past", tip=lambda row_: "click to see what was here before /clear" if anew_at(row_) else "what the model read before it compacted   click to " + ("go back to the current one" if past_of() == int(row_) else "open it"))
def _(row_):
  if anew_at(row_): remembers(); return goes_older()
  if not one("Context").stands():
    if past_of() == int(row_): return shows_older(0)
    show_view("Context", kind="", part=None, past=0)
  one("Context").goes_past(0 if past_of() == int(row_) else int(row_))
@menu("past")
def _(row_): return [(hours_of(int(row_)), None), ("read what the model read then", lambda: presses(f"past {row_}")), ("go to it in the conversation", lambda: jumps(int(row_)))]
def jumps(row_):
  keys.on = ""
  if hides() and row_ <= hides().row: shows_older(hides().row)
  if each := next((each for each in page() if isinstance(each, Said) and each.row == row_), None): leaps(each.key)
  elif not view.talk.whole: older(row_, lambda: jumps(row_))
@command
def context_():
  """See what's in the context, and everything the model reads."""
  if breadth(): turns_drawer("context")
  elif one("Context").stands(): keys.on = ""
  else: shows_context()
key("f4")(context_)
press("context", tip=lambda mark: in_one(f"{size(knows('used') or 0)} of {size(most_())}" if most_() and not mark else "", (at := compacts_at()) and (mark and show("compacts tip", at) or f"compacts at {size(at)}"), "click to " + (("fold it" if is_open("context") else "show what's in it") if breadth() else "see what's in it")))(lambda _: context_())
@menu("context")
def _(_): return [("fold it" if is_open("context") else "show what's in it", context_), ("read everything", lambda: shows_context(whole=True))]
