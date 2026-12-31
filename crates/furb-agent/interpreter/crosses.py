"""crosses: what brings the names of an agent from one memory into the next, with no line of his run again.

The host runs it in both, so it takes only what each kernel and engine since 0.5.0 has."""
import abc, ast, asyncio, base64, copyreg, enum, functools, gc, importlib, inspect, io, itertools, linecache, marshal, pickle, re, sys, types, typing, weakref
import _furb, furb
from kernel import literal, names, python, share, source

MARK = sys._getframe().f_code.co_filename
PLACES = "__builtins__ names verbs transcript history running kits texts hooks asks news held calls".split()  # the last four cross

def place(at, name="__name__"): return kit if name in (kit := furb.kits.get(at, ())) else vars(importlib.import_module(at))

def found(at, path, less=0):
  first, *rest = path.split(".")
  try: return functools.reduce(getattr, rest, place(at, first)[first])
  except Exception: return less or lost(path)  # a newer furb or kit has it no more

def stands(x, name=""):
  """The place of a def or a class that is no one of the agent."""
  at = getattr(x, "__module__", None) or "builtins", name or getattr(x, "__qualname__", "")
  try: return at if at[0] != "__main__" and found(*at, 1) is x else None
  except RecursionError: raise  # or a def of furb goes along as one of the agent, and deeper still
  except Exception: return None

def coded(data, file, first, text):  # with its text for a traceback
  if text:
    rows, new, at = linecache.getlines(file), text.splitlines(True), first - 1
    rows += ["pass\n"] * (at - len(rows))  # an empty line ends no def
    source(file, "".join(rows[:at] + new + rows[at + len(new):]))
  return marshal.loads(data)

def function(code, space, name, cells):
  try: return types.FunctionType(code, place(space) if type(space) is str else space, name, None, cells)
  except ImportError: return gone(space)  # a kit or a skill that is off

def cached(f, most, typed): return functools.lru_cache(most, typed)(f)

def matched(how, text, lo, hi, regs): return next(m for f, at in ((how.search, lo), (how.match, lo), (how.fullmatch, lo), (how.match, regs[0][0])) if (m := f(text, at, hi)) and m.regs == regs)

def variable(kind, name): return eval("kind(name)", names, locals())  # it takes the module that calls it

def ends(one, value, fault):
  if isinstance(fault, asyncio.CancelledError): furb.Future.cancel(one)
  else: one.set_exception(fault) if fault else one.set_result(value)
  one.cancelled() or one.exception()  # read, or its end is told as a fault
  return one

def ended(*end): return ends(furb.loop.create_future(), *end)

def again(id, by, at, made, show, *end):
  a = furb.Call(id, made, show)
  a.program, a.at, a.heard = by, at, not by  # who waited in a kit is gone
  return ends(a, *end) if end else a

def klass(meta, name, bases, space):
  held = [(b, f) for b in {b: 0 for base in bases for b in base.__mro__} if (f := vars(b).get("__init_subclass__")) and not stands(b)]
  for b, _ in held: type.__delattr__(b, "__init_subclass__")
  try: one = type.__new__(meta, name, bases, space)
  finally:
    for b, f in held: type.__setattr__(b, "__init_subclass__", f)
  if isinstance(one, abc.ABCMeta): abc._abc_init(one)
  return one

LOST = []  # the kind of each, as it is made

def lost(kind): return LOST.append(kind) or type(f"lost {kind}", (), {"__init__": lambda *_: None})  # also the class of what stays

def gone(kind): return lost(kind)()

def fills(one, state):
  for k, v in state.items():
    if k == "__dict__": vars(one).update(v)
    elif k == "_abc_impl": [abc._abc_register(one, sub) for sub in v]
    else: (type.__setattr__ if isinstance(one, type) else setattr)(one, k, v)

def by_c(kind, name): return next(v for b in kind.__mro__ if isinstance(v := vars(b).get(name), (types.BuiltinFunctionType, types.WrapperDescriptorType, types.MethodDescriptorType)))

def instance(kind, args):
  """One of which no line of the agent hears."""
  one = by_c(kind, "__new__")(kind, *args)
  if isinstance(one, BaseException): by_c(kind, "__init__")(one, *args)
  return one

def grows(one, state):
  state, items, pairs = state
  if items: by_c(type(one), "extend")(one, items)
  for k, v in pairs: by_c(type(one), "__setitem__")(one, k, v)
  if state is not None and hasattr(type(one), "__setstate__"): return one.__setstate__(state)
  own, slots = state if isinstance(state, tuple) else (state, None)
  if own: vars(one).update(own)
  for k, v in (slots or {}).items(): object.__setattr__(one, k, v)

def of_module(x): return (importlib.import_module, (n,)) if sys.modules.get(n := x.__name__) is x else (types.ModuleType, (n,), vars(x))

def of_def(x):
  if at := stands(x): return found, at
  space, state = x.__globals__, {k: getattr(x, k) for k in ("__defaults__", "__kwdefaults__", "__doc__", "__module__", "__qualname__", "__type_params__", "__annotate__")} | {"__dict__": vars(x)}
  if not x.__annotate__ and x.__annotations__: state["__annotations__"] = x.__annotations__
  at = space.get("__name__")
  try: space = at if (furb.kits[at]["settings"] if at in furb.kits else place(at) is space) else space
  except Exception: "below" in space and space.update(below=furb.verbs)  # its kit is off
  return function, (x.__code__, space, x.__name__, x.__closure__), state, None, None, fills

def of_code(x):
  file, first = x.co_filename, x.co_firstlineno
  try: text = "" if file[:5] in ("furb", "first") or file in furb.kits else "".join(inspect.getblock(linecache.getlines(file)[first - 1:]))
  except Exception: text = ""
  return coded, (marshal.dumps(x), file, first, text)

DICTS = {}  # of each class of an agent: a cell can hold one

class By:  # one of PLACES goes through the stream too: an unpickler forgets a memo given to it
  def __init__(self, *how): self.how = how
  def __reduce__(self): return self.how

def within(x): return gc.get_referents(vars(x))[0]

def of_cell(x):
  try: one = x.cell_contents
  except ValueError: return types.CellType, ()
  return types.CellType, (), {"cell_contents": By(within, (DICTS[id(one)],)) if id(one) in DICTS else one}, None, None, fills

def of_class(x):
  if at := stands(x): return found, at
  if k := next((k for k, v in vars(types).items() if v is x), ""): return found, ("types", k)
  own = {k: v for k, v in vars(x).items() if k not in ("__dict__", "__weakref__", "__slotnames__") and not isinstance(v, types.MemberDescriptorType)}
  if "_abc_impl" in own: own["_abc_impl"] = [sub for one in abc._get_dump(x)[0] if (sub := one())]
  space = {k: v if k in ("__slots__", "__orig_bases__", "__module__") else None for k, v in own.items() if k[-6:] != "cell__"} | {"__qualname__": x.__qualname__}  # to keep their order
  own = {k: v for k, v in own.items() if space.get(k) is None}
  return klass, (type(x), x.__name__, x.__bases__, space), own, None, None, fills

def of_view(x): return getattr(dict, type(x).__name__[5:]), (gc.get_referents(x)[0],)

HOW = {  # a coroutine and a generator once they ended
  types.ModuleType: of_module, types.FunctionType: of_def, types.CodeType: of_code, types.CellType: of_cell,
  types.CoroutineType: lambda x: 1/0 if x.cr_frame else (iter, ((),)), types.GeneratorType: lambda x: 1/0 if x.gi_frame else (iter, ((),)),
  types.MethodType: lambda x: (types.MethodType, (x.__func__, x.__self__)),
  property: lambda x: (property, (x.fget, x.fset, x.fdel, x.__doc__)), typing.TypeVar: lambda x: (variable, (type(x), x.__name__)),
  types.MappingProxyType: lambda x: (types.MappingProxyType, (gc.get_referents(x)[0],)),
  functools._lru_cache_wrapper: lambda x: (cached, (x.__wrapped__, *x.cache_parameters().values())),
  weakref.ref: lambda x: (weakref.ref, (set() if x() is None else x(), x.__callback__)),
  re.Match: lambda x: (matched, (x.re, x.string, x.pos, x.endpos, x.regs)),
  itertools.count: lambda x: (itertools.count, at if isinstance(at := ast.literal_eval(repr(x)[5:]), tuple) else (at,)),
  furb.Out: lambda x: (furb.Out, (x.path, x[:], x.disk)),  # one of an older furb loses its line break
} | dict.fromkeys((classmethod, staticmethod), lambda x: (type(x), (x.__func__,))) | dict.fromkeys(map(type, ({}.keys(), {}.values(), {}.items())), of_view)

class Pickler(pickle.Pickler):
  def __init__(self, to):
    super().__init__(to, 5)
    self.known, all = {"__main__": {}, "furb": {id(furb.me): "me"}}, [object]
    for one in all: all += type.__subclasses__(one)
    DICTS.update({id(within(one)): one for one in all if not stands(one)})
    all = {id(one := By(found, ("furb", k))): (one, vars(furb)[k]) for k in {id(vars(furb)[k]): k for k in PLACES if k in vars(furb)}.values()}  # one twice would shift all numbers behind it
    self.dump([one for one, _ in all.values()])
    self.memo = {id(one): (n, one) for k, (n, was) in self.memo.copy().items() for one in [all.get(k, (0, was))[1]]}

  def named(self, x):
    """Its name in the module of its class: a mark is told by what it is."""
    at = type(x).__module__
    if at not in self.known:
      try: self.known[at] = {id(v): k for k, v in place(at).items()}
      except Exception: self.known[at] = {}
    return self.known[at].get(id(x))

  def reducer_override(self, x):
    if x is found: return NotImplemented  # pickle finds it by its name
    try: return of_class(x) if isinstance(x, type) else HOW.get(type(x), self.other)(x)
    except RecursionError: raise
    except Exception: return gone, (type(x).__name__,)

  def other(self, x):
    kind = type(x)
    if asyncio.isfuture(x):
      if not isinstance(x, furb.Call) and not x.done(): return gone, (kind.__name__,)
      fault = x.done() and (asyncio.CancelledError() if x.cancelled() else x.exception())
      end = (None if fault else x.result(), fault) if x.done() else ()
      return (again, (x.id, x.program, getattr(x, "at", 0), *((None, None) if end else (x.made, x.show)), *end)) if isinstance(x, furb.Call) else (ended, end)
    if k := self.named(x): return found, (kind.__module__, k)
    if kind in copyreg.dispatch_table: return copyreg.dispatch_table[kind](x)
    own = not stands(kind)
    got = (object.__reduce_ex__ if own and isinstance(x, enum.Enum) else kind.__reduce_ex__)(x, 5)
    if isinstance(got, str):
      if at := stands(x, got): return found, at
      if getattr(x, "__module__", "") != "__main__": return got
      return (instance, (kind, ()), (vars(x), (), ()), None, None, grows) if hasattr(x, "__dict__") else (variable, (kind, got))
    if isinstance(x, BaseException): return *((instance, (kind, got[1])) if own and got[0] is kind else got[:2]), vars(x) | {k: v for k in ("__cause__", "__context__", "__suppress_context__") if (v := getattr(x, k))}
    if got[0] is not copyreg.__newobj__: return got
    state, items, pairs = (*got[2:], None, None, None)[:3]
    return instance, (kind, (tuple(x),) if isinstance(x, tuple) else got[1][1:]), (state, list(items or ()), list(pairs or ())), None, None, grows

def plain(v, deep=3): return type(v) in (int, float, complex, bool, type(None)) or len(v) < 300 and (type(v) in (str, bytes) or deep and type(v) in (list, tuple, set, dict) and all(plain(one, deep - 1) for one in [*v, *(v.values() if type(v) is dict else ())]))

def head(k, v):
  """As shown() of the kernel, of what lives."""
  kind = isinstance(v, type)
  rows = [literal(v.__doc__)] * bool(v.__doc__) + [head(name, one) for name, one in vars(v).items() if kind and isinstance(one, (type, types.FunctionType)) and name[0] != "_" and one.__doc__]
  line = f"class {k}" if kind else "async " * inspect.iscoroutinefunction(v) + f"def {k}" + (all if len(all := str(inspect.signature(v))) < 300 else f"({', '.join(inspect.signature(v).parameters)})")
  return "\n".join([line + ":", *(rows or ["..."])]).replace("\n", "\n    ")

def tells(k, v):
  try:
    if isinstance(v, (type, types.FunctionType)) and v.__module__ == "__main__" and v.__qualname__ == k: return head(k, v)
    if plain(v) and len(repr(v)) < 300: return f"{k} = {literal(v)}"
    return f"{k}: {type(v).__name__}  # {len(v)} long"
  except Exception: return f"{k}: {type(v).__name__}"

sets_up = getattr(furb, "sets_up", lambda t: 0)  # an older memory has none

def pack():
  """All names as one graph: its head, and the part of each."""
  _furb.library(" cut")  # a full memory raises from here on
  own = {k: v for k, v in [*names.items(), *((f"me.{k}", v) for k, v in vars(furb.me).items())] if k[:2] != "__" and k != "_" and not (isinstance(v, furb.Call) and v.done() and k == v.id)}
  while True:  # without who fails, also as it loads, which would hold back all
    p = Pickler(f := io.BytesIO())
    p.dump((importlib.util.MAGIC_NUMBER, [type(all := vars(furb)[k])(all) for k in PLACES[-4:]]))
    ends = [0, f.tell()]
    try:
      for k, v in own.items(): ends.append(p.dump(v) or f.tell())
      all = pickle.Unpickler(io.BytesIO(f.getvalue()))
      for k in "", "", *own: all.load()
      del all
      [bytes(2 * f.tell()) for _ in "12"]  # what the parts take, and the new memory
      break
    except MemoryError:  # without the largest, up to a quarter
      ends += [f.tell()] * len(own)  # also what the one that failed had written
      p = f = all = None  # room first, or what follows raises too
      size = {k: n for (k, v), lo, hi in zip(own.items(), ends[1:], ends[2:]) if not isinstance(v, By) and ((n := max(sys.getsizeof(v), hi - lo)) > 1e6 or k[:3] != "me.")}
      if not size: raise
      most = max(sum(size.values()) / 4, 1e6)  # small ones go at once, beside what else fills it
      for k in sorted(size, key=size.get)[::-1]:
        own[k] = By(gone, (f"{size[k]:,} bytes do not fit",))
        if (most := most - size[k]) < size[k]: break
    except Exception as why:
      if not k: raise
      own[k] = By(gone, (repr(why),))
  told = [k for k, v in own.items() if k[:3] != "me." and not (furb.me.sent or isinstance(v, (furb.Call, By)))]  # a past not cut holds them
  read = {getattr(n, "id", getattr(n, "name", 0)) for n in ast.walk(ast.parse("\n".join([python(source(id)) for id in linecache.cache if id[:5] == "reply"][-20:])))}  # dump() raises at a long sum
  lines = [tells(k, own[k]) for k in told if k in read]
  if n := len(told) - len(lines): lines[:0] = [f"# {n} more names are in globals()"]
  head, *parts = (base64.b64encode(f.getvalue()[lo:hi]).decode() for lo, hi in itertools.pairwise(ends))
  return head, {"me.history": (lines, [t for t in furb.transcript if furb.me.sent or not sets_up(t)])} | {k: (tells(k, own[k]) * (k[:3] == "me."), part) for k, part in zip(own, parts)}, MARK  # kits read it

def unpack(state, rows):
  share()
  furb.transcript[:] = rows["me.history"][1]
  _, *own = rows
  all = pickle.Unpickler(io.BytesIO(b"".join(map(base64.b64decode, [state, *(rows[k][1] for k in own)]))))
  _, (magic, crossed) = all.load(), all.load()
  assert magic == importlib.util.MAGIC_NUMBER, "its defs are of another Python"
  for k, v in zip(PLACES[-4:], crossed): vars(furb)[k].update(v)
  less = {"calls": one for one in LOST}
  for k in own:
    LOST.clear()
    (vars(furb.me) if k[:3] == "me." else names)[k.removeprefix("me.")] = all.load()
    if LOST: less[k] = LOST[0]
  if less: furb.tell("furb", f"Your memory is new. What it can't take is lost wherever it stood: {less}", "reply" * ("Task" in str(less)))
  return rows["me.history"][0]

vars(furb).update(pack=pack, unpack=unpack)
