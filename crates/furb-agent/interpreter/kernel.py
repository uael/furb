"""kernel: the Python under furb, which no model reads.

It makes a heap a pure function of its events, which bring the time and name each call by row."""
import ast, asyncio, base64, builtins, collections, gc, importlib, inspect, io, itertools, json, linecache, pickle, re, sys, types, typing

out, verbs, turns = [], {}, itertools.count()
main = sys.modules["__main__"] = types.ModuleType("__main__")
names = vars(main)  # the module in which the programs run
names["__builtins__"] = verbs

def send(kind, *words):
  """Say an effect, named by kind and row. What is no plain value raises there."""
  if words and isinstance(words[-1], furb.Refused): words = *words[:-1], None, str(words[-1])
  by, at = furb.program.get(), sys._getframe()
  while at and at.f_code.co_filename != by: at = at.f_back
  out.append(json.dumps([kind, f"{by}:{at.f_lineno}" if at else by, *words]))
  for f in furb.hooks["call"] if by else (): furb.start(f, kind, *words)
  return f"{kind}{loop.row + len(out)}"

def source(name, code=None):
  """The text of a program, a kit or furb, where a traceback looks for it."""
  if code is not None: linecache.cache[name] = 0, None, code.splitlines(True), name
  return "".join(linecache.getlines(name))

def define(name, code, space, own=None): exec(compile(source(name, code), name, "exec"), space, own)

class Sure(set):
  """The names of a program of a person or furb: what it bound, then the verbs, then those of the agent."""
  def __getitem__(self, k): return (names if k in self or k not in verbs else verbs)[k]
  def __setitem__(self, k, v):
    self.add(k)
    names[k] = v
  def __delitem__(self, k): del names[k]

class Pickler(pickle.Pickler):
  """How a value crosses into a new heap: each call as it stands."""
  def reducer_override(self, x):
    if isinstance(x, types.ModuleType): return importlib.import_module, (x.__name__,)
    if isinstance(x, furb.Text): return type(x), (x.path, str(x), x.disk)
    if isinstance(x, furb.Call): return again, (x.id, x.program, getattr(x.made, "__name__", ""), *([x.cancelled() and asyncio.CancelledError() or x._exception or x._result] if x.done() else []))
    return NotImplemented

def again(id, by, made, *got):
  if id in furb.calls: return furb.calls[id]
  a = furb.Call(id, verbs.get(made))
  a.program, a.heard = by, not by  # who waited in a kit is gone
  if got: (a.set_exception if isinstance(*got, BaseException) else a.set_result)(*got), a.exception()  # which reads it, or its end is told as a fault
  return a

def dump(x):
  Pickler(f := io.BytesIO()).dump(x)
  return base64.b64encode(f.getvalue()).decode()

def loaded(data): return pickle.loads(base64.b64decode(data))

def pack():
  """The past and each name, as code and data."""
  rows = {"me.history": ("transcript[:] = _", [t for t in furb.transcript if furb.me.sent or t[0] != "first"])}  # plain, so that a face can read what stays
  for k, v in [*names.items(), *((f"me.{k}", v) for k, v in vars(furb.me).items())]:
    if k[:2] == "__" or k == "_" or isinstance(v, furb.Call) and v.done() and k == v.id: continue
    at = f"furb://__main__/{k}"  # a def that crossed before: to seek it by its tokens took half of a pack
    try:
      mine = getattr(v, "__module__", "") == "__main__" and getattr(v, "__qualname__", "") == k
      rows[k] = ((source(at) if at in repr(getattr(v, "__code__", "")) else inspect.getsource(v)) if mine else f"{k} = {literal(v)}", "") if mine or small(v, data := dump(v)) else (f"{k} = _", data)
    except BaseException: rows[k] = "raise", ""
  return dump({k: vars(furb)[k] for k in ("asks", "news", "held", "calls")}), rows

def small(v, data):  # whether its line binds it whole. A repr has no end where parts are shared
  try: return len(data) < 900 and len(text := repr(v)) < 300 and ast.literal_eval(text) == v
  except Exception: return False

def unpack(state="", rows={}):
  """The lines that tell it."""
  if state: vars(furb).update(loaded(state))
  share()
  told, lost = {}, []
  for k, (code, data) in rows.items():
    mine = re.match("@|def |async def |class ", code)
    try:
      names["_"] = loaded(data) if data and k != "me.history" else data
      define(f"furb://__main__/{k}", code, names, Sure("_"))
      if k[:3] == "me." or isinstance(v := names[k], furb.Call): continue
      told[k] = ast.unparse(shown(ast.parse(code).body[0])) if mine else f"{k}: {type(v).__name__}" + (f"  # {len(v)} long" if hasattr(type(v), "__len__") else "") if data else code
    except Exception: lost.append(k)
  if furb.me.sent: told.clear()  # a past that was not cut holds them
  old = [*told][:-60]
  return [f"# {len(old)} older names are bound too: {', '.join(old[-300:])}"] * bool(old) + [*told.values()][-60:] + [f"# These could not cross: {', '.join(lost)}"] * bool(lost)

def literal(v):  # the check of a provider calls it with no furb, so it reads nothing of one
  """A value as Python writes it, a text of some lines in three quotes."""
  if not isinstance(v, str): return repr(v)
  text = str(v)
  if repr(text)[1:-1] == text: return repr(text)
  q = "'''" if '"""' in text or text[-1:] == '"' else '"""'
  if "\\" in text and not re.search(rf"[\0\r\ud800-\udfff]|{q}|[\\{q[0]}]\Z", text): return f"r{q}{text}{q}"
  return q + re.sub(rf"{q}|{q[0]}\Z|[\\\0\r\ud800-\udfff]", lambda m: "".join("\\" + c if c == q[0] else repr(c)[1:-1] for c in m[0]), text) + q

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

def face(name, words=True):
  """The verbs of a kit as a model reads them."""
  node = shown(ast.parse(source(name)))
  node.body = [one for one in node.body if words or hasattr(one, "name")]
  return ast.unparse(node)

def shown(node):
  """A kit, a class or a def with its words, and all in it that has some."""
  words = node.body[:ast.get_docstring(node) is not None]
  node.body = words or [ast.Expr(ast.Constant(...))] if "args" in node._fields else words + [shown(one) for one in node.body if hasattr(one, "decorator_list") and one.name[0] != "_" and ast.get_docstring(one)]
  return node

def share():
  """Where Python looks for a name that no program or kit binds."""
  verbs.clear()
  verbs.update(vars(builtins) | vars(furb) | {"call": own, "shows ": shows})  # with a space no program can bind it
  for kit in furb.kits.values():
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
  part = python(a.rest[:at])
  if text and part != a.rest[:at]: return
  if at:
    a.parts.put_nowait(a.rest[:at])
    a.id[:3] == "run" or furb.transcript.append([f"program {a.id}", part])
  if not text: a.parts.put_nowait("")
  a.rest = a.rest[at:]

async def came(value): return await value if inspect.iscoroutine(value) else value

async def shows(value): isinstance(value := await came(value), furb.Call | None) or furb.tell(furb.program.get(), value)

def statements(text, id):
  """Its statements, each bare value at the top shown."""
  for node in ast.parse(text, id).body:
    names["__builtins__"] = verbs  # an agent that clears its names took it too
    if isinstance(node, ast.Expr): node.value = ast.Await(ast.Call(ast.Name("shows "), [node.value]))
    yield ast.fix_missing_locations(node)

def turn(self):
  """A hash that gives a set of what can be awaited one order."""
  if not hasattr(self, "turn"): self.turn = next(turns)
  return self.turn

class Future(asyncio.Future): __hash__ = turn
class Task(asyncio.Task): __hash__ = turn
asyncio.tasks._GatheringFuture.__hash__ = turn

def paused(name):
  """A pause of the agent holds each reply that nobody stopped."""
  one = furb.running.get(name)  # a start goes on, since what would resume it waits for its end
  return name in furb.held - {"first"} or "" in furb.held and str(name)[:5] == "reply" and not (one and one.cancelling())

class Loop(asyncio.BaseEventLoop):
  row, waits, create_future = 0, (), Future  # now comes with the first event
  def time(self): return self.now
  select = _process_events = lambda *_: ()
  def create_task(self, coro, **k):  # one that failed says so, though a name holds it, once who awaits it had his turn
    (t := Task(coro, **k)).add_done_callback(lambda _: self.call_soon(t.__del__), context=t.get_context())
    return t
  def call_exception_handler(self, context):
    row = [furb.program.get() or "fault", furb.fault(context["exception"]) if "exception" in context else context["message"]]
    "no end after" in row[1] or row in furb.history or furb.tell(*row)  # a late look of a hook, which asks again
  def drain(self):
    while True:
      ready = [*self.waits, *self._ready]
      self.waits = [h for h in ready if paused(h._context.get(furb.program) or None)]
      self._ready = collections.deque(h for h in ready if h not in self.waits)
      if not self._ready and (sleeps(True) or 1e99) > self.now: return
      self._run_once()

loop = Loop()
loop._selector, loop._clock_resolution = loop, 0.001
asyncio._set_running_loop(loop)

def sleeps(kits=False):
  """When a program that sleeps goes on. A timer of a kit wakes nobody."""
  return min((h._when for h in loop._scheduled if not h.cancelled() and (kits or h._context.get(furb.program))), default=None)

def step(data):
  """One event in, its effects out."""
  loop.now, loop.row, event = json.loads(data)
  exec(event[1], names, Sure()) if event[0] == "set" else furb.receive(*event)
  loop.drain(); furb.ask_model(); loop.drain()
  text = f'{{"calls": [{", ".join(out)}], ' + json.dumps({"clock": sleeps(True), "sleeps": sleeps(), "me": {k: vars(furb.me)[k] for k in ("name", "model", "cwd")}} | {k: sorted(vars(furb)[k]) for k in ("running", "asks", "held", "news")})[1:]
  out.clear()
  return text.encode()

def begin(engine, kits=(), *_):
  global furb, own
  source("kernel", sys._getframe(1).f_locals.get("text", ""))  # boot() of interpreter.c holds it, so a program can read each def that the engine takes from here
  furb = sys.modules["furb"] = types.ModuleType("furb")
  define("furb", engine, vars(furb))
  own = furb.call
  share()
  for code in kits: exec(code, names)  # me has no name, model and cwd yet, so a kit that reads one raises
  assert {json.loads(one)[0] for one in out} <= {"told", "commands"}  # a call would have no row
  out.clear()

def seal():
  """What stands here never moves."""
  sys.meta_path.append(sys.modules["start"].Early)  # of interpreter.c: a module that is lacking comes from the pinned library
  ast.dump(ast.parse("0"))  # the first one costs more than all else of a start
  gc.collect(); gc.freeze()
