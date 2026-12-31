"""remote: /remote, the way in for his phone and his other machines."""
here = types.SimpleNamespace(on=False)
def known(): return look("remote", "stands", every=2) or {}
def does(name, *words): send("look", kit="remote", name=name, words=[*words], then=lambda _, why: why and notice(why, "bad", 20))
def turns(on): does("turns", on, int(settings["port"]))

def code():
  """The code for the camera, where the window has room for it."""
  rows = known().get("code", {}).get("qr", "").split("\n")
  return [*rows, ""] if 1 < len(rows) < me.height - 19 - 2 * len(known()["lacks"]) and me.width > 60 else []

NEEDS = {"get": ("Install Tailscale", "get it", "Open what your browser downloads. This page goes on by itself once Tailscale is there."), "open": ("Open Tailscale", "open it", "It is on this machine and does not run."), "sign": ("Connect Tailscale", "connect", "It is on this machine and not connected yet. When it wants you to sign in, its page opens in your browser.")}
def helps(s):
  """The one press that brings Tailscale a step on."""
  if s["needs"] == "get": return do("open", s["get"])
  send("look", kit="remote", name="signs", words=[], then=lambda page, why: notice(why, "bad", 20) if why else page and do("open", page))

def fleet(): return not me.at and look("remote", "fleet", every=20) or []  # what another machine has added opens from there alone
def free(m):
  """What a machine does and what it has free, or why it says nothing."""
  if m["why"]: return (f"away since {clock(m['seen'])}" if "seen" in m else m["why"], "dim" if "seen" in m else "warn")
  works_, free_ = sum(s["does"] in ("works", "waits") for s in m["sessions"]), max(0, round(m["cores"] - m["load"]))
  return (f"{works_} working, " * bool(works_) + (f"{free_} of {m['cores']} cores free" if free_ else "no core free"), "dim")
def goes_there(name): do("becomes", ["furb", "--at", name])
press("machine", tip="click to open furb there")(goes_there)
def there(name, *words, then=lambda said: seen.clear()):
  """A command of furb on that machine, and then what comes of it here."""
  send("look", kit="remote", name="runs", words=[name, *words], then=lambda said, why: notice(why, "bad", 20) if why else then(said))
press("own_machine", tip="click to leave this machine")(lambda _: presses("closes 0") if vars(me).get("lent") else do("becomes", ["furb", "--at", ""]))
press("begins_there", tip="click to start a session there")(lambda name: there(name, "begin", then=lambda said: do("becomes", ["furb", "--at", name, said.split()[-1].strip("()")])))
@draws("elsewhere")
def _(below): return [*(below() or []), *[m | {"why": free(m)[0] if m["why"] else "", "begins": "" if m["why"] else f"begins_there {m['machine']}", "sessions": [s | {"acts": [("ctrl+e", "archive", lambda m=m, s=s: there(m["machine"], "end", s["id"]))]} for s in m["sessions"]]} for m in fleet()]]
@draws("fleet")
def _(below, wide):
  those = fleet()
  if not those and not me.at: return below()
  first = min(max([measured([(m["machine"], "")]) for m in those] or [0]), wide // 2) + 4
  return column(text(("Machines", "bold"), on="orders /remote"), *[text(("  back to your own", "accent"), on="own_machine")] * bool(me.at), *[row(text(("  " + m["machine"], ""), cut=True, w=first), text(free(m), cut=True, grow=True), on=f"machine {m['machine']}") for m in those])

class Remote(Sheet):
  title, empty = "Your devices", "Looking"
  def machines(self):
    """The computers of his network: those that he added, and those that he can."""
    those, near = fleet(), look("remote", "nears", int(settings["port"]), every=20)
    did = lambda one: lambda _, why: notice(why, "bad", 20) if why else (seen.clear(), setattr(self, "at", f"at {one['name']}"))
    def joins(one):
      def types(said):
        if len(re.sub(r"\W", "", said)) != 8: raise ValueError("the code has 8 letters")
        send("look", kit="remote", name="joins", words=[one["name"], one["url"], said], then=did(one))
      self.asks(f"The code that /remote shows on {one['name']}", types, text="")
    return [item("", ("Your other computers", "bold")),
      *[item(f"at {m['machine']}", m["machine"], free(m), [("enter", "open furb there", lambda m=m: goes_there(m["machine"])), ("delete", "remove it here", lambda m=m: does("parts", m["machine"]))]) for m in those],
      *[item(f"near {one['name']}", one["name"], ("not added", "dim"), [("enter", "add it", lambda one=one: joins(one))], said="Its sessions then stand in your list, and you open and begin them from here.") if one["url"] else item(f"near {one['name']}", one["name"], ("type /remote there first", "faint")) for one in near or []],
      *[item("", ("Looking in your network" if near is None else "Install furb on another computer of your Tailscale network and type /remote there", "faint"))] * (not those and not near)]
  def stands(self): return super().stands() and (here.on or getattr(state("onboard"), "step", "") == "devices" or self.ends())  # a device that comes in begins with the talk
  def head(self):
    s, above, says = known(), super().head(), lambda said, ink="": text(*inline(said, ink), left=2)
    if s.get("needs"): return column(above, "", says("Open your sessions on your phone and your other computers too. They reach this one over Tailscale, a private network of your own machines, free for personal use.", "dim"), says(NEEDS[s["needs"]][2]))
    if not s.get("on"): return above
    if not s.get("url"): return column(above, "", says(s["why"], "warn") if s.get("why") else says("Opening", "dim"), "", says("Only devices signed in to your Tailscale account can connect, each with a code that shows up here. A connected device can do everything that you can do on this machine, until you disconnect it here.", "dim"))
    said = s["code"]["code"]
    return column(above, "", *[text(one, left=2) for one in code()], says(f"On a device signed in to Tailscale as {s['owner']}, {'point the camera at the code, or ' * bool(code())}open {s['url']} and type **{said[:4]} {said[4:]}**"), *map(says, s["lacks"]))
  def rows(self):
    s = known()
    if not s: return []
    needs = [item("tailscale", said, "", [("enter", word, lambda: helps(s))]) for said, word, _ in [NEEDS[s["needs"]]]] if s.get("needs") else []
    if not s["on"]: return needs or [item("on", "Let your other devices in", ("off", "dim"), [("enter", "turn it on", lambda: turns(True))]), *self.machines()]
    return [*needs, *[item(one["id"], one["name"], (one["says"].replace("{}", clock(one["seen"])), one["look"]), [("enter", "disconnect it", lambda id=one["id"]: does("ends", id))]) for one in s["devices"]],
            item("off", "Turn off access from other devices", "", [("enter", "turn it off", lambda: turns(False))]), *self.machines() * (not s.get("needs"))]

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
