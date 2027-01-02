"""The laws of the kit rules, each with its planted fault"""
import pathlib, re, runpy
from unittest import mock
from kit import prove

FILES = {"AGENTS.md": "Root rule @more.md", "more.md": "Imported rule", "CLAUDE.md": "@AGENTS.md", ".claude/rules/b.md": "---\npaths:\n  - '*.c'\n---\neep", "home/.agents/AGENTS.md": "His rule", "home/.pi/agent/AGENTS.md": "Pi rule", "home/.config/opencode/AGENTS.md": "Open rule", "deep/AGENTS.md": "Deep rule", "deep/er/AGENTS.md": "Deeper rule", "deep/er/a.txt": "one\ntwo\n"}

def whole(w):
  """Each file comes once and whole, also long ones while somebody speaks and a call ends at the birth"""
  for name in "AGENTS.md", "CLAUDE.md": w.put(name, f"{name} says\n" * 2400 + f"The end of {name}")
  w.now = 1e9
  w.born()
  w.say("Hello")
  w.step("done", "other1", None, None)
  w.end(w.last("furb"))
  w.end(w.last("look"))
  w.settle()
  past = w.past()
  assert [text.count(f"The end of {name}") for text in (past, w.past("first")) for name in ("AGENTS.md", "CLAUDE.md")] == [1] * 4 and "more characters]" not in past and "It stands in" not in past

def odd(w):
  """A rule file that is no UTF-8 is read, whatever its name, an image that a rule names is none, and a short rule that somebody quotes is read too"""
  w.put("AGENTS.md", "Root rule @old.md and @a.png")
  w.put(name := ".claude/rules/$(touch ran).md", "")
  w.put(".claude/rules/two.md", "---\npaths: b\n--- \nNever here")
  for path, held in ("old.md", b"R\xe8gle"), ("a.png", b"\x89PNG\0"), (name, b"---\npaths: a\n---\nR\xe8gle two"): (w.folder / path).write_bytes(held)
  w.go("forget()")
  past = w.past("first-folder")
  assert all(one in past for one in ("Root rule", "R\ufffdgle---", "R\ufffdgle two", "paths: b")) and "/a.png" not in past and "Never" not in past and not (w.folder / "ran").exists()
  w.go("@Deep rule stands in my way")
  w.go(f"me.cwd = {str(w.folder / 'deep')!r}\nsay('Hi')")
  w.step("set", "me.anew = 1")
  w.settle()
  assert w.past("first-folder").count("Deep rule") == 1

def holds(w):
  """However many projects lie below, the first writes in them wait with their program, by one look, until the agent has read the rules nearest to each, once. Then they go by themselves, or a stop ends one. In its own folder none waits. Of a copy only the other lines come, and a write waits for them where they say more. One that is the same to the letter holds nothing and tells nothing"""
  for n in range(120): w.put(f"own/p{n:03}/AGENTS.md", f"Rule {n}.")
  w.go("forget()")
  w.go("await read('deep/AGENTS.md', span())")
  look, looks, there = w.do_look, [], lambda: {one.parent.name for one in w.folder.rglob("x")}
  w.do_look = lambda *words: looks.append(1) or look(*words)
  got = w.go("for at in '.', 'deep': await write(at + '/x', 'x')\nawait asyncio.gather(*[write(at + '/x', 'x') for at in ('deep/er', *(f'own/p{n}/a/b/c' for n in range(100, 120)))])\nprint('written', 'now')")
  assert there() == {w.folder.name, "deep"} and "Rule 119." in got and "Deeper rule" in got and "own/p" not in w.past("first-folder") and len(looks) == 2 and w.replies()
  w.go("later = 1")
  assert "written now" in w.past()
  w.go("await write('own/p119/a/x', 'x')\nme.cwd = 'own/p000'\nawait write('x', 'x')")
  w.go(f"stop({[*w.state['held']][0]!r})")
  past = w.past()
  assert there() == {w.folder.name, "deep", "er", "a", "c"} and not w.state["held"] and [past.count(one) for one in ("Deep rule", "Deeper rule", "Rule 119.", "Rule 0.")] == [1] * 4
  for at, said in ("first", "Two.\nThree.\nOld."), ("lib", "Five.\nSix.\nSeven."), ("less", "Two.\nThree."), ("clone", "Two.\nThree.\nNew."), ("short", "# Rules\n\n## Here\nTwo."), ("form", "# Rules\n\n## Here\nFour."): w.put(f"{at}/AGENTS.md", said)
  (link := w.folder / "link").symlink_to(w.folder)  # another path of the same folder
  writes = lambda *at: w.go(f"me.cwd = {str(link)!r}\nawait asyncio.gather(*[write(at + '/x', 'x') for at in {at}])")
  writes("first", "lib")
  w.go("pass")
  w.put("same/AGENTS.md", "Two.\nThree.\nOld.")  # to the letter what it holds of another folder
  writes("same")
  assert "same" in there() and not w.state["held"]
  writes("first")  # the older folder comes last now
  w.go(f"me.cwd = {str(w.folder / 'same')!r}\nawait write('y', 'y')")  # and it works in the copy
  assert (w.folder / "same/y").exists() and w.past().count("Three.") == 1 and "Gone or like" not in w.past()
  (w.folder / "lib").rename(w.folder / "core")
  w.put("core/AGENTS.md", "Five.\nSix.\nEight.")
  writes("less", "clone", "short", "form", "core")
  assert "less" in there() and not {"clone", "short", "form"} & there()
  w.go("pass")
  past = w.past()
  assert {"clone", "short", "form"} < there() and [past.count(one) for one in ("but for this:", "Three.", "+New.", "Five.", "Four.")] == [1, 1, 1, 2, 1]
  w.put("first/CLAUDE.md", "Nine.")
  w.go("@On")
  (one := w.folder / "first/CLAUDE.md").unlink()
  one.symlink_to("AGENTS.md")  # both files are one now, whose words it knows
  w.go("@Go on")
  assert [w.past().count(one) for one in ("Nine.", "Old.")] == [1, 2]
  w.put("first/AGENTS.md", "Two.\nThree.\nOld.\nTen.")  # only this row of it is told, so no text there is the whole file
  w.go("@On")
  w.go(f"me.cwd = {str(w.folder / 'first')!r}\nawait write('y', 'y')")  # and it works in the other path of the folder
  w.go("@Go on")
  assert [w.past().count(one) for one in ("Ten.", "but for this:")] == [1, 1]
  for at in "one", "two": w.put(f"{at}/AGENTS.md", "Alike @local.md"), w.put(f"{at}/local.md", f"Only in {at}. @../{at}/AGENTS.md")  # each brings the other
  for at in "one", "two":  # the same words lead to other ones there
    w.go(f"await write({str(w.folder / at / 'x')!r}, 'x')")
    assert at not in there() and f"Only in {at}." in w.past()
    w.go("pass")
  assert {"one", "two"} < there() and w.past().count("Alike") == 1

def stays(w):
  """After a compact the rules stand there once and as they are now, of the folder where the agent works whole, and of the two where it wrote last by their names, so that its next write there waits for them. A program that writes on behind the cut goes on with the rules that it read"""
  for one in "await write('deep/x', 'x')", "later = 1", "for at in 'cd': await write(f'deep/er/{at}/x', 'x')", "later = 1": w.go(one)
  assert not [one for one in w.state["running"] if one[:5] == "reply" and "deep/er" in w.past(one)], "it waits a second time for rules that it read"
  for one in "later = 1", "forget()\nfor at in 'ab': await write(f'deep/er/{at}/x', 'x')": w.go(one)
  w.go("later = 1")
  assert not w.heap.furb.me.anew and w.past().count("Deeper rule") == 0 and (w.folder / "deep/er/b/x").exists()
  w.put("AGENTS.md", "New rule")
  w.go("forget()")
  past = w.past()
  assert "New rule" in past and not [one for one in ("Root rule", "Deep rule", "Deeper rule") if one in past] and "rules_there = [" in past and "./deep/er/AGENTS.md" in past, past
  w.go("await write('deep/er/late', 'x')")
  assert w.past().count("Deeper rule") == 1 and not (w.folder / "deep/er/late").exists()
  w.go("later = 1")
  assert (w.folder / "deep/er/late").exists()
  w.put("old/AGENTS.md", "Old rule")
  for one in "await write('old/x', 'x')", "later = 1": w.go(one)
  (w.folder / "old").rename(w.folder / "new")
  w.go("forget()")
  assert "./deep/er/AGENTS.md" in w.past() and "old/AGENTS.md" not in w.past(), w.past()
  w.go(f"me.cwd = {str(w.folder / 'deep/er')!r}\nforget()")
  assert [w.past().count(one) for one in ("Deeper rule", "Deep rule", "rules_there")] == [1, 1, 0], w.past()

def changes(w):
  """What others change in a file that the agent read comes with the next word, before a model is asked, and its own change does not"""
  w.put("deep/er/a.txt", "one\r\ntwo\n")
  w.do_read = lambda id, what, *_: ([what, "one\r\ntwo\n"], None)  # as furb gives one with mixed line ends
  w.go("t = await read('deep/er/a.txt', span())")
  del w.do_read
  assert "It changed" not in w.go("@Hello")
  w.put("deep/er/a.txt", "one\r\n2\n")
  got = w.go("@Go on")
  assert "+2" in got and "+one" not in got and any("+2" in text for _, text in w.sent[-2:])
  w.go(f"me.cwd = {str(w.folder / 'deep')!r}\nt = await read('er/a.txt')\nawait write(t.replace('2', '3'))")
  w.go("later = 1")
  assert (w.folder / "deep/er/a.txt").read_text() == "one\n3\n"
  assert "It changed" not in w.go("@And now")
  w.put("home/notes.md", "one\n")  # one file by two names
  w.go(f"t = await read({str(w.folder / 'home/notes.md')!r}, span())\nawait write((await read('~/notes.md')).replace('one', 'two'))")
  assert "It changed" not in w.go("@Hello again")
  look, looks = w.do_look, []
  w.do_look = lambda *words: looks.append(1) or look(*words)
  for _ in "123456": w.now += 1; w.say("Go on")
  w.now += 1
  w.settle()
  assert len(looks) < 3

def few(w):
  """What a turn shows of changes has 4,000 letters, the smallest first, and names the rest, and none of a file that a cut took away"""
  for n in range(50): w.put(f"many/{n}.txt", "one\n")
  w.go("await asyncio.gather(*[read(f'many/{n}.txt', span()) for n in range(50)])")
  for n in range(50): w.put(f"many/{n}.txt", f"{n} is new\n" * (300 if n == 7 else 20))
  got = w.go("@Hello")
  assert 2000 < len(got) < 6000 and "8 is new" in got and "7 is new\n+7 is new" not in got and "many/7.txt" in got.partition("Changed too")[2]
  assert "is new" not in w.go("@Go on")
  w.go("forget()")
  w.put("many/1.txt", "It is new")
  assert "is new" not in w.go("@Hello")

def beside(w):
  """What somebody else wrote at other lines of a file while the agent wrote it comes with that write, and its own change never, also after a look that began before"""
  w.put("a.txt", "one\ntwo\n")
  w.go("t = await read('a.txt', span())")
  w.say("Hello")
  w.step("run", "# @ada\nawait write(t.replace('one', '1'))")
  w.end(w.last("write"))
  w.settle()
  assert (w.folder / "a.txt").read_text() == "1\ntwo\n" and "It changed" not in w.past()
  def both(id, what, text, *_):
    w.put(what, text.replace("two", "2"))
    return [what, text.replace("two", "2"), None, text], None
  w.do_write = both
  got = w.go("await write((await read('a.txt', span())).replace('1', 'one'))")
  assert "-two\n+2" in got and "+one" not in got

def rule(w):
  """A rule that somebody changes or takes away comes with the next word, or within a minute of work, and only that once. A change of the agent itself does not"""
  past = w.past("first")
  assert past.count("Root rule") == past.count("Imported rule") == past.count("Pi rule") == past.count("Open rule") == 1 and "eep" not in past and "# These hold for some paths" in past
  w.go(f"me.cwd = {str(w.folder)!r}\nforget()")
  w.put("more.md", "Other rule")
  assert "Other rule" not in w.go("await bash('true')")
  w.now += 61
  got = w.go("await bash('true')")
  assert "+Other rule" in got and "Root rule" not in got
  w.go("t = await read('AGENTS.md', span())")
  w.put("AGENTS.md", "Third rule @more.md")
  w.go("@Go on")
  w.put("more.md", "Fourth rule")
  w.say("One")
  w.say("Two")
  w.settle()
  w.put("more.md", "Fifth rule")
  w.say("Three")
  w.end(w.last("furb"))
  old = w.last("look")
  got, _ = w.do_look(old, *w.open[old][1:])
  w.put("more.md", "Sixth rule")
  w.say("Four")
  if w.last("look") != old: w.end(w.last("look"))
  w.end(old, got)
  w.settle()
  assert [w.past().count(f"{one} rule") for one in ("+Fourth", "+Fifth", "+Sixth", "-Sixth")] == [1, 1, 1, 0] and w.past().count("+Third rule") == 1
  w.go("t = await read('AGENTS.md', span())\nawait write(t.replace('Third', 'Own'))")
  assert "It changed" not in w.go("@And now")
  w.put("more.md", "Last rule")
  assert "+Last rule" in w.go("@Go on")
  w.go("await write((await read('more.md')).replace('Last', 'My'))")
  assert "It changed" not in w.go("@And then")
  for door in "Red", "Tall": w.put("more.md", f"{door} door. " + "It stays so. " * 60); got = w.go("@More")
  assert "\n-Red door. [..]\n+Tall door. [..]\n" in got
  (w.folder / "AGENTS.md").unlink()
  assert "hold no more" in w.go("@Go on")
  look, path = runpy.run_path(w.kits["rules"] / "look.py"), str(w.folder / "more.md")
  w.put(path, "")
  w.put(path + "s", "Red")
  both = dict.fromkeys([path, path + "s"], [look["digest"]("Red")])
  with mock.patch("time.sleep", lambda _: w.put(path, "Red")): assert not {*both} & {*look["now"](str(w.folder), [], ["more.md"], both, {})[0]}

def one_model(w):
  """A file of rules with the name of a model reaches that model alone, by each of its names and at any effort, and an agent of another one knows where it stands"""
  models = {"opus": "claude-opus-5-6", "best": "opus/high"}
  def stands(line):
    names = [line["name"]]
    while (one := names[-1].split("/"))[0] in models: names.append("/".join([models[one[0]], *one[1:]]))
    return names
  w.furb = lambda line: stands(line) if line["name"] else [{"name": "opus"}]
  for path, text in {"home/.agents/AGENTS.opus.md": "Opus", "AGENTS.gpt-6.md": "Sol", "AGENTS.high.md": "High", "deep/low/AGENTS.opus.md": "Low"}.items(): w.put(path, text + " rule")
  w.step("set", "me.model = ''")
  w.go("forget()")
  assert "Deep rule" not in w.past() and "AGENTS.opus.md'" in w.past(), w.past()
  for model in "a/claude-opus-5-6", "b/opus-7/high", "b/opus-7/persistent", "best/persistent", "opus/high", "best":
    w.step("set", f"me.model = {model!r}")
    w.go("forget()")
    assert w.past().count("Opus rule") == 1 and "Sol rule" not in w.past() and "High rule" not in w.past(), model
    assert "other_models = ['./AGENTS.gpt-6.md', './AGENTS.high.md']" in w.past(), w.past()
  w.go("write('deep/low/a.txt', 'a')")
  assert "Deep rule" in w.past() and "Low rule" in w.past()
  w.step("set", "me.model = 'codex/gpt-6-sol'")
  w.put("home/.agents/AGENTS.opus.md", "Opus other")
  w.put("deep/low/AGENTS.opus.md", "Low other")
  w.put("deep/low/AGENTS.luna.md", "Luna rule")
  w.say("Go on")
  w.go("1")
  w.put("AGENTS.haiku.md", "Haiku rule")
  w.go("await rules()")
  for at in w.folder.parent, w.folder:
    w.step("set", f"me.cwd = {str(at)!r}")
    w.say("Go on there")
    w.go("1")
  assert not [one for one in ("Opus other", "Low other", "Haiku rule") if one in w.past()], w.past()
  assert re.findall(r"AGENTS\.(\w+)", str(re.findall("of one: .*", w.past()))) == ["luna", "haiku"], w.past()
  w.go("forget()")
  assert "Sol rule" in w.past() and "other_models = ['./home/.agents/AGENTS.opus.md', './AGENTS.haiku.md', './AGENTS.high.md']" in w.past(), w.past()
  w.go(f"me.cwd = {str(w.folder / 'deep')!r}\nforget()")
  assert w.past().count("other_models = ['~/.agents/AGENTS.opus.md', ") == w.past().count("other_models = ") == 1, w.past()
  w.step("set", "me.model = 'best'")
  w.go("forget()")
  models["best"] = "codex/gpt-6-sol"
  assert "Sol rule" not in w.past()
  w.say("Go on")
  w.go("1")
  assert "Sol rule" in w.past(), "a name that stands for another model now keeps the rules of the one before"
  efforts = re.search('EFFORTS = "(.*?)"', (pathlib.Path(__file__).parents[1] / "providers/ask.py").read_text())[1].split()
  assert not {*efforts} - {*re.findall("[a-z]+", re.search(r"'\(/\((.*?)\)\)", (w.kits["rules"] / "agent.py").read_text())[1])}

prove("kits/rules", {
  one_model: [(', *there(full("~/.agents"))', ""), ("await _own(), me", "'', me"), ("if plain(folder) or", "if there(folder) or"), ("for one in names)", "for one in names[:1])"), ("))+$", "))$"), (" if path not in notes(os.path.dirname(full(path)), False)]", "]"), ("if me.others and not his", "if me.others"), ("[*me.others, *me.read_rules]", "me.others"), ("me.others += more", "pass"), ("  await _rules()\n  for", "  me.others = await _rules()\n  for"), (", *sum(map(up, wrote), [])", ""), ("|persistent))", "))")],
  whole: ('if "first" in running: return', "pass"),
  odd: [("whole if not lines else heads if lines > 0 else odd", "heads if lines else whole"), ('"\\0" not in read(', '"" in read('), ("shlex.join(map(_full, odd))", """' '.join(f'"{_full(one)}"' for one in odd)"""), ("[row.rstrip() for row in rows]", "rows"), ("line(_short(path), text) in [t[1] for t in transcript if not sets_up(t)]", "any(text in one for _, one in history)")],
  few: [("if room < 0:", "if 0:"), ("if one[1] in there}", "}")],
  holds: [('for path in [*[path for path in rules if', 'for path in [*[path for path in () if'), ("me.near[at] is None or ", ""), ("me.near.get(at) is not None or ", ""), ("0 if known else", ""), ("* 2 > max", "* 0 > max"), ("* 2 > max", "* 2 > min"), (' and row[0] != "#"', ""), ("loop.row if twin and", "loop.row if 0 and"), ("(text, os.path.realpath(os.path.dirname(path)))", '(text, "")'), ("had = any(", "had = 0 and any(")],
  stays: [("*sum(near.values(), [])]", "]"), ("max(me.ran, int(reply[5:]))", "int(reply[5:])"), ("if one not in me.read_rules]", "]"), ("for path in last if os.path.isfile(full(path))]", "for path in last]")],
  changes: [('value[-1].replace("\\r\\n", "\\n")', "value[-1]"), ("path := _full(value[0])", "path := value[0]"), (" or me.checked > asked", ""), ('re.sub("^~(?=/)", me.places[0], path)', "path")],
  beside: [("if me.files.get(path) is had[path]", "if 1"), ("if value[2:]", "if 0")],
  rule: [('"~/.pi/agent/AGENTS.md", ', ""), ('"~/.config/opencode/AGENTS.md", ', ""), ("paths:", "path:"), (", recursive=True", ""), ("me.checked > 60", "me.checked > 6000"), ("if one in both", "if 0"), ("time.sleep(0.3)", "pass"), ("else before if", "else {} if"), ("more <= {*files", "{parts[0]} <= {*files")],
}, files=FILES)
