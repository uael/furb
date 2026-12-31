"""What an agent keeps true runs again after each of its writes, once at a time, and it reads of it when that breaks or holds again, and never else.
In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B .agents/skills/kits/green/check.py"""
import pathlib
import engine
from kit import prove

HOLDS = "test ! -e broke"

def _begun(w):
  """An agent at rest that keeps `test ! -e broke` true."""
  assert "holds, and runs again" in w.go(f"print(await green({HOLDS!r})); say('kept')") + "".join(w.said)
def _told(w): return [text for name, text in w.heap.furb.history if name == "green"]
def _open(w): return [words for id, (kind, *words) in w.open.items() if kind == "bash"]
def _stands(w):
  """From here on each command stays open, as a long one does, until w.end(id, value, error)."""
  w.do_bash = lambda *_: None
def _writes(w, path="a", text="x"):
  """It writes and rests. What a write shows asks it once more."""
  w.go(f"say('done'); await write({path!r}, {text!r})")
  while w.replies(): w.go("pass")
def _ends(w, code, text=""): w.end(next(id for id in w.open if id[:4] == "bash"), ["$ test", text, code])

def breaks(w):
  """It breaks after the agent has rested: the agent is woken once, and told no more until it holds again"""
  _begun(w)
  _stands(w)
  for path, code, told, wakes in (("a", 0, "", 0), ("b", 1, "breaks since your last write: exit 1", 1), ("c", 1, "breaks since", 0), ("d", 0, "holds again", 0)):
    _writes(w, path)
    _ends(w, code)
    assert told in "".join(_told(w)[-1:]) and w.replies() == wakes, f"after {path} it reads {_told(w)}, with {w.open}"
  assert len(_told(w)) == 2, f"it was broken for two writes, and the agent reads {_told(w)}"

def refused(w):
  """What does not hold is not kept, and who lets go what is not kept reads what is"""
  assert "exit 3" in w.go("await green('exit 3')") and not w.heap.furb.me.green, f"what fails at the start is kept: {w.heap.furb.me.green}"
  assert "`nope` is not kept. Nothing is." in w.go("await green('nope', keep=False)")

def once(w):
  """A second write comes while the command runs: the first run is stopped, and one stands"""
  _begun(w)
  _stands(w)
  _writes(w)
  [old] = [id for id in w.open if id[:4] == "bash"]
  _writes(w, "b")
  assert len(_open(w)) == 1 and old not in w.open, f"after two writes there runs {w.open}"

def apart(w):
  """A person who breaks it by a command wakes no model, and the agent reads of it with its next request"""
  _begun(w)
  w.go("/write('broke', 'x')")
  assert "breaks since" in _told(w)[-1] and not w.replies(), f"a person broke it, and the agent reads {_told(w)}, with {w.open}"

def itself(w):
  """What a kit writes for itself runs nothing"""
  _begun(w)
  w.step("set", "load('notes', \"@on('say')\\ndef _saves(*_): return write('notes', 'x')\")")
  _stands(w)
  w.say("Hi")
  w.settle()
  assert (w.folder / "notes").exists() and not _open(w), f"another kit wrote, and there runs {w.open}"

def lasts(w):
  """What is kept outlives a compact and a kit that was off, and is told once each time"""
  _begun(w)
  assert "holds" in w.go("forget()"), "after a compact it reads nothing of what is kept"
  code = (w.kits["green"] / "agent.py").read_text()
  w.step("set", "load('green')")
  _stands(w)
  _writes(w)
  assert not _open(w), "the kit is off, and its command runs"
  w.do_bash, engine.KITS = type(w).do_bash.__get__(w), {}  # else the new memory begins with it
  assert "Kept true" not in w.go("forget()"), "the kit is off, and its agent reads of it after a compact"
  for _ in range(2): w.step("set", w.loads("green", code))
  assert sum("Kept true" in text for _, text in w.heap.furb.transcript) == 1, "the kit is back, and its agent does not read once what is kept"
  _stands(w)
  _writes(w, "b")
  assert _open(w), "a kit that came back runs nothing"

def bounded(w):
  """A new value of the setting holds from the next run on"""
  _begun(w)
  w.step("set", w.loads("green", (w.kits["green"] / "agent.py").read_text(), minutes=1))
  _stands(w)
  _writes(w)
  assert _open(w)[0][2] == 60, f"with one minute it may run {_open(w)[0][2]} s"

if __name__ == "__main__":
  prove(str(pathlib.Path(__file__).resolve().parent), {
    breaks: (" or bool(why) == bool(me.green[command])", ""),
    refused: ("if why := _why(await _runs(command))", "if why := (await _runs(command)) and ''"),
    once: (": old.cancel()", ": pass"),
    apart: ("{why}\", by)", "{why}\", 'reply1')"),
    itself: ("not (by := calls[id].program)", "(by := calls[id].program) is None"),
    lasts: ("async def MINE()", "async def _none()"),
    bounded: ('settings["minutes"]', "10")})
