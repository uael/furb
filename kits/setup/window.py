"""setup in the window: what a new session offers, /onboard, /doctor and /demo."""
FAULT = "A cart of 20 and 30 with a discount of 10 percent costs 49.90. Find out why, and repair it."

def here(): return view.talk.state.get("cwd") or me.folder
def asks(name, *words_):
  """Let look.py change something, once he pressed for it."""
  def comes(got, why):
    me.did = me.now
    if why: notice(why, "bad", 30)
  send("look", then=comes, kit="setup", name=name, words=[*words_])

def alone():
  """Whether nobody is signed in and no model answers here."""
  models, model = given("models", 60), view.talk.state.get("model", "").partition("/")[0]
  return models is not None and model not in {m["name"].partition("/")[0] for m in models} and not any(a.get("who") for a in me.accounts)
def offers(): return [] if page() or homed(here()) == "~" else look("setup", "offers", here(), every=60)
@draws("welcome")
def welcome(below):
  rows = [text((words_, "accent"), lead="  ", on=f"writes {words_}", cut=True) for words_ in offers() or []]
  if not me.parts and offers() != []: rows += [""] * (3 - len(rows))  # none while git looks: their place is kept, so nothing moves
  if alone(): rows = [*(show("begins") or []), text(("Watch furb fix a program, no account needed", "accent"), lead="  ", on="demo"), *rows]
  if is_new():
    left_ = len({*walk()} - {*kept()})
    rows = [text(("Go on with the setup" if kept() else "Set up furb", "accent"), ("  /onboard  " + (f"{many(left_, 'step')} left" if kept() else "accounts, model and kits"), "faint"), lead="  ", on="orders /onboard", cut=True), *rows]
  return column(below(), "", *rows, w=min(60, me.width - 4)) if rows else below()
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
      if a.get("why") and not a.get("until") and (alone() or show("account", a, 30)): adds(f"{a['of']} {a['name']}", a["why"], ("enter", "sign in", lambda a=a: (show_view("Accounts"), send("login", "", service=a["of"], name=a["name"]))))
    for name, why in show("broken").items(): adds(f"The kit {name}", why, ("enter", "turn it off", lambda name=name: off(name)), ("r", "let the agent fix it", lambda name=name, why=why: (self.ends(), emit("edited", f"Fix the kit {name} in {me.kits[name]['folder']}: {why}"))))
    machine = look("setup", "machine")
    for name, why, line in machine or []: adds(name, why, *[("enter", line, lambda line=line: run("await bash({line}, show=span())", line=line))] * bool(line))
    if me.newer: adds("A newer furb", "is installed, but this one is still running", ("enter", "restart into it", lambda: send("restart", "")))
    if made: return made
    if machine is None: return [item("", shine("Checking your setup"))]
    return [item(said, [icon("done"), said]) for said in ("Your settings are valid", f"{many(len([a for a in me.accounts if not a.get('why')]), 'account')} ready to use", "All kits work", "Git works, and there is room on the disk")]
@command
def doctor():
  """Find and fix problems with your setup."""
  show_view("Doctor")

# /onboard: what holds now and what furb chose, step by step, each in the view where he changes it later.

WALK = {"accounts": ("Accounts", "Which accounts answer, and in which order."), "model": ("Model", "Which model answers in new sessions, and how much it thinks."), "settings": ("Config", "How furb looks, and what it does by itself."),
  "kits": ("Kits", "Which powers furb has, and which ones you can add."), "import": ("Import", "What you did here with other programs, to go on with it in furb.")}
WORTH = {"guard": "Asks you before a risky command. Without it furb never asks.", "git": "Shows all changes on one page. You can comment on any line of them.", "web": "Lets agents search the web and read pages.", "tasks": "Keeps all that you ask for on one list. Each task stays there until it is done."}
steps = state("onboard", step="", none=False)  # the one in which he is, and whether nobody was signed in there yet
def kept(): return me.notes.get("onboard") or []  # the steps that he saw, and "done" once he wants no more of it
def keeps(*those): note("onboard", [*{*kept(), *those}])
def is_new(): return view.talk.come and "done" not in kept() and (bool(kept()) or len(stands) < 2)
def elsewhere():
  """What other programs left in this project, as the rows of /import."""
  rows = one("Import").rows() if me.settings and one("Import") else []
  return [i for i in rows if i.name not in ("", "ready")]
def walk(): return [step for step, (name, _) in WALK.items() if one(name) and (step != "import" or elsewhere())]
def programs(): return [(name, title) for name, (title, _) in (show("outside") or {}).items()]  # on this machine, of which only a kit that he lacks asks a model
def lacking(): return [name for name in WORTH if name not in me.kits] if (me.kits.get("store") or {}).get("on") else []

def enters(step):
  steps.step = one("Setup").at = step  # the way back leads to its row
  show_view(WALK[step][0])
def next_one(): those = [*WALK]; return next((step for step in walk() if those.index(step) > those.index(steps.step)), "")
def passes():
  """He takes what this step shows: the next one opens, and behind the last one all of them."""
  after = next_one()
  keeps(steps.step, *["done"] * (not after))
  enters(after) if after else show_view("Setup", at="start")
def goes_on(so, said="", name="go", first=lambda: 0): return item(name, so, does=[("enter", "go on", lambda: (first(), passes()))], said=said)
def then_(): return f"and go on to {next_one().capitalize()}" if next_one() else "and finish"

def accounts_(v, by):
  if v.doing: return "", []
  also = [by[f"at {name}"] for name, _ in programs() if f"at {name}" in by]
  apart = [i for name, i in by.items() if name[:3] == "at " and name[3:] not in ("codex", "chatgpt", "openrouter", "anthropic")]  # Claude Code, before its kit came and behind it
  if steps.none and not alone(): v.at = "go"  # he signed in
  steps.none = alone()
  if steps.none: return "furb found no account that it can use. Sign in to one, and it answers.", [*apart, *[by[name] for name in ("at codex", "at openrouter", "at anthropic", "at") if name in by], item("", ("Or", "bold")), goes_on("Go on, and sign in later"), item("demo", "Watch furb fix a program first, no account needed", does=[("enter", "watch", demo)])]
  return "furb asks the first account, and goes on to the next one when its limit is reached." + " It found Codex on this machine and uses its sign-in." * bool(look("setup", "found", every=60)), [goes_on(f"Keep these accounts {then_()}"), *[item("", ("Also on this machine", "bold")), *also] * bool(also)]
def model_(v, by):
  for i in by.values():  # enter takes it for new sessions too, as ctrl+s does
    if does := next((f for key_, _, f in i.does if key_ == "ctrl+s"), None): i.does = [("enter", "take it", lambda f=does: (f(), passes())), *[each for each in i.does if each[0] not in ("enter", "ctrl+s")]]
  if alone() or not (model := view.talk.state.get("model")): return "No model answers yet, since that needs an account." if alone() else "furb is looking for your models.", [goes_on("Go on without a model")]
  return "New sessions begin with this model." if setting("model") else "furb chose this model, since you named none. New sessions begin with the one that you take here.", [goes_on(f"Keep {model} {then_()}", "You change it at any time with /model, or F2.")]
def settings_(v, by):
  side = setting("sidebar", "right")
  other = "left" if side == "right" else "right"
  return "Do you want the sidebar on the left or on the right? All the other settings work well as they are." + " This window is too narrow to show it: that takes 110 columns." * (me.wide < 110), [goes_on(f"Keep the sidebar on the {side} {then_()}", "You find all settings again with /config, or F6."),
    goes_on(f"Put the sidebar on the {other} {then_()}", name="side", first=lambda: send("set", name="sidebar", value=other, place="person")), item("", ("Worth a look", "bold fills")), *[by[name] for name in ("motion", "kits.store.looks") if name in by]]
def kits_(v, by):
  wide = max((len(i.left[0][0]) for i in by.values() if i.name in me.kits), default=12)
  adds = [item(name, [cell(name.capitalize(), wide), (WORTH[name].partition(".")[0], "dim")], ("add", "accent"), [("enter", "read what it can do", lambda name=name: presses(f"takes {name}"))], said=WORTH[name]) for name in lacking()]
  return f"On now: {', '.join(sorted(k.get('title') or name for name, k in me.kits.items() if k.get('on')))}. Each gives furb one power, and you can turn off any of them.", [goes_on(f"Keep these kits {then_()}", "You find all of them again with /kits."), *[item("", ("Not here yet, and worth a look", "dim")), *adds] * bool(adds)]
def import_(v, by): return "Other programs left this in the project. Bring in what you want to go on with: their files stay as they are.", [goes_on("Finish the setup")]
@on("view", "took")
def returns(*_):
  """Back to his step, once the question of the store at his input is over."""
  if steps.step and not keys.on and not questions(): enters(steps.step)  # a kit that came began the window anew

@draws("leads")
def leads(below, v, those):
  if v.name == "Setup":
    v.says = "Each step opens the place where you change it later. Leave whenever you like." if set(walk()) - {*kept()} else "No account answers yet: open Accounts to sign in." if alone() else "furb is set up."
    return those
  if not steps.step or v.name != WALK[steps.step][0]: return below()
  way = walk()
  v.says, rows = globals()[steps.step + "_"](v, {i.name: i for i in those})
  v.was, v.title, v.step = "Setup", steps.step.capitalize(), f"{way.index(steps.step) + 1} of {len(way)}" if steps.step in way else ""
  if v.sought: return those
  first, stood = {"model", *(i.name for i in rows if i.name)}, vars(v).get("stood")  # the model had its own step
  if each := next((i for i in those if i.name and i.name == v.at and i.does), None):  # once he changed the row where he stands, enter goes on: it takes nothing back, and the way on can be out of sight
    so = each.name, each.does[0][1], str(each.left[1:2])
    if not stood or stood[0] != v.at: v.stood = so
    elif stood != so: each.does = [("enter", then_().removeprefix("and "), passes), *each.does[1:]]
  return [*rows, *[i for i in those if i.name not in first] * (not steps.none or steps.step != "accounts")]
@draws("standing")
def standing(below):
  """The way on: behind a question of a kit, and once a step left a row in the talk, which takes the first page away, until his first word."""
  waits = steps.step and not questions() or is_new() and kept() and page() and not any(isinstance(s, Said) and s.sort == "talk" and s.who[:1] == "@" for s in view.talk.log)
  return [*(below() or []), ("  Go on with the setup", "accent", "orders /onboard")] if waits and not keys.on else below()

def holds(step):
  """What he has now, for the row of a step."""
  match step:
    case "accounts":
      ready, also = [a["name"] for a in me.accounts if a["of"] != "local" and (a.get("until") or not a.get("why")) or any(m.get("by") == a["name"] for m in given("models", 60) or [])], programs()
      return [(", then ".join(ready) or "no account yet", "dim" if ready else "warn"), (f". {also[0][1]} is here too" if also else "", "dim")]
    case "model": return [(view.talk.state.get("model") or "none yet", "dim")]
    case "settings":
      own = [k for k in me.settings if k.get("file") and k["key"] not in ("model", "sidebar") and not re.fullmatch(r"kits\.[^.]+\.on|.*\.from", k["key"])]
      return [(f"Sidebar {setting('sidebar', 'right')}, {f'{len(own)} more as you chose' if own else 'the rest as furb chose'}", "dim")]
    case "kits": return [(f"{sum(bool(k.get('on')) for k in me.kits.values())} on" + f", and {len(lacking())} more worth a look" * bool(lacking()), "dim")]
    case _:
      those = elsewhere()
      taken = sum(any(p[0] == "imported" for p in i.right) for i in those)
      return [(f"{taken} of {len(those)} imported from other programs" if taken else f"{many(len(those), 'thing')} from other programs in this project", "dim")]
class Setup(Sheet):
  title, over, hint = "Set up furb", True, "Or type what you want done"
  def rows(self):
    steps.step, those = "", walk()
    left_ = [step for step in those if step not in kept()]
    self.opens = those.index(left_[0]) if left_ else 0
    row_ = lambda name, said, does, *left: item(name, [icon("done") if name in kept() and not (name in ("accounts", "model") and alone()) else ("  ", ""), cell(name.capitalize(), 13, "fills"), *left], does=[("enter", "open", does)], said=said)
    return [*[row_(step, WALK[step][1], lambda step=step: enters(step), *holds(step)) for step in those], item("", ("Then", "bold")),
      item("start", "  Start working", does=[("enter", "start", lambda: (keeps("done"), self.ends()))], said="/onboard opens this again."), *[row_(f"/{name}", "", does, (about, "dim")) for name, about, does in (("help", "See every key and command", lambda: order("/help")), ("demo", "Watch furb fix a program", demo))] * (not left_)]
  def type(self, *_): return False  # his first word begins the work
@command
def onboard():
  """Set up furb step by step: accounts, model, sidebar, kits."""
  enters(steps.step) if steps.step else show_view("Setup")
