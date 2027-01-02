PIECE = dict(text="", things=[], caret=0)  # what moves with a draft, wherever it stands
draft = state("draft", **PIECE, born=0, start=None, python=False, back=0, held=None, aside=None, other=None, beside="", asked="", marks={}, put=0)  # marks: for each place the last change of each window that it holds
past_ = state("past", said=[])  # what he wrote here, the newest last, with what he let go. A line of Python begins with /run
hand = types.SimpleNamespace(pick=-1, ran=None, shut=False, again=("", "", 0.0), missed=0.0, down=None, whom=False)
DROPS = re.compile(r"(~|/).*/?[^/]+\.\w{1,8}$|(~|/(Users|home|root|tmp|private|Volumes|mnt|media|opt|var|etc|srv|usr))/.*[^/]|(?i:[^\s:]+/[^/]+\.(png|jpe?g|gif|webp|bmp|tiff?|heic)$)")  # so /api/v1/users stays the words that it is
def thing_at(sign, of=draft): return of["things"][n] if 0 <= (n := ord(sign) - SIGN) < len(of["things"]) else None
def words_in(kind, what, name):
  """How a thing stands in what he writes, an agent with its place only where another has its name."""
  if kind != "session": return label(kind, what, name)
  return f"@{what if sessions_named(called_ := what.rpartition(' of ')[0])[1:] else called_}".replace(" ", "\u00a0")
def puts_in(kind, what, name=""):
  if kind == "picture" and not name: name = f"image-{1 + sum(t[0] == 'picture' and chr(SIGN + n) in draft.text for n, t in enumerate(draft.things))}.{IMAGE.search(what)[1].lower().replace('jpeg', 'jpg')}"
  draft.things = [*draft.things, [kind, what, name]]
  return chr(SIGN + len(draft.things) - 1)
def whole(part=slice(None), of=draft):
  """A draft as it is sent, with what is behind each thing. A file with which the name of an agent begins stands in quotes, so it names nobody. A name stands apart from what is before it, or nobody reads it as one."""
  def said(m):
    if not (t := thing_at(m[0], of)): return m[0]
    kind, what, name = t
    each = "@{0} (session {2} of {1})".format(*re.sub("[()]", "", what).rsplit(" of ", 1), name).replace("\u00a0", " ") if kind == "session" else f'<pasted lines="{what.count(chr(10)) + 1}">\n{what}\n</pasted>' if kind == "paste" else f"![{name}]({what})" if kind == "picture" else f'@"{what}"' if " " in what or not NAMED.fullmatch(f"@{what}") or any(s["name"].startswith(what) for s in sessions_named()) else f"@{what}"
    return " " * (each[0] == "@" and bool(re.match(r"[^\s(\[\"']", m.string[m.start() - 1:m.start()]))) + each
  return re.sub(rf"[{chr(SIGN)}-{chr(SIGN + 999)}]", said, of["text"][part])
def piece_of(said):
  """A text as a draft, where its things are things again."""
  text_, things = parted_in(said)
  things = [list(t) for t in things]
  def named(m):
    things.append(["session", f"{m['name']} of " + m["place"].replace(" ", "\u00a0"), m["id"]])
    return chr(SIGN + len(things) - 1)
  text_ = re.sub(rf"(?<![\w@$/.~-]){SESSION}", named, text_)
  return {"text": text_, "things": things, "caret": len(text_)}
def fills(said):
  p = piece_of(said); edits_to(p["text"], p["caret"])
  draft.things, draft.asked, hand.shut = p["things"], "", True
def his_own_draft(): return draft.held if draft.back else {k: draft[k] for k in PIECE} if draft.text else None  # also behind an older line
def as_sent(p): return whole(of=p) if p else ""
def lays(p, **more):
  """Another draft in the input."""
  draft.update({**PIECE, **(p or {}), "start": None, "back": 0, "held": None, "asked": "", **more})
  me.dirty = hand.shut = True; edited.pop(view.id, None)
def takes_up():
  """An older line that he changes or puts aside goes on as his draft."""
  if not draft.back: return
  if (his_ := as_sent(draft.held).strip()).lower() not in whole().lower(): draft.beside = "/run " * draft.python + his_; keeps(draft.beside)  # it was no beginning of that line
  draft.update(back=0, held=None)
def laid_out():
  """The draft as drawn: its words, its things, and the place of each letter and the caret."""
  shown_, inks_, at = "", [], []
  for sign in draft.text:
    at.append(len(shown_))
    if t := thing_at(sign): shown_ += words_in(*t); inks_.append([at[-1], len(shown_), f"chip-{t[0].replace('session', 'agent')}"])
    else: shown_ += sign
  at.append(len(shown_))
  return shown_, inks_, at, at[min(draft.caret, len(at) - 1)]  # an app can name one behind the end
@on("joins")
def _(early_):
  """What he wrote before his kept draft stood goes on in it at its caret."""
  if (was := early_.get("drafts")) and was != dict(draft):
    joins(was)
def joins(p):
  """A piece stands at the caret with its things."""
  n, draft.things = len(draft.things), [*draft.things, *p["things"]]
  puts_here("".join(chr(ord(sign) + n) if thing_at(sign, p) else sign for sign in p["text"]))
@on("notes")
def _(told):
  """His draft stands and ends in each open window. AGENTS.md says which of two goes on."""
  here_ = f"window.{view.id}"
  for name, value in told.items(): name[:7] == "window." and whole_draft(value)  # also those of an older furb
  those = {line["name"]: line["value"] for line in on_way("note")}; of_killed.pop(here_, None)
  for to, value in (of_killed | those).items():  # it goes out over what furb had by then
    if to[:7] != "window." or to == here_ or not told.get(to): continue
    new = as_kept(value); marks = whole_draft(new)["marks"]
    if any(marks.values()) and all(covers(told[to]["drafts"]["marks"].get(at, {}), by) for at, by in marks.items()): new["later"] = told[to].get("later") or {}  # furb had this line already, and what waited in it came back since
    lacks = meets(new, told[to])[1]; (new != value if to in those else lacks) and note(to, new)
  if not told.get(here_): return
  stamps(draft, me.had.get("drafts")); news = meets({"drafts": draft, "past": past_}, told[here_], me.touched); me.had["drafts"] = as_kept(draft)
  if news[me.notes[here_] is told[here_]]: keeps_state()  # or a kill leaves only what was told
of_killed = {}  # notes that waited here: furb can hear an older one behind, over the link of the killed window
def whole_draft(of):
  """The draft of a note, whole. What the note leaves out he never touched. One of an older furb joins it, as written apart."""
  first_ = as_kept(firsts["drafts"])
  if old := of.pop("draft", None):
    was = {k: old.get(k, v) for k, v in first_.items()}
    was |= {k: piece_of(was[k]) if was[k] else None for k in ("held", "other", "aside") if isinstance(was[k], str)}  # furb 0.5.0 kept bare words
    if "marks" not in old: was["marks"] = {at: {str(hash(as_sent(p))): was["born"] or 1} for at, p in in_places(was).items() if p}  # each of its states counts once, by when that draft began
    if of.setdefault("drafts", was) is not was: meets(of, {"drafts": was})
  d = of.setdefault("drafts", {}); [d.setdefault(k, v) for k, v in first_.items()]
  return d
def in_places(d):
  """What stands in each of its three places: his words, his Python, and what he put by."""
  those = zip(["words", "code"][::-1 if d["python"] else 1] + ["aside"], (d["held"] if d["back"] else d, d["other"], d["aside"]))
  return {at: {k: p[k] for k in PIECE} if p and p["text"] else None for at, p in those}
def same(p, q): return bool(p) == bool(q) and (not p or (p["text"], p["things"]) == (q["text"], q["things"]))
def stamped(by): return {**dict(sorted(by.items(), key=lambda i: i[1])[-20:]), me.id: max(me.now, by.get(me.id, 0) + 1e-6)}  # no time of a window stands for two states
def stamps(d, was):
  """Each place that changed since `was` holds a change of this window, also where nothing stands now."""
  had = in_places(whole_draft({"drafts": was or {}}))
  d["marks"] = {**d["marks"], **{at: stamped(d["marks"].get(at, {})) for at, p in in_places(d).items() if not same(p, had[at])}}
@on("keeps")
def _(): stamps(draft, me.had.get("drafts"))
def covers(a, b): return all(a.get(w, 0) >= n or len(a) > 19 and n < min(a.values()) for w, n in b.items())  # a full one let go of older ones
def meets(mine, other, after=0):
  """Take another note of his into mine, place by place, and say whether mine gained by it, and whether the other lacks what stands then. after: his last act here."""
  d, o, his = whole_draft(mine), whole_draft(other), mine.setdefault("past", {})
  said, theirs, line_ = his.get("said", []), (other.get("past") or {}).get("said", []), lambda at, p: p and "/run " * (at == "code") + as_sent(p).strip()
  had, new, made, marks, lost = in_places(d), in_places(o), {}, {}, []
  here = "code" if d["python"] else "words"
  for at, p in had.items():
    q, by, to = new[at], d["marks"].get(at, {}), o["marks"].get(at, {})
    newer, older, both = covers(to, by), covers(by, to), {w: max(by.get(w, 0), to.get(w, 0)) for w in {**by, **to}}
    left = [None if x and any(line_(at, x) in (y if at == "aside" else [y]) for y in went) else x for x, went in ((p, {*theirs} - {*said}), (q, {*said} - {*theirs}))]
    if left != [p, q]: p, q, both = *left, stamped(both)  # sent from one window, and only moved or put by in the other
    if newer != older: p = q if newer else p
    elif p and q and not same(p, q):  # both went on apart
      holds = lambda p, q: as_sent(p).startswith(as_sent(q))
      (_, _, less), (_, _, p) = sorted([(holds(x, p) and holds(x, q), max([t, *of.values()]), x) for x, t, of in ((p, after * (at == here), by), (q, 0, to))], key=lambda x: (*x[:2], x[2]["text"])); both = stamped(both)
      lost += [line_(at, less)] * (not holds(p, less))
    made[at], marks[at] = p or q if newer == older else p, both
  if o["put"] > d["put"]: d.update(put=o["put"], python=d["python"] if had[here] else o["python"])  # no text leaves his sight
  own, other_ = (made[k] for k in ["words", "code"][::-1 if d["python"] else 1])
  if d["back"] and max(marks[here].values(), default=0) <= after: d.update(held=own)
  elif d["back"] or not same(own, d): d.update({**PIECE, **(own or {}), "start": None, "back": 0, "held": None})
  first_ = next((n for n, p in enumerate(said) if p in theirs), 0)  # what stands before it fell out there
  now_ = [*said[:first_], *theirs, *(p for p in said[first_:] if p not in theirs)]
  now_ = [*(p for p in now_ if p not in lost and not any(p != each and each.startswith(p) for each in (*lost, o["beside"]))), *lost][-61:]; his.update(said=now_)
  d.update(other=other_, aside=made["aside"], marks=marks, beside=next((b for b in (d["beside"], o["beside"], *lost) if [b] == now_[-1:]), ""))
  lacks = lambda of, by: any(not same(made[at], of[at]) or not covers(by.get(at, {}), marks[at]) for at in made)
  return lacks(had, marks) or {*now_} != {*said}, lacks(new, o["marks"]) or {*lost} - {*theirs}  # by what they hold: two that met at once have it in two orders
@on("open")
def _(_):
  """With no link the draft of each window waits as a line, of which the last alone stands, with the others in it."""
  for line in on_way("note"):
    if (to := line["name"])[:7] == "window.": meets(line["value"], of_killed.get(to, {})); of_killed[to] = line["value"]
def picked(): return tuple(sorted((draft.start, draft.caret))) if draft.start is not None and draft.start != draft.caret else None
def marks_to(to): draft.start, draft.caret = draft.caret if draft.start is None else draft.start, to
def puts_here(said): change(*(picked() or (draft.caret, draft.caret)), said)
def change(lo, hi, new=""):
  if not draft.text:  # for whom he begins to write. What he begins just as a question comes was no answer to it
    if (q := asked_here()) and hasty(q): came[q.key][1] = True
    draft.asked = "removed" * bool(is_removed())
  edits_to(draft.text[:lo] + new + draft.text[hi:], lo + len(new))
  hand.pick, hand.shut = -1, ""
  keeps_notices(lambda n: n[3] != "order" or an_order(draft.text) and n[0] == why_not(whole().strip()))  # said while it lacks that
edited = {}  # by session: the drafts before this one, those that he took back, and the letters of the last edit
laid_in = state("laid in", over=False)
def begins_with():
  """What a kit lays into the input of a first page, and what enter does with it. His first key takes its place, and it never comes back in this session."""
  return show("offered") if not (draft.text or draft.python or draft.back or laid_in.over) and is_first() else None
def edits_to(text_, caret):
  """Give the draft another text. Letters that come or go one by one are one edit for super+z."""
  laid_in.over = True
  was, by = edited.setdefault(view.id, [[], [], 0]), len(text_) - len(draft.text)
  if text_ != draft.text:
    takes_up()
    if by * by != 1 or by != was[2]: was[0] = [*was[0][-99:], (draft.text, draft.caret, draft.things)]
    was[1:] = [], by
  draft.text, draft.caret, draft.start = text_, caret, None
def takes_back(n=0):
  """Take back the last edit of the draft, or with 1 bring it again."""
  was = edited.get(view.id, [[], []])
  if was[n]: was[1 - n].append((draft.text, draft.caret, draft.things)); was[2:], draft.start, hand.shut, (draft.text, draft.caret, draft.things) = [0], None, "", was[n].pop()

def dropped(said):
  """The paths of dropped or pasted files, else none."""
  if "\n" in said.strip() or len(said) > 4000: return []
  those = [re.sub(r"\\(.)", r"\1", one.strip("'\"").removeprefix("file://")) for one in re.findall(r"'[^']+'|\"[^\"]+\"|(?:\\.|\S)+", said)]
  return [each.rstrip("/") for each in those] if those and all(DROPS.match(each) for each in those) else []
def lacks_it(got, path): return got is not None and path not in [each.rstrip("/") for each in got]
def pastes(said):
  if draft.python: return puts_here(said + "\n" * said[said.rfind("\n"):][1:2].isspace())  # the empty line ends its block, so enter runs it
  if paths := dropped(said):
    new = " ".join(puts_in("picture" if IMAGE.search(path) else "file", path) for path in paths)
    for path in paths * bool(me.at): send("paths", None, lambda got, why, path=path: lacks_it(got, path) and notice(f"{path} isn't on {me.at}, where this session runs. scp '{path}' {me.at}:/tmp copies it there", "warn", 30), word=path, folders=False)
  elif said.count("\n") > 4 or len(said) > 799: new = puts_in("paste", said.strip("\n"))
  else: return joins(piece_of(said))
  lo, hi = picked() or (draft.caret, draft.caret)
  change(lo, hi, " " * bool(lo and not draft.text[lo - 1].isspace()) + new + " " * (not draft.text[hi:hi + 1].isspace()))
draws("left")(lambda below: whole() or "".join(past_.said[-1:]).removeprefix("/run "))  # what he wrote last

def keeps(said):
  if said.strip(): past_.said = [*(p for p in past_.said[-60:] if p != said), said]
def sent_():
  """What he wrote in this project, the newest last: Python or words, as now, and after a slash both."""
  those = dict.fromkeys([*reversed(past_.said), *[p["text"] for p in given("sent", 60, most=500) or []]])
  return [p[5 * draft.python:] for p in reversed(those) if draft.python == p.startswith("/run ") or draft.text[:1] == "/" and not draft.python]
def rest():
  """What followed the last time that he began so."""
  if not draft.text or draft.caret < len(draft.text) or draft.back or sight.seek is not None or found(): return ""
  those = [p for p in reversed(sent_()) if len(p) > len(draft.text) and p.lower().startswith(draft.text.lower())]
  for p in those[:6]:
    if not (bad := failed_(p)): return "" if bad is None else p[len(draft.text):]
  return "".join(those[:1])[len(draft.text):]
def failed_(said):
  """Whether a line of his raised when he gave it last, or names a file that is gone. None: not known yet."""
  if next((fault_in(a) for a in reversed(view.talk.log) if is_a("run", a) and typed_as(a.code, a.did).strip() == said.removeprefix("/run ")), None): return True
  those = ["./" * ("/" not in path) + path for m in NAMED.finditer(said) if m[0][0] == "@" and "." in (path := m[0][1:].strip('"').rstrip("/")).rpartition("/")[2] and path.strip("./")]
  got = [given("paths", 60, word=path, folders=False) for path in those]
  return None if None in got else any(map(lacks_it, got, those))
def waits_still():
  """The last message of his that no reply has read, when nothing came after it."""
  t = view.talk
  last = next((s for s in reversed(t.log) if isinstance(s, Act) or s.sort == "talk"), None)
  return last if is_a("talk", last) and last.who == me.who and not last.to and last.row > t.state.get("read", 0) else None
def sent_with():
  """What holds his words. A draft that gave its place to another one goes first, whatever it says."""
  his_ = as_sent(his_own_draft())
  return [p for p in sent_() if p != his_ and (his_.strip().lower() in p.lower() or "/run " * draft.python + p == draft.beside == past_.said[-1])]
@press("unsays", tip="click to take it back into the input", acts=True)
def unsays(*_):
  """His last message comes back whole, while nobody has read it."""
  if s := waits_still(): fills(s.text); send("back", row=s.row, then=lambda _, w: w and notice(f"it has already been read: {w}", "warn"))
def older_line(step):
  """Go through what he sent that holds what he typed, and his draft at its end."""
  if step > 0 and later.sends and not draft.text and not draft.back: return gives_back(-1)
  if step > 0 and not draft.text and not draft.back:
    if way_ := [s for s in sent.values() if s.line["do"] == "say" and s.line["in"] == view.id]:  # back once it is there, or goes out twice
      way_[-1].then = lambda got, why, to=way_[-1].line: fills(to["text"]) if why else draft.text or to["in"] != view.id or older_line(1)
      return
    if waits_still(): return unsays()
  those, held = sent_with(), his_own_draft()
  if not those and (step > 0 or not draft.back): hand.missed = me.now + 2 if step > 0 else 0.0; return
  back = min(max(draft.back + step, 0), len(those))
  if back != draft.back: lays(piece_of(those[-back]), back=back, held=held) if back else lays(held)
def empties(sent_=""):
  """Up finds what went out, and a draft that he put aside for it has its place again."""
  keeps(sent_)
  fills("")
  edited.pop(view.id, None)
  if not choice.back: swaps("aside")
def swaps(pocket):
  takes_up()
  was, own = draft[pocket], his_own_draft()
  lays(was, **{pocket: own})
def switch():
  swaps("other")
  draft.python, draft.put = not draft.python, me.now
  opens("row python", switch if draft.python else None)
press("python", tip="click to write Python")(lambda _: None if draft.python else switch())
press("prompt", tip="click to write to the agent")(lambda _: switch() if draft.python else None)
press("aside", tip="click to bring it back")(lambda _: stands_again() if choice.back else swaps("aside"))
press("writes", tip="click to write it")(puts_here)


OLDER = dict(discussions="threads", pin="sessions", group="sessions", later="help", begin="new", reset="clear", abort="stop", cancel="stop", halt="stop", hold="pause", models="model", thinking="effort", resume_session="sessions", settings="config", restart="update", reload="update", upgrade="update", keys="help", hotkeys="help",
  exit="quit", install="kits", uninstall="kits", publish="kits", store="kits", plugins="kits", mcp="kits", task="tasks", wishes="tasks", cost="usage", spending="usage", agents="sessions", unsay="undo", autocompact="config", first_account="usage", diff="changes", members="invite", tailnet="fleet", remote="fleet", claude_login="login", codex_login="login", openrouter_login="login", add_provider="login", claude_accounts="usage", accounts="usage", search="find", tokens="context")
@still
def all_commands():
  own = {}
  for (sort, name), those in doors.items():
    if sort != "command": continue
    f = those[-1][1]
    own[name] = {"name": name, "kit": those[-1][0], "about": (f.__doc__ or "").strip().split("\n")[0].rstrip("."), "words": [{"name": p.name.strip("_"), "type": p.annotation if isinstance(p.annotation, str) else "", "must": p.default is p.empty} for p in inspect.signature(f).parameters.values()]}
  return [c for c in [*own.values(), *(c for c in commands() if c["name"] not in own)] if show("usable", c["name"]) is not None]
def command_of(name): return next((c for c in all_commands() if c["name"] == name), None)
def values(w, low):
  """What a word of a command can be, each as [what he writes, what it is]."""
  if w.get("choices"): return [[str(each), ""] for each in w["choices"]]
  match kind := w.get("type", "").strip("'\""):
    case "run" | "held":
      those = held_now() if kind == "held" else [a.name for a in reversed(running()) if shown(a) or a.kind == "reply"]
      return [[name, thing_of(a, 60) if (a := view.talk.acts.get(name)) and shown(a) else "a program"] for name in those if name]
    case "session": return [[s["name"], s.get("first", "")] for s in stands.values() if not is_here(s)]
    case "path" | "folder": return as_files(given("paths", word=as_path(low), folders=kind == "folder") or [])
    case "model": return [[m["name"], ", ".join(facts_of(m, alone=True))] for m in models()]
    case "effort": return [[each, THINKS.get(each, "")] for each in efforts()]
    case "copied": return [w for w in (["answer", "The last answer"], ["all", "The whole conversation as Markdown"]) if w[0].startswith(low)]  # any other words go too
    case "image": return as_files({path: 0 for end in (".png", ".jpg", "") for path in given("paths", word=as_path(low) + end, folders=False) or [] if path[-1:] == "/" and "/" in as_path(low) or IMAGE.search(path)})  # it gives the best hundred, which can hold no image
    case "since": return [["2h", "the last two hours"], ["1d", "the last day"], ["7d", "the last week"]]
    case "title": return [[short(said, 40), "its first words"]] if (said := in_view().get("first")) else []
    case "setting": return [[k["key"], k["title"]] for k in settings_()]
    case "kit": return [[k["name"], k["about"]] for k in me.kits.values()]
  return [pair for kit_, f, _ in doors.get(("completes", kind), []) for pair in guarded(kit_, kind, f, low) or []]
def efforts(): return ["default", *those] if (those := known_now().get("efforts")) else []

def addressed():
  """The sessions with whose names his draft begins, as "@judge stop that", and where the rest of it does. A thing that he picked names itself."""
  those, at = {}, 0
  while first := named_first(draft.text[at:]): end, id = first; those[id] = whole(slice(at, at + end)); at += end
  return {"name": " and ".join(name_of(id) if id in stands else said for id, said in those.items()), "says": {id: name + "".join(each for each in those.values() if each != name) + whole(slice(at, None)) for id, name in those.items()}} if those else None, at
def named_first(said):
  if (t := thing_at(said[:1] or " ")) and t[0] == "session": return re.match(r".[\s,:;]*", said).end(), t[2]
  if is_name(said) and re.split(r"[\s,:;]", said)[0] not in [p["name"] for p in me.people]:
    ends_ = r" +(?=[^\s#]|$)" if draft.python else r"[\s,:;]+"  # alone in its row it is a decorator
    return max(((m.end(), s["id"]) for s in sessions_named() if said.startswith(s["name"], 1) and (m := re.match(rf"@{re.escape(s['name'])}(?:@{re.escape(stands_in(s))})?(?:{ends_}|$)", said))), key=lambda one: one[0], default=None)
def callable_():
  """Each session behind @, as [name, what it is, id], with its worktree or project where two have one name."""
  those = sessions_named()
  names_ = collections.Counter(s["name"] for s in those)
  return [[s["name"], f"session of {stands_in(s)}" if names_[s["name"]] > 1 else "session", s["id"]] for s in those if not is_here(s)]
def rows_(): return max(3, min(8, sight.below - 4 if is_first() else me.height // 2 - 4))  # of the list at the input: eight keep the talk in sight, and below it a row stays free over the keys
def word():
  """What he writes now that can be completed: a sign or a word of a command, its letters and their begin."""
  said = draft.text[:draft.caret]
  if draft.python: return (m := re.match(r"@(\S*)$", said)) and ("@", m[1], 1)
  if m := re.search(r"(?:^|(?<=\s))([@$])(\S*)$", said): return m[1], m[2], m.start(2)
  if m := re.match(r"/(\S*)$", said): return "/", m[1], 1
  if (m := re.match(r"/([\w-]+) +(.*)$", said)) and (c := command_of(m[1])) and c["words"]:
    parts = m[2].split(" ", len(c["words"]) - 1)  # the last one takes all that is left
    return c["words"][len(parts) - 1], parts[-1], len(said) - len(parts[-1])
KEYS_ = {"effort": "f3", "stop": "esc esc", "quit": "ctrl+d", "history": "ctrl+r"}  # keys that do so by another way than the command
def key_for(name):
  if name in KEYS_: return keyed(KEYS_[name])
  f = doors.get(("command", name), [(0, 0)])[-1][1]
  return next((keyed(k) for (sort, k), those in doors.items() if sort == "key" and f and those[-1][1] is f), "")
FIRST = "model effort cd find copy stop config members allow help quit".split()  # wanted most behind a bare /
used = state("deeds", used=[])  # the commands that he gave last, the newest first
named_so = types.SimpleNamespace(of="", got=[], rows=0, wide=0, word=None, seen=[], since=0, open=False)  # the last answer behind @, how high and wide its list was when, and what he sees for which word since when
def as_path(low): return low + "/" * (low == "~" or basename(low) == "..")  # a folder by itself, whose content he wants to see
def as_files(paths): return [[path, "folder" if path[-1:] == "/" else "file"] for path in paths]
def files_for(low):
  """What is named like the word behind @: until its answer, what still fits of the one before."""
  if (got := given("paths", word=as_path(low), folders=False)) is None: return [path for path in named_so.got if not low or places_of(low, path)] if named_so.of == view.id else []
  named_so.of, named_so.got = view.id, got
  return got
def found(whole_=False):
  """What this word can become, as [name, what it is], the best first. whole_: whether it is one."""
  if hand.shut or not (at := word()): return []
  sign, low, _ = at
  low, of_rows = low.lower(), False
  if sign == "/":
    show("skills")  # so they are here when he sends one
    those = [[c["name"], c["about"]] for c in sorted(all_commands(), key=lambda c: (99 if low else nth([*used.used[:3], *FIRST], c["name"], 99), c.get("kit", "furb") != "furb", c["name"]))]
  elif sign == "@" and re.match(r"/new\s", draft.text): those = [[name, "your other machine"] for name, *_ in show("machines")]  # of this machine, also with a session of another one in view
  elif sign == "@":
    those, paths = callable_(), [] if draft.python else as_files(files_for(at[1]))
    if not low and not draft.python: paths = [[inside(path), "file"] for path in [*wrote_here()][:3]] + sorted(paths, key=lambda one: (one[1] != "folder", one[0].lower()))
    few = len(those) if low or hand.whom else 0  # of a bare @ the files are seen first, but when he asked for whom
    those = [*those[:few], *paths, *those[few:]]
  elif sign == "$": those = show("skills") or []
  else: those, of_rows = values(sign, at[1]), sign.get("type") in ("run", "held", "setting")
  if whole_: return sign != "@" and as_path(low) != low or any(w[0].lower() == low and w[1][:11] != "session of " for w in those)  # of a name that two have he says which
  got = [w for w in {(w[0], w[1]): w for w in those}.values() if low in (w[0] + w[1] * of_rows).lower()]
  file_, at_ = lambda w: basename(w[0].lower().rstrip("/")), {}
  got.sort(key=lambda w: (not file_(w).startswith(low), not w[0].lower().startswith(low), not re.search(rf"(?i)\b{re.escape(low)}", w[0])))
  if sign == "@" and low:  # of all with one name the one nearest to the root is the first
    for w in got: at_.setdefault(file_(w), len(at_))
    got.sort(key=lambda w: (at_[file_(w)], w[0].count("/")))
  if sign == "/" and low: n = len(got) * (low not in OLDER); got[n:n] = [[now_, f"/{was} is this one here"] for was, now_ in OLDER.items() if was.startswith(low) and command_of(now_) and now_ not in [low, *(g[0] for g in got)]][:2]
  if sign == "/" and not got and len(low) > 1 and not unsure() and not not_here(low): got = [w for w in those if apart(low, w[0].lower())] or [w for name in difflib.get_close_matches(low, [w[0] for w in those], 2) for w in those if w[0] == name]
  if named_so.word != (view.id, sign, at[1]) or named_so.open or me.now - named_so.since < 0.3 or hand.pick < 0 and named_so.seen and is_guess(*named_so.seen[0]): return got  # enter takes no guess, so what comes late and begins with his letters goes before it
  names_ = {tuple(w[:2]) for w in named_so.seen}
  return [*(w for w in named_so.seen if sign != "/" or command_of(w[0])), *(w for w in got if tuple(w[:2]) not in names_)]  # what he sees stays under his finger when a list is read anew, but for a command that is gone
def slashed(said):
  """The name with which a line begins behind a slash, where no command has that very name, or nothing."""
  return m[1] if (m := re.match(r"/([\w:.-]+)(?!\S)", said)) and not draft.python and not command_of(m[1]) else ""
def apart(low, name):
  rest_ = iter(name)
  return all(each in rest_ for each in low)
def taking(name, about): return f"take {name}" + f" {about}" * bool(SORTS.get(about.partition(" ")[0]))  # both can have one name
def takes(to=None):
  got, at = found(), word()
  if not got: return
  if not to and hand.pick < 0 and is_guess(*got[0]): hand.pick = 0; return  # a tab lights it first
  name, sort, *id_ = next((w for said in ("{0} {1}", "{0}") for w in got if said.format(*w) == to), got[max(lit_name(), 0) % len(got)])
  draft.caret = next((n for n in range(draft.caret, len(draft.text)) if draft.text[n].isspace() or thing_at(draft.text[n])), len(draft.text))  # all of the name around the caret goes
  gap = " " * (not draft.text[draft.caret:draft.caret + 1].isspace() and name[-1:] not in "/:")
  thing = puts_in("session", f"{name} of {stands_in(stands[id_[0]]).replace(' ', chr(160))}", id_[0]) if id_ and (" " in name or sessions_named(name)[0]["id"] != id_[0]) else puts_in("picture" if IMAGE.search(name) else "file", f"{homed(rooted())}/{name}" if stands_off() and name[0] not in "/~" else name) if at[0] == "@" and sort == "file" else ""
  change(at[2] - bool(thing), draft.caret, (thing or name) + gap)  # a thing takes the place of its @ too
press("take", tip="click to use this one")(takes)
@wheel("take")
def _(rows): hand.pick = max(0, min(max(lit_name(), 0) + rows, len(found()) - 1))
def is_guess(name, about, *_):
  """Whether no word of this name begins with his letters. Enter alone never takes it."""
  sign, low, _ = word()
  return sign == "/" and about[:1] != "/" and not re.search(rf"(?:^|[\W_]){re.escape(low.lower())}", name.lower())
def takes_it():
  """Whether enter takes the lit name of the list, and does not send what he wrote."""
  return bool(got := found()) and (hand.pick >= 0 or not found(True) and not is_guess(*got[0]) and (bool(word()[1]) or word()[0] in ("/", "@", "$") or bool(word()[0].get("must"))))
def lit_name(): return hand.pick if hand.pick >= 0 else takes_it() - 1  # what enter takes, or -1: a command that needs no word runs bare
def seeking(): return (name := slashed(draft.text)) and ("/", name, 0) or word()
def unsure(most=1.5):
  """Whether the session still looks for the file, the skill or the level that he writes."""
  if not (at := seeking()) or at[0] not in ("@", "/", "$"): return bool(at) and at[1][-1:] not in ("", " ") and at[0].get("type") == "effort" and given("models", 60) is None
  those = [seen.get(json.dumps(["paths", view.id, {"word": as_path(at[1]), "folders": False}]))] if at[0] == "@" else [had for asked_, had in seen.items() if asked_[:7] == '["look"' and '"name": "skills"' in asked_ and not had["why"]]
  return any(had and had["got"] is None and me.now - had["at"] < most for had in those)
def nobody():
  """The name behind a sign that he writes now and that nobody has, or nothing."""
  sign, low, _ = word() or ("", "", 0)
  return f"{sign}{low}" if isinstance(sign, str) and not draft.python and re.fullmatch(r"[\w:-]+" if sign == "/" else r"[a-z][\w:-]{2,}" if sign == "$" else r"[\w.~/-]+", low) and not hand.shut and not found(True) and not unsure(1e9) else ""
press("replaces", tip="click to write it")(lambda line: change(0, draft.caret, line))
def not_here(name):
  """Where a command that is not here comes from, as [words, the line that gets it]: a kit that is off, or @draws("brings")."""
  if why := is_off(name): return [(why, "warn")]
  return [(from_[0], "warn"), (from_[1], "accent", f"replaces {from_[1]}")] if (from_ := show("brings", name)) else []
def fits_none():
  """Why nothing fits what he writes, as pieces, with what he can do."""
  at, name = word(), nobody()
  if at and not isinstance(at[0], str): return [(NO_LEVELS, "warn")] if at[0].get("type") == "effort" and known_now() and not efforts() else [(command_of(draft.text[1:].split()[0])["about"], "dim")] * (not (at[1] or notices or unsure(1e9)))  # a refusal stands in the same row
  return name[:1] == "/" and not_here(name[1:]) or [(f"No match for {name}", "warn")] * bool(name)
NO_LEVELS = "This model has no levels to choose from"
HOW = {"rests": "idle", "opens": "working", "works": "working", "asks": "asks you", "waits": "waiting", "paused": "paused", "halted": "can't go on", "ended": "ended"}
@on("given", "held")
def _(name, said=None):
  """An enter or tab before the names counts once they come, with each key behind it. After ten seconds, an esc or a press it says so."""
  if me.late is None: return
  (since_, *keys_), v = me.late, holder()
  v.seen = None
  if (waits_ := v.seeks()) and me.now - since_ < 10 and name not in ("esc", "ctrl+c", "click"):
    if said is not None: me.late.append((name, said))
    return True
  me.late = None
  for key_ in keys_: his(strikes, *(("type", " ") if waits_ and key_[0] in ("enter", "tab") else key_))
  if waits_: notice(f"furb is still looking for {waits_}, so {keyed(keys_[0][0])} did nothing" + ": press it again to send this as it is" * (keys_[0][0] == "enter"), "warn", of="order")

SORTS = {"file": "file", "folder": "folder", "session": "agent"}
@draws("list")
def listed(below):
  """The names that fit, over the input, and below them what the chosen row cuts."""
  got, fit, (sign, low, _) = found(), rows_(), word() or ("", "", 0)
  at_, air_ = got and (view.id, sign, low), {"pad": 1, "under": not is_first() or sight.below > fit + 2}  # a low window ends with its last row
  if named_so.word != at_ or named_so.open: vars(named_so).update(word=at_, seen=[], since=me.now, wide=named_so.wide * bool(low))
  if (seeks_ := at_ and at_[1:] == ("@", "") and unsure(1e9)): again(0.3)
  named_so.open = seeks_ and hand.pick < 0  # files that come late still go before all others
  if not got: return plate(column(text(*why_, lead="  "), *[""] * (named_so.rows - 1) * (unsure() and not is_first())), "fill", **air_) if (why_ := looks_for(low) if low and unsure(1e9) else fits_none()) else None
  lit_, room_ = lit_name(), within() - 4
  at = max(lit_, 0) % len(got)
  sign = sign if sign in ("/", "$") else ""
  sort = lambda about: SORTS.get(about.partition(" ")[0], "")
  near_ = [text((f"No match for {sign}{low}. ", "warn"), ("↓ picks the closest one", "dim"), lead="  ", cut=True)] * is_guess(*got[0])
  late_ = [text(*looks_for("files"), lead="  ")] * bool(seeks_ and not unsure(0.3))
  all_rows = fit + 1; fit -= len(near_ + late_)  # each takes the place of a name, so no other one moves
  lo = max(0, min(at - min(3, fit - 1), len(got) - fit))
  long_ = sorted(measured(w[0]) for w in got)  # the few longest of many names are cut, to give the others room
  wide = named_so.wide = min(max(named_so.wide, long_[-1 if len(got) <= 8 or long_[-1] <= 24 else len(got) * 3 // 4] + 4), me.width // 2)
  says = lambda about: phrase(about) if sign == "/" or about[:4] == "Use " else about.replace("**", "")
  def drawn_(n, name, about, *id_):
    on_ = n == at and (lit_ >= 0 or name == low)
    o = {"fill": "mark" if on_ else "", "on": taking(name, about)}
    if kind := sort(about):
      told_ = f"{about}, {HOW.get(does(stands[id_[0]]) if id_[0] in stands else '', 'idle')}" if kind == "agent" and id_ else ""
      return row(text("  ", icon(kind), w=4), text(*named(tailed(name, room_ - 4 - measured(told_)), kind, low, on_, sign=False), grow=True, cut=True), text((told_, "dim"), w=measured(told_)), text(" "), **o)
    look_, key_ = "rose " * (sign == "$") + "bold" * on_, (key_for(name) or command_of(name).get("kit", "furb") * bool(low)) if sign == "/" else ""
    return row(text(" ", w=2), text((sign, look_), *lettered(tailed(name, wide - 2 - len(sign)), low, look_, look_), w=wide - 2, cut=True), text(" ", w=2), text((says(about), "dim"), grow=True, cut=True, right=(f"  {key_}" * bool(key_), "faint")), text(" "), **o)
  cut_ = lambda w: not sort(w[1]) and measured(says(w[1])) > room_ - wide
  all_, seen_ = says(got[at][1]), got[lo:lo + fit]
  long_so = me.now - named_so.since > 0.3
  held_ = 0 if is_first() else named_so.rows if long_so or low and unsure() else all_rows * unsure()  # over the input late names move no row, and once he can aim nothing does. Below it none moves
  said_ = len(near_ + late_ + seen_) + (len(got) > fit)
  rows_now = max(held_, said_)
  named_so.rows, named_so.seen = rows_now, got[:lo + fit]
  under = ["", text((short(all_, 2 * room_ - 16) * cut_(got[at]), ""), lead="  "), *[""] * (measured(all_) <= room_ - 2 or not cut_(got[at]))] if 2 * sum(map(cut_, got)) >= len(got) and any(map(cut_, seen_)) and (sight.below > all_rows + 4 or not is_first()) else []
  more_ = len(got) - lo - fit
  return plate(column(*near_, *[drawn_(n, *w) for n, w in enumerate(seen_, lo)], *[text(icon("more" if more_ > 0 else "less"), (f"{more_ if more_ > 0 else lo} more" + "  type to find one" * (not low), "faint"), lead="  ")] * (len(got) > fit), *late_, *[""] * (rows_now - said_), *under), "fill", **air_, on="tell take")


draws("questions")(lambda below, those: those)  # a kit can leave some out, or put another one first
draws("on card")(lambda below: questions())
def ticks(q, n):
  stands_at(q)
  choice.at, choice.marks, choice.by = n, sorted({*those_marked(q)} ^ {n}), draft.text
def ready(q): return not his_own(q) and bool(those_marked(q) if is_many(q) else stands_at(q) >= 0)  # whether enter has an answer to give
def chosen(q):
  """Enter: the answer on which he stands or that his draft names, or all that he marked, with his words."""
  those, many, said = picks(q), is_many(q), draft.text if named_by(q) else ""
  if not ready(q): return notice("write your answer first" if his_own(q) else "select an answer first, with Space or a click" if many else "choose an answer first", "warn", of="chooses")
  value, along = [those[n]["value"] for n in those_marked(q)] if many else those[stands_at(q)]["value"], goes_along(q) and whole().strip()
  if said or along: empties(along or "")
  answers(q, value, said)
  if along: send("say", q.talk.id, text=along, about=f"{short(unmarked(q.text), 60)} {told(value)}")
def asked_here(): return next(filter(has_keys, on_card()[:1]), None)
def lit(q): return stands_at(q) if gives(q) == "answer" else -1
@draws("aims")
def aims(below=None, q=None):
  """What enter does with his draft, and who else gets it."""
  said, q = draft.text, q or asked_here()
  to, at = addressed()
  if to and [*to["says"]] != [view.id]: return "goes" if at == len(draft.text) else "run" if draft.python else "says", to
  if draft.python or an_order(said): return "run" if draft.python else "order", None
  if is_removed(): return "begins", {"name": "a new session"}
  if not q or not has_keys(q): return "message", None
  if his_own(q): return "words", None
  if not said.strip() or (choice.of, choice.by) == (q.key, said) or he_lit(q): return "answer", None
  return "message" if hasty(q) or came[q.key][1] else "answer" if named_by(q) else "words" if takes_words(q) else "message", None
def turns_to(key_):
  """A question that waited takes his keys. His draft steps aside for it, and stands again once no question has them."""
  if not (q := asked_by(key_)) or not held(q): return takes_keys(key_)
  if show("speaks"): choice.next = key_; return notice("it opens once what you say stands in the input", "dim")
  goes_ = not draft.aside
  choice.up, came[key_], choice.back = key_, [0, not goes_], goes_ * (1 + draft.python)
  if goes_: choice.asked = draft.asked; swaps("aside"); draft.python = False
def stands_again():
  """His draft stands, and what is still open waits for it."""
  for q in on_card(): came[q.key] = [0, True]
  draft.python, choice.back, choice.up = choice.back == 2, 0, ""
  if draft.aside: swaps("aside")
  draft.asked, choice.asked = choice.asked, ""
def aimed():
  """The question on the card, what enter does and for whom. It is noted whether his enter is for that question."""
  if choice.next and not show("speaks"): key_, choice.next = choice.next, ""; turns_to(key_); again(0)
  if choice.back and not asked_here() and not (draft.text and draft.aside) and not on_way("answer"):  # one refused needs an empty input
    stands_again(); again(0)
    hand.ran = draft.text, me.now  # a second enter was for the answer
  q, (does_, to) = asked_here(), aims()
  if q and draft.text and draft.asked in ("", q.key): draft.asked = q.key * (does_ in ("words", "answer"))
  return q, does_, to
def faster():
  """The question that somebody else answered while he looked at it, until he goes on."""
  for key_ in {*came} - {q.key for q in on_card()}:
    if not key_.startswith(f"{view.id} "): del came[key_]; continue
    a = view.talk.acts.get(key_.partition(" ")[2])
    if a and a.end is not None and is_name(a.who) and a.who != me.who: return a
    if a and a.end is not None: del came[key_]
def goes_on(_=""):
  if a := faster(): del came[f"{view.id} {a.name}"]
  return a
press("goeson", tip="click to go on", acts=True)(goes_on)
press("speaks", acts=True)(lambda said: send("say", text=said))
def meant(q, said):
  """What his words are for this question, in a list, or none. What cannot be a value raises why."""
  kind, those = q.form.get("kind", "text"), picks(q)
  if kind == "text": return [said]
  got = those and not his_own(q) and [those[n]["value"] for n in ways_named(q, said)] or [said] * bool(q.form.get("free"))
  if kind == "many": return [got] if got else []
  if those: return got
  if kind == "number":
    if not re.fullmatch(r"[-+]?\d+(\.\d+)?", said.strip()): raise ValueError("it asks for a number")
    return [float(said) if "." in said else int(said)]
  for read_ in json.loads, ast.literal_eval:
    try: return [json.loads(json.dumps(read_(said)))]
    except (ValueError, SyntaxError, TypeError): pass
  raise ValueError(f"enter {q.form.get('type', 'a value')} as Python")
def answers(q, value, said=""):
  """One that the session refuses comes back into the input, with the reason."""
  def comes(got, why):
    if why: untaken(why); draft.text or fills(said)
    if why and whole() == said: draft.asked = q.key
  is_past("taken")
  choice.of, draft.asked = "", draft.asked * (draft.asked != q.key)
  if q.takes: return q.takes(value)
  send("answer", q.talk.id, comes, name=q.name, value=value)
  to_end() if q.talk.id == view.id else notice(f"answered {q.talk.name}")
def refuses(q): q.takes(None) if q.takes else send("answer", q.talk.id, name=q.name, refused="he gave no answer")

class Question(View):
  """What waits for him, the session in view first. It never has the keys."""
  def stands(self): return bool(on_card() or faster())
  def draw(self):
    if q := next(iter(on_card()), None): hasty(q)  # its time begins with its first frame
    return column(show("answered", faster()) if faster() else None, column(show("asks in a row", q), "") if q and held(q) else show("question", q, len(on_card())) if q else None)
@draws("answered")
def _(below, a):
  """What somebody else answered before him. His own words are a message then."""
  what = (" gave no answer", "dim") if a.error else (f" answered {told(a.value)}", "")
  return column(plate(text((a.who[1:], "bold"), what, (f"   {a.question()}", "dim"), lead="  ", right=[("  go on", "faint")], cut=True), "quiet", edge="bar", style="dim", on="goeson"), "")
@draws("asks in a row")
def in_a_row(below, q):  # while a view has the page, or he writes
  each_second()
  stops_, more_ = q.form.get("stops"), len(on_card()) - 1
  who = [(stops_, "bold"), "  "] if stops_ else [(name_of(q.talk.id), "bold warn"), (" asks you  ", "dim")]
  return plate(text(*who, short(unmarked(q.text), me.width), lead=icon("stuck" if stops_ else "asks"), right=[(f"  {more_} more" * (more_ > 0), "faint"), ("  click to answer   ", "faint"), waited(q)], cut=True), "fill", soft=False, edge="bar", style="bad" if stops_ else "warn", on=f"tocard {q.key}")
def waited(q):
  """Since when a question waits, or which answer is taken when, once nobody gives one."""
  if q.takes: return q.holds, "faint" if q.form.get("stops") else "dim"
  until = q.form.get("until") or 0
  if until <= me.now: return f"waits {seconds(int(me.now - q.at))}" if me.now - q.at >= 1 else "", "dim"
  best = short(str(next((o.get("label") for o in picks(q)), "the best answer")), 24)
  return f"{best} is chosen {at_or_in(until)}", "warn"
@press("tocard", tip="click to answer it here")
def _(key_):
  keys.on = ""
  turns_to(key_)
draws("tabs")(lambda below, q, n: text((f"{many(n - 1, 'more question')} wait{'s' * (n == 2)}", "faint")) if n > 1 else None)
@draws("question")
def question(below, q, n):
  each_second()
  here_, far_, those = has_keys(q), q.talk.id != view.id, picks(q)
  name, kit_, stops_ = name_of(q.talk.id), q.form.get("kit"), q.form.get("stops")
  who = [(stops_, "bold")] if stops_ else [("The kit ", "dim"), (title_of(kit_), "bold warn", f"orders /config {kit_}"), (" asks in ", "dim"), (name, "bold")] if kit_ else [(name, "bold warn"), (" asked" if q.takes else " asks", "dim")]
  head = text(*who, right=[("  click to go there   " * far_, "faint"), waited(q)], lead=icon("stuck") if stops_ else None, cut=True, on=f"goes {q.talk.id}" if far_ else "")
  if here_ and ready(q): is_past("chooses")
  whole_ = column("" if here_ else None, head, show("tabs", q, n), show("asked", q), *["", show("choices", q)] * bool(those))
  return plate(whole_, "fill", soft=False, edge="bar", style="bad" if stops_ else "warn", on="tell card") if here_ else column(plate(whole_, "fill", edge="bar", style="warn", on="tell card" if those else f"tocard {q.key}"), "")  # the input goes on with an empty row of its own
@draws("asked")
def asked(below, q):
  if q.form.get("stops"): return column(*[text(*reasons(row_), lead="  ") for row_ in q.text.split("\n")])
  first, _, rest_ = q.text.partition("\n")
  return markdown(f"**{first.strip()}**\n{rest_}" if re.match(r"\w", first) and "*" not in first and "`" not in first else q.text)
@draws("choices")
def choices(below, q):
  at, several, those = lit(q), is_many(q), picks(q)
  names = [*map(labelled, those)]
  wide = max(map(measured, names), default=0) + 5 + 4 * several + 3
  def way(n, o):
    said = str(o.get("said") or "")
    under = said and wide > me.width // 2 and ("  " if me.height < 30 else "\n") + said  # a low window has no row for it
    head = text((names[n], "bold"), (under or "", "dim"), lead=[numbered(n, n == at), *[icon("ticked" if n in those_marked(q) else "unticked")] * several], **{"w": wide} if said and not under else {})
    return row(head, text((said, "dim")) if said and not under else None, fill="mark" if n == at else "fill", on=f"answer {q.key} {n + 1}")
  final = no_way_back(q)
  return column(final, "" if final else None, *[way(n, o) for n, o in enumerate(those)], own_words(q, len(those)))
def submits(q):
  """The press that gives the answer, where he marks several or looks before he gives one."""
  if not is_many(q) and not weighed(q): return []
  if ready(q) or gives(q) == "words" and draft.text.strip(): return [("  Submit  ", "bold mark", "submits")]
  return [("  Submit  ", "faint tab", "submits"), (f"  {'write your' if his_own(q) else 'choose an'} answer first", "faint")]
def weighed(q): return not q.form.get("stops") and any(o.get("shows") or o.get("said") for o in picks(q))
def asked_by(key_): return next((q for q in on_card() if q.key == key_), None)
@press("ownwords", tip="click to answer with what you write", acts=True)
def by_words(key_):
  if not (q := asked_by(key_)) or hasty(q): return
  takes_keys(key_); stands_at(q); came[key_][1], choice.at, choice.by = False, -2, None
def just_came(): notice("this question has just appeared: press again", "dim")
@press("submits", tip="click to answer so", acts=True)
def _(rest_):
  """What he marked in an app, as `submits ID ask1 2,3`, whatever came between."""
  key_, _, those = rest_.rpartition(" ")
  if not key_: return sends()
  if not (q := asked_by(key_)): return
  if hasty(q) and not he_lit(q): return just_came()  # a second tap was for the question before
  stands_at(q); choice.marks = [int(k) - 1 for k in those.split(",")]
  choice.at, choice.by = choice.marks[0], draft.text; chosen(q)
@press("answer", tip="click to answer so", acts=True)
def _(rest_):
  """A press on a choice answers, marks where several count, and first lights one that has more to read."""
  key_, _, k = rest_.rpartition(" ")
  if not (q := asked_by(key_)): return
  n = int(k) - 1; marks = is_many(q) or weighed(q) and lit(q) != n
  if hasty(q) and not marks: return just_came()  # a mark gives nothing yet, and an app shows it at once
  takes_keys(q.key)
  if is_many(q): ticks(q, n)
  elif marks: stands_at(q); choice.at, choice.by = n, draft.text
  else: answers(q, picks(q)[n]["value"])


def sends(took=False):
  """Enter does what aims() says. One right behind one that ran a choice of the list was meant for that."""
  (left_, at), hand.ran = hand.ran or ("", 0.0), None
  if draft.text == left_ and me.now < at + 1.5: return
  if those := begins_with(): fills(those[0])
  got, at, q, said = found(), word(), asked_here(), whole().strip()
  skill_ = hand.pick < 0 and not (at and at[0] != "/" and takes_it()) and slashed(said)  # what the list lights goes first
  is_one = skill_ and any(w[0] == skill_ for w in show("skills") or [])
  if (not got and at and at[1] or skill_) and unsure(1e9): return waits_for("enter")
  if is_one:  # one sign of his draft changes, and he sees it before it goes
    edits_to(draft.text.replace("/", "$", 1), draft.caret); hand.shut = True
    return notice(f"{letters(not_here(skill_))}. {keyed('enter')} sends it", "warn", of="order")
  if not took and takes_it():
    guess = is_guess(*got[max(hand.pick, 0) % len(got)])
    takes()
    w, low, _ = word() or ("", "", 0)
    if not guess and not (isinstance(w, dict) and w["must"]) if at[0] == "/" else isinstance(at[0], dict) and (low[-1:] == " " or w["type"].strip("'\"") == "folder"): sends(True); hand.ran = draft.text, me.now
    return
  does_, to = aims()
  if draft.python and does_ != "goes": return runs_it(to)
  if q and (hasty(q) or does_ not in ("answer", "words")): q = None  # what he had begun before it came is a message
  goes_on()
  if not said: return chosen(q) if q and picks(q) else None
  if draft.text[:draft.caret].endswith("\\"): return change(draft.caret - 1, draft.caret, "\n")
  if does_ == "goes": fills(""); return goes_to([*to["says"]][0])
  if does_ == "says": empties(said); [send("say", id, text=words_, apart=True) for id, words_ in to["says"].items()]; return notice(f"sent to {to['name']}" + f", and not to {view.talk.name or 'this session'}" * (view.id not in to["says"]))
  if does_ == "begins" and draft.asked == "removed": empties(); return begins(then=lambda got, why: got and send("say", got["id"], text=said))
  if does_ != "order" and (does_ == "begins" or draft.asked and draft.asked not in [each.key for each in on_card()[:1]]):  # it was answered
    draft.asked, why, then_ = ("removed", f"{view.talk.name} was removed", "sends this to a new session") if does_ == "begins" else ("", "The question you wrote this for is over", "answers the current one" if q else f"sends it to {view.talk.name}")
    return notice(f"{why}. {keyed('enter')} again {then_}", "warn")
  if emit("says", said): to_end(); return empties(said)  # a kit had a use for it, as one message for several questions
  slash = an_order(said)
  if slash and (why := why_not(said)):  # and his words stay
    if said == slash[0] and command_of(slash[1]): fills(f"{said} "); hand.shut = ""
    return None if nobody() or found() and not found(True) else notice(why, "warn", of="order")
  if q and does_ == "answer": return chosen(q)
  if q:
    try: value = meant(q, said)
    except ValueError as why: return untaken(why)
    if value: empties(said); return answers(q, value[0], said)
  empties(said)
  shuts_away()
  news.line = ""
  shuts_rows()
  shows_older(0)
  to_end()  # what he sent stands at the end, with its answer
  hands_on(False, said)
draws("lacks")(lambda _, line: why_not(line))
def why_not(line):
  """Why a line that begins with a slash cannot run as it stands, or nothing."""
  name, _, rest = line[1:].partition(" ")
  if not (c := command_of(name)):
    if why := letters(not_here(name)): return why
    near_ = OLDER[name] if command_of(OLDER.get(name)) else "".join(difflib.get_close_matches(name, [c["name"] for c in all_commands()], 1))
    return (f"no command is named /{name}" + f". Did you mean /{near_}?" * bool(near_)) if commands() else ""  # the session told none yet
  if needs := as_call(c, rest)[1]: return f"/{c['name']} needs {' and '.join(needs)}: {c['about']}"
  if name == "stop" and not at_work() and not running(): return "nothing is running here"
  for w, said_ in zip(c["words"], rest.split()):
    does_ = {"run": "runs", "held": "is paused"}.get(w.get("type"))
    names_ = dict(values(w, "")) if w.get("choices") or w.get("type") in ("effort", "run", "held") else []
    if does_ and not names_: return f"nothing {does_} here"
    if w.get("type") == "effort" and known_now() and not names_: return NO_LEVELS
    if names_ and said_ not in (*names_, "yes", "no", "on", "off") and "=" not in said_: return (f"nothing that {does_} is called {said_}" if does_ else f"{said_} is no {w['name']}") + f": {', '.join(' '.join(each).strip() if does_ else each[0] for each in names_.items())}"
def runs_it(to, asks=False):
  """What is not whole yet gets a new line. asks: only whether it would."""
  said, last = whole(slice(addressed()[1], None)).strip(), draft.text[:draft.caret].rpartition("\n")[2]
  try: ast.parse(said); opens_ = last[:1] == " " and last.strip()
  except SyntaxError as why: opens_ = re.search("never closed|expected an indented|unterminated triple|unexpected EOF", str(why))
  if asks or not (opens_ or said): return opens_
  if opens_: return puts_here("\n" + re.match(" *", last)[0] + "  " * (last.rstrip()[-1:] == ":"))
  empties(f"/run {whole().strip()}")
  if to: [run(said, id, lambda _, why: why and notice(f"failed in {to['name']}: {why}", "bad", 30)) for id in to["says"]]; return notice(f"runs in {to['name']}")
  to_end()
  hands_on(True, said)
@on("not taken")
def _(line_, why):
  if isinstance(said := line_.get("text"), str) and not draft.text: fills(said)

def goes_now(): return [a for a in running() if shown(a) or a.kind in PROGRAMS]
def at_work():
  """Whether esc stops something. A message is work from his enter on."""
  return bool(goes_now()) or now_of(in_view())[0] == "works"
def twice_so(key_, does, most=2):
  """Whether he presses it again within so many seconds. The foot says what the second does."""
  twice_ = hand.again[:2] == (key_, does) and hand.again[2] > me.now
  hand.again = ("", "", 0.0) if twice_ else (key_, does, me.now + most)
  return twice_
def leaves_off():
  """Esc: the nearest thing that he can take back, else the work, at the second press."""
  held_ = not me.linked and next((k for k, s in reversed(sent.items()) if s.line["do"] == "say" and not s.got), None)
  if begins_with(): laid_in.over = True
  elif found():
    hand.shut, at = True, word()
    if isinstance(at[0], str) and not at[1]: change(at[2] - 1, draft.caret)  # a sign alone was there for its list
  elif goes_on(): pass
  elif (q := asked_here()) and q.takes: refuses(q)
  elif q and choice.back: stands_again()
  elif q and q.talk.id != view.id: choice.up = draft.asked = ""
  elif draft.back: lays(draft.held)
  elif held_ and not draft.text: fills(sent.pop(held_).line["text"]); notice("not sent: your message is back in the input")
  elif shut_ := to_shut(at_work(), breadth()): shut_()
  elif a := one("Answer").shut(): state("answer").read = a.key
  elif at_work(): twice_so("esc", "stop the work", 4) and run("stop()")
  elif place.key: to_new()
  elif not draft.text and (offered := show("esc twice")) and twice_so("esc", offered[0]): offered[1]()
def lets_go():
  """ctrl+c copies the mark, takes a draft away, refuses a question, else closes the window at the second press."""
  if p := picked(): return copy(whole(slice(*p)))
  if begins_with(): laid_in.over = True; return
  if draft.text: keeps("/run " * draft.python + whole()); return fills("")
  if (q := asked_here()) and not hasty(q): return refuses(q)
  if twice_so("ctrl+c", "close."): quit()

def far_one(): return next(iter(on_card()), None) if not asked_here() and not draft.python else None  # while his keys do not answer it
def next_way(q, step):
  """The last row of the card is for his own words."""
  rows_, at = [*range(len(picks(q))), *[-2] * bool(q.form.get("free"))], stands_at(q)
  at = -2 if gives(q) == "words" else at
  n = nth(rows_, at, -1)
  choice.at, choice.by = rows_[(n + step + (n < 0 and step < 0)) % len(rows_)], draft.text
def moves(step):
  """Up and down: in the list, the choices, the rows of the draft, and at its ends what he sent."""
  if (got := found()) and not (len(got) == 1 and found(True)): hand.pick = (max(lit_name(), -(step > 0 and got[0][0] != word()[1])) + step) % len(got); return
  if not (q := asked_here()) and (q := far_one()) and not writes_now():  # the card stands over the input, whichever session asks
    takes_keys(q.key)
    if not picks(q): return
    stands_at(q); choice.at = -1
  if q and has_keys(q) and picks(q) and (gives(q) == "answer" or his_own(q) and not draft.text): return next_way(q, step)
  (_, _, at, here_), rows = laid_out(), me.rows or [0]
  n = max((k for k, start in enumerate(rows) if start <= here_), default=0)
  if draft.back or not 0 <= n + step < len(rows): return next_way(q, step) if q and picks(q) and not draft.back and gives(q) == "words" else older_line(-step)
  to = rows[n + step] + here_ - rows[n]
  end = rows[n + step + 1] - 1 if n + step + 1 < len(rows) else at[-1]
  draft.caret, draft.start = sign_at(min(to, end)), None

def sign_at(n): return max(k for k, x in enumerate(laid_out()[2]) if x <= n)
def at_place(at_):
  """The thing, skill or session at a place of the drawn draft: its begin, end, kind and what it holds."""
  if " " in str(at_): return None  # in the field of a view
  to = sign_at(int(at_))
  if t := thing_at(draft.text[to:to + 1] or " "): return to, to + 1, t[0], t[2] if t[0] == "session" else t[1]
  return next((one for one in named_in(draft.text) if to in range(*one[:2]) and one[2] != "file"), None)
def named_in(said):
  names = {each["name"] for each in stands.values()}
  return [(*m.span(), kind, m[0][1:]) for m in NAMED.finditer(said[:addressed()[1] if draft.python else 20000]) for kind in ["skill" if m[0][0] == "$" else "session" if m[0][1:] in names else "file" if re.search("[/.~]", m[0]) else ""] if kind]
def presses_on(thing):
  lo, hi, kind, what = thing
  if kind in ("paste", "skill"): change(lo, hi, what if kind == "paste" else "$")  # behind $ the list of all skills opens
  elif kind == "session": presses(f"goes {what}")
  else: do("open", what)
press("caret", tip=lambda at_: of_thing(at_))(lambda *_: None)
@on("caret")
def _(at_, how):
  if keys.on == "Menu": hand.down = None; return one("Menu").ends()
  if (those := str(at_).split(" "))[1:]:
    if how != "press": keys.on, keys.back = those[1], int(those[2]) - int(those[0])
    return
  if how == "press": return at_place(at_) and hand.down == at_ and presses_on(at_place(at_))  # the button went up where it came down
  to = sign_at(int(at_))
  if how == "drag": marks_to(to)
  elif how == "word": draft.start, draft.caret = jump(draft.text, min(to + 1, len(draft.text)), -1), jump(draft.text, to, 1)
  elif how == "line": draft.start, draft.caret = REACHES["home"](draft.text, to), REACHES["end"](draft.text, to)
  else:
    draft.caret, draft.start, keys.on, hand.down = to, None, keys.on if holder().writes else "", at_
    if (q := asked_here()) and writes_own(q) and not (draft.text or is_many(q) and he_lit(q)): by_words(q.key)
@on("marked")
def _(rows):
  """Copy what a drag went over as it was written, with no break of the window, and all rows from one edge."""
  edge_, said, joined_ = min((lead for row_, _, lead, _ in rows if row_), default=0), "", None
  for n, (row_, joins, _, start) in enumerate(rows):
    said += "\n" * (n > 0) + row_[max(edge_ - start, 0):] if joined_ is None else joined_ + row_.lstrip()
    joined_ = joins
  copy(said, lit=True)
on("pull")(lambda rows: scroll(rows))
@on("bar")
def _(row_, of):
  """Go to that share of what is here."""
  below_ = round((of - row_) / of * max(heights()[1][-1] - me.room, 0))
  to_end()
  scroll(below_)

class Input(View):
  """His draft. It has the keys whenever nothing else has them."""
  def stands(self): return True
  def seeks(self): return (seeking()[1] or "files") if unsure(1e9) else ""
  def keys(self):
    q, far_, (does_, to), those = asked_here(), far_one(), aims(), begins_with()
    stops_ = q and q.form.get("stops")
    over_ = far_ and (not draft.text or held(far_) or could_answer(far_))  # one that waits, or of another session, which tab takes up with what he wrote
    several = [("space", "mark", None), (" ", "", lambda: ticks(q, max(stands_at(q), 0)))] if q and not draft.text and is_many(q) and not his_own(q) else []
    adds = lambda to=None: change(draft.caret, draft.caret, rest()[:to])
    go = several + [("right", "", adds), *[(name, "", lambda: adds(re.match(r"\s*([^\W_]+|([^\w\s]|_)*)", rest()).end())) for name in ("alt+right", "alt+f", "ctrl+right")]] * bool(rest())
    return [("esc", ("not now" if stops_ else "keep it") if q and q.takes else "back" if q and (choice.back or q.talk.id != view.id) else "your draft" if draft.back else "close" if to_shut(at_work(), breadth()) or one("Answer").shut() else leads_to() if place.key and not at_work() else "", leaves_off),
      ("enter", those[1] if those else "new line" if does_ == "run" and runs_it(to, asks=True) else ({"run": "run", "answer": "choose" if stops_ else "answer", "words": "answer", "goes": "go"}.get(does_, "send") + f" {'in' if does_ == 'run' else 'to'} {short(to['name'] if to else view.talk.name or 'furb', 16)}" * bool(to or over_)) * bool(draft.text or q and picks(q) and ready(q)), sends), ("tab", "complete" if found() else f"answer {short(far_.talk.name or 'furb', 16)}" if over_ else "", takes if found() else (lambda: waits_for("tab")) if unsure(1e9) else (lambda: (by_words if could_answer(far_) else turns_to)(far_.key)) if over_ else None),
      *go, *[(name, "", lambda: puts_here("\n")) for name in ("shift+enter", "ctrl+j", "alt+enter")],
      ("up", "", lambda: moves(-1)), ("down", "", lambda: moves(1)), ("end", "", None if draft.text else to_new), ("home", "", None if draft.text else lambda: scroll(1 << 20)),
      ("ctrl+c", "", lets_go), ("ctrl+d", "", (lambda: change(draft.caret, beside(draft.text, draft.caret, 1))) if draft.text else quit),
      *[("super+c", "", lets_go), ("super+x", "", lambda: (lets_go(), puts_here("")))] * bool(picked()), ("super+a", "", lambda: draft.__setitem__("start", 0) or marks_to(len(draft.text))), ("super+z", "", takes_back), ("super+shift+z", "", lambda: takes_back(1)),
      ("ctrl+y", "", switch), ("ctrl+g", "", lambda: do("editor", whole())), ("ctrl+s", "save the draft" * bool(draft.text), (lambda: presses("aside")) if draft.text or draft.aside else None)]
  def type(self, name, said):
    hand.whom = False
    if name == "paste": return pastes(said)
    if name in REACHES and (those := begins_with()): fills(those[0])
    if name[:6] == "shift+" and name[6:] in REACHES: return marks_to(REACHES[name[6:]](draft.text, draft.caret))
    lo, hi, new = edits(draft.text, draft.caret, name, said)
    if name in REACHES: draft.caret, draft.start = lo, None; return
    if p := picked(): lo, hi = p
    change(lo, hi, new)
for name_ in REACHES: key(f"shift+{name_}")(lambda n=name_: one("Input").type(f"shift+{n}", ""))
on("edited")(lambda said: fills(said))

draws("model")(lambda below: [])  # what a kit says behind the name of the model
def hinted(q, to):
  name = knows("name")
  return "You can only read here" if me.may == "read" else f"Python that runs in {name or 'this session'}" if draft.python else "Type your own answer" if q and writes_own(q) else "" if q and not takes_words(q) else {"text": "Type your answer", "number": "Type a number", "yes": "Or write why not"}.get(q.form.get("kind", "text"), "" if picks(q) else f"Type {q.form.get('type', 'a value')}") if q else f"Message {name or 'furb'}{', @ for files, / for commands' * bool(me.parts)}" if not fresh() and not to else "Describe a task, or ask anything"
@draws("input")
def typed(below):
  shown_, inks_, at, here_ = laid_out()
  q, name, (does_, to) = None if stops_here() else asked_here(), knows("name") or "furb", aimed()[1:]  # he writes as ever
  first, _, more_ = rest().partition("\n")
  if held_ := draft.back and as_sent(draft.held).strip(): inks_ += [[*m.span(), "bold accent"] for m in re.finditer(re.escape(held_), shown_, re.I)]
  inks_ += [[lo, hi, f"chip-{kind.replace('session', 'agent')}"] for lo, hi, kind, _ in named_in(shown_)]
  colors = {"code": [*([len(each), look_] for each, look_ in python(shown_[:20000])), [0, ""]]} if draft.python else {}
  mark = {"from": at[draft.start]} if picked() else {}
  if those := begins_with(): shown_, here_, mark = those[0], len(those[0]), {"from": 0}
  send_, own_ = submits(q) if q and does_ in ("answer", "words") else [], {"lead": [numbered(len(picks(q)), does_ == "words")]} if q and writes_own(q) else {}
  if q and not draft.python:
    those, open_ = picks(q), does_ not in ("answer", "words")
    which = ", ".join(labelled(those[n]) for n in (those_marked(q) if is_many(q) else [stands_at(q)]) if 0 <= n < len(those)) if draft.text and does_ == "answer" else ""
    under = text(*send_, *[] if send_ and not which and q.talk.id == view.id else (("  " * bool(send_), ""), ("runs " if does_ == "order" else "goes to " if open_ else "answers ", "dim"), (to["name"] if to else draft.text.split()[0] if does_ == "order" else name if open_ else q.talk.name or "furb", "warn"), ("  the question stays open" if open_ else f"  with “{short(which, 24)}”{' and your words' if goes_along(q).strip() else '' if named_by(q) else ', your message stays here'}" if which else "", "faint")), right=quiet(me.width >= 60), cut=True)
  else: under = goes_out(name, to)
  return column(plate(column(show("with words"), edit(shown_, here_ if keys.on != "Search" and not ((v := holder()).room and v.over) and (shown_ or does_ == "words" or not own_) else 1 << 30, hint=hinted(q, to), rest=first + f" …+{more_.count(chr(10)) + 1}" * bool(more_), most=max(3, me.height // 3), inks=inks_, **colors, **mark, **own_), *["", under] if me.height >= 16 else [under] * bool(send_)), "fill", **edged("line" if not me.focused else "keyword" if draft.python else "warn" if q else "you"), on="tell card" * bool(q)))
def goes_out(name, to):
  """The row under the input: who gets what he types, with what, where he works, and what a key brings back. What matters most gets its room first. What `goes` names waits, the first one longest."""
  (model, level), goes = model_now(), show("frame")["goes"]
  if view.talk.come and unsigned() and not any(is_a("reply", a) and a.code for a in view.talk.log): model = level = ""  # its name would say that it answers
  level = level or ("default effort" if me.width >= 80 else "effort") * bool(model and efforts())
  who_ = lambda most=999: [("who", fitting(to["name"] if to else name, "bold accent" if to else "dim", "others", least=3, most=most, pre=("  to ", "dim", "others"), post=" "))] * bool(to or name_here())
  base, more_ = basename(model) or "no model" * view.talk.come, show("model")
  by_ = lambda said, post="", **how: fitting(said, "" if model else "warn", "view model", pre="  ", post=post, **how)
  thinks = {"model": [by_(base, more_, least=16, most=16), by_(base, least=4, most=16)], "effort": [level and [("  ", ""), (level, "dim", "key f3")]]}
  shown = in_room(within() - 4, ("ways", [*[(f"  {each}  ", "bold tab" if draft.python == (each == "Python") else "dim", each.lower()) for each in ("Prompt", "Python")], (f" {keyed('ctrl+y')}", "faint", "key ctrl+y"), " " * (4 if me.width >= 90 else 1)]), ("quiet", quiet(False) * (draft.python or not fresh())), *who_(12) * bool(to),
    *[*[(each, *thinks[each]) for each in sorted(thinks, key=lambda one: one in goes and len(goes) - goes.index(one))], *works_where()] * (not draft.python), *who_(),
    *[("model", by_(model or "no model yet" * view.talk.come, more_, least=999), by_(base, more_, least=6))] * (not draft.python), ("quiet", quiet() or pays()))
  return text(*[p for each in ("ways", "who", *show("frame")["bar"], "machines", "projects", "sessions", "kits") for p in shown.get(each, [])], right=shown["quiet"], cut=True)
def name_here(): return view.talk.name if view.talk.name.removesuffix("@" + in_view().get("at", "")) != "main" or len(near()) > 1 or in_view().get("at") and not fresh() else ""  # one alone in a folder needs no name, but on another machine
@press("others", tip="click to pick somebody else")
def _(_):
  if not callable_(): return notice("There's no other session yet. /new starts one", "dim")
  to, at = addressed()
  if to or not re.match(r"@(\s|$)", draft.text): change(0, at, "@" + " " * (at < len(draft.text))); draft.caret = 1
  hand.whom = True
def pays():
  name = known_now().get("by")
  return [(f"  account {name}", "faint", "orders /usage")] if name in [a["name"] for a in me.accounts] and me.width >= 70 and not breadth() and not draft.python else []
def quiet(long=True):
  """What he can bring back, at the end of the row under the input: with no room its key alone."""
  if draft.back: return [(f"{draft.back} of {len(sent_with())}", "faint")]
  if before(hand.missed): return [("  no match" if draft.text else "  nothing sent yet", "faint")]
  if rest(): return [(" ", ""), (keyed("right"), "dim", "key right"), *[(" accept", "faint", "key right")] * long]
  return [(" ", ""), *[("draft saved  ", "faint", "aside")] * long, (keyed("ctrl+s"), "dim", "aside")] if draft.aside else []

@draws("standing")
def standing(below):
  ago = lambda at, look_="faint": (f" {seconds(int(me.now - at))}" if at and me.now - at >= 1 else " ", look_)
  live = lambda word: [*shine(word), ago(at, "faint glow")]
  if view.id and is_gone(): each_second(); return [("Gone", "warn"), ago(me.since)]
  if not (s := in_view()): return []
  (how, at), why, goes_ = now_of(s), short(doing(s), max(24, me.width // 3)), goes_now()
  if how == "opens": return shine(why.capitalize())  # with the share that is done, so no time stands beside it
  if how == "ended": return [("Removed" if is_removed() else "Ended", "dim"), ago(at), ("  it takes no more messages" if is_removed() else "  a message opens it again", "faint")]
  if any(q.talk.id == view.id for q in questions()[:1]): return []  # its card says so
  if how == "rests":  # who comes back later asks since when nothing moves
    if fresh() or stops_here() or not (last := next((a for a in reversed(view.talk.acts.values()) if not a.by and a.kind in PROGRAMS and stays(a) and not is_control(a)), None)): return []
    over_, took = me.now - at, at - (s.get("began") or at)
    again(60 - over_ % 60)
    word_ = "Stopped" if last.halted or any(stopped(b) and (control_of(by) if (by := view.talk.acts.get(b.halted)) else b.halted not in (True, "furb")) for b in last.acts) else "Failed" if wrong(last) or fault_in(last) else "Done"
    if me.parts and word_ == "Stopped": return [("Go on", "", "speaks Go on")]  # its row says the rest
    return [(word_, "warn" if word_ == "Failed" else "dim"), (f" {seconds(int(over_)).split(' ')[0]} ago" if over_ >= 60 else f" {'in' if word_ == 'Done' else 'after'} {seconds(took)}" if took >= 1 else "", "faint")]
  each_second()
  if how == "asks": return [*live("Waiting"), ("  for your answer", "dim")]
  if sign_ := {"paused": "paused", "halted": "stuck"}.get(how): return [icon(sign_), (sign_.capitalize(), "warn"), ago(at)]
  if me.parts and not place.key: return []  # the talk itself says it, right above
  if how == "waits":
    if dry_in(view.talk): return [("Waiting", "warn"), ago(at)]
    runs_ = b.kind == "bash" if (b := awaited(view.talk)) else why[:6] not in ("until ", "waits ")  # its end comes before the state
    return [*live("Running" if runs_ else "Waiting"), (f"  {'for ' * (not runs_ and why[:6] != 'until ')}{why.removeprefix('waits for ')}" if why and (me.width >= 80 or not place.key) else "", "dim")]
  word_ = ("Thinking" if all(a.kind == "reply" and a.wrote is None and not a.code for a in goes_) else "Working") if goes_ else "Preparing"
  return [*live(word_), (" " * (len("Preparing") - len(word_)), "")]  # one follows the other within a moment, and no key moves

def foot_words(stands_):
  """The words at the left of the foot, in one place with a tip behind them and without. What is a button of its own has room before it."""
  return [("  ", ""), *[p for each in pieces(list(stands_)) for p in ([("  ", "")] * (len(each) > 2) + [(each[0].strip() if len(each) > 2 else each[0], *each[1:])])]]
def hints(keys_, stands_=(), room_=None):
  """The keys that do something now, as many as fit, and always the way out."""
  room_ = room_ or within()
  says_ = lambda n, least=4, most=999: (n, fitting(keys_[n][1], "dim", least=least, most=most, pre=f"{keyed(keys_[n][0])} ", post="   "))
  parted = foot_words(stands_)
  time_ = next((p[0] for p in parted if p[1][:5] == "faint" and re.fullmatch(r" (\d[\w ]*)?", p[0])), " " * 9)  # no key moves as it grows
  left = [*parted, *[(" " * max(3, (9 if me.width >= 80 else 6) - len(time_)), "")] * bool(stands_)]
  ends = [n for n, k in enumerate(keys_) if k[0] == "esc" and n == len(keys_) - 1 or k[0] == "esc esc"][::-1]
  enter_ = [n for n, k in enumerate(keys_) if k[0] == "enter"][:1] or [0] * bool(keys_)
  shown = in_room(room_, *[says_(n, 4, 4) for n in enter_], *[says_(n, 999) for n in ends], *[says_(n) for n in enter_], ("left", left, *[[*parted[:n], "   "] for n in range(len(parted), 1, -1)], parted[:1]), *[says_(n, 999) for n in range(len(keys_))])
  many_ = next((n for n in range(len(keys_)) if not shown[n]), len(keys_))  # none behind one that has no room, but what enter does, how to stop and the way out
  return row(text(*shown["left"], w=measured(shown["left"])), *[text(*shown[n], on=k[2] if k[2:] else f"key {k[0]}") for n, k in enumerate(keys_) if shown[n] and (n < many_ or n in enter_ + ends)], text(""))
@draws("hints")
def offered(below):
  """The foot while the input has the keys, as (key, what it does, press). What a kit adds goes first."""
  own, q = {name: what for name, what, _ in holder().keys() if what}, asked_here()
  if got := found(): return [*[("enter", "select" if takes_it() else own["enter"])] * (takes_it() or not is_guess(*got[0])), ("up down", "move"), *[("tab", "complete")] * (word()[0] == "/" or not takes_it()), ("esc", "close")]
  own_ = lambda *names: [(name, own[name]) for name in names if name in own]
  first = [*([] if me.may != "command" else [("ctrl+z", "go on")] if now_of(in_view())[0] == "paused" else [("esc esc", "stop")] * at_work()), *own_("esc")]
  palette_ = [("ctrl+p", "palette")]
  if q and (gives(q) == "answer" or his_own(q) and picks(q) and not draft.text): return [*own_("enter", "space"), *(keys_ := [k for k in first if k[0] != "esc esc"]), *[(f"1-{len(picks(q))}", "choose")] * (len(on_card()) == 1 < len(picks(q)) and "space" not in own and not keys_), *[("up down", "move")] * (len(picks(q)) > 1 and "space" not in own and not keys_)]  # /help has more
  line_ = "shift+enter" if me.releases else "ctrl+j", "new line"
  if draft.text: return [*own_("enter", "tab"), line_] if q else [*first, *own_("enter", "tab"), *([] if draft.python else [("@", "files")]), *palette_, line_, *own_("ctrl+s")]
  if "tab" in own and far_one() and not writes_now(): first = [("up down", own["tab"], "key up"), *first]
  if place.key or ahead()[1]: return [*first, *[("ctrl+end", leads_to())] * (not place.key or at_work()), ("pageup", "scroll up"), ("ctrl+f", "find")]
  return [*first, *own_("enter") * bool(begins_with()), *([] if draft.python else [("/", "commands"), ("@", "files")]), *palette_, *([("$", "skills"), ("ctrl+f", "find")] if at_work() and not draft.python else [])]
@draws("foot")
def foot(below):
  key_, does, until = hand.again
  if before(until): return text((f"Press {keyed(key_)} again to {does}" + (" You then choose what happens to the work." if asks_last() else " Work continues in the background." * bool(works_here())) * (key_ == "ctrl+c"), "warn"), lead="  ", cut=True)
  what, _, rest = me.rests.removeprefix("tell ").partition(" ")
  kit, tip_ = next(((kit, more_["tip"]) for kit, _, more_ in doors.get(("press", what), []) if more_.get("tip")), ("", ""))
  if callable(tip_): tip_ = guarded(kit, f"what a press on {what} does", tip_, rest)
  v = holder(); room_ = me.width - 4 if isinstance(v, Sheet) else within()  # a narrow list has sides of its own
  keys_, stands_ = (show("hints"), pieces(show("standing"))) if v.name == "Input" else ([], [])
  at_ = lambda those: any(me.rests in each[2:] for each in those)  # a tip never takes the word at which he points
  if tip_ and not at_(keys_): stays_ = [*foot_words(stands_), ("   ", "")] if stands_ and (at_work() or at_(stands_)) else foot_words([]); return text(*stays_, *tipped(tip_, room_ - 2 - measured(stays_)), cut=True)
  if v.name == "Input": return hints(keys_, stands_)
  those = [(name, what) for name, what, _ in v.keys() if what]
  moves_ = isinstance(v, Sheet) and (v.field.those if v.field else v.here()) and measured([(f"{keyed(name)}    {what}", "") for name, what in those]) < room_ - 12  # goes first
  return hints([("up down", "move")] * bool(moves_) + those, room_=room_)
for sign_ in "/@$": key(sign_)(lambda sign_=sign_: one("Input").type("type", " " * bool(draft.text[:draft.caret][-1:].strip()) + sign_))  # a press on it in the foot opens its list, which comes behind a blank alone


def words_of(row_):
  return "\n".join(f"{whole_of(s)}\n{s.more and whole_of(s, 'more')}" if isinstance(s, Said) else "\n".join([s.code, s.printed, *[w for b in s.acts for w in (*b.words[:3], b.value) if isinstance(w, str) and w not in s.code]]) for s in in_row(row_))
def misses(word): sight.none = f"nothing {word}" if sight.hit else f"no match for “{short(sight.seek, me.width // 4)}”"
def shows_hit(key_, n): sight.hit, sight.to = (key_, n), True; counts()
def counts():
  (key_, n), at_, all_ = sight.hit, 0, 0
  for row_ in page()[::-1]:
    here_ = words_of(row_).lower().count(sight.seek.lower()); all_ += here_
    if key_of(row_) == key_: at_ = all_ - here_ + min(n + 1, here_)
  sight.none = f"{at_} of {all_}" + "+" * (not (view.talk.whole or hides()))
def find(step):
  """The next place that holds what he seeks, back in time when step is 1."""
  rows, sought, (key_, n) = page(), sight.seek.lower(), sight.hit or ("", 0)
  sight.none, sight.waits = "", 0
  if not sought: sight.hit = None; return
  if key_ and 0 <= (n := min(n, me.hits - 1) + step) < me.hits: return shows_hit(key_, n)
  at = nth([*map(key_of, rows)], key_, len(rows))
  for row_ in rows[:at][::-1] if step > 0 else rows[at + 1:]:
    those, has = in_row(row_), sought in words_of(row_).lower()
    if me.linked and any(isinstance(s, Said) and s.left for s in those): sight.none, sight.waits = "searching further back", step; return
    if not has: continue
    for a in those:  # what he seeks stands open
      if isinstance(row_, list): folds[f"run {key_of(row_)}"] = True
      if isinstance(a, Said): folds[f"more {a.key}"] = folds.get(f"more {a.key}") or isinstance(row_, list) and sought in words_of(a).lower(); continue
      if sought in words_of(a).lower(): folds[f"{a.key}|"] = True
      for b in a.acts:
        if sought in f"{b.words[0] if b.words else ''}\n{b.value}".lower(): folds[f"{a.key}|{b.line}"] = True
    return shows_hit(key_of(row_), 0 if step > 0 else 1 << 30)
  if step > 0 and view.talk.first and not view.talk.whole and not hides():  # the session looks through what is not here
    sight.none = "searching further back"
    def comes(got, why):
      if got and got["rows"]: older(got["rows"][-1]["row"], lambda: find(step))
      else: misses("older")
    return send("find", then=comes, text=sight.seek, before=view.talk.first, most=1)
  misses("older" if step > 0 else "newer")
@on("given", "rows")
def _(*_):
  """The rest of a long message came, or new rows, and what he seeks can stand in them."""
  if not sight.seek: return
  if sight.hit and all(key_of(row_) != sight.hit[0] for row_ in page()): sight.hit = None  # a draft has another key once it is said
  if sight.waits or not sight.hit and any(sight.seek.lower() in words_of(row_).lower() for row_ in page()[-2:]): find(sight.waits or 1)
  elif sight.hit: counts()
class Search(View):
  def stands(self): return sight.seek is not None
  def draw(self): return plate(row(self.writes_in(sight.seek, hint="Find in this session", grow=True), text((sight.none, "faint"), w=measured([(sight.none, "")]))), "fill", edge="bar", style="warn")
  def keys(self): return [*[(name, what, lambda step=step: find(step)) for name, what, step in (("enter", "older", 1), ("up", "", 1), ("shift+enter", "newer", -1), ("down", "", -1), ("ctrl+f", "", 1))], *self.closing()]
  def type(self, name, said):
    was = sight.seek
    sight.seek = typed_in(was, name, said)
    if sight.seek != was: sight.hit = None; find(1)
  def ends(self):
    sight.seek, sight.hit, sight.to, keys.on = None, None, False, ""
    folds.clear(); folds.update(sight.was); me.dirty = True
def seeks(): sight.seek, sight.hit, sight.none, sight.was, keys.on = "", None, "", dict(folds), "Search"

@command
def copy_(what: "copied" = "answer"):
  """Copy the last answer, or the whole conversation as Markdown. With words, copy those."""
  copy("\n\n".join(f"**{s.who}**\n\n{s.text}" for s in view.talk.log if is_a("talk", s)) if what == "all" else what if what != "answer" else next((s.text for s in reversed(view.talk.log) if isinstance(s, Said) and s.own), ""))
@command
@key("ctrl+f")
def find_(words_=""):
  """Find in this session."""
  if not words_ and not one("Context").stands(): return opens_sent("Turns")
  seeks()
  if words_: one("Search").type("type", words_)
@command
def stop(name: "run" = ""):
  """Stop everything that's running here, or one thing by its name."""
  run(f"stop({name and repr(name)})")
@command
def pause(name: "run" = ""):
  """Pause the agent. Running commands finish, and nothing new starts. With a name, pause only that one."""
  run(f"pause({name and repr(name)})")
def held_now(): return held_of(in_view())
def held_of(s):
  """What he paused in a session, once all he sent has come: `""` is all of it. A mode of a kit in `held` has no number."""
  those = [name for name in (talks[s["id"]].state.get("held", ()) if s.get("id") in talks else ()) if not name or name[-1].isdigit()]
  those += [""] * any(a.code == "pause()" for a in running(talks.get(s.get("id"))) if a.kind == "run")  # its program can outlive its furb
  for one in unsent() if s.get("id") == view.id else ():
    if one.sort in ("pause", "resume"): those = [each for each in those if each not in (one.names or [""])] + (one.names or [""]) * (one.sort == "pause")
  return those
@command
def resume(name: "held" = ""):
  """Resume the agent. With a name, resume only that one. With nothing paused, your sessions open."""
  if name: run("resume({name})", name=name)
  elif held_now(): goes_on_with(in_view())
  else: show_view("Sessions")
def goes_on_with(s):
  held_ = held_of(s)
  run("" not in held_ and for_each("resume", held_) or "resume()", s["id"])
@key("ctrl+z")
def _():
  if now_of(in_view())[0] == "paused": goes_on_with(in_view())
  else: run("pause()")
@command
def cd(folder: "folder"):
  """Change the folder that the agent works in."""
  home_, rest_ = re.match("(~/?)?(.*)", folder, re.S).groups()
  run("was, look, me.cwd = me.cwd, bash({look}), {folder}\ntry: await look\nexcept Refused: me.cwd = was; raise", look="cd " + (home_ or "") + ("'" + rest_.replace("'", "'\\''") + "'") * bool(rest_), folder=folder, says=f"/cd {folder}")  # or the shell says why, and he stays
@command
def effort(level: "effort"):
  """Change how much the model thinks, from the next reply on."""
  takes_model(model_now()[0], level if level != "default" else "", says=f"/effort {level}")
@command
def update():
  """Update this window to the latest version. Running work continues."""
  me.tries = ""; brings_back()
  do("anew", True)
key("f7")(update)
@on("ended")
def _(name, why):
  """The newest furb has drawn a page beside this window, or this one stays as it is."""
  if name != "anew": return
  if why: notice(f"The new version doesn't start, so this window keeps the current one: {why}", "warn" if me.tries else "bad", 60); me.tries = me.newer; return
  if me.tries and is_used(): me.tries = ""; return  # he came back meanwhile
  if me.newer not in ("", me.root): his(send, "restart", "")
  do("anew", me.touched or me.began)
@command
def quit():
  """Close this window. You choose what happens to running work."""
  if keys.on == "Closing" or not asks_last(): return closes()
  keys.on, one("Closing").pick = "Closing", 0
def closing(): return [s for s in on_way("run") if s["code"] in Closing.ways.values()]
def works_here(): return [s for s in near() if s["does"] in ("works", "waits", "opens")]
def one_face(): return next((p.get("faces", 1) for p in me.people if p["name"] == me.who), 1) < 2
def asks_last(): return me.may == "command" and not (is_gone() or closing()) and works_here() and one_face()
class Closing(View):
  pick, ways = 0, {"Keep working": "", "Pause: finish what's running, start nothing new": "pause()", "End the session": "stop()"}
  def stands(self): return keys.on == self.name
  def draw(self):
    if not (those := works_here()): return his(closes)  # the work ended while he thought about it
    head = text(("Before this window closes: ", "bold"), (some_of([*map(called, those)], 4), ""), (" still work" + "s" * (len(those) == 1), "dim"), cut=True)
    return column(plate(column(head, "", *[text((f"{n + 1}  ", "faint"), (what, "bold" if n == self.pick else ""), fill="mark" if n == self.pick else "", on=f"closes {n}") for n, what in enumerate(self.ways)]), "quiet", edge="bar", style="warn"), "")
  def moves(self, by): self.pick = (self.pick + by) % 3
  def keys(self):
    return [("enter", "close", lambda: closes(self.pick)), *self.turning(), *[(str(n + 1), "", lambda n=n: closes(n)) for n in range(3)],
      ("ctrl+c", "", closes), ("ctrl+d", "", closes), ("esc", "stay", lambda: setattr(keys, "on", ""))]
@press("closes", tip="click to close the window this way")
def closes(n=0):
  keys.on, code_ = "", [*Closing.ways.values()][int(n)]
  if those := code_ and {s["id"] for s in works_here()}: return [run(code_, id, lambda _, w, id=id: untaken(w) if w else those.discard(id) or those or closes()) for id in [*those]]
  if view.id: keeps_state()
  if is_bare() and not (called_by_him() or view.talk.log or later.sends or later.own or draft.text or draft.other or draft.aside): send("remove", row=view.talk.last)
  do("quit", "")
for each in ("file", "link"): press(each, tip=lambda it: f"{homed(opened(it))}   click to open it")(lambda it: do("open", it))
press("clip", tip="click to copy it")(copy)
