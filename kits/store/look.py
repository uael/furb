"""store, for the window: the kits here and at GitHub."""
import store

def told(f):
  """What f gives, or why it gives nothing."""
  def tells(*words):
    try: return {"got": f(*words), "why": ""}
    except store.Fault as why: return {"got": [], "why": str(why)}
  return tells

here, took, others, about, newest = map(told, (store.here_, lambda: len(store.clones()), store.shown, store.about, store.newest))
