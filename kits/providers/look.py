"""providers: puts an account first, or keeps until when it has a free reset. And which programs are on this machine."""
import os, shutil, sys, time
import ask
from common import theirs

def here(*programs):
  """What he has on this machine to sign in with: these programs, and each service of which another one keeps a key, with its name."""
  return {**{one: "" for one in programs if shutil.which(one, path=os.path.expanduser("~/.local/bin:") + os.environ["PATH"])}, **{of: whose for of, (whose, _) in theirs().items()}}

def servers(*ports):
  """What this machine lends to another one of his."""
  return ask.openai.servers({"ports": ports})

def offers():
  """What the accounts of this machine answer for another one of his."""
  return ask.afar.offered()

def again(): ask.save(ask.stands("again"), {})  # each ask that waits looks at it

def account(settings, name, free=""):
  """What the settings hold from then on, and words for who asked."""
  settings = ask.brings(settings)
  own = settings["accounts"]
  all_ = [one for service in ask.serving(settings) for one in ask.accounts(service, settings)]
  mine = next((one for one in all_ if one.name == name), None)
  if not mine: sys.exit("no account is named %s. There are %s" % (name, ", ".join(one.name for one in all_)))
  try: end = free not in ("", "none") and time.mktime(time.strptime(free, "%Y-%m-%d")) + 86400
  except ValueError: sys.exit("%s is no day such as 2026-12-31, and no `none`" % free)
  if free and mine.of == "codex": sys.exit("ChatGPT itself tells furb when %s has a free reset" % name)
  mine.learns(**({"free": [end] if end else []} if free else {"full": {}, "why": "", "no": "", "shut": 0, "signed": time.time()}))
  if mine.given not in own: own = own + [dict(one.given, of=one.of) for one in all_ if one.of == mine.of]
  if free: return {"set": {}, "says": "%s has a free reset until the end of %s, and with the order `reset` it is used up before" % (name, free) if end else "%s has no free reset" % name}
  return {"set": {"order": "list", "accounts": sorted(own, key=lambda one: one["name"] != name)}, "says": "%s answers first%s from now on, and is tried at once" % (name, (" for " + mine.of) * (name != mine.of)) + ". Accounts are used in your order now, and no longer by the earliest reset" * (settings.get("order") != "list")}
