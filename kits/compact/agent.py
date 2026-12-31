"""compact: me.used says how many tokens your past had at your last reply."""
import base64
COMMANDS = {"compact": "Make the past of the agent shorter, and say what must stay", "clear": "Begin anew: the agent forgets what stands here, and you can still read it"}
vars(me).update({"used": 0, "window": 0, "cut": None, "tried": 0, "forgets": 0, "unused": ()} | vars(me))  # cut: where this past began. tried: its size when it was asked last, or as it began. forgets: when its maker does so. unused: what nothing named then
_must, _why = [], set()  # what must stay, and what woke the agent, while it is asked
_KEY = re.compile(r"\b(?:sk|pk|hf|npm|glpat|gh[pousr]|github_pat|xox[abprs])[-_](?=[\w-]*\d)[\w-]{12,}|\b(?:AKIA|AIza|eyJ)[\w.-]{12,}")
_IMAGE = re.compile(r"(?m)^\[(image [\w-]+\.\w+)\]$")

def compact(keep=""):
  """Make your past shorter: you are asked what stays, and keep says what must. It begins by itself near the limit."""
  _must.append(keep)
  if len(_must) == 1: start(_shrink)

def clear():
  at = next((n for n, (who, _) in enumerate(transcript) if who.endswith(f": {program.get()}")), len(transcript))  # a start can hold it back
  transcript[:] = [t for n, t in enumerate(transcript) if n > at or sets_up(t) or t[0].split()[-1] in asks]
  news.intersection_update(who for who, _ in transcript)
  tell("past", "A person began anew by /clear. Your past lacks what was before. await past('words') finds it: look before you say you lack it.", "", "", True)  # a face tells it from a compact by that
  me.sent, me.anew = 0, loop.row

async def past(words, most=5, around=300):
  """The newest texts with this exact phrase from before a cut, and so many letters around it."""
  rows = (await call("furb", {"do": "find", "text": words, "most": most, "before": me.anew or me.cut}))["rows"]
  texts = [" ".join(map(str, (await call("furb", {"do": "whole", "row": row["row"]})).values())) for row in rows]
  return "\n\n".join(text[max(0, text.lower().find(words.lower()) - around):][:2 * around] for text in texts) or f"None holds {words!r}"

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

def _room(sizes):
  """The tokens for the newest work, and as many for the parts that are named, of what a past may begin with."""
  start = min(settings["start"], _most() / 2)
  return max(start / 9, start * 0.6 - sum(size for name, size in sizes.items() if sets_up([name]) or name in asks) / 2)

def _replied(who, one): return who not in asks and _name(one) and re.fullmatch(r"(?!.* about \S+$)(.*[. ])?ask\d+", who)

def _parts(names, mine=""):
  """What stays: the newest work in any case, named parts that fit, some 8,000 tokens of the words of people and the newest six images."""
  back = [text for text, *_ in vars(me).get("read_rules", {}).values() if text[500:]]
  was, jobs, said = [*map(tuple, rows := _rows())], collections.Counter(), {_key(who) for who, one in transcript if _name(one)}
  for t, (_, one) in zip(rows[::-1], transcript[::-1]):
    name, over = _key(t[0]), _replied(t[0], one)
    if t[0][0] == "@": continue
    if t[1][:10] == "The skill " and t[0] != "gone": t[0] = "first-mine" if t[1][10:].split(",")[0] in vars(me).get("skills", ()) else "gone"  # as at a start
    elif any(text in t[1] for text in back): t[0] = t[0] if sets_up(t) else "first"
    elif name in names: t[0] = "answered " * bool(over and t[0][:9] != "answered ") + t[0]
    elif over or (name in said or re.match(r"(?!reply|run)[a-z]+\d", t[0])) and ((*t,) in jobs or jobs[t[0]] > 24000 or jobs.update({(*t,): 1, t[0]: len(t[1]) + 200})): t[0] = "gone"  # a job has one name for all it says
  sizes, stay, his, six = _sizes(rows), [], 24000, itertools.count()
  work = room = _room(sizes)
  for name in dict.fromkeys(_key(t[0]) for t in rows[::-1] if t[0][0] != "@"):
    if name not in (*asks, mine) and (sizes[name] <= room if name in names else work > 0 and (name in said or re.search(r"[a-z]\d+$", name))) and not (mine and mine in source(name)):
      stay.append(name)
      work, room = work - sizes[name], room - sizes[name]
  for t in rows[::-1]:
    if t[0][0] == "@":
      t[1] = shorten(t[1], 8000)
      if (his := his - len(t[1])) < 0: t[0] = "gone"
    elif (who := _key(t[0])) in stay: t[1] = _KEY.sub("[a key]", t[1] if who in names else shorten(t[1], [3000, 20000][sizes[who] < 8000]))
    else: continue
    t[1] = _IMAGE.sub(lambda m: m[0] if next(six) < 6 else f"({m[1]})", t[1])
  transcript[:] = [old if tuple(t) == one else [t[0], old[1] if t[0] in ("first", "gone") else line(*t, *_name(old[1])) if _ROW.match(old[1]) else python(t[1])] for t, one, old in zip(rows, was, transcript)]
  return stay

async def _shrink():
  me.tried = me.used
  try:
    room, more = _room(sizes := _sizes()), []
    for name, kit in [*kits.items()]:
      try: more.append(kit.get("BEFORE", str)())
      except Exception as x: tell(f"kit {name}", fault(x))
    a = ask(str, f"""Your past has {me.used or sizes.total():,.0f} tokens and is cut now.{" This must stay: " * any(_must)}{"; ".join(filter(None, _must))}
{"".join(f"{one}{chr(10)}" for one in more if one)}Do no other work before that, and answer with one text. Its first line names the parts that you need word for word, as "keep: reply12 bash7", {room:,.0f} tokens at most, and a line such as "on: NAME" the skills that your next work needs: the others go off. The largest: {", ".join(f"{name} {size:,.0f}" for name, size in sizes.most_common(12))}
Below it stands what you must know of all else: what is under way and its next step, which words of people are still open, each rule that somebody gave, exact paths, numbers and errors, what is not proved yet and what failed. Later past("words") finds the rest.
By themselves stay the newest {room:,.0f} tokens of work, what you owe, the last words of people, and your names, but for the largest idle ones once all together are large.
""", me.name)
    got, late = await a, _must[1:]
    keep, on_ = (re.findall(r"[\w:-]+", " ".join(re.findall(rf"(?m)^\W*{word}:(.*)", got))) for word in ("keep", "on"))
    for name in [one for one in vars(me).get("skills", ()) if on_ and one not in on_]: await skill(name, False)
    keep = [next((_key(who) for who, one in transcript if who[0] != "@" and _name(one)[:1] == (name,)), name) for name in keep]
    news.update(who for who, t in transcript if who in _why | me.why and who[0] != "@" and not _replied(who, t) and a.id not in source(who))
    stay = _parts(keep, a.id)
    lost = [name for name in dict.fromkeys(keep) if name in sizes and name not in (*stay, *asks)]
    forget(stay, "What people said above is done, but for what is open here.\n" + f"These found no room, and past('words') finds them: {lost}\n" * bool(lost) + _KEY.sub("[a key]", re.sub(r"(?m)^\W*(keep|on):.*\n?", "", got)) + "".join(f"\nSaid after that: {one}" for one in late))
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
  use = f"{rows['me.history']}{[str(base64.b64decode(rows[k][1]), errors='ignore') for k in rows if not isinstance(names.get(k, ''), str)]}"
  was, me.cut, me.used, me.unused = {*me.unused}, loop.row, 0, []
  those = sorted([(len(rows[k][1]), k) for k in rows if not isinstance(names.get(k), Call | type | types.FunctionType | None)])[::-1]
  all = sum(size for size, _ in those)
  for size, k in those[:int(2e9 / len(use))]:  # the largest first: a step ends by force once it computed some twenty times that
    if all > 2e6 and k not in use: me.unused.append(k)  # fewer letters cost nothing. The data of a def names all that it asks for
    all -= size
  for k in (old := [k for k in me.unused if k in was]): names.pop(k)
  if old: tell("past", f"Nothing named {len(old)} names at two cuts, so they are ended: {', '.join(old[:30])}{' ..' * (len(old) > 30)}")
