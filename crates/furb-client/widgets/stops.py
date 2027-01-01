kept_back = state("stops", later="", raw="")  # the card that he put away, and the one whose raw words he reads
def stalled():
  """What stops all work here until he acts, as a question of the window itself, or None."""
  s, fault = stands.get(view.id) or {}, me.stopped
  if not fault and not cannot(s) and not unreached(s): return None
  why, at = (fault["says"], fault["at"]) if fault else (s.get("why") or "furb failed", s["since"] if unreached(s) else held_since(s))
  key_, parts_, halted = f"{view.id} stops {at:.0f}", reasons(why), s.get("does") == "halted"
  way = lambda label, value, said="": {"label": label, "value": value, "said": said}
  tries = [way("Try again", "again")] * (("press", "again") in doors and not halted)
  if fault or halted:
    title, raw_, says = "No agent can go on" if fault else "This session can't go on", fault and fault.get("why"), f"{why}\nYour work is kept{' and goes on afterwards' * bool(fault)}."
    if not fault and unreached(s):
      if asleep_ := re.search("(?i)time|down|route|unreach", why): raw_ = why
      title, says = f"{s['at']} {'is asleep or offline' if asleep_ else 'is out of reach'}", f"{why.rpartition('. ')[0]}.\n" * (not asleep_) + f"This session goes on by itself once {s['at']} is back. What you write here is kept and sent then."
    all_ = [way("Show your sessions", "view sessions") if s.get("at") and not fault else way("Restart furb", "restart", "takes a few seconds"), *tries]
    if raw_: all_.append(way("Hide what happened" if kept_back.raw == key_ else "See what happened", "raw"))
    about = says + f"\n{raw_}" * bool(raw_ and kept_back.raw == key_)
  else:
    those = [each for each in near() if cannot(each) and each.get("why") == why]
    others, ids = [called(each) for each in those if not is_here(each)], " ".join(each["id"] for each in those)
    title = f"{model_now()[0] or 'The model'} doesn't answer"
    all_ = [*[way((named_ := show("way", line) or (line.partition(" ")[2], ""))[0], line, named_[1]) for _, _, *on in parts_ for line in on], *tries, way("Choose another model", f"mends {ids}", f"for all {len(those)}" * bool(others)), way("Not now", "")]
    about = letters([each for each in parts_ if not each[2:]]).strip(" .,") + "." + f"\n{some_of(others, 2)} wait{'s' * (len(others) == 1)} too. Nothing is lost." * bool(others)
  def takes(value):
    if not value: kept_back.later = key_
    elif value == "raw": kept_back.raw = "" if kept_back.raw == key_ else key_
    elif value == "restart": send("restart", "")
    else: presses(value)
  return types.SimpleNamespace(talk=view.talk, key=key_, name="", text=about, form={"kind": "one", "options": all_, "stops": title}, at=at, holds=f"since {clock(at)}" * (not fault), takes=takes)
@draws("on card")
def _(below):
  q = stalled()
  return [q] * bool(q and kept_back.later != q.key) + below()
def stops_here(): return next((q for q in on_card()[:1] if q.form.get("stops")), None)
def causes():
  """Why no reply of a session comes, with those that it stops. What the card says stands there alone."""
  got, card = {}, stops_here()
  for s in near():
    if held_back(s) and not unreached(s): got.setdefault(s.get("why") or "furb failed", []).append(s)
  return {why: those for why, those in got.items() if not card and any(not is_here(s) for s in those) or card and in_view() not in those and not me.stopped}

class Stops(View):
  def stands(self): return bool(causes())
  def draw(self):
    rows, all_ = [], sorted(causes().items(), key=lambda each: (not cannot(each[1][0]), -len(each[1])))
    for why, those in all_[:3]:
      few, stuck_ = those[:3 if me.width >= 90 else 1], cannot(those[0])
      names_ = [piece for n, s in enumerate(few) for piece in ((", ", "dim"), (called(s), "bold", f"goes {s['id']}"))[not n:]] + [(f" and {len(those) - len(few)} more", "bold", "view sessions")] * (len(those) > len(few))
      asks_ = [s["id"] for s in those if s["does"] == "works"]  # no other model mends furb itself
      rows.append(trouble([*names_, " can't go on" if stuck_ else f" go{'es' * (not those[1:])} on at {clock(those[0]['until'])}"], re.sub(r"(?<=\.)[^.]*/model$", "", why) * (in_view() not in those), "stuck" if stuck_ else "waits",  # else the talk has it
        f"since {clock(min(map(held_since, those)))}" * stuck_, [("another model" + " for all" * bool(asks_[1:]), f"mends {' '.join(asks_)}")] * bool(asks_)))
    return column(plate(column(*rows, text((f"{many(len(all_) - 3, 'more cause')}", "dim", "view sessions"), lead="  ") if all_[3:] else None), soft=False), *[""] * (me.height >= 24))
press("mends", tip="click to choose another model for them. They switch at once")(lambda ids: show_view("Model", those=ids.split(), title=f"Another model for {many(len(ids.split()), 'session')}"))
