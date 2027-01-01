"""store: brings what you lack, such as a search of the web or a real browser, by a kit that the person agrees to. It also updates, removes and publishes one."""
import json, shlex
COMMANDS = {"install": "Install a kit: an official one by its name, or owner/furb-name, of which you first see what it can do"}

async def install(kit: "official kit"):
  """Ask the person for a kit and add it: an official one by its name, any other as owner/furb-name or by an address of git. "web" searches the web and reads its pages, and "browser", with "mcp", opens a real browser. /kits shows him all."""
  one = await _store("asks", kit)
  try:
    if not _free(one) and not (one.get("free") and _picked(kit)) and not await _agrees(one["said"] + "\n\nIf you install it, it works in all your sessions, and /kits turns it off or uninstalls it. If you don't, nothing changes.", "Install it"): return _left(f"{kit} is not installed")
    await _store("install", one["at"])
  finally: _store("drop", one["at"])  # nobody waits for it
  shared = await _clears(one["name"], "on")  # one that he had turned off before
  await _runs(one)
  return f"The kit {one['name']} is on. /kits turns it off or uninstalls it.{shared}"

async def update(kit: "kit" = ""):
  """Take what is newer in an installed kit, in "furb" itself or in each, once he said yes."""
  told, asked, failed = [], [], []
  async def takes(one):
    on = one.get("at") in kits
    try: told.append(f"{one['name']} is updated to {await _store('take', one.get('at', 'furb'), one['commit'])}.")
    except Refused as why: return failed.append(f"{one['name']} is not updated: {str(why).removeprefix('furb: ').rstrip('.')}.")
    if on: await _runs(one)
  for one in await _store("news", kit):
    if "why" in one: told.append(f"{one['name']} could not be checked: {one['why'].rstrip('.')}.")
    elif _free(one): await takes(one)
    elif kit == "furb" and not one.get("free"): told.append(f"{one['name']} has an update by its maker: type /update {one['name']} in furb to read it first.")
    else: asked.append(one)
  if asked and await _agrees("\n\n".join(one["said"] for one in asked), "Update all" if asked[1:] else "Update it"):
    for one in asked: await takes(one)
  elif asked: told.append(f"Nothing changed in {', '.join(one['name'] for one in asked)}, since the answer was Not now.")
  if failed: raise Refused(" ".join(told + failed))
  return " ".join(told) or "Everything is up to date."

async def uninstall(kit: "kit"):
  """Take an installed kit away, with its settings."""
  await _store("has", kit)  # or no, while all still stands
  shared = await _clears(kit)
  left = await _store("remove", kit)
  return f"The kit {kit} is uninstalled." + f" Your changes to it are in {left}." * (left is not None) + shared

async def publish(kit: "kit"):
  """Give a kit of the person to others, as a public repository of his, once he said yes."""
  try: one = await _store("goes", kit)
  except Refused as why: return await ask(str, f"The person wants to give his kit {kit} to everyone at GitHub, from $FURB_HOME/kits/{kit}. {why}\nMend that, with him where the choice is his, as kits/README.md of furb shows. Read each file for what no form finds, such as the name of a customer. Then `await publish({kit!r})` asks him: answer with what it gives.", me.name)
  if not await _agrees(one["said"], "Publish it"): return _left(f"{kit} is not published")
  return (await _store("goes", kit, one["tree"]))["said"]

def _store(*words):
  def made(_, text, code=0):
    if code: raise Refused(text.strip())
    return json.loads(text)
  return call("bash", shlex.join(filter(None, words)), "", 1800, me.cwd, None, [folder + "/store.py"], made=made)

def _free(one): return one.get("free") and hand.get()[:1] == "@"  # his own word for furb or an official kit is his yes
def _picked(name):
  """Whether his choice on a card named this kit as one, since "Git" alone can answer another question."""
  form = rf"(/install |\bkit |uael/furb-){re.escape(name.rpartition('/furb-')[2])}(?![\w-])"
  return any(who == "questions" and re.search(form, said.rpartition("”: ")[2]) for who, said in history)
def _left(said):
  said += ", since the answer was Not now."
  if hand.get()[:1] == "@": return said  # to him his choice is no fault
  raise Refused(said)

async def _runs(one):
  if one["verbs"]: await kit(one["name"])  # or he hears why it cannot run
async def _clears(name, what=""):
  """Take the settings of a kit whose keys begin so out of each file, and say it when the one of the project was among them."""
  shared = False
  for _ in range(4):  # as many files can say one, and each look names the nearest alone
    its = (await call("furb", {"do": "settings"}))["keys"]
    if any(one["key"] == f"kits.{name}.from" and one.get("file") for one in its): break  # another kit bears the name, and they are its own
    for one in its:
      if not one["key"].startswith(f"kits.{name}.{what}") or not one.get("file"): continue
      place = next((place for form, place in ((r"/\.furb", "project"), (r"/projects/[0-9a-f]{12}", "private"), (r"/sessions/[0-9a-f]{16}", "session")) if re.search(form + r"/furb\.toml$", one["file"][0])), "person")
      shared |= place == "project"
      await call("furb", {"do": "set", "name": one["key"], "value": None, "place": place})
  return " Its lines in .furb/furb.toml are gone, which others in this project may share." * shared
async def _agrees(said, act): return await ask(typing.Literal[act, "Not now"], said, "@people") == act
