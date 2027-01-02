"""Nothing new in a widget or a kit counts on a terminal, so any face can draw it.

uv run -q --no-project -p 3.14 python -B check/faces.py [COMMIT]    each count that rose since HEAD or this commit, and what says the same for every face

A new file begins at 0, but for what left another one in the same change."""
import ast, collections, io, pathlib, re, subprocess, sys, tarfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
PLACES = "crates/furb-client/widgets/*.py", "kits/*/window.py"
KINDS = {
  "a sign as an icon": 'icon("failed") names it, and a new one gets its name in ICONS of window.py. keyed() draws a key',
  "a line, a bar or a ground made of signs": "plate(), box(), parted(), rim(), table() or picture() draws it",
  "a sign or a blank that is repeated": "w= of a text in a row() takes that room, and grow=True what is left",
  "a column made of blanks": "w= of a text in a row(), right= or table() keeps a column",
  "a width counted by len()": "cut=True, w= and right= let who draws measure it, and measured() counts a piece",
  "an escape": "picture() draws an image, and a look by its name an ink",
  "a color by its number": "take a look by its name, so it fits each paper",
}
DRAWS = re.compile("[\u2500-\u259f\u2800-\u28ff\u25b0\u25b1]")
ICON = re.compile("[\u2190-\u21ff\u2300-\u23ff\u25a0-\u25ff\u2600-\u27bf]")
NAMES = {"ICONS", "SPIN", "keyed", "rim", "beam", "curve"}  # where a sign gets its name, a key its look, a card its edge and a number its height
PLANT = '''"""A docstring may show ✗ and ─."""
def planted(rows):
  text("✗ failed"); text("▄"); text("." + " " * 9); text("a".ljust(9)); sum(len(one) for one in rows); text("\\x1b[1m"); text("a", "#aabbcc")
'''

def found(text):
  """What only a terminal can mean in a file, as (kind, line, its words)."""
  tree, passed = ast.parse(text), set()
  for node in ast.walk(tree):
    named = getattr(node, "name", "") or getattr(getattr(node.targets[0], "value", node.targets[0]), "id", "") if isinstance(node, (ast.FunctionDef, ast.Assign)) else ""
    if named in NAMES: passed |= {id(one) for one in ast.walk(node)}
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant): passed.add(id(node.value))
  code = {id(one) for node in ast.walk(tree) if isinstance(node, ast.Call) and any(ast.unparse(each) == "role='code'" for each in node.keywords) for one in ast.walk(node)}  # each face draws it in letters of one width
  for node in ast.walk(tree):
    if id(node) in passed: continue
    match node:
      case ast.Constant(value=str(said)):
        for kind, seen in (("an escape", "\x1b" in said or "\U0010eeee" in said), ("a color by its number", re.search(r"#[0-9a-fA-F]{6}\b", said)), ("a line, a bar or a ground made of signs", DRAWS.search(said)), ("a sign as an icon", ICON.search(said))):
          if seen: yield kind, node.lineno, ascii(said) if kind == "an escape" else repr(said)
      case ast.BinOp(op=ast.Mult(), left=one, right=other) if any(isinstance(it, ast.Constant) and isinstance(it.value, str) and len(it.value) == 1 and (it.value == " " or DRAWS.match(it.value)) for it in (one, other)):
        yield "a sign or a blank that is repeated", node.lineno, ast.unparse(node)
      case ast.Call(func=ast.Attribute(attr="ljust" | "rjust" | "center")): yield "a column made of blanks", node.lineno, ast.unparse(node)
      case ast.FormattedValue(format_spec=ast.JoinedStr() as spec) if id(node) not in code and re.search(r"[<>^]", ast.unparse(spec)): yield "a column made of blanks", node.lineno, ast.unparse(node)
      case ast.Call(func=ast.Name(id="sum")) if "len(" in ast.unparse(node): yield "a width counted by len()", node.lineno, ast.unparse(node)

def risen(before, now):
  old, new = ({path: collections.defaultdict(collections.Counter) for path in now | before} for _ in range(2))
  for held, texts in ((old, before), (new, now)):
    for path, text in texts.items():
      for kind, _, words in found(text): held[path][kind][words] += 1
  for kind in KINDS:
    left = sum((old[path][kind] - new[path][kind] for path in old), collections.Counter())
    for path in now:
      came = new[path][kind] - old[path][kind]
      moved = came & (left - (old[path][kind] - new[path][kind]))
      left -= moved
      more = new[path][kind].total() - old[path][kind].total() - moved.total()
      if more > 0:
        fresh = came - moved
        lines = [(line, words) for one, line, words in found(now[path]) if one == kind and fresh[words]]
        yield f"{path}:{lines[0][0]}  {more} more of {kind} than before: {', '.join(dict.fromkeys(words[:60] for _, words in lines[:4]))}. Instead, {KINDS[kind]}"

def held(rev):
  whole = subprocess.run(["git", "archive", "--format=tar", rev, "crates", "kits"], cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout
  with tarfile.open(fileobj=io.BytesIO(whole)) as tar: return {one.name: tar.extractfile(one).read().decode() for one in tar if one.isfile() and any(pathlib.PurePath(one.name).full_match(place) for place in PLACES)}

def main():
  now = {str(path.relative_to(ROOT)): path.read_text() for place in PLACES for path in sorted(ROOT.glob(place))}
  if len(now) < 8: sys.exit(f"FAULT only {len(now)} files were found, so this judges nothing")
  before = held(next(iter(sys.argv[1:]), "HEAD"))
  bad, kit = [*risen(*({path: text for path, text in one.items() if before.get(path) != now.get(path)} for one in (before, now)))], {"kits/planted/window.py": PLANT}
  if missed := [kind for kind in KINDS if not any(f" of {kind} than" in one for one in risen({}, kit))]: bad.append(f"NOT SEEN: {', '.join(missed)} in a new kit")
  if [*found('text(a, lead=f"{n:>5}", role="code")')]: bad.append("the judge refuses the numbers beside code")
  if [*risen({"kits/old/window.py": PLANT}, kit)] or [*risen(kit, kit)]: bad.append("the judge refuses what only moved, or what stood before")
  print(*bad[:20], f"{sum(before.get(path) != text for path, text in now.items())} of {len(now)} files of the window differ from that commit, {len(bad)} faults. {len(KINDS)} planted ones were refused", sep="\n")
  sys.exit(bool(bad))

if __name__ == "__main__": main()
