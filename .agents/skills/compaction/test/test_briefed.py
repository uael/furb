"""briefed, the message of the choice, which names the skills of the chain."""

from pathlib import Path

from conftest import settle
from furb import engine
from skills.conftest import extended, skilled


async def test_briefed_names_the_last_load_of_each_skill_that_the_chain_loaded(tmp_path: Path) -> None:
  """briefed() gives BRIEF, and when the chain loaded a skill, one more line that names the id and the name of the last load of each skill, so the model keeps a skill by the id of its load."""
  _, root = extended("compaction", tmp_path, also=("skills",))
  assert engine.module(root)["briefed"](root) == engine.module(root)["BRIEF"]
  for name in ("brew", "steep"):
    skilled(tmp_path / "work" / ".furb" / "skills", name, f"name: {name}\ndescription: The {name}.")
  await engine.rung('await skill("brew")\nawait skill("steep")', on=root)
  steps = tmp_path / "work" / ".furb" / "skills" / "brew" / "SKILL.md"
  steps.write_text(steps.read_text(encoding="utf-8") + "More.\n", encoding="utf-8", newline="")
  await engine.rung('await skill("brew")', on=root)
  await settle()
  _, second, third = [a[1] for a in engine.transcript(root) if a[0] == "skill"]
  line = engine.module(root)["briefed"](root).splitlines()[-1]
  assert (
    line
    == f"The chain loaded these skills, each by its last load: {third} brew, {second} steep. Keep the id of each that the work still needs."
  )
