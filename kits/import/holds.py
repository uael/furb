"""What other programs hold in a project that furb does not read by itself, as proposals which a person takes and takes back."""
import glob, json, os, re

RULES = "GEMINI.md", ".cursorrules", ".windsurfrules", ".github/copilot-instructions.md"
SERVERS = {".cursor/mcp.json": "mcpServers", ".gemini/settings.json": "mcpServers", ".vscode/mcp.json": "servers"}
READ = {".mcp.json": "mcpServers", "~/.claude.json": "mcpServers", "~/.codex/config.toml": "mcp_servers", "~/.pi/agent/mcp.json": "mcpServers", "~/.config/opencode/opencode.json": "mcp",
  "~/.config/opencode/opencode.jsonc": "mcp", ".codex/config.toml": "mcp_servers", ".pi/mcp.json": "mcpServers", "opencode.json": "mcp", "opencode.jsonc": "mcp"}  # by the kit mcp itself, once it is on
JUDGED = {"agent": ".claude/agents/*.md", "rule for some files": ".cursor/rules/*.mdc", "instruction for some files": ".github/instructions/*.md", "prompt": ".github/prompts/*.md"}

def _text(path):
  try:
    with open(path, encoding="utf-8", errors="replace") as file: return file.read()
  except OSError: return None
def _json(path):
  """JSON as an editor takes it, with comments and a comma at the end."""
  text = _text(path) or ""
  if path.endswith(".toml"):  # python3 can be too old to read it, so its comments and its texts of several lines go first
    text = re.sub(r"""\"{3}(?:\\[\s\S]|[^\\])*?\"{3}|'{3}[\s\S]*?'{3}|("(?:\\.|[^"\\\n])*"|'[^'\n]*')|#.*""", lambda m: m[1] or "", text)
    top = re.split(r"(?m)^\s*\[", text)[0]  # a bare name belongs to the table above it
    return {"mcp_servers": bool(re.search(r"(?m)^\s*mcp_servers\s*(\.|=\s*\{)\s*[\w\"'-]", top) or re.search(r"(?m)^\s*\[\s*mcp_servers\s*(\.|\]\s*[\w\"'-])", text))}
  text = re.sub(r'("(?:\\.|[^"\\])*")|//.*|/\*[\s\S]*?\*/', lambda m: m[1] or "", text)
  try: got = json.loads(re.sub(r",(\s*[}\]])", r"\1", text))
  except ValueError: got = {}
  return got if isinstance(got, dict) else {}

def _record(): return os.path.join(os.environ["FURB_PROJECT"], "import.json")
def _kept():
  """What was taken, and for each setting how it stood before the first of these and whether his file for this folder said so."""
  kept = json.loads(json.dumps(_json(_record())).replace("kits.memory.", "kits.rules."))  # its name in 0.5.0, which kept `had` for each
  return {"taken": {}, "was": {name: [value, True] for one in reversed(kept.get("taken", {}).values()) for name, value in one.get("had", {}).items()}, **kept}
def _keeps(kept):
  os.umask(0o077)  # a server can hold a key
  os.makedirs(os.path.dirname(_record()), exist_ok=True)
  with open(_record() + ".new", "w", encoding="utf-8") as file: file.write(json.dumps(kept))
  os.replace(_record() + ".new", _record())

def _server(one):
  """A server in the words of .mcp.json."""
  first, *more = one["command"] if isinstance(one.get("command"), list) and one["command"] else [one.get("command")]
  made = {"command": first, "args": [*more, *(one.get("args") or [])], "env": one.get("env"), "url": one.get("url") or one.get("httpUrl"), "headers": one.get("headers")}
  return json.loads(re.sub(r"\$\{env:(\w+)\}", r"${\1}", json.dumps({key: value for key, value in made.items() if value})))

def _shows(one):
  """What it changes, line by line. A value that can be a key is not shown."""
  lines = []
  for name, value in one["sets"].items():
    if isinstance(value, dict): lines += ["+ %s: %s%s" % (key, re.sub(r"[\w-]{24,}", "…", " ".join([one.get("url") or one.get("command") or "", *one.get("args", [])])), " with " + ", ".join(secret) if (secret := [*one.get("env", {}), *one.get("headers", {})]) else "") for key, one in value.items()]
    else: lines += ["+ %s: %s" % (name, each) for each in (value if isinstance(value, list) else [json.dumps(value)])]
  return lines

def _names(folder, path, key):
  """Whether servers stand in it, for all folders or, as Claude Code keeps them at home, for this one alone."""
  whole = _json(os.path.join(folder, os.path.expanduser(path)))
  each = whole.get("projects")
  return whole.get(key) or isinstance(each, dict) and (each.get(os.path.realpath(folder)) or {}).get(key)

def found(folder, held):
  """What can be taken, what was, and in words what only an agent can judge. held has the settings as they are."""
  kept, all_, at = _kept(), {}, lambda path: os.path.join(folder, path)
  known = {_text(at(name)) for name in held["kits.rules.files"]} | {None}
  scoped = [os.path.relpath(path, folder) for path in sorted(glob.glob(at(".cursor/rules/*.mdc")))]
  always = [path for path in scoped if re.search(r"(?m)^alwaysApply:\s*true", _text(at(path)) or "")]
  if rules := [path for path in [*RULES, *always] if _text(at(path)) not in known]:
    all_["rules"] = {"title": "Rules in " + ", ".join(rules), "why": "Agents then read them like AGENTS.md. The files stay as they are.", "sets": {"kits.rules.files": rules, "kits.rules.on": True}}
  for path, key in SERVERS.items() if "kits.mcp.servers" in held else ():
    servers = _json(at(path)).get(key)
    new = {name: _server(one) for name, one in (servers if isinstance(servers, dict) else {}).items() if isinstance(one, dict) and name not in held["kits.mcp.servers"]}
    if new: all_[path] = {"title": "MCP servers in " + path, "why": "The agents of this project can then use their tools. They go into your own settings, which no commit holds.", "sets": {"kits.mcp.servers": new, "kits.mcp.on": True}}
  stand = [one for one, key in {**READ, **({} if "kits.mcp.servers" in held else SERVERS)}.items() if _names(folder, one, key)]  # those of other editors are proposed one by one once the kit mcp is here
  claude = [_json(at(".claude/" + name)) for name in ("settings.json", "settings.local.json")]
  many = {what: sum(len(one) for each in claude if isinstance(each.get(what + "s"), dict) for one in each[what + "s"].values() if isinstance(one, list)) for what in ("hook", "permission")}
  many.update({what: len(glob.glob(at(path))) for what, path in JUDGED.items()})
  many["rule for some files"] -= len(always)
  those = [{**one, "id": id, "taken": taken, "shows": _shows(one)} for some, taken in ((kept["taken"], True), (all_, False)) for id, one in some.items() if taken or id not in kept["taken"]]
  return {"those": those, "servers": ", ".join(stand), "judge": ", ".join(f"{n} {what}{'s' * (n > 1)}" for what, n in many.items() if n)}

def take(folder, id, held, own):
  """Give the settings as they shall be. own names those that his file for this folder says already."""
  one, kept = next((one for one in found(folder, held)["those"] if one["id"] == id and not one["taken"]), None), _kept()
  if not one: raise ValueError("nothing to take is named %s" % id)
  kept["taken"][id] = one
  for name in one["sets"]: kept["was"].setdefault(name, [held[name], name in own])
  _keeps(kept)
  sets = {name: {**held[name], **new} if isinstance(new, dict) else [*held[name], *[each for each in new if each not in held[name]]] if isinstance(new, list) else new for name, new in one["sets"].items() if held[name] != new}
  return {"sets": sets, "says": one["title"] + ": imported"}

def undo(folder, id, held, own):
  """Take an import back. What somebody added since stays, and a line that only the import wrote goes."""
  kept, sets = _kept(), {}
  if id not in kept["taken"]: raise ValueError("nothing that was taken is named %s" % id)
  one = kept["taken"].pop(id)
  others = {name for each in kept["taken"].values() for name in each["sets"]}  # which need it still
  for name, new in one["sets"].items():
    was, his = kept["was"][name] if name in others else kept["was"].pop(name)
    if name not in held: continue  # its kit is gone, with its settings
    now = held[name]
    if isinstance(new, dict): sets[name] = {key: value for key, value in now.items() if value != new.get(key)}
    elif name not in others:
      left = was if name not in own or now == new else [it for it in now if it not in new or it in was] if isinstance(new, list) else now
      sets[name] = left if his or left != was else None
  _keeps(kept)
  return {"sets": sets, "says": one["title"] + ": undone"}
