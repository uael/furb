"""compact: a row says that the agent chooses what stays of its past, and the bar of the context has a mark where that begins by itself."""
@draws("talk")
def _(below, s):
  if not (row_ := below()) or s.own or s.to != "itself" or not (past_ := re.match(r"Your past has ([\d,]+) tokens and is cut now\.", s.text)): return row_
  return column("", text(*shine("Choosing what stays"), (f"  of {past_[1]} tokens", "dim"), left=2, inset=2, cut=True))
@draws("compacts")
def _(below, model, holds):
  """At how many tokens the past becomes shorter by itself, as _full() in agent.py does it."""
  most = next((most for name, most in settings.get("limits", {}).items() if model.startswith(name)), settings.get("limit", 0))
  return min(most, 0.6 * (holds or 1e9)) or below()
