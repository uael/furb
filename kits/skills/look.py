"""The skills on this machine: those of a project, of a person, of furb and of the plugins of Claude Code and Codex."""
import glob, json, os, re

def load(path):
  try:
    with open(os.path.expanduser(path), encoding="utf-8", errors="replace") as file: return file.read()
  except OSError: return ""

def data(path):
  try: return json.loads(load(path))
  except ValueError: return {}

def head(path):
  """The names at the top of a skill, its text, and what is wrong with it."""
  text = load(path)
  top = re.match(r"---\n(.*?\n)---\n?", text, re.S)
  if not top: return {}, text, "its head has no end" if text[:4] == "---\n" else ""
  rows = {key: " ".join(value.split()).strip("\"'") for key, value in re.findall(r"(?m)^([\w-]+):[ >|-]*(.*\n(?:[ \t]+.*\n)*)", top[1])}
  code = re.search(r"(?m)^\s+furb:\s*(\S+)", top[1])
  return {**rows, "code": code and code[1]}, text[top.end():], "" if "description" in rows else "its head says not what it is for"

def plugins():
  """Those that are on, each with its folder. The ones that Codex brings itself need its own runtime."""
  on, held = {}, data("~/.claude/plugins/installed_plugins.json").get("plugins") or {}
  for path in "~/.claude/settings.json", ".claude/settings.json", ".claude/settings.local.json": on.update(data(path).get("enabledPlugins") or {})
  for name in on:
    for one in held.get(name) or []:
      if on[name]: yield name.split("@")[0], one.get("installPath", "")
  for name, shop in re.findall(r'(?m)^\[plugins\."([^"@]+)@([^"]+)"\] *\n(?:(?!\[).*\n)*?enabled *= *true', load("~/.codex/config.toml")):
    if shop not in ("openai-bundled", "openai-primary-runtime"):
      for one in sorted(glob.glob(os.path.expanduser("~/.codex/plugins/cache/%s/%s/*" % (shop, name))), key=os.path.getmtime)[-1:]: yield name, one

def skills(cwd, *_):  # an agent that was open before 27 December gives its folder too
  """{name: [path, what it is for, whether it came with the project]}, the nearest first."""
  up, found, kinds = [os.path.abspath(os.path.expanduser(cwd))], {}, (".agents", ".claude", ".codex")
  while not os.path.exists(up[-1] + "/.git") and up[-1] != os.path.dirname(up[-1]): up.append(os.path.dirname(up[-1]))
  places = [(one, True) for one in (up if os.path.exists(up[-1] + "/.git") else up[:1])] + [("~", False)]
  files = [(f"{one}/{kind}/{rest}", foreign, "") for one, foreign in places for rest in ("skills/*/SKILL.md", "commands/*.md", "prompts/*.md") for kind in kinds]
  files += [(os.environ[one] + "/kits/*/skills/*/SKILL.md", False, "") for one in ("FURB_ROOT", "FURB_HOME")] + [(folder + "/skills/*/SKILL.md", False, name + ":") for name, folder in plugins()]
  for pattern, foreign, prefix in files:
    for path in sorted(glob.glob(os.path.expanduser(pattern))):
      if path.endswith(".local.md"): continue
      rows, text, wrong = head(path)
      name = rows["name"] if re.fullmatch(r"[\w:.-]+", rows.get("name", "")) else (os.path.basename(os.path.dirname(path)) if path.endswith("/SKILL.md") else os.path.basename(path)[:-3])
      about = rows.get("description") or text.strip().split("\n")[0][:200]
      found.setdefault(prefix + name, [path, about + f" (broken: {wrong})" * (bool(wrong) and path.endswith("/SKILL.md")), foreign])
  return found

def text(path):
  """The text of a skill with what stands beside it for this machine alone, the code that it brings, and what is wrong with it."""
  rows, body, wrong = head(path)
  name = rows.get("code")
  code = load(os.path.join(os.path.dirname(path), name)) if name else ""
  return (body.strip() + "\n\n" + load(path[:-3] + ".local.md")).strip(), code, wrong or (f"its code {name} is gone" if name and not code else "")
