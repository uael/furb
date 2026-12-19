"""condense, a compaction that the caller asks for now."""

from pathlib import Path

from conftest import settle
from furb import engine
from furb.engine import Text
from skills.conftest import compacting


async def test_condense_compacts_the_chain_at_once(tmp_path: Path) -> None:
  """condense() asks choice() of the chain of the caller, and at once compacts that chain to the acts that the model chose, each act said on the chain after it asked, of each path only the last read or write, and the summary of the model, and gives the jump."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("write(Text('c.txt', 'c'))\nwrite(Text('d.txt', 'd'))", on=root)
  held = {str(a[4].path): str(a[1]) for a in engine.transcript(root) if a[0] == "write" and isinstance(a[4], Text)}
  chooser = f"close(([{held['c.txt']!r}], 'gist'))"
  sand.script[root] = ["close(await condense())", chooser]
  went = await engine.prompt(str, "go", on=root)
  await settle()
  new = str(engine.peek(went))
  told = {a[1] for a in engine.transcript(new) if a[0] == "tell"}
  assert (engine.get(went)[0], engine.scope(root)) == ("jump", new)
  assert held["c.txt"] in told and held["d.txt"] not in told
  assert engine.module(new)["summary"] == "gist"


async def test_when_the_model_gives_no_tuple_it_compacts_the_chain_with_filters(tmp_path: Path) -> None:
  """When the model gives no tuple of a list and a str, it compacts the chain with FILTERS and no summary of the model."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("FILTERS = [lambda acts: []]\nread('a.txt')", on=root)
  (one,) = [a[1] for a in engine.transcript(root) if a[0] == "read" and a[4] == "a.txt"]
  sand.script[root] = ["close(await condense())", "close((1, 2))"]
  new = str(engine.peek(await engine.prompt(str, "go", on=root)))
  await settle()
  assert [str(a[4]) for a in engine.transcript(new) if a[0] == "rung" and str(a[4]).endswith("reground()")] == [
    "reground()"
  ]
  assert [a for a in engine.transcript(new) if a[0] == "tell" and a[1] == one] == []
  assert "summary" not in engine.module(new)


async def test_it_chooses_in_a_chain_whose_module_binds_list(tmp_path: Path) -> None:
  """It reads no builtin from the module of the chain when it asks choice(), as a word may bind it to a str."""
  sand, root, _ = compacting(tmp_path)
  assert await engine.rung("globals()['list'] = 'ls -la'\nwrite(Text('c.txt', 'c'))", on=root) is None
  held = {str(a[4].path): str(a[1]) for a in engine.transcript(root) if a[0] == "write" and isinstance(a[4], Text)}
  sand.script[root] = ["close(await condense())", f"close(([{held['c.txt']!r}], 'gist'))"]
  await engine.prompt(str, "go", on=root)
  await settle()
  assert engine.module(engine.scope(root))["summary"] == "gist"


async def test_it_keeps_no_act_that_the_choice_made(tmp_path: Path) -> None:
  """It keeps no act that the choice made, unless the model chose it."""
  sand, root, _ = compacting(tmp_path)
  sand.script[root] = ["close(await condense())", "write(Text('e.txt', 'e'))\nclose(([], 'gist'))"]
  new = str(engine.peek(await engine.prompt(str, "go", on=root)))
  await settle()
  (wrote,) = [str(a[1]) for a in engine.transcript(root) if a[0] == "write"]
  assert engine.module(new)["summary"] == "gist"
  assert [a for a in engine.transcript(new) if a[1] == wrote] == []
