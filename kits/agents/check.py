"""The laws of the kit agents, each with its planted fault"""
import os
from kit import Kit, prove

class Furb:
  def __init__(self): self.lines, self.held = [], {"3"}
  def __call__(self, line):
    self.lines.append(line)
    row = {"id": "1", "top": "/near", "name": "red", "does": "works", "since": 0, "last": 5, "by": "main", "model": "opus/high", "cost": 1.5, "first": "Paint the door", "said": None}
    if line["do"] == "begin": return row | {"name": line["name"] or "new"}
    if line["do"] == "run" and "1/0" in line["code"]: raise Exception("ZeroDivisionError")
    if line["do"] == "run": (self.held.discard if "resume()" in line["code"] else self.held.add if "pause()" in line["code"] else id)(line["in"])
    if line["do"] == "models": return [{"name": "gone", "why": "no account"}, *({"name": f"router/maker/long-name-{n}", "by": "router"} for n in range(400)), {"name": "opus", "by": "own"}]
    if line["do"] == "sessions":
      rows = row, row | {"id": "2", "top": "/far", "name": "blue", "does": "asks", "question": "Which blue?", "last": 9000, "first": "Paint the wall"}, row | {"id": "3", "name": "green"}
      return [one | {"does": "paused"} if one["id"] in self.held else one for one in rows]
  def did(self, do): return [line for line in self.lines if line["do"] == do]

def consults(w):
  """One that is consulted begins, answers and ends, and a copy knows its source"""
  w.go("print(await consult(bool, 'Is it red?', fork()))")
  [begun] = w.furb.did("begin")
  assert begun["copy"] == ["main", None] and w.asked[0][2] == "Is it red?" and not w.furb.did("end")
  w.step("set", "me.name = 'red-door'")
  assert "True" in w.go("=true") and w.furb.did("end")[0]["in"] == begun["name"] and not w.heap.furb.me.began

def fails(w):
  """An agent whose first program fails is asked nothing and ends, and who began it reads why. One that begins reads its own name"""
  got = w.go("print(await consult(bool, 'Is it red?', start_agent('judge', first='1/0')))")
  assert "ZeroDivisionError" in got and not w.asked and w.furb.did("end")[0]["in"] == "judge" and not w.heap.furb.me.began, got
  assert "judge" in w.go("print(await start_agent('judge', first='x = 1'))") and "me.name, " in w.furb.did("run")[-1]["code"]

def bounds(w):
  """No agent begins more than twelve, also when it asks for all at once"""
  got = w.go("await asyncio.gather(*[start_agent(f'a{n}') for n in range(20)], return_exceptions=True)")
  assert len(w.furb.did("begin")) == 12 and "No more agents" in got, got

def pauses(w):
  """A pause of an agent holds those that it began, and its end lets them go on"""
  w.go("await start_agent('judge')")
  w.go("/pause()")
  w.go("/resume()")
  assert [line["code"] for line in w.furb.did("run")][1:] == ["pause()\n", "resume()\n"], w.furb.lines

def others(w):
  """One act pauses each other agent of each project, one more wakes those alone that it held, and one that reaches nobody says so"""
  w.env["FURB_SESSION"] = "1"
  assert "blue@far: paused" in w.go("print(await pause_others())") and w.furb.held == {"2", "3"}, w.past()
  assert "No other agent is left" in w.go("await pause_others()"), w.past()
  assert "blue@far: goes on" in w.go("print(await pause_others(False))") and w.furb.held == {"3"}, w.past()

def steps(w):
  """A paused agent makes one reply by step()"""
  w.go("print('one', 'two')")
  w.go("/pause()")
  w.go("@Go")
  before = len(w.sent)
  w.go("/step()")
  w.go("+2")
  assert len(w.sent) > before and "" in w.state["held"]

def seeks(w):
  """Words of a work find who has it"""
  got = w.go("/agents('wall')")
  assert "blue" in got and "red" not in got, got

def aside(w):
  """A question aside goes to a copy, and its answer to the people alone"""
  w.go("/btw('What is red?')")
  got = w.go('="A color"')
  assert w.said == ["A color"] and "A color" not in w.past() and "What is red?" not in w.past(), w.past()

def gives(w):
  """Functions and values reach another agent as code"""
  w.go("def twice(x): return x * 2\n\ncases = [1, 2]\ngive('judge', twice=twice, cases=cases)")
  assert w.furb.did("run")[0]["code"] == "def twice(x): return x * 2\n\ncases = [1, 2]\n", w.furb.lines

def late(w):
  """A command that runs long is told once, with the place of what it wrote, and no short one beside it"""
  w.do_bash = lambda *_: None
  w.go("a = bash('sleep 9999')\nloop.call_later(1790, bash, 'date')")
  got = w.go("+1900")
  assert "jobs/bash" in got and ", bash" not in got, got
  w.end(w.last("bash"), ["$ date", "", 0])
  w.go("print('I wait', 'for it')")
  assert "jobs/bash" not in w.go("+4000")

def rests(w):
  """One that an agent began ends after an hour with nothing to do, and one of a person stays"""
  w.do_bash = lambda *_: None
  w.go("a = bash('sleep 9000')\npause()")
  w.go("+9000")
  w.end(w.last("bash"), ["$ sleep 9000", "", 0])
  w.go("+9000")
  assert not w.furb.did("end")
  w.go("/resume()")
  w.go("me.by = 'main'")
  w.go("@Go on")
  w.go("+3000")
  assert not w.furb.did("end")
  w.go("+9000")
  assert len(w.furb.did("end")) == 1

def knows(w):
  """It knows from its start the first models of each account that it can ask, in 150 tokens, and behind what all agents read alike who it is and by which model"""
  w.go("forget()")
  past = w.past("first")
  assert "known_models = ['opus', 'router/maker/long-name-399', 'router" in past and "main" not in past and w.past("names") == "me.name, me.model = 'main', 'scripted/echo'\n" and "gone" not in past and os.uname().sysname in past, past
  assert past.count("name-39") < 4 and "name-377" in w.go("await models('377')"), past

def waits(w):
  """Who asked an agent reads that a person stopped it or that it is paused, also when he asked before"""
  w.say("Which?", "judge.ask7", "str")
  w.step("run", "# @ada\nstop()")
  w.settle()
  w.step("run", "pause()")
  w.settle()
  w.say("And this?", "judge.ask9", "str")
  w.settle()
  told = [line["code"] for line in w.furb.did("run") if line["in"] == "judge"]
  assert [("stopped by a person" in one, "is paused" in one) for one in told] == [(True, False), (False, True), (False, True)], told

def copied(w):
  """A copy ends no agent that its source asked"""
  w.go("await consult(bool, 'Is it red?', 'judge')")
  w.step("set", "me.name, me.of = 'main-2', 'main'; [t.cancel() for t in running.values()]")
  w.settle()
  assert not w.furb.did("end"), w.furb.lines

prove("kits/agents", {
  waits: [('kind in ("pause", "stop")', 'kind == "pause"'), ('if "" in held else', 'if "" not in held else')],
  others: [(' if on or one["id"] in me.paused', ""), ('one["id"] != own', "1")],
  copied: ('vars(me).get("of") == of and ', ""),
  knows: ("itertools.islice(those, 3)", "those"),
  consults: [("and retire(who)", ""), ('vars(me).get("of") == of', 'me.name == "main"')],
  bounds: ("me.began.append(name)", "pass"),
  fails: [("      retire(got['name'])\n".replace("'", '"'), ""), ("me.name, me.by, me.deep, me.began = {got['name']!r}, ", "me.by, me.deep, me.began = ")],
  pauses: ("and not name:", "and name:"),
  steps: ("loop.call_later(1, pause)", "pass"),
  seeks: ("find.lower().split()", "()"),
  aside: ("say(await consult(str, question, fork()), \"@people\")", "return await consult(str, question, fork())"),
  gives: ("inspect.getsource(v) if inspect.isfunction(v) else ", ""),
  late: [("told += new", "pass"), (" and a.at <= loop.time() - 900", "")],
  rests: ("over := me.by and quiet", "over := quiet"),
}, furb=Furb)
