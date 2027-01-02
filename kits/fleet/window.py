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

def asked(): return ["code", len(known()["devices"]) + len(known()["computers"])]
def in_setup(): return getattr(state("onboard"), "step", "") == "fleet"
def code():
  """The code for the camera, where the window has room for it. In the setup, whose pages have 28 rows at most, it would hide who joins, so it comes by a press, and goes by one or once a device came."""
  if in_setup() and state("onboard").more != asked(): return []
  rows = known().get("qr", "").split("\n")
  return [*rows, ""] if 1 < len(rows) < me.height - 21 - 2 * len(known()["lacks"]) and me.width > 60 else []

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

def all_(): return asks("fleet", every=4 if keys.on == "Fleet" else 20)  # who joins one now looks at this page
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
  return [] if me.at or all_() is None else [*those, *[{"machine": name, "ssh": True} for name in [name for name, *_ in show("machines")] if name not in [m["machine"] for m in those]]]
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

class Fleet(Sheet):
  title, empty = "Your devices", "Looking"
  def machines(self):
    """His computers: those that found each other, and why each other one did not."""
    those, found, own = machines(), None if me.at else all_(), known().get("url", "")
    if me.at or not known().get("on") and not those: return []
    lets = lambda m, on: acts("lets", m["id"], m["machine"], on, then=lambda _, why: notice(why, "bad", 20) if why else [had.update(at=-99) for had in seen.values()])  # what was asked before it is asked again, and its rows stay until then
    gone = lambda m: (unnames(m["machine"]), m.get("ssh") or lets(m, False))
    near = [m for m in found or [] if m["machine"] not in [one["machine"] for one in those]]
    return [item("", ("Your computers", "bold")), *[item("own", own.partition("//")[2].partition(".")[0], ("this computer", "dim"))] * bool(own),
      *[item(f"at {m['machine']}", m["machine"], free(m), [("enter", "open furb there", lambda m=m: goes_there(m["machine"])), ("ctrl+n", "new session there", lambda m=m: order(f"/new @{m['machine']}")), ("delete", "remove it", lambda m=m: gone(m))]) for m in those],
      *[item(f"near {m['machine']}", m["machine"], ("removed", "dim"), [("enter", "let it in again", lambda m=m: lets(m, True))]) if m["removed"] else item(f"near {m['machine']}", m["machine"], free(m)) for m in near],
      *[item("", shine("Looking in your network" if found is None or not own else "Waiting for your other computer"))] * (not those and not near)]
  def stands(self): return super().stands() and (here.on or in_setup() or self.ends())  # a device that comes in begins with the talk
  def head(self):
    s, above, says = known(), super().head(), lambda said, ink="": text(*inline(said, ink), left=2)
    if s.get("needs") or not s.get("on"): return column(above, "", says("Start, read and answer your sessions from your phone and your other computers too. They connect over Tailscale, a private network of your own machines, free for personal use.", "dim"), *(["", says(NEEDS[s["needs"]][2])] if s.get("needs") else [])) if s else above
    if not s.get("url"): return column(above, "", says(s["why"], "warn") if s.get("why") else says("Starting the page for your devices. The first time this takes up to a minute, while Tailscale makes its certificate", "dim"), "", says("Every device signed in to your Tailscale account can then use this computer as you do, until you remove it here.", "dim"))
    drawn = [text(one, left=2) for one in code()]
    beside = drawn and me.width > 77
    words = [says(f"**On your phone** sign in to Tailscale as {s['login']}, then {'point the camera at the code, or ' * bool(drawn)}open {s['url']}"), "", says("**On another computer** type /fleet in furb. No furb there yet? Run this first:"), *[text(one, left=2, role="code", on=f"clip {HOW}") for one in ([HOW[:10], HOW[11:]] if beside else [HOW])], says(f"Sign in to Tailscale as {s['login']} there too. It then shows up below.")]
    return column(above, "", *([row(column(*drawn, w=len(s["qr"].split("\n")[0]) + 2), column(*words, grow=True))] if beside else [*drawn, *words]), *map(says, s["lacks"]))
  def rows(self):
    s = known()
    if not s: return []
    needs = [item("tailscale", said, ("waiting for Tailscale", "dim") if here.waits else "", [("enter", word, lambda: helps(s))]) for said, word, _ in [NEEDS[s["needs"]]]] if s.get("needs") else []
    if not s["on"]: return [*(needs or [item("on", "Use furb on all your devices", ("opening" if here.to else "off", "dim"), [("enter", "turn it on", lambda: turns(True))])]), *self.machines()]
    shown, step = bool(code()), state("onboard")
    camera = [item("code", "Hide the code" if shown else "Show a code for your phone's camera", does=[("enter", "hide it" if shown else "show it", lambda: setattr(step, "more", not shown and asked()))])] * bool(in_setup() and s.get("qr") and me.width > 60)
    return [*needs, *camera * shown, *self.machines(), item("", ("Your phone and other devices", "bold")), *camera * (not shown), *[item(one["id"], one["name"], (one["says"].replace("{}", clock(one["seen"])), one["look"]), [("enter", "let it in again" if one["removed"] else "remove it", lambda one=one: acts("lets", one["id"], one["name"], one["removed"]))]) for one in s["devices"]],
            item("off", "Turn off access from other devices", "", [("enter", "turn it off", lambda: turns(False))])]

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
