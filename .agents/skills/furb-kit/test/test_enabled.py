"""enabled, the kits that the life runs."""

from pathlib import Path

from furb import engine
from skills.conftest import extended


async def test_enabled_gives_the_name_of_each_skill_that_the_life_runs(tmp_path: Path) -> None:
  """enabled gives the name of each kit that the life runs, once, in the order the life enabled it, as the enable facts of the root say, and it asks nothing."""
  _, root = extended("furb-kit", tmp_path, lives=True)
  before = len(engine.transcript(on=root))
  assert await engine.rung("close(enabled())", on=root) == ["furb-kit"]
  assert {a[0] for a in engine.transcript(on=root)[before:] if engine.question(a)} == {"rung", "run"}
  await engine.jump(on=root)
  f = engine.rung("def f() -> int:\n  return 1", on=root)
  await f
  await engine.rung(f"extend('late', {f!r}, session=True)", on=root)
  assert await engine.rung("close(enabled())", on=root) == ["furb-kit", "late"]
