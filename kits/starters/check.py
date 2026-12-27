"""What the kit starters holds, each with its planted fault. In the folder of furb: PYTHONPATH=check python kits/starters/check.py. Its stories stand in check/stories.toml"""
import pathlib, subprocess
from kit import prove

def shell(w, line): subprocess.run(["bash", "-ec", line], cwd=w.folder / "p", env=w.env | {"HOME": str(w.folder)}, capture_output=True)
def looks(w, name, *words): return w.go(f"print(await call('look', 'starters', {name!r}, {[*words]!r}))")
GIT = "git init -qb main && git config user.email a@b.c && git config user.name Ada && echo '*' > .git/info/exclude && echo one > door.py && git add -f door.py && git commit -qm 'A door'"

def first(w):
  """What is most urgent in a folder is offered first"""
  (w.folder / "p").mkdir()
  assert "Make something new here" in looks(w, "offers", "p")
  shell(w, GIT)
  assert "Go on from my last commit, “A door”" in looks(w, "offers", "p")
  shell(w, "git checkout -qb red && echo two > door.py && git commit -qam Red")
  assert "['Say what is left to do on the branch red'" in looks(w, "offers", "p")
  shell(w, "echo three > door.py")
  assert "['Review my changes in door.py', 'Commit my changes" in looks(w, "offers", "p")
  shell(w, "git checkout -q -- . && git checkout -q main && echo four > door.py && git commit -qam Four; git merge -q red")
  assert "['Finish the merge: both sides changed door.py'" in looks(w, "offers", "p")

def whole(w):
  """A setting that furb does not know becomes a comment with all of its lines, and what stands below it still counts"""
  w.put("furb.toml", 'a = 1\ncolours = [\n  "[",\n  "red",\n]\nb = 2\n[kits.gone]\non = true\n')
  looks(w, "comments", "furb.toml", 2)
  looks(w, "comments", "furb.toml", 7)
  assert (w.folder / "furb.toml").read_text() == 'a = 1\n# colours = [\n#   "[",\n#   "red",\n# ]\nb = 2\n# [kits.gone]\non = true\n', (w.folder / "furb.toml").read_text()
  w.put("cart.py", "x = 1\n")
  assert "holds no settings" in looks(w, "comments", "cart.py", 1)

prove(str(pathlib.Path(__file__).resolve().parent), {first: ("if both: rows.append", "if both: rows and rows.append"), whole: ("if depth <= 0: break", "break")})
