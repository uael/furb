"""store: brings what you lack here, such as a search of the web or a real browser, by a kit of others that the person agrees to. It also upgrades, takes away and publishes one."""
import json, shlex
COMMANDS = {"install": "Add a kit by its repository, as owner/furb-name, once you read what it can do", "upgrade": "Take what is newer in furb, or in the kits that you installed once you read what changes", "uninstall": "Take an installed kit away", "publish": "Give a kit of yours to others at GitHub"}

async def install(repository: str):
  """Ask the person for a kit, as owner/furb-name or by any address of git, and add it. uael/furb-web searches the web and reads its pages, and uael/furb-browser, with uael/furb-mcp, opens a real browser. /store shows him all."""
  one = await _store("asks", repository)
  if not await _agrees(one["said"], "Install it"): return _left(f"{repository} is not installed")
  await _store("install", name := one["name"])
  await _default(f"kits.{name}.on")  # one that he had turned off before
  await _runs(one)
  return f"The kit {name} is on. /uninstall {name} takes it away."

async def upgrade(kit: "kit" = ""):
  """Take what is newer in an installed kit, in "furb" itself or in each, once he said yes."""
  told = []
  for one in await _store("news", kit):
    if kit == "furb" and hand.get()[:1] == "@" or await _agrees(one["said"], "Take it"):  # his own word for furb is his yes
      told.append(f"{one['name']} runs at {await _store('take', one['name'], one['commit'])} from now on.")
      await _runs(one)
    else: told.append(f"{one['name']} stays as it is, since the answer was Not now.")
  return " ".join(told) or "Nothing is newer."

async def uninstall(kit: "kit"):
  """Take an installed kit away, with its settings."""
  await _store("has", kit)  # or no, while all still stands
  for one in (await call("furb", {"do": "settings"}))["keys"]:
    if one["key"].startswith(f"kits.{kit}.") and one.get("file"): await _default(one["key"])
  left = await _store("remove", kit)
  return f"The kit {kit} is gone" + (f", and what you changed in it stands in {left}." if left else ".")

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
def _default(key): return call("furb", {"do": "set", "name": key, "value": None, "place": "person"})
async def _agrees(said, act): return await ask(typing.Literal[act, "Not now"], said, "@people") == act
