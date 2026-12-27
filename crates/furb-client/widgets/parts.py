# What an app gets, which draws with the parts of its system: parts with their meaning, each under a key, and only those that changed.
# A part words nothing itself: that comes from the functions that draw it in a terminal.

app = types.SimpleNamespace(had={}, most=60, n=0, saw=None, goes=[0, "", ""], heard=0, asked=0)  # had: what the app has. most: so many rows of the talk. n: the number that the app gave its last draft. saw: where he stood by his own hand. goes: where furb brought him, by a count. asked: the rows for the session that opens next
stands_by = state("stands_by", away="")  # the view that stands beside the talk, also while he writes in the talk

def stands_as(s):
  how, at = now_of(s)
  return {"name": called(s), "how": "asks" if asks_now(s) else how, "at": at, "says": says_of(s), "more": pieces(show("session", s)), "unread": unread(s), "pinned": s["id"] in pinned()}
def side_part():
  shut, all_ = me.notes.get("shut") or [], []
  for key_, heads in places().items():
    own = key_ == heads[0]["project"]
    rows = [each for s in heads for each in ((s, 0), *below_of(s))]
    yield from ((f"session {s['id']}", stands_as(s)) for s, _ in rows)
    all_.append({"key": key_, "name": project_name(heads[0]) if own else key_, "folder": top_of(heads[0]) if own else "", "shut": key_ in shut, "rows": [[s["id"], deep] for s, deep in rows]})
  yield "side", all_
def words_seen(node):
  """The words of a row, one text for each line."""
  if isinstance(node, list) and node[:1] == ["t"]: yield "".join(p[0] for p in node[2])
  elif isinstance(node, list) and node[:1] == ["table"]: yield from ("".join(p[0] for p in cell) for row_ in node[2] for cell in row_)
  elif isinstance(node, list):
    for each in node[2] if isinstance(node[2:3], list) and node[0] in ("c", "r") else node[2:3]: yield from words_seen(each)
def led_to(those):
  """Where furb brings him: to what he found, to the first that is new as a session opens, else to where he was."""
  if sight.to and sight.hit: sight.to, to = False, [sight.hit[0], "hit"]
  elif news.first: to, news.first = [news.first, "top"], ""
  elif news.opens and those: to = [news.start, "top"]
  elif (place.key, place.skip) != app.saw: to = [place.key, "end"]
  else: return
  app.saw, app.goes = (place.key, place.skip), [app.goes[0] + 1, *to]
def talk_part():
  rows, keys_ = rows_now()
  t, more_ = view.talk, len(rows) > app.most
  if not more_ and t.first and not t.whole and not hides(): more_ = True; len(rows) < app.most and older()
  if (those := unseen()) and news.start != key_of(those[0]):
    news.start = key_of(those[0])
    if news.opens or not me.focused or place.key: news.line = news.start
  if t.come and rows: led_to(those); news.opens = False
  if app.goes[1] in keys_: app.most = max(app.most, len(rows) - keys_.index(app.goes[1]) + 9)
  yield from ((f"row {key_}", lit_row(key_, drawn_row(one))) for key_, one in zip(keys_[-app.most:], rows[-app.most:]))
  yield from ((f"image {shot.sha}", shot.bytes) for shot in shots.values() if shot.sha and shot.bytes)
  key_, n = sight.hit or ("", 0)
  if key_ in keys_: me.hits = sum(said_.lower().count(sight.seek.lower()) for said_ in words_seen(drawn_row(rows[keys_.index(key_)])))
  yield "talk", {"rows": keys_[-app.most:], "more": bool(more_), "new": news.line, "comes": not t.come, "goes": app.goes, "seeks": sight.seek or "", "hit": [key_, max(me.hits - 1 - n, 0)]}
def head_part():
  model, level = model_now()
  yield "head", {"model": model, "effort": level or "default" * bool(efforts()), "id": view.id, "name": view.talk.name or "", "folder": homed(rooted()), "machine": me.at, "back": bool(view.was or hides()), "ahead": bool(view.ahead), "gone": is_gone(), "stands": pieces(show("standing") or []), "first": [show("welcome"), show("offers")] if is_first() else []}
  own = known_now().get("by")
  yield "accounts", [{"name": a["name"], "own": a["name"] == own, "limits": a.get("limits") or []} for a in me.accounts]
  yield "heard", app.heard
  yield "notices", [[homed(said), look_] for said, look_, *_ in notices] + [[said, "warn"] for said in (is_off(), halts()) if said]
def beside_part():
  all_ = filling()[1]
  yield "beside", {"work": show("work", 60), "used": sum(all_.values()) or view.talk.state.get("used", 0), "of": most_(), "kinds": [[name, n, KINDS.get(name, ["dim"])[0]] for name, n in all_.items()], "cost": costs(60)}
def card_part():
  if q := next(iter(on_card()), None):
    hasty(q)
    yield "card", {"key": q.key, "from": q.talk.id, "who": name_of(q.talk.id), "count": len(on_card()), "waits": pieces([waited(q)]), "asks": show("asked", q), "final": q.form.get("final") or "", "kind": q.form.get("kind", "text"), "many": is_many(q), "free": takes_words(q), "lit": lit(q), "marked": those_marked(q), "ready": ready(q), "submits": is_many(q) or weighed(q),
      "answers": [{"name": labelled(o), "says": pieces(inline(str(o.get("said") or ""))), "shows": markdown(str(o["shows"])) if o.get("shows") else None} for o in picks(q)]}
  if a := faster(): yield "answered", {"who": a.who[1:], "says": told(a.value) if not a.error else ""}
def calls_part():
  """All that calls for him, each under its key: what an app is told once would be lost with the line, or stand there after he answered elsewhere."""
  all_ = [{"key": f"over {rested.at}", "says": rested.said}] * bool(rested.called and rested.at)
  for q in questions():
    here_ = is_many(q) or q.form.get("final")  # for these he opens furb
    all_.append({"key": q.key, "from": q.talk.id, "who": name_of(q.talk.id), "says": short(unmarked(q.text), 300), "free": not here_ and bool(q.form.get("free") or q.form.get("kind", "text") == "text"), "answers": [] if here_ else [[labelled(o), f"gives {q.key} {json.dumps(o['value'])}"] for o in picks(q)]})
  yield "calls", all_
@press("gives", acts=True)
def _(rest_):
  """An answer in a notice. The daemon alone knows whether its question is over."""
  id_, name, value = rest_.split(" ", 2)
  send("answer", id_, lambda got, why: why and notice(f"not taken: {why}", "bad", 60), name=name, value=json.loads(value))
def views_part():
  stands_by.away = next((v.name for v in views() if v.beside and v.stands()), stands_by.away)
  for v in views():
    if v.name in ("Input", "Question") or not v.stands() and v.name != stands_by.away: continue
    does_ = {k: what for k, what, _ in v.keys() if what}
    said = {"name": getattr(v, "title", "") or v.name, "lies": bool(v.floats or getattr(v, "over", False)), "room": bool(v.room), "beside": v.beside, "goes": v.led, "writes": bool(v.field), "keys": [[k, does_[k]] for k in (does_ if v.tools is None or v.field else [k for k in v.tools if k in does_])]}
    if getattr(v, "finds", False): said["finds"] = [v.sought, ""]
    if v.name == "Search": said["finds"] = [sight.seek, sight.none]
    elif v.name == "Menu": said["those"] = [[what, bool(f)] for what, f in v.those]
    elif isinstance(v, Sheet) and type(v).draw is Sheet.draw:
      v.seen = those = v.found() if v.seen is None else v.seen
      each, f = v.here(), v.field
      said |= {"sought": v.sought, "hint": v.hint, "empty": v.nothing(), "counts": pieces(v.counts() or []), "at": each.name if each else "", "under": v.under(each), "field": f and {"says": f.said, "text": f.text, "those": [str(words_) for _, words_ in f.those], "pick": f.pick, "hidden": f.hidden}}
      yield f"rows {v.name}", [[i.name, i.left, i.right, i.said if isinstance(i.said, str) else ""] for i in those]
    elif those := v.sections():
      head_ = v.head()
      said |= {"head": head_[2] if head_ and head_[0] == "t" else [], "sections": [key_ for key_, *_ in those]}
      yield from ((f"section {v.name} {key_}", [top_, nodes(rows)]) for key_, top_, rows in those)
    else: said["body"] = nodes([v.draw()])
    yield f"view {v.name}", said
def draft_part():
  q, (does_, to) = asked_here(), aims()
  yield "draft", {"n": app.n, "text": draft.text, "at": draft.caret, "things": [[t[0], words_in(*t)] for t in draft.things], "python": draft.python, "hint": hinted(q, to), "does": does_, "to": to["name"] if to else "", "names": [w[:2] for w in found()[:60]], "lit": lit_name()}
@draws("parts")
def parts(below):
  """Tell the app what changed since the last frame. What is gone comes with nothing."""
  all_ = {}
  for f in (side_part, head_part, talk_part, beside_part, card_part, calls_part, views_part, draft_part):
    if (got := guarded("furb", f.__name__, lambda: [*f()])) is not FAILED: all_.update(got)
  new = {key_: said for key_, said in all_.items() if key_ not in app.had or app.had[key_] != said} | dict.fromkeys(app.had.keys() - all_.keys())
  if new: do("act", {"parts": new})
  app.had = all_

# An event of an app has a name that nothing in crates/furb-client/src gives, such as `lost`.
@on("draft")
def _(said, at, n):
  if said != draft.text: change(0, len(draft.text), said)
  draft.caret, app.n = at, n
@on("seeks")
def _(said):
  v = holder()
  if isinstance(v, Sheet): v.sought, v.seen = said, None
  elif v.name != "Search": v.sought = said
  elif said != sight.seek: sight.seek, sight.hit = said, None; find(1)
@on("holds")
def _(name):
  """In which of its fields he writes now."""
  keys.on = "" if name == "Input" else name
@on("fills")
def _(said):
  holder().fills(said)
@on("spans")
def _(name, first, last):
  keys.on = name
  one(name).spans(first.partition(" ")[2], last.partition(" ")[2])
@on("leaves")
def _(name):
  stands_by.away = ""
  if keys.on == name: keys.on = ""
@on("lacks")
def _():
  app.had = {}
@on("heard")
def _(n): app.heard = n  # what he strikes meanwhile waits in the app
@on("older")
def _(n=""):
  app.most = max(app.most, int(n)) if n else min(app.most, len(rows_now()[1])) + 60
  app.asked = 0 if view.id else app.most
@on("sees")
def _(key_):
  """The last row that stands on his screen, or none at the end."""
  rows, keys_ = rows_now()
  if key_ != place.key: me.near = me.now  # at the end the app says it with each row that comes, and not his hand
  place.key, place.skip = app.saw = key_, 0
  if not key_: app.most = 60
  if me.focused: sees([each for each in (rows[:keys_.index(key_) + 1] if key_ in keys_ else rows) if isinstance(born(each), int)])  # what he sent has no row before the log has it
@on("view")
def _(*_): app.most, app.asked, app.saw = max(60, app.asked), 0, None
