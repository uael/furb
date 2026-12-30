"""compact: me.used says how many tokens your past had at your last reply."""
COMMANDS = {"compact": "Make the past of the agent shorter, and say what must stay", "clear": "Begin anew: the agent forgets what stands here, and you can still read it"}
vars(me).update({"used": 0, "window": 0, "cut": None, "tried": 0, "forgets": 0} | vars(me))  # cut: the row at which this past began anew. tried: its size when it was asked last, or as it began. forgets: when its maker does so
_must, _why = [], set()  # what must stay, and what woke the agent, while it is asked
_KEY = re.compile(r"\b(?:sk|pk|hf|npm|glpat|gh[pousr]|github_pat|xox[abprs])[-_](?=[\w-]*\d)[\w-]{12,}|\b(?:AKIA|AIza|eyJ)[\w.-]{12,}")
_IMAGE = re.compile(r"(?m)^\[(image [\w-]+\.\w+)\]$")

def compact(keep=""):
  """Make your past shorter: you are asked what stays, and keep says what must. It begins by itself near the limit."""
  _must.append(keep)
  if len(_must) == 1: start(_shrink)

def clear():
  transcript[:] = [t for t in transcript if t[0] in ("first", *asks)]
  said = "A person began anew by /clear. Your past lacks what was before. await past('words') finds it: look before you say you lack it."
  tell("past", said, "", "", True)  # a face tells it from a compact by that
  me.sent, me.anew = 0, loop.row

async def past(words, most=5, around=300):
  """The newest texts with this exact phrase from before your past was cut, and so many letters around it."""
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

_ROW = re.compile(r"""history\.append\(\[(?:'[^']*'|"[^"]*"), (?:\(?(said\d+) := (?:me\.\1\) and )?)?""")

def _name(one):
  """The name of what somebody said and all that it holds, which a cut keeps."""
  return (named[1], verbs[named[1]]) if (named := _ROW.match(one)) and named[1] else ()

def _sizes(rows=None):
  sizes = collections.Counter()
  for who, text in rows or _rows(): sizes[who.split()[-1]] += len(text) / 2.5 + 1200 * ("[image " in text and len(_IMAGE.findall(text)))
  return sizes

def _room(sizes):
  """The tokens for the newest work, and as many for the parts that are named, of what a past may begin with."""
  start = min(settings["start"], _most() / 2)
  return max(start / 9, start * 0.6 - sum(sizes[name] for name in ("first", *asks)) / 2)

def _parts(names, mine=""):
  """What stays: the newest work in any case, named parts that fit, some 8,000 tokens of the words of people and the newest six images."""
  back = [text for text, *_ in vars(me).get("read_rules", {}).values() if text[500:]]
  was, jobs = [*map(tuple, rows := _rows())], []
  for t in rows[::-1]:
    if t[1][:10] == "The skill ": t[0] = "first" if t[1][10:].partition(",")[0] in vars(me).get("skills", ()) else "gone"  # the next start brings anew what is on
    elif t[0][0] != "@" and any(text in t[1] for text in back): t[0] = "first"
    elif re.match(r"(?!reply|run)[a-z]+\d", t[0]) and t[0] not in names and (jobs.append(t[0]) or jobs.count(t[0])) > 9: t[0] = "gone"  # a job has one name for all it says
  sizes, stay, said, six = _sizes(rows), [], 24000, itertools.count()
  work = room = _room(sizes)
  for name in dict.fromkeys(t[0].split()[-1] for t in rows[::-1] if t[0][0] != "@"):
    if name not in (*asks, mine) and (sizes[name] <= room if name in names else work > 0 and re.search(r"(?<!ask)(?<=[a-z])\d+$", name)) and not (mine and mine in source(name)):
      stay.append(name)
      work, room = work - sizes[name], room - sizes[name]
  for t in rows[::-1]:
    if t[0][0] == "@":
      t[1] = shorten(t[1], 8000)
      said -= len(t[1])
      if said < 0: t[0] = "gone"
    elif (name := t[0].split()[-1]) in stay: t[:] = re.sub(r"^program|^(?=\S*ask\d+$)", lambda m: "you ran" if m[0] else "answered ", t[0]), _KEY.sub("[a key]", t[1] if name in names else shorten(t[1], 20000 if sizes[name] < 8000 else 3000))
    else: continue
    t[1] = _IMAGE.sub(lambda m: m[0] if next(six) < 6 else f"({m[1]})", t[1])
  transcript[:] = [old if tuple(t) == one else [t[0], old[1] if t[0] in ("first", "gone") else line(*t, *_name(old[1]))] for t, one, old in zip(rows, was, transcript)]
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
By themselves stay the newest {room:,.0f} tokens of work, what you owe, the last words of people, and your defs, plain values and Texts.
""", me.name)
    got, late, mine = await a, _must[1:], [k for k, v in names.items() if k[0] != "_" and not isinstance(v, Call)][-40:] * any(a.id not in source(one) for one in running)
    news.update(who for who in _why | me.why if not re.match("ask|@", who) and a.id not in source(who))  # a try to answer this wakes nobody
    keep, on_ = (re.findall(r"[\w:-]+", " ".join(re.findall(rf"(?m)^\W*{word}:(.*)", got))) for word in ("keep", "on"))
    for name in [one for one in vars(me).get("skills", ()) if on_ and one not in on_]: await skill(name, False)
    keep = [next((who for who, one in transcript if who[0] != "@" and _name(one)[:1] == (name,)), name) for name in keep]  # who said it
    stay = _parts(keep, a.id)
    lost = [name for name in dict.fromkeys(keep) if name in sizes and name not in (*stay, *asks)]
    forget(stay, "What people said above is done, but for what is open here.\n" + f"You bound: {', '.join(mine)}\n" * bool(mine) + f"These found no room, and past('words') finds them: {', '.join(lost)}\n" * bool(lost) + _KEY.sub("[a key]", re.sub(r"(?m)^\W*(keep|on):.*\n?", "", got)) + "".join(f"\nSaid after that: {one}" for one in late))
  finally: _must.clear(), _why.clear()

@on("done")
async def _full(id, value, error, *_):
  if id[:5] != "reply" or int(id[5:]) < me.anew: return  # asked before the cut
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
  if state and rows["me.anew"][0] != "me.anew = 1": me.cut, me.used = loop.row, 0  # else the daemon brought its whole past
  used = {name for f in names.values() if isinstance(f, types.FunctionType) for name in f.__code__.co_names}
  sizes = collections.Counter({k + " (a def uses it)" * (k in used): len(data) for k, (_, data) in rows.items() if k[:3] != "me."})
  if sizes.total() > 1000000: tell("past", f"Each compact carries these. End some by `del a, b`: pop() shows each: {sizes.most_common(20)}")
