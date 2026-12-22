"""SHARE, the share of the window past which compacted compacts."""

from pathlib import Path

from furb import engine
from skills.conftest import compacting


def choices(root: str) -> list[tuple]:
  """The prompts of choice on a chain."""
  return [a for a in engine.transcript(root) if a[0] == "prompt" and a[4] == "tuple"]


async def test_share_is_the_share_of_the_window_past_which_compacted_compacts(tmp_path: Path) -> None:
  """SHARE is the share of the window of the actor that the chain asks next that an answer reads past, after which compacted asks choice what to keep of its chain, and it is 0.6 unless the word of a kit rebinds it, since a word of the chain never reaches the module of the kits."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = (240000, 0, 0, 0, 0.0)
  sand.script[root] = ["x = 1\ndebug(t'{x}')", "close(SHARE)"]
  assert await engine.prompt(float, "share", on=root) == 0.6
  assert choices(root) == []
  sand.cost = (244000, 0, 0, 0, 0.0)
  sand.script[root] = ["x = 2\ndebug(t'{x}')", "await rung(Text('mine.py', 'SHARE = 2'))\nclose(([], ''))", "close(x)"]
  assert await engine.prompt(int, "past", on=root) == 2
  assert len(choices(root)) == 1 and engine.scope(root) != root
