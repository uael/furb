"""remote: /remote, the way in for his phone and his other machines."""
here = types.SimpleNamespace(on=False)
def known(): return look("remote", "stands", every=2) or {}
def does(name, *words): send("look", kit="remote", name=name, words=[*words], then=lambda _, why: why and notice(why, "bad", 20))
def turns(on): does("turns", on, int(settings["port"]))

def code():
  """The code for the camera, where the window has room for it."""
  rows = known().get("code", {}).get("qr", "").split("\n")
  return [*rows, ""] if 1 < len(rows) < me.height - 19 - 2 * len(known()["lacks"]) and me.width > 60 else []

class Remote(Sheet):
  title, empty = "Your devices", "Looking"
  def stands(self): return super().stands() and (here.on or self.ends())  # a device that comes in begins with the talk
  def head(self):
    s, above, says = known(), super().head(), lambda said, ink="": text(*inline(said, ink), left=2)
    if not s.get("on"): return above
    if not s.get("url"): return column(above, "", says(s["why"], "warn") if s.get("why") else says("Opening", "dim"), "", says("Only devices signed in to your Tailscale account can connect, each with a code that shows up here. A connected device can do everything that you can do on this machine, until you disconnect it here.", "dim"))
    said = s["code"]["code"]
    return column(above, "", *[text(one, left=2) for one in code()], says(f"On a device signed in to Tailscale as {s['owner']}, {'point the camera at the code, or ' * bool(code())}open {s['url']} and type **{said[:4]} {said[4:]}**"), *map(says, s["lacks"]))
  def rows(self):
    s = known()
    if not s: return []
    if not s["on"]: return [item("on", "Open your sessions on your phone and your other machines", ("off", "dim"), [("enter", "turn it on", lambda: turns(True))])]
    return [*[item(one["id"], one["name"], (one["says"].replace("{}", clock(one["seen"])), one["look"]), [("enter", "disconnect it", lambda id=one["id"]: does("ends", id))]) for one in s["devices"]],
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
def remote(off: "remote" = ""):
  """Open your sessions from your phone and your other machines"""
  here.on = True
  turns(off != "off")
  show_view("Remote")
completes("remote")(lambda word: [["off", "no device comes in any more"]])
