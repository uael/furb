"""The kernel of a window. It hears the events of one moment in one step, and gives back what the person does and the tree of widgets that he sees. It names no widget."""
import _furb, ast, base64, collections, difflib, functools, gc, importlib.machinery, importlib.util, itertools, json, re, sys, time, traceback, types

class Library:
  """The import of a module that the image does not hold."""
  def find_spec(self, name, path=None, target=None):
    if got := _furb.library(name):
      spec = importlib.util.spec_from_loader(name, self, is_package=got[:1] == b"p")
      spec.loader_state = got[1:].decode()
      return spec
  def create_module(self, spec): pass
  def exec_module(self, module): exec(compile(module.__spec__.loader_state, module.__name__, "exec"), vars(module))

def begin(engine, *_):
  """The files of furb stand in one text, each behind a line with its name. The first one, window.py, holds the doors."""
  global furb
  furb = sys.modules["window"] = types.ModuleType("window")
  files = [one.split("\n", 1) for one in engine.split("\f")[1:]]
  exec(compile(files[0][1], files[0][0], "exec"), vars(furb))
  furb.own_kits.update({name.split("/")[-2]: code for name, code in files if "/" in name})
  furb.load("furb", {name: code for name, code in files[1:] if "/" not in name})

def step(data):
  now, spent, events = json.loads(data)
  if furb.me.drawn == furb.me.now: furb.me.spent = spent  # what its last frame took
  furb.me.now, furb.me.due = now, None
  for event in events: furb.receive(*event)
  said = {"page": furb.draw(), "clock": furb.me.due, "calls": furb.out}
  text = json.dumps(said, default=repr)
  furb.out.clear()
  return text.encode()

def seal():
  """Shut the image: each later import comes from the pinned library, and what stands here never moves."""
  sys.meta_path[:] = [m for m in sys.meta_path if m is not importlib.machinery.PathFinder] + [Library()]
  sys.path_importer_cache.clear()
  gc.collect(); gc.freeze()
