"""ways: back and forward through what he saw, as in a browser, by the side buttons of a mouse, alt with an arrow while he writes nothing, and the two arrows at the top."""

def shows_older(row):
  """Show what stood here before a /clear too, or with 0 only what came since. esc goes back to that."""
  if row == view.older: return
  view.older, me.seq = row, me.seq + 1
  opens("row older", (lambda: shows_older(0)) if row else None)
  to_end()
def to_older(): return bool(c := hides()) and not (view.was and view.was[-1].since > c.at)  # whether the last step that he took was that /clear
def goes_older():
  """To the talk before the last /clear, as it stood then."""
  shows_older(cleared().row)
  place.key, place.skip = cleared().key, 0
def goes_back():
  """What lies over the talk closes first, and waits on the way forward as he left it. Then it goes to where he was before."""
  if me.parts and holder().beside: keys.on = ""  # what an app shows at the side stays there
  v = holder()
  if v.name == "Menu" or v.name == "Input" and sight.seek is None and not view.was and not hides(): return v.name == "Menu" and v.ends()
  if isinstance(v, Page) or v.name in ("Input", "Search"): view.ahead.append(stood(seek=sight.seek, at=(place.key, place.skip)))
  if v.name not in ("Input", "Search"): keys.on = v.was
  elif sight.seek is not None: one("Search").ends()
  elif to_older(): goes_older()
  else: steps_to(view.was.pop())
def remembers(): view.was.append(stood(at=(place.key, place.skip)))
def goes_ahead():
  if not view.ahead: return
  to = view.ahead.pop()
  if to.id != view.id or not to.name and to.seek is None: remembers()
  steps_to(to)
def steps_to(to):
  """To a place where he was, as he left it."""
  if to.id != view.id: goes_to(to.id, back=True)
  shows_older(to.older)
  if to.at and not to.name and to.seek is None: place.key, place.skip = to.at
  if to.seek is not None: seeks(); sight.seek = to.seek; find(1)
  elif v := one(to.name): vars(v).clear(); vars(v).update(to.how); keys.on = v.name

WAYS = {**dict.fromkeys(("back", "alt+left", "alt+b"), goes_back), **dict.fromkeys(("forward", "alt+right", "alt+f"), goes_ahead)}
@on("strikes")
def _(name, said):
  """Before any view hears such a key. Where he writes, alt goes by a word as ever."""
  if name not in WAYS or name[:4] == "alt+" and (draft.text if (v := holder()).name == "Input" else v.name == "Search" or isinstance(v, Sheet) and (v.field or v.sought)): return False
  WAYS[name]()
  return True
def place_of(each):
  """Where such a way leads, in words."""
  return called(stands[each.id]) if each.id != view.id and each.id in stands else one(each.name).title or each.name if each.name and one(each.name) else "where you were"
press("back", tip=lambda _: "click to read what stood here before /clear" if to_older() else f"click to go back to {place_of(view.was[-1])}" if view.was else "")(lambda _: goes_back())
press("ahead", tip=lambda _: f"click to go forward to {place_of(view.ahead[-1])}" if view.ahead else "")(lambda _: goes_ahead())

# A way that leads to one row of the talk.

leapt = types.SimpleNamespace(key="", on="", until=0.0)
def leaps(key_, on=""):
  """To a row of the talk, as from a note: it stands at the top, lit for four seconds, and back leads to where he read. on is the press of the thing in it that he sought."""
  remembers()
  view.ahead.clear()
  news.first, leapt.key, leapt.on, leapt.until = key_, key_, on, me.now + 4
def lit_row(key_, node):
  """The row to which he leapt, with the thing in it, or else its first words, on the ground of what is chosen."""
  if key_ != leapt.key or not before(leapt.until): return node
  lit_, done = lit_first(node, leapt.on)
  return lit_ if done else lit_first(node)[0]
def lit_first(node, on=""):
  if not isinstance(node, list): return node, False
  kind, how, inside, *more = node
  if kind == "t": return ([kind, {**how, "fill": "mark"}, inside, *more], True) if (how.get("on") == on if on else "".join(p[0] for p in inside).strip()) else (node, False)
  if kind == "b": made_, done = lit_first(inside, on); return [kind, how, made_, *more], done
  if kind not in ("c", "r"): return node, False
  made_, done = [], False
  for each in inside:
    if not done: each, done = lit_first(each, on)
    made_.append(each)
  return [kind, how, made_, *more], done
