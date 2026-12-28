"""The laws of the kit skills, each with its planted fault"""
from kit import prove

def skill(name, about, text, more=""): return f"---\nname: {name}\ndescription: >\n  {about}\n  and more\n{more}---\n{text}\n"
CODE = "metadata:\n  furb: tone.py\n"
FILES = {".git/HEAD": "", ".agents/skills/tone/SKILL.md": skill("tone", "How to speak", "Speak low", CODE), ".agents/skills/tone/tone.py": "def low(text):\n  \"\"\"In small letters.\"\"\"\n  return text.lower()\n",
  "home/kits/far/skills/hail/SKILL.md": skill("hail", "How to greet", "Hail"),
  "home/.claude/skills/red/SKILL.md": skill("red", "About red", "Red is warm"), "home/.claude/skills/tone/SKILL.md": skill("tone", "Another", "Far away"),
  "home/.claude/skills/red/SKILL.local.md": "Red is far from here",
  "home/.claude/commands/ship.md": "Ship it well", "home/.claude/commands/ship/beta.md": "Ship to some", "home/.claude/commands/ship.local.md": "Ship by sea", "home/.claude/skills/torn/SKILL.md": "---\nname: [\nText",
  "home/.claude/settings.json": '{"enabledPlugins": {"plug@shop": true, "off@shop": false}}', "home/.claude/plugins/installed_plugins.json": '{"plugins": {"plug@shop": [{"installPath": "home/plug"}]}}'}

def lists(w):
  """The list has the skills of the project, of the person and of his plugins, once each, and marks a broken one"""
  past = w.past("first")
  for one in "tone: How to speak and more\n", "red: About red", "ship: Ship it well\n", "ship:beta: Ship to some", "hail: How to greet", "torn: --- (broken: its head has no end)": assert one in past, one
  assert "Another" not in past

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
  assert "Speak high" in past and "Speak low" not in past and "def low" in past and len(w.asked) == 1

def stands(w):
  """A skill that came behind a cut while a program ran stands there once when the new start comes"""
  w.do_bash = lambda *_: None
  for step in "await bash('sleep 9')", "forget()", "await skill('tone')", "=true", "stop()", "@Go on": w.go(step)
  assert w.log.count(None) == 2 and w.past().count("Speak low") == 1

def asks(w):
  """Code of a project runs after a yes, which counts in each session and for what an agent makes of that code. Changed by others it needs another yes, for which no start waits. What an agent wrote needs none"""
  own, change = ".agents/skills/own/", "await write((await read('.agents/skills/tone/tone.py')).replace('{}', '{}'))\nawait skill('tone')\nprint('now', low('aB c'))"
  w.put(own + "SKILL.md", skill("own", "Mine", "Mine", CODE.replace("tone", "own")))
  w.go(f"await write('{own}own.py', 'def own(): return 40')\nawait write((await read('{own}own.py')).replace('40', '41'))\nawait skill('own')\nprint('now', own())")
  assert "now 41" in w.past() and not w.asked, w.asked
  for step in change.format("lower", "upper"), "=true", "me.trusts.clear()\n" + change.format("upper", "title"): w.go(step)
  assert "now AB C" in w.past() and "now Ab C" in w.past() and len(w.asked) == 1, w.asked
  w.put(".agents/skills/tone/tone.py", "def high(text): return text.upper()\n")
  w.go("forget()")
  assert "Speak low" in w.past("first") and len(w.asked) == 1
  w.go("await skill('tone')")
  assert "no person said yes" in w.go("=false") and len(w.asked) == 2 and "skill tone" not in w.heap.furb.kits

def heavy(w):
  """Skills that take over 30,000 tokens together go off at the next start, the largest first, and so does one whose file is gone. The agent reads which"""
  for name, size in ("one", 60000), ("two", 30000), ("three", 100): w.put(f"home/.claude/skills/{name}/SKILL.md", skill(name, "Long", f"{name} " * (size // len(name))))
  for name in "one", "two", "three", "red": w.go(f"_ = await skill('{name}')")
  (w.folder / "home/.claude/skills/red/SKILL.md").unlink()
  w.go("forget()")
  past = w.past("first")
  assert w.heap.furb.me.skills == ["two", "three"] and "one is off, since" in past and "red is off, since no file" in past and "two two" in past and "one one" not in past

def says(w):
  """One that a person names stands there before the model is asked, and the words of an agent turn none on"""
  w.say("Take $red for it", "judge")
  w.settle()
  assert not w.heap.furb.me.skills
  w.go("@Take $red for it, and /usr/bin/tone")
  assert any("Red is warm" in text for _, text in w.sent[-3:]) and "tone" not in w.heap.furb.me.skills
  assert "said yes to it: await skill('tone')" in w.go("@And $tone") and not w.asked

def both(w):
  """Two words at once bring each skill that they name once, before the model is asked"""
  w.say("Take $red")
  w.say("And $red with $hail")
  while ids := [id for id in w.open if id[:5] != "reply"]:
    assert not w.replies()
    w.end(ids[0])
  assert w.replies() and w.past().count("Red is warm") == 1 and w.past().count("Hail\n") == 1

def broken(w):
  """One that is turned on is read, also where a name takes what comes back, and a broken one says so, with its file and what is wrong"""
  got = w.go("_ = await skill('torn')")
  assert "torn/SKILL.md, is broken: its head has no end" in got and "Text" in got

def notes(w):
  """What is true of one machine alone comes with the skill beside which it stands, and is no skill of its own"""
  assert "Red is warm\n\nRed is far from here" in w.go("await skill('red')") and "Ship it well\n\nShip by sea" in w.go("await skill('ship')")
  assert "ship.local" not in w.past("first")

def finds(w):
  """Each word counts, the nearest one stands first, and none that fits is said"""
  got = w.go("print(await skills('red about speak'))")
  assert got.index("red: ") < got.index("tone: ") and "ship" not in got and "No skill is about 'zebra'" in w.go("await skills('zebra')") and "Refused: No skill rde" in w.go("await skill('rde')")

def bound(w):
  """The list has 3,000 tokens at most: far skills are names, those of a plugin a number, till asked for"""
  for n in range(150): w.put(f"home/.claude/skills/far{n}/SKILL.md", skill(f"far{n}", "Far " * 60, "x"))
  for name in "ab": w.put(f"home/plug/skills/{name}/SKILL.md", skill(name, "Far", "x"))
  w.go("forget()")
  past = w.past("first")
  assert ", far149," in past and "plug:* (2)" in past and len(past) < 12500 and "far149: Far Far" in w.go("print(await skills('far149'))")

prove("kits/skills", {
  finds: [("reverse=True", "reverse=False"), ('raise Refused(f"No skill', 'return (f"No skill')],
  notes: [(' + load(path[:-3] + ".local.md")', ""), ('if path.endswith(".local.md"): continue', "pass")],
  bound: [("if (room := room - len(row)) > 0", "if 1"), ("not find and name[", "find and name[")],
  broken: [("bool(wrong)}\\n{text}", "0}\\n{text}"), ('tell(program.get() or f"skill {name}", said) or ', "")],
  lists: [("found.setdefault(", "found.__setitem__("), ('.replace("/", ":")', "")],
  stands: ("if any(text in said", "if 0 and any(text in said"),
  turns: ("and foreign and", "and not foreign and"),
  asks: [('("", "first")', '("",)'), ("sign(first) in load(ALLOWED)", "load(ALLOWED)"), ('for that", ""', 'for that", code'), ("me.trusts.pop(old, old)", '""'), ("me.trusts.pop(old, old)", "old"), ("; await look()", ""), ('and "/skills/" in', 'and "/nowhere/" in')],
  says: [('("", "first")', '("first",)'), ('running["first skills"] =', 'running["skills"] ='), ('who[0] != "@" or not named', "not named")],
  both: ("async with _one", "if 1"),
  heavy: [("if room > 0 else f", "if 1 else f"), ("me.skills.remove(name)", "pass"), ("if name not in found}", "if 0}")],
}, files=FILES)
