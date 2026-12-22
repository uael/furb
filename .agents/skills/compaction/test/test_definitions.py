"""definitions, the definitions that the words of a chain bound."""

from pathlib import Path

from conftest import settle
from furb import checkpoint, engine
from skills.conftest import extended


async def test_definitions_gives_the_last_definition_of_each_name(tmp_path: Path) -> None:
  """definitions() gives each def, async def and class that a word of the chain bound at its top, by its name, with its decorators and each line under it that is indented, blank or closes a bracket, as defined() picks it, the last of each name, in the order of their last definitions."""
  _, root = extended("compaction", tmp_path, also=("skills",))
  await settle()
  await engine.rung("def f():\n  return 1\n\nclass K:\n  def m(self):\n    return 0\n\nx = 2", on=root)
  await engine.rung("def kept(f):\n  return f\n\n@kept\nasync def f():\n  return 2", on=root)
  got = await engine.rung("close(definitions())", on=root)
  assert got == {
    "K": "class K:\n  def m(self):\n    return 0",
    "kept": "def kept(f):\n  return f",
    "f": "@kept\nasync def f():\n  return 2",
  }


async def test_definitions_reads_the_program_and_what_a_crossing_carried(tmp_path: Path) -> None:
  """definitions() reads the words that the program of the chain ran and the definitions that the last crossing of the chain carried, but a word of a kit and a definition of a kit, so the names of the kits stand in none of them."""
  _, first = extended("compaction", tmp_path, also=("skills",))
  await settle()
  await engine.rung("def f():\n  return 1", on=first)
  await settle()
  data = checkpoint.gathered(vars(engine), lambda word: word, {})
  _, root = extended("compaction", tmp_path, also=("skills",), record=checkpoint.seed(vars(engine), data))
  await settle()
  await engine.rung("def g():\n  return 2", on=root)
  got = await engine.rung("close(definitions())", on=root)
  assert got == {"f": "def f():\n  return 1", "g": "def g():\n  return 2"}
