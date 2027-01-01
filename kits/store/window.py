"""store, in the window: in /kits what is new in each installed kit, and the kits at GitHub. /update takes what is newer."""

def asks(name, every, *words): return look("store", name, *words, every=every) or {"got": None, "why": ""}
def gives(code, what, says=""):
  """The same as his command, so its question stands at his input."""
  keys.on = ""
  run(f"await {code}({{what}})", what=what, says=says or f"/{code} {what}")

@draws("kit")
def _(below, list_, name):
  """The row of a kit that he installed or made."""
  one = next((one for one in asks("here", 600)["got"] or [] if one["name"] == name), None)
  if not one: return below()
  if one.get("late"): asks("here", 3)
  if one.get("own"): return "", [("ctrl+g", "publish", lambda: gives("publish", name, f"Publish the kit {name}"))], None
  new, ours = f"{one['newer']} new" if one.get("newer") else "", one["by"] == "official"
  does = [*[("ctrl+g", "update" if ours else "see what is new", lambda: gives("update", name))] * bool(new), ("delete", "uninstall", lambda: list_.asks(f"Uninstall {name}?", lambda _: gives("uninstall", name, f"Uninstall the kit {name}")))]
  return (new or one["by"], "accent" if new else "faint"), does, text((one["from"], "link"), (f"  {one['how']}", "warn" if one.get("why") else "faint"), left=2)

def lacks(): return [one for one in asks("others", 600)["got"] or [] if one["name"] not in me.kits]
completes("official kit")(lambda word: [[one["name"], one["about"]] for one in lacks() if one["official"]])

draws("strangers")(lambda below: [one["name"] for one in asks("here", 600)["got"] or [] if one.get("by", "official") != "official"])

@draws("kits of others")
def _(below, list_, wide):
  others = asks("others", 600)
  why = others["why"]
  def from_(one):
    can = None if one["official"] else asks("about", 3600, one["repository"])
    return column(can and text((can["why"] or can["got"] or "Checking what it can do", "faint"), left=2, cut=True), text((f"https://github.com/{one['repository']}", "link"), (f"  {one['known']}", "faint"), left=2))
  made = [*(below() or [])]
  for ours, head in (True, "Official kits to install"), (False, "Kits by others to install"):
    new = [list_.kit_row(one["repository"], one["title"], one["about"], wide, "faint", "", [("enter", "install", lambda one=one: gives("install", one["as"]))], lambda one=one: from_(one)) for one in lacks() if one["official"] == ours]
    made += [item("", (head, "dim"))] * bool(new) + new
  if why or others["got"] is None: made.append(item("github", (why or "Checking the kits at GitHub", "warn" if why else "faint"), said=why))
  return made

@press("takes")
def _(kit):
  """Its question stands at his input, as that of his command. Who waits for the kit hears `took`, and whether it is on."""
  def came(got, why):
    if why: notice(why, "bad", 30)
    emit("took", kit, " is on" in (got or ""))
  keys.on = ""
  run("await install({kit})", then=came, says=f"Add the kit {kit}", kit=kit)

goes_over = types.SimpleNamespace(until=0, tried="")  # until when a newer furb takes this window along, and which one it tried
def takes(what):
  goes_over.until = me.now + 60  # a quick one ends before any row is drawn
  if me.may == "command": run("await update({what})", what=what, says=f"/update {what}".strip())
def anew(): goes_over.until, goes_over.tried, me.tries = 0, me.newer, ""; do("anew", True)
@command
def update(kit: "kit" = ""):
  """Update furb, your kits and this window. Running work continues"""
  takes(kit)
  if me.newer or me.off or me.bare: anew()
@draws("newer")
def _(below):
  """A release that is newer than this furb. Once he took it here the window goes over with no other press."""
  if comes := any("await update(" in (a.code or "") for a in running()): goes_over.until = me.now + 60
  if me.newer not in ("", goes_over.tried) and me.now < goes_over.until: anew()  # once: each row drawn while the installer runs began one more beside it
  if below() or not settings["looks"] or me.may != "command" or not (out := asks("newest", 3600, me.root)["got"]): return below()
  out = f"furb {out.rpartition('/v')[2]}"
  return shine(f"Installing {out}", "dim") if comes else [(out + " is out  ", "dim"), ("install", "accent", "release")]
press("release", tip="click to install it. Running work continues", acts=True)(lambda _: takes("furb"))

@draws("brings")
def _(below, name):
  """Where a name that is no command leads: to a kit here, else to one at GitHub with that name or command."""
  has = lambda one: re.search(rf"/{re.escape(name)}\b", one["about"])
  kit = next((kit for kit, one in me.kits.items() if kit == name or not one["on"] and has(one)), "")
  one = me.kits.get(kit) or next((one for one in lacks() if one["name"] == name or has(one)), None)
  if name == "changes" and "git" not in me.kits: return ["The kit Git shows each line that changed, for your comments. ", "/install git"]
  if below() or not one: return below()
  off = ", which is off" * bool(kit and not one["on"])
  return [f"/{name} needs the kit {one['title']}{off}. " if has(one) and (off or not kit) else f"{one['title']} is a kit{off or ', and no command'}. ", f"/kits {kit}" if kit else f"/install {one['as']}"]
