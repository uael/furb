"""The laws of this kit: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B .furb/kits/waste/check.py"""
import pathlib
from kit import prove

def sized(w):
  """What an agent names stands on the list with the size that it has, and for how many replies it was carried"""
  w.go("print('lamp ' * 1000)"), w.go("one = 1")
  w.go("await wasted('lamp lamp', 'a list of lamps', 'grep', 5)")
  got = w.go("print(await bash('cat $FURB_PROJECT/waste.jsonl'))")
  assert '"tokens": 2012' in got and '"used": 5' in got and '"carried": 2' in got, got

def refuses(w):
  """A name that stands nowhere in the past is refused, and nothing is written"""
  got = w.go("await wasted('bash999', 'x', 'y', 5)")
  assert "Nothing in your past" in got, got

def asks(w):
  """The question before a compact brings it, and no start does"""
  assert "await wasted(" not in w.past()
  assert "await wasted(" in w.go("print(kits['waste']['BEFORE']())")

if __name__ == "__main__": prove(str(pathlib.Path(__file__).parent), {sized: ("/ 2.5", "/ 25"), refuses: ("if not its:", "if None:"), asks: ("  return ", "  return '' and ")})
