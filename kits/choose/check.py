"""The laws of choose. From the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B kits/choose/check.py"""
from kit import prove

CLOSE = """v = await choose("Which color?", {"blue": [80, "calm"], "red": [90, "bold"]})\nprint("so", v)"""
CLEAR = CLOSE.replace("80", "20")

def clear(w):
  """A best answer that leads clearly is taken, and nobody waits"""
  assert "so red" in w.go(CLEAR)

def close(w):
  """A close choice waits for a person, the heaviest first, and is asked once"""
  assert "so red" not in w.go(CLOSE) + w.go(CLOSE) and [one[3]["options"][0]["value"] for one in w.asked] == ["red"]

def his(w):
  """What nobody can undo is asked, however clear it is"""
  w.go(CLEAR.replace("})", "}, his='It is gone for good')"))
  assert w.asked and "so blue" in w.go('="blue"')

def back(w):
  """His own words end the program, and its agent reads them"""
  w.go(CLOSE)
  assert "is open:\nneither" in w.go('="neither"')

def away(w):
  """While he is away the best is taken, he reads it when he writes again, and is asked again then"""
  w.go("@Hello")
  assert "#away\nPaint it" in w.go("# @ada\naway('Paint it')")  # what an agent writes never stands in the name of a person
  w.go("/away('Paint it')")
  assert "so red" in w.go(CLOSE) and "asked nothing now" in w.go("await ask(str, 'Which size?', '@people')")
  w.go("forget()")
  w.go("@I am back")
  assert "Which color? **red**" in w.said[-1]
  w.go(CLOSE)
  assert w.asked

def silent(w):
  """With within= the best holds once nobody answered in that time, and what nobody can undo waits for ever"""
  assert "so red" not in w.go(CLOSE.replace("})", "}, within=60)")) and w.asked[-1][3]["until"]
  assert "so red" in w.go("+61") + w.go("1 + 1")
  assert "leave out within" in w.go(CLOSE.replace("})", "}, within=9, his='It is gone')"))

def beside(w):
  """The agent reads his answer, and acts on it while its program waits for something slow. Beside another question only his own words do so"""
  w.do_bash = lambda *x: None  # it stays open
  one, two = CLOSE.split("\n")[0][10:], "ask(str, 'And which?', '@people')"
  for those, said, acts in ((one, two), "blue", False), ((two, one), "stop all agents", True), ((one, "bash('sleep 600')"), "blue", True):
    w.go(f"await asyncio.gather({', '.join(those)})")
    assert f"?”: {said}" in w.go(f'="{said}"') and ("so do now" in w.go("+5") + w.go("1 + 1")) == acts
    two in those and w.go('="red"')

prove("kits/choose", {clear: ('top - rest[0] >= settings["lead"]', "False"), close: [("not (many or his) and", "True or"), ("== question and not b.done()", "== 0")], his: ("not (many or his)", "not many"), back: ("if own :=", "if 0 and"), silent: ("  a.set_result(best)", "  pass"), beside: [("await asyncio.sleep(3)", "return"), ("(a.exception() or a.free or not any(", "(not any("), ("tell(\"choose\"", "0 and tell(\"choose\"")], away: ("me.away, took = \"\", me.took", "took = []")})
