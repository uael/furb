"""stops: what stops other sessions of this project, once for each cause, over the input: whom and since when, and one press to another model for all of them. In a narrow window nothing else tells it."""

def causes():
  """Why no reply of a session comes, with those that it stops. What stops the one in view alone stands in its talk."""
  got = {}
  for s in near():
    if held_back(s): got.setdefault(s.get("why") or "furb failed", []).append(s)
  return {why: those for why, those in got.items() if any(s["id"] != view.id for s in those)}

class Stops(View):
  def stands(self): return bool(causes())
  def draw(self):
    rows, all_ = [], sorted(causes().items(), key=lambda one_: (not cannot(one_[1][0]), -len(one_[1])))
    for why, those in all_[:3]:
      few, seen_ = those[:3 if me.width >= 90 else 1], view.id in [s["id"] for s in those]
      names_ = [piece for n, s in enumerate(few) for piece in ((", ", "dim"), (called(s), "bold", f"goes {s['id']}"))[not n:]] + [(f" and {len(those) - len(few)} more", "bold", "view sessions")] * (len(those) > len(few))
      asks_ = [s["id"] for s in those if s["does"] == "works"]  # what failed in furb itself no other model mends
      rows.append(text(*names_, *[(" cannot go on", "warn"), (f"  since {clock(min(max(s['since'], s['last']) for s in those))}", "dim")] if cannot(those[0]) else [(f" go{'es' * (not those[1:])} on at {clock(those[0]['until'])}", "")], lead=icon("stuck") if cannot(those[0]) else "  ", right=("  another model" + " for all" * (bool(asks_[1:]) and me.width >= 90), "accent", f"mends {' '.join(asks_)}") if asks_ else None, cut=True))
      if not seen_: rows.append(text(*reasons(why), lead="  ", most=2))  # else the talk has it
    return column(*rows, text((f"{many(len(all_) - 3, 'more cause')}", "dim", "view sessions"), lead="  ") if all_[3:] else None)
press("mends", tip="click to choose another model for them. Each goes on with it at once")(lambda ids: show_view("Model", those=ids.split(), title=f"Another model for {many(len(ids.split()), 'session')}"))
