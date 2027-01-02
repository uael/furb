"""rewind in the window: the moments of a session as a tree with each way that was left, and one change taken back by a press."""

def deep(row, top=1 << 60):
  """How many ways that were left stand around a row: 0 for what is the past of now."""
  for to, at in sorted(view.talk.away, key=lambda one: -one[1]):
    if at > top: continue
    if row >= to: return 0 if row >= at else 1 + deep(row, at - 1)
    top = to - 1
  return 0
def said(talk): return [s for s in talk.log if isinstance(s, Said) and s.sort == "talk" and s.who[:1] == "@"]
def last(): return next((s for s in reversed(said(view.talk)) if s.who == me.who and not deep(s.row)), None)
def cut(a): return isinstance(a, Act) and a.kind == "run" and not a.fault and re.match(r"(?:__builtins__\[')?(clear|compact)\b", a.code.strip())
def named(words_):
  """A message in one row, with each picture and paste in it by its sign, as the talk shows them."""
  return short(unmarked(re.sub(r'(?s)<pasted lines="(\d+)">.*?</pasted>', r"≡ \1 lines", re.sub(r"!\[([^\]\n]+)\](?=\([^)\n]*\))", r"⊡ ![\1]", words_))))
def moments(talk):
  """Each row to before which he can go, with its words: what somebody said, and where he cut the talk by /clear or /compact."""
  return sorted([*[(s.row, named(s.text), s.at) for s in said(talk)], *[(a.row, f"/{it[1]}", a.at) for a in talk.log if (it := cut(a))]])
def words(a):
  """A reply by its row in the talk, else by what it said."""
  def first(x): return isinstance(x, list) and ("".join(p[0] for p in x[2]) if x[:1] == ["t"] and x[2] else next(filter(None, map(first, x)), "")) or ""
  return first(show("program", a)).split("   ")[0] or next((short(unmarked(s.text)) for s in a.talk.log if isinstance(s, Said) and s.by == a.name), "a step with no words")
def begins(a): return a.parts[0][0]  # with its first word: what stood before it stays whole, and a reply that wrote nothing is no step
@still
def steps():
  """The replies of the agent, by the row of the message that each of them follows."""
  made, those = {}, [row for row, *_ in moments(view.talk)][::-1]
  for a in view.talk.acts.values():
    if a.kind == "reply" and a.parts and a.end: made.setdefault(next((row for row in those if row < a.row and not deep(row, a.row)), 0), []).append(a)
  return made
def writes(those): return [b.name for a in those if isinstance(a, Act) for b in a.acts if b.kind == "write" and b.end and not b.error]
lit = types.SimpleNamespace(row=0, at=0)
gave = state("rewound", text="")  # the message that a way back put into the input

def goes(row, files=True, still=False):
  """Back to before a row. The kit in the agent brings the files after it, and a message of his stands in the input again, to be changed. still: the agent then waits for a word."""
  spot.was = "", 0  # he reads on at the end
  keys.on, back = "", lambda *_: send("back", row=int(row), then=lambda _, why: why and notice(why, "bad", 20))
  back() if files and not still else send("look", then=back, kit="rewind", name="wishes", words=[{"files": files, "still": still}])
  if not state("draft").text or show("left") == gave.text:
    gave.text = next((s.text for s in said(view.talk) if s.row == int(row) and s.who == me.who), "")
    emit("edited", gave.text)

def his_(line): return line.replace("a person or", "you or")
def told(row, what):
  """What goes and what becomes of the files, before he goes. A row that he only passes asks nothing."""
  if row != lit.row: lit.row, lit.at = row, me.now
  got = look("rewind", "goes", int(row), 0, view.talk.state["cwd"], every=30) if me.now - lit.at > 0.2 else again(0.2)
  first, *more = got["says"] if got else ["Checking the files."]
  return [text((his_(line), "warn" if line[:5] == "What " else "dim")) for line in (f"{what} go, but you can return. {first}", *more)] + [text("")] * bool(one("Moments").of)

spot = types.SimpleNamespace(was=None, saw=None)  # was: where he read as the list opened. saw: for what the talk was moved
def row_of(each): return (each[0] if isinstance(each, list) else each).row
def shows_from(row):
  """What would go begins a third below the top of the talk, with what stays above it."""
  those, place = page(), state("place")
  tall = [me.laid.get(key_of(each), 4) for each in those]
  if spot.saw == (now_ := (row, me.room, sum(tall))): return
  at, spot.saw = next((n for n, each in enumerate(those) if row_of(each) >= row), len(those)), now_
  place.key, place.skip, left = "", 0, me.room - min(me.room // 3, sum(tall[:at]))
  if sum(tall[at:]) <= left: return  # the end of the talk holds all of it
  while left > 0: left -= tall[at]; at += 1
  place.key, place.skip = key_of(those[at - 1]), -left
@draws("room")
def what_goes(below):
  """While the list stands, what would go is half as bright in the talk. Once it closes he reads on where he was."""
  list_, place = one("Moments"), state("place")
  if not list_.stands() or not (each := list_.here()) or not each.name.isdigit():
    if spot.was and not list_.stands(): place.key, place.skip = spot.was; spot.was = spot.saw = None
    return below()
  spot.was = spot.was or (place.key, place.skip)
  from_ = max([int(each.name), *[at for to, at in view.talk.away if to <= int(each.name) < at]])  # to a way that he left he goes from where he left it
  shows_from(from_)
  node, gone = below(), {key_of(each) for each in page() if row_of(each) >= from_}
  return [*node[:2], [[key, behind(row) if key in gone else row] for key, row in node[2]]] if node and node[0] == "f" else node
@draws("input")
def _(below): return None if one("Moments").stands() else below()

class Moments(Sheet):
  title, empty, opens, reads, over, room, lines = "Go back to before", "No messages yet", -1, True, True, False, 8  # below the talk
  tells = 1
  of = 0  # the message whose steps show
  def rows(self):
    got = [item("older", [("Earlier messages", "accent")], does=[("enter", "load", older)])] * (not view.talk.whole)
    own_ = {begins(a): a for a in steps().get(self.of, ())}
    those = [*moments(view.talk), *[(row, words(a), a.at) for row, a in own_.items()]]
    ends = [(at, None, 0) for to, at in view.talk.away if any(to <= row < at and deep(row) > deep(at) for row, *_ in those)]
    def made(row, said_, at):
      own, far = row in own_, "  " * deep(row)
      here = lambda: told(row, "The messages since" if said_ is None else f"This and later {'steps' if own else 'messages'}")
      if said_ is None: return item(f"{row}", [(far, ""), icon("came"), ("where you were before you went back", "dim")], "", [("enter", "go back there", lambda: goes(row))], here)
      does = [("enter", "go back", lambda: goes(row, still=own)), ("t", "talk only", lambda: goes(row, False, own)), ("f", "files only", lambda: run("await rewind({row}, talk=False)", row=row, says=f"Restore the files to before “{short(said_, 60)}”"))]
      if not own: does.append(("c", "fork", lambda: send("begin", "", folder=view.talk.state["folder"], copy=[view.id, row])))
      if row in steps(): does.append(("s", "hide steps" if row == self.of else "steps", lambda: setattr(self, "of", 0 if row == self.of else row)))
      return item(f"{row}", [(far + "  " * own + short(said_), "dim" if deep(row) or own else "")], (clock(at), "faint"), does, here)
    return got + [made(*each) for each in sorted([*those, *ends], key=lambda one: one[0])]

@draws("empty")
def undone(below, a): return bool(a.parts) and not view.talk.past(begins(a)) or below()  # he went back to before its first word, so it did nothing

@on("row")
def _(talk, r):
  """The row in the talk that says that he went back leads to where he was."""
  if r["did"] == "told" and r["name"] == "rewind": talk.log[-1].text = his_(r["text"])
  if r["did"] != "back": return
  s, to = next(s for s in reversed(talk.log) if s.row == r["row"]), next((words(a) for a in talk.acts.values() if a.parts and begins(a) == r["to"]), "") or next((said_ for row, said_, _ in moments(talk) if row >= r["to"]), "an earlier message")
  s.text = "Returned to where you were" if r["to"] in [at for _, at in talk.away] else f"Went back to before “{short(to, 60)}”"
  s.on = f"way {r['row']}"
press("way", tip="click to return there, files included")(goes)

@command
def rewind():
  """Go back to an earlier message and restore the files"""
  show_view("Moments")

@draws("esc twice")
def back_there(below):
  if s := last(): return "go back to before your last message", lambda: show_view("Moments", at=f"{s.row}")
  return below()

@command
def undo():
  """Undo your last message and what came of it, and edit it again"""
  if not (s := last()): return notice("You haven't sent a message here yet")
  goes(s.row)

@draws("call write")
def changed(below, b):
  return column(below(), undoes([b.name])) if b.end and not b.error else below()
@still
def taken():
  """The writes that he took back, by the programs in the talk, those of the last one, and why it left them."""
  gone, last_, why = set(), [], ""
  for a in view.talk.log:
    if not (isinstance(a, Act) and a.kind == "run" and a.end and view.talk.past(a.row) and (it := re.match(r"_ = await revert\('(.+)', (\w+)\)", a.code))): continue
    last_, why = it[1].split(), (a.fault or {}).get("why", "").rpartition("Refused: ")[2]
    if not why: gone = gone.difference(last_) if it[2] == "True" else gone.union(last_)
  return gone, last_, why
def undoes(names):
  """The press that takes back what these writes changed, or brings it again: all of them or none."""
  gone, last_, why = taken()
  back = names[-1] in gone
  names = [n for n in names if (n in gone) == back]  # one that went by itself stays as it is
  return column(text((f" {'redo' if back else 'undo'} {f'all {len(names)}' if names[2:] else 'both' if names[1:] else 'this change'} ", "accent"), on=f"undo {' '.join(names)}"), *[text((why, "warn"), left=1)] * (bool(why) and names == last_))
@press("undo", tip="later changes stay")
def turns(names):
  those = names.split()
  back = those[0] in taken()[0]
  run("_ = await revert({names}, {back})", names=names, back=back, says=f"{'Redo' if back else 'Undo'} {f'{len(those)} changes' if those[1:] else f'the change to {view.talk.acts[names].words[0]}'}")
@draws("programs")
def several(below, those):
  """At the end of opened work all its changes go back at once."""
  names = writes(those)
  open_ = folds.get(f"run {key_of(those)}") or not those[1:] and folds.get(f"{key_of(those)}|")
  return column(below(), box(undoes(names), edge="none", left=5)) if open_ and names[1:] else below()
@menu("open")
def _(name):
  """On work of the agent: the list opens at its first step."""
  those = next((r for r in page() if isinstance(r, list) and name == f"run {key_of(r)}"), None) or [view.talk.acts.get(name.removeprefix("run ").partition("|")[0])]
  of, a = next(((row, a) for row, some in steps().items() for a in those if a in some), (0, None))
  return [("rewind to before this", lambda: show_view("Moments", at=f"{begins(a)}", of=of))] if of else []

draws("told")(lambda below, s: show("note", s) if s.who == "rewind" else below())

