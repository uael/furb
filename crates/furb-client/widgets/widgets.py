"""widgets: the page from its top to its foot: its colors, what people and agents said, and the programs that ran or run."""
def luma(color):
  one = [v / 12.92 if (v := int(color[i:i + 2], 16) / 255) <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5)]
  return 0.2126 * one[0] + 0.7152 * one[1] + 0.0722 * one[2]
@functools.lru_cache(64)
def seen_on(color, paper, least):
  """A color as near to this one as can be read on a paper: its contrast is that high at least."""
  toward = "#ffffff" if luma(paper) < 0.18 else "#000000"
  for step in range(21):
    made = mix(color, toward, step / 20)
    a, b = luma(made), luma(paper)
    if (max(a, b) + 0.05) / (min(a, b) + 0.05) >= least: return made
  return made
@draws("inks")
def inks(below, dark):
  """What each look is mixed from. A kit can give others, and all are made to be read on the paper."""
  return dict(ink="#e8e6e3", accent="#e0935a", you="#86a8e0", good="#74b3b0", bad="#e8757c", warn="#ddb35f", keyword="#b7a0cf", string="#8db9b1", number="#cfb088", call="#9fb6d0", rose="#d09aa4", link="#8fb4c6") if dark else \
    dict(ink="#1f1d1b", accent="#b5551d", you="#2c5fb3", good="#1d6d70", bad="#bf2f3a", warn="#8a5d00", keyword="#70508f", string="#27655f", number="#7d5620", call="#3a5878", rose="#96404f", link="#2a5f78")
@functools.lru_cache(4)
def looks_on(paper, inks_):
  """The words that name a look. Each color is made for the paper of this terminal, so a text reads on the paper and on each panel."""
  dark = luma(paper) < 0.18
  hues = dict(inks_)
  ink = hues.pop("ink")
  panel, quiet, tab = (mix(paper, ink, a if dark else b) for a, b in ((0.09, 0.07), (0.045, 0.035), (0.24, 0.18)))
  stands_ = "on:" + mix(paper, hues["accent"], 0.3)  # where he stands in a list, and what a press does: warm, since grey on grey is hard to see
  hues = {k: seen_on(v, panel, 4.5) for k, v in hues.items()}
  tint = lambda k, share: "on:" + mix(paper, hues[k], share)
  return hues | {f"mark {k}": seen_on(v, stands_[3:], 4.5) for k, v in hues.items()} | {"mark dim": "", "mark faint": "", "dim": seen_on(mix(paper, ink, 0.62), panel, 4.5), "faint": seen_on(mix(paper, ink, 0.45), panel, 3.1), "line": mix(paper, ink, 0.2), "ember": seen_on(mix(paper, hues["accent"], 0.8), panel, 4.5), "lit": "#fff1e2" if dark else "#2b1204",
    "fill": "on:" + panel, "quiet": "on:" + quiet, "tab": "on:" + tab, "mark": stands_, "over": "#ffffff" if dark else "#000000",
    "plus": tint("good", 0.13), "minus": tint("bad", 0.13), "plusword": tint("good", 0.32), "minusword": tint("bad", 0.32), "live": tint("accent", 0.13),
    "float": "on:" + mix(paper, ink, 0.14 if dark else 0.11), "found": f"{paper} on:{hues['warn']}", "code": "mono " + mix(paper, ink, 0.82) + " on:" + mix(paper, ink, 0.08), "link": hues["link"] + " under"}

@draws("theme")
def theme(below):
  looks_ = looks_on(me.paper, tuple(show("inks", luma(me.paper) < 0.18).items()))
  still_ = {} if setting("motion", True) else dict.fromkeys(("glow", "turns"), "")  # with no look of its own such a word stands still
  return looks_ | still_ | {f"chip-{kind}": f"{seen_on(looks_[hue], looks_['float'][3:], 4.5)} {looks_['float']}" for kind, hue in dict(picture="keyword", paste="number", file="call", skill="rose", agent="keyword").items()}
folded = set()  # by when it goes: what the window says to him that he pressed to one row
def told_of(said, look_, end):
  """What the window says to him. A press folds a long one to a row, its sign as red as before, and the next one opens it."""
  long_ = "\n" in said or len(said) > within() - 6
  return text((short(said) if end in folded else said, look_), lead=icon("notice", look_), cut=end in folded, most=6, on=f"notice {end}" if long_ else "")
@press("notice", tip="click to fold or open it")
def _(end): folded.symmetric_difference_update({float(end)})

def halts():
  """Why nothing goes on here until he acts: the daemon refuses his home, or this session does not open. It stands whole, since its last words say what he can do."""
  s = view.talk.state
  return s.get("why", "") * (s.get("does") == "halted") if me.linked else me.why * (me.now - (me.since or me.began) >= 2)
@draws("screen")
def screen(below):
  """The page. What stands over the input are the views that stand by the facts, as the card of a question. What is lifted lies over the rows before it, so nothing moves as it comes or goes."""
  news.live = False  # until the talk is drawn: what the painter says of another page tells nothing of the place in it
  told_ = [told_of(*each[:3]) for each in [*notices, *[[said, "warn", float(n)] for n, said in enumerate((is_off(), halts())) if said]]]
  those = [v for v in views() if v.name != "Input" and v.stands()]
  drawn_ = lambda *those: [node for v in those for node in [guarded(v.kit, v.name, v.draw)] if node and node is not FAILED]
  floats = drawn_(*(v for v in those if v.floats))
  whole_ = next((v for v in reversed(those) if v.room), None) or next((under for v in those if v.floats and (under := one(v.was)) and under.room), None)
  middle_ = next(iter(drawn_(*[whole_] * bool(whole_))), None)
  air = [""] * (me.height >= 24 and not me.letters)  # what he reads, what he types and what the keys do stand apart, as round plates do with none
  if middle_ and not getattr(whole_, "over", False):
    under_ = [paged(show("list"), lift=True), paged(show("input")), *air] if whole_.writes else []
    return column(paged(show("top")), paged(show("asks in a row", questions()[0])) if questions() else "", middle_, paged(column(*(told_ or [""]), *floats)), *under_, paged(show("foot")))
  over_ = drawn_(*(v for v in those if not v.room and not v.floats))
  if not middle_ and is_first(): return opening(over_, told_, floats)
  far, told_ = behind if middle_ else lambda node: node, plate(column(*told_), "fill", soft=False) if told_ else None  # a list over the talk leaves it in its place, half as bright
  sight.over = None if middle_ else told_
  told_ = paged(told_, lift=True) if told_ else None
  return column(far(paged(show("top"))), "", far(show("room")), far(show("new")) or "", None if middle_ else told_, *[far(paged(node)) for node in over_], None if middle_ else paged(show("list"), lift=True),
    far(paged(show("input"))), paged(middle_, lift=True), *air, told_ if middle_ else None, *floats, paged(show("foot")))

# The first screen.

def is_first():
  """Whether nobody said a word here yet, so that the input stands in the middle with what one asks first."""
  return fresh() and not unsent() and not questions() and not halts()
def opening(over_, told_, floats):
  """What to do here, the place to say it and its keys, as one thing. It goes to the foot with the first message."""
  wide, me.width = me.width, min(me.width, 84)
  try:
    list_ = show("list")
    airy = [""] * (me.height >= (30 if list_ else 24))  # a list that he opens leaves its keys on the screen
    page_ = column(text(("furb", "bold accent"), lead="  "), "", show("welcome"), "", *over_, show("input"), list_, *airy, show("foot"), *told_, show("offers"), "", before_clear() or text(("Work continues after you close this window.", "faint"), lead="  "))
    side = (wide - me.width) // 2 + edge()
  finally: me.width = wide
  low = 15 if airy else 9
  return column(paged(show("top")), *[""] * max(1, min((me.height - low) * 2 // 5, me.height - low - 14 * bool(list_))), box(page_, edge="none", left=side, inset=side), middle(""), *floats)
def before_clear():
  """After a /clear the page is that of a new session, and one quiet row leads to what stood there."""
  if hides(): return text(("Read what stood here before", "dim", "back"), *[("   go back there by ", "faint"), ("/rewind", "dim", "orders /rewind")] * (("command", "rewind") in doors), lead=icon("back", "faint"))
draws("offers")(lambda below: None)  # what a kit offers to begin with, below the input of the first screen
@draws("welcome")
def welcome(below):
  """What a new session asks, and which model answers as whom."""
  name, each, at = model_now()[0], known_now(), homed(rooted())
  who = next((a.get("who") for a in me.accounts if a["name"] == each.get("by")), "")
  answers_ = (f"{name} is not ready. {each['why']}", "bad", "view model") if each.get("why") else (f"{name} answers as {who}", "dim") if who else ("No model is chosen yet", "warn", "view model") if not name and me.linked else ""
  return column(text("What shall we do", *[" in ", (at.rpartition("/")[2] or "/", "bold", "view projects")] * (at != "~"), "?", lead="  "), text(answers_, lead="  ") if answers_ else None)

def is_gone():
  """Whether the link is cut and he should know. A daemon that begins anew is back within two seconds, and nothing blinks for that."""
  return not me.linked and not (view.talk.come and before(me.since + 2))
@draws("top")
def top(below):
  """Where he is, what is wrong with the way there, who works beside it and how full the past is."""
  folder, _, last = homed(rooted()).rpartition("/")
  off = homed(stands_off()).removeprefix(f"{folder}/{last}/")
  first, name = is_first(), view.talk.name if view.talk.name != "main" or len(near()) > 1 else ""  # the only session of a folder needs no name
  why = [("a newer furb is here  ", "dim"), ("take it", "accent", "newer")] if me.newer else []
  if is_gone() or view.id and not view.talk.come: why = [*shine("loading the session" if me.linked else "gone" if me.why else "starting", "warn"), (f" {seconds(me.now - (me.since or me.began))}", "dim")]
  alone_ = not breadth() and (not why or me.width >= 80)  # with no side beside the talk
  those, filled_ = near(rooted()) if alone_ else [], alone_ and not first and show("filled") or []
  back = [(*icon("back"), "back")] * bool(view.was or hides()) + [(*icon("next"), "ahead")] * bool(view.ahead)
  room_ = within() - 14 - measured(back) - len(me.at + name) - measured(pieces([*why, *filled_]))
  beside_ = counted(those, room_ - len(last) - 2)  # the folder keeps its name: where the agent stands goes first, then who is paused or works
  if not counted([s for s in those if s["id"] != view.id]): beside_ = [(f"   {len(those)} sessions", "dim")] * (len(those) > 1)
  room_ -= measured(beside_)
  if room_ - min(len(off) + 6, 30) < len(last) + 2: off = ""
  folder, _, last = tailed(f"{folder}/{last}" if folder else last, room_ - min(len(off) + 6, 30) * bool(off)).rpartition("/")
  return text(*[("furb  ", "bold accent")] * (not first), *back, (f"{me.at}  " * bool(me.at), "warn"), (name + "  " * bool(name), "bold", "view sessions"), (folder + "/" * bool(folder), "faint", "folder"), (last or "/", "" if name else "bold", "folder"), *[("   in ", "faint"), (tailed(off, 24), "dim")] * bool(off), lead="  " * bool(me.letters), right=[*why, *[(*each[:2], "view sessions") for each in beside_], *filled_], cut=True)
press("orders", tip="click to do it", acts=True)(lambda line: order(line))
press("newer", tip="click to take the newer furb. What runs goes on")(lambda _: reload())
press("folder", tip=lambda _: f"{homed(rooted())}   click to copy it")(lambda _: copy(rooted()))
press("view", tip=lambda name: of_view(name))(lambda name: show_view(name.capitalize()))

@draws("status")
def status(below):
  """What the tab of the terminal says, and behind that, when he looks elsewhere, for what it calls him and with which words."""
  takes_newer()
  if those := questions(): return ["asks", (said := short(unmarked(those[0].text), 80)), those[0].key, f"furb asks: {said}"]
  return ["works" if any(shown(a) or a.kind == "reply" for a in running()) else "rests", view.talk.name or me.folder.rpartition("/")[2] or "furb", *over()]

# The place where he reads.
place = state("place", key="", skip=0, seen=0, met="", high=0, top=[])  # the last row that he sees, or no key at the end, and how many of its own are below. seen: the row up to which he saw all. met, high: where what is new began, with how many rows. top: where the screen began then, since another size has another last row
sight = types.SimpleNamespace(place=None, top=0, hold="", opened="", drawn={}, folds={}, last="", keys=[], ends=True, seek=None, waits=0, hit=None, to=False, none="", left=0.0, parts={}, over=None)  # hold: the row that he pressed. over: what lies over the end of the page
def typed_as(code_, did=""):
  """A program of a person as he wrote it: /name with its words where it is one command, and what a press of his ran in the words of that press."""
  if did: return did
  code_ = re.sub(r"\A\s*__builtins__\['(\w+)'\]\(", r"\1(", code_)
  try: node = ast.parse(code_.strip(), mode="eval").body
  except SyntaxError: return code_
  if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id not in [c["name"] for c in commands()]: return code_
  as_word = lambda x: {True: "yes", False: "no"}.get(value, str(value)) if isinstance(value := ast.literal_eval(x), bool) else str(value)
  try: words_ = [as_word(x) for x in node.args] + [f"{k.arg}={as_word(k.value)}" for k in node.keywords]
  except ValueError: return code_
  return " ".join([f"/{node.func.id}", *words_])
def controls_of(key_, s):
  """A stop, a pause or a resume that is on its way, in the words that it will have: he never wrote its code."""
  acts_ = [re.fullmatch(r"(stop|pause|resume)\((?:'([^']*)')?\)", each) for each in s.line.get("code", "").strip().split("; ")]
  if not all(acts_): return None
  names = [each[2] for each in acts_ if each[2]]
  return Said(view.talk, key_, s.at, me.who, names[0] if len(names) == 1 else "", sort=acts_[0][1], by=key_, names=under_it(*names) if acts_[0][1] == "stop" else names, plain=True, got=s.got)
def unsent():
  """What he sent and no row holds yet, as it will stand there. A pause holds once its program is over."""
  return [controls_of(key_, s) or Said(view.talk, key_, s.at, me.who, s.line.get("text") or typed_as(s.line.get("code", ""), s.line.get("did")), plain=s.line["do"] == "run" and (s.line.get("did") or "/")[0] == "/", got=s.got) for key_, s in sent.items() if s.line["do"] in ("say", "ask", "run") and s.line.get("in") == view.id and (s.row not in view.talk.here or controls_of(key_, s) and view.talk.acts[f"run{s.row}"].end is None)]

def drawn_row(one):
  """A row as the last frame had it, until a word comes or it asks for a frame of its own."""
  key_ = key_of(one)
  if (had := sight.drawn.get(key_)) and had[0] == (me.seq, me.width, me.height): return had[1]
  due, me.due, me.drawing = me.due, None, key_
  node = show("programs", one) if isinstance(one, list) else show("program" if one.kind == "reply" else "command", one) if isinstance(one, Act) else show(one.sort, one)
  me.drawing = ""
  if me.due is None: sight.drawn[key_] = (me.seq, me.width, me.height), node
  me.due = min((t for t in (due, me.due) if t), default=None)
  return node

def afar(node, name, low, high, parts):
  """A tall widget with empty rows for what is far from the screen, since each key lays out the whole page. Between low and high, counted from its end, it stands as it is. What was never laid out is named in all its levels, so one page learns their heights."""
  kind, how, *inside = node
  if kind == "b" and inside: return [kind, how, afar(inside[0], name, low, high, parts)]
  if kind != "c": return node
  those, made, least, most = inside[0], [], 0, 0
  many = 64 if len(those) > 64 else 1  # counted from its beginning, so what is written behind it leaves the parts before as they are
  for n in reversed(range(0, len(those), many)):
    part_, key_ = those[n:n + many], f"{name} {n}"
    if sight.parts.get(key_) != part_: me.laid.pop(key_, None)
    parts[key_], tall = part_, me.laid.get(key_)
    if tall and (least > high or most + tall < low): made.append(text("\n" * (tall - 1)))
    else:
      each = part_[0] if many == 1 else column(*part_)
      made.append(column(each if tall and tall <= 3 * me.height else afar(each, key_, low - most, high - least, parts), named=key_))
    least, most = least + (tall or 0), most + (1 << 60 if tall is None else tall)
  return [kind, how, made[::-1]]

def row_at(rows, n):
  """A row of the page, with no empty one above it under a round plate of a person."""
  node, said_ = drawn_row(rows[n]), rows[n - 1] if n else None
  return [*node[:2], node[2][1:]] if me.letters and node and is_a("talk", said_) and said_.who[:1] == "@" and node[0] == "c" and node[2][:1] == nodes([""]) else node

@draws("room")
def room(below):
  """The rows from where he reads upwards, one and a half screens of them. The painter keeps the row that he reads in its place."""
  rows, keys, t = [*page()], [*page_keys()], view.talk
  last = next((n for n in range(len(rows), 0, -1) if isinstance(rows[n - 1], list) or rows[n - 1].place < 1 << 60), 0)
  rows[last:last] = new = unsent()  # above what runs, as it will stand once the log has it
  keys[last:last] = map(key_of, new)
  if not rows and me.barred and not view.id: return middle(text((me.barred, "warn")))
  if not rows and t.come and not fresh(): older()
  if not rows and (halts() or fresh()): return middle("" if halts() else show("welcome"))
  if not rows or news.opens and reaches(lets.most, lambda: vars(me).update(near=me.now)): return middle(text(*shine("Loading the session", "dim")) if me.now - (me.near if rows else me.began) >= 1 else again(1) or "")
  if folds != sight.folds: sight.folds = {**folds}; sight.drawn.clear()  # what he opens shows at once, and also while the link is cut
  settles()
  still_ = (place.key, place.skip) == (sight.last, me.skip)  # he did not move since the last frame
  top_ = place.top[2:] if news.opens and place.top[:2] == [place.key, place.skip] else []
  if place.key and place.key not in keys:  # it stands in one row with others now, or is gone, and the one above it is still there
    was = above_it()
    to = next((key_of(each) for each in rows if isinstance(each, list) and any(x.key == place.key for x in each)), "") or next((k for k in was if k in keys), "")
    place.skip -= sum(me.laid.get(k, 1) for k in was[:was.index(to)]) if to in was else 0
    place.key = to
  place.skip = max(place.skip, 0) * bool(place.key)
  first, news.live, from_ = first_row(rows) * (not sight.hit), True, []  # what he found goes before what is new
  if not first and top_ and top_[0] in keys: first, *from_ = top_
  sight.place = (place.key, place.skip) if still_ and not first else None
  at, skip, hold = keys.index(first or place.key) if first or place.key else len(rows) - 1, place.skip * (not first), sight.hold
  if sight.to and sight.hit: at = keys.index(sight.hit[0]) if sight.hit[0] in keys else at
  if hold or sight.to or first or still_ and place.key:  # what gets shorter around the row that he reads, or what he opens or seeks, can need a screen of the rows below it, and only the painter knows how many
    own_ = min(skip, me.laid.get(keys[at], 1))
    while at < len(rows) - 1 and skip - own_ < me.height: at += 1; skip += me.laid.get(keys[at], 1)
  sight.last, sight.ends, sight.keys = keys[at], at == len(rows) - 1, keys
  tall = [*map(me.laid.get, keys, itertools.repeat(4))]
  below_, all_ = sum(tall[at + 1:]) + skip, sum(tall)
  made, left, parts = [], me.height * 3 // 2 + skip, {}
  low, high = (-1 << 60, 1 << 60) if first or sight.seek or sight.to or sight.hold else (skip - me.height, skip + 2 * me.height)  # what he goes to, seeks or opens can stand anywhere
  unknown_ = [n for n in range(min(at + 1, keys.index(news.start) if news.start in keys else at + 1), len(rows)) if keys[n] not in me.laid]
  far = [[keys[n], with_line(keys[n], row_at(rows, n) or "")] for n in [*unknown_, *(n for n in range(at + 1, len(rows)) if keys[n] in me.laid and isinstance(rows[n], Act))][:120]]  # how much stands below, and above it of what is new
  if unknown_[120:]: again(0.05)
  while at >= 0 and left > 0:
    if node := row_at(rows, at):
      node, tall_ = lit_row(keys[at], node), me.laid.get(keys[at])
      if not tall_ or tall_ > 3 * me.height: node = afar(node, f"part {keys[at]}", low, high, parts)
      made.append([keys[at], with_line(keys[at], node)])
      left, low, high = left - (tall_ or 1), low - (1 << 60 if tall_ is None else tall_), high - (tall_ or 0)
    at -= 1
  sight.top = born(rows[max(at, 0)])
  for key_ in sight.parts.keys() - parts.keys(): me.laid.pop(key_, None)
  sight.parts = parts
  if at < 0 and t.first and not t.whole and not hides(): older(); made.append(["older", text(*shine("loading more", "dim"), lead="  ")])
  if len(sight.drawn) > 400: sight.drawn.clear()
  return feed(made[::-1], skip, seek=sight.seek or "", hit=sight.hit, to=sight.to, first=first, into=[n + lined(first) for n in from_], far=far, clear=sight.over, hold="" if sight.to else sight.hold, stay=not sight.ends or skip > 0, still=still_, calm=not any(a.kind == "reply" for a in running()), yields=me.height < 32 and bool(asked_here()), **({"bar": [max(0, all_ - me.room - below_), me.room, all_]} if all_ > me.room else {}), left=edge(), inset=edge())

@on("laid")
def _(*_):
  if not news.live: return  # a page of its own stands there
  sight.hold, sight.to, sight.place = "", False, (place.key, place.skip)
  settles()
def above_it(): return sight.keys[sight.keys.index(place.key)::-1] if place.key in sight.keys else ()
def settles():
  """Where the painter left the page, which it says only when that changed: at its end it follows what comes, and else it stays at the row that he reads."""
  if (place.key, place.skip) == sight.place:
    place.key, place.skip = ("", 0) if sight.ends and not me.skip else (sight.last, me.skip)
    place.top = begins_at()
  sight.place = None
def begins_at():
  """The row of the page with which the screen begins, which of its lines that is and how many it has, without the line over what is new."""
  left_ = place.skip + me.room
  for k in above_it():
    if k not in me.laid: break
    if left_ <= (tall_ := me.laid[k]): return [place.key, place.skip, k, tall_ - left_ - lined(k), tall_ - lined(k)]
    left_ -= tall_
  return []

lets = types.SimpleNamespace(at=0.0, every=10, most=3000, sessions=3)  # after how many seconds it looks again, how many things of a session stand here, and how many sessions where he was
@on("rows", "sessions")
def lets_go_of(*_):
  """Let go of what is long out of sight, since a window stands open for weeks beside a hundred agents. It comes again from the daemon."""
  if me.now - lets.at < lets.every: return
  lets.at = me.now
  near_ = {view.id, *(each.id for those in (view.was, view.ahead) for each in those[-lets.sessions:])}
  for t in [*talks.values()]:
    if t.id not in near_ and t.come and t.state.get("does") != "asks" and not any(q["to"] in ("@people", me.who) for q in t.state.get("asks", ())): leaves(t.id)
    elif (t.id != view.id or not place.key and sight.seek is None) and (gone := t.lets_go(lets.most, sight.top if t.id == view.id else 1 << 60)):
      for key_ in gone if t.id == view.id else (): me.laid.pop(key_, None)
      sight.drawn.clear()
  for key_ in sorted((key_ for key_, had in seen.items() if not had["way"]), key=lambda key_: seen[key_].get("used", 0))[:-200]: del seen[key_]

def scroll(rows):
  """Move by so many rows, up when it is above zero."""
  sight.opened = ""
  keys = page_keys()
  if not keys: return
  settles()
  at, skip = keys.index(place.key) if place.key in keys else len(keys) - 1, place.skip + rows
  tall, leap_ = lambda n: me.laid.get(keys[n], 4), skip > 20 * me.height
  sure = lambda n: leap_ or keys[n] in me.laid  # how tall a row is that no frame had yet the painter finds, and only a leap over hundreds of rows guesses it
  while at and skip >= tall(at) and sure(at): skip -= tall(at); at -= 1
  above_ = 0
  for n in range(at, -1, -1):
    if not sure(n) or (above_ := above_ + tall(n)) - skip >= me.room: break
  else: skip = above_ - me.room  # the first row that is here is the end of the way up
  while skip < 0 and at < len(keys) - 1: at += 1; skip += tall(at)
  if at == len(keys) - 1 and skip <= 0: to_end()
  else: place.key, place.skip = keys[at], max(skip, 0)
key("wheelup")(lambda: scroll(me.turned))
key("wheeldown")(lambda: scroll(-me.turned))
key("pageup")(lambda: scroll(me.room // 2))  # half of what he read stays in sight
key("pagedown")(lambda: scroll(-(me.room // 2)))
key("ctrl+home")(lambda: scroll(1 << 20))

def holds(key_, name):
  """Open or close a thing of the page. Its first row stays under his pointer."""
  folds[name] = not folds.get(name)
  opens(f"row {name}", (lambda: holds(key_, name)) if folds[name] else None)
  sight.hold = sight.opened = key_
  me.dirty = True

# What people and agents said.
BEHIND = re.compile(r'<pasted lines="(\d+)">\n|!\[([^\]\n]+)\]\(((?:[^()\n]|\([^()\n]*\))+)\)')
IMAGE = re.compile(r"\.(png|jpe?g|gif|webp|bmp|tiff?|heic)$", re.I)
NAMED = re.compile(r"(?<![\w@$/.~-])(?:@\"[^\"\n]+\"|@[\w.~/-]*[\w/]|\$[a-z][\w:-]{2,})(?![\w/-])")
SIGN = 0xE000  # the first of the signs that stand for one thing each in a text: a paste, a picture or a file

STANDS = re.compile(f"[{chr(SIGN)}-{chr(SIGN + 999)}]|{NAMED.pattern}")

def titled(what):
  """What a pasted text is, in a few words."""
  rows = what.split("\n")
  if not rows[1:]: return f"{len(what):,} characters"
  if re.search(r"(?m)^(diff --git |@@ -\d)", what): return f"diff +{sum(r[:1] == '+' and r[:3] != '+++' for r in rows)} −{sum(r[:1] == '-' and r[:3] != '---' for r in rows)}"
  sort = "fault " if "Traceback (most recent call last)" in what else "JSON " if what.lstrip()[:1] in ("{", "[") and what.rstrip()[-1:] in ("}", "]") else ""
  return f"{sort}{len(rows):,} lines"
def label(kind, what, name=""):
  """The words of a chip, which none of its rows breaks."""
  return {"picture": f"⊡ {name or what.rpartition('/')[2]}", "paste": f"≡ {titled(what)}"}.get(kind, f"≡{what}").replace(" ", "\u00a0")

@functools.lru_cache(200)
def parted_in(said):
  """A message as a text with one sign for each paste and picture in it, and what each stands for: [kind, what is behind it, its name]."""
  text_, things, at, seek = "", [], 0, 0
  while m := BEHIND.search(said, seek):
    seek, end = m.end(), m.end()
    if m[1]:
      rows = said[end:].split("\n", int(m[1]))
      if len(rows) <= int(m[1]) or not rows[-1].startswith("</pasted>"): continue
      end, thing = len(said) - len(rows[-1]) + 9, ["paste", "\n".join(rows[:-1]), ""]
    elif IMAGE.search(m[3]): thing = ["picture", m[3], m[2]]
    else: continue
    text_ += said[at:m.start()] + chr(SIGN + len(things)); things.append(thing)
    at = seek = end
  return text_ + said[at:], things

def dressed(node, things, key_):
  """A text of the page with each thing in it by its words, and what he opened of them below it."""
  kind, how, inside, *more = node
  if kind in "cr":
    made_ = []
    for each in inside:
      made_.append(dressed(each, things, key_))
      for piece in each[2] if things and each[0] == "t" else ():
        for n in [ord(sign) - SIGN for sign in piece[0] if SIGN <= ord(sign) < SIGN + len(things)]:
          if folds.get(f"pasted {n} {key_}"): made_.append(aired(text(things[n][1], role="code"), "quiet", edge="none", pad=2))
    return [kind, how, made_, *more]
  if kind == "b": return [kind, how, dressed(inside, things, key_), *more]
  if kind != "t" or how.get("role") == "code": return node
  made_ = []
  for said, look_, *on_ in inside:
    at = 0
    for m in STANDS.finditer(said) if not on_ else ():
      n, end = ord(m[0][0]) - SIGN, m.end()
      if 0 <= n < len(things): word_ = [label(*things[n]), f"chip-{things[n][0]}", f"pasted {n} {key_}" if things[n][0] == "paste" else f"file {things[n][1]}"]
      elif m[0][0] == "@" and (to := session_of(m[0][1:])):  # a session, as the draft wrote it or by its name alone
        word_ = [f"{icon('agent')[0]}{to['name']}", "chip-agent", f"goes {to['id']}"]
        end += len((re.match(r" \(session \S+ of [^)\n]*\)", said[end:]) or [""])[0])
      elif "/" in m[0] or "." in m[0] or m[0][0] == "$": word_ = [m[0], "chip-file" if m[0][0] == "@" else "chip-skill", f"orders /skills {m[0][1:]}" if m[0][0] == "$" else f"file {m[0][1:].strip(chr(34))}"]
      else: continue
      made_ += [[said[at:m.start()], look_], word_]; at = end
    made_.append([said[at:], look_, *on_])
  return [kind, how, [p for p in made_ if p[0]], *more]

def said_by(key_): return next((s for s in view.talk.log if s.key == key_), None)
def paste_of(rest):
  """A text that he pasted, by its place in which message."""
  n, _, key_ = rest.partition(" ")
  s = said_by(key_)
  return "".join(each[1] for each in (parted_in(whole_of(s))[1] if s else [])[int(n):][:1])
press("pasted", tip=lambda rest: in_one(first_of(paste_of(rest)), folds_it(f"pasted {rest}")))(lambda rest: holds(rest.partition(" ")[2], f"pasted {rest}"))

def queued(s):
  """Whether no reply has read a message yet that came more than a second ago."""
  if not isinstance(s.row, int) or s.row <= s.talk.state.get("read", 0) or s.own or s.to: return False
  return not before(s.at + 1)
@draws("marks")
def marks(below, s):
  """What stands at the right of a message: its hour, or how far it came."""
  if not hasattr(s, "got"): return [("queued  ", "dim")] * queued(s) + [(clock(s.at), "faint", f"tell when {s.at}")]
  if before(s.at + 0.3): return [("not received yet", "warn")] * (s.at > me.now)  # the clocks stand while nobody answers
  return [icon("done"), ("received", "dim")] if s.got else shine("sending", "dim" if me.now - s.at < 5 else "warn")

def beyond(said, key_, most=12):
  """A long text cut to its first lines, and the row that opens it."""
  rest, open_ = said.count("\n") + 1 - most, folds.get(f"more {key_}")
  if rest < 18: return said, None
  return said if open_ else "\n".join(said.split("\n")[:most]), text(("show less" if open_ else f"… {rest:,} more lines", "dim"), on=f"more {key_}", cut=True)
press("part", tip="click to open or fold it")(lambda rest: holds(rest.partition(" ")[0], f"part {rest}"))
press("more", tip=lambda key_: of_words(key_))(lambda key_: holds(key_, f"more {key_}"))
def whole_of(s, what="text"):
  """A text of a row, whole. A row holds 8 kB of it, and the rest comes into it once he sees or seeks it."""
  left, row = "cut" if what == "words" else "left", s.last if what == "value" else s.row
  if getattr(s, left) and (got := given("whole", 1e9, row=row)):
    if sight.opened: sight.hold = sight.opened  # what comes stands above what he saw of it, and the row that he pressed stays
    vars(s).update({left: 0, what: said_in(got) if what == "text" else got["text" if what == "more" else what]})
  return getattr(s, what)

def hour_beside(said, right):
  """A message in Markdown with its hour in its first row, which is one of its own only where a list, a fence or the like begins it."""
  first, _, more_ = said.partition("\n")
  if "[" in first or not re.match(r"(?!\d+[.)] )[^\W_]", first) or more_[:1] not in ("", "\n"): return column(text("", right=right), markdown(said))
  return column(text(*inline(first), right=right), *["", markdown(more_.strip("\n"))] * bool(more_.strip()))
def cut_of(s):
  """The cut of the past that this question of the agent to itself, or its answer, became. Its row tells of both."""
  if s.to != "itself": return None
  rest = sorted((x for x in s.talk.log if isinstance(x, Said) and x.row >= s.row and (x.sort == "cut" or x.own and x.to == "itself")), key=lambda x: x.row)
  gave_, cut_ = (next((x for x in rest if (x.sort == "cut") == each), None) for each in (False, True))
  return cut_ if gave_ and cut_ and gave_.row < cut_.row and (gave_.left or any(x.strip() and x in cut_.more for x in gave_.text.splitlines())) else None
@draws("talk")
def talk(below, s):
  """A message: of a person on a plate, of the agent as it is, and between agents as one row."""
  if cut_of(s): return None
  if s.writes: each_second()  # each letter of it is new, and no other row
  mine, own, right = s.who == me.who, s.own, show("marks", s)
  if own and s.to and s.to[:1] != "@" and s.to != "itself": right = [("not read yet  " if s.row in s.talk.state.get("unread", ()) else "read  ", "dim"), *right]
  said_ = whole_of(s)
  to = [(" to everyone" if s.to == "@people" else f" to {s.to}", "dim")] if s.to not in ("", me.who) else []
  about = [(f" about {short(s.about, 40)}", "dim")] if s.about else []
  if s.who[:1] == "@":
    said, things = parted_in(said_)
    said, more_ = beyond(said, s.key)
    head = [("you" if mine else s.who, "bold you" if mine else "bold"), *to, *about] if to or about or not mine else None
    if s.plain and said[:1] != "/": body = column(*[text(*(row_ or [""]), role="code", right=right if not n and not head else None) for n, row_ in enumerate(by_line(python(said)))])
    else: body = text((said, "bold" if s.plain else ""), right=None if head else right) if s.plain else text(*inline(said), right=None if head else right) if "\n" not in said and "[" not in said else markdown(said) if head else hour_beside(said, right)
    return column("", plate(column(text(*head, right=right, cut=True) if head else None, dressed(body, things, s.key), more_), "fill", edge="bar", style="you" if mine else "dim"))
  if not own or s.to and s.to[:1] != "@":  # what agents say to each other is one row, and a press opens it
    open_ = folds.get(f"more {s.key}")
    names = [(s.who, "", f"goes {s.who}"), (" asks " if s.ask else " to ", "faint"), (s.to or s.talk.name, ""), *about]
    if not open_: return column("", text(*names, (f"  {short(unmarked(said_), 200)}", "dim"), lead=icon("folded"), right=spaced(*right), **INSET, **unfolds(s)))
    return column("", box(column(text(*names, right=[*right, icon(" open")], **unfolds(s)), markdown(said_)), **BARE))
  return column(text(("A draft, said once the work above is done", "faint"), left=2) if s.quiet == "waits" and (b := awaited(s.talk)) and (me.now - b.at >= 0.5 or again(0.5)) else "", box(column(text((s.who, "bold"), *to, *about, right=right, cut=True) if to or about else None, dressed(markdown(said_, base="dim" * bool(s.quiet)), [], s.key), *([text(), text((s.why, "dim"), lead=icon("stopped" if s.why[:4] == "Stop" else "failed", "dim"), most=3)] if s.why else [])), **BARE))

@draws("cut")
def shrunk(below, s):
  """A line across the page where a past was cut: from how much to how much it came, and a press opens what the agent kept."""
  read_ = [a for a in s.talk.log if isinstance(a, Act) and a.took]  # one that was asked before the cut read the past before it
  was, now_ = next((a.took for a in reversed(read_) if a.row < s.row), 0), next((a.took for a in read_ if a.row > s.row), 0)
  about_ = "" if now_ or fresh_cut() is not s or not (all_ := filling()[1]).get("Engine") else "about "  # the first reply after it counts
  if about_: now_ = round(sum(all_.values()))
  said_ = s.text + f", {size(was)} to {about_}{size(now_)} tokens" * (was > now_ > 0 and s.sign != "anew")
  return more_of(s, text((f"{said_} ", "dim"), lead=("── ", "line"), rest=("─", "line"), right=(f" {clock(s.at)}", "faint"), **INSET, **unfolds(s)), "The agent starts afresh. You can still read all of the talk above" if s.sign == "anew" else "For the agent this stands in place of the talk above. You can still read all of it")
def unfolds(s): return {"cut": True, "on": f"more {s.key}"}
def more_of(s, row_, about_=""): return column("", row_, box(column(*[text((about_, "dim")), ""] * bool(about_), markdown(whole_of(s, "more"))), edge="none", left=4, inset=2) if folds.get(f"more {s.key}") else None)
@draws("note")
def noted(below, s):
  """One line of what furb did, and what stands behind it."""
  if not s.more: return column("", text((s.text, "dim"), lead=icon(s.sign), on=s.on, **INSET))
  open_ = folds.get(f"more {s.key}")  # as each row of work that opens
  return more_of(s, text((s.text, "dim"), lead=icon(s.sign) if s.sign != "came" else "  " if open_ else icon("folded"), right=icon(" open") if open_ else "", **INSET, **unfolds(s)))

@draws("stop", "pause", "resume")
def controlled(below, s):
  """What a stop, a pause or a resume did, who said so, and what follows from it."""
  if s.by == s.text: return None  # its end, told by itself: one that begins again, or whose stop stands above
  by, of = s.talk.acts.get(s.by), s.talk.acts.get(s.text)
  if not of and s.text[:4] == "bash" or of and not of.by and of.kind not in ("reply", "run"): return None  # one of before this page, or what furb asked for itself
  way_ = hasattr(s, "got")  # it is on its way
  his = by and by.kind == "run" and not for_itself(by) or way_
  if of and s.sort != "stop" and not his: return None  # a kit that holds one call for a moment, as until its rules came
  if s.sort == "pause" and [on_ for row, (_, on_) in sorted(s.talk.holds.get(s.text, {}).items()) if way_ or row < s.row][-1:] == [True]: return None  # it was paused already
  who = "You" if way_ or by and by.who == me.who else by.who if his and by.who else s.talk.name or "furb"  # what a reply bears is its account
  of_ = [b for b in map(s.talk.acts.get, s.names) if b and b.by and (s.sort != "stop" or b.end is None or stopped(b))]
  if s.sort == "stop" and not of_ and by and by.who == "furb": return None  # it put the session away
  what = some_of([thing_of(b, 60) for b in of_], 3) or ("the program" if s.text in s.talk.acts else "its question" if re.fullmatch(r".+\.ask\d+", s.text) else s.text or ("all that ran" if s.sort == "stop" else "itself" if who == s.talk.name else "the agent"))
  then = "" if s.text or s.sort == "resume" or s.sort == "pause" and of_ or who != "You" else "  It waits for you" if s.sort == "stop" else "  What runs may end, and nothing new begins"
  agent = next((helper(b) for b in of_ if s.sort == "stop" and b.kind == "ask" and session_of(helper(b))), "")  # it keeps its past
  if agent: then = f"  Open {name_of(agent)} to go on from there"
  elif s.sort == "stop" and of_ and all(b.end is None or b.by in s.talk.acts and stopped(s.talk.acts[b.by].shown[-1]) for b in of_): return None  # the row of the work says so
  return column("", text((f"{who} {dict(stop='stopped', pause='paused', resume='resumed')[s.sort]} ", "dim"), (short(what, max(24, me.width - 30 - len(who + then))), "dim"), (then, "faint", *[f"goes {agent}"] * bool(agent)), lead=icon({"stop": "stopped", "pause": "paused", "resume": "next"}[s.sort]), right=show("marks", s) if way_ else [(clock(s.at), "faint")], **INSET))
