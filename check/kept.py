"""kept: two kits that keep a thing under one name of `me` change that of each other, and one that reads a name which the engine or the widgets no longer give fails.

uv run -q --no-project -p 3.14 python -B check/kept.py            the engine, each kit in kits/ and those beside the tree, as they lie there. The check of each kit asks it for its own names
uv run -q --no-project -p 3.14 python -B check/kept.py --commit   the index as it will stand, and each kit beside it as its last commit has it: check/hooks/pre-commit asks this"""
import ast, itertools, os, re, subprocess, symtable, sys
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
  kits["the engine"] = {*re.findall(r"\bme\.(\w+)", text(play.root / "crates/furb-agent/text/engine.py", commit))}
  those = {kit.name.removeprefix("furb-") for kit in own} or {*kits}
  return "\n".join(f"{one} and {other} both keep me.{' and me.'.join(sorted(both))}, so each changes that of the other: give it another name in one" for one, other in itertools.combinations(kits, 2) if {one, other} & those and (both := kits[one] & kits[other]))

def said(text):
  """What a file binds for others and what it reads of them, `me.x` among both."""
  def all_(one): return [one, *(inner for child in one.get_children() for inner in all_(child))]
  top, *inner = all_(symtable.symtable(text, "", "exec"))
  tree = ast.parse(text)
  mine = [one for one in ast.walk(tree) if isinstance(one, ast.Attribute) and isinstance(one.value, ast.Name) and one.value.id == "me"]
  binds = {one.get_name() for one in top.get_symbols() if one.is_assigned() or one.is_imported()} | {one.get_name() for table in inner for one in table.get_symbols() if one.is_declared_global() and one.is_assigned()}
  reads = {one.get_name() for table in [top, *inner] for one in table.get_symbols() if one.is_referenced() and (one.is_global() or table is top)}
  return binds | {f"me.{one}" for one in names(text)} | {f"me.{one.attr}" for one in mine if not isinstance(one.ctx, ast.Load)} | {f"me.{key.arg}" for one in ast.walk(tree) if isinstance(one, ast.Call) and ast.unparse(one.func) == "Me" for key in one.keywords}, reads | {f"me.{one.attr}" for one in mine if isinstance(one.ctx, ast.Load)}

def gone(was="HEAD", now=""):
  """What a commit takes out of the engine or the widgets though a kit still reads it: that kit fails in each session or window that gets both."""
  git = lambda *words: subprocess.run(["git", "-C", play.root, *words], capture_output=True, text=True).stdout
  told = []
  for own, kit in (r"crates/furb-agent/(text/engine|interpreter/\w+)\.py", "agent.py"), (r"crates/furb-client/widgets/\w+\.py", "window.py"):
    side = lambda paths: [one for one in paths.split() if re.fullmatch(rf"{own}|kits/[^/]+/{kit}", one)]
    at = lambda ref: lambda path: said(git("show", f"{ref}:{path}"))
    left = set().union(*(at(was)(one)[0] for one in side(git("diff", "--name-only", "--diff-filter=MDR", "--no-renames", was, *([now] if now else ["--cached"])))))
    if not left: continue
    all_ = side(git("ls-tree", "-r", "--name-only", now) if now else git("ls-files"))
    left -= set().union(*(at(now)(one)[0] for one in all_))
    those = {one: git("show", f"{now}:{one}") for one in all_ if one.endswith(f"/{kit}") and one[:5] == "kits/"} | {str(one / kit): text(one / kit, True) for one in play.beside()}
    told += [f"{path} reads {' and '.join(sorted(lost))}, which this commit takes away: mend it in here, or where it stands in a repository of its own commit there first a form that reads both" for path, one in those.items() if (lost := said(one)[1] & left - said(one)[0])]
  return "\n".join(told)

if __name__ == "__main__": sys.exit("\n".join(filter(None, [clashes(commit="--commit" in sys.argv), "--commit" in sys.argv and gone()])) or 0)
