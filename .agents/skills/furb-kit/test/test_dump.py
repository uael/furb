"""dump, the python that defines names of a chain."""

from pathlib import Path

import pytest

from conftest import born
from furb import engine
from furb.engine import Refused
from skills.conftest import extended

DEFINES = "def f(n):\n  return n + 1\n\nclass P:\n  size = 2"
"""A word that defines a function and a class."""


async def test_dump_gives_python_that_defines_each_name_which_a_word_of_another_life_runs(tmp_path: Path) -> None:
  """dump gives python that defines each name that it names, in that order with a blank line between two, which a word of another life runs to define them again."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  await engine.rung(DEFINES + "\nk = {'a': [1, 2.5], 'b': (None, True)}", on=root)
  text = await engine.rung("close(dump('P', 'f', 'k'))", on=root)
  assert text == "class P:\n  size = 2\n\ndef f(n):\n  return n + 1\n\nk = {'a': [1, 2.5], 'b': (None, True)}"
  _, _, again = born()
  await engine.rung(str(text), on=again)
  await engine.rung("made = (f(1), P.size, P().size, k['b'])", on=again)
  assert engine.module(again)["made"] == (2, 2, 2, (None, True))


async def test_a_name_of_a_function_or_of_a_class_gives_its_definition_alone(tmp_path: Path) -> None:
  """A name of a function or of a class gives its definition alone, with its decorators, the last one at the start of a line in the last word of the program of the chain that defines it, and a definition comes once."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  await engine.rung("def f(n):\n  return n", on=root)
  await engine.rung(
    "def keep(f):\n  return f\n\ndef f(n):\n  return 0\n\n\n@keep\ndef f(n):\n  return [\n    n,\n]\n\ny = 2", on=root
  )
  await engine.rung("def g():\n  def f():\n    return 0\n  return f", on=root)
  assert await engine.rung("close(dump('f'))", on=root) == "@keep\ndef f(n):\n  return [\n    n,\n]"
  assert await engine.rung("close(dump('f', 'f'))", on=root) == "@keep\ndef f(n):\n  return [\n    n,\n]"


async def test_a_name_of_a_function_or_of_a_class_whose_own_name_is_another_raises_refused(tmp_path: Path) -> None:
  """A name of a function or of a class whose own name is another, as after an import of another function as f, raises Refused, since no word of the program defines its value under that name."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  await engine.rung("def f():\n  return 1\n\n\ndef g():\n  return 2", on=root)
  await engine.rung("from math import sqrt as f", on=root)
  with pytest.raises(Refused, match=r"^no dump of f$"):
    await engine.rung("dump('f')", on=root)
  assert await engine.rung("close(dump('g'))", on=root) == "def g():\n  return 2"


async def test_a_name_of_a_value_that_python_writes_as_a_literal_gives_the_line_of_its_repr(tmp_path: Path) -> None:
  """A name of a value that python writes as a literal, None, a bool, an int, a finite float, a str, or a list, a tuple, a set or a dict of those, gives the line name = its repr."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  await engine.rung("a = None\nb = [True, 3, 1.5, 'x', (1,), {2}, {'k': 'v'}]", on=root)
  assert (
    await engine.rung("close(dump('a', 'b'))", on=root) == "a = None\n\nb = [True, 3, 1.5, 'x', (1,), {2}, {'k': 'v'}]"
  )


async def test_a_name_that_dump_cannot_write_raises_refused_which_names_it(tmp_path: Path) -> None:
  """A name of another value, a name of a function or of a class that no word of the program defines, and a name that the module does not hold raise Refused, which names it, so no name is lost in silence."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  await engine.rung(
    "gone = iter([1])\nsquare = lambda n: n * n\nshell = bash('echo one')\nodd = float('nan')\nmixed = [1, iter([])]",
    on=root,
  )
  for name in ("gone", "square", "shell", "odd", "mixed", "read", "nothing"):
    with pytest.raises(Refused, match=f"^no dump of {name}$"):
      await engine.rung(f"dump({name!r})", on=root)


async def test_dump_reads_the_module_and_the_program_of_the_chain_and_asks_nothing(tmp_path: Path) -> None:
  """dump reads the module and the program of the chain and asks nothing, so no act is made and the journal keeps nothing."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  await engine.rung(DEFINES, on=root)
  before = len(engine.transcript(on=root))
  assert await engine.rung("close(dump('f'))", on=root)
  assert {a[0] for a in engine.transcript(on=root)[before:] if engine.question(a)} == {"rung", "run"}
