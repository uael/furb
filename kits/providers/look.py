"""providers: puts an account first, or keeps until when it has a free reset. And which kit outside asks a program of this machine."""
import shutil, sys, time
import ask

OUTSIDE = {"claude": ("Claude Code", "uael/furb-subscription")}  # it comes by his press alone, since he has to know its terms

def outside(): return [[name, *kit] for name, kit in OUTSIDE.items() if shutil.which(name)]

def again(): ask.save(ask.stands("again"), {})  # each ask that waits looks at it

def account(settings, name, free=""):
  """What the settings hold from then on, and words for who asked."""
  ask.brings(settings)
  own = settings["accounts"]
  all_ = [one for service in dict.fromkeys([*ask.BROUGHT, "codex", *(one.get("of", one["name"]) for one in own)]) for one in ask.accounts(service, settings)]
  mine = next((one for one in all_ if one.name == name), None)
  if not mine: sys.exit("no account is named %s. There are %s. `/login %s %s` signs in to one more" % (name, ", ".join(one.name for one in all_), all_[0].of, name))
  try: end = free not in ("", "none") and time.mktime(time.strptime(free, "%Y-%m-%d")) + 86400
  except ValueError: sys.exit("%s is no day such as 2026-12-31, and no `none`" % free)
  with mine.changes() as kept: kept.update({"free": [end] if end else []} if free else {"full": {}, "why": "", "no": "", "shut": 0, "signed": time.time()})
  if free: return {"set": {}, "says": "%s has a free reset until the end of %s, and with the order `reset` it is used up before" % (name, free) if end else "%s has no free reset" % name}
  first = [one for one in own if one["name"] == name]
  return {"set": {"order": "list", "accounts": first + [one for one in own if one not in first]} if first else {}, "says": "%s answers first from now on, and is tried at once" % name}
