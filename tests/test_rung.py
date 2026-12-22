"""rung, the run of one word on a chain."""

from asyncio import CancelledError

import pytest

import furb.kernel
from conftest import (
  ENGINE,
  STANDS,
  WORLD,
  Dead,
  Py,
  Sand,
  acts,
  born,
  chained,
  counted,
  dones,
  fresh,
  grant,
  granting,
  heads,
  journaled,
  keeping,
  kept,
  life,
  of,
  opened,
  paragraphs,
  plain,
  ran,
  relived,
  said,
  settle,
  sown,
  stalled,
  watched,
  world_says,
)
from furb import engine
from furb.engine import OPERATOR, Exit, Refused, Text


async def test_the_run_of_a_word_on_a_chain() -> None:
  """The run of a word on a chain: a word its caller wrote, which it tells, since nothing else did; or, with no word, a turn of a model, which its chain asks for at the turn it gives it and which the World answers, of which it tells nothing, since that turn stands as the turn it is."""
  log, root, laid, act, step = await counted()
  assert [(a[1], a[2], a[3]) for a in said(log, "tell") if a[1] in (laid, step)] == [
    (laid, laid, ["k = 1"]),
    (step, root, [f"#{step} advance on {act}"]),
  ]
  assert [(a[2], a[3]) for a in said(log, "reply")] == [(step, root)]
  assert [(a[1], a[2]) for a in said(log, "done") if a[1].startswith("reply")] == [("reply1", WORLD)]
  assert engine.turns(on=root)[1] == ("assistant", "close(k + 1)", (0, 0, 0, 0, 0.0), ["signed 12"])


async def test_a_rung_is_an_act_the_run_of_one_word_in_the_globals_of_its_chain() -> None:
  """A rung is an act: the run of one word in the globals of its chain, which the chain has the Kernel run."""
  _, log, root = born()
  act = engine.rung("k = 21", on=root)
  assert await act is None
  made = said(log, "rung")[0]
  assert made[1] == act and engine.get(act) == made
  assert (made[3], made[4]) == (root, "k = 21")
  assert [a[4] for a in said(log, "run")] == [f"{act}_told", act]
  assert ran(log) == [fresh(root), "k = 21"] and engine.module(root)["k"] == 21


async def test_the_engine_tells_what_a_step_raised() -> None:
  """The engine tells what a step raised."""
  _, log, root = born("raise ValueError('boom')", "close(1)")
  act = engine.prompt(int, "try", on=root)
  assert await act == 1
  first, second = [a[1] for a in said(log, "rung") if a[2] == act]
  raised = f"#{first} raised\n{first}_raised = ValueError('boom')"
  assert engine.turns(on=root)[2][1] == f"{raised}\n\n#{second} advance on {act}"


async def test_a_step_that_raised_nothing_and_debugged_nothing_tells_nothing() -> None:
  """A step that raised nothing and debugged nothing tells nothing."""
  _, log, root = born("k = 1", "close(1)")
  act = engine.prompt(int, "count", on=root)
  assert await act == 1
  steps = [a[1] for a in said(log, "rung") if a[2] == act]
  assert len(said(log, "reply")) == 2
  assert len(steps) == 2 and [a for a in said(log, "tell") if a[1] in steps and a[2] in steps] == []
  assert [of(engine.turns(on=root), step) for step in steps] == [
    [f"#{steps[0]} advance on {act}"],
    [f"#{steps[1]} advance on {act}"],
  ]


async def test_the_open_of_a_rung_with_a_word_tells_that_word_alone() -> None:
  """The open of a rung with a word tells that word alone, the code that the rung runs, and the chain binds no paragraph that holds it, so no word that ran runs again."""
  sand, log, root = born()
  one = engine.rung("n = 1", on=root)
  await one
  word = "<s:hi>hi</s:hi>\nn = n + 1"
  act = engine.rung(word, on=root)
  await act
  assert [a[3] for a in said(log, "tell") if a[1] in (one, act)] == [["n = 1"], [word]]
  sand.script[root] = ["close(n)"]
  asking = engine.prompt(int, "count", on=root)
  assert await asking == 2
  assert [a[5] for a in said(log, "run") if "n = " in a[5]] == ["n = 1", engine.unquoted(word)]
  assert engine.module(root)["hi"] == "hi" and paragraphs(engine.turns(on=root))[1:2] == [f"n = 1\n\n{word}"]


async def test_a_rung_with_no_word_tells_nothing_where_it_is_made() -> None:
  """A rung with no word tells nothing where it is made, since the chain tells it as the last line of the turn it asks for it with."""
  sand, log, root = born()
  act = engine.prompt(int, "count", "m/high", on=root)
  await settle()
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  assert [(a[2], a[3]) for a in said(log, "tell") if a[1] == step] == [(root, [f"#{step} advance on {act}"])]
  (asked,) = said(log, "reply")
  assert asked[2] == step and sand.turns[asked[1]][-1][1].split("\n")[-1] == f"#{step} advance on {act}"


async def test_a_rung_with_no_word_and_no_actor_takes_the_default_actor_of_its_chain_when_it_is_made() -> None:
  """A rung with no word and no actor takes the default actor of its chain when it is made, and writes it into its actor word, so its reply and its ledger read the one actor."""
  _, log, root = granting(cost=(80000, 0, 0, 0, 0.0))
  grant(usd=10.0, on=root)
  bare = engine.rung(on=root)
  await settle()
  await engine.rung("actor = 'n/low'", on=root)
  (asked,) = said(log, "reply")
  world_says("done", asked[1], ("assistant", "k = 1", (80000, 0, 0, 0, 0.0), None))
  await settle()
  assert [a[6] for a in said(log, "rung") if a[1] == bare] == ["m/low"] == [a[4] for a in said(log, "reply")]
  assert engine.filled(asked[1]) == 0.2


async def test_a_rung_whose_reply_is_refused_ends_with_that_refusal_and_tells_that_it_raised() -> None:
  """A rung whose reply is refused ends with that refusal and tells that it raised, as a rung whose word raised does, so the model reads why at its next ask."""
  sand, _, root = born()
  why = Refused("No model is ghost.")
  refused = engine.rung(to="ghost", on=root)
  await settle()
  assert repr(engine.peek(refused)) == repr(why)
  sand.script[root] = [f"close(str({refused}_raised))"]
  assert await engine.prompt(str, "why", on=root) == str(why)
  assert f"#{refused} raised\n{refused}_raised = {why!r}" in paragraphs(engine.turns(on=root))


async def test_the_raised_paragraph_binds_the_exception_as_rungn_raised() -> None:
  """The raised paragraph binds the exception as rungN_raised, as python shows it, which says its type and its message."""
  _, log, root = born()
  with pytest.raises(ValueError, match="boom"):
    await engine.rung("raise ValueError('boom')", on=root)
  (act,) = [a[1] for a in said(log, "rung")]
  assert of(engine.turns(on=root), act) == [f"#{act} raised\n{act}_raised = ValueError('boom')"]


async def test_a_word_that_raises_a_cancellederror_tells_cancelled_and_no_raised_header() -> None:
  """A word that raises a CancelledError tells cancelled and no raised header, since a cancel is no fault of the word."""
  _, _, root = born()
  act = engine.rung("w = wait(5, __name__)\ncancel(w)\nawait w", on=root)
  with pytest.raises(CancelledError):
    await act
  assert [head for head in heads(engine.turns(on=root)) if head.startswith(f"#{act}")] == [f"#{act} cancelled"]


async def test_a_rung_that_retells_another_rung_names_its_acts_under_that_one() -> None:
  """A rung that retells another rung names its acts under that one, so it makes the same acts and shares them."""
  _, log, root = born("x = bash('echo hi')\nawait x\nclose(1)")
  act = engine.prompt(int, "run it", on=root)
  assert await act == 1
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  twin = await chained("twin", root, 300)
  retold = [a for a in said(log, "rung") if a[3] == twin]
  program = engine.program(root)
  assert [a[5] for a in retold] == list(program) and step in program
  assert said(log, "bash") == [("bash", "bash1", step, root, "echo hi", "", 120.0, None)]
  assert engine.module(twin)["x"] == engine.module(root)["x"] == "bash1"


async def test_a_cancel_of_a_rung_is_the_kernels_to_do() -> None:
  """A cancel of a rung is the Kernel's to do, since the Kernel is the one running the word."""
  _, log, root, act, _, _ = await stalled()
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  engine.cancel(step)
  await settle()
  (run,) = [a[1] for a in said(log, "run") if a[4] == step]
  assert [(a[2], type(a[3]).__name__) for a in dones(log, "run") if a[1] == run] == [(run, "CancelledError")]
  assert isinstance(engine.peek(step), CancelledError)
  engine.cancel(act)
  _, log, root = born()
  assert await engine.rung("r = rung('ran = 1')\ncancel(r)", on=root) is None
  await settle()
  inner = engine.module(root)["r"]
  (run,) = [a[1] for a in said(log, "run") if a[4] == inner]
  assert isinstance(engine.peek(run), CancelledError) and "ran" not in engine.module(root)
  assert await engine.rung("b = bash('echo hi')", on=root) is None
  await settle()
  assert said(log, "prompt") == [] and engine.over("bash1")


async def test_the_word_of_a_model_is_python_code_and_nothing_else() -> None:
  """The word of a model is python code and nothing else."""
  _, log, root = born("close(1 + 1)")
  act = engine.prompt(int, "count", on=root)
  assert await act == 2
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  assert [a[5] for a in said(log, "run") if a[4] == step] == ["close(1 + 1)"]
  assert [turn[1] for turn in engine.turns(on=root) if turn[0] == "assistant"] == ["close(1 + 1)"]


async def test_a_step_that_raised_keeps_what_it_bound_before_the_raise() -> None:
  """A step that raised keeps what it bound before the raise."""
  _, _, root = born("a = 1\nraise ValueError('boom')", "close(a + 1)")
  assert await engine.prompt(int, "try", on=root) == 2
  assert engine.module(root)["a"] == 1


async def test_a_rung_may_await_at_its_top_level() -> None:
  """A rung may await at its top level."""
  _, _, root = born()
  assert await engine.rung("out = await bash('echo hi')\nclose(out.code)", on=root) == 0


async def test_a_rung_answers_the_prompt_of_its_chain_with_close() -> None:
  """A rung answers the prompt of its chain with close, wherever in its word the close is said."""
  _, _, root = born("def answer():\n  close(21)\n\nanswer()", "x = wait(0, __name__)\nawait x\nclose(22)")
  assert await engine.rung("close(20)", on=root) == 20
  assert await engine.prompt(int, "close from a function", on=root) == 21
  assert await engine.prompt(int, "close after an await", on=root) == 22


async def test_the_kernel_gives_nothing_for_a_word_that_ran_to_its_end() -> None:
  """The Kernel gives nothing for a word that ran to its end, a word that closed its prompt among them."""
  _, log, root = born("close(21)")
  await engine.rung("k = 21", on=root)
  assert await engine.prompt(int, "count", on=root) == 21
  await settle()
  got = [a[3] for a in dones(log, "run")]
  assert got == [None, None, None, None]


async def test_the_kernel_gives_what_a_word_raised() -> None:
  """The Kernel gives what a word raised, and a top-level return is no python, so its run is done with a SyntaxError, as the run of any word that is not python."""
  _, log, root = born()
  ended = engine.rung("k = 1", on=root)
  assert await ended is None
  assert [a[3] for a in dones(log, "run")] == [None, None]
  hurt = engine.rung("raise ValueError('boom')", on=root)
  with pytest.raises(ValueError, match="boom"):
    await hurt
  assert isinstance(dones(log, "run")[2][3], ValueError)
  broken = engine.rung("k = (", on=root)
  with pytest.raises(SyntaxError):
    await broken
  back = engine.rung("return 1", on=root)
  with pytest.raises(SyntaxError):
    await back
  assert [type(a[3]).__name__ for a in dones(log, "run") if engine.get(a[1])[4] in (broken, back)] == [
    "SyntaxError"
  ] * 2


async def test_the_word_of_a_rung_runs_to_its_next_await_and_continues_when_the_close_it_awaits_comes() -> None:
  """The word of a rung runs to its next await and continues when the close it awaits comes."""
  _, log, root = born()
  act = engine.rung("p = prompt(int, 'how many?', to='operator')\nk = 1\nclose(await p)", on=root)
  await settle()
  _, theirs, *_ = said(log, "prompt")[0]
  assert engine.module(root)["k"] == 1 and engine.peek(act, ...) is ...
  engine.close(21, theirs)
  await settle()
  assert (await act) == 21


async def test_the_word_of_a_rung_answers_its_prompt_with_close() -> None:
  """The word of a rung answers its prompt with close, which carries the value the prompt is done with."""
  _, _, root = born("close(21)")
  assert await engine.prompt(int, "how many?", on=root) == 21


async def test_the_turns_of_the_chain_of_another_prompt_tell_the_rung_of_a_word_its_caller_wrote() -> None:
  """The turns of the chain of another prompt tell the rung of a word its caller wrote."""
  sand, log, root = born()
  two = engine.chain("two")
  sand.script[root] = [f"await rung('helper = 2', on={two!r})\nclose(1)"]
  asking = engine.prompt(int, "delegate", on=root)
  assert await asking == 1
  await settle()
  (helper,) = [a[1] for a in said(log, "rung") if a[4] == "helper = 2"]
  assert paragraphs(engine.turns(on=two)) == [opened(two, "two"), "helper = 2"]
  assert of(engine.turns(on=root), helper) == []


async def test_rung_is_given_a_word_and_runs_it_on_a_chain_in_the_globals_of_that_chain() -> None:
  """rung is given a word and runs it on a chain in the globals of that chain."""
  _, log, root = born()
  two = engine.chain("two")
  await engine.rung("k = 1", on=two)
  assert engine.module(two)["k"] == 1 and "k" not in engine.module(root)
  assert [(a[4], a[3]) for a in said(log, "rung")] == [("k = 1", two)]


async def test_a_rung_with_a_word_completes_with_what_that_word_raises() -> None:
  """A rung with a word completes with what that word raises, and with nothing when the word runs to its end."""
  _, _, root = born()
  assert await engine.rung("k = 1", on=root) is None
  with pytest.raises(ValueError, match="boom"):
    await engine.rung("raise ValueError('boom')", on=root)


async def test_a_close_ends_the_rung_that_runs_in_a_prompt_at_its_next_await() -> None:
  """A close ends the rung that runs in a prompt at its next await."""
  _, log, _, act, _, _ = await stalled()
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  engine.close(21, act)
  await settle()
  assert (await act) == 21 and isinstance(engine.peek(step), CancelledError)


async def test_a_chain_with_a_source_and_its_origin_share_the_one_act() -> None:
  """A chain with a source and its origin share the one act, the record's."""
  sand, log, root = born("x = bash('echo hi')\nawait x\nclose(1)")
  assert await engine.prompt(int, "run it", on=root) == 1
  _, command, *_ = said(log, "bash")[0]
  twin = await chained("twin", root, 300)
  assert [a[1] for a in said(log, "bash")] == [command]
  assert [a[1] for a in said(sand.calls, "bash")] == [command]
  assert engine.module(twin)["x"] == engine.module(root)["x"] == command


async def test_a_chain_with_a_source_awaits_what_its_origin_started() -> None:
  """A chain with a source awaits what its origin started, through the name of the act."""
  sand, log, root = born(auto=False)
  await engine.rung("x = bash('slow')", on=root)
  _, command, *_ = said(log, "bash")[0]
  twin = await chained("twin", root, 300)
  sand.script[twin] = ["close((await x).code)"]
  act = engine.prompt(int, "await it", on=twin)
  await settle()
  assert engine.peek(act, ...) is ...
  sand.exits(command, 0)
  await settle()
  assert (await act) == 0 and [a[1] for a in said(log, "bash")] == [command]


async def test_it_says_its_word_may_run_as_soon_as_it_holds_one() -> None:
  """It says its word may run as soon as it holds one, whichever way that word came, and what the chain makes of the word is the chain's."""
  log, _, laid, _, step = await counted()
  assert [a[1:] for a in said(log, "ready")] == [(laid, laid, "k = 1"), (step, step, "close(k + 1)")]
  assert [a[4] for a in said(log, "run")] == [f"{laid}_told", laid, f"{step}_told", step]


async def test_the_chain_has_the_kernel_begin_it_in_the_module_of_that_chain() -> None:
  """The chain has the Kernel begin it in the module of that chain, and the run carries it forward at the done of every act the word waits for, so that the engine owns the order of it."""
  _, log, root = born("x = bash('echo hi')\nout = await x\nclose(out.code)")
  act = engine.prompt(int, "run it", on=root)
  assert await act == 0
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  (run,) = [a for a in said(log, "run") if a[4] == step]
  (wants,) = [a for a in said(log, "wants") if a[2] == run[1]]
  assert (run[2], run[3], wants[4]) == (root, root, "bash1")
  moves = [a for a in log if a[0] in ("started", "done") and a[1] in (run[1], wants[1], "bash1")]
  assert [(a[0], a[1], a[2]) for a in moves] == [
    ("started", run[1], run[1]),
    ("started", "bash1", WORLD),
    ("started", wants[1], wants[1]),
    ("done", "bash1", WORLD),
    ("done", wants[1], wants[1]),
    ("done", run[1], run[1]),
  ]
  assert moves[3][3] == moves[4][3] and moves[5][3] is None
  out = engine.module(root)["out"]
  assert isinstance(out, Exit) and out.code == 0


async def test_it_is_done_with_what_the_word_gave() -> None:
  """It is done with what the word gave, nothing for a word that ran to its end and the exception for a raise, which it tells with its type and its message, or as cancelled for a CancelledError, which its close then holds none of."""
  _, log, root = born()
  ended = engine.rung("k = 1", on=root)
  await ended
  answered = engine.rung("close(21)", on=root)
  await answered
  hurt = engine.rung("raise ValueError('boom')", on=root)
  with pytest.raises(ValueError, match="boom"):
    await hurt
  kinds = ["NoneType", "NoneType", "CancelledError", "ValueError"]
  assert [type(a[3]).__name__ for a in dones(log, "run")] == kinds
  assert engine.peek(ended) is None and engine.peek(answered) == 21
  assert isinstance(engine.peek(hurt), ValueError)
  assert of(engine.turns(on=root), hurt) == [f"#{hurt} raised\n{hurt}_raised = ValueError('boom')"]
  stopped = engine.rung("w = wait(5, __name__)\ncancel(w)\nawait w", on=root)
  with pytest.raises(CancelledError):
    await stopped
  assert [one.split("\n")[0] for one in of(engine.turns(on=root), stopped)] == [f"#{stopped} cancelled"]


async def test_of_the_acts_its_word_made_and_read_at_once_it_tells_nothing() -> None:
  """Of the acts its word made and read at once it tells nothing, since such an act tells of itself or not at all."""
  _, log, root = born("t = read('a.txt')\nclock()\nclose(len(t.lines))", files={"/w/a.txt": "one\n"})
  act = engine.prompt(int, "read it", on=root)
  assert await act == 1
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  told = engine.turns(on=root)
  assert told[2][1] == "#read1\nread1_path = 'a.txt'\nread1_text = 'one'"
  assert of(told, step) == [f"#{step} advance on {act}"]


async def test_an_answer_with_no_text_is_a_word_like_any_other() -> None:
  """An answer with no text is a word like any other, so the run gives no value, and the step is barren as a pass is, so the rule of a barren step says when its thread rests."""
  _, log, root = born("", "close(1)")
  act = engine.prompt(int, "work", on=root)
  for _ in range(6):
    await settle()
  assert (len(said(log, "reply")), engine.peek(act, ...)) == (2, 1)
  first, second = [a[1] for a in said(log, "rung") if a[2] == act]
  assert [(a[4], a[5]) for a in said(log, "run") if a[4] in (first, second)] == [(first, ""), (second, "close(1)")]
  assert engine.peek(first) is None and [a[2] for a in said(log, "reply")] == [first, second]


async def test_a_replay_makes_a_rung_of_its_own_retelling_each_rung_of_the_donor_it_keeps() -> None:
  """A replay makes a rung of its own retelling each rung of the donor it keeps."""
  _, log, root = born("k = 1\nclose(1)", "close(None)", files={"/w/a.txt": "one\n"})
  assert await engine.prompt(int, "work", on=root) == 1
  await settle()
  side = engine.chain("side", source=root)
  await settle(300)
  mine = [a for a in said(log, "rung") if a[3] == side]
  assert {a[5]: a[4] for a in mine} == engine.program(root)
  assert mine and all(a[1] != a[5] for a in mine)


async def test_a_replay_makes_no_rung_for_a_word_that_is_empty() -> None:
  """A replay makes no rung for a word that is empty, since a rung with no word asks a model for a word."""
  _, log, root = born("", "close(1)")
  act = engine.prompt(int, "count", on=root)
  await settle()
  engine.prompt(None, "go on", on=act)
  assert await act == 1
  await settle()
  side = await chained("side", root, 300)
  assert "" in engine.program(root).values()
  assert [a[1] for a in said(log, "reply") if a[3] == side] == []
  assert "" not in [a[4] for a in said(log, "rung") if a[3] == side]


async def test_a_rung_that_retells_names_the_rung_that_the_word_first_ran_in() -> None:
  """A rung that retells names the rung that the word first ran in and never another rung that retells it, so a second replay makes the same acts and asks the World nothing twice."""
  sand, log, root = born()
  act = engine.prompt(int, "read it", to="operator", on=root)
  for words in (
    "t = read('a.txt')",
    "t = read('a.txt')\nn = 0",
    "t = read('a.txt')\nn = 1",
    "t = read('a.txt')\nm = 3",
  ):
    engine.write(Text(act, words), on=root)
    await settle()
  laid = said(log, "rung")
  first, zero, _, _ = [a[1] for a in laid if not a[5]]
  told = f"{first}_told"
  donors = ["", "", told, first, f"{zero}_told", "", told, first, f"{zero}_told", ""]
  assert [a[5] for a in laid] == donors
  assert [engine.get(a[1])[2] for a in laid if a[5] == first] == [root, root]
  assert [a[0] for a in sand.calls].count("read") == 1
  assert engine.module(root)["m"] == 3 and "n" not in engine.module(root)


async def test_a_rung_that_retells_is_done_with_nothing() -> None:
  """A rung that retells is done with nothing when its word answers, runs to its end or is cancelled, whatever the Kernel makes of the word, and with what that word raised."""
  _, log, root = born("k = 1\nclose(21)", "close(None)")
  act = engine.prompt(int, "count", on=root)
  assert await act == 21
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  hurt = engine.rung("raise ValueError('boom')", on=root)
  with pytest.raises(ValueError, match="boom"):
    await hurt
  stopped = engine.rung("raise CancelledError()", on=root)
  with pytest.raises(CancelledError):
    await stopped
  twin = await chained("twin", root, 300)
  theirs = {a[5]: type(engine.peek(a[1])).__name__ for a in said(log, "rung") if a[3] == twin}
  told = dict.fromkeys([f"{one}_told" for one in (step, stopped)], "NoneType")
  assert theirs == {**told, step: "NoneType", hurt: "ValueError", stopped: "NoneType"}
  other = sown()
  mine: list[tuple] = []
  over = engine.boot(journaled(), kernel=kept(Py().kernel()), probe=watched(mine), world=other.hears())
  other.script[over] = ["k = 1\nclose(21)", "close(None)"]
  assert await engine.prompt(int, "count", on=over) == 21
  await settle()
  side = engine.chain("side", source=over)
  await settle(300)
  assert [engine.peek(a[1]) for a in said(mine, "rung") if a[3] == side] == [None, None]


async def test_a_rung_that_awaits_an_act_nobody_settles_waits_until_the_operator_cancels_it() -> None:
  """A rung that awaits an act nobody settles waits until a cancel ends it, and holds nothing else of the chain."""
  _, _, root = born(auto=False)
  stuck = engine.rung("x = bash('never')\nclose(await x)", on=root)
  other = engine.rung("k = 2\nclose(k)", on=root)
  await settle()
  assert engine.peek(stuck, ...) is ... and await other == 2 and engine.module(root)["k"] == 2
  engine.cancel(stuck)
  await settle()
  assert isinstance(engine.peek(stuck), CancelledError)


async def test_a_rung_that_retells_says_each_question_it_makes_as_the_rung_it_retells() -> None:
  """A rung that retells says each question it makes as the rung it retells: the question is the next of its kind with the same words that the rung made and that the word did not take yet, else the next of its kind, so each task of a word takes its own answer in whatever order the tasks run."""
  _, log, root = born("t = read('a.txt')\nx = bash('echo hi')\nawait x\nclose(1)", "close(None)")
  act = engine.prompt(int, "run it", on=root)
  assert await act == 1
  await settle()
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  assert said(log, "read") == [("read", "read1", step, root, "a.txt")]
  twin = await chained("twin", root, 300)
  (retold,) = [a[1] for a in said(log, "rung") if a[3] == twin and a[5] == step]
  assert [a for a in acts(log).values() if a[0] == "read"] == [("read", "read1", step, root, "a.txt")]
  assert said(log, "bash") == [("bash", "bash1", step, root, "echo hi", "", 120.0, None)]
  assert retold != step and engine.module(twin)["x"] == "bash1"
  # The second command of each task starts as its first one ends, which is another order at the replay. A word that skips
  # a read that it made takes the answer of the read that it still makes, and one that names its chain takes its own.
  sand, log, root = born(auto=False, files={"/w/a.txt": "one", "/w/b.txt": "two", "/w/chain1.txt": "me"})
  held = engine.prompt(int, "n", to=OPERATOR, on=root)
  await engine.rung(
    f"if not over({held!r}):\n  read('a.txt')\nb = read('b.txt').content\nown = read(__name__ + '.txt').content",
    on=root,
  )
  tasks = "import asyncio\nasync def two(k):\n  await bash('first ' + k)\n  return bash('second ' + k)\nleft, right = await asyncio.gather(two('left'), two('right'))"
  word = engine.rung(tasks, on=root)
  await settle()
  for a in said(log, "bash")[::-1]:
    sand.exits(a[1], 0)
    await settle()
  await word
  engine.close(1, held)
  await settle()
  names = ("left", "right", "b", "own")
  first = [engine.module(root)[k] for k in names]
  new = await engine.jump(on=root)
  await settle(300)
  assert [engine.module(new)[k] for k in names] == first == ["bash4", "bash3", "two", "me"]


async def test_a_rung_that_retells_makes_no_question_that_the_rung_it_retells_did_not_make() -> None:
  """A rung that retells makes no question that the rung it retells did not make: its word ends there as at a cancel, with what it bound, since a view that it reads, as over or peek, gives the life as it stands and can lead the word where it did not go."""
  sand, log, root = born()
  held = engine.prompt(int, "n", to=OPERATOR, on=root)
  word = f"k = 1\nif over({held!r}):\n  await bash('git push')\n  k = 2\nm = 3"
  await engine.rung(word, on=root)
  engine.close(1, held)
  await settle()
  new = await engine.jump(on=root)
  await settle(300)
  (copy,) = [a[1] for a in said(log, "rung") if a[3] == new and a[4] == word]
  assert (said(log, "bash"), engine.peek(copy, ...), engine.module(new)["k"]) == ([], None, 1)
  assert "m" in engine.module(root) and "m" not in engine.module(new)
  await relived(Dead(), plain(sand.record))
  assert engine.module(engine.scope(root))["k"] == 1


async def test_the_words_that_a_replay_retells_run_one_after_the_other_in_the_order_of_the_program() -> None:
  """The words that a replay retells run one after the other in the order of the program, each to its end with no wait, since each act that they await is over, so each word reads the names that the words before it bound."""
  sand, log, root = born()
  slow = "".join(f"await bash('step {n}')\n" for n in range(8))
  lost = engine.rung(f"{slow}x = 1\nawait bash(late)", on=root)
  await settle(300)
  assert isinstance(engine.peek(lost), NameError)
  await engine.rung("late = 'git push'\nx = 2", on=root)
  await engine.rung("y = x", on=root)
  ran = len(said(log, "bash"))
  new = await engine.jump(word="z = y", on=root)
  await settle(300)
  assert (len(said(log, "bash")), [engine.module(new)[k] for k in "xyz"]) == (ran, [2, 2, 2])
  await relived(Dead(), plain(sand.record))
  assert engine.module(engine.scope(root))["x"] == 2


async def test_a_rung_that_retells_a_word_that_a_control_ended_at_an_await_ends_at_that_act() -> None:
  """A rung that retells a word that a cancel or a close ended while it awaited an act ends at that act, also when the act ended since, so no statement runs that the word never reached."""
  _, log, root = born()
  late, never = (engine.prompt(int, "n", to=OPERATOR, on=root) for _ in range(2))
  cut = [engine.rung(f"await Act({x!r})\nk = 1\nbash('git push')", on=root) for x in (late, never)]
  await settle()
  engine.cancel(cut[0])
  engine.close(None, cut[1])
  await settle()
  engine.close(1, late)
  await settle()
  new = await engine.jump(on=root)
  await settle(300)
  copies = [a[1] for a in said(log, "rung") if a[3] == new and a[5] in cut]
  assert [engine.peek(x, ...) for x in copies] == [None, None]
  assert said(log, "bash") == [] and "k" not in engine.module(new)


async def test_an_act_that_a_word_makes_under_another_site_is_the_act_of_that_word_at_its_place() -> None:
  """An act that a word makes under another site, as one of its chain, is an act of that word at its place, so a rung that retells the word makes it no second time, whatever chain that site names by then."""
  word = (
    "with site.set(scope(ROOT)):\n"
    "  task = prompt(int, 'the k', on=chain('work'))\n"
    "  asked = prompt(str, 'which?', to=OPERATOR, on=ROOT)\n"
    "mine = bash('echo hi')\n"
    "with site.set(scope(ROOT)):\n"
    "  theirs = bash('echo ho', on=ROOT)"
  )
  sand, log, root = born()
  sand.script["chain2"] = ["await wait(600, 'prompt2')"]
  assert await engine.rung(word, on=root) is None
  await settle()
  names = ("task", "asked", "mine", "theirs")
  bound = [engine.module(root)[k] for k in names]
  assert [engine.get(x)[2] for x in bound] == [root, root, "rung1", root]
  count = {k: len(said(log, k)) for k in ("prompt", "bash")}
  for _ in range(2):
    new = await engine.jump(on=root)
    await settle(300)
    assert [engine.module(new)[k] for k in names] == bound
  assert {k: len(said(log, k)) for k in count} == count == {"prompt": 2, "bash": 2}
  assert [x[4] for x in said(log, "chain")] == ["root", "work", "root", "root"]
  before = engine.turns(on=root)
  await relived(Dead(), plain(sand.record))
  assert engine.turns(on=root) == before
  assert [engine.module(engine.scope(root))[k] for k in names] == bound


async def test_what_a_rung_that_retells_asks_is_named_under_the_one_it_retells() -> None:
  """What a rung that retells asks is named under the one it retells, so the life answers it with what it answered then and the World is asked nothing twice."""
  sand, log, root = born("t = read('a.txt')\nclose(len(t.lines))", "close(None)")
  act = engine.prompt(int, "read it", on=root)
  assert await act == 2
  await settle()
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  twin = await chained("twin", root, 300)
  asked = [one[1] for one in acts(log).values() if one[0] == "read"]
  assert asked == ["read1"] and engine.under(asked[0], step)
  assert [a[0] for a in sand.calls].count("read") == 1
  assert engine.module(twin)["t"] == engine.module(root)["t"]


async def test_a_rung_takes_its_own_act() -> None:
  """A rung takes its own act, since the engine is the one that runs it."""
  after: list[tuple] = []
  log, root = life(sown(), after=keeping(after))
  act = engine.rung("k = 1", on=root)
  await act
  assert [(a[1], a[2]) for a in said(log, "started") if a[1] == act] == [(act, act)]
  assert ("started", act, act) in after and engine.get(act) not in after


async def test_a_rung_with_no_word_holds_the_word_of_its_model_when_the_reply_for_it_is_done() -> None:
  """A rung with no word holds the word of its model when the reply for it is done, and it is done with the refusal a reply came to."""
  _, log, root = born()
  bare = engine.rung(on=root)
  await settle()
  (asked,) = said(log, "reply")
  assert [a for a in said(log, "ready") if a[1] == bare] == []
  world_says("done", asked[1], ("assistant", "k = 1", (0, 0, 0, 0, 0.0), None))
  assert await bare is None
  assert [a[3] for a in said(log, "ready") if a[1] == bare] == ["k = 1"] and engine.module(root)["k"] == 1
  other = engine.rung(on=root)
  await settle()
  again = said(log, "reply")[-1]
  world_says("done", again[1], Refused("no model"))
  with pytest.raises(Refused, match=r"^no model$"):
    await other
  assert [a for a in said(log, "ready") if a[1] == other] == []


async def test_a_rung_with_a_word_says_its_word_ready_only_while_the_one_that_made_it_is_not_paused() -> None:
  """A rung with a word that it does not retell says its word ready only while the one that made it is not paused, so a paused prompt runs no word that a write of its door gives until the wake."""
  sand, log, root = born()
  await engine.rung("j = 1", on=root)
  act = engine.prompt(None, "work", to=OPERATOR, on=root)
  engine.pause(act)
  engine.write(Text(act, "k = 1"), on=root)
  await settle()
  (made,) = [a[1] for a in said(log, "rung") if a[2] == act]
  twin = await chained("twin", root)
  assert [a for a in said(log, "ready") if a[1] == made] == [] and "k" not in engine.module(root)
  assert engine.module(twin)["j"] == 1 and "k" not in engine.module(twin)
  engine.wake(act)
  await settle()
  assert [a[1] for a in said(log, "ready")].count(made) == 1 and engine.module(root)["k"] == 1
  again, _ = await relived(Sand(stands=STANDS), list(sand.record))
  assert [a[4] for a in said(again, "run")].count(made) == 1 and engine.module(root)["k"] == 1


async def test_a_rung_that_retells_says_its_word_ready_only_once_the_rung_that_it_retells_is_over() -> None:
  """A rung that retells says its word ready only once the rung that it retells is over, so no word runs twice at once, and the copy of a word that ran on through a replay finds each act of that word done and binds what it bound in the new module."""
  _, log, root = born()
  slow = engine.rung("x = await prompt(int, 'n', to=OPERATOR)\ny = x + 1", on=root)
  await settle()
  act = engine.prompt(None, "work", to=OPERATOR, on=root)
  engine.write(Text(act, "a = 1"), on=root)
  await settle()
  engine.write(Text(act, "a = 2"), on=root)
  await settle()
  (copy,) = [a[1] for a in said(log, "rung") if a[5] == slow]
  assert [a for a in said(log, "ready") if a[1] == copy] == []
  (asked, _) = [a[1] for a in said(log, "prompt")]
  engine.close(4, asked)
  await settle()
  assert [a[1] for a in said(log, "ready")].count(copy) == 1
  assert engine.peek(slow) is None and engine.peek(copy) is None
  assert (engine.module(root)["y"], engine.module(root)["a"]) == (5, 2)
  assert [a[1] for a in said(log, "prompt")] == [asked, act]


async def test_a_rung_with_a_word_and_an_actor_is_a_turn_of_that_actor_that_its_caller_wrote() -> None:
  """A rung with a word and an actor is a turn of that actor that its caller wrote: it answers its own reply to that actor with the turn ("assistant", word, None, None) before it says its word ready, so the turns show the word as the turn of that actor, the rung runs it as its step, and no World asks a model for it."""
  _, log, root = born("close(1)")
  assert await engine.prompt(int, "go", on=root) == 1
  made = engine.rung("k = 2", to="m/low", on=root)
  await settle()
  (reply,) = [a for a in said(log, "reply") if a[2] == made]
  turn = engine.peek(reply[1])
  assert isinstance(turn, tuple | list)
  assert (reply[4], list(turn)) == ("m/low", ["assistant", "k = 2", None, None])
  assert [a[2] for a in said(log, "done") if a[1] == reply[1]] == [reply[1]]
  assert [list(one[:2]) for one in engine.turns(on=root)][-2:] == [["assistant", "k = 2"], ["user", ""]]
  assert (engine.module(root)["k"], engine.peek(made)) == (2, None)


async def test_such_a_rung_tells_no_header_of_its_word() -> None:
  """Such a rung tells no header of its word, since its turn shows the word."""
  _, _, root = born("close(1)")
  assert await engine.prompt(int, "go", on=root) == 1
  engine.rung("k = 2", to="m/low", on=root)
  engine.rung("j = 3", on=root)
  await settle()
  told = paragraphs(engine.turns(on=root))
  assert ("k = 2" in told, "j = 3" in told) == (False, True)


async def test_a_rung_with_a_word_waits_to_run_it_while_the_first_such_rung_is_neither_itself_nor_its_maker() -> None:
  """A rung with a word waits to run it while the first rung with a word and an actor that is open on its chain is neither itself nor one of its makers, so the turns of the words that their callers wrote stand in the order that their rungs were made, each after what the one before it told, a word that no such rung makes runs after them, and such a rung that one of them makes takes its turn within the turn of its maker."""
  _, log, root = born("close(1)")
  assert await engine.prompt(int, "go", on=root) == 1
  engine.pause(root)
  first = engine.rung("t = read('a.txt')", to="m/low", on=root)
  plain = engine.rung("j = 3", on=root)
  second = engine.rung("await rung('n = 4', to='m/low')\nk = 2", to="m/low", on=root)
  engine.wake(root)
  await settle()
  (inner,) = [a[1] for a in said(log, "rung") if a[2] == second]
  replies = {a[2]: log.index(a) for a in said(log, "reply")}
  over = {a[1]: log.index(a) for a in said(log, "done")}
  ready = next(log.index(a) for a in said(log, "ready") if a[1] == plain)
  assert replies[first] < over[first] < replies[second] < replies[inner] < over[inner] < over[second] < ready
  last = engine.turns(on=root)[-6:]
  assert [list(one[:2]) for one in last[::2]] == [
    ["assistant", "t = read('a.txt')"],
    ["assistant", "await rung('n = 4', to='m/low')\nk = 2"],
    ["assistant", "n = 4"],
  ]
  assert paragraphs(last[1:2])[0] == "#read1\nread1_path = 'a.txt'\n<s:read1_text>\none\ntwo</s:read1_text>"
  assert [engine.module(root)[name] for name in ("k", "n", "j")] == [2, 4, 3]


async def test_its_turn_holds_no_usage_so_a_grant_counts_no_cost_of_it() -> None:
  """Its turn holds no usage, so a grant counts no cost of it and no share of the window."""
  _, log, root = granting("close(1)")
  assert await engine.prompt(int, "go", on=root) == 1
  grant(usd=10.0, on=root)
  made = engine.rung("k = 2", to="m/low", on=root)
  await settle()
  (reply,) = [a for a in said(log, "reply") if a[2] == made]
  ledgers = [one for one in of(engine.turns(on=root), "grant") if one.startswith("#grant1 ledger")]
  assert (engine.filled(reply[1]), ledgers) == (None, [])


async def test_a_later_life_makes_that_reply_again_in_the_ear_of_the_rung() -> None:
  """A later life makes that reply again in the ear of the rung, with its name and its turn, so the record replays it with no drift."""
  sand, log, root = born("close(1)")
  assert await engine.prompt(int, "go", on=root) == 1
  engine.rung("k = 2", to="m/low", on=root)
  await settle()
  before = engine.turns(on=root)
  again, root = await relived(Sand(stands=STANDS), plain(sand.record))
  assert engine.turns(on=root) == before
  assert [a[1:4] for a in again if a[0] == "reply"] == [a[1:4] for a in log if a[0] == "reply"]


async def test_a_kernel_born_into_a_life_ends_each_run_that_an_earlier_kernel_took_and_the_rung_of_a_run_that_awaited() -> (
  None
):
  """A Kernel born into a life that holds a run that is not over ends that run, each wants of it that is not over, and the rung of a run that awaited, each with a refusal that says the word was lost, since it holds no frame of that run."""
  _, _, root = born()
  engine.rung("got = await prompt(str, 'q', to=OPERATOR)", on=root)
  await settle()
  runs = [x[1] for x in engine.transcript(root, "run") if not engine.over(x[1])]
  wants = [x[1] for x in engine.transcript(root, "wants") if not engine.over(x[1])]
  rungs = [str(engine.get(run)[4]) for run in runs]
  assert runs and wants and not any(engine.over(rung) for rung in rungs)
  with engine.site.set("kernel2"):
    engine.lives(furb.kernel.kernel(ENGINE), None)
  await settle()
  lost = [engine.peek(x) for x in [*wants, *runs]]
  assert all(isinstance(x, engine.Refused) and "the word was lost" in str(x) for x in lost), lost
  assert all(engine.over(rung) for rung in rungs)


async def test_a_word_that_is_neither_a_str_nor_a_text_is_refused_where_the_rung_is_made() -> None:
  """A word that is neither a str nor a text is refused where the rung is made, so its chain makes no act of it and goes on."""
  _, log, root = born()
  await engine.rung("try:\n  rung(read('a.txt').lines)\nexcept Refused as no:\n  why = str(no)", on=root)
  assert engine.module(root)["why"] == "no word: ['one', 'two']"
  assert len(said(log, "rung")) == 1
  assert await engine.rung("close(2)", on=root) == 2


async def test_a_rung_of_a_text_holds_the_text_as_its_word_and_runs_its_content_in_the_module_of_the_skills() -> None:
  """A rung of a text holds the text as its word and runs its content in the module of the kits of its chain, so the functions that a kit defines read the names of the engine there, whatever a word of the chain binds, and a rung that retells it runs there too."""
  _, log, root = born()
  kit = await engine.rung(Text("kit.py", "def first(lines):\n  return picked(span(1, 1), lines)"), on=root)
  (made,) = [a for a in said(log, "rung") if a[1] == "rung1"]
  assert made[4:] == (Text("kit.py", "def first(lines):\n  return picked(span(1, 1), lines)"), "", "") and kit is None
  await engine.rung('picked = "x"\ngot = first(["a", "b"])', on=root)
  assert (engine.module(root)["picked"], engine.module(root)["got"]) == ("x", [1])
  two = await chained("two", root)
  (copy,) = [a for a in said(log, "rung") if a[5] == "rung1"]
  await engine.rung('picked = "y"\ngot = first(["c"])', on=two)
  assert copy[3] == two and engine.module(two)["got"] == [1] and engine.module(root)["got"] == [1]


async def test_a_rung_of_a_text_of_an_address_or_of_the_word_of_another_rung_tells_no_code() -> None:
  """A rung of a text whose path is an address, as skills://web, tells rung(read(path, HIDDEN)), the word that plays that text, and none of its code, and a rung of a text that the word of another rung made tells nothing, since the turn of that word shows where the text comes from."""
  _, _, root = born(files={"/w/kit.py": "def k():\n  return 41\n"})
  await engine.rung("rung(read('/w/kit.py', HIDDEN))", on=root)
  await settle()
  told = repr(engine.turns(on=root))
  assert ("rung(read('/w/kit.py', HIDDEN))" in told, "return 41" in told) == (True, False)
  assert await engine.rung("close(k())", on=root) == 41
  await engine.rung(Text("skills://kit", "def h():\n  return 42"), on=root)
  await engine.rung(Text("kit", "def j():\n  return 43"), on=root)
  told = repr(engine.turns(on=root))
  assert "rung(read('skills://kit', HIDDEN))" in told
  assert ("return 42" in told, "return 43" in told) == (False, True)
  assert await engine.rung("close(h() + j())", on=root) == 85


async def test_the_kernel_binds_in_the_module_of_the_chain_each_name_that_a_word_of_a_text_binds() -> None:
  """The Kernel binds in the module of the chain each name but a name of the engine that a step of a word of a text binds in the module of the kits, so the chain calls what a kit defines, and a name that the step leaves as it was stays as the chain binds it."""
  _, _, root = born()
  await engine.rung('picked = "x"', on=root)
  kit = engine.rung(Text("kit.py", "def k():\n  return 1\nspan = 2\nraise ValueError('no')\nj = 3"), on=root)
  await settle()
  assert isinstance(engine.peek(kit), ValueError)
  await engine.rung("got = k()", on=root)
  held = engine.module(root)
  assert (held["got"], held["picked"], callable(held["span"]), "j" in held) == (1, "x", True, False)
  assert engine.module(kit)["span"] == 2
  state = Text("state.py", "state = globals().setdefault('state', [])")
  await engine.rung(state, on=root)
  await engine.rung("state = 'mine'", on=root)
  await engine.rung(state, on=root)
  assert engine.module(root)["state"] == "mine"
  new = await engine.jump(on=root)
  await engine.rung(Text("kit.py", "def k():\n  return 2"), on=root)
  await engine.rung("got = k()", on=root)
  assert (engine.scope(root), engine.module(new)["got"]) == (new, 2)
