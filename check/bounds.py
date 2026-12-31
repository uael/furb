"""The bounds of furb, and how each is counted. main alone moves what stands here, by the word of the owner of furb, and within it weighs a size again in given.toml.
So git takes a change of what judges, ALONE, only by itself and only once `git config furb.bounds` holds its word(), which main sets by hand. GitHub names each bound that moved, however it came in.
What is counted is what git holds, so a file that is moved, renamed or split is counted where it lands, and one that fits no area takes from the reserve.

bounds.py                what each area holds now, with the files that are not committed yet
bounds.py --commit       what is about to be committed, as check/hooks/pre-commit asks: a commit that adds above a bound is refused, one that takes away never
bounds.py --range A..B   each commit of a push, as GitHub asks
bounds.py --kits [DIR ..]  each kit with a repository of its own, by the same count: those beside this tree, or these. Its license and its README are left out"""
# /// script
# requires-python = ">=3.11"
# dependencies = ["tiktoken", "python-minifier==3.4.0"]
# ///
import ast, collections, functools, hashlib, pathlib, python_minifier, re, subprocess, sys, tiktoken, tomllib

TOKENS, LINES = 1_039_285, 27_555  # what an agent reads, so every file of the repository but UNREAD, and all code that ships, its kits too: 25,200, and 2,400 for the apps alone
UNREAD = r"(.*/)?[^/]+\.lock$|(LICENSE|README\.md|CONTRIBUTING\.md)$|docs/(?!(.*/)?AGENTS\.md$|design\.md$|(?!site/).*\.py$)"  # lists that a program writes, and what people read, with the program that makes their site: the owner of furb wants no page of it short for a bound
ENGINE, KERNEL, KIT, OUTER = 4_000, 2_300, 1_000, 6_000  # tokens: crates/furb-agent/text whole and each other Python of furb-agent, both minified, what an agent reads of one kit, and the most that main may give the engine
AREAS = {  # tokens of all files with their tests, lines that ship, and whose files these are: the first pattern that fits takes a file
  "texts": (300_000, 0, r"(.*/)?(AGENTS|CLAUDE)\.md$|docs/|\.agents/|kits/[^/]+/skills/"),
  "proofs": (200_000, 0, r"check/|\.github/"),
  "models": (30_000, 0, r"kits/(providers|claude|codex|openai)/|kits/PROVIDER\.md$"),
  "tui": (130_000, 7_500, r"crates/furb-(client|tui)/|kits/[^/]+/window\.py$"),
  "engine": (25_000, 450, r"crates/furb-agent/(text/|interpreter/|needs\.md$|check\.py$)|kits/(agents|compact|rules|skills)/|kits/README\.md$"),
  "apps": (0, 2_300, r"apps/"),
  "daemon": (160_000, 9_000, r"crates/|Cargo\.|\.cargo/|rust"),
}
OWN = 10_000  # tokens of a kit in a repository of its own. Only a person gives one more, in its kit.toml: size = { tokens = 12000, why = ".." }
REST = "reserve"  # what no area has: main gives of it in check/given.toml, and the wholes stay
ALONE = r"check/(bounds\.py$|hooks/|given\.toml$)"
CODE, TEST, WIDE = r".*\.(rs|py|js|ts|tsx|swift|kt|c|h|sh|html|css|sql)$", r"(.*/)?(check|tests|benches|skills)/(?!agent\.py|window\.py)|(.*/)?check\.py$", 140

code = tiktoken.get_encoding("o200k_base")
def git(*words, input=None): return subprocess.run(["git", *words], input=input, capture_output=True, check=True).stdout

def tree(rev=""):
  """Each file of a commit, or of what is about to be one, by its path."""
  rows = [row.split("\t", 1) for row in git(*(["ls-tree", "-rz", rev] if rev else ["ls-files", "-sz"])).decode().split("\0") if row]
  ids = {path: next(word for word in head.split() if len(word) >= 40) for head, path in rows}
  if parts := [path for head, path in rows if head.startswith("160000")]: sys.exit(f"REFUSED: {parts} is another repository, which nothing counts")
  got, at, files = git("cat-file", "--batch", input="\n".join(ids.values()).encode()), 0, {}
  for path in ids:
    end = got.index(b"\n", at)
    size = int(got[at:end].split()[-1])
    files[path], at = got[end + 1:end + 1 + size], end + size + 2
  return files

def lying(at="."):
  """Each file that git holds or would take, as it lies in a folder."""
  names = git("-C", at, "ls-files", "-coz", "--exclude-standard").decode().split("\0")
  return {path: file.read_bytes() for path in names if path and (file := pathlib.Path(at, path)).is_file()}

def ships(path, text):
  """The lines that ship: neither blank nor of a test. Comments count, and a line counts as often as it fills 140 characters."""
  if not re.match(CODE, path) or re.match(TEST, path): return 0
  total, test = 0, None
  for row in text.splitlines():
    pad = row[:len(row) - len(row.lstrip())]
    if test is None and path.endswith(".rs") and row.strip().startswith("#[cfg(test)]"): test = pad
    elif test is not None:
      if pad == test and re.search(r"^\s*\}|;\s*$", row): test = None
    elif row.strip(): total += -(-len(row) // WIDE)
  return total

def face(text):
  """What an agent reads of a kit: its docstring, and the head and the docstring of each def that has one."""
  def heads(node):
    for one in node.body:
      if isinstance(one, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and one.name[0] != "_" and (says := ast.get_docstring(one)):
        one.body, one.decorator_list = [ast.Expr(ast.Constant(says)), *(heads(one) if isinstance(one, ast.ClassDef) else ())], []
        yield one
  try: whole = ast.parse(text)
  except SyntaxError: return text
  return ast.unparse(ast.Module([ast.Expr(ast.Constant(ast.get_docstring(whole) or "")), *heads(whole)], []))

@functools.cache
def small(text):
  """Python as a model reads the engine: minified, with each name and docstring."""
  head, mark, setup = text.partition("\n# My setup")  # what an agent reads as his own first program stands there as it is written
  try: return python_minifier.minify(head, remove_literal_statements=False, rename_globals=False, hoist_literals=False).strip() + "\n" * bool(mark) + mark + setup.rstrip()
  except SyntaxError: return text

@functools.cache
def measured(path, raw):
  """Its tokens, its lines that ship, the tokens that an agent reads of it, and its tokens when it is minified."""
  tokens = lambda text: len(code.encode_ordinary(text))
  try: text = raw.decode()
  except UnicodeDecodeError:
    size = 0 if re.search(r"\.(png|webp|jpe?g|gif|woff2)$", path) else len(raw) // 4  # nobody reads an image as text, and what decodes counts whatever its name says
    return size, 0, 0, size
  return tokens(text), ships(path, text), tokens(face(text)) if re.match(r"kits/[^/]+/agent\.py$", path) else 0, tokens(small(text)) if re.match(r"crates/furb-agent/.*\.py$", path) else tokens(text)

def held(files):
  """What each bound counts, file by file."""
  all_ = collections.defaultdict(dict)
  for path, raw in files.items():
    if re.match(UNREAD, path): continue
    tokens, lines, read, least = measured(path, raw)
    if path.endswith(".min.py") and raw.decode().strip() == small(files.get(path[:-7] + ".py", b"").decode()): lines = least = 0  # made from the file beside it, which counts
    area = next((name for name, (*_, those) in AREAS.items() if re.match(those, path)), REST)
    all_["all, tokens"][path] = all_[f"{area}, tokens"][path] = tokens
    if lines: all_["all, lines"][path] = all_[f"{area if area in AREAS and AREAS[area][1] else REST}, lines"][path] = lines
    if read: all_[f"kit {path.split('/')[1]}, tokens that an agent reads"][path] = read
    if re.match(r"crates/furb-agent/text/(?!AGENTS\.md$)", path): all_["engine whole, tokens"][path] = least
    elif re.match(r"crates/furb-agent/.*\.py$", path) and not re.match(TEST, path): all_["kernel whole, tokens"][path] = least
  return all_

def bounds(files):
  given = tomllib.loads(files.get("check/given.toml", b"").decode())
  size = {"engine": ENGINE, "kernel": KERNEL, "kit": KIT} | (moved := given.pop("sizes", {}))
  if moved and not moved.get("why") or size["engine"] > OUTER: sys.exit(f"REFUSED: [sizes] of check/given.toml says why, and the engine has at most {OUTER:,} tokens")
  most = collections.defaultdict(lambda: size["kit"], {"all, tokens": TOKENS, "all, lines": LINES, "engine whole, tokens": size["engine"], "kernel whole, tokens": size["kernel"]})
  if strange := given.keys() - AREAS.keys(): sys.exit(f"REFUSED: check/given.toml names {strange}, and the areas are {[*AREAS]}")
  for at, (kind, whole) in enumerate((("tokens", TOKENS), ("lines", LINES))):
    for area, numbers in AREAS.items():
      if numbers[at] or kind in given.get(area, {}): most[f"{area}, {kind}"] = numbers[at] + given.get(area, {}).get(kind, 0)
    most[f"{REST}, {kind}"] = whole - sum(most[f"{area}, {kind}"] for area in AREAS if f"{area}, {kind}" in most)
  return most

def kits(folders):
  """Tells what each of these kits holds, and gives what is wrong."""
  if not folders: yield "no folder furb-NAME with a kit.toml stands beside this tree, so nothing was counted"
  for at in map(pathlib.Path, folders):
    name, files = at.resolve().name.removeprefix("furb-"), {path: raw for path, raw in lying(at).items() if path not in ("LICENSE", "README.md")}
    if "kit.toml" not in files: yield f"{at} holds no kit"; continue
    own, (tokens, _, read, _) = tomllib.loads(files["kit.toml"].decode()).get("size", {}), map(sum, zip(*(measured(f"kits/{name}/{path}", raw) for path, raw in files.items())))
    most = own.get("tokens", OWN)
    print(f"{tokens:>9,} of {most:>7,}  {name}, tokens. An agent reads {read:,}" + f". {own.get('why')}" * bool(own))
    if own and not own.get("why"): yield f"{name}: size in its kit.toml says no why"
    if tokens > most: yield f"{name}: {tokens:,} of {most:,} tokens. Find a simpler idea or take something out. Only a person gives more, in its kit.toml: size = {{ tokens = .., why = \"..\" }}"
    if read > KIT: yield f"{name}: an agent reads {read:,} of {KIT:,} tokens"

def judges(now, before): return sorted(path for path in {*now, *before} if re.match(ALONE, path) and now.get(path) != before.get(path))

def word(files): return hashlib.sha256(b"\0".join(part for path in sorted(files) if re.match(ALONE, path) for part in (path.encode(), files[path]))).hexdigest()[:12]

@functools.cache
def version(raw):
  """check/bounds.py as a commit holds it. It judges that commit, so an area can get another name."""
  space = {"__name__": "bounds"}
  exec(raw, space)
  return space

def moved(now, before):
  """What a change of the judges lets in: each bound that is larger or gone, or counts less of the same files, and each other hook."""
  if not (those := judges(now, before)): return
  new, old = (version(files["check/bounds.py"]) for files in (now, before))
  most, was, counts, counted = new["bounds"](now), old["bounds"](before), new["held"](now), old["held"](now)
  for name in [*was, "kit, tokens that an agent reads"]:
    if name not in most and name[:3] != "kit": yield f"{name}: {was[name]:,} to no bound"
    elif most[name] > was[name]: yield f"{name}: {was[name]:,} to {most[name]:,}"
  for name, parts in counted.items():
    if (less := sum(parts.values()) - sum(counts.get(name, {}).values())) > 0: yield f"{name}: {less:,} less are counted of the same files"
  yield from (f"{path} is another one" for path in those if "/hooks/" in path)

def judged(now, before):
  """Each bound that this change goes above, with the files that grew."""
  rules = version(raw := now["check/bounds.py"])
  new, old, most, was = rules["held"](now), rules["held"](before), rules["bounds"](now), version(before.get("check/bounds.py", raw))["bounds"](before)
  for name, parts in new.items():
    total = sum(parts.values())
    if total > most[name] and (total > sum(old[name].values()) or most[name] < was[name]):
      grew = sorted(((n - old[name].get(path, 0), path) for path, n in parts.items()), reverse=True)[:5]
      yield f"{name}: {total:,} of {most[name]:,}. It grew by " + ", ".join(f"{n} in {path}" for n, path in grew if n > 0) + ". Find a simpler idea, or tell main which power does not fit and what it costs"
  touched, alone = {path for path in {*now, *before} if now.get(path) != before.get(path)}, {*judges(now, before)}
  if alone and touched - alone: yield f"{', '.join(sorted(alone))} may change only by itself, and here comes {', '.join(sorted(touched - alone)[:5])} too"

if __name__ == "__main__":
  match sys.argv[1:]:
    case ["--commit"]:
      now, before = tree(), tree("HEAD")
      faults = [*judged(now, before)]
      if judges(now, before) and "check/bounds.py" in before and word(now) != subprocess.run(["git", "config", "furb.bounds"], capture_output=True, text=True).stdout.strip():
        faults.append(f"only main changes what judges everybody, and here moves {'; '.join(moved(now, before)) or 'no number'}. Tell main what does not fit and what it costs. It lets in this change alone, by `git config furb.bounds {word(now)}` right before the commit")
    case ["--range", span]:
      faults = []
      for one in git("rev-list", "--reverse", span).decode().split():
        now, before = tree(one), tree(f"{one}^")
        faults += [f"{one[:9]} {why}" for why in judged(now, before)]
        for what in moved(now, before): print(f"MOVED by {git('show', '-s', '--format=%h %s', one).decode().strip()}: {what}")
    case ["--kits", *those]: faults = [*kits(those or sorted(one.parent for one in pathlib.Path(__file__).resolve().parents[2].glob("furb-*/kit.toml")))]
    case _:
      files = lying()
      most, faults = bounds(files), []
      for name, parts in sorted(held(files).items()):
        total = sum(parts.values())
        print(f"{total:>9,} of {most[name]:>7,}  {name}" + "  ABOVE" * (total > most[name]))
        faults += [name] * (total > most[name])
  if faults: sys.exit("REFUSED: " + "\nREFUSED: ".join(faults))
