"""compact in the window: that the agent chooses what stays, and from where on."""
@draws("talk")
def _(below, s):
  if not (row_ := below()) or s.own or s.to != "itself" or not (past_ := re.match(r"Your past has ([\d,]+) tokens and is cut now\.", s.text)): return row_
  return column("", text(*shine("Choosing what to keep"), (f"  of {past_[1]} tokens", "dim"), left=2, inset=2, cut=True))
@draws("compacts")
def _(below, model, holds):
  """As _most() in agent.py."""
  limits = settings.get("limits", {})
  most = limits.get(max((name for name in limits if model.startswith(name)), key=len, default=""), settings.get("limit", 0))
  return min(most, 0.6 * (holds or 1e9)) or below()
@command
def autocompact(tokens: "tokens" = ""):
  """Set when older messages are compacted, such as above 300k tokens."""
  most = tokens.lower().replace("k", "000")
  if not most.isdigit(): return show_view("Config", sought="Compact the context")
  send("set", name="kits.compact.limit", value=int(most), place="person")
  notice(f"The context is compacted above {tokens} tokens" + ", but for the models that have their own limit in /config" * bool(settings.get("limits")))
@completes("tokens")
def _(word):
  now_ = settings.get("limit", 0)
  return [[f"{n}k", "as now" if n * 1000 == now_ else "forgets sooner, each reply costs less" if n * 1000 < now_ else "remembers more, each reply costs more"] for n in (100, 150, 250, 400)]
