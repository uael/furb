"""kernel: the Python under furb, which no model reads.

It makes a heap a pure function of its events, which bring the time and name each call by row."""
import _furb, ast, asyncio, builtins, collections, contextvars, functools, gc, inspect, itertools, json, linecache, os, re, sys, traceback, types, typing

out, verbs, turns, kit, current = [], {}, itertools.count(), contextvars.ContextVar("kit"), contextvars.ContextVar("current")
main = sys.modules["__main__"] = types.ModuleType("__main__")
names = vars(main)  # the module in which the programs run
names["__builtins__"] = verbs

def send(kind, *words):
  """Say an effect, named by kind and row. What is no plain value raises there."""
  if words and isinstance(words[-1], furb.Refused): words = *words[:-1], None, str(words[-1])
  by, at = furb.program.get(), sys._getframe()
  while at and at.f_code.co_filename != by: at = at.f_back
  out.append(json.loads(json.dumps([kind, f"{by}:{at.f_lineno}" if at else by, *words])))  # as its words stand now
  for f in furb.hooks["call"] if by else (): contextvars.Context().run(furb.start, f, kind, *words)  # it is no job of who calls
  return f"{kind}{loop.row + len(out)}"

def source(name, code=None):
  """The text of a program, a kit or furb, where a traceback looks for it."""
  if code is not None: linecache.cache[name] = 0, None, code.splitlines(True), name
  return "".join(linecache.getlines(name))

def define(name, code, space): exec(compile(source(name, code), name, "exec"), space)

def runs(code, globals=None, locals=None, **more):  # exec(), whose defs keep their text for inspect and a traceback
  at = sys._getframe(1)
  if globals is None: globals, locals = at.f_globals, at.f_locals if locals is None else locals
  globals.setdefault("__builtins__", at.f_builtins)  # or it gets those of the kernel, with no verb
  if isinstance(code, str): code = compile(source(at := f"exec{loop.row}.{len(linecache.cache)}", code), at, "exec")
  exec(code, globals, locals, **more)

class Sure(set):
  """The names of a program by hand: what it bound, the verbs, then those of the agent."""
  def __getitem__(self, k): return (names if k in self or k not in verbs else verbs)[k]
  def __setitem__(self, k, v):
    self.add(k)
    names[k] = v
  def __delitem__(self, k): del names[k]

def pack(): return None, None  # until the host brings crosses.py
def unpack(): return share() or []
def literal(v):  # the check of a provider calls it with no furb, so it reads nothing of one
  """A value as Python writes it, a text of some lines in three quotes."""
  if not isinstance(v, str): return repr(v)
  text = str(v)
  if repr(text)[1:-1] == text: return repr(text)
  q = "'''" if '"""' in text or text[-1:] == '"' else '"""'
  if "\\" in text and not re.search(rf"[\0\r\ud800-\udfff]|{q}|[\\{q}]\Z", text): return f"r{q}{text}{q}"
  return q + re.sub(rf"{q}|[{q}]\Z|[\\\0\r\ud800-\udfff]", lambda m: "".join("\\" + c if c in q else repr(c)[1:-1] for c in m[0]), text) + q

class Code(str): "What is Python already, so that it stands in the past as it is."

def bound(k, v):
  """The lines that name a value, for files one for each key."""
  if v and type(v) is dict:
    if "\n" in "".join(map(str, v.values())): return sum((bound(f"{k}[{at!r}]", one) for at, one in v.items()), [f"{k} = {{}}"])
    return [f"{k} = {{\n" + "".join(f"{at!r}: {literal(one)},\n" for at, one in v.items()) + "}"]
  return [f"{k} = {literal(furb.shorten(v) if isinstance(v, str) else v)}"]

def python(text, ran=True):
  """A program as the past holds it: a comment when it never ran or does not parse."""
  try: ast.parse(ran and text)
  except Exception: return "".join(f"# {one}\n" for one in re.split(r"[\0\r\n]+", text) if one)
  return text

SETS_UP = "FIRST", "HERE", "MINE", "NOW"  # where the next programs of a setup come from

def face(name, words=True):
  """The verbs of a kit as a model reads them, or with no words only what it can call. Of one that is not shown it reads what it is for."""
  node = shown(ast.parse(source(name)))
  can = [one for one in node.body if getattr(one, "name", "FIRST") not in SETS_UP]
  if can and not furb.kits[name]["settings"]["shown"]: can = node.body = node.body[:1]
  if not words or len(node.body) < 2: node.body = can  # its words alone give nobody a thing to do
  return Code(ast.unparse(node))

def shown(node):
  """A kit, a class or a def with its words, and all in it that has some."""
  words = node.body[:ast.get_docstring(node) is not None]
  if "args" in node._fields: node.body = words or [ast.Expr(ast.Constant(...))]
  else: node.body = words + [shown(one) for one in node.body if hasattr(one, "decorator_list") and (one.name in SETS_UP or one.name[0] != "_" and ast.get_docstring(one))]
  return node

async def steps_of(first):
  """The steps of a FIRST for furb 0.5, names with what gives each."""
  for k, f in first.items():
    if v := await came(f()): yield "\n".join(bound(k, v))

def share():
  """Where Python looks for a name that nobody binds."""
  verbs.clear()
  verbs.update(vars(builtins) | vars(furb) | {"call": own, "exec": runs, "shows ": shows})  # with a space no program can bind it
  for kit in furb.kits.values():
    if type(first := kit.get("FIRST")) is dict: kit["FIRST"], _ = lambda first=first: steps_of(first), kit.pop("HERE", 0)
    kit["below"] = {**verbs}
    verbs.update(kit)
  furb.call = verbs["call"]
  send("commands", {name: {k: [[*map(str, inspect.signature(kit[k]).parameters.values())], about] for k, about in kit.get("COMMANDS", {}).items()} for name, kit in furb.kits.items()})

def typed(t): return t if isinstance(t, str) else re.sub(r"<class '(\w+)'>", r"\1", repr(t))

def fits(v, t):
  """Whether a value is of an answer type, as each refusal is."""
  if isinstance(t, str): t = eval(t)
  if isinstance(t, list): t = list[*t]
  o, a = typing.get_origin(t), typing.get_args(t)
  if isinstance(v, furb.Refused) or t is typing.Any: return True
  if isinstance(t, dict): return isinstance(v, dict) and v.keys() == t.keys() and all(fits(v[k], t[k]) for k in t)
  if o is typing.Literal: return v in a
  if o is typing.Union: return any(fits(v, x) for x in a)
  if o: return isinstance(v, o) and all(fits(x, a[-1]) for x in (v.values() if o is dict else v))
  return isinstance(v, t or types.NoneType)

def written(a, text):
  """Give a program its text up to the last line that begins a statement, once that parses. "" ends it, None breaks it off."""
  a.rest = python(a.rest, False) if text is None else a.rest + text
  at = max((m.start() for m in re.finditer(r"(?m)^(?!(?:else|elif|except|finally)\b)(?:\w+\W|[\"'(\[{@*])", a.rest)), default=0) if text else len(a.rest)
  part = python(said := a.rest[:at])
  if text and part != said: return
  if at:
    a.parts.put_nowait(said)
    a.id[:3] == "run" or furb.transcript.append([f"program {a.id}", part])
  if not text: a.parts.put_nowait("")
  a.rest = a.rest[at:]

REACH = "Only bash(), read() and write() reach files"
# Of the disk a program learns nothing here, and exists(), glob() and which() would tell it that as a no. The library may ask for itself.
def asks(*a, real, **k):
  at = sys._getframe(1)
  while str(at.f_globals.get("__name__")).partition(".")[0] in "genericpath posixpath glob os pathlib shutil".split() and at.f_code.co_name != "realpath": at = at.f_back
  if at.f_globals["__builtins__"] is verbs: raise furb.Refused(REACH)
  return real(*a, **k)
for one in "stat", "lstat", "scandir", "access": setattr(os, one, functools.partial(asks, real=getattr(os, one)))

def fault(x): return "".join(t for t in traceback.format_exception(x) if not re.match(r'  File "(furb"|kernel|asyncio|[/<])', t)) + REACH * ("[Errno" in str(x))

async def came(value): return await value if inspect.iscoroutine(value) else value

async def shows(value, name):
  """A value that stood alone, under its name if it has one."""
  if isinstance(value := await came(value), furb.Call | None): return
  if (own := re.fullmatch(r"\(?([\w., ]+)\)?", name)) and not isinstance(value, Code | furb.Text):
    try: ast.parse(said := "\n".join(bound(own[1], value))); value = Code(said)
    except SyntaxError: pass  # a value that Python does not write, or no name
  furb.tell(furb.program.get(), value)

def statements(text, id):
  """Its statements, each bare value at the top shown."""
  for node in ast.parse(text, id).body:
    names["__builtins__"] = verbs  # an agent that clears its names took it too
    if isinstance(node, ast.Expr): node.value = ast.Await(ast.Call(ast.Name("shows "), [node.value, ast.Constant(ast.unparse(getattr(node.value, "target", node.value)))]))
    yield ast.fix_missing_locations(node)

def turn(self):
  """One order for a set of what can be awaited."""
  if not hasattr(self, "turn"): self.turn = next(turns)
  return self.turn

seen = set()  # each program and each text that came
def stuck():
  """Whether the agent rests: four replies brought nothing new, or no model answers. Who gave the task hears it, and people are asked."""
  me, (who, last), code = furb.me, furb.history[-1], source(furb.me.reply)
  for a in [*furb.calls.values()]: a.program == "reply" and a.cancel()  # the question of before
  new = {re.sub(r"  File .*\n(    .*\n)*|\d", "", one) for name, one in furb.transcript[me.sent:] if name != "turn" and name[:8] != "program "}  # a number that grows is nothing new, and no other text with the same fault
  fails = {"cut": 0.2, "sto": 0, "too": 2, "ref": 2}.get(last[:3], 4 * (who == me.reply and not code))  # most refusals pass at the next
  me.idle = me.idle * (new <= seen) + (fails or (code in seen or last[:3] == "Tra") + 0.25)  # a new try counts a quarter, a known one whole
  seen.update(new, [code])
  if me.idle < 4: return
  me.idle, why = 0, f"No model answers: {last}" if fails else "My replies bring nothing new"
  furb.program.set("reply")  # which is who asks
  for id in [*furb.asks]: id[0] == "@" or id in furb.calls or furb.answer(furb.Refused(why), id)  # who asked can go another way
  furb.ask(str, f'{why}. How do I go on with "{me.about}"? Another /model may help', "@people")
  furb.program.set("")
  return True

class Future(asyncio.futures._PyFuture): __hash__ = turn
class Task(asyncio.Task): __hash__ = turn
class Ready(collections.deque): popleft = lambda self: _furb.library(f" {(one := self[0]._context).get(kit, str)() or one.get(furb.program)}") or super().popleft()
asyncio.tasks._GatheringFuture.__hash__ = turn

def paused(name):
  """A pause of the agent holds each reply that nobody stopped."""
  one, sort = furb.running.get(name), str(name)[:5]  # a start goes on, since what would resume it waits for its end
  return name in furb.held and sort != "first" or "" in furb.held and sort == "reply" and not (one and one.cancelling())

class Loop(asyncio.BaseEventLoop):
  row, waits, create_future = 0, (), Future  # now comes with the first event
  def time(self): return self.now
  select = _process_events = lambda *_: ()
  def create_task(self, coro, **k):  # one that failed and that nobody awaits says so, though a name holds it. gather() awaits none once it is over
    space = (t := Task(coro, **k)).get_context()
    t.add_done_callback(lambda _: t._asyncio_awaited_by or t._exception and self.call_exception_handler({"exception": t.exception()}), context=space)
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
      if not self._ready and (sleeps(True) or 1e99) > self.now: return
      self._run_once()

loop = Loop()
loop._selector, loop._clock_resolution = loop, 0.001
asyncio._set_running_loop(loop)

def sleeps(kits=False):
  """When a program that sleeps goes on. A timer of a kit wakes nobody."""
  return min((h._when for h in loop._scheduled if not h.cancelled() and (kits or h._context.get(furb.program))), default=None)

def step(data):
  loop.now, loop.row, event = json.loads(data)
  if event[0] == "say": furb.me.idle, furb.me.about = 0, " ".join(event[2][:99].split())  # until a kit names the work
  exec(event[1], names, Sure()) if event[0] == "set" else furb.receive(*event)
  loop.drain(); furb.ask_model(); loop.drain()
  text = json.dumps({"calls": out, "clock": sleeps(True), "sleeps": sleeps(), "me": {k: vars(furb.me)[k] for k in ("name", "model", "cwd")}} | {k: sorted(vars(furb)[k]) for k in ("running", "asks", "held", "news")})
  out.clear()
  return text.encode()

def begin(engine, kits, *_):
  global furb, own
  source("kernel", sys._getframe(1).f_locals.get("text", ""))  # boot() of interpreter.c holds it, so read() finds each def of it
  furb = sys.modules["furb"] = types.ModuleType("furb")
  define("furb", engine, vars(furb))
  furb.me.idle, furb.me.about = 0, "it"
  vars(furb)["__builtins__"] = verbs  # a program of the setup runs there, and finds what a kit offers
  own = furb.call
  share()
  for code in kits: exec(code, names)  # me has no name, model and cwd yet, so a kit that reads one raises
  assert {kind for kind, *_ in out} <= {"told", "commands"}  # a call would have no row
  out.clear()

def seal():
  """What stands here never moves."""
  sys.meta_path.append(sys.modules["start"].Early)  # of interpreter.c: a module that is lacking comes from the pinned library
  ast.dump(ast.parse("0"))  # the first one costs more than all else of a start
  gc.collect(); gc.freeze()
