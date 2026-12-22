"""reground, the files that a chain kept, read again."""

import re
from pathlib import Path

from conftest import of, settle
from furb import engine
from skills.conftest import compacting


async def test_reground_reads_again_each_file_of_each_read_whose_tell_the_chain_holds(tmp_path: Path) -> None:
  """reground() reads again each file of each read after the setup whose tell the chain holds, once each, in the order of the first read, shows only the lines that changed since the last text that the chain holds of it, and skips a file that it cannot read, so the chain sees each file that it kept as it is now, and it reads again no file that the chain only wrote."""
  sand, root, work = compacting(tmp_path)
  word = "read('a.txt')\nwrite(Text('b.txt', 'b'))\nwrite(Text('c.txt', 'c'))\nread('a.txt')\nread('d.txt', HIDDEN)\nclose(1)"
  sand.files[f"{work}/d.txt"] = "d"
  sand.script[root] = [word]
  assert await engine.prompt(int, "read and write", on=root) == 1
  sand.files[f"{work}/a.txt"] = "one\nfresh\n"
  sand.files[f"{work}/d.txt"] = "e"
  del sand.files[f"{work}/c.txt"]
  reads = len([a for a in engine.transcript(root) if a[0] == "read"])
  assert await engine.rung("reground()", on=root) is None
  told = [re.sub(r"read\d+", "readN", one) for one in of(engine.turns(on=root), "read")[-1:]]
  assert told == [f"#readN\nreadN_path = {f'{work}/a.txt'!r}\nreadN_text = 'fresh'"]
  assert len([a for a in engine.transcript(root) if a[0] == "read"]) == reads + 1
  assert await engine.rung("renew('a.txt')\nreground()", on=root) is None
  assert len([a for a in engine.transcript(root) if a[0] == "read"]) == reads + 3


async def test_reground_shows_a_file_whole_again_when_its_kept_read_is_one_of_a_reground(tmp_path: Path) -> None:
  """reground() shows a file whole again when its kept read is one of a reground and no tell that the chain holds of it shows its whole text, so a chain compacted twice in a row still sees the text of each file that it kept."""
  sand, root, _ = compacting(tmp_path)
  sand.script[root] = ["read('a.txt')\nclose(1)"]
  assert await engine.prompt(int, "read", on=root) == 1
  for n in range(2):
    sand.script[root].append("close(compact())")
    assert engine.get(await engine.prompt(str, f"compact {n}", on=root))[0] == "jump"
    await settle()
  shown = [one for one in of(engine.turns(on=engine.scope(root)), "read") if "one\ntwo" in one or "'one'" in one]
  assert len(shown) == 1


async def test_reground_shows_only_what_changed_of_a_file_whose_kept_read_showed_a_part(tmp_path: Path) -> None:
  """reground() shows only the lines that changed of a file whose kept read a word made and showed a part of it, as a span, since the chain holds that part already."""
  sand, root, _ = compacting(tmp_path)
  sand.script[root] = ["read('a.txt', span(1, 1))\nclose(1)", "close(compact())"]
  assert await engine.prompt(int, "read", on=root) == 1
  assert engine.get(await engine.prompt(str, "compact", on=root))[0] == "jump"
  await settle()
  assert [one for one in of(engine.turns(on=engine.scope(root)), "read") if "two" in one] == []


async def test_a_summary_that_holds_an_apostrophe_changes_nothing_of_what_a_compaction_keeps(tmp_path: Path) -> None:
  """reground() reads whether the chain holds the whole text of a file in the tells that it holds, never in the text of a word, so a summary with an apostrophe leaves each kept file as whole as a plain one."""
  sand, root, _ = compacting(tmp_path)
  sand.script[root] = ["read('a.txt')\nclose(1)"]
  assert await engine.prompt(int, "read", on=root) == 1
  for n, summary in enumerate(["it's the gist", "plain"]):
    sand.script[root].append(f"close(compact(summary={summary!r}))")
    assert engine.get(await engine.prompt(str, f"compact {n}", on=root))[0] == "jump"
    await settle()
  shown = [one for one in of(engine.turns(on=engine.scope(root)), "read") if "one\ntwo" in one or "'one'" in one]
  assert len(shown) == 1


async def test_a_word_that_calls_reground_with_a_chain_and_goes_on_keeps_each_file_whole(tmp_path: Path) -> None:
  """A word that calls reground(on=...) and then another statement still keeps the whole text of each held file."""
  sand, root, _ = compacting(tmp_path)
  sand.script[root] = ["read('a.txt')\nclose(1)"]
  assert await engine.prompt(int, "read", on=root) == 1
  await engine.rung(f"reground(on={root!r})\nx = 1", on=root)
  await engine.rung(f"reground(on={root!r})\nx = 2", on=root)
  last = of(engine.turns(on=root), "read")[-1]
  assert "one\ntwo" in last
