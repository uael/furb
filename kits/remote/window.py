"""remote: /remote, by which his phone and his computers reach each other."""
here = types.SimpleNamespace(on=False, to=None, waits=False)  # waits: for the page of Tailscale, to open it
# All here is of this machine, also while a session of another one is in view.
def asks(name, *words, every): return look("remote", name, *words, every=every, to=lives_here())
def acts(name, *words, then=lambda _, why: why and notice(why, "bad", 20), still=lambda: True):
  """Again when it had no end in time, as on a busy machine, as long as he wants it."""
  send("look", lives_here(), lambda got, why: still() and acts(name, *words, then=then, still=still) if "had no end" in why else then(got, why), kit="remote", name="does", words=[name, *words])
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
  rows = known().get("qr", "").split("\n")
  return [*rows, ""] if 1 < len(rows) < me.height - 21 - 2 * len(known()["lacks"]) and me.width > 60 else []

NEEDS = {"get": ("Install Tailscale", "get it", "Open what your browser downloads. This page goes on by itself once Tailscale is there."), "open": ("Open Tailscale", "open it", "Tailscale is installed but isn't running."), "sign": ("Connect Tailscale", "connect", "Tailscale is installed but not connected yet. If you need to sign in, the page opens in your browser."),
  "https": ("Turn on HTTPS in Tailscale", "open the page", "Press Enable HTTPS at the end of the page that opens. You do this once for all your devices, and this page goes on by itself."), "shields": ("Let your devices in", "let them in", "Tailscale blocks incoming connections on this computer."), "wall": ("Open your firewall settings", "open them", "The firewall of this Mac blocks incoming connections. Press Options there, turn off Block all incoming connections and allow python3.")}
def helps(s):
  """The one press that brings Tailscale a step on."""
  if s.get("page"): return do("open", s["page"])
  def told_(_, why):
    if why: here.waits = False; notice(why, "bad", 20)
  here.waits = s["needs"] == "sign"
  acts("signs", s["needs"], then=told_)

def fleet(): return [] if me.at else [m for m in asks("fleet", every=20) or [] if m["known"] and not m["removed"]]  # what another machine has added opens from there alone
def free(m):
  """What a machine does and what it has free, or why it says nothing."""
  if m.get("ssh"): return ("by ssh", "dim")
  if m["why"]: return (f"asleep since {clock(m['seen'])}" if "seen" in m else m["why"], "dim" if m["why"] == "asleep" else "warn")
  works_, free_ = sum(s["does"] in ("works", "waits") for s in m["sessions"]), max(0, round(m["cores"] - m["load"]))
  return (f"{works_} working, " * bool(works_) + (f"{free_} of {m['cores']} cores free" if free_ else "no core free"), "dim")
def machines():
  """Those that found each other, then each that he named in /config and that ssh alone reaches."""
  those = fleet()
  return [] if me.at or asks("fleet", every=20) is None else [*those, *[{"machine": name, "ssh": True} for name in [name for name, *_ in show("machines")] if name not in [m["machine"] for m in those]]]
@draws("machines")
def _(below):
  those = {m["machine"]: m for m in fleet()}
  return [(name, free(m), bool(m["why"])) if (m := those.get(name)) else (name, *more) for name, *more in below()]
def goes_there(name): do("becomes", ["furb", "--at", name])
press("machine", tip="click to open furb there")(goes_there)
def unnames(name):
  def takes(got, why):
    had = next((k["value"] for k in got["keys"] if k["key"] == "machines"), None) or [] if got else []
    if why: notice(why, "bad", 20)
    elif name in had: send("set", "", lambda _, why: why and notice(why, "bad", 20), name="machines", value=[one for one in had if one != name], place="person")
  send("settings", "", takes)
press("own_machine", tip="click to leave this machine")(lambda _: presses("closes 0") if vars(me).get("lent") else do("becomes", ["furb", "--at", ""]))
@draws("fleet")
def _(below, wide):
  those = machines()
  if not those and not me.at: return below()
  first = min(max((measured(m["machine"]) for m in those), default=0), wide // 2) + 4 + len(me.gap)
  return column(text(("Machines", "bold"), on="orders /remote"), *[text((f"  {me.gap}back to your own", "accent"), on="own_machine")] * bool(me.at), *[row(text(f"  {me.gap}{m['machine']}", cut=True, w=first), text(free(m), cut=True, grow=True), on=f"machine {m['machine']}") for m in those])

class Remote(Sheet):
  title, empty = "Your devices", "Looking"
  def machines(self):
    """His computers: those that found each other, and why each other one did not."""
    those, all_ = machines(), None if me.at else asks("fleet", every=20)
    if me.at or not known().get("on") and not those: return []
    lets = lambda m, on: acts("lets", m["id"], m["machine"], on, then=lambda _, why: notice(why, "bad", 20) if why else [had.update(at=-99) for had in seen.values()])  # what was asked before it is asked again, and its rows stay until then
    gone = lambda m: (unnames(m["machine"]), m.get("ssh") or lets(m, False))
    others = [m for m in all_ or [] if m["machine"] not in [one["machine"] for one in those] and (m["known"] or m["removed"] or m["why"][:12] not in ("asleep", "Fleet is off"))]  # where no furb ever was, as on the other system of a PC, says nothing
    return [item("", ("Your computers", "bold")),
      *[item(f"at {m['machine']}", m["machine"], free(m), [("enter", "open furb there", lambda m=m: goes_there(m["machine"])), ("ctrl+n", "new session there", lambda m=m: order(f"/new @{m['machine']}")), ("delete", "remove it", lambda m=m: gone(m))]) for m in those],
      *[item(f"near {m['machine']}", m["machine"], ("removed", "dim"), [("enter", "let it in again", lambda m=m: lets(m, True))]) if m["removed"] else item(f"near {m['machine']}", m["machine"], free(m)) for m in others],
      *[item("", ("Looking in your network" if all_ is None or not known().get("url") else "Install furb on another computer and type /remote there. Each then finds the other", "faint"))] * (not those and not others)]
  def stands(self): return super().stands() and (here.on or getattr(state("onboard"), "step", "") == "devices" or self.ends())  # a device that comes in begins with the talk
  def head(self):
    s, above, says = known(), super().head(), lambda said, ink="": text(*inline(said, ink), left=2)
    if s.get("needs"): return column(above, "", says("Open your sessions on your phone and your other computers too. They connect to this computer over Tailscale, a private network of your own machines, free for personal use.", "dim"), says(NEEDS[s["needs"]][2]))
    if not s.get("on"): return above
    if not s.get("url"): return column(above, "", says(s["why"], "warn") if s.get("why") else says("Starting the page for your devices. The first time this takes up to a minute, while Tailscale makes its certificate", "dim"), "", says("Every device signed in to your Tailscale account can then use this computer as you do, until you remove it here.", "dim"))
    return column(above, "", *[text(one, left=2) for one in code()], says(f"**On your phone**, signed in to Tailscale as {s['login']}, {'point the camera at the code, or ' * bool(code())}open {s['url']}"), says("**On another computer** open furb and type /remote. Both then find each other."), *map(says, s["lacks"]))
  def rows(self):
    s = known()
    if not s: return []
    needs = [item("tailscale", said, ("waiting for Tailscale", "dim") if here.waits else "", [("enter", word, lambda: helps(s))]) for said, word, _ in [NEEDS[s["needs"]]]] if s.get("needs") else []
    if not s["on"]: return [*(needs or [item("on", "Use furb on all your devices", ("opening" if here.to else "off", "dim"), [("enter", "turn it on", lambda: turns(True))])]), *self.machines()]
    return [*needs, *[item(one["id"], one["name"], (one["says"].replace("{}", clock(one["seen"])), one["look"]), [("enter", "let it in again" if one["removed"] else "remove it", lambda one=one: acts("lets", one["id"], one["name"], one["removed"]))]) for one in s["devices"]],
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
  """Use furb on all your devices: your phone and your computers find each other"""
  here.on = True
  turns(off != "off")
  show_view("Remote")
completes("remote")(lambda word: [["off", "no device comes in any more"]])
