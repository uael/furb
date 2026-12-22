"""IDLE_TOKENS, the least size of the last reply of a chain that compacted compacts when the chain waits."""

from pathlib import Path

from conftest import settle, until
from furb import engine
from skills.conftest import compacting, ring


def choices(root: str) -> list[tuple]:
  """The prompts of choice on a chain."""
  return [a for a in engine.transcript(root) if a[0] == "prompt" and a[4] == "tuple"]


async def test_idle_tokens_is_the_least_number_of_tokens_that_the_last_reply_read_for_compacted_to_compact(
  tmp_path: Path,
) -> None:
  """IDLE_TOKENS is the least number of tokens that the last reply of a chain read for compacted to compact the chain when it waits, and it is 150000 unless the word of a kit rebinds it, since below it the next reply writes the cache again for less than a compaction costs."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = (120000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(IDLE_TOKENS)"]
  assert await engine.prompt(int, "least", on=root) == 150000
  await settle()
  assert engine.transcript(root, "wait") == [] and choices(root) == []
  sand.script[root] = [
    "await rung(Text('mine.py', 'IDLE_TOKENS = 100000'))\nclose(1)",
    "close(2)",
    "close(([], 'gist'))",
  ]
  assert await engine.prompt(int, "fewer", on=root) == 1
  assert await engine.prompt(int, "again", on=root) == 2
  await settle()
  ring(root)
  await until(lambda: len(choices(root)) == 1)
