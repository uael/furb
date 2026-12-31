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
  keys = (await call("furb", {"do": "settings"}))["keys"]
  own = [one["key"] for one in keys if re.search(r"/projects/[0-9a-f]{12}/furb\.toml$", (one.get("file") or [""])[0])]
  got = await call("look", __name__, how, [me.cwd, id, {one["key"]: one["value"] for one in keys}, own])
  async def puts(value): return await call("furb", {"do": "set", "in": "", "name": key, "value": value, "place": "private"})
  for key, value in got["sets"].items():
    rest = (await puts(None))["value"]  # this file says only what the others do not, and a table is joined from all
    if isinstance(value, dict): value = {name: one for name, one in value.items() if rest.get(name) != one} or None
    if value not in (None, rest): await puts(value)
  return got["says"]
