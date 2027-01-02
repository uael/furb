"""The laws of the kit compact, each with its planted fault"""
import random, re
import engine
from kit import prove

def chosen(w, pins="", text="The number is 42"):
  *_, id = w.state["asks"]
  w.go(f"say('so')\nanswer({(text + f'{chr(10)}pin: {pins}' * bool(pins))!r}, {id!r})")

def used(w, n, window=1000000, work="print('work', 'done')"):
  w.step("set", f"me.used, me.window = {n}, {window}")
  w.go(work)

def once(w):
  """While a program waits for hours its past is cut each time that it grew too long. A question that somebody stopped comes again once it grew by a sixth, and what was asked before a cut counts for nothing."""
  w.do_bash = lambda *_: None
  w.go("await bash('sleep 9000')")
  used(w, 260000)
  chosen(w)
  w.go("@Go on")
  used(w, 260000)
  assert not w.state["asks"]
  used(w, 310000)
  w.go(f"stop({w.state['asks'][0]!r})")
  used(w, 340000)
  assert not w.state["asks"]
  used(w, 370000)
  chosen(w, text="The door is blue")
  assert "The door is blue" in w.past() and "work done" in w.past() and w.log.count(None) == 1
  for n in 90000, 90000, 290000: used(w, n)
  assert w.state["asks"]

def goes_on(w):
  """What came beside the question is asked again after the cut, and a first try to answer it that broke stands in no past"""
  used(w, 260000)
  w.go("print('again', 'more')")
  w.go("late = ask(str, 'Go?')")
  w.say("Go?", late := w.last("ask"), "str")
  w.go(f"answer('Left', {late!r})")
  w.go(f"answer(42, {w.state['asks'][0]!r})")
  assert "is no answer" in w.past()
  chosen(w)
  assert w.replies() and "again more" in w.read and "a person a say()" in w.read and "is no answer" not in w.past()
  assert "Left" in w.past(late) and "Go?" not in w.past(late) and "is cut now" not in w.past()

def finds(w):
  """After /clear nothing of before is in the past, and what it seeks there is not hidden by the question about it, nor by its own search. One text in several rows comes once, and one that stands in front of it not again"""
  asked, texts = [], ["Blue it is", *["a" * 900 + "blue"] * 2, "blue sky"]
  w.go("@Blue it is")
  w.do_furb = lambda id, line: ({"rows": asked.append(line["before"]) or [{"row": n} for n in range(4)]} if line["do"] == "find" else {"who": "@ada" * (line["row"] != 2), "name": "bash7", "text": texts[line["row"]]}, None)
  got = w.go("print(await past('Blue'))")
  assert 0 < got.count("aaa") < 101 and "bash7: a" in got and "@ada: blue sky" in got and "Blue it is" not in got, got
  w.go("/clear()")
  assert "Blue" not in w.past() and "past('words') finds what was before" in w.past("past") and "def past(" in w.past("first")
  assert [more for who, _, *more in w.told if who == "past"] == [[True]]
  w.go("@Which color?")
  w.go("later = 1")
  row = w.heap.loop.row
  w.step("set", "me.anew = 1")
  w.go("later = 2")
  w.go("await past('Blue')")
  assert asked[0] is None and 0 < (asked[-1] or 0) <= row
  w.step("set", "load('slow', 'async def FIRST(): yield (await bash(\"true\")) and None')")
  w.kits["slow"], engine.KITS["slow"] = w.folder / "slow", "async def FIRST(): yield (await bash('true'))[:0]"
  w.put("slow/kit.toml", "")
  for later in 1, 0:  # what he does in a start waits for its end
    w.go("say('Good')")
    w.step("set", "me.anew = 1")
    w.say("Green it is")
    w.step("run", "clear()", "@ada")
    if later: w.say("Red it is")
    w.settle()
    assert ["Green it is" in w.past(), "Red it is" in w.past(), w.replies()] == [0, later, later]

def heavy(w):
  """The names that cross stand in the past after a cut. Once all together are large, the largest end and are told when nothing named them at two cuts: no text that stays, no pin, no class and no program since the last one. Used or bound anew one counts from new, and a small one stays"""
  w.go("suite = bash('printf %1600000s q')\nawait suite")
  w.go("price = 4\nfar, near, big, data, kept = ('x' * 1600000 for _ in range(5))\nme.pinned = ['print(kept[-1:], 1)']\nsmall = 'y' * 3000\nclass cut: at = lambda: [*(big[n] for n in (0, 1))] + ['" + "z" * 30000 + "']\nforget()")
  assert "price = 4\nfar: str  # 1600000 long" in w.past("first")
  for n in range(2): w.go("print(data[0])\nforget((), 'The rest stands in near')")
  assert "Nothing named 1 names at two cuts, so they are ended: far" in w.past("past") and "False True x x" in w.go("print('far' in globals(), 'ke' + 'pt' in globals(), near[0], cut.at()[0])")
  assert "q stands" in w.go("print(suite.result()[-1:], 'stands')")
  w.go("far = 'z' * 1600000")
  w.go("@Go on with data")
  for at in "ab":
    for n in range(21): w.go(f"print({at!r}, {n})")
    w.go("forget()")
    assert "z" in w.go("await bash('true')\nprint(far[0])")
  assert "xy" in w.go("print(data[0] + small[0])")

def many(w):
  """Of thousands of names a cut looks for as many as one step can, the largest first"""
  w.go("globals().update({f'n{n}': str(n) * 200 for n in range(6000)}, words=[f'w{n}' for n in range(100000)])")
  for _ in range(2): w.go("forget()")
  assert "False True" in w.go("print('n5998' in globals(), 'n3000' in globals())")

def keeps(w):
  """What it names stays word for word or is named where it finds no room, what a person wants kept is in the question, and a kit that fails there is told"""
  w.step("set", "load('bad', 'def BEFORE(): return 1/0')")
  w.go("@Go on")
  part = w.name()
  w.say("Take the red one", "judge about a.py")
  part += " " + w.name()
  w.say("Is it red?", "Mend the shed.ask7", "str")
  part += " " + w.name()
  w.go("answer('Yes', 'Mend the shed.ask7')")
  for one in "ab": w.step("say", "judge about a.py", one * 20000)
  for one in "print('heard')", "for n in range(9): print('cd' * 19000, n)", "print('all', 'here')": w.go(one)
  large, small = [[who for who, text in w.heap.furb.history if one in text][-1] for one in ("cdcd", "all here")]
  w.go("/compact('the color')")
  assert "This must stay: the color" in w.past("ask") and "ZeroDivisionError" in w.past("kit bad")
  w.go("/compact('the size')")
  chosen(w, f"{part} {small} {large}")
  assert "all here" in w.past() and "Take the red one" in w.past("judge") and "Said after that: the size" in w.past() and f"finds them: {[large]}" in w.past("past") and "cdcd" not in w.past() and "Is it red?" in w.past("answered Mend the shed.ask7")
  w.say(blue := "Is it blue? " * 3000, "Mend the shed.ask8", "str")
  for one in "later = 1", "/compact()": w.go(one)
  chosen(w)
  assert "Is it red?" not in w.past() and blue in w.past("Mend the shed.ask8")

def people(w):
  """Of the words of people the newest stay, those that came while it was asked, and each that it names, and neither a year of them nor a job that tells often fills a past. What an agent said stays by any name, the newest at any length. Of images six stay, that of an open question and the newest, and of an older one its name"""
  w.load("compact", engine.KITS["compact"], start=100000)
  w.go("@Never push on a Friday")
  rule = w.name()
  w.say(red := "[image red.png]\n" + "Which red? " * 900, "@ada.ask6", "str")
  for n in range(70): w.go(f"@Word {n} " + "x" * 2000)
  for n in range(8): w.go(f"@[image a{n}.png]")
  w.go("for n in range(40): tell('job1', f'{n} ' * 700)")
  for n in range(30): w.step("say", "judge", f"Part {n} " * 200)
  w.go("for n in range(12): tell('job2', 'All is calm. ' * 60)\ntell('job2', 'Fire')\ntell('job2', 'All is calm. ' * 60)")
  for n in range(12): w.step("say", "worker2", f"Finding {n}")
  words = {"judge about src/log.rs:12": "It leaks", "task2": "Both hold", "programmer about main.ask5": "It is blue"}
  for one in words.items(): w.step("say", *one)
  w.go("tell('job3', 'So' * 14000)")
  w.go("later = 1")
  w.go("/compact()")
  assert int(re.search(r"newest (\d+),\d+ tokens of work", w.past("ask"))[1]) < 57  # their words take of its room
  late = ["Late a " + "z" * 7000, "Late b " + "z" * 7000]
  for one in late: w.say(one)
  chosen(w, rule)
  his, job = w.past("@ada"), w.past("job1")
  assert "Friday" in his and red in w.past("@ada.ask6") and all(one in his for one in late) and "Word 1 " not in his and len(his) < 36000 and his.count("[image ") == 6 and "(image a0.png)" in his and "39 39" in job and len(job) < 25000
  assert re.sub("(All is calm. )+", "calm ", w.past("job2")).split("\n")[:4] == ["calm ", "Fire", "It stands in job2", ""] and "Finding 0" in w.past("worker2") and "Part 29" in w.past("judge") and len(w.past("judge")) < 25000
  assert "SoSo" in w.past("job3") and all(text in w.past(who) for who, text in words.items())

def named(w):
  """A long message of a person is whole under its name, also where a cut left only its two ends in the row"""
  w.go("@start " + "word " * 4000 + "end")
  name = w.name()
  used(w, 260000)
  chosen(w)
  w.go("later = 1")
  assert w.log.count(None) == 2 and "start word" in w.past() and "word " * 2000 not in w.past() and "True" in w.go(f"print({name} == 'start ' + 'word ' * 4000 + 'end')")

def pins(w):
  """What it pins runs at each start until the next cut and shows what is so then, beside a line that fails, one that is no Python and one that never ends. A long message of a person stays whole by its name, no start is filled by pins, and /clear ends them"""
  w.put("a.py", "def one():\n  return 'old one'\ndef two():\n  return 'old two'\n")
  w.go("@Say why " + "x" * 9000 + " always")
  his = w.name()
  for n in range(5): w.go(f"@Word {n} " + "y" * 7000)
  w.go("def todo(): return 'mend the ' + 'door'")
  w.go("/compact()")
  w.put("a.py", "def one():\n  return 'new one'\ndef two():\n  return 'new two'\n")
  chosen(w, f"{his} (his why)", 'It is red\npin: await read("a.py", defined("two"))\npin: 1 / 0\npin: await asyncio.sleep(9000)\npin: print("still", "here")\npin: def\npin: reply999\npin: todo()\npin: line = history = 0\npin: await bash("echo a quick look")' + f"\npin: {his}\npin: {his}[:3] + '-so'")
  for one in "later = 1", "+30": w.go(one)
  past = w.past()
  holds = {one: one in past for one in ("new two", "ZeroDivisionError", "TimeoutError", "still here", "x" * 9000, "no Python: ['def', 'reply999']", "mend the door", "echo a quick look", "It is red", "Say-so")} | {f"no {one}": one not in past for one in ("new one", "old two")}
  assert all(holds.values()), holds
  w.go("/compact()")
  now = w.past("ask").rpartition("Pinned now, and gone")[2].split("Your last files")[0].split("The largest parts")[0]
  assert 'defined("two")' in now and f"pin such a line: {his};" not in now and now.count(his) == 1, now
  chosen(w, text='pin: for n in range(9): print(str(n) * 30000)\npin: print("no", "room")')
  w.go("later = 1")
  assert "No room is left" in w.past() and "no room" not in w.past() and "new two" not in w.past()
  for one in "/clear()", "later = 1": w.go(one)
  assert "No room is left" not in w.past() and "no room" not in w.past()

def long(w):
  """A past that the model refuses as too long is cut without a question"""
  w.go("print('x' * 30000)")
  for n in range(12): w.go(f"print('{chr(97 + n)}' * 30000)")
  w.end(w.last(), None, "too long: 1,200,000 tokens")
  w.settle()
  assert w.log.count(None) == 2 and "a" * 300 not in w.past() and "l" * 300 in w.past()

def rests(w):
  """One at rest is asked shortly before its past leaves the cache, as its maker says when, also when this kit loads or the session goes over to a newer furb meanwhile, and never where he says nothing or the past is small"""
  for used, lasts, more, newer in ((160000, None, "+4000", 0), (90000, 800, "+100", 0), (160000, 800, "+15", 1), (160000, 800, "+15", 0)):
    w.step("set", f"me.used, me.window, me.tried = {used}, 1000000, 0")
    w.go("@Go on")
    w.step("wrote", w.last(), "say('so')\n")
    w.end(w.last(), {"lasts": lasts})
    w.step("set", "me.anew = 1") if newer else w.load("compact", engine.KITS["compact"])
    w.settle()
    w.go("+760")
    assert not w.state["asks"]
    w.go(more)
    assert bool(w.state["asks"]) == (more == "+15")
    if newer: chosen(w)

def newest(w):
  """The newest work stays word for word but for a key, whatever is named, a program beside what it printed, and the question about it never"""
  w.go("print('fresh', 'work', 'sk-" "ant-1234567890abcdef')")
  w.go("/compact()")
  chosen(w, text="The key is sk-" "ant-1234567890abcdef")
  assert "[a key]" in w.past("past") and "1234567890abcdef" not in w.past()
  assert "fresh work" in w.past() and any(who[:13] == "program reply" and text[:14] == "print('fresh'," for who, text in w.heap.furb.transcript) and "is cut now" not in w.past()

def small(w):
  """A model that reads less than the limit is asked at 0.6 of that, a past begins with half of what it may have, less work where rules and skills fill it, and the longest name in the limits counts. One that begins over it is cut once it grew by a sixth"""
  for n, cut in (40000, 1), (40000, 0), (46000, 0), (48000, 1):
    used(w, n, 60000)
    assert len(w.state["asks"]) == cut, n
    if cut: chosen(w), w.go("later = 1")
  used(w, 100)
  w.load("compact", engine.KITS["compact"], limits={"scripted": 300000, "scripted/echo": 40000})
  used(w, 41000)
  assert "newest 11," in w.past("ask")
  chosen(w), w.go("later = 1")
  w.load("compact", engine.KITS["compact"], start=150)
  used(w, 260000)
  assert "newest 17 tokens" in w.past("ask")

def stays(w):
  """While a program still runs, the first reply behind a cut reads the rules of its folder and the skills once, as they are now, and of the folder where it wrote last the names of its rules. One that the cut does not name is off and gone"""
  w.do_bash = lambda *_: None
  for one in "await write('deep/b.txt', 'x')", "later = 1", "print(await skill('tone'))\n_ = await skill('red')": w.go(one)
  there = lambda: [*map(w.past().count, ("Speak low", "Red is", "Root", "Deep")), w.log.count(None)]
  for n, red in (1, 1800), (2, 0):
    for one in "await bash('sleep 9000')", "/compact()": w.go(one)
    chosen(w, text='pin: name: str = "red"; await skill(name); later = "utf-8"  # and no "tone"' if n == 1 else 'pin: await skill("red", True); skill("tone", on=False)')
    assert [*map(str(w.heap.furb.transcript).count, ("Speak low", "Red is", "Root", "Deep"))] == [0, 1800, 200, 200 * (n == 1)]
    assert (w.heap.furb.me.skills, w.heap.furb.me.pinned) == (["red"], ['name: str = "red"; later = "utf-8"'] if n == 1 else [])
    w.go("@Go on")
    assert w.replies() and there() == [0, red, 200, 0, n] and "deep/AGENTS.md']" in w.past()
    for one in "stop()", "later = 1": w.go(one)
    assert there() == [0, red, 200, 0, n + 1]
    w.put(".agents/skills/red/SKILL.md", skill("red", "Blue"))

def walks(w):
  """However compacts, /clear and work follow each other, a start is under its bound, holds no long text twice, and loses no word of a person and no debt"""
  dice, starts, word, seen = random.Random(5), w.log.count(None), "", 0
  w.go("print(await skill('red'))")
  w.say("Tell me the color", "judge.ask7", "str")
  for n in range(60):
    match did := "compact" if n == 0 else dice.choice(["work", "work", "say", "compact", "clear", "forget", "rules"]):
      case "work": w.go(f"print('{chr(97 + n % 26)}' * {dice.randrange(60000)})")
      case "say": word = f"Word {n} of his"; w.go(f"@{word}\nC:\\new")
      case "compact":
        w.go("/compact()")
        w.go("later = 1")
        if id := next((id for id in w.state["asks"] if id[:3] == "ask"), None): w.go(f"say('so')\nanswer('It goes on', {id!r})")
      case "clear": w.go("/clear()"); word = ""
      case "forget": w.go("forget()")
      case "rules": w.go("await read('AGENTS.md', span())\nprint(await skill('red'))")
    if w.heap.furb.me.anew: w.go("later = 2")
    now, starts = starts, w.log.count(None)
    if starts > now and did in ("compact", "clear", "forget"):  # what it read between a cut and the start behind it can stand there twice
      seen, rows = seen + 1, w.rows()
      long = [text for who, text in rows if len(text) > 1000 and not who.split()[-1].startswith("first")]
      past = w.past()
      holds = {"bound": sum(map(len, past)) / 2.5 < 99000, "twice": len(long) == len({*long}), "skill": past.count("Red is warm") == 1800, "rule": past.count("Root rule") == 200, "word": word in past, "same": [tuple(t) for t in w.heap.furb.kits["compact"]["_rows"]()] == [*map(tuple, rows)], "owed": "judge.ask7" in w.state["asks"] and "Tell me the color" in past}
      assert all(holds.values()), (n, word, holds)
  assert seen > 7

prove("kits/compact", {
  named: ("line(*t, *_name(old[1]))", "line(*t)"),
  once: ("int(id[5:]) < me.anew", "me.anew"),
  goes_on: [("news.update(", "set("), (' and a.id not in source(who))', ")")],
  finds: [("at - n):", "at):"), ("seen = bare(str(transcript))", 'seen = ""'), ("seen += bare(got[-1])", "pass"), (' or rows["me.anew"][0] == "me.anew = 1"', ""), ("if n > at or sets_up(t) or t[0].split()[-1] in asks]", "]"), ("n > at or", ""), ("news.intersection_update(", "list("), ("or sets_up(t) or t[0]", "or t[0]"), (', "", "", True)', ")")],
  heavy: [('str([t for t in transcript if id in t[0]])', "source(id)"), (" if k in was]", "]"), ("if all > 2e6: me", "me"), ("size.get)[::-1]", "size.get)"), ("names.get(k), Call |", "names.get(k),"), ("{me.pinned}", ""), ("{rows['me.history']}", "{transcript}"), ("{rows['me.history']}", "{rows['me.history'][0]}")],
  many: [("[:int(2e9 / (1 + sum(map(size.get, asks))))]", "")],
  keeps: [("who if who in asks else", ""), ("elif name in names", "elif t[0] in names"), ('its[0] if who[0] == "@" else _key(who)', "its[0]"), ("except Exception as x: tell(f", "except KeyError as x: tell(f")],
  people: [("for t in rows if t[0] in asks", "for t in ()"), (') < 0: t[0] = "gone"', ") < 0: pass"), ("if n < since and", "if"), ('"@" and t[0] not in asks', '"@"'), ("HIS if mine else", ""), ('if t[0][0] == "@" and (*_name(one), "")[0] in names: t[1]', "if 0: t[1]"), ("(min(his, HIS / 2.5) * 1.2 + ", "("), ("next(six) < 6", "1"), ("jobs[t[0]] > 24000", "0"), ("(name in said or re.m", "(re.m"), ("(name in said or re.s", "(re.s"), ("{_key(who) for", "{who for"), ("(.*[. ])?ask", ".*ask"), (r"(?!.* about \S+$)", ""), ("(*t,) in jobs or ", ""), ("t[0]: len(t[1])", "t[0]: 2700")],
  pins: [("< _room({}) / 2", "< 1e9"), ('("first-agent", "first-mine")', '("first-mine",)'), ("timeout(20)", "timeout(9e9)"), ("except SyntaxError: return named, None, []", "except SyntaxError: return [], pin, []"), ("first[0] in parts and pin", "0 and pin"), (' not in ("[", ".")', " or 1"), (" and pin not in names | verbs", " and 0"), ("| {its[0]: its[0] if", "| {0: its[0] if"), ('"exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), names)', '"exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), {**globals()})'), ("(*_name(one), \"\")[0] in names", "0"), ("me.pinned, mine = ", "me.other, mine = "), ("loop.row, []", "loop.row, me.pinned")],
  long: ('[:8] == "too long"', '[:8] == "too"'),
  rests: [("lasts - 30", "lasts + 30"), ('me.used > settings["rest"]', "me.used > 0"), ("\nstart(_due)\n", "\n"), ("return start(_due)", "return")],
  newest: [(" if _ROW.match(old[1]) else python(t[1])", ""), ('_KEY.sub("[a key]", re.sub', '(lambda _, text: text)("", re.sub')],
  small: [("(one)), key=len, ", "(one)), key=lambda one: -len(one), "), ("0.6 * (me.window or 1e9)", "1e9"), ("one in asks)) / 2)", "one in asks)) * 0)")],
})
skill = lambda name, text: f"---\nname: {name}\ndescription: How\n---\n{text}\n"
prove("kits/compact kits/skills kits/rules", {
  stays: [("if one not in on_]", "if 0]"), ("and node not in off", ""), (" if name in known]", "]"), ("for _, runs, _ in pins.values() if runs]", "for one, (_, runs, _) in pins.items() if runs and 'skill(' not in one]"), ("if not calls_: rest", "rest"), ('t[0] = "first" if not skill', 't[0] = "past" if not skill'), ("not skill or t[1]", "t[1]"), ('"skills", ()) else "gone"', '"skills", ()) else "first"')],
  walks: ("if any(runs is not None for _, runs, _ in pins.values()):", "if 1:"),
}, files={".git/HEAD": "", "AGENTS.md": "Root rule\n" * 200, "deep/AGENTS.md": "Deep rule\n" * 200, ".agents/skills/tone/SKILL.md": skill("tone", "Speak low"), ".agents/skills/red/SKILL.md": skill("red", "Red is warm\n" * 1800)})
