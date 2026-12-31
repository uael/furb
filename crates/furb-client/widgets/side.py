aside = types.SimpleNamespace(first=0, seen="", under=0, files=False, file=0, id="", left=0.0, none=False)  # none: it stands empty beside a first page. seen: the row for which it was turned last. files: each file has a row, from file on

def breadth():
  return next((wide for least, wide in ((180, 48), (140, 40), (110, 34)) if me.wide >= least), 0) if view.id and not me.parts and (show("side at") or not is_hidden() and not aside.none) else 0
def bar(parts, wide, of=1.0):
  """Shares of a whole as a line, each (share, look). A cell looks as the share at its middle."""
  ends = [*itertools.accumulate(share for share, _ in parts)]
  all_ = ends[-1] if ends else 0
  full = min(wide, max(round(all_ / (of or 1) * wide), int(all_ > 0)))
  looks = [next(look_ for end, (_, look_) in zip(ends, parts) if (n + 0.5) * all_ < end * full) for n in range(full)]
  return [*[("━" * len([*some]), look_) for look_, some in itertools.groupby(looks)], ("━" * (wide - full), "line")]


def called(s): return s.get("name") or short(s.get("first", ""), 40) or "a new session"
def ends_of(those):
  """The project of each session, by the shortest end of its folder that no other one bears, as the daemon says it."""
  ends = {top: [top[k:] for k in range(len(top) - 1, -1, -1) if top[k] == "/"] for top in map(top_of, those)}
  borne = collections.Counter(itertools.chain(*ends.values()))
  return {top: next((end[1:] for end in each if borne[end] == 1), "") or top for top, each in ends.items()}
by_end = still(lambda: ends_of(filter(awake, stands.values()))), still(lambda: ends_of(every_session()))
def project_name(s): return by_end[not awake(s)]().get(top_of(s)) or basename(top_of(s)) or "/"
def stands_in(s): return basename(s["tree"]) if s.get("tree") else project_name(s)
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
  """The open sessions of this project, each below its beginner, the newest first. below: a folder whose projects count too."""
  own = in_view().get("project")
  return [s for heads in places().values() for each in heads if each["project"] == own or below and top_of(each).startswith(f"{below}/") for s, _ in ((each, 0), *below_of(each))]
def below_of(s, deep=1):
  return [x for each in sorted((k for k in stands.values() if k["by"] == s["id"] and awake(k)), key=lambda k: -k.get("born", 0)) for x in ((each, deep), *(below_of(each, deep + 1) if deep < 9 else ()))]
def pinned(): return me.notes.get("pins") or []
def in_groups(): return me.notes.get("groups") or {}
def places():
  """The sessions that people began, by his group or by project: the pinned, then the newest."""
  groups, pins, got = in_groups(), pinned(), {}
  for s in sorted((s for s in stands.values() if awake(s) and begun(s) is s), key=lambda s: (s["id"] not in pins, -s.get("born", 0))): got.setdefault(groups.get(s["id"]) or s["project"], []).append(s)
  return dict(sorted(got.items(), key=lambda each: (each[0] == each[1][0]["project"], -max(s.get("born", 0) for s in each[1]))))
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
  return min((b for b in running(t) if shown(b) and b.kind not in PROGRAMS), key=lambda b: (bool(held_ & {b.name, b.by}), b.row), default=None) if t else None
def dry_in(t): return next((a for a in running(t) if a.kind == "reply" and a.wrote is None and a.runs.get("stuck")), None)
TURN = "as many agents work as the settings allow"  # they wait for one another, and each goes on by itself
def held_since(s): return next((r["since"] for r in s.get("runs", ()) if r.get("stuck")), s.get("last", 0))  # an end moves `last`
def held_back(s):
  """Whether furb itself failed at it, or no reply comes for a reason that stood longer than a moment."""
  if s.get("does") != "works" or s.get("why") in (None, "", TURN): return s.get("does") == "halted"
  wait = 4 + held_since(s) - me.now
  if wait > 0: again(wait)
  return wait <= 0
def cannot(s): return held_back(s) and not s.get("until")  # what goes on by itself at an hour needs nobody
def asks_now(s): return bool(asks_him(s)) and not cannot(s)  # also while it works on or is paused
def needs(s): return asks_now(s) or cannot(s)
def waits_on(s):
  """The session for whose answer it waits, one of its own project first."""
  name, _, place = s.get("on", "").partition("@")
  those = [each for each in stands.values() if name and name in (each["id"], each["name"]) and top_of(each).endswith(place and "/" + place.lstrip("/"))]
  return name_of(min(those, key=lambda each: [each.get(of) != s.get(of) for of in ("project", "tree")])["id"]) if those else s.get("on", "")
def busy(s): return does(s) in ("works", "opens", "waits")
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
  if waits_on(s): return f"waits for {waits_on(s)}"
  if how == "waits" and s.get("until"): return f"until {clock(s['until'])}"
  if how == s.get("does") == "waits": return thing_of(b, 60) if (b := awaited(talks.get(s["id"]))) else short(done_by(re.sub(r"^(reply|run)\d+$", "", s.get("why", ""))), 60)
  return how if how in ("paused", "ended") else short(bared(s.get("why", "")), 60) if how in ("halted", "waits") else ""
QUIET = 1200  # seconds with no row, from which on what works has a mark
def since(s):
  how, at = now_of(s)
  return f"quiet {seconds(me.now - s['last'])}" if how in ("works", "waits") and me.now - (s.get("last") or me.now) > setting("quiet", QUIET) else "" if not s.get("since") or how == "opens" else seconds(int(me.now - at)) if how in ("works", "waits", "asks") and me.now - at < 86400 else clock(at)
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
  late_ = sum(map(held_back, those)) - stuck_
  work_ = sum(map(busy, those)) - late_
  told_ = lambda n, word, ink: [(f"  {n} {word}", ink)] * bool(n)
  all_ = [each for each in (told_(asks_, f"ask{'s' * (asks_ == 1)} you", "warn"), told_(stuck_, "stuck", "warn"), told_(new, "unread", "accent"), [("  ", ""), *shine(f"{work_} working")] if work_ else [], told_(late_, "waiting", "dim"), told_(held_, "paused", "warn")) if each]
  less_ = [[(word.replace(" you", ""), *look_) for word, *look_ in each] for each in all_]
  if measured(sum(less_, [])) <= wide < measured(sum(all_, [])): all_ = less_
  while all_[1:] and measured(sum(all_, [])) > wide: all_.pop()  # a count is whole or away
  return sum(all_, [])
draws("session", "elsewhere", "model")(lambda below, *x: [])  # kits put theirs into these lists


draws("logo")(lambda below, top: None)  # a kit gives the logo of a project here, in two columns
def mark_of(title, top=""):
  return show("logo", top) or ("▪ ", "faint")
def pointed():
  """The session under the pointer. The end of its row stays a moment, so he gets there."""
  word_, _, id = me.rests.partition(" ")
  if word_ in ("near", "renames", "archives"): aside.id, aside.left = id, 0.0
  elif aside.id:
    aside.left = aside.left or me.now
    if me.now - aside.left >= 0.3: aside.id = ""
    else: again(0.3 - me.now + aside.left)
  return aside.id
def says_of(s):
  return doing(s) or (short(unmarked(s["said"]["text"])) if unread(s) and not busy(s) else "")
def session_row(s, wide, names, deep=0, title="", many=0):
  """How it stands, its name, what it does and how long. title: the project, for one alone there."""
  here, id, ago_ = is_here(s), s["id"], aged(s)
  lead = sign(s)
  if title and lead[0] == "  ": lead = mark_of(title, top_of(s))
  room_, pin = wide - max(3, len(ago_)) - 2, [(" ", ""), icon("rises", "faint")] if id in pinned() else []  # its time stands whole
  name, look_ = short(title or told_apart(s), max(8, room_ - 2 - 2 * deep - 2 * bool(pin))), "bold" if here else "" if does(s) != "rests" or unread(s) else "dim"
  first, says = min(max(names, 2 * deep + measured([(name, look_), *pin]) + 2) + 2, room_), "" if here else says_of(s)  # the talk says that
  if first + measured([(says, "")]) > room_: says = says.removeprefix("until ")  # a narrow list has the whole hour
  more_ = [(f"{called(s)}  ", "dim")] * bool(title and called(s) != title) + [(f"{many} agent{'s' * (many > 1)}  ", "faint")] * bool(many) + [(says, "faint")] * bool(says) + pieces(show("session", s))
  while more_ and measured(more_) > room_ - first < measured(more_[:-1]) + 8: more_.pop()  # a rest of three letters says nothing
  tools = [(" " * max(2, len(ago_) - 1), ""), ("¶", "dim", f"renames {id}"), (" ", ""), (icon("close")[0].strip(), "dim", f"archives {id}")]
  return row(text(*(shine(name, look_ or "ink") if busy(s) and begun(s) is s else [(name, look_)]), *pin, lead=[("  " * deep, ""), lead], w=first), text(*more_, right=tools if pointed() == id else [("  ", ""), (f"{ago_:>3}", "warn" if ago_[:5] == "quiet" else "faint")], cut=True, grow=True), on=f"near {id}", fill="quiet" if here else "")
def heading(key_, those, shut):
  """A press folds what stands in it, and under the pointer comes a way to begin a session there."""
  title, top = (project_name(those[0]), top_of(those[0])) if key_ == those[0]["project"] else (key_, "")
  over_ = me.rests in (on_ := f"project {key_}", f"begins {top}")
  return text((title, "" if view.id in stands and begun(stands[view.id]) in those else "dim"), lead=icon("folded" if shut else "open", "dim") if over_ else mark_of(title, top), right=[(" + ", "accent", f"begins {top}")] if over_ and top else (str(len(those)), "faint") if shut else "", cut=True, on=on_)
def few(those):
  """Who of many that a session began has a row: who needs him, works or just did, or is in view."""
  if len(those) <= 5: return those
  most, late = max(3, me.height // 12), lambda s: s["does"] == "rests" and me.now - s.get("since", 0) < 10
  if any(late(s) for s, _ in those): again(1)
  works_ = [s["id"] for s, _ in those if busy(s) or late(s)][:most]
  return [x for x in those if needs(x[0])] + [x for x in those if not needs(x[0]) and (x[0]["id"] in works_ or is_here(x[0]))]
def rest_row(those, of, open_):
  """One row for all others, which opens them below it, so that it stays under the pointer."""
  limits = ["limit" in s.get("why", "") for s, _ in those if busy(s)]
  full, works_ = limits.count(True), limits.count(False)
  return text((f"{len(those)} more", "dim"), (", " * bool(full), "faint"), (f"{full} at a limit" * bool(full), "warn"), (f", {works_} working" * bool(works_), "faint"), icon(" open" if open_ else " folded"), lead="    ", cut=True, on=f"agents {of}")
def list_rows(wide):
  """The rows of the list as (row, its session), those of each project together."""
  shut, opened, all_, made = me.notes.get("shut") or [], me.notes.get("opened") or [], places(), []
  own = begun(stands[view.id]) if view.id in stands else {}
  names = min(max((measured([(told_apart(s), "")]) + 2 for heads in all_.values() for s in heads), default=0) + 2, 14 if wide < 44 else 18)
  for key_, heads in all_.items():
    rows, closed = [], key_ in shut
    for s in heads:
      those = below_of(s)
      must = [x for x in those if needs(x[0]) or is_here(x[0])]
      alone = len(heads) == 1 and s is not own and key_ == s["project"]
      if closed and s is not own and not needs(s) and not must: continue
      deep = 0 if alone else 1
      seen_ = few(those) if s is own and not closed else must
      rows.append((session_row(s, wide, names, deep, project_name(s) if alone else "", many=len(those) if s is not own else 0), s))
      rows += [(session_row(k, wide, names, 2 if s is own and len(those) > 5 else deep + n), k) for k, n in seen_]
      if s is own and not closed and (left := [x for x in those if x not in seen_]):
        rows.append((rest_row(left, s["id"], s["id"] in opened), None))
        if s["id"] in opened: rows += [(session_row(k, wide, names, 2), k) for k, _ in left]
    made.append([*([] if alone else [(heading(key_, heads, closed), None)]), *rows])
  return made
@draws("sessions")
def _(below, wide, high=0):
  """What does not fit turns under the wheel."""
  high = max(5, high or me.height - 22) - 1
  parts = list_rows(wide)
  head = text(("Sessions", "bold"), *counted(others(alive()), wide - 11), cut=True, on="view sessions")
  gaps = [n > 0 and (len(part) > 1 or len(parts[n - 1]) > 1) for n, part in enumerate(parts)]
  airy = sum(map(len, parts)) + sum(gaps) <= high
  rows = [x for gap, part in zip(gaps, parts) for x in ([("", None)] * (gap and airy) + part)]
  lit = f"near {view.id}" if breadth() else one("Beside").at
  if len(rows) <= high: aside.first = aside.under = 0; aside.seen = lit; return column(head, *[node for node, _ in rows])
  high -= 1
  if aside.seen != lit and (at := nth([x[1]["on"] for x, _ in rows], lit, None)) is not None: aside.seen, aside.first = lit, at - high + 2 if at >= aside.first + high else min(aside.first, max(0, at - 1))
  aside.first = max(0, min(aside.first, len(rows) - high))
  seen_, out_ = rows[aside.first:aside.first + high], [s for _, s in [*rows[:aside.first], *rows[aside.first + high:]] if s and asks_now(s)]
  aside.under = len(rows) - aside.first - high
  end = text(icon("more" if aside.under else "less"), (f"{aside.under or aside.first} more", "faint"), (f"  {len(out_)} ask{'s' * (len(out_) == 1)} you" * bool(out_), "warn", f"near {out_[0]['id']}" if out_ else ""), on="tell side")
  return column(head, *[node for node, _ in seen_], end)
def turns(name, id):
  """Fold or open what stands under a name of the list, in each window of his."""
  had = me.notes.get(name) or []
  note(name, [each for each in had if each != id] + [id] * (id not in had))
  opens(f"side {id}", (lambda: turns(name, id)) if (id in had) == (name == "shut") else None)
press("project", tip=lambda key_: f"{next((homed(top_of(s)) for s in stands.values() if s['project'] == key_), key_)}   click to {'open' if key_ in (me.notes.get('shut') or []) else 'fold'} it")(lambda key_: turns("shut", key_))
press("agents", tip=lambda id: "click to show fewer" if id in (me.notes.get("opened") or []) else "click to show each agent")(lambda id: turns("opened", id))
press("renames", tip="click to rename it")(lambda id: renames(stands[id]))
press("archives", tip=lambda id: f"click to {'stop its work and ' * busy(stands[id])}archive it. A message opens it again", acts=True)(lambda id: archives([stands[id]]))
def told_of_session(name):
  """What a session is: its model, how full it is, who began it and what for."""
  s = session_of(name)
  if not s: return "click to go there"
  told_ = in_one(called(s), s.get("model") or "no model", f"{s['used'] / s['window']:.0%} full" if s.get("window") and s.get("used", 0) * 100 >= s["window"] else "", f"${s['cost']:,.2f}" if s.get("cost") else "", f"{name_of(s['by'])} started it")
  room_ = within() - len(told_) - 7
  for_ = " ".join(unmarked(s.get("first") or "").split())
  return in_one(told_, short(for_, room_) if room_ > 12 and for_ != called(s) else "", "click to go there" * (not is_here(s)))
@press("goes", "near", tip=told_of_session)
def _(name):
  if s := session_of(name): goes_to(s["id"])

@wheel("side")
def _(rows): aside.first += 1 if rows > 0 else -1
@wheel("changed")
def _(rows):
  if not aside.files: return False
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
  """Each file once. A kit puts its own under it."""
  files_ = show("altered")
  if not files_: return None
  paths, long_ = [*files_], len(files_) > 5
  counts = lambda more, less: [("  ", ""), (f"+{more}" if more else "", "good"), (f" −{less}" if less else "", "bad")]
  fit = min(len(paths), max(5, me.height // 3)) if aside.files else len(paths) if not long_ else 4
  aside.file = max(0, min(aside.file, len(paths) - fit)) if aside.files else 0
  under = len(paths) - aside.file - fit
  head = text(("Changed", "bold"), (f"  {many(len(paths), 'file')}", "dim"), *[icon(" open" if aside.files else " folded")] * long_, right=[(*said, "changes") for said in counts(*map(sum, zip(*files_.values())))], cut=True, on="changed" if long_ else "changes")
  rows = [text(*named(tailed(untemp(inside(path)), wide - 4 - measured(counts(*files_[path])))), right=[(said_, "dim") for said_, _ in counts(*files_[path])], cut=True, on=f"changed {path}") for path in paths[aside.file:aside.file + fit]]
  return column("", head, *rows, text(icon("more" if under else "less"), (f"{under or aside.file} more", "faint"), on="changed") if under or aside.file else None)
def opens_changed(path):
  """Open a file at the first line that its newest write changed. A long text comes whole for that."""
  b = next((a for a in reversed(written_()) if file_of(a) == path), None)
  def goes(got, why=""):
    _, now_, _, was, *_ = [*got["words"], "", "", ""]
    line = next((n for n, (x, y) in enumerate(itertools.zip_longest(now_.split("\n"), was.split("\n")), 1) if x != y), 1) if was else 1
    presses(f"file {path}" + f":{line}" * (line > 1))
  if b and b.cut: send("whole", None, lambda got, why: goes(got or vars(b)), row=b.row)
  else: goes(vars(b) if b else {"words": [path]})
@press("changed", tip=lambda path: f"{homed(opened(path))}   click to open it" if path else "click to fold them" if aside.files else "click to show each file")
def _(path):
  if path: opens_changed(path)
  else: aside.files, aside.file = not aside.files, 0; opens("side changed", (lambda: presses("changed")) if aside.files else None)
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
def ends_(share, until): return [(f"  {clock(until)}" if until else "", "faint"), (f"{min(share, 1):>6.0%}", "warn" if share > 0.8 else "")]
def fullest(a): return max(a.get("limits") or [], key=lambda each: (each[1], each[1] >= 1 and each[2] or 0), default=None)
@draws("accounts")
def _(below, wide):
  room_ = wide - 2 - min(max((len(a["name"]) for a in me.accounts), default=0), wide // 3)
  own = known_now().get("by")  # it stands first and in ink, also with no limit to show
  those = [(a, fullest(a), show("account", a, room_)) for a in me.accounts]
  silent = {}
  for a, most, says in those:
    if a["name"] == own and not most and not says and (any(m or s for _, m, s in those) or not breadth()): says = text(("in use", "dim"))
    if says: silent.setdefault(str(says), (says, []))[1].append(a["name"])
  those = [(a["name"], most, says) for a, most, says in those if most and not says] + [(names_[0] if len(names_) == 1 else many(len(names_), "account"), None, says) for says, names_ in silent.values()]
  those.sort(key=lambda each: each[0] != own)
  if not those: return None
  first = min(max(len(name) for name, *_ in those), wide // 3)
  line_ = lambda hours: wide - first - 2 - max((measured(ends_(most[1], hours and most[2])) for _, most, _ in those if most), default=0)
  both = line_(True) >= 3
  opens_ = lambda most: most and most[2] and (both or most[1] > 0.8)
  def left_(most, says):
    if not most: return [says]
    share, hour = most[1], opens_(most)
    line = line_(both) * bool(both or not hour)  # without room for both the hour stands in place of the bar
    return text(*bar([(share, "bad" if share >= 1 else "warn" if share > 0.8 else "dim")], line), w=line), text(*ends_(share, hour and most[2]), end="right", grow=True)
  return column(text(("Accounts", "bold"), right=("resets  used" if any(opens_(most) for _, most, _ in those) else "used" * any(most for _, most, _ in those), "faint")), *[row(text((short(name, first), "" if own in (None, name) else "dim"), w=first + 2), *left_(most, says), on=f"account {name}") for name, most, says in those], "")
def accounts_part(wide):
  """The account in use as one row, else the one at its limit that begins anew first, and above it each that he has to mend. A press opens them all."""
  rows_ = lambda x: [z for y in x[2] for z in rows_(y)] if x[0] == "c" else [x]
  those = [x for x in rows_(show("accounts", wide - 2) or column()) if x[0] != "t" or x[2] and x[2][0][0] not in ("Accounts", "")]
  if not those: return None
  if not any(x[0] == "r" for x in those): return box(column(text(("Accounts  ", ""), *those[0][2], **those[0][1]), *those[1:]), **BARE)  # none yet
  mends_ = lambda x: "'orders " in str(x)
  till = lambda a: not mends_(show("account", a, wide)) and ((most := fullest(a)) and most[1] >= 1 and most[2] or a is not own and a.get("until"))  # the one in use can be at the limit of another model
  own = next((a for a in me.accounts if a["name"] == show("model now").get("by")), None)
  lone = next((a for a in me.accounts if not those[1:] and those[0][1].get("on") == f"account {a['name']}"), None)
  a = own or min(filter(till, me.accounts), key=till, default=None) or lone or {}
  most, says, mends = fullest(a), a and show("account", a, wide), [x for x in those if mends_(x)]
  if mends and not those[1:]: return box(mends[0], **BARE)
  name_ = [(f"  {short(a['name'], wide // 3)}", "dim")] if a else []
  hour = a and wide >= 28 + len(name_[0][0])
  said_ = [(f"  {'until ' * hour}{clock(till(a))}", "bad")] if a and till(a) else ends_(most[1], hour and most[2]) if most and not says else [*says[2], *(says[1].get("right") or ())] if says and not mends else [] if a else [(str(sum(bool(fullest(a) or show("account", a, wide)) for a in me.accounts)), "faint")]
  if lone: return box(text(("Accounts", ""), *name_, right=said_, cut=True, on=f"account {lone['name']}"), **BARE)
  under_ = lambda xs: [box(x, edge="none", left=2) for x in xs]
  return drawer("accounts", "Accounts", under_(x for x in those if x not in mends), *name_, right=said_, stays=under_(mends))
@press("drawer", tip=lambda name: f"click to {'fold' if is_open(name) else 'open'} it")
def turns_drawer(name):
  drawers.open = [n for n in open_parts() if n != name] + [name] * (not is_open(name))
  opens(f"side {name}", (lambda: turns_drawer(name)) if name in drawers.open else None)
@draws("side")
def _(below):
  aside.none = False
  if (inner := breadth() - 4) < 0: return None
  if show("side at"):  # what he chooses a side for, also where none of it is there yet
    part = lambda name, says: [cornered(head) if name == "Sessions" else head for head in [text((name, "bold"))]] + [text((says, "dim")), ""]
    return plate(column("", *part("Sessions", "Your agents, and who needs you"), *part("Changes", "The files that they edited"), *[""] * (me.height - 13), *part("Accounts", "What is left of each limit"), *part("Context", "How full its memory is")), "fill", soft=False, w=inner + 4)
  those, frame, squeezed[:] = others(filter(awake, stands.values())), show("frame"), []
  parts_ = {"work": lambda: show("work", inner), "accounts": lambda: accounts_part(inner), "context": lambda: show("filling", inner)}
  made = {name: f() for name, f in parts_.items()}
  aside.none = fresh() and not (those or made["context"] or made["work"] or any(a.get("limits") for a in me.accounts))
  heads_ = bool(those) and frame["beside"][:1] == ["sessions"]  # else the sign of the sidebar has a row of its own
  left_ = lambda: me.height - (not heads_) - sum(tall(x, inner) for x in made.values() if x)
  for name in frame["goes"]:
    if left_() < 9 and not is_open(name) and (name != "accounts" or "'orders " not in str(made[name])): made.pop(name, None)  # what he opened needs the height
  for name in open_parts()[:-1]:
    if left_() < 9 and made.get(name): squeezed.append(name); made[name] = parts_[name]()
  made |= {"sessions": those and show("sessions", inner, left_() - 3), "": column(grow=True)}
  if heads_: made["sessions"] = column(cornered(made["sessions"][2][0]), *made["sessions"][2][1:]) if made["sessions"][0] == "c" else made["sessions"]
  return column(*[box(cornered(text("")), **BARE)] * (not heads_), *[x if name in ("", "accounts") else box(x, **BARE) for name in frame["beside"] if (x := made.get(name))], w=inner + 4, on="tell side") if breadth() else None
class Beside(Sheet):  # the same column over the page
  about = "Sessions"
  def here(self): return [x[1]["on"] for part in list_rows(me.width) for x, _ in part] if self.about == "Sessions" else []
  def head(self):
    way = lambda name: (name, "bold" if name == self.about else "dim", f"about {name}")
    return text(way("Sessions"), "   ", way("Usage"), lead="  ", right=[*way_out(*counted(others(alive())) * (self.about == "Sessions")), "  "], cut=True)
  def draw(self):
    if breadth(): keys.on = ""; return None
    return super().draw()
  def lies(self):
    inner, most, those = me.width - 8, me.height - 2 - me.around, self.here()
    if those and self.at not in those: self.at = own if (own := f"near {view.id}") in those else those[0]
    made = show("sessions", inner, most)[2][1:] if those else [show("accounts", inner), show("filling", inner, True)]
    if not those and sum(tall(x, inner) for x in made if x) >= most: made[1] = show("filling", inner)
    return column(self.head(), "", *[box([x[0], {**x[1], "fill": ""}, *x[2:]], on=(on := x[1].get("on", "")), fill="mark" * (on == self.at), **BARE) for x in made if x], "", show("foot"))
  def moves(self, by):
    if those := self.here(): self.at = those[max(0, min(nth(those, self.at) + by, len(those) - 1))]
  def keys(self):
    other = "Usage" if self.about == "Sessions" else "Sessions"
    return [*[("enter", "open", lambda: strikes_at(self.at)), *self.turning()] * (self.about == "Sessions"), ("tab", other.lower(), lambda: setattr(self, "about", other)), *self.closing("")]
  def type(self, name, said):
    if name == "type" and self.about == "Sessions": show_view("Sessions", sought=said)
  def ends(self): keys.on = ""
def strikes_at(on_):
  if on_[:5] == "near ": keys.on = ""
  if on_: presses(on_)
press("about", tip="click to show it")(lambda name: setattr(one("Beside"), "about", name))
def is_hidden(): return me.notes.get("side") is False
def shows_side():
  shown = is_hidden()
  note("side", shown)
  opens("row side", shows_side if shown else None)
@key("ctrl+b")
def turns_side():
  """Show or hide the sidebar."""
  if keys.on == "Beside": keys.on = ""; return
  if me.wide >= 110 and not aside.none:
    shows_side()
    if is_hidden() or show("side"): return
  show_view("Beside")
def cornered(x):
  """The first row with the sign of the sidebar in its outer corner."""
  if x[0] != "t": return column(cornered(text("")), x)
  left_, ink = side_at() == "left", "faint" if breadth() or keys.on == "Beside" else "dim"
  sign_ = [("◧" if left_ else "◨", f"{ink} aside", "sidebar")]
  return ["t", {**x[1], **({"lead": pieces([*sign_, (" ", "", "sidebar"), *x[1].get("lead", ())])} if left_ else {"right": pieces([*x[1].get("right", ()), ("  ", "", "sidebar"), *sign_])})}, x[2]]
press("sidebar", tip=lambda _: f"click to {'hide' if breadth() or keys.on == 'Beside' else 'show'} the sidebar   {keyed('ctrl+b')}")(lambda _: turns_side())
def topped():
  if me.parts or breadth(): return paged(show("top"))
  me.width -= 5  # what the sign takes from its words
  try: top_ = show("top")
  finally: me.width += 5
  return paged(cornered(top_))
