"""The hygiene laws, which AGENTS.md says: the contract and the suite agree, sentence for sentence."""

import ast
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path

import pytest
from crates.xtask.python.tokens import BUDGET, DOCTRINE, KITS, QUOTE, doctrine_tokens, engine_tokens, kits_told, tokens

from conftest import born, definitions, life, sown
from furb import checkpoint, engine
from furb.engine import Refused
from furb_monty import _monty
from furb_monty._monty import SYSTEM

PY = Path(engine.__file__)
PYI = PY.with_suffix(".pyi")
TESTS = PYI.parents[2] / "tests"
SKILLS = TESTS.parent / ".agents" / "skills"
# The contract of the engine, the contract of its checkpointer and the contract of each kit, official or of the
# project, each with the folder of its suite.
PROJECT = TESTS.parent / ".furb" / "skills"
CONTRACTS = {
  PYI: TESTS,
  PY.with_name("checkpoint.pyi"): TESTS / "checkpoint",
  **{one: one.parent / "test" for one in sorted([*SKILLS.glob("*/*.pyi"), *PROJECT.glob("*/*.pyi")])},
}
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
SCOPE = (ast.Module, ast.ClassDef, ast.Lambda, ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp, *DEFS)


def normal(sentence: str) -> str:
  return re.sub(r"\s+", " ", sentence).strip()


def defs(tree: ast.Module) -> dict[str, list[str]]:
  """Every definition by its dotted name, with its sentences; overloads of one name share it."""
  out: dict[str, list[str]] = {}
  for i, node in enumerate(tree.body):
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
      out.setdefault(node.name, []).extend(sentences(ast.get_docstring(node, clean=True)))
    elif isinstance(node, ast.ClassDef):
      out.setdefault(node.name, []).extend(sentences(ast.get_docstring(node, clean=True)))
      for member in node.body:
        if (
          isinstance(member, ast.FunctionDef | ast.AsyncFunctionDef)
          and member.name != "__init__"
          and not property_(member)
        ):
          out.setdefault(f"{node.name}.{member.name}", []).extend(sentences(ast.get_docstring(member, clean=True)))
    elif isinstance(node, ast.AnnAssign | ast.Assign | ast.TypeAlias):
      after = tree.body[i + 1] if i + 1 < len(tree.body) else None
      doc = after.value.value if isinstance(after, ast.Expr) and isinstance(after.value, ast.Constant) else None
      for name in globals_of(node):
        out.setdefault(name, []).extend(sentences(doc if isinstance(doc, str) else None))
  return out


def property_(member: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
  return any(isinstance(d, ast.Name) and d.id == "property" for d in member.decorator_list)


def globals_of(node: ast.AnnAssign | ast.Assign | ast.TypeAlias) -> list[str]:
  targets = (
    node.targets if isinstance(node, ast.Assign) else [node.target if isinstance(node, ast.AnnAssign) else node.name]
  )
  return [target.id for target in targets if isinstance(target, ast.Name)]


def sentences(doc: str | None) -> list[str]:
  return [normal(line) for line in (doc or "").splitlines() if line.strip()]


def file_of(name: str, taken: set[str], tests: Path) -> Path:
  """test_<name>.py for a function, a class or a global, test_<class>_<method>.py for a method, in lower case, dunders bare.

  A class whose lower-case name is another definition's, Bash beside bash or Head beside HEAD, has test_<class>_shape.py.
  """
  parts = [part.strip("_").lower() for part in name.split(".")]
  if "." not in name and name[0].isupper() and not name.isupper() and parts[0] in taken:
    parts.append("shape")
  return tests / ("test_" + "_".join(parts) + ".py")


def taken_by_others(named: dict[str, list[str]]) -> set[str]:
  """The lower-case names of the top-level definitions that are not classes."""
  return {name.lower() for name in named if "." not in name and not (name[0].isupper() and not name.isupper())}


def carried_by(path: Path) -> list[str]:
  tree = ast.parse(path.read_text(encoding="utf-8"))
  return [
    normal(ast.get_docstring(node, clean=True) or "")
    for node in ast.walk(tree)
    if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test_")
  ]


def suite(tests: Path) -> dict[Path, list[str]]:
  here = Path(__file__)
  return {p: carried_by(p) for p in sorted(tests.glob("test_*.py")) if p != here}


def test_every_sentence_has_one_test_in_the_file_of_its_definition() -> None:
  missing = []
  for contract, tests in CONTRACTS.items():
    carried = suite(tests)
    named = defs(ast.parse(contract.read_text(encoding="utf-8")))
    taken = taken_by_others(named)
    for name, said in named.items():
      counts = Counter(carried.get(file_of(name, taken, tests), []))
      missing.extend((contract.name, name, s, counts[s]) for s in said if counts[s] != 1)
  assert missing == []


def test_every_test_carries_a_sentence_of_the_contract() -> None:
  stray = []
  for contract, tests in CONTRACTS.items():
    named = defs(ast.parse(contract.read_text(encoding="utf-8")))
    taken = taken_by_others(named)
    said = {(file_of(name, taken, tests), s) for name, lines in named.items() for s in lines}
    stray.extend((p.name, s) for p, docs in suite(tests).items() for s in docs if (p, s) not in said)
  assert stray == []


def test_every_definition_has_a_file_and_a_sentence() -> None:
  for contract, tests in CONTRACTS.items():
    named = defs(ast.parse(contract.read_text(encoding="utf-8")))
    taken = taken_by_others(named)
    files = {name: file_of(name, taken, tests) for name in named}
    shared = Counter(files.values())
    assert [name for name, path in files.items() if shared[path] > 1] == []
    assert [name for name, path in files.items() if not path.exists()] == []
    assert [name for name, said in named.items() if not said] == []


def test_the_module_docstring_is_empty() -> None:
  for contract in CONTRACTS:
    assert ast.get_docstring(ast.parse(contract.read_text(encoding="utf-8"))) is None


def test_every_name_of_the_policy_line_is_defined_in_the_contract() -> None:
  tree = ast.parse(PYI.read_text(encoding="utf-8"))
  lines = [
    n.value.value
    for n in tree.body
    if isinstance(n, ast.Expr)
    and isinstance(n.value, ast.Constant)
    and isinstance(n.value.value, str)
    and n.value.value.startswith("A minor may change the default of each policy:")
  ]
  assert len(lines) == 1
  named = re.findall(r"[A-Z][A-Z_]*[A-Z]", lines[0].split(":", 1)[1].split(".", 1)[0])
  assert named
  assert [name for name in named if name not in defs(tree)] == []


def test_the_engine_fits_the_window_it_is_meant_to_be_read_in() -> None:
  spent = engine_tokens(SYSTEM)
  assert spent < BUDGET, f"the engine the model reads costs {spent} tokens, over the {BUDGET} budget"


def test_the_doctrine_fits_the_window_it_is_meant_to_be_read_in() -> None:
  spent = doctrine_tokens()
  assert spent <= DOCTRINE, f"the doctrine costs {spent} tokens, over the {DOCTRINE} budget"


def test_the_default_kits_fit_the_window_they_are_meant_to_be_read_in() -> None:
  spent = {name: tokens(text) for name, text in kits_told().items()}
  assert sum(spent.values()) <= KITS, f"the default kits tell {spent} tokens, over the {KITS} budget"


def test_no_long_line_of_the_setup_stands_in_two_places() -> None:
  """Each chain reads the doctrine and what each default kit says of itself, so a long line in two of them is read twice."""
  told = {"the doctrine": QUOTE, **kits_told()}
  places: dict[str, list[str]] = {}
  for name, text in told.items():
    for line in text.splitlines():
      if len(line) >= 80:
        places.setdefault(line, []).append(name)
  assert {line: names for line, names in places.items() if len(names) > 1} == {}


def test_the_doctrine_lets_a_word_await_an_act_that_an_earlier_word_made() -> None:
  """A word may await the command that an earlier word made, so no sentence of the doctrine may forbid it."""
  text = normal((TESTS.parent / "DOCTRINE.md").read_text(encoding="utf-8")).lower()
  assert "never await it" not in text
  assert not re.search(r"\b(never|do not|don't|not) await\b[^.]*\b(earlier|still awaits|it)\b", text)


async def test_the_doctrine_asks_the_chain_that_made_a_task_and_is_refused_when_no_chain_made_it() -> None:
  """A crossing makes each task again as the operator, whose scope is empty, and an act on an empty chain goes to the chain of its word: the call of the doctrine is refused there, and never asks the chain of the task its own question. A question that is open at a crossing stands after it."""
  (call,) = re.findall(r"prompt\(str, question, on=.+?\)(?= asks )", QUOTE)
  word = call.replace("question", "'which?'").replace("promptM", "'prompt1'")
  _, _, root = born()
  await engine.rung("prompt(str, 'do', on=chain('work'))", on=root)
  work = engine.scope("prompt1")
  await engine.rung(word, on=work)
  assert engine.get("prompt2")[3:6] == (root, "str", "which?")
  life(sown(), checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), definitions, {})))
  assert engine.scope("prompt2") == root and not engine.over("prompt2")
  with pytest.raises(Refused, match=r"^no chain for prompt$"):
    await engine.rung(word, on=work)


def test_the_engine_the_model_reads_is_the_engine_that_runs() -> None:
  """Whatever the minifier takes, it may not be meaning: what the model is handed parses to the program on disk."""
  assert ast.dump(ast.parse(SYSTEM)) == ast.dump(ast.parse(PY.read_text(encoding="utf-8")))


def binds(scope: ast.AST) -> set[str]:
  """Every name this scope binds in its own code, which is what shadows an outer name of the same spelling."""
  out: set[str] = set()
  far: set[str] = set()
  if isinstance(scope, (*DEFS, ast.Lambda)):
    a = scope.args
    out.update(x.arg for x in [*a.posonlyargs, *a.args, *a.kwonlyargs, a.vararg, a.kwarg] if x is not None)
  out.update(p.name for p in getattr(scope, "type_params", []))
  if isinstance(scope, ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp):
    for gen in scope.generators:
      out.update(x.id for x in ast.walk(gen.target) if isinstance(x, ast.Name))
    return out

  def visit(n: ast.AST) -> None:
    if isinstance(n, (*DEFS, ast.ClassDef)):
      out.add(n.name)
      return
    if isinstance(n, SCOPE):
      return
    if isinstance(n, ast.Nonlocal | ast.Global):
      far.update(n.names)
    if isinstance(n, ast.Name) and not isinstance(n.ctx, ast.Load):
      out.add(n.id)
    elif isinstance(n, ast.Import | ast.ImportFrom):
      out.update((al.asname or al.name).split(".")[0] for al in n.names)
    elif isinstance(n, ast.ExceptHandler | ast.MatchAs) and n.name:
      out.add(n.name)
    for ch in ast.iter_child_nodes(n):
      visit(ch)

  for st in [scope.body] if isinstance(scope, ast.Lambda) else getattr(scope, "body", []):
    visit(st)
  return out - far


def reaching(tree: ast.Module) -> tuple[dict[int, tuple[ast.AST, ...]], dict[int, set[str]]]:
  """Which scopes enclose every node, and what each of those scopes binds."""
  chain: dict[int, tuple[ast.AST, ...]] = {}

  def walk(n: ast.AST, at: tuple[ast.AST, ...]) -> None:
    chain[id(n)] = at
    for ch in ast.iter_child_nodes(n):
      walk(ch, (*at, ch) if isinstance(ch, SCOPE) else at)

  walk(tree, (tree,))
  held = {id(s): s for at in chain.values() for s in at}
  return chain, {i: binds(s) for i, s in held.items()}


def shadows(text: str) -> list[str]:
  """Every name of a module that a scope binds again beneath a scope that binds it already, with its line."""
  chain, bound = reaching(ast.parse(text))
  dark: list[str] = []
  for at in {id(c[-1]): c for c in chain.values()}.values():
    if isinstance(at[-1], ast.ClassDef):
      continue
    over = set().union(*(bound[id(s)] for s in at[:-1] if not isinstance(s, ast.ClassDef)), set())
    dark.extend(f"{getattr(at[-1], 'lineno', 0)} {name}" for name in sorted(bound[id(at[-1])] & over - {"_"}))
  return dark


def test_no_name_is_bound_again_beneath_itself() -> None:
  """A name bound where an enclosing scope already binds it says two things at once; every word keeps one meaning."""
  assert shadows(PY.read_text(encoding="utf-8")) == [], "these bindings shadow an enclosing one"


def of_furb(statement: ast.stmt) -> bool:
  """Whether a statement imports furb or a module of it, as the crate leaves it out of the word of a file: an import
  whose first module is furb or under it, and an import from furb or from a module under it. A module whose name
  only starts with furb, as furbish, is another module."""
  match statement:
    case ast.Import(names=[first, *_]):
      module = first.name
    case ast.ImportFrom(module=str(module), level=0):
      pass
    case _:
      return False
  return module == "furb" or module.startswith("furb.")


def test_the_word_of_a_skill_is_its_file_less_its_imports_of_furb() -> None:
  """The word that a chain runs is the program of the file of the kit, which ruff and ty read."""
  for one in _monty.official():
    name, word = one["name"], one["word"]
    body = ast.parse((SKILLS / name / f"{name}.py").read_text(encoding="utf-8")).body
    kept = [one for one in body if not of_furb(one)]
    assert ast.dump(ast.parse(word)) == ast.dump(ast.Module(body=kept, type_ignores=[]))


def test_the_word_of_a_skill_binds_no_name_of_the_engine_nor_again_beneath_itself() -> None:
  """A word runs in the module of a chain, after the engine, so it keeps the meaning of every name there."""
  held = set(binds(ast.parse(PY.read_text(encoding="utf-8"))))
  for one in _monty.official():
    name, word = one["name"], one["word"]
    assert binds(ast.parse(word)) & held == set(), name
    assert shadows(f"{PY.read_text(encoding='utf-8')}\n{word}") == [], name


ROOT = TESTS.parent
# The text that furb publishes, which holds no word of a person: the skills, the docs, the guides, the workflows and the
# scripts that say a rule. A fixture or a test holds data, and the rules of the data stand in its own README.
PUBLIC = [
  *ROOT.glob("*.md"),
  *ROOT.glob("docs/**/*.md"),
  ROOT / "tests" / "replay" / "README.md",
  *SKILLS.glob("*/*.md"),
  *PROJECT.glob("*/*.md"),
  *ROOT.glob(".github/**/*.md"),
  *ROOT.glob(".github/**/*.yml"),
  ROOT / "crates" / "xtask" / "src" / "scope.rs",
]
FRENCH = re.compile(
  r"\b(les|des|une|pour|avec|dans|sans|sont|mais|donc|nous|vous|elle|qui|pas|tr\u00e8s|aussi|comme|cette|ces|c'est|il faut|j'ai|n'est)\b",
  re.I,
)
ACCENT = re.compile("[\u00e0\u00e2\u00e7\u00e9\u00e8\u00ea\u00eb\u00ee\u00ef\u00f4\u00f9\u00fb\u00fc\u0153]")
SAID = re.compile(
  r"the owner (said|asked|wrote|wants|ruled|told|decided|prefers|reads|replied)"
  r"|owner['\u2019]s (words|ruling|rulings|rule|order|ask|asks|message)"
  r"|rulings? of the owner|rule of the owner|(?-i:\bpick [A-Z][0-9]\b)",
  re.I,
)
ACT = re.compile(r"\b(prompt|rung)[0-9]{2,}\b")


def lines_of(paths: list[Path]) -> list[tuple[str, int, str]]:
  # A file that git ignores, as the local instructions of a clone, is no text of furb, so git names the files to read.
  git = subprocess.run(  # noqa: S603
    [shutil.which("git") or "git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True, text=True
  )
  return [
    (str(path.relative_to(ROOT)), n, line)
    for path in sorted(set(paths) & {ROOT / one for one in git.stdout.split("\0")})
    if path.is_file()
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
  ]


def test_no_public_text_holds_french_or_a_word_of_a_person() -> None:
  """The words of a person are private: no skill, doc, guide or workflow holds French, a quote, a translation or an attribution of them."""
  found = []
  for path, n, line in lines_of(PUBLIC):
    french = len({x.lower() for x in FRENCH.findall(line)}) >= 2 or (ACCENT.search(line) and FRENCH.search(line))
    if french or SAID.search(line):
      found.append(f"{path}:{n}: {line.strip()[:80]}")
  assert found == []


def test_no_skill_nor_doc_names_a_prompt_or_a_rung_of_a_life() -> None:
  """A rule stands with no id of a prompt or of a rung, which names a record that no reader has."""
  paths = [*SKILLS.glob("*/*.md"), *PROJECT.glob("*/*.md"), *ROOT.glob("docs/**/*.md"), ROOT / "AGENTS.md"]
  found = [f"{p}:{n}: {line.strip()[:80]}" for p, n, line in lines_of(paths) if ACT.search(line)]
  assert found == []


def test_the_record_of_the_conductor_holds_no_attribution_of_a_person() -> None:
  """A recorded life that the repository ships keeps no word that attributes a rule to a person."""
  said = re.compile(SAID.pattern + r"|the user,? (on [0-9]|said|asked|wrote|wants|ruled|told|decided)|\bOwner:", re.I)
  text = (ROOT / "tests" / "conductor.jsonl").read_text(encoding="utf-8")
  assert [m.group(0) for m in said.finditer(text)] == []
