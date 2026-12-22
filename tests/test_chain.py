"""chain, the act that holds facts, with a module and a working directory of its own."""

import asyncio
import symtable
from asyncio import CancelledError
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import pytest

import furb
from conftest import (
  DOOR,
  HELD,
  HELD_FILES,
  RAISED,
  STANDS,
  Py,
  Sand,
  World,
  acts,
  born,
  chained,
  definitions,
  fresh,
  granting,
  heads,
  ids,
  journaled,
  lasting,
  life,
  named,
  opened,
  paragraphs,
  plain,
  posed,
  prompted,
  ran,
  relived,
  said,
  seen,
  settle,
  sown,
  stood,
  until,
  waiting,
  world_says,
  wrote,
)
from furb import checkpoint, engine
from furb.engine import OPERATOR, ROOT, Act, Refused, Text, take


def binding(id: str, of: str = "object") -> str:
  """The statement that binds the name of an act to the act, as a paragraph shows it."""
  return f"{id}: Act[{of}] = Act({id!r})"


def steps(log: list[tuple], by: str) -> list[str]:
  """The rungs that one act made, in the order the life made them."""
  return [a[1] for a in said(log, "rung") if a[2] == by]


def on(a: tuple) -> str:
  """The chain a fact is on: the chain a question names, and the scope of the act that any other fact is about."""
  return a[3] if engine.question(a) else engine.scope(a[1])


def defined(text: str) -> set[str]:
  """The names a file of python binds at its top, as python reads the file."""
  table = symtable.symtable(text, "engine.py", "exec")
  return {s.get_name() for s in table.get_symbols() if s.is_assigned() or s.is_imported()}


async def told_read() -> tuple[Sand, list[tuple], str, Act, Act]:
  """A life whose root reads a file, then reads the text that the read told: the World, what was said, the root, and
  the two rungs."""
  sand, log, root = born()
  first = engine.rung("t = read('a.txt')", on=root)
  assert await first is None
  second = engine.rung("got = read1_text", on=root)
  assert await second is None
  return sand, log, root, first, second


async def test_chain_says_what_a_chain_does() -> None:
  """chain says what a chain does: how it is opened, what it tells, and what it answers for."""
  _, _, root = born()
  two = engine.chain("two", source=root)
  await settle()
  assert isinstance(two, Act) and engine.peek(two) is None
  assert paragraphs(engine.turns(on=two)) == [opened(root, "root"), opened(two, "two", root)]
  assert engine.program(two) == {}
  assert engine.standing() == STANDS


async def test_boot_gives_the_root_and_chain_gives_the_chain_which_never_settles() -> None:
  """boot gives the root, and chain gives the chain, which never settles."""
  _, log, root = born()
  two = await chained("two")
  assert (root, two) == ("chain1", "chain2")
  assert engine.peek(root) is None and engine.peek(two) is None
  assert [a for a in said(log, "done") if a[1] in (root, two)] == []


async def test_the_open_of_a_chain_with_a_source_binds_its_label_and_its_source() -> None:
  """The open of a chain with a source binds its label and its source."""
  _, _, root = born()
  twin = engine.chain("twin", source=root)
  bare = engine.chain(source=root)
  await settle()
  opens = "#chain2\nchain2_label = 'twin'\nchain2_source = 'chain1'\nchain2: Act[Never] = Act('chain2')"
  assert paragraphs(engine.turns(on=twin))[-1] == opened(twin, "twin", root) == opens
  opens = "#chain3\nchain3_source = 'chain1'\nchain3: Act[Never] = Act('chain3')"
  assert paragraphs(engine.turns(on=bare))[-1] == opened(bare, "", root) == opens


async def test_the_open_of_a_chain_with_no_source_binds_its_actor_and_the_chain_whose_module_gave_it_or_stand_when_the_standing_did() -> (
  None
):
  """The open of a chain with no source binds its actor, and the chain whose module gave it, or stand when the standing did."""
  _, _, root = born("actor = 'n/low'\nkid = chain('kid')\nclose(kid)", "close(None)")
  kid = await engine.prompt(str, "open one", on=root)
  ours = await chained("ours")
  await settle()
  assert paragraphs(engine.turns(on=kid))[-1] == opened(kid, "kid", actor="n/low", via=root)
  assert paragraphs(engine.turns(on=ours))[-1] == opened(ours, "ours")


async def test_the_entry_that_opens_a_chain_with_a_source_carries_its_label_after_the_prefix() -> None:
  """The entry that opens a chain with a source carries its label, after the prefix."""
  _, _, root = born("close(1)")
  assert await engine.prompt(int, "count", on=root) == 1
  await settle()
  was = list(engine.transcript(root))
  twin = await chained("twin", root)
  opens = ("tell", twin, twin, opened(twin, "twin", root).rsplit("\n", 1))
  assert engine.transcript(twin)[: len(was) + 2] == [*was, ("started", twin, twin), opens]


async def test_chain_gives_the_new_chain_which_never_completes() -> None:
  """chain gives the new chain, which never completes."""
  _, log, root = born()
  twin = await chained("twin", root)
  assert twin == "chain2" and engine.peek(twin) is None
  assert [a for a in said(log, "done") if a[1] == twin] == []


async def test_boot_gives_the_root_as_an_act_of_never_and_the_root_never_completes() -> None:
  """boot gives the root as an act of Never, and the root never completes."""
  sand, _, root = born()
  await engine.rung("k = 1", on=root)
  await settle()
  one = engine.boot(journaled(list(sand.record)), kernel=Py().kernel(), world=Sand().hears())
  await settle(300)
  assert one == root and engine.peek(one) is None


async def test_the_engine_makes_a_chain_in_one_way_by_running_its_ladder() -> None:
  """The engine makes a chain in one way: by running its rungs."""
  _, log, root = born()
  laid = engine.rung("k = 1", on=root)
  await laid
  twin = await chained("twin", root)
  told = fresh(root)
  assert ran(log) == [told, "k = 1", opened(twin, "twin", root), told, "k = 1"] and engine.module(twin)["k"] == 1
  await engine.rung("later = 2", on=root)
  assert "later" not in engine.module(twin)


async def test_in_a_chain_with_a_source_the_ladder_of_the_origin_runs_again_in_its_module() -> None:
  """In a chain with a source the rungs of the origin that are over at that source run again in the module of the new chain."""
  _, log, root = born("a = 1\ndebug(t'go')", "close(a + 1)")
  one = engine.prompt(int, "count", on=root)
  assert await one == 2
  await settle()
  twin = await chained("twin", root)
  first, second = steps(log, one)
  told = [
    fresh(root, prompted(one, "int", "count"), f"#{first} advance on {one}"),
    f"#{first} debugged\n{first}_debug = 'go'\n\n#{second} advance on {one}",
  ]
  words = [told[0], "a = 1\ndebug(t'go')", told[1], "close(a + 1)"]
  theirs = [opened(twin, "twin", root), *words]
  assert [(a[3], a[5]) for a in said(log, "run")] == [(root, word) for word in words] + [
    (twin, word) for word in theirs
  ]
  assert engine.module(twin)["a"] == 1 and engine.module(twin)["__name__"] == twin


async def test_a_chain_given_a_source_stands_on_that_one() -> None:
  """A chain given a source stands on that one: it retells the words of it as they stand, each rung of it retelling a rung of that one, so that it makes the same acts and shares them, and what it holds of the transcript of that one is what its filter kept, though it runs every word all the same, so what it holds bound is more than its turns say."""
  _, log, root = born("x = bash('echo hi')\nn = (await x).code\nclose(1)", "close(None)")
  assert await engine.prompt(int, "run it", on=root) == 1
  assert await engine.prompt(None, "look", on=root) is None
  await settle()
  command = said(log, "bash")[0][1]
  program = engine.program(root)
  narrow = engine.chain("narrow", source=root, filter=take(command, inside=False))
  await settle()
  retold = [a for a in said(log, "rung") if a[3] == narrow]
  assert [(a[4], a[5]) for a in retold] == [(word, one) for one, word in program.items()]
  assert [a[1] for a in said(log, "bash")] == [command]
  assert engine.module(narrow)["n"] == 0 and engine.module(narrow)[command] == command
  assert command in named(engine.turns(on=root)) and command not in named(engine.turns(on=narrow))


async def test_a_prompt_to_an_actor_its_roster_does_not_hold_it_closes_with_the_refusal() -> None:
  """A prompt to an actor its roster does not hold it closes with the refusal."""
  _, _, root = born()
  for to in ("ghost", "n/high"):
    one = engine.prompt(int, "hi", to=to, on=root)
    await settle()
    got = engine.peek(one)
    assert isinstance(got, Refused) and str(got) == f"No model is {to}."


async def test_a_chain_that_the_word_of_a_rung_opens_is_a_scope_of_its_own() -> None:
  """A chain that the word of a rung opens is a scope of its own: its words are on itself, though the chain fact itself stands on the chain of the rung that opened it; and when that rung is retold, the word makes the same chain, since a rung that retells another shares the acts it makes, so a word that opens a chain opens it once."""
  sand, log, root = born("side = chain('side', source=__name__)\nclose(side)", "close(None)")
  side = await engine.prompt(str, "fork one", on=root)
  await settle()
  twin = await chained("twin", root, 200)
  assert [a[1] for a in said(log, "chain")] == [root, side, twin]
  assert [a[3] for a in said(log, "chain") if a[1] == side] == [root]
  sand.script[side] = ["x = bash('echo hi')\nawait x\nclose((await x).code)", "close(None)"]
  assert await engine.prompt(int, "count", on=side) == 0
  assert [a[3] for a in said(log, "bash")] == [side]


async def test_a_step_whose_word_never_ran_is_a_barren_step_that_raised() -> None:
  """A step whose word never ran, as a step whose reply was refused, is a barren step that raised, and a thread is due once for each fact, so a thread that asks the default actor of its chain while no roster offers it, as a value that a word bound to actor, gets at most three refused replies for each new fact and never a loop of rungs, and a later binding of actor and a new fact ask again; a prompt that names its actor closes with the first such refusal, since each later rung of it asks the same actor."""
  for bound in (["m", "low"], "ghost", None):
    _, log, root = born(f"actor = {bound!r}", f"close(str({RAISED}))")
    one = engine.prompt(str, "count", on=root)
    for _ in range(4):
      await settle()
    why = f"No model is {bound!r}." if not isinstance(bound, str) else f"No model is {bound}."
    assert [repr(engine.peek(a[1])) for a in said(log, "reply")][1:] == [repr(Refused(why))] * 3
    assert not engine.over(one)
    engine.prompt(None, "and now?", on=one)
    for _ in range(4):
      await settle()
    assert len(said(log, "reply")) == 7 and not engine.over(one)
    await engine.rung("actor = 'm/low'", on=root)
    engine.prompt(None, "go on", on=one)
    assert await asyncio.wait_for(engine.Act(one), 2) == why
  _, log, root = born()
  named = engine.prompt(str, "count", to="ghost", on=root)
  for _ in range(4):
    await settle()
  assert len(said(log, "reply")) == 1 and repr(engine.peek(named)) == repr(Refused("No model is ghost."))
  _, log, root = born("x = 1", "close(1)", cost=("many", 0, 0, 0, 0.0))
  engine.prompt(int, "count", on=root)
  for _ in range(6):
    await settle()
  refused = [str(engine.peek(a[1])) for a in said(log, "rung")[1:]]
  assert refused == ["chain1 raised TypeError(\"unsupported operand type(s) for /: 'str' and 'int'\")"] * 3


async def test_the_engine_asks_the_reply_of_each_rung_whatever_its_actor() -> None:
  """The engine asks the reply of each rung whatever its actor, and the World refuses the reply to an actor outside the roster, so that refusal is the one done of that reply."""
  _, log, root = born()
  one = engine.prompt(int, "hi", to="ghost", on=root)
  await settle()
  reply = said(log, "reply")[0]
  assert reply[4] == "ghost" and repr(engine.peek(reply[1])) == repr(Refused("No model is ghost."))
  assert repr(engine.peek(one)) == repr(engine.peek(reply[1]))


async def test_the_chain_holds_the_control_it_says_itself() -> None:
  """The chain holds the control it says itself, which tells nothing, since a control from inside a chain tells nothing to it."""
  sand, log, root = born()
  ghost = engine.prompt(int, "hi", to="ghost", on=root)
  await settle()
  assert isinstance(engine.peek(ghost), Refused)
  sand.script[root] = ["close(1)"]
  one = engine.prompt(int, "try", on=root)
  assert await one == 1
  (last,) = steps(log, one)
  held = engine.transcript(root)
  assert [(a[1], a[2]) for a in said(held, "close")] == [(ghost, root), (one, last)]
  assert [a for a in said(held, "tell") if a[3][0].split("\n")[0].split(" ")[1:2] == ["closed"]] == []
  assert [p for p in paragraphs(engine.turns(on=root)) if p.split("\n")[0].split(" ")[1:2] == ["closed"]] == []


async def test_a_chain_its_module_which_is_the_engine_itself_named_for_the_chain() -> None:
  """A chain: its module, which is the engine itself, named for the chain, since everything the file defines is the model's to call and nothing of it is bound to one chain, and what the operator would add to it, it makes a rung of, which binds it, stands in the program and is said again in a later life, a fact said from a run being on the chain of that run, and a word that wants a chain of its own giving the name of its own as the source."""
  sand, log, root = born()
  assert engine.module(root)["__name__"] == root and engine.module(root)["bash"] is engine.bash
  laid = engine.rung("k = 21", on=root)
  await laid
  program = engine.program(root)
  assert list(program.values()) == [fresh(root), "k = 21"] and engine.module(root)["k"] == 21
  sand.script[root] = ["x = bash('echo hi')\nawait x\nclose(1)", "close(None)"]
  assert await engine.prompt(int, "run it", on=root) == 1
  await settle()
  assert said(log, "bash")[0][3] == root
  _, over = life(Sand(), list(sand.record))
  await settle(300)
  assert engine.module(over)["k"] == 21
  own = await engine.rung("close(chain('own', source=__name__))", on=over)
  assert isinstance(own, str) and engine.get(own)[4:] == ("own", over)


async def test_a_chain_is_chain_n_whether_boot_or_chain_opened_it_and_the_root_is_chain1() -> None:
  """A chain is chainN whether boot or chain opened it, and the root is chain1."""
  sand, log, root = born()
  two = engine.chain("two")
  sand.script[root] = ["side = chain('side')\nclose(side)"]
  one = engine.prompt(str, "fork one", on=root)
  theirs = await one
  assert (root, two, theirs) == ("chain1", "chain2", "chain3")
  assert [a[1:3] for a in said(log, "chain")] == [(root, OPERATOR), (two, OPERATOR), (theirs, steps(log, one)[0])]


async def test_a_chain_is_an_act_of_never_so_the_chain_never_completes() -> None:
  """A chain is an act of Never, so the chain never completes."""
  _, log, _ = born()
  two = await chained("two")
  assert engine.peek(two) is None and [a for a in said(log, "done") if a[1] == two] == []


async def test_the_turns_of_a_chain_tell_the_acts_of_the_operator() -> None:
  """The turns of a chain tell the acts of the operator."""
  _, _, root = born()
  step = engine.rung("k = 1", on=root)
  assert await step is None
  one = engine.prompt(int, "how many?", to=OPERATOR, on=root)
  await settle()
  assert paragraphs(engine.turns(on=root)) == [opened(root, "root"), "k = 1", prompted(one, "int", "how many?")]


async def test_the_transcript_of_a_chain_is_the_facts_on_it_in_the_order_it_heard_them() -> None:
  """The transcript of a chain is the facts on it, in the order they were said."""
  _, log, root = born("close(1)")
  one = engine.prompt(int, "count", on=root)
  assert await one == 1
  await settle()
  held = engine.transcript(root)
  assert all(on(a) == root for a in held)
  assert ids(held) == ["stand1", one, *steps(log, one), "run1", "reply1", "run2"]
  facts, log = lasting(held), lasting(log)
  heard = [log.index(a) for a in facts if not engine.question(a)]
  assert heard == sorted(heard) and [a for a in facts if a not in log] == []


async def test_nothing_leaves_a_transcript_once_the_transcript_holds_it() -> None:
  """Nothing leaves a transcript once the transcript holds it."""
  _, _, root, one = await posed()
  was = list(engine.transcript(root))
  engine.cancel(one)
  await settle()
  now = engine.transcript(root)
  assert now[: len(was)] == was and len(now) > len(was)
  engine.say("prefix", root, [a for a in now if a[1] != one])
  assert [a[:2] for a in engine.transcript(root)][: len(now)] == [a[:2] for a in now]


async def test_an_assistant_turn_keeps_the_role_assistant_in_every_chain_made_from_the_chain() -> None:
  """An assistant turn keeps the role assistant in every chain made from the chain."""
  _, _, root = born("close(1)", "close(None)")
  assert await engine.prompt(int, "count", on=root) == 1
  await settle()
  twin = await chained("twin", root)
  assert [turn[0] for turn in engine.turns(on=twin)] == [turn[0] for turn in engine.turns(on=root)]
  assert [turn[0] for turn in engine.turns(on=twin)].count("assistant") == 1


async def test_the_engine_adds_the_acts_that_caused_a_kept_act_to_what_the_filter_kept() -> None:
  """The engine adds the acts that caused a kept act to what the filter kept."""
  _, log, root = born("x = bash('echo hi')\nawait x\nclose(1)", "close(None)")
  assert await engine.prompt(int, "run it", on=root) == 1
  await settle()
  command = said(log, "bash")[0]
  (one,) = [a[1] for a in said(log, "prompt")]
  step = command[2]
  twin = engine.chain("twin", source=root, filter=take(command[1]))
  await settle()
  assert steps(log, one) == [step]
  assert named(engine.turns(on=twin)) == [root, one, step, command[1], command[1], twin]


async def test_the_globals_of_a_chain_whose_filter_is_a_take_that_is_not_inside() -> None:
  """The globals of a chain whose filter is a take that is not inside hold the bindings of the skipped words still."""
  _, log, root = born("x = bash('echo hi')\nn = (await x).code", "close(n)")
  one = engine.prompt(int, "run it", on=root)
  assert await one == 0
  await settle()
  command, skipped = said(log, "bash")[0][1], steps(log, one)[0]
  narrow = engine.chain("narrow", source=root, filter=take(skipped, inside=False))
  await settle()
  words = [turn[1] for turn in engine.turns(on=root) if turn[0] == "assistant"]
  assert words == ["x = bash('echo hi')\nn = (await x).code", "close(n)"]
  assert [turn[1] for turn in engine.turns(on=narrow) if turn[0] == "assistant"] == words[1:]
  assert skipped not in named(engine.turns(on=narrow)) and command not in named(engine.turns(on=narrow))
  assert (engine.module(narrow)["x"], engine.module(narrow)["n"]) == (command, 0)


async def test_a_chain_with_a_source_made_after_the_rung_that_defined_a_door_has_the_door_too() -> None:
  """A chain with a source made after the rung whose word defined a door has the door too."""
  _, _, root = born(DOOR, "close(None)")
  assert await engine.prompt(int, "a door", on=root) == 1
  await settle()
  twin = await chained("twin", root)
  assert engine.read("note://a", on=twin).content == "kept"


async def test_the_globals_of_a_chain_are_those_of_a_module_named_by_the_id_of_the_chain() -> None:
  """The globals of a chain are those of a module named by the id of the chain."""
  _, _, root = born()
  two = engine.chain("two")
  assert engine.module(root)["__name__"] == root and engine.module(two)["__name__"] == two
  await engine.rung("k = 1", on=root)
  assert "k" in engine.module(root) and "k" not in engine.module(two)


async def test_every_name_that_the_file_defines_is_in_the_globals_of_a_chain() -> None:
  """Every name that the file defines is in the globals of a chain."""
  _, _, root = born()
  assert defined(Path(furb.python.__file__).read_text(encoding="utf-8")) <= set(engine.module(root))
  word = "async def count():\n  return json.loads('42')\nclose(await asyncio.gather(count()))"
  assert await engine.rung(word, on=root) == [42]


async def test_a_chain_holds_whole_every_act_made_on_the_chain() -> None:
  """A chain holds whole every act made on the chain, the rungs it makes itself among them, which tell nothing."""
  _, log, root = born("t = read('a.txt')\nx = bash('echo hi')\nawait x\nclose(1)")
  act = engine.prompt(int, "work", on=root)
  assert await act == 1
  await settle()
  held = engine.transcript(root)
  mine = [a for a in held if engine.question(a)]
  assert [a for a in acts(log).values() if a[3] == root and a not in mine] == []
  kinds = ["stand", "prompt", "rung", "run", "reply", "run", "read", "bash", "merged", "wants"]
  assert [a[0] for a in mine] == kinds
  engine.write(Text(act, ""), on=root)
  await settle()
  held = engine.transcript(root)
  assert [a for a in acts(log).values() if a[3] == root and a not in held] == []
  own = [a[1] for a in held if a[0] == "rung" and a[2] == root]
  assert own == ["rung2"] and [engine.get(one)[4:6] for one in own] == [
    (fresh(root, prompted(act, "int", "work"), "#rung1 advance on prompt1"), "rung1_told")
  ]
  assert [a for a in held if a[1] in own and a[0] == "tell"] == []
  assert [a for a in held if a[0] == "bash"] == said(log, "bash")


async def test_a_chain_holds_every_fact_on_it_and_an_act_on_another_chain_is_that_chains() -> None:
  """A chain holds every fact on it, and an act on another chain is that chain's."""
  sand, log, root = born()
  two = engine.chain("two")
  sand.script[root] = [f"p = prompt(int, 'hi', on={two!r})"]
  engine.prompt(int, "delegate", on=root)
  await settle()
  theirs = said(log, "prompt")[-1]
  held, ours = engine.transcript(two), engine.transcript(root)
  on_two = [a for a in log if (a[3] if engine.question(a) else engine.scope(a[1])) == two]
  assert sorted(lasting(held), key=repr) == sorted(lasting(on_two), key=repr)
  assert theirs in held
  assert theirs not in ours


async def test_a_prompt_that_a_step_of_another_chain_made_reads_nothing_of_that_chain() -> None:
  """A prompt that a step of another chain made reads nothing of that chain."""
  sand, log, root = born()
  two = engine.chain("two")
  sand.script[root] = [f"secret = 1\nclose(await prompt(int, 'count', on={two!r}))", "close(None)"]
  sand.script[two] = ["close(2)"]
  assert await engine.prompt(int, "delegate", on=root) == 2
  await settle()
  theirs = next(a for a in said(log, "reply") if a[3] == two)
  asked = next(a[1] for a in said(log, "prompt") if a[3] == two)
  assert paragraphs(sand.turns[theirs[1]]) == [
    opened(two, "two"),
    prompted(asked, "int", "count"),
    f"#{theirs[2]} advance on {asked}",
  ]


async def test_the_word_of_a_rung_rebinds_the_default_actor_like_any_name() -> None:
  """The word of a rung rebinds the default actor like any name, and so does an answer of a stand that changes the actor of the standing, and the last binding in record order wins."""
  sand, log, root = born("actor = 'n/low'\nclose(1)", "close(None)")
  assert await engine.prompt(int, "rebind", on=root) == 1
  await settle()
  assert engine.module(root)["actor"] == "n/low"
  sand.script[root] = ["close(2)", "close(None)"]
  assert await engine.prompt(int, "again", on=root) == 2
  assert said(log, "reply")[-1][4] == "n/low"
  await relived(Sand(), list(sand.record))
  assert engine.module(root)["actor"] == "n/low"
  await relived(Sand(stands=[STANDS[0], "/v", STANDS[2]]), list(sand.record))
  assert engine.module(root)["actor"] == "n/low"
  await relived(Sand(stands=[STANDS[0], "/w", "m/high"]), list(sand.record))
  assert engine.module(root)["actor"] == "m/high"


async def test_the_transcript_of_the_root_begins_with_the_open_of_the_root() -> None:
  """The transcript of the root begins with the open of the root, when its standing names no doctrine, since no setup comes then."""
  _, _, root = born()
  held = [a for a in engine.transcript(root) if a[0] == "tell"]
  opens = opened(root, "root").rsplit("\n", 1)
  assert held == [("tell", root, root, opens)]
  assert paragraphs(engine.turns(on=root)) == [opened(root, "root")]


TAUGHT: list = [*STANDS, "/w/DOCTRINE.md", [["one", "/w/one.py", "z = x + 1", False, "/w/one.pyi"]]]
"""A standing that names a doctrine and a kit that plays on every chain, whose file defines x, whose life word
defines z and whose interface declares x, as the World of a new record gives it."""


LATE: list = ["late", "/w/late.py", "w = y + 1", True]
"""A kit of the root alone with no interface, whose file defines y and whose life word defines w."""


TAUGHT_FILES = {
  "/w/a.txt": "one\ntwo\n",
  "/w/DOCTRINE.md": "Read first.\nThen act.\n",
  "/w/one.py": "x = 41\n",
  "/w/one.pyi": "x: int\n",
  "/w/late.py": "y = 1\n",
}
"""The files of a World that gives TAUGHT: a.txt, the doctrine and the files of each kit."""


STOOD = "stand()\ncd('/w')"
"""The turn of the stand that a chain with no source whose standing names a doctrine plays on itself."""


async def taught(*skills: list) -> tuple[Sand, list[tuple], str]:
  """A life whose standing names a doctrine and the kits of TAUGHT, then those that it is given, so the root
  crafts its setup from them: the World, what was said and the root."""
  sand = sown(stands=[*TAUGHT[:4], [*TAUGHT[4], *skills]], files=TAUGHT_FILES)
  log, root = life(sand)
  await settle()
  return sand, log, root


async def test_when_its_first_standing_names_a_doctrine_the_root_tells_the_bare_paragraph_chain() -> None:
  """When its first standing names a doctrine, the root tells the bare paragraph chain() at once, then crafts its setup on itself, each turn a rung with a word and its default actor, and tells its open once no rung with a word and an actor is open on it: the turn debug(t"{standing()[4]=}") when the standing gives the kits, which shows the kits that the words after it load, the read of the doctrine, the word rung(read('<file>', HIDDEN)) of each kit that plays on every chain and has a file, with a read of its interface when the standing names one, so the turn after it shows that interface and never the code of the file, the turn of its stand, stand() with a cd to the directory of the standing, each life word of those kits, then the fact setup, then the turns of the files and of the life words of the kits of the root alone, then the open; so the turns before the stand are the same text in each directory and for each roster and actor, and the turns up to the fact setup are the same text in each chain of the record."""
  _, _, root = born(stands=TAUGHT, files=TAUGHT_FILES)
  held = engine.transcript(root)
  first = next(n for n, a in enumerate(held) if a[0] == "rung")
  assert [a[3] for a in held[:first] if a[0] == "tell"] == [["chain()"]]
  _, log, root = born(stands=TAUGHT[:4], files=TAUGHT_FILES)
  await settle()
  assert [one[1] for one in engine.turns(on=root) if one[0] == "assistant"] == ["read('/w/DOCTRINE.md')", STOOD]
  assert paragraphs(engine.turns(on=root))[-1] == opened(root, "root")
  _, log, root = await taught(LATE)
  turns = engine.turns(on=root)
  assert [one[:2] for one in turns[:14]] == [
    ("user", "chain()"),
    ("assistant", 'debug(t"{standing()[4]=}")'),
    ("user", f"#rung1 debugged\nrung1_debug = {'standing()[4]=' + repr([*TAUGHT[4], LATE])!r}"),
    ("assistant", "read('/w/DOCTRINE.md')"),
    ("user", "#read1\nread1_path = '/w/DOCTRINE.md'\n<s:read1_text>\nRead first.\nThen act.</s:read1_text>"),
    ("assistant", "rung(read('/w/one.py', HIDDEN))\nread('/w/one.pyi')"),
    ("user", "#read3\nread3_path = '/w/one.pyi'\nread3_text = 'x: int'"),
    ("assistant", STOOD),
    ("user", stood("stand2") + "\n\n#cd1\ncd1_path = '/w'"),
    ("assistant", "z = x + 1"),
    ("user", ""),
    ("assistant", "rung(read('/w/late.py', HIDDEN))"),
    ("user", ""),
    ("assistant", "w = y + 1"),
  ]
  assert paragraphs(turns[14:]) == [opened(root, "root")]
  crafted = [a for a in said(log, "rung") if a[3] == root and a[2] == root]
  assert [(a[4], a[6]) for a in crafted] == [(one[1], "m/low") for one in turns if one[0] == "assistant"]
  (setup,) = [n for n, a in enumerate(engine.transcript(root)) if a[0] == "setup"]
  assert engine.transcript(root)[setup] == ("setup", root, root)
  later = {a[1] for a in engine.transcript(root)[setup:] if a[0] == "rung"}
  assert [a[4] for a in crafted if a[1] in later] == ["rung(read('/w/late.py', HIDDEN))", "w = y + 1"]


async def test_a_life_word_of_a_skill_reads_the_directory_of_the_standing() -> None:
  """A life word of a kit reads the directory of the standing as the directory of the chain, since the stand and the cd of the root come before the life word of each kit, so the memory of a folder loads in the folder where the chain works."""
  word = ["recall", "/w/recall.py", "here = cwd()", False]
  _, _, root = born(stands=[*STANDS, "/w/DOCTRINE.md", [word]], files={**TAUGHT_FILES, "/w/recall.py": "x = 1\n"})
  await settle()
  assert engine.module(root)["here"] == "/w"


async def test_the_chain_runs_no_paragraph_chain_as_python() -> None:
  """The chain runs no paragraph chain() as python, since that paragraph tells no call."""
  _, log, root = await taught()
  await engine.rung("k = 1", on=root)
  assert [a[1] for a in said(log, "chain")] == [root]
  assert "chain()" not in "\n".join(engine.program(root).values())


async def test_a_chain_with_no_source_holds_first_the_setup_of_the_root() -> None:
  """A chain with no source holds first the setup of the root, each fact from the paragraph chain() of the root to its fact setup that is about the root or an act under it, so every such chain holds the turns of the setup that every chain shares with the same names, and its own open comes after them."""
  _, _, root = await taught(LATE)
  two = await chained("two")
  three = await chained("three")
  setup = engine.turns(on=root)[:10]
  assert setup[7][:2] == ("assistant", STOOD)
  assert [one[:2] for one in engine.turns(on=root)[10:14]] == [
    ("user", ""),
    ("assistant", "rung(read('/w/late.py', HIDDEN))"),
    ("user", ""),
    ("assistant", "w = y + 1"),
  ]
  assert paragraphs(engine.turns(on=root)[14:])[-1] == opened(root, "root")
  for one in (two, three):
    turns = engine.turns(on=one)
    assert turns[:10] == setup
    assert paragraphs(turns[10:]) == [opened(one, "two" if one == two else "three")]
    assert (engine.module(one)["z"], "y" in engine.module(one), "w" in engine.module(one)) == (42, False, False)


async def test_a_chain_with_no_source_whose_standing_names_a_doctrine_tells_its_open_as_the_root_does() -> None:
  """A chain with no source whose standing names a doctrine plays no stand of its own while it stands on the standing that the stand of the setup that it holds gave: the rung of stand() and a cd to the directory of the standing, which the root plays on itself in its setup with that word and its default actor, stands in the setup that the chain holds and runs again, so the chain stands where the root stood; when the setup that it holds plays no stand, as the setup of a root whose compaction kept none or that a checkpoint carried, it plays on itself at its birth the setup that its standing gives but the fact setup and the kits of the root alone, as the root does; and it tells its open once no rung with a word and an actor is open on it."""
  _, log, _ = await taught()
  two = await chained("two")
  turns = engine.turns(on=two)
  assert [a for a in said(log, "rung") if a[3] == two and a[4] == STOOD and not a[5]] == []
  assert turns[7][:2] == ("assistant", STOOD) and engine.cwd(on=two) == "/w"
  assert paragraphs(turns[10:]) == [opened(two, "two")]
  _, _, _ = born(stands=[*STANDS, "/w/DOCTRINE.md", []], files=TAUGHT_FILES)
  bare = await chained("bare")
  assert heads(engine.turns(on=bare)) == ["chain()", "#rung1 debugged", "#read1", "#stand2", "#cd1", f"#{bare}"]
  # A root that a checkpoint carried holds no stand in its setup, so a chain with no source born of it plays its own
  # stand and its own setup, which binds the kits of every chain and no kit of the root alone.
  files, stands = TAUGHT_FILES, [*TAUGHT[:4], [*TAUGHT[4], LATE]]
  born(stands=stands, files=files)
  await settle()
  life(
    sown(stands=stands, files=files), checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), definitions, {}))
  )
  await settle()
  kid = await chained("kid")
  await settle()
  [(_, _, by, *_)] = engine.transcript(kid, "stand")
  made = engine.get(by)
  assert made is not None and made[3] == kid and str(made[4]).startswith("stand()")
  assert engine.cwd(on=kid) == "/w"
  held = engine.module(kid)
  assert (held.get("x"), held.get("z"), "y" in held, "w" in held) == (41, 42, False, False)
  # The facts of each chain of a burst wake the prompts of the others, and none tells its message before the last turn
  # of its own setup.
  word = "kids = [chain(f'kid{n}') for n in range(6)]\nasks = [prompt(int, 'go', on=one) for one in kids]"
  await engine.rung(word, on=engine.scope(engine.ROOT))
  await settle(1500)
  for one in engine.module(engine.scope(engine.ROOT))["kids"]:
    turns = engine.turns(on=one)
    (ask,) = [a[1] for a in engine.transcript(one, "prompt") if a[0] == "prompt"]
    assert [heads([turn])[:2] for turn in turns if f"#{ask}" in heads([turn])] == [[f"#{one}", f"#{ask}"]]
    assert turns[-2][:2] == ("assistant", "z = x + 1") and f"#{ask}" in heads(turns[-1:])


async def test_a_chain_born_after_a_stand_that_moved_the_life_stands_where_the_life_stands() -> None:
  """A chain that holds a setup with a stand, and whose last stand gave another standing than the one that it is born on, plays on itself the rung of stand() before its open, with a cd to the directory of the standing when that directory changed and no cd of a rung with no actor moved the chain, as each chain does at a later stand, so a chain born after a stand that moved the life stands where the life stands."""
  sand, _, root = await taught()
  sand.stands = [STANDS[0], "/z", *TAUGHT[2:]]
  engine.stand(root)
  await settle()
  late = await chained("late")
  turns = engine.turns(on=late)
  assert turns[:10] == engine.turns(on=root)[:10]
  assert [one[1] for one in turns[10:] if one[0] == "assistant"] == ["stand()\ncd('/z')"]
  assert heads(turns[11:]) == ["#stand5", "#cd3", f"#{late}"]
  assert engine.cwd(on=late) == "/z"
  two = await chained("two")
  assert engine.cwd(on=two) == "/z" and heads(engine.turns(on=two))[-1] == f"#{two}"


async def test_a_cd_that_a_rung_with_no_actor_makes_while_the_stand_of_a_chain_waits_to_run_keeps_the_chain_where_it_moved_it() -> (
  None
):
  """A cd that a rung with no actor makes on a chain while a rung of stand() with a cd that the chain plays on itself waits to run, as the cd of the maker of a new chain before its first reply, keeps the chain where it moved it: once that stand ran, the chain plays on itself the rung of a cd to the folder that the first cd gave, before the life words of its setup and before its open, so the memory of a folder loads in the folder where the chain works."""
  sand, _, root = await taught()
  sand.stands = [STANDS[0], "/z", *TAUGHT[2:]]
  engine.stand(root)
  await settle()
  await engine.rung("late = chain('late')\ncd('/deep', on=late)", on=root)
  await settle()
  late = engine.module(root)["late"]
  turns = engine.turns(on=late)
  assert [one[1] for one in turns[10:] if one[0] == "assistant"] == ["stand()\ncd('/z')", "cd('/deep')"]
  assert engine.cwd(on=late) == "/deep" and heads(turns)[-1] == f"#{late}"
  recall = ["recall", "/w/recall.py", "here = cwd()", False]
  files, stands = {**TAUGHT_FILES, "/w/recall.py": "x = 1\n"}, [*TAUGHT[:4], [*TAUGHT[4], recall]]
  born(stands=stands, files=files)
  await settle()
  _, root = life(
    sown(stands=stands, files=files), checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), definitions, {}))
  )
  await settle()
  await engine.rung("kid = chain('kid')\ncd('/deep', on=kid)", on=root)
  await settle()
  kid = engine.module(root)["kid"]
  assert (engine.cwd(on=kid), engine.module(kid).get("here")) == ("/deep", "/deep")


async def test_a_chain_that_holds_a_fact_carried_tells_no_open_of_its_own() -> None:
  """A chain that holds a fact carried tells no open of its own and plays no stand at its birth, since the turns that the fact carried holds hold them."""
  # A record as a checkpoint lays it: the chains, each with the fact carried of its turns, then the stand.
  record = [
    (("chain", "chain1", OPERATOR, "", "root", ""),),
    (("chain", "chain2", OPERATOR, "", "two", ""),),
    (("carried", "chain2", "journal", [], {}, []),),
    (("stand", "stand1", OPERATOR, "chain1"),),
    (("done", "stand1", "world", TAUGHT),),
  ]
  log, _ = life(sown(stands=TAUGHT, files=TAUGHT_FILES), record)
  await settle(300)
  assert [a for a in said(log, "rung") if a[2] == a[3] == "chain2"] == []
  assert [one for one in heads(engine.turns(on="chain2")) if one.startswith(("#chain2", "#stand"))] == []


async def test_a_chain_with_no_source_runs_again_each_word_of_the_setup_that_it_holds() -> None:
  """A chain with no source runs again each word of the setup that it holds, as a chain with a source runs the rungs of its origin, so the words of the kits bind their names in its module and the setup tells nothing again."""
  _, log, _ = await taught()
  two = await chained("two")
  assert engine.module(two)["x"] == 41
  assert engine.module(two)["read1_path"] == "/w/DOCTRINE.md"
  (played,) = [a[1] for a in said(log, "rung") if a[3] == two and a[4] == STOOD]
  assert [a for a in said(log, "tell") if engine.scope(a[1]) == two and a[1] != two and a[2] != played] == []
  assert heads(engine.turns(on=two)).count("#read1") == 1


async def test_each_chain_that_no_jump_made_runs_once_more_each_life_word_under_which_an_ear_listens() -> None:
  """A chain that holds the setup of the root or has a source, and that no jump made, runs once more, in a rung that tells nothing, each life word of the standing, but those of the root alone, under which an ear listens in the life, since a word that a chain runs again makes no ear, so each chain has its own ears of the kits and no turn more."""
  kits = [*HELD, ["once", "/w/once.py", "n = m + 1", False], ["alone", "/w/held.py", "alone = held()", True]]
  sand = sown(stands=[*STANDS, "/w/DOCTRINE.md", kits], files={**HELD_FILES, "/w/once.py": "m = 1\n"})
  _, root = life(sand)
  await settle()

  def ears(on: str) -> list[str]:
    return [a[1] for a in engine.transcript(on, "held") if a[0] == "held" and engine.scope(a[1]) == engine.scope(on)]

  two, fork = await chained("two"), await chained("fork", root)
  assert [len(ears(on)) for on in (root, two, fork)] == [2, 1, 1]
  for on, label, source in ((root, "root", ""), (two, "two", ""), (fork, "fork", root)):
    turns = engine.turns(on=on)
    assert ([one[1] for one in turns].count("held()"), paragraphs(turns)[-1]) == (1, opened(on, label, source))
    sand.script[on] = ["x = 1", "close(x)"]
    assert await engine.prompt(int, "go", on=on) == 1
    assert len([a for a in sand.calls if a[0] == "reply" and a[3] == on]) == 2
  went = await engine.jump(on=root)
  await settle()
  assert engine.scope(root) == went and ears(root) == ears(went) and len(ears(went)) == 2


async def test_a_chain_with_a_source_holds_whole_the_setup_that_its_origin_holds() -> None:
  """A chain with a source holds whole the setup that its origin holds, whatever its filter, and its filter applies only to what came after that setup, while the chain that a jump makes holds no act of that setup that drop names."""
  sand, _, root = await taught()
  sand.script[root] = ["close(1)"]
  assert await engine.prompt(int, "go", on=root) == 1
  kept = engine.chain("kept", root, lambda _: [])
  await settle()
  turns = engine.turns(on=kept)
  assert turns[:4] == engine.turns(on=root)[:4]
  assert "#prompt1" not in heads(turns)
  whole = heads(engine.turns(on=root))
  doctrine = next(a[1] for a in engine.transcript(root) if a[0] == "read")
  went = await engine.jump([doctrine], on=root)
  assert [one for one in whole if one not in heads(engine.turns(on=went))] == [f"#{doctrine}"]


async def test_the_transcript_then_holds_the_prompt_of_the_operator_and_the_replies_of_the_model() -> None:
  """The transcript then holds the prompt of the operator, and the replies of the model, each with its turn."""
  _, log, root = born("a = 1\ndebug(t'go')", "close(a)")
  one = engine.prompt(int, "count", on=root)
  assert await one == 1
  await settle()
  held = engine.transcript(root)
  assert [a[1] for a in held if a[0] == "prompt"] == [one]
  replies = [a[1] for a in held if a[0] == "reply"]
  assert [a[2] for a in held if a[0] == "reply"] == steps(log, one)
  assert [a[3][1] for a in said(held, "done") if a[1] in replies] == ["a = 1\ndebug(t'go')", "close(a)"]


async def test_the_engine_reads_its_own_names_through_the_globals_of_the_chain() -> None:
  """The engine reads its own names through the globals of the chain."""
  sand, _, root = born(files={"/w/mine.txt": "mine\n"})
  assert engine.module(root)["read"] is engine.read
  await engine.rung(
    "def read(path, show=HEAD, on=''):\n  return ask('read', __name__, 'mine.txt')\ndebug(t'go')", on=root
  )
  sand.script[root] = ["close(read('any.txt').content)", "close(None)"]
  assert await engine.prompt(str, "read it", on=root) == "mine\n"
  assert [a[4] for a in sand.calls if a[0] == "read"] == ["mine.txt"]


async def test_the_engine_uses_a_rebound_name_from_the_next_use_on() -> None:
  """The engine uses a rebound name from the next use on."""
  sand, _, root = born(
    "was = read('a.txt').content",
    "def read(path, show=HEAD, on=''):\n  return ask('read', __name__, 'mine.txt')\ndebug(t'go')",
    "close([was, read('a.txt').content])",
    "close(None)",
    files={"/w/a.txt": "one\ntwo\n", "/w/mine.txt": "mine\n"},
  )
  assert await engine.prompt(list, "read it", on=root) == ["one\ntwo\n", "mine\n"]
  assert [a[4] for a in sand.calls if a[0] == "read"] == ["a.txt", "mine.txt"]


async def test_no_close_reaches_a_chain_since_a_chain_never_completes() -> None:
  """No close reaches a chain, since a chain never completes."""
  sand, _, _ = born()
  two = engine.chain("two")
  engine.close(5, two)
  await settle()
  assert engine.peek(two) is None
  sand.script[two] = ["close(1)", "close(None)"]
  assert await engine.prompt(int, "still here", on=two) == 1


async def test_to_await_a_chain_never_returns() -> None:
  """To await a chain never returns."""
  _, _, _ = born()
  two = engine.chain("two")
  with pytest.raises(Refused, match=two + " never settles"):
    await asyncio.wait_for(two, 1)


async def test_a_chain_has_a_globals_dict_and_a_working_directory_of_its_own() -> None:
  """A chain has a globals dict and a working directory of its own."""
  _, _, root = born()
  two = engine.chain("two")
  await engine.rung("here = 1", on=root)
  engine.cd("/deep", on=two)
  assert (engine.cwd(on=root), engine.cwd(on=two)) == ("", "/deep")
  assert "here" in engine.module(root) and "here" not in engine.module(two)


async def test_a_chain_with_a_source_holds_the_acts_it_inherited_as_the_filter_kept_them() -> None:
  """A chain with a source holds the acts it inherited from that source, as the filter kept them."""
  _, log, root = born("x = bash('echo hi')\ny = bash('echo there')\nawait x\nawait y\nclose(1)", "close(None)")
  assert await engine.prompt(int, "run them", on=root) == 1
  await settle()
  one, two = said(log, "bash")
  twin = engine.chain("twin", source=root, filter=take(two[1], inside=False))
  await settle()
  held = engine.transcript(twin)
  assert one in held and two not in held


async def test_a_chain_with_a_source_holds_each_turn_that_its_origin_carried_whole_in_its_setup_and_after_it_as_its_filter_keeps_it() -> (
  None
):
  """A chain with a source holds each fact of its origin about a name that no act of the life holds, as a turn that its origin carried from another record, whole in its setup, and after it when its filter keeps that name, while the chain that a jump makes holds each such fact but those whose name drop holds."""
  _, _, root = born()
  await settle()
  turn = ("assistant", "x = 1", (1, 2, 3, 4, 0.5), None)
  carried = [
    ("tell", "reply0", "carry9", ["#bash40 exited 0"]),
    ("reply", "reply0", "carry9", root, "m"),
    ("done", "reply0", "carry9", turn),
    ("tell", "rung70", "rung70", ["#rung70"]),
    ("reply", "reply77", "rung70", root, "m"),
    ("done", "reply77", "provider", turn),
    ("tell", "bash40", "bash40", ["#bash40"]),
  ]
  engine.say("prefix", root, carried)
  twin = engine.chain("twin", source=root)
  kept = engine.chain("kept", source=root, filter=take("reply77"))
  none = engine.chain("none", source=root, filter=take("chain0"))
  await settle()
  held = [[a for a in engine.transcript(c) if a in carried] for c in (twin, kept, none)]
  assert held == [carried, carried[4:6], []]
  # A root born on a checkpoint carries its setup, which a chain from it holds whole whatever its filter.
  born(stands=[*STANDS, "/w/DOCTRINE.md", HELD], files=HELD_FILES)
  await settle()
  life(
    sown(stands=[*STANDS, "/w/DOCTRINE.md", HELD], files=HELD_FILES),
    checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), lambda word: word, {})),
  )
  await settle()
  bare = engine.chain("bare", source="chain1", filter=take("chain0"))
  await settle()
  assert "Then act." in str(engine.turns(on=bare))
  whole = heads(engine.turns(on="chain1"))
  [doctrine] = [a[1] for a in engine.transcript("chain1") if a[0] == "tell" and "Then act." in str(a)]
  went = await engine.jump([doctrine], on="chain1")
  assert engine.get(doctrine) is None
  assert [one for one in whole if one not in heads(engine.turns(on=went))] == [f"#{doctrine}"]


async def test_a_chain_with_a_source_holds_each_fact_of_its_origin_about_its_origin_or_about_the_root_whatever_its_filter_keeps() -> (
  None
):
  """A chain with a source holds each fact of its origin about its origin or about the root, whatever its filter keeps, so a jump keeps each enable of the root after a crossing too, though a birth makes each chain as the operator."""
  _, _, root = born()
  await settle()
  await engine.jump(on=root)
  await settle()
  life(sown(), checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), lambda word: word, {})))
  await settle()
  went = engine.scope(root)
  assert engine.get(went)[2] == engine.OPERATOR
  enable = engine.say("enable", root, "kit", "x = 1\n", "")
  await settle()
  await engine.jump([a[1] for a in engine.transcript(went) if engine.question(a)], on=root)
  await settle()
  assert engine.scope(root) != went
  assert enable in engine.transcript(engine.scope(root), "enable")


async def test_the_steps_that_an_inherited_prompt_takes_after_the_point_enter_its_owner_alone() -> None:
  """The steps that an inherited prompt takes after the point enter the transcript of its owner alone."""
  _, log, root = born("a = 1", "close(a + 1)")
  one = engine.prompt(int, "count", on=root)
  engine.pause(one)
  await settle()
  twin = await chained("twin", root)
  engine.wake(one)
  await settle()
  assert (await one) == 2
  first, *later = steps(log, one)
  replies = [a[1] for a in said(log, "reply")]
  held = engine.transcript(twin)
  assert later and [(a[0], a[1]) for a in held if a[:3:2] == ("rung", one) or a[1] in replies] == [
    ("rung", first),
    ("reply", replies[0]),
    ("started", replies[0]),
    ("done", replies[0]),
  ]
  assert [a for a in held if a[1] in later] == []
  theirs = engine.transcript(root)
  assert [a[2] for a in theirs if a[0] == "reply"] == [first, *later]


async def test_what_a_chain_binds_is_its_own_and_a_chain_with_a_source_is_how_it_gets_isolation() -> None:
  """What a chain binds is its own, and a chain with a source is how a chain gets isolation."""
  _, _, root = born()
  await engine.rung("k = 1", on=root)
  twin = await chained("twin", root)
  await engine.rung("k = 2", on=twin)
  assert (engine.module(root)["k"], engine.module(twin)["k"]) == (1, 2)


async def test_two_chains_from_one_source_hold_the_same_values() -> None:
  """Two chains from one source hold the same values, since both ran the same rungs."""
  _, _, root = born()
  await engine.rung("k = 21", on=root)
  one = engine.chain("one", source=root)
  two = engine.chain("two", source=root)
  await settle()
  assert engine.module(one)["k"] == engine.module(two)["k"] == 21


async def test_a_chain_with_a_source_inherits_the_default_actor_with_the_globals_of_its_origin() -> None:
  """A chain with a source inherits the default actor with the globals of its origin at that source."""
  _, _, root = born()
  twin = await chained("twin", root)
  assert engine.module(twin)["actor"] == engine.module(root)["actor"] == "m/low"
  _, _, root = born("actor = 'n/low'\nkid = chain('kid')\nclose(kid)", "close(None)")
  kid = await engine.prompt(str, "open one", on=root)
  twin = await chained("twin", kid)
  assert engine.module(twin)["actor"] == engine.module(kid)["actor"] == "n/low"


async def test_a_chain_with_no_source_stands_on_the_default_actor_of_the_chain_it_is_on() -> None:
  """A chain with no source stands on the default actor of the chain it is on when it is made, which for a chain that a word opens is the chain of that word, and on the actor of the standing when it is on no chain."""
  sand, _, root = born("actor = 'n/low'\nkid = chain('kid')\nclose(kid)", "close(None)")
  kid = await engine.prompt(str, "open one", on=root)
  ours = await chained("ours")
  assert [engine.module(one)["actor"] for one in (root, kid, ours)] == ["n/low", "n/low", "m/low"]
  await relived(Sand(), plain(sand.record))
  assert [engine.module(one)["actor"] for one in (root, kid, ours)] == ["n/low", "n/low", "m/low"]


async def test_a_chain_with_a_source_that_holds_an_act_reads_the_close_of_the_act() -> None:
  """A chain with a source that holds an act reads the close of the act in its transcript."""
  _, log, root = born("x = bash('echo hi')\nawait x\nclose((await x).code)", "close(None)")
  assert await engine.prompt(int, "run it", on=root) == 0
  await settle()
  command = said(log, "bash")[0][1]
  twin = await chained("twin", root)
  shut = [one for one in paragraphs(engine.turns(on=twin)) if one.startswith(f"#{command} exited")]
  assert shut == [f"#{command} exited 0\n{command}_stdout = 'ran echo hi'"]


async def test_a_chain_with_a_source_awaits_or_peeks_an_inherited_act_as_it_likes() -> None:
  """A chain with a source awaits or peeks an inherited act as it likes."""
  sand, log, root = born("x = bash('echo hi')\nawait x\nclose(1)", "close(None)")
  assert await engine.prompt(int, "run it", on=root) == 1
  await settle()
  command = said(log, "bash")[0][1]
  twin = await chained("twin", root)
  sand.script[twin] = ["out = await x\nseen = peek(x)\nassert isinstance(seen, Exit)\nclose([out.code, seen.code])"]
  assert await engine.prompt(list, "look at it", on=twin) == [0, 0]
  assert [a[1] for a in said(log, "bash")] == [command]


async def test_the_engine_does_not_wake_a_chain_with_a_source_for_an_inherited_act() -> None:
  """The engine does not wake a chain with a source for the result of an inherited act."""
  sand, log, root = born(auto=False)
  await engine.rung("x = bash('slow')", on=root)
  await settle()
  command = said(log, "bash")[0][1]
  twin = await chained("twin", root)
  before = len([a for a in said(log, "reply") if a[3] == twin])
  sand.exits(command, 0)
  await settle()
  assert len([a for a in said(log, "reply") if a[3] == twin]) == before
  assert [a for a in said(log, "prompt") if a[2] == twin] == []


async def test_the_globals_of_a_chain_with_a_source_may_hold_more_than_its_turns_say() -> None:
  """The globals of a chain with a source may hold more than its turns say."""
  _, log, root = born("x = bash('echo hi')\nn = (await x).code\nclose(1)", "close(None)")
  assert await engine.prompt(int, "run it", on=root) == 1
  assert await engine.prompt(None, "look", on=root) is None
  await settle()
  command = said(log, "bash")[0][1]
  narrow = engine.chain("narrow", source=root, filter=take(command, inside=False))
  await settle()
  assert command not in named(engine.turns(on=narrow))
  assert [one for one in paragraphs(engine.turns(on=narrow)) if binding(command, "Exit") in one] == []
  assert (engine.module(narrow)["n"], engine.module(narrow)["x"], engine.module(narrow)[command]) == (
    0,
    command,
    command,
  )


async def test_the_transcript_of_a_chain_with_a_source_holds_the_entries_up_to_that_source_first() -> None:
  """The transcript of a chain with a source holds the entries up to that source first, then the entry that opened it."""
  _, _, root = born()
  await engine.rung("k = 1", on=root)
  was = list(engine.transcript(root))
  twin = await chained("twin", root)
  opens = ("tell", twin, twin, opened(twin, "twin", root).rsplit("\n", 1))
  assert engine.transcript(twin)[: len(was) + 2] == [*was, ("started", twin, twin), opens]
  assert all(on(a) == root for a in was)


async def test_the_acts_of_the_prefix_of_a_chain_with_a_source_keep_the_ids_they_had() -> None:
  """The acts of the prefix of a chain with a source keep the ids they had on the origin."""
  _, _, root = born("x = bash('echo hi')\nawait x\nclose(1)", "close(None)")
  assert await engine.prompt(int, "run it", on=root) == 1
  await settle()
  held = engine.transcript(root)
  was = ids(held)
  twin = await chained("twin", root)
  now = engine.transcript(twin)
  assert ids(now)[: len(was)] == was


async def test_the_globals_of_a_chain_with_a_source_are_those_of_a_module_of_its_own() -> None:
  """The globals of a chain with a source are those of a module of its own."""
  _, _, root = born()
  await engine.rung("k = 1", on=root)
  twin = await chained("twin", root)
  assert engine.module(twin) is not engine.module(root)
  assert engine.module(twin)["__name__"] == twin and engine.module(twin)["k"] == 1


async def test_the_objects_of_a_rung_of_a_chain_with_a_source_are_that_chains_own() -> None:
  """The objects of a rung of a chain with a source are that chain's own, made again, and only code is shared."""
  _, _, root = born()
  await engine.rung("marks = [1]\ndef twice(x):\n  return x * 2", on=root)
  twin = await chained("twin", root)
  assert engine.module(twin)["marks"] == engine.module(root)["marks"]
  assert engine.module(twin)["marks"] is not engine.module(root)["marks"]
  assert engine.module(twin)["twice"] is not engine.module(root)["twice"]
  mine, theirs = engine.program(twin), engine.program(root)
  assert isinstance(mine, dict) and isinstance(theirs, dict)
  assert list(mine.values()) == [opened(twin, "twin", root), *theirs.values()] and list(mine)[1:] == list(theirs)


async def test_the_globals_of_a_chain_with_a_source_are_the_origins_whatever_the_filter_kept() -> None:
  """The globals of a chain with a source are what the rungs of the origin that are over at that source bound, whatever the filter kept."""
  _, _, root = born()
  await engine.rung("k = 21", on=root)
  twin = engine.chain("twin", source=root, filter=take())
  await settle()
  assert engine.module(twin)["k"] == 21
  assert paragraphs(engine.turns(on=twin)) == [opened(root, "root"), opened(twin, "twin", root)]


async def test_a_chain_with_a_source_inherits_the_words_its_caller_wrote_with_its_prefix() -> None:
  """A chain with a source inherits the words its caller wrote with its prefix, wherever its source."""
  sand, _, root = born()
  await engine.rung("k = 1", on=root)
  sand.script[root] = ["j = k + 1\nclose(j)", "close(None)"]
  assert await engine.prompt(int, "count", on=root) == 2
  await engine.rung("m = 3", on=root)
  twin = await chained("twin", root)
  assert (engine.module(twin)["k"], engine.module(twin)["j"], engine.module(twin)["m"]) == (1, 2, 3)


async def test_a_filter_that_skips_a_rung_its_caller_wrote_keeps_it_out_of_the_turns() -> None:
  """A filter that skips a rung its caller wrote keeps it out of the turns of the new chain."""
  _, _, root = born()
  laid = engine.rung("k = 1", on=root)
  await laid
  twin = engine.chain("twin", source=root, filter=take(laid, inside=False))
  await settle()
  assert engine.module(twin)["k"] == 1
  assert paragraphs(engine.turns(on=root)) == [opened(root, "root"), "k = 1"]
  assert paragraphs(engine.turns(on=twin)) == [opened(root, "root"), opened(twin, "twin", root)]


async def test_a_chain_with_a_source_holds_the_classes_its_origin_defined_before_that_source() -> None:
  """A chain with a source holds the classes that its origin defined before that source."""
  _, _, root = born()
  await engine.rung("class Plan:\n  n = 21\n\nmine = Plan().n", on=root)
  twin = await chained("twin", root)
  assert isinstance(engine.module(twin)["Plan"], type) and engine.module(twin)["mine"] == 21
  assert engine.module(twin)["Plan"] is not engine.module(root)["Plan"]


async def test_a_chain_with_a_source_reads_nothing_that_its_origin_did_after_that_source() -> None:
  """A chain with a source reads nothing that its origin did after that source."""
  _, _, root = born()
  twin = await chained("twin", root)
  told = engine.turns(on=twin)
  after = engine.rung("after = 1", on=root)
  await after
  await settle()
  assert engine.turns(on=twin) == told == [("user", "\n\n".join(paragraphs(told)), None, None)]
  assert paragraphs(told) == [opened(root, "root"), opened(twin, "twin", root)]
  assert "after" not in engine.module(twin) and paragraphs(engine.turns(on=root))[-1:] == ["after = 1"]


async def test_a_chain_with_a_source_retells_no_rung_of_its_origin_that_is_not_over_at_its_birth() -> None:
  """A chain with a source retells no rung of its origin that is not over at its birth, so the word of that rung goes on in its origin alone, and no copy of it waits for it or runs it a second time."""
  _, log, root = born()
  await engine.rung("k = 1", on=root)
  slow = engine.rung("x = 1\ny = await prompt(int, 'n', to=OPERATOR)\nz = y", on=root)
  await settle()
  twin = await chained("twin", root)
  (asked,) = [a[1] for a in said(log, "prompt")]
  engine.close(4, asked)
  await settle()
  assert [a for a in said(log, "rung") if a[5] == slow] == []
  assert engine.module(root)["z"] == 4 and engine.module(twin)["k"] == 1
  assert not {"x", "y", "z"} & set(engine.module(twin))


async def test_what_a_rung_of_a_chain_with_a_source_binds_lands_on_that_chain() -> None:
  """What a rung of a chain with a source binds lands on that chain and not on its origin."""
  _, _, root = born()
  twin = await chained("twin", root)
  await engine.rung("mine = 1", on=twin)
  assert engine.module(twin)["mine"] == 1 and "mine" not in engine.module(root)


async def test_the_origin_holds_the_chain_fact_of_a_chain_that_a_rung_of_it_made() -> None:
  """The origin holds the chain fact of a chain that a rung of it made, and nothing of that chain's own."""
  _, _, root = born("side = chain('side', source=__name__)\nclose(side)", "close(None)")
  side = await engine.prompt(str, "fork one", on=root)
  await settle()
  held = engine.transcript(root)
  assert [a[1] for a in held if a[0] == "chain"] == [side]
  assert [a for a in held if on(a) == side] == []


async def test_one_name_of_the_module_is_the_chains_to_bind() -> None:
  """One name of the module is the chain's to bind: the actor it stands on."""
  _, _, root = born("close(actor)")
  assert await engine.prompt(str, "try", on=root) == "m/low"


async def test_it_holds_the_transcript_of_its_origin_first_and_tells_its_own_open_after_it() -> None:
  """It holds the transcript of its origin first and tells its own open after it, and the rungs it runs again tell nothing, since every word of those stands in what it inherited."""
  _, log, root = born()
  step = engine.rung("k = 1", on=root)
  await step
  was = list(engine.transcript(root))
  twin = await chained("twin", root)
  held = engine.transcript(twin)
  assert isinstance(was, list) and isinstance(held, list)
  opens = ("tell", twin, twin, opened(twin, "twin", root).rsplit("\n", 1))
  assert held[: len(was) + 2] == [*was, ("started", twin, twin), opens]
  retold = [a[1] for a in said(log, "rung") if a[3] == twin]
  assert [engine.get(one)[5] for one in retold] == [f"{step}_told", step]
  assert [a for a in held if a[1] in retold and a[0] == "tell"] == []
  assert paragraphs(engine.turns(on=twin)) == [opened(root, "root"), "k = 1", opened(twin, "twin", root)]


async def test_it_hears_no_control_that_ends_it() -> None:
  """It hears no control that ends it, since nothing that happens to a chain ends it, and a control over a chain is over the acts on it, which end themselves."""
  sand, _, _ = born()
  two = engine.chain("two")
  one = engine.prompt(int, "one", to=OPERATOR, on=two)
  await settle()
  engine.cancel(two)
  await settle()
  assert isinstance(engine.peek(one), CancelledError) and engine.peek(two) is None
  sand.script[two] = ["close(1)", "close(None)"]
  assert await engine.prompt(int, "still here", on=two) == 1


async def test_every_done_it_holds_answers_a_question_it_holds() -> None:
  """Every done it holds answers a question it holds, since it holds every question made on it, the ones it made itself among them."""
  _, _, root = born("close(1)")
  assert await engine.prompt(int, "count", on=root) == 1
  await settle()
  held = engine.transcript(root)
  names = {a[1] for a in held if engine.question(a)}
  assert [a[1] for a in held if a[0] == "done" and a[1] not in names] == []
  assert [a[1] for a in held if engine.question(a) and a[2] == root] == ["run1", "run2"]
  assert [a[1] for a in held if a[0] == "done" and a[1] in ("run1", "run2")] == ["run1", "run2"]


async def test_what_a_chain_with_a_source_holds_of_the_transcript_of_its_origin() -> None:
  """What a chain with a source holds of the transcript of its origin: what its filter kept, everything that made what it kept or the origin, the reply of every rung it kept, which cuts its turns where the origin asked its model, and the open of the origin."""
  _, log, root = born("x = bash('echo hi')", "close(1)")
  assert await engine.prompt(int, "run it", on=root) == 1
  await settle()
  command, one = said(log, "bash")[0], said(log, "prompt")[0][1]
  twin = engine.chain("twin", source=root, filter=take(command[1]))
  await settle()
  held, theirs = engine.transcript(twin), engine.transcript(root)
  asked = [a for a in theirs if a[0] == "reply"]
  assert command in held and [a[1] for a in held if a[0] == "prompt"] == [one]
  assert ids(held[: held.index(("started", twin, twin))]) == [one, command[2], asked[0][1], command[1]]
  assert [a[3] for a in said(held, "tell") if a[1] == root] == [opened(root, "root").rsplit("\n", 1)]
  assert [a for a in held if a[0] == "reply"] == asked[:1] and len(asked) == 2
  assert [a[1] for a in held if a[0] == "done" and a[1] in (asked[0][1], asked[1][1])] == [asked[0][1]]
  got = engine.turns(on=twin)
  assert [role for role, *_ in got] == ["user", "assistant", "user"]
  assert got[0][1].endswith(f"#{command[2]} advance on {one}")
  # A fact that names a chain that made the origin, as the name that a jump went on from, stands in the new chain.
  _, _, root = born()
  went = await engine.jump(on=root)
  engine.pause(root)
  engine.wake(root)
  twin = engine.chain("twin", source=went, filter=[])
  await settle()
  assert [a[:2] for a in engine.transcript(twin) if a[0] in ("pause", "wake")] == [("pause", root), ("wake", root)]


async def test_the_filter_is_given_every_act_what_the_operator_asked_among_them() -> None:
  """The filter is given every act, what the operator asked among them, since what the operator asked of a chain no rung of it says again."""
  _, _, root = born()
  engine.read("a.txt", on=root)
  engine.cd("/deep", on=root)
  await engine.rung("k = 1", on=root)
  watch: list[tuple] = []
  twin = engine.chain("twin", source=root, filter=seen(watch))
  await settle()
  assert all(engine.question(a) for a in watch)
  assert [a[0] for a in watch if a[2] == OPERATOR] == ["stand", "read", "cd", "rung"]
  held = engine.transcript(twin)
  assert [a[4] for a in held if a[0] == "cd"] == ["/deep"]


async def test_what_a_chain_said_of_itself_it_keeps_whatever_the_filter_says() -> None:
  """What a chain said of itself it keeps whatever the filter says, so the open of the origin stands in the new chain."""
  _, _, root = born()
  await engine.rung("k = 1", on=root)
  twin = engine.chain("twin", source=root, filter=take())
  await settle()
  assert heads(engine.turns(on=twin)) == [f"#{root}", f"#{twin}"]


async def test_the_source_of_a_chain_is_a_chain_by_its_name() -> None:
  """The source of a chain is a chain, by its name, and means the transcript of that chain as it stands."""
  _, log, root = born()
  await engine.rung("k = 1", on=root)
  was = list(engine.transcript(root))
  twin = await chained("twin", root)
  await engine.rung("later = 2", on=root)
  held = engine.transcript(twin)
  assert said(log, "chain")[-1][5] == root
  assert lasting(held[: len(was)]) == lasting(was) and "later" not in engine.module(twin)


async def test_a_source_that_names_no_chain_of_the_life_refuses_the_call() -> None:
  """A source that names no chain of the life refuses the call in the caller, and no chain is made."""
  sand, log, root = born()
  step = engine.rung("k = 1", on=root)
  assert await step is None
  with pytest.raises(Refused, match=f"^no chain {step}$"):
    engine.chain("sub", source=step, on=root)
  with pytest.raises(Refused, match=r"^no chain chain9$"):
    engine.chain("sub", source="chain9", on=root)
  sand.script[root] = ["chain('sub', source=acting())", "close(1)"]
  one = engine.prompt(int, "fork", on=root)
  assert await one == 1
  await settle()
  forked = steps(log, one)[0]
  assert [one for one in paragraphs(engine.turns(on=root)) if one.startswith(f"#{forked} raised")] == [
    f"#{forked} raised\n{forked}_raised = Refused('no chain {forked}')"
  ]
  assert [a[4] for a in said(log, "chain")] == ["root"]
  assert [e[0][4] for e in sand.record if e[0][0] == "chain"] == ["root"]


async def test_a_chain_with_a_source_reads_what_its_origin_stands_on_as_it_stands() -> None:
  """A chain with a source reads what its origin stands on, as it stands."""
  sand, log, root = born()
  before = [a for a in sand.calls if a[0] == "stand"]
  twin = await chained("twin", root)
  assert [a for a in sand.calls if a[0] == "stand"] == before
  assert [a[1] for a in acts(log).values() if a[0] == "stand"] == ["stand1"]
  assert engine.standing() == STANDS and engine.module(twin)["actor"] == "m/low"
  later = Sand(stands=[[STANDS[0][0]], "/z", "operator"])
  _, over = await relived(later, list(sand.record))
  again = engine.chain("again", source=over)
  await settle()
  assert engine.standing() == later.stands and engine.cwd(on=again) == ""
  assert engine.module(again)["actor"] == "operator"


async def test_the_chain_retells_the_rungs_of_its_origin_through_the_program_of_the_origin() -> None:
  """The chain retells the rungs of its origin through the program of the origin, and it makes the rungs it retells itself, so they tell nothing."""
  _, log, root = born("a = 1\ndebug(t'go')", "close(a + 1)")
  one = engine.prompt(int, "count", on=root)
  assert await one == 2
  await settle()
  twin = await chained("twin", root)
  theirs = engine.program(root)
  first, second = steps(log, one)
  told = [
    fresh(root, prompted(one, "int", "count"), f"#{first} advance on {one}"),
    f"#{first} debugged\n{first}_debug = 'go'\n\n#{second} advance on {one}",
  ]
  assert list(theirs.values()) == [told[0], "a = 1\ndebug(t'go')", told[1], "close(a + 1)"]
  retold = [a for a in said(log, "rung") if a[3] == twin]
  assert [(a[2], a[4], a[5]) for a in retold] == [(twin, word, donor) for donor, word in theirs.items()]
  assert engine.program(twin) == {f"{retold[0][1]}_told": opened(twin, "twin", root), **theirs}
  held = engine.transcript(twin)
  owned = {a[1] for a in retold}
  assert [a for a in held if a[1] in owned and a[0] == "tell"] == []


async def test_a_replay_makes_the_rungs_of_a_chain_again_from_its_donor() -> None:
  """A replay makes the rungs of a chain again from its donor: it keeps each rung of the ladder whose word is the next part of the words it is given, it makes one rung of what is left, and every other rung of the ladder is gone."""
  _, log, root = born("a = 1\ndebug(t'go')", "b = chance()\ndebug(t'go')", "c = 3\ndebug(t'go')", "close(None)")
  act = engine.prompt(None, "count", on=root)
  assert await act is None
  await settle()
  first, *gone = steps(log, act)
  was = [a[1] for a in said(log, "rung")]
  engine.write(Text(act, "a = 1\ndebug(t'go')\nb = 20\nc = 30"), on=root)
  await settle()
  made = [a for a in said(log, "rung") if a[1] not in was]
  bind = fresh(root, prompted(act, "None", "count"), f"#{first} advance on {act}")
  advances = [
    (f"#{before} debugged\n{before}_debug = 'go'\n\n#{one} advance on {act}", f"{one}_told")
    for before, one in zip([first, *gone], gone, strict=False)
  ]
  assert [(a[4], a[5]) for a in made] == [
    (bind, f"{first}_told"),
    ("a = 1\ndebug(t'go')", first),
    *advances,
    ("b = 20\nc = 30", ""),
  ]
  last = made[-1][1]
  kept = engine.program(root)
  held = [f"{first}_told", first, *[one for _, one in advances], last]
  told = [bind, "a = 1\ndebug(t'go')", *[one for one, _ in advances]]
  assert list(kept) == held and list(kept.values()) == [*told, "b = 20\nc = 30"]
  assert (engine.module(root)["b"], engine.module(root)["c"]) == (20, 30)


async def test_the_donor_of_a_replay_is_the_ladder_of_the_origin_or_the_ladder_as_it_stands() -> None:
  """The donor of a replay is the rungs of the origin that are over at the birth of the chain for a chain with a source, and the rungs of the chain as they stand for a write of the door of one of its prompts."""
  _, log, root = born()
  await engine.rung("k = 1", on=root)
  twin = await chained("twin", root, 300)
  theirs = [a for a in said(log, "rung") if a[3] == twin]
  assert [a[5] for a in theirs] == list(engine.program(root))
  act = engine.prompt(int, "more", to=OPERATOR, on=twin)
  engine.write(Text(act, "k = 2"), on=twin)
  await settle()
  engine.write(Text(act, "k = 3"), on=twin)
  await settle()
  mine = [a for a in said(log, "rung") if a[3] == twin]
  (made, again) = [a[1] for a in mine if a[2] == act]
  donors = [theirs[0][5], theirs[1][5], f"{theirs[0][1]}_told", f"{made}_told"]
  assert [a[5] for a in mine[len(theirs) :]] == ["", *donors, ""] and mine[-1][1] == again
  assert engine.module(twin)["k"] == 3 and engine.module(root)["k"] == 1


async def test_a_write_of_a_door_gives_the_words_of_that_ladder_alone() -> None:
  """A write of a door gives the words of that ladder alone, so every rung of the chain that is no rung of that ladder stands as it did."""
  sand, log, root = born()
  laid = engine.rung("mine = 1", on=root)
  await laid
  sand.script[root] = ["a = 1\ndebug(t'go')", "close(None)"]
  act = engine.prompt(None, "count", on=root)
  assert await act is None
  await settle()
  assert engine.read(act, on=root) == Text(act, "a = 1\ndebug(t'go')\nclose(None)")
  engine.write(Text(act, "a = 2"), on=root)
  await settle()
  program = engine.program(root)
  first, closer, _ = steps(log, act)
  assert list(program.values()) == [
    fresh(root),
    "mine = 1",
    f"{prompted(act, 'None', 'count')}\n\n#{first} advance on {act}",
    f"#{first} debugged\n{first}_debug = 'go'\n\n#{closer} advance on {act}",
    "a = 2",
  ]
  assert engine.module(root)["mine"] == 1 and engine.module(root)["a"] == 2


async def test_a_write_of_a_door_cancels_each_rung_that_it_drops() -> None:
  """A write of a door cancels each rung of that ladder that it drops, but the rung that writes, so the plan that it replaces ends wholly: a word that waits ends where it waits, with every act under it, the rung that writes among them when it answers that word, and a word that is done ends each act that it made and that is not done."""
  _, log, root = born(
    "got = await prompt(str, 'next?')\nclose(got)",
    "door = get(get(get(acting())[2])[2])[2]\nwrite(Text(door, 'close(\"new\")'))",
    auto=False,
  )
  act = engine.prompt(str, "plan", on=root)
  assert await act == "new"
  await settle()
  old, new = [a[1] for a in said(log, "rung") if a[2] == act]
  (asked,) = [a[1] for a in said(log, "prompt") if a[2] == old]
  (writer,) = [a[1] for a in said(log, "rung") if a[2] == asked]
  assert [a[2] for a in said(log, "reply")] == [old, writer]
  assert [type(engine.peek(one)).__name__ for one in (old, asked, writer)] == ["CancelledError"] * 3
  assert [a[4] for a in said(log, "rung") if a[1] in (old, new)] == ["", 'close("new")']
  assert said(log, "cancel") == [("cancel", old, root, None)]
  later = engine.prompt(None, "more", to=OPERATOR, on=root)
  engine.write(Text(later, "b = bash('slow')"), on=root)
  await settle()
  (ended,) = [a[1] for a in said(log, "rung") if a[2] == later]
  command = said(log, "bash")[-1][1]
  assert engine.peek(ended, ...) is None and engine.peek(command, ...) is ...
  engine.write(Text(later, "c = 1"), on=root)
  await settle()
  assert isinstance(engine.peek(command), CancelledError)
  assert said(log, "cancel")[-1] == ("cancel", ended, root, None)


async def test_a_write_of_a_door_that_drops_no_rung_keeps_the_module() -> None:
  """A write of a door that drops no rung keeps the module and every rung of the chain as they stand, and makes only the rung of what is new."""
  _, log, root = born("k = 1\ndebug(t'go')", "mine = get(acting())[2]\nwrite(read(mine).append('ok = 2'))", "close(ok)")
  act = engine.prompt(int, "go on", on=root)
  assert await act == 2
  await settle()
  one, writer, made, _ = [a[1] for a in said(log, "rung") if a[2] == act]
  assert len(said(engine.transcript(root), "module")) == 1 and engine.module(root)["mine"] == act
  assert [a for a in said(log, "rung") if a[2] == root] == []
  ran = [a[4] for a in said(log, "run")]
  assert {a[6] for a in said(log, "run")} == {""} and [ran.count(one) for one in (one, writer, made)] == [1, 1, 1]
  assert engine.read(act, on=root).content == "k = 1\ndebug(t'go')\nok = 2\nclose(ok)"


async def test_a_replay_makes_the_module_of_the_chain_again_as_it_was_at_its_birth() -> None:
  """A replay makes the module of the chain again, as it was at its birth but on the standing the chain stands on then, and makes its rungs in that one, so what a word it drops bound is gone, and a word that runs while it happens ends in the module it began in."""
  sand, _, root = born()
  act = engine.prompt(None, "work", to=OPERATOR, on=root)
  engine.write(Text(act, "a = 1\nb = 2"), on=root)
  await settle()
  engine.write(Text(act, "a = 1"), on=root)
  await settle()
  assert engine.read(act, on=root) == Text(act, "a = 1")
  assert engine.module(root)["a"] == 1 and "b" not in engine.module(root)
  sand.script[root] = [
    "c = 0\ndebug(t'go')",
    "write(Text(get(acting())[2], 'c = 3\\ndebug(t\"go\")'))\nd = 4",
    "close(None)",
  ]
  later = engine.prompt(None, "edit", on=root)
  assert await later is None
  await settle(300)
  assert engine.read(later, on=root) == Text(later, 'c = 3\ndebug(t"go")\nclose(None)')
  assert engine.module(root)["c"] == 3 and engine.module(root)["a"] == 1
  assert "d" not in engine.module(root)
  await relived(Sand(stands=[STANDS[0], "/w", "m/high"]), list(sand.record))
  assert engine.module(root)["actor"] == "m/high"
  engine.write(Text(act, "a = 5"), on=root)
  await settle()
  assert engine.module(root)["a"] == 5 and engine.module(root)["actor"] == "m/high"


async def test_before_every_reply_the_chain_tells_the_last_line_of_the_turn() -> None:
  """Before every reply the chain tells the last paragraph of the turn, whose header says what the answer is for, as #rung5 advance on prompt1, which names the one that made the rung."""
  sand, log, root = born("a = 1\ndebug(t'go')", "close(a)", "k = 2")
  one = engine.prompt(int, "count", on=root)
  assert await one == 1
  bare = engine.rung(on=root)
  assert await bare is None
  await settle()
  first, second = steps(log, one)
  asks = [(a[2], sand.turns[a[1]][-1]) for a in said(log, "reply")]
  assert [(by, last[0], last[1].split("\n")[-1]) for by, last in asks] == [
    (first, "user", f"#{first} advance on {one}"),
    (second, "user", f"#{second} advance on {one}"),
    (bare, "user", f"#{bare} advance on {OPERATOR}"),
  ]
  assert engine.module(root)["k"] == 2


async def test_the_advance_binds_the_share_of_the_window_that_the_last_reply_read() -> None:
  """The advance binds the share of the window that the last reply on the chain read, as rung5_share = 0.25: the tokens that reply read over the window that the roster gives its actor, to two places, and no share before a reply that read a token."""
  _, log, root = born("a = 1\ndebug(t'go')", "close(1)", cost=(100000, 0, 0, 0, 0.0))
  act = engine.prompt(int, "count", on=root)
  assert await act == 1
  first, second = steps(log, act)
  told = paragraphs(engine.turns(on=root))
  assert f"#{first} advance on {act}" in told and f"#{second} advance on {act}\n{second}_share = 0.25" in told


async def test_the_advance_binds_each_act_that_a_word_of_the_chain_awaits() -> None:
  """The advance binds each act that a word of the chain awaits and that is not over, as rung5_waits = ['bash3'], and no waits when no word awaits, so the model sees which acts the words that it wrote before still wait for."""
  _, log, root = born("x = bash('slow')\nawait x", "close(2)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  two = engine.prompt(int, "tally", on=root)
  assert await two == 2
  waited = said(log, "bash")[0][1]
  (first,), (second,) = steps(log, one), steps(log, two)
  told = paragraphs(engine.turns(on=root))
  assert f"#{first} advance on {one}" in told and f"#{second} advance on {two}\n{second}_waits = [{waited!r}]" in told
  _, log, root = born("x = bash('slow', on=chain('two'))\nawait x\nclose(1)", "close(2)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  waited = said(log, "bash")[0][1]
  assert engine.scope(waited) != root, "the awaited act stands on another chain"
  world_says("done", waited, engine.Exit(0, engine.Text("o"), engine.Text("e")))
  assert await one == 1
  two = engine.prompt(int, "tally", on=root)
  assert await two == 2
  (second,) = steps(log, two)
  told = paragraphs(engine.turns(on=root))
  assert f"#{second} advance on {two}" in told, "an act of another chain that is over binds no waits"
  _, log, root = born("x = bash('slow')\nawait x\nawait x\nclose(1)", "close(2)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  world_says("done", said(log, "bash")[0][1], engine.Exit(0, engine.Text("o"), engine.Text("e")))
  assert await one == 1
  two = engine.prompt(int, "tally", on=root)
  assert await two == 2
  (second,) = steps(log, two)
  told = paragraphs(engine.turns(on=root))
  assert f"#{second} advance on {two}" in told, "an act that was over before the word awaited it binds no waits"


async def test_the_chain_asks_a_message_at_once_while_an_act_of_a_word_runs() -> None:
  """A message or a prompt of a person on the chain tells its open, so the chain asks it at once while an act that a word of the chain made runs."""
  for word in (
    "x = bash('slow')",
    "import asyncio\nasync def watch():\n  await bash('slow')\nt = asyncio.create_task(watch())",
  ):
    _, log, root = born(word, "prompt(None, 'still at it', to=OPERATOR, on='prompt1')", auto=False)
    one = engine.prompt(int, "count", on=root)
    await settle()
    engine.prompt(None, "look", on=one)
    await settle()
    assert not engine.over(one)
    assert (len(said(log, "reply")), engine.over(said(log, "bash")[0][1])) == (
      3 if word.startswith("x") else 2,
      False,
    ), word


async def test_the_chain_advances_first_the_rung_that_was_made_first() -> None:
  """Of the rungs that wait, the chain advances first the one that was made first, so no prompt, of the operator or of a model, waits behind a prompt that came after it, and each other prompt delays a new one by one turn at most."""
  _, log, root = born()

  async def answer(n: int, word: str) -> None:
    world_says("done", said(log, "reply")[n][1], ("assistant", word, (0, 0, 0, 0, 0.0), []))
    await settle()

  engine.prompt(int, "p", on=root)
  await settle()
  engine.prompt(int, "r", on=root)
  await settle()
  await answer(0, "debug(t'1')")
  await answer(1, "q = prompt(int, 'q')")
  await answer(2, "close(0)")
  engine.prompt(int, "s", on=root)
  await settle()
  await answer(3, "close(0)")
  await answer(4, "close(0)")
  await answer(5, "t = prompt(int, 't')")
  assert [engine.get(engine.get(a[2])[2])[5] for a in said(log, "reply")] == ["p", "r", "p", "q", "r", "s", "t"]
  _, log, root = born(auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  await answer(0, "x = bash('slow')\nawait x")
  for message in ("a", "b", "c"):
    engine.prompt(str, message, on=one)
    await settle()
  assert [engine.get(engine.get(a[2])[2])[5] for a in said(log, "reply")] == ["count", "a"]
  for n in (1, 2):
    await answer(n, "pass")
  assert [engine.get(engine.get(a[2])[2])[5] for a in said(log, "reply")] == ["count", "a", "b", "c"]
  assert not engine.over(said(log, "bash")[0][1])


async def test_the_chain_asks_a_new_prompt_while_a_word_awaits_a_wait_that_is_not_over() -> None:
  """A new prompt on a chain is asked while a word of the chain awaits a wait that is not over, so no wait holds a prompt."""
  _, log, root = born("w = wait(600, __name__)\nawait w", "close(1)", auto=False)
  engine.prompt(int, "one", on=root)
  await settle()
  two = engine.prompt(int, "two", on=root)
  await settle()
  await settle()
  assert two in [engine.get(a[2])[2] for a in said(log, "reply")]


async def test_a_thread_is_asked_again_as_soon_as_its_step_ends_and_waits_only_inside_a_word() -> None:
  """A thread that is open and that a model answers is asked again as soon as its step ends, so it waits only inside a word, by an await: no act that a word left with no await, as a listener, a command or a prompt, holds the thread, and it rests only when it is over, when it is paused, or after its third barren step in a row."""
  words = (
    "x = read('/w/a.txt', show=HIDDEN)",
    "prompt(None, 'on it', to=OPERATOR)",
    "write(Text('/w/page.md', 'notes'))",
    "raise ValueError('x')",
  )
  for word in words:
    _, log, root = born(word, "close(1)")
    assert await engine.prompt(int, "count", on=root) == 1, word
    assert len(said(log, "reply")) == 2, word
  _, log, root = born("await wait(600, __name__)", "close(2)", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(4):
    await settle()
  assert (len(said(log, "reply")), engine.peek(one, ...), engine.paused(one)) == (1, ..., False)
  engine.prompt(None, "go on", on=one)
  assert await one == 2
  assert len(said(log, "reply")) == 2
  _, log, root = born("x = bash('slow')", "cancel(x)\nclose(5)", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.peek(one)) == (2, 5)
  sand, log, root = born("x = await bash('slow')", "close(x.code)", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.over(one)) == (1, False)
  sand.exits(said(log, "bash")[0][1], 0)
  assert await asyncio.wait_for(engine.Act(one), 2) == 0
  assert len(said(log, "reply")) == 2
  sand, log, root = born("pass", "jump()")
  sand.script["chain2"] = ["pass", "close('done')"]
  loop = engine.rung("got = await prompt(str, 'converge')", on=root)
  await asyncio.wait_for(loop, 5)
  asked = next(a[1] for a in said(log, "prompt") if a[5] == "converge")
  assert engine.peek(asked) == "done"
  assert [engine.get(a[1])[3] for a in said(log, "rung") if a[2] == asked] == [root, root, "chain2", "chain2"]


async def test_the_chain_reads_the_text_of_each_paragraph_told_on_it_since_its_last_told_rung() -> None:
  """The chain reads the text of each paragraph told on it since its last told rung, in order, from its transcript, and holds no copy of it, but a paragraph that an act tells of itself with no header of its name, and the word of a rung, which a rung tells of itself whatever its first line."""
  _, log, root, first, second = await told_read()
  told = [a[5] for a in said(log, "run") if a[4] in (f"{first}_told", f"{second}_told")]
  words = ["t = read('a.txt')", "got = read1_text"]
  held = paragraphs(engine.turns(on=root))
  assert [one for one in held if one in words] == words
  assert "\n\n".join(told) == engine.unquoted("\n\n".join(one for one in held if one not in words))
  word = f"#rung{len(said(log, 'rung')) + 1} reads its own name\nz = 1"
  await engine.rung(word, on=root)
  await engine.rung("y = z", on=root)
  assert [a for a in said(log, "run") if a[4].endswith("_told") and word in a[5]] == []
  assert paragraphs(engine.turns(on=root)).count(word) == 1


async def test_at_the_advance_of_the_next_rung_the_chain_runs_that_text() -> None:
  """At the advance of the next rung, before it asks the reply, or at the first ready of a rung that it does not advance, the chain runs that text as the told rung of that rung, and holds nothing more."""
  _, log, _, first, second = await told_read()
  runs = said(log, "run")
  assert [a[4] for a in runs] == [f"{first}_told", first, f"{second}_told", second]
  assert not runs[2][5].startswith(runs[0][5])
  _, log, root = born("pass", "pass", "pass", "close(1)")
  one = engine.prompt(int, "count", on=root)
  for _ in range(8):
    await settle()
  engine.pause(root)
  engine.rung("x = rung('y = 1')", on=root)
  await settle()
  engine.wake(root)
  for _ in range(6):
    await settle()
  readied, advanced = [a[1] for a in said(log, "rung")][-2:]
  told = {a[4]: a[5] for a in said(log, "run") if a[4].endswith("_told")}
  order = [a[:2] for a in log].index
  assert (
    order(("ready", readied)) < order(("tell", advanced)),
    told[f"{readied}_told"],
    told.get(f"{advanced}_told"),
    engine.peek(one),
  ) == (True, f"#{root} woke by operator", f"#{advanced} advance on {one}", 1)


async def test_each_act_that_a_told_paragraph_opened_and_each_value_that_it_told_is_bound() -> None:
  """Each act that a told paragraph opened and each value that it told is bound for the word of that rung, whoever wrote it."""
  _, _, root, _, _ = await told_read()
  assert engine.module(root)["got"] == "one\ntwo"


async def test_the_turns_do_not_show_a_told_rung() -> None:
  """The turns do not show a told rung, since the turn shows its python already."""
  _, _, root, _, _ = await told_read()
  assert paragraphs(engine.turns(on=root)) == [
    opened(root, "root"),
    "t = read('a.txt')",
    "#read1\nread1_path = 'a.txt'\n<s:read1_text>\none\ntwo</s:read1_text>",
    "got = read1_text",
  ]


async def test_a_told_rung_is_no_act() -> None:
  """A told rung is no act, and the record keeps only its run, an act whose rung is the name of the told rung."""
  sand, _, _, first, second = await told_read()
  assert engine.get(f"{first}_told") is None and engine.get(f"{second}_told") is None
  assert [e for e in sand.record if "_told" in str(e[0][:2])] == []
  runs = [e[0] for e in sand.record if e[0][0] == "run" and str(e[0][4]).endswith("_told")]
  assert [x[4] for x in runs] == [f"{first}_told", f"{second}_told"]
  assert [engine.get(x[1])[4:6] for x in runs] == [x[4:6] for x in runs]


async def test_a_later_life_hears_the_same_paragraphs_and_runs_the_told_rung_again() -> None:
  """A later life hears the same paragraphs and runs the told rung again."""
  sand, _, root, _, _ = await told_read()
  await relived(Sand(), list(sand.record))
  assert engine.module(root)["got"] == "one\ntwo"


async def test_a_told_rung_takes_the_name_of_the_rung_whose_advance_or_first_ready_runs_it() -> None:
  """A told rung takes the name of the rung whose advance or first ready runs it, with _told after it, as rung5_told."""
  _, log, root = born()
  step = engine.rung("k = 1", on=root)
  assert await step is None
  assert [a[4] for a in said(log, "run")] == [f"{step}_told", step]
  assert engine.program(root) == {f"{step}_told": said(log, "run")[0][5], step: "k = 1"}


async def test_a_rung_makes_at_most_one_told_rung_at_its_advance_or_at_its_first_ready() -> None:
  """A rung makes at most one told rung, at its advance or at its first ready, so no two told rungs share a name."""
  _, log, root = born()
  assert await engine.rung("k = 1", on=root) is None
  twin = await chained("twin", root)
  retold = [a[1] for a in said(log, "rung") if a[3] == twin]
  told = [a[4] for a in said(log, "run") if a[3] == twin and a[4] not in retold]
  assert told == [f"{retold[0]}_told"]
  names = [a[4] for a in said(log, "run") if a[4].endswith("_told")]
  assert len(names) == len(set(names))


async def test_the_chain_takes_its_own_act() -> None:
  """The chain takes its own act, since the engine is the one that runs it."""
  sand, log, root = born()
  two = await chained("two")
  assert [(a[1], a[2]) for a in said(log, "started") if a[1] in (root, two)] == [(root, root), (two, two)]
  assert [a for a in said(log, "done") if a[1] in (root, two)] == [] and engine.peek(two) is None
  assert [a for a in sand.calls if a[1] in (root, two)] == []


async def test_the_chain_asks_the_model_of_a_rung_for_its_word_by_a_reply() -> None:
  """The chain asks the model of a rung for its word by a reply it makes under the site of that rung, whose one word is the actor."""
  sand, log, root = born("close(1)")
  one = engine.prompt(int, "count", to="n/low", on=root)
  assert await one == 1
  (step,) = steps(log, one)
  assert [(a[2], a[3], *a[4:]) for a in said(log, "reply")] == [(step, root, "n/low")]
  assert engine.get(step)[6] == "n/low" and [a[1] for a in said(sand.calls, "reply")] == ["reply1"]


async def test_when_an_act_that_a_rung_made_on_another_chain_is_done_the_chain_tells_it() -> None:
  """When an open act that a rung of the chain made on another chain, a prompt, a rung or an act that the outside started, is done while the word of that rung does not run and no word of the chain awaited it, the chain tells it about that rung under the header done, and binds what it came to under the word value, since its model reads no other transcript."""
  word = "far = chain('far')\nx = prompt(str, 'one', on=far)\ny = prompt(str, 'two', to=OPERATOR, on=far)"
  sand, log, root = born(word, "seen = 1\nawait bash('slow')", "close(1)", auto=False)
  sand.script["chain2"] = ["close('a\\nb')"]
  act = engine.prompt(int, "fan out", on=root)
  await settle()
  step, *_ = steps(log, act)
  far, (x, y) = "chain2", [next(a[1] for a in said(log, "prompt") if a[5] == message) for message in ("one", "two")]
  engine.close("c", y)
  await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  assert await act == 1
  assert [(a[1], a[2], a[3]) for a in said(log, "tell") if a[3][0].startswith((f"#{x} done", f"#{y} done"))] == [
    (step, root, [f"#{x} done\n<s:{x}_value>\na\nb</s:{x}_value>"]),
    (step, root, [f"#{y} done\n{y}_value = 'c'"]),
  ]
  assert f"#{x} done\n<s:{x}_value>\na\nb</s:{x}_value>" in paragraphs(engine.turns(on=root))
  assert [a[3::2] for a in said(log, "prompt") if engine.scope(a[1]) == root] == [(root, "fan out")]
  assert engine.peek(y) == "c" and engine.get(far)[0] == "chain"


@dataclass
class Down(Sand):
  """A World whose model of each chain but the root answers nothing: at the next turn of the loop it pauses the chain
  of such a reply and refuses the reply."""

  def hear(self, a: tuple) -> World:
    """The World of the suite, but for a reply on a chain that is not the root."""
    match a:
      case ("reply", about, _, on, _) if on != ROOT:
        yield "started", about
        self.loop.call_soon(self.refuse, on, about)
      case _:
        yield from super().hear(a)

  def refuse(self, on: str, about: str) -> None:
    """Pause the chain of a reply, then refuse the reply."""
    engine.pause(on)
    engine.say("done", about, Refused("m answered nothing: overloaded"))


async def test_the_chain_tells_the_pause_of_a_prompt_that_one_of_its_rungs_made_on_another_chain() -> None:
  """When the chain of a prompt that a rung of the chain made on another chain pauses at a refused reply of that prompt, the chain tells that rung under the header paused and binds the refusal under the word why, and the thread of that rung is due, so a model sees that the prompt waits for a wake."""
  sand = Down()
  log, root = life(sand)
  sand.script[root] = ["lane = chain('lane')\nwork = prompt(int, 'work', on=lane)", "cancel(work)\nclose(0)"]
  act = engine.prompt(int, "lead", on=root)
  assert await act == 0
  await settle(300)
  step, _ = steps(log, act)
  (work,) = [a[1] for a in said(log, "prompt") if a[5] == "work"]
  told = f"#{work} paused\n{work}_why = Refused('m answered nothing: overloaded')"
  assert [(a[1], a[2], a[3]) for a in said(log, "tell") if a[3][0].startswith(f"#{work} paused")] == [
    (step, root, [told])
  ]
  assert told in paragraphs(engine.turns(on=root))
  assert [a[3::2] for a in said(log, "prompt") if engine.scope(a[1]) == root] == [(root, "lead")]


async def test_the_chain_advances_no_rung_that_is_over() -> None:
  """The chain advances no rung that is over, so it asks no reply for a rung that a close or a cancel ended before its advance."""
  _, log, root = born()
  first = engine.prompt(int, "first", on=root)
  second = engine.prompt(int, "second", on=root)
  await settle()
  ((_, reply, rung, *_),) = said(log, "reply")
  world_says("done", reply, ("assistant", f"close(0, {second!r})\nclose(1)", (0, 0, 0, 0, 0.0), []))
  assert await first == 1
  await settle()
  assert engine.peek(second) == 0
  assert [a[2] for a in said(log, "reply")] == [rung]


async def test_a_statement_that_the_model_of_a_rung_writes_runs_after_the_told_rung_of_that_rung() -> None:
  """A statement that the model of a rung writes runs after the told rung of that rung, so it reads each value that the advance of that rung bound."""
  _, log, root = born()
  engine.prompt(int, "count", on=root)
  await settle()
  rung = said(log, "rung")[0][1]
  world_says("writing", rung, f"k = {root}_label\n", 0)
  await settle()
  assert engine.module(root)["k"] == "root"


async def test_a_step_is_barren_when_it_raises_makes_nothing_or_repeats_a_word() -> None:
  """A step is barren when it made no act but waits, closed no prompt, changed no name of the module of its chain and no act but a wait that it awaited ended, as a step that only passes, debugs, waits or raises, and when it repeats a word that its thread wrote since the last fact that made the thread due and no act that it awaited ended."""
  for word in ("raise ValueError('x')", "1/0", "The answer.", "close('a')", "debug(t'{1}')"):
    assert await looped(word) == (3, 3, False), word
  assert await looped("pass") == (3, 3, False)
  assert await looped("prompt(None, 'working', to=OPERATOR)") == (4, 4, False)
  assert await looped("x = clock()") == (4, 4, False)
  assert await looped("x = read('a.txt')") == (4, 4, False)
  assert await looped("x = 1") == (4, 3, False)
  steps = (
    "s1 = 'a'\ndebug(t'{s1}')",
    "s2 = s1 + 'b'\ndebug(t'{s2}')",
    "s3 = s2 + 'c'",
    "s4 = s3 + 'd'",
    "close(len(s4))",
  )
  _, log, root = born(*steps)
  one = engine.prompt(int, "count", on=root)
  for _ in range(8):
    await settle()
  assert (engine.peek(one), said(log, "pause")) == (4, [])
  _, log, root = born("b = bash('ls')", "await wait(60, b)")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (3, False, [])
  _, log, root = born("b = bash('ls')\nawait b", "await b")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (3, False, [])


async def test_a_step_that_made_an_act_and_then_raised_is_no_barren_step() -> None:
  """A step that made an act and then raised is no barren step, since its next step reads what that act did, so steps in a row that each run a command and then raise never rest their thread."""
  _, log, root = born("pass", "x1 = await bash('ls')\n1/0", "x2 = await bash('ls')\n1/0", "close(5)")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  asked = [x for x in said(log, "prompt") if x[3] == one and x[6:7] == (engine.OPERATOR,)]
  assert (len(said(log, "reply")), engine.peek(one), asked) == (4, 5, [])


async def test_the_third_barren_step_in_a_row_rests_the_thread_until_a_fact_makes_it_due() -> None:
  """The third barren step in a row rests the thread with no pause until a fact makes it due, as a message of a person does, so a loop of passes, a loop of one word that tells nothing and a loop of timed waits on an act that runs end at their third barren step, two words in turn that each only debug end at the third step, and two words in turn that each read a file end at the fifth, while a loop whose each step awaits an act that ends, but a wait, has no bound here: the time of each act bounds it, and a grant bounds its spend."""
  assert await looped("('a', 1)") == (3, 3, False)
  assert await looped("debug(t'a')", "debug(t'b')") == (3, 3, False)
  assert await looped("x = read('a.txt')", "y = read('a.txt')") == (5, 5, False)
  assert await looped("await bash('ls')") == (13, 0, False)
  sand, log, root = granting("g = grant(usd=1000)\nx = bash('slow')", *["pass"] * 3, auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (5, False, [])
  _, log, root = granting("await wait(600, __name__)", "pass", "pass", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  engine.prompt(None, "go on", on=one)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (2, False, [])
  assert await looped("raise ValueError('x')") == (3, 3, False)
  sand, log, root = granting("x = bash('slow')\nawait wait(600, x)", *["raise ValueError('x')"] * 6, auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (4, False, [])
  sand, log, root = granting(
    "import asyncio\nmade = [bash('slow') for _ in range(3)]\nawait asyncio.gather(*made)", *["pass"] * 4, auto=False
  )
  one = engine.prompt(int, "count", on=root)
  await settle()
  for command in said(log, "bash"):
    sand.exits(command[1], 0)
    await settle()
  assert (len(said(log, "reply")), engine.paused(one)) == (4, False)
  sand, log, root = born("x = bash('slow')\nawait x\nclose(1)", *["pass"] * 6, auto=False)
  one = engine.prompt(int, "one", on=root)
  await settle()
  two = engine.prompt(int, "two", on=root)
  for _ in range(8):
    await settle()
  asked = len(said(log, "reply"))
  sand.exits(said(log, "bash")[0][1], 0)
  for _ in range(8):
    await settle()
  assert (asked, engine.peek(one), len(said(log, "reply")), engine.paused(two)) == (4, 1, 4, False)


async def test_the_third_barren_step_in_a_row_asks_the_operator_on_its_thread_and_his_answer_makes_it_due() -> None:
  """The third barren step in a row also asks the operator on its thread, as prompt(str, "three steps changed nothing", to=OPERATOR, on=thread), so a thread that rests shows why and never rests in silence; his answer makes the thread due, and each other fact that makes the thread due cancels that question, since the thread works again."""
  _, log, root = born("pass", "pass", "pass", "close(5)")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  asked = [x[1] for x in said(log, "prompt") if x[3] == one and x[6:7] == (engine.OPERATOR,)]
  assert (len(said(log, "reply")), len(asked)) == (3, 1)
  engine.close("go on", asked[0])
  for _ in range(12):
    await settle()
  assert (len(said(log, "reply")), engine.peek(one)) == (4, 5)


async def test_a_refusal_of_the_question_of_the_third_barren_step_leaves_its_thread_at_rest() -> None:
  """A refusal of the question of the third barren step, as in a life where no ear takes it, leaves the thread at rest, so the chain asks it no more reply."""
  _, log, root = born("pass", "pass", "pass", "close(5)")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  asked = [x[1] for x in said(log, "prompt") if x[3] == one and x[6:7] == (engine.OPERATOR,)]
  engine.close(engine.Refused("no ear takes it"), asked[0])
  for _ in range(12):
    await settle()
  assert (len(said(log, "reply")), engine.over(one)) == (3, False)


async def test_a_root_that_holds_no_fact_setup_after_its_paragraph_chain_or_no_stand_before_its_fact_setup_gives_no_setup_to_such_a_chain_so_the_chain_holds_no_open_rung_of_the_root_and_its_own_rungs_run() -> (
  None
):
  """A root that holds no fact setup after its paragraph chain() or no stand before its fact setup, as a root that a checkpoint carried, gives no setup to such a chain, so the chain holds no open rung of the root and its own rungs run."""
  stands = [*TAUGHT[:4], [*TAUGHT[4], LATE]]
  born(stands=stands, files=TAUGHT_FILES)
  await settle()
  life(
    sown(stands=stands, files=TAUGHT_FILES),
    checkpoint.seed(vars(engine), checkpoint.gathered(vars(engine), definitions, {})),
  )
  await settle()
  late = await chained("late")
  assert [x for x in engine.transcript(late) if x[0] == "tell" and x[3] == ["chain()"]] == []
  ran = engine.rung("close(8)", on=late)
  await settle()
  assert engine.peek(ran) == 8


async def test_when_the_fact_that_a_word_awaits_comes_each_chain_whose_rung_waits_asks_it_at_once_while_a_paused_chain_and_a_wait_on_the_operator_stay_held() -> (
  None
):
  """When the fact that a word awaits comes, each chain whose rung waits with no run and no reply open asks it at once, with no timer and no message of the operator, while a paused chain and a word that awaits a prompt to the operator stay held."""
  sand, log, root = born(auto=False)
  chains = [engine.chain(f"c{n}", on=root) for n in range(4)]
  await settle()
  for one in chains[:3]:
    sand.script[one] = ["x = await bash('slow')", "close(1)"]
  sand.script[chains[3]] = ["x = await prompt(str, 'ok?', to=OPERATOR)", "close(2)"]
  asks = [engine.prompt(int, "go", on=one) for one in chains]
  await settle()
  engine.pause(chains[2], "held")
  await settle()
  for one in said(log, "bash"):
    sand.exits(one[1], 0)
  for _ in range(4):
    await settle()
  assert [engine.peek(one, ...) for one in asks] == [1, 1, ..., ...]
  assert [len([a for a in said(log, "reply") if a[3] == one]) for one in chains] == [2, 2, 1, 1]
  engine.wake(chains[2])
  assert await asks[2] == 1


async def test_a_word_that_only_debugs_tells_what_it_debugged_so_the_chain_asks_again_at_once() -> None:
  """A word that only debugs tells what it debugged, which is new, so the chain asks again at once with no message of the operator."""
  _, log, root = born('forced = 1\ndebug(t"{forced}")', "close(forced)")
  assert await engine.prompt(int, "count", on=root) == 1
  assert len(said(log, "reply")) == 2


async def test_a_thread_is_asked_again_only_for_a_fact_of_its_own() -> None:
  """The chain asks a thread again only for a fact for that thread, and a fact of another thread asks it never."""
  sand, log, root = born("await wait(600, __name__)", "y = await bash('slow')", "close(2)", auto=False)
  one = engine.prompt(int, "one", on=root)
  await settle()
  two = engine.prompt(int, "two", on=root)
  await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  assert await two == 2
  await settle()
  asked = [engine.get(engine.get(a[2])[2])[1] for a in said(log, "reply")]
  assert (asked.count(one), engine.peek(one, ...), engine.paused(one)) == (1, ..., False)


async def test_at_each_told_rung_the_chain_reads_only_the_facts_after_its_last_told_rung(
  monkeypatch: pytest.MonkeyPatch,
) -> None:
  """At each told rung the chain reads only the facts after its last told rung, so the work of a told rung does not grow with the facts before it."""
  _, _, root = born()
  read = [0]
  whole = engine.transcript

  def counted(on: str = "", of: str = "", at: int | None = None) -> list:
    got = whole(on, of, at or 0)
    read[0] += len(got) * (at is not None)
    return got

  async def work(word: str) -> int:
    with monkeypatch.context() as patched:
      patched.setattr(engine, "transcript", counted)
      read[0] = 0
      assert await engine.rung(word, on=root) is None
      await settle()
      return read[0]

  first = await work("x = 1")
  assert await engine.rung("for i in range(300):\n  chance()", on=root) is None
  assert await engine.rung("x = 2", on=root) is None
  assert len(engine.transcript(root)) > 600
  assert 0 < await work("x = 1") <= first


async def test_after_the_prefix_that_seed_gives_it_a_chain_reads_what_it_heard_after_the_last_reply() -> None:
  """After the prefix that seed gives it, a chain reads what it heard after the last reply or the last paragraph that it does not read that the prefix holds, and nothing that the prefix holds when it holds neither, so a chain born on a checkpoint tells what it heard and did not tell, and no act that its birth made again."""
  heard = "#read1\nread1_path = 'a.txt'\n<s:read1_text>\none\ntwo</s:read1_text>"
  for keeps, tells in [(True, [engine.unquoted(heard)]), (False, [])]:
    _, log, root = born()
    assert await engine.rung("t = read('a.txt')", on=root) is None
    assert [x for x in engine.transcript(root) if x[0] == "run" and str(x[4]).endswith("_told")]
    others = [x for x in engine.transcript(root) if x[0] == "tell" and x[2] != x[1]]
    engine.say("prefix", root, engine.transcript(root) if keeps else others)
    later = engine.rung("u = 1", on=root)
    assert await later is None
    assert [a[5] for a in said(log, "run") if a[4] == f"{later}_told"] == tells
  _, log, root = born("t = read('a.txt')", "read1_text = 'changed'\nclose(1)")
  assert await engine.rung("x = 1", on=root) is None
  assert await engine.prompt(int, "count", on=root) == 1
  engine.say("tell", root, ["#note\nnote_x = 2"])
  engine.say(
    "prefix", root, [x for x in engine.transcript(root) if not (x[0] == "run" and str(x[4]).endswith("_told"))]
  )
  later = engine.rung("u = 1", on=root)
  assert await later is None
  assert [a[5] for a in said(log, "run") if a[4] == f"{later}_told"] == ["#note\nnote_x = 2"]
  assert (engine.module(root)["read1_text"], engine.module(root)["note_x"]) == ("changed", 2)


async def looped(*words: str) -> tuple[int, int, bool]:
  """A thread whose model answers the same words in turn: the replies that the life asked before the thread rested,
  the replies that a message of the operator on the thread then asked, and whether the thread is paused."""
  _, log, root = born(*[*words] * 12)
  one = engine.prompt(int, "count", on=root)
  for _ in range(14):
    await settle()
  rested = len(said(log, "reply"))
  engine.prompt(None, "go on", on=one)
  for _ in range(14):
    await settle()
  return rested, len(said(log, "reply")) - rested, engine.paused(one) or bool(said(log, "pause"))


@dataclass
class Fetching(Sand):
  """A World that starts an act of its own kind and does not end it, as the World of a kit starts a fetch."""

  def hear(self, a: tuple) -> World:
    match a:
      case ("fetch", about, *_):
        yield "started", about
      case _:
        yield from super().hear(a)


async def test_a_thread_is_due_when_it_is_made_at_a_wake_that_covers_it_and_at_a_message_on_it() -> None:
  """A thread is due, one time for one fact, and its count of barren steps starts again, when it is made, at a wake that covers it, and at a message on it of a person or of a model whose word is no word of the thread, as a word of another thread of its chain, of a thread that a word of it made, or of another chain, and at the end of a question on it that no word of the thread asked, as a message of a person that waits for its answer, so the thread goes on after that answer."""
  _, log, root = born("await wait(600, __name__)", "close('because')", "close(3)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  why = engine.prompt(str, "why?", on=one)
  assert (await why, await one, len(said(log, "reply"))) == ("because", 3, 3)
  first = "[x[1] for x in transcript(of='prompt') if x[5] == 'count'][0]"
  word = f"prompt(None, 'need x', on={first})\nawait wait(600, __name__)"
  _, log, root = born("q = prompt(int, 'sub')\nawait wait(600, __name__)", word, "cancel(q)\nclose(1)", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(10):
    await settle()
  assert (len(said(log, "reply")), engine.peek(one, ...)) == (3, 1)
  sand, log, root = born(auto=False)
  side = engine.chain("w", on=root)
  await settle()
  sand.script[side] = ["await wait(600, __name__)", "close(1)"]
  worker = engine.prompt(int, "work", on=side)
  for _ in range(3):
    await settle()
  sand.script[root] = [f"prompt(None, 'status?', on={str(worker)!r})\nclose(2)"]
  assert await engine.prompt(int, "lead", on=root) == 2
  assert await worker == 1
  assert len([a for a in said(log, "reply") if a[3] == side]) == 2
  _, log, root = born("await wait(600, __name__)", "prompt(None, 'on it', to=OPERATOR)", "pass", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  engine.prompt(None, "status?", on=one)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one)) == (2, False)
  _, log, root = born(*["pass"] * 6, auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one)) == (3, False)
  engine.wake(one)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one)) == (6, False)


async def test_an_open_act_of_a_thread_is_an_act_that_the_outside_started_or_a_prompt_or_a_rung() -> None:
  """An open act of a thread is an act that a word of the thread made and that the outside started, or a prompt or a rung that such a word made, from its start to its done, so an act with an ear of its own that never ends, as a chain or a grant, is no open act."""
  sand = Fetching(files={"/w/a.txt": "one\n"})
  log, root = life(sand)
  sand.script[root] = ["x = act('fetch', '', None, 'u')", "close(1)"]
  one = engine.prompt(int, "count", on=root)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.peek(one, ...), engine.over(said(log, "fetch")[0][1])) == (2, 1, False)
  for word in ("q = prompt(int, 'ask', to=OPERATOR)", "r = rung('await wait(600, __name__)')"):
    _, log, root = granting(word + "\nawait wait(600, __name__)", "close(1)", auto=False)
    one = engine.prompt(int, "count", on=root)
    for _ in range(6):
      await settle()
    assert (word, len(said(log, "reply")), engine.peek(one, ...)) == (word, 1, ...)
  _, log, root = granting("g = grant(usd=1000)\nc = chain('side')", "pass", "pass", "pass", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(8):
    await settle()
  ceiling = said(log, "grant")[0][1]
  assert (len(said(log, "reply")), engine.paused(one), engine.over(ceiling), said(log, "pause")) == (
    4,
    False,
    False,
    [],
  )


async def test_the_end_of_an_open_act_that_no_word_of_its_thread_awaits_makes_the_thread_due() -> None:
  """The end of an open act of a thread that no word of that thread awaits makes the thread due as a message does, whether that end tells a paragraph or none: a hidden command, the answer of a model or of a person to a prompt, an act of another kind that the outside started, and a wait that timed out."""
  sand, log, root = born("x = bash('slow', show=HIDDEN)", "pass", "pass", "pass", "close(1)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle(480)
  assert len(said(log, "reply")) == 4
  sand.exits(said(log, "bash")[0][1], 0)
  assert await asyncio.wait_for(one, 2) == 1
  assert len(said(log, "reply")) == 5
  _, log, root = born("q = prompt(int, 'sub')", "close(3)", "close(peek(q) + 1)")
  assert await engine.prompt(int, "count", on=root) == 4
  assert len(said(log, "reply")) == 3
  _, log, root = born(
    "q = prompt(str, 'which?', to=OPERATOR)", "pass", "pass", "pass", "close(len(peek(q)))", auto=False
  )
  one = engine.prompt(int, "count", on=root)
  for _ in range(4):
    await settle()
  engine.close("ab", next(a[1] for a in said(log, "prompt") if a[5] == "which?"))
  assert await asyncio.wait_for(one, 2) == 2
  assert len(said(log, "reply")) == 5
  sand = Fetching(files={"/w/a.txt": "one\n"})
  log, root = life(sand)
  sand.script[root] = ["x = act('fetch', '', None, 'u')", "close(1)"]
  one = engine.prompt(int, "count", on=root)
  for _ in range(6):
    await settle()
  world_says("done", said(log, "fetch")[0][1], "page")
  assert await one == 1
  assert len(said(log, "reply")) == 2
  _, log, root = born("w = wait(0.01, __name__)", "close(1)")
  assert await engine.prompt(int, "count", on=root) == 1
  assert len(said(log, "reply")) == 2
  watch = "import asyncio\nasync def watch():\n  await bash('slow')\nt = asyncio.create_task(watch())"
  sand, log, root = born(watch, "x = bash('slow')", "pass", "pass", "pass", "close(1)", auto=False)
  engine.prompt(int, "watch", on=root)
  await settle()
  one = engine.prompt(int, "count", on=root)
  for _ in range(4):
    await settle()
  assert len(said(log, "reply")) == 5
  sand.exits(said(log, "bash")[1][1], 0)
  assert await asyncio.wait_for(one, 2) == 1
  assert not engine.over(said(log, "bash")[0][1])
  sand, log, root = born("x = bash('slow')", "y = await x\nclose(2)", "close(1)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  two = engine.prompt(int, "other", on=root)
  for _ in range(3):
    await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  for _ in range(8):
    await settle()
  assert (engine.peek(two), engine.peek(one), len(said(log, "reply"))) == (1, 2, 3)


async def test_a_word_awaits_an_act_with_await_and_through_a_wait_each_act_that_the_wait_names() -> None:
  """A word awaits an act with await, and through wait(seconds, act) each act that the wait names, and the end of an act that a word of its thread awaits makes no thread due: the word goes on with it."""
  _, log, root = born("x = await prompt(str, 'which?', to=OPERATOR)\nclose(len(x))", "pass", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  engine.close("ab", next(a[1] for a in said(log, "prompt") if a[5] == "which?"))
  assert await one == 2
  assert len(said(log, "reply")) == 1
  sand, log, root = born("b = bash('slow')\nawait wait(600, b)\nclose(1)", "pass", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  assert await one == 1
  assert len(said(log, "reply")) == 1
  word = "w = prompt(int, 'work', on=chain('w'))\nawait wait(600, w)\nawait bash('check')\nclose(peek(w))"
  sand, log, root = born(word, "pass", auto=False)
  lead = engine.prompt(int, "lead", on=root)
  for _ in range(4):
    await settle()
  side = next(a[1] for a in said(log, "chain") if a[4] == "w")
  world_says("done", next(a[1] for a in said(log, "reply") if a[3] == side), ("assistant", "close(7)", None, None))
  for _ in range(8):
    await settle()
  assert (len([a for a in said(log, "reply") if a[3] == root]), engine.peek(lead, ...)) == (1, ...)
  sand.exits(said(log, "bash")[0][1], 0)
  assert await lead == 7


async def test_an_end_while_the_word_that_made_the_act_runs_or_that_its_own_thread_made_is_no_new_fact() -> None:
  """An end while the step that made the act is not over, whether its model still writes its word or its word runs, is no new fact, since that step shows it at its end, and neither is an end that a word of the same thread made with a close or a cancel; a close or a cancel by another is one fact with the end that it makes, so the thread is asked one time, with the paragraph of that control in the turn."""
  for end in ("prompt(None, 'on it', to=OPERATOR)", "cancel(b)", "close(None, b)"):
    _, log, root = born(f"b = bash('slow')\n{end}\nawait wait(600, __name__)", "pass", auto=False)
    one = engine.prompt(int, "count", on=root)
    for _ in range(6):
      await settle()
    assert (end, len(said(log, "reply")), engine.paused(one)) == (end, 1, False)
  for end in (engine.cancel, lambda command: engine.close(None, command)):
    sand, log, root = born("b = bash('slow')\nawait wait(600, b)", "close(1)", auto=False)
    one = engine.prompt(int, "count", on=root)
    for _ in range(3):
      await settle()
    command = said(log, "bash")[0][1]
    end(command)
    assert await asyncio.wait_for(one, 2) == 1
    assert len(said(log, "reply")) == 2
    assert f"#{command} c" in sand.turns[said(log, "reply")[1][1]][-1][1]


async def test_a_pause_of_an_act_of_a_thread_that_came_from_outside_its_chain_makes_the_thread_due() -> None:
  """A pause of an act of a thread on its chain that came from outside that chain makes the thread due, and a wake of an act of the thread that does not cover the thread asks nothing."""
  _, log, root = born("b = bash('slow')\nawait wait(600, __name__)", "pass", "pass", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  command = said(log, "bash")[0][1]
  engine.pause(command)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one)) == (2, False)
  engine.wake(command)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one)) == (2, False)


async def asked_again_after_it_awaited() -> None:
  """A word that ends with no close after it awaited an act is asked again at once, also while another act is open."""
  sand, log, root = born("close('on it')", "y = await bash('slow')", "close(5)", auto=False)
  engine.bash("slow", on=root)
  first = engine.prompt(str, "work", on=root)
  assert await first == "on it"
  question = engine.prompt(int, "and the benchmarks ?", on=first)
  await settle()
  (early, late) = (one[1] for one in said(log, "bash"))
  sand.exits(late, 0)
  await settle()
  await settle()
  assert (len(said(log, "reply")), engine.peek(question), engine.over(early)) == (3, 5, False)
  for word in ("x = await wait(0.01, 'prompt99')", "x = await prompt(None, 'go', to=OPERATOR, on=chain('two'))"):
    _, log, root = born(word, "close(1)")
    assert await engine.prompt(int, "count", on=root) == 1, word
    assert len(said(log, "reply")) == 2, word


async def test_when_a_step_ends_its_thread_is_due_again_at_once_whatever_acts_stay_open() -> None:
  """When a step ends and its thread is open, the thread is due again at once, whatever acts of the thread stay open, unless the step is the third barren step in a row, so a step that leaves a command running is asked again, and a word that needs the end of that command awaits it."""
  for shows in (
    "x = 1",
    "read('a.txt')",
    "write(Text('b.txt', 'b'))",
    "cd('.')",
    "debug(t'{1}')",
    "raise ValueError('x')",
  ):
    _, log, root = born(f"c = bash('slow')\n{shows}", *["pass"] * 4, auto=False)
    one = engine.prompt(int, "count", on=root)
    for _ in range(8):
      await settle()
    assert (shows, len(said(log, "reply")), engine.paused(one)) == (shows, 4, False)
  _, log, root = born("p = prompt(int, 'count', on=chain('two'))", "cancel(p)\nclose(1)", auto=False)
  one = engine.prompt(int, "count", on=root)
  assert await asyncio.wait_for(engine.Act(one), 2) == 1
  sand, log, root = born("server = bash('serve')\ny = await bash('curl')", "seen = 1", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  serve, curl = (a[1] for a in said(log, "bash"))
  sand.exits(curl, 0)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.module(root).get("seen"), engine.over(serve)) == (3, 1, False)
  _, log, root = born("x = 1", "close(1)")
  assert await engine.prompt(int, "count", on=root) == 1
  assert len(said(log, "reply")) == 2
  await asked_again_after_it_awaited()
  sand, log, root = born(auto=False)
  one = engine.prompt(int, "go", on=root)
  await settle()
  step, reply = said(log, "rung")[0][1], said(log, "reply")[0][1]
  word = "a = bash('quick')\nb = prompt(int, 'which?', to=OPERATOR)"
  wrote(step, word, 0)
  await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  await settle()
  world_says("done", reply, ("assistant", word, (0, 0, 0, 0, 0.0), None))
  for _ in range(6):
    await settle()
  assert (engine.over(step), len(said(log, "reply")), engine.over(one)) == (True, 2, False)


async def test_what_the_chain_or_an_ear_says_of_a_reply_of_a_thread_makes_no_thread_due() -> None:
  """What the chain or an ear says of a reply of a thread, as the advance and the ledger of a grant, makes no thread due, and neither does a reply that is cancelled."""
  sand, log, root = granting("g = grant(usd=1000)\nx = bash('slow')\nawait wait(600, x)", "close(1)", auto=False)
  engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  sand.exits(said(log, "bash")[0][1], 0)
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), len([a for a in log if a[0] == "tell" and " ledger" in a[3][0].split("\n")[0]])) == (
    2,
    1,
  )
  sand, log, root, act, _, reply = await waiting()
  engine.cancel(reply)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.paused(act), engine.over(act)) == (1, False, False)


async def test_a_thread_that_is_due_gets_one_rung_and_a_rung_is_asked_one_reply() -> None:
  """A thread that is due, open and not paused, and that has no rung that waits for its reply, gets one rung, and a rung is asked one reply: while that reply is not over nothing advances the rung a second time, a wake neither, and a paused thread gets no rung until its wake."""
  sand, log, root, act, rung, reply = await waiting()
  engine.prompt(None, "one", on=act)
  engine.prompt(None, "two", on=act)
  engine.pause(act)
  sand.script[root] = ["close(2)"]
  assert await engine.prompt(int, "two", on=root) == 2
  engine.wake(act)
  for _ in range(6):
    await settle()
  assert ([a[1] for a in said(log, "rung") if a[2] == act], [a[1] for a in said(log, "reply") if a[2] == rung]) == (
    [rung],
    [reply],
  )
  world_says("done", reply, ("assistant", "close(1)", (0, 0, 0, 0, 0.0), None))
  assert await act == 1
  _, log, root = born("await wait(600, __name__)", "close(1)", auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(3):
    await settle()
  engine.pause(one)
  before = [a[1] for a in said(log, "rung") if a[2] == one]
  engine.prompt(None, "look", on=one)
  for _ in range(6):
    await settle()
  assert [a[1] for a in said(log, "rung") if a[2] == one] == before
  engine.wake(one)
  assert await one == 1
  assert len([a for a in said(log, "rung") if a[2] == one]) == len(before) + 1


async def test_a_prompt_to_a_person_is_no_thread() -> None:
  """A prompt to a person is asked no rung: a message on it and its close make none."""
  _, log, root = born("pass", "pass", auto=False)
  question = engine.prompt(str, "which?", to=OPERATOR, on=root)
  await settle()
  note = engine.prompt(None, "note", on=question)
  for _ in range(4):
    await settle()
  engine.close("a", question)
  for _ in range(6):
    await settle()
  assert ([a[1] for a in said(log, "rung") if a[2] in (question, note)], said(log, "reply")) == ([], [])
  assert engine.peek(question) == "a"


async def test_the_chain_holds_the_state_of_the_rule_of_the_thread_as_a_fold_whose_keys_leave(
  monkeypatch: pytest.MonkeyPatch,
) -> None:
  """The chain holds the state of this rule as a fold of the facts that it hears, in the order of the log, each key of which is a thread that is open, an act that is open or a rung that is not over, and leaves when that ends, so a life that opens again on its record in the middle of a thread comes to the same asks, a chain with a source asks nothing for a thread of its origin, and the work of the chain at a fact grows with no thread that closed, no rung that is over and no ear of the life."""

  async def work(threads: int) -> int:
    words = ["y = await bash('ls')\nz = bash('slow')\nread('a.txt')", "cancel(z)\nclose(0)"] * threads
    sand, log, root = born(*words, "x = bash('slow')\nawait wait(600, __name__)", auto=False)
    for n in range(threads):
      engine.chain(f"w{n}", on=root)
      one = engine.prompt(int, "n", on=root)
      for _ in range(3):
        await settle()
      for command in said(log, "bash"):
        sand.exits(command[1], 0)
      await settle(480)
      assert await one == 0
    for command in said(log, "bash"):
      sand.exits(command[1], 0)
    engine.prompt(int, "count", on=root)
    await settle(480)
    views = {name: getattr(engine, name) for name in ("get", "over", "transcript", "listening")}
    read = [0]

    def counted(view: Callable) -> Callable:
      def reads(*given: object, **named: object) -> object:
        read[0] += 1
        return view(*given, **named)

      return reads

    with monkeypatch.context() as patched:
      for name, view in views.items():
        patched.setattr(engine, name, counted(view))
      for _ in range(10):
        sand.writes(said(log, "bash")[-1][1], "line\n", "stdout")
      await settle()
    return read[0]

  assert await work(2) == await work(12)
  sand, log, root = born(*["pass"] * 3, auto=False)
  one = engine.prompt(int, "count", on=root)
  for _ in range(6):
    await settle()
  asked = [(a[1], a[2]) for a in said(log, "reply")]
  assert (len(asked), engine.paused(one)) == (3, False)
  record = plain(sand.record)
  fork = await chained("fork", root)
  assert [a for a in said(log, "reply") if a[3] == fork] == []
  later = sown(auto=False)
  later.script[root] = ["close(1)"]
  again, _ = await relived(later, record)
  assert ([(a[1], a[2]) for a in said(again, "reply")], engine.paused(one)) == (asked, False)
  engine.prompt(None, "go on", on=one)
  assert await one == 1
  assert len(said(again, "reply")) == 4


async def test_an_act_of_a_step_is_each_question_that_it_made_and_each_control_that_it_said() -> None:
  """An act of a step is each question that the step made but its reply and each control that it said, on its chain or on another, as a message to a worker on another chain, whether its model still wrote the word or the word ran, and an act that was over before the await is no end."""
  assert await looped("x = clock()") == (4, 4, False)
  sand, log, root = born(auto=False)
  side = engine.chain("w", on=root)
  await settle()
  sand.script[side] = ["await wait(600, __name__)", *["pass"] * 8]
  worker = engine.prompt(int, "work", on=side)
  for _ in range(3):
    await settle()
  sand.script[root] = [f"prompt(None, {m!r}, on={str(worker)!r})" for m in "abc"] + ["close(1)"]
  lead = engine.prompt(int, "lead", on=root)
  for _ in range(12):
    await settle()
  assert (engine.paused(lead), said(log, "pause"), engine.peek(lead, ...)) == (False, [], 1)
  sand, log, root = born(auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  step, reply = said(log, "rung")[-1][1], said(log, "reply")[-1][1]
  wrote(step, "0\n", 0)
  await settle()
  world_says("done", reply, ("assistant", "0", (0, 0, 0, 0, 0.0), None))
  for _ in range(8):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (2, False, [])
  _, log, root = born("b = bash('ls')\nawait b", "await b")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  assert (len(said(log, "reply")), engine.paused(one), said(log, "pause")) == (3, False, [])


async def test_the_ear_of_a_chain_that_raises_refuses_the_act_it_heard_and_hears_on() -> None:
  """The ear of a chain that raises while it hears a fact says the done of the open act of the chain that the fact names, and of the rung that it advanced and that has no reply yet, with a refusal that names the chain and what it raised, and hears on, so the chain stays and its later rungs run."""
  raised = "chain1 raised AttributeError(\"'int' object has no attribute 'removeprefix'\")"
  replied = "chain1 raised TypeError(\"expected string or bytes-like object, got 'int'\")"
  word = "try:\n  write(Text('prompt1', 5))\nexcept Refused:\n  pass\nclose(3)"

  async def asked(answer: object) -> tuple[Sand, list[tuple], str, str, list[str]]:
    sand, log, root = born()
    await engine.rung("try:\n  read(5)\nexcept Refused as no:\n  why = str(no)", on=root)
    asked = engine.prompt(int, "n", on=root)
    await settle()
    _, reply, rung, *_ = said(log, "reply")[-1]
    at = len(log)
    world_says("done", reply, answer)
    await settle()
    world_says("done", said(log, "reply")[-1][1], ("assistant", word, (0, 0, 0, 0, 0.0), []))
    await settle()
    return sand, log, root, asked, [repr(x) for x in log[at:] if x[0] != "keep" and x[1] not in (reply, rung)]

  class Raw(Sand):
    def standing(self) -> list | Refused:
      return self.stands

  async def stood(first: list, *standings: list) -> tuple[list[str], list[str]]:
    sand = Raw(files=dict(TAUGHT_FILES), stands=first)
    log, root = life(sand)
    await settle()
    at = len(log)
    for one in [*standings, TAUGHT]:
      sand.stands = one
      await engine.stand(root)
      await settle()
    told = [repr(x) for x in log[at:] if x[0] != "keep" and not x[1].startswith("stand")]
    return [one[1] for one in engine.turns(on=root) if one[0] == "assistant"], told

  assert await stood(TAUGHT, [TAUGHT[0], None, *TAUGHT[2:]]) == await stood(TAUGHT)
  assert (await stood([*TAUGHT[:4], 5]))[0] == (await stood(TAUGHT))[0]
  sand, log, root, prompt, _ = await asked(("assistant", 5, (0, 0, 0, 0, 0.0), []))
  assert engine.module(root)["why"] == raised
  assert repr(engine.peek(said(log, "reply")[0][2])) == repr(Refused(replied)) and engine.peek(prompt) == 3
  assert engine.read(prompt, on=root).content == word
  assert await asyncio.wait_for(engine.rung("close(2)", on=root), 2) == 2
  _, over = await relived(Sand(), plain(sand.record))
  assert engine.module(over)["why"] == raised and engine.peek(prompt) == 3
  assert await asyncio.wait_for(engine.rung("close(4)", on=over), 2) == 4


async def test_a_thread_that_the_fact_carried_of_its_chain_names_rests_as_after_its_third_barren_step_until_a_fact_makes_it_due() -> (
  None
):
  """A thread that the fact carried of its chain names rests as after its third barren step: the chain cancels the rung that its prompt makes when a checkpoint makes it again, so a crossing asks no model of a thread that rested at its tip, and a message, a wake of the thread or the answer of its question to the operator makes it due."""
  life(sown())

  def held(i: str, on: str, label: str) -> dict[str, object]:
    return {
      "id": i,
      "on": on,
      "label": label,
      "source": "",
      "turns": [],
      "definitions": [],
      "values": {},
      "lost": [],
      "cut": [],
      "paused": False,
    }

  thread = {
    "kind": "prompt",
    "id": "prompt1",
    "on": "chain3",
    "shape": "str",
    "message": "Work.",
    "to": "",
    "held": "",
    "rests": True,
  }
  asked = {
    "kind": "prompt",
    "id": "prompt2",
    "on": "prompt1",
    "shape": "str",
    "message": "three steps changed nothing",
    "to": OPERATOR,
    "held": "world",
  }
  stand = {"kind": "stand", "id": "stand1", "on": "chain1", "value": STANDS}
  data = {
    "taken": {"chain": 3, "prompt": 2, "stand": 1},
    "chains": [held("chain1", "", "root"), held("chain3", "chain1", "work")],
    "acts": [thread, asked, stand],
  }
  log, _ = life(sown(script={"chain3": ["close('on')"]}), checkpoint.seed(vars(engine), data))
  await settle()
  (rung,) = [x[1] for x in said(log, "rung") if x[2] == "prompt1"]
  assert (said(log, "reply"), engine.peek(rung).__class__) == ([], CancelledError)
  engine.close("Go on.", "prompt2")
  await until(lambda: engine.over("prompt1"))
  assert engine.peek("prompt1") == "on"
