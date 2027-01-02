"""compact: me.used is the tokens of your past."""
COMMANDS = {"compact": "Shorten the past, and say what must stay", "clear": "Begin anew: the agent forgets what stands here, but you don't"}
vars(me).update({"used": 0, "window": 0, "cut": None, "tried": 0, "forgets": 0, "unused": (), "pinned": []} | vars(me))  # cut: where it began. tried: its size at the last ask, or as it began. forgets: when its maker does. unused: what nothing named. pinned: run at each start
_must, _why = [], set()  # what must stay, and what woke the agent, while it is asked
_KEY = re.compile(r"\b(?:sk|pk|hf|npm|glpat|gh[pousr]|github_pat|xox[abprs])[-_](?=[\w-]*\d)[\w-]{12,}|\b(?:AKIA|AIza|eyJ)[\w.-]{12,}")
_IMAGE = re.compile(r"(?m)^\[(image [\w-]+\.\w+)\]$")

async def MINE():
  own = lambda: sum(_sizes()[name] for name in ("first-agent", "first-mine"))  # the second one in an older furb
  had = own()
  for one in me.pinned:  # each is a step of its own, so one that fails stops no other
    yield f"await pinned({one!r})" if own() - had < _room({}) / 2 else f"print('No room is left at this start for', {one!r})"

async def pinned(code):
  async with asyncio.timeout(20):  # among the names of the agent, and never among those of the engine, where each step of a start runs
    for node in statements(code, id := program.get()):
      if got := eval(compile(ast.Module([node]), id, "exec", ast.PyCF_ALLOW_TOP_LEVEL_AWAIT), names): await got

def compact(keep=""):
  """Shorten your past; keep says what must stay. It begins by itself near the limit."""
  _must.append(keep)
  if len(_must) == 1: start(_shrink)

def clear():
  at = next((n for n, (who, _) in enumerate(transcript) if who.endswith(f": {program.get()}")), len(transcript))  # a start can hold it back
  transcript[:] = [t for n, t in enumerate(transcript) if n > at or sets_up(t) or t[0].split()[-1] in asks]
  news.intersection_update(who for who, _ in transcript)
  tell("past", "A person began anew by /clear. await past('words') finds what was before: look before you say you lack it.", "", "", True)
  me.sent, me.anew, me.pinned = 0, loop.row, []  # True above: a face tells it from a compact by that

async def past(words, most=5, around=300) -> str:
  """Texts from before a cut with this exact phrase."""
  bare, got = lambda text: re.sub(r"\\+\w|\W+", "", text), []  # one text has other signs in a call, at its end and where it is printed
  seen = bare(str(transcript))
  rows = (await call("furb", {"do": "find", "text": words, "most": most * 4, "before": me.anew or me.cut}))["rows"]
  for row in rows[::-1]:
    whole = await call("furb", {"do": "whole", "row": row["row"]})
    text = max(map(str, whole.values()), key=lambda one: words.lower() in one.lower())
    at = text.lower().find(words.lower())
    near = lambda n: text[max(0, at - n):][:2 * n]
    if bare(near(around * 3 // 4)) not in seen:
      got.append(f"{whole.get('who') or whole.get('name', 'past')}: {near(around)}")
      seen += bare(got[-1])
    if len(got) == most: break
  return "\n\n".join(got) or f"None holds {words!r}" + " but what stands here" * bool(rows)

def _most():
  """How many tokens a past may have for this model."""
  name = max((one for one in settings["limits"] if me.model.startswith(one)), key=len, default="")
  return min(settings["limits"].get(name, settings["limit"]), 0.6 * (me.window or 1e9))

def _rows():
  """Each name with its words, or with what ran."""
  return [[who, ast.literal_eval(one[row.end():-2]) if (row := _ROW.match(one)) else one] for who, one in transcript]

_key = lambda who: who if who in asks else who.split()[-1]  # who asks can have a name of several words
_ROW = re.compile(r"""history\.append\(\[(?:'[^']*'|"[^"]*"), (?:\(?(said\d+) := (?:me\.\1\) and )?)?""")

def _name(one):
  """The name of what somebody said and all that it holds, which a cut keeps."""
  return (named[1], verbs[named[1]]) if (named := _ROW.match(one)) and named[1] else ()

def _sizes(rows=None):
  sizes = collections.Counter()
  for who, text in rows or _rows(): sizes[_key(who)] += len(text) / 2.5 + 1200 * ("[image " in text and len(_IMAGE.findall(text)))
  return sizes

_start = lambda: min(settings["start"], _most() / 2)

HIS = 9000  # letters: the newest words of people stay up to these, and any other message once it is pinned, since who holds all of them has no room to work

def _room(sizes):
  """The tokens for the newest work, and as many for the parts that are named, of what a past may begin with. For pins and the words of people each leaves some."""
  start, his = _start(), sum(n for one, n in sizes.items() if one[0] == "@")
  return max(start / 9, start * (0.6 - 0.12 * bool(me.pinned)) - (min(his, HIS / 2.5) * 1.2 + sum(n for one, n in sizes.items() if sets_up([one]) or one in asks)) / 2)

def _replied(who, one): return who not in asks and _name(one) and re.fullmatch(r"(?!.* about \S+$)(.*[. ])?ask\d+", who)

def _parts(names, mine=""):
  """What stays: the newest work in any case, named parts that fit, of the words of people the named, the unread and the newest, and six images, those of an open question first. With no answer to go by more of them stay."""
  back = [text for text, *_ in vars(me).get("read_rules", {}).values() if text[500:]]
  was, jobs, said = [*map(tuple, rows := _rows())], collections.Counter(), {_key(who) for who, one in transcript if _name(one)}
  for t, (_, one) in zip(rows[::-1], transcript[::-1]):
    name, over = _key(t[0]), _replied(t[0], one)
    if t[0][0] == "@" or t[0] == "gone": continue
    if (skill := t[1][:10] == "The skill ") or any(text in t[1] for text in back): t[0] = "first" if not skill or t[1][10:].split(",")[0] in getattr(me, "skills", ()) else "gone"  # the next start reads it anew, so it takes of the room
    elif name in names: t[0] = "answered " * bool(over and t[0][:9] != "answered ") + t[0]
    elif over or (name in said or re.match(r"(?!reply|run)[a-z]+\d", t[0])) and ((*t,) in jobs or jobs[t[0]] > 24000 or jobs.update({(*t,): 1, t[0]: len(t[1]) + 200})): t[0] = "gone"  # a job has one name for all it says
  sizes, stay, his, six = _sizes(rows), [], HIS if mine else _start() * 1.25, itertools.count(sum(len(_IMAGE.findall(t[1])) for t in rows if t[0] in asks))
  work = room = _room(sizes)
  since = next((n for n, (who, _) in enumerate(transcript) if mine and mine in who), len(rows))  # what came beside the question can still be open
  room -= sum(len(t[1]) / 2.5 for t, (_, one) in zip(rows, transcript) if t[0][0] == "@" and (*_name(one), "")[0] in names)
  for name in dict.fromkeys(_key(t[0]) for t in rows[::-1] if t[0][0] != "@"):
    if name not in (*asks, mine) and (sizes[name] <= room if name in names else work > 0 and (name in said or re.search(r"[a-z]\d+$", name))) and not (mine and mine in source(name)):
      stay.append(name)
      work, room = work - sizes[name], room - sizes[name]
  for n, t in [*enumerate(rows)][::-1]:
    one = transcript[n][1]
    if t[0][0] == "@" and (*_name(one), "")[0] in names: t[1] = shorten(_name(one)[1])
    elif t[0][0] == "@" and t[0] not in asks:
      t[1] = shorten(t[1], 8000)
      if n < since and (his := his - len(t[1])) < 0: t[0] = "gone"
    elif (who := _key(t[0])) in stay: t[1] = _KEY.sub("[a key]", t[1] if who in names else shorten(t[1], [3000, 20000][sizes[who] < 8000]))
    else: continue
    t[1] = _IMAGE.sub(lambda m: m[0] if next(six) < 6 else f"({m[1]})", t[1])
  transcript[:] = [old if tuple(t) == one else [t[0], old[1] if t[0] in ("first", "gone") else line(*t, *_name(old[1])) if _ROW.match(old[1]) else python(t[1])] for t, one, old in zip(rows, was, transcript)]
  return stay

_PART = re.compile(r"@?\w+(?:[.:/@-]\w+)*(?![\w(])")

def _reads(pin, parts):
  """The parts of the past that a line names, or else what of it runs at each start and, where it turns a skill on, each text in it: a name can reach skill() by any way of Python, so none is followed."""
  named, first, rest, on, off = [parts[word] for word in _PART.findall(pin) if word in parts], _PART.match(pin), [], False, set()
  try: tree = ast.parse(pin)
  except SyntaxError: return named, None, []
  if pin.isidentifier() and pin not in names | verbs or first and first[0] in parts and pin[first.end():first.end() + 1] not in ("[", "."): return named, None, []  # but said41[:20] shows a part of it
  for part in tree.body:
    calls_ = [node for node in ast.walk(part) if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "skill"]
    if not calls_: rest.append(ast.get_source_segment(pin, part))
    for node in calls_:
      if getattr((dict(zip(("name", "on"), node.args)) | {one.arg: one.value for one in node.keywords}).get("on"), "value", True): on = True
      else: off.update(ast.walk(node))
  return [], "; ".join(rest) if len(rest) < len(tree.body) else pin, [node.value for node in ast.walk(tree) if on and isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in off]

async def _shrink():
  me.tried = me.used
  try:
    room, more = _room(sizes := _sizes()), []
    now = me.pinned + [f'await skill("{one}")' for one in vars(me).get("skills", ())]
    on = [f"{text[10:].split(',')[0]} {len(text) / 2.5:,.0f}" for who, text in _rows() if text[:10] == "The skill " and who != "gone"]
    files = [f"{path.removeprefix(me.cwd + '/')} {len(text) / 2.5:,.0f}" for path, (text, _) in vars(me).get("files", {}).items()][-9:]
    for name, kit in [*kits.items()]:
      try: more.append(kit.get("BEFORE", str)())
      except Exception as x: tell(f"kit {name}", fault(x))
    a = ask(str, f"""Your past has {me.used or sizes.total():,.0f} tokens.{" This must stay: " * any(_must)}{"; ".join(filter(None, _must))}
It is cut now. Do this in its order, and nothing else:
{"".join(f"- {one}{chr(10)}" for one in more if one)}- Answer with one text. It says what no file, skill or task holds, each line with how to check it: the next step of each work, each decision with the doubt that it settled, what failed, what is not proved, and which words of people are still open. Call nothing impossible that you did not see fail, and of work that ended keep only places, commands and what a person decided. Later past("words") finds the rest.
Then what stays in front of you, a line for each, as `pin: reply12`, `pin: await read("src/log.rs", defined("receive"))` or `pin: await skill("prove")`. A part of your past stays word for word by its name: {room:,.0f} tokens for all. Pin so each message of a person that is still open or gives a rule that no file holds, `pin: said41`. Any other line is Python that runs at each start until the next cut: what your next step needs of a file, by its def or by grep(), a skill, or a quick check of what you claim. {f"Pinned now, and gone once you pin such a line: {'; '.join(now)}. " * bool(now)}{f"Your skills by their tokens: {', '.join(on)}. Pin those of your next step alone, since await skill() brings each other one back when its work comes. " * bool(on)}{f"Your last files: {', '.join(files)}. " * bool(files)}The largest parts: {", ".join(f"{name} {size:,.0f}" for name, size in sizes.most_common(12))}
By themselves stay the newest {room:,.0f} tokens of work, what you owe, the last {HIS / 2.5:,.0f} tokens of what people said, and your names, but for large idle ones.
""", me.name)
    got, late = await a, _must[1:]
    sizes, parts = _sizes(), {one: one for one in (*_sizes(), *asks)} | {its[0]: its[0] if who[0] == "@" else _key(who) for who, one in transcript if (its := _name(one))}
    pins = {one: _reads(one, parts) for one in (found.strip("` ") for found in re.findall(r"(?m)^\W*pin:(.+)", got))}
    keep = [name for named, *_ in pins.values() for name in named]
    none = [one for one, (named, runs, _) in pins.items() if runs is None and not named]
    if any(runs is not None for _, runs, _ in pins.values()):
      me.pinned, mine = [runs for _, runs, _ in pins.values() if runs], me.skills if "skills" in kits else []
      try: known = await kits["skills"]["_found"]()
      except Exception: known = mine
      on_ = [name for *_, says in pins.values() for name in says if name in known]
      for name in [one for one in mine if one not in on_]: await skill(name, False)
      mine += [one for one in on_ if one not in mine]
    news.update(who for who, t in transcript if who in _why | me.why and who[0] != "@" and not _replied(who, t) and a.id not in source(who))
    stay = _parts(keep, a.id)
    lost = [name for name in dict.fromkeys(keep) if name in sizes and name not in (*stay, *asks)]
    forget(stay, "The work that people asked for above is done, but for what is open here, and their rules hold on. Each line below is a claim from before this cut: before you build on it or tell it, check it by what it names or by await past('words'), and weigh a decision again when that speaks against it.\n" + f"These found no room, and past('words') finds them: {lost}\n" * bool(lost) + f"These name no part of your past and are no Python: {none}\n" * bool(none) + _KEY.sub("[a key]", re.sub(r"(?m)^\W*pin:.*\n?", "", got)) + "".join(f"\nSaid after that: {one}" for one in late))
  finally: _must.clear(), _why.clear()

@on("done")
async def _full(id, value, error, *_):
  said = str([t for t in transcript if id in t[0]]); me.unused = [k for k in me.unused if k not in said]
  if id[:5] != "reply" or int(id[5:]) < me.anew: return
  if _must: _why.update(me.why)
  if not error: me.tried = min(me.tried, me.used)  # one that was cut, and one can begin over the limit, which no cut mends
  me.forgets = loop.time() + lasts - 30 if (lasts := (value or {}).get("lasts")) else 0
  if str(error)[:8] == "too long": forget(_parts(_sizes()), "Your past was too long for your model. past('words') finds its older part.")
  else: await _due()

async def _due():
  """After each reply and each load of this kit: a past that is too long is cut, and one at rest before its maker forgets it."""
  if me.used <= me.tried * 7 / 6: return
  if me.used > _most(): compact()
  elif me.forgets and me.used > settings["rest"]:
    sent = me.sent
    await asyncio.sleep(max(0, me.forgets - loop.time()))
    if me.sent == sent: compact()
start(_due)

@on("begin")
def _large(state="", rows={}, *_):
  if not state or rows["me.anew"][0] == "me.anew = 1": return start(_due)  # the daemon brought its whole past
  was, me.cut, me.used, me.unused = {*me.unused}, loop.row, 0, []
  size = {k: rows[k][1] for k in rows if k != "me.history"}
  those = sorted([k for k in size if not isinstance(names.get(k), Call | type | types.FunctionType | None)], key=size.get)[::-1]
  asks = [k for k in size if not isinstance(names.get(k, ""), str | bytes)]
  all = sum(map(size.get, those))
  for k in those[:int(2e9 / (1 + sum(map(size.get, asks))))]:  # the largest first: a step ends by force once it computed some twenty times that
    if all > 2e6: me.unused.append(k)  # fewer letters cost nothing
    all -= size[k]
  for use in itertools.chain([f"{rows['me.history']}{me.pinned}".encode()], map(sys.modules["crosses"].part, asks)):  # one at a time, or the new memory grows by all. The data of a def names all that it asks for
    me.unused = [k for k in me.unused if k.encode() not in use]
  for k in (old := [k for k in me.unused if k in was]): names.pop(k)
  if old: tell("past", f"Nothing named {len(old)} names at two cuts, so they are ended: {', '.join(old[:30])}{' ..' * (len(old) > 30)}")
