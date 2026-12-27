"""compact in the window: that the agent chooses what stays, and from where on."""
@draws("talk")
def _(below, s):
  if not (row_ := below()) or s.own or s.to != "itself" or not (past_ := re.match(r"Your past has ([\d,]+) tokens and is cut now\.", s.text)): return row_
  return column("", text(*shine("Choosing what stays"), (f"  of {past_[1]} tokens", "dim"), left=2, inset=2, cut=True))
@draws("compacts")
def _(below, model, holds):
  """As _most() in agent.py."""
  most = next((most for name, most in settings.get("limits", {}).items() if model.startswith(name)), settings.get("limit", 0))
  return min(most, 0.6 * (holds or 1e9)) or below()
@command
def autocompact(tokens=""):
  """Say from how many tokens on a past shrinks, as 300k."""
  most = tokens.lower().replace("k", "000")
  if not most.isdigit(): return show_view("Config", sought="Shrink")
  send("set", name="kits.compact.limit", value=int(most), place="person")
  notice(f"A past shrinks above {tokens} tokens")
