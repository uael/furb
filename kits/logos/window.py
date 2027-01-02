"""logos in the window: the logo of a project or of a service before its name, where the terminal draws images. What the window has there stands else, and until it came."""
@draws("logo")
def logo(below, top):
  if not me.cell or not top: return below()
  tops = sorted({str(s.get("top") or s["folder"]) for s in stands.values() if s["does"] != "ended"}) + sorted({a["of"] for a in getattr(me, "accounts", ())})  # a service of an account has no "/"
  made = (look("logos", "logos", tops, [*me.cell], every=600) or {}).get(top)
  if not made: return below()
  name, data = made[sum(int(me.paper[n:n + 2], 16) for n in (1, 3, 5)) > 384]
  number = int(name, 16) or 1
  try: marks = INSET and ["".join(MARKS[:2])]
  except NameError: marks = []  # furb 0.5.0, which takes none
  if number not in painted: do("act", {"image": [number, 2, 1, data, *marks]})
  painted[number] = me.now
  return seats(2, 1)[0], f"#{number:06x} aside"
