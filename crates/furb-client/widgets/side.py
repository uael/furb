aside = types.SimpleNamespace(first=0, seen="", late=set(), kits={}, goes=0, turned=0, shows="", now="")  # seen: the row for which it turned last. late: the cards that still fold, and goes: when. kits: which cards keep their row. turned: when he pressed a card.

def breadth():
  return next((wide for least, wide in ((180, 48), (140, 40), (110, 34)) if me.wide >= least), 0) if view.id and not me.parts and (show("side at") or not is_hidden()) else 0
def bar(parts, wide, of=1.0):
  """Shares of a whole as a line, each (share, look). A cell looks as the share at its middle."""
  ends = [*itertools.accumulate(share for share, _ in parts)]
  all_ = ends[-1] if ends else 0
  full = min(wide, max(round(all_ / (of or 1) * wide), int(all_ > 0)))
  looks = [next(look_ for end, (_, look_) in zip(ends, parts) if (n + 0.5) * all_ < end * full) for n in range(full)]
  return [*[("━" * len([*some]), look_) for look_, some in itertools.groupby(looks)], ("━" * (wide - full), "line")]
def gauge(line, wide, at, on):
  """That line with one mark at a share of it, which lights under the pointer and says what it means."""
  signs = [(s, look_) for said, look_ in line for s in said]
  if wide > 8 and 0 < at < 1:
    spot = int(wide * at); signs[spot] = "┿", "dim"
    for n in range(max(0, spot - 1), min(wide, spot + 2)): signs[n] += (on,)  # one cell alone is hard to point at
  return [("".join(each[0] for each in those), *more) for more, those in itertools.groupby(signs, lambda each: each[1:])]


def paid(s): return s.get("cost") and f"${s['cost']:,.2f}"
def called(s): return s.get("name") or short(s.get("first", ""), 40) or "a new session"
def ends_of(those):
  """Each project and worktree by the shortest end of its folder that no other one of its machine bears, as the daemon says it."""
  ends = {(at, top): [(at, top[k:]) for k in range(len(top) - 1, -1, -1) if top[k] == "/"] for s in those for at in [s.get("at", "")] for top in (top_of(s), where(s))}
  borne = collections.Counter(itertools.chain(*ends.values()))
  return {place_: next((end[1][1:] for end in each if borne[end] == 1), "") or place_[1] for place_, each in ends.items()}
by_end = still(lambda: ends_of(open_ones())), still(lambda: ends_of(every_session()))
def top_of(s): return str(s.get("top") or s["folder"])
def where(s): return s.get("tree") or top_of(s)  # a worktree is a place of its own, as a clone
def spot_of(s): return s.get("at", "") + where(s)  # two machines can each have that folder
def project_name(s, of=top_of): return by_end[not awake(s)]().get((s.get("at", ""), of(s))) or basename(of(s)) or "/"
def stands_in(s): return project_name(s, where)
borne_by = still(lambda: collections.Counter((top_of(s), called(s)) for s in open_ones()))
def told_apart(s): return called(s) + f"@{stands_in(s)}" * (borne_by()[top_of(s), called(s)] > 1 and bool(s.get("name")))  # two worktrees of a project can each have one of this name
def name_of(id):
  s = stands.get(id); return (f"{called(s)} of {project_name(s)}" if top_of(s) != top_of(stands.get(view.id, s)) else told_apart(s)) if s else "you" if id == me.who else id
def awake(s): return s.get("does") != "ended"
open_ids = still(lambda: [id for id, s in stands.items() if awake(s)])
def open_ones():
  """The sessions that did not end, few of the thousands of a year."""
  return [stands[id] for id in open_ids() if id in stands]
def begun(s):
  """Who stands at the head of those that began each other: a session that a person began."""
  for _ in range(9):
    if not (up := stands.get(s["by"])) or not awake(up): break
    s = up
  return s
@framed
def near(below=""):
  """The open sessions of this project and those that they began elsewhere, in the order of the list. below: its projects count too."""
  own = in_view().get("project")
  return [s for those in places().values() for s in those if own in (s["project"], begun(s)["project"]) or below and top_of(s).startswith(f"{below}/")]
def pinned(): return marks_of("pins")
def in_groups(): return me.notes.get("groups") or {}
@framed
def places():
  """The open sessions by his group or by folder: the pinned, then the newest. The worktrees of one project stand together, that of the newest that a person began first."""
  groups, pins, got, new = in_groups(), pinned(), {}, {}
  for s in sorted(open_ones(), key=lambda s: (s["id"] not in pins, -s.get("born", 0))):
    got.setdefault(groups.get(s["id"]) or spot_of(s), []).append(s)
    new[s["project"]] = max(new.get(s["project"], 0), begun(s).get("born", 0))
  return dict(sorted(got.items(), key=lambda each: (each[0] == spot_of(each[1][0]), -new[(project := each[1][0]["project"])], project, bool(each[1][0].get("tree")), -max(begun(s).get("born", 0) for s in each[1]))))
def unread(s):
  """Whether it said something that he has not seen, in a session that he began or where he looked before."""
  said = s.get("said") or {}
  return said.get("who") not in (None, me.who) and said["at"] > me.notes.get(f"seen.{s['id']}", 0 if s["by"] == me.who else me.now)
@on("state", "sessions", "leaving", "view", "focused", "strikes")
def _(*_):
  at = (in_view().get("said") or {}).get("at", 0)
  if looks() and at > me.notes.get(f"seen.{view.id}", 0): note(f"seen.{view.id}", at)
def now_of(s):
  """How a session stands and since when. What he sent counts before furb answers, and no pause of a call."""
  how, at, began, t = s.get("does", "rests"), s.get("since") or me.now, s.get("began") or s.get("since") or me.now, talks.get(s.get("id"))
  if s.get("id") == view.id and how not in ("ended", "opens"):
    held_ = held_of(s)
    if "" in held_ and how != "paused": return "paused", max([one.at for one in unsent() if one.sort == "pause"], default=me.now)
    if how in ("paused", "rests") and not held_: how, at = ("works", began) if goes_now() else ("rests", at)
    s = {**s, "does": how}
  if how == "away": return "waits", at
  if (dry := dry_in(t) if t else None) and is_here(s) or held_back(s):  # of the one in view the talk says why at once
    why_ = dry.runs["stuck"] if dry else s
    return "waits" if why_.get("until") or why_.get("turn") else "halted", dry_since(dry) if dry else at if how == "halted" else began
  if how == "waits" and (b := awaited(t)): return how, me.now - b.lasted
  if how == "works" or how == "asks" and not asks_him(s): return "works", began
  mine_ = [p.at for p in sent.values() if p.line["do"] == "say" and (p.line.get("in") or view.id) == s.get("id")] + [x.at for x in (t.log[-1:] if t else ()) if is_his(x) and x.row > s["row"]] if how == "rests" and me.linked else ()  # its row comes before the state that knows it
  return ("works", mine_[0]) if mine_ else (how, at)
def does(s): return now_of(s)[0]
def awaited(t):
  """The call for whose end it waits, when this window has its rows, a paused one last."""
  held_ = {*t.state.get("held", ())} if t else ()
  return min((b for b in running(t) if (b.by or "")[:5] not in ("", "first") and b.kind not in PROGRAMS), key=lambda b: (bool(held_ & {b.name, b.by}), b.row), default=None) if t else None
def dry_in(t): return next((a for a in running(t) if a.kind == "reply" and a.wrote is None and a.runs.get("stuck")), None)
def held_since(s): return next((r["since"] for r in s.get("runs", ()) if r.get("stuck")), s.get("last", 0))  # an end moves `last`
def held_back(s):
  """Whether furb itself failed at it, or no reply comes for a reason that stood longer than a moment."""
  if s.get("does") != "works" or s.get("why") in (None, "", "as many agents work as the settings allow"): return s.get("does") == "halted"
  wait = 4 + held_since(s) - me.now
  if wait > 0: again(wait)
  return wait <= 0
def newest(those): return max(those, key=lambda s: s.get("last", 0))
def cannot(s): return held_back(s) and not s.get("until")  # what goes on by itself needs nobody
def asks_now(s): return bool(asks_him(s)) and not cannot(s)  # also while it works on or is paused
def needs(s): return asks_now(s) or cannot(s) or unset(s)
def unset(s): return s.get("made") == "failed"  # the script of its new folder
def waits_on(s):
  """The session for whose answer it waits, one of its own project first."""
  name, _, place = s.get("on", "").partition("@")
  end = place and "/" + place.lstrip("/")
  those = [each for each in stands.values() if name and name in (each["id"], each["name"]) and (where(each).endswith(end) or top_of(each).endswith(end))]
  return name_of(min(those, key=lambda each: [not where(each).endswith(end), *(each.get(of) != s.get(of) for of in ("project", "tree"))])["id"]) if those else s.get("on", "")
def stood_(s): return "asks" if asks_now(s) else "halted" if unset(s) else does(s)
def how_of(s):
  """What its row, a count and an app say of it: it waits for somebody or an hour, while what its own command does is work."""
  how = stood_(s)
  return "works" if how == "opens" or how == s.get("does") == "waits" and not (s.get("on") or s.get("until")) else how
def busy(s): return not unreached(s) and does(s) in ("works", "opens", "waits")
def sign(s):
  """How a session stands, as one sign. Only in view it turns: nobody reads beside ten that turn."""
  match stood_(s):
    case "asks" | "paused" as how_: return icon(how_)
    case "halted": return icon("stuck")
    case "works" | "opens": return f"{spin() if is_here(s) else '·'} ", "accent turns aside"
    case "waits": return "· ", "accent aside"
  return icon("unread") if unread(s) else ("  ", "")
def doing(s):
  how = does(s)
  if how == "opens": return f"waking up {s.get('why', '')}".rstrip()
  if asks_now(s): return "paused: " * (how == "paused") + short(unmarked(s["question"]), 60)
  if made_ := {"runs": "setting up its folder", "failed": "setup failed"}.get(s.get("made")): return made_
  if to := unreached(s).replace(" is", ",", 1) or waits_on(s): return f"waits for {to}"
  if how == "waits" and s.get("until"): return f"until {clock(s['until'])}"
  if how == s.get("does") == "waits": return thing_of(b, 60) if (b := awaited(talks.get(s["id"]))) else short("".join(done_by(re.sub(r"^(reply|run)\d+$", "", s.get("why", "")))), 60)
  return how if how in ("paused", "ended") else short(bared(s.get("why", "")), 60) if how in ("halted", "waits") else ""
def since(s):
  how, at = now_of(s)
  return f"quiet {seconds(me.now - s['last'])}" if busy(s) and how != "opens" and me.now - (s.get("last") or me.now) > setting("quiet", 1200) else "" if not s.get("since") or how == "opens" else seconds(int(me.now - at)) if how in ("works", "waits", "asks") and me.now - at < 86400 else clock(at)
def aged(s):
  """For how long it does that, in three signs. Only the first minute counts its seconds."""
  if (said := since(s))[:5] == "quiet": again(60); return " ".join(said.split(" ")[:2])
  how, at = now_of(s)
  past = max(0, int(me.now - at))
  if how != "rests" or past < 3600: again(1 - me.now % 1 if past < 60 and how != "rests" else 60 - past % 60)
  return "now" if how == "rests" and past < 60 else "" if past < 1 else seconds(past).split(" ")[0] if past < 86400 else f"{past // 86400}d"
def alive(): return [s for s in open_ones() if (asks_now(s) or s["does"] != "paused")]
def counted(those, wide=999):
  """How many ask him, work and are held, as much as fits."""
  hows = collections.Counter(map(how_of, those))
  asks_, work_, new = hows["asks"], hows["works"], sum(unread(s) for s in those if not asks_now(s))
  told_ = lambda n, word, ink: [(f"  {n} {word}", ink)] * bool(n)
  him = f"ask{'s' * (asks_ == 1)}"
  return sum(in_room(wide, ("asks", told_(asks_, him, "warn")), ("stuck", told_(hows["halted"], "stuck", "warn")), ("new", told_(new, "unread", "accent")), ("work", [("  ", ""), *shine(f"{work_} working")] if work_ else []),
    ("late", told_(hows["waits"], "waiting", "dim")), ("held", told_(hows["paused"], "paused", "warn")), ("asks", told_(asks_, f"{him} you", "warn"))).values(), [])  # each count before the word that says whom
draws("session", "fleet", "model", "card")(lambda below, *x: [])  # see kits/README.md


draws("logo")(lambda below, top: None)  # a kit gives the logo of a folder or a service here, in two columns
def mark_of(top): return [show("logo", top) or ("▪ ", "faint"), " "]
def says_of(s):
  return doing(s) or (short(unmarked(s["said"]["text"])) if unread(s) and not busy(s) else "")
def by_kits(room, those, *first):
  """What has room in a row, with what kits say last, whose long names lose their end."""
  return sum(in_room(room, *first, *[(n, fitting(*p, least=8, by=cut_off)) for n, p in enumerate(pieces(those))]).values(), [])
def session_row(s, wide, names):
  """How it stands, its name, what it does and how long. Under the pointer its last sign opens what he can do with it."""
  here, id, ago_ = is_here(s), s["id"], aged(s)
  pin, says = [(" ", ""), icon("rises", "faint")] if id in pinned() else [], "" if here else says_of(s)  # the talk says that
  name, look_ = told_apart(s) if in_groups().get(id) else called(s).removesuffix(f"@{s.get('at')}"), "bold" if here else "" if does(s) != "rests" or unread(s) else "dim"
  room_ = wide - 8 - max(3, len(ago_)); name = fitting(name, look_, post=[*pin, "  "])(room_); first = max(measured(name), names * (names <= room_))
  more_ = by_kits(room_ - first, show("session", s), ("says", (says, "faint"), fitting(says.removeprefix("until "), "faint", least=8)))
  lit_ = how_of(s) == "works" and begun(s) is s
  return row(text(*(shine(name[0][0], look_ or "ink") if lit_ else name[:1]), *name[1:], lead=[sign(s), " "], w=3 + first), text(*more_, right=[("  ", ""), (f"{ago_:>3}", "warn" if ago_[:5] == "quiet" else "faint" + " glow" * lit_), ("   ", "")], cut=True, grow=True), on="tell " * here + f"near {id}", over=[[], [("⋯", "dim", f"acts {id}"), (" ", "")]])
def card_of(key_, those, wide, open_, firsts):
  """A folder in two rows, and one of what the kits say."""
  s = those[0]
  own, git = key_ == spot_of(s), s.get("git") or any(map(is_here, those)) and changed_here() or {}
  title, at = project_name(s) if own else key_, s.get("at", "") if own else ""
  him, place_ = next(filter(needs, those), None), stands_in(s) if git.get("branch") else homed(where(s))
  on_, room_ = him and ("warn", f"needs {him['id']}"), wide - 8 - min(12, measured(title))
  says = fitting(called(him).removesuffix(f"@{at}"), *on_, least=5, most=max(5, room_ - 1), pre="  ", post=(f" {'asks' if asks_now(him) else 'setup failed' if unset(him) else 'stuck'}", *on_)) if him else counted(those, room_) or [("  ", ""), (aged(newest(those)), "faint")]
  top_ = in_room(wide - 6, ("says", says), ("title", fitting(title, "bold" if any(map(is_here, those)) else "")))
  sees, card = f"sees changes {s['id']}", f"project {key_}"
  lines_ = [(*p, sees) for p in changed_counts(git) or ([(f"  {many(git['files'], 'file')}", "dim")] if git.get("files") else [])]
  foot = in_room(wide - 3, ("lines", lines_), ("branch", fitting(git.get("branch", ""), "dim", sees, pre=[(icon("branch")[0], "dim", sees)], post="  ")), ("at", fitting(at, "number", f"machine {at}", post="  ")), ("place", fitting("" if place_ == title else place_, "faint", least=8, by=tailed))) if own else {"place": [(many(len(those), "agent"), "faint")]}
  kits_, name_ = show("card", s, open_, firsts.setdefault(s["project"], key_) == key_) if own else [], next((sign(s) for of in (needs, unread, busy) for s in those if of(s)), ("  ", ""))
  return [text(*top_["title"], lead=[own and show("logo", where(s)) or name_, " "], right=[*top_["says"], ("  ", ""), (icon("open" if open_ else "folded")[0].strip(), "dim")], cut=True, on=card),
    text(*[p for part in ("branch", "at", "place") for p in foot.get(part, ())], lead="   ", right=foot.get("lines"), cut=True, on=card), *[text(*by_kits(wide - 3, kits_), lead="   ", cut=True, on=card)] * aside.kits.setdefault((key_, open_), bool(kits_))]
def card_open(key_):
  """He opened it, or it stood above that one and this closed it: such a one folds once his pointer left the side, so what he pressed stays below it."""
  if me.parts: return key_ not in marks_of("shut")  # it has no cards
  if aside.late and aside.goes and not before(aside.goes): aside.late = set()
  return key_ in {me.notes.get("card"), *aside.late}
@on("rest")
def _(name, x=0, *_):
  aside.goes = 0 if name and (x < breadth() if side_at() == "left" else x >= me.wide - breadth()) else me.now + 0.6 * (not name)  # it says "" between two rows too
@on("strikes")
def _(*_): aside.goes, aside.turned = me.now, 0  # a key is no second press of a double click
def turns_card(key_):
  """Open the card of a folder, which closes the one that was open, or close it, in each window of his."""
  if me.now - aside.turned < STOOD: return  # the second press of a double click
  if me.parts: return turns_marks("shut", key_)
  was, order_, late = me.notes.get("card", ""), [*places()], key_ in aside.late
  above = {*order_[:nth(order_, key_)]}
  aside.late, aside.goes, aside.shows, aside.turned = {was, *aside.late} & above, 0, key_, me.now
  if late: return
  note("card", key_ * (key_ != was)); opens("side helps"); one("Beside").at = f"project {key_}"
  opens("side card", (lambda: turns_card(key_)) if key_ != was else None)
def few(those, key_):
  """Who of many that agents began has a row: who needs him, works or just did, or is in view."""
  most, late = max(3, me.height // 12), lambda s: s["does"] == "rests" and me.now - s.get("since", 0) < 10
  if any(map(late, those)): again(1)
  works_ = [s for s in those if busy(s) or late(s)][:most]
  shown_ = aside.kits.setdefault(key_, {s["id"] for s in those if not those[5:] or s in works_ or is_here(s)})
  shown_.update(s["id"] for s in those if needs(s))
  return [s for s in those if s["id"] in shown_]
NEW = [("  ", ""), ("+ New", "accent", "orders /new")]
def on_of(x): return x[1].get("on", "").removeprefix("tell ")
def list_at(): return f"near {view.id}" if breadth() else one("Beside").at  # where he is in the list
def list_rows(wide):
  """The rows of the list as (row, its session or those of a closed card), by card."""
  made, at, out, firsts = [], list_at(), int(not breadth()), {}  # over the page the sheet has the margin
  if not (before(aside.goes) if aside.goes else me.rests): aside.kits = {}  # under his pointer each card keeps its form and rows
  names = min(max((measured(called(s)) for s in open_ones()), default=0) + 4, 14 if wide < 44 else 18)
  for key_, those in places().items():
    open_, card = card_open(key_), f"project {key_}"
    ground = "fill" if any(map(is_here, those)) else "quiet"
    of = lambda on: "mark" if on.removeprefix("tell ") == at else ground
    cell = lambda x, s=None: (box(x, edge="none" if out else "level", pad=2, fill=of(on := x[1].get("on", "")), on=on), s)
    half = lambda top: (rim(top, wide + 2 + 2 * out, of(on := card * (top or not open_)), left=1 - out, on=on), None)
    rows = [cell(x, None if n else () if open_ else (*those,)) for n, x in enumerate(card_of(key_, those, wide, open_, firsts))]
    if open_:
      kept_ = few(helps := [s for s in those if begun(s) is not s], key_)
      left = [s for s in helps if s not in kept_]
      row_ = lambda s: cell(as_before(kept_side, s["id"], lambda: session_row(s, wide, names), me.seq + me.moved, s, wide, names), (s,))
      rows += [cell(text("")), *(row_(s) for s in those if s not in left)]
      if left: rows += [cell(text((f"{len(left)} more", "dim"), *counted(left, wide - 14), icon(" open" if (opened_ := key_ in marks_of("helps")) else " folded"), lead="   ", cut=True, on=f"helps {key_}")), *map(row_, left * opened_)]
      if key_ == spot_of(those[0]): rows.append(cell(text(("+  ", "accent aside"), ("New agent", "dim"), cut=True, on=f"begins {key_}")))
    made.append([half(True), *rows, half(False)])
  return made
@draws("sessions")
def _(below, wide, high=0):
  """What does not fit turns under the wheel."""
  high = max(5, high or me.height - 22) - 1
  parts, at_ = list_rows(wide), list_at()
  head = text(("Sessions", "bold"), *counted(alive(), wide - 18), right=NEW, cut=True, on="view sessions")
  rows = [x for part in parts for x in part]
  if len(rows) <= high: aside.first = 0; aside.seen = at_; return column(head, *[node for node, _ in rows])
  high -= 1
  if aside.seen != at_ and (own := [n for n, (x, _) in enumerate(rows) if on_of(x) == at_]): aside.seen, aside.first = at_, max(own[-1] - high + 2, min(aside.first, max(0, own[0] - 1)))
  if aside.shows in (all_ := [*places()]):  # what it opens is in sight with its head
    at = nth([x and x[1].get("on") for x, _ in rows], f"project {aside.shows}", 0)
    aside.first, aside.shows = max(aside.first, min(at, at + len(parts[all_.index(aside.shows)]) - high)), ""
  aside.first = max(0, min(aside.first, len(rows) - high))
  over_, under = rows[:aside.first], rows[aside.first + high:]
  out_ = [s for _, of in over_ + under if of for s in of if asks_now(s)]
  end = text(icon("more" if under else "less"), (f"{sum(of is not None for _, of in under or over_) or ''} more".strip(), "faint"), *([(f"  {len(out_)} ask{'s' * (len(out_) == 1)} you", "warn", f"near {out_[0]['id']}")] if out_ else []), left=2, on="tell side")  # a card cut in two has its name in sight
  return column(head, *[node for node, _ in rows[aside.first:aside.first + high]], end)
@press("helps", tip="click to show or hide them")
def turns_helps(key_):
  turns_marks("helps", key_); opens("side helps", (lambda: turns_helps(key_)) if key_ in marks_of("helps") else None)
press("project", tip=lambda key_: f"{homed(key_)}   click to {'close' if card_open(key_) else 'open'} it")(turns_card)
@press("sees", tip=lambda rest: f"click to see the {rest.split()[0]} there")
def _(rest):
  """A page, as `sees tasks ID`, of the agent in view, or of the newest one on the card of that session."""
  page, id = rest.split()
  those = next((had for had in places().values() if any(s["id"] == id for s in had)), None)
  if not those: return
  if not any(map(is_here, those)): goes_to(newest(those)["id"])
  presses(page)
press("acts", tip="click to rename, pause or archive it")(lambda _: "menu")
def told_of_session(name):
  """What a session is: its model, how full it is, who began it and what for."""
  s = session_of(name)
  if not s: return "click to go there"
  facts = [called(s), s.get("model") or "no model", s.get("window") and s.get("used", 0) * 100 >= s["window"] and f"{s['used'] / s['window']:.0%} full", paid(s), f"{name_of(s['by'])} started it"]
  while facts[1:] and measured(in_one(*facts)) > within() - 28: facts.pop()  # half a price says nothing
  told_ = in_one(*facts)
  room_ = within() - measured(told_) - 7
  for_ = " ".join(unmarked(s.get("first") or "").split())
  return in_one(told_, short(for_, room_) if room_ > 12 and for_ != called(s) else "", "click to go there" * (not is_here(s)))
@press("goes", "near", "needs", tip=told_of_session)
def _(name):
  if (s := session_of(name)) and me.now - aside.turned >= STOOD: goes_to(s["id"])

@wheel("side")
def _(rows): aside.first += rows

def written_():
  """Each write of his work: all in the project, and outside none in a temporary folder or the home of furb."""
  return [a for a in view.talk.acts.values() if a.kind == "write" and a.end and not a.error and a.words and ((path := file_of(a)).startswith(rooted().rstrip("/") + "/") or not (TEMPS.match(path) or re.search(r"/projects/[0-9a-f]{12}/", path)))]
@draws("altered")
def _(below): return {path: lines_ for n, (path, lines_) in enumerate(wrote_here().items()) if n > 40 or not lacks_it(given("paths", 60, word=path, folders=False), path)}  # what a command took away again is no change
@still
def wrote_here():
  """The files that this session wrote, the last first, as {path: (lines come, gone)}. A kit of git gives those in no commit."""
  files_ = {}
  for a in sorted(written_(), key=lambda a: -a.row):
    more, less = files_.get(file_of(a), (0, 0))
    files_[file_of(a)] = more + (a.lines or 0), less + (a.gone or 0)
  return files_
def changed_here():
  """What the session in view changed, in the form of the git of a folder, for one that has none."""
  files_ = show("altered") or {}
  return files_ and {"files": len(files_), "added": sum(more for more, _ in files_.values()), "gone": sum(less for _, less in files_.values())}
def changed_counts(of): return [(f"  {sign_}{of[way]}", look_) for way, sign_, look_ in (("added", "+", "good"), ("gone", "−", "bad")) if of.get(way)]
def changed_rows(wide):
  for path, (more, less) in (show("altered") or {}).items():
    all_ = changed_counts({"added": more, "gone": less})
    yield text(*named(tailed(untemp(inside(path)), wide - 4 - measured(all_))), right=[(said_, "dim") for said_, _ in all_], cut=True, on=f"changed {path}")
@draws("work")
def _(below, wide):
  """What changed as one row in an app, which leads to all of it. Its arrow shows each file. A kit says by `change` what stands as its title, behind its arrow and above the files."""
  if not me.parts: return None  # a card says it
  sums = changed_here(); all_ = changed_counts(sums)
  title, told, rows = show("change", wide - measured(all_)) or ("Changed", [], [])
  if not sums and not told: return None
  return drawer("work", title, [*rows, *changed_rows(wide)], *told or [(f"  {many(sums['files'], 'file')}", "dim")], all_, on="changes", down=True)
def opens_changed(path):
  """Open a file at the first line that its newest write changed. A long text comes whole for that."""
  b = next((a for a in reversed(written_()) if file_of(a) == path), None)
  def goes(got, why=""):
    _, now_, _, was, *_ = [*got["words"], "", "", ""]
    line = next((n for n, (x, y) in enumerate(itertools.zip_longest(now_.split("\n"), was.split("\n")), 1) if x != y), 1) if was else 1
    presses(f"file {path}" + f":{line}" * (line > 1))
  if b and b.cut: send("whole", None, lambda got, why: goes(got or vars(b)), row=b.row)
  else: goes(vars(b) if b else {"words": [path]})
def shown_at(path): return show("change of", path) or ""  # the press by which a kit shows what changed in a file
@press("changed", tip=lambda path: f"{homed(opened(path))}   click to {'see what changed in it' if shown_at(path) else 'open it'}")
def _(path): presses(there) if (there := shown_at(path)) else opens_changed(path)
@command
def changes(file=""):
  """Read what the work changed, line by line, and talk about it there"""
  if file: kept.setdefault("changes", State()).leads = file  # the page of a kit begins there
  show_view("Changes")
press("changes", tip="click to see what changed")(changes)
class Changes(Page):
  """What stands there until a kit shows what changed: which one does, the press that brings it, and each file that the work wrote."""
  beside, tools, comes, why = True, ("enter",), False, ""
  def offer(self): return show("brings", "changes") or ["No kit shows here what changed. ", "/kits"]
  def body(self): return [column(text(self.offer()[0]), "", text(*shine("Installing it") if self.comes else [(self.why, "warn")]), *["", *changed_rows(within())][:bool(show("altered")) * 999], left=2)]
  def keys(self): return [("enter", "try again" if self.why else "install it" if self.offer()[1][:9] == "/install " else f"go to {self.offer()[1]}", self.gets)] * (not self.comes) + super().keys()
  def gets(self):
    line = self.offer()[1]
    if line[:9] != "/install ": return order(line)
    self.comes, self.why = True, ""
    run("await install({what})", what=line[9:], says=line, then=self.heard)
  def heard(self, _, why): self.comes, self.why = not why, why or ""
@menu("changed")
def _(path): return [("open it", lambda: opens_changed(path)), ("see what changed in it", lambda: changes(path)), ("mention it in your message", lambda: adds(f"@{inside(path)} ")), copies(path, "its path")] if path else []
def read_at(a): return a.get("told") and me.now - a["told"] > 1800 and a["told"]  # when its limits were read
def worth(share, old, calm=""): return "faint" if old else "bad" if share >= 1 else "warn" if share > 0.8 else calm
def ends_(a, until):
  share, old = fullest(a)[1], read_at(a)
  return [(until and f"  {f'as of {clock(old)}' if old else clock(until)}" or "", "faint"), (f"{min(share, 1):>6.0%}", worth(share, old))]
def fullest(a): return max(a.get("limits") or [], key=lambda each: (each[1], each[1] >= 1 and each[2] or 0), default=None)
HOURS = {"h": 1, "day": 24, "week": 168}
def pace_of(limit):
  """How much of the time of a limit is over, and that in words. Nothing where nobody knows how long it lasts."""
  name, _, until = limit
  if not (m := re.fullmatch(r"(\d*) ?(h|day|week)s?", name)): return 0, ""
  long_ = int(m[1] or 1) * HOURS[m[2]]
  gone, unit, count = 1 - ((until or 0) - me.now) / 3600 / long_, *(("day", long_ // 24) if long_ > 24 else ("hour", long_))
  return gone, f"{unit} {int(gone * count) + 1} of {count}, {gone:.0%} of the {'week' if name == 'week' else 'time'} is over"
def limit_bar(a, wide, on, limit=None):  # on: what a press on its row does, which its mark does too
  limit, old = limit or fullest(a), read_at(a); share = limit[1]
  return gauge(bar([(share, worth(share, old, "accent"))], wide), wide, 0 if old else pace_of(limit)[0], f"pace {a.get('of')} {a['name']}\t{limit[0]}\t{on}")
draws("limit bar")(lambda below, *how: text(*limit_bar(*how)))
@press("pace", tip=lambda name: next((pace_of(limit)[1] for a in me.accounts for limit in a.get("limits") or [] if [f"{a.get('of')} {a['name']}", limit[0]] == name.split("\t")[:2]), ""))
def _(name): presses(name.split("\t", 2)[2])
@draws("accounts")
def _(below, wide):
  wide -= 3  # a mark before each name
  room_ = wide - 2 - min(max((measured(a["name"]) for a in me.accounts), default=0), wide // 3)
  own = known_now().get("by")  # it stands first and in ink, also with no limit to show
  those = [(a, fullest(a), show("account", a, room_)) for a in me.accounts]
  silent = {}
  for a, most, says in those:
    if a["name"] == own and not (most or says) and (any(m or s for _, m, s in those) or not breadth()): says = text(("in use", "dim"))
    if says: silent.setdefault(str(says), (says, []))[1].append(a)
  those = [(a["name"], a, says, a.get("of")) for a, most, says in those if most and not says] + [(many(len(of_), "account"), None, says, "") if of_[1:] else (of_[0]["name"], None, says, of_[0].get("of")) for says, of_ in silent.values()]
  those.sort(key=lambda each: each[0] != own)
  if not those: return None
  first = min(max(measured(name) for name, *_ in those), wide // 3)
  line_ = lambda hours: wide - first - 2 - max((measured(ends_(a, hours and most[2])) for _, a, *_ in those if a and (most := fullest(a))), default=0)
  both = line_(True) >= 3
  opens_ = lambda a: a and (both or fullest(a)[1] > 0.8 or a["name"] == own) and fullest(a)[2]  # the bar of that one stands below
  def left_(a, says):
    if not a: return [says]
    hour = opens_(a)
    line = line_(both) * bool(both or not hour)  # without room for both the hour stands in place of the bar
    return text(*limit_bar(a, line, f"account {a['name']}"), w=line), text(*ends_(a, hour), end="right", grow=True)
  return column(text(("Accounts", "bold"), right=("resets  used" if any(opens_(a) for _, a, *_ in those) else "used" * any(a for _, a, *_ in those), "faint")), *[row(text(*mark_of(of), (short(name, first), "" if own in (None, name) else "dim"), w=first + 5), *left_(a, says), on=f"account {name}") for name, a, says, of in those], "")
def accounts_part(wide):
  """The account in use as one row over its bar, else the one at its limit that begins anew first, and above it each that he has to mend. A press opens the others."""
  rows_ = lambda x: [z for y in x[2] for z in rows_(y)] if x[0] == "c" else [x]
  those = [x for x in rows_(show("accounts", wide) or column()) if x[0] != "t" or x[2] and x[2][0][0] not in ("Accounts", "")]
  if not those: return None
  if not any(x[0] == "r" for x in those): return column("", text(("Accounts  ", ""), *those[0][2], **those[0][1]), *those[1:])  # none yet
  mends_ = lambda x: "'orders " in str(x)
  till = lambda a: not mends_(show("account", a, wide)) and ((most := fullest(a)) and most[1] >= 1 and most[2] or a is not own and a.get("until"))  # the one in use can be at the limit of another model
  own = account_of(show("model now")) or None
  lone = next((a for a in me.accounts if not those[1:] and those[0][1].get("on") == f"account {a['name']}"), None)
  a = own or min(filter(till, me.accounts), key=till, default=None) or lone or {}
  most, says, mends = fullest(a), a and show("account", a, wide), [x for x in those if mends_(x)]
  if mends and not those[1:]: return column("", mends[0])
  name_ = ["  ", *mark_of(a.get("of")), (short(a["name"], wide // 3), "dim")] if a else []
  until, old, runs_ = a and till(a), read_at(a), most and not says
  said_ = [(f"  {most[0]}", "faint")] * (measured(name_) + measured(most[0]) + 18 <= wide) + ends_(a, 0)[1:] if runs_ else [(f"  until {clock(until)}", "bad")] if until else [*says[2], *(says[1].get("right") or ())] if says and not mends else [] if a else [(str(sum(bool(fullest(a) or show("account", a, wide)) for a in me.accounts)), "faint")]
  own_ = f"account {a.get('name')}"; on_ = own_ if lone else "drawer accounts"
  when = (f"until {clock(until)}", "bad") if until else (f"as of {clock(old)}" if old else f"resets {clock(most[2])}" if runs_ and most[2] else "", "faint")
  foot = [text(*limit_bar(a, wide, on_), cut=True, on=on_), *[text((pace_of(most)[1].partition(",")[0] * bool(most[2] and not old), "faint"), right=when, cut=True, on=on_)] * bool(when[0])] if runs_ else []
  if lone: return column("", text(("Accounts", ""), *name_, right=said_, cut=True, on=on_), *foot)
  return drawer("accounts", "Accounts", [x for x in those if x not in mends and not (foot and x[1].get("on") == own_)], *name_, said_, stays=mends, foot=foot)
@press("drawer", tip=lambda name: f"click to {'fold' if is_open(name) else 'open'} it")
def turns_drawer(name):
  drawers.open = [n for n in drawers.open if n != name] + [name] * (not is_open(name))
  opens(f"side {name}", (lambda: turns_drawer(name)) if name in drawers.open else None)
def carded(x, out):
  """A part of the side on a card, which leads where its own row does."""
  if not x: return None
  rows = [*itertools.dropwhile(lambda row: row == text(""), x[2])]
  while rows and rows[-1] == text(""): rows.pop()
  on = next((row[1]["on"] for row in rows[::-1] if row[0] == "t" and row[1].get("on")), "")
  above, under = [rim(top, breadth() - 2 - out, "quiet", left=1, on=on) for top in (True, False)]
  return box(column(above, box(column(*rows), edge="level", pad=2, fill="quiet", on=on), under), edge="none", inset=out)
kept_side = {}
@draws("side")
def _(below):
  return as_before(kept_side, "", drawn_side, me.seq + me.moved + me.slowed, not aside.goes, not me.rests, show("side at"))
def drawn_side():
  out = int(side_at() == "left")  # one column more towards the talk, where the other side has its scroll bar
  if (inner := breadth() - 4 - out) < 0: return None
  if show("side at"):  # what he chooses a side for, also where none of it is there yet
    part = lambda name, says: [cornered(text((name, "bold"))) if name == "Sessions" else text((name, "bold")), text((says, "dim")), ""]
    return plate(column("", *part("Sessions", "Your agents, and who needs you"), *[""] * (me.height - 10), *part("Accounts", "What is left of each limit"), *part("Context", "How full its memory is")), "fill", soft=False, w=breadth())
  those, frame, squeezed[:] = open_ones(), show("frame"), []
  calm_ = lambda name, f: as_before(kept_side, (name, *squeezed, me.tight), lambda: carded(f(), out), me.seq + me.moved, in_view(), me.now // 10)  # no news of another session moves them
  parts_ = {"fleet": lambda: show("fleet", inner), "work": lambda: show("work", inner), "accounts": lambda: calm_("accounts", lambda: accounts_part(inner)), "context": lambda: calm_("context", lambda: show("filling", inner))}
  made = {name: f() for name, f in parts_.items()}
  heads_ = bool(those) and frame["beside"][:1] == ["sessions"]  # else the sign of the sidebar has a row of its own
  left_ = lambda: me.height - (not heads_) - sum(tall(x, inner) for x in made.values() if x)
  of_ = lambda name: name if name in parts_ else next((part for part, node in made.items() if f"'drawer {name}'" in str(node)), "")  # a kit has its own part within one of these
  for name in frame["goes"]:
    if left_() < 9 and name not in map(of_, drawers.open) and (name != "accounts" or "'orders " not in str(made[name])): made.pop(name, None)  # what he opened needs the height
  for name in drawers.open[:-1]:
    if left_() < 9 and made.get(part := of_(name)): squeezed.append(name); made[part] = parts_[part]()
  me.tight = 5 * bool(those) - left_()  # so many rows are too many, with the fewest that the sessions take
  for name in drawers.open[-1:] * (me.tight > 0):
    if made.get(part := of_(name)): made[part] = parts_[part]()
  me.tight = 0
  near_ = lambda x: box(x, edge="none", left=2, inset=2 + out)
  if those:
    head, *rows = show("sessions", inner, left_())[2]
    made["sessions"] = column(near_(cornered(head) if heads_ else head), box(column(*rows), edge="none", inset=out))  # a card reaches one column beyond the words of the others
  made[""] = column(grow=True, yields=True)
  return column(*[near_(cornered(text("")))] * (not heads_), *[near_(x) if name in ("fleet", "work") else x for name in frame["beside"] if (x := made.get(name))], w=breadth(), on="tell side")
class Beside(Sheet):
  about = "Sessions"
  def here(self): return [*dict.fromkeys(on for part in list_rows(me.width) for x, _ in part if (on := on_of(x)))] if self.about == "Sessions" else []
  def head(self):
    way = lambda name: (name, "bold" if name == self.about else "dim", f"about {name}")
    return text(way("Sessions"), "   ", way("Usage"), lead="  ", right=[*way_out(*[*counted(alive(), me.width - 39), *NEW] * (self.about == "Sessions")), "  "], cut=True)
  def draw(self):
    if breadth(): keys.on = ""; return None
    return super().draw()
  def lies(self):
    inner, most, those = me.width - 8, me.height - 2 - me.around, self.here()
    if those and self.at not in those: self.at = next((on for on in (f"near {view.id}", *(f"project {key_}" for key_, in_it in places().items() if any(map(is_here, in_it)))) if on in those), those[0])
    if not those:
      made = column(*filter(None, [show("accounts", inner), show("filling", inner, True), (x := show("fleet", inner)) and column("", x)]))
      return column(self.head(), "", box(made, most=max(3, most - 2), named="usage", **BARE | {"from": self.past}), "", show("foot"))
    return column(self.head(), *show("sessions", inner, most + 1)[2][1:], "", show("foot"))
  def moves(self, by):
    if those := self.here(): self.at = those[max(0, min(nth(those, self.at) + by, len(those) - 1))]
    else: self.past = read_on("usage", self.past, by)
  def keys(self):
    other = "Usage" if self.about == "Sessions" else "Sessions"
    return [*[("enter", "open", lambda: self.at[:5] == "near " and self.ends() or presses(self.at)), *self.turning()] * (self.about == "Sessions"), *self.turning(up=-1, down=1, pageup=-99, pagedown=99) * (self.about != "Sessions"), ("tab", other.lower(), lambda: self.shows(other)), *self.closing("")]
  def type(self, name, said):
    if name == "type" and self.about == "Sessions": show_view("Sessions", sought=said)
  def shows(self, about): self.past *= about == self.about; self.about = about
  def ends(self): keys.on = ""
press("about", tip="click to show it")(lambda name: one("Beside").shows(name))
def side_now():  # beside the logo a window begins with it closed, and one that stands stays as he goes to a new session
  open_ = me.notes.get("side", True)
  if view.talk.come: aside.now = "side first" if fresh() and not (aside.now == "side" and open_) else "side"
  return aside.now or "side", aside.now != "side first" or open_ and knows("does") == "halted"
def is_hidden(): return not me.notes.get(*side_now())
def shows_side():
  shown = is_hidden()
  note(side_now()[0], shown)
  opens("row side", shows_side if shown else None)
@key("ctrl+b")
def turns_side():
  """Show or hide the sidebar."""
  if keys.on == "Beside": keys.on = ""; return
  if breadth() and show("side at"): return notice("The sidebar stays open for this step. ctrl+b hides it afterwards")
  if me.wide >= 110 and not me.parts: return shows_side()
  show_view("Beside")
def cornered(x, out=0):
  """The first row with the sign of the sidebar in its outer corner. So many blanks beyond it are pressed as well."""
  if x[0] != "t": return column(cornered(text("")), x)
  left_, ink = side_at() == "left", "faint" if breadth() or keys.on == "Beside" else "dim"
  sign_, out_ = [("◧" if left_ else "◨", f"{ink} aside", "sidebar")], [(" ", "", "sidebar")] * out
  return ["t", {**x[1], **({"lead": pieces([*out_, *sign_, (" ", "", "sidebar"), *x[1].get("lead", ())])} if left_ else {"right": pieces([*x[1].get("right", ()), ("  ", "", "sidebar"), *sign_, *out_])})}, x[2]]
press("sidebar", tip=lambda _: f"click to {'hide' if breadth() or keys.on == 'Beside' else 'show'} the sidebar   {keyed('ctrl+b')}")(lambda _: turns_side())
def topped():
  if me.parts: return show("top")
  if breadth(): return box(show("top"), **BARE)
  me.width -= 5  # what the sign takes from its words
  try: top_ = show("top")
  finally: me.width += 5
  return box(cornered(top_, 1), **BARE | {"left" if side_at() == "left" else "inset": 1})
