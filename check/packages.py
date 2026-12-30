"""A tool of this folder starts itself anew by uv when its Python is too old, as that of a Mac, or lacks a package."""
import importlib.util, os, sys

def needs(*names):
  if os.path.isfile(sys.argv[0]) and (sys.version_info < (3, 11) or not all(map(importlib.util.find_spec, names))): os.execvp("uv", " --with=".join(["uv run -q --no-project -p 3.14", *names]).replace("_minifier", "-minifier==3.4.0").split() + ["python", "-B", *sys.argv])

needs()  # so its import comes before tomllib
