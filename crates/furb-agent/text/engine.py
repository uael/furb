# furb: you, with a living Python. This code runs under you.
#
# Your reply is one Python program, no fence and no prose. Each statement runs once it is whole, while you write the next, and a fault ends the reply. It runs in a module that never ends: each name that you bind stays, and hides a verb of that name until del. You see only what you print or a show picks, a bare expression at the top level, faults and what others say. All that you read ran here, as `history.append([who, said41 := text])` did, which furb alone writes: give said41 or part of it to a verb, and copy nothing. A def that ends with its words, and `found: dict  # 804 long`, hold more.
#
# - You reach the world by calls alone: bash, read, write, ask. A call starts when made, and await gives its result. Make together all that can run together. One left running wakes you at its end: never sleep and look again. `await bash12` works in later replies, $TMPDIR/../jobs/bash12/out holds what it wrote so far, stop("bash12") ends it and stop() all.
# - Do in one program what needs no judgment: loop, branch, try the next, prove, answer. What fails raises, a command with its output, stderr too, but for a search that finds nothing. ok=None takes each exit code.
# - Each reply reads all your past again, so see at once all you may need: `await read("src/log.rs", defined())` prints its shape and gives the whole file, defined("receive") one definition, span(-40) its end, with `@12` above line 12 where lines are left out. With none of these you see nothing, but your program holds all: `t = await read("a.py")`, then `await write(t.replace({old: new, a: b}))`.
# - While you owe an answer and nothing runs, you are asked again. Answer once what you saw proves it, or answer(Refused(why), id) with what outside you blocks it, who can act and what you tried.
# - People read say() alone: answer there before long work, the result first, in 1-3 plain sentences. A text they ask for stands there whole. Behind it only what you print later asks you again. about is a call or "src/log.rs:12", and say("/copy words", about="/") commands their windows.
# - Ask what code cannot decide: `await ask({"ok": bool, "why": str}, "Does it hold?", "judge")`, or a person by "@people". What another agent answers is a claim until you saw it.
# - Before a step that nobody can undo, look in a reply of its own at what it takes.
# - `await kit("name")` shows the verbs of a kit that shows none here. To write one read $FURB_ROOT/kits/README.md.
import ast, asyncio, collections, contextvars, difflib, inspect, itertools, json, re, sys, time, types, typing
from posixpath import join, normpath
from kernel import Code, Future, Sure, came, current, define, face, fault, fits, literal, loop, names, out, pack, python, send, share, sleeps, source, statements, stuck, typed, unpack, verbs, written

class Me(types.SimpleNamespace):
  def __setattr__(self, name, value):  # a folder starts from the one before, as cd does
    vars(self)[name] = normpath(join(getattr(self, name, ""), value)) if name == "cwd" and value[:1] not in "~$" else value

me = Me(sent=0, anew=0, reply="")
transcript, history, crossed = [], [], []  # transcript: each line that ran, as [name, line], of which the model has the first me.sent. history: what these lines put there
calls, asks, running, kits, texts = {}, {}, {}, {}, {}  # by name: what is open outside, the type of an answer owed, programs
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
  def replace(self, old, new=None, count=None):
    for old, new in (old if new is None else {old: new}).items():
      if not (n := self.count(old)) or n > 1 and count is None:
        raise Refused(f"{self.path} holds this {n} times: {old[:200]!r}. Nearest: {difflib.get_close_matches(min(old.split('\n'), key=self.count), self.lines)}" + ". count=0 takes each" * (n > 1))
      self = Text(self.path, str.replace(self, old, new, count or n), self.disk)
    return self
  def edit(self, lo, hi, text):
    rows = self.lines
    if not 1 <= lo <= hi + 1 <= len(rows) + 1: raise Refused(f"{self!r}, not {lo}-{hi}")
    rows[lo - 1:hi] = Text("", text).lines
    return Text(self.path, "\n".join(rows + [""]), self.disk)
  def insert(self, line, text): return self.edit(line, line - 1, text)
  def append(self, text): return self.insert(len(self.lines) + 1, text)
  def show(self, how):
    here = {0, *how(rows := self.lines)}
    lines = [f"@{n}\n" * (n - 1 not in here) + row for n, row in enumerate(rows, 1) if n in here]
    return "\n".join([f"{self.path}, {len(lines)} of {len(rows)} lines", *lines])

def defined(*names):
  head = rf"(\s*)(?:[\w()]+ )*?(?:def|class|fn|func|function|struct|enum|trait|impl|mod|type|interface|const)\b(?: \(.*?\))?[^(={{:;]*?\b(?:{'|'.join(names) or r'\w+'})\b"
  def how(rows):
    for n, row in enumerate(rows, 1):
      if m := re.match(head, row):
        yield from range(n, n + 1 + len([*itertools.takewhile(re.compile(rf"{m[1]}[\s)\]}}{{]|\s*$").match, rows[n:] if names else ())]))
  return how

class Out(Text):
  # One line has no break, as $(..) gives it, else it cuts the next command in two: `rm -rf {out}/x` took a whole home
  def __new__(cls, path, text, *code): return super().__new__(cls, path, text if "\n" in (one := text.rstrip("\n")) else one, *code)
  code = property(lambda self: self.disk)
  def __repr__(self): return super().__repr__() if self.shown else f"{self.path}\n{self}"

class Call(Future):
  heard, rest, line, waits = False, "", 0, ()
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

def over(id=""):  # what say() and answer() give, so that an await of one goes on at once
  a = Call(id)
  a.set_result(None)
  return a

def call(kind, *words, made=None, show=None):
  if kind == "reply": words = me.model, me.sent, note("turn", f"reply{loop.row + len(out) + 1}, {words[0]}") or transcript[me.sent:]  # named right before it goes, whatever a kit began before
  id = send(kind, *words)
  calls[id] = names[id] = a = Call(id, made, show)
  return a

def bash(command, stdin="", timeout=600, ok=(0,), show=None):
  return call("bash", "" + command, "" + stdin, float(timeout), me.cwd, ok, made=Out, show=show)

def read(path, show=None):
  if code := callable(path) and inspect.getsource(path): path = f"furb://{path.__module__}/{path.__qualname__}"
  return call("read", str(path), me.cwd, code, made=Text, show=show)

def write(path, text=None):
  text = path if text is None else Text(str(path), text)
  if type(text) is str: raise Refused("write(path, text)")
  return call("write", text.path, text, me.cwd, text.disk, made=Text, show=lambda rows, code=source(program.get()), old={*text.disk.split("\n")}: [n for n, row in enumerate(rows, 1) if row not in old and row not in code])

def ask(answer_type, message, to=""):
  return call("ask", str(to or me.name), typed(answer_type), str(message))

def answer(value, id):
  for owed in asks:
    if owed.endswith(id) and fits(value, asks[owed]): break  # some models write ask8 for @ada.ask8
  else: raise Refused(f"You owe {asks}: {value!r:.200} is no answer to {id}")
  del asks[owed]
  news.discard(program.get())
  send("answer", owed, value)
  return over()

def say(text, to="", about=""):
  settled()
  send("say", *map(str, (to, about, text)))
  return over()

def settled(): news.difference_update({who := program.get(), "@" + who})

def stop(name=""):
  name, own = str(name), program.get()
  if his := name[:5] in "reply" and hand.get()[:1] == "@": held.add("@")  # a person, who speaks next
  asks.pop(name, None)
  for k, a in calls.items():
    if his and k in asks or (name in (k, a.program) if name else a.program not in ("", own) and "first" not in a.program):
      held.discard(k)
      if k in running and running[k].cancelling():  # it caught a stop before
        running.pop(k).cancel()
        held.add(k)
      running.get(k, a).cancel(f"by {own}")
  name in calls.keys() - running or send("stop", name)  # an open call says it itself

def pause(name=""):
  held.add(str(name))
  send("pause", str(name))

def resume(name=""):
  held.remove(str(name))
  send("resume", str(name))

def forget(keep=(), text=""):
  # text stands for what goes. Words of people, what is open, the parts in keep, defs and plain values stay
  stay = {*keep, *asks, *news, *running} - {program.get()}
  transcript[:] = [["program past", f"forget({keep}, {literal(shorten(text))})"], *(t for t in transcript if (by := t[0])[0] == "@" or stay & {by, by.split().pop()} or sets_up(t))]  # begin() sets the setup in front
  send("told", "past", text)
  me.sent, me.anew = 0, loop.row  # a reply from here on reads the new past

def sets_up(t): return re.fullmatch("(program )?first(-(kits|machine|folder|agent|now|text|first|here|mine))?", t[0])

def starts():  # nothing else begins before this program ended
  running["first"] = it = current.get()
  it.add_done_callback(lambda _: running.pop("first"))

async def begin():  # his first programs: the rest of this file, then set_up()
  program.set("first")
  starts()
  me.reply, n, steps, step = 0, len(transcript), set_up(), ("kits", "# My setup" + source("furb").rpartition("\n# My setup")[2])
  recall()  # so a kit that sets it up finds the past
  while step:  # each kit is asked once the steps before it ran
    a = over("first-" + step[0])
    a.rest = step[1] + "\n"
    written(a, "")
    await loop.create_task(run(a, space=globals()))
    step = await anext(steps, None)
  new = [*filter(sets_up, transcript[n:])]
  for t in filter(sets_up, transcript[:me.sent]):  # a reply has read it
    if t in new: new.remove(t)
    else: t[0] = "gone"  # with the next cut
  transcript[me.sent:] = new + [t for t in transcript[me.sent:] if not sets_up(t)]  # in its order, in front or behind what was read, for the cache
  for t in new: send("told", *t)
  recall()

def recall():  # history anew from the past
  history.clear()
  for _, one in transcript: one[:15] == "history.append(" and ran(one)
  share()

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
  there = [name for name, t in transcript if text[500:] and by != "reply" and who[:3] != "run" and text.strip() in t and not (sets_up([who]) and sets_up([name]))]
  shown = len(text) + sum(len(t) for name, t in transcript[me.sent:] if name == who)
  text = f"It stands in {there[-1]}" if there else shorten(text, *[2000] * (shown > 120000))  # nobody meant to read so much
  transcript.append([who, text]) if text == what and isinstance(what, Code) else note(who, text, it, what)
  if (by or who)[:5] == "reply": news.add(who)
  sets_up([who]) or send("told", who, text, *end)  # begin() tells what the setup read

def print(*x, sep=" ", end="\n", file=None, flush=0):
  if file: file.write(sep.join(map(str, x)) + end)
  else: tell(program.get() or me.name, sep.join((repr if getattr(one, "shown", 0) else str)(one) for one in x))

def on(kind):
  return lambda f: hooks[kind].append(f) or f

def start(f, *words):
  async def apart():
    program.set("")
    await came(f(*words))
  loop.create_task(apart(), name=f.__module__)

def kit(name):
  return call("kit", name)

def load(name, code="", **given):
  for fs in hooks.values(): fs[:] = [f for f in fs if f.__module__ != name]
  for t in asyncio.all_tasks():
    if t.get_name() == name: t.cancel()
  old = face(name, False)  # what you can call, or that you can ask for it
  kits[name] = {"__name__": name, "__builtins__": verbs, **given}
  define(name, code, kits[name])
  if old != face(name, False):  # other words of the kit alone wait for the next start
    transcript.append([f"kit {name}", f"# From here on\n{face(name)}" if code else ran(f"kits.pop({name!r}, 0)")])
    send("told", *transcript[-1])
  share()

def receive(kind, *words):
  match [kind, *words]:
    case ["begin", *state]:
      transcript.clear()
      me.anew, crossed[:] = 0, unpack(*state)  # what it cannot take ends the step
      loop.create_task(begin())
    case ["say", who, text, *wants]:
      held.discard(who[0])  # a person spoke
      if wants: asks[who] = wants[0]
      it = f"said{loop.row}"
      verbs[it] = text
      tell(who, text, "reply" * (" to @" not in who), it)
    case ["run", *his]: loop.create_task(run(call(kind, *his), *his))
    case ["wrote", id, text] if id in running: written(calls[id], text)
    case ["done", id, value, error, *_] if (a := calls.get(id)) and not a.done():
      if id in running: written(a, None if error else ""); value = None  # the end of its text
      try:
        if "bash" in id and value and value.pop(): error = (error + ". It wrote:" if error else value[0]) + "\n" + shorten(value[1], 12000) + f"\n[All of it: $TMPDIR/../jobs/{id}/out]" * (len(value[1]) > 12000)
        a.waits = a._callbacks[:]
        a.heard |= any(not at.get(program) or error and not (at[current].done() or "completion" in str(f)) for f, at in a.waits)  # so a kit awaits it, or a task that lives has the fault, which wait() and as_completed() hand to nobody. What else is heard once a task has it, since gather() keeps it back beside a fault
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
    if a.done() and a.program not in running and (a.heard or all(at[current].done() for _, at in a.waits)):  # who waits can still take it
      calls.pop(a.id).heard or (got := a.exception() or a.result()) is None or tell(a.id, got, a.program)
  if me.anew and not running: return send("begin", *pack())
  new = {who for who in news if who.strip("@") not in running}
  outside = {a.id: a for a in calls.values() if a.program and not (a.done() or a.id in asks)}
  thinks = [id for id, a in outside.items() if "reply" in id and not source(id) + a.rest and loop.time() < a.at + 10]  # long ones go on
  person, own = "'@" in str(new), asks.keys() & calls
  if "" in held or "@" in held and not own or "first" in "".join(running) or "".join(outside).count("reply") > (person * 2 or me.reply in new) or not new and (outside or sleeps() or not {*asks, *running} - held): return
  if me.reply in running and not (person or own or held & calls.keys()) and loop.time() < (at := calls[me.reply].since + 20): return loop.call_at(at, int)  # one then reads both
  if me.reply and not (me.sent or thinks): return crossed.clear() or loop.call_later(1, int) and loop.create_task(begin())  # a program still runs, so the first reply behind the cut finds its setup as it is now, and is asked for by the clock where that calls nothing outside
  for id in thinks: running[id].cancel()
  mine = {"@" + id for id in running.keys() - thinks}
  owes = "'@" in str(news - asks.keys() - mine)  # what a person asks ends by answer()
  news.intersection_update(mine)
  me.why = new
  if stuck(): return  # a person is asked
  a = call("reply", f"{time.strftime('%c %z')}, in {me.cwd}. You owe: {', '.join([*map(' '.join, asks.items()), *['a person a say()'] * owes]) or 'nothing'}. What runs: {', '.join(k + (f' (at line {n})' if (n := calls[k].line) else ' (thinks on older words: stop it if outdated)') * (k in running) for k in running | outside if k not in thinks and (k[0] in "abr" or calls[k].program not in running)) or 'nothing'}")
  loop.create_task(run(a))
  if owes: news.add("@" + a.id)
  me.sent, me.reply = len(transcript), a.id

async def run(a, text="", who="", did="", sets=False, space=names):
  id = a.program = a.id
  program.set(id)
  hand.set(who)
  running[id], code, own = current.get(), source(id), Sure(loop.own) if who else None
  if who: transcript.append([name := f"by the hand of {who}, not yours: {id}", f"# {name}\n" + (did and f"#· {did}\n") + python(text)])
  try:
    while "first" in running and id[:5] != "first": await asyncio.wait([running["first"]])  # its names
    if sets: starts()  # his folder
    while part := await a.parts.get():
      row, line, code = 0, code.count("\n"), source(id, code + part)  # a newer word is read first
      while late := [b for b in calls.values() if "reply" in b.id and b.at > a.at and not (line or b.done())]: await asyncio.wait(late)
      for node in statements("\n" * line + part, id):
        a.line, a.since, row, before = node.lineno, loop.time(), loop.row, len(calls)
        got = eval(compile(ast.Module([node]), id, "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), space, own)
        if got: await got
  except asyncio.CancelledError as x:
    code += a.rest
    written(a, None)  # what came of its last statement
    code and tell(id, f"stopped at line {a.line} {x}", "", "", "stopped")
    if current.get().cancelling(): settled()
  except BaseException as x:
    if row == loop.row:  # a statement that raised before it waited began nothing
      for one in [*calls.values()][before:]: one.cancel()
    tell(id, fault(x), "", "", "raised")
  a.cancel()
  del running[id]

# My setup: what follows I write myself
def span(lo=1, hi=-1): return lambda rows: range(1, len(rows) + 1)[lo - (lo > 0):hi + (hi < 0) or None]

def grep(pattern, around=0): return lambda rows: {n + m for n, row in enumerate(rows, 1) if re.search(pattern, row) for m in range(-around, around + 1)}

async def set_up():
  for part, door in dict(machine="FIRST", folder="HERE", agent="MINE", now="NOW").items():
    if part == "folder": yield part, f"# My folder\nme.cwd = {me.cwd!r}"
    for name in [*kits]:
      try:
        if steps := kits.get(name, {}).get(door):
          async for step in steps(): yield part, step
      except Exception as x: yield part, f"raise Refused({f'The kit {name}: {x}'!r})"
  yield part, "# Who I am\nme.name, me.model" + "\n# My names from before\nCode('\\n'.join(crossed))" * bool(crossed)

for name in kits:
  if face(name): tell("first-kits", face(name))
