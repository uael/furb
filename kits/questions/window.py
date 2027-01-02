"""questions in the window: what speaks for each answer, its weight and look, the questions put off, and what was decided without him."""
card = state("card", anew="")  # the question whose answer he changes
turn = types.SimpleNamespace(at=0, those=[])  # when the wheel moved last over the head of the card, and the part that it turns
parts, went = {}, {}  # what of the card can be longer than its place, by name from the top, with its first row. went: to which one he read

def ways(b): return b.kind == "ask" and b.words[3:] and isinstance(b.words[3], dict) and b.words[3].get("options") or []
def led(b): return bool(ways(b)) and (b.words[3].get("led", False) or b.printed.endswith("so your best holds\n"))  # as its agent heard
def taken(b):
  """What was taken without him: the first way, or each one that weighed enough."""
  those = ways(b)
  return [o["label"] for o in those if b.words[3]["kind"] == "many" and o["weight"] >= min(those[0]["weight"], 70)] or [those[0]["label"]]
def way_name(o): return re.sub(r"^\d+[.)]\s+", "", o["label"])  # the card numbers them itself
def weight_of(o): return f"  {o['weight']:g}" if "weight" in o else ""  # a kit can ask with none
def off(): return me.notes.get("later") or []
def puts_off(keys_):
  me.notes["later"] = [*keys_]
  send("note", "", name="later", value=[*keys_])

@draws("questions")
def _(below, those):
  """Those that he put off wait elsewhere."""
  if not (those := below()): nums.clear()
  return [q for q in those if q.key not in off()]
nums = state("numbers")  # by the key of a question its number and its words: it keeps it until none is open, also when it comes again
def numbers():
  those, held = sorted(questions(), key=lambda q: (q.at, q.key)), {}
  [held.setdefault(nums[q.key][0], q) for q in those if q.key in nums]
  for q in those:
    if held.get(nums.get(q.key, [0])[0]) is q: continue
    was = sorted(nums.items(), key=lambda one_: one_[0].split(" ")[0] != q.talk.id)  # its own session first: several can ask the same
    again_ = [n for _, (n, said) in was if said == q.text and n not in held]
    nums[q.key] = [(again_ or [max([n for n, _ in nums.values()], default=0) + 1])[0], q.text]; held[nums[q.key][0]] = q
  return dict(sorted(held.items()))


hidden = []  # the answer where he stands, all that speaks for it and how it looks, and the word that leads there while the window is low
class Preview(Page):
  """All that belongs to one answer, or with none to the question, in the place of the talk."""
  said = ""
  def body(self): return [markdown(self.said)] if self.said else [node for q in on_card()[:1] for node in (markdown(q.text), *linked(q))]
@press("preview", tip="click to see all of it")
def previews(what=""): show_view("Preview", **{"title": "The question"} if what else {"title": hidden[0], "said": hidden[1]})
def rows_of(said, wide): return tall(markdown(said, wide), wide)
def closed(said): return said if "```" in said else re.sub(r"\n[ \t]*\n+", "\n", said)  # each answer is one block, parted by empty rows
def read_to(name, by=0): return read_on(name if name in parts else "Question", went.get(name, parts.get(name, 0)), by)  # of a part, or a card that the screen cuts
def reads(by, those=()):
  """The first of these parts that can turns, or of all: down from the question on, and up from the end. Then the card."""
  for name in [*(those or [*parts][::1 if by > 0 else -1]), on_card()[0].key] if on_card() else ():
    if (to := read_to(name, by)) != read_to(name): went[name] = to; return True
  return False
key("pageup")(lambda: reads(-1 << 9))
key("pagedown")(lambda: reads(1 << 9) or bool(on_card()) and any(hidden[2:]) and not state("place").key and (previews() or True))
press("reads", tip="click to see the others")(lambda _: reads(1 << 9, [*parts][1:]) or went.update(dict.fromkeys([*parts][1:], 0)))
@wheel("card", "preview", "answer", "reads", "turns")
def _(rows):
  """What stands under the pointer turns, else the first that is longer than its place. No pick changes, and a turn ends with its part, or once that is gone: over the head the next one, half a second later, goes on with what is below. With none left the talk turns."""
  if me.over not in ("tell card", "preview question"): return reads(rows, [name for name in parts if read_to(name, 1)][-1:])
  if me.now - turn.at > 0.5 or not parts.keys() & turn.those: turn.those = [name for name in parts if read_to(name, rows) != read_to(name)][:1]
  turn.at = me.now; return reads(rows, turn.those) or bool(turn.those)
def long_(name, node, high, first=0, **o):
  """What is longer than its place in the card shows from the row to which he read."""
  parts[name] = first
  return column(node, most=high, named=name, **{"from": went.get(name, first)}, **o)

def beside_it():
  """The rows that neither the question nor its answers have, those of a picture in his words too. The talk keeps some of them, but not on a phone with its keyboard open."""
  return (16 if me.height >= 30 else 12) + min(max(3, me.height // 3), rows_of(state("draft").text, within() - 4)) + tall(column(show("with words")), within() - 4)
def asked_high(q): return max(2, min(max(4, me.height // 3), me.height - beside_it() - 5 - len(picks(q))))  # its answers stay in sight
@draws("asked")
def _(below, q):
  parts.clear(); hidden.clear(); one("Question").first = went.get(q.key, 0)
  made = long_(f"asked {q.key}", column(below(), *linked(q)), asked_high(q))
  return column(made, on="preview question") if read_to(f"asked {q.key}", 1) else made
LINKED = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+\.(?:md|txt|diff|patch))\)")
def linked(q):
  """Each text that a question links to stands whole below it, so he reads it where he answers."""
  made = []
  for name, path in dict.fromkeys(LINKED.findall(q.text)):
    if got := look("questions", "text", path, q.talk.state.get("cwd") or me.folder): made += ["", text((name, "dim")), text((got[1], "warn")) if got[1] else markdown(f"```diff\n{got[0]}\n```" if path.endswith(("diff", "patch")) else got[0])]
  return made
def one_height(those, wide):
  """The rows that each image of one question can have, since a person compares them."""
  paths = [path for o in those for path in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", o.get("shows") or "")]
  for path in paths if len(paths) > 1 and me.cell else (): picture(path)  # the others are asked for before he turns to them
  sizes = [shots[path].size for path in paths if path in shots and shots[path].size]
  return min((max(1, round(min(down * me.cell[0] * wide / across, down) / me.cell[1])) for across, down in sizes), default=0) if len(sizes) > 1 else 0
@draws("choices")
def _(below, q):
  """Each answer with its reasons, its weight and, beside them or above, what the one looks like on which he stands."""
  those = picks(q)
  if not any("weight" in o for o in those): return below()
  mine_, several, final = has_keys(q), q.form["kind"] == "many", q.form.get("final")
  at = stands_at(q) if mine_ else 0
  on_, at = at if gives(q) == "answer" else -1, -1 if gives(q) == "words" else max(at, 0)  # enter gives the lit one. None: the first shows
  shown_ = those[at].get("shows") if 0 <= at < len(those) else ""
  wide = within() - 6
  beside_ = any(o.get("shows") for o in those) and wide >= 82
  broad = wide * 2 // 5 if beside_ else wide
  room_, least = me.height - beside_it() - min(rows_of(q.text, wide) + 99 * bool(linked(q)), asked_high(q)) - (rows_of(final, wide) if final else 0) - 2 * (len(on_card()) > 1), min(rows_of(shown_, wide), 6) + 2 if shown_ else 0
  def left(some):
    """How many rows the look has beside or above these answers."""
    said = 2 * len(those) + 2 + longer + sum(rows_of(closed(o["said"]), broad - 5) for o in some if o.get("said"))
    return min(room_, room_ + least - said) if beside_ else room_ - said
  one_ = those[at:at + 1]
  longer = sum(rows_of(way_name(o), broad - 24) - 1 for o in one_)  # its name stands whole
  few = left(those) < least
  low = few and left(one_) < least
  free = low and room_ - len(those) > 2 and not writes_own(q)  # a row for his own words
  own = room_ - len(those) - free if low else 99  # the rows that the answer has on which he stands, beside those of the names
  cut_ = low and bool(shown_ or one_ and rows_of(closed(one_[0].get("said") or ""), wide - 5 - 4 * several) > own - longer)
  hidden[:] = [way_name(one_[0]), "\n\n".join(filter(None, [f"**{way_name(one_[0])}**" * (longer > 0), one_[0].get("said"), shown_])), ("preview" if shown_ else "more") * cut_] if one_ else []
  def way(n, o):
    ticked = [icon("ticked" if mine_ and n in those_marked(q) else "unticked")] * several
    head = text(*map(tuple, inline(way_name(o), "bold")), ("  recommended" * (not n and not final and o["weight"] > max((x.get("weight", 0) for x in those[1:]), default=0)), "accent"), lead=[numbered(n, n == on_), *ticked], right=[*[(f"  {word_}", "accent", "preview") for word_ in hidden[2:] if word_ and n == at], (f"  {o['weight']:g}", "dim", *["preview"] * bool(cut_ and n == at))], cut=n != at or longer > own)
    said = closed(o.get("said", ""))
    body_ = markdown(re.sub(r"(?<!`)`([^`\n]+)`(?!`)", r"\1", said) if n == at else said, broad - 5, "dim")
    return column(head, box(long_(f"said {q.key} {n}", body_, own - longer) if low else body_, edge="none", **{"fill": "mark" if n == on_ else "", "on": "preview"} if low else {}, left=5 + 4 * several) if said and (n == at and own - longer > 1 or not few) else None, fill="mark" if n == on_ else "", on=f"answer {q.key} {n + 1}")
  parts_ = [node for n, o in enumerate(those) for node in ([""] * bool(n and not few and any(x.get("said") for x in those)) + [way(n, o)])]
  own_ = own_words(q, len(those)) if not low or free else None
  rows = [no_way_back(q), text("", right=("how well each fits, of 100", "faint")) if not low else None, *parts_, *[""] * bool(own_ and len(parts_) > len(those)), own_]
  if low and own < 0: [went.pop(name) for name in [*went] if name[:6] == "names " and name != f"names {q.key} {at}"]; return column(rows[0], long_(f"names {q.key} {at}", column(*parts_), max(3, room_), at - max(3, room_) // 2, on="reads"))  # not even all the names fit
  if low: return column(*rows)
  top_, alike.high = max(4, me.height // 3 - 2), 0
  if high := one_height(those, wide * 3 // 5 - 6 if beside_ else wide - 6): alike.high = min(high, top_)
  image = box(long_(f"shows {q.key} {at}", markdown(shown_, wide * 3 // 5 - 6 if beside_ else wide - 6), max(4, min(me.height // 3, left(one_ if few else those) - 2))), title=(f" {short(way_name(those[at]), 40)} ", "dim"), style="line", on="preview") if shown_ else None
  alike.high = 0
  if beside_: return row(column(*rows, w=broad), text(" ", w=2), column(image, grow=True))
  return column(image, *rows)
def one_name(q, those):
  """In an app a question of another session bears its name, with its words where that alone does not tell it apart."""
  name = q.talk.name
  return unmarked(q.text) if len({each.talk.id for each in those.values()}) < 2 else name + (sum(each.talk.name == name for each in those.values()) > 1) * f": {unmarked(q.text)}"
@draws("tabs")
def _(below, q, n):
  """The other questions stand by their numbers in the head of the card: one message can answer several, as 1 red, 2 blue."""
  those = numbers()
  if len(those) < 2 or q.takes: return below()
  names_, at, free = [one_name(one_, those) if me.parts else unmarked(one_.text) for one_ in those.values()], [*those.values()].index(q), within() - 6
  def heads(most, rest):
    """most and rest: the letters of this one and of each other, which with none stands by its number alone."""
    return [[(f"{k}  ", "warn", f"turns {one_.key}"), *[(short(name_, most) + "    ", "bold", f"turns {one_.key}")] * bool(most)] if one_.key == q.key else [(f"{k}  " if rest else f"{k} ", "faint", f"turns {one_.key}"), *[(short(name_, rest) + "    ", "dim", f"turns {one_.key}")] * bool(rest)] for (k, one_), name_ in zip(those.items(), names_)]
  most = 48 if me.parts else 24
  forms = *((n, n, slice(None)) for n in range(most, 11, -2)), *((n, 0, slice(None)) for n in range(most, 5, -1)), (0, 0, slice(None)), *((6, 0, slice(k, None)) for k in range(1, at + 1)), *((6, 0, slice(at, end_)) for end_ in range(len(those) - 1, at, -1))  # a long question gives way, so that each keeps its number, then those before it, then the last ones
  return column(text(*in_room(free, ("tabs", *[lambda _, n=n, rest=rest, k=k: heads(n, rest)[k] for n, rest, k in forms]))["tabs"], cut=True), "")
@draws("ways")
def _(below, q): return [("later", "", "key ctrl+l"), *[*[("answer with your words", "", "key tab")] * could_answer(q), ("go there", "", f"near {q.talk.id}")] * (q.talk.id != view.id)]  # an app has no foot
def turns(to):
  choice.up, card.anew, state("came")[to] = to, "", [0, False]  # what he does next is meant for it
press("turns", tip="click to see this question")(turns)
@key("tab")
def _():
  """The next question."""
  those = [*numbers().values()]
  if len(those) < 2 or state("draft").text or not has_keys(questions()[0]): return False
  turns(those[(next((n for n, q in enumerate(those) if q.key == questions()[0].key), 0) + 1) % len(those)].key)
@on("says")
def _(said):
  """One message answers several questions by number. Behind a blank alone a next number needs its point, as `2. the first 3. neither`."""
  those = numbers()
  got = [re.fullmatch(r"(\d+)\s*[.):=]?\s+(\S.*)", part_.strip(), re.S) for part_ in re.split(r"(?:\n+|[,;.]\s+|\s+and\s+|\s+(?=\d+[.)]\s))(?=\d+\s*[.):=\s])", said)] if len(those) > 1 else []
  if len(got) < 2 or not all(got) or not {int(m[1]) for m in got} <= those.keys() or len({m[1] for m in got}) < len(got): return False
  for m in got:
    q, words_ = those[int(m[1])], m[2].strip()
    hit = [picks(q)[n]["value"] for n in ways_named(q, words_.rstrip("."))] or [words_]
    send("answer", q.talk.id, name=q.name, value=hit if q.form["kind"] == "many" else hit[0])
  return True


@key("ctrl+l")
def later():
  """Answer this question later, or bring it back."""
  if (those := questions()) and not card.anew: puts_off([*off(), those[0].key])
  elif those := one("Later").those(): takes_up(f"{those[0][0].id} {those[0][1]['name']}")
  else: notice("no question is waiting for you", "dim")
@draws("hints")
def _(below):
  those = below()
  at = next((n for n, k in enumerate(those) if k[0] in ("/", "@")), len(those))  # what the question takes goes before what is always there
  return [*those[:at], *[("ctrl+l", "later")] * bool(questions() and not card.anew), *those[at:]]
@press("takeup", tip="click to answer it")
def takes_up(key_):
  puts_off([k for k in off() if k != key_])
  choice.up = ""  # one that he had turned to before waits like any other
  presses(f"tocard {key_}") if any(q.key == key_ and held(q) for q in on_card()) else turns(key_)  # his draft steps aside
class Later(View):
  def those(self): return [(t, a) for t in talks.values() for a in t.state.get("asks", ()) if f"{t.id} {a['name']}" in off()]
  def stands(self): return bool(self.those())
  def draw(self): return text(("for later  ", "faint"), *[(short(unmarked(a["text"]), max(24, (me.width - 40) // len(self.those()))) + "    ", "dim", f"takeup {t.id} {a['name']}") for t, a in self.those()], right=[("  ", ""), (keyed("ctrl+l"), "dim"), (" answer it", "faint")][me.parts and 2:], lead="  ", cut=True, on=f"takeup {self.those()[0][0].id} {self.those()[0][1]['name']}")


@still
def taken_back():
  """What he took in place of an answer, by the words of its question, each with its row."""
  return {s.about: (s.row, m[1]) for s in view.talk.log if (m := re.match("(?s)I take that back: (.*), and not ", getattr(s, "text", "")))}
def holds_(b):
  row_, to = taken_back().get(b.question(), (0, ""))
  return [to] if row_ > b.row else taken(b) if led(b) else [str(v) for v in (b.value if isinstance(b.value, list) else [b.value])]
def instead(b, to=None):
  """Another way holds now, and its agent hears it at once. With none all stays."""
  to, had, card.anew = to if isinstance(to, list) else [to], holds_(b), ""
  if to not in ([None], had): send("say", text=f"I take that back: {', '.join(to)}, and not {', '.join(had)}", about=b.question())
@draws("on card")
def _(below):
  """The question whose answer he changes stands there as it did."""
  over_ = [b for b in [view.talk.acts.get(card.anew)] if b]
  return [*[types.SimpleNamespace(talk=b.talk, key=f"{view.id} {b.name}", name=b.name, text=str(b.words[2]), form=b.words[3], at=b.at, holds=f"{', '.join(holds_(b))} chosen", takes=functools.partial(instead, b)) for b in over_], *below()]
class Just(View):
  """What he has just answered, for some seconds, and the way to another answer."""
  def of(self): return next((b for b, _ in zip(reversed(view.talk.acts.values()), range(99)) if ways(b) and not led(b) and b.end is not None and not b.error and b.who == me.who and me.now - b.end < 15), None)
  def stands(self): return bool(self.of()) and not on_card()  # the next card stands on the input
  def draw(self):
    again(1)
    b = self.of()
    return column(text(("You answered  ", "dim"), (", ".join(holds_(b)), "bold"), (f"   {b.question()}", "faint"), right=[("  change", "accent", f"instead {b.name}")] * (not b.words[3].get("final")), lead="  ", cut=True), "")
@press("instead", tip="click to choose another answer")
def others(name):
  held, those = holds_(view.talk.acts[name]), ways(view.talk.acts[name])
  keys.on, card.anew, choice.of, choice.by = "", name, f"{view.id} {name}", None
  choice.marks = [n for n, o in enumerate(those) if o["label"] in held]
  choice.at = (choice.marks or [0])[0]  # the one that holds is lit

@draws("usable")
def _(below, name): return below() and (name != "decisions" or any(map(led, view.talk.acts.values())))
@draws("gave ask")
def _(below, b):
  """What was taken, and by how much it led. After an answer of his: whether its agent has read it."""
  if led(b): return [(short(", ".join(taken(b)), max(12, me.width // 4)), ""), ("  chosen, since nobody answered in time" if b.printed[:6] == "Nobody" else "  chosen for you, " + " to ".join(f"{o['weight']:g}" for o in ways(b)[:2]), "dim")]
  if str(b.words[0])[:1] != "@" or b.end is None or b.error: return None
  return [(short(told(b.value), 60), ""), ("  read" if b.talk.last > b.last else "  sent", "faint")]
@draws("call ask")
def _(below, b):
  """All that was asked, each way with what spoke for it, and what holds."""
  if not ways(b): return None
  held = holds_(b)
  rows = [column(text((o["label"], "bold" if o["label"] in held else ""), ("  chosen" * (o["label"] in held), "accent"), right=(weight_of(o), "dim"), cut=True), box(markdown(closed(o["said"]), within() - 11, "dim"), edge="none", left=2)) for o in ways(b)]
  own = [text((v, "bold"), ("  chosen, in their own words", "accent")) for v in held if b.value is not None and v not in [o["label"] for o in ways(b)]]
  return column(markdown(str(b.words[2]), within() - 9), "", *rows, *own)
@draws("stop")
def _(below, s):
  """An ask that the kit took by itself was not stopped for him."""
  those = [s.talk.acts.get(name) for name in s.names]
  return None if those and all(b and led(b) for b in those) else below()

class Decisions(Sheet):
  empty = "Nothing was decided without you here"
  def rows(self):
    return [item(b.name, [(b.question(), "")], [(", ".join(holds_(b)), "accent"), (weight_of(ways(b)[0]), "dim"), (f"  {clock(b.at)}", "faint")], [("enter", "take it back", lambda b=b: others(b.name))], lambda b=b: self.told(b)) for b in sorted(view.talk.acts.values(), key=lambda b: -b.row) if led(b)]
  def told(self, b): return [text((o["label"], "bold" if o["label"] in holds_(b) else ""), (f"  {short(unmarked(o['said']), 160)}", "dim"), right=(weight_of(o), "dim"), cut=True) for o in ways(b)]
@command
def decisions():
  """See what was decided without you and why, and take one back."""
  show_view("Decisions")
