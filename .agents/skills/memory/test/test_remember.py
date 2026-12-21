"""remember, the memory of a chain, kept."""

from asyncio import CancelledError
from pathlib import Path

from conftest import paragraphs, plain, settle
from furb import engine
from skills.conftest import extended, memorized, noted, recalled, tilded


def made(by: str, on: str) -> list[str]:
  """The path of each read that an act made on a chain, in order."""
  return [str(a[4]) for a in engine.transcript(on) if a[0] == "read" and a[2] == by]


async def test_the_memory_of_a_chain_kept(tmp_path: Path) -> None:
  """The memory of a chain, kept: an act on the chain that tells the memory of its working directory when it is made, then the memory of the path of each text that a read of a word on the chain after it gives, and the memory that changed at each stand, and that never completes."""
  top = noted(tmp_path / "work", "one\n")
  sub = noted(tmp_path / "work" / "sub", "two\n")
  (tmp_path / "work" / "sub" / "a.txt").write_text("a\n", encoding="utf-8", newline="")
  sand, root = extended("memory", tmp_path)
  watcher = await engine.rung("close(remember())", on=root)
  assert isinstance(watcher, str)
  assert recalled(root, tmp_path) == [memorized(top, "one\n")]
  await engine.rung('read("sub/a.txt")', on=root)
  assert recalled(root, tmp_path)[1:] == [memorized(sub, "two\n")]
  sand.files["note://a"] = "a\n"
  asked = made(watcher, root)
  await engine.rung('read("note://a")', on=root)
  assert made(watcher, root) == asked, "a path of a scheme is no folder"
  top.write_text("three\n", encoding="utf-8", newline="")
  engine.stand(engine.ROOT)
  assert recalled(root, tmp_path)[2:] == [
    f"#read\nread_path = {tilded(top)!r}\nread_removed = ['one']\nread_text = 'three'"
  ]
  assert engine.peek(watcher, "living") == "living"


async def test_a_cancel_over_it_ends_it_and_a_pause_over_it_holds_it_until_the_wake(tmp_path: Path) -> None:
  """A cancel over it ends it, as it ends every act, and a pause over it holds it until the wake."""
  sub = noted(tmp_path / "work" / "sub", "two\n")
  deep = noted(tmp_path / "work" / "deep", "three\n")
  for folder in (sub.parent, deep.parent):
    (folder / "a.txt").write_text("a\n", encoding="utf-8", newline="")
  _, root = extended("memory", tmp_path)
  watcher = await engine.rung("close(remember())", on=root)
  assert isinstance(watcher, str)
  engine.pause(watcher)
  await engine.rung('read("sub/a.txt")', on=root)
  assert recalled(root, tmp_path) == []
  engine.wake(watcher)
  assert recalled(root, tmp_path) == [memorized(sub, "two\n")]
  engine.cancel(watcher)
  await engine.rung('read("deep/a.txt")', on=root)
  assert isinstance(engine.peek(watcher), CancelledError)
  assert len(recalled(root, tmp_path)) == 1


async def test_remember_asks_nothing_of_a_read_made_before_it(tmp_path: Path) -> None:
  """remember asks nothing of a read made before it, whose done a later life can say before or after the birth of remember, so a life and its replay make the same reads."""
  noted(tmp_path / "work" / "sub", "two\n")
  (tmp_path / "work" / "sub" / "a.txt").write_text("a\n", encoding="utf-8", newline="")
  _, root = extended("memory", tmp_path)
  watcher = await engine.rung('read("sub/a.txt")\nclose(remember())', on=root)
  assert isinstance(watcher, str)
  await settle()
  folder = f"{tilded(tmp_path / 'work')}/sub/"
  assert folder not in made(watcher, root)
  await engine.rung('read("sub/a.txt")', on=root)
  assert folder in made(watcher, root)


async def test_remember_asks_nothing_of_a_read_of_a_memory_file_or_of_a_path_that_ends_with_a_slash(
  tmp_path: Path,
) -> None:
  """remember asks nothing of a read of a memory file, or of a path that ends with /, as each read of memory, since it read the folder of each."""
  noted(tmp_path / "work" / "sub", "two\n")
  _, root = extended("memory", tmp_path)
  watcher = await engine.rung("close(remember())", on=root)
  assert isinstance(watcher, str)
  asked = made(watcher, root)
  await engine.rung('read("sub/AGENTS.md")\nread("sub/")\nmemory("sub/a.txt")', on=root)
  await settle()
  assert made(watcher, root) == asked


async def test_a_memory_file_enters_a_chain_once_and_again_only_when_it_changed(tmp_path: Path) -> None:
  """A memory file enters a chain once, and again only when it changed, by the lines that changed, since memory leaves out what the chain holds."""
  top = noted(tmp_path / "work", "one\ntwo\n")
  _, root = extended("memory", tmp_path)
  await engine.rung("remember()", on=root)
  engine.stand(engine.ROOT)
  await engine.rung("memory()", on=root)
  top.write_text("one\nthree\n", encoding="utf-8", newline="")
  engine.stand(engine.ROOT)
  assert recalled(root, tmp_path) == [
    memorized(top, "one\ntwo\n"),
    f"#read\nread_path = {tilded(top)!r}\nread_removed = ['two']\nread_text = 'three'",
  ]


async def test_it_tells_the_memory_that_changed_at_each_stand_from_outside_an_act(tmp_path: Path) -> None:
  """It tells the memory that changed at each stand from outside an act, as the stand that boot makes at the tip of a life, and at no stand that a word makes, as the one that each new chain plays on itself."""
  top = noted(tmp_path / "work", "one\n")
  _, root = extended("memory", tmp_path)
  watcher = await engine.rung("close(remember())", on=root)
  assert isinstance(watcher, str)
  asked = made(watcher, root)
  top.write_text("three\n", encoding="utf-8", newline="")
  await engine.rung("stand()", on=root)
  assert made(watcher, root) == asked
  assert recalled(root, tmp_path) == [memorized(top, "one\n")]
  engine.stand(engine.ROOT)
  assert recalled(root, tmp_path)[1:] == [
    f"#read\nread_path = {tilded(top)!r}\nread_removed = ['one']\nread_text = 'three'"
  ]


async def test_a_later_life_tells_what_the_record_holds(tmp_path: Path) -> None:
  """A later life tells what the record holds, since the journal answers each read that the record holds, and a memory file that changed since enters the chain at the stand at the tip of that life."""
  top = noted(tmp_path / "work", "one\ntwo\n")
  sand, root = extended("memory", tmp_path)
  await engine.rung("remember()", on=root)
  first = recalled(root, tmp_path)
  top.write_text("one\nthree\n", encoding="utf-8", newline="")
  _, root = extended("memory", tmp_path, record=plain(sand.record))
  await settle()
  assert recalled(root, tmp_path) == [
    *first,
    f"#read\nread_path = {tilded(top)!r}\nread_removed = ['two']\nread_text = 'three'",
  ]
  assert first == [memorized(top, "one\ntwo\n")]


async def test_at_a_stand_the_catch_up_of_the_chain_tells_what_changed_in_each_memory_file_of_the_chain(
  tmp_path: Path,
) -> None:
  """At a stand the catch-up that the kit catchup makes before remember tells what changed in each memory file that a read on the chain gave, the reads of memory among them, so remember tells at a stand only a memory file that is new to the chain, since memory leaves out the content that the catch-up read."""
  top = noted(tmp_path / "work", "one\ntwo\n")
  _, root = extended("memory", tmp_path, lives=True, also=("catchup",))
  assert recalled(root, tmp_path) == [memorized(top, "one\ntwo\n")]
  top.write_text("one\nthree\n", encoding="utf-8", newline="")
  new = noted(tmp_path / "work", "local\n", "AGENTS.local.md")
  engine.stand(engine.ROOT)
  caught = [one for one in paragraphs(engine.turns(on=root)) if one.startswith("#chain1 caught up")]
  assert caught == [f"#chain1 caught up\nchain1_changed = {{{tilded(top)!r}: {{2: 'three'}}}}"]
  assert recalled(root, tmp_path)[1:] == [memorized(new, "local\n")]


async def test_remember_tells_the_memory_of_a_folder_after_a_cd_of_a_word_on_the_chain_into_it(tmp_path: Path) -> None:
  """remember tells the memory of a folder after a cd of a word on the chain into it, as it does after a read of a text in it: the memory of the path that the cd gave."""
  top = noted(tmp_path / "work", "one\n")
  sub = noted(tmp_path / "work" / "sub", "two\n")
  _, root = extended("memory", tmp_path)
  await engine.rung("close(remember())", on=root)
  assert recalled(root, tmp_path) == [memorized(top, "one\n")]
  await engine.rung('cd("sub")', on=root)
  assert recalled(root, tmp_path)[1:] == [memorized(sub, "two\n")]


async def test_remember_tells_the_memory_of_the_folder_of_a_text_after_a_write_of_a_word_on_the_chain(
  tmp_path: Path,
) -> None:
  """remember tells the memory of the folder of a text after a write of a word on the chain, as it does after a read of that text."""
  top = noted(tmp_path / "work", "one\n")
  deep = noted(tmp_path / "work" / "deep", "three\n")
  _, root = extended("memory", tmp_path)
  await engine.rung("close(remember())", on=root)
  assert recalled(root, tmp_path) == [memorized(top, "one\n")]
  await engine.rung('write(Text("deep/b.txt", "b\\n"))', on=root)
  assert recalled(root, tmp_path)[1:] == [memorized(deep, "three\n")]


async def test_between_two_stands_remember_asks_once_for_each_memory_file_and_each_folder(tmp_path: Path) -> None:
  """Between two stands from outside an act, remember asks the World at most once for each memory file and each folder on the chain, whether the World gave it or refused it, asks again for a folder after a write or a cd of a word on the chain, and asks again for a memory file that it gave and that the chain does not hold, as after a jump that dropped its read, so each paragraph follows its own read on the chain, so a word that reads many files under one working directory reads its memory once, and a memory file that appears or changes outside a word enters the chain at the next stand."""
  for name in ("a.txt", "b.txt"):
    (tmp_path / "work" / name).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / "work" / name).write_text("x\n", encoding="utf-8", newline="")
  top = noted(tmp_path / "work", "one\n")
  _, root = extended("memory", tmp_path)
  watcher = await engine.rung("close(remember())", on=root)
  assert isinstance(watcher, str)
  await engine.rung('read("a.txt")\nread("b.txt")\nread("a.txt")', on=root)
  asked = made(watcher, root)
  assert asked
  assert len(asked) == len(set(asked))
  await engine.rung('write(Text("c.txt", "c\\n"))', on=root)
  again = made(watcher, root)[len(asked) :]
  assert again
  assert all(path.endswith("/") for path in again)
  up = noted(tmp_path, "up\n")
  top.write_text("two\n", encoding="utf-8", newline="")
  await engine.rung('read("b.txt")', on=root)
  assert recalled(root, tmp_path) == [memorized(top, "one\n")]
  engine.stand(engine.ROOT)
  assert recalled(root, tmp_path)[1:] == [
    memorized(up, "up\n"),
    f"#read\nread_path = {tilded(top)!r}\nread_removed = ['one']\nread_text = 'two'",
  ]
  # A jump that drops each read of remember leaves its cache with a text that the new chain does not hold.
  dropped = [watcher, *(a[1] for a in engine.transcript(root) if a[0] == "read" and a[2] == watcher)]
  went = await engine.rung(f"close(jump({dropped!r}))", on=root)
  assert isinstance(went, str)
  await settle()
  new = engine.peek(went)
  assert isinstance(new, str)
  await engine.rung('cd(".")', on=new)
  await engine.rung('read("a.txt")', on=new)
  told = [one for one in paragraphs(engine.turns(on=new)) if f"_path = {tilded(top)!r}\n" in one]
  # The word joins a folder and a name with a slash, which a path of Windows takes beside its backslashes.
  assert [str(engine.get(one.split("\n")[0][1:])[4]).replace("\\", "/") for one in told] == [
    tilded(top).replace("\\", "/")
  ]


async def test_a_memory_file_that_a_carried_turn_shows_whole_enters_the_chain_no_more(tmp_path: Path) -> None:
  """A memory file that a carried turn of the chain shows whole, as a turn that a checkpoint carries with no act of the life, enters the chain no more, since its model read it."""
  top = noted(tmp_path / "work", "one\ntwo\n")
  _, root = extended("memory", tmp_path)
  note = f"#read99\nread99_path = {tilded(top)!r}\n<s:read99_text>\none\ntwo</s:read99_text>"
  engine.say("prefix", root, [("tell", "read99", "journal", [note])])
  await engine.rung("close(remember())", on=root)
  assert recalled(root, tmp_path) == [memorized(top, "one\ntwo\n")]


async def test_a_memory_file_that_a_kept_turn_shows_enters_the_chain_no_more(tmp_path: Path) -> None:
  """A memory file that a kept turn of the chain shows, as a jump keeps the tell of a read whose done stays on the chain
  that made it, enters the chain no more, since its model read it."""
  top = noted(tmp_path / "work", "one\ntwo\n")
  _, root = extended("memory", tmp_path)
  word = f"read({tilded(top)!r})"
  other = await engine.rung(f"c = chain('other')\nawait rung({word!r}, on=c)\nclose(str(c))", on=root)
  kept = [x for x in engine.transcript(on=str(other)) if x[0] == "tell" and x[1].startswith("read")]
  engine.say("prefix", root, kept)
  await engine.rung("close(remember())", on=root)
  assert recalled(root, tmp_path) == [memorized(top, "one\ntwo\n")]
