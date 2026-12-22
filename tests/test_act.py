"""act, the way to make a question."""

from collections.abc import Generator

import pytest

from conftest import (
  Kernel,
  Sand,
  born,
  chained,
  journaled,
  keeping,
  kernel,
  life,
  paragraphs,
  plain,
  relived,
  said,
  settle,
  sown,
  verbs,
  watched,
)
from furb import engine
from furb.engine import HIDDEN, OPERATOR, TIMEOUT, Act, Exit, Refused, Text, take


def noting(heard: list[object], how: str = "", *, takes: bool = True):  # noqa: ANN201
  """A life of the suite: it keeps the name it is given and every fact it hears, takes its act when it is told to,
  and says one fact by yielding it when it is given a way."""

  def lives(id: str) -> Generator[tuple | None, tuple]:
    heard.append(id)
    if takes:
      yield "started", id
    if how:
      yield "tell", id, [f"#{id} {how} by yield"]
    while True:
      if (a := (yield)) is not None:
        heard.append(a)

  return lives


def taking(kind: str) -> Generator[tuple | None, tuple]:
  """An ear of the outside that takes every act of one kind it is put, and hears every other fact."""
  while True:
    match a := (yield):
      case (str(one), about, *_) if one == kind and engine.get(about) == a:
        yield "started", about


def making(kind: str, then: str, on: str) -> Generator[tuple | None, tuple]:
  """An ear of the outside that makes an act of a second kind each time it is put an act of one kind, and takes none."""
  while True:
    match a := (yield):
      case (str(one), about, *_) if one == kind and engine.get(about) == a:
        engine.act(then, on, None)


async def test_the_way_to_make_a_question() -> None:
  """The way to make a question: it takes a name when it is made, it is put to the ears, its ear, when it has one, is brought to life under that name and given the name, and the name is given back, which is the act to whoever holds it."""
  _, log, root = born()
  await verbs(root, "note")
  heard: list[object] = []
  one = engine.act("note", root, noting(heard), "one")
  assert isinstance(one, Act) and one == "note1"
  assert said(log, "note") == [("note", one, OPERATOR, root, "one")]
  assert engine.get(one) == ("note", one, OPERATOR, root, "one")
  assert heard[0] == one
  two = engine.act("read", root, None, "a.txt")
  assert two == "read1" and engine.get(two) == ("read", two, OPERATOR, root, "a.txt")
  assert engine.peek(two) == Text("/w/a.txt", "one\ntwo\n")


async def test_an_act_is_put_to_every_ear_of_the_engine_the_acts_first() -> None:
  """An act is put to every ear of the engine that waits for it, the acts first, and a busy one hears it once it is done speaking, at its place among what was said."""
  _, _, root = born()
  await verbs(root, "note")
  heard: list[tuple] = []
  made: list[str] = []
  first: list[str] = []

  def asking() -> Generator[tuple | None, tuple]:
    while True:
      heard.append(a := (yield))
      if a[0] == "bash":
        first.append("asking")
      if a[0] == "tell" and not made:
        made.append(engine.act("read", root, None, "a.txt"))
        yield "tell", root, ["#chain1 asked"]

  def noted(id: str) -> Generator[tuple | None, tuple]:
    yield "started", id
    while True:
      if (a := (yield)) is not None and a[0] == "bash":
        first.append(id)

  engine.drive(asking(), "asking")
  engine.say("tell", root, ["#chain1 hello"])
  kinds = [(a[0], a[1]) for a in heard if a[0] != "keep"]
  assert kinds[:4] == [("tell", root), ("read", made[0]), ("done", made[0]), ("tell", root)]
  note = engine.act("note", root, noted)
  engine.bash("echo hi", on=root)
  assert [a[1] for a in heard if a[0] == "bash"] == ["bash1"]
  assert first == [note, "asking"]


async def test_its_own_ear_is_born_after_the_ears_of_the_engine_heard_it() -> None:
  """Its own ear is born after the ears of the engine heard it, so the acts that ear makes stand after it."""
  _, _, root = born("close(1)")
  heard: list[tuple] = []
  engine.drive(keeping(heard), "keeper")
  asked = engine.prompt(int, "one", on=root)
  assert await asked == 1
  assert [(a[0], a[1]) for a in heard if engine.get(a[1]) == a][:2] == [("prompt", asked), ("rung", "rung1")]


async def test_an_ear_of_the_outside_that_is_busy_when_its_turn_comes_and_waits_for_the_act_hears_it_once_it_is_done_speaking() -> (
  None
):
  """An ear of the outside that is busy when its turn comes and waits for the act hears it once it is done speaking, and the act is refused only when no ear of the outside took it by then."""
  sand = Sand()
  log: list[tuple] = []
  made: list[str] = []

  def taker() -> Kernel:
    while True:
      match a := (yield {"note", "tell"}):
        case ("tell", _, _, ["#chain1 hello"]) if not made:
          made.append(engine.act("note", root, None, "one"))
        case ("note", about, *_) if engine.get(about) == a:
          yield "started", about

  root = engine.boot(journaled(), **kernel(), probe=watched(log), taker=taker(), world=sand.hears())
  engine.say("tell", root, ["#chain1 hello"])
  await settle()
  (one,) = made
  assert engine.peek(one, ...) is ...
  assert [(a[1], a[2]) for a in said(log, "started") if a[1] == one] == [(one, "taker")]


async def test_an_ear_of_the_outside_that_is_not_busy_hears_each_fact_of_the_log_before_the_act_first() -> None:
  """An ear of the outside that is not busy hears each fact of the log before the act that it did not hear yet, and each act before it whose turn did not come to that ear yet, in the order of the log, before its turn comes, so each ear of the outside hears the facts and the acts in the order of the record."""
  sand, log, root = born("c = chain('c')\nb = bash('echo hi')\nclose('ok')")
  engine.prompt(str, "go", on=root)
  await settle(200)
  # The probe hears after the Kernel, which takes each run and runs its word before the probe hears the run.
  places = {repr(a): at for at, a in enumerate(log)}
  kept = [places[repr(x)] for (x, *_) in sand.record if repr(x) in places]
  assert len(kept) > 15
  assert kept == sorted(kept)
  after: list[tuple] = []
  root = engine.boot(
    journaled(), **kernel(), maker=making("note", "seen", root), after=keeping(after), taker=taking("seen")
  )
  await verbs(root, "note", "seen")
  note = engine.act("note", root, None)
  assert [a[1] for a in after if a[0] in ("note", "seen")] == [note, "seen1"]


async def test_it_is_then_put_to_the_ears_of_the_outside_in_turn_until_one_takes_it() -> None:
  """It is then put to the ears of the outside in turn, until one takes it, and no ear of the outside after that one hears it, a chain apart, which every ear of the outside hears at its birth after its own ear took it, so an ear of the outside plays on a chain before the call that made it returns."""
  sand = Sand()
  log: list[tuple] = []
  after: list[tuple] = []
  root = engine.boot(
    journaled(), **kernel(), probe=watched(log), taker=taking("note"), after=keeping(after), world=sand.hears()
  )
  await verbs(root, "note", "seen")
  one = engine.act("note", root, noting([], takes=False))
  assert engine.peek(one, ...) is ... and [a for a in after if a[0] == "note"] == []
  two = engine.act("seen", root, None)
  assert [a for a in after if a[0] == "seen"] == [engine.get(two)]
  made = engine.chain("w")
  assert ("started", made, made) in log and [a for a in after if a[1] == made][:1] == [engine.get(made)]


async def test_to_take_an_act_is_to_say_a_started_or_a_done_about_it() -> None:
  """To take an act is to say a started or a done about it: a done settles it now, and a started says that its done comes later."""
  _, log, root = born(files={"/w/a.txt": "one\n"}, auto=False)
  read = engine.act("read", root, None, "a.txt")
  assert said(log, "done")[-1] == ("done", read, "world", Text("/w/a.txt", "one\n")) and engine.peek(read) == Text(
    "/w/a.txt", "one\n"
  )
  command = engine.bash("slow", on=root)
  assert said(log, "started")[-1] == ("started", command, "world") and engine.peek(command, ...) is ...


async def test_an_act_that_no_ear_takes_is_refused() -> None:
  """An act that no ear takes and that the record does not hold is refused: the life says it done with a refusal that names its kind."""
  _, log, root = born()
  await verbs(root, "note", "nothing")
  one = engine.act("note", root, noting([], takes=False))
  got = engine.peek(one)
  assert isinstance(got, Refused) and str(got) == "nothing takes note"
  assert said(log, "done")[-1] == ("done", one, "", got)
  with pytest.raises(Refused, match="nothing takes nothing"):
    engine.ask("nothing", root)
  sand, _, root = born()
  await engine.rung("nope = act('nope', '', None)", on=root)
  engine.read("a.txt", on=root)
  again, _ = await relived(Sand(), plain(sand.record))
  (answered,) = [a for a in again if a[:2] == ("done", "nope1")]
  assert answered[2] == "" and str(answered[3]) == "nothing takes nope"


async def test_an_act_said_it_is_begun_and_what_the_call_gives_is_its_name() -> None:
  """An act said: it is begun, and what the call gives is its name, which is awaited for what the act comes to."""
  _, _, root = born()
  one = engine.bash("echo hi", on=root)
  assert isinstance(one, Act) and engine.peek(one) is None
  assert paragraphs(engine.turns(on=root))[-1] == "#bash1\nbash1_command = 'echo hi'\nbash1: Act[Exit] = Act('bash1')"
  assert (await one).code == 0


async def test_an_act_said_twice_under_one_name_is_one_act() -> None:
  """An act said twice under one name is one act, and the second saying brings no second ear and gives the name back."""
  sand, log, root = born()
  first = engine.rung("close(bash('echo hi'))", on=root)
  again = engine.rung("given = bash('echo hi')", retells=first, on=root)
  assert (await first) == "bash1" and (await again) is None
  assert engine.module(root)["given"] == "bash1"
  assert len(said(log, "bash")) == 1
  assert [a[1] for a in sand.calls if a[0] == "bash"] == ["bash1"]


async def test_two_acts_that_say_the_same_words_under_one_name_are_one_act() -> None:
  """Two acts that say the same words under one name are one act."""
  sand, _, root = born()
  first = engine.rung("close(bash('echo hi'))", on=root)
  again = engine.rung("close(bash('echo hi'))", retells=first, on=root)
  one = await first
  assert isinstance(one, str)
  assert (await again) is None
  assert engine.get(one) == ("bash", one, first, root, "echo hi", "", TIMEOUT, None)
  await settle()
  got = engine.peek(one)
  assert got == engine.peek(one) and isinstance(got, Exit) and got.code == 0
  assert [e[0][1] for e in sand.record if e[0][0] == "bash"] == [one]


async def test_the_engine_refuses_an_act_said_from_outside_a_run_that_names_no_chain() -> None:
  """The engine refuses an act said from outside a run that names no chain, a chain apart."""
  _, log, _ = born()
  heard: list[object] = []
  with pytest.raises(Refused, match="no chain"):
    engine.act("note", "", noting(heard))
  with pytest.raises(Refused, match="no chain"):
    engine.chain("orphan", on="chain99")
  assert said(log, "note") == [] and heard == []
  assert engine.chain("two") == "chain2"


async def test_the_chain_an_act_is_on_is_the_chain_named_to_the_call() -> None:
  """The chain an act is on is the chain named to the call, or the scope of the one that made it when the call names none."""
  sand, _, root = born()
  two = engine.chain("two")
  await verbs(two, "note")
  heard: list[object] = []
  named = engine.act("note", two, noting(heard), "one")
  assert engine.get(named)[3] == two
  sand.script[root] = ["x = bash('echo hi')\nawait x\nclose(x)"]
  unsaid = await engine.prompt(str, "start one", on=root)
  assert engine.get(unsaid)[3] == root


async def test_the_ear_of_an_act_is_given_the_name_of_the_act_and_hears_every_fact_said_after_its_birth() -> None:
  """The ear of an act is given the name of the act and hears every fact said after its birth that it waits for, and it speaks by yielding a saying."""
  _, log, root = born()
  await verbs(root, "note")
  heard: list[object] = []
  one = engine.act("note", root, noting(heard, "spoke"), "one")
  engine.bash("echo hi", on=root)
  await settle()
  after = log[log.index(engine.get(one)) + 1 :]
  assert heard[0] == one and sorted(heard[1:], key=repr) == sorted(after, key=repr)
  assert engine.get(one) not in heard
  assert paragraphs(engine.turns(on=root))[2:] == [
    "#note1 spoke by yield",
    "#bash1\nbash1_command = 'echo hi'\nbash1: Act[Exit] = Act('bash1')",
    "#bash1 exited 0\nbash1_stdout = 'ran echo hi'",
  ]


async def test_an_act_carries_the_words_of_its_kind() -> None:
  """An act carries the words of its kind, which are the arguments the verb was given, in the order of the verb, so a show is one of them, and a filter is none, since a chain carries the ids of the acts that its filter kept."""
  sand, _, root = born()
  one = engine.bash("echo hi", "go", 5.0, None, HIDDEN, HIDDEN, on=root)
  assert engine.get(one) == ("bash", one, OPERATOR, root, "echo hi", "go", 5.0, None, HIDDEN, HIDDEN)
  under = [x[1] for x in engine.transcript(root) if engine.question(x) and engine.under(x[1], root)]
  two = engine.chain("two", source=root, filter=take(root))
  assert engine.get(two) == ("chain", two, OPERATOR, "", "two", root, under)
  sand.files["/w/a.txt"] = "one\n"
  sand.script[root] = ["write(read('a.txt').replace('one', 'uno'))\nclose(1)"]
  assert await engine.prompt(int, "edit", on=root) == 1
  (edit,) = said(sand.calls, "write")
  assert edit[4] == Text("/w/a.txt", "uno\n") and edit[4].before is None
  await relived(Sand(files={"/w/a.txt": "one\n"}), plain(sand.record))
  assert engine.peek(edit[1]) == Text("/w/a.txt", "uno\n")


async def test_at_a_replay_an_act_that_an_ear_of_the_outside_makes_takes_the_act_that_the_record_holds() -> None:
  """At a replay, an act that an ear of the outside makes takes the act of that ear and that kind that the record holds next, which the journal makes with the words of the record at its place, and an act that the record does not hold next makes nothing and gives an empty name, so a change of the rule of such an ear never makes a record drift."""

  def ringing(gave: list[str], *words: str) -> Generator[set[str], tuple]:
    a = yield {"chain"}
    while True:
      if a[0] == "chain" and engine.question(a) and a[1] != engine.ROOT:
        gave += [str(engine.rung(word, on=a[1])) for word in words]
      a = yield {"chain"}

  sand, gave = sown(), []
  life(sand, (), kit=ringing(gave, "x = 1"))
  first = await chained("first")
  record = plain(sand.record)
  for later, expected in ((("x = 2", "y = 2"), ["rung1", ""]), ((), [])):
    gave = []
    life(Sand(), record, kit=ringing(gave, *later))
    await settle()
    assert gave == expected
    assert [a[4] for a in engine.transcript(first) if a[0] == "rung"] == ["x = 1"]
    assert (engine.module(first).get("x"), engine.module(first).get("y")) == (1, None)
  then = await chained("then")
  assert (engine.module(then).get("x"), engine.module(then).get("y")) == (None, None)
  life(Sand(), record, kit=ringing([], "x = 2", "y = 2"))
  await settle()
  then = await chained("then")
  assert (engine.module(then).get("x"), engine.module(then).get("y")) == (2, 2)
