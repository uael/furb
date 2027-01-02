"""The laws of the kit agents, each with its planted fault"""
import os
from kit import prove

class Furb:
  machines = []
  def __init__(self): self.lines, self.stand, self.held = [], [], {"3"}
  def __call__(self, line):
    self.lines.append(line)
    if line["do"] == "send" and line["in"] == getattr(self, "lost", ""):
      self.lost = ""  # gone
      raise Exception(f'no session is named "{line["in"].partition("@")[0]}"')
    row = {"id": "1", "top": "/near", "name": "red", "does": "works", "since": 0, "last": 5, "by": "main", "model": "opus/high", "cost": 1.5, "why": "", "question": "", "first": "Paint the door", "said": None}
    if line["do"] == "begin":
      far = line["folder"] == "/far/wing"  # a worktree, whose agents bear its folder for those elsewhere
      self.stand.append(row | {"name": line["name"] + "2", "by": "7", "tree": line["folder"] if far else ""})
      return self.stand[-1] | {"name": line["name"] + "2" + "@wing" * far}
    if line["do"] == "run" and "1/0" in line["code"]: raise Exception("ZeroDivisionError")
    if line["do"] == "settings": return {"machines": self.machines}
    if line["do"] == "send": return "c0de"
    if line["do"] == "run" and "a.code" in line["code"]: return self.says
    if line["do"] == "run": (self.held.discard if "resume()" in line["code"] else self.held.add if "pause()" in line["code"] else id)(line["in"])
    if line["do"] == "models": return [{"name": "gone", "why": "no account"}, *({"name": f"router/maker/long-name-{n}", "by": "router"} for n in range(400)), {"name": "opus", "by": "own"}]
    if line["do"] == "sessions":
      rows = row, row | {"id": "2", "top": "/far", "name": "blue", "does": "waits", "why": "cargo test", "last": 9000, "first": "Paint the wall"}, row | {"id": "3", "name": "green"}
      return [one | {"does": "paused"} if one["id"] in self.held else one for one in [*rows, *self.stand]]
  def did(self, do): return [line for line in self.lines if line["do"] == do]

def consults(w):
  """One that is consulted begins, answers and ends, and a copy knows its source"""
  w.go("print(await consult(bool, 'Is it red?', fork()))")
  [begun] = w.furb.did("begin")
  assert begun["copy"] == ["main", None] and w.asked[0][2] == "Is it red?" and not w.furb.did("end")
  w.step("set", "me.name = 'red-door'")
  assert "True" in w.go("=true") and w.furb.did("end")[0]["in"] == "main-copy2" and not w.heap.furb.me.began

def fails(w):
  """An agent whose first program fails is asked nothing and ends, and who began it reads why. One that begins reads its own name, and in another worktree by which id it reaches who began it"""
  got = w.go("print(await consult(bool, 'Is it red?', start_agent('judge', first='1/0')))")
  assert "ZeroDivisionError" in got and not w.asked and w.furb.did("end")[0]["in"] == "judge2" and not w.heap.furb.me.began
  assert "judge" in w.go("print(await start_agent('judge', first='x = 1'))") and "me.name, " in w.furb.did("run")[-1]["code"]
  assert "log2@wing" in w.go("me.cwd = '/far/wing'\nprint(await start_agent('log'))") and "= 'log2', '7', 1," in w.furb.did("run")[-1]["code"]

def far(w):
  """A command on another machine runs in the files of now, one at a time in each agent there, which stays for the next and takes the place of no agent. Its code raises as here, and one that a person there has to allow says so once"""
  w.furb.says = "0\nbuilt\n"
  got = w.go("await bash('git init -q')\nboth = bash_at('box', 'make'), bash_at('box', 'test')\nprint(await asyncio.gather(*both), await bash_at('box', 'more'))")
  assert got.count("built") == 3 and len(w.furb.did("begin")) == 2 and not w.heap.furb.me.began and "git read-tree --reset -u" in w.furb.did("run")[-1]["code"], got
  w.furb.says = "4\nno\n"
  assert "make, exit 4 at box" in w.go("await bash_at('box', 'make')")
  assert len(w.furb.did("begin")) == 2
  assert [*map(len, w.heap.furb.me.there.values())] == [2]
  w.furb.lost = next(iter(w.heap.furb.me.there.values()))[-1]
  assert "make, exit 4 at box" in w.go("await bash_at('box', 'make')") and [*map(len, w.heap.furb.me.there.values())] == [1] and len(w.furb.did("begin")) == 2, w.past()
  done, w.do_furb = w.do_furb, lambda id, line: None if line["do"] == "run" else done(id, line)
  w.go("a = start(lambda: bash_at('box', 'sudo make'))")
  w.go("+400")
  w.furb.stand = [one | {"does": "asks", "question": "May it run?"} for one in w.furb.stand]
  for _ in range(3): w.go("+70")
  assert w.past("agents").count("May it run?") == 1, w.past("agents")

def full(w):
  """A command with no machine named runs on the one with the most cores free, and says how full this one was"""
  w.put("bin/uptime", "#!/bin/sh\necho up, load averages: 48,55 50,01")
  w.go("await bash('git init -q; chmod +x bin/uptime')")
  w.furb.machines, w.furb.says = ["box", "mini"], "0\nup, load average: 0.10, 0.2\n64\n"
  run = "print([(await bash_at('', 'PATH=$PWD/bin:$PATH; uptime')).path])"
  got = w.go(run)
  assert "box: PATH" in got and " cores here " in got, got
  w.furb.says = "0\nup, load average: 900.10, 0.2\n64\n"
  assert "cores here" not in w.go(run.replace(".path", "")) and "48,55" in w.past()
  assert sum("git read-tree" in one["code"] for one in w.furb.did("run")) == 1  # asking its load lays none
  w.furb.says, w.heap.furb.kits["agents"]["_LOAD"] = "3\nno\n", "exit 3"
  assert "48,55 50,01" in w.go("print('' + " + run[7:-7] + ")"), w.read  # and with no load of any it runs here

def bounds(w):
  """Of those that an agent began twelve stand at once and no more, and one that ended makes room. One that may begin none reads who can"""
  w.go("me.cwd = '/far/wing'")
  for count in 12, 13:
    got = w.go("await asyncio.gather(*[start_agent(f'a{n}') for n in range(20)], return_exceptions=True)")
    assert len(w.furb.did("begin")) == count and "No more agents" in got
    w.furb.stand[0]["tree"] = "/far/swing"  # one of its name in a folder that only ends so
  w.step("set", "me.by, me.deep = 'main', 9")
  assert "Ask main to begin one" in w.go("await start_agent('b')") and len(w.furb.did("begin")) == 13
  assert "Ask blue (2) to begin one" in w.go("me.by = '2'\nawait start_agent('b')")  # of another worktree it knows the id alone

def pauses(w):
  """A pause of an agent holds those that it began, and its end lets them go on"""
  for one in "await start_agent('judge')", "/pause()", "/resume()": w.go(one)
  assert [line["code"] for line in w.furb.did("run")][1:] == ["pause()\n", "resume()\n"]

def others(w):
  """One act pauses each other agent of each project, one more wakes those alone that it held, and one that reaches nobody says so"""
  w.env["FURB_SESSION"] = "1"
  assert "blue@far: paused" in w.go("print(await pause_others())") and w.furb.held == {"2", "3"}
  assert "No other agent is left" in w.go("await pause_others()")
  assert "blue@far: goes on" in w.go("print(await pause_others(False))") and w.furb.held == {"3"}

def seeks(w):
  """Words of a work find who has it, and on what he waits"""
  got = w.go("/agents('wall')")
  assert "blue waits (cargo test) for" in got and "red" not in got
  w.furb.stand = [{"id": f"o{n}", "top": "/near", "name": f"old{n}", "does": "ended", "since": 0, "last": 9999 + n, "by": "main", "model": "opus", "cost": 0, "why": "", "question": "", "first": "wall", "said": None} for n in range(40)]
  got = w.go("print(await agents('wall'))")
  assert got.index("blue") < got.index("old39") and "old9 " not in got and "11 more" in got, got

def aside(w):
  """A question aside goes to a copy, and its answer to the people alone"""
  w.go("/btw('What is red?')")
  w.go('="A color"')
  assert w.said == ["A color"] and "A color" not in w.past() and "What is red?" not in w.past()

def gives(w):
  """Functions and values reach another agent as code"""
  w.go("def twice(x): return x * 2\n\ncases = [1, 2]\ngive('judge', twice=twice, cases=cases)")
  assert w.furb.did("run")[0]["code"] == "def twice(x): return x * 2\n\ncases = [1, 2]\n"

def late(w):
  """A command that runs long is told once, also when the session goes over to a newer furb, with the place of what it wrote, and no short one beside it"""
  w.do_bash = lambda *_: None
  w.go("a = bash('sleep 9999')\nloop.call_later(1790, bash, 'date')")
  got = w.go("+1900")
  assert "jobs/bash" in got and ", bash" not in got
  w.end(w.last("bash"), ["$ date", "", 0])
  w.go("print('I wait', 'for it')")
  assert "jobs/bash" not in w.go("+4000")
  del w.do_bash
  for one in "say('Yes')", "me.anew = 1", "@Go on": w.go(one)
  w.go("+4000")
  assert w.log.count(None) == 2 and w.past("agents").count("jobs/bash") == 1

def rests(w):
  """One that an agent began ends after an hour with nothing to do, but with a job, an open question or no such hour set it stays, as one of a person does. One that is opened again begins that hour anew"""
  w.do_bash = lambda *_: None
  w.go("a = bash('sleep 9000')\npause()")
  w.go("+9000")
  w.end(w.last("bash"), ["$ sleep 9000", "", 0])
  w.go("+9000")
  assert not w.furb.did("end")
  for one in "/resume()", "me.by = 'main'\nsay('Yes')", "@Go on", "say('Yes')", "+3000": w.go(one)
  assert not w.furb.did("end")
  for step in "me.jobs = {1: {'due': 1}}", "me.jobs, me.q = {}, ask(str, 'Which?', '@people')", "stop(me.q); start(lambda: setattr(me, 'q', ask(int, 'How many more?', '@people')))", "stop(me.q); kits['agents']['settings']['rest'] = 0":
    w.go(step + "\nsay('Yes')")
    w.go("+9000")
    assert not w.furb.did("end"), step
  w.go("kits['agents']['settings']['rest'] = 3600\nsay('Yes')")
  for _ in range(5): w.now += 9000; w.step("clock"); w.settle()  # each time it was closed, and an ask opens it
  assert not w.furb.did("end")
  w.go("+9000")
  assert len(w.furb.did("end")) == 1

def knows(w):
  """It knows from its start its machine and the first models of each account"""
  w.go("forget()")
  past = w.past("first")
  assert "known_models = ['opus', 'router/maker/long-name-399', 'router" in past and "gone" not in past and os.uname().sysname in past
  assert past.count("name-39") < 4 and "name-377" in w.go("await models('377')")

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
  assert [("stopped by a person" in one, "is paused" in one) for one in told] == [(True, False), (False, True), (False, True)]

def copied(w):
  """A copy ends no agent that its source asked"""
  w.go("await consult(bool, 'Is it red?', 'judge')")
  w.step("set", "me.name, me.of = 'main-2', 'main'; [t.cancel() for t in running.values()]")
  w.settle()
  assert not w.furb.did("end")

def named(w):
  """A further session of a folder hears that it has no name at the first and the fourth words of its person. main and one that an agent began never do"""
  assert "no name yet" not in w.go("me.name, me.spoke = 'main2', 0")
  assert ["no name yet" in w.go(one) for one in [*["@Hello"] * 4, "me.spoke, me.by = 0, 'main'", "@Hello"]] == [True, False, False, True, False, False]

prove("kits/agents", {
  named: [("me.spoke in (1, 4, 12)", "True"), (" and not me.by", ""), ("main\\d+", "main\\d*")],
  waits: [('kind in ("pause", "stop")', 'kind == "pause"'), ('if "" in held else', 'if "" not in held else')],
  others: [(' if on or one["id"] in me.paused', ""), ('one["id"] != own', "1")],
  copied: ('vars(me).get("of") == of and ', ""),
  knows: ("[*those][:3]", "those"),
  far: [("  if name in me.began: me.began.remove(name)  #", "  #"), ("if name: free.append(name)", "0"), ("while True", "for _ in '1'"), ('one["does"] == "asks"', "0"), ("return tell(", "tell("), ("free.pop() if old", "free[0] if old"), ("if not (old and", "if True or not (old and"), ("if code != \"0\"", "if 0")],
  consults: [("and retire(who)", ""), ('vars(me).get("of") == of', 'me.name == "main"')],
  full: [("max(busy, key=", "min(busy, key="), ("not (machine := max", "0 and not (machine := max"), ('if files else ""', 'if 1 else ""'), (', default=""', "")],
  bounds: [("me.by and me.deep", "0 and me.deep"), ('one["id"] == me.by', "0"), ("me.began + _new)", "me.began)"), (' if any(who == one["name"] or who.partition("@")[0] == one["name"] and f"{one.get(\'tree\') or one[\'top\']}/".endswith(f"/{who.partition(\'@\')[2]}/".replace("//", "/")) for one in open_)', ""), ("one.get('tree') or ", ""), ('f"/{who.part', 'f"{who.part')],
  fails: [('    retire(got["name"])\n', ""), ("me.name, me.by", "_, me.by"), ("got['by'] if far else ", ""), ("= {own!r}", "= {got['name']!r}")],
  pauses: ("and not name:", "and name:"),
  seeks: [("find.lower().split()", "()"), ('one["does"] == "ended", ', ""), ("found[:30]", "found"), ("bool(one['why'])", "0")],
  aside: ("say(await consult(str, question, fork()), \"@people\")", "return await consult(str, question, fork())"),
  gives: ("inspect.getsource(v) if inspect.isfunction(v) else ", ""),
  late: [("me.long += new", "pass"), ("me.long", "hooks['long']"), (" and a.at <= loop.time() - 900", "")],
  rests: [("not waits", "not runs"), (' or a.id[:3] == "ask"', ""), ("over := me.by and 0 <", "over := 0 <"), (' and not any(job["due"]', ' and not any(0 and job["due"]'), ('0 < settings["rest"] <= quiet', 'settings["rest"] <= quiet'), (" and loop.time() < due + 60", "")],
}, furb=Furb)
