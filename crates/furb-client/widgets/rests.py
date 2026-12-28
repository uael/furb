rested = types.SimpleNamespace(had=False, at=0.0, called=False, said="")  # whether something worked, since when nothing does, whether he was called for it since he looked here, and with which words
def over():
  """That all work here ended while he looks elsewhere, or that none can go on, with what was said last: once, until he looks again."""
  if me.focused: rested.called = False
  still = lambda s: cannot(s) or held_back(s) and s["until"] - me.now > 600  # that it stops for an hour he wants to hear, and for half a minute not
  if any(not still(s) for s in works_here()) or not held_now() and (unsent() or unheard()): rested.had, rested.at = True, 0.0; return []  # over a cut link he sees the end alone
  if not rested.had or rested.called: return []
  rested.at = rested.at or me.now
  if before(rested.at + 2): return []  # between two replies nothing runs either
  key_, stuck_ = f"over {rested.at}", next((s for s in near() if still(s)), None)
  rested.called = not me.focused and me.asked != key_
  last = max((s["said"] for s in near() if s.get("said")), key=lambda said: said["at"], default={"text": ""})
  rested.said = f"{called(stuck_)} {'cannot go on' if cannot(stuck_) else f"goes on at {clock(stuck_['until'])}"}: {short(bared(stuck_.get('why') or ''), 120)}" if stuck_ else f"furb is done: {short(unmarked(last['text']), 120)}"
  return [key_, rested.said]

def unheard():
  """Whether no reply has begun yet for his last words: on a slow machine what a start tells comes between them."""
  row_ = next((x.row for x in reversed(view.talk.log) if is_a("talk", x) and is_his(x)), 1e18)
  return row_ < 1e18 and not any(a.kind == "reply" and a.row > row_ for a in view.talk.acts.values())

draws("esc twice")(lambda below: None)  # what a kit does at a second esc while nothing runs, as (what it does, f)
def comes_twice():
  """Esc with nothing to take back and nothing that runs: a second one does what a kit offers there."""
  if draft.text or not (offered := show("esc twice")): return
  if hand.twice > me.now: hand.twice = 0.0; return offered[1]()
  hand.twice = me.now + 2

def is_used():
  """Whether he would see that the window begins anew: he did something in the last half a minute, or something stands open that would go with it."""
  return bool(before(max(me.touched, me.began) + 30) or is_removed() or keys.on or me.marks or draft.back or found() or any(not (each.ends or each.stands) for each in beside_it.values()))
def takes_newer():
  """The window takes a newer furb by itself while nobody uses it, and none twice that drew no page. Where he may only read, the daemon is not his to begin anew."""
  if me.newer and me.newer != me.tries and me.linked and (me.newer == me.root or me.may == "command") and not is_used(): me.tries = me.newer; do("anew", True)
