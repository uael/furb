"""tips: what the foot says of the thing under the pointer: first what it is and how it stands, and behind it what a press does."""

def tipped(said):
  """The words of a tip as pieces. What the thing is stands in full ink. Where both have no room a path stands alone, as whole as it can, and other words lose their end."""
  fact, _, does = said.rpartition("   click to ")
  if not fact: return [(said, "dim")]
  room_ = me.width - 2 * edge() - 4 - (measured(pieces(show("standing"))) + 3) * (holder().name == "Input" and at_work())
  does, path = f"   click to {does}", fact[:1] in "/~"
  if room_ - len(does) < (len(fact) if path else min(len(fact), 40)): does = ""
  most = room_ - len(does)
  return [(tailed(fact, most) if path else fact if len(fact) <= most else fact[:most - 1] + "…", ""), (does, "faint")]
def folds_it(name): return "click to " + ("fold it" if folds.get(name) else "open it")
def in_one(*facts): return "   ".join(filter(None, facts))

def of_work(name):
  """Some programs, one of them or one of its lines: when it ran, how long it took, by which model, and what made the model write it or what came of it."""
  own, _, in_ = name.removeprefix("run ").partition("|")
  a = view.talk.acts.get(own)
  if not a: return folds_it(name)
  if in_.isdigit() or a.kind not in ("reply", "run"):
    those = [b for b in a.acts if b.line == int(in_) and shown(b)] if in_.isdigit() else [a]
    if not those: return folds_it(name)
    b, long_ = those[-1], max(b.lasted for b in those)
    came = because_of(b) if wrong(b) or failing(b) else b.value if b.kind == "bash" else ""
    first = next((one_.strip() for one_ in plain(str(came or "")[:4000]).split("\n") if one_.strip()), "")
    return in_one(when(those[0].at), seconds(long_) if long_ >= 1 else "", f"exit {b.exit}" if b.kind == "bash" and b.exit is not None and first[:5] != "exit " else "", short(first, 120), folds_it(name))
  those = [x for x in next((row_ for row_ in page() if isinstance(row_, list) and any(s.key == own for s in row_)), [a]) if isinstance(x, Act)] if name[:4] == "run " else [a]
  first, why = those[0], because(those[0])
  took = max([x.end or me.now for x in those] + [b.end or me.now for x in those for b in x.acts]) - first.at
  model_ = (a.words or [""])[0] if a.kind == "reply" else "you" if a.who == me.who else a.who
  return in_one(model_ if len(model_) < 40 else model_.rpartition("/")[2], when(first.at), seconds(took) if took >= 1 else "", many(len(those), "program") if those[1:] else "", "".join(p[0] for p in why[2]).strip() if why else "", folds_it(name))
def of_words(key_, name=""):
  """What somebody said, or a row that tells what happened: its whole date."""
  s = next((s for s in view.talk.log if s.key == key_), None)
  return in_one(when(s.at) if s else "", folds_it(name or f"more {key_}"))
def of_paste(rest):
  """The first line of a pasted text."""
  n, _, key_ = rest.partition(" ")
  s = next((s for s in view.talk.log if s.key == key_ and isinstance(s, Said)), None)
  things = parted_in(whole_of(s.row, s.left, s.text, lambda r: r["text"]))[1] if s else []
  first = next((one_.strip() for one_ in things[int(n)][1].split("\n") if one_.strip()), "") if int(n) < len(things) else ""
  return in_one(short(first, max(20, me.width - 40)), folds_it(f"pasted {rest}"))
def of_thing(at_):
  """A thing of his draft: the first line of a paste, what a skill is for, a session as it stands, or the whole path of a file."""
  if not (thing := at_place(at_)): return ""
  *_, kind, what = thing
  if kind == "session": return told_of_session(what)
  if kind == "paste": return in_one(short(next((one_.strip() for one_ in what.split("\n") if one_.strip()), ""), max(20, me.width - 40)), "click to turn it back into text")
  if kind == "skill": return in_one(next((str(one_[1]) for one_ in show("skills") or [] if one_[0] == what), ""), "click to choose another one")
  return in_one(homed(opened(what)), "click to open it")
def of_view(name):
  """The model of the session with its version and who pays for it, or any other list."""
  if name != "model": return "click to open it"
  (model_, level), known = model_now(), known_now()
  return in_one(model_ or "no model", level and f"effort {level}", known.get("version"), known.get("by") and f"by {known['by']}", "click to take another one")
def of_hour(at):
  ago = int(me.now - float(at))
  return in_one(when(float(at)), f"{seconds(ago)} ago" if ago >= 1 else "now")
press("when", tip=lambda at: of_hour(at))(lambda _: None)
