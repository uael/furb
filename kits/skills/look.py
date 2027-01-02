"""The skills on this machine: those of a project, of a person, of furb and of the plugins of Claude Code and Codex."""
import glob, hashlib, json, os, re, shutil, subprocess, time

ALLOWED = os.environ["FURB_PROJECT"] + "/skills-allowed"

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
  text = load("~/.codex/config.toml")
  if "plugins" not in text: return
  try:
    try: import tomllib
    except ImportError: __import__("site").main(); from pip._vendor import tomli as tomllib  # before 3.11, with no site
    theirs = tomllib.loads(text).get("plugins")
  except (ImportError, ValueError): theirs = {full: {"enabled": True} for full in re.findall(r'(?m)^\[plugins\."([^"]+)"\] *\n(?:(?!\[).*\n)*?enabled *= *true', text)}  # no pip either, or a file half written: the form that Codex itself writes
  for full, its in theirs.items() if isinstance(theirs, dict) else ():
    name, _, shop = full.rpartition("@")
    if name and isinstance(its, dict) and its.get("enabled") is True and shop not in ("openai-bundled", "openai-primary-runtime"):
      for one in sorted(glob.glob(os.path.expanduser("~/.codex/plugins/cache/%s/%s/*" % (shop, name))), key=os.path.getmtime)[-1:]: yield name, one

def skills(cwd):
  """{name: [path, what it is for, whether it came with the project]}, the nearest first."""
  up, found = [os.path.abspath(os.path.expanduser(cwd))], {}
  while not os.path.exists(up[-1] + "/.git") and up[-1] != os.path.dirname(up[-1]): up.append(os.path.dirname(up[-1]))
  places = [(one, True) for one in (up if os.path.exists(up[-1] + "/.git") else up[:1])] + [("~", False)]
  files = [(f"{one}/{kind}/{rest}", foreign, "") for one, foreign in places for rest in ("skills/*/SKILL.md", "commands/**/*.md", "prompts/*.md") for kind in ".agents .claude .codex .pi .pi/agent .opencode .config/opencode".split()]
  files += [(os.environ[one] + "/kits/*/skills/*/SKILL.md", False, "") for one in ("FURB_ROOT", "FURB_HOME")] + [(folder + "/skills/*/SKILL.md", False, name + ":") for name, folder in plugins()]
  for pattern, foreign, prefix in files:
    for path in sorted(glob.glob(os.path.expanduser(pattern), recursive=True)):
      if path.endswith(".local.md"): continue
      rows, text, wrong = head(path)
      name = rows["name"] if re.fullmatch(r"[\w:.-]+", rows.get("name", "")) else (os.path.basename(os.path.dirname(path)) if path.endswith("/SKILL.md") else re.sub(r".*/\.\w+/(agent/|opencode/)?(commands|prompts)/", "", path)[:-3].replace("/", ":"))
      about = rows.get("description") or text.strip().split("\n")[0][:200]
      found.setdefault(prefix + name, [path, about + f" (broken: {wrong})" * (bool(wrong) and path.endswith("/SKILL.md")), foreign])
  return found

def hidden(cwd):
  """Those whose maker says that no model takes them by itself. A look of its own, since an open window of an older furb takes three values of each skill."""
  return [name for name, (path, *_) in skills(cwd).items() if head(path)[0].get("disable-model-invocation") == "true"]

def letters(cwd): return {name: len(load(path)) + len(load(path[:-3] + ".local.md")) for name, (path, *_) in skills(cwd).items()}

def _sign(text): return hashlib.sha256(text.encode()).hexdigest() + "\n"

def allow(was, code):
  """His yes to this text holds in each session, and also for what an agent writes in place of it."""
  if was and _sign(was) not in load(ALLOWED): return
  os.makedirs(os.path.dirname(ALLOWED), exist_ok=True)
  with open(ALLOWED, "a") as file: file.write(_sign(code))

def text(path):
  """The text of a skill with what stands beside it for this machine alone, the code that it brings, whether that may run, and what is wrong with it."""
  rows, body, wrong = head(path)
  name = rows.get("code")
  code = load(os.path.join(os.path.dirname(path), name)) if name else ""
  allowed = not code or _sign(code) in load(ALLOWED)
  return (body.strip() + "\n\n" + load(path[:-3] + ".local.md")).strip(), code, allowed, wrong or (f"its code {name} is gone" if name and not code else "")

KEPT = os.environ["FURB_HOME"] + "/kept.json"  # {the folder of a function that an agent kept: when it was called last}

def _saves(rows):
  with open(KEPT + ".new", "w") as file: json.dump(rows, file)
  os.replace(KEPT + ".new", KEPT)

def _puts(path, text):
  with open(path + ".new", "w", encoding="utf-8") as file: file.write(text)
  os.replace(path + ".new", path)

def _dropped(folder):
  os.makedirs(os.environ["FURB_HOME"] + "/dropped", exist_ok=True)
  return "%s/dropped/%s.%d" % (os.environ["FURB_HOME"], os.path.basename(folder), time.time() * 1000)

def _own(folder):
  if folder not in data(KEPT): raise SystemExit(f"furb kept nothing in {folder}")

def keeps(slug, files, code, everywhere):
  """Its new folder, or none when one is there. No command of an agent may write into the home of furb, so this does, and only these files."""
  top = os.getcwd()
  while not os.path.exists(top + "/.git") and top != os.path.dirname(top): top = os.path.dirname(top)
  folder = (os.environ["FURB_HOME"] + "/kits/" if everywhere else (top if os.path.exists(top + "/.git") else os.getcwd()) + "/.agents/skills/") + slug
  if not re.fullmatch(r"[\w-]+", slug) or os.path.exists(folder): return ""
  os.makedirs(folder)
  for name in files: _puts(f"{folder}/{os.path.basename(name)}", files[name])
  allow("", code)
  _saves({**data(KEPT), folder: time.time()})
  return folder

def mends(folder, name, was, code, old, new):
  """Where the form before lies, or none when somebody changed the file since the agent read it."""
  _own(folder)
  path, before, head_ = f"{folder}/{os.path.basename(name)}", _dropped(folder), folder + "/SKILL.md"
  if load(path) != was: return ""
  shutil.copytree(folder, before)
  if os.path.exists(head_): _puts(head_, load(head_).replace(old, new))
  _puts(path, code)
  allow("", code)
  shutil.copytree(folder, before + ".new")
  _saves({**data(KEPT), folder: time.time()})
  return os.path.basename(before)

def drops(folder, before=""):
  """Out of use, or as it was before a change, but for what somebody changed since. Nothing is lost: what goes lies in dropped."""
  _own(folder)
  gone = _dropped(folder)
  if before:
    was = os.path.dirname(gone) + "/" + os.path.basename(before)
    its = [one for one in os.listdir(was) if os.path.isfile(f"{was}/{one}") and load(f"{was}/{one}") != load(f"{was}.new/{one}")]
    if any(load(f"{folder}/{one}") != load(f"{was}.new/{one}") for one in its): return ""
    for one in its: _puts(f"{folder}/{one}", load(f"{was}/{one}"))
  else: shutil.move(folder, gone); _saves({one: at for one, at in data(KEPT).items() if one != folder})
  return gone

def used(path):
  rows = data(KEPT)
  if its := [one for one in rows if path in one + "/" or one + "/" in path]: _saves({**rows, **dict.fromkeys(its, time.time())})

def kept(cwd):
  """Those that nobody called for 30 days, and the folder of each that this project can call. One that git holds is the work of a person by now."""
  rows = {one: at for one, at in data(KEPT).items() if os.path.isdir(one)}
  return [[one for one, at in rows.items() if at < time.time() - 30 * 86400 and subprocess.run(["git", "-C", one, "ls-files", "--error-unmatch", "."], capture_output=True).returncode], [one for one in rows if one.split("/")[-2] == "kits" or (os.path.realpath(cwd) + "/").startswith(os.path.realpath(one.partition("/.agents/")[0]) + "/")]]
