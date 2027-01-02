"""Whether furb works with any set of its kits: each state opens the same pages, wide and narrow, and is red by a fault, or by a word on a kit that is not on.

uv run -q --no-project -p 3.14 --with pyte --with pillow python -B check/sets.py [STATE ..] [--part=1/4] [--png=/tmp/FOLDER] [--list] [--plant]
A state is `-git`, all but that one, `=git`, that one alone, `~git`, off and on again while it is at work, `small`, `normal` or `full`, and `+puns`, one of outside beside all that are built in. Without those beside the tree, as at GitHub, there is no `full` and no `+`. With no state it plays all, and --part one share of them. --plant adds a kit that needs the questions, which `-questions` has to see."""
import ast, concurrent.futures, os, re, subprocess, sys
import play, reds

KITS = {one.parent.name: one.parent for one in sorted(play.root.glob("kits/*/kit.toml"))}
OUTSIDE = {play.named(one): one for one in play.beside() if play.named(one) not in KITS} if "--near" not in sys.argv else {}
SMALL = "providers rules skills compact images setup store".split()
APART = "claude-cli acp dictation voice browser rex guard".split()  # they want another program, a model to fetch, or a person who wants to be asked
BAD = re.compile(r".*(?:✗ \S+ of |\bfailed\b|by a fault|\bunknown\b|Traceback|not defined|No command|\bis off: ).*")
PLANT = 'x = choose\n'  # its name comes last, since a kit sees what those before it gave

READY = "see/120 model.py"  # its first start compiles, and the input names the model once the session is there: what shows before is no page of any kit

def words(kit):
  """What only this kit gives: its verbs as an agent reads them, and its commands."""
  def defs(name): return [one for one in ast.parse((kit / name).read_text()).body if isinstance(one, (ast.FunctionDef, ast.AsyncFunctionDef))] if (kit / name).exists() else []
  return {rf"\b{one.name}\(" for one in defs("agent.py") if ast.get_docstring(one) and one.name[0] != "_" and not one.decorator_list and one.name != "call"}, {one.name.strip("_").replace("_", "-") for one in defs("window.py") if any("command" == getattr(at, "id", "") for at in one.decorator_list)}

def states():
  return [*(f"-{one}" for one in KITS), *(f"={one}" for one in KITS), "small", "normal", *(f"~{one}" for one in KITS), *["full"] * bool(OUTSIDE), *(f"+{one}" for one in OUTSIDE)]

def holds(state):
  """Which are on in it: those of the tree, and those of outside."""
  sign, name = state[0], state[1:]
  if sign == "=": return {name}, []
  return {*KITS} - ({name} if sign == "-" else {*KITS} - {*SMALL} if state == "small" else set()), [name] if sign == "+" else [one for one in OUTSIDE if one not in APART] if state == "full" else []

class Set(play.World):
  def __init__(self, state):
    self.state, self.reds = state, []
    here, outside = holds(state)
    super().__init__(kits=[OUTSIDE[one] for one in outside])
    self.off = {*KITS} - here
    at = self.home / "furb.toml"
    at.write_text(at.read_text().replace("[kits.store]\n", "[kits.store]\n" + "on = false\n" * ("store" in self.off)) + "".join(f"[kits.{one}]\non = false\n" for one in sorted(self.off - {"store"})))
    if "--plant" in sys.argv:
      (self.home / "kits/zplanted").mkdir()
      (self.home / "kits/zplanted/kit.toml").write_text('title = "Planted"\nabout = "It needs another one"\n')
      (self.home / "kits/zplanted/agent.py").write_text(PLANT)
      with at.open("a") as out: out.write("[kits.zplanted]\n")
    self.absent = {one: words(KITS[one]) for one in self.off}
  def tries(self, page, *steps):
    """These steps, then what the page shows. A red one ends neither the page nor the state, so one play tells all."""
    step = ""
    try:
      for step in play.steps_of("\n".join(["look", *steps]))[1]: self.step(step)
      self.step("wait 0.5")
    except (play.Red, SystemExit, OSError, subprocess.TimeoutExpired, AttributeError, IndexError) as why: self.reds.append(f"{page}, at `{step}`: {str(why)[:600]}")
    if not self.windows: return
    self.face = self.windows[-1]
    shown = self.face.text()
    self.reds += [f"{page} shows: {' '.join(one.split())[:200]}" for one in dict.fromkeys(BAD.findall(shown))]
    if not re.match("kits|config|setup", page):  # these name the kits that are off
      # a row that begins with a command is what he sent himself
      self.reds += [f"{page} speaks of {kit}, which is off: {' '.join(row.split())[:200]}" for kit, (_, commands) in self.absent.items() for one in commands for row in shown.split("\n") if "▕ /" not in row and re.search(rf"(?<![\w/.~])/{one}\b(?!/)", row)]
    if to := next((one[6:] for one in sys.argv if one[:6] == "--png="), ""):
      import look
      look.drawn(self.face).save(f"{to}/{self.state}.{page.replace(' ', '-')}.png")  # the door lets it make an image in /tmp, and no folder
  def plays(self):
    self.step("$ $PNG > a.png")
    talk = r'model print(await bash("echo from the tool"))\nsay((chr(10) * 2).join(["Here it is", "![a small image](a.png)", "and the end of it"]))'
    if self.state[0] == "~": return self.turns(self.state[1:])
    for how, size in ("wide", "150x60"), ("narrow", "70x28"):
      self.tries(f"first {how}", f"open {size} kitty(0.41.1)", READY)
      self.tries(f"talk {how}", talk, "send Go on", "see and the end of it")
      self.tries(f"side {how}", "key ctrl+b", "wait 0.5")
      self.tries(f"side again {how}", "key ctrl+b")
      for name in ("kits", "config", *["onboard"] * ("setup" not in self.off)): self.tries(f"{'setup' if name == 'onboard' else name} {how}", f"send /{name}", "wait 1"); self.tries(f"{name} left {how}".replace("onboard", "setup"), "key esc", "wait 0.5", "key esc")
    read = self.given()
    self.reds += [f"the model reads of {kit}, which is off: {found[0]}" for kit, (verbs, _) in self.absent.items() for one in verbs if (found := re.search(rf".{{0,80}}{one}.{{0,60}}", read))]
  def turns(self, name):
    """Off and on again, while a question is open, a command runs and its own row is looked at, and then while what each of its commands opens stands there."""
    self.tries("at work", "open 150x60 kitty(0.41.1)", READY, r'model b = bash("sleep 6; echo the command ended")\nv = await ask(str, "Which color?", "@people")\nsay("so " + v)\nprint(await b)', "send Go on", "see Which color?")
    self.tries("kits its row", f"send /kits {name}", "wait 1")
    self.tries("kits it is off", f"set kits.{name}.on false", "window 1", "wait 2")
    self.absent = {name: words(KITS[name])}
    self.tries("off", "key esc", "wait 0.5", "key esc", "see Which color?")
    self.absent = {}
    self.tries("on again", f"set kits.{name}.on true", "window 1", "wait 2", "see Which color?", "send blue", "see so blue")
    for one in sorted(words(KITS[name])[1]):  # what each command of it opens stands there when it goes
      self.tries(f"{one} opens", f"send /{one}", "wait 1")
      self.absent = {name: words(KITS[name])}
      self.tries(f"{one} is off", f"set kits.{name}.on false", "window 1", "wait 2")
      self.absent = {}
      self.tries(f"{one} on again", f"set kits.{name}.on true", "window 1", "wait 2")
      self.tries(f"{one} left", "key esc", "wait 0.5", "key esc", "wait 0.5", "key ctrl+u")
    self.tries("the command", "holds/30 furb log main | grep -q 'the command ended'", "window 1")
  def judged(self):
    try:
      self.plays()
      faults = subprocess.run([play.FURB, "log", "main", "--faults"], cwd=self.folder, env=self.env, capture_output=True, text=True, timeout=60).stdout.strip()
      if faults: self.reds.append(f"the log has a fault: {faults[:900]}")
      if (said := self.home / "faults").exists() and said.read_text().strip(): self.reds.append(f"the daemon says: {said.read_text()[:600]}")
      return self.reds
    except Exception as why: return [*self.reds, f"the play itself: {why!r}"]
    finally: self.end()

def main():
  asked, all_ = [one for one in sys.argv[1:] if one[:2] != "--"], states()
  if none := [one for one in asked if one not in all_]: sys.exit(f"no state is named {none[0]}: {' '.join(all_)}")
  part, of = map(int, next((one[7:] for one in sys.argv if one[:7] == "--part="), "1/1").split("/"))
  those = (asked or all_)[part - 1::of]
  if "--list" in sys.argv: return print(*those)
  print(play.which_furb())
  play.stills()
  with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("AT_ONCE", 4))) as pool:
    bad = [(state, red) for state, red in zip(those, pool.map(lambda one: Set(one).judged(), those)) if print(f"### sets.{state}\n  " + "\n  ".join(red) if red else f"holds: {state}", flush=True) or red]
  print(f"{len(those) - len(bad)} of {len(those)} states hold" + f". RED: {' '.join(state for state, _ in bad)}" * bool(bad))
  for state, red in bad: print(f"1 {reds.whose(f'kits/{state[1:]}/')} sets.{state}: {' '.join(red[0].split())[:300]}, and {len(red) - 1} more. `check/sets.py {state}` plays it")  # as check/wall.py says a red story, for check/reds.py
  sys.exit(bool(bad))

if __name__ == "__main__": main()
