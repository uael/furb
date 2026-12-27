"""side: what stands beside the talk: his sessions under their projects, what changed here, what each account has left and how full the context is."""

aside = types.SimpleNamespace(first=0, seen="", under=0, files=False, file=0, id="", left=0.0)  # first: the first row of the list. seen: the session for which it was turned last. under: the rows below. files: each file has a row, from file on. id: the session under the pointer, and when it left
TINTS = "you", "keyword", "call", "rose", "number", "good"

def breadth():
  """How wide the side is, or 0 when the window has no room for it or he hid it."""
  return next((wide for least, wide in ((180, 48), (140, 40), (110, 34)) if me.wide >= least), 0) if view.id and me.notes.get("side") is not False else 0
def bar(parts, wide, of=1.0):
  """Shares of one whole as a line, each as (share, look), and what is left. A cell looks as the share at its middle, so many small ones make it no longer."""
  ends = [*itertools.accumulate(share for share, _ in parts)]
  all_ = ends[-1] if ends else 0
  full = min(wide, max(round(all_ / (of or 1) * wide), int(all_ > 0)))
  looks = [next(look_ for end, (_, look_) in zip(ends, parts) if (n + 0.5) * all_ < end * full) for n in range(full)]
  return [*[("━" * len([*some]), look_) for look_, some in itertools.groupby(looks)], ("━" * (wide - full), "line")]

# How a session stands.

def called(s): return s.get("name") or short(s.get("first", ""), 40) or "a new session"
def project_name(s): return top_of(s).rstrip("/").rpartition("/")[2] or "/"
def name_of(id):
  """A session by its name, and by its project where that is another one."""
  s = stands.get(id); return called(s) + f" of {project_name(s)}" * (project_name(s) != project_name(stands.get(view.id, s))) if s else "you" if id == me.who else id
def awake(s): return s.get("does") != "ended"
def begun(s):
  """Who stands at the head of those that began each other, up from this one: a session that a person began."""
  for _ in range(9):
    if not (up := stands.get(s["by"])) or not awake(up): break
    s = up
  return s
def near(below=""):
  """The sessions of this project that are open, each below the one that began it, the newest first. below: a folder, for those of the projects in it too."""
  own = in_view().get("project")
  return [s for heads in places().values() for each in heads if each["project"] == own or below and top_of(each).startswith(f"{below}/") for s, _ in ((each, 0), *below_of(each))]
def below_of(s, deep=1):
  """Those that a session began, each with those of its own below it."""
  return [x for each in sorted((k for k in stands.values() if k["by"] == s["id"] and awake(k)), key=lambda k: -k.get("born", 0)) for x in ((each, deep), *(below_of(each, deep + 1) if deep < 9 else ()))]
def pinned(): return me.notes.get("pins") or []
def places():
  """The sessions that people began, by the name of his group or by project. Each keeps its place while it works, asks or is read: what is new comes first, below what he pinned."""
  groups, pins, got = me.notes.get("groups") or {}, pinned(), {}
  for s in sorted((s for s in stands.values() if awake(s) and begun(s) is s), key=lambda s: (s["id"] not in pins, -s.get("born", 0))): got.setdefault(groups.get(s["id"]) or s["project"], []).append(s)
  return dict(sorted(got.items(), key=lambda each: (each[0] == each[1][0]["project"], -max(s.get("born", 0) for s in each[1]))))
def ranked(s):
  """Where it stands in a list: what he pinned first, then what asks him, then what works, then the newest."""
  return s["id"] not in pinned(), 0 if needs(s) else {"works": 1, "opens": 1, "waits": 1}.get(s["does"], 2), -s.get("last", 0)
def unread(s):
  """Whether it said something that he has not seen, in a session that he began or where he looked before."""
  said = s.get("said") or {}
  return said.get("who") not in (None, me.who) and said["at"] > me.notes.get(f"seen.{s['id']}", 0 if s["by"] == me.who else me.now)
@on("state", "sessions", "view", "focused")
def _(*_):
  """What stands before him is read, in each window of his and also after a restart."""
  at = (in_view().get("said") or {}).get("at", 0)
  if me.focused and at > me.notes.get(f"seen.{view.id}", 0): note(f"seen.{view.id}", at)
def now_of(s):
  """How a session stands and since when. The foot, its row and each count ask this alone. furb says it, but what he sent has no answer yet: his words are work from that key on, and so is his answer, and his pause holds. What this window knows of its calls says how long they ran, without a pause."""
  how, at, began, t = s.get("does", "rests"), s.get("since") or me.now, s.get("began") or s.get("since") or me.now, talks.get(s.get("id"))
  if s.get("id") == view.id and how not in ("ended", "opens"):
    held_ = held_of(s)
    if "" in held_ and how != "paused": return "paused", max([one.at for one in unsent() if one.sort == "pause"], default=me.now)
    if how == "paused" and not held_: how, at = ("works", began) if running(t) else ("rests", at)
    s = {**s, "does": how}
  if (dry := dry_in(t) if t else None) and s["id"] == view.id or held_back(s):  # of the one in view the talk says why at once
    why_ = dry.runs["stuck"] if dry else s
    return "waits" if why_.get("until") or why_.get("turn") else "halted", dry_since(dry) if dry else at if how == "halted" else began
  if how == "waits" and (b := awaited(t)): return how, me.now - b.lasted
  if how == "works" or how == "asks" and not asks_him(s): return "works", began
  mine_ = [p.at for p in sent.values() if p.line["do"] == "say" and (p.line.get("in") or view.id) == s.get("id")] if how == "rests" and me.linked else ()
  return ("works", mine_[0]) if mine_ else (how, at)
def does(s): return now_of(s)[0]
def awaited(t):
  """The call for whose end it waits, when this window has its rows: one that goes before one that is paused."""
  held_ = {*t.state.get("held", ())} if t else ()
  return min((b for b in running(t) if shown(b) and b.kind not in ("reply", "run")), key=lambda b: (bool(held_ & {b.name, b.by}), b.row), default=None) if t else None
def dry_in(t): return next((a for a in running(t) if a.kind == "reply" and a.wrote is None and (a.runs or {}).get("stuck")), None)
TURN = "as many agents work as the settings allow"  # they wait for one another, and each goes on by itself
def held_back(s):
  """Whether furb itself failed at it, or no reply comes for a reason that stood longer than a moment."""
  if s.get("does") != "works" or s.get("why") in (None, "", TURN): return s.get("does") == "halted"
  wait = 4 + s.get("last", 0) - me.now
  if wait > 0: again(wait)
  return wait <= 0
def cannot(s): return held_back(s) and not s.get("until")  # what goes on by itself at an hour needs nobody
@functools.lru_cache(99)
def question_in(said):
  """The last question of its last paragraph, with the list below it, but none in a quote or in code."""
  bare_ = re.sub(r"(?s:```.*?(?:```|\Z))|`[^`\n]*`|\"[^\"\n]*\"|“[^”\n]*”", lambda m: m[0].replace("?", " "), said)
  last_ = re.sub(r"\n\s*\n(?=\s*(?:[-*]|\d+[.)]) )", "\n", bare_).rpartition("\n\n")[2]
  return next(reversed(re.findall(r"(?:(?![.!?:]\s|\n).)+\?(?=[\s)*_]|$)", last_)), "").strip()
def asks_what(s):
  """What it asks him: a question to people, or one in its last words, which stands until somebody writes there."""
  said = s.get("said") or {}
  if asks_him(s) or s["does"] not in ("rests", "paused") or "@" not in s["by"][:1] or said.get("who", "@")[:1] == "@": return asks_him(s) and s["question"]
  return question_in(said.get("ends") or said["text"])
def asks_now(s): return bool(asks_what(s)) and not cannot(s)  # also while it works on or is paused
def needs(s): return asks_now(s) or cannot(s)
def waits_on(s):
  """The name of the session for whose answer it waits, which `on` holds as that agent wrote it: one of its own project before any other."""
  name, _, place = (s.get("on", "") if s.get("does") == "waits" else "").partition("@")
  those = [each for each in stands.values() if name and name in (each["id"], each["name"]) and place in ("", project_name(each))]
  return name_of(min(those, key=lambda each: each.get("project") != s.get("project"))["id"]) if those else s.get("on", "") * bool(name)
def busy(s): return does(s) in ("works", "opens", "waits")
def sign(s):
  """How a session stands, as one sign. Only that of the one in view turns: ten that turn are nothing to read beside."""
  match "asks" if asks_now(s) else does(s):
    case "asks" | "paused" as how_: return icon(how_)
    case "halted": return icon("stuck")
    case "works" | "opens" if s["id"] == view.id: return f"{spin()} ", "accent turns aside"
    case "works" | "opens" | "waits": return "· ", "accent aside"
  return icon("unread") if unread(s) else ("  ", "")
def doing(s):
  """What a session does, in a few words."""
  how = does(s)
  if how == "opens": return f"waking up {s.get('why', '')}".rstrip()
  if asks_now(s): return "paused: " * (how == "paused") + short(unmarked(question_in(asks_what(s)) or asks_what(s)), 60)
  if waits_on(s): return f"waits for {waits_on(s)}"
  if how == "waits" and s.get("until"): return f"until {clock(s['until'])}"
  if how == s.get("does") == "waits": return thing_of(b, 60) if (b := awaited(talks.get(s["id"]))) else short(done_by(re.sub(r"^(reply|run)\d+$", "", s.get("why", ""))), 60)
  return how if how in ("paused", "ended") else short(bared(s.get("why", "")), 60) if how in ("halted", "waits") else ""
QUIET = 1200  # seconds with no row, from which on what works has a mark
def since(s):
  how, at = now_of(s)
  return f"quiet {seconds(me.now - s['last'])}" if how in ("works", "waits") and me.now - s.get("last", me.now) > setting("quiet", QUIET) else "" if not s.get("since") or how == "opens" else seconds(int(me.now - at)) if how in ("works", "waits", "asks") and me.now - at < 86400 else clock(at)
def aged(s):
  """For how long it does that, in three signs, so that the names have the room. Only the first minute counts its seconds."""
  if since(s)[:5] == "quiet": again(60); return since(s).split(" ")[0] + " " + since(s).split(" ")[1]
  how, at = now_of(s)
  past = max(0, me.now - at)
  if how != "rests" or past < 3600: again(1 - past % 1 if past < 60 and how != "rests" else 60 - past % 60)
  return ("now" if how == "rests" else f"{int(past)}s" if past >= 1 else "") if past < 60 else f"{past // 60:.0f}m" if past < 3600 else f"{past // 3600:.0f}h" if past < 86400 else f"{past // 86400:.0f}d"
def alive(): return [s for s in stands.values() if awake(s) and (asks_now(s) or s["does"] != "paused")]
def counted(those, wide=999):
  """How many ask him, work and are held, for the head of a list, with what fits into so much room. One that waits for its own command works, since he has nothing to do there."""
  asks_, those = sum(map(asks_now, those)), [s for s in those if not asks_now(s)]
  new = sum(map(unread, those))
  some = lambda *of: sum(does(s) in of for s in those)
  stuck_, held_ = some("halted"), some("paused")
  late_ = sum(map(held_back, those)) - stuck_
  work_ = some("works", "opens", "waits") - late_
  told_ = lambda n, word, ink: [(f"  {n} {word}", ink)] * bool(n)
  all_ = [each for each in (told_(asks_, f"ask{'s' * (asks_ == 1)} you", "warn"), told_(stuck_, "stuck", "warn"), told_(new, "unread", "accent"), [("  ", ""), *shine(f"{work_} working")] if work_ else [], told_(late_, "waiting", "dim"), told_(held_, "paused", "warn")) if each]
  less_ = [[(word.replace(" you", ""), *look_) for word, *look_ in each] for each in all_]
  if broad(sum(less_, [])) <= wide < broad(sum(all_, [])): all_ = less_
  while all_[1:] and broad(sum(all_, [])) > wide: all_.pop()  # a count is whole or away
  return sum(all_, [])
draws("session", "elsewhere", "model")(lambda below, *x: [])  # kits put theirs into these lists

# The list of them.

draws("logo")(lambda below, top: None)  # a kit that has the logo of a project gives it here, in two columns
def mark_of(title, top=""):
  """What stands before the name of a project: its logo, or a mark in a color of its own."""
  return show("logo", top) or ("▪ ", TINTS[sum(n * ord(c) for n, c in enumerate(title, 1)) % len(TINTS)])
def pointed():
  """The session under the pointer. What stands at the end of its row stays for a moment, so that he gets there."""
  word_, _, id = me.rests.partition(" ")
  if word_ in ("near", "renames", "archives"): aside.id, aside.left = id, 0.0
  elif aside.id:
    aside.left = aside.left or me.now
    if me.now - aside.left >= 0.3: aside.id = ""
    else: again(0.3 - me.now + aside.left)
  return aside.id
def session_row(s, wide, names, deep=0, title="", many=0):
  """A session: how it stands, its name, what it does and for how long. title: the project, for one that is alone there."""
  here, id, ago_ = s["id"] == view.id, s["id"], aged(s)
  lead = sign(s)
  if title and lead[0] == "  ": lead = mark_of(title, top_of(s))
  name, room_ = title or called(s), wide - 2 - 2 * deep - max(3, len(ago_)) - 2
  pin = [(" ", ""), icon("rises", "faint")] if id in pinned() else []
  name, look_ = short(name, max(8, room_ - 2 * bool(pin))), "bold" if here else "" if does(s) != "rests" or unread(s) else "dim"
  first, says = max(names, 2 * deep + broad([(name, look_), *pin]) + 2) + 2, doing(s) or (short(unmarked(s["said"]["text"]), 60) if unread(s) and not busy(s) else "")  # what it brought, for who decides where to look first
  if first + broad([(says, "")]) > wide - max(3, len(ago_)) - 2: says = says.removeprefix("until ")  # the hour stands whole in a narrow list
  more_ = [(f"{called(s)}  ", "dim")] * bool(title and called(s) != title) + [(f"{many} agents  ", "faint")] * (many > 1) + [("1 agent  ", "faint")] * (many == 1) + [(says, "faint")] * bool(says) + pieces(show("session", s))
  tools = [(" " * max(2, len(ago_) - 1), ""), ("¶", "dim", f"renames {id}"), (" ", ""), (icon("close")[0].strip(), "dim", f"archives {id}")]
  return row(text(*(shine(name, look_ or "ink") if busy(s) and begun(s) is s else [(name, look_)]), *pin, lead=[("  " * deep, ""), lead], w=first), text(*more_, right=tools if pointed() == id else [("  ", ""), (f"{ago_:>3}", "warn" if ago_[:5] == "quiet" else "faint")], cut=True, grow=True), on=f"near {id}", fill="quiet" if here else "")
def heading(key_, those, shut):
  """The name of a project. A press folds what stands in it, and under the pointer comes a way to begin a session there."""
  title, top, on_ = key_ if key_ != those[0]["project"] else project_name(those[0]), top_of(those[0]) if key_ == those[0]["project"] else "", f"project {key_}"
  over_ = me.rests in (on_, f"begins {top}")
  own = any(begun(stands[view.id]) is s for s in those) if view.id in stands else False
  return text((title, "" if own else "dim"), lead=icon("folded" if shut else "open", "dim") if over_ else mark_of(title, top), right=[(" + ", "accent", f"begins {top}")] if over_ and top else (str(len(those)), "faint") if shut else "", cut=True, on=on_)
def few(those):
  """Who of many that a session began has a row: who needs him, then who works or did so a moment ago, and the one in view. Up to five have one each."""
  if len(those) <= 5: return those
  most, late = max(3, me.height // 12), lambda s: s["does"] == "rests" and me.now - s.get("since", 0) < 10
  if any(late(s) for s, _ in those): again(1)
  works_ = [s["id"] for s, _ in those if busy(s) or late(s)][:most]
  return [x for x in those if needs(x[0])] + [x for x in those if not needs(x[0]) and (x[0]["id"] in works_ or x[0]["id"] == view.id)]
def rest_row(those, of, open_):
  """One row for all others, which opens them below it, so that it stays under the pointer."""
  full, works_ = sum(busy(s) and "limit" in s.get("why", "") for s, _ in those), sum(busy(s) and "limit" not in s.get("why", "") for s, _ in those)
  return text((f"{len(those)} more", "dim"), (", " * bool(full), "faint"), (f"{full} at a limit" * bool(full), "warn"), (f", {works_} working" * bool(works_), "faint"), icon(" open" if open_ else " folded"), lead="    ", cut=True, on=f"agents {of}")
def list_rows(wide):
  """The rows of the list as (row, its session), those of each project together."""
  shut, opened, all_, made = me.notes.get("shut") or [], me.notes.get("opened") or [], places(), []
  own = begun(stands[view.id]) if view.id in stands else {}
  names = min(max((broad([(called(s), "")]) + 2 for heads in all_.values() for s in heads), default=0) + 2, 14 if wide < 44 else 18)
  for key_, heads in all_.items():
    rows, closed = [], key_ in shut
    for s in heads:
      those = below_of(s)
      must = [x for x in those if needs(x[0]) or x[0]["id"] == view.id]
      alone = len(heads) == 1 and s is not own and key_ == s["project"]
      if closed and s is not own and not needs(s) and not must: continue
      deep = 0 if alone else 1
      seen_ = few(those) if s is own and not closed else must
      rows.append((session_row(s, wide, names, deep, project_name(s) if alone else "", many=len(those) if s is not own else 0), s))
      rows += [(session_row(k, wide, names, 2 if s is own and len(those) > 5 else deep + n), k) for k, n in seen_]
      if s is own and not closed and (left := [x for x in those if x not in seen_]):
        rows.append((rest_row(left, s["id"], s["id"] in opened), None))
        if s["id"] in opened: rows += [(session_row(k, wide, names, 2), k) for k, _ in left]
    made.append([*([] if len(heads) == 1 and own not in heads and key_ == heads[0]["project"] else [(heading(key_, heads, closed), None)]), *rows])
  return made
@draws("sessions")
def _(below, wide, high=0):
  """His sessions under their projects, in an order that holds while they work. What does not fit turns under the wheel."""
  high = max(5, high or me.height - 22) - 1
  parts = list_rows(wide)
  counts_, key_ = [("Sessions", "bold"), *counted(alive(), wide - 8)], keyed("ctrl+b")
  head = text(*counts_, right=(key_, "faint", "key ctrl+b") if broad(counts_) + broad([(key_, "")]) < wide else None, cut=True, on="view sessions")
  gaps = [n > 0 and (len(part) > 1 or len(parts[n - 1]) > 1) for n, part in enumerate(parts)]
  airy = sum(map(len, parts)) + sum(gaps) <= high
  rows = [x for gap, part in zip(gaps, parts) for x in ([("", None)] * (gap and airy) + part)]
  if len(rows) <= high: aside.first = aside.under = 0; aside.seen = view.id; return column(head, *[node for node, _ in rows])
  high -= 1
  if aside.seen != view.id and (at := next((n for n, (_, s) in enumerate(rows) if s and s["id"] == view.id), None)) is not None: aside.seen, aside.first = view.id, at - high + 2 if at >= aside.first + high else min(aside.first, max(0, at - 1))
  aside.first = max(0, min(aside.first, len(rows) - high))
  seen_, out_ = rows[aside.first:aside.first + high], [s for _, s in [*rows[:aside.first], *rows[aside.first + high:]] if s and asks_now(s)]
  aside.under = len(rows) - aside.first - high
  end = text(icon("more") if aside.under else ("↑ ", "faint aside"), (f"{aside.under or aside.first} more", "faint"), (f"  {len(out_)} ask{'s' * (len(out_) == 1)} you" * bool(out_), "warn", f"near {out_[0]['id']}" if out_ else ""), on="tell side")
  return column(head, *[node for node, _ in seen_], end)
def turns(name, id):
  """Fold or open what stands under a name of the list, in each window of his."""
  had = me.notes.get(name) or []
  note(name, [each for each in had if each != id] + [id] * (id not in had))
  opens(f"side {id}", (lambda: turns(name, id)) if (id in had) == (name == "shut") else None)
press("project", tip=lambda key_: f"{next((homed(top_of(s)) for s in stands.values() if s['project'] == key_), key_)}   click to {'open' if key_ in (me.notes.get('shut') or []) else 'fold'} it")(lambda key_: turns("shut", key_))
press("agents", tip=lambda id: "click to show fewer" if id in (me.notes.get("opened") or []) else "click to show each agent")(lambda id: turns("opened", id))
press("renames", tip="click to give it another name")(lambda id: renames(stands[id]))
press("archives", tip=lambda id: f"click to {'stop its work and ' * busy(stands[id])}put it away. A word opens it again", acts=True)(lambda id: archives([stands[id]]))
def told_of_session(name):
  """What a session is, before what a press on it does: its model, how full it is, who began it and what for."""
  s = session_of(name)
  if not s: return "click to go there"
  said = [called(s), s.get("model") or "no model", f"{s['used'] / s['window']:.0%} full" if s.get("window") and s.get("used", 0) * 100 >= s["window"] else "", f"${s['cost']:,.2f}" if s.get("cost") else "", f"{name_of(s['by'])} began it"]
  told_ = "   ".join(filter(None, said))
  room_ = within() - len(told_) - 7
  for_ = " ".join(unmarked(s.get("first") or "").split())
  if room_ > 12 and for_ and for_ != called(s): told_ += f"   {short(for_, room_)}"  # what it is for goes before what he knows
  return told_ + "   click to go there" * (s["id"] != view.id)
@press("goes", "near", tip=told_of_session)
def _(name):
  """Another session, by its id or its name."""
  if s := session_of(name): goes_to(s["id"])

@wheel("side", "near", "project", "agents")
def _(rows): aside.first += 1 if rows > 0 else -1
@wheel("changed")
def _(rows):
  if not aside.files: return False
  aside.file += 1 if rows > 0 else -1

# What changed, what the accounts have left, and the whole column.

def is_work(path):
  """Whether a file is work of his: all in the project, and outside of it what is neither in a temporary folder nor in the home of furb, as the page of an owner."""
  return path.startswith(rooted().rstrip("/") + "/") or not (TEMPS.match(path) or re.search(r"/projects/[0-9a-f]{12}/", path))
def written_(): return [a for a in view.talk.acts.values() if a.kind == "write" and a.end and not a.error and a.words and is_work(file_of(a))]
@draws("altered")
def _(below): return {path: lines_ for n, (path, lines_) in enumerate(wrote_here().items()) if n > 40 or not lacks_it(given("paths", 60, word=path, folders=False), path)}  # what a command took away again is no change
@still
def wrote_here():
  """The files that this session wrote, the last first, as {whole path: (lines that came, that went)}. A kit that knows git gives all that no commit has yet."""
  files_ = {}
  for a in written_():
    more, less, _ = files_.get(file_of(a), (0, 0, 0))
    files_[file_of(a)] = more + (a.lines or 0), less + (a.gone or 0), a.row
  return {path: files_[path][:2] for path in sorted(files_, key=lambda path: -files_[path][2])}
@draws("work")
def _(below, wide):
  """What changed here, each file once, with how many lines came and went in all. A kit puts its own under it."""
  files_ = show("altered")
  if not files_: return None
  paths, long_ = [*files_], len(files_) > 5
  counts = lambda more, less: [("  ", ""), (f"+{more}" if more else "", "good"), (f" −{less}" if less else "", "bad")]
  fit = min(len(paths), max(5, me.height // 3)) if aside.files else len(paths) if not long_ else 4
  aside.file = max(0, min(aside.file, len(paths) - fit)) if aside.files else 0
  under = len(paths) - aside.file - fit
  head = text(("Changed", "bold"), (f"  {many(len(paths), 'file')}", "dim"), *[icon(" open" if aside.files else " folded")] * long_, right=counts(*map(sum, zip(*files_.values()))), cut=True, on="changed" if long_ else "")
  rows = [text(*named(tailed(untemp(inside(path)), wide - 4 - measured(counts(*files_[path]))), lit=True), right=counts(*files_[path]), cut=True, on=f"changed {path}") for path in paths[aside.file:aside.file + fit]]
  return column("", head, *rows, text(icon("more") if under else ("↑ ", "faint aside"), (f"{under or aside.file} more", "faint"), on="changed") if under or aside.file else None)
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
@menu("changed")
def _(path): return [("open it", lambda: opens_changed(path)), ("name it in the message", lambda: one("Input").type("type", f"@{inside(path)} ")), ("copy its path", lambda: copy(path))] if path else []
@draws("accounts")
def _(below, wide):
  """What each account has left, by the limit that comes first."""
  room_ = wide - 2 - min(max((len(a["name"]) for a in me.accounts), default=0), wide // 3)
  own = known_now().get("by")  # it stands first and in ink, also with no limit to show
  those = [(a, max(a.get("limits") or [], key=lambda each: each[1], default=None), show("account", a, room_)) for a in me.accounts]
  silent = {}
  for a, most, says in those:
    if a["name"] == own and not most and not says: says = text(("answers here", "dim"))
    if says: silent.setdefault(str(says), (says, []))[1].append(a["name"])
  those = [(a["name"], most, says) for a, most, says in those if most and not says] + [(names_[0] if len(names_) == 1 else many(len(names_), "account"), None, says) for says, names_ in silent.values()]
  those.sort(key=lambda each: each[0] != own)
  if not those: return None
  first = min(max(len(name) for name, *_ in those), wide // 3)
  ends_ = lambda most, hour: [(f"  {clock(most[2])}" if hour and most[2] else "", "faint"), (f"{min(most[1], 1):>6.0%}", "warn" if most[1] > 0.8 else "dim")]  # when it opens again, and its share
  line_ = lambda hours: wide - first - 2 - max((broad(ends_(most, hours)) for _, most, _ in those if most), default=0)
  both = line_(True) >= 5
  opens_ = lambda most: most and most[2] and (both or most[1] > 0.8)
  def left_(most, says):
    if not most: return [says]
    share, hour = most[1], opens_(most)
    line = line_(both) * bool(both or not hour)  # without room for both the hour stands in place of the bar
    return text(*bar([(share, "bad" if share >= 1 else "warn" if share > 0.8 else "accent")], line), w=line), text(*ends_(most, hour), end="right", grow=True)
  return column(text(("Accounts", "bold"), right=("resets  used" if any(opens_(most) for _, most, _ in those) else "used", "faint")), *[row(text((short(name, first), "" if own in (None, name) else "dim"), w=first + 2), *left_(most, says)) for name, most, says in those], "")
@draws("side")
def _(below):
  """What stands at the right of a wide window: the list has the rows that the others leave."""
  if not (wide := breadth()): return None
  inner = wide - 4
  context, accounts_, work_ = show("filling", inner), show("accounts", inner), show("work", inner)
  left_ = lambda *those: me.height - sum(tall(x, inner) for x in those if x)
  if left_(context, accounts_, work_) < 9: work_ = None  # an open context needs the height
  if left_(context, accounts_) < 9: accounts_ = None
  return column(show("sessions", inner, left_(context, accounts_, work_) - 3), work_, column(grow=True), accounts_, context, w=wide, **INSET, on="tell side")
class Beside(Sheet):
  """The same column over the page, for a window with no room beside it: the sessions, and one key apart what is used up."""
  over, about = True, "Sessions"
  def nodes(self):
    """The rows on which he can stand, by the word of their press."""
    return {x[1]["on"]: x for x in self.drawn if x[1].get("on", "").split(" ")[0] in ("near", "project", "agents", "view")}
  drawn = ()
  def draw(self):
    if breadth(): keys.on = ""; return None
    inner = within() - 2
    way = lambda name: (name, "bold" if name == self.about else "dim", f"about {name}")
    head = text(way("Sessions"), "   ", way("Usage"), right=way_out(*(counted(alive()) if self.about == "Sessions" else ())), cut=True)
    if self.about == "Usage":
      made = [show("accounts", inner), show("filling", inner, True)]
      if sum(tall(x, inner) for x in made if x) > me.height - 9: made[1] = show("filling", inner)
      return plate(column(head, "", *made), "fill", on="tell sheet")
    _, _, (_, *self.drawn) = show("sessions", inner, me.height - 9)
    those = [*self.nodes()]
    if self.at not in those: self.at = f"near {view.id}" if f"near {view.id}" in those else those[0] if those else ""
    for on, x in self.nodes().items(): x[1]["fill"] = "tab" if on == self.at else ""
    return plate(column(head, "", *self.drawn), "fill", on="tell sheet")
  def moves(self, by):
    those = [*self.nodes()]
    at = those.index(self.at) + by if self.at in those else 0
    if at >= len(those) and aside.under: aside.first += by; self.at = ""
    elif at < 0 and aside.first: aside.first += by; self.at = ""
    if those and self.at: self.at = those[max(0, min(at, len(those) - 1))]
  def wheel(self, rows): aside.first += 1 if rows > 0 else -1; self.at = ""
  def keys(self):
    other = "Usage" if self.about == "Sessions" else "Sessions"
    return [*[("enter", "open", lambda: strikes_at(self.at)), *self.turning()] * (self.about == "Sessions"), ("tab", other.lower(), lambda: setattr(self, "about", other)), *self.closing()]
  def type(self, name, said):
    if name == "type" and self.about == "Sessions": show_view("Sessions", sought=said)
  def ends(self): keys.on = ""
def strikes_at(on_):
  if on_[:5] == "near ": keys.on = ""
  if on_: presses(on_)
press("about", tip="click to turn there")(lambda name: setattr(one("Beside"), "about", name))
def shows_side():
  shown = me.notes.get("side") is False
  note("side", shown)
  opens("row side", shows_side if shown else None)
@key("ctrl+b")
def _():
  """Show or hide what stands beside the talk."""
  if me.wide >= 110: shows_side()
  elif keys.on == "Beside": keys.on = ""
  else: show_view("Beside")
