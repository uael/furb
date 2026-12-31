"""The smallest maker that comes in by the door of kits/PROVIDER.md. It answers by the scripts of kits/providers/check.py, so each play of an account, a limit or a sign-in goes through that door."""
import json, os, sys, time
from check import steps
from common import Fault, classed, listed, lists, load, say, secret

OWN = {}  # as kits/providers/ask.py says

def __getattr__(name):
  """KEEPS: five minutes, and for a script that a step `try` laid into the home of a play longer than any play, since the ask that keeps a past warm would take a line of it."""
  if name == "KEEPS": return 3600 if OWN.get("plays") == os.path.join(os.environ.get("FURB_HOME", ""), "plays") else 300
  raise AttributeError(name)


def there(name): return os.path.join(OWN["plays"], name)


def who(account):
  """The account whose script answers. That of this machine is `login`, once somebody signed in."""
  if "token" in account.given: return secret(account.given["token"])
  if not os.path.exists(there("login")): raise Fault("person", "nobody is signed in to Quill there. /login quill")
  return "login"


def signed_in(account): return "ada@example.com" * ("token" not in account.given and os.path.exists(there("login")))


def accounts(service, settings): return [{"name": service}]


def begin(t):
  asked = [{"system": t.system, "cache_control": {}}]
  for n, (words, read) in enumerate(t.turns):
    pieces = [{"text": one} for one in t.pieces(read)]
    for turn, at in t.marks():
      if turn == n: pieces[at]["cache_control"] = {}
    asked += [{"wrote": words, "thought": t.before(n).get("thought")}, *pieces]
  t.whole = t.model or t.name + ("-6" if os.path.exists(there("newer")) else "-5")  # what stands behind a short name changes one day
  for step, *words in steps(OWN["plays"], who(t.account), asked, t.whole, t.effort, t.agent): yield b'{"torn' if step == "torn" else b"A newer Quill is there" if step == "stray" else json.dumps({step: words}).encode()
  yield b'{"over": []}'


def hear(t, event):
  (step, words), = event.items()
  if step == "begins": yield "used", dict(zip(("read", "written", "new"), words), model=t.whole)
  elif step == "text": yield step, words[0]
  elif step == "thinks":
    yield step, words[0]
    yield "thought", {"thought": words[0]}
  elif step == "told":
    with t.account.changes() as known: known["limits"] = {"week": [0.5, time.time() + 99]}
  elif step == "limit":
    with t.account.changes() as known: known["limits"] = {"week": [1, words[0]]}
    raise Fault("limit", "at its limit until %s" % time.strftime("%H:%M", time.localtime(words[0])), words[0], "model" if words[1] else "all")
  elif step == "status": raise classed(words[1], words[0])
  elif step == "refused": raise Fault("refused", "a safety check stopped it")
  elif step == "end":
    yield "used", {"out": 9, "usd": 0.01}  # by the price of a list: a plan covers it
    yield "end", None


def refuses(t, status, body, headers): return classed(body, status)


def models(account, settings):
  name = who(account)
  with account.changes() as known: known["who"] = "ada@example.com" if name == "login" else ""
  return {name: dict({"efforts": ["low", "medium", "high"], "takes": ["image"]}, **listed("quill").get(name) or {}) for name in dict.fromkeys(("quill-small", "quill-large", *listed("quill")))}


def tends(t): lists("quill", dict(listed("quill"), **{t.name: dict(listed("quill").get(t.name) or {}, model=t.used["model"])}))


def login(name, account, settings):
  say(open="https://quill.example/x", says="Sign in to Quill on this page")
  say(asks="The code that the page shows")
  if sys.stdin.readline().strip() != "good": raise Fault("person", "Invalid code")
  open(there("login"), "a").close()
  return account.given


def first(): return load(os.path.expanduser("~/.quill")).get("model", "quill-small/high")


def cheap(names): return "quill-small" if "quill-small" in names else ""
