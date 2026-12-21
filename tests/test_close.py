"""close, which ends an act from outside with the value it is done with."""

from asyncio import CancelledError

import pytest

from conftest import born, chained, heads, paragraphs, posed, prompted, said, settle, slow, stalled
from furb import engine
from furb.engine import OPERATOR, Refused, Text


async def test_an_act_ended_from_outside_by_its_name_with_a_value() -> None:
  """An act ended from outside, by its name, with a value: it is done with it, and it ends what it made, since a close is a cancel that carries what the act it names is done with."""
  _, _, _, act, step, command = await stalled()
  engine.close(21, act)
  await settle()
  assert (await act) == 21
  assert isinstance(engine.peek(step), CancelledError)
  assert engine.over(command)


async def test_the_close_of_the_operator_enters_the_record_as_a_fact_of_its_own() -> None:
  """The close of the operator enters the record as a fact of its own."""
  sand, _, _, act = await posed()
  engine.close(21, act)
  await settle()
  kept = [fact for fact, *_ in sand.record if fact[0] == "close"]
  assert [(one[1], one[2], one[3]) for one in kept] == [(act, OPERATOR, 21)]


async def test_a_close_ends_the_rung_of_a_prompt_at_its_next_await() -> None:
  """A close that the operator, an ear or another word says ends the rung of a prompt at its next await."""
  _, _, _, act, step, _ = await stalled()
  engine.close(21, act)
  await settle()
  assert (await act) == 21 and isinstance(engine.peek(step), CancelledError)


async def test_the_operator_closes_a_prompt_of_shape_none_with_none() -> None:
  """The operator closes a prompt of shape None with None."""
  act = engine.prompt(None, "look at this", on=born()[2])
  await settle()
  engine.close(None, act)
  await settle()
  assert engine.peek(act, ...) is not ... and (await act) is None


async def test_the_close_of_the_operator_delivers_to_the_act_of_the_rung_whenever_the_close_comes() -> None:
  """The close of the operator delivers to the act of the rung whenever the close comes."""
  _, log, root = born("p = prompt(int, 'how many?', to='operator')\nclose(await p)")
  act = engine.prompt(int, "ask them", on=root)
  await settle()
  theirs = said(log, "prompt")[-1][1]
  assert engine.peek(act, ...) is ...
  engine.close(21, theirs)
  await settle()
  assert (await act) == 21


async def test_the_operator_closes_a_pending_prompt_of_any_actor() -> None:
  """The operator closes a pending prompt of any actor."""
  _, log, root = born()
  act = engine.prompt(int, "count", to="m/low", on=root)
  await settle()
  assert engine.peek(act, ...) is ... and said(log, "reply")
  engine.close(21, act)
  await settle()
  assert (await act) == 21


async def test_a_rung_closes_a_pending_prompt_of_any_actor() -> None:
  """A rung closes a pending prompt of any actor."""
  sand, _, root = born()
  two = engine.chain("two")
  waiting = engine.prompt(int, "count", to="n/low", on=two)
  await settle()
  sand.script[root] = [f"close(21, {waiting!r})\nclose(1)"]
  act = engine.prompt(int, "close it", on=root)
  await settle()
  assert ((await waiting), (await act)) == (21, 1)


async def test_close_is_given_the_result_of_a_pending_act_and_the_id_of_that_act() -> None:
  """close is given the result of a pending act, and the id of that act when it is not the prompt of the running word."""
  _, _, _, act = slow()
  await settle()
  engine.close("done with it", act)
  await settle()
  assert (await act) == "done with it"


async def test_an_exception_closes_a_prompt_with_that_exception() -> None:
  """An exception closes a prompt with that exception."""
  _, _, _, act = await posed()
  engine.close(ValueError("boom"), act)
  await settle()
  got = engine.peek(act)
  assert isinstance(got, ValueError) and str(got) == "boom"


async def test_the_close_of_the_operator_stands_in_the_transcript_with_the_name_of_the_operator() -> None:
  """The close of the operator stands in the transcript with the name of the operator."""
  _, _, root, act = await posed()
  engine.close(21, act)
  await settle()
  held = engine.transcript(root)
  assert [one[2] for one in held if one[0] == "close"] == [OPERATOR]
  assert paragraphs(engine.turns(on=root))[1:] == [
    prompted(act, "int", "how many?"),
    f"#{act} closed by operator\n{act}_value = 21",
  ]


async def test_a_prompt_completes_with_the_exception_that_the_word_of_the_prompt_gave_to_close() -> None:
  """A prompt completes with the exception that the word of the prompt gave to close."""
  sand, _, root, waiting = await posed(int, "count")
  sand.script[root] = [f"close(ValueError('boom'), {waiting!r})\nclose(1)"]
  act = engine.prompt(int, "close it", on=root)
  await settle()
  assert (await act) == 1 and isinstance(engine.peek(waiting), ValueError)


async def test_close_is_given_the_value_first() -> None:
  """close is given the value first, since a word that answers its own prompt names no act at all."""
  _, log, _, act = slow()
  engine.close(21, act)
  word = said(log, "close")[0]
  assert (word[0], word[1], word[2], word[3]) == ("close", act, OPERATOR, 21)
  assert len(word) == 4


async def test_a_value_closes_an_act_with_that_value_and_a_prompt_with_a_value_that_has_its_shape() -> None:
  """A value closes an act with that value, and a prompt with a value that has its shape."""
  _, _, root = born()
  waiting = engine.wait(30.0, root, on=root)
  engine.close("twenty one", waiting)
  assert (await waiting) == "twenty one"
  act = engine.prompt(int, "how many?", to=OPERATOR, on=root)
  await settle()
  with pytest.raises(Refused, match="'twenty one' not int"):
    engine.close("twenty one", act)
  engine.close(21, act)
  assert (await act) == 21


async def test_a_close_that_answers_a_prompt_with_a_value_that_does_not_have_the_shape_of_the_prompt_raises() -> None:
  """A close that answers a prompt with a value that does not have the shape of the prompt raises Refused in the word that said it, so the prompt asks again."""
  _, log, root = born(
    "close('nope')",
    "close(1)",
    "close(1)",
    "class Missing:\n  pass\nclose(Missing())",
    "close(1)",
    "close(ValueError('no value fits'))",
    "close(1)",
    "close(ValueError('no shape'))",
  )
  assert await engine.prompt(int, "count", on=root) == 1
  await settle()
  assert len(said(log, "reply")) == 2
  # A shape that names what the chain does not bind yet has no value, until a word binds it.
  assert type(await engine.prompt("Missing", "make one", on=root)).__name__ == "Missing"
  # A shape that python reads no instance against, as Any, has no value at all.
  with pytest.raises(ValueError, match="no value fits"):
    await engine.prompt("Any", "anything", on=root)
  # Neither has a shape whose reading raises.
  with pytest.raises(ValueError, match="no shape"):
    await engine.prompt("list[int] | 3", "a shape python cannot read", on=root)
  await settle()
  steps = [one[2] for one in said(log, "reply")]
  raised = [one for one in paragraphs(engine.turns(on=root)) if one.split("\n")[0].endswith(" raised")]
  assert raised == [
    f"#{steps[0]} raised\n{steps[0]}_raised = Refused(\"'nope' not int\")",
    f"#{steps[2]} raised\n{steps[2]}_raised = Refused('1 not Missing')",
    f"#{steps[4]} raised\n{steps[4]}_raised = Refused('1 not Any')",
    f"#{steps[6]} raised\n{steps[6]}_raised = Refused('1 not list[int] | 3')",
  ]


async def test_a_close_in_the_wrong_shape_is_a_raise_of_its_step_which_is_barren() -> None:
  """A close in the wrong shape is a raise of its step, which is barren unless the step made an act before it, so the third such step in a row rests the thread until a fact makes it due."""
  _, log, root = born(*["close('bad')"] * 3, "close(5)", auto=False)
  act = engine.prompt(int, "count", on=root)
  await settle()
  assert len([a for a in said(log, "rung") if a[2] == act]) == 3 and not engine.paused(act)
  assert said(log, "pause") == []
  engine.prompt(None, "an int", on=act)
  assert await act == 5
  sand, log, root = born("x = bash('slow')\nclose('bad')", *["close('bad')"] * 3, "close(4)", auto=False)
  act = engine.prompt(int, "count", on=root)
  await settle()
  assert len([a for a in said(log, "rung") if a[2] == act]) == 4 and not engine.paused(act)
  sand.exits(said(log, "bash")[0][1], 0)
  assert await act == 4


async def test_a_close_of_a_prompt_that_a_word_says_raises_refused_while_an_act_under_it_runs() -> None:
  """A close of a prompt that a word says raises Refused in that word while a command or a prompt under the prompt is not over and no cancel or close was said over it, and the refusal names each such act, so the prompt stays open and the word answers, awaits or cancels each, whether it runs under the prompt or not."""
  _, log, root = born("x = bash('slow')\nclose(1)", "cancel(x)\nclose(2)", auto=False)
  act = engine.prompt(int, "count", on=root)
  await settle()
  first, _ = (a[1] for a in said(log, "rung") if a[2] == act)
  command = said(log, "bash")[0][1]
  assert str(engine.peek(first)) == f"{act} runs [{command!r}]: answer, await or cancel each"
  assert await act == 2 and isinstance(engine.peek(command), CancelledError)
  _, _, root, act, _, command = await stalled()
  other = engine.rung(f"close(3, {act!r})", on=engine.chain("other"))
  await settle()
  assert str(engine.peek(other)) == f"{act} runs [{command!r}]: answer, await or cancel each"
  assert not engine.over(act) and not engine.over(command)


async def test_a_command_or_a_prompt_under_the_prompt_that_stands_on_another_chain_neither_refuses_the_close_nor_is_cancelled_by_it() -> (
  None
):
  """A command or a prompt under the prompt that stands on another chain is work that the prompt gave away: it neither refuses the close nor is cancelled by it, and the chain of the prompt tells its end, so a message closes at once with its answer while the work that it started goes on."""
  sand, log, root = born("x = bash('slow', on=chain('away'))\nclose(1)", auto=False)
  act = engine.prompt(int, "count", on=root)
  assert await act == 1
  (command,) = [a[1] for a in said(log, "bash")]
  assert not engine.over(command)
  sand.exits(command, 0)
  await settle()
  assert f"#{command} done" in heads(engine.turns(on=root))


async def test_a_wait_under_the_prompt_neither_refuses_its_close_nor_is_cancelled_by_it() -> None:
  """A wait under the prompt neither refuses its close nor is cancelled by it, since a wait does no work: each act that it waits for counts by itself, and the close ends the word that awaits it."""
  _, log, root = born("w = wait(600, __name__)\nclose(1)", auto=False)
  act = engine.prompt(int, "count", on=root)
  assert await act == 1
  (waiting,) = [a[1] for a in said(log, "wait")]
  assert not engine.over(waiting)
  _, log, root = born("await wait(600, __name__)", auto=False)
  act = engine.prompt(int, "count", on=root)
  await settle()
  (step,) = [a[1] for a in said(log, "rung") if a[2] == act]
  (waiting,) = [a[1] for a in said(log, "wait")]
  engine.close(2, act)
  await settle()
  assert await act == 2 and isinstance(engine.peek(step), CancelledError) and not engine.over(waiting)


async def test_a_close_of_a_prompt_that_the_operator_or_an_ear_says_first_cancels_each_act_under_it() -> None:
  """A close of a prompt that the operator or an ear says first cancels each command and each prompt under the prompt that is not over, so the transcript shows the cancel of each, and then ends the prompt."""
  _, _, root, act, _, command = await stalled()
  engine.close(21, act)
  await settle()
  assert (await act) == 21 and isinstance(engine.peek(command), CancelledError)
  assert f"#{command} cancelled by operator" in heads(engine.turns(on=root))
  _, log, root, act, _, command = await stalled()
  two = engine.chain("two")
  shut = f"def shut(id):\n  yield 'started', id\n  close(22, {act!r})\n  while True:\n    yield {{id}}\n\nact('shut', '', shut)"
  await engine.rung(shut, on=two)
  await settle()
  (ear,) = [a[1] for a in log if a[0] == "shut"]
  assert (await act) == 22 and isinstance(engine.peek(command), CancelledError)
  assert f"#{command} cancelled by {ear}" in heads(engine.turns(on=root))


async def test_for_a_close_a_question_on_a_prompt_is_under_that_prompt() -> None:
  """For a close, a question on a prompt is under that prompt, with what is under that question, so a word cannot close a thread while a question on the thread waits for its answer."""
  first = "[x[1] for x in transcript(of='prompt') if x[5] == 'count'][0]"
  _, log, root = born("await wait(600, __name__)", f"close(1, {first})", "close('because')", "close(2)", auto=False)
  one = engine.prompt(int, "count", on=root)
  await settle()
  why = engine.prompt(str, "why?", on=one)
  assert (await why, await one) == ("because", 2)
  refused = [engine.peek(a[1]) for a in said(log, "rung") if isinstance(engine.peek(a[1]), Refused)]
  assert [str(x) for x in refused] == [f"{one} runs [{why!r}]: answer, await or cancel each"]


async def test_a_close_on_an_act_that_is_over_reaches_only_the_words_that_still_run_under_it() -> None:
  """A close that the operator or an ear says on an act that is over tells nothing, and reaches only the words that still run under it."""
  sand, log, root = born(auto=False)
  act = engine.bash("echo hi", on=root)
  sand.exits(act, 0)
  running = engine.bash("slow", on=root)
  sand.script[root] = ["close(7)"]
  answered = engine.prompt(int, "go", on=root)
  assert await answered == 7
  await settle()
  closes, was = said(log, "close"), engine.turns(on=root)
  engine.close(21, act)
  engine.close(9, answered)
  await settle()
  assert (await act).code == 0 and await answered == 7
  assert engine.peek(running) is None
  assert [a[1] for a in said(log, "close")[len(closes) :]] == [act, answered]
  assert engine.turns(on=root) == was
  engine.write(Text(answered, "await wait(30, __name__)"), on=root)
  await settle()
  (word,) = [a[1] for a in said(log, "rung") if a[2] == answered and a[4] == "await wait(30, __name__)"]
  assert engine.peek(word, ...) is ...
  engine.close(9, answered)
  await settle()
  assert isinstance(engine.peek(word), CancelledError) and await answered == 7
  assert said(log, "close")[-1] == ("close", answered, OPERATOR, 9)
  assert f"{answered}_value = 9" not in "\n\n".join(paragraphs(engine.turns(on=root)))


async def test_a_close_said_from_a_word_that_names_no_act_is_over_the_prompt_that_made_the_rung_of_the_word() -> None:
  """A close said from a word that names no act is over the prompt that made the rung of the word, and over the rung itself for a word its caller wrote, which answers no prompt."""
  sand, log, root = born("close(21)")
  act = engine.prompt(int, "count", on=root)
  assert await act == 21
  await settle()
  assert [one[1] for one in said(log, "close")] == [act]
  mine = engine.rung("close(9)", on=root)
  assert await mine == 9
  assert [one[1] for one in said(log, "close")] == [act, mine]
  sand.script[root] = ["close(5, 'rung3')", "close(6)"]
  named = engine.prompt(int, "count", on=root)
  await settle()
  engine.prompt(None, "go on", on=named)
  assert await named == 6
  assert [one[1] for one in said(log, "close")][2:] == ["rung3", named] and engine.peek("rung3") == 5


async def test_a_close_said_from_a_word_that_retells_reaches_nothing_and_says_nothing() -> None:
  """A close said from a word that retells reaches nothing and says nothing: it stops the word where it stands, so the rung is done with nothing and answers no prompt."""
  _, log, root = born("x = bash('slow')\nk = 1\nclose(7, x)\nclose(21)\nj = 2", auto=False)
  act = engine.prompt(int, "count", on=root)
  assert await act == 21
  await settle()
  command = said(log, "bash")[0][1]
  twin = await chained("twin", root, 300)
  copy = next(a[1] for a in said(log, "rung") if a[3] == twin)
  assert engine.module(twin)["k"] == 1 and "j" not in engine.module(twin)
  assert engine.peek(copy) is None
  assert [(one[1], one[3]) for one in said(log, "close")] == [(command, 7), (act, 21)]


async def test_a_close_that_a_word_says_goes_past_the_rung_of_that_word() -> None:
  """A close that a word says goes past the rung of that word, so a word that closes its prompt runs to its end, its awaits among them, and the reply that wrote it ends with its turn."""
  sand, log, root = born("close(21)\nk = 1\nm = (await bash('echo hi')).code")
  task = engine.prompt(int, "count", on=root)
  assert await task == 21
  await settle()
  (command,) = [a[1] for a in said(log, "bash")]
  sand.exits(command, 0)
  await settle()
  assert (engine.module(root)["k"], engine.module(root)["m"]) == (1, 0)
  (word,) = [a[1] for a in said(log, "rung") if a[2] == task]
  (reply,) = [a[1] for a in said(log, "reply") if a[2] == word]
  wrote = engine.peek(reply)
  assert engine.peek(word) is None and isinstance(wrote, tuple)
  assert wrote[1] == "close(21)\nk = 1\nm = (await bash('echo hi')).code"


async def test_a_word_that_closes_its_own_prompt_and_then_raises_gets_a_notice_on_that_prompt() -> None:
  """A word that closes its own prompt and then raises makes its chain ask a prompt of None on that prompt, so its model reads the raise, and the asker keeps the value of the close."""
  _, log, root = born("close(5)\nraise ValueError('late')", "close(None)")
  one = engine.prompt(int, "count", on=root)
  for _ in range(12):
    await settle()
  (notice,) = [p[1] for p in said(log, "prompt") if p[3] == one]
  assert (len(said(log, "reply")), engine.peek(one), engine.peek(notice)) == (2, 5, None)


async def test_a_close_of_a_name_of_no_act_raises_refused_that_names_it() -> None:
  """A close of a name of no act of the life raises Refused, which names it, and says nothing, so a caller that names a wrong act learns it."""
  _, log, _ = born()
  await settle()
  before = len(log)
  with pytest.raises(Refused, match="no act 'nothing9'"):
    engine.close(1, "nothing9")
  await settle()
  assert log[before:] == []


async def test_a_close_that_a_word_says_on_a_prompt_that_a_close_reached_already_raises_refused() -> None:
  """A close that a word says on a prompt that a close reached already raises Refused in that word, which names the value of the first close, so no later close is lost untold."""
  _, _, root = born("close(1)\nclose(2)", "close(3)")
  asked = engine.prompt(int, "count", on=root)
  assert await asked == 1
  await settle()
  (step,) = [one[1] for one in engine.transcript(root) if one[0] == "rung" and one[2] == asked]
  told = [one for one in paragraphs(engine.turns(on=root)) if one.startswith(f"#{step} raised")]
  assert told == [f"#{step} raised\n{step}_raised = Refused('{asked} closed with 1')"]
