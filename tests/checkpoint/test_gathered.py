"""gathered, the data of a checkpoint of a life."""

import builtins

import pytest

from conftest import (
  HELD,
  HELD_FILES,
  STANDS,
  born,
  definitions,
  life,
  paragraphs,
  said,
  settle,
  sown,
  until,
  world_says,
)
from furb import checkpoint, engine
from furb.engine import LARGEST, OPERATOR, Refused, Text

WORD = """def f():
  return 1
k = [1, 'x', {2: (3,)}]
gone = iter([1])
loop = []
loop.append(loop)
shell = bash('echo one')
asked = prompt(str, 'Which?', to=OPERATOR)
later = wait(600, asked)"""
"""A word of the root that binds a definition, a plain value, a value that is not plain, a value that holds itself, a
command, an open prompt and a wait that is not over."""


async def gather() -> tuple[str, dict]:
  """A life whose root ran the word and runs a word that awaits a wait, and the data that gathered gives of it, with a
  floor of nine waits."""
  _, _, root = born()
  await engine.rung(WORD, on=root)
  await engine.rung("await shell", on=root)
  engine.rung("await wait(600, asked)", on=root)
  await settle()
  return root, checkpoint.gathered(vars(engine), lambda word: word, {"wait": 9})


def value(root: str, name: str) -> str:
  """The value of a name of the module of a chain."""
  return str(engine.module(root)[name])


async def test_gathered_gives_the_data_of_a_checkpoint_of_the_life_at_its_tip_which_seed_reads_as_plain_data_that_each_build_of_the_major_reads_taken_chains_acts_and_jumped() -> (
  None
):
  """gathered gives the data of a checkpoint of the life at its tip, which seed reads, as plain data that each build of the major reads: taken, chains, acts and jumped."""
  _, data = await gather()
  assert [*data] == ["taken", "chains", "acts", "jumped"]
  assert [*checkpoint.seed(vars(engine), data)[0][0]] == ["chain", "chain1", OPERATOR, "", "root", ""]


async def test_taken_gives_the_highest_number_of_each_kind_that_an_act_of_a_chain_took_and_at_least_the_number_that_floor_gives_since_a_later_life_makes_no_act_again_that_an_ear_of_the_outside_made() -> (
  None
):
  """taken gives the highest number of each kind that an act of a chain took, and at least the number that floor gives, since a later life makes no act again that an ear of the outside made."""
  root, data = await gather()
  assert data["taken"]["bash"] == int(value(root, "shell").removeprefix("bash"))
  assert data["taken"]["wait"] == max(9, int(value(root, "later").removeprefix("wait")) + 1)
  assert data["taken"]["chain"] == 1
  await engine.rung("act('v2_search', '', None)\nact('search2', '', None)", on=root)
  taken = checkpoint.gathered(vars(engine), definitions, {})["taken"]
  assert (taken["v2_search"], taken["search2"]) == (1, 1)


async def test_chains_holds_each_chain_of_the_life_a_chain_at_rest_among_them_each_with_its_parent_its_label_its_source_whether_it_is_paused_its_turns_but_the_facts_made_what_define_gives_of_each_word_that_ran_on_it_as_one_string_for_each_word_that_defines_a_name_in_order_the_text_that_binds_each_plain_value_of_its_module_again_the_names_of_the_other_values_and_the_acts_that_it_cut_each_word_that_ran_on_it_among_them() -> (
  None
):
  """chains holds each chain of the life, a chain at rest among them, each with its parent, its label, its source, whether it is paused, its turns but the facts made, what define gives of each word of the definitions of its last fact carried, then of each word that ran on it, as one string for each word that defines a name, in order, the text that binds each plain value of its module again, the names of the other values, the acts that it cut, each word that ran on it among them, and each life word of the standing, or of a kit that the life enabled, whose rung, alone or after the word of its kit, stands in the lineage of an act whose ear still hears on it at the tip, an open act or a done act with a lasting ear, as lives."""
  root, _ = await gather()
  # A verb with no words makes an act that makes an open prompt, as name_session makes the prompt of its chain.
  await engine.rung("with site.set(act('named', ROOT, None)):\n  named = prompt(str, 'Name?', to=OPERATOR)", on=root)
  await settle()
  world_says("made", root, "an engine", 9, "1.0", "0.4.2", "its text", "the text of its Kernel")
  await engine.rung("def g():\n  return 2", on=root)
  await settle()
  assert [x["definitions"] for x in checkpoint.gathered(vars(engine), definitions, {})["chains"]] == [
    ["def f():\n  return 1", "def g():\n  return 2"]
  ]
  [one] = checkpoint.gathered(vars(engine), lambda word: word, {"wait": 9})["chains"]
  assert one["lives"] == []
  assert (one["id"], one["on"], one["label"], one["source"], one["paused"]) == (root, "", "root", "", False)
  assert WORD in one["definitions"]
  assert one["values"]["k"] == "[1, 'x', {2: (3,)}]"
  assert one["values"]["shell"] == f"Act({value(root, 'shell')!r})"
  assert "gone" in one["lost"] and "loop" in one["lost"]
  [run] = [x[1] for x in engine.transcript(root, "run") if not engine.over(x[1]) and x[5] == "await wait(600, asked)"]
  assert one["cut"] == [run, value(root, "later")] and "again" not in one
  assert {"bash", "prompt", "tell"} <= {x[0] for x in one["turns"]} and "made" not in {x[0] for x in one["turns"]}
  rest = engine.chain("rest", source=root)
  await engine.rung("small = 1", on=rest)
  await settle()
  was = paragraphs(engine.turns(on=rest))
  data = checkpoint.gathered(vars(engine), lambda word: word, {})
  assert rest in [x["id"] for x in data["chains"]]
  life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  now = paragraphs(engine.turns(on=rest))
  assert now[: len(was) - 1] == was[:-1] and now[len(was) - 1].startswith(was[-1]), (was, now)
  again = checkpoint.gathered(vars(engine), lambda word: word, {})
  assert [x["definitions"] for x in again["chains"]] == [x["definitions"] for x in data["chains"]]
  # The act of the setup ends, and a rung runs the life word after a word of its kit, as the ear of the
  # kits plays both on a chain that lacks the kit.
  born(stands=[*STANDS, "/w/DOCTRINE.md", HELD], files=HELD_FILES)
  await settle()
  [setup] = [a[1] for a in engine.transcript("chain1") if a[0] == "held"]
  engine.cancel(setup)
  await engine.rung("def two():\n  return 2\n\nheld()", on="chain1")
  assert [x["lives"] for x in checkpoint.gathered(vars(engine), lambda word: word, {})["chains"]] == [["held()"]]
  # A kit that a word loaded stands in no standing: its fact enable alone gives its life word.
  _, _, root = born()
  world_says("enable", root, "held", HELD_FILES["/w/held.py"], "held()")
  await engine.rung(HELD_FILES["/w/held.py"], on=root)
  await engine.rung("held()", on=root)
  assert [x["lives"] for x in checkpoint.gathered(vars(engine), lambda word: word, {})["chains"]] == [["held()"]]


async def test_acts_holds_the_last_stand_the_last_clock_each_prompt_and_each_command_of_a_chain_in_chains_and_each_act_of_a_verb_that_a_value_names_so_a_later_life_holds_each_thread_of_a_chain_a_closed_one_too() -> (
  None
):
  """acts holds the last stand, the last clock, each prompt and each command of a chain in chains, the last cd of a chain in chains after its setup that gave a folder, the last read or write of each path on a chain in chains after its setup that gave a text, the last load of each skill on a chain in chains that told its text, and each act of a verb that a value names: an act that is over with its value, an open prompt with its shape, its message, its actor and the ear that started it, and another act as cut, with a refusal that says why, so a later life holds each thread of a chain, a closed one too, and a prompt on it goes on, and the text that each chain holds at each path, which catchup and memory compare with the file."""
  root, _ = await gather()
  thread = engine.prompt(str, "Done?", to=OPERATOR, on=root)
  engine.close("yes", thread)
  await engine.rung('read("/w/a.txt", HIDDEN)\nread("/w/a.txt", span(1, 1))', on=root)
  await engine.rung('cd("/x")\ncd("sub")', on=root)
  await engine.rung(
    "def skill(name, on=''):\n  def ear(id):\n    yield 'started', id\n    yield from idle(id)\n  return act('skill', on, controlled(ear), name)",
    on=root,
  )
  # Two loads of one skill told a text, and a third told none.
  for told in ("_text = 'one'", "_text = 'two'", "_same_as = 'skill2'"):
    load = str(await engine.rung("close(str(skill('brew')))", on=root))
    world_says("tell", load, [f"#{load} done\n{load}{told}"])
    world_says("done", load, Text("brew", "two"))
  await settle()
  data = checkpoint.gathered(vars(engine), lambda word: word, {"wait": 9})
  acts = {x["id"]: x for x in data["acts"]}
  assert [(x["id"], x["words"], x["value"]) for x in data["acts"] if x["kind"] == "skill"] == [
    ("skill2", ("brew",), Text("brew", "two"))
  ]
  by = lambda name: engine.get(name)[2]  # noqa: E731
  last = [a[1] for a in engine.transcript(root) if a[0] == "read"][-1]
  assert [x for x in data["acts"] if x["kind"] == "read"] == [
    {"kind": "read", "id": last, "on": root, "by": by(last), "words": engine.get(last)[4:], "value": engine.peek(last)}
  ]
  went = [a[1] for a in engine.transcript(root) if a[0] == "cd"][-1]
  assert [x["id"] for x in data["acts"] if x["kind"] == "cd"] == [went]
  assert acts[thread] == {
    "kind": "prompt",
    "id": thread,
    "on": root,
    "by": by(thread),
    "words": engine.get(thread)[4:],
    "value": "yes",
  }
  shell, asked, later = (value(root, name) for name in ("shell", "asked", "later"))
  assert acts[shell] == {
    "kind": "bash",
    "id": shell,
    "on": root,
    "by": by(shell),
    "words": engine.get(shell)[4:],
    "value": engine.peek(shell),
  }
  held = acts[asked]
  assert (held["kind"], held["shape"], held["message"], held["to"]) == ("prompt", "str", "Which?", OPERATOR)
  cut = acts[later]["value"]
  assert isinstance(cut, Refused) and str(cut) == f"{later} was interrupted: the life that ran it ended before it did"
  assert [x["kind"] for x in data["acts"]][:1] == ["stand"]
  life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert engine.cwd(on=root) == "/x/sub"
  went = engine.prompt(None, "Go on.", on=thread)
  assert engine.get(went)[3] == thread
  # A root that jumped holds none of the stands that a birth made again, and the chain that it went on as holds them.
  _, _, root = born()
  await engine.jump(on=root)
  for _ in (1, 2):
    data = checkpoint.gathered(vars(engine), lambda word: word, {})
    assert [x["value"] for x in data["acts"] if x["kind"] == "stand"] == [engine.standing()]
    life(sown(), checkpoint.seed(vars(engine), data))
    await settle()


async def test_each_chain_and_each_act_of_the_data_names_who_made_it_as_by_the_maker_that_a_fact_carried_names_for_it_since_a_birth_made_it_again_else_the_maker_that_its_question_says() -> (
  None
):
  """Each chain and each act of the data names who made it as by: the maker that a fact carried names for it, since a birth made it again, else the maker that its question says."""
  root, data = await gather()
  shell, asked = value(root, "shell"), value(root, "asked")
  makers = {root: OPERATOR, shell: engine.get(shell)[2], asked: engine.get(asked)[2]}
  assert makers[shell].startswith("rung") and makers[asked].startswith("rung")
  named = {x["id"]: x["by"] for x in [*data["chains"], *data["acts"]] if x["id"] in makers}
  assert named == makers
  life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert (engine.get(shell)[2], engine.get(asked)[2]) == ("journal", OPERATOR)
  again = checkpoint.gathered(vars(engine), lambda word: word, {})
  assert {x["id"]: x["by"] for x in [*again["chains"], *again["acts"]] if x["id"] in makers} == makers


async def test_gathered_is_a_view_it_makes_nothing_and_says_nothing() -> None:
  """gathered is a view: it makes nothing and says nothing."""
  root, _ = await gather()
  before = engine.transcript(root)
  checkpoint.gathered(vars(engine), lambda word: word, {})
  assert engine.transcript(root) == before


async def test_paused_says_whether_a_pause_stands_over_the_chain_at_the_tip_and_no_prompt_of_it_pauses_it_so_a_later_life_goes_on_as_the_tip_left_it() -> (
  None
):
  """paused says whether a pause stands over the chain at the tip, and no prompt of it pauses it, so a later life goes on as the tip left it."""
  root, data = await gather()
  assert [x["paused"] for x in data["chains"]] == [False]
  engine.pause(root)
  [one] = checkpoint.gathered(vars(engine), lambda word: word, {})["chains"]
  assert one["paused"]


async def test_chains_holds_each_plain_value_of_a_chain_whatever_its_size_and_seed_binds_each_from_the_fact_carried_of_its_chain_so_a_later_life_holds_it_exactly_and_no_turn_tells_it() -> (
  None
):
  """chains holds each plain value of a chain whatever its size, and seed binds each from the fact carried of its chain, so a later life holds it exactly and no turn tells it."""
  _, _, root = born()
  rest = engine.chain("rest", source=root)
  await engine.rung("big = 'x' * LARGEST\nran = Exit(0, Text('o', 'y' * LARGEST), Text('e', ''))\nsmall = 1", on=rest)
  await settle()
  big, ran = engine.module(rest)["big"], engine.module(rest)["ran"]
  for _ in (1, 2):
    data = checkpoint.gathered(vars(engine), definitions, {})
    [one] = [x for x in data["chains"] if x["id"] == rest]
    assert (one["values"]["small"], {"big", "ran"} <= one["values"].keys(), one["lost"]) == ("1", True, [])
    assert not [d for d in one["definitions"] if "LARGEST" in d]
    entries = checkpoint.seed(vars(engine), data)
    assert all(len(str(word).encode()) < LARGEST // 8 for x in entries if x[0][0] == "rung" for word in x[0][4:5])
    log, _ = life(sown(), entries)
    await settle()
    here = engine.module(rest)
    assert (here["big"], here["ran"], here["small"]) == (big, ran, 1)
    assert all(len(str(x).encode()) < LARGEST // 8 for x in log if x[0] == "tell")
    assert not [x for x in log if x[0] == "tell" and " raised" in x[3][0].split("\n")[0]]


async def test_chains_holds_each_chain_whose_ear_still_hears_after_a_number_that_no_chain_of_the_life_holds_too() -> (
  None
):
  """chains holds each chain whose ear still hears, after a number that no chain of the life holds too."""
  _, _, root = born()
  engine.chain("lost", on=root)
  await settle()
  data = checkpoint.gathered(vars(engine), lambda word: word, {})
  data["chains"] = [c for c in data["chains"] if c["id"] != "chain2"]
  life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert engine.get("chain2") is None
  engine.drive(engine.idle("chain9"), "chain9")
  kept = engine.chain("kept", on=root)
  engine.prompt(str, "Which?", to=OPERATOR, on=kept)
  await settle()
  assert [c["id"] for c in checkpoint.gathered(vars(engine), definitions, {})["chains"]] == [root, kept]


async def test_gathered_reads_the_questions_of_the_life_alone_so_the_fact_of_an_act_of_an_earlier_life_that_a_carried_turn_holds_raises_nothing() -> (
  None
):
  """gathered reads the questions of the life alone, so the fact of an act of an earlier life that a carried turn holds raises nothing."""
  _, _, root = born()
  await settle()
  earlier = ("prompt", "prompt99", OPERATOR, "chain9", "str", "Which?", "")
  engine.say("prefix", root, [earlier])
  data = checkpoint.gathered(vars(engine), lambda word: word, {})
  assert [c["id"] for c in data["chains"]] == [root]
  assert "prompt99" not in [a["id"] for a in data["acts"]]


async def test_the_definitions_of_a_chain_take_no_text_that_the_chain_heard() -> None:
  """The definitions of a chain take only the words whose rung is an act, so no text that the chain heard, as a note in prose of a tell, and the word of a checkpoint parses, so a later life binds each value again."""
  _, _, root = born()
  await engine.rung("k = 1", on=root)
  world_says("tell", root, ["A note in prose, which no python parses."])
  await engine.rung("j = 2", on=root)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  [one] = [x for x in data["chains"] if x["id"] == root]
  assert not [d for d in one["definitions"] if "A note in prose" in d]
  _, again = life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert (engine.module(again)["k"], engine.module(again)["j"]) == (1, 2)


async def test_the_definitions_of_a_chain_take_the_word_of_each_skill_that_its_ear_played_on_it() -> None:
  """The definitions of a chain take the word of each kit that the ear of the kits played on it, so a life word that a later life plays on that chain finds its names bound, since that life plays no kit again on a chain that had it."""
  _, root = life(sown(), (), **{"extensions": engine.idle("extensions")})
  token = engine.site.set("extensions")
  try:
    engine.rung("import json\n\n\ndef kit():\n  return json.dumps(3)\n\nkit()", on=root)
  finally:
    engine.site.reset(token)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  [one] = [x for x in data["chains"] if x["id"] == root]
  assert [d for d in one["definitions"] if "def kit():" in d], one["definitions"]
  _, again = life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert engine.module(again)["kit"]() == "3"


async def test_the_turns_of_a_chain_keep_no_reply_that_is_not_done_so_a_later_life_holds_no_reply_that_no_ear_of_it_takes() -> (
  None
):
  """The turns of a chain keep no reply that is not done, so a later life holds no reply that no ear of it takes."""
  _, log, root = born("close(1)", auto=False)
  assert await engine.prompt(int, "count", on=root) == 1
  engine.prompt(int, "again", on=root)
  await settle()
  (open_reply,) = [a[1] for a in log if a[0] == "reply" and not engine.over(a[1])]
  (chain,) = [c for c in checkpoint.gathered(vars(engine), lambda word: word, {})["chains"] if c["id"] == root]
  replies = [x[1] for x in chain["turns"] if x[0] in ("reply", "started", "done") and x[1].startswith("reply")]
  assert open_reply not in replies and replies != []


async def test_the_turns_of_a_chain_keep_each_told_rung_of_the_chain() -> None:
  """The turns of a chain keep each told rung of the chain."""
  _, _, root = born()
  assert await engine.rung("t = read('a.txt')", on=root) is None
  told = [x for x in engine.transcript(root) if x[0] == "run" and str(x[4]).endswith("_told")]
  (chain,) = checkpoint.gathered(vars(engine), lambda word: word, {})["chains"]
  assert told and [x for x in chain["turns"] if x[0] == "run"] == told


async def test_the_text_of_a_value_is_the_python_that_makes_it_again() -> None:
  """The text of a value is the python that makes it again: None, a bool, an int, a float, a str, a Text, an Exit or an exception as python shows it, a list, a tuple, a set or a dict of those as python writes it, and an Act as Act('bash1')."""
  _, _, root = born()
  word = "k = {'one': [None, True, 1, 2.5, 'x', Text('a', 'b'), Exit(0, Text(''), Text('')), (1,), set(), {3}], 2: ()}\ne = KeyError('k')\nshell = bash('echo one')"
  await engine.rung(word, on=root)
  await settle()
  [one] = checkpoint.gathered(vars(engine), lambda word: word, {})["chains"]
  assert one["values"]["k"] == repr(engine.module(root)["k"])
  assert one["values"]["e"] == "KeyError('k')"
  assert one["values"]["shell"] == f"Act({str(engine.module(root)['shell'])!r})"


async def test_every_other_value_is_lost_and_the_rest_of_the_checkpoint_is_gathered_all_the_same(
  engine_of: str,
) -> None:
  """Every other value is lost, and so is a float that is not finite, an exception whose arguments are lost, and a list, a tuple, a set or a dict that holds a lost value at any depth, so its name stands among the lost names and the rest of the checkpoint is gathered all the same."""
  _, _, root = born()
  word = (
    "gone = iter([1])\nmany = [1, gone]\nonce = (gone,)\nkeyed = {'k': gone}\ndeep = {1: [gone]}\n"
    "listed = [{'k': gone}]\npaired = ({'k': len},)\nnan = float('nan')\ninf = -float('inf')\nkept = 1"
  )
  # monty makes an exception of no argument or of one string alone, so only this interpreter holds one whose argument
  # is lost.
  wrong = {"wrong"} if engine_of == "python" else set()
  await engine.rung(word + "\nwrong = ValueError(len)" * bool(wrong) + "\nglobals()[1] = 'not a name'", on=root)
  [one] = checkpoint.gathered(vars(engine), lambda word: word, {})["chains"]
  lost = {"gone", "many", "once", "keyed", "deep", "listed", "paired", "nan", "inf"} | wrong
  assert lost <= set(one["lost"]) and not lost & one["values"].keys()
  assert one["values"]["kept"] == "1"


async def test_gathered_writes_as_text_only_the_values_of_each_chain_so_a_turn_or_an_act_that_holds_a_text_that_the_life_read_costs_the_gather_no_copy_of_that_text(
  monkeypatch: pytest.MonkeyPatch, engine_of: str
) -> None:
  """gathered writes as text only the values of each chain, so a turn or an act that holds a text that the life read costs the gather no copy of that text."""
  large = "y" * (LARGEST // 2)
  _, _, root = born(files={"/w/large.txt": large})
  await engine.rung("size = len(read('/w/large.txt').content)", on=root)
  await settle()
  made: list[str] = []
  monkeypatch.setattr(checkpoint, "repr", lambda v: made.append(builtins.repr(v)) or made[-1], raising=False)
  data = checkpoint.gathered(vars(engine), lambda word: word, {})
  [one] = data["chains"]
  read = [x for x in data["acts"] if x["kind"] == "read"]
  assert [str(x["value"].content) for x in read] == [large]
  assert [x for x in one["turns"] if x[0] == "done" and getattr(x[3], "content", None) == large]
  assert one["values"]["size"] == str(len(large))
  # Only the checkpointer of this interpreter makes each repr where the test counts it: monty runs the same text in
  # its sandbox, whose repr the test cannot count.
  assert sum(map(len, made)) < len(large) if engine_of == "python" else made == []


async def test_jumped_holds_each_chain_that_jumped_with_its_maker_its_parent_its_label_its_source_and_the_chain_that_it_went_on_as_and_chains_holds_none_of_them_so_a_later_life_makes_it_again_as_the_chain_that_it_was() -> (
  None
):
  """jumped holds each chain that jumped, with its maker, its parent, its label, its source and the chain that it went on as, and chains holds none of them, so a later life makes it again as the chain that it was."""
  _, _, root = born()
  went = str(await engine.jump(on=root))
  data = checkpoint.gathered(vars(engine), lambda word: word, {})
  by, on, label, source = engine.get(root)[2:6]
  assert data["jumped"] == [{"id": root, "by": by, "on": on, "label": label, "source": source, "to": went}]
  assert root not in [c["id"] for c in data["chains"]]
  thread = engine.prompt(str, "Which?", to=OPERATOR, on=went)
  child = engine.chain("child", on=thread)
  new = await engine.jump(on=child)
  data = checkpoint.gathered(vars(engine), definitions, {})
  life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert (engine.get(child)[3], engine.scope(child), engine.get(new)[5]) == (went, new, child)


async def test_chains_holds_the_definitions_and_the_values_of_the_module_of_the_skills_of_each_chain() -> None:
  """chains holds, as kits, for each chain whose module holds the module of its kits or that ran the word of a kit that the life enabled, the definitions of each word of a rung of a text and of each such word, the text that binds each plain value of that module again, and shared, the names that the module of the chain binds to the same object, while the definitions of the chain still hold each such word, so a build of an earlier minor reads the data as it did."""
  _, _, root = born()
  word = "def first(lines):\n  return picked(span(1, 1), lines)\nheld = []\nmine = 2"
  await engine.rung(Text("kit.py", word), on=root)
  await engine.rung('picked = "x"\nmine = 3', on=root)
  data = checkpoint.gathered(vars(engine), definitions, {})
  [one] = [x for x in data["chains"] if x["id"] == root]
  defined = definitions(word)
  assert one["extensions"] == {"definitions": [defined], "values": {"held": "[]", "mine": "2"}, "shared": ["held"]}
  assert defined in one["definitions"] and one["values"]["mine"] == "3"
  _, again = life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  await engine.rung("got = first(['a'])", on=again)
  assert (engine.module(again)["got"], engine.module(again)["mine"]) == ([1], 3)


async def test_an_engine_before_the_module_of_the_skills_held_in_the_module_of_the_chain_what_the_word_of_a_skill_assigns() -> (
  None
):
  """An engine before the module of the kits held in the module of the chain what the word of a kit assigns, so the kits of a chain of such an engine take those values from the module of the chain, as names that it shares."""
  word = "def first(lines):\n  return picked(span(1, 1), lines)\nheld = []"
  _, root = life(sown(), (), **{"extensions": engine.idle("extensions")})
  token = engine.site.set("extensions")
  try:
    engine.say("enable", root, "kit", word, "")
    engine.rung(word, on=root)
  finally:
    engine.site.reset(token)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  [one] = [x for x in data["chains"] if x["id"] == root]
  assert one["extensions"] == {"definitions": [definitions(word)], "values": {"held": "[]"}, "shared": ["held"]}
  _, again = life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  await engine.rung('picked = "x"\ngot = first(["a"])\nsame = held is __kits__["held"]', on=again)
  assert (engine.module(again)["got"], engine.module(again)["same"]) == ([1], True)


async def test_an_open_prompt_that_a_word_awaited_when_the_checkpoint_cut_that_word_stays_in_acts_when_it_stands_on_another_chain_or_asks_the_operator_and_is_lost_when_it_stands_on_the_chain_of_the_word_and_asks_a_model() -> (
  None
):
  """An open prompt that a word awaited when the checkpoint cut that word stays in acts when it stands on another chain, as work that the word gave away, or when it asks the operator, whose answer the chain reads when it comes, and is lost when it stands on the chain of the word and asks a model, whose control flow it served."""
  _, _, root = born()
  engine.rung("await prompt(str, 'There?', on=chain('away'))", on=root)
  engine.rung("await prompt(str, 'Here?', to=OPERATOR)", on=root)
  engine.rung("await prompt(str, 'Self?')", on=root)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  assert [a["message"] for a in data["acts"] if a["kind"] == "prompt" and "value" not in a] == ["There?", "Here?"]


async def test_an_open_prompt_rests_when_it_ran_a_step_no_pause_holds_it_and_no_rung_that_it_made_is_open_at_the_tip() -> (
  None
):
  """An open prompt rests when it ran a step, no pause holds it and no rung that it made is open at the tip, as a thread after its third barren step, and acts says that it rests, so a later life asks its model nothing until a fact makes it due."""
  sand, _, root = born("pass", "pass", "pass")
  resting = engine.prompt(str, "Rest.", on=root)
  await until(lambda: not sand.script[root])
  await settle()
  working = engine.prompt(str, "Work.", on=root)
  await settle()

  def rests() -> dict[str, bool]:
    return {
      a["id"]: a["rests"] for a in checkpoint.gathered(vars(engine), lambda word: word, {})["acts"] if "rests" in a
    }

  assert (rests()[resting], rests()[working]) == (True, False)
  engine.pause(resting)
  assert rests()[resting] is False


async def test_an_open_prompt_that_a_cut_word_awaited_and_did_not_make_stays_in_acts_whoever_it_asks() -> None:
  """An open prompt that a cut word awaited and did not make stays in acts, whoever it asks."""
  _, _, root = born()
  asked = engine.prompt(str, "Mine", on=root)
  engine.rung(f"await Act({str(asked)!r})", on=root)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  assert [a["message"] for a in data["acts"] if a["kind"] == "prompt" and "value" not in a] == ["Mine"]


async def test_an_act_on_a_lost_prompt_stands_in_acts_on_what_that_prompt_stood_on() -> None:
  """An act on a lost prompt stands in acts on what that prompt stood on."""
  _, _, root = born()
  engine.rung("mine = prompt(str, 'Self?')\nprompt(str, 'Here?', to=OPERATOR, on=mine)\nawait mine", on=root)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  assert [(a["message"], a["on"]) for a in data["acts"] if a["kind"] == "prompt" and "value" not in a] == [
    ("Here?", root)
  ]


async def test_an_open_notice_of_the_watch_of_a_host_stands_in_acts_done_so_a_later_life_asks_no_model_of_it() -> None:
  """An open prompt that watch made, the notice of a host that acts of the life hang, stands in acts done with None, since the checkpoint ends each act that it names, so a later life asks no model of it."""
  _, _, root = born()
  mine = engine.prompt(None, "Work.", on=root)
  token = engine.site.set("watch")
  notice = engine.prompt(None, "The chain chain1 had no change.", on=root)
  engine.site.reset(token)
  await settle()
  data = checkpoint.gathered(vars(engine), definitions, {})
  acts = {a["id"]: a.get("value", "open") for a in data["acts"] if a["kind"] == "prompt"}
  assert acts == {mine: "open", notice: None}
  log, _ = life(sown(), checkpoint.seed(vars(engine), data))
  await settle()
  assert (engine.over(mine), engine.over(notice)) == (False, True)
  assert notice not in {x[2] for x in said(log, "rung")}


async def test_the_acts_that_a_chain_cut_hold_each_open_rung_whose_word_never_ran() -> None:
  """The acts that a chain cut hold each open rung whose word never ran, as one that waits for an act, so a later life tells each word that it lost."""
  _, _, root = born()
  waits = engine.wait(600, root, on=root)
  await engine.rung("ran = 1", on=root)
  late = engine.rung("late = 1", waits, on=root)
  await settle()
  [one] = checkpoint.gathered(vars(engine), definitions, {})["chains"]
  assert one["cut"] == [late]


async def test_a_done_prompt_whose_word_the_checkpoint_cut_says_left_unless_it_asked_the_operator() -> None:
  """A done prompt that asked a model names as left each open rung of its thread that the checkpoint cut, as a loop that a word goes on with after it closed its prompt, since nothing else asks that model again."""
  _, _, root = born("close('on')\nawait prompt(str, 'Next?')")
  thread = engine.prompt(str, "work", on=root)
  await until(lambda: engine.over(thread))
  await settle()
  [loop] = [x[1] for x in engine.transcript(root, "rung") if x[2] == thread and not engine.over(x[1])]
  data = checkpoint.gathered(vars(engine), definitions, {})
  assert {a["id"]: a["left"] for a in data["acts"] if "left" in a} == {thread: [loop]}
  asked = engine.prompt(str, "Which?", to=OPERATOR, on=root)
  token = engine.site.set(asked)
  engine.rung("await wait(600, chain('far'))", on=root)
  engine.site.reset(token)
  engine.close("this", asked)
  await settle()
  assert [a["id"] for a in checkpoint.gathered(vars(engine), definitions, {})["acts"] if "left" in a] == [thread]
  engine.pause(thread)
  assert not [a for a in checkpoint.gathered(vars(engine), definitions, {})["acts"] if "left" in a]
