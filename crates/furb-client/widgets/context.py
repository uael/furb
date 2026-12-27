"""context: what the model reads: its share as a bar at the side, what fills it, and each part whole in place of the talk."""

KINDS = {  # each kind of what the model reads, in the order in which it stands there, with its ink and what it is
  "Instructions": ("dim", "how to work in furb"),
  "Engine": ("rose", "the code of furb and of its kits, which runs under it"),
  "Skills": ("keyword", "how a kind of work is done, as its files say"),
  "Memory files": ("ember", "what AGENTS.md and files like it say of the work here"),
  "Talk": ("you", "what was said to it, its own programs, and what it kept of an earlier past"),
  "Results": ("good", "what its programs ran and printed"),
  "Files": ("warn", "what its programs read of files and changed in them"),
}
CACHE = {  # each way in which the last reply was paid
  "From the cache": ("good", "what the provider still held, at about a tenth of the price"),
  "Added to it": ("accent", "what the next reply finds there"),
  "Not cached": ("warn", "what was read anew, at the full price"),
}
reads = state("reads", open=False, by="Kind")  # the panel, which stands open or folded at the side
texts = {}  # what each part says, by its session, the past of which it is, its place and its size
known = types.SimpleNamespace(got=None, of=None, parts=[], at=None, rate=1 / 3)  # rate: how many tokens a letter takes, by the last reply

def cuts_of(): return view.talk.state.get("cuts") or []
def past_of():
  """The row at which the past ended that he has open, or 0 for that of now."""
  return one("Context").past if one("Context").stands() else cut_at(view.older)
def cut_at(row_):
  """The row of the first cut of the past behind a row, or 0 where none is yet."""
  return next((at for at, _ in cuts_of() if at >= row_), 0) if row_ else 0
def up_to(row_): return {"upto": row_ - 1} if row_ else {}  # a cut stands at the first row of what comes after it
def text_at(n, size_, head_=""):
  """All that a part of the past says, or None until the daemon gave it: until then its time of asking stands there."""
  key_ = view.id, past_of(), n, size_, head_
  def comes(got, why): texts[key_] = got[0].get("text", "") if got else ""; me.seq += 1
  if key_ not in texts: texts[key_] = me.now; send("context", then=comes, part=n, **up_to(past_of()))
  return texts[key_] if isinstance(texts[key_], str) else None

FILE = re.compile(r"(?!\$ |https?:)([^\s,]*[./][^\s,]*), (\d+ of )?\d+ lines")
ROW = re.compile(r'''(history\.append\(\[(?:'.*?'|".*?"), (?:said\d+ := |\(said\d+ := me\.said\d+\) and )?|[\w.]+(?:\[.*?\])? = )(r?("""|\'\'\'|"|'))(.*)''', re.S)  # a row of the past as the Python that it is: what stands before its words, also the name that it gives them, the quotes, and they
def says_in(head): return row_[4] if (row_ := ROW.match(head)) else head  # the words of a row, out of its Python
def told_as(name, head):
  """Of what kind a part is, under a name that a person would say, what it did and in which language the words of its row are: None for Python to its end, as a program."""
  first, at = name.split(" ")[0], lambda each: f"  {clock(view.talk.acts[each].at)}" if each in view.talk.acts else ""
  if name == "first" and (of_ := re.match(r'"""([\w-]+):', head)) or first == "kit": return "Engine", f"The kit {of_[1] if name == 'first' else name[4:]}", "", None
  if name == "first":  # what a kit bound at the start: a name, or one thing in it
    what, key_ = re.match(r"([\w., ]*)(?:\[['\"](.*?)['\"]\])?", head).groups()
    if "/" in (path := key_ or what or head.partition("\n")[0]): return "Memory files", homed(path), "", "md"
    if key_ and "skill" in what: return "Skills", f"The skill {key_}", "", "md"
    return "Skills" if "skill" in what else "Engine", "Its own names" if what[:3] == "me." else (what.strip() or head[2:]).replace("_", " ").capitalize(), "", None
  if first in ("skill", "skills"): return "Skills", f"The skill {name[6:]}", "", "md"
  if by_ := re.match(r"by the hand of (\S+), not yours", name): return "Talk", f"{by_[1]} ran", "", None
  if first == "program" or name[:8] == "you ran ": return "Talk", "Program", at(name[8:]), None
  if re.match(r"[^/]*@", first) or re.sub(r"\.ask\d+$", "", first) in [s["name"] for s in stands.values()]: return "Talk", first, "", "md"  # somebody, one of another project as core@~/shop, or his question
  if name in ("turn", "past", "names"): return "Talk", {"turn": "Whose turn it is", "past": "Summary of the earlier past", "names": "Its own names"}[name], "", "md" if name == "past" else None
  if re.fullmatch(r"[a-z_]+\d+", first): return ("Files", file_[1], at(first), file_[1].rpartition(".")[2]) if (file_ := FILE.match(says_in(head))) else ("Results", output_of(first, says_in(head).partition("\n")[0]), at(first), "")
  if "/" in name or re.search(r"\.\w+$", name): return "Memory files" if name.endswith(".md") else "Files", homed(inside(name)), "", name.rpartition(".")[2]
  return "Engine", name, "", None
def python_row(who, said):
  """What somebody said as the row that the model gets of it, with its lines as they stand where three quotes can hold them."""
  whole_ = '"""' not in said and said[-1:] not in ('"', "\\") and not re.search(r"[\0\r]", said)
  return f"history.append([{who!r}, " + ("r" * ("\\" in said) + f'"""{said}"""' if whole_ else repr(said)) + "])"
@functools.lru_cache(60)
def inked(texts_, lang):
  """The lines of these texts in their inks: the Python that the model gets, with the words of a row in the colors of their own language."""
  made_ = []
  for said in (plain(said).strip("\n") for said in texts_):
    if lang is not None and (row_ := ROW.match(said)): words_, *end = row_[4].rpartition(row_[3]); inks_ = [*code(row_[1], "py"), [row_[2], "string"], *code(words_, lang), [end[0], "string"], [end[1], ""]]
    else: inks_ = code(said, "py")
    made_ += [[[each[0][:2000], *each[1:]] for each in line] for line in by_line(inks_)]  # each a list, so a path stands there as it was written
  return made_

def output_of(name, first=""):
  """What an output is called: by the command that wrote most of it, else by what its program did, or by its first line where that program is not here."""
  a = view.talk.acts.get(name)
  ran_ = [b for b in a.acts if b.kind == "bash" and b.lines] if a else []
  those = [max(ran_, key=lambda b: b.lines)] if ran_ else [] if not a else a.shown if a.kind in ("reply", "run") else [a]
  return "".join(each[0] for each in summed(those)) if those else first or "Output of a program"
def part_of(kind, title, how, lang, said=None, size_=0, nums=(), name="", late=False):
  return types.SimpleNamespace(kind=kind, title=title, how=how, lang=lang, said=said, texts=(said,), size=size_ or len(said or ""), nums=[*nums], name=name, late=late, tokens=0.0, at=0)
def said_of(p):
  """All that a part says, or None while a piece of it is on its way."""
  if p.said is None:
    those = [text_at(*each) for each in p.nums]
    if None not in those: p.texts, p.said = (*those,), "\n".join(those)
  return p.said
def parts_read():
  """Each part of what the model reads, in that order: what the last reply read, and then what comes with the next one. A cut leaves what stays."""
  past_ = past_of()
  s, cut_ = {} if past_ else view.talk.state, None if past_ else fresh_cut()
  now_ = view.id, past_, s.get("used"), s.get("read"), cut_.row if cut_ else 0
  got = given("context", 1 << 30 if now_ == known.at else 0, **up_to(past_)) or []
  if me.linked: known.at = now_
  how_ = (text_at(0, got[0]["size"], got[0].get("head", "")) or "").partition("\n")[0] if got else ""  # the first part holds the instructions and the engine
  of = *now_, len(view.talk.log), len(how_)
  if known.got is got and known.of == of: return known.parts
  made_, met, empty_ = [], collections.Counter(), []
  for n, each in enumerate(got):
    name, head, size_ = each["name"], each.get("head", ""), each["size"]
    at_ = n, size_, head  # behind a cut another text can have the place and the size of an older one
    if name == "furb":
      own_ = "" if n else how_  # in the first seconds of a session something else is the first part
      if own_: made_.append(part_of("Instructions", "How to work in furb", "", None, '"""%s"""' % ast.literal_eval(own_) if own_[:1] in "'\"" else own_))
      made_.append(part_of("Engine", "The engine", "", None, text_at(*at_).partition("\n")[2] if own_ else None, size_ - len(own_), [at_]))
      continue
    if name == "first" and (kept_ := re.match(r"history\.append\(\[(['\"])(.*?)\1, ", head)): name = kept_[2]  # it stayed through a cut
    if re.fullmatch(r"\w+ = \{\}", head): empty_ = [at_]; continue  # it stands with the first thing that comes into it
    kind, title, how, lang = told_as(name, head)
    last = made_[-1] if made_ and made_[-1].name == name else None
    if last and (kind == "Results" == last.kind or kind == "Files" == last.kind and last.title == title and not FILE.match(says_in(head))[2]): last.nums.append(at_); last.size += size_; continue
    if kind == "Files" and name in view.talk.acts:
      acts_ = [b.kind for b in view.talk.acts[name].acts if b.kind in ("read", "write") and b.what.endswith(title)]
      how = ("  changed" if "write" in acts_[met[name, title]:met[name, title] + 1] else "  read") + how; met[name, title] += 1
    made_.append(part_of(kind, title, how, lang, None, size_, [*empty_, at_], name)); empty_ = []
  used, whole_ = 0 if cut_ else s.get("used", 0), sum(p.size for p in made_)
  if used and whole_: known.rate = used / whole_
  for x in view.talk.log if not past_ else ():
    if x.row <= (cut_.row if cut_ else s.get("read", 0)): continue
    if isinstance(x, Act): made_ += [part_of("Talk", "Program", f"  {clock(x.at)}", None, x.code, late=True)] + [part_of("Results", output_of(x.name), f"  {clock(x.at)}", "", python_row(x.name, x.printed.rstrip()), late=True)] * bool(x.printed)
    elif x.sort == "talk" and not x.own: made_.append(part_of("Talk", x.who, "", "md", python_row(x.who, x.text), late=True))
  for n, p in enumerate(made_): p.at, p.tokens = n, p.size * (used / whole_ if used and whole_ and not past_ else known.rate)  # all of them together are what the panel says
  known.got, known.of, known.parts = got, of, made_
  return made_
worked = types.SimpleNamespace(of=None, wide=0, got={})
def once(key_, f):
  """What is worked out of these parts, once for as long as they and the width stay."""
  if worked.of is not known.parts or worked.wide != me.width or len(worked.got) > 400: worked.of, worked.wide, worked.got = known.parts, me.width, {}
  if key_ not in worked.got: worked.got[key_] = f()
  return worked.got[key_]
def filling():
  """Those parts, and how many tokens each kind has."""
  those = parts_read()
  def counts_():
    all_ = dict.fromkeys(KINDS, 0)
    for p in those: all_[p.kind] += 0 if p.late else p.tokens
    return {kind: n for kind, n in all_.items() if n}
  return those, once("counts", counts_)
def fresh_cut():
  """The cut from which the agent began anew, with no reply asked since: what the last one read is gone by then."""
  for x in reversed(view.talk.log):
    if x.row <= view.talk.state.get("read", 0): return None
    if is_a("cut", x) and any(r[0] >= x.row for r in cuts_of()): return x
def most_():
  """How many tokens the past can hold with the model of the next reply, by the list of models, or else as the last reply said."""
  s = view.talk.state
  return known_now().get("window") or s.get("window") or 0 if s.get("model") else 0
def context_bar(wide, of=None):
  all_, most = of or filling()[1], most_()
  if not most: return [("━" * wide, "line")]  # a share of what nobody knows would be a guess
  signs = [(sign, look_) for said, look_ in bar([(n, (KINDS | CACHE)[kind][0]) for kind, n in all_.items()], wide, most) for sign in said]
  if wide >= 20 and 0 < (at := compacts_at()) < most: signs[int(wide * at / most)] = "┿", "dim"
  return [("".join(sign for sign, _ in those), look_) for look_, those in itertools.groupby(signs, lambda each: each[1])]
def paid_by():
  """The tokens of the last reply by how they were paid."""
  s, used = {} if fresh_cut() else view.talk.state, sum(filling()[1].values())
  cached = min(used, s.get("cached", 0))
  added = min(used - cached, s.get("written", 0))
  return {"From the cache": cached, "Added to it": added, "Not cached": used - cached - added}
def compacts_at():
  """At how many tokens the agent makes its past shorter by itself, by the kit that does it, or 0."""
  return show("compacts", view.talk.state.get("model") or "", most_()) or 0
def full(share): return "bad" if share >= 0.9 else "warn" if share >= 0.7 else ""
@draws("filled")
def _(below):
  """How full the past is, at the end of the first row of a window with no side."""
  used = sum(filling()[1].values())
  if not used: return []
  if not most_(): return [(f"  {size(used)}", "faint", "context")]
  return [("  " + "context " * (me.width >= 80), "faint", "context"), *[(*each, "context") for each in context_bar(8 if me.width >= 80 else 5)], (f" {used / most_():.0%}", full(used / most_()) or "dim", "context")]

# The panel: what fills the context, above its bar at the side, or as the head of the page where the window has no side.

FILED = "Files", "Memory files"
def by_file(those):
  """The same with each file once, where it was first read, however often it was read or changed."""
  got = {}
  for p in those: got.setdefault((p.kind, p.title) if p.kind in FILED else p.at, []).append(p)
  return [types.SimpleNamespace(**{**vars(ps[0]), "tokens": sum(p.tokens for p in ps), "how": f"  {len(ps)} times" * (len(ps) > 1)}) for ps in got.values()]
def read_around(row_):
  """How many tokens the last reply before a row read and the first one behind it, or 0 where it is not here."""
  read_ = [(a.row, a.took) for a in view.talk.log if isinstance(a, Act) and a.took]
  return next((n for at, n in reversed(read_) if at < row_), 0), next((n for at, n in read_ if at > row_), 0)
def kind_line(said, on_, name, right, *more, lead="  "): return text((said, "bold" if on_ else ""), *more, lead=lead, right=right, cut=True, fill="mark" if on_ else "", on=name)
def panel(wide):
  """What fills the context, by kind in the order in which it is read, or by what came from the cache."""
  s, v, (those, all_) = view.talk.state, one("Context"), filling()
  used, whole_, here = sum(all_.values()), most_(), v.stands()
  cuts_, past_ = cuts_of(), past_of()
  right = lambda n: [(size(n and max(1, n)), "dim"), (f"{n / whole_:>7.1%}" if whole_ else "", "faint")]
  rows = v.largest(wide) if here and breadth() else []
  if cuts_:
    first = max(0, min([len(cuts_) - 5, *[n for n, (row_, _) in enumerate(cuts_) if row_ == past_]]))  # the one that is open is always among them
    rows += [text(("Earlier contexts", "dim"), ("  kept for you", "faint"), right=(str(len(cuts_)), "faint")), *[text((f"until {clock(at)}", "bold" if row_ == past_ else "dim"), lead="  ", right=(size(n_), "faint") if (n_ := read_around(row_)[0]) else "", cut=True, fill="mark" if row_ == past_ else "", on=f"past {row_}") for n, (row_, at) in [*enumerate(cuts_)][first:first + 5]], ""]
  way = lambda name: (f"  {name}  ", "bold tab" if past_ or reads.by == name else "dim", f"by {name}")
  rows += [text(way("Kind"), *[way("Cache")] * (not past_)), ""]
  if past_ or reads.by == "Kind":
    count_ = lambda kind: once(("count", kind), lambda: len({p.title for p in those if p.kind == kind})) if kind in ("Skills", "Memory files", "Files") else 0
    rows += [text((f"as it stood {hours_of(past_)}", "dim") if past_ else (short(s.get("model") or "no model", wide), "dim", "view model"))]
    for kind, n in {"Everything": used, **all_}.items():
      on_, many_ = here and (v.kind or "Everything" * (v.part is None)) == kind, count_(kind)
      rows.append(kind_line(kind, on_, f"kind {kind}", [right(n)[0], (f" of {size(whole_)}", "faint")] if whole_ and kind == "Everything" else right(n), (f"  {many_}" * bool(many_), "faint"), lead=icon("swatch", KINDS.get(kind, ["dim"])[0])))
    if whole_: rows.append(text("Free", lead=icon("swatch", "line"), right=right(max(0, whole_ - used)), cut=True))
  else:
    paid = [text(kind, lead=icon("swatch", CACHE[kind][0]), right=[(size(n), "dim"), (f"{n / (used or 1):>7.1%}", "faint")], cut=True, on=f"paid {kind}") for kind, n in paid_by().items() if n >= 1]
    if lasts := 0 if fresh_cut() else s.get("lasts", 0):
      paid.append(text((f"The cache ends at {clock(lasts)}" if before(lasts) else f"The cache ended at {clock(lasts)}", "dim"), cut=True))
    rows += paid + [""] * (2 + len(all_) + bool(whole_) - len(paid))  # the switch stays under the pointer
  return [*rows, ""]
def hours_of(row_):
  """From when to when a past was the one that the model read."""
  cuts_ = cuts_of()
  n = next((n for n, each in enumerate(cuts_) if each[0] == row_), 0)
  return f"until {clock(cuts_[n][1])}" if not n else f"from {clock(cuts_[n - 1][1])} to {clock(cuts_[n][1])}"
put_away = {}  # each session as it stood when this window began, those that ended too: what they cost stays in the sum
@on("view")
def knows_costs(id):
  if not put_away: send("sessions", then=lambda got, why: put_away.update({each["id"]: each for each in got or []}), folder=None, ended=True)
def costs(wide):
  """What this session cost at list price, and at the right what all of its project did."""
  s, own = view.talk.state, view.talk.state.get("project")
  mine, all_ = s.get("cost") or 0, sum(each.get("cost") or 0 for each in (put_away | stands).values() if each.get("project") == own)
  own_, right_ = f"${mine:,.2f}" if mine else "no price known", f"  all {'sessions ' * (wide > 34)}${all_:,.2f}" * (all_ > mine)
  return text((own_, "dim" if mine else "faint", "orders /usage"), (" at list price" * (mine > 0 and len(own_ + right_) + 14 <= wide), "faint", "orders /usage"), right=(right_, "faint", "orders /usage"), cut=True)
@draws("filling")
def _(below, wide, whole=False):
  """The context at the side: its share, its bar and what it cost on the last three rows, and above them what fills it while it is open. whole: also while it is folded."""
  (_, all_), open_ = filling(), reads.open or whole
  used, whole_ = sum(all_.values()) or view.talk.state.get("used", 0) * (not known.parts), most_()
  mine = paid_by() if open_ and reads.by == "Cache" and not fresh_cut() and not past_of() else all_
  counts_ = [(f"{size(used)}" if used or whole_ else "", "dim"), (f" of {size(whole_)}  " if whole_ else "", "faint")] if not open_ or not whole_ else []
  return column(*(panel(wide) if open_ else []), text(("Context", "bold"), icon(" open" if open_ else " folded"), right=[*counts_, (f"{'≈ ' * bool(fresh_cut() or past_of())}{used / whole_:.0%}" if whole_ and used else "", full(used / whole_) if whole_ else "")], cut=True, on="context"),
    text(*context_bar(wide, mine), cut=True, on="context"), costs(wide))

# The page: each part with its text.

ROWS, MOST = 60, 40  # a long part that is open alone is cut into pieces of so many rows, and among others only so many of its rows show
class Context(Page):
  """What the model reads, all of it, one kind or one part. Only the parts near the screen are asked for and drawn. He goes on writing below it, and what he sends brings the talk back."""
  writes, finds = True, False  # finds: what he types is what he seeks here
  kind, sought, part, at, hid, low, came, past = "", "", None, 0, 0, False, (), 0  # past: the row at which the past ended that he reads, or 0 for that of now. at: the item at the top of the screen, and hid how many of its rows are above it. low: he went to the end. came: where he stood before he opened one part
  def those(self):
    all_ = parts_read()
    if self.part is not None and self.part < len(all_): return [p for p in all_ if p.at == self.part or p.kind in FILED and (p.kind, p.title) == (all_[self.part].kind, all_[self.part].title)]
    some = [p for p in all_ if self.kind in ("", p.kind)]
    words_, self.waits = self.sought.lower().split(), 0
    if words_:
      for p in reversed(some): self.waits += self.waits < 20 and said_of(p) is None  # so many at a time, until all of it is here
    def holds():
      holds_ = lambda said: all(w in said.lower() for w in words_)
      those = [p for p in some if holds_(f"{p.title} {p.name}")] or [p for p in some if holds_(p.said or "")]  # those that are named so, or else those that say it
      return sorted(by_file(those), key=lambda p: -p.tokens) if self.kind == "Files" else those  # a list of names, so the largest is the first
    return once((self.kind, self.sought, bool(words_) and sum(p.said is None for p in some)), holds)
  def items(self):
    """What the page is made of, each as its key and what draws it."""
    those, alone_, made_ = self.those(), self.part is not None, []
    if not breadth() and not me.parts and not alone_: made_.append((f"panel {reads.by}{self.kind}", lambda: column(*panel(within())[:-1], costs(within()), "", *self.largest(within()) * (self.kind != "Files"))))  # its price too, where no side has it
    if (self.kind == "Files" or me.parts) and not alone_: return made_ + [(f"file {p.at}", lambda p=p: self.head_of(p)) for p in those]
    for p in those[-8:]: said_of(p)  # the end is here before he goes there
    for n, p in enumerate(those):
      said = said_of(p) if alone_ else p.said
      many_ = max(1, -(-(said.count("\n") + 1) // ROWS)) if alone_ and said else 1
      late = p.late and not (n and those[n - 1].late)
      made_ += [(f"part {alone_} {p.at}.{k} {said is None}", lambda p=p, k=k, late=late: self.drawn(p, k, late)) for k in range(many_)]
    if alone_ and (then := self.next()): made_.append(("next", lambda: column("", text(("Next  ", "dim"), (then.title, ""), (then.how, "dim"), right=(f"  {size(then.tokens)}", "dim"), cut=True, on=f"reading {then.at}"))))
    return made_
  def largest(self, wide):
    """The six largest parts of what is open, each by its command or file."""
    those = once(("largest", self.kind), lambda: sorted(by_file(p for p in parts_read() if self.kind in ("", p.kind) and not p.late), key=lambda p: -p.tokens)[:6])
    return [text((f"Largest{' in ' * bool(self.kind)}{self.kind}", "dim")), *[kind_line(tailed(p.title, wide - 10) if p.kind in FILED else p.title, p.at == self.part, f"reading {p.at}", (size(p.tokens), "dim")) for p in those], ""]
  def next(self):
    all_ = parts_read()
    return next((p for p in all_[self.part + 1:] if self.kind in ("", p.kind) and (p.kind not in FILED or p.title != all_[self.part].title)), None) if self.part is not None else None
  def head_of(self, p): return text((p.title, "bold"), (p.how, "dim"), lead=icon("swatch", KINDS[p.kind][0]), right=(f"  {size(max(1, p.tokens))}", "dim"), cut=True, on=f"reading {p.at}")
  def drawn(self, p, k, late):
    said, alone_ = said_of(p), self.part is not None
    head = [text(("Comes with the next reply", "bold")), ""] * late + [self.head_of(p), ""] if not k else []
    if said is None:
      asks_ = max(at for n_ in p.nums if isinstance(at := texts[view.id, past_of(), *n_], (int, float)))
      return column(*head, text(*([""] if before(asks_ + 0.4) else shine("loading", "dim")), lead="  "), "")  # most come at once, and a word that stands for a moment is a blink
    return once((p.at, k, late, alone_), lambda: self.written(p, k, head))
  def written(self, p, k, head):
    """The same once its text is there: its Python, with the number of each line."""
    alone_, rows = self.part is not None, inked(p.texts, p.lang)
    lo = k * ROWS
    hi = lo + ROWS if alone_ else MOST if len(rows) > MOST + 3 else len(rows)  # no row says that one more follows
    more_ = [text((f"{many(len(rows) - hi, 'more line')}", "accent"), lead="  ", on=f"reading {p.at}")] if not alone_ and len(rows) > hi else []
    return column(*head, *[text(*inks_, lead=(f"{n:>5}  ", "faint aside"), fill="quiet", role="code", inset=2) for n, inks_ in enumerate(rows[lo:hi], lo + 1)], *more_, *[""] * (hi >= len(rows) or not alone_))
  def head(self):
    those = self.those()
    name = those[0].title if self.part is not None and those else self.kind or "Everything"
    left = [(name, "bold"), (f" of {view.talk.name}" * bool(view.talk.name) * (me.width >= 100), "dim"), (f"  {hours_of(self.past)}" if self.past else "", "warn"), (f"  {many(len(those), 'part')}  {size(sum(p.tokens for p in those))} tokens", "dim")]
    return headed(left, self.writes_in(self.sought, hint="type to find", grow=True)) if self.finds else text(*left, right=way_out(), left=2, cut=True)
  def body(self): return [draws_() for _, draws_ in self.items()]  # for an app, which scrolls by itself
  def tall(self, n): return me.laid.get(self.shown[n][0])
  def draw(self):
    self.shown = those = self.items()
    if not those: return column(paged(self.head()), "", paged(text(("looking through all of it" if self.waits else f"nothing holds “{self.sought}”" if self.sought else "Nothing yet: the model reads this at its first reply", "dim"), left=2)), grow=True)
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
    all_ = sum(rows)
    return self.scrolled(self.hid, made_, **({"bar": [sum(rows[:self.at]) + self.hid, me.room, all_]} if all_ > me.room else {}))
  def moves(self, rows):
    """Down by so many rows, to the last one at most, where it stays while the text of the last part comes in."""
    if not getattr(self, "shown", None): return
    last, high = len(self.shown) - 1, lambda n: self.tall(n) or tall(self.shown[n][1](), me.width)  # one that no frame has shown yet is measured here
    if rows: self.low = rows >= 1 << 20
    if self.low: self.at, self.hid, rows = last, high(last), 0
    if rows <= -1 << 20: self.at = self.hid = rows = 0
    self.hid += rows
    under, n = -self.hid, self.at
    while n <= last and under < me.room - 1: under += high(n); n += 1
    if under < me.room - 1: self.hid -= me.room - 1 - under
    while self.hid < 0 and self.at: self.at -= 1; self.hid += high(self.at)
    self.hid = max(0, self.hid)
    while self.at < last and self.hid >= high(self.at): self.hid -= high(self.at); self.at += 1
  def opens(self, kind=None, part=None):
    """Another part of it, from its first row on."""
    if part is not None and self.part is None: self.came = self.kind, self.sought, self.at, self.hid
    self.kind, self.part, self.at, self.hid, self.low = self.kind if kind is None else kind, part, 0, 0, False
    if part is None: self.sought, self.finds = "", False
  def turns(self, by_):
    """To the past before or after the one that he reads. The last one is that of now."""
    ways = [*(row_ for row_, _ in cuts_of()), 0]
    self.goes_past(ways[max(0, min(len(ways) - 1, nth(ways, self.past, len(ways) - 1) + by_))])
  def goes_past(self, row_):
    if row_ != self.past: self.past = row_; self.came = (); self.opens(self.kind)
  def steps(self):
    those = ["", *filling()[1]]
    self.opens(those[(those.index(self.kind) + 1) % len(those)] if self.kind in those else "")
  def keys(self):
    then, esc_, find_ = self.next(), ("esc", "all" if self.finds else "back", self.ends), [("ctrl+f", "find", self.seeks)] * (not self.finds)
    if not self.finds and found(): return []  # the list over his input has them
    if draft.text and not self.finds: return [*[each for each in super().keys() if each[0][:4] == "page"], ("enter", "send", self.sends), *find_, esc_]
    turns_ = [("left", "earlier context", lambda: self.turns(-1)), ("right", "later one" * bool(self.past), lambda: self.turns(1))] if self.part is None and not self.sought and view.talk.state.get("cuts") else []
    return [*super().keys()[:-2], *turns_, ("enter", "", lambda: None), *find_, ("tab", "next part" if then else "one kind", (lambda: self.opens(part=then.at)) if then else self.steps), esc_, ("ctrl+c", "", self.ends)]
  def seeks(self):
    if self.part is not None: self.ends()
    self.finds = True
  def sends(self): keys.on = ""; sends()
  def type(self, name, said):
    if not self.finds: return False
    self.sought, self.at, self.hid, self.low = typed_in(self.sought, name, said), 0, 0, False
  def ends(self):
    if self.part is not None and self.came: self.part = None; self.kind, self.sought, self.at, self.hid = self.came; self.came = ()
    elif self.finds: self.finds, self.sought, self.at, self.hid = False, "", 0, 0
    else: keys.on = ""
def shows_context(kind="", part=None):
  """Open the page, or turn it to another kind or part. The same one again leads back: from a part to its kind, to all, and to the talk."""
  v = one("Context")
  if not v.stands(): show_view("Context", kind=kind, part=part, past=cut_at(view.older))
  elif part is not None: v.ends() if v.part == part else v.opens(v.kind, part)
  elif v.part is None and v.kind == kind: v.opens("") if kind else v.ends()
  else: v.opens(kind)
@press("kind", tip=lambda kind: f"{KINDS[kind][1] if kind in KINDS else 'all that the model reads, from first to last'}   click to " + ("open it" if not one("Context").stands() or one("Context").kind != kind.replace("Everything", "") else "go back"))
def _(kind): shows_context("" if kind == "Everything" else kind)
@press("reading", tip="click to read it alone, and again to go back")
def _(n): shows_context(part=int(n))
@press("by", tip=lambda name: "what stands in the context" if name == "Kind" else "what the last reply found in the cache")
def _(name): reads.by = name
press("paid", tip=lambda name: CACHE[name][1])(lambda _: None)
def anew_at(row_): return not one("Context").stands() and (c := hides()) and cut_at(c.row) == int(row_)  # beside the talk it leads there, and in the context to what the model read then
@press("past", tip=lambda row_: "click to read what stood here before /clear" if anew_at(row_) else "what the model read before it was compacted   click to " + ("go back to that of now" if past_of() == int(row_) else "open it"))
def _(row_):
  if anew_at(row_): remembers(); return goes_older()
  if not one("Context").stands():
    if past_of() == int(row_): return shows_older(0)
    show_view("Context", kind="", part=None, past=0)
  one("Context").goes_past(0 if past_of() == int(row_) else int(row_))
@menu("past")
def _(row_): return [(hours_of(int(row_)), None), ("read what the model read then", lambda: presses(f"past {row_}")), ("go to it in the talk", lambda: jumps(int(row_)))]
def jumps(row_):
  """Show the talk at a row of the log, however old it is."""
  keys.on = ""
  if hides() and row_ <= hides().row: shows_older(hides().row)
  if each := next((each for each in page() if isinstance(each, Said) and each.row == row_), None): leaps(each.key)
  elif not view.talk.whole: older(row_, lambda: jumps(row_))
@command
def context_():
  """See what fills the context, and all that the model was given."""
  if breadth(): reads.open = not reads.open; opens("side context", context_ if reads.open else None)
  elif one("Context").stands(): keys.on = ""
  else: shows_context()
key("f4")(context_)
press("context", tip=lambda _: in_one(f"{size(view.talk.state.get('used') or 0)} of {size(most_())}" if most_() else "", f"it chooses what stays at {size(at)}" if (at := compacts_at()) else "", "click to " + (("fold it" if reads.open else "show what fills it") if breadth() else "see what fills it")))(lambda _: context_())
@menu("context")
def _(_): return [("fold it" if reads.open else "show what fills it", context_), ("read all of it", lambda: shows_context())]
