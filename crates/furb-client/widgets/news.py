# What came that he has not seen: where it begins, how much of it there is, and the one press that leads there.

def is_his(each):
  """Whether he did or wrote it himself, a pause too, which bears the name of its program."""
  if isinstance(each, Said) and each.sort in CONTROLS: each = each.talk.acts.get(each.by)
  return (is_a("run", each) or is_a("talk", each)) and each.who == me.who
def speaks(each): return isinstance(each, Said) and each.writes
def born(each): return in_row(each)[0].row
def says_it(each): return is_a("talk", each) and not is_his(each)
def first_new(rows): return next((n for n, each in enumerate(rows) if (each.key != news.past if speaks(each) else not isinstance(each, Act) and born(each) > place.seen and not is_his(each))), len(rows))
new_from = types.SimpleNamespace(rows=None, by=None, at=0)  # where in the settled rows that begins which he has not seen, since a turn of the wheel asks six times
def unseen():
  """The rows of the page since he saw its end. His own words are not new, and what runs only once it speaks."""
  if not place.seen: return []
  rows, last = settled()[0], last_rows()
  if new_from.rows is not rows or new_from.by != (place.seen, news.past): new_from.rows, new_from.by, new_from.at = rows, (place.seen, news.past), first_new(rows)
  return [*rows[new_from.at:], *last] if new_from.at < len(rows) else last[first_new(last):]
news.unseen = unseen
def lacks():
  return bool(place.seen and view.talk.first > place.seen + 1 and not view.talk.whole and not hides())
def reaches(most=1 << 60, then=lambda: None):
  """Ask for what he has not seen, page by page, until its first row or so many are here. Whether more comes."""
  if not me.linked or not lacks() or view.talk.last - view.talk.first > most: then(); return False
  older(then=lambda: reaches(most, then)); return True
def under():
  keys = page_keys()
  return place.skip + sum(me.laid.get(k, 4) for k in keys[keys.index(place.key) + 1:]) if place.key in keys else 0
def hidden_lines():
  """How many of them say something: a row that is whole below the screen has a line of air."""
  keys, left_ = page_keys(), place.skip
  at = nth(keys, place.key, len(keys))
  n = sum(me.laid.get(k, 4) - 1 for k in keys[at + 1:])
  for k in keys[at::-1] if place.key in keys else ():
    if left_ <= 0: break
    n, left_ = n + (left_ if left_ < (high_ := me.laid.get(k, 4)) else high_ - 1), left_ - high_
  return n
def starts(those): return key_of(next(filter(says_it, those), those[0])) if those else ""  # what is new begins with its first words: work that ended above them since is none that he missed
def ahead():
  """What he has not seen, its rows without the air at its begin, and whether it begins 1 below what he sees or -1 above it."""
  those = unseen()
  tall_, below_ = [n for each in those if (n := me.laid.get(key_of(each)))], under()  # what no frame measured yet counts with the next
  been = not those or starts(those) == news.past or starts(those) == place.met and (sum(tall_) > below_ or me.laid.get(place.met, 0) <= place.high)  # what grew below while he reads further up is new again
  return those, sum(tall_) - len(tall_), 0 if been or not tall_ else 1 if sum(tall_) <= below_ else -1 if sum(tall_) > below_ + me.room + 3 else 0

def to_end():
  place.key, place.skip, sight.up = "", 0, False
  news.past, news.opens = next((key_of(each) for each in reversed(page()) if says_it(each)), ""), False
  sees(page())
  place.seen = place.seen or 1  # of a session that has no row yet he saw all, and what comes next is new
def sees(those):
  """He saw these rows. The daemon keeps it with what comes next, and at once when somebody spoke."""
  if (top := max(map(born, those), default=0)) <= place.seen: return
  if not place.seen or any(says_it(each) for each in unseen() if born(each) <= top): place.seen = top
  else: place.update(seen=top)
def looked():
  """What the last frame showed him, he saw."""
  if not looks() or news.opens: return
  those, _, way_ = ahead()
  if way_: return
  if starts(those) in me.laid: place.update(met=starts(those), high=me.laid[starts(those)])
  if not place.key: sees([each for each in those or page() if key_of(each) in me.laid])
def to_new():
  """To where that begins which he has not seen, and from there to its end."""
  those, _, way_ = ahead()
  if way_ and lacks() and me.linked: return reaches(then=to_new)
  if way_: news.first = news.line = key_of(those[0])
  else: to_end()
def leads_to(): return "to what is new" if ahead()[2] else "to the end"
key("ctrl+end")(to_new)
press("new", tip=lambda _: f"click to go {leads_to()}")(lambda _: to_new())

def new_ones():
  if (those := unseen()) and news.start != key_of(those[0]):
    news.start = key_of(those[0])
    if starts(those) != news.past and (news.opens or (not looks() or place.key) and starts(those) != place.met): news.line = news.start
  return those
def first_row(rows):
  """The row with which the page begins: where he goes, and of words taller than the screen the first."""
  looked()
  those = new_ones()
  if news.first and news.first in map(key_of, rows): return news.first
  if place.key or not those: return ""
  if news.opens: return "" if lacks() else news.start  # too much came to begin where it begins
  return next((key_of(each) for each in those if says_it(each) and each.key != news.past and (speaks(each) or me.laid.get(key_of(each), 1 << 30) > me.room)), "")
def lined(key_): return 2 * (key_ == news.line)  # the rows that this line takes
def with_line(key_, node): return column("", text(("new ", "accent"), rest=("─", "line"), left=2), node) if key_ == news.line else node
@on("view")
def _(_): sight.place = None; news.__dict__.update(NEWS)
@on("laid")
def _(*_):
  if not news.live: return  # a page of its own stands there
  sight.hold, sight.to, sight.place = "", False, (place.key, place.skip)
  settles(); news.first, news.live = "", False
  if view.talk.come and page(): news.opens = False
  looked()

@still
def people_said(): return [(n, each) for n, each in enumerate(settled()[0]) if is_a("talk", each) and each.who[:1] == "@"]
topped = types.SimpleNamespace(said=None)
def asked_above():
  """What a person asked, in one row, once it stands above the screen and no other message of a person is on it. A part that no frame measured changes nothing."""
  at = nth(keys := page_keys(), place.key, len(keys) - 1)
  first_, said = next((each for each in reversed(people_said()) if each[0] <= at), (0, None))
  those = keys[at:first_:-1]
  topped.said = said if said and (said is topped.said and not {*those} <= me.laid.keys() or any(tall_ >= place.skip + me.room for tall_ in itertools.accumulate(me.laid.get(k, 4) for k in those))) else None
  return plate(text((short(unmarked(said.text)), "dim"), right=("  " + clock(said.at), "faint"), cut=True), "fill", soft=False, edge="bar", style="you" if is_his(said) else "dim", on=f"asked_above {said.key}") if topped.said else ""
press("asked_above", tip="click to go to this message")(lambda key_: leaps(key_))
def asked_below():
  """The question with which the page ends."""
  said = is_a("talk", it := page()[-1]) and not is_his(it) and re.search(r"[^\n]*\?(?=[*_`]*\s*$)", it.text[-600:])
  return re.sub(r"\*\*|`|^\s*[-*>] +", "", re.split(r"(?<=[.!:]) +", said[0])[-1]) if said else ""
press("asked_below", tip="click to go to the end")(lambda _: to_end())

@draws("new")
def new_rows(below):
  """In the free row over the input: how much came that he has not seen, where, and what is asked at its end."""
  those, many_, way_ = ahead()
  word_, n = "new line" if way_ else "more line", many_ if way_ else hidden_lines() * bool(those)
  sure_ = sum(key_of(each) not in me.laid for each in those) < 3  # else the next frames measure the rest
  asked_ = asked_below() if n else ""
  if n: return row(middle(), text((f" {'↑' if way_ < 0 else '↓'} {'over ' * (sure_ and way_ < 0 and lacks())}{many(n, word_) if sure_ else word_ + 's'} ", "accent tab"), *[(f" {short(asked_, max(12, me.width - 32))} ", "tab", "asked_below")] * bool(asked_), on="new"), middle())
