"""renew, the files of the setup that changed, read again."""

import re
from pathlib import Path

from conftest import of, settle
from furb import engine
from skills.conftest import compacting


async def test_renew_reads_each_path_whole_and_tells_it_as_a_file_of_the_setup(tmp_path: Path) -> None:
  """renew(*paths) reads each path whole and tells it as a file of the setup, as read5_setup = True says, so each later compaction keeps it as it keeps the setup, and it skips a path that it cannot read."""
  _, root, _ = compacting(tmp_path)

  def told() -> list[str]:
    """Each paragraph that a read told the chain that the root goes on as, with one name in place of each read."""
    return [re.sub(r"read\d+", "readN", one) for one in of(engine.turns(on=engine.scope(root)), "read")]

  assert await engine.rung("renew('a.txt', 'gone.txt')\nread('a.txt', span(1, 1))", on=root) is None
  whole = "#readN\nreadN_path = 'a.txt'\nreadN_setup = True\n<s:readN_text>\none\ntwo</s:readN_text>"
  assert told() == [whole, "#readN\nreadN_path = 'a.txt'\nreadN_text = 'one'"]
  await engine.rung("clear()", on=root)
  await settle()
  assert engine.scope(root) != root and told() == [whole]
