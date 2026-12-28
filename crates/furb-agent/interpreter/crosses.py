"""crosses: what brings the names of an agent from one memory into the next, with no line of his run again.

The host runs it in both once a memory asks to begin anew, so it takes only what each kernel since 0.5.0 has."""
import abc, ast, asyncio, base64, copyreg, enum, functools, gc, importlib, inspect, io, itertools, linecache, marshal, pickle, re, sys, types, typing, weakref
import furb
from kernel import literal, names, share, source

MARK = sys._getframe().f_code.co_filename
PLACES = "__builtins__", "names", "verbs", "transcript", "history", "seen", "running", "kits", "more_kits", "texts", "hooks", "asks", "news", "held", "calls"  # the last four cross

def place(at): return furb.kits.get(at) or vars(importlib.import_module(at))

def found(at, path):
  first, *rest = path.split(".")
  return functools.reduce(getattr, rest, place(at)[first])

def stands(x, name=""):
  """Where a def or a class is found by its name, when it is no one of the agent."""
  at = getattr(x, "__module__", None) or "builtins", name or getattr(x, "__qualname__", "")
  try: return at if at[0] != "__main__" and found(*at) is x else None
  except Exception: return None

def coded(data, file, first, text):
  """A code, with its text where a traceback looks for it."""
  if text:
    rows, new, at = linecache.getlines(file), text.splitlines(True), first - 1
    rows += ["pass\n"] * (at - len(rows))  # an empty line ends no def
    source(file, "".join(rows[:at] + new + rows[at + len(new):]))
  return marshal.loads(data)

def function(code, space, name, closure): return types.FunctionType(code, place(space) if isinstance(space, str) else space, name, None, closure)

def cached(f, most, typed): return functools.lru_cache(most, typed)(f)

def matched(how, text, lo, hi, regs): return next(m for f, at in ((how.search, lo), (how.match, lo), (how.fullmatch, lo), (how.match, regs[0][0])) if (m := f(text, at, hi)) and m.regs == regs)

def variable(kind, name, limits=(), more={}): return eval("kind(name, *limits, **more)", names, locals())  # which takes the module that calls it

def ends(one, value, fault):
  if isinstance(fault, asyncio.CancelledError): asyncio.Future.cancel(one)
  else: one.set_exception(fault) if fault else one.set_result(value)
  one.cancelled() or one.exception()  # which reads it, or its end is told as a fault
  return one

def ended(*end): return ends(furb.loop.create_future(), *end)

def again(id, by, at, made, show, *end):
  a = furb.Call(id, made, show)
  a.program, a.at, a.heard = by, at, not by  # who waited in a kit is gone
  return ends(a, *end) if end else a

def over(kind, name):
  async def coroutine(): pass
  one = coroutine() if kind == "coroutine" else (0 for _ in ())
  one.close()
  one.__name__ = name
  return one

def klass(meta, name, bases, space):
  held = [(b, vars(b)["__init_subclass__"]) for b in {b: 0 for base in bases for b in base.__mro__} if "__init_subclass__" in vars(b) and not stands(b)]
  for b, _ in held: type.__delattr__(b, "__init_subclass__")
  try: one = type.__new__(meta, name, bases, space)
  finally:
    for b, f in held: type.__setattr__(b, "__init_subclass__", f)
  if isinstance(one, abc.ABCMeta): abc._abc_init(one)
  return one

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

class Place:
  """One of PLACES, for the new memory to have its own there. It goes through the stream, since an unpickler forgets a memo that is given to it."""
  def __init__(self, name): self.name = name
  def __reduce__(self): return found, ("furb", self.name)

def of_module(x): return (importlib.import_module, (x.__name__,)) if sys.modules.get(x.__name__) is x else (types.ModuleType, (x.__name__,), vars(x))

def of_def(x):
  if at := stands(x): return found, at
  space, state = x.__globals__, {k: getattr(x, k) for k in ("__defaults__", "__kwdefaults__", "__doc__", "__module__", "__qualname__", "__type_params__", "__annotate__")} | {"__dict__": vars(x)}
  if not x.__annotate__ and x.__annotations__: state["__annotations__"] = x.__annotations__
  try: space = at if place(at := space.get("__name__")) is space else space
  except Exception: pass
  return function, (x.__code__, space, x.__name__, x.__closure__), state, None, None, fills

def of_code(x):
  file, first = x.co_filename, x.co_firstlineno
  try: text = "" if file == "furb" or file in furb.kits else "".join(inspect.getblock(linecache.getlines(file)[first - 1:]))
  except Exception: text = ""
  return coded, (marshal.dumps(x), file, first, text)

DICTS = {}  # that of each class of an agent, since a cell can hold it

class Within:
  def __init__(self, x): self.x = x
  def __reduce__(self): return within, (self.x,)

def within(x): return gc.get_referents(vars(x))[0]

def of_cell(x):
  try: return types.CellType, (), {"cell_contents": Within(DICTS[id(x.cell_contents)]) if id(x.cell_contents) in DICTS else x.cell_contents}, None, None, fills
  except ValueError: return types.CellType, ()

def of_class(x):
  if at := stands(x): return found, at
  if k := next((k for k, v in vars(types).items() if v is x), ""): return found, ("types", k)
  own = dict(vars(x))
  if "_abc_impl" in own: own["_abc_impl"] = [sub for one in abc._get_dump(x)[0] if (sub := one())]
  own = {k: v for k, v in own.items() if k not in ("__dict__", "__weakref__", "__slotnames__") and not isinstance(v, types.MemberDescriptorType)}
  space = {k: v if k in ("__slots__", "__orig_bases__", "__module__") else None for k, v in own.items() if k[-6:] != "cell__"} | {"__qualname__": x.__qualname__}  # so they keep their order
  own = {k: v for k, v in own.items() if space.get(k) is None}
  return klass, (type(x), x.__name__, x.__bases__, space), own, None, None, fills

def of_view(x): return getattr(dict, type(x).__name__[5:]), (gc.get_referents(x)[0],)
def of_mark(x): return variable, (type(x), x.__name__, getattr(x, "__constraints__", ()), {k: v for k in ("bound", "covariant", "contravariant", "infer_variance", "default") if (v := getattr(x, f"__{k}__", None))})

HOW = {
  types.ModuleType: of_module, types.FunctionType: of_def, types.CodeType: of_code, types.CellType: of_cell,
  types.CoroutineType: lambda x: (over, ("coroutine", x.__name__)) if not x.cr_frame else 1 / 0, types.GeneratorType: lambda x: (over, ("generator", x.__name__)) if not x.gi_frame else 1 / 0,
  types.MethodType: lambda x: (types.MethodType, (x.__func__, x.__self__)),
  property: lambda x: (property, (x.fget, x.fset, x.fdel, x.__doc__)),
  types.MappingProxyType: lambda x: (types.MappingProxyType, (gc.get_referents(x)[0],)),
  functools._lru_cache_wrapper: lambda x: (cached, (x.__wrapped__, *x.cache_parameters().values())),
  weakref.ref: lambda x: (weakref.ref, (set() if x() is None else x(), x.__callback__)),
  weakref.WeakSet: lambda x: (weakref.WeakSet, (list(x),)),
  re.Match: lambda x: (matched, (x.re, x.string, x.pos, x.endpos, x.regs)),
  itertools.count: lambda x: (itertools.count, at if isinstance(at := ast.literal_eval(repr(x)[5:]), tuple) else (at,)),
} | dict.fromkeys((classmethod, staticmethod), lambda x: (type(x), (x.__func__,))) | dict.fromkeys((weakref.WeakKeyDictionary, weakref.WeakValueDictionary), lambda x: (type(x), (dict(x),))
) | dict.fromkeys(map(type, ({}.keys(), {}.values(), {}.items())), of_view) | dict.fromkeys((typing.TypeVar, typing.ParamSpec, typing.TypeVarTuple), of_mark)

class Pickler(pickle.Pickler):
  def __init__(self, to):
    super().__init__(to, 5)
    self.name, self.lost, self.known, all = "", {}, {}, [object]
    for one in all: all += type.__subclasses__(one)
    DICTS.update({id(within(one)): one for one in all if not stands(one)})
    all = {id(one := Place(k)): (one, vars(furb)[k]) for k in PLACES if k in vars(furb)}
    self.dump([one for one, _ in all.values()])
    self.memo = {id(one): (n, one) for k, (n, was) in self.memo.copy().items() for one in [all.get(k, (0, was))[1]]}

  def gone(self, x):
    self.lost[self.name] = type(x).__name__
    return str, ()

  def named(self, x):
    """Its name in the module of its class, since a mark is told by what it is."""
    at = type(x).__module__
    if at not in self.known:
      try: self.known[at] = {id(v): k for k, v in place(at).items()} if at != "__main__" else {}
      except Exception: self.known[at] = {}
    return self.known[at].get(id(x))

  def reducer_override(self, x):
    if x is found: return NotImplemented  # the one that pickle finds by its name
    try: return of_class(x) if isinstance(x, type) else HOW.get(type(x), self.other)(x)
    except RecursionError: raise
    except Exception: return self.gone(x)

  def other(self, x):
    kind = type(x)
    if isinstance(x, asyncio.Future):
      if not isinstance(x, furb.Call) and not x.done(): return self.gone(x)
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

def plain(v, deep=3): return type(v) in (int, float, complex, bool, str, bytes, type(None)) or deep and type(v) in (list, tuple, set, dict) and len(v) < 60 and all(plain(one, deep - 1) for one in [*v, *(v.values() if type(v) is dict else ())])

def head(k, v):
  """A def or a class with its words, and with all in it that has some."""
  kind = isinstance(v, type)
  rows = [literal(v.__doc__)] * bool(v.__doc__) + [head(name, one) for name, one in vars(v).items() if kind and isinstance(one, (type, types.FunctionType)) and name[0] != "_" and one.__doc__]
  line = f"class {k}" if kind else "async " * inspect.iscoroutinefunction(v) + f"def {k}" + (all if len(all := str(inspect.signature(v))) < 300 else f"({', '.join(inspect.signature(v).parameters)})")
  return "\n".join([line + ":", *(rows or ["..."])]).replace("\n", "\n    ")

def tells(k, v):
  try:
    if isinstance(v, (type, types.FunctionType)) and v.__module__ == "__main__" and v.__qualname__ == k: return head(k, v)
    if plain(v) and len(text := repr(v)) < 300: return f"{k} = {literal(v)}"
    return f"{k}: {type(v).__name__}  # {len(v)} long"
  except Exception: return f"{k}: {type(v).__name__}"

def pack():
  """All names as one graph: its head, and the part of each. They are empty when one cannot cross."""
  own = {k: v for k, v in [*names.items(), *((f"me.{k}", v) for k, v in vars(furb.me).items())] if k[:2] != "__" and k != "_" and not (isinstance(v, furb.Call) and v.done() and k == v.id)}
  p = Pickler(f := io.BytesIO())
  p.dump((importlib.util.MAGIC_NUMBER, [type(all := vars(furb)[k])(all) for k in PLACES[-4:]]))
  ends = [0, f.tell()]
  for p.name, v in own.items():
    try: p.dump(v)
    except Exception as why: p.lost[p.name] = repr(why)
    ends.append(f.tell())
  if p.lost: furb.tell("furb", f"You go on in the memory of before with all that you had, since a new one cannot take these: {', '.join(f'{k} ({why})' for k, why in p.lost.items())}. Once you `del` them, the next cut brings the newest furb")
  told = [k for k, v in own.items() if k[:3] != "me." and not isinstance(v, furb.Call)] if not furb.me.sent else []  # a past that was not cut holds them
  old = told[:-60]
  lines = [f"# {len(old)} older names are bound too: {', '.join(old[-300:])}"] * bool(old) + [tells(k, own[k]) for k in told[-60:]]
  head, *parts = ("" if p.lost else base64.b64encode(f.getvalue()[lo:hi]).decode() for lo, hi in itertools.pairwise(ends))
  return head, {"me.history": (lines, [t for t in furb.transcript if furb.me.sent or t[0] != "first"])} | {k: (tells(k, own[k]) * (k[:3] == "me."), part) for k, part in zip(own, parts)}, MARK  # kits read it

def unpack(state, rows):
  share()
  furb.transcript[:] = rows["me.history"][1]
  _, *own = rows
  if state:
    all = pickle.Unpickler(io.BytesIO(b"".join(map(base64.b64decode, [state, *(rows[k][1] for k in own)]))))
    all.load()
    magic, crossed = all.load()
    assert magic == importlib.util.MAGIC_NUMBER, "its defs are of another Python"
    for k, v in zip(PLACES[-4:], crossed): vars(furb)[k].update(v)
    for k in own: (vars(furb.me) if k[:3] == "me." else names)[k.removeprefix("me.")] = all.load()
  else:  # the jobs of each kit still run, so none begins them again
    furb.me.cut = furb.loop.row
    furb.loop.call_soon(furb.hooks.update, {"begin": furb.hooks.pop("begin", [])})
  return rows["me.history"][0]

vars(furb).update(pack=pack, unpack=unpack)
