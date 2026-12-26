"""The laws of the kit compact, each with its planted fault"""
import random
import engine
from kit import prove

def chosen(w, keep="", text="The number is 42"):
  [id] = w.state["asks"]
  w.go(f"say('so')\nanswer({f'keep: {keep}{chr(10)}{text}'!r}, {id!r})")

def used(w, n, window=1000000):
  w.step("set", f"me.used, me.window = {n}, {window}")
  w.go("print('work', 'done')")

def begins(w):
  """At the limit the agent is asked once, one that somebody stopped comes again only once the past grew by a sixth, and what it chose stands in the place of its past"""
  w.go("print('all', 'gone')")
  for one in "abc": w.go(f"print('{one}' * 30000)")
  used(w, 100)
  assert not w.state["asks"]
  used(w, 260000)
  assert len(w.state["asks"]) == 1
  used(w, 270000)
  [id] = w.state["asks"]
  w.step("run", f"stop({id!r})")
  used(w, 270000)
  assert not w.state["asks"]
  used(w, 310000)
  chosen(w)
  w.go("later = 1")
  past = w.past()
  assert "The number is 42" in past and "all gone" not in past and not w.state["asks"] and w.log.count(None) == 2, past

def once(w):
  """While a program waits for hours its past is cut each time that it grew too long, and what was asked before a cut counts for nothing"""
  w.do_bash = lambda *_: None
  w.go("await bash('sleep 9000')")
  used(w, 260000)
  chosen(w)
  w.go("@Go on")
  used(w, 260000)
  assert not w.state["asks"]
  used(w, 310000)
  chosen(w, text="The door is blue")
  assert "The door is blue" in w.past() and "work done" in w.past() and w.log.count(None) == 1, w.past()

def goes_on(w):
  """What came beside the question is asked again after the cut, and a first try to answer it that broke stands in no past"""
  used(w, 260000)
  w.go("print('again', 'more')")
  w.go(f"answer(42, {w.state['asks'][0]!r})")
  assert "is no answer" in w.past()
  chosen(w)
  assert w.replies() and "again more" in w.read and "a person a word" in w.read and "is no answer" not in w.past(), w.past()

def finds(w):
  """After /clear nothing of before is in the past, and what it seeks there is not hidden by the question about it, nor by its own search"""
  asked = []
  w.go("@Blue it is")
  w.do_furb = lambda id, line: asked.append(line["before"])
  w.go("past('Blue')")
  w.go("/clear()")
  assert "Blue" not in w.past() and "past('words') finds it" in w.past("past") and "def past(" in w.past("first"), w.past()
  assert [more for who, _, *more in w.told if who == "past"] == [[True]], "a face knows it from a compact"
  w.go("@Which color?")
  w.go("me.sent = 0")
  row = w.heap.loop.row
  w.go("past('Blue')")
  assert asked[0] is None and 0 < (asked[-1] or 0) <= row, (asked, row)

def heavy(w):
  """The names that cross stand in the past after a compact, and large ones are told with their size"""
  w.go("price = 4\nbig = 'x' * 1200000\nforget()")
  assert "price = 4\nbig: str  # 1200000 long" in w.past("names") and "largest first: [('big', 1" in w.past("past"), w.past("past")

def keeps(w):
  """A part that it names stays word for word, what a person said must stay is in the question, and a kit that fails there is told"""
  w.step("set", "load('bad', 'def BEFORE(): return 1/0')")
  w.go("print('all', 'here')")
  w.go("later = 1")
  part = [who for who, text in w.heap.furb.history if "all here" in text][-1]
  w.go("/compact('the color')")
  assert "This must stay: the color" in w.past("ask") and "ZeroDivisionError" in w.past("kit bad")
  w.go("/compact('the size')")
  chosen(w, part)
  assert "all here" in w.past() and "Said after that: the size" in w.past() and "no room" not in w.past(), w.past()

def lost(w):
  """A part that it names and that found no room is named in what stands for the past"""
  w.go("for n in range(9): print('ab' * 19000, n)")
  part = [who for who, text in w.heap.furb.history if "abab" in text][-1]
  w.go("print('cd' * 15000)")
  w.load("compact", engine.KITS["compact"], start=20000)
  w.go("/compact()")
  chosen(w, part)
  assert f"These found no room, and past('words') finds them: {part}" in w.past("past") and "abab" not in w.past(), w.past("past")

def people(w):
  """Of the words of people the newest stay, and a year of them fills no past. Of their images the newest six stay, and of an older one its name"""
  for n in range(40): w.go(f"@Word {n} " + "x" * 2000)
  for n in range(8): w.go(f"@[image a{n}.png]")
  w.go("/compact()")
  chosen(w)
  his = w.past("@ada")
  assert "Word 39" in his and "Word 1 " not in his and len(his) < 25000 and his.count("[image ") == 6 and "(image a0.png)" in his, his[-300:]

def named(w):
  """A long message of a person is whole under its name, also where a cut left only its two ends in the row"""
  w.go("@start " + "word " * 4000 + "end")
  name = w.name()
  used(w, 260000)
  chosen(w)
  w.go("later = 1")
  assert w.log.count(None) == 2 and "start word" in w.past() and "word " * 2000 not in w.past() and "True" in w.go(f"print({name} == 'start ' + 'word ' * 4000 + 'end')"), w.past()[-3000:]

def long(w):
  """A past that the model refuses as too long is cut without a question"""
  w.go("print('x' * 30000)")
  for n in range(12): w.go(f"print('{chr(97 + n)}' * 30000)")
  w.end(w.last(), None, "too long: 1,200,000 tokens")
  w.settle()
  assert w.log.count(None) == 2 and "a" * 300 not in w.past() and "l" * 300 in w.past(), len(w.past())

def rests(w):
  """One at rest is asked shortly before its past leaves the cache, as its maker says when, and never where he says nothing or the past is small"""
  for used, lasts, more in ((160000, None, "+4000"), (90000, 800, "+100"), (160000, 800, "+15")):
    w.step("set", f"me.used, me.window = {used}, 1000000")
    w.go("@Go on")
    w.step("wrote", w.last(), "say('so')\n")
    w.end(w.last(), {"lasts": lasts})
    w.go("+760")
    assert not w.state["asks"], lasts
    w.go(more)
    assert bool(w.state["asks"]) == (more == "+15"), (used, lasts)

def late(w):
  """A start that a program held back comes shortly before the past leaves the cache, and the cut names what the agent bound"""
  w.do_bash = lambda *_: None
  w.go("apple = 7\nawait bash('sleep 9000')")
  used(w, 260000)
  chosen(w)
  assert "You bound: apple\n" in w.past("past"), w.past("past")
  for n in (90000, 90000, 120000): used(w, n)
  w.go("stop()")
  w.go("@Go on")
  while w.replies():
    w.step("wrote", w.last(), "say('so')\n")
    w.end(w.last(), {"lasts": 800})
  w.go("+760")
  assert w.log.count(None) == 1 and w.heap.furb.me.anew and not w.heap.furb.running
  w.go("+15")
  assert w.log.count(None) == 2 and not w.replies() and not w.state["asks"]

def newest(w):
  """The newest work stays word for word but for a key, whatever is named, a program beside what it printed, and the question about it never"""
  w.go("print('fresh', 'work', 'sk-" "ant-1234567890abcdef')")
  w.go("/compact()")
  chosen(w, text="The key is sk-" "ant-1234567890abcdef")
  assert "[a key]" in w.past("past") and "1234567890abcdef" not in w.past()
  rows = [who for who, text in w.heap.furb.history if "fresh" in text]
  assert "fresh work" in w.past() and rows and not any(who.startswith("program") for who in rows) and "is cut now" not in w.past(), rows

def small(w):
  """A model that reads less than the limit is asked at 0.6 of that, a past begins with half of what it may have, and the longest name in the limits counts. One that begins over it is cut once it grew by a sixth"""
  for n, cut in (40000, 1), (40000, 0), (46000, 0), (48000, 1):
    used(w, n, 60000)
    assert len(w.state["asks"]) == cut, n
    if cut: chosen(w), w.go("later = 1")
  used(w, 100)
  w.load("compact", engine.KITS["compact"], limits={"scripted": 300000, "scripted/echo": 40000})
  used(w, 41000)
  assert "newest 6,667 tokens" in w.past("ask")

def loads(w):
  """One at rest is asked also when this kit loads meanwhile"""
  w.go("@Go on")
  w.step("wrote", w.last(), "say('so')\n")
  w.step("set", "me.used, me.window = 160000, 1000000")
  w.end(w.last(), {"lasts": 800})
  w.load("compact", engine.KITS["compact"])
  w.go("+700")
  assert not w.state["asks"]
  w.go("+100")
  assert w.state["asks"]

def off(w):
  """A skill that it names as off is gone after the cut, and one that is on stands there once"""
  for name in "tone", "red": w.go(f"print(await skill({name!r}))")
  w.go("/compact()")
  w.go("later = 1")
  [id] = w.state["asks"]
  w.go(f"say('so')\nanswer('keep: none\\noff: tone\\nGo on', {id!r})")
  assert "Speak low" not in w.past() and w.past().count("Red is warm") == 1800, w.past().count("Red is warm")

def stays(w):
  """While a program holds the new start back, the rules and the skills that come with it stay as they stand"""
  w.do_bash = lambda *_: None
  w.go("await write('deep/b.txt', 'x')")
  w.go("later = 1")
  w.go("await bash('sleep 9000')")
  w.go("print(await skill('red'))")
  used(w, 260000)
  chosen(w)
  assert w.past().count("Red is warm") == 1800 and w.past().count("Root rule") == w.past().count("Deep rule") == 200 and w.log.count(None) == 1, w.past().count("Red is warm")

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
        if id := next((id for id in w.state["asks"] if id[:3] == "ask"), None): w.go(f"say('so')\nanswer('keep: first turn{chr(92)}nIt goes on', {id!r})")
      case "clear": w.go("/clear()"); word = ""
      case "forget": w.go("forget()")
      case "rules": w.go("await read('AGENTS.md', span())\nprint(await skill('red'))")
    if w.heap.furb.me.anew: w.go("later = 2")  # a cut comes once what runs is over
    now, starts = starts, w.log.count(None)
    if starts > now and did in ("compact", "clear", "forget"):  # what it read between a cut and the start behind it can stand there twice
      seen, rows = seen + 1, w.rows()
      long = [text for who, text in rows if len(text) > 1000 and who[-5:] != "first"]
      past = w.past()
      holds = {"bound": sum(map(len, past)) / 2.5 < 99000, "twice": len(long) == len({*long}), "skill": past.count("Red is warm") == 1800, "rule": past.count("Root rule") == 200, "word": word in past, "same": [tuple(t) for t in w.heap.furb.kits["compact"]["_rows"]()] == [*map(tuple, rows)], "owed": "judge.ask7" in w.state["asks"] and "Tell me the color" in past}
      assert all(holds.values()), (n, word, holds, past.count("Red is warm"), past.count("Root rule"), [who for who, _ in rows])
  assert seen > 7, seen

prove("kits/compact", {
  named: ("line(*t, *_name(old[1]))", "line(*t)"),
  begins: [("size > _most()", "size > 9 * _most()"), ("me.tried * 7 / 6", "0")],
  once: [("int(id[5:]) < me.anew", "me.anew"), ("me.tried = -1\n", "me.tried = 0\n")],
  goes_on: [("news.update(", "set("), (' and a.id not in source(who))', ")")],
  finds: [("if state: me.cut", "if 0: me.cut"), ('if t[0] in ("first", "names", *asks)]', "]"), ('"first", "names", *asks)]', "*asks)]"), ("said, True)", "said)")],
  heavy: ("> 1000000", "> 10000000"),
  keeps: [("stay.append(name)", "pass"), ("except Exception as x: tell(f", "except KeyError as x: tell(f")],
  people: [('if said < 0: t[0] = "gone"', "pass"), ("next(six) < 6", "1")],
  long: ('[:8] == "too long"', '[:8] == "too"'),
  rests: [("lasts - 30", "lasts + 30"), ('(me.anew or size > settings["rest"])', "size")],
  late: [("(me.anew or size", "(size"), ("* any(a.id not in source(one)", "* any(a.id in ()"), ("me.sent = 0  #", "pass  #")],
  newest: [("work > 0 and", "0 and"), ('_KEY.sub("[a key]", re.sub', '(lambda _, text: text)("", re.sub')],
  small: [("me.tried < 0", "0"), ("me.tried = loop.row, 0, -1", "me.tried = loop.row, 0, 0"), ("key=len, ", "key=lambda one: -len(one), "), ("0.6 * (me.window or 1e9)", "1e9")],
  lost: ("if name in sizes and", "if 0 and"),
  loads: ("\nstart(_due)\n", "\n"),
})
skill = lambda name, text: f"---\nname: {name}\ndescription: How\n---\n{text}\n"
prove("kits/compact kits/skills kits/memory", {
  off: ("()): await skill(name, False)", "()): pass"),
  stays: [('t[0] = "first"  #', 't[0] = "past"  #'), ('get("read_rules"', 'get("rules"')],
  walks: [('t[1][:10] == "The skill " or', ""), ('if "\\\\" in text: ', "if 0: ")],
}, files={".git/HEAD": "", "AGENTS.md": "Root rule\n" * 200, "deep/AGENTS.md": "Deep rule\n" * 200, ".agents/skills/tone/SKILL.md": skill("tone", "Speak low"), ".agents/skills/red/SKILL.md": skill("red", "Red is warm\n" * 1800)})
