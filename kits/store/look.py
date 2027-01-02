"""store, for the window: the kits here and at GitHub."""
import store

def told(f):
  """What f gives, or why it gives nothing."""
  def tells(*words):
    try: return {"got": f(*words), "why": ""}
    except store.Fault as why: return {"got": [], "why": str(why)}
  return tells

here, others, about, newest, yields = map(told, (store.here_, store.shown, store.about, store.newest, lambda _: len(store.clones())))
