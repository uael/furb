"""The laws of the kit skills, each with its planted fault"""
from kit import prove

def skill(name, about, text, more=""): return f"---\nname: {name}\ndescription: >\n  {about}\n  and more\n{more}---\n{text}\n"
CODE = "metadata:\n  furb: tone.py\n"
FILES = {".git/HEAD": "", ".agents/skills/tone/SKILL.md": skill("tone", "How to speak", "Speak low", CODE), ".agents/skills/tone/tone.py": "def low(text):\n  \"\"\"In small letters.\"\"\"\n  return text.lower()\n",
  "home/kits/far/skills/hail/SKILL.md": skill("hail", "How to greet", "Hail"),
  "home/.claude/skills/red/SKILL.md": skill("red", "About red", "Red is warm"), "home/.claude/skills/tone/SKILL.md": skill("tone", "Another", "Far away"),
  "home/.claude/skills/red/SKILL.local.md": "Red is far from here",
  "home/.claude/commands/ship.md": "Ship it well", "home/.claude/commands/ship.local.md": "Ship by sea", "home/.claude/skills/torn/SKILL.md": "---\nname: [\nText",
  "home/.claude/settings.json": '{"enabledPlugins": {"plug@shop": true, "off@shop": false}}', "home/.claude/plugins/installed_plugins.json": '{"plugins": {"plug@shop": [{"installPath": "home/plug"}]}}'}

def lists(w):
  """The list has the skills of the project, of the person and of his plugins, once each, and marks a broken one"""
  past = w.past("first")
  assert "'tone': 'How to speak and more" in past and "Another" not in past and "'red': 'About red" in past and "'ship': 'Ship it well'" in past and "'hail': 'How to greet" in past, past
  assert "'torn': '" in past and "broken: its head has no end" in past, past

def turns(w):
  """A skill that is on is read, its code runs after a yes, and both are there after a compact, as the file is by then"""
  w.go("await skill('tone')")
  assert w.asked and "low" not in w.heap.furb.kits.get("skill tone", {})
  assert "Speak low" in w.go("=true")
  w.go("print(low('ABC'))")
  assert "abc" in w.past()
  w.put(".agents/skills/tone/SKILL.md", skill("tone", "How to speak", "Speak high", CODE))
  w.go("forget()")
  past = w.past()
  assert "Speak high" in past and "Speak low" not in past and "def low" in past and len(w.asked) == 1, past

def stands(w):
  """A skill that came behind a cut while a program ran stands there once when the new start comes"""
  w.do_bash = lambda *_: None
  for step in "await bash('sleep 9')", "forget()", "await skill('tone')", "=true", "stop()", "@Go on": w.go(step)
  assert w.log.count(None) == 2 and w.past().count("Speak low") == 1, w.past()

def asks(w):
  """Code of a project that changed since the yes of a person runs only after another yes"""
  turns(w)
  w.put(".agents/skills/tone/tone.py", "def high(text): return text.upper()\n")
  w.go("await skill('tone')")
  assert len(w.asked) == 2 and "high" not in w.heap.furb.kits["skill tone"], w.asked
  assert "Speak high" in w.go("=false") and "high" not in w.heap.furb.kits["skill tone"]

def ends(w):
  """One that is off is gone after a compact, with its code"""
  turns(w)
  w.go("await skill('tone', False)")
  w.go("forget()")
  assert "Speak high" not in w.past() and "def low" not in w.past(), w.past()

def heavy(w):
  """Skills that take over 30,000 tokens together go off at the next start, the largest first, and the agent reads which"""
  for name, size in ("one", 60000), ("two", 30000), ("three", 100): w.put(f"home/.claude/skills/{name}/SKILL.md", skill(name, "Long", f"{name} " * (size // len(name))))
  for name in "one", "two", "three": w.go(f"_ = await skill('{name}')")
  w.go("forget()")
  past = w.past("first")
  assert w.heap.furb.me.skills == ["two", "three"] and "one is off, since" in past and "two two" in past and "one one" not in past, w.heap.furb.me.skills

def beside(w):
  """One that is turned on while a start brings those that are on is not brought twice"""
  for name in "red", "ship": w.go(f"_ = await skill('{name}')")
  assert "brought 2" in w.go("print('brought', len((await asyncio.gather(kits['skills']['_on_again'](), skill('hail')))[0]))"), w.past()

def says(w):
  """One that a person names stands there before the model is asked, and the words of an agent turn none on"""
  w.say("Take $red for it", "judge")
  w.settle()
  assert not w.heap.furb.me.skills
  w.go("@Take $red for it, and /usr/bin/tone")
  assert any("Red is warm" in text for _, text in w.sent[-3:]) and "tone" not in w.heap.furb.me.skills, w.sent[-3:]

def both(w):
  """Two words at once bring each skill that they name once, before the model is asked"""
  w.say("Take $red")
  w.say("And $red with $hail")
  while ids := [id for id in w.open if id[:5] != "reply"]:
    assert not w.replies(), w.open
    w.end(ids[0])
  assert w.replies() and w.past().count("Red is warm") == 1 and w.past().count("Hail\n") == 1, w.past()

def broken(w):
  """One that is broken says so when it is turned on, with its file and what is wrong"""
  got = w.go("await skill('torn')")
  assert "torn/SKILL.md, is broken: its head has no end" in got and "Text" in got, got

def notes(w):
  """What is true of one machine alone comes with the skill beside which it stands, and is no skill of its own"""
  assert "Red is warm\n\nRed is far from here" in w.go("await skill('red')") and "Ship it well\n\nShip by sea" in w.go("await skill('ship')"), w.past()
  assert "ship.local" not in w.past("first"), w.past("first")

def finds(w):
  """Each word counts, the nearest one stands first, and none that fits is said"""
  got = w.go("print(await skills('red about speak'))")
  assert got.index("red: ") < got.index("tone: ") and "ship" not in got and "No skill is about zebra" in w.go("await skills('zebra')"), got

def bound(w):
  """The list has 3,000 tokens at most and names each skill, and one without words there says them when it is asked for"""
  for n in range(150): w.put(f"home/.claude/skills/far{n}/SKILL.md", skill(f"far{n}", "Far " * 60, "x"))
  w.go("forget()")
  past = w.past("first")
  assert "'far149': ''," in past and "'tone': 'How" in past and len(past) < 14000 and "far149: Far Far" in w.go("print(await skills('far149'))"), len(past)

prove("kits/skills", {
  finds: ("-fits[name]", "0"),
  notes: [(' + load(path[:-3] + ".local.md")', ""), ('if path.endswith(".local.md"): continue', "pass")],
  bound: ('if room > 0 else ""', ""),
  broken: ("bool(wrong)}\\n{text}", "0}\\n{text}"),
  lists: ("found.setdefault(", "found.__setitem__("),
  stands: ("if any(text in said", "if 0 and any(text in said"),
  turns: ("and foreign and", "and not foreign and"),
  ends: ("me.skills.remove(name)", "pass"),
  asks: [("me.trusts.get(name) != code", "name not in me.trusts"), ('else: code = ""', "else: pass")],
  says: [('running[own := f"first skills{next(_count)}"] =', "_, own ="), ('who[0] != "@" or not named', "not named")],
  both: ('f"first skills{next(_count)}"', '"first skills"'),
  heavy: ("if room > 0 else f", "if 1 else f"),
  beside: ("in [*me.skills]]", "in me.skills]"),
}, files=FILES)
