"""steps.py: the steps of a play in check/stories.toml, for who plays them and for who asks whether they changed. The python3 of a Mac reads it too."""
import re

def steps_of(text):
  """The head of a play and its steps. `said X` is `say X` and `see heard: X`, and `sent X` the same behind `send`."""
  spelled = re.sub(r"(?m)^(said|sent) (.+)", lambda m: f"{'say' if m[1] == 'said' else 'send'} {m[2]}\nsee heard: {m[2]}", text.strip())
  head, *rows = [row.strip() for row in spelled.split("\n")]
  return head, [row for row in rows if row and row[0] != "#"]
