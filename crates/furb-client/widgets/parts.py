# A part words nothing itself: that comes from the functions that draw it in a terminal.

app = types.SimpleNamespace(had={}, most=60, n=0, saw=None, goes=[0, "", ""], heard=0, asked=0, turn=0, told={}, seen=0, wrote="")  # had: what the app has. most: rows of the talk. n: its last draft. saw: where his hand stood. told: drafts that it can have seen. seen: the one under its last, wrote. goes: where furb brought him, counted. asked: rows for the next session
stands_by = state("stands_by", away="")  # the view that stands beside the talk, also while he writes in the talk

def stands_as(s):
  how, at = now_of(s)
  return {"name": called(s), "how": "asks" if asks_now(s) else "works" if how == s.get("does") == "waits" and not (s.get("on") or s.get("until")) else how, "at": at, "says": says_of(s), "more": pieces(show("session", s)), "unread": unread(s), "pinned": s["id"] in pinned()}
def side_part():
  shut, all_ = me.notes.get("shut") or [], []
  for key_, heads in places().items():
    own = key_ == heads[0]["project"]
    rows = [each for s in heads for each in ((s, 0), *below_of(s))]
    yield from ((f"session {s['id']}", stands_as(s)) for s, _ in rows)
    all_.append({"key": key_, "name": project_name(heads[0]) if own else key_, "folder": top_of(heads[0]) if own else "", "shut": key_ in shut, "rows": [[s["id"], deep] for s, deep in rows]})
  yield "side", all_
def lit_in(those, places, seek):
  """These pieces with each place of what he seeks as some of its own, which `places` gets too."""
  cuts, made, at = [n for m in re.finditer(seek, letters(those), re.I) for n in m.span()], [], 0
  places += (lit_ := [[] for _ in cuts[::2]])
  for said, look_, *on_ in those:
    for a, b in itertools.pairwise([at, *(n for n in cuts if at < n < at + len(said)), at + len(said)]):
      n = bisect.bisect(cuts, a)
      made.append([said[a - at:b - at], look_ + " found" * (n % 2), *on_])
      if n % 2: lit_[n // 2].append(made[-1])
    at += len(said)
  return made
def sought_in(node, places, seek):
  if not seek or not isinstance(node, list) or len(node) < 3: return node
  kind, how, held, *more_ = node
  if kind == "t": held = lit_in(held, places, seek)
  elif kind == "table": held = [[lit_in(cell, places, seek) for cell in row_] for row_ in held]
  else: held = [sought_in(each, places, seek) for each in held] if kind in ("c", "r") else sought_in(held, places, seek)
  return [kind, how, held, *more_]
def led_to(those):
  """Where furb brings him: to what he found, to the first that is new as a session opens, else to where he was."""
  if sight.to and sight.hit: sight.to, to = False, [sight.hit[0], "hit"]
  elif news.first: to, news.first = [news.first, "top"], ""
  elif news.opens and those: to = [news.start, "top"]
  elif (place.key, place.skip) != app.saw: to = [place.key, "end"]
  else: return
  app.saw, app.goes = (place.key, place.skip), [app.goes[0] + 1, *to]
def two_sides(left, right):
  """What stands at each side of a row: a list fills the room between them."""
  left = pieces(left)
  at = next((n + bool(said.strip()) for n, (said, look_, *_) in enumerate(left) if "fills" in look_.split()), len(left))
  return left[:at], [*left[at:], *pieces(right)]
def talk_part():
  rows, keys_ = rows_now()
  t, more_ = view.talk, len(rows) > app.most
  if not more_ and t.first and not t.whole and not hides(): more_ = True; len(rows) < app.most and older()
  if t.come and rows: led_to(new_ones()); news.opens = False
  if app.goes[1] in keys_: app.most = max(app.most, len(rows) - keys_.index(app.goes[1]) + 9)
  rows, keys_ = rows[-app.most:], keys_[-app.most:]
  hit, n = sight.hit or ("", 0)
  for key_, one in zip(keys_, rows):
    drawn = sought_in(lit_row(key_, drawn_row(one)), places := [], re.escape(sight.seek or ""))
    if key_ == hit:
      me.hits = len(places)
      for piece in next(iter(places[-1 - n:]), []): piece[1] += " hit"  # he goes back in time
    yield f"row {key_}", drawn
  if rows and at_work() and not goes_now(): keys_ = [*keys_, "thinks"]; yield "row thinks", column("", box(column(text(*shine("Thinking"), lead="  ")), **BARE))  # where the reply comes
  yield from ((f"image {shot.sha}", shot.bytes) for shot in shots.values() if shot.sha and shot.bytes)
  if sight.hold: app.goes, sight.hold = [app.goes[0] + 1, sight.hold, sight.how], ""  # also once the rest of it came
  yield "talk", {"rows": keys_, "more": more_, "new": news.line, "goes": app.goes, "says": [key_of(each) for each in new_ones() if says_it(each) and each.key != news.past and key_of(each) in keys_], "asked": [[key_of(each), short(unmarked(each.text)), clock(each.at)] for _, each in people_said() if key_of(each) in keys_], "asks": asked_below(), "unread": looks() and not all(map(speaks, new_ones()))}
def head_part():
  model, level = model_now()
  yield "head", {"model": ended_(model or "", 40), "effort": level or "default" * bool(efforts()), "id": view.id, "name": view.talk.name, "folder": homed(rooted()), "back": bool(view.was or hides()), "ahead": bool(view.ahead), "stands": pieces(show("standing") or []), "away": bool(me.opens or view.id and not view.talk.come), "first": is_first() and [show("welcome"), show("offers")]}
  yield "frame", show("frame")
  yield "heard", app.heard
  yield "newer", show("newer") or []
  yield "notices", [[("" if of_kit(each) else "A setting isn't used: ") + f"{each[2]}. {homed(each[0])}, line {each[1]}", "warn"] for each in ignored()] + [[homed(said), look_] for said, look_, *_ in notices] + [[said, "warn"] for said in (is_off(), halts() * (not stops_here())) if said]
def beside_part():
  """The side of an app, whole. A bar is shares, each with its ink."""
  (used, most), all_, own = filled(), [(name, n, KINDS.get(name, ["dim"])[0]) for name, n in filling()[1].items()], known_now().get("by")
  made, on, those = {"work": show("work", 60)}, "orders /usage", [a for a in me.accounts if a.get("limits")]
  if those: made["accounts"] = column(text(("Accounts", "bold"), on=on), *[x for a in those for x in (text((a["name"], "" if own in (None, a["name"]) else "dim"), on=on), *[y for name, share, until in a["limits"] if share for y in (text((name, "dim"), (f"  resets {clock(until)}" if until else "", "faint"), right=(f"{share:.0%}", full(share) or "dim"), cut=True, on=on), ["bar", {}, [[full(share) or "dim", share]]])])])
  if used or view.talk.log: made["context"] = column(text(("Context", "bold"), right=(f"{used / most:.0%} of {size(most)}" if used and most else size(used) if used else "fills with the first reply", "dim")), *[["bar", {}, [[ink, n / max(used, most)] for _, n, ink in all_]]] * bool(used and most), *[kind_line(name, False, f"kind {name}", (size(n), "dim"), lead=icon("swatch", ink)) for name, n, ink in all_ if used], *[costs(60), text(("Read all of it", "accent"), on="orders /context")] * bool(used))
  yield "beside", {"rows": nodes(made.get(n) for n in show("frame").get("beside", [])), "work": made["work"], "used": used, "of": most}
def card_part():
  if q := next(iter(on_card()), None):
    hasty(q); whole_ = has_keys(q) or not page()  # one of another session takes a row over what he reads, until he answers it here
    said = {"key": q.key, "from": q.talk.id, "who": q.form.get("stops") or name_of(q.talk.id) + (" asked you" if q.takes else " asks you"), "tabs": show("tabs", q, len(on_card())), "waits": waited(q)[0].strip(), "asks": text(short(unmarked(q.text), 200), cut=True), "ways": [["cancel", "", "key esc"]] if q.takes else [["answer", "", f"tocard {q.key}"]] * (not whole_) + (show("ways", q) or [])}
    if whole_: said |= {"asks": show("asked", q), "final": q.form.get("final"), "many": is_many(q), "free": takes_words(q), "lit": lit(q), "marked": those_marked(q), "ready": ready(q), "submits": is_many(q) or weighed(q),
      "answers": [{"name": {"yes": "Yes", "no": "No"}.get(name_ := labelled(o), name_), "says": pieces(unmarked(said_ := str(o.get("said") or ""))), "whole": markdown(said_, 0, "dim"), "weighs": f"fits {o['weight']} of 100" if o.get("weight") else "", "shows": o.get("shows") and markdown(str(o["shows"]))} for o in picks(q)]}
    yield "card", said
  if a := faster(): yield "faster", [[a.who[1:], "bold"], [" answered first: ", "dim"], ["" if a.error else told(a.value)]]
def calls_part():
  """All that calls for him, each under its key: told once, it would stay after he answered elsewhere."""
  all_ = [rested.call] * bool(rested.called and rested.at)
  for q in questions():
    here_ = is_many(q) or q.form.get("final")  # for these he opens furb
    all_.append({"key": q.key, "from": q.talk.id, "who": name_of(q.talk.id), "says": short(unmarked(q.text), 300), "free": not here_ and bool(q.form.get("free") or q.form.get("kind", "text") == "text"), "answers": [] if here_ else [[labelled(o), f"gives {q.key} {json.dumps(o['value'])}"] for o in picks(q)]})
  yield "calls", all_
@press("gives", acts=True)
def _(rest_):
  """An answer in a notice. The daemon alone knows whether its question is over."""
  id_, name, value = rest_.split(" ", 2)
  send("answer", id_, lambda got, why: why and untaken(why), name=name, value=json.loads(value))
def views_part():
  stands_by.away = next((v.name for v in views() if v.beside and v.stands()), stands_by.away)
  for v in views():
    if v.name in ("Input", "Question") or not v.stands() and v.name != stands_by.away: continue
    does_ = {k: what for k, what, _ in v.keys() if what}
    said = {"name": getattr(v, "title", "") or v.name, "place": "beside" if v.beside else "room" if v.room else "above", "goes": v.led, "writes": bool(v.field), "keys": [[k, does_[k]] for k in (does_ if v.tools is None or v.field else v.tools) if k in does_ and not k.startswith(("up", "down", "left", "right")) and (k != "esc" or v.beside or v.field)]}
    if getattr(v, "finds", False): said["finds"] = [v.sought, ""]
    if v.name == "Search": said["place"], said["finds"] = "", [sight.seek, sight.none]
    elif v.name == "Menu": said["place"], said["those"] = "menu", [[what, bool(f)] for what, f in v.those]
    elif isinstance(v, Sheet) and type(v).draw is Sheet.draw:
      v.seen = those = v.all_()
      each, f = v.here(), v.field
      lit_ = lambda node: node if "bold accent" in str(node) else sought_in(node, [], "|".join(map(re.escape, v.sought.split())))  # some lists light their letters themselves
      said |= {"place": "list", "sought": v.sought, "hint": Sheet.hint * (f.text is None) if f else v.hint or said["name"], "empty": letters(v.none_()[2]), "counts": pieces(not f and v.counts() or []), "at": each and each.name, "under": [lit_(row_) for row_ in v.under(each)], "field": f and {"says": f.said or said["name"], "text": f.text, "writes": f.text is not None or bool(f.those), "those": [str(words_) for _, words_ in f.those], "pick": f.pick, "hidden": f.hidden}}
      yield f"rows {v.name}", [] if v.alone else [["", [[v.says, "dim"]], [[v.step, "dim"]], v.says]] * bool(v.says) + [[i.name, lit_(["t", {}, left_])[2], right_, i.said if isinstance(i.said, str) else "", i.app] for i in those for left_, right_ in [two_sides(i.left, i.right)]]
    elif those := v.sections():
      head_ = v.head()
      said |= {"head": head_[2] if head_ and head_[0] == "t" and type(v).head is not Page.head else [], "sections": [key_ for key_, *_ in those]}
      yield from ((f"section {v.name} {key_}", [top_, nodes(rows)]) for key_, top_, rows in those)
    else: said["body"] = nodes([v.draw()]); said["place"] *= bool(said["body"])
    yield f"view {v.name}", said
def as_name(name, what, *_):
  """A name, its press, how it stands here, and its folder or what it is."""
  sort = SORTS.get(what.partition(" ")[0], "")
  folder_, _, last = name.rstrip("/").rpartition("/") if sort in ("file", "folder") else (phrase(what), "", name)
  return [name, f"take {name}" + f" {what}" * (what[:11] == "session of "), pieces([icon(sort) if sort else ("", "")] + [("/", "")] * (word()[0] == "/") + lettered(last, word()[1].rpartition("/")[2], "")), folder_]
def draft_part():
  q, (does_, to) = asked_here(), aims()
  if draft.text != app.told.get(app.turn): app.turn = max(app.turn + 1, int(me.now * 99)); app.told[app.turn] = draft.text
  yield "draft", {"n": app.n, "turn": app.turn, "text": draft.text, "at": draft.caret, "things": [[t[0], words_in(*t)] for t in draft.things], "python": draft.python, "hint": hinted(q, to), "does": does_, "names": [as_name(*w) for w in found()[:60]], "lit": lit_name()}
@draws("parts")
def parts(below):
  """Tell the app what changed since the last frame. What is gone comes with nothing."""
  all_ = {}
  for f in (side_part, head_part, talk_part, beside_part, card_part, calls_part, views_part, draft_part):
    if (got := guarded("furb", f.__name__, lambda: [*f()])) is not FAILED: all_.update(got)
  new = {key_: said for key_, said in all_.items() if app.had.get(key_, app) != said} | dict.fromkeys(app.had.keys() - all_.keys())
  if new: do("act", {"parts": new})
  app.had = all_

def carries(was, now, said, at):
  """What he wrote on from a text, with what became of that text meanwhile, as a word that he dictates, and where his caret then stands."""
  same = lambda a, b: next((n for n, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
  lo = same(was, now)
  end = same(was[lo:][::-1], now[lo:][::-1])
  hi, new = len(was) - end, now[lo:len(now) - end]
  to, cut = (lo, hi - lo) if said[:hi] == was[:hi] else (len(said) - len(was) + lo, hi - lo) if said.endswith(was[lo:]) else (len(said), 0)
  return said[:to] + new + said[to + cut:], at + (len(new) - cut) * (at >= to + cut)

# An event of an app has a name that nothing in crates/furb-client/src gives, such as `lost`.
@on("draft")
def _(said, at, n, seen=0):
  was = app.wrote if seen == app.seen else app.told.get(seen)
  app.wrote, app.seen, app.told = said, seen, {turn: each for turn, each in app.told.items() if turn >= (seen or app.turn)}
  if seen and was is not None: said, at = carries(was, draft.text, said, at)
  if said != draft.text: change(0, len(draft.text), said)
  draft.caret, app.n = at, n
@on("seeks")
def _(said):
  if holder().name == "Turns": seeks()
  v = holder()
  if isinstance(v, Sheet): v.sought, v.seen = said, None
  elif v.name != "Search": v.sought = said
  elif said != sight.seek: sight.seek, sight.hit = said, None; find(1)
@on("holds")
def _(name):
  keys.on = "" if name == "Input" else name
@on("fills")
def _(said): holder().fills(said)
@on("spans")
def _(name, first, last):
  keys.on = name
  one(name).spans(first.partition(" ")[2], last.partition(" ")[2])
@on("leaves")
def _(name):
  stands_by.away = ""
  if keys.on == name: keys.on = ""
@on("lacks")
def _(): app.had = {}
@on("heard")
def _(n): app.heard = n  # what he strikes meanwhile waits in the app
@on("older")
def _(n=""):
  app.most = max(app.most, int(n)) if n else min(app.most, len(rows_now()[1])) + 60
  app.asked = 0 if view.id else app.most
@on("sees")
def _(key_, last=""):
  """The last row on his screen, or none at the end, and the last one of the app: an answer can be on its way to it."""
  rows, keys_ = rows_now()
  if key_ != place.key: me.near = me.now  # at the end the app says it with each row that comes, and not his hand
  place.key, place.skip = app.saw = key_, 0
  if key_: sight.opened = ""
  else: app.most = 60
  if looks(): sees([each for each in (rows[:keys_.index(last or key_) + 1] if (last or key_) in keys_ else rows * (not last)) if isinstance(born(each), int)])  # what he sent has no row before the log has it
@on("view")
def _(*_): app.most, app.asked, app.saw = max(60, app.asked), 0, None
