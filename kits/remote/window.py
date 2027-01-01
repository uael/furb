"""remote: /remote, the way in for his phone and his other machines."""
here = types.SimpleNamespace(on=False, to=None, waits=False)  # waits: for the page of Tailscale, to open it
# All here is of this machine, also while a session of another one is in view.
def asks(name, *words, every): return look("remote", name, *words, every=every, to=lives_here())
def acts(name, *words, then=lambda _, why: why and notice(why, "bad", 20), still=lambda: True):
  """Again when furb ended it after 10 s with no word, as on a busy machine, as long as he still wants it."""
  send("look", lives_here(), lambda got, why: then(got, why) if got or why else still() and acts(name, *words, then=then, still=still), kit="remote", name="does", words=[name, *words])
def port(): return next((int(k["value"]) for k in (given("settings", 20, "") or {"keys": []})["keys"] if k["key"] == "kits.remote.port"), int(settings["port"]))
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

def code():
  """The code for the camera, where the window has room for it."""
  rows = known().get("code", {}).get("qr", "").split("\n")
  return [*rows, ""] if 1 < len(rows) < me.height - 19 - 2 * len(known()["lacks"]) and me.width > 60 else []

NEEDS = {"get": ("Install Tailscale", "get it", "Open what your browser downloads. This page goes on by itself once Tailscale is there."), "open": ("Open Tailscale", "open it", "Tailscale is installed but isn't running."), "sign": ("Connect Tailscale", "connect", "Tailscale is installed but not connected yet. If you need to sign in, the page opens in your browser.")}
def helps(s):
  """The one press that brings Tailscale a step on."""
  if s["needs"] == "get": return do("open", s["get"])
  def told_(_, why):
    if why: here.waits = False; notice(why, "bad", 20)
  here.waits = s["needs"] == "sign"
  s.get("page") or acts("signs", s["needs"], then=told_)

def fleet(): return [m for m in not me.at and asks("fleet", every=20) or [] if not m.get("parted")]  # what another machine has added opens from there alone
def free(m):
  """What a machine does and what it has free, or why it says nothing."""
  if m.get("ssh"): return ("by ssh", "dim")
  if m.get("parted"): return ("removed there", "dim")
  if m["why"]: return (f"away since {clock(m['seen'])}" if "seen" in m else m["why"], "dim" if "seen" in m else "warn")
  works_, free_ = sum(s["does"] in ("works", "waits") for s in m["sessions"]), max(0, round(m["cores"] - m["load"]))
  return (f"{works_} working, " * bool(works_) + (f"{free_} of {m['cores']} cores free" if free_ else "no core free"), "dim")
def machines():
  """Those that /remote joined, then each that he named in /config and that ssh alone reaches."""
  those = None if me.at else asks("fleet", every=20)
  if those is None: return []
  named = [name for name, *_ in show("machines")]
  those = [m for m in those if not m.get("parted") or m["machine"] in named]  # gone ones stay till removed
  return [*those, *[{"machine": name, "ssh": True} for name in named if name not in [m["machine"] for m in those]]]
@draws("machines")
def _(below):
  those = {m["machine"]: m for m in fleet()}
  return [(name, free(m), bool(m["why"])) if (m := those.get(name)) else (name, *more) for name, *more in below()]
def goes_there(name): do("becomes", ["furb", "--at", name])
press("machine", tip="click to open furb there")(goes_there)
def adds(name, on=True):
  """furb itself then links with it: its sessions stand in his list, and his agents work there."""
  def takes(got, why):
    had = next((k["value"] for k in got["keys"] if k["key"] == "machines"), None) if got else []
    notice(why, "bad", 20) if why else send("set", "", lambda _, why: why and notice(why, "bad", 20), name="machines", value=[*(one for one in had or [] if one != name), *[name] * on], place="person")
  send("settings", "", takes)
press("own_machine", tip="click to leave this machine")(lambda _: presses("closes 0") if vars(me).get("lent") else do("becomes", ["furb", "--at", ""]))
@draws("fleet")
def _(below, wide):
  those = machines()
  if not those and not me.at: return below()
  first = min(max([measured([(m["machine"], "")]) for m in those] or [0]), wide // 2) + 4
  return column(text(("Machines", "bold"), on="orders /remote"), *[text(("  back to your own", "accent"), on="own_machine")] * bool(me.at), *[row(text(("  " + m["machine"], ""), cut=True, w=first), text(free(m), cut=True, grow=True), on=f"machine {m['machine']}") for m in those])

class Remote(Sheet):
  title, empty = "Your devices", "Looking"
  def machines(self):
    """Those that he added, and those that he can."""
    those, lacks = machines(), known().get("needs")
    if me.at or lacks and not those: return []
    near = [] if lacks else asks("nears", port(), every=20)
    did = lambda one: lambda _, why: notice(why, "bad", 20) if why else (adds(one["name"]), seen.clear(), setattr(self, "at", f"at {one['name']}"))
    named = [name for name, *_ in show("machines")]
    return [item("", ("Your other computers", "bold")),
      *[item(f"at {m['machine']}", m["machine"], free(m) if m["machine"] in named else ("not added", "dim"), [("enter", "open furb there", lambda m=m: goes_there(m["machine"])) if m["machine"] in named else ("enter", "add it", lambda m=m: adds(m["machine"])), ("ctrl+n", "new session there", lambda m=m: order(f"/new @{m['machine']}")), ("delete", "remove it here", lambda m=m: (adds(m["machine"], False), acts("parts", m["machine"], then=lambda _, why: notice(why, "bad", 20) if why else seen.clear())))]) for m in those],
      *[item(f"near {one['name']}", one["name"], ("not added", "dim"), [("enter", "add it", lambda one=one: acts("joins", one["name"], one["url"], True, then=did(one)))], said="Its sessions then stand in your list, and your agents can start agents there.") if one["url"] else item(f"near {one['name']}", one["name"], ("run /remote in furb on it to connect", "faint")) for one in near or []],
      *[item("", ("Looking in your network" if near is None else "Install furb on another computer and run /remote there", "faint"))] * (not those and not near)]
  def stands(self): return super().stands() and (here.on or getattr(state("onboard"), "step", "") == "devices" or self.ends())  # a device that comes in begins with the talk
  def head(self):
    s, above, says = known(), super().head(), lambda said, ink="": text(*inline(said, ink), left=2)
    if s.get("needs"): return column(above, "", says("Open your sessions on your phone and your other computers too. They connect to this computer over Tailscale, a private network of your own machines, free for personal use.", "dim"), says(NEEDS[s["needs"]][2]))
    if not s.get("on"): return above
    if not s.get("url"): return column(above, "", says(s["why"], "warn") if s.get("why") else says("Waiting for Tailscale to give this computer its address. If it stays so, look whether Tailscale is connected" if "url" in s else "Starting the page for your devices", "dim"), "", says("Only devices signed in to your Tailscale account can connect, a phone with a code that shows up here. A connected device can do everything that you can do on this machine, until you disconnect it here.", "dim"))
    said = s["code"]["code"]
    return column(above, "", *[text(one, left=2) for one in code()], says(f"On a device signed in to Tailscale as {s['owner']}, {'point the camera at the code, or ' * bool(code())}open {s['url']} and type **{said[:4]} {said[4:]}**"), *map(says, s["lacks"]))
  def rows(self):
    s = known()
    if not s: return []
    needs = [item("tailscale", said, ("waiting for Tailscale", "dim") if here.waits else "", [("enter", word, lambda: helps(s))]) for said, word, _ in [NEEDS[s["needs"]]]] if s.get("needs") else []
    if not s["on"]: return [*(needs or [item("on", "Open these sessions on your phone and other computers", ("opening" if here.to else "off", "dim"), [("enter", "turn it on", lambda: turns(True))])]), *self.machines()]
    return [*needs, *[item(one["id"], one["name"], (one["says"].replace("{}", clock(one["seen"])), one["look"]), [("enter", "disconnect it", lambda id=one["id"]: acts("ends", id))]) for one in s["devices"]],
            item("off", "Turn off access from other devices", "", [("enter", "turn it off", lambda: turns(False))]), *self.machines()]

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
def remote(off: "remote" = ""):
  """Open your sessions from your phone and your other machines"""
  here.on = True
  turns(off != "off")
  show_view("Remote")
completes("remote")(lambda word: [["off", "no device comes in any more"]])
