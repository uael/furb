"""A kit for real, with no furb and no build: its agent side runs under the engine, and its commands, its files and its look.py on this machine.
python3 -B check/kit.py kits/watch 'watch("date", 5)' +60 '/watch("ls")' '@Is it on?'
Each step is a program of the agent, +60 for a minute that goes by, /name(..) for a command of a person, @words of his, or =value for his answer. It prints all that the agent reads, in a new folder that it names. kits/README.md says how a test takes it."""
import inspect, json, os, packages, pathlib, re, shutil, signal, subprocess, sys, tempfile, tomllib
import door, engine, kept, touched

LOOK = "import json, sys; folder, name, words = json.load(sys.stdin); sys.path.insert(0, folder); import look; print(json.dumps(getattr(look, name)(*words)))"

class Kit(engine.World):
  """One agent with these kits, and one at a time: a second takes the memory of the first. furb is a function from a line of a face to its answer, or a class of such ones, since no daemon is here."""
  most = 10  # the seconds after which a command counts as a long one. A law whose command begins something slow, as a browser, says w.most = 40
  def __init__(self, *folders, model="scripted/echo", furb=None, files={}, plant=()):
    self.held = tempfile.TemporaryDirectory()
    self.folder, self.furb, self.asked, self.waits = pathlib.Path(self.held.name), furb() if isinstance(furb, type) else furb, [], set()
    self.kits = {pathlib.Path(one).name.removeprefix("furb-"): pathlib.Path(shutil.copytree(one, self.folder / "home/kits" / pathlib.Path(one).name.removeprefix("furb-"))).resolve() for one in folders}
    for path, text in files.items(): self.put(path, text)
    self.env = os.environ | {"FURB_HOME": str(self.folder / "home"), "FURB_PROJECT": str(self.folder / "home/project"), "FURB_SESSION": "1"}
    (self.folder / "home").mkdir(parents=True, exist_ok=True)  # and no folder of the project, since furb makes none before a kit runs
    if plant:
      there = [file for one in self.kits.values() for file in one.glob("*.py") if file.name != "check.py" and plant[0] in file.read_text()]
      if len(there) != 1: raise SystemExit(f"No fault is planted: {plant[0]!r} stands in {len(there)} files of the kit")  # check.py names it too, and no law of any kit ever met its fault
      there[0].write_text(there[0].read_text().replace(*plant))
    engine.KITS = {name: file.read_text() if (file := folder / "agent.py").exists() else "" for name, folder in self.kits.items()}
    super().__init__()
    self.step("set", f"me.model = {model!r}")
    self.settle()
  def loads(self, name, code, **settings):
    about = tomllib.loads((self.kits[name] / "kit.toml").read_text())
    values = {"shown": about.get("shown", False)} | {k: one.get("default") for k, one in about.get("settings", {}).items()} | settings
    return f"load({name!r}, {code!r}, settings={values!r}, folder={str(self.kits[name])!r})"
  def put(self, path, text):
    path = self.folder / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
  def end(self, id, value=None, error=None):
    kind, *words = self.open[id]
    if value is None and not error and (do := getattr(self, "do_" + kind, None)):
      if not (got := do(id, *words)): return self.waits.add(id)
      value, error = got
    if id in self.open: super().end(id, value, error)
  def do_bash(self, id, command, stdin, timeout, cwd, ok, program=()):
    if program:  # as furb does
      if not any(program[0].startswith(f"{one}/") for one in self.kits.values()) or open(program[0], "rb").read(2) != b"#!": return None, f"{program[0]} is no program of a kit that begins with `#!`, so no command goes to it"
      os.chmod(program[0], 0o755)
    one = subprocess.Popen([*(program or ("bash", "-o", "pipefail", "-c")), command], cwd=self.at(cwd), stdin=-1, stdout=-1, stderr=-2, text=True, start_new_session=True, env=self.env)
    try: text, _ = one.communicate(stdin, timeout=self.most)
    except subprocess.TimeoutExpired:
      try: return os.killpg(one.pid, signal.SIGKILL)
      except OSError: return  # its group has ended, and what left it holds the pipe
    fine = ok is None or one.returncode in ok or one.returncode == 1 and not text
    return [f"$ {command[:80]}" + f", exit {one.returncode}" * bool(one.returncode), text, one.returncode, not fine], None
  def at(self, cwd, path=""): return self.folder.joinpath(*(re.sub("^~(?=/|$)", str(self.folder / "home"), one) for one in (cwd, path)))
  def do_read(self, id, what, cwd, code):
    path = self.at(cwd, what)
    if code: return [what, code], None
    if path.is_dir(): return [what, "".join(f"{one.name}{'/' * one.is_dir()}\n" for one in sorted(path.iterdir()))], None
    return ([what, path.read_text()], None) if path.exists() else (None, f"No file stands at {what}")
  def do_write(self, id, what, text, cwd, before):
    path = self.at(cwd, what)
    if (path.read_text() if path.exists() else "") != before: return None, f"{what} holds another text than the one that you changed: read it again"
    self.put(path, text)
    return [what, text], None
  def do_ask(self, id, to, kind, message, *form):
    if to != "main": self.asked.append([to, kind, message, *form])
  def do_look(self, id, kit, name, words):
    got = subprocess.run([sys.executable, "-c", LOOK], input=json.dumps([str(self.kits[kit]), name, words]), cwd=self.folder, capture_output=True, text=True, timeout=60, env=self.env | {"HOME": str(self.folder / "home")})
    return (json.loads(got.stdout), None) if not got.returncode else (None, got.stderr[-2000:])
  def do_furb(self, id, line):
    try: return (self.furb(line), None) if self.furb else (None, "No daemon is here")
    except TypeError: raise  # a stand-in that takes other words is wrong, and no refusal of furb
    except Exception as x: return None, str(x)
  def plain(self, text): return text.replace(str(self.folder.resolve()), "/room").replace(str(self.folder), "/room")  # its name holds that of whoever plays, as main
  def past(self, *what): return self.plain(super().past(*what))
  def settle(self):
    """Until nothing here goes on without a model, a person or the clock."""
    while ids := [id for id in self.open if id[:5] != "reply" and id not in self.waits and id not in self.state["held"]]: self.end(ids[0])
  def go(self, step):
    before, heap = len(self.heap.furb.transcript), self.heap
    if re.fullmatch(r"\+\d+", step):
      until = self.now + int(step)
      while self.state["clock"] and self.state["clock"] <= until: self.now = max(self.now, self.state["clock"]); self.step("clock"); self.settle()
      self.now = until
    elif step[0] == "/": self.step("run", step[1:])
    elif step[0] == "@": self.say(step[1:])
    elif step[0] == "=": self.end(next(id for id in self.open if id[:3] == "ask"), json.loads(step[1:]))
    else:
      if not self.replies(): self.say("Go on"); self.settle()
      self.reply(step + "\n")
    self.settle()
    return self.plain("\n\n".join(f"#{who}\n{text}" for who, text in self.rows()[before * (heap is self.heap):]))

def reads_wrong(w):
  """What an agent reads at its start of these kits in a form that is not that of a start."""
  for name, kit in w.heap.furb.kits.items():
    if "\n" in w.heap.furb.more_kits.get(name, ""): return f"{name}: its docstring is its entry in more_kits, so it has one line"
    for k in kit.get("FIRST", {}):
      if isinstance(v := vars(w.heap.furb).get(k), str) and re.match(r"([^,:\n]*: )?[\w./@-]+(, [\w./@-]+){2,}", v): return f"{name}: {k} is a text with names between commas. A list or a dict holds them: {v[:80]}"

def prove(kits, laws, **words):
  """Each law holds on the kit as it stands, and breaks with its planted fault: (old, new) in a file of that kit, or with each of a list. Neither the engine nor another kit of furb keeps a thing under the same name of `me`."""
  blind = 0
  if why := kept.clashes(*(pathlib.Path(one).resolve() for one in kits.split())): raise SystemExit(why)
  if why := reads_wrong(Kit(*kits.split(), **words)): raise SystemExit(why)
  laws = {law: plants if isinstance(plants, list) else [plants] for law, plants in laws.items()}
  those = touched.chosen(kits.split()[0], {law.__name__: (inspect.getsource(law), plants) for law, plants in laws.items()})
  for law, plants in laws.items():
    if law.__name__ not in those: continue
    w = Kit(*kits.split(), **words)
    try: law(w)
    except Exception: print(w.past()[-6000:], flush=True); raise
    unseen = blind
    for plant in plants * (not touched.ONCE):
      try: law(Kit(*kits.split(), plant=plant, **words))
      except Exception: continue
      blind += 1; print(f"BLIND {law.__name__}: it holds with {plant[1]!r} for {plant[0]!r} too", flush=True)
    if blind == unseen: print(f"holds {law.__doc__}", flush=True)
  if blind: sys.exit(1)

if __name__ == "__main__":
  w = Kit(*sys.argv[1].split())
  print(f"In {w.folder}\n\n" + "\n\n".join(f"#{who}\n{text}" for who, text in w.rows()))
  for step in sys.argv[2:]: print(f"\n===== {step}\n{w.go(step)}")
  if w.said: print("\n===== said\n" + "\n".join(w.said))
