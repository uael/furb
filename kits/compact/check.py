"""The laws of the kit compact, each with its planted fault"""
import random, re
import engine
from kit import prove

def chosen(w, keep="", text="The number is 42"):
  [id] = w.state["asks"]
  w.go(f"say('so')\nanswer({f'keep: {keep}{chr(10)}{text}'!r}, {id!r})")

def used(w, n, window=1000000):
  w.step("set", f"me.used, me.window = {n}, {window}")
  w.go("print('work', 'done')")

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
  w.go(f"answer(42, {w.state['asks'][0]!r})")
  assert "is no answer" in w.past()
  chosen(w)
  assert w.replies() and "again more" in w.read and "a person a say()" in w.read and "is no answer" not in w.past()

def finds(w):
  """After /clear nothing of before is in the past, and what it seeks there is not hidden by the question about it, nor by its own search"""
  asked = []
  w.go("@Blue it is")
  w.do_furb = lambda id, line: ({"rows": asked.append(line["before"]) or [{"row": 1}]} if line["do"] == "find" else {"text": "a" * 900 + "blue"}, None)
  assert 0 < w.go("print(await past('Blue'))").count("aaa") < 101
  w.go("/clear()")
  assert "Blue" not in w.past() and "past('words') finds it" in w.past("past") and "def past(" in w.past("first")
  assert [more for who, _, *more in w.told if who == "past"] == [[True]], "a face knows it from a compact"
  w.go("@Which color?")
  w.go("later = 1")
  row = w.heap.loop.row
  w.step("set", "me.anew = 1")
  w.go("later = 2")
  w.go("await past('Blue')")
  assert asked[0] is None and 0 < (asked[-1] or 0) <= row

def heavy(w):
  """The names that cross stand in the past after a compact. A large one ends and is told once nothing named it at two cuts, neither the work that stays nor a class"""
  w.go("price = 4\nfar, near, big = ('x' * 30000 for _ in 'abc')\nclass cut: at = lambda: [*(big[n] for n in (0, 1))] + ['" + "z" * 30000 + "']\nforget()")
  assert "price = 4\nfar: str  # 30000 long" in w.past("first")
  w.go("print(near[:9])\ncompact()")
  chosen(w), w.go("later = 1")
  assert "are ended: ['far']" in w.past("past") and "False x" in w.go("print('far' in globals(), cut.at()[0])"), w.past("past")

def keeps(w):
  """A part that it names stays word for word, the words of an agent by their name too, what a person said must stay is in the question, and a kit that fails there is told"""
  w.step("set", "load('bad', 'def BEFORE(): return 1/0')")
  w.go("@Go on")
  part = w.name()
  w.say("Take the red one", "judge")
  part += " " + w.name()
  w.go("print('heard')")
  w.go("print('all', 'here')")
  part += " " + [who for who, text in w.heap.furb.history if "all here" in text][-1]
  w.go("/compact('the color')")
  assert "This must stay: the color" in w.past("ask") and "ZeroDivisionError" in w.past("kit bad")
  w.go("/compact('the size')")
  chosen(w, part)
  assert "all here" in w.past() and "Take the red one" in w.past("judge") and "Said after that: the size" in w.past() and "no room" not in w.past()

def lost(w):
  """A part that it names and that found no room is named in what stands for the past"""
  w.go("for n in range(9): print('ab' * 19000, n)")
  part = [who for who, text in w.heap.furb.history if "abab" in text][-1]
  w.go("for n in range(2): print('cd' * 15000, n)")
  w.go("/compact()")
  chosen(w, part)
  assert f"These found no room, and past('words') finds them: {[part]}" in w.past("past") and "abab" not in w.past()

def people(w):
  """Of the words of people the newest stay, and a year of them fills no past, nor does a job that tells often. Of their images the newest six stay, and of an older one its name"""
  for n in range(40): w.go(f"@Word {n} " + "x" * 2000)
  for n in range(8): w.go(f"@[image a{n}.png]")
  w.go("for n in range(40): tell('job1', f'{n} ' * 700)")
  w.go("/compact()")
  chosen(w)
  his, job = w.past("@ada"), w.past("job1")
  assert "Word 39" in his and "Word 1 " not in his and len(his) < 25000 and his.count("[image ") == 6 and "(image a0.png)" in his and "39 39" in job and len(job) < 25000

def named(w):
  """A long message of a person is whole under its name, also where a cut left only its two ends in the row"""
  w.go("@start " + "word " * 4000 + "end")
  name = w.name()
  used(w, 260000)
  chosen(w)
  w.go("later = 1")
  assert w.log.count(None) == 2 and "start word" in w.past() and "word " * 2000 not in w.past() and "True" in w.go(f"print({name} == 'start ' + 'word ' * 4000 + 'end')")

def long(w):
  """A past that the model refuses as too long is cut without a question"""
  w.go("print('x' * 30000)")
  for n in range(12): w.go(f"print('{chr(97 + n)}' * 30000)")
  w.end(w.last(), None, "too long: 1,200,000 tokens")
  w.settle()
  assert w.log.count(None) == 2 and "a" * 300 not in w.past() and "l" * 300 in w.past()

def rests(w):
  """One at rest is asked shortly before its past leaves the cache, as its maker says when, also when this kit loads meanwhile, and never where he says nothing or the past is small"""
  for used, lasts, more in ((160000, None, "+4000"), (90000, 800, "+100"), (160000, 800, "+15")):
    w.step("set", f"me.used, me.window = {used}, 1000000")
    w.go("@Go on")
    w.step("wrote", w.last(), "say('so')\n")
    w.end(w.last(), {"lasts": lasts})
    w.load("compact", engine.KITS["compact"])
    w.go("+760")
    assert not w.state["asks"]
    w.go(more)
    assert bool(w.state["asks"]) == (more == "+15"), (used, lasts)

def newest(w):
  """The newest work stays word for word but for a key, whatever is named, a program beside what it printed, and the question about it never"""
  w.go("print('fresh', 'work', 'sk-" "ant-1234567890abcdef')")
  w.go("/compact()")
  chosen(w, text="The key is sk-" "ant-1234567890abcdef")
  assert "[a key]" in w.past("past") and "1234567890abcdef" not in w.past()
  rows = [who for who, text in w.heap.furb.history if "fresh" in text]
  assert "fresh work" in w.past() and rows and not any(who.startswith("program") for who in rows) and "is cut now" not in w.past()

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
  """While a program holds the new start back, the rules and the skills that come with it stay as they stand, and one that the cut does not name is off and gone"""
  w.do_bash = lambda *_: None
  w.go("await write('deep/b.txt', 'x')")
  w.go("later = 1")
  w.go("await bash('sleep 9000')")
  for name in "tone", "red": w.go(f"print(await skill({name!r}))")
  used(w, 260000)
  chosen(w, text="on: red")
  assert "Speak low" not in w.past() and w.past().count("Red is warm") == 1800 and w.past().count("Root rule") == w.past().count("Deep rule") == 200 and w.log.count(None) == 1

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
      assert all(holds.values()), (n, word, holds)
  assert seen > 7

prove("kits/compact", {
  named: ("line(*t, *_name(old[1]))", "line(*t)"),
  once: [("me.tried * 7 / 6", "0"), ("int(id[5:]) < me.anew", "me.anew"), ("min(me.tried, me.used)", "me.tried")],
  goes_on: [("news.update(", "set("), (' and a.id not in source(who))', ")")],
  finds: [(" - around", ""), (' or rows["me.anew"][0] == "me.anew = 1"', ""), ('if t[0] in ("first", *asks)]', "]"), ('"first", *asks)]', "*asks)]"), (', "", "", True)', ")")],
  heavy: [("intersection(was)", "difference(was)"), ("if not isinstance(", "if 0 * len("), ("{transcript}", "")],
  keeps: [("stay.append(name)", "pass"), ("== (name,)", "== name"), ('who[0] != "@" and _name', "_name"), ("except Exception as x: tell(f", "except KeyError as x: tell(f")],
  people: [('if said < 0: t[0] = "gone"', "pass"), ("next(six) < 6", "1"), ("> 9: t", "> 99: t")],
  long: ('[:8] == "too long"', '[:8] == "too"'),
  rests: [("lasts - 30", "lasts + 30"), ('me.used > settings["rest"]', "me.used > 0"), ("\nstart(_due)\n", "\n")],
  newest: [('_KEY.sub("[a key]", re.sub', '(lambda _, text: text)("", re.sub')],
  small: [("min(me.tried, me.used)", "0"), ("(one)), key=len, ", "(one)), key=lambda one: -len(one), "), ("0.6 * (me.window or 1e9)", "1e9"), ("start * 0.6 - sum", "start * 0.6 - 0 * sum")],
  lost: ("<= room if", "if"),
})
skill = lambda name, text: f"---\nname: {name}\ndescription: How\n---\n{text}\n"
prove("kits/compact kits/skills kits/rules", {
  stays: [("if on_ and one not in on_]", "if 0]"), ('t[0] = "first" if', 't[0] = "past" if'), ('("skills", ()) else "gone"', '("skills", ()) else "first"'), ('get("read_rules"', 'get("rules"')],
  walks: [('t[1][:10] == "The skill "', "0"), ("if on_ and one", "if one")],
}, files={".git/HEAD": "", "AGENTS.md": "Root rule\n" * 200, "deep/AGENTS.md": "Deep rule\n" * 200, ".agents/skills/tone/SKILL.md": skill("tone", "Speak low"), ".agents/skills/red/SKILL.md": skill("red", "Red is warm\n" * 1800)})
