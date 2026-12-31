"""windows: whether the window of each kit still loads and draws, by the widgets alone, in seconds and with no build.

uv run -q --no-project -p 3.14 python -B check/windows.py            the open tree, with the kits beside it as they lie there
uv run -q --no-project -p 3.14 python -B check/windows.py --commit   the index as it will stand, with each kit beside it as its last commit has it: check/hooks/pre-commit asks this
uv run -q --no-project -p 3.14 python -B check/windows.py --plant    a kit that does not load and one whose drawing takes too few words are both named

It also counts each place of a planted fault of check/hands.py, which has to stand once: a widget that changed there turned six runs red.
Each kit stands alone on a page on which one program failed, one runs and one asks. What was red before that commit too is told, and holds nobody."""
import json, os, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLANTS = {"furb-loads": "1/0", "furb-draws": '@draws("program")\ndef program(below): return below()'}
BARE = {name: value for name, value in os.environ.items() if name[:4] != "GIT_"}  # a hook has the index of furb in them, and a kit beside it has its own

def page(kit):
  import hands
  h = None
  fails = lambda: next((said for said, *_ in h.furb.notices if " failed: " in said), "")
  try:
    h = hands.Hand((), [kit])
    if why := fails(): return why
    h.says("Go", "@ada"); one = h.begin("reply"); h.writes(one, "x = 1\nawait bash('make')")
    two = h.begin("bash", "make", by=one, line=2); h.ends(two, value="no rule", code=2, fails=True); h.makes("told", name=one, text="", fault={"line": 2, "why": "$ make, exit 2\nno rule"}); h.tells(); h.ends(one)
    h.says("It is **so**:\n\n```py\nx = 1\n```"); one = h.begin("reply"); h.writes(one, "await bash('sleep 9')"); h.begin("bash", "sleep 9", by=one, line=1); h.rest()
    h.asks("Which one?", "red", "blue"); h.rest(); h.key("ctrl+b"); h.rest()
  except AssertionError as why: return str(why).strip("[]'\"")
  return fails()

def lost():
  """Each planted fault of the laws of the window that has not its one place any more: its law would only say so minutes later, at GitHub."""
  import hands
  faults = [(law.__name__, *one) for law, those, _ in hands.LAWS for one in those]
  texts = {path: (ROOT / path).read_text() for _, path, *_ in faults}
  return {f"{law} of check/hands.py": f"whose planted fault stands {n} times in {path}: {old}" for law, path, old, _ in faults if (n := texts[path].count(old)) != 1}

def reds(tree="", kits=()):
  with tempfile.TemporaryDirectory() as folder:
    at, given = pathlib.Path(folder) if tree else ROOT, pathlib.Path(folder) / "beside"
    if tree: subprocess.run(["tar", "x", "-C", at], input=subprocess.run(["git", "archive", tree, "kits", "check", "crates/furb-client/widgets"], cwd=ROOT, check=True, stdout=subprocess.PIPE).stdout, check=True)
    for kit in kits:
      (given / kit.name).mkdir(parents=True)
      for name in ("kit.toml", "window.py"):
        own = subprocess.run(["git", "-C", kit, "show", f"HEAD:{name}"], env=BARE, capture_output=True) if tree else None
        (given / kit.name / name).write_bytes((kit / name).read_bytes() if not own or own.returncode else own.stdout)
    those = [*sorted(at.glob("kits/*/window.py")), *sorted(given.glob("*/window.py"))]
    program = one if (one := at / "check/windows.py").exists() else __file__
    ran = subprocess.run([sys.executable, "-B", program, "--draw", *(one.parent for one in those)], env=BARE | {"STILL": str(at)}, capture_output=True, text=True)
    if ran.returncode: print("The windows of the kits were not judged", file=sys.stderr); return {"the widgets": ran.stderr[-300:].strip()}  # one that could not run before either stops nobody
    return {pathlib.Path(kit).name if kit[0] == "/" else kit: told(pathlib.Path(kit), why) for kit, why in json.loads(ran.stdout).items() if why}

def told(kit, why):
  what = re.match(r"(.+) of \S+ failed: ", why)
  rows = (kit / "window.py").read_text().splitlines() if what else []
  line = next((n for n, row in enumerate(rows, 1) if f'draws("{what[1]}")' in row or f'on("{what[1]}"' in row), 0)
  return f"line {line}: " * bool(line) + why

def main():
  sys.path.insert(0, str(ROOT / "check"))
  import door, play
  if sys.argv[1:2] == ["--draw"]: return print(json.dumps({kit: page(kit) for kit in sys.argv[2:]} | lost()))
  if "--plant" in sys.argv:
    with tempfile.TemporaryDirectory() as folder:
      for name, text in PLANTS.items(): (at := pathlib.Path(folder) / name).mkdir(); (at / "window.py").write_text(text); (at / "kit.toml").write_text('title = "A"\nabout = "A kit"\n')
      seen = reds("", [pathlib.Path(folder) / name for name in PLANTS])
    print(*(f"{name}: {seen.get(name, 'BLIND')}" for name in PLANTS), sep="\n")
    return not all(name in seen for name in PLANTS)
  kits = [kit for kit in play.beside() if (kit / "window.py").exists()]
  if "--commit" in sys.argv: os.environ.update(door.apart(ROOT))
  tree = subprocess.run(["git", "write-tree"], cwd=ROOT, check=True, stdout=subprocess.PIPE, text=True).stdout.strip() if "--commit" in sys.argv else ""
  if not (bad := reds(tree, kits)): return 0
  old = reds("HEAD", kits) if tree else {}
  for name, why in bad.items():
    at = next((str(kit) for kit in kits if kit.name == name), str(ROOT / "kits" / name))
    whose = subprocess.run(["git", "-C", at, "log", "-1", "--format=%h %s", "--", "window.py"], env=BARE, capture_output=True, text=True).stdout.strip()
    print(f"{'red before this commit too: ' if name in old else 'RED '}{name}, {why}" + f"\n  its last commit: {whose}" * bool(whose), file=sys.stderr)
  if not {*bad} - {*old} and tree: return 0
  if any(name.endswith(".py") for name in {*bad} - {*old}): print("REFUSED: give each planted fault above the text that stands there now, in its @law in check/hands.py and in the same commit", file=sys.stderr)
  if any(not name.endswith(".py") for name in {*bad} - {*old}): print("REFUSED: a window fails with this, and he would read it in red above his input. Give each drawing what it was given before, or let the owner of that kit commit the new form first", file=sys.stderr)
  return 1

if __name__ == "__main__": sys.exit(main())
