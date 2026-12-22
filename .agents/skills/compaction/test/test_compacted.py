"""compacted, a chain that compacts itself and goes on in the chain that it jumps to."""

from collections.abc import Callable
from pathlib import Path

from conftest import settle, until
from furb import engine
from furb.engine import Act, Text
from skills.conftest import FULL, compacting, extended, ring

GIST = "close(([], 'gist'))"
"""GIST is the word of a model that chooses no act and sums the rest up as gist."""
ONCE = "y = 2\ndebug(t'{y}')"
"""ONCE is a word that binds y, after which AGAIN keeps the chain from compacting again."""


async def wrapped(
  tmp_path: Path, *words: str, chooser: str = GIST, ends: Callable[[str], bool] | None = None
) -> tuple[str, Act[int]]:
  """A life whose root compacted wraps, after the words given, whose model answers x = 1, then ONCE, then close(x + y),
  and whose model of the choice answers with the chooser: the root and the prompt go, which it awaited."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  for word in words:
    await engine.rung(word, on=root)
  sand.cost = FULL
  sand.script[root] = ["x = 1\ndebug(t'{x}')", chooser, ONCE, "close(x + y)"]
  act = engine.prompt(int, "go", on=root)
  await act
  await until(lambda: (ends or compacted_on)(root))
  return root, act


def jumps(by: str) -> list[tuple]:
  """The jumps that an act made, by their names."""
  made = [one for n in range(1, 9) if (one := engine.get(f"jump{n}")) is not None]
  return [one for one in made if one[2] == by]


def made(by: str = "compacted1") -> list[str]:
  """The words of the jumps that an act made."""
  return [str(one[5]) for one in jumps(by)]


def compacted_on(_: str, by: str = "compacted1") -> bool:
  """Whether a jump that an act made is over: the fact that ends a step of compaction."""
  return any(engine.over(one[1]) for one in jumps(by))


def told_kept(root: str) -> bool:
  """Whether the chain was told that it was kept as it is: the fact that ends a refused choice."""
  return any(a[0] == "tell" and "kept the chain as it is" in str(a[3]) for a in engine.transcript(root))


def opened(chain: str, message: str) -> bool:
  """Whether a prompt of a message is open on a chain."""
  return any(a[0] == "prompt" and a[5] == message and not engine.over(str(a[1])) for a in engine.transcript(chain))


def asked(chain: str, message: str) -> str:
  """The prompt of a message on a chain."""
  return next(str(a[1]) for a in engine.transcript(chain) if a[0] == "prompt" and a[5] == message)


def choices(root: str) -> list[tuple]:
  """The prompts of choice on a chain."""
  return [a for a in engine.transcript(root) if a[0] == "prompt" and a[4] == "tuple"]


async def test_compacted_wraps_a_chain(tmp_path: Path) -> None:
  """compacted() wraps a chain: after an answer that reads more than SHARE of the window of the actor that the chain asks next, as its module binds it, it asks choice() of the chain, and at the next reply on the chain once that came, it compacts the chain, which it wraps still."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = FULL
  sand.script[root] = ["x = 1\ndebug(t'{x}')", GIST, "actor = None\nclose(3)"]
  assert await engine.prompt(int, "go", to="m/low", on=root) == 3
  await until(lambda: compacted_on(root))
  assert isinstance(engine.peek("jump1"), engine.Refused)
  assert engine.scope(root) == root and told_kept(root)

  await engine.rung("actor = 'm/low'", on=root)
  sand.cost = (1000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(15)"]
  assert await engine.prompt(int, "small", on=root) == 15
  assert (len(choices(root)), len(jumps("compacted1"))) == (1, 1)
  sand.cost = (390000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(42)", GIST, "close(7)"]
  assert await engine.prompt(int, "large", on=root) == 42
  await settle()
  assert (len(choices(root)), len(jumps("compacted1"))) == (2, 1)
  assert await engine.prompt(int, "more", on=root) == 7
  await until(lambda: engine.scope(root) != root)
  assert made() == ["<s:summary>\ngist</s:summary>\nreground()"] * 2


async def test_the_chain_keeps_the_acts_that_the_model_chose(tmp_path: Path) -> None:
  """The chain keeps the acts that the model chose, each act said on the chain after it asked, and of each path only the last read or write, and the summary of the model."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  await engine.rung("write(Text('c.txt', 'c'))\nwrite(Text('d.txt', 'd'))\nread('a.txt')", on=root)
  held = {
    str(a[4].path if isinstance(a[4], Text) else a[4]): str(a[1])
    for a in engine.transcript(root)
    if a[0] in ("read", "write")
  }
  sand.cost = FULL
  chooser = f"close(([{held['c.txt']!r}, {held['a.txt']!r}], 'gist'))"
  sand.script[root] = ["read('a.txt')\nx = 1", chooser, ONCE, "close(x + y)"]
  assert await engine.prompt(int, "go", on=root) == 3
  await until(lambda: compacted_on(root))
  new = engine.scope(root)
  told = {a[1] for a in engine.transcript(new) if a[0] == "tell"}
  again = [a[1] for a in engine.transcript(new) if a[0] == "read" and a[4] == "a.txt" and a[1] != held["a.txt"]]
  assert held["c.txt"] in told and held["d.txt"] not in told and held["a.txt"] not in told
  assert again[0] in told and engine.module(new)["summary"] == "gist"


async def test_when_the_model_gives_no_tuple_it_compacts_the_chain_with_filters(tmp_path: Path) -> None:
  """When the model gives no tuple of a list and a str, it compacts the chain with FILTERS and no summary of the model."""
  root, act = await wrapped(tmp_path, "FILTERS = [lambda acts: []]\nread('a.txt')", chooser="close((1, 2))")
  assert engine.peek(act) == 3 and made() == ["reground()"]
  (one,) = [a[1] for a in engine.transcript(root) if a[0] == "read" and a[4] == "a.txt"]
  assert [a for a in engine.transcript(engine.scope(root)) if a[0] == "tell" and a[1] == one] == []


async def test_it_stops_and_pauses_nothing(tmp_path: Path) -> None:
  """It stops and pauses nothing, so each open prompt and each thread goes on in the chain that it compacts to, and each word that runs ends first."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = FULL
  word = "w = prompt(int, 'work', on=chain('worker'))\nn = await prompt(int, 'n', to=OPERATOR)\nclose(n + await w)"
  worker = "v = await prompt(int, 'w?', to=OPERATOR)\nclose(v)"
  sand.script.update({root: [word, GIST, "close(None)"], "chain2": [worker]})
  act = engine.prompt(int, "go", on=root)
  await until(lambda: opened(root, "n") and opened("chain2", "w?"))
  engine.prompt(None, "poke", on=root)
  await until(lambda: bool(jumps("compacted1")))
  ran = next(str(a[4]) for a in engine.transcript(root) if a[0] == "run" and a[5] == word)
  assert (engine.scope(root), engine.over(ran), engine.over(act)) == (root, False, False)
  engine.close(5, asked("chain2", "w?"))
  engine.close(2, asked(root, "n"))
  assert await act == 7
  await until(lambda: compacted_on(root))
  assert made() == ["<s:summary>\ngist</s:summary>\nreground()"] and engine.over(ran)
  assert [a for one in (root, "chain2") for a in engine.transcript(one) if a[0] == "pause"] == []


async def test_after_it_compacts_it_asks_choice_again_only_past_again(tmp_path: Path) -> None:
  """After it compacts the chain, it asks choice() again only after an answer that reads more tokens than the larger of SHARE of the window and the tokens of the first answer after that compaction plus AGAIN of the window, so a compaction that leaves the chain near SHARE is no loop, and a stand that changes the actor of the standing drops that floor."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = FULL
  sand.script[root] = ["x = 1\ndebug(t'{x}')", GIST, "y = 2\ndebug(t'{y}')", "z = 3\ndebug(t'{z}')", "close(x + y + z)"]
  assert await engine.prompt(int, "go", on=root) == 6
  await until(lambda: compacted_on(root))
  asked = lambda: {a[1] for a in [*choices(root), *choices(engine.scope(root))]}  # noqa: E731
  assert len(asked()) == 1 and engine.scope(root) != root
  sand.cost = (370000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(1)"]
  assert await engine.prompt(int, "more", on=root) == 1
  await until(lambda: len(asked()) == 2)


async def test_it_never_completes(tmp_path: Path) -> None:
  """It never completes."""
  sand, root, _ = compacting(tmp_path)
  sand.cost = FULL
  sand.script[root] = ["w = compacted()\ndebug(t'{w}')", "x = 1\ndebug(t'{x}')", GIST, "close(1)"]
  assert await engine.prompt(int, "go", on=root) == 1
  watcher = engine.module(root)["w"]
  await until(lambda: compacted_on(root, watcher))
  assert made(watcher) == ["<s:summary>\ngist</s:summary>\nreground()"]
  assert engine.peek(watcher, "open") == "open"


async def test_when_the_choice_ends_refused_it_keeps_the_chain_as_it_is(tmp_path: Path) -> None:
  """When the choice ends refused, it keeps the chain as it is, tells why, and asks no choice again."""
  root, act = await wrapped(tmp_path, chooser="close(Refused('no choice'))", ends=told_kept)
  assert engine.peek(act) == 3
  assert made() == []
  assert len(choices(root)) == 1


async def test_it_keeps_no_act_that_the_choice_made(tmp_path: Path) -> None:
  """It keeps no act that the choice made, such as a capture of the chain, unless the model chose it."""
  root, act = await wrapped(tmp_path, chooser="write(Text('e.txt', 'e'))\nclose(([], 'gist'))")
  (wrote,) = [str(a[1]) for a in engine.transcript(root) if a[0] == "write"]
  assert engine.peek(act) == 3 and made() == ["<s:summary>\ngist</s:summary>\nreground()"]
  assert [a for a in engine.transcript(engine.scope(root)) if a[1] == wrote] == []


async def test_when_the_chain_waits_idle_seconds_it_compacts_at_once(tmp_path: Path) -> None:
  """When the chain waits IDLE seconds after a reply that read IDLE_TOKENS or more, with no reply or jump that runs and no word that runs a step, it compacts the chain at once to what the model chose, and asks choice() first when it has not, and a word that awaits an act goes on in the chain that it compacts to."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = FULL
  sand.script[root] = ["close(1)", GIST]
  assert await engine.prompt(int, "go", on=root) == 1
  await settle()
  assert (jumps("compacted1"), len(choices(root))) == ([], 1)
  ring(root)
  await until(lambda: compacted_on(root))
  sand.cost = (200000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(2)", GIST]
  assert await engine.prompt(int, "more", on=root) == 2
  await settle()
  assert len(jumps("compacted1")) == 1 and choices(engine.scope(root)) == []
  ring(engine.scope(root))
  await until(lambda: len(jumps("compacted1")) == 2 and all(engine.over(one[1]) for one in jumps("compacted1")))
  assert made() == ["<s:summary>\ngist</s:summary>\nreground()", "<s:summary>\ngist</s:summary>\nreground()"]

  (tmp_path / "awaits").mkdir()
  sand, root, _ = compacting(tmp_path / "awaits")
  await engine.rung("compacted()", on=root)
  sand.cost = (200000, 0, 0, 0, 0.0)
  sand.script[root] = ["n = await prompt(int, 'n', to=OPERATOR)\ndebug(t'{n}')", GIST, "close(7)"]
  act = engine.prompt(int, "go", on=root)
  await until(lambda: opened(root, "n"))
  await settle()
  waited = asked(root, "n")
  ring(root)
  await until(lambda: engine.scope(root) != root)
  assert (made(), engine.over(waited), engine.over(act)) == (
    ["<s:summary>\ngist</s:summary>\nreground()"],
    False,
    False,
  )
  engine.close(5, waited)
  assert await act == 7


async def test_after_a_jump_it_compacts_a_chain_that_waits_only_after_a_reply_on_the_new_chain(tmp_path: Path) -> None:
  """After a jump, it does so only after a reply on the new chain."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = FULL
  sand.script[root] = ["x = 1\ndebug(t'{x}')", GIST, "close(x)", "close(2)"]
  assert await engine.prompt(int, "go", on=root) == 1
  await until(lambda: compacted_on(root))
  second = engine.scope(root)
  ring(root)
  await settle()
  assert (second != root, choices(second), len(jumps("compacted1"))) == (True, [], 1)
  assert await engine.prompt(int, "more", on=root) == 2
  await engine.rung("clear()", on=root)
  await until(lambda: engine.scope(root) != second)
  ring(second)
  await settle()
  assert (choices(engine.scope(root)), len(jumps("compacted1"))) == ([], 1)


async def test_it_waits_on_one_act_wait_at_a_time_and_on_none_while_the_last_reply_read_less_than_idle_tokens(
  tmp_path: Path,
) -> None:
  """It waits on one act wait at a time, and on none while the last reply of the chain read less than IDLE_TOKENS, so a chain that reads less holds no pending act."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.script[root] = ["close(1)", "close(2)"]
  assert [await engine.prompt(int, "small", on=root) for _ in range(2)] == [1, 2]
  assert engine.transcript(root, "wait") == []
  sand.cost = (200000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(3)", "close(4)", "close(5)"]
  assert [await engine.prompt(int, "large", on=root) for _ in range(3)] == [3, 4, 5]
  await settle()
  waits = [str(a[1]) for a in engine.transcript(root, "wait")]
  assert len(waits) == 3 and [one for one in waits if not engine.over(one)] == waits[-1:]


async def test_a_stand_to_a_smaller_window_asks_the_choice_of_the_model_that_wrote_the_last_answer(
  tmp_path: Path,
) -> None:
  """When a stand changes the actor of the standing, compacted measures the last answer against the window of the new actor, and asks choice() at once, of the model that wrote that answer, when it reads past SHARE of that window, so a switch to a smaller window compacts the chain while the cache of that model holds."""
  sand, root, _ = compacting(tmp_path)
  await engine.rung("compacted()", on=root)
  sand.cost = (150000, 0, 0, 0, 0.0)
  sand.script[root] = ["close(1)"]
  assert await engine.prompt(int, "big", on=root) == 1
  asked = [a for a in engine.transcript(root) if a[0] == "prompt" and a[4] == "tuple"]
  assert asked == []
  sand.script[root] = ["close(([], ''))"]
  stood = sand.stands
  assert isinstance(stood, list)
  sand.stands = [stood[0], stood[1], "n/low", *stood[3:]]
  engine.stand(engine.ROOT)
  asked = [a for a in engine.transcript(root) if a[0] == "prompt" and a[4] == "tuple"]
  assert [a[6] for a in asked] == ["m/low"]


async def test_compacted_serves_the_definitions_of_its_chain_at_chain(tmp_path: Path) -> None:
  """compacted() serves the door chain:// of its chain: a read of chain:// gives the definitions() of the chain, joined by a blank line, so read("chain://", defined(name)) tells one of them."""
  _, root = extended("compaction", tmp_path, lives=True, also=("skills",))
  await settle()
  await engine.rung("def f():\n  return 1\n\ndef g():\n  return 2", on=root)
  got = await engine.rung("close(read('chain://', defined('g')))", on=root)
  assert got == Text("chain://", "def f():\n  return 1\n\ndef g():\n  return 2")
  told = [
    "\n".join(map(str, a[3] if isinstance(a[3], list) else []))
    for a in engine.transcript(root)
    if a[0] == "tell" and "chain://" in str(a[3])
  ]
  assert "def g():\n  return 2" in told[-1] and "def f()" not in told[-1]


async def test_a_write_of_chain_plays_each_definition_that_changed(tmp_path: Path) -> None:
  """A write of a text of chain:// plays as a rung of the chain each definition of the text that the chain does not hold as it stands, and gives the text, so a model edits a definition as it edits a file."""
  _, root = extended("compaction", tmp_path, lives=True, also=("skills",))
  await settle()
  await engine.rung("def f():\n  return 1\n\ndef g():\n  return 2", on=root)
  got = await engine.rung("t = read('chain://', HIDDEN)\nclose(write(t.replace('return 2', 'return 3')))", on=root)
  await settle()
  assert got == Text("chain://", "def f():\n  return 1\n\ndef g():\n  return 3")
  played = [a[4] for a in engine.transcript(root) if a[0] == "rung" and str(a[4]).startswith("def ")]
  assert played == ["def f():\n  return 1\n\ndef g():\n  return 2", "def g():\n  return 3"]
  assert engine.module(root)["g"]() == 3
