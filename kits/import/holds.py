"""What other programs hold in a project that furb does not read by itself, as proposals which a person takes and takes back."""
import difflib, glob, json, os, re

RULES = "GEMINI.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md"
SERVERS = {".cursor/mcp.json": "mcpServers", ".gemini/settings.json": "mcpServers", ".vscode/mcp.json": "servers", "opencode.json": "mcp"}
JUDGED = {"agent": ".claude/agents/*.md", "rule for some files": ".cursor/rules/*.mdc", "instruction for some files": ".github/instructions/*.md", "prompt": ".github/prompts/*.md"}

def _text(path):
  try:
    with open(path, encoding="utf-8", errors="replace") as file: return file.read()
  except OSError: return None
def _writes(path, text):
  os.makedirs(os.path.dirname(path), exist_ok=True)
  with open(path, "w", encoding="utf-8") as file: file.write(text)
def _json(path):
  """JSON as an editor takes it, with comments and a comma at the end."""
  text = re.sub(r'("(?:\\.|[^"\\])*")|//.*|/\*[\s\S]*?\*/', lambda m: m[1] or "", _text(path) or "")
  try: got = json.loads(re.sub(r",(\s*[}\]])", r"\1", text))
  except ValueError: got = {}
  return got if isinstance(got, dict) else {}

def _record(): return os.path.join(os.environ["FURB_PROJECT"], "import.json")
def _kept(): return {"asked": {}, "taken": {}, **_json(_record())}
def _keeps(kept):
  os.umask(0o077)  # a server can hold a key
  _writes(_record() + ".new", json.dumps(kept))
  os.replace(_record() + ".new", _record())

def _server(one):
  """A server in the words of .mcp.json."""
  command, *args = one["command"] if isinstance(one.get("command"), list) else [one.get("command")]
  made = {"command": command, "args": args or one.get("args"), "env": one.get("env") or one.get("environment"), "url": one.get("url") or one.get("httpUrl"), "headers": one.get("headers")}
  return json.loads(re.sub(r"\$?\{env:(\w+)\}", r"${\1}", json.dumps({key: value for key, value in made.items() if value})))

def _shows(folder, one):
  """What it changes, line by line. A value that can be a key is not shown."""
  lines = []
  for path, text in one["files"].items(): lines += [line.rstrip("\n") for line in difflib.unified_diff((_text(os.path.join(folder, path)) or "").splitlines(True), text.splitlines(True), path, path)][1:]
  for name, value in one["sets"].items():
    if isinstance(value, dict): lines += ["+ %s: %s%s" % (key, re.sub(r"[\w-]{24,}", "…", " ".join([one.get("url") or one.get("command") or "", *one.get("args", [])])), " with " + ", ".join(secret) if (secret := [*one.get("env", {}), *one.get("headers", {})]) else "") for key, one in value.items()]
    else: lines += ["+ %s: %s" % (name, each) for each in (value if isinstance(value, list) else [json.dumps(value)])]
  return lines

def found(folder, held):
  """Each proposal, what was taken, and in words what only an agent can judge. held has the settings as they are."""
  kept, all_, at = _kept(), {}, lambda path: os.path.join(folder, path)
  known = {_text(at(name)) for name in held["kits.memory.files"]} | {None}
  scoped = [os.path.relpath(path, folder) for path in sorted(glob.glob(at(".cursor/rules/*.mdc")))]
  always = [path for path in scoped if re.search(r"(?m)^alwaysApply:\s*true", _text(at(path)) or "")]
  if rules := [path for path in [*RULES, *always] if _text(at(path)) not in known]:
    all_["rules"] = {"title": "Rules in " + ", ".join(rules), "why": "Agents then read them like AGENTS.md. The files stay as they are.", "files": {}, "sets": {"kits.memory.files": rules}}
  for path, key in SERVERS.items() if "kits.mcp.servers" in held else ():
    servers = _json(at(path)).get(key)
    new = {name: _server(one) for name, one in (servers if isinstance(servers, dict) else {}).items() if isinstance(one, dict) and name not in held["kits.mcp.servers"]}
    if new: all_[path] = {"title": "MCP servers in " + path, "why": "The agents of this project can then use their tools. They go into your own settings, which no commit holds.", "files": {}, "sets": {"kits.mcp.servers": new, "kits.mcp.on": True}}
  lacks = [path for path, key in {".mcp.json": "mcpServers", **SERVERS}.items() if "kits.mcp.servers" not in held and _json(at(path)).get(key)]
  claude = [_json(at(".claude/" + name)) for name in ("settings.json", "settings.local.json")]
  many = {what: sum(len(one) for each in claude if isinstance(each.get(what + "s"), dict) for one in each[what + "s"].values() if isinstance(one, list)) for what in ("hook", "permission")}
  many.update({what: len(glob.glob(at(path))) for what, path in JUDGED.items()})
  many["rule for some files"] -= len(always)
  those = [{**one, "id": id, "taken": taken, "shows": _shows(folder, one)} for some, taken in ((kept["taken"], True), ({**all_, **kept["asked"]}, False)) for id, one in some.items() if taken or id not in kept["taken"]]
  return {"those": those, "servers": ", ".join(lacks), "judge": ", ".join("%d %s%s" % (n, what, "s" * (n > 1)) for what, n in many.items() if n)}

def _in_furb(one): return any(path.startswith(".furb/") for path in one["files"])
def propose(title, why, files, sets):
  if wrong := [path for path in files if not re.match(r"(\.furb/kits|\.agents/skills)/\w", path) or ".." in path.split("/")]: raise ValueError("%s: an import writes only below .furb/kits/ and .agents/skills/" % wrong[0])
  kept = _kept()
  kept["asked"][title] = {"title": title, "why": why, "files": files, "sets": sets}
  _keeps(kept)

def take(folder, id, held):
  """Write the files of a proposal, and give the settings as they shall be. What stood there is kept before."""
  one, kept = next((one for one in found(folder, held)["those"] if one["id"] == id and not one["taken"]), None), _kept()
  if not one: raise ValueError("nothing to take is named %s" % id)
  kept["taken"][id] = {**one, "before": {path: _text(os.path.join(folder, path)) for path in one["files"]}, "had": {name: held[name] for name in one["sets"]}}
  _keeps(kept)
  for path, text in one["files"].items(): _writes(os.path.join(folder, path), text)
  sets = {name: {**held[name], **new} if isinstance(new, dict) else [*held[name], *[each for each in new if each not in held[name]]] if isinstance(new, list) else new for name, new in one["sets"].items()}
  return {"sets": sets, "writes": _in_furb(one), "says": one["title"] + ": imported"}

def undo(folder, id, held):
  """Take an import back. What somebody changed since stays."""
  kept, stays, sets = _kept(), [], {}
  if id not in kept["taken"]: raise ValueError("nothing that was taken is named %s" % id)
  one = kept["taken"].pop(id)
  for path, text in one["files"].items():
    at, before = os.path.join(folder, path), one["before"][path]
    if _text(at) != text: stays.append(path)
    elif before is not None: _writes(at, before)
    else:
      os.remove(at)
      if not os.listdir(os.path.dirname(at)): os.removedirs(os.path.dirname(at))
  for name, new in one["sets"].items():
    if name not in held: continue  # its kit is gone, with its settings
    now, had = held[name], one["had"][name]
    if isinstance(new, dict): sets[name] = {key: value for key, value in now.items() if value != new.get(key)}
    elif isinstance(new, list): sets[name] = [each for each in now if each not in new or each in had]
    elif now == new and not any(name in other["sets"] for other in kept["taken"].values()): sets[name] = had
  _keeps(kept)
  return {"sets": sets, "writes": _in_furb(one), "says": one["title"] + ": undone" + ". Changed since, so it stays: %s" % ", ".join(stays) * bool(stays)}
