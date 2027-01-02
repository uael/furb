"""setup in the window: what a new session offers, /onboard, /doctor and /demo."""
FAULT = "A cart of 20 and 30 with a discount of 10 percent costs 49.90. Find out why, and repair it."

def here(): return view.talk.state.get("cwd") or me.folder
def asks(name, *words_):
  """Let look.py change something, once he pressed for it."""
  def comes(got, why):
    me.did = me.now
    if why: notice(why, "bad", 30)
  send("look", then=comes, kit="setup", name=name, words=[*words_])

def alone(): return show("unsigned")
def offers(): return [] if talked(page()) or homed(here()) == "~" else look("setup", "offers", here(), every=60)
@draws("welcome")
def welcome(below):
  those, lone, begun = offers(), alone(), show("begins")
  rows = [text((words_, "accent"), lead="  ", on=f"writes {words_}") for words_ in those or []]
  if lone: rows = [*(begun or []), text(("Watch furb fix a program, with no account", "accent"), lead="  ", on="demo"), *rows[:2]]
  if None in (those, lone) or lone and begun is False: rows = []
  if not me.parts and (lone or is_new() or those != []): rows += [""] * (4 - len(rows))  # a place for all, so no row moves when they come
  if is_new():
    left_ = len({*walk()} - {*kept()})
    rows = [text(("Go on with the setup" if kept() else "Set up furb", "accent"), ("  /onboard" * (not lone and not is_slim()) + "  " + (f"{many(left_, 'step')} left" if kept() else "fleet, accounts, model and kits"), "faint"), lead="  ", on="orders /onboard"), *rows]
  return column(below(), "", *rows, w=min(60, me.width - 4)) if rows else below()
draws("offered")(lambda below: ("/onboard", "set up furb") if is_new() and alone() else below())
@on("strikes")
def picks(name, said):
  """The arrows go through the offers while his draft is empty or one of them."""
  those, said = offers() or [], state("draft").text or ""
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
  send("look", then=laid, kit="setup", name="shop", words=[])
press("demo", tip="click to watch it for free")(lambda _: demo())

class Doctor(Sheet):
  def rows(self):
    made, off = [], lambda name: send("set", name=f"kits.{name}.on", value=False, place="person")
    def adds(name, why, *does): made.append(item(name, [(name, ""), (f"  {why}", "warn")], does=does))
    for file, line, why in me.wrong:
      yes = ("enter", "trust it", lambda: send("set", name="trust", value=True, place="project")) if "until you say yes" in why else ("enter", "comment it out", lambda file=file, line=line: asks("comments", file, line))
      adds(homed(f"{file}:{line}"), why, yes, ("o", "open it", lambda file=file, line=line: do("open", f"{file}:{line}")))
    for a in me.accounts:  # one that he never asked for is no fault
      if a.get("why") and not a.get("until") and (alone() or show("account", a, 30)): adds(f"{a['of']} {a['name']}", a["why"], ("enter", "sign in", lambda a=a: order(f"/login {a['of']} {a['name']}")))
    for name, why in show("broken").items(): adds(f"The kit {name}", why, ("enter", "turn it off", lambda name=name: off(name)), ("r", "let the agent fix it", lambda name=name, why=why: (self.ends(), emit("edited", f"Fix the kit {name} in {me.kits[name]['folder']}: {why}"))))
    machine = look("setup", "machine")
    for name, why, line in machine or []: adds(name, why, *[("enter", line, lambda line=line: run("await bash({line}, show=span())", line=line))] * bool(line))
    if me.newer: adds("A newer furb", "is installed, this one is still running", ("enter", "restart into it", lambda: send("restart", "")))
    if made: return made
    if machine is None: return [item("", shine("Checking your setup"))]
    return [item(said, [icon("done"), said]) for said in ("Your settings are valid", f"{many(len([a for a in me.accounts if not a.get('why')]), 'account')} ready to use", "All kits work", "Git works, and there is room on the disk")]
@command
def doctor():
  """Find and fix problems with your setup."""
  show_view("Doctor")

WALK = {"fleet": ("Fleet", "Your phone and your other machines."), "accounts": ("Accounts", "Which accounts furb uses, and in what order."), "model": ("Model", "The model new sessions start with, and how much it thinks."), "settings": ("Config", "The sidebar, animations and other defaults."),
  "kits": ("Kits", "What furb can do, and what you can add."), "import": ("Import", "What other tools left here and at home.")}
WORTH = {"guard": "Asks before risky commands. Without it, furb never asks.", "tasks": "Keeps a list of what you ask for. A task stays there until it's done."}
steps = state("onboard", step="", size="", none=False, more=False, since=0, came=0)  # the one in which he is, whether nobody was signed in there yet, whether he wants to see all settings, when he began, and when that step opened
def kept(): return me.notes.get("onboard") or []  # the steps that he saw, and "done" once he wants no more of it
def keeps(*those): note("onboard", [*{*kept(), *those}])
def is_new(): return view.talk.come and "done" not in kept() and (bool(kept()) or len(stands) < 2)
def elsewhere(): return [i for i in one("Import").rows() if i.name not in ("", "ready")] if one("Import") else []
def left_over(): return [i for i in elsewhere() if not any(p[0] in ("imported", "in use here") for p in i.right)]
def walk(): return [step for step, (name, _) in WALK.items() if one(name) and (step != "import" or elsewhere()) and (step != "model" or not alone())]
def lacking(): return [name for name in WORTH if name not in me.kits] if setting("kits.store.on") else []

def enters(step):
  steps.step, steps.more, steps.came = step, False, me.now
  one("Setup").at = step  # the way back leads to its row
  show_view(WALK[step][0])
def next_one(): those = [*WALK]; return next((step for step in walk() if those.index(step) > those.index(steps.step)), "")
def passes():
  """He takes what this step shows: the next one opens, and behind the last one all of them."""
  after = next_one()
  is_past("signed in")
  if steps.step != "settings": is_past("setup")
  one("Answer").passes(steps.since)
  keeps(steps.step, *[f"import {here()}"] * (steps.step == "import"), *["done"] * (not after))  # what is here for import is of this folder alone
  enters(after) if after else show_view("Setup", at="start")
def goes_on(so, said="", name="go", first=int): return item(name, so, does=[("enter", "go on", lambda: (first(), passes()))], said=said)
def known():
  """Whether all that its first page tells is known, so no row moves once it stands. What never answers holds it up for eight seconds."""
  return not before(steps.since + 8) or given("models", 60) is not None and show("begins") is not False and (not one("Import") or one("Import").rows()[0].name) and (not one("Fleet") or look("fleet", "stands", every=2) is not None)
def then_(): return f"Continue to {next_one().capitalize()}" if next_one() else "Finish" + " without importing" * (steps.step == "import" and len(left_over()) == len(elsewhere()))

def afar(every=60): return sorted({m["by"].rsplit(" on ", 1)[1] for m in given("models", every) or [] if " on " in m.get("by", "")})  # the computers whose models answer here
def accounts_(v, by):
  if v.doing: return "", []
  also = show("outside") or ()
  if (lone := alone()) is not None:  # behind each try it is asked anew
    if steps.none and not lone: v.at = "go"  # he signed in
    steps.none = lone
  for i in [i for i in by.values() if i.does and i.does[0][1] == "choose its model"]: i.does = [("enter", "go on", passes), *i.does[1:]]
  why, far = "", afar(60 if lone is False else 5)
  if steps.none and (near := (look("fleet", "stands", every=2) or {}).get("computers")):  # one that joined brings its models some seconds later
    gone = {one["machine"]: one["why"] for one in look("fleet", "fleet", every=5) or []}.get(near[0])
    if not gone and before(steps.came + 20): return f"Looking for the models of {near[0]}.", [goes_on(then_())]
    why = f"{near[0]} {'is ' * (gone == 'asleep')}{gone}. " if gone else f"{near[0]} lends no model. "
  if steps.none:
    fails = [by[at] for a in me.accounts if (at := f"{a['of']} {a['name']}") in by]  # one that is there and does not answer says why
    return why + "No account yet. Pick one to sign in." if not fails else "An account is here and does not answer. Mend it, or pick another.", [*fails, *[by[f"at {s}"] for s in dict.fromkeys([*also, *[a["of"] for a in me.accounts], "codex", "chatgpt", "openrouter", "anthropic", "claude", "another"]) if f"at {s}" in by], item("", ("Or", "bold")), goes_on("Sign in later"), item("demo", "Watch furb fix a program first, no account needed", does=[("enter", "watch", demo)])]
  return f"{' and '.join(far)} brings its models. Add an account of your own below, or go on." if far else "furb uses the first account until it hits its limit, then the next one." + " Codex is signed in on this machine, so furb uses that too." * bool(look("setup", "found", every=60) and any(a["of"] == "codex" and not a.get("why") for a in me.accounts)), [goes_on(then_()), *[item("", ("Also on this machine", "bold")), *[by[f"at {of}"] for of in also if f"at {of}" in by], item("", ("Your accounts", "bold"))] * bool(also)]
def model_(v, by):
  model, some = view.talk.state.get("model"), False
  for i in by.values():  # enter takes it for new sessions too, as ctrl+s does
    if does := next((f for key_, _, f in i.does if key_ == "ctrl+s"), None): some, i.does = True, [("enter", "take it", lambda f=does: (f(), passes())), *[each for each in i.does if each[0] not in ("enter", "ctrl+s")]]
  if not model and not some: return "Looking for your models.", [goes_on("Continue without a model")]
  return "New sessions start with the model you pick here.", [goes_on(f"Keep {model}", "Change it anytime with /model or F2.")] * bool(model)  # with none he picks
def settings_(v, by):
  side, other = ("left", "right") if setting("sidebar", "left") == "left" else ("right", "left")
  shown = [name for name in ("motion", "kits.store.looks", "edge", "kits.questions.lead") if name in by]
  def all_(): steps.more, v.at = True, next((name for name in by if name not in ("", "model", *shown)), "")
  tells = lambda *_: notice("ctrl+b or the icon in the top corner shows and hides the sidebar", of="setup")
  asks_ = [goes_on(f"Keep it on the {side}", "Open settings anytime with /config or F6.", first=tells), goes_on(f"Move it to the {other}", name="side", first=lambda: (send("set", name="sidebar", value=other, place="person"), tells())), item("", ("Other defaults", "bold"))]
  return "Which side do you want the sidebar on?" if me.wide >= 110 else "Change these now or later.", [*(asks_ if me.wide >= 110 else [goes_on(then_(), "Open settings anytime with /config or F6.", first=tells)]), *[by[name] for name in shown],
    *[item("all", "See all settings", does=[("enter", "see them", all_)])] * (not steps.more)]
@draws("side at")
def side_at(below):
  """While he is asked for its side the sidebar stands open there, on that of the row where he is."""
  if steps.step != "settings" or keys.on != "Config": return below()
  side = setting("sidebar", "left")
  return side if one("Config").at != "side" else "left" if side == "right" else "right"
SMALL = "providers", "rules", "skills", "compact", "images", "setup", "store"
MORE = "guard", "inspect", "lessons", "mcp", "schedule", "spending", "tasks", "threads"  # without what needs another program, a phone or his yes
SIZES = {"small": "Your model, rules and skills, no more", "normal": "Adds a diff view, questions, agents", "full": "Adds tasks, guard, spending and more"}
def kits_in(size):
  comes = [name for name, k in me.kits.items() if k["folder"] == f"{me.root}/kits/{name}"]
  return [*SMALL] if size == "small" else [*dict.fromkeys([*SMALL, *comes, *MORE * (size == "full")])]
def adds_(size): return [name for name in kits_in(size) if size == "small" or name not in kits_in("small" if size == "normal" else "normal")]
def brought(kit): return letters(pieces(title_of(kit))) if kit in me.kits else "MCP" if kit == "mcp" else kit.capitalize()
def has_on(): return {name for name, k in me.kits.items() if k["on"]}
def size_now(): return next((size for size in SIZES if has_on() & {*kits_in("full")} == {*kits_in(size)}), "")  # "": he chose each himself
def sizes(size):
  """Turn on what this size holds, and off what only a larger one does, which keeps its settings. What he added besides stays."""
  those = kits_in(size); lacks_ = [name for name in those if name not in me.kits]
  for name, k in me.kits.items():
    if name in kits_in("full") and bool(k["on"]) != (name in those): send("set", name=f"kits.{name}.on", value=name in those, place="person")
  if lacks_: run("""import asyncio
async def adds(kit):
  try: await install(kit)
  except Refused as why: return kit, str(why)
if left := [one for one in await asyncio.gather(*map(adds, {those})) if one]: raise Refused(f"{', '.join(kit for kit, _ in left)} could not be added. All else is on. Pick Full in /onboard to try again: {' '.join(left[0][1].split())[:99]}")""", says=f"Add {many(len(lacks_), 'kit')}", those=lacks_, then=lambda got, why: why and notice(why, "bad", 60))
  steps.size = size; settles()
@on("kit_list")
def settles(*_):
  """The next step comes once the kits are as he chose, since one of them can be that step."""
  if steps.size and not [name for name in kits_in("full") if name in me.kits and (name in has_on()) != (name in kits_in(steps.size))]: steps.size = ""; passes()
def lit_size(): return one("Kits").at if one("Kits").at in SIZES else size_now() or "normal"
@draws("example")
def example(below):
  """A session as each size shows it. Each part names the kit that brings it."""
  if steps.step != "kits" or steps.more or keys.on != "Kits": return below and below()
  size, wide, high = lit_size(), min(84, me.width - 2), me.height - 20  # what the three leave to it
  roomy = high > 17; news_ = adds_(size); those = kits_in(size) if roomy else news_  # a low window shows only what this size adds
  dim = lambda said: (said, "dim")
  part = lambda kit, *said: [text(*said, right=(f"  {brought(kit)}", "accent" if kit in news_ else "faint"), cut=True)] * (kit in those)
  groups = [("fill", part("images", "The total is wrong, see ", ("⊡ image-1.png", "chip-picture"))),
    ("", [text("The discount came off each item. Now it comes off the sum.")] * roomy),
    ("", [*part("git", dim("Changed cart.py  "), ("+4", "plus"), " ", ("−1", "minus")), *part("agents", dim("The agent review reads that change")), *part("fleet", dim("You can answer from your phone"))]),
    ("quiet", [*(asks_ := part("questions", ("Round each price, or only the sum?", "bold"))), *[text(dim("1  "), "Only the sum"), text(dim("2  "), "Each price")] * (bool(asks_) and high > 21)]),
    ("", [*part("branch", dim("fix-total, pull request #12, checks passed")), *part("web", dim("Read a page on how shops round")), *part("rewind", dim("Go back to before this message")), *part("charts", dim("Before "), beam(10, "accent"), " 49.90   ", dim("now "), beam(9, "accent"), " 45.00"),
      *part("tasks", dim("Totals are right, 1 of 2 steps done")), *part("guard", dim("Asks you before git push")), *part("spending", dim("This session cost $0.14"))])]
  if not roomy: groups = [("", [one for _, rows in groups for one in rows][:max(0, high - 4)])]
  made_ = [x for fill, rows in groups if rows for x in (plate(column(*rows), fill, soft=False) if fill else box(column(*rows), edge="level", pad=2), *[""] * roomy)]
  side = max(0, me.width - wide) // 2
  return column(box(column(*[""] * roomy, *made_), edge="none", left=side, inset=side), column(grow=True, yields=True), grow=True)
def kits_(v, by):
  if steps.more:
    wide = max((len(i.left[0][0]) for i in by.values() if i.name in me.kits), default=12)
    adds = [item(name, [cell(name.capitalize(), wide), (WORTH[name], "dim")], ("add", "accent"), [("enter", "add it", lambda name=name: presses(f"takes {name}"))]) for name in lacking()]
    return "Kits are furb's extensions. You can turn any of them off.", [goes_on(then_(), "Open this list anytime with /kits."), *[item("", ("Recommended", "dim")), *adds] * bool(adds)]
  now_ = size_now()
  def all_(): steps.more, v.at = True, "go"
  v.opens = [*SIZES].index(now_) if now_ else 0
  row_ = lambda size: item(size, [cell(size.capitalize(), 10), (SIZES[size], "dim")], (f"{len(kits_in(size))} kits" + "  now" * (size == now_), "dim"), [("enter", "keep it" if size == now_ else "take it", passes if size == now_ else lambda: sizes(size))], said=f"{'Adds ' * (size != 'small')}{', '.join(map(brought, adds_(size)))}")
  return "How much furb do you want? The example above shows each.", [*[goes_on("Keep the kits I chose")] * (not now_), *map(row_, SIZES), item("all", "Choose each kit", does=[("enter", "see them", all_)])]
def joined(s): return len([one for one in s.get("devices", ()) if not one.get("removed")]) + len(s.get("computers", ()))
def fleet_(v, by):
  s = look("fleet", "stands", every=2) or {"on": True}
  if v.at == "tailscale" and "on" in by: v.at = "on"  # he connected it for that
  return "", [goes_on(then_() + " without another device" * (not joined(s)) if s["on"] else "Not now", "".join(f"While {name} answers, its sessions stand beside yours. /new @{name} starts one there." for name in s.get("computers", ())[:1]) or "Open this anytime with /fleet.")]
def import_(v, by): return "Found on this machine, from other tools. Import what you want to keep using. The originals stay untouched.", [goes_on(then_())]
on("strikes")(lambda *_: steps.step and not keys.on and setattr(steps, "more", True))  # who left it for his input finds all by /config
@on("says")
def works(said):
  """His first word to the agent ends the step that he left, so /config is that of every day again."""
  if steps.step and said[:1] != "/" and not questions(): steps.step = ""
@on("view", "took")
def returns(*_):
  """Back to his step, once the question of the store at his input is over."""
  if steps.step and not keys.on and not questions(): enters(steps.step)  # a kit that came began the window anew

@draws("leads")
def leads(below, v, those):
  if v.name == "Setup":
    v.says = "You can change all of this later. Press esc to skip." if set(walk()) - {*kept()} else "furb can't answer until you sign in. Open Accounts to do that." if alone() else "furb is set up."
    return those
  if not steps.step or v.name != WALK[steps.step][0]: return below()
  way = walk()
  v.says, rows = globals()[steps.step + "_"](v, {i.name: i for i in those})
  v.was, v.stays, v.title, v.step = "Setup", steps.step != "kits" or steps.more, v.title if getattr(v, "doing", None) else steps.step.capitalize(), f"{way.index(steps.step) + 1} of {len(way)}" if steps.step in way else ""
  if v.sought: return those
  first, stood = {"model", *(i.name for i in rows if i.name)}, vars(v).get("stood")  # the model had its own step
  if each := steps.step not in ("accounts", "fleet") and next((i for i in those if i.name and i.name == v.at and i.does), None):  # once he changed the row where he stands, enter goes on: it takes nothing back, and the way on can be out of sight
    so = each.name, each.does[0][1], str(each.left[1:2])
    if not stood or stood[0] != v.at: v.stood = so
    elif stood != so: each.does = [("enter", then_()[0].lower() + then_()[1:], passes), *each.does[1:]]
  return [*rows, *[i for i in those if i.name not in first] * (not steps.none if steps.step == "accounts" else steps.step not in ("settings", "kits") or steps.more)]
@draws("standing")
def standing(below):
  """The way on, behind a question of a kit and once a step left a row in the talk, which ends the first page, until his first word."""
  waits = steps.step and not questions() or is_new() and kept() and talked(page()) and not any(isinstance(s, Said) and s.sort == "talk" and s.who[:1] == "@" for s in view.talk.log)
  return [*(below() or []), ("  Go on with the setup", "accent", "orders /onboard")] if waits and not keys.on else below()

def holds(step):
  match step:
    case "accounts":
      ready, also = [a["name"] for a in me.accounts if a["of"] != "local" and (a.get("until") or not a.get("why")) or any(m.get("by") == a["name"] for m in given("models", 60) or [])], [f"a key for {name}" if whose else name for name, whose in show("outside").values()]
      ready += [f"the models of {at}" for at in afar()]
      return [(", then ".join(ready) or "none yet", "dim" if ready else "warn"), (f". Found: {also[0]}{f' and {len(also) - 1} more' * (len(also) > 1)}" if also else "", "dim")]
    case "model": return [(view.talk.state.get("model") or "none yet", "dim")]
    case "settings":
      own = [k for k in me.settings if k.get("file") and k["key"] not in ("model", "sidebar", "kits.providers.accounts") and not re.fullmatch(r"kits\.[^.]+\.on|.*\.from", k["key"])]
      return [(f"Sidebar on the {setting('sidebar', 'left')}" + f", {many(len(own), 'setting')} changed" * bool(own), "dim")]
    case "fleet":
      s = look("fleet", "stands", every=2) or {}
      return [((f"{many(n, 'other device')} connected" if (n := joined(s)) else "on, none connected yet") if s.get("on") else "off", "dim")]
    case "kits": return [(f"{sum(bool(k.get('on')) for k in me.kits.values())} on" + f", {len(lacking())} recommended" * bool(lacking()), "dim")]
    case _:
      left, had = left_over(), [p[0] for i in elsewhere() for p in i.right]
      named = [letters(i.left) for i in left if i.name in ("rules", "servers") or "/" in i.name]  # each other one is a session
      what = named[0] + f" and {len(left) - 1} more" * (len(left) > 1) if named else many(len(left), "Claude Code session")
      return [(", ".join([f"{had.count(how)} {how}" for how in ("imported", "in use here") if how in had] + [("skipped: " if f"import {here()}" in kept() else "not imported yet: ") + what] * bool(left)), "dim")]
class Setup(Sheet):
  title, hint, stays = "Set up furb", "Choose a step, or type what you want", True
  def rows(self):
    steps.step, those = "", walk()
    if not known(): return [item("", shine("Looking at what this machine has"))]
    left_ = [step for step in those if step not in kept()]
    self.opens = those.index(left_[0]) if left_ else 0
    row_ = lambda name, said, does, *left: item(name, [icon("done") if name in kept() and not (name in ("accounts", "model") and alone() or name == "import" and left_over()) else ("  ", ""), cell(name.capitalize(), 13, "fills"), *left], does=[("enter", "open", does)], said=said)
    return [*[row_(step, WALK[step][1], lambda step=step: enters(step), *holds(step)) for step in those], item("", ("Then", "bold")),
      item("start", "  Skip for now" if alone() else "  Start working", does=[("enter", "skip" if alone() else "start", lambda: (keeps("done"), self.ends()))], said="furb can't answer until you sign in. " * bool(alone() and left_) + "Run /onboard to come back here."), *[row_(f"/{name}", "", does, (about, "dim")) for name, about, does in (("help", "See every key and command", lambda: order("/help")), ("demo", "Watch furb fix a program", demo))] * (not left_)]
  def ends(self):
    is_past("setup")
    one("Answer").passes(steps.since)
    super().ends()
  def type(self, _, said): return not said  # his first word begins the work, and a key with no letter does nothing
@command
def onboard():
  """Set up furb step by step: devices, accounts, model, sidebar, kits."""
  if steps.step: return enters(steps.step)
  steps.since = me.now
  show_view("Setup")
