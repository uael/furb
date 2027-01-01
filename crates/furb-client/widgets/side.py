aside = types.SimpleNamespace(first=0, seen="", under=0, late=set(), goes=0, turned=0, shows="", file=0, now=None, had=False)  # seen: the row for which it was turned last. late: the cards that still have to fold, and goes: when. turned: when he pressed a card. file: the first of the files that show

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


def called(s): return s.get("name") or short(s.get("first", ""), 40) or "a new session"
def ends_of(those):
  """Each project and worktree by the shortest end of its folder that no other one of its machine bears, as the daemon says it."""
  ends = {(at, top): [(at, top[k:]) for k in range(len(top) - 1, -1, -1) if top[k] == "/"] for s in those for at in [s.get("at", "")] for top in (top_of(s), where(s))}
  borne = collections.Counter(itertools.chain(*ends.values()))
  return {place_: next((end[1][1:] for end in each if borne[end] == 1), "") or place_[1] for place_, each in ends.items()}
by_end = still(lambda: ends_of(filter(awake, stands.values()))), still(lambda: ends_of(every_session()))
def top_of(s): return str(s.get("top") or s["folder"])
def where(s): return s.get("tree") or top_of(s)  # a worktree is a place of its own, as a clone
def spot_of(s): return s.get("at", "") + where(s)  # two machines can each have that folder
def project_name(s, of=top_of): return by_end[not awake(s)]().get((s.get("at", ""), of(s))) or basename(of(s)) or "/"
def stands_in(s): return project_name(s, where)
borne_by = still(lambda: collections.Counter((top_of(s), called(s)) for s in filter(awake, stands.values())))
def told_apart(s): return called(s) + f"@{stands_in(s)}" * (borne_by()[top_of(s), called(s)] > 1 and bool(s.get("name")))  # two worktrees of a project can each have one of this name
def name_of(id):
  s = stands.get(id); return (f"{called(s)} of {project_name(s)}" if top_of(s) != top_of(stands.get(view.id, s)) else told_apart(s)) if s else "you" if id == me.who else id
def awake(s): return s.get("does") != "ended"
def begun(s):
  """Who stands at the head of those that began each other: a session that a person began."""
  for _ in range(9):
    if not (up := stands.get(s["by"])) or not awake(up): break
    s = up
  return s
def near(below=""):
  """The open sessions of this project and those that they began elsewhere, in the order of the list. below: a folder whose projects count too."""
  own = in_view().get("project")
  return [s for those in places().values() for s in those if own in (s["project"], begun(s)["project"]) or below and top_of(s).startswith(f"{below}/")]
def pinned(): return marks_of("pins")
def in_groups(): return me.notes.get("groups") or {}
def places():
  """The open sessions by his group or by folder: the pinned, then the newest. The worktrees of one project stand together, that of the newest that a person began first."""
  groups, pins, got, new = in_groups(), pinned(), {}, {}
  for s in sorted(filter(awake, stands.values()), key=lambda s: (s["id"] not in pins, -s.get("born", 0))):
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
TURN = "as many agents work as the settings allow"  # they wait for one another, and each goes on by itself
def held_since(s): return next((r["since"] for r in s.get("runs", ()) if r.get("stuck")), s.get("last", 0))  # an end moves `last`
def held_back(s):
  """Whether furb itself failed at it, or no reply comes for a reason that stood longer than a moment."""
  if s.get("does") != "works" or s.get("why") in (None, "", TURN): return s.get("does") == "halted"
  wait = 4 + held_since(s) - me.now
  if wait > 0: again(wait)
  return wait <= 0
def cannot(s): return held_back(s) and not s.get("until")  # what goes on by itself needs nobody
def asks_now(s): return bool(asks_him(s)) and not cannot(s)  # also while it works on or is paused
def needs(s): return asks_now(s) or cannot(s)
def waits_on(s):
  """The session for whose answer it waits, one of its own project first."""
  name, _, place = s.get("on", "").partition("@")
  end = place and "/" + place.lstrip("/")
  those = [each for each in stands.values() if name and name in (each["id"], each["name"]) and (where(each).endswith(end) or top_of(each).endswith(end))]
  return name_of(min(those, key=lambda each: [not where(each).endswith(end), *(each.get(of) != s.get(of) for of in ("project", "tree"))])["id"]) if those else s.get("on", "")
def busy(s): return not unreached(s) and does(s) in ("works", "opens", "waits")
def sign(s):
  """How a session stands, as one sign. Only in view it turns: nobody reads beside ten that turn."""
  match "asks" if asks_now(s) else does(s):
    case "asks" | "paused" as how_: return icon(how_)
    case "halted": return icon("stuck")
    case "works" | "opens" if is_here(s): return f"{spin()} ", "accent turns aside"
    case "works" | "opens" | "waits": return "· ", "accent aside"
  return icon("unread") if unread(s) else ("  ", "")
def doing(s):
  how = does(s)
  if how == "opens": return f"waking up {s.get('why', '')}".rstrip()
  if asks_now(s): return "paused: " * (how == "paused") + short(unmarked(s["question"]), 60)
  if to := unreached(s).replace(" is", ",", 1) or waits_on(s): return f"waits for {to}"
  if how == "waits" and s.get("until"): return f"until {clock(s['until'])}"
  if how == s.get("does") == "waits": return thing_of(b, 60) if (b := awaited(talks.get(s["id"]))) else short("".join(done_by(re.sub(r"^(reply|run)\d+$", "", s.get("why", "")))), 60)
  return how if how in ("paused", "ended") else short(bared(s.get("why", "")), 60) if how in ("halted", "waits") else ""
QUIET = 1200  # seconds with no row, from which on what works has a mark
def since(s):
  how, at = now_of(s)
  return f"quiet {seconds(me.now - s['last'])}" if busy(s) and how != "opens" and me.now - (s.get("last") or me.now) > setting("quiet", QUIET) else "" if not s.get("since") or how == "opens" else seconds(int(me.now - at)) if how in ("works", "waits", "asks") and me.now - at < 86400 else clock(at)
def aged(s):
  """For how long it does that, in three signs. Only the first minute counts its seconds."""
  if (said := since(s))[:5] == "quiet": again(60); return " ".join(said.split(" ")[:2])
  how, at = now_of(s)
  past = max(0, int(me.now - at))
  if how != "rests" or past < 3600: again(1 - me.now % 1 if past < 60 and how != "rests" else 60 - past % 60)
  return "now" if how == "rests" and past < 60 else "" if past < 1 else seconds(past).split(" ")[0] if past < 86400 else f"{past // 86400}d"
def alive(): return [s for s in stands.values() if awake(s) and (asks_now(s) or s["does"] != "paused")]
def others(those): return [s for s in those if not is_here(s)]  # what the one in view does stands at the foot
def counted(those, wide=999):
  """How many ask him, work and are held, as much as fits. One that waits works too."""
  asks_, those = sum(map(asks_now, those)), [s for s in those if not asks_now(s)]
  new = sum(map(unread, those))
  some = lambda *of: sum(does(s) in of for s in those)
  stuck_, held_ = some("halted"), some("paused")
  late_ = sum(bool(held_back(s) or unreached(s)) for s in those) - stuck_
  work_ = sum(busy(s) and not held_back(s) for s in those)
  told_ = lambda n, word, ink: [(f"  {n} {word}", ink)] * bool(n)
  him = f"ask{'s' * (asks_ == 1)}"
  return sum(in_room(wide, ("asks", told_(asks_, him, "warn")), ("stuck", told_(stuck_, "stuck", "warn")), ("new", told_(new, "unread", "accent")), ("work", [("  ", ""), *shine(f"{work_} working")] if work_ else []),
    ("late", told_(late_, "waiting", "dim")), ("held", told_(held_, "paused", "warn")), ("asks", told_(asks_, f"{him} you", "warn"))).values(), [])  # each count before the word that says whom
draws("session", "fleet", "model")(lambda below, *x: [])  # kits put theirs into these lists


draws("logo")(lambda below, top: None)  # a kit gives the logo of a folder or a service here, in two columns
def mark_of(top): return [show("logo", top) or ("▪ ", "faint"), " "]
def says_of(s):
  return doing(s) or (short(unmarked(s["said"]["text"])) if unread(s) and not busy(s) else "")
draws("card")(lambda below, s, open_, first: [])  # kits put what they know of a folder into a row of its card. first: no card above it is of its project
def session_row(s, wide, names):
  """How it stands, its name, what it does and how long. Under the pointer its last sign opens what he can do with it."""
  here, id, ago_ = is_here(s), s["id"], aged(s)
  pin, says = [(" ", ""), icon("rises", "faint")] if id in pinned() else [], "" if here else says_of(s)  # the talk says that
  name, look_ = told_apart(s) if in_groups().get(id) else called(s).removesuffix(f"@{s.get('at')}"), "bold" if here else "" if does(s) != "rests" or unread(s) else "dim"
  room_ = wide - 8 - max(3, len(ago_)); name = fitting(name, look_, post=[*pin, "  "])(room_); first = max(measured(name), names * (names <= room_))
  more_ = in_room(room_ - first, ("says", (says, "faint"), fitting(says.removeprefix("until "), "faint", least=8)), *[(n, fitting(*p, least=8, by=cut_off)) for n, p in enumerate(pieces(show("session", s)))])  # a rest of three letters says nothing, and a narrow list has the whole hour
  lit_ = busy(s) and begun(s) is s
  return row(text(*(shine(name[0][0], look_ or "ink") if lit_ else name[:1]), *name[1:], lead=[sign(s), " "], w=3 + first), text(*[p for part in more_.values() for p in part], right=[("  ", ""), (f"{ago_:>3}", "warn" if ago_[:5] == "quiet" else "faint" + " glow" * lit_), ("   ", "")], cut=True, grow=True), on="tell " * here + f"near {id}", over=[[], [("⋯", "dim", f"acts {id}"), (" ", "")]])
def card_of(key_, those, wide):
  """A folder in two rows: who needs him there, else how many work, then its branch, its place, its machine and what changed since the last commit."""
  s = those[0]
  own, git = key_ == spot_of(s), s.get("git") or {}
  title, at = project_name(s) if own else key_, s.get("at", "") if own else ""
  him, place_ = next(filter(needs, those), None), stands_in(s) if git.get("branch") else homed(where(s))
  on_, room_ = him and ("warn", f"near {him['id']}"), wide - 8 - min(12, measured(title))
  says = fitting(called(him).removesuffix(f"@{at}"), *on_, least=5, most=max(5, room_ - 1), pre="  ", post=(f" {'asks' if asks_now(him) else 'stuck'}", *on_)) if him else counted(those, room_) or [("  ", ""), (aged(max(those, key=lambda s: s.get("last", 0))), "faint")]
  top_ = in_room(wide - 6, ("says", says), ("title", fitting(title, "bold" if any(map(is_here, those)) else "")))
  sees, card = f"sees changes {s['id']}", f"project {key_}"
  lines_ = [(f"  +{git['added']}" * bool(git["added"]), "good", sees), (f"  −{git['gone']}" * bool(git["gone"]), "bad", sees)] if git.get("added") or git.get("gone") else [(f"  {many(files_, 'file')}", "dim", sees)] if (files_ := git.get("files") or len(not git and any(map(is_here, those)) and show("altered") or ())) else []
  foot = in_room(wide - 3, ("lines", lines_), ("branch", fitting(git.get("branch", ""), "dim", sees, pre=[(icon("branch")[0], "dim", sees)], post="  ")), ("at", fitting(at, "number", f"machine {at}", post="  ")), ("place", fitting("" if place_ == title else place_, "faint", least=8, by=tailed))) if own else {"place": [(many(len(those), "agent"), "faint")]}
  first = next(had[0] for k, had in places().items() if k == spot_of(had[0]) and had[0]["project"] == s["project"]) is s if own else False
  kits_, name_ = show("card", s, key_ in are_open(), first) if own else [], next((sign(s) for of in (needs, unread, busy) for s in those if of(s)), ("  ", ""))
  kits_ = [p for p, end in zip(kits_, itertools.accumulate(measured(p[0]) for p in kits_)) if end - measured(p[0]) + measured(p[0].rstrip()) <= wide - 3]  # half a word says nothing
  return [text(*top_["title"], lead=[own and show("logo", where(s)) or name_, " "], right=[*top_["says"], ("  ", ""), (icon("open" if key_ in are_open() else "folded")[0].strip(), "dim")], cut=True, on=card),
    text(*[p for part in ("branch", "at", "place") for p in foot.get(part, ())], lead="   ", right=foot.get("lines"), cut=True, on=card), *[text(*kits_, lead="   ", cut=True, on=card)] * bool(kits_)]
def are_open():
  """The card that he opened, and those above it that this closed: they fold once his pointer left the side, so what he pressed stays below it."""
  if aside.late and aside.goes and not before(aside.goes): aside.late = set()
  return {me.notes.get("card", ""), *aside.late} - {""}
@on("rest")
def _(name, x=0, *_):
  aside.goes = 0 if name and (x < breadth() if side_at() == "left" else x >= me.wide - breadth()) else me.now + 0.6 * (not name)  # it says "" between two rows too
@on("strikes")
def _(*_): aside.goes, aside.turned = me.now, 0  # a key is no second press of a double click
def turns_card(key_):
  """Open the card of a folder, which closes the one that was open, or close it, in each window of his."""
  if me.now - aside.turned < STOOD: return  # the second press of a double click
  was, order_, late = me.notes.get("card", ""), [*places()], key_ in aside.late
  above = {*order_[:nth(order_, key_)]}
  aside.late, aside.goes, aside.shows, aside.turned = {was, *aside.late} & above, 0, key_, me.now
  if late: return
  note("card", key_ * (key_ != was))
  opens("side card", (lambda: turns_card(key_)) if key_ != was else None)
def few(those):
  """Who of many that agents began has a row: who needs him, works or just did, or is in view."""
  if len(those) <= 5: return those
  most, late = max(3, me.height // 12), lambda s: s["does"] == "rests" and me.now - s.get("since", 0) < 10
  if any(map(late, those)): again(1)
  works_ = [s for s in those if busy(s) or late(s)][:most]
  return [s for s in those if needs(s) or s in works_ or is_here(s)]
def rest_row(those, of, open_):
  """One row for all others, which opens them below it, so that it stays under the pointer."""
  limits = ["limit" in s.get("why", "") for s in those if busy(s)]
  full, works_ = limits.count(True), limits.count(False)
  return text((f"{len(those)} more", "dim"), *[(", ", "faint"), (f"{full} at a limit", "warn")] * bool(full), (f", {works_} working" * bool(works_), "faint"), icon(" open" if open_ else " folded"), lead="   ", cut=True, on=f"agents {of}")
def list_at(): return f"near {view.id}" if breadth() else one("Beside").at  # where he is in the list
def list_rows(wide):
  """The rows of the list as (row, its session, or () for the head of a card), those of each folder on a card of its own. Half a row of it stands above and below."""
  opened, made, at, out = marks_of("opened"), [], list_at(), int(not breadth())  # over the page the sheet has the margin
  names = min(max((measured(called(s)) for s in stands.values() if awake(s)), default=0) + 4, 14 if wide < 44 else 18)
  for key_, those in places().items():
    is_open, card = key_ in are_open(), f"project {key_}"
    ground = "fill" if any(map(is_here, those)) else "quiet"
    of = lambda on: "mark" if on.removeprefix("tell ") == at else ground
    cell = lambda x, s=None: (box(x, edge="none" if out else "level", pad=2, fill=of(on := x[1].get("on", "")), on=on), s)
    half = lambda top: (rim(top, wide + 2 + 2 * out, of(on := card * (top or not is_open)), left=1 - out, on=on), None)
    rows = [cell(x, None if n else ()) for n, x in enumerate(card_of(key_, those, wide))]
    if is_open:
      kept_ = few(helps := [s for s in those if begun(s) is not s])
      left = [s for s in helps if s not in kept_]
      rows += [cell(text("")), *(cell(session_row(s, wide, names), s) for s in those if s not in left)]
      if left: rows += [cell(rest_row(left, key_, key_ in opened)), *(cell(session_row(s, wide, names), s) for s in left if key_ in opened)]
      if key_ == spot_of(those[0]): rows.append(cell(text(("+  ", "accent aside"), ("New agent", "dim"), cut=True, on=f"begins {key_}")))
    made.append([half(True), *rows, half(False)])
  return made
@draws("sessions")
def _(below, wide, high=0):
  """What does not fit turns under the wheel."""
  high = max(5, high or me.height - 22) - 1
  parts, at_ = list_rows(wide), list_at()
  head = text(("Sessions", "bold"), *counted(others(alive()), wide - 18), right=[("  ", ""), ("+ New", "accent", "orders /new")], cut=True, on="view sessions")
  rows = [x for part in parts for x in part]
  if len(rows) <= high: aside.first = aside.under = 0; aside.seen = at_; return column(head, *[node for node, _ in rows])
  high -= 1
  if aside.seen != at_ and (own := [n for n, (x, _) in enumerate(rows) if x[1].get("on", "").removeprefix("tell ") == at_]): aside.seen, aside.first = at_, max(own[-1] - high + 2, min(aside.first, max(0, own[0] - 1)))
  if aside.shows in (all_ := [*places()]):  # what it opens is in sight with its head
    at = nth([x and x[1].get("on") for x, _ in rows], f"project {aside.shows}", 0)
    aside.first, aside.shows = max(aside.first, min(at, at + len(parts[all_.index(aside.shows)]) - high)), ""
  aside.first = max(0, min(aside.first, len(rows) - high))
  seen_, out_ = rows[aside.first:aside.first + high], [s for _, s in [*rows[:aside.first], *rows[aside.first + high:]] if s and asks_now(s)]
  aside.under, more_ = len(rows) - aside.first - high, lambda some: sum(s is not None for _, s in some) or ""  # a card cut in two has its name in sight
  end = text(icon("more" if aside.under else "less"), (f"{more_(rows[aside.first + high:] or rows[:aside.first])} more".strip(), "faint"), *([(f"  {len(out_)} ask{'s' * (len(out_) == 1)} you", "warn", f"near {out_[0]['id']}")] if out_ else []), left=2, on="tell side")
  return column(head, *[node for node, _ in seen_], end)
press("project", tip=lambda key_: f"{homed(key_)}   click to {'close' if key_ in are_open() else 'open'} it")(turns_card)
@press("agents", tip=lambda id: "click to show fewer" if id in marks_of("opened") else "click to show each agent")
def turns(id):
  had = marks_of("opened")
  note("opened", [each for each in had if each != id] + [id] * (id not in had))
  opens(f"side {id}", (lambda: turns(id)) if id not in had else None)
@press("sees", tip=lambda rest: f"click to see the {rest.split()[0]} there")
def _(rest):
  """A page, as `sees tasks ID`, of the agent in view, or of the newest one on the card of that session."""
  page, id = rest.split()
  those = next((had for had in places().values() if any(s["id"] == id for s in had)), None)
  if not those: return
  if not any(map(is_here, those)): goes_to(max(those, key=lambda s: s.get("last", 0))["id"])
  presses(page)
press("acts", tip="click to rename, pause or archive it")(lambda _: "menu")
def told_of_session(name):
  """What a session is: its model, how full it is, who began it and what for."""
  s = session_of(name)
  if not s: return "click to go there"
  facts = [called(s), s.get("model") or "no model", s.get("window") and s.get("used", 0) * 100 >= s["window"] and f"{s['used'] / s['window']:.0%} full", s.get("cost") and f"${s['cost']:,.2f}", f"{name_of(s['by'])} started it"]
  while facts[1:] and measured(in_one(*facts)) > within() - 28: facts.pop()  # half a price says nothing
  told_ = in_one(*facts)
  room_ = within() - measured(told_) - 7
  for_ = " ".join(unmarked(s.get("first") or "").split())
  return in_one(told_, short(for_, room_) if room_ > 12 and for_ != called(s) else "", "click to go there" * (not is_here(s)))
@press("goes", "near", tip=told_of_session)
def _(name):
  if (s := session_of(name)) and me.now - aside.turned >= STOOD: goes_to(s["id"])

@wheel("side")
def _(rows): aside.first += rows
@wheel("changed", "more_files")
def _(rows):
  if not is_open("work"): return False
  aside.file += 1 if rows > 0 else -1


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
@draws("work")
def _(below, wide):
  """What changed as one row in an app, which leads to all of it. Its arrow shows each file. A kit says by `change` what stands in place of its title, what behind its arrow and what above the files."""
  if not me.parts: return None  # a card says it
  files_ = show("altered") or {}
  counts = lambda more, less: [("  ", ""), (f"+{more}" if more else "", "good"), (f" −{less}" if less else "", "bad")]
  all_ = counts(*map(sum, zip(*files_.values()))) if files_ else []
  title, told, rows = show("change", wide - measured(all_)) or ("Changed", [], [])
  if not files_ and not told: return None
  paths, most = [*files_], max(5, me.height // 3)
  aside.file = max(0, min(aside.file, len(paths) - most))
  rows = rows + [text(*named(tailed(untemp(inside(path)), wide - 4 - measured(counts(*files_[path])))), right=[(said_, "dim") for said_, _ in counts(*files_[path])], cut=True, on=f"changed {path}") for path in paths[aside.file:aside.file + most]]
  if len(paths) > most: under = len(paths) - aside.file - most; rows.append(text(icon("more" if under else "less"), (f"{under or aside.file} more", "faint"), on=f"more_files {aside.file + most if under else 0}"))
  return drawer("work", title, rows, *told or [(f"  {many(len(files_), 'file')}", "dim")], all_, on="changes", down=True)
@press("more_files", tip="click to see the others")
def _(at): aside.file = int(at)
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
  """What stands there until a kit shows what changed: which one does, and the press that brings it."""
  beside, tools, comes, why = True, ("enter",), False, ""
  def offer(self): return show("brings", "changes") or ["No kit shows here what changed. ", "/kits"]
  def body(self): return [column(text(self.offer()[0]), "", text(*shine("Installing it") if self.comes else [(self.why, "warn")]), left=2)]
  def keys(self): return [("enter", "try again" if self.why else "install it" if self.offer()[1][:9] == "/install " else f"go to {self.offer()[1]}", self.gets)] * (not self.comes) + super().keys()
  def gets(self):
    line = self.offer()[1]
    if line[:9] != "/install ": return order(line)
    self.comes, self.why = True, ""
    run("await install({what})", what=line[9:], says=line, then=self.heard)
  def heard(self, _, why): self.comes, self.why = not why, why or ""
@menu("changed")
def _(path): return [("open it", lambda: opens_changed(path)), ("see what changed in it", lambda: changes(path)), ("mention it in your message", lambda: adds(f"@{inside(path)} ")), copies(path, "its path")] if path else []
def read_at(a): return a.get("told") and me.now - a["told"] > 1800 and a["told"]  # when its limits were read, once nobody could ask for them anew
def ends_(a, until):
  share, old = fullest(a)[1], read_at(a)
  return [(until and f"  {f'as of {clock(old)}' if old else clock(until)}" or "", "faint"), (f"{min(share, 1):>6.0%}", "faint" if old else "bad" if share >= 1 else "warn" if share > 0.8 else "")]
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
  return gauge(bar([(share, "faint" if old else "bad" if share >= 1 else "warn" if share > 0.8 else "accent")], wide), wide, 0 if old else pace_of(limit)[0], f"pace {a.get('of')} {a['name']}\t{limit[0]}\t{on}")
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
  on_ = f"account {a['name']}" if lone else "drawer accounts"
  when = (f"until {clock(until)}", "bad") if until else (f"as of {clock(old)}" if old else f"resets {clock(most[2])}" if runs_ and most[2] else "", "faint")
  foot = [text(*limit_bar(a, wide, on_), cut=True, on=on_), *[text((pace_of(most)[1].partition(",")[0] * bool(most[2] and not old), "faint"), right=when, cut=True, on=on_)] * bool(when[0])] if runs_ else []
  if lone: return column("", text(("Accounts", ""), *name_, right=said_, cut=True, on=f"account {lone['name']}"), *foot)
  return drawer("accounts", "Accounts", [x for x in those if x not in mends and not (foot and x[1].get("on") == f"account {a['name']}")], *name_, said_, stays=mends, foot=foot)
@press("drawer", tip=lambda name: f"click to {'fold' if is_open(name) else 'open'} it")
def turns_drawer(name):
  drawers.open = [n for n in open_parts() if n != name] + [name] * (not is_open(name))
  opens(f"side {name}", (lambda: turns_drawer(name)) if name in drawers.open else None)
def carded(x, out):
  """A part of the side on a card, which leads where its own row does."""
  if not x: return None
  rows = [*itertools.dropwhile(lambda row: row == text(""), x[2])]
  while rows and rows[-1] == text(""): rows.pop()
  on = next((row[1]["on"] for row in rows[::-1] if row[0] == "t" and row[1].get("on")), "")
  above, under = [rim(top, breadth() - 2 - out, "quiet", left=1, on=on) for top in (True, False)]
  return box(column(above, box(column(*rows), edge="level", pad=2, fill="quiet", on=on), under), edge="none", inset=out)
@draws("side")
def _(below):
  out = int(side_at() == "left")  # one column more towards the talk, where the other side has its scroll bar
  if (inner := breadth() - 4 - out) < 0: return None
  if show("side at"):  # what he chooses a side for, also where none of it is there yet
    part = lambda name, says: [cornered(text((name, "bold"))) if name == "Sessions" else text((name, "bold")), text((says, "dim")), ""]
    return plate(column("", *part("Sessions", "Your agents, and who needs you"), *[""] * (me.height - 10), *part("Accounts", "What is left of each limit"), *part("Context", "How full its memory is")), "fill", soft=False, w=breadth())
  those, frame, squeezed[:] = [*filter(awake, stands.values())], show("frame"), []
  parts_ = {"fleet": lambda: show("fleet", inner), "work": lambda: show("work", inner), "accounts": lambda: carded(accounts_part(inner), out), "context": lambda: carded(show("filling", inner), out)}
  made = {name: f() for name, f in parts_.items()}
  heads_ = bool(those) and frame["beside"][:1] == ["sessions"]  # else the sign of the sidebar has a row of its own
  left_ = lambda: me.height - (not heads_) - sum(tall(x, inner) for x in made.values() if x)
  of_ = lambda name: name if name in parts_ else next((part for part, node in made.items() if f"'drawer {name}'" in str(node)), "")  # a kit has its own part within one of these
  for name in frame["goes"]:
    if left_() < 9 and name not in map(of_, open_parts()) and (name != "accounts" or "'orders " not in str(made[name])): made.pop(name, None)  # what he opened needs the height
  for name in open_parts()[:-1]:
    if left_() < 9 and made.get(part := of_(name)): squeezed.append(name); made[part] = parts_[part]()
  me.tight = 5 * bool(those) - left_()  # so many rows are too many, with the fewest that the sessions take
  for name in open_parts()[-1:] * (me.tight > 0):
    if made.get(part := of_(name)): made[part] = parts_[part]()
  me.tight = 0
  near_ = lambda x: box(x, edge="none", left=2, inset=2 + out)
  if those:
    head, *rows = show("sessions", inner, left_())[2]
    made["sessions"] = column(near_(cornered(head) if heads_ else head), box(column(*rows), edge="none", inset=out))  # a card reaches one column beyond the words of the others
  made[""] = column(grow=True, yields=True)
  return column(*[near_(cornered(text("")))] * (not heads_), *[near_(x) if name in ("fleet", "work") else x for name in frame["beside"] if (x := made.get(name))], w=breadth(), on="tell side") if breadth() else None
class Beside(Sheet):  # the same column over the page
  about = "Sessions"
  def here(self): return [*dict.fromkeys(on for part in list_rows(me.width) for x, _ in part if (on := x[1].get("on", "").removeprefix("tell ")))] if self.about == "Sessions" else []  # a card has a row more than one
  def head(self):
    way = lambda name: (name, "bold" if name == self.about else "dim", f"about {name}")
    return text(way("Sessions"), "   ", way("Usage"), lead="  ", right=[*way_out(*counted(others(alive()), me.width - 32) * (self.about == "Sessions")), "  "], cut=True)
  def draw(self):
    if breadth(): keys.on = ""; return None
    return super().draw()
  def lies(self):
    inner, most, those = me.width - 8, me.height - 2 - me.around, self.here()
    if those and self.at not in those: self.at = own if (own := f"near {view.id}") in those else next((f"project {key_}" for key_, in_it in places().items() if any(map(is_here, in_it))), those[0])
    if not those:  # with more than has room it scrolls as a whole
      made = column(*filter(None, [show("accounts", inner), show("filling", inner, True), (x := show("fleet", inner)) and column("", x)]))
      return column(self.head(), "", box(made, most=max(3, most - 2), named="usage", **BARE | {"from": self.past}), "", show("foot"))
    made = show("sessions", inner, most + 1)[2][1:]
    return column(self.head(), *made, "", show("foot"))
  def moves(self, by):
    if those := self.here(): self.at = those[max(0, min(nth(those, self.at) + by, len(those) - 1))]
    else: self.past = read_on("usage", self.past, by)
  def keys(self):
    other = "Usage" if self.about == "Sessions" else "Sessions"
    return [*[("enter", "open", lambda: strikes_at(self.at)), *self.turning()] * (self.about == "Sessions"), *self.turning(up=-1, down=1, pageup=-99, pagedown=99) * (self.about != "Sessions"), ("tab", other.lower(), lambda: self.shows(other)), *self.closing("")]
  def type(self, name, said):
    if name == "type" and self.about == "Sessions": show_view("Sessions", sought=said)
  def shows(self, about): self.past *= about == self.about; self.about = about
  def ends(self): keys.on = ""
def strikes_at(on_):
  if on_[:5] == "near ": keys.on = ""
  if on_: presses(on_)
press("about", tip="click to show it")(lambda name: one("Beside").shows(name))
def side_now():  # beside the logo a window begins with it closed, and one that stands stays as he goes to a new session
  if view.talk.come or not aside.now:
    stays_ = aside.had and aside.now == ("side", True) and me.notes.get(*aside.now)
    aside.now, aside.had = ("side first", False) if is_first() and not stays_ else ("side", True), view.talk.come
  return aside.now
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
