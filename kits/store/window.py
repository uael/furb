"""store, in the window: in /kits what is new in each kit that he installed, and the kits at GitHub. /update takes what is newer."""

def asks(name, every, *words): return look("store", name, *words, every=every) or {"got": None, "why": ""}
def gives(code, what, says):
  """The same as his command, so its question stands at his input."""
  keys.on = ""
  run(f"await {code}({{what}})", what=what, says=says)

@draws("kit")
def _(below, list_, name):
  """What a row of /kits says and offers of a kit that he installed or made."""
  one = next((one for one in asks("here", 600)["got"] or [] if one["name"] == name), None)
  if not one: return below()
  if one.get("late"): asks("here", 3)
  if one.get("own"): return "", [("ctrl+g", "publish", lambda: gives("publish", name, f"Publish the kit {name}"))], None
  new = f"{one['newer']} new" if one.get("newer") else ""
  does = [*[("ctrl+g", "see what is new", lambda: gives("update", name, f"/update {name}"))] * bool(new), ("delete", "uninstall", lambda: list_.asks(f"Uninstall {name}?", lambda _: gives("uninstall", name, f"Uninstall the kit {name}")))]
  how = "checking" if one.get("late") else one.get("why") or f"version {one['commit']}" + ", changed by you" * one["changed"]
  return (new, "accent"), does, text((one["from"].removeprefix("https://"), "link") if one.get("from") else "", (f"  {how}", "warn" if one.get("why") else "faint"), left=2, cut=True)

@draws("kits of others")
def _(below, list_, wide):
  others = asks("others", 600)
  def from_(one):
    can = asks("about", 3600, one["repository"])
    return column(text((can["why"] or can["got"] or "Checking what it can do", "faint"), left=2, cut=True), text((f"github.com/{one['repository']}", "link"), (f"  ★ {one['stars']}" * bool(one["stars"]) + f"  {one['last'][:10]}", "faint"), left=2, cut=True))
  new = [list_.kit_row(one["repository"], one["title"], one["about"], wide, "faint", "", [("enter", "install", lambda one=one: gives("install", one["repository"], f"/install {one['repository']}"))], lambda one=one: from_(one)) for one in others["got"] or [] if one["repository"].rpartition("/furb-")[2] not in me.kits]
  if others["why"] or others["got"] is None: new = [item("github", (others["why"] or "Checking which kits others made", "warn" if others["why"] else "faint"), said=others["why"])]
  return [*(below() or []), *[item("", ("On GitHub", "dim"))] * bool(new), *new]

goes_over = types.SimpleNamespace(until=0)  # until when a newer furb takes this window along
def takes(what):
  goes_over.until = me.now + 60  # a quick one ends before any row is drawn
  if me.may == "command": run("await update({what})", what=what, says=f"/update {what}".strip())
def anew(): goes_over.until, me.tries = 0, ""; do("anew", True)
@command
def update(kit: "kit" = ""):
  """Update furb, your kits and this window. What's running goes on"""
  takes(kit)
  if me.newer or me.off or me.bare: anew()
@draws("newer")
def _(below):
  """A release that is newer than this furb. Once he took it here the window goes over with no other press."""
  if comes := any("await update(" in (a.code or "") for a in running()): goes_over.until = me.now + 60
  if me.newer and me.now < goes_over.until: anew()
  if below() or not settings["looks"] or me.may != "command" or not (out := asks("newest", 3600, me.root)["got"]): return below()
  out = f"furb {out.rpartition('/v')[2]}"
  return shine(f"Installing {out}", "dim") if comes else [(out + " is out  ", "dim"), ("install", "accent", "release")]
press("release", tip="click to install it. Running work continues", acts=True)(lambda _: takes("furb"))

@draws("brings")
def _(below, name):
  """Where a name that is no command leads: to a kit that is here, else to one at GitHub with that name or command."""
  has = lambda one: re.search(rf"/{re.escape(name)}\b", one["about"])
  kit = next((kit for kit, one in me.kits.items() if kit == name or not one["on"] and has(one)), "")
  one = me.kits.get(kit) or next((one for one in asks("others", 600)["got"] or [] if (at := one["repository"].rpartition("/furb-")[2]) not in me.kits and (at == name or has(one))), None)
  if below() or not one: return below()
  off = ", which is off" * bool(kit and not one["on"])
  return [f"/{name} needs the kit {one['title']}{off}. " if has(one) and (off or not kit) else f"{one['title']} is a kit{off or ', and no command'}. ", f"/kits {kit}" if kit else f"/install {one['repository']}"]
