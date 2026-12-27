"""The laws of the kit memory, each with its planted fault"""
import runpy
from unittest import mock
from kit import prove

FILES = {"AGENTS.md": "Root rule @more.md", "more.md": "Imported rule", "CLAUDE.md": "@AGENTS.md", "home/.agents/AGENTS.md": "His rule", "deep/AGENTS.md": "Deep rule", "deep/er/AGENTS.md": "Deeper rule", "deep/er/a.txt": "one\ntwo\n"}

def begins(w):
  """The rules of the person and of the folder stand at the start with what they import, each once, and nothing of those below"""
  past = w.past("first")
  assert past.count("Root rule") == past.count("Imported rule") == past.count("His rule") == 1 and "eep" not in past, past

def whole(w):
  """Each file comes once and whole, also long ones while somebody speaks and a call ends at the birth"""
  for name in "AGENTS.md", "CLAUDE.md": w.put(name, f"{name} says\n" * 2400 + f"The end of {name}")
  w.now = 1e9
  w.born()
  w.say("Hello")
  w.step("done", "other1", None, None)
  w.end(w.last("look"))
  w.settle()
  past = w.past()
  assert [text.count(f"The end of {name}") for text in (past, w.past("first")) for name in ("AGENTS.md", "CLAUDE.md")] == [1] * 4 and "more characters]" not in past and "It stands in" not in past, len(past)

def holds(w):
  """However many projects lie below, the first writes in them wait with their program, by one look, until the agent has read the rules nearest to each, once. Then they go by themselves, or a stop ends one. In its own folder none waits"""
  for n in range(120): w.put(f"own/p{n:03}/AGENTS.md", f"Rule {n}.")
  w.go("forget()")
  w.go("await read('deep/AGENTS.md', span())")
  look, looks, there = w.do_look, [], lambda: {one.parent.name for one in w.folder.rglob("x")}
  w.do_look = lambda *words: looks.append(1) or look(*words)
  got = w.go("for at in '.', 'deep': await write(at + '/x', 'x')\nawait asyncio.gather(*[write(at + '/x', 'x') for at in ('deep/er', *(f'own/p{n}/a/b/c' for n in range(100, 120)))])\nprint('written', 'now')")
  assert there() == {w.folder.name, "deep"} and "Rule 119." in got and "Deeper rule" in got and "own/" not in w.past("first") and len(looks) == 2 and w.replies(), (there(), looks, got)
  w.go("later = 1")
  assert "written now" in w.past()
  w.go("await write('own/p119/a/x', 'x')\nme.cwd = 'own/p000'\nawait write('x', 'x')")
  w.go(f"stop({[*w.state['held']][0]!r})")
  past = w.past()
  assert there() == {w.folder.name, "deep", "er", "a", "c"} and not w.state["held"] and [past.count(one) for one in ("Deep rule", "Deeper rule", "Rule 119.", "Rule 0.")] == [1] * 4, past

def stays(w):
  """After a compact the rules stand there once and as they are now, also of a folder where the agent wrote and where it works. A program that writes on behind the cut waits for them once"""
  w.go("forget()\nfor at in 'ab': await write(f'deep/er/{at}/x', 'x')")
  w.go("later = 1")
  assert not w.heap.furb.me.anew and w.past().count("Deeper rule") == 1, w.past()
  w.put("AGENTS.md", "New rule")
  for step in "forget()", f"me.cwd = {str(w.folder / 'deep/er')!r}\nforget()":
    w.go(step)
    past = w.past()
    assert "New rule" in past and "Root rule" not in past and past.count("Deeper rule") == 1, past

def changes(w):
  """What others change in a file that the agent read comes with the next word, before a model is asked, and its own change does not"""
  w.go("t = await read('deep/er/a.txt', span())")
  assert "It changed" not in w.go("@Hello")
  w.put("deep/er/a.txt", "one\n2\n")
  got = w.go("@Go on")
  assert "+2" in got and "+one" not in got and any("+2" in text for _, text in w.sent[-2:]), got
  w.go(f"me.cwd = {str(w.folder / 'deep')!r}\nt = await read('er/a.txt')\nawait write(t.replace('2', '3'))")
  w.go("later = 1")
  assert (w.folder / "deep/er/a.txt").read_text() == "one\n3\n"
  assert "It changed" not in w.go("@And now"), w.past()
  w.put("home/notes.md", "one\n")  # one file by two names
  w.go(f"t = await read({str(w.folder / 'home/notes.md')!r}, span())\nawait write((await read('~/notes.md')).replace('one', 'two'))")
  assert "It changed" not in w.go("@Hello again"), w.past()
  look, looks = w.do_look, []
  w.do_look = lambda *words: looks.append(1) or look(*words)
  for _ in "123456": w.now += 1; w.say("Go on")
  w.now += 1
  w.settle()
  assert len(looks) < 3, looks  # and not one for each word

def few(w):
  """What a turn shows of changes has 4,000 letters, the smallest first, and names the rest, and none of a file that a cut took away"""
  for n in range(50): w.put(f"many/{n}.txt", "one\n")
  w.go("await asyncio.gather(*[read(f'many/{n}.txt', span()) for n in range(50)])")
  for n in range(50): w.put(f"many/{n}.txt", f"{n} is new\n" * (300 if n == 7 else 20))
  got = w.go("@Hello")
  assert 2000 < len(got) < 6000 and "8 is new" in got and "7 is new\n+7 is new" not in got and "many/7.txt" in got.partition("Changed too")[2], (len(got), got[-900:])
  assert "is new" not in w.go("@Go on")
  w.go("forget()")
  w.put("many/1.txt", "It is new")
  assert "is new" not in w.go("@Hello"), w.past()

def beside(w):
  """What somebody else wrote at other lines of a file while the agent wrote it comes with that write, and its own change never, also after a look that began before"""
  w.put("a.txt", "one\ntwo\n")
  w.go("t = await read('a.txt', span())")
  w.say("Hello")
  w.step("run", "# @ada\nawait write(t.replace('one', '1'))")
  w.end(w.last("write"))
  w.settle()
  assert (w.folder / "a.txt").read_text() == "1\ntwo\n" and "It changed" not in w.past(), w.past()
  def both(id, what, text, *_):
    w.put(what, text.replace("two", "2"))
    return [what, text.replace("two", "2"), None, text], None
  w.do_write = both
  got = w.go("await write((await read('a.txt', span())).replace('1', 'one'))")
  assert "-two\n+2" in got and "+one" not in got, got

def rule(w):
  """A rule that somebody changes or takes away comes with the next word, or within a minute of work, and only that once. A change of the agent itself does not"""
  w.go(f"me.cwd = {str(w.folder)!r}\nforget()")
  w.put("more.md", "Other rule")
  assert "Other rule" not in w.go("await bash('true')")
  w.now += 61
  got = w.go("await bash('true')")
  assert "+Other rule" in got and "Root rule" not in got, got
  w.go("t = await read('AGENTS.md', span())")
  w.put("AGENTS.md", "Third rule @more.md")
  w.go("@Go on")
  w.put("more.md", "Fourth rule")
  w.say("One")
  w.say("Two")
  w.settle()
  w.put("more.md", "Fifth rule")
  w.say("Three")
  old = w.last("look")
  got, _ = w.do_look(old, *w.open[old][1:])
  w.put("more.md", "Sixth rule")
  w.say("Four")
  if w.last("look") != old: w.end(w.last("look"))
  w.end(old, got)
  w.settle()
  assert [w.past().count(f"{one} rule") for one in ("+Fourth", "+Fifth", "+Sixth", "-Sixth")] == [1, 1, 1, 0] and w.past().count("+Third rule") == 1, w.past()
  w.go("t = await read('AGENTS.md', span())\nawait write(t.replace('Third', 'Own'))")
  assert "It changed" not in w.go("@And now"), w.past()
  w.put("more.md", "Last rule")
  assert "+Last rule" in w.go("@Go on"), w.past()
  w.go("await write((await read('more.md')).replace('Last', 'My'))")
  assert "It changed" not in w.go("@And then"), w.past()
  for door in "Red", "Tall": w.put("more.md", f"{door} door. " + "It stays so. " * 60); got = w.go("@More")
  assert "\n-Red door. [..]\n+Tall door. [..]\n" in got, got
  (w.folder / "AGENTS.md").unlink()
  assert "holds no more" in w.go("@Go on"), w.past()
  look, path = runpy.run_path(w.kits["memory"] / "look.py"), str(w.folder / "more.md")
  w.put(path, "")
  w.put(path + "s", "Red")
  both = dict.fromkeys([path + "s", path], [look["digest"]("Red")])
  with mock.patch("time.sleep", lambda _: w.put(path, "Red")): assert not {*both} & {*look["now"](str(w.folder), [], ["more.md"], both, {})[0]}

def away(w):
  """After an absence the agent reads how long it was"""
  assert "went by" not in w.go("@Hello")
  w.go("+7200")
  assert "2 h went by" in w.go("@Back")

prove("kits/memory", {
  whole: ('if "first" in running: return', "pass"),
  few: [("if room < 0:", "if 0:"), ("if one[1] in there}", "}")],
  away: ("away > 3600", "away > 36000"),
  begins: ("if not text or text in seen", "if not text"),
  holds: [("      pause(a.id)\n", ""), ("me.near[at] is None or ", ""), ("me.near.get(at) is not None or ", ""), ("0 if known else", "")],
  stays: [("*sum(near.values(), []), *rules]", "*rules]"), ("if not _stands(text, transcript)", ""), ("max(me.ran, int(reply[5:]))", "int(reply[5:])")],
  changes: [("path := _full(value[0])", "path := value[0]"), (" or me.checked > asked", ""), ('re.sub("^~(?=/)", me.places[0], path)', "path"), ('running[own := f"first memory{next(_count)}"] =', '_, own =')],
  beside: [("if me.files.get(path) is had[path]", "if 1"), ("if value[2:]", "if 0")],
  rule: [("async with _one:", "if 1:"), ("me.checked > 60", "me.checked > 6000"), ("if one in both", "if 0"), ("time.sleep(0.3)", "pass"), ("else before *", "else [] *"), ("more <= {*files", "{parts[0]} <= {*files"), ("(more := {*parts} - {*before}) and more <=", "{*parts} <=")],
}, files=FILES)
