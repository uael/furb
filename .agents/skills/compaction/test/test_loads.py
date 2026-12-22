"""loads, the last load of each skill of a chain."""

from pathlib import Path

from conftest import settle
from furb import engine
from skills.conftest import extended, skilled


async def test_loads_gives_the_last_load_of_each_skill_by_its_name(tmp_path: Path) -> None:
  """loads() gives the last load of each skill of the chain that told its text, by the name of the skill, in the order of the first load of each: the one view of the loads of skills that compaction reads."""
  _, root = extended("compaction", tmp_path, also=("skills",))
  for name in ("brew", "steep"):
    skilled(tmp_path / "work" / ".furb" / "skills", name, f"name: {name}\ndescription: The {name}.")
  await engine.rung(
    'await skill("brew")\nawait skill("steep")\nawait skill("brew")\nawait skill("steep", HIDDEN)', on=root
  )
  await settle()
  first, second, *_ = [a[1] for a in engine.transcript(root) if a[0] == "skill"]
  assert engine.module(root)["loads"](root) == {"brew": first, "steep": second}
  steps = tmp_path / "work" / ".furb" / "skills" / "brew" / "SKILL.md"
  steps.write_text(steps.read_text(encoding="utf-8") + "More.\n", encoding="utf-8", newline="")
  await engine.rung('await skill("brew")', on=root)
  await settle()
  last = [a[1] for a in engine.transcript(root) if a[0] == "skill"][-1]
  assert engine.module(root)["loads"](root) == {"brew": last, "steep": second}
  assert list(engine.module(root)["loads"](root)) == ["brew", "steep"]
