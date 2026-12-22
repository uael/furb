"""supersede, the chain that jumps to a chain that keeps what a filter keeps."""

from pathlib import Path

from conftest import chained, settle, tilded
from furb import checkpoint, engine
from skills.conftest import compacting, extended, noted, skilled


async def test_supersede_jumps_the_chain_to_a_chain_that_keeps_what_the_filter_kept(tmp_path: Path) -> None:
  """supersede(keep) jumps the chain of the caller to a chain that keeps what the filter keep kept of its acts, and runs word there first, and gives the jump."""
  sand, root, _ = compacting(tmp_path)
  # Two turns that the chain carried from another record, each an act that a filter keeps or drops by its name.
  turn = ("assistant", "x = 1", (1, 2, 3, 4, 0.5), None)
  carried = [
    (kind, f"reply{n}", f"carry{n}", *words) for n in (0, 7) for kind, *words in [("reply", root, "m"), ("done", turn)]
  ]
  engine.say("prefix", root, carried)
  kept, dropped = engine.bash("echo kept", on=root), engine.bash("echo hi", on=root)
  await settle()
  sand.script[root] = [f"close(supersede(take({dropped!r}, 'reply0', inside=False), word='w = 1'))"]
  went = await engine.prompt(str, "cut", on=root)
  await settle()
  new = str(engine.peek(went))
  assert (engine.get(went)[0], engine.get(new)[5], engine.scope(root)) == ("jump", root, new)
  held = {a[1] for a in engine.transcript(new)}
  assert (kept in held, dropped in held, engine.module(new)["w"]) == (True, False, 1)
  assert [a for a in engine.transcript(new) if a in carried] == carried[2:]


async def test_so_each_name_of_the_chain_names_a_chain_with_fewer_turns(tmp_path: Path) -> None:
  """So each name of the chain then names a chain with fewer turns, with its module, its open prompts and its threads, and the turns of the chain stay as its model read them."""
  sand, root, _ = compacting(tmp_path)
  assert await engine.rung("k = 7\nread('a.txt')", on=root) is None
  asked = engine.prompt(int, "n", to=engine.OPERATOR, on=root)
  sand.script[root] = ["supersede(lambda _: [])", "close(k)"]
  the = engine.prompt(int, "the k", on=root)
  assert await the == 7
  turns, new = engine.turns(on=root), engine.scope(root)
  assert new != root and len(str(engine.turns(on=new))) < len(str(turns))
  assert [a for a in engine.transcript(new) if a[0] == "tell" and "a.txt" in str(a)] == []
  assert "a.txt" in str(turns) and not engine.over(asked) and engine.scope(asked) == new


async def test_supersede_keeps_whole_the_setup_that_the_model_reads_first(tmp_path: Path) -> None:
  """supersede(keep) keeps whole the setup of the chain, which is each turn before its first open, so a jump, even one that keeps nothing, leaves the doctrine and the words of the setup that its model reads first."""
  sand, root = extended("compaction", tmp_path, doctrine="Answer in python alone.\n")
  sand.files[f"{tmp_path / 'work'}/a.txt"] = "one\n"
  await settle()
  before = engine.turns(on=root)
  await engine.rung("read('a.txt')", on=root)
  await engine.rung("clear()", on=root)
  await settle()
  after = engine.turns(on=engine.scope(root))
  assert "Answer in python alone." in "\n".join(str(turn[1]) for turn in after)
  assert [turn for turn in before[:-1] if turn not in after] == []
  # A chain born after a crossing crafts its setup itself, and a jump of it keeps that setup too.
  seeds = checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), lambda word: word, {}))
  extended("compaction", tmp_path, doctrine="Answer in python alone.\n", record=seeds)
  await settle()
  kid = await chained("kid")
  before = engine.turns(on=kid)
  assert "Answer in python alone." in str(before)
  await engine.rung("clear()", on=kid)
  await settle()
  after = engine.turns(on=engine.scope(kid))
  assert engine.scope(kid) != kid and [turn for turn in before[:-1] if turn not in after] == []


async def test_supersede_keeps_one_copy_of_each_file_of_the_setup_as_it_is_now(tmp_path: Path) -> None:
  """The chain that supersede(keep) makes holds one copy of each file of the setup and of each skill that it keeps, as it is now: its first word runs renew() of the files and skill() of the skills whose text changed, and it holds no text that changed, that the World refuses or that is a doctrine of another path."""
  work, doctrine = tmp_path / "work", tmp_path / "DOCTRINE.md"
  memory = noted(work, "Use one tree.\nStay short.\n")
  skilled(work / ".furb" / "skills", "brew", "name: brew\ndescription: A drink.")
  also = ("memory", "skills")
  sand, root = extended("compaction", tmp_path, doctrine="Answer in python.\n", also=also)
  await settle()
  await engine.rung("await skill('brew')", on=root)

  async def compacted(*lines: str) -> tuple[list[int], str]:
    """How many times the turns of the root hold each line after a compaction, and the word that its jump runs."""
    here = engine.scope(root)
    await engine.rung("compact()", on=here)
    await settle(300)
    assert engine.scope(root) != here
    whole = "\n".join(str(one[1]) for one in engine.turns(on=engine.scope(root)))
    return [whole.count(one) for one in lines], str(engine.transcript(here, "jump")[-1][5])

  assert await compacted("Use one tree.", "Stay short.", "Answer in python.", "Steps.") == ([1, 1, 1, 1], "reground()")
  noted(work, "Use two trees.\nStay short.\n")
  noted(work / ".furb" / "skills" / "brew", "---\nname: brew\ndescription: A drink.\n---\nPour.\n", "SKILL.md")
  noted(tmp_path, "Answer in code.\n", "DOCTRINE.md")
  told = f"renew({str(doctrine)!r}, {tilded(memory)!r})\nskill('brew')\nreground()"
  now = ("Use one tree.", "Answer in python.", "Steps.", "Use two trees.", "Stay short.", "Answer in code.", "Pour.")
  assert await compacted(*now) == ([0, 0, 0, 1, 1, 1, 1], told)
  # The files that the first word renewed stay files of the setup, so the next compaction keeps each, also after a
  # crossing.
  assert await compacted(*now) == ([0, 0, 0, 1, 1, 1, 1], "reground()")
  seeds = checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), lambda word: word, {}))
  sand, root = extended("compaction", tmp_path, doctrine="Answer in code.\n", also=also, record=seeds)
  await settle(300)
  assert await compacted(*now) == ([0, 0, 0, 1, 1, 1, 1], "reground()")
  # A file that is gone leaves the chain, and so does the doctrine that the standing names no more.
  memory.unlink()
  moved = noted(tmp_path / "moved", "Answer in words.\n", "DOCTRINE.md")
  assert isinstance(sand.stands, list)
  sand.stands = [*sand.stands[:3], str(moved), *sand.stands[4:]]
  engine.stand(engine.scope(root))
  await settle(300)
  gone, _ = await compacted("Use two trees.", "Stay short.", "Answer in code.", "Answer in words.", "Pour.")
  assert gone == [0, 0, 0, 1, 1]


async def test_supersede_reads_no_name_that_the_module_of_the_chain_binds(tmp_path: Path) -> None:
  """With no filter, supersede() keeps every act of the chain, and it reads no builtin from the module of the chain, which a word may bind to a str."""
  _, root, _ = compacting(tmp_path)
  assert await engine.rung("read('a.txt')", on=root) is None
  acts = {a[1] for a in engine.transcript(root) if engine.question(a)}
  assert await engine.rung("globals()['list'] = 'ls -la'\ncut = supersede()", on=root) is None
  await settle()
  new = str(engine.peek(engine.module(root)["cut"]))
  assert acts <= {a[1] for a in engine.transcript(new)}
  assert engine.module(new)["list"] == "ls -la"


async def test_supersede_lists_the_first_line_of_each_definition(tmp_path: Path) -> None:
  """When the chain holds a definition, supersede() runs after word a read of chain:// that shows the first line of each, so the model of the new chain reads the names that its module holds."""
  _, root = extended("compaction", tmp_path, lives=True, also=("skills",))
  await settle()
  cleared = await engine.rung("close(clear())", on=root)
  await settle()
  bare = engine.scope(root)
  await engine.rung("async def f(x):\n  return x\n\nclass K:\n  def m(self):\n    pass", on=bare)
  went = await engine.rung("close(supersede(word='w = 1'))", on=bare)
  await settle()
  new = engine.scope(root)
  assert [engine.get(str(one))[5] for one in (cleared, went)] == [
    "",
    "w = 1\nread('chain://', grep('^(async def|def|class) '))",
  ]
  told = [
    "\n".join(map(str, a[3] if isinstance(a[3], list) else []))
    for a in engine.transcript(new)
    if a[0] == "tell" and "chain://" in str(a[3])
  ]
  assert "async def f(x):\nclass K:" in told[-1] and "return x" not in told[-1]
  assert engine.module(new)["w"] == 1
