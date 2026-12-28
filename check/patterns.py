"""No regular expression of the window runs on for ever. One whose parts can take the same sign in two ways tries each of them once a text does not end: 34 line ends in an unfinished answer took all that a frame may compute, and the window ended with a red line.
No play sees that before such a text comes, and no count of steps in Python, since one call of `re` holds them all.

uv run -q --no-project -p 3.14 python -B check/patterns.py [FILE ..]    those of the widgets, of the colors of each language and of each kits/*/window.py, or those of these files

Each is played, with and without re.S, on texts that begin a string, a list or a table and never end it. The control is the pattern that did it."""
import ast, concurrent.futures, multiprocessing, pathlib, re, signal, sys, warnings
import inks

root = pathlib.Path(__file__).resolve().parents[1]
MOST = 0.25  # seconds of the processor for one text of LONG signs: a good pattern takes some microseconds
LONG = 400
BEGINS = ["", 'say("""', "say('", 'x = "', "`", "[", "(", "| ", "**", "http://"]
AGAIN = ["a\\n b ", "\\", "a ", "a", '"', "'", "`", "(", "[", "*", "_ ", " ", "\n", "a/", "1", "- ", "| a ", "a.b,"]
TEXTS = [begin + (again * LONG)[:LONG] + end for begin in BEGINS for again in AGAIN for end in ("", "!")]
CONTROL = r"""say\((\"\"\"|\')(?:\\.|(?!\1).)*\1"""

class Late(Exception): pass
def late(*_): raise Late

def slow(form):
  """The first text on which a pattern takes too long, or nothing."""
  signal.signal(signal.SIGVTALRM, late)
  for flags in 0, re.S:
    find = re.compile(form, flags)
    for text in TEXTS:
      for way in (find.search, find.match, find.fullmatch):
        signal.setitimer(signal.ITIMER_VIRTUAL, MOST)
        try: way(text)
        except Late: return text
        finally: signal.setitimer(signal.ITIMER_VIRTUAL, 0)

def patterns(text):
  """Each constant text that is a pattern with something that repeats: where none is one, it does no harm to play it."""
  for one in ast.walk(ast.parse(text)):
    if isinstance(one, ast.Constant) and isinstance(one.value, str) and re.search(r"[)\].][*+{]", one.value):
      try: re.compile(one.value)
      except (re.error, OverflowError): continue
      yield one.lineno, one.value

if __name__ == "__main__":
  warnings.simplefilter("ignore")
  if not slow(CONTROL): sys.exit("FAULT the control is not seen: a pattern that takes a backslash in two ways")
  files, seen, faults = [pathlib.Path(one).resolve() for one in sys.argv[1:]] or sorted([*root.glob("crates/furb-client/widgets/*.py"), *root.glob("kits/*/window.py")]), {}, []
  for path in files:
    for line, form in patterns(path.read_text()): seen.setdefault(form, f"{path.name if root not in path.parents else path.relative_to(root)}:{line}")
  if len(sys.argv) < 2:
    if len(seen) < 60: sys.exit(f"FAULT only {len(seen)} patterns were found in {len(files)} files, so this judges nothing")
    box = inks.doors(inks.WINDOW.read_text())  # they are joined from pieces, so no constant text holds one
    seen |= {box["grammar"](lang).pattern: f"the colors of {lang}" for lang in box["GRAMMARS"]}
  with concurrent.futures.ProcessPoolExecutor(mp_context=multiprocessing.get_context("fork")) as pool:  # 10 s of one core took 120 on a busy machine
    for (form, place), text in zip(seen.items(), pool.map(slow, seen)):
      if text: faults.append(f"FAULT {place} runs on for ever on {text[:24]!r}..: {form[:120]!r}. Let no two of its parts take the same sign")
  print("\n".join(faults) or f"{len(seen)} patterns of {len(files)} files end on {len(TEXTS)} texts each, and the control is seen")
  sys.exit(bool(faults))
