"""store, in the window: /store lists the kits at GitHub, and those that he installed."""

def asks(name, every, *words): return look("store", name, *words, every=every) or {"got": None, "why": ""}

class Store(Sheet):
  title, empty, over, hint = "Kit store", "Searching GitHub", True, "Search kits by name or by what they are for"
  def rows(self):
    here, others = asks("here", 600), asks("others", 600)
    mine = here["got"] or []
    if any(one.get("late") for one in mine): asks("here", 3)
    took = {one.get("from", "").removeprefix("https://github.com/") for one in mine}
    new = [one for one in others["got"] or [] if one["repository"] not in took]
    said = others["why"] or ("" if new else "no other kits" if others["got"] is not None else "searching")
    wide = min(30, max((len(one["title"]) for one in new), default=0))
    return [*[item("", [("Installed", "bold"), *[("  " + (here["why"] or "checking"), "warn" if here["why"] else "dim")] * (here["got"] is None)])] * (bool(mine) or here["got"] is None), *map(self.installed, mine), item("", [("On GitHub", "bold"), ("  " + said, "warn" if others["why"] else "dim")]), *(self.other(one, wide) for one in new)]
  def installed(self, one):
    new = many(one["newer"], "new commit") if one.get("newer") else ""
    does = [*[("enter", "see what is new", lambda: self.gives("upgrade", one["name"]))] * bool(new), ("delete", "uninstall", lambda: self.asks(f"Uninstall {one['name']}?", lambda _: self.gives("uninstall", one["name"])))]
    return item(one["name"], [(f"{one['name']:<22}", ""), (f"  {one.get('from', '')}", "dim")], ("checking", "faint") if one.get("late") else (new or one.get("why") or "changed by you" * bool(one.get("changed")) or "up to date", "accent" if new else "warn" if one.get("why") else "faint"), does, [text((f"Version {one['commit']}", "dim"))] if one.get("commit") else [])
  def other(self, one, wide):
    def below():
      can = asks("about", 3600, one["repository"])
      return [text(can["why"] or can["got"] or "Checking what it can do"), text((f"https://github.com/{one['repository']}", "link"))]
    return item(one["repository"], [(f"{one['title']:<{wide}}", ""), (f"  {one['about']}", "dim")], (f"★ {one['stars']}  " * bool(one["stars"]) + one["last"][:10], "faint"), [("enter", "install", lambda: self.gives("install", one["repository"]))], below)
  def gives(self, command_, what):
    """The same as his command, so its question stands at his input."""
    keys.on = ""
    run(f"await {command_}({{what}})", what=what)

goes_over = types.SimpleNamespace(soon=False)
@draws("newer")
def _(below):
  """A release that is newer than this furb. Once he took it here the window goes over with no other press."""
  if me.newer and goes_over.soon: goes_over.soon = False; order("/reload")
  if below() or not settings["looks"] or me.may != "command" or not (out := asks("newest", 3600, me.root)["got"]): return below()
  comes = any("upgrade('furb')" in (a.code or "") for a in running())
  goes_over.soon |= comes
  out = f"furb {out.rpartition('/v')[2]}"
  return shine(f"Installing {out}", "dim") if comes else [(out + " is out  ", "dim"), ("install", "accent", "release")]
@press("release", tip="click to install it. Running work continues", acts=True)
def _(_):
  goes_over.soon = True  # a quick one ends before any row is drawn
  run("await upgrade({what})", what="furb", says="/upgrade furb")

@draws("kits of others")
def _(below):
  """The row of /kits that leads here."""
  others, mine = asks("others", 600), asks("took", 600)["got"]
  return [*(below() or []), ("On GitHub", others["why"] or ("Searching" if others["got"] is None else (f"{many(len(others['got']), 'kit')} that you can install" if others["got"] else "No other kits") + f", and {mine} installed" * bool(mine)), lambda: show_view("Store"))]

@command
def store(name=""):
  """Find kits that others made, and update those that you have"""
  show_view("Store", sought=name)

@draws("brings")
def _(below, name):
  """Which kit at GitHub has this command, by its name or by its own words."""
  one = next((one for one in asks("others", 600)["got"] or [] if one["repository"].endswith(f"/furb-{name}") or re.search(rf"/{re.escape(name)}\b", one["about"])), None)
  return below() or one and [f"/{name} needs the kit {one['title']}. ", f"/install {one['repository']}"]
