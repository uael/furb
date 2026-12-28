"""starters in the window: what a new session offers, /doctor and /demo."""
FAULT = "A cart of 20 and 30 with a discount of 10 percent costs 49.90. Find out why, and repair it."

def here(): return view.talk.state.get("cwd") or me.folder
def asks(name, *words_):
  """Let look.py change something, once he pressed for it."""
  def comes(got, why):
    me.did = me.now
    if why: notice(why, "bad", 30)
  send("look", then=comes, kit="starters", name=name, words=[*words_])

def alone():
  """Whether nobody is signed in and no model answers here."""
  models, model = given("models", 60), view.talk.state.get("model", "").partition("/")[0]
  return models is not None and model not in {m["name"].partition("/")[0] for m in models} and not any(a.get("who") for a in me.accounts)
def offers(): return [] if page() else look("starters", "offers", here(), every=60) or []
@draws("welcome")
def welcome(below):
  rows = [text((words_, "accent"), lead="  ", on=f"writes {words_}", cut=True) for words_ in offers()]
  if alone(): rows = [*(show("begins") or []), text(("Watch furb fix a program, no account needed", "accent"), lead="  ", on="demo"), *rows]
  return column(below(), "", *rows, w=min(60, me.width - 4)) if rows else below()
@on("strikes")
def picks(name, said):
  """The arrows go through the offers while his draft is empty or one of them."""
  those, said = offers(), state("draft").text or ""
  if keys.on or name not in ("up", "down") or not those or said not in ("", *those) or (name, said) == ("up", ""): return
  at = (those.index(said) if said else -1) + (1 if name == "down" else -1)
  emit("edited", those[min(at, len(those) - 1)] if at >= 0 else "")
  return True

@command
def demo():
  """Watch furb find and fix a real bug, no account needed."""
  def laid(folder, why): notice(why, "bad", 30) if why else send("begin", "", then=begun, folder=folder, name="demo", model="demo")
  def begun(got, why):
    if why: return notice(why, "bad", 30)
    goes_to(got["id"])
    send("say", got["id"], text=FAULT)
  keys.on = ""
  send("look", then=laid, kit="starters", name="shop", words=[])
press("demo", tip="click to watch it for free")(lambda _: demo())

class Doctor(Sheet):
  def rows(self):
    made, off = [], lambda name: send("set", name=f"kits.{name}.on", value=False, place="person")
    def adds(name, why, *does): made.append(item(name, [(name, ""), (f"  {why}", "warn")], does=does))
    for file, line, why in me.wrong:
      yes = ("enter", "trust it", lambda: send("set", name="trust", value=True, place="project")) if "until you say yes" in why else ("enter", "comment it out", lambda file=file, line=line: asks("comments", file, line))
      adds(homed(f"{file}:{line}"), why, yes, ("o", "open it", lambda file=file, line=line: do("open", f"{file}:{line}")))
    named = setting("kits.providers.accounts") or alone()  # one that he never asked for is no fault
    for a in me.accounts:
      if named and a.get("why") and not a.get("until"): adds(f"{a['of']} {a['name']}", a["why"], ("enter", "sign in", lambda a=a: (show_view("Accounts"), send("login", "", service=a["of"], name=a["name"]))))
    for name, why in show("broken").items(): adds(f"The kit {name}", why, ("enter", "turn it off", lambda name=name: off(name)), ("r", "let the agent fix it", lambda name=name, why=why: writes(f"Fix the kit {name} in {me.kits[name]['folder']}: {why}")))
    machine = look("starters", "machine")
    for name, why, line in machine or []: adds(name, why, *[("enter", line, lambda line=line: run("await bash({line}, show=span())", line=line))] * bool(line))
    if me.newer: adds("A newer furb", "is installed, but this one is still running", ("enter", "restart into it", lambda: send("restart", "")))
    if made: return made
    if machine is None: return [item("", shine("Checking your setup"))]
    return [item(said, [icon("done"), said]) for said in ("Your settings are valid", f"{many(len([a for a in me.accounts if not a.get('why')]), 'account')} ready to use", "All kits work", "Git works, and there is room on the disk")]
@command
def doctor():
  """Find and fix problems with your setup."""
  show_view("Doctor")

def writes(said):
  keys.on = ""
  emit("edited", said)
