"""kept: two kits that keep a thing under one name of `me` change that of each other.

uv run -q --no-project -p 3.14 python -B check/kept.py            the engine, each kit in kits/ and those beside the tree, as they lie there. The check of each kit asks it for its own names
uv run -q --no-project -p 3.14 python -B check/kept.py --commit   the index as it will stand, and each kit beside it as its last commit has it: check/hooks/pre-commit asks this"""
import ast, itertools, os, re, subprocess, sys
import play

BARE = {name: value for name, value in os.environ.items() if name[:4] != "GIT_"}  # a hook has the index of furb in them, and a kit beside it has its own

def text(file, commit):
  if not commit: return file.read_text() if file.exists() else ""
  at, name, env = (play.root, f":{file.relative_to(play.root)}", None) if file.is_relative_to(play.root) else (file.parent, f"HEAD:{file.name}", BARE)
  return subprocess.run(["git", "-C", at, "show", name], env=env, capture_output=True, text=True).stdout

def names(text):
  """What an agent.py puts into `me` as it loads."""
  fills = [one for one in ast.walk(ast.parse(text)) if isinstance(one, ast.Call) and ast.unparse(one.func) == "vars(me).update"]
  return {key.value for one in fills for table in ast.walk(one) if isinstance(table, ast.Dict) for key in table.keys if isinstance(key, ast.Constant)}

def clashes(*own, commit=False):
  kits = {kit.name.removeprefix("furb-"): names(text(kit / "agent.py", commit)) for kit in [*play.beside(), *play.root.glob("kits/*"), *own]}
  kits["the engine"] = {"zone", *re.findall(r"\bme\.(\w+)", text(play.root / "crates/furb-agent/text/engine.py", commit))}
  those = {kit.name.removeprefix("furb-") for kit in own} or {*kits}
  return "\n".join(f"{one} and {other} both keep me.{' and me.'.join(sorted(both))}, so each changes that of the other: give it another name in one" for one, other in itertools.combinations(kits, 2) if {one, other} & those and (both := kits[one] & kits[other]))

if __name__ == "__main__": sys.exit(clashes(commit="--commit" in sys.argv) or 0)
