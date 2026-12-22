"""grant, a ceiling on a chain."""

from asyncio import CancelledError

from conftest import (
  COST,
  Sand,
  chained,
  fresh,
  grant,
  granting,
  heads,
  paragraphs,
  prompted,
  ran,
  said,
  settle,
  world_says,
)
from furb import engine
from furb.engine import OPERATOR, Act, Refused
from furb_monty import _monty

GRANT = "#grant1\ngrant1_usd = 1.0\ngrant1: Act[None] = Act('grant1')"
"""The paragraph a grant of one dollar tells of its open."""


WORD = next(one["word"] for one in _monty.official() if one["name"] == "grant")
"""The word of the kit grant, which its rung runs on each chain at its birth."""


def crossed(log: list[tuple], root: str, act: str, message: str) -> list[str]:
  """What a fresh root that runs the kit runs up to the advance whose answer crossed a grant of one dollar:
  the paragraph of its open, as the told rung of the rung of the kit, the word of the kit, then the
  paragraphs of the open of the grant and of the prompt, and of the line that says what the answer is for, joined by
  blank lines."""
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  return [fresh(root), WORD, "\n\n".join([GRANT, prompted(act, "int", message), f"#{step} advance on {act}"])]


async def capped(*script: str, message: str = "count") -> tuple[Sand, list[tuple], str, Act[None], Act[int]]:
  """A life whose root holds a grant of one dollar and prompts its model, which answers with the words of the script
  at the cost COST, once the loop gave the first answer room to cross the grant: the World, what was said, the root,
  the grant and the prompt."""
  sand, log, root = granting(*script, cost=COST)
  ceiling = grant(usd=1.0, on=root)
  act = engine.prompt(int, message, on=root)
  await settle()
  return sand, log, root, ceiling, act


async def test_a_ceiling_on_a_chain_in_dollars_in_the_share_of_the_window_or_both() -> None:
  """A ceiling on a chain, in dollars, in the share of the window that one answer fills, or both: it holds the ledger of the chain from the moment it is made, the dollars of the answers since then and the share of the window the last one filled, and it tells the dollars of that ledger at each answer of a model, since the advance binds the share before the next reply, so no turn a reply has sent grows a line after it."""
  sand, log, root = granting(cost=COST)
  grant(usd=10.0, on=root)
  sand.script[root] = ["a = 1\ndebug(t'{a}')", "b = 2\ndebug(t'{b}')", "close(a + b)"]
  assert await engine.prompt(int, "count", on=root) == 3
  await settle()
  assert len(said(log, "reply")) == 3
  final = engine.turns(on=root)
  assert [one for one in paragraphs(final) if one.startswith("#grant1 ledger")] == [
    "#grant1 ledger\ngrant1_spent = 1.5",
    "#grant1 ledger\ngrant1_spent = 3.0",
    "#grant1 ledger\ngrant1_spent = 4.5",
  ]
  assert [final[: len(turns)] == turns for turns in sand.turns.values()] == [True, True, True]


async def test_grant_on_a_chain_puts_a_ceiling_on_it_dollars_a_share_of_the_window_or_both() -> None:
  """grant on a chain puts a ceiling on it: dollars, a share of the window, or both."""
  sand, log, root = granting(cost=COST)
  two, three = engine.chain("two"), engine.chain("three")
  await settle()
  grant(usd=1.0, on=root)
  grant(share=0.1, on=two)
  grant(usd=1.0, share=0.1, on=three)
  await settle()
  made = said(log, "grant")
  assert [(one[3], one[4], one[5]) for one in made] == [(root, 1.0, None), (two, None, 0.1), (three, 1.0, 0.1)]
  for who in (root, two, three):
    sand.script[who] = ["close(1)"]
    engine.prompt(int, "spend", on=who)
  await settle()
  assert sorted((one[1], one[2]) for one in said(log, "pause")) == [(one[3], one[1]) for one in made]


async def test_the_engine_enters_a_pause_on_the_chain_when_a_response_carries_the_ledger_to_its_ceiling() -> None:
  """The engine enters a pause on the chain when a response carries the ledger to its ceiling, whose cause is ceiling."""
  _, log, root, ceiling, act = await capped("a = 1", "close(2)")
  assert engine.peek(act, ...) is ...
  assert [one[1:] for one in said(log, "pause")] == [(root, ceiling, "ceiling")]


async def test_the_word_of_the_response_that_crossed_the_ceiling_runs() -> None:
  """The word of the response that crossed the ceiling runs."""
  _, log, root, _, act = await capped("a = 1", "close(2)")
  assert ran(log) == [*crossed(log, root, act, "count"), "a = 1"] and engine.module(root)["a"] == 1
  assert engine.peek(act, ...) is ...


async def test_no_reply_follows_the_response_that_carried_the_ledger_to_the_ceiling_until_a_wake() -> None:
  """No reply follows the response that carried the ledger to the ceiling, until a wake."""
  _, log, root, _, act = await capped("a = 1", "close(2)")
  assert len(said(log, "reply")) == 1 and engine.peek(act, ...) is ...
  engine.wake(root)
  await settle()
  assert len(said(log, "reply")) == 2


async def test_the_model_continues_after_a_later_grant_and_a_wake() -> None:
  """The model continues after a later grant and a wake."""
  _, _, root, _, act = await capped("a = 1", "close(2)")
  assert engine.peek(act, ...) is ...
  grant(usd=4.0, on=root)
  engine.wake(root)
  await settle()
  assert (await act) == 2


async def test_an_answer_that_carries_the_ledger_past_the_ceiling_pauses_the_chain() -> None:
  """An answer that carries the ledger past the ceiling pauses the chain, so the word that answer brought runs and what it gave waits, and no rung of the chain asks until the wake."""
  _, log, root, _, act = await capped("close(5)", message="spend")
  assert ran(log) == [*crossed(log, root, act, "spend"), "close(5)"] and engine.peek(act, ...) is ...
  assert len(said(log, "reply")) == 1
  engine.wake(root)
  await settle()
  assert (await act) == 5


async def test_lifting_a_ceiling_wakes_nothing() -> None:
  """Lifting a ceiling wakes nothing: the pause stands until a wake, ceiling or no ceiling."""
  _, _, root, ceiling, act = await capped("close(5)", message="spend")
  assert engine.peek(act, ...) is ...
  engine.cancel(ceiling)
  await settle()
  assert isinstance(engine.peek(ceiling), CancelledError) and engine.peek(act, ...) is ...
  engine.wake(root)
  await settle()
  assert (await act) == 5


async def test_it_stands_until_it_is_lifted_as_the_chain_it_is_on_does() -> None:
  """It stands until it is lifted, as the chain it is on does, so what it comes to is what lifted it: nothing for a later grant that closes it, and a CancelledError for a cancel."""
  _, _, root = granting()
  one = grant(usd=1.0, on=root)
  await settle()
  assert engine.peek(one, ...) is ...
  two = grant(share=0.5, on=root)
  await settle()
  assert (await one) is None and engine.peek(two, ...) is ...
  engine.cancel(two)
  await settle()
  assert isinstance(engine.peek(two), CancelledError)


async def test_a_grant_of_nothing_of_a_ceiling_under_zero_or_of_a_share_past_one_is_no_ceiling() -> None:
  """A grant of nothing, of a ceiling under zero, or of a share past one is no ceiling: it is done with the refusal, which whoever made it takes by awaiting it, and it tells nothing, since it never stood; a prompt to no actor of the roster is closed the same way after it has told its open."""
  _, log, root = granting()
  none = grant(on=root)
  below = grant(usd=-1.0, on=root)
  beyond = grant(share=1.5, on=root)
  await settle()
  got = [engine.peek(act) for act in (none, below, beyond)]
  assert [type(one) for one in got] == [Refused, Refused, Refused]
  assert [str(one) for one in got] == ["None/None no ceiling", "-1.0/None no ceiling", "None/1.5 no ceiling"]
  assert heads(engine.turns(on=root)) == [f"#{root}", "rung(read('skills://grant', HIDDEN))"]
  ghost = engine.prompt(int, "hi", to="ghost", on=root)
  await settle()
  assert isinstance(engine.peek(ghost), Refused) and [a[4] for a in said(log, "reply")] == ["ghost"]
  (step,) = [a[1] for a in said(log, "rung") if a[2] == ghost]
  shown = ["rung(read('skills://grant', HIDDEN))", prompted(ghost, "int", "hi"), f"#{step} advance on {ghost}"]
  assert paragraphs(engine.turns(on=root))[1:] == [*shown, f"#{step} raised\n{step}_raised = {engine.peek(ghost)!r}"]


async def test_a_later_grant_that_stands_closes_every_grant_of_the_chain_before_it_that_stands() -> None:
  """A later grant that stands closes every grant of the chain before it that stands, and none that is over, so the ledger counts from the new one alone; one that is no ceiling closes nothing, and the ceiling that stands stands on."""
  sand, log, root = granting(cost=COST)
  ceiling = grant(usd=2.0, on=root)
  sand.script[root] = ["a = 1\ndebug(t'{a}')", "b = 2\ndebug(t'{b}')", "close(a + b)"]
  act = engine.prompt(int, "count", on=root)
  await settle()
  assert engine.peek(act, ...) is ...
  top = grant(usd=4.0, on=root)
  await settle()
  assert (await ceiling) is None and engine.peek(top, ...) is ...
  none = grant(usd=-1.0, on=root)
  await settle()
  assert isinstance(engine.peek(none), Refused) and engine.peek(top, ...) is ...
  engine.wake(root)
  assert await act == 3
  await settle()
  assert len(said(log, "reply")) == 3
  assert [one for one in paragraphs(engine.turns(on=root)) if " ledger" in one.split("\n")[0]] == [
    f"#{ceiling} ledger\n{ceiling}_spent = 1.5",
    f"#{ceiling} ledger\n{ceiling}_spent = 3.0",
    f"#{top} ledger\n{top}_spent = 1.5",
  ]
  assert [
    one
    for one in paragraphs(engine.turns(on=root))
    if one.split(" ")[0].split("\n")[0] in (f"#{ceiling}", f"#{top}", f"#{none}") and " ledger" not in one
  ] == [
    f"#{ceiling}\n{ceiling}_usd = 2.0\n{ceiling}: Act[None] = Act({ceiling!r})",
    f"#{top}\n{top}_usd = 4.0\n{top}: Act[None] = Act({top!r})",
  ]


async def test_a_cancel_of_it_lifts_the_ceiling_since_it_is_an_act_like_any_other() -> None:
  """A cancel of it lifts the ceiling, since it is an act like any other."""
  sand, log, root = granting(cost=COST)
  ceiling = grant(usd=1.0, on=root)
  await settle()
  engine.cancel(ceiling)
  await settle()
  assert isinstance(engine.peek(ceiling), CancelledError)
  sand.script[root] = ["a = 1\ndebug(t'go')", "close(2)"]
  assert await engine.prompt(int, "count", on=root) == 2
  await settle()
  assert said(log, "pause") == []


async def test_a_reply_that_a_cancel_ended_fills_no_share_of_the_window() -> None:
  """A reply that a cancel ended fills no share of the window, so an answer that its model gives after the cancel counts its dollars alone."""
  _, log, root = granting(cost=COST)
  engine.prompt(int, "count", on=root)
  await settle()
  reply = said(log, "reply")[0][1]
  ceiling = grant(usd=2.0, share=0.5, on=root)
  await settle()
  engine.cancel(reply)
  await settle()
  world_says("done", reply, ("assistant", "close(1)", COST, []))
  await settle()
  assert isinstance(engine.peek(reply), CancelledError) and engine.peek(ceiling, ...) is ...
  assert [a[3] for a in said(log, "tell") if a[1] == ceiling][-1][0] == "#grant1 ledger\ngrant1_spent = 1.5"
  assert said(log, "pause") == []


async def test_a_grant_is_any_callers_on_any_chain() -> None:
  """A grant is any caller's, on any chain."""
  sand, log, root = granting()
  two = await chained("two")
  mine = grant(usd=1.0, on=two)
  await settle()
  sand.script[root] = [f"theirs = grant(usd=2.0, on={two!r})\nclose(1)"]
  assert await engine.prompt(int, "grant", on=root) == 1
  await settle()
  step = said(log, "reply")[0][2]
  assert [(one[3], one[2]) for one in said(log, "grant")] == [(two, OPERATOR), (two, step)]
  assert (await mine) is None


async def test_a_grant_finds_the_grants_of_its_chain_among_the_acts_of_the_life() -> None:
  """A grant finds the grants of its chain among the acts of the life, so a grant on a chain with a source closes no grant of its origin."""
  _, _, root = granting()
  first = grant(usd=5.0, on=root)
  await settle()
  twin = await chained("twin", root, 300)
  theirs = grant(usd=9.0, on=twin)
  await settle()
  assert engine.peek(first, ...) is ... and engine.peek(theirs, ...) is ...
  mine = grant(usd=7.0, on=root)
  await settle()
  assert engine.peek(first) is None and engine.peek(theirs, ...) is ... and engine.peek(mine, ...) is ...
