"""IDLE, the seconds that a chain waits after a reply before compacted compacts it."""

from pathlib import Path

from furb import engine
from skills.conftest import compacting


async def test_idle_is_the_seconds_that_a_chain_waits_after_a_reply_before_compacted_compacts_it(
  tmp_path: Path,
) -> None:
  """IDLE is the seconds that a chain waits after a reply before compacted compacts it at once, and it is 270 unless the word of a kit rebinds it, so the compaction comes before the cache of the provider ends."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = (200000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(IDLE)"]
  assert await engine.prompt(int, "idle", on=root) == 270
  sand.script[root] = ["await rung(Text('mine.py', 'IDLE = 5'))\nclose(1)"]
  assert await engine.prompt(int, "less", on=root) == 1
  sand.script[root] = ["close(2)"]
  assert await engine.prompt(int, "again", on=root) == 2
  seconds = [a[4] for a in engine.transcript(root, "wait")]
  assert (seconds[0], seconds[-1]) == (270, 5)
