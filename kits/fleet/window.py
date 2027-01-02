"""fleet: /fleet, by which his phone and his computers reach each other."""
here = types.SimpleNamespace(on=False, to=None, waits=False)  # waits: for the page of Tailscale, to open it
# All here is of this machine, also while a session of another one is in view.
def asks(name, *words, every): return look("fleet", name, *words, every=every, to=lives_here())
def acts(name, *words, then=lambda _, why: why and notice(why, "bad", 20), still=lambda: True):
  """Again when it had no end in time, as on a busy machine, as long as he wants it."""
  send("look", lives_here(), lambda got, why: still() and acts(name, *words, then=then, still=still) if "had no end" in why else then(got, why), kit="fleet", name="does", words=[name, *words])
def port(): return next((int(k["value"]) for k in (given("settings", 20, "") or {"keys": []})["keys"] if k["key"] == "kits.fleet.port"), int(settings["port"]))
def known():
  s = asks("stands", every=2) or {}
  if here.waits and s and (s.get("needs") not in ("open", "sign") or s.get("page")): here.waits = False; s.get("page") and do("open", s["page"])
  return s
def turns(on):
  def told_(_, why):
    if here.to == on: here.to = None
    why and notice(why, "bad", 20)
  here.to = on
  acts("turns", on, port(), then=told_, still=lambda: here.to == on)

def in_setup(): return getattr(state("onboard"), "step", "") == "fleet"
RING = "For a notice when an agent asks you, on an iPhone: press Share in Safari, then Add to Home Screen. Open furb from there and press 🔔"
HOW = "curl -fsSL https://uael.github.io/furb/install.sh | sh"
NEEDS = {"get": ("Install Tailscale", "get it", "Open what your browser downloads. This page goes on by itself once Tailscale is there."), "open": ("Open Tailscale", "open it", "Tailscale is installed but isn't running."), "sign": ("Connect Tailscale", "connect", "Tailscale is installed but not connected yet. If you need to sign in, the page opens in your browser."),
  "https": ("Turn on HTTPS in Tailscale", "open the page", "Press Enable HTTPS at the end of the page that opens. You do this once for all your devices, and this page goes on by itself."), "shields": ("Let your devices in", "let them in", "Tailscale blocks incoming connections on this computer."), "wall": ("Open your firewall settings", "open them", "The firewall of this Mac blocks incoming connections. Press Options there, turn off Block all incoming connections and allow python3.")}
def helps(s):
  """The one press that brings Tailscale a step on."""
  if s.get("page"): return do("open", s["page"])
  def told_(_, why):
    if why: here.waits = False; notice(why, "bad", 20)
  here.waits = s["needs"] == "sign"
  acts("signs", s["needs"], then=told_)

def all_(): return asks("fleet", every=4 if keys.on in ("Fleet", "Computer") else 20)  # who joins one now looks at this page
def others(): return [] if me.at else [m for m in all_() or [] if m["known"] and not m["removed"]]  # what another machine has added opens from there alone
def free(m):
  """What a machine does and what it has free, or why it says nothing."""
  if m.get("ssh"): return ("by ssh", "dim")
  if m["why"]: return (f"asleep since {clock(m['seen'])}" if "seen" in m else m["why"], "dim" if m["why"] == "asleep" else "warn")
  works_, free_ = sum(s["does"] in ("works", "waits") for s in m["sessions"]), max(0, round(m["cores"] - m["load"]))
  return (f"{works_} working, " * bool(works_) + (f"{free_} of {m['cores']} cores free" if free_ else "no core free"), "dim")
def machines():
  """Those that found each other, then each that he named in /config and that ssh alone reaches."""
  those = others()
  ours = [*[m["machine"] for m in those], *known().get("computers", [])]  # what Fleet made a way to is none of ssh, also while its look lags
  return [] if me.at or all_() is None else [*those, *[{"machine": name, "ssh": True} for name, *_ in show("machines") if name not in ours]]
@draws("machines")
def _(below):
  those = {m["machine"]: m for m in others()}
  return [(name, free(m), bool(m["why"])) if (m := those.get(name)) else (name, *more) for name, *more in below()]
def goes_there(name): do("becomes", ["furb", "--at", name])
press("machine", tip="click for what you can do there")(lambda _: "menu")
@menu("machine")
def _(name): return [(name, None), ("new session there", lambda: order(f"/new @{name}")), ("open furb there", lambda: goes_there(name))]
def unnames(name):
  def takes(got, why):
    had = next((k["value"] for k in got["keys"] if k["key"] == "machines"), None) or [] if got else []
    if why: notice(why, "bad", 20)
    elif name in had: send("set", "", lambda _, why: why and notice(why, "bad", 20), name="machines", value=[one for one in had if one != name], place="person")
  send("settings", "", takes)
press("own_machine", tip="click to leave this machine")(lambda _: presses("closes 0") if vars(me).get("lent") else do("becomes", ["furb", "--at", ""]))
@draws("fleet")
def _(below, wide):
  """The way back to his own machine, and each of his that gives no answer though it is awake."""
  if me.at: return column("", text(("Back to your own machine", "accent"), on="own_machine"))
  those = [m for m in others() if m["why"] not in ("", "asleep")]
  return column("", *[text((m["machine"], ""), ("  " + m["why"], "dim"), lead=icon("warns"), cut=True, on=f"machine {m['machine']}") for m in those]) if those else below()

ABOUT = "Open your sessions on your phone and your other computers, over Tailscale: a private network of your own, free for personal use"
def says(said, ink=""): return column("", text(*inline(said, ink), left=2, inset=2))
class Fleet(Sheet):
  title, empty = "Fleet", "Looking"
  @property
  def opens(self): return next((n for n, i in enumerate(i for i in self.seen or [] if i.name) if i.name in ("on", "tailscale") or i.name.startswith(("at ", "add "))), 0) * (not self.step)  # never what turns it off, and in the setup the way on
  def machines(self):
    """His computers: those that found each other, and why each other one did not."""
    those, found = machines(), None if me.at else all_()
    if me.at or not known().get("on") and not those: return []
    lets = lambda m, on: acts("lets", m["id"], m["machine"], on, then=lambda _, why: notice(why, "bad", 20) if why else [had.update(at=-99) for had in seen.values()])  # what was asked before it is asked again, and its rows stay until then
    gone = lambda m: (unnames(m["machine"]), m.get("ssh") or lets(m, False))
    near = [m for m in found or [] if m["machine"] not in [one["machine"] for one in those]]
    made = [*[item(f"at {m['machine']}", m["machine"], free(m), [("enter", "open furb there", lambda m=m: goes_there(m["machine"])), ("ctrl+n", "new session there", lambda m=m: order(f"/new @{m['machine']}")), ("delete", "remove it", lambda m=m: gone(m))]) for m in those],
      *[item(f"near {m['machine']}", m["machine"], ("removed", "dim"), [("enter", "let it in again", lambda m=m: lets(m, True))]) if m["removed"] else item(f"near {m['machine']}", m["machine"], free(m)) for m in near],
      *[item("add computer", ("Add a computer", "accent"), ("looking in your network" if found is None else "run one line there", "faint"), [("enter", "show how", lambda: show_view("Computer", was="Fleet", had=[f"at {m['machine']}" for m in those]))], said="A Mac, or Linux, also in WSL on Windows")] * bool(known().get("url"))]
    return [item("", ("Your computers", "bold")), *made] if made else []
  def stands(self): return super().stands() and (here.on or in_setup() or self.ends())  # a device that comes in begins with the talk
  def head(self):
    s, above = known(), super().head()
    if not s: return above
    if s.get("needs") or not s["on"]: return column(above, says(ABOUT, "dim"), says(NEEDS[s["needs"]][2]) if s.get("needs") else None)
    if not s.get("url"): return column(above, says(s["why"], "warn") if s.get("why") else says("Starting the page for your devices. The first time this takes up to a minute, while Tailscale makes its certificate", "dim"), says("Every device signed in to your Tailscale account can then use this computer as you do, until you remove it here", "dim"))
    return column(above, *[says(one, "warn") for one in s["lacks"]])
  def rows(self):
    s = known()
    if not s: return []
    needs = [item("tailscale", said, ("waiting for Tailscale", "dim") if here.waits else "", [("enter", word, lambda: helps(s))]) for said, word, _ in [NEEDS[s["needs"]]]] if s.get("needs") else []
    if not s["on"]: return [*(needs or [item("on", "Use furb on all your devices", ("opening" if here.to else "off", "dim"), [("enter", "turn it on", lambda: turns(True))])]), *self.machines()]
    url, login, own = s.get("url", ""), s.get("login", ""), settings["alone"]  # no door has said them yet, right after it is turned on
    stands = ["on", (f" since {clock(s['since'])}" if s.get("since") else "", "dim")] if url else ("can't start" if not needs else "blocked" if s["needs"] in ("shields", "wall") else "needs Tailscale first", "warn") if needs or s.get("why") else ("starting", "dim")
    return [*needs, item("", [("This computer", "bold"), (f"  {url[8:].partition('.')[0]}", "dim")]),
      item("off", "Access from your devices", stands, [("enter", "turn it off", lambda: self.asks("Turn it off? Your phone and your other computers then can't reach this one.", lambda _: turns(False)))]),
      *[item("address", "Address", (url, "dim"), [("enter", "copy", lambda: copy(url))], said="Your devices alone can open it")] * bool(url and not in_setup()),
      *[item("account", "Tailscale", (f"signed in as {login}", "dim"), [("enter", "open Tailscale", lambda: do("open", "https://login.tailscale.com/admin/machines"))], said="Every device signed in to this account can use this computer as you do, until you remove it here")] * bool(url),
      *[item("version", "Version", (me.build.partition(" ")[0], "dim"), [("enter", "update", lambda: order("/update"))]),
      item("alone", "Settings for this computer alone", (", ".join(own) or "none", "dim"), [("enter", "change", lambda: show_view("Config", at="kits.fleet.alone", was="Fleet"))], said="All other settings are the same on each of your computers")] * (not needs and not in_setup()),
      *self.machines(), *[item("", ("Your phones", "bold"))] * bool(url or s["devices"]),
      *[item(one["id"], one["name"], (one["says"].replace("{}", clock(one["seen"])), one["look"]), [(*(("enter", "let it in again") if one["removed"] else ("delete", "remove it")), lambda one=one: acts("lets", one["id"], one["name"], one["removed"]))], said=RING * (not one["rings"] and not one["removed"])) for one in s["devices"]],
      *[item("add phone", ("Add a phone", "accent"), ("scan a code", "faint"), [("enter", "show the code", lambda: show_view("Phone", was="Fleet", had=[one["id"] for one in s["devices"]]))], said="Or a tablet, or any browser")] * bool(url)]

class Adds(Sheet):
  """How one more device comes in, and the way back once it is there."""
  had = ()
  def type(self, *_): pass
  def back(self, at): one("Fleet").at = "go" if in_setup() else at; self.ends()  # to the way on, or to what came
  def steps(self, *those): return [column("", text(*inline(said), lead=[(f"{n}  ", "bold")], left=2, inset=2)) for n, said in enumerate(those, 1)]
  def top(self, *below): return column(text((self.title, "bold"), lead="  ", right=[*way_out(), "  "]), *below)
  def rows(self):
    new = [item(at, [icon("done"), name], "connected", [("enter", "done", lambda at=at: self.back(at))]) for at, name in self.come() if at not in self.had]
    return [*new, item("copy", self.called, (self.line(), "dim"), [("enter", "copy", lambda: copy(self.line()))]), *[item("", shine(f"Waiting for your {self.what}"))] * (not new)]
class Computer(Adds):
  title, what, called = "Add a computer", "other computer", "Run"
  def line(self): return HOW
  def come(self): return [(f"at {m['machine']}", m["machine"]) for m in others()]
  def head(self): return self.top(*self.steps("Run the line below in a terminal there. It installs furb. Skip this if furb is there", "Type /fleet in furb there", f"Sign in to Tailscale there as {known().get('login')}. It then shows up here"))
class Phone(Adds):
  title, what, called = "Add a phone", "phone", "Address"
  def line(self): return known().get("url", "")
  def come(self): return [(one["id"], one["name"]) for one in known().get("devices", [])]
  def head(self):
    s = known()
    rows, slim = s.get("qr", ["", ""])[me.paper[1:2] > "7"].split("\n"), me.width < 76  # dark on light, on either paper
    code = [column(*[text((one, "over"), left=2) for one in rows], w=len(rows[0]) + 3)] if me.height > len(rows) + 9 + 10 * slim else []
    told_ = self.steps(f"Install Tailscale on it and sign in as {s.get('login')}", "Point its camera at the code, or open the address below" if code else "Open the address below in its browser", RING)
    return self.top(*[""] * bool(code), *[*code, *told_] if slim else [row(*code, column(*told_, grow=True))])

spoken = state("spoken", at=[])
@on("strikes", "kit_list")
def _(name, said="", *_):
  """What he said into his phone comes as a file does. The kit dictation writes it, also when he gets that kit only then."""
  if new := name == "paste" and said.endswith("/voice.pcm"): spoken.at = [*spoken.at, said]
  if doors.get(("command", "dictate")):
    those, spoken.at = spoken.at, []
    for one in those: his(order, f"/dictate {one}")
  elif new: notice(f"What you said is kept, and furb writes it once the kit Dictation is on: /{'kits' if 'dictation' in me.kits else 'install'} dictation", "warn", 30)
  return new

@command
def fleet(off: "fleet" = ""):
  """Use furb on all your devices: your phone and your computers find each other"""
  here.on = True
  turns(off != "off")
  show_view("Fleet")
completes("fleet")(lambda word: [["off", "no device comes in any more"]])
