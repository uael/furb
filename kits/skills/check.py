"""The laws of the kit skills, each with its planted fault"""
import json
from kit import prove

def skill(name, about, text, more=""): return f"---\nname: {name}\ndescription: >\n  {about}\n  and more\n{more}---\n{text}\n"
CODE = "metadata:\n  furb: tone.py\n"
FILES = {".git/HEAD": "", ".agents/skills/tone/SKILL.md": skill("tone", "How to speak", "Speak low", CODE), ".agents/skills/tone/tone.py": "def low(text):\n  \"\"\"In small letters.\"\"\"\n  return text.lower()\n",
  "home/kits/far/skills/hail.v2/SKILL.md": skill("hail.v2", "How to greet", "Hail"),
  "home/.claude/skills/red/SKILL.md": skill("red", "About red", "Red is warm"), "home/.claude/skills/tone/SKILL.md": skill("tone", "Another", "Far away"),
  "home/.claude/skills/red/SKILL.local.md": "Red is far from here", "home/.pi/agent/prompts/tidy.md": "Tidy it", "home/.config/opencode/commands/team/look.md": "Look twice", ".opencode/skills/calm/SKILL.md": skill("calm", "How to rest", "Rest"),
  "home/.claude/commands/ship.md": "Ship it well", "home/.claude/commands/ship/beta.md": "Ship to some", "home/.claude/commands/ship.local.md": "Ship by sea", "home/.claude/skills/torn/SKILL.md": "---\nname: [\nText",
  "home/.claude/skills/duty/SKILL.md": skill("duty", "Whose duty", "Mine", "disable-model-invocation: true\n"),
  "home/.claude/settings.json": '{"enabledPlugins": {"plug@shop": true, "off@shop": false}}', "home/.claude/plugins/installed_plugins.json": '{"plugins": {"plug@shop": [{"installPath": "home/plug"}]}}',
  "home/.codex/config.toml": "[plugins]\n'tint@mart' = { enabled = true } # his\n[plugins.'dim@mart']\nenabled = false\n",
  **{f"home/.codex/plugins/cache/mart/{one}/1/skills/{one}/SKILL.md": skill(one, f"The {one} of Codex", "Paint") for one in ("tint", "dim")}}

def lists(w):
  """The list has the skills of the project, of the person and of his plugins, once each, and marks a broken one. One that its maker keeps out of it is found by a word"""
  past = w.past("first")
  for one in "tone: How to speak and more\n", "red: About red", "ship: Ship it well\n", "ship:beta: Ship to some", "hail.v2: How to greet", "tidy: Tidy it\n", "team:look: Look twice", "calm: How to rest", "torn: --- (broken: its head has no end)": assert one in past, one
  assert "Another" not in past and ":prompts:" not in past
  assert "duty" not in past and "duty: Whose duty" in w.go("print(await skills('whose'))")
  got = w.go("print(await skills('of codex'))")
  assert "The tint of Codex" in got and "The dim" not in got, got
  for name in "tomllib", "pip": w.put(f"home/.codex/{name}.py", "raise ImportError")
  w.put("home/.codex/config.toml", '[plugins."dim@mart"]\nenabled = true\n[half')
  for w.env["PYTHONPATH"] in "", str(w.folder / "home/.codex"): assert "The dim" in w.go("print(await skills('of codex'))")

def stands(w):
  """A skill that came behind a cut while a program ran, or by the first words of a session, stands there once when the new start comes, and its code runs. So does one of which a new memory hears with no cut"""
  w.put(".agents/skills/tone/SKILL.md", skill("tone", "How to speak", "Speak low" + ", and softly" * 60, CODE))
  w.do_bash = lambda *_: None
  for step in "await bash('sleep 9')", "forget()", "await skill('tone')", "=true", "stop()", "@Go on": w.go(step)
  assert w.log.count(None) == 2 and w.past().count("Speak low") == 1
  w.step("set", "me.anew = 1")
  w.go("say(low('ONE'))")
  assert w.log.count(None) == 3 and w.said[-1] == "one" and w.past().count("Speak low") == 1
  w.log.clear()
  w.born()
  w.say("Take $tone for it")
  while ids := [id for id in w.open if id[:5] != "reply"]: w.end(ids[-1])
  assert w.past().count("Speak low") == 1 and "It stands in" in w.past()

def asks(w):
  """Code of a project runs after a yes, which counts in each session and for what an agent makes of that code. Changed by others it needs another yes, for which no start waits. What an agent wrote needs none, and what a person turns on himself is his yes"""
  own, change = ".agents/skills/own/", "await write((await read('.agents/skills/tone/tone.py')).replace('{}', '{}'))\nawait skill('tone')\nprint('now', low('aB c'))"
  w.put(own + "SKILL.md", skill("own", "Mine", "Mine", CODE.replace("tone", "own")))
  w.go(f"await write('{own}own.py', 'def own(): return 40')\nawait write((await read('{own}own.py')).replace('40', '41'))\nawait skill('own')\nprint('now', own())")
  assert "now 41" in w.past() and not w.asked
  for step in change.format("lower", "upper"), "=true", "await write((await read('.agents/skills/tone/tone.py')).replace('upper', 'title'))": w.go(step)
  assert "now AB C" in w.past() and len(w.asked) == 1
  w.log.clear()
  w.born()
  w.go("@Go on")
  assert "now Ab C" in w.go("await skill('tone')\nprint('now', low('aB c'))") and len(w.asked) == 1
  w.put(".agents/skills/tone/tone.py", "def high(text): return text.upper()\n")
  w.put(".agents/skills/tone/SKILL.md", skill("tone", "How to speak", "Speak high", CODE))
  w.go("forget()")
  assert "Speak high" in w.past("first") and "Speak low" not in w.past() and len(w.asked) == 1
  w.go("await skill('tone')")
  assert "no person said yes" in w.go("=false") and len(w.asked) == 2 and "skill tone" not in w.heap.furb.kits
  w.go(change.format("high", "low"))
  assert len(w.asked) == 3
  w.go("=false")
  w.step("run", "await skill('tone')", "@ada")
  w.settle()
  assert len(w.asked) == 3 and "skill tone" in w.heap.furb.kits

def heavy(w):
  """Skills that take over 18,000 tokens together go off at the next start, the largest first, and so does one whose file is gone. The agent reads which"""
  for name, size in ("one", 36000), ("two", 20000), ("three", 100): w.put(f"home/.claude/skills/{name}/SKILL.md", skill(name, "Long", f"{name} " * (size // len(name))))
  for name in "three", "one", "two", "red": w.go(f"_ = await skill('{name}')")
  (w.folder / "home/.claude/skills/red/SKILL.md").unlink()
  w.go("forget()")
  past = w.past("first")
  assert w.heap.furb.me.skills == ["three", "two"] and "for name in ['red', 'one']: await skill(name, False)" in w.past("program") and "two two" in past and "one one" not in past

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
  w.say("And $red with $hail.v2")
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
  past = w.past("first-here")
  assert ", far149," in past and "plug:* (2)" in past and len(past) < 12500 and "far149: Far Far" in w.go("print(await skills('far149'))")

OWN = "LOW = 3\nasync def rows_of(path):\n  'The rows of a file, each with its number.'\n  return [*enumerate((await read(path)).lines, LOW)]\ndef once():\n  'One.'\n  return 1\ndef stays(): return 'here'\nprint(once())\nsay('a')"
def uses(w):
  w.put("a.txt", "one\n")
  w.go(OWN)
  for n in range(4): w.go(f"print({n}, await rows_of('a.txt'), stays())\nsay('{n}')")

def keeps(w):
  """A function that more than three replies called is asked about once, after a rest or at a cut, and not one that served once. Kept for the project it is a skill, which the next session finds and calls, with what it needs"""
  uses(w)
  assert "You built these" not in w.past()
  got = w.go("+241")
  assert "- rows_of(), 4: The rows of a file" in got and "- stays(), 4: no docstring" in got and "once()" not in got, got
  w.go("await keep_function('rows_of', 'Use when rows are wanted with their numbers.')\nanswer(None, [*asks][0])")
  w.step("done", w.last("ask"), None, None)  # as the daemon ends an ask that is answered
  w.go("say('b')")
  assert "You built these" not in w.go("+600") and "Kept rows_of() for this project" in w.past()
  w.log.clear()
  w.born()
  w.go("@Go on")
  assert "rows-of: Use when rows are wanted" in w.past("first") and "once" not in w.past("first")
  w.go("await skill('rows-of')\nprint('now', await rows_of('a.txt'))")
  assert "now [(3, 'one')]" in w.past() and not w.asked

def spreads(w):
  """One for all projects is a kit, which an agent reads from its start. What cannot stand alone is refused with the reason"""
  uses(w)
  for code, why in ("held_ = open\ndef rows_of(path):\n  'x'\n  return calls_\ncalls_ = [*map(str, range(900))]", "give it as an argument"), ("def rows_of(path): return 1", "has no docstring"): assert why in w.go(code + "\nawait keep_function('rows_of', 'Use when x.', everywhere=True)")
  w.go(OWN + "\nawait keep_function('rows_of', 'Use when rows are wanted.', everywhere=True)")
  w.go("+30")
  kit = w.folder / "home/kits/rows-of"
  assert "shown = true" in (kit / "kit.toml").read_text() and "LOW = 3" in (kit / "agent.py").read_text()

def leaves(w):
  """One that nobody called for 30 days leaves by itself and lies in dropped, unless git holds it. Each use counts anew"""
  w.go(OWN + "\nawait keep_function('rows_of', 'Use when rows are wanted.')")
  ledger, folder = w.folder / "home/kept.json", w.folder / ".agents/skills/rows-of"
  old = lambda: ledger.write_text(json.dumps({str(folder): 1}))
  def anew():
    w.log.clear()
    w.born()
    return w.go("@Go on") + w.go("say('x')")
  old()
  w.go("await skill('rows-of')")
  anew()
  assert folder.exists()
  old()
  anew()
  assert not folder.exists() and [*(w.folder / "home/dropped").glob("rows-of.*/SKILL.md")] and "nobody called for 30 days" in w.past()

def betters(w):
  """A kept function that failed or was written anew in a later session is looked at once the work rests. The better one takes its place only when a case fails with the old one and runs with the new one, and the next session has it. What a person wrote beside it stays, and he can take the change back"""
  def anew():
    while w.replies(): w.go("say('b')")
    w.log.clear()
    w.born()
    w.go("@Go on")
    brings()
  def brings():  # as the daemon does once a kit stands there
    if wide: w.step("set", f"load('first-of', {(w.folder / file).read_text()!r}, settings={{'shown': True}})")
  def loads(id, name): return brings(), ("on", None)
  w.do_kit = lambda id, name: loads(id, name)[1]
  BAD, GOOD = "def first_of(rows, at=0):\n  'The first of them.'\n  return rows[at]", "def first_of(rows, at=0, other=OTHER):\n  'The first of them, or other.'\n  return rows[at] if rows else other"
  GOOD = "OTHER = 'none'\n" + GOOD
  for wide, file in (False, ".agents/skills/first-of/first_of.py"), (True, "home/kits/first-of/agent.py"):
    w.go(f"{BAD}\nawait keep_function('first_of', 'Use when one is enough.', everywhere={wide})")
    brings()
    w.go(f"await write((await read({str(w.folder / file)!r})).append('def his(): return 7'))")
    ledger = w.folder / "home/kept.json"
    rows = ledger.read_text()
    if not wide: ledger.write_text("{}")  # another session keeps it while this one is at work
    anew()
    w.go("say('on')")
    ledger.write_text(rows)
    if not wide: w.go("await skill('first-of')")
    assert "You kept these" not in w.go("print(first_of([5]))\nsay('x')") + w.go("+241")
    w.go("first_of([])")
    got = w.go("say('y')") + w.go("+241")
    assert "- first_of(), failed in reply" in got, got
    w.go("answer(None, [*asks][0])")
    w.step("done", w.last("ask"), None, None)
    assert "You kept these" not in w.go("say('left')") + w.go("+600") and "- first_of(), called by " in w.heap.furb.kits["skills"]["BEFORE"]()
    w.go("first_of([])")
    assert "- first_of(), failed in reply" in w.go("say('y')") + w.go("+241")
    mend = "await mend_function('first_of', 'It takes none too', case=%r)"
    for code, why in (mend % "first_of([])", "Bind first_of anew"), (BAD + "\n" + mend % "first_of([])", "fails in this case"), (GOOD + "\n" + mend % "first_of([5])", "runs this case too"), *[(GOOD.replace("(rows, at=0, ", form) + "\n" + mend % "first_of([], 0)", "could not call") for form in ("(at=0, rows=(), ", "(rows, at, ", "(rows, *, at=0, ", "(rows, at=0, *, more, ")]: assert why in w.go(code), why
    kept_ = (w.folder / file).read_text()
    (w.folder / file).write_text(kept_ + "# his\n")
    assert "another one by now" in w.go(f"{GOOD}\n{mend % 'first_of([])'}")
    (w.folder / file).write_text(kept_)
    w.go(f"{GOOD}\n{mend % "assert first_of([]) == 'none'"}\nanswer(None, [*asks][0])")
    brings()
    w.step("done", w.last("ask"), None, None)
    assert "Mended first_of(): It takes none too" in w.past() and "You kept these" not in w.go("say('z')") + w.go("+600")
    text = (w.folder / file).read_text()
    assert "def his()" in text and text.count("def first_of") == 1 and "OTHER = 'none'" in text, text
    anew()
    if not wide: assert "first_of(rows, at=0, other='none')`: The first of them, or other." in w.go("await skill('first-of')")
    assert "now none 5" in w.go("print('now', first_of([]), first_of([5]))")
    before = max(one.name for one in (w.folder / "home/dropped").glob("first-of.*") if one.suffix != ".new")
    now_, back = (w.folder / file).read_text(), f"await unmend_function({str((w.folder / file).parent)!r}, {before!r})"
    (w.folder / file).write_text(now_ + "# late\n")
    assert "was changed again" in w.go(back) and (w.folder / file).read_text()[-5:] == "late\n"
    (w.folder / file).write_text(now_)
    (w.folder / file).with_name("more.txt").write_text("his")
    w.go(back)
    assert (w.folder / file).with_name("more.txt").read_text() == "his" and "Took back first-of" in w.past()
    brings()
    assert "IndexError" in w.go("first_of([])") and "def his()" in (w.folder / file).read_text()
    w.go(f"await drop_function({str((w.folder / file).parent)!r})")
    w.go("+30")

prove("kits/skills", {
  keeps: [("if n > 3 and", "if n > 0 and"), ("me.placed += [name for name, *_ in got] + ", "me.placed += "), ("      todo += its", "      its")],
  spreads: [("if not (doc :=", "if 0 and not (doc :="), ("shown = true", "shown = false"), ("and len(repr(it)) < 2000", "")],
  betters: [("if new or cut and n", "if new"), ("if new or cut", "if cut"), ("if not good and not why", "if 0"), ("if good and why", "if 0"), ("if load(path) != was: return", "if 0: return"), ("any(must and not was_", "any(0 and not was_"), ("for name in its(one)}", "for name in its(one) * 0}"), ("anew or _saw != {*kits}", "anew or _saw is None"), ("for one in its): return", "for one in []): return"), ("[one[:2] for one in has]", "0 * has"), (" + [key for new, _ in lacks.values() for key in new]", ""), ("  me.placed += _signs(folder)\n", ""), ("if one and one[1] in parts: rows", "if 0: rows"), ("for one in its: _puts", "for one in []: _puts"), ("load(head_).replace(old, new)", "load(head_)")],
  leaves: [("{**rows, **dict.fromkeys(its, time.time())}", "rows"), ("- 30 * 86400", "- 9e99")],
  finds: [("reverse=True", "reverse=False"), ('raise Refused(f"No skill', 'return (f"No skill')],
  notes: [(' + load(path[:-3] + ".local.md")', ""), ('if path.endswith(".local.md"): continue', "pass")],
  bound: [("if (room := room - len(row)) > 0", "if 1")],
  broken: [("bool(wrong)}\\n{text}", "0}\\n{text}")],
  lists: [(" and name not in hidden", ""), ('its.get("enabled") is True', "1"), ("tomllib.loads(text)", "{}"), ("for full in re.findall(", "for full in () and re.findall("), ('.replace("/", ":")', ""), (" .pi/agent", ""), ("(agent/|opencode/)?", "")],
  stands: ("tell(program.get() or", "print(program.get() or"),
  asks: [('hand.get()[:1] == "@"', "0"), ('("", "first")', '("",)'), ("_sign(code) in load(ALLOWED)", "load(ALLOWED)"), ("if was and _sign(was)", "if 0 and _sign(was)"), ('for that", ""', 'for that", code'), ("[old, text]", "[text, text]"), ('and "/skills/" in', 'and "/nowhere/" in')],
  says: [('("", "first")', '("first",)'), ('who[0] != "@" or not named', "not named")],
  both: ("async with _one", "if 1"),
  heavy: [("> 45000]", "> 9e9]"), ("me.skills.remove(name)", "pass"), ("if name not in found or", "if 0 or"), ("sizes = sorted((", "sizes = [*reversed(sorted((")],
}, files=FILES)
