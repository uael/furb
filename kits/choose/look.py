"""look.py of choose: the text that a question links to."""
import os

def text(path, folder):
  path = os.path.join(folder, os.path.expanduser(path))
  if not os.path.isfile(path): return "", f"There is no file {path}"
  if (size := os.path.getsize(path)) > 400000: return "", f"{path} has {size / 1e6:.1f} MB, too much to show here"
  with open(path, encoding="utf-8", errors="replace") as file: return file.read(), ""
