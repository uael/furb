"""kernel: the Python under furb, which no model reads.

It makes a heap a pure function of its events, which bring the time and name each call by row."""
from typing import *
del Text  # or `from kernel import Text` binds str for good
import _furb, ast, asyncio, builtins, collections, contextvars, functools, gc, inspect, itertools, json, linecache, os, re, sys, traceback, types, typing

out, verbs, turns, kit, current = [], {}, itertools.count(1), contextvars.ContextVar("kit"), contextvars.ContextVar("current")
main = sys.modules["__main__"] = types.ModuleType("__main__")
names = vars(main)  # the module in which the programs run
names["__builtins__"] = verbs

def send(kind, *words):  # Say an effect, named by kind and row. What is no plain value raises there.
  if words and isinstance(words[-1], furb.Refused): words = *words[:-1], None, str(words[-1])
  by, at = furb.program.get(), sys._getframe()
  while at and at.f_code.co_filename != by: at = at.f_back
  out.append(json.loads(json.dumps([kind, f"{by}:{at.f_lineno}" if at else by, *words])))  # as its words stand now
  for f in furb.hooks["call"] if by else (): contextvars.Context().run(furb.start, f, kind, *words)  # it is no job of who calls
  return f"{kind}{loop.row + len(out)}"

def source(name, code=None):  # The text of a program, a kit or furb, where a traceback looks for it.
  if code != None: linecache.cache[name] = 0, None, code.splitlines(True), name
  return "".join(linecache.getlines(name))

def define(name, code, space): exec(compile(source(name, code), name, "exec"), space)

def runs(code, globals=None, locals=None, **more):  # exec(), whose defs keep their text for inspect and a traceback
  at = sys._getframe(1)
  if globals is None: globals, locals = at.f_globals, at.f_locals if locals is None else locals
  globals.setdefault("__builtins__", at.f_builtins)  # or it gets those of the kernel, with no verb
  if isinstance(code, str): code = compile(source(at := f"exec{loop.row}.{len(linecache.cache)}", code), at, "exec")
  exec(code, globals, locals, **more)

class Sure(set):  # the names of a program by hand: what people bound, the verbs, then those of the agent
  def __getitem__(self, k): return (names if k in self or k not in verbs else verbs)[k]
  def __setitem__(self, k, v):
    self.add(k)
    names[k] = v
  def __delitem__(self, k): del names[k]

def pack(): return None, None  # until the host brings crosses.py
def unpack(): return share() or []
def literal(v):  # A value as Python writes it, a text of some lines in three quotes. The check of a provider calls it with no furb, so it reads nothing of one
  if not isinstance(v, str): return repr(v)
  text = str(v)
  if repr(text)[1:-1] == text: return repr(text)
  q = "'''" if '"""' in text or text[-1:] == '"' else '"""'
  if "\\" in text and not re.search(rf"[\0\r\ud800-\udfff]|{q}|[\\{q}]\Z", text): return f"r{q}{text}{q}"
  return q + re.sub(rf"{q}|[{q}]\Z|[\\\0\r\ud800-\udfff]", lambda m: "".join("\\" + c if c in q else repr(c)[1:-1] for c in m[0]), text) + q

class Code(str): "What is Python already, so that it stands in the past as it is."

def bound(k, v):  # A value under its name, once, with a row for each key.
  says = lambda v: literal(furb.shorten(v) if isinstance(v, str) else v)
  return f"{k} = " + ("{\n" + "".join(f"{at!r}: {says(one)},\n" for at, one in v.items()) + "}" if v and type(v) is dict else says(v))

def python(text):  # A program as the past holds it: a comment when it does not parse.
  try: ast.parse(text)
  except: return "".join(f"# {one}\n" for one in re.split(r"[\0\r\n]+", text) if one)
  return text

def face(name, words=True):  # The verbs of a kit as a model reads them, or with no words only what it can call. Of one that is not shown it reads the name alone.
  node = shown(ast.parse(source(name)))
  can = [one for one in node.body if hasattr(one, "name")]
  if can and not furb.kits[name]["settings"]["shown"]: return Code(f'"""{name}"""')
  if not (words and can): node.body = can  # its words alone give nobody a thing to do
  return Code(ast.unparse(node))

def shown(node):  # A kit, a class or a def with its words, and all in it that has some.
  words = node.body[:bool(ast.get_docstring(node))]
  node.body = words or [ast.Expr(ast.Constant(...))] if hasattr(node, "args") else words + [shown(one) for one in node.body if hasattr(one, "decorator_list") and one.name[0] != "_" and ast.get_docstring(one)]
  return node

def share():  # Where Python looks for a name that nobody binds.
  verbs.clear()
  verbs.update(vars(builtins) | vars(furb) | {"call": kept["call"], "exec": runs, "shows ": shows})  # with a space no program can bind it
  for kit in furb.kits.values():
    if type(first := kit.get("FIRST")) is dict:  # of furb 0.5, each name whole
      kit["FIRST"] = lambda first=first: (k for k, f in first.items() if (v := await came(f())) and not setattr(furb, k, v))
      kit.pop("HERE", 0)
    kit["below"] = verbs.copy()
    verbs.update(kit)
  furb.call = verbs["call"]
  loop.own = own()
  send("commands", {name: {k: [[str(p if p.default is p.empty else p.replace(default=None)) for p in inspect.signature(kit[k], annotation_format=3).parameters.values()], about or (kit[k].__doc__ or "").strip().split("\n")[0]] for k, about in (kit.get("COMMANDS", {}) if name else dict.fromkeys(kit)).items() if not (name and k in loop.own)} for name, kit in ({"": loop.own} | furb.kits).items()})

def own():  # What a person typed and the agent documented, as a kit of its own.
  return {k: f for k, f in names.items() if k[0] != "_" and type(f) is types.FunctionType and f.__code__.co_filename[:3] in ("run", f.__doc__ and k not in verbs and "rep")}

def typed(t): return t if isinstance(t, str) else re.sub(r"<class '(\w+)'>", r"\1", repr(t))

def fits(v, t=None):  # Whether a value is of this type, as each refusal is.
  if isinstance(t, str): t = eval(t)
  if isinstance(t, list): t = list[*t]
  o, a = get_origin(t), get_args(t)
  if isinstance(v, furb.Refused) or t is Any: return True
  if type(t) is dict: return isinstance(v, dict) and v.keys() == t.keys() and all(map(fits, v.values(), map(t.get, v)))
  if o is Literal: return v in a
  if o is Union: return any(fits(v, x) for x in a)
  if o: return isinstance(v, o) and all(fits(x, a[-1]) for x in (v.values() if o is dict else v))
  return isinstance(v, t or type(None))

def whole(text, then=""):  # what runs of a program before the line that breaks it, and no half of a block
  rows = re.split("(?<=\n)", text)
  try: *_, last = ast.Pass(), *ast.parse(text).body
  except Exception as x: at = min(getattr(x, "lineno", 0) or 1, len(rows)) - 1
  else:
    if not re.match(r"\s|(else|elif|except|finally)\b", then) or "\n" not in ast.unparse(last): return text
    at = last.lineno - 1
  return whole("".join(rows[:at]), rows[at])

def mended(text):  # a text in three quotes goes on through such quotes in it, as in a heredoc or a program, up to the end with which all parses
  if m := re.search(r"""\w*("{3}|'{3})""", text):
    for n in range(text.count(m[1])):
      if python(all := text[:m.end()] + text[m.end():].replace(m[1], m[1] + repr(m[1]) + m[0], n)) == all: return all
  return text

# Give a program its text up to the last line that begins a statement, once that parses. "" ends it, None breaks it off
def written(a, text):
  a.rest = python(a.rest and "Never ran:\n" + a.rest) if text is None else a.rest + text
  at = max((m.start() for m in re.finditer(r"(?m)^(?!(?:else|elif|except|finally)\b)(?:\w+\W|[\"'(\[{@*])", a.rest)), default=0) if text else len(a.rest)
  said = a.rest[:at]
  if text and python(said) != said: return  # its end is still to come
  said = (good := whole(said)) + mended(said[len(good):])  # what Python takes stays as it is
  good = said if "run" in a.id else whole(said)
  for one in filter(None, (good, said[len(good):])):
    a.parts.put_nowait(one)
    "run" in a.id or furb.transcript.append([f"program {a.id}", python(one)])
  if not text: a.parts.put_nowait("")
  a.rest = a.rest[at:]

REACH = "Only bash(), read() and write() reach files"
# Of the disk a program learns nothing here, and exists(), glob() and which() would tell it that as a no. The library may ask for itself.
def asks(*a, real, **k):
  at = sys._getframe(1)
  while str(at.f_globals.get("__name__")).partition(".")[0] in "genericpath posixpath glob os pathlib shutil" and at.f_code.co_name != "realpath": at = at.f_back
  if at.f_globals["__builtins__"] is verbs: raise furb.Refused(REACH)
  return real(*a, **k)
for one in "stat", "lstat", "scandir", "access": setattr(os, one, functools.partial(asks, real=getattr(os, one)))

def fault(x): return _furb.library(" ") or "".join(t for t in traceback.format_exception(x) if not re.match(r'  File "(furb"|kernel|asyncio|[/<])', t)) + REACH * ("[Errno" in str(x))

async def came(value): return await value if inspect.iscoroutine(value) else value

async def shows(value, name):  # A value that stood alone, under its name if it has one.
  if isinstance(value := await came(value), furb.Call | None): return
  if isinstance(value, Part): value = str(value)
  if (own := re.fullmatch(r"\(?([\w., ]+)\)?", name)) and not isinstance(value, Code | furb.Text):
    try: ast.parse(said := bound(own[1], value)); value = Code(said)
    except SyntaxError: pass  # a value that Python does not write, or no name
  furb.tell(furb.program.get(), value)

def statements(text, id):  # Its statements, each bare value at the top shown.
  try: nodes = ast.parse(text, id).body
  except SyntaxError as x:
    x.msg += ". Each statement above this one ran" * (text[0] == "\n")
    raise
  for node in nodes:
    names["__builtins__"] = verbs  # an agent that clears its names took it too
    if isinstance(node, ast.Expr): node.value = ast.Await(ast.Call(ast.Name("shows "), [node.value, ast.Constant(ast.unparse(getattr(node.value, "target", node.value)))]))
    yield ast.fix_missing_locations(node)
    if odd := {k: v for k, v in kept.items() if not callable(now := getattr(furb, k, 0)) and now is not v}:  # by a setup
      vars(furb).update(odd)
      raise furb.Refused(f"furb needs {[*odd]}: take other names")

def turn(self):  # One order for a set of what can be awaited.
  try: return self.turn
  except: self.turn = next(turns)
  return self.turn

seen = set()  # each program and each text that came
def stuck():  # Whether the agent rests: four replies brought nothing new, or no model answers. Who gave the task hears it, and people are asked.
  me, (who, last) = furb.me, furb.history[-1]; code = source(me.reply)
  for a in [*furb.calls.values()]: a.program == "reply" and a.cancel()  # the question of before
  new = {re.sub(r"  File .*\n(    .*\n)*|\d", "", one) for name, one in furb.transcript[me.sent:] if not re.match("turn$|program ", name)}  # a number that grows is nothing new, and no other text with the same fault
  fails = {"cut": 0.2, "sto": 0, "too": 2, "ref": 2}.get(last[:3], 4 * (who == me.reply and not code))  # most refusals pass at the next
  me.idle = me.idle * (new <= seen) + (fails or (code in seen or last[:3] == "Tra") + 0.25)  # a new try counts a quarter, a known one whole
  seen.update(new, [code])
  if me.idle < 4: return
  me.idle, why = 0, f"No model answers: {last}" if fails else "My replies bring nothing"
  furb.program.set("reply")  # which is who asks
  for id in [*furb.asks]: id[0] == "@" or id in furb.calls or furb.answer(furb.Refused(why), id)  # who asked can go another way
  furb.ask(str, f'{why}. How do I go on with "{me.about}"? Try another /model', "@people")
  furb.program.set("")
  return True

class Future(asyncio.futures._PyFuture): __hash__ = turn
class Task(asyncio.Task): __hash__ = turn
class Ready(collections.deque): popleft = lambda self: _furb.library(f" {(one := self[0]._context).get(kit, str)() or one.get(furb.program)}") or super().popleft()
asyncio.tasks._GatheringFuture.__hash__ = turn

def paused(name):  # A pause of the agent holds each reply that nobody stopped.
  one, sort = furb.running.get(name), str(name)[:5]  # a start goes on, since what would resume it waits for its end
  return name in furb.held and sort != "first" or "" in furb.held and sort == "reply" and not (one and one.cancelling())

class Loop(asyncio.BaseEventLoop):
  row, waits, create_future = 0, (), Future  # now comes with the first event
  def time(self): return self.now
  select = _process_events = lambda *_: ()
  def create_task(self, coro, **k):  # one that failed and that nobody awaits says so, though a name holds it, and a hook always. gather() awaits none once it is over
    space = (t := Task(coro, **k)).get_context()
    t.add_done_callback(lambda _: t._asyncio_awaited_by and not name or t._exception and self.call_exception_handler({"exception": t.exception()}), context=space)
    space.run(current.set, t)  # who waits, for a call that gather() holds
    if name := k.get("name"):  # a hook or a job, with all that it begins: at this event of the program that begins it
      at = self.row * (furb.running.get(by := furb.program.get(), 0) is asyncio.current_task())
      space.run(kit.set, lambda: by if at == self.row else f"@{name}")
      at or linecache.cache.get(name, "any")[2] or t.cancel()  # it is off
    return t
  def call_exception_handler(self, what):
    row = [furb.program.get().split("first")[0] or "fault", fault(what["exception"]) if "exception" in what else what["message"]]
    "no end after" in row[1] or row in furb.history or furb.tell(*row)  # a late look of a hook, which asks again
  def drain(self):
    while True:
      ready = [*self.waits, *self._ready]
      self.waits = [h for h in ready if paused(h._context.get(furb.program) or None)]
      self._ready = Ready(h for h in ready if h not in self.waits)
      if not self._ready and (sleeps(True) or 1e99) > self.now: return _furb.library(" ")
      self._run_once()

loop = Loop()
loop._selector, loop._clock_resolution = loop, 0.001
asyncio._set_running_loop(loop)

def sleeps(kits=False):  # When a program that sleeps goes on. A timer of a kit wakes nobody.
  return min((h._when for h in loop._scheduled if not h.cancelled() and (kits or h._context.get(furb.program))), default=None)

def step(data):
  out.clear()
  loop.now, loop.row, event = json.loads(data)
  try:
    if event[0] == "say":
      furb.me.idle, furb.me.about = 0, " ".join(event[2][:99].split())  # until a kit names the work
      fits(None, *event[3:])
  except Exception: send("answer", event[1], furb.Refused(f"{event[3]} is no type. list[str] and Literal['yes', 'no'] are"))
  else: exec(event[1], names, Sure()) if event[0] == "set" else furb.receive(*event)
  loop.drain(); furb.ask_model(); loop.drain()
  if loop.own != own(): share()
  return json.dumps({"calls": out, "clock": sleeps(True), "sleeps": sleeps(), "me": {k: getattr(furb.me, k) for k in "name model cwd".split()}} | {k: sorted(getattr(furb, k)) for k in "running asks held news".split()}).encode()

def begin(engine, kits, *_):
  global furb, kept, Part
  source("kernel", sys._getframe(1).f_locals.get("text", ""))  # boot() of interpreter.c holds it, so read() finds each def of it
  furb = sys.modules["furb"] = types.ModuleType("furb")
  define("furb", engine, vars(furb))
  furb.me.idle, furb.me.about = 0, "it"
  furb.__builtins__ = verbs  # a program of the setup runs there, and finds what a kit offers
  class Part(furb.Text): __repr__ = str.__repr__  # what a program puts together from a text shows as any other, and write() knows its file
  for do in str.__add__, str.__getitem__: setattr(furb.Text, do.__name__, lambda self, by, do=do: do(self, by) if isinstance(self, furb.Out) else Part(self.path, do(self, by), self.disk))
  kept = {**vars(furb)}
  share()
  for code in kits: exec(code, names)  # me has no name, model and cwd yet, so a kit that reads one raises
  assert {kind for kind, *_ in out} <= {"told", "commands"}  # a call would have no row

def seal():  # What stands here never moves.
  sys.meta_path.append(sys.modules["start"].Early)  # of interpreter.c: a module that is lacking comes from the pinned library
  ast.dump(ast.parse(""))  # the first one costs more than all else of a start
  gc.collect(); gc.freeze()
