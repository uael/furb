"""headed, the paragraph of an act."""

import pytest

from conftest import born, paragraphs, prompted, said
from furb import engine
from furb.engine import LARGEST, OPERATOR


async def test_the_paragraph_of_an_act() -> None:
  """The paragraph of an act: its header, # and the id with no space between, then what happened, and under it the binding of each word, in order."""
  _, _, root = born()
  step = engine.rung("k = 1", on=root)
  await step
  assert engine.headed(step, "raised") == f"#{step} raised"
  assert engine.headed(step) == f"#{step}"
  assert engine.headed(step, word="a\nb") == f"#{step}\n<s:{step}_word>\na\nb</s:{step}_word>"
  assert engine.headed(step, "ledger", spent=0.5, filled=None) == f"#{step} ledger\n{step}_spent = 0.5"
  assert engine.headed("stand2", actor="m/low") == "#stand2\nstand2_actor = 'm/low'"
  asking = engine.prompt(int, "count them\n\nall of them", on=root)
  quote = f"<s:{asking}_message>\ncount them\n\nall of them</s:{asking}_message>"
  assert engine.headed(asking, message="count them\n\nall of them") == f"#{asking}\n{quote}"
  got = paragraphs(engine.turns(on=root))
  assert got[2] == f"#{asking}\n{quote}\n{asking}: Act[int] = Act('{asking}')"
  engine.cancel(asking)


async def test_headed_binds_each_value_by_its_repr_with_no_check() -> None:
  """headed binds each value by its repr with no check, since every value that reaches it is a wire value, and the repr of a wire value is python."""
  _, _, root = born()
  word = (
    "class P:\n"
    "  def __repr__(self):\n"
    "    return '<p>'\n"
    "\n"
    "live = headed(acting(), 'closed', value=P())\n"
    "wire = headed(acting(), 'closed', value=[1, 'b', Refused('no')])"
  )
  step = engine.rung(word, on=root)
  await step
  assert [engine.module(root)[name] for name in ("live", "wire")] == [
    f"#{step} closed\n{step}_value = <p>",
    f"#{step} closed\n{step}_value = [1, 'b', Refused('no')]",
  ]


async def test_headed_shows_a_value_as_python_shows_it_less_the_path_of_the_module() -> None:
  """headed shows a value as python shows it, less the path of the module before the name of its class, since a chain binds a class by its name alone."""
  _, _, root = born()
  word = (
    "class Deep:\n"
    "  def __repr__(self):\n"
    "    return 'a.b.Deep()'\n"
    "\n"
    "deep = headed(acting(), 'closed', value=Deep())\n"
    "half = headed(acting(), 'closed', value=0.5)"
  )
  step = engine.rung(word, on=root)
  await step
  assert [engine.module(root)[name] for name in ("deep", "half")] == [
    f"#{step} closed\n{step}_value = Deep()",
    f"#{step} closed\n{step}_value = 0.5",
  ]


async def test_headed_binds_the_ends_of_a_value_that_shows_more_than_largest_8_characters() -> None:
  """headed binds of a value that shows more than LARGEST // 8 characters its first LARGEST // 16 and its last LARGEST // 16 around a line that says how many it shows, as ... (2100000 chars), in one quote, so a chain that is told a debug, a raise or a done of any length still asks its model, and the word that made the value, or peek of its act, gives it whole."""
  sand, log, root = born()
  most = LARGEST // 16
  edge = "z" * (LARGEST // 8)
  assert engine.headed("rung1", "debugged", debug=edge) == f"#rung1 debugged\nrung1_debug = '{edge}'"

  def ends(whole: str) -> str:
    return f"{whole[:most]}\n... ({len(whole)} chars)\n{whole[-most:]}"

  many = list(range(LARGEST // 8))
  assert engine.headed("prompt1", "done", value=many) == (
    f"#prompt1 done\n<s:prompt1_value>\n{ends(repr(many))}</s:prompt1_value>"
  )
  much = "\N{GRINNING FACE}" * LARGEST
  step = engine.rung("much = '\N{GRINNING FACE}' * LARGEST\ndebug(t'{much}')\nraise ValueError(much)", on=root)
  with pytest.raises(ValueError, match="\N{GRINNING FACE}"):
    await step
  told = [
    f"#{step} debugged\n<s:{step}_debug>\n{ends(much)}</s:{step}_debug>",
    f"#{step} raised\n<s:{step}_raised>\n{ends(repr(ValueError(much)))}</s:{step}_raised>",
  ]
  assert paragraphs(engine.turns(on=root))[-2:] == told
  sand.script[root] = [f"close([much, {step}_debug])"]
  assert await engine.prompt(list, "go on", on=root) == [much, ends(much)]
  assert said(log, "run")[-2][5].startswith(engine.unquoted("\n\n".join(told)))


async def test_headed_cuts_a_text_or_a_message_only_past_largest_characters() -> None:
  """headed cuts a text or a message only past LARGEST characters, to its first and its last LARGEST // 2, so what a read tells and what a prompt asks stay whole."""
  _, _, root = born()
  half = LARGEST // 2
  whole = "a" * half + "b" * half
  for word in ("text", "message"):
    name = f"read1_{word}"
    assert engine.headed("read1", **{word: whole}) == f"#read1\n{name} = '{whole}'"
    ends = f"c{whole[: half - 1]}\n... ({LARGEST + 1} chars)\n{whole[-half:]}"
    assert engine.headed("read1", **{word: "c" + whole}) == f"#read1\n<s:{name}>\n{ends}</s:{name}>"
  asking = engine.prompt(int, whole, to=OPERATOR, on=root)
  assert paragraphs(engine.turns(on=root))[-1] == prompted(asking, "int", whole)
