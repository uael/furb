"""retained, the filter of the acts that a choice keeps."""

from pathlib import Path

from furb import engine
from skills.conftest import compacting


async def test_retained_keeps_a_prompt_alone_and_each_other_act_with_all_that_it_made(tmp_path: Path) -> None:
  """retained(ids, before, asked) keeps each act that ids names with all that it made, but a prompt, which keeps itself alone since the chain keeps its threads, and, when before is given, each act not in before with all that it made, unless asked made it."""
  sand, root, _ = compacting(tmp_path)
  sand.script[root] = ["read('a.txt')\nclose(1)"]
  go = engine.prompt(int, "go", on=root)
  assert await go == 1
  (read,) = [str(a[1]) for a in engine.transcript(root) if a[0] == "read" and a[4] == "a.txt"]
  word = (
    "acts = [x for x in transcript() if question(x)]\n"
    f"alone = [x[1] for x in retained([{str(go)!r}])(acts)]\n"
    "fresh = [x[1] for x in retained([], set())(acts)]\n"
    "every = [x[1] for x in acts]"
  )
  await engine.rung(word, on=root)
  held = engine.module(root)
  assert str(go) in held["alone"] and read not in held["alone"]
  assert held["fresh"] == held["every"]
