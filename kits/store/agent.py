"""store: brings what you lack here, such as a search of the web or a real browser, by a kit of others that the person agrees to. It also upgrades, takes away and publishes one."""
import json, shlex
COMMANDS = {"install": "Add a kit by its repository, as owner/furb-name, once you read what it can do", "upgrade": "Take what is newer in furb, or in the kits that you installed once you read what changes", "uninstall": "Take an installed kit away", "publish": "Give a kit of yours to others at GitHub"}

async def install(repository: str):
  """Ask the person for a kit, as owner/furb-name or by any address of git, and add it. uael/furb-web searches the web and reads its pages, and uael/furb-browser, with uael/furb-mcp, opens a real browser. /store shows him all."""
  one = await _store("asks", repository)
  if not await _agrees(one["said"], "Install it"):
    await _store("drop", one["name"])
    return _left(f"{repository} is not installed")
  await _store("install", name := one["name"])
  await _clears(f"kits.{name}.on")  # one that he had turned off before
  await _runs(one)
  return f"The kit {name} is on. /uninstall {name} takes it away."

async def upgrade(kit: "kit" = ""):
  """Take what is newer in an installed kit, in "furb" itself or in each, once he said yes."""
  told = []
  for one in await _store("news", kit):
    if "why" in one: told.append(f"{one['name']} could not be checked: {one['why'].rstrip('.')}.")
    elif kit == "furb" and hand.get()[:1] == "@" or await _agrees(one["said"], "Take it"):  # his own word for furb is his yes
      told.append(f"{one['name']} runs at {await _store('take', one['name'], one['commit'])} from now on.")
      await _runs(one)
    else: told.append(f"{one['name']} stays as it is, since the answer was Not now.")
  return " ".join(told) or "Nothing is newer."

async def uninstall(kit: "kit"):
  """Take an installed kit away, with its settings."""
  await _store("has", kit)  # or no, while all still stands
  shared = await _clears(f"kits.{kit}.")
  left = await _store("remove", kit)
  return f"The kit {kit} is gone" + (f", and what you changed in it stands in {left}." if left else ".") + " So are its lines in .furb/furb.toml, which others of this project may share." * shared

async def publish(kit: "kit"):
  """Give a kit of the person to others, as a public repository of his, once he said yes."""
  try: one = await _store("goes", kit)
  except Refused as why: return await ask(str, f"The person wants to give his kit {kit}, in $FURB_HOME/kits/{kit}, to everyone at GitHub. {why}\nMend that, with him where the choice is his, as kits/README.md of furb shows. Read each file for what no form finds, such as the name of a customer. Then `await publish({kit!r})` asks him: answer with what it gives.", me.name)
  if not await _agrees(one["said"], "Publish it"): return _left(f"{kit} stays here")
  return (await _store("goes", kit, one["tree"]))["said"]

def _store(*words):
  def made(_, text, code=0):
    if code: raise Refused(text.strip())
    return json.loads(text)
  return call("bash", f"python3 -B {shlex.quote(folder + '/store.py')} {shlex.join(filter(None, words))}", "", 1800, me.cwd, None, made=made)

def _left(said):
  said += ", since the answer was Not now."
  if hand.get()[:1] == "@": return said  # to him his choice is no fault
  raise Refused(said)

async def _runs(one):
  if one["verbs"]: await kit(one["name"])  # or he hears why it cannot run
async def _clears(keys):
  """Take the settings whose keys begin so out of each file, and say whether the one of the project was among them."""
  shared = False
  for _ in range(4):  # as many files can say one, and each look names the nearest alone
    for one in (await call("furb", {"do": "settings"}))["keys"]:
      if not one["key"].startswith(keys) or not one.get("file"): continue
      place = next((place for form, place in ((r"/\.furb", "project"), (r"/projects/[0-9a-f]{12}", "private"), (r"/sessions/[0-9a-f]{16}", "session")) if re.search(form + r"/furb\.toml$", one["file"][0])), "person")
      shared |= place == "project"
      await call("furb", {"do": "set", "name": one["key"], "value": None, "place": place})
  return shared
async def _agrees(said, act): return await ask(typing.Literal[act, "Not now"], said, "@people") == act
