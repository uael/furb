"""code() of the window colors each language and loses no sign of the text, over each file of this tree and a sample of each language that no file here has.

uv run -q --no-project -p 3.14 python -B check/inks.py

The faults take one rule out of the grammar each: every one must be seen."""
import ast, collections, functools, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[1]
WINDOW = root / "crates/furb-client/widgets/window.py"
NAMES = {"PYTHON", "SLASHED", "QUOTED", "GRAMMARS", "LANGUAGES", "python", "changed", "grammar", "code", "keeping"}
SAMPLES = [  # a text, its language, and each piece that has a color of its own
  ("fn a<'a>(x: &'a str) -> char { 'b' } // it's", "rs", "fn keyword|'b' string|// it's faint"),
  ('r#"a " // b"# /* a /* b */ c */ let', "rust", 'r#"a " // b"# string|/* a /* b */ c */ faint|let keyword'),
  ('let s = "http://x"; `a\n// b` // c', "ts", 'let keyword|"http://x" string|`a\n// b` string|// c faint'),
  ("const x = \\\\ab // c\n; // d", "zig", "const keyword|\\\\ab // c string|// d faint"),
  ('[a.b] # c\nx = "#1" # d\ny = 12', "toml", '[a.b] keyword|# c faint|"#1" string|# d faint|12 number'),
  ("echo \"a # b\" # c\ncat <<'E'\nit's\nE\nif true; then ${#x}; fi", "sh", "\"a # b\" string|# c faint|<<'E'\nit's\nE string|if keyword|then keyword|fi keyword"),
  ('{"a": [1, true]}', "json", '"a" string|1 number|true keyword'),
  ('a: "# b" # c\nit\'s: yes', "yml", 'a call|"# b" string|# c faint|s call|yes keyword'),
  ("# T\n`x # y` <!-- a\nb --> z\n```rs\nfn # a\n```\n5 a(b)", "md", "# T keyword|`x # y` string|<!-- a\nb --> faint|```rs\nfn # a\n``` string"),
  ("func a() { return `x\ny` } // z", "go", "func keyword|a call|return keyword|`x\ny` string|// z faint"),
  ("int a = 1; /* b\nc */", "c", "int keyword|1 number|/* b\nc */ faint"),
  ('let a = """\n"b"\n""" // c', "swift", 'let keyword|"""\n"b"\n""" string|// c faint'),
  ("def a = :end # b", "rb", "def keyword|# b faint"),
  ("a { color: #fff } /* b */", "css", "/* b */ faint"),
  ("def a(): '# b' # c", "py", "def keyword|a call|'# b' string|# c faint"),
  ("local a = [[x\n-- y]] -- c\n--[[ d\ne ]] f(1)", "lua", "local keyword|[[x\n-- y]] string|-- c faint|--[[ d\ne ]] faint|f call|1 number"),
  ("fn // a", "nobody", ""),
]
FAULTS = [
  ("a name of a life opens a string", r"""|'(?:\\(?:u\{\w+\}|x\w\w|.)|[^\\'\n])'", r"'\w+|r#\w+",""", r"""|'[^'\n]*'?", "","""),
  ("a comment within a comment ends the outer one", "deep += 1 if", "deep += 0 if"),
  ("a sign of a comment in a string begins one", '(?P<faint>{comment})|(?P<string>{string})', '(?P<faint>{comment}|(?://|#).*)|(?P<string>{string})'),
  ("the text before a color is lost", '[[said[at:m.start()], ""], [said', '[[said'),
  ("a language that nobody knows gets the colors of another one", "LANGUAGES.get(lang.lower())", 'LANGUAGES.get(lang.lower(), "rust")'),
]

def doors(text):
  """The names of window.py that color, with nothing else of it."""
  bound = lambda row: {row.name} if isinstance(row, ast.FunctionDef) else {one.id for one in ast.walk(row) if isinstance(one, ast.Name) and isinstance(one.ctx, ast.Store)} if isinstance(row, ast.Assign) else set()
  box = {"re": re, "functools": functools}
  exec(compile(ast.Module([row for row in ast.parse(text).body if bound(row) & NAMES], []), "window.py", "exec"), box)
  return box

def wrong(text, files):
  """What does not hold, and how many files of each language were read."""
  box, found, read = doors(text), [], collections.Counter()
  code, said = box["code"], lambda pieces: "".join(one[0] for one in pieces)
  if missing := set(box["GRAMMARS"]) - {box["LANGUAGES"].get(lang) for _, lang, _ in SAMPLES}: found.append(f"no sample for {missing}")
  for sample, lang, want in SAMPLES:
    got = code(sample, lang)
    if said(got) != sample: found.append(f"{lang}: the pieces are not the text: {got}")
    if (inks := "|".join(f"{one[0]} {one[1]}" for one in got if one[1])) != want: found.append(f"{lang}: {inks!r} and not {want!r}")
  for path in files:
    read[lang := path.suffix[1:]] += 1
    if said(code(whole := path.read_text(), lang)) != whole: found.append(f"{path}: the pieces are not the text")
  return found, read

if __name__ == "__main__":
  window = WINDOW.read_text()
  known = doors(window)["LANGUAGES"]
  files = [path for one in subprocess.run(["git", "ls-files"], cwd=root, stdout=subprocess.PIPE, text=True).stdout.splitlines() if (path := root / one).suffix[1:] in known and path.is_file()]
  bad, read = wrong(window, files)
  if len(read) < 4: bad.append(f"it read files of {len(read)} languages alone")
  for name, old, new in FAULTS:
    if window.count(old) != 1: bad.append(f"no fault is planted: {old!r} stands {window.count(old)} times in window.py")
    elif not wrong(window.replace(old, new), [])[0]: bad.append(f"NOT SEEN: {name}")
  print(*bad[:12], f"{len(SAMPLES)} samples, {sum(read.values())} files of {len(read)} languages, {len(FAULTS)} planted faults: {len(bad)} faults", sep="\n")
  sys.exit(bool(bad))
