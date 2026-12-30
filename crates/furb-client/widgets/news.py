# # What came that he has not seen, and the one press that leads there.

def is_his(each):
  """Whether he did or wrote it himself, a pause too, which bears the name of its program."""
  if isinstance(each, Said) and each.sort in CONTROLS: each = each.talk.acts.get(each.by)
  return (is_a("run", each) or is_a("talk", each)) and each.who == me.who
def speaks(each): return isinstance(each, Said) and each.writes
def born(each): return in_row(each)[0].row
def says_it(each): return is_a("talk", each) and not is_his(each)
def first_new(rows): return next((n for n, each in enumerate(rows) if (each.key != news.past if speaks(each) else not isinstance(each, Act) and born(each) > place.seen and not is_his(each))), len(rows))
new_from = types.SimpleNamespace(rows=None, by=None, at=0)  # where the unseen begins in settled rows: the wheel asks often
def unseen():
  """The rows of the page since he saw its end. His own words are not new, and what runs only once it speaks."""
  if not place.seen: return []
  rows, last = settled()[0], last_rows()
  if new_from.rows is not rows or new_from.by != (place.seen, news.past): new_from.rows, new_from.by, new_from.at = rows, (place.seen, news.past), first_new(rows)
  return [*rows[new_from.at:], *last] if new_from.at < len(rows) else last[first_new(last):]
def lacks():
  return bool(place.seen and view.talk.first > place.seen + 1 and not view.talk.whole and not hides())
def reaches(most=1 << 60, then=lambda: None):
  """Ask for what he has not seen, page by page, until its first row or so many are here. Whether more comes."""
  if not me.linked or not lacks() or view.talk.last - view.talk.first > most: then(); return False
  older(then=lambda: reaches(most, then)); return True
def under():
  at, tall, _ = heights()
  return place.skip + tall[-2 - at[place.key]] if place.key in at else 0
def starts(those): return key_of(next(filter(says_it, those), those[0])) if those else ""  # what is new begins with its first words: he missed no work that ended above them
def ahead():
  """What he has not seen, if it begins 1 below what he sees or -1 above, its rows without the air on top, and how many nothing measured."""
  those, below_, (_, tall, unknown) = unseen(), under(), heights()
  new_ = len(unknown) - bisect.bisect_left(unknown, len(tall) - 1 - len(those))  # these count with the next frame
  high = tall[len(those)] - 4 * new_
  been = not those or starts(those) == news.past or starts(those) == place.met and (high > below_ or me.laid.get(place.met, 0) <= place.high)  # what grew below while he reads further up is new again
  return those, 0 if been or not high else 1 if high <= below_ else -1 if high > below_ + me.room + 3 else 0, high - len(those) + new_, new_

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
  those, way_, *_ = ahead()
  if way_: return
  if starts(those) in me.laid: place.update(met=starts(those), high=me.laid[starts(those)])
  if not place.key: sees([each for each in those or page() if key_of(each) in me.laid])
def to_new():
  """To what he has not seen, and from there to its end."""
  those, way_, *_ = ahead()
  if way_ and lacks() and me.linked: return reaches(then=to_new)
  if way_: news.first = news.line = key_of(those[0])
  else: to_end()
def leads_to(): return "to what is new" if ahead()[1] else "to the end"
key("ctrl+end")(to_new)
press("new", tip=lambda _: f"click to go {leads_to()}")(lambda _: to_new())

def new_ones():
  if (those := unseen()) and news.start != key_of(those[0]):
    news.start = key_of(those[0])
    if starts(those) != news.past and (news.opens or (not looks() or place.key) and starts(those) != place.met): news.line = news.start
  return those
def first_row(keys):
  """The row with which the page begins: where he goes, and of words taller than the screen the first."""
  looked()
  those = new_ones()
  if news.first in keys: return news.first
  if place.key or not those: return ""
  if news.opens: return "" if lacks() else news.start  # too much came to begin where it begins
  return next((key_of(each) for each in those if says_it(each) and each.key != news.past and (speaks(each) or me.laid.get(key_of(each), 1 << 30) > me.room)), "")
def lined(key_): return 2 * (key_ == news.line)  # the rows that this line takes
def with_line(key_, node): return column("", text(("new ", "accent"), rest=("─", "line"), **INSET), node) if key_ == news.line else node
@on("view")
def _(_): sight.place, sight.up = None, False; news.__dict__.update(NEWS)
@on("laid")
def _(*_):
  if sight.above and not asked_above(): me.drawn = -1.0
  if not news.live: return  # a page of its own stands there
  sight.hold, sight.to, sight.place = "", False, (place.key, place.skip)
  settles(); news.first, news.live = "", False
  if view.talk.come and page(): news.opens = False
  looked()

@still
def people_said(): return [(n, each) for n, each in enumerate(page()) if is_a("talk", each) and each.who[:1] == "@"]
def asked_above():
  """What a person asked, once it stands above the screen and no other message of his is on it. All of the row is one press."""
  at_, tall, unknown = heights()
  foot = tall[-2 - (at := at_.get(place.key, len(at_) - 1))] + place.skip  # so many rows stand below the screen
  first_, said = next((each for each in reversed(people_said()) if tall[-1 - each[0]] > foot), (0, None))
  sight.above = said if said and (said is sight.above and bisect.bisect(unknown, first_) < bisect.bisect(unknown, at) or tall[-2 - first_] >= foot + me.room) else None
  if not sight.above: return ""
  words_, things = parted_in(said.text)
  return plate(text(*[p[:2] for p in dressed(text((short(unmarked(words_)), "dim")), things, "")[2]], right=("  " + clock(said.at), "faint"), cut=True), "fill", soft=False, **edged("you" if is_his(said) else "dim"), on=f"asked_above {said.key}")
press("asked_above", tip="click to go to this message")(lambda key_: leaps(key_))
def asked_below():
  said = page() and is_a("talk", it := page()[-1]) and not is_his(it) and re.search(r"[^\n]*\?(?=[*_`]*\s*$)", it.text[-600:])
  return re.sub(r"\*\*|`|^\s*[-*>] +", "", re.split(r"(?<=[.!:]) +", said[0])[-1]) if said else ""
press("asked_below", tip="click to go to the end")(lambda _: to_end())

@draws("new")
def new_rows(below):
  """In the free row over the input: how much came that he has not seen, where, and what is asked at its end."""
  those, way_, many_, new_ = ahead()
  word_, n = "new line" if way_ else "more line", many_ if way_ else (under() - bisect.bisect(heights()[1], under()) + 1) * bool(those)  # each row below has a line of air
  sure_ = new_ < 3  # else the next frames measure the rest
  asked_ = asked_below() if n else ""
  if n: return row(middle(), text((f" {'↑' if way_ < 0 else '↓'} {'over ' * (sure_ and way_ < 0 and lacks())}{many(n, word_) if sure_ else word_ + 's'} ", "accent tab"), *[(f" {short(asked_, max(12, me.width - 32))} ", "tab", "asked_below")] * bool(asked_), on="new"), middle())
