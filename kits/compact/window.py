"""compact in the window: that the agent chooses what stays, and from where on."""
@draws("talk")
def _(below, s):
  if not (row_ := below()) or s.own or s.to != "itself" or not (past_ := re.match(r"Your past has ([\d,]+) tokens", s.text)): return row_
  return column("", text(*shine("Choosing what to keep"), (f"  of {past_[1]} tokens", "dim"), left=2, inset=2, cut=True))
@draws("compacts")
def _(below, model, holds):
  """As _most() in agent.py."""
  limits = settings.get("limits", {})
  most = limits.get(max((name for name in limits if model.startswith(name)), key=len, default=""), settings.get("limit", 0))
  return min(most, 0.6 * (holds or 1e9)) or below()
@draws("compacts tip")
def _(below, at): return f"auto-compact begins at {size(at)} tokens"
