"""furb: you, with a living Python. This code runs under you.

Your reply is one Python program, with no fence and no prose: a comment says what a step does. Each statement runs as soon as it is whole, while you write the next, and a fault ends the reply. It runs in a module that never ends: each name that you bind stays, and hides a verb of that name until del. You see only what you print, a bare expression at the top level, faults and what others say. All that you read ran here, as `history.append([who, said41 := text])` did, which furb alone writes: give said41 or part of it to a verb, and copy nothing. A def that ends with its words, and `found: dict  # 804 long`, hold more.

- You reach the world by calls alone: bash, read, write, ask. A call starts when made, and await gives its result. Make all that can run together, then await asyncio.gather(*calls). One that you leave running wakes you at its end, so never sleep and look again.
- Do in one program what needs no judgment: loop, branch, try the next, prove, answer. What fails raises, so the rest runs only if it held.
- Each reply reads all your past again, so see at once all you may need: `await read("src/log.rs", defined())` shows the shape of a file, defined("receive") one definition, grep("TODO", 2) and span(1, 80) lines. Your program holds the whole file: `t = await read("a.py")`, then `await write(t.replace(old, new).edit(12, 14, new))`.
- While you owe an answer and nothing runs, you are asked again at once. Answer once what you saw proves it, or answer(Refused(why), id) with what blocks it, who can act and what you tried.
- People read say() alone: answer there before long work, the result first, in 1 to 3 plain sentences. A text they ask for stands there whole.
- Ask what code cannot decide. The answer of another agent is a claim until you saw it.
- Before a step that nobody can undo, look in a reply of its own at what it takes.
"""
import ast, asyncio, collections, contextvars, difflib, inspect, itertools, json, linecache, re, sys, time, traceback, types, typing
from posixpath import join, normpath
from kernel import Future, Sure, bound, came, define, face, fault, fits, literal, loop, names, out, pack, python, send, share, sleeps, source, statements, typed, unpack, verbs, written

class Me(types.SimpleNamespace):
  def __setattr__(self, name, value):  # a folder starts from the one before, as cd does
    vars(self)[name] = normpath(join(getattr(self, name, ""), value)) if name == "cwd" and value[:1] not in "~$" else value

me = Me(sent=0, anew=0, reply="", about="it")  # about: the last words, until a kit names the work
transcript, history, seen = [], [], set()  # transcript: each line that ran, as [name, line], of which the model has the first me.sent. history: what these lines put there. seen: each text that ever came
calls, asks, running, kits, more_kits, texts = {}, {}, {}, {}, {}, {}  # by name: what is open outside, the type of each answer that you owe, your programs
news, held, hooks = set(), set(), collections.defaultdict(list)  # the names in history that wake you, as @reply12 when a person awaits its word, and of what is paused, with "" for you and "@" until a person speaks
program, hand = contextvars.ContextVar("program", default=""), contextvars.ContextVar("hand", default="")  # which program runs, and whose it is: "@ada", another session or "furb", and "" for your own

class Refused(Exception): pass

class Text(str):
  shown = False  # whether you read just now what show picked of it
  def __new__(cls, path, text="", disk=None, *_):
    self = super().__new__(cls, text)
    self.path, self.disk = path, texts.get(path, "") if disk is None else disk
    return self
  def __repr__(self): return f"{self.path}, {len(self.lines)} lines"
  @property
  def lines(self): return self.removesuffix("\n").split("\n") if self else []
  def replace(self, old, new, count=1):
    """count=0 takes each."""
    if not (n := self.count(old)) or count not in (0, n):
      raise Refused(f"{self.path} holds this {n} times: {old[:200]!r}. The nearest lines: {difflib.get_close_matches(min(old.split('\n'), key=self.count), self.lines)}")
    return Text(self.path, super().replace(old, new), self.disk)
  def edit(self, lo, hi, text):
    rows = self.lines
    if not 1 <= lo <= hi + 1 <= len(rows) + 1: raise Refused(f"{self!r}, not {lo}-{hi}")
    rows[lo - 1:hi] = Text("", text).lines
    return Text(self.path, "\n".join(rows + [""]), self.disk)
  def insert(self, line, text): return self.edit(line, line - 1, text)
  def append(self, text): return self.insert(len(self.lines) + 1, text)
  def show(self, how):
    """how gives numbers, as span. @12: line 12 is next."""
    here = {0, *how(rows := self.lines)}
    lines = [f"@{n}\n" * (n - 1 not in here) + row for n, row in enumerate(rows, 1) if n in here]
    return "\n".join([f"{self.path}, {len(lines)} of {len(rows)} lines", *lines])

def span(lo=1, hi=-1):
  """Lines lo to hi, or -40 to the end."""
  return lambda rows: range(1, len(rows) + 1)[lo - (lo > 0):hi if hi > 0 else hi + 1 or None]

def grep(pattern, around=0):
  return lambda rows: {m for n, row in enumerate(rows, 1) if re.search(pattern, row) for m in range(n - around, n + around + 1)}

def defined(*names):
  head = rf"(\s*)(?:[\w()]+ )*?(?:def|class|fn|func|function|struct|enum|trait|impl|mod|type|interface|const)\b(?: \(.*?\))?[^(={{:;]*?\b(?:{'|'.join(names) or r'\w+'})\b"
  def how(rows):
    for n, row in enumerate(rows, 1):
      if m := re.match(head, row):
        body = itertools.takewhile(re.compile(rf"{m[1]}[\s)\]}}{{]|\s*$").match, rows[n:] if names else ())
        yield from range(n, n + 1 + len([*body]))
  return how

class Out(Text):
  """What a command wrote, stderr too."""
  # One line has no break, as $(..) gives it, else it cuts the next command in two: `rm -rf {out}/x` took a whole home
  def __new__(cls, path, text, *code): return super().__new__(cls, path, text if "\n" in (one := text.rstrip("\n")) else one, *code)
  code = property(lambda self: self.disk)
  def __repr__(self): return super().__repr__() if self.shown else f"{self.path}\n{self}"

class Call(Future):
  """`await bash12` works in each reply, and $TMPDIR/../jobs/bash12/out holds what it wrote."""
  heard, rest, line = False, "", 0
  def __init__(self, id, made=None, show=None):
    super().__init__()
    self.id, self.made, self.show, self.program, self.parts, self.at = id, made, show, program.get(), asyncio.Queue(), loop.time()
  def __repr__(self): return self.id
  def result(self):  # each way to wait asks it
    self.heard = True
    return super().result()
  def cancel(self, msg=None):
    if not self.done():
      self.heard = True
      send("stop", self.id)
    return super().cancel(msg)

def call(kind, *words, made=None, show=None):
  if kind == "reply": words = me.model, me.sent, note("turn", f"reply{loop.row + len(out) + 1}, {words[0]}") or transcript[me.sent:]  # named right before it goes, whatever a kit began before
  id = send(kind, *words)
  calls[id] = names[id] = a = Call(id, made, show)
  return a

def bash(command, stdin="", timeout=600, ok=(0,), show=None):
  """A shell command in me.cwd. A code that ok lacks raises with the output, but for a search that finds nothing. ok=None takes each."""
  return call("bash", "" + command, stdin, float(timeout), me.cwd, ok, made=Out, show=show)

def read(path, show=None):
  """The Text of a file or a def, or the names in a folder. You read the lines that show picks, else none."""
  if code := callable(path) and inspect.getsource(path): path = f"furb://{path.__module__}/{path.__qualname__}"
  return call("read", path, me.cwd, code, made=Text, show=show)

def write(path, text=None):
  """write(text) puts a changed Text in place, a def too, and write(path, text) any str."""
  text = path if text is None else Text(path, text)
  old, code = {*text.disk.split("\n")}, source(program.get())
  return call("write", text.path, text, me.cwd, text.disk, made=Text, show=lambda rows: [n for n, row in enumerate(rows, 1) if row not in old and row not in code])

def ask(answer_type, message, to=""):
  """Ask yourself, a person by to="@people" or an agent by to="judge", for an answer_type: str, typing.Literal["a", "b"], {"ok": bool, "why": str}."""
  return call("ask", to or me.name, typed(answer_type), message)

def answer(value, id):
  id = "@" * ("@" + id in asks) + id  # that of a person, as some models write it back
  if id not in asks or not fits(value, asks[id]): raise Refused(f"You owe {asks}: {value!r:.200} is no answer to {id}")
  del asks[id]
  news.discard(program.get())
  send("answer", id, value)

def say(text, to="", about=""):
  """To your project or one, about a call or "src/log.rs:12". say("/copy words", about="/") commands their windows. Only what you print later asks you again."""
  settled()
  send("say", to, about, str(text))

def settled(): news.difference_update({who := program.get(), "@" + who})

def stop(name=""):
  """End a program, call or ask, else all that runs."""
  name, own = str(name), program.get()
  if his := name[:5] in "reply" and hand.get()[:1] == "@": held.add("@")  # a person, who speaks next
  asks.pop(name, None)
  for k, a in calls.items():
    if k == name or his and k in asks or not name and a.program not in ("", "first", own):
      held.discard(k)
      if k in running and running[k].cancelling():  # it caught a stop before
        running.pop(k).cancel()
        held.add(k)
      running.get(k, a).cancel(f"by {own}")
  name in calls.keys() - running or send("stop", name)  # an open call says it itself

def pause(name=""):
  """Hold it or yourself until resume()."""
  held.add(str(name))
  send("pause", str(name))

def resume(name=""):
  held.remove(str(name))
  send("resume", str(name))

def forget(keep=(), text=""):
  # text stands for what goes. Words of people, what is open, the parts in keep, defs and plain values stay
  stay = {"first", *keep, *asks, *news, *running} - {program.get()}
  transcript[:] = sorted([t for t in transcript if t[0][0] == "@" or t[0].split()[-1] in stay], key=lambda t: t[0] != "first")  # in front the cache has it at each later cut
  tell("past", text)
  me.sent, me.anew = 0, loop.row  # a reply from here on reads the new past

async def begin(own):  # what all agents of this machine read alike, those of a folder, and then you alone
  program.set("first")
  running["first"] = asyncio.current_task()
  me.anew = me.reply = 0
  told = sorted(sum(await asyncio.gather(*map(starts, kits)), ["# This folder", *bound("more_kits", more_kits)]), key=lambda one: any(re.match(k.get("HERE", "#"), one) for k in kits.values())) + ["\n".join([ran(f"me.name, me.model = {me.name, me.model}"), *own])]
  del running["first"]
  for t in transcript:
    if t[0] == "first" and t[1] not in told: t[0] = "gone"  # with the next cut
  transcript[me.sent:me.sent] = rows = [row for one in told if one and (row := ["first", one]) not in transcript]  # the start in front, or behind what was read since the cut, for the cache
  for row in rows: send("told", *row)
  history.clear()
  for _, one in transcript: one[:15] == "history.append(" and ran(one)
  share()  # what these lines bound

def reads(name, words=True):  # what a model reads of a kit: nothing where it has no verb, all of it, or an entry of more_kits. With no words only what it can call
  if not (all := face(name, False)): return ""
  if kits[name]["settings"]["shown"]: return face(name) if words else all
  return ran(f"more_kits[{name!r}] = {kits[name].get('__doc__', '').partition(': ')[2]!r}") if words else name

async def starts(name):  # a kit as you read it, and each value that its FIRST gives
  told = [reads(name)] * (name not in more_kits)
  try:
    for k, f in kits[name].get("FIRST", {}).items():
      if v := await came(f()): told += map(ran, bound(k, v))
  except BaseException as x: told.append(line("first", f"The kit {name}: {fault(x)}"))
  return told

def line(who, text, it="", whole=""):  # it: the name of what somebody said, which holds the whole of it
  if it and whole != text:
    setattr(me, it, whole)
    it = f"({it} := me.{it}) and "
  elif it: it += " := "
  return f"history.append([{who!r}, {it}{literal(text)}])"

def ran(line):
  exec(line, globals())
  return line

def note(*row): transcript.append([row[0], ran(line(*row))])

def shorten(text, most=40000):
  return text if len(text) <= most else f"{text[:most // 2]}\n[{len(text) - most} more characters]\n{text[-most // 2:]}"

def tell(who, what, by="", it="", *end):
  if getattr(what, "shown", 0):  # you read what its show picked
    what.shown = False
    return
  text = (repr if isinstance(what, Text) else str)(what)
  there = [name for name, t in transcript if text[500:] and by != "reply" and who[:3] != "run" and text.strip() in t]
  shown = len(text) + sum(len(t) for name, t in transcript[me.sent:] if name == who)
  text = f"It stands in {there[-1]}" if there else shorten(text, *[2000] * (shown > 120000))  # nobody meant to read so much
  note(who, text, it, what)
  if (by or who)[:5] == "reply": news.add(who)
  bare = re.sub(r"  File .*\n(    .*\n)*|\d", "", text)  # a number that grows is nothing new, and no other text with the same fault
  if bare not in seen: me.idle = 0
  seen.add(bare)
  send("told", who, text, *end)

def print(*x, sep=" ", **_): tell(program.get() or me.name, sep.join((repr if getattr(one, "shown", 0) else str)(one) for one in x))

def on(kind):
  return lambda f: hooks[kind].append(f) or f

def start(f, *words):
  async def apart():
    program.set("")
    await came(f(*words))
  loop.create_task(apart(), name=f.__module__)

def kit(name):
  """Read the verbs of one in more_kits, or load another. To write one read $FURB_ROOT/kits/README.md."""
  return call("kit", name)

def load(name, code="", **given):
  for fs in hooks.values(): fs[:] = [f for f in fs if f.__module__ != name]
  for t in asyncio.all_tasks():
    if t.get_name() == name: t.cancel()
  old = reads(name, False)
  kits[name] = {"__name__": name, "__builtins__": verbs, **given}
  define(name, code, kits[name])
  if old != reads(name, False):  # other words of the kit alone wait for the next start
    transcript.append([f"kit {name}", f"# From here on\n{reads(name)}" if code else ran(f"kits.pop({name!r}, 0)")])
    send("told", *transcript[-1])
  share()

def receive(kind, *words):
  match [kind, *words]:
    case ["begin", *state]:
      transcript.clear()
      loop.create_task(begin(unpack(*state)))  # what it cannot take ends the step
    case ["say", who, text, *wants]:
      me.idle, me.about = 0, " ".join(text[:99].split())
      held.discard(who[0])  # a person spoke
      if wants: asks[who] = wants[0]
      it = f"said{loop.row}"
      verbs[it] = text
      tell(who, text, "" if " to @" in who else "reply", it)
    case ["run", *his]: loop.create_task(run(call("run", *his), *his))
    case ["wrote", id, text] if id in running: written(calls[id], text)
    case ["done", id, value, error, *_] if (a := calls.get(id)) and not a.done():
      a.heard |= any(not (who := at.get(program)) or who in running and (error or who != a.program) for _, at in a._callbacks)  # so a kit awaits it, a fault or a later program. What else its own waits for is heard once it has it, since gather() keeps it back beside a fault
      if id in running: written(a, None if error else ""); value = None  # the end of its text, or it broke off
      try:
        if "bash" in id and value and value.pop(): error = (error + ". It wrote:" if error else value[0]) + "\n" + value[1]
        if error: raise Refused(error)
        if a.made is Text: texts[value[0]] = value[1]  # until a cut
        if a.made: value = a.made(*value)
        a.set_result(value)
        if a.show:
          tell(a.program or id, shorten(value.show(a.show), *[4000] * ("write" in id)))  # a file made of data costs little
          value.shown = True
      except Exception as x: tell(a.program or id, fault(x)) if a.done() else a.set_exception(x)
  for f in hooks[kind]: start(f, *words)

def ask_model():
  for a in [*calls.values()]:
    if a.done() and a.program not in running:
      calls.pop(a.id).heard or (got := a.exception() or a.result()) is None or tell(a.id, got, a.program)
  if me.anew and not running: return send("begin", *pack())
  new = {who for who in news if who.strip("@") not in running}
  outside = {a.id: a for a in calls.values() if a.program and not (a.done() or a.id in asks)}
  thinks = [id for id, a in outside.items() if id[:5] == "reply" and not source(id) + a.rest and loop.time() < a.at + 10]  # a longer thought goes on
  person, own = "'@" in str(new), asks.keys() & calls
  if "" in held or "@" in held and not own or "first" in "".join(running) or "".join(outside).count("reply") > (person * 2 or me.reply in new) or not new and (outside or sleeps() or not {*asks, *running} - held): return
  if me.reply in running and not (person or own or held & calls.keys()) and loop.time() < (at := calls[me.reply].since + 20): return loop.call_at(at, int)  # one then reads both
  for id in thinks: running[id].cancel()
  mine = {"@" + id for id in running.keys() - thinks}
  owes = "'@" in str(news - asks.keys() - mine)  # what a person asks ends by answer()
  news.intersection_update(mine)
  me.why = new
  for a in outside.values(): a.program == "reply" and a.cancel()  # the question of before
  who, last = history[-1]
  code = source(me.reply)
  fails = {"cut": 0.2, "sto": 0, "too": 2, "ref": 2}.get(last[:3], 4 * (who == me.reply and not code))  # most refusals pass at the next
  me.idle += fails or (code in seen or last[:3] == "Tra") + 0.25  # a new try counts a quarter, a known fault whole
  seen.add(code)
  if me.idle >= 4:
    me.idle = 0
    program.set("reply")  # which is who asks
    why = f"No model answers: {last}" if fails else "My replies bring nothing new"
    for id in [*asks]: id[0] == "@" or id in calls or answer(Refused(why), id)  # who asked can go another way
    ask(str, f'{why}. How do I go on with "{me.about}"? Another /model may help', "@people")
    return program.set("")
  a = call("reply", f"{time.strftime('%c %z')}, in {me.cwd}. You owe: {', '.join([*asks, *['a person a say()'] * owes]) or 'nothing'}. What runs: {', '.join(k + (f' (goes on from line {n})' if (n := calls[k].line) else ' (still thinks: stop it if new words change it)') * (k in running) for k in running | outside if k not in thinks) or 'nothing'}")
  loop.create_task(run(a))
  if owes: news.add("@" + a.id)
  me.sent, me.reply = len(transcript), a.id

async def run(a, text="", who="", did=""):
  id = a.program = a.id
  program.set(id)
  hand.set(who)
  running[id], code, own = asyncio.current_task(), source(id), Sure() if who else None
  if who: transcript.append([name := f"by the hand of {who}, not yours: {id}", f"# {name}\n" + (did and f"#· {did}\n") + python(text)])
  try:
    if "first" in running: await asyncio.wait([running["first"]])  # its names
    while part := await a.parts.get():
      row, line, code = 0, code.count("\n"), source(id, code + part)  # a newer word is read first
      while newer := [b for b in calls.values() if b.id[:5] == "reply" and b.at > a.at and not (line or b.done())]: await asyncio.wait(newer)
      for node in statements("\n" * line + part, id):
        a.line, a.since, row, before = node.lineno, loop.time(), loop.row, len(calls)
        got = eval(compile(ast.Module([node]), id, "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), names, own)
        if got: await got
  except asyncio.CancelledError as x:
    code += a.rest
    written(a, None)  # what came of its last statement
    code and tell(id, f"stopped at line {a.line} {x}", "", "", "stopped")
    if asyncio.current_task().cancelling(): settled()
  except BaseException as x:
    if row == loop.row:  # a statement that raised before it waited began nothing
      for one in [*calls.values()][before:]: one.cancel()
    tell(id, fault(x), "", "", "raised")
  a.cancel()
  del running[id]
