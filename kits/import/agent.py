"""import: a person brings in what other programs hold in this project."""
import shlex

async def take_import(id): return await _changes("take", id)
async def undo_import(id): return await _changes("undo", id)

async def import_session(id):
  _person()
  got = json.loads(await bash(shlex.join(["python3", "-B", f"{folder}/talks.py", me.cwd, id])))
  for part in got["parts"]: tell("Claude Code", part)
  start(say, got["last"] or got["title"])

def _person():
  if hand.get()[:1] != "@": raise Refused("Only a person takes what another program holds. Name /import to him")
async def _changes(how, id):
  _person()
  known = {one["key"]: one for one in (await call("furb", {"do": "settings"}))["keys"]}
  got = await call("look", __name__, how, [me.cwd, id, {key: one["value"] for key, one in known.items()}])
  for key, value in got["sets"].items(): await call("furb", {"do": "set", "in": "", "name": key, "value": None if value == known[key]["default"] else value, "place": "private"})
  return got["says"]
