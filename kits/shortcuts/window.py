"""shortcuts in the window. What waits for the end of the work stands in the note queue.<session> of this person, and look.py gives it out."""
import unicodedata
draft, place, past = state("draft"), state("place"), state("past")
aim = types.SimpleNamespace(key="", left=0, at=None)  # the message at the top, how many frames still put it there, and where the page stood then
picks = state("quotes", ticks=[])

# After the work.

def waits(): return me.notes.get(f"queue.{view.id}") or []
def keeps(those): note(f"queue.{view.id}", those or None)
def works(): return view.talk.state.get("does", "rests") not in ("rests", "ended")
def asked(): return any(q.talk.id == view.id for q in questions())
def rested():
  """It ended meanwhile, and the agent asked too early for what waits."""
  if not works(): send("look", kit=__name__, name="next", words=[])

def bang(said):
  """The command behind a !, or None for words. A message that begins with an image is no command."""
  if said[:1] == "!" and me.may == "command" and not re.match(r"!\[[^\]\n]*\]\(", said): return said[1:].strip()
def program(said):
  """What the session runs for such a line, and nothing for words. Nothing too for a command of the window and one that lacks a word: enter does the first and says what the second needs."""
  if line := bang(said): return f"sh({line!r})"
  c = next((c for c in commands() if said[:1] == "/" and c["name"] == said[1:].split(" ")[0] and ("command", c["name"]) not in doors), None)
  code_, needs = as_call(c, said.partition(" ")[2]) if c else ("", [])
  return "" if needs else code_

def entered(said):
  """A command of the window, or one that lacks a word. A path that begins with / is words."""
  return said[:1] == "/" and not program(said) and said[1:].split(" ")[0] in [c["name"] for c in commands()]

@key("alt+enter")
def leaves():
  """Leave what you write for the end of the work, a command too"""
  if not works(): return False  # the input breaks the line
  said = show("left").strip()
  if entered(said): return strikes("enter")
  if re.match(r"(@[\w-]+ +){2}", said): return notice("what is for two sessions cannot wait. enter sends it now", "warn")
  note(f"queue.{view.id}", [*waits(), [int(me.now * 1000), said, *filter(None, [program(said)])]])
  sent[next(reversed(sent))].then = lambda *_: rested()
  past.said = [*(one for one in past.said or [] if one != said), said]
  emit("edited", "")
@on("strikes")
def _(name, said):
  if keys.on or draft.python: return
  if name == "alt+enter" and works() and draft.text.strip(): leaves(); return True
  if name == "up" and not draft.text and not draft.back and not asked() and waits(): does(f"edit {waits()[-1][0]}"); return True

@press("queue", tip=lambda rest: {"edit": "click to have it in your input again", "now": "click to send it now", "drop": "click to drop it. Up finds its words again"}[rest.split(" ")[0]])
def does(rest):
  what, id = rest.split(" ")
  said = next((said for at, said, *_ in waits() if str(at) == id), None)
  if said is None: return
  if what == "edit" and draft.text: return notice("send or save first what you write", "warn")
  keeps([one for one in waits() if str(one[0]) != id])
  if what == "edit": emit("edited", said)
  if what == "now": emit("says", said) or (order(said) if said[:1] == "/" else send("say", text=said))

@draws("input")
def queued(below):
  """The rows over the input, the newest at the end."""
  those, since = waits(), view.talk.state.get("since") or me.now
  if not those: return below()
  named = lambda said: short(unmarked(re.sub(r'(?s)<pasted lines="(\d+)">.*?</pasted>', r"\1 pasted lines", said)))
  ways = lambda id: [("   ", ""), ("edit", "faint", f"queue edit {id}"), ("   ", ""), ("send now", "faint", f"queue now {id}"), ("  ", ""), (*icon(" drop"), f"queue drop {id}")]
  rows = [text(named(said), lead=("queued  ", "dim"), right=ways(id), cut=True, left=2, inset=2, on=f"queue edit {id}") for id, said, *_ in those[-3:]]
  if those[3:]: rows.insert(0, text((f"{len(those) - 3} more before", "faint"), left=2))
  if not works() and me.now - since > 3: rows.append(text((f"{'They wait' if those[1:] else 'It waits'} for your next message, since the work was stopped", "faint"), cut=True, left=2, inset=2))
  elif not works(): again(3.1 - me.now + since)
  return column(*rows, "", below())
@draws("hints")
def _(below):
  made = below()
  if not (said := draft.text.strip()) or not works() or entered(said): return made
  at = next((n for n, one in enumerate(made, 1) if one[0] == "enter"), len(made))
  return [*made[:at], ("alt+enter", "after the work"), *made[at:]]

# From message to message.

def tall(name): return me.laid.get(name, 4)
def leads():
  """Put the message on the first row. How tall a thing is that was never drawn is a guess, so it is put there again once that is known."""
  names, full = page_keys(), 0
  if aim.key not in names: return
  for name in names[names.index(aim.key):]:
    full += tall(name)
    if full >= me.room: place.key, place.skip = name, full - me.room; return
  place.key, place.skip = "", 0
def first():
  """The place of the first thing on the screen, a half more when its head is above it."""
  names = page_keys()
  if aim.key in names and aim.at == [place.key, place.skip, view.talk.last]: return names.index(aim.key)
  at = names.index(place.key) if place.key in names else len(names) - 1
  full = tall(names[at]) - (place.skip if place.key else 0)
  while at and full < me.room: at -= 1; full += tall(names[at])
  return at + 0.5 * (full > me.room)
@draws("room")
def _(below):
  if aim.left: aim.left -= 1; leads(); again(0.05)
  made = below()
  if aim.left: aim.at = [place.key, place.skip, view.talk.last]
  return made
def steps(by):
  if not page(): return
  those, at = [n for n, one in enumerate(page()) if isinstance(one, Said) and one.sort == "talk" and one.who[:1] == "@"], first()
  to = next((n for n in those[::by] if (n - at) * by > 0), None)
  if to is not None: aim.key, aim.left = page_keys()[to], 4; leads()
  elif by > 0: aim.key, place.key, place.skip = "", "", 0
  elif view.talk.whole: notice("nobody wrote anything before this", stay=3)
  else: older(then=lambda: steps(by))
@key("alt+pageup")
def _():
  """To the message before this one"""
  steps(-1)
@key("alt+pagedown")
def _():
  """To the next message"""
  steps(1)

# The last output, a command, an emoji.

@key("ctrl+l")
def opens():
  """Open all that the last command wrote, and fold it again"""
  if questions() or any(v.name == "Later" and v.stands() for v in views()): return False  # the same key puts a question off and takes it up
  b = max((b for b in view.talk.acts.values() if b.kind == "bash" and b.by in view.talk.acts), key=lambda b: b.row, default=None)
  if not b: return notice("no command ran here yet", stay=3)
  one, at = next(((one, key_of(one)) for one in page() if any(a.key == b.by for a in (one if isinstance(one, list) else [one]))), (None, ""))
  those = [f"more {b.by}", f"{b.by}|", f"{b.by}|{b.line}", f"{b.by}|{b.name}", *[f"run {at}"] * (isinstance(one, list) and len(one) > 1)]
  open_ = not all(map(folds.get, those))
  for name in those: folds[name] = open_
  aim.key, aim.left = at, 4 * bool(open_ and at)  # its head comes to the top, from where he reads on
  me.dirty = True

@on("says")
def _(said):
  if (line := bang(said)) is None: return
  if line: run("sh({line})", says=said, line=line)
  return True
@draws("command")
def _(below, a):
  """It stands in the talk as he wrote it, with its breaks."""
  def put(x):
    if isinstance(x, list) and x[:1] == ["t"] and x[2] and x[2][0][0] == a.did: x[2] = [["!", "bold accent"], [ast.literal_eval(a.code[2:]), "bold"]]; return True
    return isinstance(x, list) and any(map(put, x))
  made = below()
  if a.did[:1] == "!" and a.code[:3] == "sh(": put(made)
  return made

SHORT = {"+1": "thumbs up sign", "-1": "thumbs down sign", "tada": "party popper", "heart": "heavy black heart", "smile": "smiling face with open mouth and smiling eyes", "joy": "face with tears of joy", "sob": "loudly crying face",
  "pray": "person with folded hands", "check": "white heavy check mark", "x": "cross mark", "lol": "rolling on the floor laughing", "idea": "electric light bulb", "clap": "clapping hands sign", "wave": "waving hand sign", "ok": "ok hand sign"}
@functools.lru_cache(1)
def emojis():
  """Each emoji by its name. One that is not wide by itself takes the sign that asks for a picture."""
  signs = filter(unicodedata.extended_pictographic, map(chr, range(0x20000)))
  return {name.lower(): sign + "\ufe0f" * (unicodedata.east_asian_width(sign) != "W") for sign in signs if (name := unicodedata.name(sign, ""))}
@functools.lru_cache(50)
def fitting(low):
  """Those whose name begins so, then those with such a word."""
  names = [SHORT[one] for one in SHORT if one.startswith(low)] + sorted((name for name in emojis() if re.search(rf"\b{re.escape(low.replace('_', ' '))}", name)), key=lambda name: (not name.startswith(low), len(name)))
  return [(emojis()[name], name) for name in dict.fromkeys(names) if name in emojis()][:8]

class Emoji(View):
  at, shut = 0, ""
  def word(self):
    """What he is writing behind a colon. A dismissed one stays so while it stands there."""
    if draft.python or keys.on or not (m := re.search(r"(?:^|(?<=\s)):([\w+-]{2,})$", draft.text[:draft.caret])): self.shut = ""; return ""
    return "" if (low := m[1].lower()) == self.shut else low
  def stands(self): return bool(self.word() and fitting(self.word()))
  def draw(self): return plate(column(*[text((f"{sign}  ", ""), (name, "bold" if n == self.at else "dim"), lead="  ", fill="mark" if n == self.at else "", cut=True, on=f"emoji {n}") for n, (sign, name) in enumerate(fitting(self.word()))]), "float", soft=False, edge="level")
  def takes(self, n):
    lo, sign = draft.text[:draft.caret].rindex(":"), fitting(self.word())[n][0] + " "
    draft.text, draft.caret, self.at = draft.text[:lo] + sign + draft.text[draft.caret:], lo + len(sign), 0
@press("emoji", tip="click to take this one")
def _(n): one("Emoji").takes(int(n))
@on("strikes")
def _(name, said):
  v = one("Emoji")
  if not v.stands(): v.at = 0; return
  if name in ("tab", "enter"): v.takes(v.at)
  elif name in ("up", "down"): v.at = (v.at + (1 if name == "down" else -1)) % len(fitting(v.word()))
  elif name == "esc": v.shut = v.word()
  else: v.at = 0; return
  return True

# Points of an answer.

@functools.lru_cache(50)
def points(said):
  """Each entry of a list and each paragraph, as it was written. Code, tables and headings are none."""
  made, code_, open_ = [], False, False
  for row_ in said.split("\n"):
    if row_.lstrip()[:3] in ("```", "~~~"): code_, open_ = not code_, False; continue
    if code_ or not row_.strip() or re.match(r"\s*(#{1,6} |\||---)", row_): open_ = False; continue
    entry = re.match(r"\s*(?:[-*+]|\d+[.)])\s+(?:\[[ x]\] )?(.+)", row_)
    if entry or not open_: made.append(entry[1] if entry else row_.strip().removeprefix("> ")); open_ = True
    else: made[-1] += " " + row_.strip()
  return made
def answers(): return [s for s in reversed(view.talk.log) if isinstance(s, Said) and s.sort == "talk" and s.who[:1] != "@" and s.to in ("", "@people", me.who) and view.talk.past(s.row) and points(s.text)][:20]

class Quotes(Sheet):
  title, empty = "Quote", "No answer has a point to quote yet"
  def rows(self):
    made = []
    for s in answers():
      made.append(item("", [(s.who, "bold"), (f"  {clock(s.at)}", "faint")]))
      made += [item(f"{s.row}.{n}", [icon("ticked" if f"{s.row}.{n}" in picks.ticks else "unticked"), (unmarked(said), "")], "", [("enter", "quote", self.puts), (" ", "", self.ticks), ("space", "tick", self.ticks), ("a", "all of this answer", lambda s=s: self.ticks(s))]) for n, said in enumerate(points(s.text))]
    return made
  def ticks(self, s=None):
    those = [f"{s.row}.{n}" for n in range(len(points(s.text)))] if s else [self.here().name]
    had = set(those) <= set(picks.ticks)
    picks.ticks = [one for one in picks.ticks if one not in those] + those * (not had)
  def puts(self):
    """They go behind what he wrote, in the order in which they were said, with the caret below the first."""
    chosen = picks.ticks or [self.here().name]
    quoted = [f"> {said}\n" for s in reversed(answers()) for n, said in enumerate(points(s.text)) if f"{s.row}.{n}" in chosen]
    before = show("left").rstrip() + "\n\n" if draft.text.strip() else ""
    keys.on, picks.ticks = "", []
    emit("edited", before + "\n\n".join(quoted))
    draft.caret = draft.text.rindex(quoted[0]) + len(quoted[0])
@command
def quote():
  """Take points of an answer into your message, with room for your words below each"""
  show_view("Quotes")
