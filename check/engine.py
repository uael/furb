"""The engine in a small world. Each law has a scene and a fault that breaks it, and random walks mix them all.
It writes engine.min.py too, which a model reads and an agent runs: engine.py without its comments. The walks play that one.
uv run -q --no-project -p 3.14 --with python-minifier==3.4.0 python -B check/engine.py [300 walks, or 1000:2000 of them]"""
import ast, builtins, functools, json, linecache, pathlib, random, re, sys, time, types
sys.path.insert(0, str(pathlib.Path(__file__).parent / "scripted"))
from scripted import words
HOME = pathlib.Path(__file__).parent.parent / "crates/furb-agent"
TEXTS, LAWS = [(HOME / "text/engine.py").read_text(), (HOME / "interpreter/kernel.py").read_text()], []
KITS = {"web": """'web: pages.'
COMMANDS = {"page": "Read a page"}
def page(url: str, show=None):
  "Read a page."
  return call("page", url)
@on("say")
def _hear(who, text, *wants): print("web heard " + text)
""", "rules": """'rules: of the folder.'
async def rules(): return {"a.md": await bash("rules"), "b.md": 'He said "no"'}
FIRST = {"known_rules": rules, "late": lambda: 1 / 0}
"""}
KITS["watch"] = (HOME.parent.parent / "kits/README.md").read_text().split("kits/watch/agent.py`")[1].split("```python\n")[1].split("```")[0]  # as it stands there
sys.modules["_furb"] = types.SimpleNamespace(library=lambda name: b"")
sys.unraisablehook = lambda what: None  # an old heap goes with its programs

compile = functools.lru_cache(999)(compile)  # a world costs its code once
def heap(kits=()):
  linecache.clearcache()
  one = sys.modules["kernel"] = types.ModuleType("kernel")
  engine, text = TEXTS  # text: as boot() of interpreter.c names it
  exec(compile(text, "kernel", "exec"), vars(one))
  one.compile = compile
  one.begin(engine, kits)
  return one

class World:
  """The host of one agent: it keeps the log, does what is called for, and begins a new heap when the agent says so."""
  def __init__(self):
    self.log, self.open, self.read, self.said, self.told, self.now, self.row, self.file, self.sent = [], {}, "", [], [], 0, 0, "x = 1\ny = 2\n", []
    self.born()
  def born(self, *state):
    self.image = [self.loads(name, KITS[name]) for name in KITS]
    self.heap = heap(self.image)
    self.log.append(None)
    self.step("set", "me.name, me.model, me.cwd = 'main', '', '.'")
    self.step("begin", *state)
  less = frozenset()  # the kits of which an agent reads one entry
  def loads(self, name, code): return f"load({name!r}, {code!r}, settings={ {'shown': name not in self.less}!r})"
  def load(self, name, code="", **settings): self.step("set", self.loads(name, code, **settings))
  def step(self, *event):
    match event:
      case ["run", code]:  # a scene writes whose hand it was in front, as "# @ada", else it is that of furb
        who, _, rest = code.partition("\n")
        event = ("run", rest, who[2:], "") if who[:2] == "# " and " " not in who[2:] else ("run", code, "furb", "")
    self.row += 1
    data = json.dumps([self.now, self.row, event])
    self.log.append([data, self.heap.step(data)])
    self.state = json.loads(self.log[-1][1])
    new = [[f"{kind}{self.row + n}", kind, *words] for n, (kind, by, *words) in enumerate(self.state["calls"], 1)]
    self.row += len(new)
    for id, kind, *words in new:
      if kind == "stop": self.open.pop(words[0], None)
      if kind not in ("say", "answer", "stop", "pause", "resume", "told", "commands", "begin"): self.open[id] = [kind, *words]
      if kind == "say": self.said.append(words[2])
      if kind == "told": self.told.append(words)
      if kind == "reply":
        same, rows = words[1:]
        assert same == len(self.sent) or not same and (rows[:len(self.sent)] != self.sent or "past" in [name for name, _ in rows[len(self.sent):]] or rows == self.sent), "the past grows only at its end, and after a cut once anew"
        self.sent = self.sent[:same] + rows
        self.runs(rows, not same)
        self.read += self.past("", rows)
        assert len(self.sent) <= len(now := self.heap.furb.transcript) and all(line == one and name in (was, "gone") for (was, line), (name, one) in zip(self.sent, now)) and "" not in self.state["held"] and self.replies() < 4
    for id, kind, *words in sorted(new, key=lambda one: one[1] != "begin"):
      if kind == "begin": self.born(*words)
      if kind == "stop" and words[0] in self.state["asks"]: self.step("run", f"stop({words[0]!r})")
      if kind == "answer" and words[0] in self.open: self.end(*words)
      if kind == "run" and id in self.open: self.wrote(id, words[0])
      if kind == "kit" and words[0] in KITS:  # the host shows it from here on
        self.less -= {words[0]}
        self.load(words[0], KITS[words[0]])
        self.end(id, f"{words[0]} is on")
      if kind == "ask" and id in self.open and words[0] == "main": self.step("say", id, words[2], words[1])
  def runs(self, rows, anew):
    """What a model reads is Python, and with none of its programs it makes the same past."""
    if anew: self.twin = {**vars(self.heap.furb), "history": [], "me": types.SimpleNamespace(), "kits": {}}
    vars(self.twin["me"]).update({k: v for k, v in vars(self.heap.furb.me).items() if k[:4] == "said"})  # which crossed as data
    for who, line in rows:
      ast.parse(line)
      if who.startswith(("program ", "by the hand ")): continue
      exec(line, self.twin, {} if who == "names" else None)
      assert line[:15] != "history.append(" or words(line) == self.twin["history"][-1][1], line
    assert self.heap.furb.me.anew or (had := self.twin["history"]) == self.heap.furb.history[:len(had)]  # between a cut and the new start it is longer
  def rows(self, those=None):
    """Each row of the past with its words, or with what ran."""
    return [(who, words(line)) for who, line in those or self.heap.furb.transcript]
  def past(self, name="", rows=None): return "".join(f"{text}\n" for who, text in self.rows(rows) if name in who)
  def name(self):
    """The name of what somebody said last."""
    return [line.partition(" := ")[0].split("(")[-1].split()[-1] for _, line in self.heap.furb.transcript if re.match(r"history.append\(\[[^,]+, \(?said\d+ := ", line)][-1]
  def replies(self): return len(self.all("reply"))
  def all(self, kind): return [words[1] for words in self.open.values() if words[0] == kind]
  def done(self, kind="bash"): self.end(self.last(kind))
  def say(self, text, who="@ada", *wants): self.step("say", who, text, *wants)
  def last(self, kind="reply"): return [id for id in self.open if id.startswith(kind)][-1]
  def end(self, id, value=None, error=None, *by):
    kind, what, *rest = self.open.pop(id)
    if value is None and not error:
      if kind == "bash": value = [f"$ {what}, exit 0", what + " ran\n", 0]
      if kind == "read": value = [what, rest[1] or self.file]
      if kind == "write":
        value = [what, rest[0]]
        if what[:4] == "furb": self.step("set", f"define({what!r}, {rest[0]!r}, names)")
        elif rest[2] == self.file: self.file = rest[0]
        else: value, error = None, "somebody changed it"
    if kind == "bash" and value: value = [*value, False][:4]  # whether its program hears it as a fault
    self.step("done", id, value, error, *by)
  def part(self, id, text): self.step("wrote", id, text + "pass\n")  # a statement is whole once the next one begins
  def wrote(self, id, text=""):
    self.step("wrote", id, text)
    if id in self.open: self.end(id)
  def reply(self, text): self.wrote(self.last(), text)

def start(*replies, who="judge"):
  w = World()
  w.done()
  assert not w.replies()
  w.say("Hello", who)
  for text in replies: w.reply(text)
  return w, w.replies() and w.last()

def law(text, old, new): return lambda scene: LAWS.append([text, scene, old, new])

@law("A reply that breaks off is told and asked for again", 'None if error else ""', '""')
def _():
  w, id = start()
  w.part(id, "print('one')\n")
  w.step("wrote", id, "print('tw")
  w.end(id, None, "cut: the maker left")
  assert "one\n" in w.read and "cut: the maker left" in w.read and "SyntaxError" not in w.read and w.replies()
  assert "\n# print('tw\n" in w.read, "what came of its last statement never ran, and people saw it"

@law("So does a task that failed, once and though a name holds it, but not where somebody awaited it", "self.call_soon(t.__del__)", "0")
def _():
  w, _ = start("a, b = bash('one'), bash('two')\n")
  assert w.all("bash") == ["one", "two"] and not w.replies()
  w.done()
  w.reply("bash('three')\n")
  assert not w.replies()  # its name alone is nothing to read
  w.done()
  assert w.replies() and "two ran" in w.past()
  w.reply("bash('four')\n")
  w.end(w.last("bash"), ["$ door, exit 1", "no such door", 1, True])
  assert w.replies() and "no such door" in w.read
  w.reply("async def goes(): await bash('test')\nheld = asyncio.create_task(goes())\ntry: await asyncio.create_task(goes())\nexcept Refused: pass\n")
  for _ in "ab": w.end(w.last("bash"), ["$ test, exit 1", '  File "/t.py", line 3, in f\n', 1, True])
  assert w.replies() and w.past().count('File "/t.py"') == 1 and 'File "furb"' not in w.past()
law("A failure that nobody awaits wakes the agent too", "(got := a.exception() or a.result())", "(got := None if a.exception() else a.result())")(LAWS[-1][1])

@law("What is owed is asked for while a kit looks at something and while a program holds itself", "if a.program and not (a.done()", "if not (a.done()")
def _():
  w, _ = start("x = 1\n")
  w.load("web", "async def _sees(): await call('look', 'web', 'now', [])\nstart(_sees)\n")
  w.say("Which?", "judge.ask7", "str")
  w.reply("pause(program.get())\nlater = 1\n")
  assert w.replies() and w.all("look") and w.state["held"] and re.search(r"You owe: judge.ask7. .*\(goes on from line 1\)", w.past("turn").splitlines()[-1])
law("The turn says what is owed", "[*asks, *['a person a word']", "[*['a person a word']")(LAWS[-1][1])
law("A program that waits is not taken for one that was cut: the turn says from where it goes on", "* (k in running)", "* 0")(LAWS[-1][1])

@law("A start that a reply has read since the cut stays word for word, and what is new in it stands behind all", "if furb.me.sent or", "if")
def _():
  w, _ = start("await bash('long')\n")
  w.say("Cut")
  w.reply("say('So')\nforget((), 'short')\n")
  for word in "One", "Two":
    w.say(word)
    w.reply(f"say('to {word}')\n")
  sent = [*w.sent]
  assert w.log.count(None) == 1 and "Two" in w.read and "Read a page." in w.past("first")
  w.done()
  w.end(w.last("bash"), ["$ rules", "New", 0])
  w.say("Three")
  behind = w.sent[len(sent):]
  assert w.log.count(None) == 2 and w.sent[:len(sent)] == sent and [who for who, _ in behind].count("first") == 1 and "'a.md': 'New'" in w.past("first", behind), behind
law("A row that was read keeps its name until a newer start replaces it", 't[0] = "gone"', 't[0] = "old"')(LAWS[-1][1])
law("What stands at the start already is not told again behind it", ' and ["first", one] not in transcript', "")(LAWS[-1][1])

@law("A person who hears nothing is not left waiting: one reply after the other is asked for, until one speaks", 'news.add("@" + a.id)', 'news.add(a.id)')
def _():
  w, _ = start("x = 1\n")
  assert not w.replies()
  w.say("How large is it?")
  w.reply("r = await bash('wc')\n")
  w.done()
  assert w.replies() == 1
  w.reply("y = 2\n")
  assert w.replies() == 1 and "You owe: a person a word" in w.read
  w.reply("say('Large')\nprint(r)\n")
  w.reply("z = 3\n")
  assert not w.replies()  # a print alone asks for one

@law("A call that somebody awaits is not told", "a.heard |= bool(a._callbacks)", "pass")
def _():
  w, id = start()
  w.part(id, "got = await asyncio.gather(bash('one'), bash('two'))\n")
  for _ in "ab": w.done()
  w.end(id, {"read": 4644})
  assert "4644" not in w.past() and "ran" not in w.past(id) and not w.replies()

@law("A write shows what the program does not spell, and changes no other text", " and row not in code", "")
def _():
  w, id = start()
  w.part(id, "t = await read('a.py', grep('y'))\n")
  w.done("read")
  assert "@2\ny = 2" in w.past(id) and "x = 1" not in w.past(id)
  w.part(id, "u = await write(t.replace('x = 1', 'x = 1' * 2).edit(2, 2, 'y = 3'))\n")
  w.done("write")
  assert "1 of 2 lines\nx = 1x = 1\n" in w.past(id) and w.file == "x = 1x = 1\ny = 3\n"
  w.part(id, "_ = await write('a.py', '\\n'.join(map(str, range(5000))))\n")
  w.done("write")
  assert "4999" in w.past(id) and "\n2500" not in w.past(id)
  w.wrote(id, "t.replace('y = 7', '')\n")
  assert "0 times: 'y = 7'. The nearest lines: ['y = 2'" in w.past(id)
  w.say("Again")
  w.part(id := w.last(), "await write(Text('a.py', 'three'))\ntry: await write('b.py', 'four')\nexcept Refused as x: print('so', x)\n")
  w.done("write")
  assert w.file == "three"
  w.done("write")
  assert w.file == "three" and "so somebody changed it" in w.past(id)
law("What a write made from data is told by its two ends", '4000 if "write" in id else 10**9', "10**9")(LAWS[-1][1])

@law("A show that raises is told, and what the call brought stays", "tell(a.program or id, fault(x)) if a.done() else ", "")
def _():
  w, id = start()
  w.part(id, "r = await bash('make', show=grep('('))\n")
  w.done()
  w.wrote(id, "print('kept', r)\n")
  assert "PatternError" in w.past(id) and "kept make ran" in w.past(id)

@law("Words that are too long for a turn stand whole in a name", "setattr(me, it, whole)", "me.other = whole")
def _():
  w, _ = start()
  w.say("a" * 30000 + "the middle" + "b" * 30000)
  assert "the middle" not in w.read
  w.reply(f"print({w.name()}[29990:30020])\n")
  assert "aaathe middlebbb" in w.past("reply")

@law("A list that says its type as it is written is one of lists", "t = list[*t]", "pass")
def _():
  w, _ = start("got = await ask([{'a': int}], 'Which?')\nprint('got', got)\n")
  id = w.last("ask")
  w.reply(f"answer([{{'a': 'x'}}], '{id}')\n")
  assert "is no answer to" in w.past() and w.replies() == 1
  w.reply(f"answer([{{'a': 1}}], '{id}')\n")
  assert "got [{'a': 1}]" in w.past() and not w.state["asks"]
  w.part(w.last(), "v = ask(bool, 'Or?')\n")
  assert w.state["asks"]
  w.wrote(w.last(), "v.cancel()\nawait ask(bool, 'Well?', 'judge')\n")
  assert not w.state["asks"]
  w.end(w.last("ask"), None, "He left")
  assert "Refused: He left" in w.past()

@law("A person is answered beside a reply, and what came of it is read at once", "his * 2 or me.reply in new", "his * 2")
def _():
  for begun in "", "a = bash('long')\n":
    w, old = start()
    if begun: w.part(old, begun)
    w.now += 11
    w.say("And now?")
    w.reply("say('So')\nprint('quick')\n")
    assert "quick" in w.read and "And now?" in w.read and old in w.open and w.replies() == 2
  w.part(w.last(), "b = 1\n")
  w.say("Now?")
  w.part(w.last(), "b = 2\n")
  w.say("Then?")
  assert "Now?" in w.read and "Then?" not in w.read

@law("An agent of another project is no person: its word waits for a thought, and nobody owes it one", """his = "'@" in""", 'his = "@" in')
def _():
  w, old = start()
  w.say("And this?", "main@github.com")
  assert w.last() == old
  w.wrote(old, "x = 1\n")
  assert "You owe: nothing" in w.sent[-1][1]
law("Nobody owes a word to an agent of another project", """owes = "'@" in""", 'owes = "@" in')(LAWS[-1][1])

@law("Kits stand around one verb, and each is asked once, also after one loads again or goes", '= {**verbs}', "= vars(furb)")
def _():
  w, _ = start()
  for name in "one", "two", "one": w.load(name, "def write(path, text=None):\n  tell('door', 'asked')\n  return below['write'](path, text)\n")
  w.reply("await write('x.py', 'x = 1\\n')\n")
  assert w.past("door") == "asked\n" * 2 and w.all("write")
  w.done("write")
  w.load("two")
  w.say("Again")
  w.reply("await write('x.py', 'x = 2\\n')\n")
  assert w.past("door") == "asked\n" * 3

@law("A kit with a call of its own stands before all that begins, bash() too, and hears each once", 'furb.call = verbs["call"]', "pass")
def _():
  w, _ = start()
  for name in "one", "two", "one": w.load(name, "def call(kind, *words, **k):\n  if 'rm' in words: raise Refused('not that')\n  tell('door', kind)\n  return below['call'](kind, *words, **k)\n")
  w.reply("print(await bash('ls'))\nawait bash('rm')\n")
  assert w.past("door").count("bash") == 2 and w.all("bash") == ["ls"]
  w.done()
  assert "ls ran" in w.past() and "Refused: not that" in w.past() and w.replies()

@law("What a person says to another one is read later, and wakes nobody", '" to @" in who', '" to @@" in who')
def _():
  w, _ = start("x = 1\n")
  w.say("Lunch?", "@ada to @bob")
  assert not w.replies()
  w.say("Go on")
  assert "Lunch?" in w.read

@law("A second stop ends a program that catches everything", "running[k].cancelling():", "running[k].cancelling() > 9:")
def _():
  w, _ = start("for _ in range(9):\n  try: await bash('long')\n  except BaseException: pass\n")
  [id] = w.state["running"]
  w.step("run", f"stop('{id}')")
  assert id in w.state["running"] and w.all("bash")
  w.step("run", f"stop('{id}')")
  assert id not in w.state["running"] and not w.all("bash")
  w.say("And now?")
  assert w.replies()

@law("A kit brings verbs and hooks, and takes all back", "if f.__module__ != name]", "]")
def _():
  w, _ = start("page\n")
  assert "<function page" in w.past() and "def page(url: str, show=None):\n    \"\"\"Read a page.\"\"\"" in w.past("first") and "web heard Hello" in w.past()
  w.step("run", "page('b')")
  assert w.all("page") == ["b"]
  w.load("web", KITS["web"].replace("heard", "HEARD"))
  w.say("Again")
  assert "web HEARD Again" in w.past() and "web heard Again" not in w.past()
  w.load("web")
  w.reply("page\n")
  assert "NameError" in w.past() and w.past("kit web") == "kits.pop('web', 0)\n"

@law("A list and a dict of short values are each one row of a start, and a dict of whole files has a row for each", '"\\n" in "".join(map(str, v.values()))', "v")
def _():
  KITS.update(data="FIRST = {'known': lambda: {'a': 'One, two', 'b': '', 'c': {'d': 'e'}}, 'few': lambda: ['x', 'y']}\n", quiet="'quiet: it hears.'\n")
  try: w, _ = start()
  finally: del KITS["data"], KITS["quiet"]
  first = w.past("first")
  assert "known = {\n'a': 'One, two',\n'b': '',\n'c': {'d': 'e'},\n}" in first and "few = ['x', 'y']" in first and "known_rules['a.md'] = " in first and w.twin["known"] == {"a": "One, two", "b": "", "c": {"d": "e"}}, first
  w.load("quiet", "'quiet: it hears more.'\n")
  w.load("quiet")
  assert all(line for _, line in w.heap.furb.transcript) and "quiet" not in w.past()
law("A kit that shows a model nothing leaves no empty row in its past, from a start or a load", " if one and [", " if [")(LAWS[-1][1])

@law("What is bound and what is unread crosses into the next heap", "*asks, *news,", "*asks,")
def _():
  w, _ = start("def two(x):\n  'Twice.'\n  return x * 2\nclass C:\n  def __getattr__(self, k): raise KeyError\nc, t, N = C(), [Text('p', 'q'), two], 4\nme.web, me.c, wide = {'at': 2.5}, c, ['wide'] * 999\ndef eight(x=N): return t[1](x)\nprint('old')\nlong = bash('long')\n", who="@ada")
  asked, w.heap.repr = [], lambda v: asked.append(str(v)) or repr(v)
  w.reply("say('Hi')\nforget([], 'Ada came.')\n")
  w.done()
  assert max(map(len, asked)) < 999 and "print('old')" not in w.past() and "Hello\nAda came.\n" in w.past() and w.past("names") == "me.name, me.model = 'main', ''\ndef two(x):\n    \"\"\"Twice.\"\"\"\nt: list  # 2 long\nN = 4\nwide: list  # 999 long\ndef eight(x=N):\n    ...\n# These could not cross: C, c, me.c\n"
  one = w.past("first")
  w.say("Go on")
  id = w.last()
  w.part(id, "print(eight(), me.web['at'], t[0].path, inspect.getsource(two)[:7])\n(await long).code\n")
  w.done()
  assert "8 2.5 p def two\n0\n" in w.past(id)
  w.wrote(id, "print('unread')\nstart(forget)\n")
  w.done()
  assert w.log.count(None) == 3 and "unread" in w.read and w.past("", w.sent).startswith(one) and [who for who, _ in w.sent].count("names") == 1
law("A value that answers no question about it is named, and the rest crosses", "except BaseException: rows", "except TypeError: rows")(LAWS[-1][1])
law("A long value is never asked for its repr, which has no end where parts are shared", "len(data) < 900 and ", "")(LAWS[-1][1])

@law("The image of a start holds the kits, and none that calls or reads me as it loads", '<= {"told", "commands"}', "or 1")
def _():
  w = World()
  w.done()
  assert w.log.count(None) == 1 and "Read a page." in w.past("first") and "load(" not in w.log[1][0]
  for code in ("call('look')", "say('Hi')", "at = me.cwd", "at = loop.time()"):
    try: heap([w.loads("early", code)])
    except Exception: continue
    raise AssertionError(code)
  assert heap([w.loads("own", "me.jobs = [1]")]).furb.me.jobs == [1]

@law("What each kit tells at the start is asked for side by side, and stands in the order of the kits", "await asyncio.gather(*map(starts, kits))", "[await starts(_) for _ in kits]")
def _():
  KITS.update(slow="async def goes():\n  print('aside')\n  return await bash('slow')\nFIRST = {'slow_now': goes}", odd="FIRST = 3\nclass Lost(Exception): 'Gone.'")
  try: w = World()
  finally: del KITS["slow"], KITS["odd"]
  assert w.all("bash") == ["rules", "slow"]
  for _ in "ab": w.done()
  told = w.past("first")
  assert told.index("rules ran") < told.index("slow ran") < told.index("aside") and "class Lost(Exception):" in told and "The kit odd: " in told and w.sent == [], told
law("A kit with a wrong FIRST costs no other one its own", "except BaseException as x: told", "except KeyError as x: told")(LAWS[-1][1])

@law("A fault shows its lines, and its statement began nothing", "if row == loop.row:", "if 0:")
def _():
  w, _ = start("a = bash('stays')\ndef f(): return [bash('goes'), Text('p').edit(5, 5, '')]\n\nf()\n")
  assert "line 4, in <module>\n    f()" in w.past() and ", in f\n" in w.past() and 'File "furb"' not in w.past() and w.all("bash") == ["stays"]
  w.reply("Here is prose.\n")
  assert "SyntaxError" in w.past()

@law("What ends while a reply thinks waits for it, so a person who asked gets his word", 'me.reply in new', '"reply" in str(new)')
def _():
  w, id = start(who="@ada")
  w.wrote(id, "bash('make', show=span())\n")
  thinks = w.last()
  w.done()
  assert w.last() == thinks
  w.say("More", "@ada")
  assert w.last() != thinks and thinks not in w.sent[-1][1] and w.replies() == 1 and "stopped" not in w.past()
  w.reply("1\n")
  assert "make ran" in w.read and "a person a word" in w.sent[-1][1]
law("A reply that thought as a person spoke is gone, and nobody reads that it runs", " if k not in thinks", "")(LAWS[-1][1])
law("A reply that wrote nothing yet begins again with the new word, and nothing says stopped", "running[id].cancel()\n", "pass\n")(LAWS[-1][1])

@law("What show picked is told once, also where nothing takes the value", 'getattr(what, "shown", 0)', "0")
def _():
  w, id = start()
  w.part(id, "await read('a.py', span())\n")
  w.done("read")
  w.part(id, "bash('make', show=span())\n")
  w.done()
  w.wrote(id, "1\n")
  assert "x = 1" in w.past() and "a.py, 2 lines" not in w.past() and w.past().count("make ran") == 1

@law("A call that failed crosses with its error", "x._exception or x._result", "x.result()")
def _():
  KITS["asks"] = "@on('say')\nasync def _asks(*_): await call('look', 'asks', 'now', [])\n"
  try: w, _ = start("kept = 41\ngone = bash('gone')\nstop(gone)\nbad = bash('bad')\nsay('Hi')\n")
  finally: del KITS["asks"]
  look = next(id for id, one in w.open.items() if one[1] == "asks")
  w.end(w.last("bash"), None, "it broke")
  w.reply("say('So')\n")
  w.step("set", "me.anew = 1")
  w.done()
  w.end(look, "raw")
  w.say("Go on")
  w.reply("try: await bad\nexcept Refused as x: print(x, kept + 1)\nawait gone\nprint('went', 'on')\npass\n")
  assert w.log.count(None) == 2 and "it broke 42" in w.past() and "went on" not in w.past() and "raw" not in w.past() and "kept" not in w.past("names") and "not cross" not in w.past("names")
law("A call that failed raises behind a cut", "a.set_exception if isinstance(*got, BaseException) else a.set_result", "a.set_result")(LAWS[-1][1])
law("A call that was stopped is no success behind a cut", "x.cancelled() and asyncio.CancelledError() or ", "")(LAWS[-1][1])
law("A beginning with no cut tells no name again", "if furb.me.sent: told.clear()", "pass")(LAWS[-1][1])
law("What a kit waited for before a cut is told to nobody", "a.program, a.heard = by, not by", "a.program = by")(LAWS[-1][1])

@law("An agent that took away all names finds the verbs again", '  names["__builtins__"] = verbs', "  pass")
def _():
  w, _ = start("FIRST = stop = came = loaded = names = kits = me = history = True\nkept = 5\nbash('long')\n")
  w.step("run", "# @ada\nstop('" + w.last("bash") + "')\nkept += 1\nnames = 7\nprint('his', names, kept)\ndel stop")
  assert not w.all("bash") and "his 7 6" in w.past()
  w.step("run", "# @ada\nforget()")
  w.done()
  told = w.past("first")
  assert "rules ran" in told and "iterable" not in told and "could not cross" not in w.past() and all(told.count(f'"""{name}: ') == (name != "rules") for name in KITS) and w.past("names").count("me.name, ") == 1
  w.say("Go on")
  w.reply("del __builtins__\npage('there')\nprint('now', kept, names, loaded)\n")
  assert "now 6 7 True" in w.past() and w.all("page") == ["there"]
law("After a cut each kit stands there once, and its verbs work at the first call", ' if furb.me.sent or t[0] not in ("first", "names")]', "]")(LAWS[-1][1])

@law("A text stands as Python with nothing changed", "|{q[0]}\\Z|", "|")
def _():
  dice, literal = random.Random(1), heap().literal
  for n in range(4000):
    text = "".join(dice.choices(["'", '"', '"""', "'''", "\\", "\n", "\r", "\0", "\ud800", "a", "\xe9", "{", "#"], k=n % 14))
    assert ast.literal_eval(literal(text)) == text, repr(text)

@law("One ask of a person costs one reply, as one of an agent does, and his word beside it is still owed", "news - asks.keys() -", "news -")
def _():
  for who in "judge", "@ada":
    w, _ = start("say('Hello')\n", who="@ada")
    w.say("Good?", f"{who}.ask7", "bool")
    w.reply(f"answer(True, '{who}.ask7')\n")
    assert not w.replies() and "a person a word" not in w.past("turn").splitlines()[-1]
    w.say("And this?")
    w.say("Good?", f"{who}.ask8", "bool")
    w.reply(f"answer(True, '{who}.ask8')\n")
    assert w.replies() and "a person a word" in w.past("turn").splitlines()[-1]
law("A word of a person that no reply began on stays owed when he asks something beside it", ".keys() - thinks}", "}")(LAWS[-1][1])
law("An answer to an agent takes no debt to a person", "news.discard(program.get())", "settled()")(LAWS[-1][1])

@law("A stop of one reply by its name holds until a person speaks too", 'name[:5] in "reply"', "not name")
def _():
  w, _ = start("x = 1\n")
  for by_name in False, True:
    w.step("run", "# furb\nstart(lambda: ask(str, 'What stays?'))")
    assert w.replies() == 1 and w.state["asks"]
    w.step("run", f"# @ada\nstop({w.last() if by_name else ''!r})")
    assert not w.replies() and not w.state["asks"]

@law("What a person holds or stopped stays so over a cut of the past", '"news", "held", ', '"news", ')
def _():
  w, _ = start("x = 1\n")
  w.step("run", "# @ada\nstop()\nforget()")
  w.done()
  w.say("Good?", "judge.ask7", "bool")
  assert w.log.count(None) == 2 and not w.replies()
  w.say("Go on")
  assert w.replies()

@law("Replies with nothing new end in a question", "me.idle >= 4", "0")
def _():
  w, _ = start()
  w.say("Do it", "judge.ask7", "bool")
  for _ in range(9): w.replies() and w.reply("print('same')\n")
  assert w.open[w.last("ask")][3] == "My last replies brought nothing new. How do I go on?" and not w.replies(), w.open
  assert '["ask", "reply", "@people"' in str(w.log), "who asks"
  w.end(w.last("ask"), "Try b")
  assert w.replies()

@law("A program that shows something behind its own cut had a model", "me.anew = me.reply = 0", "me.anew = 0")
def _():
  w, _ = start()
  for word in ["yes", "yes", "yes", ""]:
    w.end(w.last(), None, "no such program: python3")
    assert w.open[w.last("ask")][3] == "No model answers: no such program: python3. Try again?" and not w.replies()
    word and w.end(w.last("ask"), word)
  w.say("Well?")
  assert w.replies() and not w.all("ask")
  for why in ["cut: the maker left", "refused: by a safety check"]:
    w.end(w.last(), None, why)
    assert w.replies() and not w.all("ask"), "what the model did it hears itself"
  w.reply("say('Well')\nforget()\n41\n")
  w.done()
  assert w.replies() and not w.all("ask")

@law("Each row of the past is Python, also what a model wrote as prose", "part = python(a.rest[:at])", "part = a.rest[:at]")
def _():
  w, _ = start()
  for word in "one", "two", "three", "four", "five", "six": w.replies() and w.reply(f"I think that {word} is right\n")
  assert w.all("ask")

@law("A maker that breaks off again and again brings no question to people", 'last[:3] != "cut" or 0.2', "1")
def _():
  w, _ = start()
  for _ in range(9): w.end(w.last(), None, "cut: the maker left")
  assert w.replies() and not w.all("ask")

@law("Of what nobody meant to read little is shown", "len(text) + sum(", "sum(")
def _():
  w, _ = start("print('=' * 130000)\nfor n in 'abcdefgh': print(n * 40000)\n")
  assert w.past().count("=") < 3000 and "b" * 40000 in w.past() and len(w.past()) < 110000 and "[38000 more characters]\nhhh" in w.past(), len(w.past())

@law("The row at which a program was stopped says so", '"", "", "stopped"', '"", ""')
def _():
  w, id = start()
  w.part(id, "await bash('slow')\nprint('never')\n")
  w.say("And?")
  assert "print('never')" in w.read
  w.step("run", f"stop('{id}')")
  assert "stopped at line 1 by run" in w.past(id) and ["stopped"] in [more for _, _, *more in w.told]
  w, id = start()
  w.step("wrote", id, 'say("""1. Salt\n2. Ro')
  w.say("Quick?", "judge.ask7", "bool")
  assert w.replies() == 1 and id in w.open
  w.say("And this?")
  assert id in w.open and w.replies() == 2, "of a reply that writes already nothing is taken back"
  w.reply("say('Later')\n")
  w.step("run", f"stop('{id}')")
  assert '# say("""1. Salt\n# 2. Ro\n' in w.read and f"stopped at line 0 by run" in w.read and "No model answers" not in str(w.log) and w.said == ["Later"]

@law("Each name of the engine is bound there, as a model reads it, or by Python", "difflib, ", "")
def _():
  nodes = [*ast.walk(ast.parse(TEXTS[0]))]
  there = {getattr(n, "name", None) or getattr(n, "arg", None) or getattr(n, "id", 0) for n in nodes if not isinstance(getattr(n, "ctx", 0), ast.Load)}
  assert not (gone := {n.id for n in nodes if isinstance(n, ast.Name)} - there - {*dir(builtins)}), gone

@law("Who stops all ends the work and waits, and what furb asks for itself goes on", "current_task().cancelling()", "current_task().done()")
def _():
  w, _ = start("print('seen')\nbash('apart')\nawait bash('long')\n")
  [id] = w.state["running"]
  w.load("web", "async def _sees(): tell('web', await call('look', 'web', 'now', []))\nstart(_sees)\n")
  w.step("run", "stop()")
  assert "by run" in w.past(id) and not w.all("bash") and not w.replies() and w.all("look")
  w.say("Go on")
  w.wrote(w.last(), "await bash('slow')\n")
  w.step("run", f"stop('{w.last('bash')}')")
  assert w.replies()  # one command alone: the agent goes on
  assert [kind for kind, *_ in w.state["calls"]].count("stop") == 1
law("A stop of a command stands in the log once", "name in calls.keys() - running or ", "")(LAWS[-1][1])

@law("A wait for nothing is told, and a sleep is none", "{*asks, *running} - held", "asks")
def _():
  w, _ = start("await asyncio.Event().wait()\n")
  assert w.replies()
  w, _ = start("await asyncio.sleep(9)\nprint('awake')\n")
  assert not w.replies() and w.state["clock"] == w.state["sleeps"] == 9
  w.now = 9
  w.step("clock")
  assert "\nawake\n" in w.past()

@law("A pause holds a program, an ask and the agent", "return name in furb.held or", "return")
def _():
  w, id = start("for n in 'ab':\n  await bash('job ' + n)\nprint('through')\n")
  id = w.state["running"][0]
  w.step("run", f"pause('{id}')")
  w.done()
  assert not w.all("bash") and w.state["held"] == [id]
  w.step("run", f"resume('{id}')")
  w.step("run", f"pause('{id}')\nstop('{id}')")
  assert "by run" in w.past(id) and id not in w.state["running"] and not w.state["held"]
  w.replies() and w.reply("say('done')\n")
  w.step("run", "pause()")
  w.say("Wait")
  assert not w.replies()
  w.step("run", "resume()")
  w.reply("for n in 'ab':\n  await bash('deed ' + n)\nprint('over')\n")
  w.step("run", "pause()")
  w.done()
  assert not w.all("bash") and w.state["running"]  # its reply stands still too
  id = w.state["running"][0]
  w.step("run", f"stop('{id}')")
  assert id not in w.state["running"] and not w.replies()
  w.step("run", "resume()\npause('ask0')")
  w.say("Do it", "ask0", "bool")
  assert "Wait" in w.read
  while w.replies(): w.reply("say('later')\n")
  w.step("run", "resume('ask0')")
  assert w.replies()

@law("What another one runs stands in the past as by his hand, and not as a program of the agent", 'a.id[:3] == "run" or furb', "furb")
def _():
  w = World()
  w.step("run", "x = 1\n1 / 0\n", "@ada", "He pressed hold")
  [(who, text)] = [one for one in w.rows() if one[0][:11] == "by the hand"]
  assert who[:32] == "by the hand of @ada, not yours: " and text == f"# {who}\n#· He pressed hold\nx = 1\n1 / 0\n" and "1 / 0" not in w.past("program")
  assert "line 2, in <module>\n    1 / 0" in w.past(who[32:]), "line 1 of him is line 1"
  assert ["raised"] in [more for _, _, *more in w.told], w.told
law("The row at which a program raised says so", '"", "", "raised"', '"", ""')(LAWS[-1][1])
law("What the press of a person did stands above its program", '(did and f"#· {did}\\n") + ', "")(LAWS[-1][1])

@law("A command that fails raises with the two ends of what it wrote, and one that was ended with why", "value.pop()", "error")
def _():
  w, _ = start("for one in 'make', 'slow':\n  try: await bash(one)\n  except Refused as x: print('It says', x)\n")
  w.end(w.last("bash"), ["$ make, exit 2", "one\n" * 5000, 2, True])
  w.end(w.last("bash"), ["$ slow", "half", None, True], "it was stopped", "@ada")
  assert "It says $ make, exit 2\none\n" in w.past() and "one\n\n[12000 more characters]\none\n" in w.past() and "it was stopped. It wrote:\nhalf\n" in w.past()
law("A command that was ended says why", 'error + ". It wrote:" if error else value[0]', "value[0]")(LAWS[-1][1])


DUTY = "for id in [*asks]: answer(True, id)\n"
PROGRAMS = [DUTY, "x = await bash('a')\nprint(x)\n", "bash('slow')\nsay('ok')\n", "n = globals().get('n', 0) + 1\nprint('round', 'ab' * n)\n", "1/0\n", "await asyncio.gather(bash('a'), read('a.py', grep('x')))\n",
  "t = await read('a.py')\nawait write(t.append('z = 1'))\n", "for i in range(2): await asyncio.sleep(5)\n", "forget([], 'so far')\n", "v = await ask(bool, 'Is it?')\nprint(v)\n", "stop()\n", "def f():\n  'Mine.'\n\nprint(f())\n"]

def walk(seed, moment=-1):
  """What came is read, what is owed is answered, and the log makes the same agent again."""
  dice, w, words = random.Random(seed), World(), []
  def speak():
    words.append(f"word {len(words)};")
    w.say(words[-1])
  for n in range(40):
    if n == moment: speak()
    ids = [id for id in w.open if id[:5] != "reply"]
    match dice.choice(["say", "end", "end", "write", "write", "write", "kit", "control", "clock"]):
      case "say": speak()
      case "end" if ids: w.end(id := dice.choice(ids), *(True,) if id[:3] == "ask" else dice.choice([(), (), (["$ made", "half", None, True], "it was stopped", "@ada") if id[:4] == "bash" else (None, "broke")]))
      case "write" if w.replies():
        code, id = dice.choice(PROGRAMS), w.last()
        cut = dice.randrange(len(code))
        w.step("wrote", id, code[:cut])
        if dice.random() < 0.3: speak()
        w.wrote(id, code[cut:])
      case "kit": w.load("web", KITS["web"] * dice.randrange(2))
      case "control": w.step("run", dice.choice(["pause({0!r})", "stop({0!r})"]).format(dice.choice(["", *w.state["running"], *ids])))
      case "clock": w.now += 5; w.step("clock")
  for _ in range(99):
    for name in w.state["held"]: w.step("run", f"resume({name!r})")
    for id in [*w.open]:
      if id in w.open: w.reply(DUTY) if id[:5] == "reply" else w.end(id, *[True] * (id[:3] == "ask"))
    w.now += 5
    w.step("clock")
    if not (w.open or w.state["running"] or w.state["asks"] or w.state["held"]): break
  else: assert 0, "it comes to no end"
  assert all(word in w.read for word in words), "words that nobody read"
  for one in w.log:
    if one: assert it.step(one[0]) == one[1], "the same events make the same agent"
    else: it = heap(w.image)

def many(): return [walk(seed) for seed in range(20)]
law("The past grows only at its end", "me.sent, me.reply = len(transcript)", "me.sent, me.reply = len(transcript) - 1")(many)
law("The same events make the same agent", "loop.time()", "time.time_ns() % 1e9")(many)
law("A person is heard at each moment", "  me.idle += last", "  transcript[:] = [t for t in transcript if 'word 1;' not in t[1]]; me.idle += last")(lambda: [walk(3, moment) for moment in range(40)])

def shows(scene):
  """A red one says what stood there."""
  try: scene()
  except AssertionError as x: sys.stdout.write(getattr(x.__traceback__.tb_next.tb_frame.f_locals.get("w"), "past", str)()[-6000:]); raise

if __name__ == "__main__":
  once = sys.argv[1:] == ["--once"]  # for check/quick.py: no planted fault, no walk, and what is made of the engine is only written
  for text, scene, old, new in LAWS:
    shows(scene)
    if once: continue
    right = TEXTS[:]
    assert old in "".join(right), old
    TEXTS[:] = [t.replace(old, new) for t in right]
    try: scene()
    except Exception: sys.stdout.write(f"holds: {text}\n")
    else: sys.exit(f"BLIND: {text}")
    TEXTS[:] = right
  from python_minifier import minify
  less = HOME / "text/engine.min.py"
  TEXTS[0] = LESS = minify(TEXTS[0], remove_literal_statements=False, rename_globals=False, hoist_literals=False)
  for text, scene, *_ in LAWS[len(LAWS) * once:]: shows(scene)
  begun, walks = time.perf_counter(), range(*map(int, ("0" if once else (sys.argv[1:] or ["300"])[0]).split(":")))
  for seed in walks:
    try: walk(seed)
    except Exception: sys.stdout.write(f"RED at walk({seed}), the same one each time\n"); raise
  sys.stdout.write(f"{len(walks)} walks held, in {time.perf_counter() - begun:.0f} s\n")
  if not less.exists() or less.read_text().strip() != LESS.strip():
    less.write_text(LESS.strip() + "\n")
    sys.exit("engine.min.py is new: commit it too")
