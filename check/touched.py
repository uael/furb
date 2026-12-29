"""touched.py: which laws of its check.py a kit plays. Both provers ask it, kit.prove() and play.prove(), so each check.py takes the same words:

  check.py            the laws that the open diff of the kit touches, and what it left out. All of them where nothing is open, as at GitHub and in an install
  check.py --all      all, whatever is open, as check/wall.py plays them
  check.py LAW ..     these alone
  check.py --once     each law once, and of its faults only that their place stands: for a push

A definition that changed touches each law that calls it or plants its fault in it, else those of who calls it, and a line of check.py the law in which it stands."""
import ast, os, pathlib, re, subprocess, sys

for how in {"--all", "--once"} & {*sys.argv}: sys.argv.remove(how); os.environ["ALL_LAWS"] = how[2:]  # before a check.py reads its own words, and for each process that it begins
if "--help" in sys.argv: sys.exit(sys.modules["__main__"].__doc__)  # for each program that plays, since all of them come by here
KNOWN, ONCE = set(), os.environ.get("ALL_LAWS") == "once"

def opened(kit):
  """{file: (its text at the last commit, its lines that are open)}. A folder that no repository holds has none."""
  git = lambda *words: subprocess.run(["git", "-C", str(kit), *words], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True, errors="replace").stdout
  found = {name: {*range(1, 9999)} for name in git("ls-files", "-o", "--exclude-standard").splitlines()}
  for row in git("diff", "-U0", "--no-ext-diff", "--dst-prefix=b/", "--relative", "HEAD").splitlines():
    if row[:6] in ("+++ b/", "+++ /d"): lines = found.setdefault(row[6:], set())
    elif at := re.match(r"@@ \S+ \+(\d+)(?:,(\d+))?", row): lines |= {*range(int(at[1]), int(at[1]) + max(1, int(at[2] or 1)))}
  # of a file that went git says /dev/null, which is none here
  return {name: (git("show", f"HEAD:./{name}"), lines) for name, lines in found.items() if (kit / name).is_file() and not name.endswith(".md")}

def pieces(text):
  """Each definition of a file, those in a class too, as (first line, last line, what a law calls it by)."""
  for node in ast.parse(text).body:
    for one in node.body if isinstance(node, ast.ClassDef) else [node]:
      name = getattr(one, "name", "") or next((at.id for at in getattr(one, "targets", ()) if isinstance(at, ast.Name)), "")
      yield min([one.lineno, *(at.lineno for at in getattr(one, "decorator_list", ()))]), one.end_lineno, node.name if name[:2] == "__" and node is not one else name

def chosen(kit, laws):
  """The names of those that play, of {name: (its words, [(old, new) of each fault])}."""
  kit, asked = pathlib.Path(kit).expanduser().resolve(), [one for one in sys.argv[1:] if one[0] != "-"]
  KNOWN.update(laws)
  if asked and not KNOWN & {*asked} and laws and (sys._getframe(1).f_globals["__name__"] == "play" or "play" not in sys.modules): sys.exit(f"no law here has the name {' '.join(asked)}: {', '.join(laws)}")
  if ONCE and not asked:
    said = "\0".join(one.read_text(errors="replace") for one in {*kit.rglob("*.*"), *kit.parent.glob("*/*.py")} if one.suffix in (".py", ".html", ".js", ".sh") and one.name != "check.py")
    if gone := [old for _, faults in laws.values() for old, _ in faults if old not in said]: sys.exit(f"No fault can be planted where these stood: {gone}")
    return [*{words: name for name, (words, _) in laws.items()}.values()]  # a story stands there once for each of its faults
  if asked or "ALL_LAWS" in os.environ or not (files := opened(kit)): return [name for name in laws if not asked or name in asked]
  those, loose = set(), []
  for file, (was, lines) in files.items():
    text, own = (kit / file).read_text(errors="replace"), file == "check.py"
    those |= {name for name, (_, faults) in laws.items() if not own and any(old in was and old not in text for old, _ in faults)}  # its fault can be planted no more
    rows = text.split("\n")
    parts = [(first, last, name, "\n".join(rows[first - 1:last])) for first, last, name in (pieces(text) if file.endswith(".py") else [(1, 9999, "")])]
    said = [one.value for one in ast.walk(ast.parse(text)) if isinstance(one, ast.Constant) and isinstance(one.value, str) and len(one.value) > 5 and lines & {*range(one.lineno, one.end_lineno + 1)}] if own else []
    held = {name for name, (words, faults) in laws.items() if any(one in "\0".join([words, *(at for fault in faults for at in fault)]) for one in said)}
    for first, last, name, code in parts:
      if not (here := lines & {*range(first, last + 1)}): continue
      more, names, codes = {name} - {""}, set(), [code]
      while True:  # what no law touches by itself is judged by who calls it
        names |= more
        calls = re.compile(rf"\b({'|'.join(map(re.escape, names)) or '(?!)'})\b").search
        by = {law for law, (words, faults) in laws.items() if calls(words) or not own and any(old in one for old, _ in faults for one in codes)}
        if by or own and held or not (more := {other for *_, other, its in parts if other and other not in names and calls(its)}): break
        codes = [its for *_, other, its in parts if other in more]
      if not by and not (own and held): loose.append(f"{file}:{min(here)} {name}".strip())
      those |= by
    those |= held
  if not those and laws and any(one[:8] != "check.py" for one in loose): those.add(next(iter(laws)))  # it shows at least that the kit still loads
  left = [name for name in laws if name not in those]
  print(f"{len(those)} of {len(laws)} laws play, by what is open." + f" Left out: {', '.join(left)}. --all plays them." * bool(left) + f" No law here calls or breaks {', '.join(loose[:9])}." * bool(loose), flush=True)
  return [name for name in laws if name in those]
