"""ended.py: what he asked for tells its end in the talk, in his words and with what he can try now. The core knows no list of such things: a kit that has one says emit("finished", ..)."""

ends = state("ended", back={})  # by its key the place of each end that he missed and that stands together with others
returned = types.SimpleNamespace(back=False)

def ends_in(t): return [s for s in t.log if isinstance(s, Said) and s.sort == "ended"]
@on("finished")
def finished(t, row, at, on_, title, result="", sign="done"):
  """Something that he asked for ended, or stands open again. Its newest row alone stays, so one thing never says two."""
  had = [s for s in ends_in(t) if s.on == on_]
  if any(s.row >= row for s in had): return
  for s in had: t.log.remove(s)
  t.log.append(Said(t, row, at, "", title, sort="ended", more=result, sign=sign, on=on_, since=0 if t.come else None))  # since: when he began to look at it, as long as it is new to him
@on("focused")
def _(here_): returned.back = returned.back or here_

@draws("room")
def gathers(below):
  """As he comes, what ended since he last looked stands together over all else that is new to him, and stays there."""
  if view.talk.come and (news.opens or returned.back):
    returned.back, new, all_ = False, unseen(), ends_in(view.talk)
    if (those := [s for s in all_ if s in new])[1:] and those[0].key not in ends.back:
      at = min((one_[0] if isinstance(one_, list) else one_).place for one_ in new) - 0.5
      ends.back = dict([*ends.back.items()][-40:]) | {s.key: at for s in those}
      news.line = news.start = those[0].key  # what is new begins with them
    for s in those: s.since = 0
    for s in all_: s.place = ends.back.get(s.key, s.row)
    if all_: me.seq += 1
  return below()

def end_rows(s):
  """One end: his words with the hour, and what he can try now. Its sign is white for the first two seconds that he sees it."""
  if s.since is not None and me.focused:
    s.since = s.since or me.now
    if (left := s.since + 2 - me.now) > 0: again(left)
    else: s.since = None
  sign_ = icon(s.sign) if s.since is None else icon("new")
  return [text((s.text, "dim"), lead=sign_, right=(clock(s.at), "faint"), cut=True, left=2, inset=2, on=s.on), *[text(short(unmarked(s.more), 600), lead="  ", most=2, left=2, inset=2, on=s.on)] * bool(s.more)]
@draws("ended")
def ended(below, s):
  """Where several stand together the first one draws them all: what asks for him, then the large ones, the newest first."""
  those = [x for x in ends_in(s.talk) if x.place == s.place and s.talk.past(x.row)] if s.key in ends.back else [s]
  if s is not those[0]: return None
  if not those[1:]: return column("", *end_rows(s))
  those.sort(key=lambda x: (x.sign not in ("asks", "todo"), len(x.more) <= 100, -x.row))
  open_ = folds.get(f"more {s.key}")
  fit = those if len(those) < 6 or open_ else those[:4]
  rest = [text(("show less" if open_ else f"{len(those) - 4} more", "dim"), (f"  {', '.join(x.text for x in those[len(fit):])}", "faint"), lead="  ", left=2, inset=2, **unfolds(s))] * (len(those) > 5)
  return column("", text(("Ended while you were away", "bold"), (f"  {len(those)}", "dim"), left=2, inset=2), *[node for x in fit for node in end_rows(x)], *rest)
