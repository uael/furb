"""import: a person brings in what other programs hold in this project."""
import shlex

async def propose_import(title, why, files={}, sets={}):
  # With no docstring no agent reads it at its start: the skill import-project says how it is called
  known, _ = await _held()
  if lost := [name for name in sets if name not in known]: raise Refused(f"no setting is named {lost[0]}")
  await call("look", __name__, "propose", [title, why, files, sets])

async def take_import(id): return await _changes("take", id)
async def undo_import(id): return await _changes("undo", id)

async def import_session(id):
  _person()
  got = json.loads(await bash(shlex.join(["python3", "-B", f"{folder}/talks.py", me.cwd, id])))
  for part in got["parts"]: tell("Claude Code", part)
  start(say, got["last"] or got["title"])

def _person():
  if hand.get()[:1] != "@": raise Refused("Only a person takes what another program holds. Name /import to him")
async def _held():
  """Each setting, and whether something of the project waits for his yes."""
  now = await call("furb", {"do": "settings"})
  return {one["key"]: one for one in now["keys"]}, "until you say yes" in str(now["wrong"])
async def _changes(how, id):
  _person()
  known, waits = await _held()
  got = await call("look", __name__, how, [me.cwd, id, {key: one["value"] for key, one in known.items()}])
  for key, value in got["sets"].items(): await call("furb", {"do": "set", "in": "", "name": key, "value": None if value == known[key]["default"] else value, "place": "private"})
  if got["writes"] and not waits: await call("furb", {"do": "set", "in": "", "name": "trust", "value": True, "place": "project"})  # he saw all that is new there
  return got["says"]
