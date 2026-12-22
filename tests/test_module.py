"""module, the globals of a chain."""

from conftest import born, settle
from furb import engine
from furb.engine import OPERATOR, Text


async def test_module_gives_the_globals_of_a_chain() -> None:
  """module gives the globals of a chain: the dict that the last module of its transcript carries, in which every rung of the chain runs."""
  _, _, root = born()
  await engine.rung("k = 1", on=root)
  last = [a for a in engine.transcript(root) if a[0] == "module"][-1]
  held = engine.module(root)
  assert held == last[3] and held["k"] == 1 and held["__name__"] == root
  stand = engine.stand(on=root)
  assert engine.module(stand)["k"] == 1


async def test_a_chain_that_holds_no_module_gives_an_empty_dict() -> None:
  """A chain that holds no module gives an empty dict."""
  born()
  assert engine.module("chain9") == {}


async def test_the_module_of_a_rung_of_a_text_is_the_module_of_the_skills_of_its_chain() -> None:
  """The module of a rung of a text, and of a rung that retells one, is the module of the kits of its chain, a dict that the module of the chain holds under __kits__ and makes at its first use as a copy of the names of the engine, so what a word of the chain binds never reaches it."""
  _, _, root = born()
  await engine.rung('read = "x"\nk = 1', on=root)
  kit = await engine.rung(Text("kit.py", "j = 2"), on=root)
  assert kit is None
  (made,) = [a[1] for a in engine.transcript(root, "rung") if a[4] == Text("kit.py", "j = 2")]
  held = engine.module(made)
  assert (held["j"], callable(held["read"]), "k" in held) == (2, True, False)
  assert engine.module(root)["read"] == "x" and engine.module(root)["__kits__"]["j"] == 2


async def test_a_replay_of_a_chain_and_the_chain_that_a_jump_makes_keep_the_module_of_the_kits_of_the_chain() -> None:
  """A replay of a chain and the chain that a jump makes keep the module of the kits of the chain, so an ear that a word of a kit made reads each name that a later word of a kit binds, as a reload of the kit binds it."""
  _, _, root = born()
  await engine.rung(
    Text(
      "kit.py",
      'def said():\n  return 1\n\n\ndef heard(on=""):\n  def ear(id):\n    yield "started", id\n    while True:\n      match (yield {id, "clock"}):\n        case ("done", about, *_) if question(("clock", about)):\n          yield told(id, f"said {said()}")\n\n  return act("heard", on, controlled(ear))\n',
    ),
    on=root,
  )
  await engine.rung("heard()", on=root)
  asked = engine.prompt(int, "edit", to=OPERATOR, on=root)
  engine.write(Text(asked, "k = 1"), on=root)
  await settle()
  engine.write(Text(asked, ""), on=root)
  await settle()
  await engine.rung(Text("kit.py", "def said():\n  return 2"), on=root)
  await engine.rung("clock()", on=root)
  await engine.jump(on=root)
  await engine.rung(Text("kit.py", "def said():\n  return 3"), on=root)
  await engine.rung("clock()", on=root)
  told = []
  for x in engine.transcript(engine.scope(root)):
    match x:
      case ("tell", _, _, [str() as head, *_]) if head.startswith("#heard"):
        told.append(head)
  assert told == ["#heard1 said 2", "#heard1 said 3"]
