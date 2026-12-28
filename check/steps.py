"""steps.py: the steps of a play in check/stories.toml, for who plays them and for who asks whether they changed. The python3 of a Mac reads it too."""
import re

def steps_of(text):
  """The head of a play and its steps, each short word spelled out: a play that is only written shorter is the same play, and needs no new trial."""
  spelled = text.strip()
  for short, whole in (r"([\w/]+)\*(\d+)(.*)", lambda m: "\n".join([m[1] + m[3]] * int(m[2]))), ("said (.+)", r"say \1\nsee heard: \1"), ("sent (.+)", r"send \1\nsee heard: \1"), (r"allow (\S+) (.+)", r'do {"do": "allow", "who": "\1", "may": \2}'): spelled = re.sub("(?m)^" + short, whole, spelled)
  head, *rows = [row.strip() for row in spelled.split("\n")]
  return head, [row for row in rows if row and row[0] != "#"]
