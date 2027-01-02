"""The engine in a small world. Each law has a scene and a fault that breaks it, and random walks mix them all.
It writes engine.min.py too, which a model reads and an agent runs: engine.py without its comments, but for the opening. The walks play that one.
uv run -q --no-project -p 3.14 --with python-minifier==3.4.0 python -B check/engine.py [300 walks, or 1000:2000 of them, with no law where they begin behind 0]"""
import ast, builtins, contextlib, faulthandler, functools, gc, json, linecache, os, pathlib, random, re, sys, time, types
sys.path.insert(0, str(pathlib.Path(__file__).parent / "scripted"))
from scripted import words
HOME = pathlib.Path(__file__).parent.parent / "crates/furb-agent"
TEXTS, LAWS = [(HOME / one).read_text() for one in ("text/engine.py", "interpreter/kernel.py", "interpreter/crosses.py")], []
KITS = {"web": """'web: pages.'
COMMANDS = {"page": "Read a page"}
def page(url: str, show=None):
  "Read a page."
  return call("page", url)
@on("say")
def _hear(who, text, *wants): print("web heard " + text)
""", "rules": """'rules: of the folder.'
async def rules():
  "What holds here."
  return {"a.md": await bash("rules") + "\\n", "b.md": 'He said "no"'}
async def FIRST():
  yield "(known_rules := await rules())"
"""}
KITS["watch"] = (HOME.parent.parent / "kits/README.md").read_text().split("kits/watch/agent.py`")[1].split("```python\n")[1].split("```")[0]  # as it stands there
LENT = {}  # the parts of a new memory, which the host lends for its first step
sys.modules["_furb"] = types.SimpleNamespace(library=lambda name: LENT[name[6:]].encode() if name[:6] == " part " else b"")
time.strftime = lambda form, at=None, real=time.strftime: real(form, at or time.localtime(sys.modules["kernel"].loop.now))  # as the box has it
sys.unraisablehook = lambda what: None  # an old heap goes with its programs

compile = functools.lru_cache(999)(compile)  # a world costs its code once
DISK = {one: getattr(os, one) for one in ("stat", "lstat", "scandir", "access")}
def heap(kits=()):
  linecache.clearcache()
  vars(os).update(DISK)  # each kernel wraps them anew, and a thousand of these end in a RecursionError
  one = sys.modules["kernel"] = types.ModuleType("kernel")
  sys.modules.pop("crosses", None)
  engine, text, _ = TEXTS  # text: as boot() of interpreter.c names it
  exec(compile(text, "kernel", "exec"), vars(one))
  one.compile = compile
  one.begin(engine, kits)
  def step(data, real=one.step):
    LENT.clear()
    if '["begin", "' in data[:80]:  # the log holds all, and the agent hears the lines
      now, row, (kind, state, names) = json.loads(data)
      LENT.update({name: part for name, (_, part) in names.items() if isinstance(part, str) and len(part) > 99})  # an older host lends none
      data = json.dumps([now, row, [kind, state, {name: [line, len(part) if name in LENT else part] for name, (line, part) in names.items()}]])
    with contextlib.redirect_stderr(None): return real(data)  # the box has none
  one.step = step
  return one

class World:
  """The host of one agent: it keeps the log, does what is called for, and begins a new heap when the agent says so."""
  def __init__(self):
    self.log, self.open, self.read, self.said, self.told, self.now, self.row, self.file, self.sent = [], {}, "", [], [], 0, 0, "x = 1\ny = 2\n", []
    self.born()
  def crosses(self): self.step("set", f"define('crosses 1', {TEXTS[2]!r}, vars(sys.modules.setdefault('crosses', types.ModuleType('crosses'))))")
  def born(self, *state):
    self.image = [self.loads(name, code) for name, code in KITS.items()]
    self.heap = heap(self.image)
    self.log.append(None)
    self.step("set", "me.name, me.model, me.cwd = 'main', '', '.'")
    if state: self.crosses()
    self.step("begin", *state[:2])
  less, loses = frozenset(), False  # the kits of which an agent reads one entry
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
      assert self.loses or "Lost, wherever" not in str(words), words
      if kind == "reply":
        same, rows = words[1:]
        assert same == len(self.sent) or not same and (rows[:len(self.sent)] != self.sent or "program past" in [name for name, _ in rows[len(self.sent):]] or rows == self.sent), "the past grows only at its end, and after a cut once anew"
        self.sent = self.sent[:same] + rows
        self.runs(rows, not same)
        self.read += self.past("", rows)
        assert len(self.sent) <= len(now := self.heap.furb.transcript) and all(line == one and name in (was, "gone") for (was, line), (name, one) in zip(self.sent, now)) and "" not in self.state["held"] and self.replies() < 4
    for id, kind, *words in sorted(new, key=lambda one: one[1] != "begin"):
      if kind == "begin": self.born(*words) if words[2:] else self.crosses()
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
      exec(line, self.twin, {} if who == "first-now" else None)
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
    """The end of a call. A command that fails by its code brings no error but a value, [title, text, code, True], so play a fault in both forms."""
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
def also(*fault): law(*fault)(LAWS[-1][1])  # one more fault that the scene above sees

@law("No text that comes with furb asks a model to write down what it thinks, for which Claude stops a reply", "no fence and no prose", "no fence, and a thought is a comment")
def _():
  asks = r"(?i)thoughts? (is|are|goes?|stands?|belongs?) .{0,20}comment|(write|say|put|note|show|explain|tell)( me| down| out)* (your|what you|how you) (thought|think|reason)|think (aloud|out loud|step by step)|chain of thought"
  root = HOME.parent.parent
  texts = {"engine.py": TEXTS[0]} | {str(p.relative_to(root)): p.read_text() for how in ("kits/**/*.py", "kits/**/*.md", "kits/*/kit.toml", ".agents/skills/*/SKILL.md") for p in root.glob(how)}
  assert len(texts) > 60, "the kits and the skills are read too"
  assert not (found := [(path, it[0]) for path, text in texts.items() if (it := re.search(asks, text))]), found

@law("No string stands alone in the engine, so it has no docstring, and its opening is comments that the model reads", "class Refused(Exception): pass", 'class Refused(Exception): "No."')
def _():
  assert not (found := [n.lineno for n in ast.walk(ast.parse(TEXTS[0])) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str)]), found
  assert "# Your reply is one Python program" in TEXTS[0].partition("\nimport ")[0]
also("The opening stands in front", "# Your reply is one", "# It is one")

@law("print() writes where it is told, and refuses an option that nobody knows", "if file: file.write", "if file: return file.write")
def _():
  w, _ = start("import io\nf = io.StringIO()\nprint('a', 2, sep='-', end=';', file=f)\nprint('to', 'him', file=sys.stderr)\nprint('It holds', [f.getvalue()])\nprint('c', flash=1)\n")
  assert "It holds ['a-2;']" in w.read and w.read.count("a-2;") == 1 and "to him\n" in w.read and "argument 'flash'" in w.read
  assert "\n4\n" not in w.read, "what write() gives back is no output"

@law("What is owed is asked for while a kit looks at something and while a program holds itself", "if a.program and not (a.done()", "if not (a.done()")
def _():
  w, _ = start("x = 1\n")
  w.load("web", "async def _sees(): await call('look', 'web', 'now', [])\nstart(_sees)\n")
  w.say("Which?", "judge.ask7", "str")
  w.reply("pause(program.get())\nlater = 1\n")
  assert w.replies() and w.all("look") and w.state["held"] and re.search(r"You owe: judge.ask7 str. .*\(at line 1\)", w.past("turn").splitlines()[-1])
also("The turn says what is owed, and of which type", "*map(' '.join, asks.items())", "*asks")

@law("Each thing that a session begins with stands behind a program of its own, after a cut too, and he gets the same by writing it himself", 'filter(sets_up, transcript[n:])', 'filter(sets_up, transcript[n + 1:])')
def _():
  w, _ = start("(known_rules := await rules())\nknown_rules\nprint([one async for one in set_up()])\n")
  begun = [row for row in w.sent if w.heap.furb.sets_up(row)]
  assert w.sent[0][1][:10] == "# My setup" and w.sent[:len(begun)] == begun and "async def set_up(" in w.sent[0][1] and "def FIRST" not in w.past("first-kits") and "def rules" in w.past("first-kits") and "set_up()" in TEXTS[0].partition("\n# My setup")[0]
  w.done()
  *own, yields = [line for who, line in w.heap.furb.transcript if who[:5] == "reply"]
  assert own[0] == own[1] and own[0][:14] == "known_rules = " and own[0] in [line for _, line in begun]
  ran, made = "".join(line for who, line in begun if who[:8] == "program "), ast.literal_eval(words(yields))
  assert [*dict.fromkeys(who for who, _ in begun if who[:8] == "program ")] == [f"program first-{one}" for one in ("kits", "machine", "folder", "now")] and "".join(f"{one}\n" for _, one in made) == ran.partition("face(name))\n\n")[2]
  w.reply("known_rules = 'mine'\nsay('Hi')\nforget([], 'So far.')\n")
  w.done()
  w.say("Go on")
  w.reply("print('it is', known_rules)\n")
  assert "it is mine" in w.past()
  same = [row for row in begun if "first-now" not in row[0]]
  assert w.sent[:len(same)] == same and w.log.count(None) == 2
  assert "# My setup" not in [data for data, _ in filter(None, w.log) if json.loads(data)[2][0] == "begin"][-1], "the log would show the setup of before beside the new one"
also("The setup of before does not cross when nothing was read behind the cut", " if furb.me.sent or not sets_up(t)]", "]")
also("A kit shows its verbs, and set_up() alone says what comes at a start", ' and ast.get_docstring(one)]', "]")

@law("A start that a reply has read since the cut stays word for word, and what is new in it stands behind all", "  transcript[me.sent:] = ", "  transcript[:] = ")
def _():
  w, _ = start("await bash('long')\n")
  w.say("Cut")
  w.reply("say('So')\nforget((), 'short')\n")
  for word, who in ("One", "@ada"), ("Two", "first-mate"):
    w.say(word, who)
    if word == "One": w.done()  # a program still runs, and the setup is read at once
    w.reply(f"say('to {word}')\n")
  sent = [*w.sent]
  assert w.log.count(None) == 1 and "Two" in w.read and "Read a page." in w.past("first")
  w.done()
  w.end(w.last("bash"), ["$ rules", "New", 0])
  w.say("Three")
  behind = w.sent[len(sent):]
  assert w.log.count(None) == 2 and w.sent[:len(sent)] == sent and [who[:5] for who, _ in behind].count("first") == 1 and 'known_rules = {\n\'a.md\': """New' in w.past("first", behind) and ["first-mate", "Two"] in [one[:2] for one in w.told]
  w.say("Which?", "Mend the shed.ask7", "str")
  w.reply("say('Yes')\nforget(('urn',), 'shorter')\nawait bash('longer')\n41\n")
  w.say("Four")
  w.end(w.last("bash"), ["$ rules", "New", 0])
  assert w.past("turn").count("You owe") == 1 and "Which?" in w.past("Mend the shed.ask7") and "New" in str(w.sent).partition("Cut")[0] and "rules ran" not in str(w.sent)
  assert [who for who, _ in w.sent].index("program past") == len([*filter(w.heap.furb.sets_up, w.sent)]), "the setup, then the text, then what stays"
also("A row that was read keeps its name until a newer start replaces it", 't[0] = "gone"', 't[0] = "old"')
also("What an agent with a name of several words asks stays through a cut", "stay & {by, by.split().pop()} or", "by.split()[-1] in stay or")
also("A row whose name only ends as one that stays goes", "stay & {by, by.split().pop()} or", "by.endswith((*stay,)) or")
also("An agent whose name begins as the rows of a setup is seen as any other", '"(program )?first(-(kits|machine|folder|agent|now|text|first|here|mine))?"', '"(program )?first.*"')
also("What came behind the words stands in front from the next cut on", "  transcript[me.sent:] = ", "  transcript[n:] = ")
also("While a program still runs, the first reply behind a cut finds the setup as it is now, and once", "if me.reply and not (me.sent or thinks):", "if 0:")
also("The text of a cut stands behind the setup, and what stays word for word behind it", "if not sets_up(t)]", "if not sets_up(t)][::-1]")
also("What stands at the start already is not told again behind it", "new.remove(t)", "pass")

@law("Behind a cut whose program still runs a setup that asks nothing of the machine wakes the model by itself", "loop.call_later(1, int) and ", "")
def _():
  w, _ = start()
  w.heap.furb.kits["rules"].pop("FIRST")  # this very memory begins anew
  w.reply("forget()\nawait bash('long')\n")
  w.say("One")
  if w.state["clock"]:
    w.now = w.state["clock"]
    w.step("clock")
  assert w.replies() and "One" in w.read, w.open

@law("What stays through a cut is named by the setup, and not read a second time", "and not (sets_up([who]) and sets_up([name]))", "and not sets_up([who])")
def _():
  w, _ = start("print('It is long. ' * 50)\n")
  KITS.update(long="async def MINE(): yield \"print('It is long. ' * 50)\"\n", list="def task(title): print('listed ' + title)\nasync def MINE(): yield \"task('Bread')\"\n")
  try:
    w.reply("say('Hi')\nforget([who for who, text in transcript if 'long. It' in text])\n")
    w.done()
  finally: del KITS["long"], KITS["list"]
  assert "It stands in reply" in w.past("first-agent") and w.past().count("It is long. It is") == 25 and "listed Bread" in w.past("first-agent"), w.past()
also("What a setup runs finds a verb of a kit that has the name of a thing of Python", "stuck, typed", "stuck, current as task, typed")

@law("No other Text than that of furb comes in, and a str with no path says so", "del Text", "0")
def _(): assert "cannot import" in start("from kernel import Text\n")[0].past() and "Refused: write(path, text)" in start("await write('x')\n")[0].past()
also("write() of a str with no path says what it lacks", "if type(text) is str", "if 0")

@law("What gather() held back beside a fault is told once, also what ends later", "error and not (at[current].done()", "not (at[current].done()")
def _():
  for worse, told in (None, [1, 0, 1, 0]), ("Worse", [1, 1, 1, 1]):
    w, _ = start("async def both(x): await asyncio.gather(bash('lint ' + x), bash('test ' + x))\nawait asyncio.gather(both('a'), both('b'))\n")
    lint, test, other, last = [id for id in w.open if id[:4] == "bash"]
    w.end(lint)
    w.end(test, ["$ test a, exit 1", "Bad\n", 1, True])
    w.end(last, error=worse)
    w.end(other)
    assert [w.past().count(one) for one in ("lint a ran", "lint b ran", "Bad", "Worse")] == told, w.past()
  w, _ = start("await asyncio.gather(bash('a'), bash('b'))\n")
  for id in [*w.open][-2:]: w.end(id, error="Late")
  assert w.past().count("Late") == 2
also("A fault behind that of the first one is told", "error and not (at[current].done()", "error and not (0")
also("A fault that ends a gather() inside another that is over is told once", "t._asyncio_awaited_by and not name or", "name is None or")

@law("A command that fails is told once, though a program only waits for its end", '"completion" in str(f)', "0")
def _():
  for code in "await asyncio.wait([bad])\n", "await asyncio.wait([bad])\nawait bad\n", "async for one in asyncio.as_completed([bad]): pass\n":
    w, _ = start("bad = bash('bad')\n" + code)
    w.end([*w.open][-1], ["$ bad, exit 1", "Bad\n", 1, True])
    assert w.past().count("Bad\n") == 1, (code, w.past())
  w.load("waits", "@on('say')\nasync def _bad(*_):\n  running['it'] = current.get()\n  await asyncio.sleep(0)\n  del running['it']\n  1/0\n@on('say')\nasync def _sees(*_): await asyncio.wait([running['it']])\n")
  w.say("Go")
  assert w.past().count("ZeroDivisionError") == 1, w.past()
also("So is a fault of a hook for which another one waits", "_awaited_by and not name or", "_awaited_by or")

@law("What a task gathers behind the end of its program is told to nobody, and what nobody awaits is told", "(a.heard or all(at[current].done() for _, at in a.waits))", "1")
def _():
  for code, tells in ("async def both(): await asyncio.gather(bash('one'), bash('two'))\n_ = asyncio.create_task(both())\n", 0), ("_ = asyncio.gather(bash('one'), bash('two'))\n", 1):
    w, _ = start(code)
    for id in [id for id in w.open if id[:4] == "bash"]: w.end(id)
    assert w.past().count("one ran") == tells, w.past()

@law("A call that somebody awaits is not told", "error and not (at[current].done()", "0 and (0")
def _():
  w, id = start()
  w.part(id, "one, two = bash('one'), bash('two')\ngot = await one\ngot = await asyncio.gather(two, bash('three'), return_exceptions=True)\n")
  for _ in "ab": w.done()
  w.end(w.last("bash"), error="4644")
  w.end(id, {"read": 4644})
  assert "4644" not in w.past() and "ran" not in w.past(id) and not w.replies()
  w, _ = start("early = bash('early'), bash('other')\n")
  w.say("Go on")
  w.reply("got = await asyncio.gather(*early)\n")
  w.load("web", "async def _looks(): await asyncio.gather(*map(bash, 'ab'))\nstart(_looks)\n")
  for _ in "abc": w.done()
  assert not w.past("bash") and not w.replies()
  w.load("sees", "@on('call')\ndef _sees(kind, *_): kind == 'bash' and [*calls.values()][-1].add_done_callback(print)\n")
  w.say("Go on")
  w.reply("bash('seen')\n")
  w.done()
  assert "seen ran" not in w.past(), w.past()
also("What a kit gathers is told by nobody", "not at.get(program) or error", "at.get(program) and error")
also("One that ended before gather() took it is not told", "    self.heard = True\n    return super().result()", "    return super().result()")

@law("One replace() takes many changes of a text, each once, and one that does not stand there changes nothing", "      self = Text(self.path, str.replace(self, old, new, count or n), self.disk)\n    return self", "    return Text(self.path, str.replace(self, old, new, count or n), self.disk)")
def _():
  w, _ = start("""t = Text('a.txt', 'one\\ntwo\\n')
print('has', t.replace({'one': '', 'two': 'three'}).lines, t.replace('o', '0', 0).lines, t.replace('o', '0', 1).lines)
await write(t.replace({'one': '1', 'four': '4'}))
""")
  assert "has ['', 'three'] ['0ne', 'tw0'] ['0ne', 'two']" in w.past() and "holds this 0 times: 'four'" in w.past() and not w.all("write"), w.past()
  w.reply("t.replace('o', '0')\n")
  assert "holds this 2 times: 'o'" in w.past()
also("A text that stands there twice is changed where the count says so alone", "or n > 1 and count is None", "")

@law("A text that grew by +, or out of its parts, is written to the file that it came from, and alone it shows whole", "setattr(furb.Text, do.__name__,", "setattr(furb, '_',")
def _():
  w, _ = start("""t = Text('a.txt', 'one\\n', 'one\\n')
t = t[:4] + 'two\\n' + t[4:]
t
print([t[:3]], t[0])
write(t.replace('two', 'three'))
""")
  assert "['one'] o" in w.past() and w.open[w.last("write")][1:3] == ["a.txt", "one\nthree\n"] and 't = """one\ntwo\n"""' in w.past(), w.past()
also("What grew shows whole", 'if isinstance(value, Part): value = str(value)', "pass")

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

@law("A person is answered beside a reply, and what came of it is read at once", " * 2 or me.reply in new", " * 2")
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

@law("An agent of another project is no person: its word waits for a thought, and nobody owes it one", """own = "'@" in""", 'own = "@" in')
def _():
  w, old = start()
  w.say("And this?", "main@github.com")
  assert w.last() == old
  w.wrote(old, "x = 1\n")
  assert "You owe: nothing" in w.sent[-1][1]
also("Nobody owes a word to an agent of another project", """owes = "'@" in""", 'owes = "@" in')

@law("A kit with a call of its own stands before all that begins, bash() too, and hears each once", 'furb.call = verbs["call"]', "pass")
def _():
  w, _ = start()
  for name in "one", "two", "one": w.load(name, "def call(kind, *words, **k):\n  if 'rm' in words: raise Refused('not that')\n  tell('door', kind)\n  return below['call'](kind, *words, **k)\n")
  w.reply("print(await bash('ls'))\nawait bash('rm')\n")
  assert w.past("door").count("bash") == 2 and w.all("bash") == ["ls"]
  w.done()
  assert "ls ran" in w.past() and "Refused: not that" in w.past() and w.replies()
  w.load("two")
  w.reply("bash('pwd')\npass\n")
  assert w.past("door").count("bash") == 3
also("Each is asked once, also after one loads again or goes", '= verbs.copy()', "= vars(furb)")

@law("A kit brings verbs and hooks, and takes all back", "if f.__module__ != name]", "]")
def _():
  w, _ = start("page\n")
  assert "<function page" in w.past() and "def page(url: str, show=None):\n    \"\"\"Read a page.\"\"\"" in w.past("first") and "web heard Hello" in w.past()
  w.step("run", "page('b')")
  assert w.all("page") == ["b"]
  w.load("web", KITS["web"].replace("heard", "HEARD") + "async def _sees(): await call('look', 'web', 'now', [])\nstart(_sees)\n")
  w.say("Again")
  assert "web HEARD Again" in w.past() and "web heard Again" not in w.past()
  w.load("web")
  assert w.told[-1][0] == "kit web" and not w.all("look")
  w.reply("page\n")
  assert "NameError" in w.past() and w.past("kit web") == "kits.pop('web', 0)\n"

@law("A value stands once in a start, under its name, a dict with a row for each key", "if v and type(v) is dict else", "if 0 else")
def _():
  KITS.update(data="""async def FIRST():\n  yield "(known := {'a': 'One, two', 'b': '', 'c': {'d': 'e'}})"\n  yield "(few := [*known][:2])"\n""", quiet="'quiet: it hears.'\n")
  try: w, _ = start()
  finally: del KITS["data"], KITS["quiet"]
  first = w.past("first")
  assert "known = {\n'a': 'One, two',\n'b': '',\n'c': {'d': 'e'},\n}" in first and "few = ['a', 'b']" in first and "known_rules = {\n'a.md': " in first and w.twin["known"] == {"a": "One, two", "b": "", "c": {"d": "e"}}
  w.load("quiet", "'quiet: it hears more.'\n")
  w.load("quiet")
  w.load("quiet", "'quiet: it hears.'\n")
  assert all(line for _, line in w.heap.furb.transcript) and "quiet" not in w.past()
also("A kit that shows nothing leaves no empty row", "if face(name): tell", "tell")

@law("What a person typed is a command until it goes, in the place of one of a kit, also in the next heap. What the agent described is one too, in the place of none", "if loop.own != own(): share()", "")
def _():
  w, _ = start("x = 1\n")
  told = lambda: [call[2] for one in w.log if one for call in json.loads(one[1])["calls"] if call[0] == "commands"][-1]
  assert told()[""] == {} and "page" in told()["web"]
  w.step("run", "# @ada\nclass Odd:\n  def __repr__(self): 1/0\ndef goal2(goal: str, n=Odd()): 'Reach it.\\nMore'\ndef page(one: Lacking): return 'mine'\ndef _mine(): pass")
  assert told()[""] == {"goal2": [["goal: str", "n=None"], "Reach it."], "page": [["one: Lacking"], ""]} and told()["web"] == {}, told()
  w.step("run", "# @ada\nprint('it is', page('x'))")
  assert "it is mine" in w.past(), w.past()
  w.step("run", "forget()")
  w.done()
  assert [*told()[""]] == ["goal2", "page"], told()
  w.step("run", "# @ada\ndel goal2, page")
  assert told()[""] == {} and "page" in told()["web"]
  w.say("Go on")
  w.reply("def mends(what): 'Mend it.'\ndef page(): 'His.'\ndef bare(): pass\n")
  assert told()[""] == {"mends": [["what"], "Mend it."]} and "page" in told()["web"]
also("A kit keeps no command of a name that he typed", " if not (name and k in loop.own)}", "}")
also("His own function runs, and not the verb of its name", "Sure(loop.own)", "Sure()")
also("A type that nobody bound yet stands as he wrote it", ", annotation_format=3", "")
also("None begins with _", 'if k[0] != "_" and type(f)', 'if type(f)')
also("The agent takes the name of no verb", " and k not in verbs and \"rep\"", " and \"rep\"")
also("What the agent did not document is no command", "f.__doc__ and k not in verbs", "k not in verbs")
also("A default that cannot be written is none", "p if p.default is p.empty else p.replace(default=None)", "p")

@law("What is bound and what is unread crosses into the next heap", "*asks, *news,", "*asks,")
def _():
  w, _ = start("apple = 4\nglobals().update({f'pear{n}': 1 for n in range(60)})\nme.page = page\nstop = came = kits = history = names = True\ndef two(x):\n  'Twice.'\n  return x * 2\nclass C:\n  def __getattr__(self, k): raise KeyError\nc, t, N = C(), [Text('p', 'q') + 'r', two], 4\nme.web, me.c, me.old, wide = {'at': 2.5}, c, str.__new__(Out, 'b\\n'), ['wide'] * 999\nme.old.path, me.old.disk, me.old.mark = 'x', None, 6\nexec('def eight(x=N): return t[1](x)')\nprint('old')\nlong = eight and bash('long')\nme = True\n", who="@ada")
  w.step("run", "# @ada\nstop('it')\nnames = 7\nN += 1\nprint('his', names, N)\ndel stop")
  assert "his 7 5" in w.past()
  w.load("web", KITS["web"] + "# newer\n")
  w.reply("apple += 1\nsay('Hi')\nforget([], 'Ada came.')\n")
  w.done()
  assert "print('old')" not in w.past() and "forget([], 'Ada came.')\nHello\n" in w.past() and (one := w.past("first")).endswith("names = 7\ndef two(x):\n    'Twice.'\nclass C:\n    ...\nc: C\nt: list  # 2 long\nN = 5\nwide: list  # 999 long\ndef eight(x=4):\n    ...\nme = True\n")
  assert "# 60 more names are in globals()\napple = 5\n" in one and "rules ran" in one and "iterable" not in one and all(one.count(f'"""{name}: ') == 1 for name in KITS)
  w.say("Go on")
  id = w.last()
  w.part(id, "del __builtins__, me\nexec(\"page('there')\", {})\nprint(names, eight(), me.web['at'], t[0].path + t[0][1], inspect.getsource(eight)[:9], type(me.c) is C, f'{me.old}/{await long}/', me.old.disk, me.old.mark)\n(await long).code\n")
  assert w.all("page") == ["there"]
  w.done()
  assert "7 8 2.5 pr def eight True b/long ran/ None 6\n0\n" in w.past(id)
  w.wrote(id, "print('unread')\nstart(forget)\n")
  w.done()
  assert w.log.count(None) == 3 and "unread" in w.read and (told := w.past("", w.sent)).startswith(one.rpartition("# Who I am")[0]) and told.count("from before\n") == 1
  for one in "abcdefghijklmnopqrstuvwxyz": w.reply(f"_{one} = print('_g', '{one}')\n")
  w.reply("forget()\n")
  w.done()
  assert "_h = " in (one := w.past("first")) and "_g = " not in one
also("A def by exec() keeps its text", '"exec": runs, ', "")
also("One line that a command wrote loses its line break", "else one, *code", "else text, *code")
also("So does that of an older furb", "furb.Out: lambda", "0: lambda")
also("A part that an older furb does not lend is taken where it stands", "LEFT.get(k) or ", "")
also("What an agent noted on it crosses too", "x[:]), vars(x))", "x[:]))")
also("A start shows what the last twenty programs name", "[-20:]", "")
also("A word of a string names nothing", '"name", 0', '"value", 0')
also("What a kit gave crosses, also with a newer text", 'furb.kits[at]["settings"] if at in furb.kits else ', "")
also("A value that answers no question is named, and the rest crosses", 'except Exception: return f"{k}:', 'except OSError: return f"{k}:')

@law("The image of a start holds the kits, and none that reads me as it loads", '<= {"told", "commands"}', "or 1")
def _():
  w = World()
  w.done()
  assert w.log.count(None) == 1 and "Read a page." in w.past("first") and "load(" not in w.log[1][0]
  for code in ("say('Hi')", "stop('bash1')", "at = me.cwd", "at = loop.time()"):
    try: heap([w.loads("early", code)])
    except Exception: continue
    raise AssertionError(code)
  assert heap([w.loads("own", "me.jobs = [1]")]).furb.me.jobs == [1]

@law("Each kit is asked for its steps once those before it ran", "[*kits]:", "[*kits][::-1]:")
def _():
  KITS.update(slow="async def FIRST():\n  print('aside')\n  yield repr((await bash('slow'))[:])\nasync def HERE(): yield \"'of the folder'\"", gone="async def FIRST(): yield 'gone = 1'\ndef going(): 'Goes.'", odd="FIRST = {'odd': 3}\nclass Lost(Exception): 'Gone.'", far="async def _far(): return {'a': await bash('far'), 'b': {'c': 'x' * 30000 + 'deep' + 'x' * 30000}}\nFIRST, HERE = {'far_ones': _far, 'none': lambda: ''}, 'far_ones'")
  try: w = World()
  finally: del KITS["slow"], KITS["gone"], KITS["far"], KITS["odd"]
  for one in "rules", "slow", "far":
    assert w.all("bash") == [one]
    if one == "slow": w.load("gone")
    w.done()
  told = "\n".join(text for who, text, *_ in w.told if who[:5] == "first")
  at = [told.index(one) for one in ("rules ran", "slow ran", "The kit odd: ", "['first-folder', 'of the folder'", "me.name, ")]
  assert at == sorted(at) and "gone = 1" not in told and "The kit gone" not in told and "class Lost(Exception):" in told and ["first", "history.append(['first', 'aside'])"] in w.told and w.sent == [] and "\n'a': 'far ran'" in (far := w.past("first-machine")) and "none =" not in far and "deep" not in far
  w.step("run", "print(far_ones['b']['c'][30000:30004])")
  assert w.told[-1][1] == "deep"
  w.step("run", "print(known_rules['b.md'])")
  assert w.told[-1][1] == 'He said "no"'
also("What such a kit gave is whole for a program, and only its row is cut", "(k for k, f in first", "(bound(k, v) for k, f in first")
also("A kit in the form of furb 0.5 gives what it gave, each value behind its name", 'if type(first := kit.get("FIRST")) is dict', "if 0")
also("What is of the folder stands behind all that is alike", 'dict(machine="FIRST", folder="HERE"', 'dict(folder="HERE", machine="FIRST"')
also("A kit with a wrong FIRST costs no other one its own", "except Exception as x: yield part", "except KeyError as x: yield part")
also("A kit that is turned off while the start runs is asked for nothing more, and is no fault", "kits.get(name, {}).get(door)", "kits[name].get(door)")
also("What stands behind a faulty step of the start runs as a program of its own", "step = await anext(steps, None)", "step = 'Refused' not in transcript[-1][1] and await anext(steps, None)")

@law("A broken line takes from a reply what stands behind it alone, and half a block never runs", "else whole(said)", "else said")
def _():
  w, id = start()
  w.wrote(id, "bash('one')\nfor n in 1, 2:\n  bash('half')\n   bash(n)\n")
  assert w.all("bash") == ["one"] and "Each statement above this one ran" in w.past(id) and "\n# for n in 1, 2:\n" in w.past(f"program {id}"), w.past()[-900:]
  w.reply("try: bash('two')\nfinally: x = 1\n】【 Doue\n")
  assert w.all("bash") == ["one", "two"], w.past()[-900:]
also("Half a block", ' or "\\n" not in ast.unparse(last)', " or 1")

@law("A heredoc or a program in a text holds the quotes of the text around it as they stand", "+ mended(said[len(good):])", "+ said[len(good):]")
def _():
  w, id = start()
  one, two, three = 'cat > a.py <<\'PY\'\n"""Of a."""\nx = \'\'\'b\'\'\'\nPY\npython3 <<-EOF\n"""c"""\n\tEOF\necho {d}', 'cat <<PY\n"""\\t\nPY\n', 'rep(\'\'\'a\n\'\'\', \'\'\'b\\n\'\'\')\nx = \'\'\'\nc\'\'\'\n'
  for text, got in (f'x = """x"""\nbash(r"""{one}""")\ny = 1\n', one), (f'for n in 1, 2:\n  bash("""{two}""" + str(n))\n', two.replace("\\t", "\t") + "2"), (f"bash(r\'\'\'{three}\'\'\')\ny = 2\n", three), ('bash("""cat <<PY\n""" + str(3) + """\nPY""")\n', "cat <<PY\n3\nPY"):
    w.reply(text)
    assert w.all("bash")[-1:] == [got], w.past()
    while w.all("bash"): w.done()
  w.reply('bash("""cat """PY")\ny = 1\n')
  assert not w.all("bash") and "SyntaxError" in w.past(), w.past()
also("What Python takes stays as it is", "(good := whole(said))", "(good := '')")
also("A text with no mark of a raw one keeps what it escapes", "+ repr(m[1]) + m[0]", "+ repr(m[1]) + 'r' + m[1]")
also("It ends where all is whole, and not at the first such quote", "== all: return all", "!= 0: return all")

@law("What never ran of a reply that was cut stands there as a comment that says so", 'a.rest and "Never ran:\\n" + a.rest', "a.rest")
def _():
  w, id = start()
  for one in "bash('one')", "bash('two')": w.step("wrote", id, one + "\n")
  w.end(id, None, "cut: it broke off")
  assert w.all("bash") == ["one"] and "# Never ran:\n# bash('two')" in w.past(id), w.past(id)

@law("What ends while a reply thinks waits for it, so a person who asked gets his word", 'me.reply in new', '"reply" in str(new)')
def _():
  w, id = start(who="@ada")
  w.wrote(id, "bash('make', show=span())\nbash('late', show=span())\n")
  thinks = w.last()
  w.done()
  assert w.last() == thinks
  w.say("More", "@ada")
  assert w.last() != thinks and thinks not in w.sent[-1][1] and w.replies() == 1 and "stopped" not in w.past()
  w.done()
  w.reply("held.add('plan')\nawait bash('two')\npass\n")
  assert not w.replies()
  w.now += 21
  w.step("clock")
  w.reply("1\n")
  w.done()
  assert "make ran" in w.read and "a person a say()" in w.sent[-1][1]
also("What else ends waits for the newest program, so that one reply reads both", "if me.reply in running", "if 0")
also("It waits 20 s at most", ".since + 20", ".since + 99")
also("A name that a kit keeps in held, as of a skill that is on, ends no wait", "held & calls.keys()", "held")
also("A reply that wrote nothing yet begins again with the new word, and nothing says stopped", "running[id].cancel()\n", "pass\n")

@law("A beginning with no cut tells no name again", "furb.me.sent or ", "")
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
  assert w.log.count(None) == 2 and "it broke 42" in w.past() and "went on" not in w.past() and "raw" not in w.past() and "kept" not in w.past("first") and "not cross" not in w.past("first")
also("What a kit waited for before a cut is told to nobody", "a.program, a.at, a.heard = by, at, not by", "a.program, a.at = by, at")

@law("What an agent made is the same behind each cut, and no line of it ran again", '(f := vars(b).get("__init_subclass__"))', "(f := 0)")
def _():
  w, _ = start("""import dataclasses, enum, functools, typing, weakref
class Plug:
  __slots__, all = (), []
  def __init_subclass__(cls, /, tag): Plug.all.append(tag)
class One(Plug, tag='a'):
  __slots__ = 'it', '__weakref__'
  def __init__(self): self.it = [self]; super().__init__()
@dataclasses.dataclass(frozen=True)
class Point: x: int = 1
class Red(enum.Flag):
  A = enum.auto()
  B = enum.auto()
class Worse(Exception):
  def __init__(self, a, b): self.b = b
def counts():
  n = 0
  def up():
    nonlocal n
    n += 1
    return n
  return up, lambda: n
one, both, (up, saw), bad, T, show = One(), Red.A | Red.B, counts(), Worse(1, 2), typing.TypeVar('T'), span(2, 3)
hears = on('later')
near, cached, UserId, count = weakref.ref(one), functools.lru_cache(up), typing.NewType('UserId', int), type('count', (), {})
now = up()
""")
  looks = ["Plug.all, one.it[0] is one, near() is one, One.__slots__", "Point(), hash(Point()) == hash((1,)), Point.__annotate__(1)", "both, both is Red(3), [*Red]", "bad.args, bad.b, saw(), up.__closure__[0] is saw.__closure__[0]", "T, UserId(3), type(count()) is count, cached.cache_info()", "sorted(show(['a', 'b', 'c', 'd'])), inspect.getsource(counts)[:12], len(source('furb')), len(source('first-kits'))"]
  def look():
    w.step("run", f"print([*map(eval, {looks})])")
    return w.told[-1][1]
  was, text = look(), TEXTS[0]
  for n in 1, 2:
    TEXTS[0] = text.replace("import ast", "\n" * n + "import ast", 1)  # a newer furb
    try: w.step("run", "forget()"); w.done()
    finally: TEXTS[0] = text
    assert w.log.count(None) == n + 1 and look() == was.replace(str(len(text)), str(len(text) + n)), look()
also("The text of a newer furb stands as it is behind what an agent kept of the older one", '"" if file[:5] in ("furb", "first") or file in furb.kits else ', "")
also("Two that share a thing share it behind a cut", "if id(one) in DICTS", "if 0")

@law("What is too large for a new memory goes from the largest on, with its size, and all else comes along", "key=size.get)[::-1]", "key=size.get)")
def _():
  was = TEXTS[2]
  for most, code, stays in (12_000_000, "small, words, sums, number = [41], 'x' * 4_000_000, (*range(1_000_000),), 1 << 32_000_000\n", r"'small', '\w+'"), (60_000, "small, words = [41], 'x' * 300_000\n", ""):
    w, _ = start(code)
    w.loses = True
    TEXTS[2] += f"\ndef bytes(n):\n  if n > {most}: raise MemoryError\n"
    try:
      w.step("run", "forget()")
      w.done()
    finally: TEXTS[2] = was
    w.step("run", "print('has', me.name, [k for k in ('small', 'words', 'sums', 'number') if isinstance(globals().get(k), (list, str, tuple, int))])")
    assert re.search(rf"has \w+ \[{stays}\]", w.told[-1][1]) and w.past("furb").count(" bytes do not fit") == 2, (w.told[-1], w.past("furb")[-900:])
also("Where something else fills the memory all names go, are named, and the agent goes on", "most = max(sum(size.values()) / 4, 1e6)", "if (most := sum(size.values()) / 4) < 1e6: raise")

@law("What cannot cross goes and is named, all else comes along, and each fault says what it was", "return gone, (type(x).__name__,)", "return str, ()")
def _():
  w, _ = start("""import threading
async def waits(): await asyncio.sleep(9)
class Node:
  def __init__(self, name): self.name, self.links = name, set()
  def __hash__(self): return hash(self.name)
kept, box, left, job, a, b, look = [1], {'n': 7, 'q': threading.Lock()}, filter(None, (n for n in [1])), asyncio.create_task(waits()), Node('a'), Node('b'), grep
a.links.add(b); b.links.add(a)
""")
  w.loses, was = True, w.heap
  w.step("run", "forget()")
  w.done()
  assert w.heap is not was and w.replies() and all(one in w.past("furb") for one in ("'box': 'lock'", "'job': 'Task'", "'left': ", "'a': ")), w.past("furb")
  w.reply("pass\n")
  for code, said in ("print('has', kept, box['n'], look('a')(['a']))", "has [1] 7 {1}"), ("box['q'].acquire()", "'lost lock' object has no attribute"):
    w.step("run", code)
    assert said in w.told[-1][1], w.told[-1]
  twice = lambda: {one for one in object.__subclasses__() if "lost lost" in one.__name__}
  was = twice()
  gc.disable()
  w.step("run", "late = threading.Lock()\nforget()")
  w.done()
  gc.enable()
  assert twice() <= was
  assert "stood: {'late': 'lock'}" in w.past("furb") and not w.replies(), w.past("furb")
also("A look for the place of a class makes none, or each cut has twice as many of them", "found(*at, 1)", "found(*at)")
also("Work that still ran at a cut wakes its agent", '"reply" * ("Task" in str(less))', '""')
also("One that fails as it comes back goes too, before the new memory hears of it", 'for k in "", "", *own:', "for k in ():")

@law("A start that raises holds nobody, and people and the agent read why", '(lambda _: running.pop("first"))', '(lambda t: t.exception() or running.pop("first"))')
def _():
  for code, why in ("5", "TypeError"), ("'(news := [1])'", "furb needs"), ("'call = 5'", "furb needs"):
    KITS["odd"] = "async def FIRST(): yield " + code
    try: w, _ = start("say('Hello')\n", who="@ada")
    finally: del KITS["odd"]
    assert why in w.read and why in str(w.told) and w.said == ["Hello"]
also("A setup that takes a name of furb for its own costs that step alone, and not the session", "vars(furb).update(odd)", "0")

@law("A text stands as Python with nothing changed", "|[{q}]\\Z|", "|")
def _():
  dice, literal = random.Random(1), heap().literal
  for n in range(4000):
    text = "".join(dice.choices(["'", '"', '"""', "'''", "\\", "\n", "\r", "\0", "\ud800", "a", "\xe9", "{", "#"], k=n % 14))
    assert ast.literal_eval(literal(text)) == text, repr(text)

@law("What a running program asks of furb is not named as a helper", 'k[0] in "abr" or ', "1 or ")
def _():
  w, _ = start("call('furb', {'do': 'end'})\nbash('make')\nawait say('Hi')\nsay('Ho')\nprint('after')\n")
  assert w.said == ["Hi", "Ho"] and [text for who, text, *_ in w.told if who[:5] == "reply"] == ["after"] and re.search(r"What runs: furb\d+, bash\d+$", w.past("turn"))
  w.reply("await call('look', 'x')\n")
  w.say("And?")
  assert "look" not in w.past("turn").splitlines()[-1]
also("What outlives its program is named", " or calls[k].program not in running", "")
also("An await of say() or answer() goes on at once, and shows nothing", "  a.set_result(None)\n  return a\n", "  return a\n")

@law("One ask of a person costs one reply, as one of an agent does, and his word beside it is still owed", "news - asks.keys() -", "news -")
def _():
  for who in "judge", "@ada":
    w, _ = start("say('Hello')\n", who="@ada")
    w.say("Lunch?", "@ada to @bob")
    assert not w.replies()
    w.say("Good?", f"{who}.ask7", "bool")
    assert "Lunch?" in w.read
    w.reply("print(1)\nanswer(True, 'ask7')\n")
    assert not w.replies() and "a person a say()" not in w.past("turn").splitlines()[-1]
    w.say("And this?")
    w.say("Good?", f"{who}.ask8", "bool")
    w.reply(f"answer(True, '{who}.ask8')\n")
    assert w.replies() and "a person a say()" in w.past("turn").splitlines()[-1]
also("What a person says to another one is read later, and wakes nobody", '" to @" not in', '" to @@" not in')
also("A word of a person that no reply began on stays owed when he asks something beside it", ".keys() - thinks}", "}")
also("The id of an ask holds without whose it is", "owed.endswith(id)", "owed == id")
also("An answer to an agent takes no debt to a person", "news.discard(program.get())", "settled()")

@law("A stop of a person ends what furb itself asks too, and nothing begins before he speaks, also when he stops one reply by its name", 'name[:5] in "reply"', "not name")
def _():
  w, _ = start("x = 1\n")
  for by_name in False, True:
    w.step("run", "# furb\nstart(lambda: ask(str, 'What stays?'))")
    assert w.replies() == 1 and w.state["asks"]
    w.step("run", f"# @ada\nstop({w.last() if by_name else ''!r})")
    assert not w.replies() and not w.state["asks"]
  w.step("run", "# @ada\nforget()")
  w.done()
  w.say("Good?", "judge.ask7", "bool")
  assert w.log.count(None) == 2 and not w.replies()
  w.say("Go on")
  assert w.replies()
also("What a person holds or stopped stays so over a cut of the past", 'news held calls"', 'news calls"')

@law("Replies with nothing new, as in prose that is no program, end in a question", "me.idle < 4", "1")
def _():
  w, _ = start()
  w.say("Do it", "judge.ask7", "bool")
  w.say("And this", "@ada.ask8", "bool")
  for n in [*range(9), *"abcdefghi"]: w.reply(f"print('case {n}')\n")
  assert w.replies()
  for n in range(9): w.replies() and w.reply("print('same')\n" if n % 2 else f"I think {'so ' * n}is right\n")
  assert 'with "And this"?' in w.open[w.last("ask")][3] and not w.replies(), w.open
  assert '["ask", "reply", "@people"' in str(w.log)
  assert w.state["asks"] == ["@ada.ask8"] and '"judge.ask7", null, "My replies' in str(w.log)
  w.end(w.last("ask"), "Try b")
  assert w.replies()
also("Who tries another thing each time goes on", '(code in seen or last[:3] == "Tra") + 0.25', "1")
also("What a person asked stays while its agent is stuck", 'id[0] == "@" or ', "")

@law("A program that shows something behind its own cut had a model", "4 * (who == me.reply and not code)", "4 * (not code)")
def _():
  w, _ = start()
  for word in ["yes", "yes", "yes", ""]:
    w.end(w.last(), None, "no such program: python3")
    assert "no such program: python3" in w.open[w.last("ask")][3] and not w.replies()
    word and w.end(w.last("ask"), word)
  refused = "refused: by a safety check"
  for one, why in ("Mend it", "cut: the maker left"), ("", refused), ("Mend it", refused):
    one and w.say(one)
    w.end(w.last(), None, why)
    assert w.replies() and not w.all("ask"), "what the model did it hears itself"
  w.end(w.last(), None, why)
  assert f'No model answers: {why}. How do I go on with "Mend it"' in str(w.open) and not w.replies()
  w.end(w.last("ask"), "yes")
  w.reply("say('Well')\nforget()\n41\n")
  w.done()
  assert w.replies() and not w.all("ask")
also("What was refused twice in a row goes out no third time", '"ref": 2', '"ref": 1')
also("A word of a person begins that count again, and is the work that the question names", "furb.me.idle, furb.me.about = 0,", "furb.me.idle, furb.me.about = vars(furb.me).get('idle', 0),")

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
  w.step("wrote", w.last(), "x = (")
  w.step("run", f"stop('{w.last()}')")
  assert '# say("""1. Salt\n# 2. Ro\n' in w.read and "stopped at line 0 by run" in w.read and "No model answers" not in str(w.log) and w.said == ["Later"]
also("A reply that was stopped is no model that does not answer", '"sto": 0, ', "")

@law("A stop of a program ends all that it began, also behind its end, and nothing of another", "name in (k, a.program) if", "k == name if")
def _():
  w, _ = start("bash('other')\nsay('It runs')\n")
  w.say("One more")
  id = w.last()
  w.reply("bash('beside')\nsay('Runs on')\n")
  w.step("run", f"stop({id!r})")
  assert [w.open[one][1] for one in w.open if one[:4] == "bash"] == ["other"], w.open

@law("Each name of the engine is bound there, as a model reads it, or by Python", "difflib, ", "")
def _():
  nodes = [*ast.walk(ast.parse(TEXTS[0]))]
  there = {getattr(n, "name", None) or getattr(n, "arg", None) or getattr(n, "id", 0) for n in nodes if not isinstance(getattr(n, "ctx", 0), ast.Load)}
  assert not (gone := {n.id for n in nodes if isinstance(n, ast.Name)} - there - {*dir(builtins)}), gone

@law("A stop of a command stands in the log once", "name in calls.keys() - running or ", "")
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

@law("What another one runs stands in the past as by his hand, and not as a program of the agent", '"run" in a.id or furb', "furb")
def _():
  w = World()
  w.step("run", "x = 1\nbash('b'), open('a')\n", "@ada", "He pressed hold")
  assert "raised" not in str(w.told)
  w.done()
  [(who, text)] = [one for one in w.rows() if one[0][:11] == "by the hand"]
  assert who[:32] == "by the hand of @ada, not yours: " and text == f"# {who}\n#· He pressed hold\nx = 1\nbash('b'), open('a')\n" and not w.all("bash") and "open('a')" not in w.past("program")
  assert "line 2, in <module>\n    bash('b'), open('a')" in w.past(who[32:]) and "Only bash()" in w.past(), "line 1 of him is line 1"
  assert ["raised"] in [more for _, _, *more in w.told], w.told
also("The row at which a program raised says so", '"", "", "raised"', '"", ""')
also("A program by hand finds the names of the start, however early it comes", '"first" in running and', "0 and")
also("A fault of open() says what reaches a file", 'REACH * ("[Errno"', '0 * REACH * ("[Errno"')

@law("A program that asks the disk hears no wrong no, and what Python asks for itself goes on", '["__builtins__"] is verbs', '["__builtins__"] is None')
def _():
  w, _ = start("""import glob, inspect, os, shutil
def own(): return 5
for one in os.path.exists, os.path.islink, glob.glob, lambda at: [*os.walk(at)], shutil.which, lambda at: os.access(at, 4), lambda at: eval("os.path.exists(at)", {"os": os, "at": at}):
  try: print("told", one("/nowhere/*"))
  except Refused as x: print("so", x)
print(os.path.realpath("/a/../b"), inspect.getsource(own))
""")
  assert w.past().count("so Only bash(), read() and write() reach files") == 7 and "/b def own(): return 5" in w.past(), w.past()[-900:]
also("A path is made whole with no disk", ' and at.f_code.co_name != "realpath"', "")
also("The library that asks for a program is no other asker", 'posixpath glob os', "posixpath os")
also("A tool and a right are asked of the disk too", ' pathlib shutil"', ' pathlib"')

@law("A command that was ended says why", 'error + ". It wrote:" if error else value[0]', "value[0]")
def _():
  w, _ = start("for one in 'make', 'slow':\n  try: await bash(one)\n  except Refused as x: print('It says', x)\n")
  w.end(w.last("bash"), ["$ make, exit 2", "one\n" * 5000, 2, True])
  w.end(w.last("bash"), ["$ slow", "half", None, True], "it was stopped", "@ada")
  assert "It says $ make, exit 2\none\n" in w.past() and "one\n\n[8000 more characters]\none\n" in w.past() and w.past().count("one\n\n[All of it: $TMPDIR/../jobs/bash") == 1 and "it was stopped. It wrote:\nhalf\n" in w.past(), w.past()[-900:]
also("A command that failed shows its two ends, and where all of it stands", "shorten(value[1], 12000)", "shorten(value[1], 40000)")

@law("An agent reads what it picks of a file, changes it by its lines, and sees only what it cannot know yet", "row not in old and", "")
def _():
  w, id = start()
  w.file = "def one():\n  return 1\n\ndef two():\n  return 2\n\nend = 3\n"
  w.reply("""def rows(f, *a):
  try: return len(f(*a).lines)
  except Refused: return 0
t = await read('a.py')
print(*[t.show(how)[18:] for how in (grep('2', 1), span(-2), span(2, -5), defined(), defined('two'))])
print(rows(t.edit, 0, 1, ''), rows(t.edit, 7, 8, ''), rows(t.edit, 8, 7, 'x'), rows(t.replace, 'return', ''), rows(t.replace, 'gone', '', 0), rows(t.replace, 'return', 'x', 0))
await write(t.edit(5, 5, f'  return {4 * 5}').insert(1, 'a = 1').append('b = 2'))
await write('a.py', 'all = 1')
await write((await read(rows)).replace('0', '9'))
print(rows(t.edit, 0, 1, ''))
""")
  for kind in "read", "write", "write", "read", "write": w.done(kind)
  told = [text for who, text, *_ in w.told if who == id]
  assert told[:4] == ["\n@4\ndef two():\n  return 2\n \n@6\n\nend = 3 \n@2\n  return 1\n \ndef one():\n@4\ndef two(): \n@4\ndef two():\n  return 2\n", "0 0 8 0 0 7", "a.py, 1 of 9 lines\n@6\n  return 20", "a.py, 0 of 1 lines"] and told[4].endswith("/rows, 1 of 3 lines\n@3\n  except Refused: return 9") and told[5] == "9" and w.file == "all = 1", told

@law("An output comes whole and once, and what a write made comes short", "value.shown = True", "pass")
def _():
  w, id = start()
  w.file = ""
  w.reply("got = await bash('cat', show=span())\nprint('got', got)\ngot\nprint('whole', got)\nbash('cat')\nbash('cat')\nawait write('b.txt', str([*range(999)]).replace(',', '\\n'))\nfor how in 1, span(): start(bash, 'cat', '', 600, (0,), how)\n")
  for text in "x" * 5000, "", "z" * 5000: w.end(w.last("bash"), ["$ cat, exit 0", text, 0])
  for kind in "write", "bash", "bash": w.done(kind)
  assert all(one in w.past() for one in ("got $ cat, exit 0, 1 lines", "whole xx", "b.txt, 999 of 999 lines", " more characters]", "z" * 5000, "exit 0\n\n")) and w.past("bash").count("cat ran") == 2 and "TypeError: 'int'" in w.past("bash")

@law("What a show gives is the text, also behind a read that showed", "    here = {0, *how(rows := self.lines)}", "    if self.shown: return repr(self)\n    here = {0, *how(rows := self.lines)}")
def _():
  w, _ = start()
  w.file = "row\n" * 900
  w.reply("kept = await read('a.py', span(1, 2))\nprint(len(kept.show(span())))\n")
  w.done("read")
  assert str(len("a.py, 900 of 900 lines\n" + "row\n" * 900) - 1) in w.past("reply"), w.past("reply")[-900:]

@law("A long text of a person is whole under its name, one that stands there is named, and what one program shows has one bound", "if it and whole != text", "if 0")
def _():
  w, _ = start("for n in range(5): print(str(n) * 40000)\n")
  assert w.past("reply").count("[38000 more") == 3
  w.say("long " * 12000)
  for _ in "ab": w.say("same " * 200)
  assert 60000 in [len(v) for k, v in w.twin.items() if k[:4] == "said"]
  w.reply("print('same ' * 200)\n")
  assert [who[:5] for who, text, *_ in w.told if text == "It stands in @ada"] == ["reply"]

@law("furb hears each name that is held, goes on or ends, and a second stop ends a program that caught the first", "running.pop(k).cancel()", "pass")
def _():
  w, _ = start("bash('long')\n")
  for verb, name in ("pause", "job1"), ("resume", "job1"), ("stop", "job1"), ("pause", w.last("bash")), ("stop", w.last("bash")):
    w.step("run", f"{verb}({name!r})")
    assert [verb, name] in [[kind, *words] for kind, _, *words in w.state["calls"]]
  assert not w.state["held"]
  w.say("Go on")
  id = w.last()
  w.reply("while 1:\n  try: await bash('stays')\n  except asyncio.CancelledError: print('caught')\n")
  for _ in "ab": w.step("run", f"stop({id!r})")
  assert str(w.told).count("caught") == 1 and id not in w.state["running"]

@law("What an agent gives a verb goes out as the text that it is, or raises before anything begins", "*map(str, (to, about, text))", "to, about, text")
def _():
  for code in "bash({})", "bash('c', {})", "read({})", "write({}, 't')", "ask(str, {})", "ask(str, 'q', {})", "say({})", "say('t', {})", "say('t', '', {})":
    for value in 7, {"a": 7}:
      w, _ = start()
      n = len(w.log)
      w.reply(code.format(value) + "\n")
      made = [one for row in w.log[n:] if row for one in json.loads(row[1])["calls"] if one[0] == code.split("(")[0]]
      assert all(value not in one for one in made) and (made or "Traceback" in w.past()), (code, made)

@law("Of a kit that is not shown an agent reads the name alone, and its words once it asks for them", 'and not furb.kits[name]["settings"]["shown"]', "and 0")
def _():
  World.less = frozenset({"web"})
  try:
    w, _ = start()
    w.load("web", KITS["web"].replace("pages", "sheets"))
  finally: World.less = frozenset()
  assert '\n"""web"""' in w.past("first-kits") and "web: pages" not in w.past() and "def page" not in w.past()
  w.step("run", "await kit('web')")
  assert "def page" in w.past("kit web")


DUTY = "for id in [*asks]: answer(True, id)\n"
PROGRAMS = [DUTY, "x = await bash('a')\nprint(x)\n", "bash('slow')\nsay('ok')\n", "n = globals().get('n', 0) + 1\nprint('round', 'ab' * n)\n", "1/0\n", "await asyncio.gather(bash('a'), read('a.py', grep('x')))\n",
  "t = await read('a.py')\nawait write(t.append('z = 1'))\n", "for i in range(2): await asyncio.sleep(5)\n", "forget([], 'so far')\n", "v = await ask(bool, 'Is it?')\nprint(v)\n", "stop()\n", "def f():\n  'Mine.'\n\nprint(f())\n"]

def same(said): return re.sub(rb'"gA[\w+/]*=*"', b"", said)  # by the cache of compile() above one name can be one text of two heaps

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
    if one: assert same(it.step(one[0])) == same(one[1]), "the same events make the same agent"
    else: it = heap(w.image)

def many(): return [walk(seed) for seed in range(20)]
law("The past grows only at its end", "me.sent, me.reply = len(transcript)", "me.sent, me.reply = len(transcript) - 1")(many)
law("The same events make the same agent", "strftime('%c %z')", "time_ns()")(many)
law("A person is heard at each moment", "  if stuck(): return", "  transcript[:] = [t for t in transcript if 'word 1;' not in t[1]]\n  if stuck(): return")(lambda: [walk(3, moment) for moment in range(40)])

def shows(scene):
  """A red one says what stood there."""
  try: scene()
  except AssertionError as x: sys.stdout.write(getattr(x.__traceback__.tb_next.tb_frame.f_locals.get("w"), "past", str)()[-6000:]); raise

if __name__ == "__main__":
  ships = re.search(r"Python-(3\.\d+)", (HOME / "interpreter/interpreter.lock").read_text())[1]
  if ships != "%d.%d" % sys.version_info[:2]:  # an older asyncio keeps edges of a gather() that is over, and a law on it is red for nothing
    os.execvp("uv", ["uv", "run", "-q", "--no-project", "-p", ships, "--with", "python-minifier==3.4.0", "python", "-B", *sys.argv])
  faulthandler.dump_traceback_later(300, exit=True)  # a law that never ends says where, before who plays it ends it with no word
  once = sys.argv[1:] == ["--once"]  # for check/quick.py: no planted fault, no walk, and what is made of the engine is only written
  walks = range(*map(int, ("0" if once else (sys.argv[1:] or ["300"])[0]).split(":")))
  laws = LAWS * (not walks.start)
  for text, scene, old, new in laws:
    shows(scene)
    assert old in "".join(TEXTS), old
    if once: continue
    right = TEXTS[:]
    TEXTS[:] = [t.replace(old, new) for t in right]
    try: scene()
    except SyntaxError as x: sys.exit(f"the fault of `{text}` is no Python, so it proves nothing: {x}")
    except Exception: sys.stdout.write(f"holds: {text}\n")
    else: sys.exit(f"BLIND: {text}")
    TEXTS[:] = right
  import bounds
  less = HOME / "text/engine.min.py"
  TEXTS[0] = LESS = bounds.small(TEXTS[0]) + "\n"
  for text, scene, *_ in laws[len(laws) * once:]: shows(scene)
  begun = time.perf_counter()
  for seed in walks:
    try: walk(seed)
    except Exception: sys.stdout.write(f"RED at walk({seed}), the same one each time\n"); raise
  sys.stdout.write(f"{len(walks)} walks held, in {time.perf_counter() - begun:.0f} s\n")
  if not less.exists() or less.read_text().strip() != LESS.strip():
    less.write_text(LESS.strip() + "\n")
    sys.exit("engine.min.py is new: commit it too")

