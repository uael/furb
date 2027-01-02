def luma(color):
  one = [v / 12.92 if (v := int(color[i:i + 2], 16) / 255) <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5)]
  return 0.2126 * one[0] + 0.7152 * one[1] + 0.0722 * one[2]
@functools.lru_cache(64)
def seen_on(color, paper, least):
  """A color as near to this one as can be read on a paper: its contrast is that high at least."""
  toward = "#ffffff" if luma(paper) < 0.18 else "#000000"
  for step in range(21):
    made = mix(color, toward, step / 20)
    a, b = luma(made), luma(paper)
    if (max(a, b) + 0.05) / (min(a, b) + 0.05) >= least: return made
  return made
@draws("inks")
def inks(below, dark):
  """What each look is mixed from, to be read on the paper. A kit can give others."""
  return dict(ink="#d3c2ff", accent="#bfa8ff", you="#bfa8ff", good="#8fd0a0", bad="#f08c88", warn="#dcb49e", keyword="#ff9bce", string="#a5d6ff", number="#79c0ff", call="#d2a8ff", rose="#f778ba", link="#79c0ff") if dark else \
    dict(ink="#2a1758", accent="#5a2ec4", you="#5a2ec4", good="#116329", bad="#cf222e", warn="#953800", keyword="#bf3989", string="#0a3069", number="#0550ae", call="#6639ba", rose="#99286e", link="#0969da")
@functools.lru_cache(4)
def looks_on(paper, inks_):
  """The words that name a look, each color made for the paper of this terminal."""
  dark = luma(paper) < 0.18
  hues = dict(inks_)
  ink = hues.pop("ink")
  panel, quiet, tab = (mix(paper, ink, a if dark else b) for a, b in ((0.09, 0.07), (0.045, 0.035), (0.24, 0.18)))
  lit = hues["accent"]
  if dark and max(lit[i:i + 2] for i in (1, 3, 5)) == lit[3:5]: lit = f"#{int(lit[1:3], 16) * 3 // 4:02x}{lit[3:]}"  # else lime turns khaki on dark paper
  stands_ = "on:" + mix(paper, lit, 0.3)  # where he stands in a list, and what a press does: grey on grey is hard to see
  hues = {k: seen_on(v, panel, 4.9) for k, v in hues.items()}  # so each keeps 4.5 on a line of a change
  tint = lambda k, share: "on:" + mix(paper, hues[k], share)
  return hues | {f"mark {k}": seen_on(v, stands_[3:], 4.5) for k, v in hues.items()} | {"mark dim": "", "mark faint": "", "dim": seen_on(mix(paper, ink, 0.62), panel, 4.9), "faint": seen_on(mix(paper, ink, 0.45), panel, 3.3), "line": mix(paper, ink, 0.2), "ember": seen_on(mix(paper, hues["accent"], 0.8), panel, 4.5), "lit": "#f4efff" if dark else "#180a38",
    "panel": "on:" + panel, "fill": "on:" + panel, "quiet": "on:" + quiet, "tab": "on:" + tab, "mark": stands_, "over": "#ffffff" if dark else "#000000",
    **dict.fromkeys(("over near", "over project", "over begins", "over drawer", "over context", "over account"), "on:" + mix(paper, ink, 0.15)),  # a card or a row on it rises one step
    "plus": tint("good", 0.13), "minus": tint("bad", 0.13), "plusword": tint("good", 0.32), "minusword": tint("bad", 0.32), "live": "on:" + mix(paper, lit, 0.13),
    "float": "on:" + mix(paper, ink, 0.14 if dark else 0.11), "found": f"{paper} on:{hues['warn']}", "code": f"mono {ink} on:" + mix(paper, ink, 0.1), "link": hues["link"] + " under"}

@draws("theme")
def theme(below):
  looks_ = looks_on(me.paper, tuple(show("inks", luma(me.paper) < 0.18).items()))
  still_ = {} if setting("motion", True) else dict.fromkeys(("glow", "turns"), "")  # with no look of its own such a word stands still
  if holder().over: still_ |= {k: "on:" + mix(me.paper, looks_[k][3:], 0.4) for k in ("fill", "quiet", *["tab"] * (keys.on != "Beside"))}
  return looks_ | still_ | {f"chip-{kind}": f"{seen_on(looks_[hue], looks_['float'][3:], 4.5)} {looks_['float']}" for kind, hue in dict(picture="keyword", paste="number", file="call", skill="rose", agent="keyword").items()}
def trouble(what, why="", look="bad", right="", acts=(), on="", lead=None, most=6):
  """What went wrong: its sign alone has the color, then what it means for him, and dim why and what he can do."""
  lead, what, why_, right = lead or icon({"bad": "failed", "warn": "warns"}.get(look, look if look in ICONS else "notice")), pieces(what), reasons(why), [(f"  {right}", "faint")] * bool(right) if isinstance(right, str) else right
  acts_ = [(f"   {word_}", "accent", on_) for word_, on_ in acts]
  if "\n" not in why and measured([*what, *why_, *acts_, *right]) + 9 <= within(): return text(*what, ("   " * bool(why), ""), *why_, lead=lead, right=[*acts_, *right], on=on)
  return column(text(*what, lead=lead, right=[*acts_ * (not why), *right], on=on), text(*why_, lead="  ", right=acts_, most=most, on=on) if why else None)
folded = set()  # by when it goes: what the window says to him that he pressed
def told_of(said, look_, end, _="", raw=""):
  """A press folds a long one, or opens the words of the system behind a short one."""
  turned, on = end in folded, f"notice {end}" * bool(raw or "\n" in said or measured(said) > within() - 6)
  if look_ == "dim": return text((said, look_), lead=icon("notice", look_), most=1 if turned else 6, on=on)
  what, why = whys(said)
  return trouble(what, why + f"\n{raw}" * bool(turned and raw), look_, acts=[("why", on)] * bool(raw), on="" if raw else on, most=1 if turned and not raw else 6)
def whys(said):
  """What happened, and why, which stands behind the first colon or sentence."""
  what, _, why = re.sub(r": |\. ", "\n", said, count=1).partition("\n")
  return ("That didn't work", said) if re.fullmatch(r"[\w.]*(Error|Exception)", what) else (what, why)
of_kit = lambda each: each[2][:8] == "the kit "
def ignored(): return [each for each in me.wrong if json.dumps(each) not in marks_of("hides")]  # settings that say nothing
def unmended():
  """What is wrong for as long as it lasts, a row for each cause."""
  if stops_here(): return []
  causes = {}
  for each in ignored(): causes.setdefault(each[2 * of_kit(each)], []).append(each)
  def row_(those):
    file, line, why = those[0]
    what, why, on = (*whys("T" + why[1:]), "orders /kits") if of_kit(those[0]) else ("A setting isn't used", f"{why}. {homed(file)}, line {line}", f"file {file}:{line}") if not those[1:] else (f"{len(those)} settings aren't used", homed(file), "orders /config")
    return trouble(what, why, "warn", acts=[("open", on), ("hide", f"hides {json.dumps(those)}")])
  return [trouble("No agent can go on", w["says"], "stuck", acts=[("open", "recalls")]) if w["stops"] and w["why"] else told_of(w["says"], "stuck" if w["stops"] else "warn", -1 - n, raw=w["why"]) for n, w in enumerate(me.faults) if w["of"] != "setting"] + [*map(row_, causes.values())]
press("recalls", tip="click to see what you can do")(lambda _: setattr(kept_back, "later", ""))
press("hides", tip="click to put it away")(lambda x: note("hides", [*marks_of("hides"), *map(json.dumps, json.loads(x))][-50:]))
@press("notice", tip="click to fold or open it")
def _(end): folded.symmetric_difference_update({float(end)})

@draws("screen")
def screen(below):
  """The page. What is lifted lies over the rows before it, so nothing moves as it comes or goes."""
  news.live = False  # until the talk is drawn: another page tells nothing of the place in it
  stays_ = [*unmended(), *[told_of(said, look_, n) for n, (said, look_) in enumerate(((is_off(), "warn"), (halts() * (not stops_here()), "stuck"))) if said]]
  those = [v for v in views() if v.name != "Input" and v.stands()]
  drawn_ = lambda *those: [node for v in those for node in [guarded(v.kit, v.name, v.draw)] if node]
  floats = drawn_(*(v for v in those if v.floats))
  me.above = 0 if fresh() or me.height < 40 else min(max(4, me.laid.get(sight.last, 0)) + 1, me.height // 4)  # his newest block stays above
  whole_ = next((v for v in [*reversed(those), *[one(v.was) for v in those if v.floats]] if v and v.room), None)
  air = [""] * (me.height >= 24)  # what he reads, types and presses stands apart
  asks_, typed_ = show("asks in a row", questions()[0]) if whole_ and questions() else None, lambda: [loose(show("list"), lift=True), show("input")]
  lies_ = whole_ and whole_.over
  fresh_ = [told_of(*each) for each in notices]
  told_, last_ = [*stays_, *fresh_ * (not lies_)], [plate(column(*fresh_), soft=False)] if lies_ and fresh_ else air
  said_ = sight.over = plate(column(*told_), soft=False) if told_ else None  # one row takes the empty one under the talk, so nothing moves
  if said_ and (whole_ or tall(said_, me.width) > 1): said_ = column(said_, *air); sight.over = column("", said_)
  me.around = 6 + tall(column(asks_, said_, *last_), me.width)  # beside a list
  wide, beside_ = me.width, max(0, me.width - 84) // 2 if lies_ and is_first() else 0  # it stands in the column of the first page
  me.width -= 2 * beside_
  try: middle_ = next(iter(drawn_(*[whole_] * bool(whole_))), None)
  finally: me.width = wide
  if middle_ and beside_: middle_ = box(middle_, edge="none", left=beside_, inset=beside_)
  if middle_ and not lies_:
    return column(topped(), asks_ or "", middle_, *told_ or [""], *floats, *[*typed_(), *air] * whole_.writes, show("foot"))
  over_ = lambda: {v: node for v in those if not middle_ and not v.room and not v.floats for node in drawn_(v)}
  if not view.talk.come: sight.low = draft.born
  if not middle_ and is_first(): return opening(over_, [*told_, *last_ * bool(lies_)], floats)
  far = behind if middle_ else lambda node: node  # a list leaves the talk in its place, half as bright
  if middle_: sight.over = None
  drawn = lambda card, over_=over_(): [far(loose(node, named=v.name, **{"from": v.first})) for v, node in over_.items() if (v.name == "Question") == card]
  made = {"head": [far(topped()), far(asked_above()) or ""], "talk": [shown_] if (shown_ := middle_ and show("example")) else [far(show("room")), far(show("new")) or ""], "notices": [None if middle_ else loose(said_, lift=True)], "views": drawn(False), "card": drawn(True),
    "input": [loose(column(asks_, said_, middle_), lift=fresh())] if middle_ else typed_(), "bar": [*last_, *floats, None if middle_ or holder().over else show("foot")]}
  return column(*[node for part in show("frame")["page"] for node in made.get(part, ())])
@draws("frame")
def _(below):
  """What stands from head to foot, beside the talk and under the input, "" where the free room is, and what goes first."""
  return {"page": ["head", "talk", "notices", "views", "card", "input", "bar"], "beside": ["sessions", "fleet", "work", "", "accounts", "context"], "bar": ["model", "effort", "python", "", "stands", "used"], "goes": ["work", "accounts", "fleet", "stands", "used", "effort"]}


def is_first():
  """Whether nobody spoke here yet, so the input stands in the middle. What he began to write at the foot keeps it there."""
  return fresh() and not (draft.text and view.since <= draft.born == sight.low) and not questions() and not halts()
def strokes():
  """The logo for `s` of the painter: both halves of the ring, the letter and its short leg."""
  stem, wave = 10.6 + 26.22j, 53.25 + 8.99j  # the end of the stem, and the middle of the turn from there to the ring
  go = lambda angle: complex(math.cos(angle), math.sin(angle))
  half = [stem * n / 8 for n in range(1, 8)] + [wave + (stem - wave) * go(n * -2.31 / 32) for n in range(33)]
  ring = [(0, 15, 0.46, 1, [wave / 0.54 * go(n * way * math.pi / 80) for n in range(81)]) for way in (1, -1)]
  both = *ring, (1, 15, 0, 0.46, [*[-n for n in half[::-1]], 0, *half]), (1, 17, 0.23, 0.33, [(49.6j - 28.7) * n / 16 for n in range(17)])
  return [[part, wide / 113, begins, ends, [[round(one.real / 113, 4), round(one.imag / 113, 4)] for one in spots]] for part, wide, begins, ends, spots in both]
STROKES = strokes()
def vivid(color):
  """The same hue with less white in it, as what shines on a dark ground."""
  parts = [int(color[n:n + 2], 16) for n in (1, 3, 5)]; least = min(parts) * 0.6
  return "#" + "".join(f"{round((one - least) * max(parts) / (max(parts) - least or 1)):02x}" for one in parts)
def logo(rows):
  dark, (across, down) = luma(me.paper) < 0.18, me.cell or (5, 11)
  inks_ = show("inks", dark)
  accent, ring = inks_["accent"], mix(inks_["ink"], inks_["accent"], 0.2)
  sight.turned = (sight.turned or me.now) if setting("motion", True) and looks() else 0  # it turns as he comes back
  part = lambda color, dim, light, hot: [mix(me.paper, color, dim), mix(me.paper, color, light), mix(accent, inks_["ink"], hot)]
  return ["s", {"on": "logo", "rows": rows, "ratio": min(2.6, max(1.6, down / across))}, STROKES, [part(ring, 0.42, 0.68, 0.85 if dark else 0.55), part(mix(accent, inks_["ink"], 0.2 * dark), 0.68, 0.92, 0.85 if dark else 0.36)], sight.turned, [me.ground, mix(me.ground, vivid(accent), 1 if dark else 0.3)] if me.ground else []]
@press("logo", tip="turn it again")
def _(*_): sight.turned = me.now
def opening(over_, told_, floats):
  wide, me.width = me.width, min(me.width, 84)  # one column in the middle
  try:
    airy = [""] * (me.height >= 24)
    asks_, over_ = show("welcome"), [*over_().values()]
    free = me.height - tall(column(*over_), me.width) * bool(over_)
    mark = 0 if me.parts else 16 if free >= 38 and me.width >= 50 else 10 if free >= 31 and me.width >= 30 else 0
    said_ = ["", row(middle(), logo(mark), middle()), "", asks_, ""] if mark else [text(("furb", "bold accent"), lead="  "), "", asks_, ""]
    high = tall(asks_, me.width) + 3 + mark
    at = min(max((me.height - (15 if airy else 9)) * 2 // 5 + 8 + mark // 2, mark + 11), free - 10)  # 7 rows are for what the start brings
    if not over_: at = sight.first = sight.first or at if whole().strip() else max(high + 1, at)
    typed_, foot_ = show("input"), [*[show("foot")] * (not holder().over), *told_]
    room_ = lambda *those: free - 1 - tall(column(typed_, *those, *foot_), me.width)  # below the head
    sight.below = room_() - at
    list_ = show("list")  # over what stands below the input, with its keys still on the screen
    at = max(0, min(at, room_(list_)))
    begun_ = at <= high  # no letter of his ends the greeting, only what has no other place
    page_ = column(*[] if begun_ else said_, *over_, typed_, list_, *airy * (not list_ or room_(list_) > at), *foot_, *[] if begun_ or over_ or list_ else [show("offers"), "", text(("See what was here before", "dim", "back"), *[("   go back with ", "faint"), ("/rewind", "dim", "orders /rewind")] * (("command", "rewind") in doors), lead=icon("back", "faint")) if hides() else text(("Work continues after you close this window.", "faint"), *[(" /fleet", "dim", "orders /fleet"), (" opens it on your phone", "faint")] * (me.width > 70 and ("command", "fleet") in doors), lead="  ")])
    side = (wide - me.width) // 2
  finally: me.width = wide
  return column(topped(), column(*[""] * (at if begun_ else at - high)), box(page_, edge="none", left=side, inset=side), column(grow=True, yields=True), *floats)
@draws("welcome")
def welcome(below):
  name, each, at = model_now()[0], known_now(), homed(rooted())
  who = account_of(each).get("who", "")
  answers_ = (f"{name} is not ready. {each['why']}", "bad", "view model") if each.get("why") else (f"{name}, " + "signed in as " * ("@" in who) + who, "dim") if who else ("No model is chosen yet", "warn", "view model") if not name and me.linked else ""
  return column(text(("What should we work on", "large"), *[(" in ", "large"), (basename(at) or "/", "large", "view projects")] * (at != "~"), ("?", "large"), lead="  "), text(answers_, lead="  ") if answers_ else None)

draws("newer")(lambda below: [("a new version is here  ", "dim"), ("update", "accent", "newer")] if me.newer else [])  # or what a kit says
def is_gone():
  """Whether the link is cut and he should know: a daemon that begins anew is back within two seconds."""
  return not me.linked and not (view.talk.come and before(me.since + 2))
@draws("top")
def top(below):
  folder, _, last = homed(rooted()).rpartition("/"); last = last or "/"
  off = homed(stands_off()).removeprefix(f"{folder}/{last}/")
  first, name = is_first(), name_here()
  why = show("newer") or []
  if is_gone() or view.id and not (view.talk.come or halts() or is_removed()): why = [*shine("loading the session" if me.linked else "gone" if me.why else "starting", "warn"), (f" {seconds(me.now - (me.since or me.began))}", "dim")]
  alone_ = not breadth() and (not why or me.width >= 80)  # with no side beside the talk
  those, filled_ = near(rooted()) if alone_ else [], alone_ and not first and show("filled") or []
  back = [(*icon("back"), "back")] * bool(view.was or hides()) + [(*icon("next"), "ahead")] * bool(view.ahead)
  path = f"{folder}/{last}" if folder else last
  shown = in_room(within() - 12 - measured(pieces([*back, me.at + name, *why, *filled_])), ("beside", [(f"   {len(those)} sessions", "dim")] * (len(those) > 1)), ("path", fitting(last, by=tailed, least=8)), ("beside", lambda left: counted([s for s in those if not is_here(s)], left)),
    ("off", fitting(off, "dim", least=24, most=24, pre=("   in ", "faint"), by=tailed)), ("path", fitting(path, by=tailed, least=measured(last) + 2)))
  path = letters(shown["path"]) or last * (not name); folder, _, last = path.rpartition("/")
  return text(*[("furb  ", "bold accent")] * (not first), *back, (f"{me.at}  " * bool(me.at), "warn"), (name + "  " * bool(name), "bold", "view sessions"), (folder + "/" * bool(folder), "faint", "folder"), (last or path[:1], "" if name else "bold", "folder"), *shown["off"], right=[*why, *[(*each[:2], "view sessions") for each in shown["beside"]], *filled_], cut=True)
press("orders", acts=True)(lambda line: order(line))
press("newer", tip="click to update. Running work continues")(lambda _: update())
press("folder", tip=lambda _: f"{homed(rooted())}   click to copy it")(lambda _: copy(rooted()))

@draws("status")
def status(below):
  """What the tab of the terminal says, and when he looks elsewhere for what it calls him, with which words."""
  if me.newer and me.newer != me.tries and me.linked and (me.newer == me.root or me.may == "command") and not is_used(): me.tries = me.newer; do("anew", True)  # none twice that drew no page, and who may only read begins no daemon anew
  if those := questions(): return ["asks", (said := short(unmarked(those[0].text), 80)), those[0].key, f"furb asks: {said}"]
  return ["works" if any(shown(a) or a.kind == "reply" for a in running()) else "rests", view.talk.name or basename(me.folder) or "furb", *over()]

place = state("place", key="", skip=0, seen=0, met="", high=0, top=[])  # the last row that he sees, none at the end, and its rows below. seen: up to where he saw all. met, high: where the new began, its rows. top: where the screen began then
def reads_at(): return place.key, place.skip
sight = types.SimpleNamespace(place=None, hold="", opened="", drawn={}, folds={}, last="", keys=[], stood={}, up=False, seek=None, waits=0, hit=None, to=False, none="", left=0.0, parts={}, over=None, above=None, low=0, first=0, below=0, turned=0.0)  # below: the rows that a list under the input of the first page can take. turned: the logo, by him. hold: the row that he pressed. low: a draft begun before the session stood. over: what lies over the end. above: whose words lie over the page. stood: the keys of each session as he saw it last. up: nothing is above the page that he holds
def typed_as(code_, did=""):
  """A program of a person as he wrote it: a command as /name with its words, a press by its words."""
  if did: return did
  code_ = re.sub(r"\A\s*__builtins__\['(\w+)'\]\(", r"\1(", code_)
  try: node = ast.parse(code_.strip(), mode="eval").body
  except SyntaxError: return code_
  if isinstance(node, ast.Await): node = node.value
  if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id not in kit_words(): return code_
  as_word = lambda x: ("no", "yes")[value] if isinstance(value := ast.literal_eval(x), bool) else str(value)
  try: words_ = [as_word(x) for x in node.args] + [f"{k.arg}={as_word(k.value)}" for k in node.keywords]
  except ValueError: return code_
  return " ".join([f"/{node.func.id}", *words_])
def controls_of(key_, s):
  """A stop, a pause or a resume on its way, in the words that it will have."""
  acts_ = [re.fullmatch(r"(stop|pause|resume)\((?:'([^']*)')?\)", each) for each in s.line.get("code", "").strip().split("; ")]
  if not all(acts_): return None
  names = [each[2] for each in acts_ if each[2]]
  return Said(view.talk, key_, s.at, me.who, names[0] if len(names) == 1 else "", sort=acts_[0][1], by=key_, names=under_it(*names) if acts_[0][1] == "stop" else names, plain=True, got=s.got)
def unsent():
  """What he sent and no row holds yet, as it will stand there. A pause holds once its program is over."""
  return [controls_of(key_, s) or Said(view.talk, key_, s.at, me.who, s.line.get("text") or typed_as(s.line.get("code", ""), s.line.get("did")), code=s.line.get("code", ""), did=s.line.get("did", ""), plain=s.line["do"] == "run" and (s.line.get("did") or "/")[0] == "/", got=s.got) for key_, s in sent.items() if s.line["do"] in ("say", "ask", "run") and s.line.get("in") == view.id and ((not (a := view.talk.acts.get(f"run{s.row}")) or a.end is None and controls_of(key_, s)) if s.line["do"] == "run" else s.row not in view.talk.here)]

def drawn(one):
  return show("sets" if is_a("run", one[0]) else "programs", one) if isinstance(one, list) else show(one.sort, one) if isinstance(one, Said) else show("command" if one.kind == "run" else "program", one)
def drawn_row(one):
  """A row as the last frame had it, until a word comes or it asks for a frame of its own."""
  me.drawing = key_ = key_of(one)
  try: return as_before(sight.drawn, (view.id, key_), lambda: drawn(one), me.seq, live=me.grew)
  finally: me.drawing = ""

def afar(node, name, low, high, parts):
  """A tall widget with empty rows far from the screen. low and high count from its end. What was never laid out is named in all levels."""
  kind, how, *inside = node
  if kind == "b" and inside: return [kind, how, afar(inside[0], name, low, high, parts)]
  if kind != "c": return node
  those, made, least, most = inside[0], [], 0, 0
  many = 64 if len(those) > 64 else 1  # counted from its beginning, so what follows leaves the parts before as they are
  for n in reversed(range(0, len(those), many)):
    part_, key_ = those[n:n + many], f"{name} {n}"
    if sight.parts.get(key_) != part_: me.laid.pop(key_, None)
    parts[key_], tall = part_, me.laid.get(key_)
    if tall and (least > high or most + tall < low): made.append(text("\n" * (tall - 1)))
    else:
      each = part_[0] if many == 1 else column(*part_)
      made.append(column(each if tall and tall <= 3 * me.height else afar(each, key_, low - most, high - least, parts), named=key_))
    least, most = least + (tall or 0), most + (1 << 60 if tall is None else tall)
  return [kind, how, made[::-1]]

def rows_now():
  if folds != sight.folds: sight.folds = {**folds}; sight.drawn.clear()  # what he opens shows at once, and also while the link is cut
  new = [s for s in unsent() if not (s.plain and s.text[:1] == "/" and 0 <= me.now - s.at < 0.3 and not again(0.3))]  # most are done by then and give one quiet line. The clock stands before it while furb is silent
  return [*page(), *new], [*page_keys(), *map(key_of, new)]
@draws("room")
def room(below):
  """The rows from where he reads upwards, one and a half screens of them."""
  (rows, keys), t = rows_now(), view.talk
  if keys != sight.stood.get(view.id): me.urgent = False  # a row that is new and one from before would be taller together than either page
  if not rows and me.barred and not view.id: return middle(text((me.barred, "warn")))
  if not rows and t.come and not fresh(): older()
  if not rows and (halts() or is_removed()): return middle()
  if fresh() and not (rows and (me.parts or halts() or questions())): return column(middle(), box(show("welcome"), edge="none", left=(side_ := max(0, me.width - 84) // 2), inset=side_), middle(), grow=True)
  if not rows or news.opens and not t.had and reaches(lets.most, lambda: vars(me).update(near=me.now)): return middle(text(*shine("Loading the session", "dim")) if me.now - (me.near if rows else me.began) >= 1 else again(1) or "")
  settles()
  still_ = reads_at() == (sight.last, me.skip)  # he did not move since the last frame
  top_ = place.top[2:] if news.opens and place.top[:2] == [place.key, place.skip] else []
  at_, tall, unknown_ = heights(keys)
  if place.key and place.key not in at_:  # it went into a row with others, or is gone: the one above is still there
    was = above_it()
    to = key_of(row_) if (row_ := on_page(place.key)) else next((k for k in was if k in keys), "")
    place.skip -= sum(me.laid.get(k, 1) for k in was[:was.index(to)]) if to in was else 0
    place.key = to
  place.skip = max(place.skip, 0) * bool(place.key)
  first, news.live, from_ = first_row(keys) * (not sight.hit), True, []  # what he found goes before what is new
  if not first and top_ and top_[0] in keys: first, *from_ = top_
  sight.place = reads_at() if still_ and not first else None
  at, skip = at_.get(first or place.key, len(rows) - 1), place.skip * (not first)
  if sight.to and sight.hit: at = at_.get(sight.hit[0], at)
  if sight.hold or sight.to or first or still_ and place.key:  # what gets shorter there can need a screen of rows below it
    own_ = min(skip, me.laid.get(keys[at], 1))
    while at < len(rows) - 1 and skip - own_ < me.height: at += 1; skip += me.laid.get(keys[at], 1)
  sight.last, sight.keys, sight.stood[view.id], below_, all_ = keys[at], keys, keys, tall[-2 - at] + skip, tall[-1]
  made, left, parts = [], me.height * 3 // 2 + skip, {}
  low, high = (-1 << 60, 1 << 60) if first or sight.seek or sight.to or sight.hold else (skip - me.height, skip + 2 * me.height)  # what he goes to, seeks or opens can stand anywhere
  unknown_ = unknown_[bisect.bisect_left(unknown_, min(at + 1, at_.get(news.start, at + 1))):]
  far = [[keys[n], with_line(keys[n], drawn_row(rows[n]) or "")] for n in [*unknown_, *(n for n in range(at + 1, len(rows)) if keys[n] in me.laid and isinstance(rows[n], Act))][:120]]  # how much stands below, and above it of what is new
  if unknown_[120:]: again(0.05)
  while at >= 0 and left > 0:
    if node := drawn_row(rows[at]):
      node, tall_ = lit_row(keys[at], node), me.laid.get(keys[at])
      if not tall_ or tall_ > 3 * me.height: node = afar(node, f"part {keys[at]}", low, high, parts)
      made.append([keys[at], with_line(keys[at], node)])
      left, low, high = left - (tall_ or 1), low - (1 << 60 if tall_ is None else tall_), high - (tall_ or 0)
    at -= 1
  t.top = born(rows[at - 16]) if at >= 16 else 0  # what it would ask for again is not let go
  for key_ in sight.parts.keys() - parts.keys(): me.laid.pop(key_, None)
  sight.parts = parts
  if (at < 16 or place.key and all_ - below_ < 6 * me.height) and t.first and not (t.whole or hides()):  # so they are here before he is there
    older(); t.top = 0
    if at < 0: made += [["", text(*shine("loading more", "dim"), lead="  ")]]
  if len(sight.drawn) > 1000: sight.drawn.clear()
  return feed(made[::-1], skip, seek=sight.seek or "", hit=sight.hit, to=sight.to, first=first, into=[n + lined(first) for n in from_], far=far, clear=sight.over, hold="" if sight.to else sight.hold, stay=sight.last != keys[-1] or skip > 0 or sight.up, up=sight.up, still=still_, calm=not setting("motion", True), yields=holder().over or me.height < 32 and bool(asked_here()), above=sight.above and key_of(sight.above), bar=[max(0, all_ - me.room - below_), me.room, all_])

def above_it(): return sight.keys[sight.keys.index(place.key)::-1] if place.key in sight.keys else ()
def settles():
  """Where the painter left the page, said only when that changed: at its end it follows what comes, else it stays at his row."""
  if reads_at() == sight.place:
    sight.up = sight.up and not me.skip
    place.key, place.skip = ("", 0) if sight.last == sight.keys[-1] and not me.skip and not sight.up else (sight.last, me.skip)
    place.top = begins_at()
  sight.place = None
def begins_at():
  """The row with which the screen begins, which of its lines, and of how many."""
  left_ = place.skip + me.room
  for k in above_it():
    if k not in me.laid: break
    if left_ <= (tall_ := me.laid[k]): return [place.key, place.skip, k, tall_ - left_ - lined(k), tall_ - lined(k)]
    left_ -= tall_
  return []

lets = types.SimpleNamespace(at=0.0, every=10, most=3000, sessions=3)  # seconds between its looks, rows kept of a session, sessions kept
@on("rows", "sessions")
def _(*_):
  """Let go of what is long out of sight. The daemon has it still."""
  if me.now - lets.at < lets.every: return
  lets.at = me.now
  near_ = {view.id, *(each.id for those in (view.was, view.ahead) for each in those[-lets.sessions:])}
  for t in [*talks.values()]:
    if t.id not in near_ and t.come and t.state.get("does") != "asks" and not any(q["to"] in ("@people", me.who) for q in t.state.get("asks", ())): leaves(t.id)
    elif (t.id != view.id or not place.key and sight.seek is None) and (gone := t.lets_go(lets.most, t.top)):
      for key_ in gone if t.id == view.id else (): me.laid.pop(key_, None)
      sight.drawn.clear(); me.seq += 1  # else the kept page holds them
  for key_ in sorted((key_ for key_, had in seen.items() if not had["way"]), key=lambda k: seen[k].get("used", 0))[:-400]: del seen[key_]

def walks(at, skip, last, high, room):
  """The row at the edge of the screen, `skip` rows on from that at `at`, and how much is past it. high: None or a guess, not measured."""
  while at < last and (tall_ := high(at)) is not None and skip >= tall_: skip -= tall_; at += 1
  rest_ = 0
  for n in range(at, last + 1):
    if (tall_ := high(n)) is None or (rest_ := rest_ + tall_) - skip >= room: break
  else: skip = rest_ - room
  while skip < 0 and at: at -= 1; skip += high(at, 4)
  return at, skip
def scroll(rows):
  """Move by so many rows, up when it is above zero."""
  sight.opened = ""
  if not (keys := page_keys()[::-1]): return
  settles()
  skip = place.skip + rows
  sure = 4 if skip > 20 * me.height else None  # the painter measures a row that no frame had, and only a leap over hundreds guesses
  at, skip = walks(nth(keys, place.key, 0), skip, len(keys) - 1, lambda n, guess=sure: me.laid.get(keys[n], guess), me.room)
  ends_ = not at and skip <= 0
  if ends_ and (rows <= 0 or not (running() or me.falls)): to_end()
  else: place.key, place.skip, sight.up = keys[at], max(skip, 0), ends_ or rows > 0 and me.falls  # a turn up holds what is written, also with nothing above or while the page closes
key("wheelup")(lambda: scroll(me.turned))
key("wheeldown")(lambda: scroll(-me.turned))
key("pageup")(lambda: scroll(me.room // 2))
key("pagedown")(lambda: scroll(-(me.room // 2)))
key("ctrl+home")(lambda: scroll(1 << 20))

def holds(key_, name):
  """Its first row stays under his pointer."""
  folds[name] = not folds.get(name)
  opens(f"row {name}", (lambda: holds(key_, name)) if folds[name] else None)
  sight.opened, sight.hold, sight.how = key_, key_, "stays" if "|" in name[:-1] else "opens"  # a line of a program stays
  me.dirty = True

BEHIND = re.compile(r'<pasted lines="(\d+)">\n|!\[([^\]\n]+)\]\(((?:[^()\n]|\([^()\n]*\))+)\)')
IMAGE = re.compile(r"\.(png|jpe?g|gif|webp|bmp|tiff?|heic)$", re.I)
NAMED = re.compile(r"(?<![\w@$/.~-])(?:@\"[^\"\n]+\"|@(?:[\w.~/-]*[\w/]|(?:~|\.\.?)(?!\.))|\$[a-z][\w:-]{2,})(?![\w/-])")
SIGN = 0xE000  # the first of the signs that stand for one thing each in a text: a paste, a picture or a file

SESSION = r"@(?P<name>(?:[^@()\n]|(?<![\s,:;])@)+) \(session (?P<id>\S+) of (?P<place>[^()\n]*)\)"  # as the name of one goes out, which can hold blanks, and behind @ its machine
STANDS = re.compile(rf"[{chr(SIGN)}-{chr(SIGN + 999)}]|(?<![\w@$/.~-]){SESSION}|{NAMED.pattern}")

def titled(what):
  rows = what.split("\n")
  if not rows[1:]: return f"{len(what):,} characters"
  if re.search(r"(?m)^(diff --git |@@ -\d)", what): return f"diff +{sum(r[:1] == '+' and r[:3] != '+++' for r in rows)} −{sum(r[:1] == '-' and r[:3] != '---' for r in rows)}"
  sort = "fault " if "Traceback (most recent call last)" in what else "JSON " if what.lstrip()[:1] in ("{", "[") and what.rstrip()[-1:] in ("}", "]") else ""
  return f"{sort}{len(rows):,} lines"
def label(kind, what, name=""):
  return {"picture": f"⊡ {name or what.rpartition('/')[2]}", "paste": f"≡ {titled(what)}"}.get(kind, f"≡{what}").replace(" ", "\u00a0")

@functools.lru_cache(200)
def parted_in(said):
  """A message with one sign for each paste and picture, and what each stands for: [kind, what, name]."""
  text_, things, at, seek = "", [], 0, 0
  while m := BEHIND.search(said, seek):
    seek, end = m.end(), m.end()
    if m[1]:
      rows = said[end:].split("\n", int(m[1]))
      if len(rows) <= int(m[1]) or not rows[-1].startswith("</pasted>"): continue
      end, thing = len(said) - len(rows[-1]) + 9, ["paste", "\n".join(rows[:-1]), ""]
    elif IMAGE.search(m[3]): thing = ["picture", m[3], m[2]]
    else: continue
    text_ += said[at:m.start()] + chr(SIGN + len(things)); things.append(thing)
    at = seek = end
  return text_ + said[at:], things

def dressed(node, things, key_):
  """A text of the page with each thing in it by its words, and the opened ones below."""
  kind, how, inside, *more = node
  if kind in "cr":
    made_ = []
    for each in inside:
      made_.append(dressed(each, things, key_))
      for piece in each[2] if things and each[0] == "t" else ():
        for n in [ord(sign) - SIGN for sign in piece[0] if SIGN <= ord(sign) < SIGN + len(things)]:
          if folds.get(f"pasted {n} {key_}"): made_.append(aired(text(things[n][1], role="code"), "quiet", edge="none", pad=2))
    return [kind, how, made_, *more]
  if kind == "b": return [kind, how, dressed(inside, things, key_), *more]
  if kind != "t" or how.get("role") == "code": return node
  made_ = []
  for said, look_, *on_ in inside:
    at = 0
    for m in STANDS.finditer(said) if not on_ else ():
      n, end = ord(m[0][0]) - SIGN, m.end()
      if 0 <= n < len(things): word_ = [label(*things[n]), f"chip-{things[n][0]}", f"pasted {n} {key_}" if things[n][0] == "paste" else f"file {things[n][1]}"]
      elif m[0][0] == "@" and (to := session_of(m["id"] or m[0][1:])): word_ = [f"{icon('agent')[0]}{name_of(to['id'])}", "chip-agent", f"goes {to['id']}"]
      elif not m["id"] and re.search("[/.~$]", m[0]): word_ = [m[0], "chip-file" if m[0][0] == "@" else "chip-skill", f"orders /skills {m[0][1:]}" if m[0][0] == "$" else f"file {m[0][1:].strip(chr(34))}"]
      else: continue
      made_ += [[said[at:m.start()], look_], word_]; at = end
    made_.append([said[at:], look_, *on_])
  return [kind, how, [p for p in made_ if p[0]], *more]

def said_by(key_): return next((s for s in view.talk.log if s.key == key_), None)
def paste_of(rest):
  n, _, key_ = rest.partition(" ")
  s = said_by(key_)
  return "".join(each[1] for each in (parted_in(whole_of(s))[1] if s else [])[int(n):][:1])
press("pasted", tip=lambda rest: in_one(first_of(paste_of(rest)), folds_it(f"pasted {rest}")))(lambda rest: holds(rest.partition(" ")[2], f"pasted {rest}"))

def queued(s):
  """Whether no reply has read a message yet that came more than a second ago."""
  return s.row > s.talk.state.get("read", 0) and not s.own and not s.to and not before(s.at + 1)
@draws("marks")
def marks(below, s):
  if not hasattr(s, "got"):
    if waits_ := queued(s): again(1)  # a frame of its own, since the first letter of a draft takes the way back away
    return [(f"{keyed('up')} edit", "accent", "unsays"), ("  ", "")] * (waits_ and not draft.text and getattr(waits_still(), "row", 0) == s.row) + [("queued  ", "dim")] * waits_ + [(clock(s.at), "faint", f"tell when {s.at}")]
  if before(s.at + 0.3): return [("not delivered yet", "warn")] * (s.at > me.now)  # the clocks stand while nobody answers
  if not s.got and unreached(far_ := stands.get(s.talk.id, {})): return [(f"waits for {far_['at']}", "dim")]
  return [icon("done"), ("received", "dim")] if s.got else shine("sending", "dim" if me.now - s.at < 5 else "warn")

def beyond(said, key_):
  """A long text cut to its first lines, and the row that opens it."""
  rest, open_ = said.count("\n") - 11, folds.get(f"more {key_}")
  if rest < 18: return said, None
  return said if open_ else "\n".join(said.split("\n")[:12]), text(("show less" if open_ else f"… {rest:,} more lines", "dim"), on=f"more {key_}", cut=True)
press("part", tip="click to open or fold it")(lambda rest: holds(rest.partition(" ")[0], f"part {rest}"))
press("more", tip=lambda key_: in_one(when(s.at) if (s := said_by(key_)) else "", folds_it(f"more {key_}")))(lambda key_: holds(key_, f"more {key_}"))
def whole_of(s, what="text"):
  """The whole text of a row, which holds 8 kB: the rest comes once he sees or seeks it."""
  left, row = "cut" if what == "words" else "left", s.last if what == "value" else s.row
  if getattr(s, left) and (got := given("whole", 1e9, s.talk.id, row=row)):
    if sight.opened: sight.hold = sight.opened  # what comes stands above what he saw, and his row stays
    vars(s).update({left: 0, what: said_in(got) if what == "text" else got["text" if what == "more" else what]})
  return getattr(s, what)

def hour_beside(said, right):
  """A message with its hour in its first row, or in one of its own above a list or a fence."""
  first, _, more_ = said.partition("\n")
  if not re.match(r"(?!\d+[.)] )[^\W_][^[]*$", first) or more_[:1] not in ("", "\n"): return column(text("", right=right), markdown(said))
  return column(text(*inline(first), right=right), *["", markdown(more_.strip("\n"))] * bool(more_.strip()))
def cut_of(s):
  """The cut of the past that this question of the agent to itself, or its answer, became."""
  if s.to != "itself": return None
  log = s.talk.log; rest = [x for x in log[bisect.bisect_left(log, s.row, key=born):] if isinstance(x, Said) and (x.sort == "cut" or x.own and x.to == "itself")]
  gave_, cut_ = (next((x for x in rest if (x.sort == "cut") == each), None) for each in (False, True))
  return cut_ if gave_ and cut_ and gave_.row < cut_.row and (gave_.left or any(x.strip() and x in cut_.more for x in gave_.text.splitlines())) else None
@draws("talk")
def talk(below, s):
  """A message, or a row where it is between agents."""
  if cut_of(s): return None
  if s.writes: each_second()
  mine, own, right = s.who == me.who, s.own, show("marks", s)
  if own and s.to and not is_name(s.to) and s.to != "itself": right = [("not read yet  " if s.row in s.talk.state.get("unread", ()) else "read  ", "dim"), *right]
  said_ = whole_of(s)
  to = [(" to everyone" if s.to == "@people" else f" to {s.to}", "dim")] if s.to not in ("", me.who) else []
  about = [(f" about {short(s.about, 60) if " " in s.about else tailed(homed(s.about), 60)}", "dim")] if not re.fullmatch(r"([a-z]+\d+)?", s.about) else []
  if is_name(s.who):
    (said, things), edge = parted_in(said_), edged("you" if mine else "dim")
    shots_ = [thing[1:] for thing in things if thing[0] == "picture"]
    if mine and me.parts: edge["right"], right = pieces(right), None  # beside his words
    said, more_ = beyond(said, s.key)
    head = [("you" if mine else s.who, "bold you" if mine else "bold"), *to, *about] if to or about or not mine else None
    beside_ = None if head else right
    if s.plain and said[:1] != "/": body = column(*[text(*(row_ or [""]), role="code", right=None if n else beside_) for n, row_ in enumerate(by_line(python(said)))])
    else: body = text((said, "bold"), right=beside_) if s.plain else text(*inline(said), right=beside_) if "\n" not in said and "[" not in said else markdown(said) if head else hour_beside(said, right)
    return column("", plate(column(head and text(*head, right=right, cut=True), show("with words", shots_) if shots_ else None, dressed(body, things, s.key), more_), "fill", **edge))
  if not own or s.to and not is_name(s.to):  # what agents say to each other is one row, and a press opens it
    open_ = is_more(s)
    names = [(s.who, "", f"goes {s.who}"), (" asks " if s.ask else " to ", "faint"), (s.to or s.talk.name, ""), *about]
    if not open_: return column("", text(*names, (f"  {short(unmarked(said_), 200)}", "dim"), lead=icon("folded"), right=spaced(*right), **INSET, **unfolds(s)))
    return column("", box(column(text(*names, right=[*right, icon(" open")], **unfolds(s)), markdown(said_)), **BARE))
  if until_ := s.quiet == "waits" and ("you resume the agent" if held_of(s.talk.state) else awaited(s.talk) and "the work above is done"): return more_of(s, text((f"Will say once {until_}: ", "faint"), (f"“{short(unmarked(said_), 400)}”", "dim"), lead=icon("open" if is_more(s) else "folded"), **INSET, **unfolds(s)), what="text")
  return column("", box(column(text((s.who, "bold"), *to, *about, right=right, cut=True) if to or about else None, dressed(markdown(said_, base="dim" * bool(s.quiet)), [], s.key), *([text(), text((s.why, "dim"), lead=icon("stopped" if s.why[:4] == "Stop" else "failed", "dim"), most=3)] if s.why and (s.why[:4] == "Stop" or not dry_in(s.talk)) else [])), **BARE))

@draws("cut")
def _(below, s):
  """A line across the page where a past was cut. A press opens what the agent kept."""
  was, now_ = read_around(s.row)
  said = s.text + f" from {size(was)}{f' to {size(now_)}' * (now_ > 0)} tokens" * (was > now_ and s.sign != "anew")
  return more_of(s, text((f"{said} ", "dim"), lead=("── ", "line"), rest=("─", "line"), right=(f" {clock(s.at)}", "faint"), **INSET, **unfolds(s)), ("The agent starts fresh" if s.sign == "anew" else "The agent goes on from this summary") + ". You can still read everything above")
def unfolded(open_): return [icon(" open")] * bool(open_)
def is_more(s): return folds.get(f"more {s.key}")
def unfolds(s): return {"cut": True, "on": f"more {s.key}"}
def more_of(s, row_, about_="", what="more"): return column("", row_, box(column(*[text((about_, "dim")), ""] * bool(about_), markdown(whole_of(s, what))), edge="none", left=4, inset=2) if is_more(s) else None)
@draws("note")
def noted(below, s):
  if s.more and (a := s.talk.acts.get(getattr(s, "held", ""))) and a.end is None and (not a.code or a.runs.get("stuck")): return again(1)  # its next try can fail too, and letters that grow draw no other row anew
  row_ = lambda sign, **o: text((s.text, "dim"), lead=icon(sign), **INSET, **o)
  return more_of(s, row_(s.sign if s.sign != "came" or is_more(s) else "folded", right=unfolded(is_more(s)), **unfolds(s))) if s.more else column("", row_(s.sign, on=s.on))

@draws(*CONTROLS)
def _(below, s):
  if s.by == s.text: return None  # its end, told by itself: one that begins again, or whose stop stands above
  by, of, did = s.talk.acts.get(s.by), s.talk.acts.get(s.text), CONTROLS[s.sort].lower()
  if not of and re.fullmatch(r"\w+\d", s.text) and not session_of(s.text) or of and not of.by and of.kind not in PROGRAMS: return None
  way_ = hasattr(s, "got")  # it is on its way
  his = by and by.kind == "run" and not for_itself(by) or way_
  if s.sort == "pause" and [on_ for row, (_, on_) in sorted(s.talk.holds.get(s.text, {}).items()) if way_ or row < s.row][-1:] == [True]: return None  # it was paused already
  who = "You" if way_ or by and by.who == me.who else by.who if his and by.who else s.talk.name or "furb"  # a reply bears its account
  of_ = [b for b in map(s.talk.acts.get, s.names) if b and b.by and not is_asked(s.text) and (s.sort != "stop" or b.end is None or stopped(b))]
  if (of or of_) and s.sort != "stop" and not his: return None  # a kit holds them until its rules came
  if s.sort == "stop" and not of_ and by and by.who == "furb": return None  # it put the session away
  what = some_of([thing_of(b, max(9, me.width // len(of_[:3]) - 18)) for b in of_], 3) or ("the program" if s.text in s.talk.acts else "its question" if is_asked(s.text) else s.text or ("everything" if s.sort == "stop" else "itself" if who == s.talk.name else "the agent"))
  then = "" if s.text or s.sort == "resume" or s.sort == "pause" and of_ or who != "You" else "  Waiting for you" if s.sort == "stop" else "  What's running may finish, and nothing new starts"
  agent = next((helper(b) for b in of_ if s.sort == "stop" and b.kind == "ask" and session_of(helper(b))), "")
  if agent: then = f"  Open {name_of(agent)} to go on from there"
  elif s.sort == "stop" and of_ and all(b.end is None or (p := s.talk.acts.get(b.by)) in s.talk.log and any(map(stopped, p.shown[-1:])) for b in of_): return None  # the row of the work says so
  return column("", text((f"{who} {did} ", "dim"), (short(what, max(24, me.width - 30 - measured(who + then))), "dim"), (then, "faint", *[f"goes {agent}"] * bool(agent)), lead=icon("next" if s.sort == "resume" else did), right=show("marks", s) if way_ else [(clock(s.at), "faint")], **INSET))
