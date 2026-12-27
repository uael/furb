# What came that he has not seen: where it begins, how much of it there is, and the one press that to_new there.

news = types.SimpleNamespace(first="", past="", line="", start="", opens=True, live=False)  # first: the row that comes to the top next. past: the words to whose end he went himself. line: the row that has the line over it. opens: the page of a session comes back to him

def is_his(one_):
  """Whether he did or wrote it himself, as a pause too, which bears the name of the program that he ran for it."""
  if isinstance(one_, Said) and one_.sort in CONTROLS: one_ = one_.talk.acts.get(one_.by)
  return isinstance(one_, (Act, Said)) and one_.who == me.who and (one_.kind == "run" if isinstance(one_, Act) else one_.sort == "talk")
def speaks(one_): return isinstance(one_, Said) and one_.writes
def born(one_): return (one_[0] if isinstance(one_, list) else one_).row
def says_it(one_): return isinstance(one_, Said) and one_.sort == "talk" and not is_his(one_)
def is_new(one_): return one_.key != news.past if speaks(one_) else not isinstance(one_, Act) and born(one_) > place.seen and not is_his(one_)
def first_new(rows): return next((n for n, one_ in enumerate(rows) if is_new(one_)), len(rows))
new_from = types.SimpleNamespace(rows=None, by=None, at=0)  # where in the rows that have settled that begins which he has not seen: a turn of the wheel asks six times, and a long session has thousands
def unseen():
  """The rows of the page from the first one that came since he saw its end. What he wrote himself is not new, and what runs only once it speaks: the foot tells of it."""
  if not place.seen: return []
  rows, last = settled()[0], last_rows()
  if new_from.rows is not rows or new_from.by != (place.seen, news.past): new_from.rows, new_from.by, new_from.at = rows, (place.seen, news.past), first_new(rows)
  return [*rows[new_from.at:], *last] if new_from.at < len(rows) else last[first_new(last):]
def lacks():
  """Whether some that he has not seen stand before the rows that are here."""
  return bool(place.seen and view.talk.first > place.seen + 1 and not view.talk.whole and not hides())
def reaches(most=1 << 60, then=lambda: None):
  """Ask for what he has not seen, page by page, until its first row is here or so many are. Whether more has to come."""
  if not me.linked or not lacks() or view.talk.last - view.talk.first > most: then(); return False
  older(then=lambda: reaches(most, then)); return True
def under():
  """How many rows stand below the screen."""
  keys = page_keys()
  return place.skip + sum(me.laid.get(k, 4) for k in keys[keys.index(place.key) + 1:]) if place.key in keys else 0
def hidden_lines():
  """How many of them say something: a row that is whole below the screen has a line of air."""
  keys, left_ = page_keys(), place.skip
  at = keys.index(place.key) if place.key in keys else len(keys)
  n = sum(me.laid.get(k, 4) - 1 for k in keys[at + 1:])
  for k in keys[at::-1] if place.key in keys else ():
    if left_ <= 0: break
    n, left_ = n + (left_ if left_ < (high_ := me.laid.get(k, 4)) else high_ - 1), left_ - high_
  return n
def starts(those): return key_of(next(filter(says_it, those), those[0])) if those else ""  # what is new begins with its first words: work that ended above them since is none that he missed
def ahead():
  """What he has not seen, how many rows of it there are with no air between them, and whether it begins where he has not been: 1 below what he sees, -1 above it. It begins with up to three rows of air."""
  those = unseen()
  tall_, below_ = [n for one_ in those if (n := me.laid.get(key_of(one_)))], under()  # what no frame has measured yet counts with the next one
  been = not those or starts(those) == news.past or starts(those) == place.met and (sum(tall_) > below_ or me.laid.get(place.met, 0) <= place.high)  # what grew below while he reads further up is new again
  return those, sum(tall_) - len(tall_), 0 if been or not tall_ else 1 if sum(tall_) <= below_ else -1 if sum(tall_) > below_ + me.room + 3 else 0

def to_end():
  """To the newest row, which he follows from here on."""
  place.key, place.skip = "", 0
  news.past = next((key_of(one_) for one_ in reversed(page()) if says_it(one_)), "")
  sees(page())
  place.seen = place.seen or 1  # of a session that has no row yet he saw all, and what comes next is new
def sees(those):
  """He saw these rows. The daemon keeps it with what comes next, and at once when somebody spoke."""
  if (top := max(map(born, those), default=0)) <= place.seen: return
  if not place.seen or any(says_it(one_) for one_ in unseen() if born(one_) <= top): place.seen = top
  else: place.update(seen=top)
def looked():
  """What the last frame showed him, he saw: where what is new began, and all of it once he is at the end."""
  if not me.focused or news.opens: return
  those, _, way_ = ahead()
  if way_: return
  if starts(those) in me.laid: place.update(met=starts(those), high=me.laid[starts(those)])
  if not place.key: sees([one_ for one_ in those or page() if key_of(one_) in me.laid])
def to_new():
  """To where that begins which he has not seen, and from there to its end."""
  those, _, way_ = ahead()
  if way_ and lacks() and me.linked: return reaches(then=to_new)
  if way_: news.first = news.line = key_of(those[0])
  else: to_end()
def leads_to(): return "to what is new" if ahead()[2] else "to the end"
key("ctrl+end")(to_new)
press("new", tip=lambda _: f"click to go {leads_to()}")(lambda _: to_new())

def first_row(rows):
  """The row with which the page begins: that to which he goes, and of words that are taller than the screen the first, so he reads them from their beginning."""
  looked()
  if (those := unseen()) and news.start != key_of(those[0]):
    news.start = key_of(those[0])
    if starts(those) != news.past and (news.opens or (not me.focused or place.key) and starts(those) != place.met): news.line = news.start
  if news.first and news.first in map(key_of, rows): return news.first
  if place.key or not those: return ""
  if news.opens: return "" if lacks() else news.start  # too much came to begin where it begins
  return next((key_of(one_) for one_ in those if says_it(one_) and one_.key != news.past and (speaks(one_) or me.laid.get(key_of(one_), 1 << 30) > me.room)), "")
def lined(key_): return 2 * (key_ == news.line)  # the rows that this line takes
def with_line(key_, node): return column("", text(("new ", "accent"), rest=("─", "line"), left=2), node) if key_ == news.line else node
@on("view")
def _(_): sight.place = None; news.__dict__.update(first="", past="", line="", start="", opens=True)
@on("laid")
def _(*_):
  if not news.live: return
  news.first, news.live = "", False
  if view.talk.come and page(): news.opens = False
  looked()

@draws("new")
def new_rows(below):
  """In the free row over the input: how much came that he has not seen, and where."""
  those, many_, way_ = ahead()
  word_, n = "new line" if way_ else "more line", many_ if way_ else hidden_lines() * bool(those)
  sure_ = sum(key_of(one_) not in me.laid for one_ in those) < 3  # else the next frames measure the rest
  if n: return row(middle(), text((f" {'↑' if way_ < 0 else '↓'} {'over ' * (sure_ and way_ < 0 and lacks())}{many(n, word_) if sure_ else word_ + 's'} ", "accent tab"), on="new"), middle())
