# A daemon that gives no answer, as after a sleep or on a machine that is full.

asks_it = types.SimpleNamespace(at=0.0)  # since when a question waits that anything alive answers at once
def mute():
  """Since when nobody answers, while something here goes by the clock or nothing came yet."""
  if me.heard >= asks_it.at: asks_it.at = 0.0
  if not me.linked or view.talk.come and not (running() or sent): return 0.0
  again(1 - me.now % 1)
  if not asks_it.at and me.now - me.heard >= 4: asks_it.at = me.now; send("people", "", then=lambda *_: None)
  return me.heard if asks_it.at and me.now - asks_it.at >= 3 else 0.0

@draws("theme")
def stands_still(below):
  """Nothing turns or glows while nobody knows whether it goes on."""
  return {**below(), "glow": "", "turns": ""} if mute() else below()
@draws("room")
def as_told(below):
  """Its clocks stand at the last word."""
  if not (since := mute()) or not view.talk.come: return below()
  now, due, me.now = me.now, me.due, since
  try: return below()
  finally: me.now, me.due = now, min(due or 1e300, now + 1)
@draws("standing")
def no_answer(below):
  """It stands in place of how the agent stands, and goes with the first word."""
  if not (since := mute()): return below()
  return [("furb does not answer", "warn"), (f" {seconds(int(me.now - since))}", "faint"), *[("  words are kept", "dim")] * (me.width >= 70)]
