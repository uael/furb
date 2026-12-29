"""agents: others beside you, each a session that people see. Do your own part yourself, and take one for a judgment, a large reading, or work that would hold you up. A new one judges well, since it knows only what you tell it, a copy all that you know. A long list goes to a few, each with a share: await asyncio.gather(*[consult(bool, q, fork()) for q in questions]). When a person wants it: rename(name), await recap("2h"), and await pause_others() until pause_others(False)."""
COMMANDS = {"rename": "Give this session another name", "recap": "What each session did, as /recap 2h, or who works on something, as /recap login page", "btw": "Ask a side question while the work goes on"}
FIRST = {"machine": lambda: _machine(), "known_models": lambda: models()}
vars(me).update({"began": [], "deep": 0, "by": "", "looked": 0, "wish": "unknown", "spoke": 0, "paused": []} | vars(me))

def _furb(do, who="", **words):
  a = call("furb", {"do": do, "in": who, **words})
  a.heard = True
  return a

async def models(find=""):
  """The names that start_agent() can take, the newest first: three of each account, or up to 60 that hold a word."""
  rows = [one for one in reversed(await _furb("models")) if not one.get("why") and find in one["name"]]
  few = rows[:60] if find else [one for _, those in itertools.groupby(rows, key=lambda one: one.get("by")) for one in itertools.islice(those, 3)]
  return [one["name"] for one in few]

async def _machine(): return (await bash("uname -srm")).strip()

_new = []  # those that just begin, which no list has yet

async def start_agent(name, model="", first="", copy=False):
  """Begin an agent, for its name: await ask(str, brief, await start_agent("judge", "cheap")). first is a program that runs there before: "del transcript[:-2]" leaves a judge no rules, skills or kits. It stays until retire(name)."""
  full = lambda: len(me.began + _new) >= settings["most"]
  if full(): me.began = [*dict.fromkeys(one["name"] for one in await _furb("sessions") if one["name"] in me.began)]
  if full() or me.deep >= settings["deep"]: raise Refused(f"No more agents may begin here. Ask or retire one of {me.began}, or do it yourself")
  _new.append(name)
  try: got = await _furb("begin", folder=me.cwd, name=name, model=model, copy=[me.name, None] if copy else None)
  finally: _new.remove(name)
  me.began.append(got["name"])
  try: await _furb("run", got["name"], code=f"me.name, me.by, me.deep, me.began = {got['name']!r}, {me.name!r}, {me.deep + 1}, []\n{first}\n", did=f"began {got['name']}")
  except Refused as x:
    retire(got["name"])
    raise Refused(f"{got['name']} ended again, since its first program failed:\n{x}") from None
  return got["name"]

async def fork(name="", model="", first=""):
  """Begin a copy of you, for its name."""
  return await start_agent(name or me.name + "-copy", model, first, True)

async def consult(answer_type, message, who=""):
  """The answer of one agent, which ends then: a new one, or who, such as fork()."""
  who = await who if inspect.iscoroutine(who) else who or await start_agent(me.name + "-asks")
  of = vars(me).get("of")  # the one of which this is a copy, and no name, since that can change meanwhile
  try: return await ask(answer_type, message, who)
  finally: vars(me).get("of") == of and retire(who)  # a copy stops this program of its source, who still waits

def retire(name):
  """End an agent that you began. A word opens it again as it was."""
  if name in me.began: me.began.remove(name)
  return _furb("end", name)

def give(who, **values):
  return _furb("run", who, code="\n".join(inspect.getsource(v) if inspect.isfunction(v) else f"{k} = {v!r}" for k, v in values.items()) + "\n")

def _ago(at):
  n = max(0, loop.time() - at) / 60
  return f"{n:.0f} min" if n < 90 else f"{n / 60:.0f} h" if n < 2880 else f"{n / 1440:.0f} days"

def _told(rows): return "\n".join(f"{one['name']} {one['does']}{f" ({one['why'][:80]})" * bool(one['why'])} for {_ago(one['since'])}, begun by {one['by']}, {one['model']}, ${one['cost']:.2f}: {one['question'] or (one['said'] or {}).get('text') or one['first']}" for one in rows)

async def agents(find=""):
  """Who works in this project. With words of a work, who has it, in every project."""
  rows = await _furb("sessions", **({"ended": True} if find else {"folder": me.cwd}))
  return _told(one for one in rows if all(word in json.dumps(one).lower() for word in find.lower().split())) or "None"

def unnamed(): return re.fullmatch(r"main\d+", me.name) and not me.by

def rename(name: "title"):
  return _furb("name", name=name)

async def recap(since: "since"=""):
  n = re.fullmatch(r"(\d+) ?([mhd])(ins?|inutes?|rs?|ours?|ays?)?", since)
  if since and not n: return (await agents(since)).replace("None", "No session is about that. For a time say 30m, 2h or 3d")
  at, me.looked = loop.time() - int(n[1]) * {"m": 60, "h": 3600, "d": 86400}[n[2]] if n else me.looked, loop.time()
  rows = [one if one["last"] > at else one | {"said": {"text": "nothing new"}} for one in await _furb("sessions", ended=True) if one["last"] > at or one["does"] not in "rests ended"]
  runs = [id for id, a in calls.items() if a.program not in ("", program.get()) and not a.done()] + [*asks]
  left = (await bash("{ git status --short | cut -c4-; git log --oneline @{u}.. || { git remote | grep -q . && git log --oneline HEAD --not --remotes; }; } 2>&- | head -20", ok=None)).lines
  parts = {"Paused": [one["name"] for one in rows if one["does"] == "paused"], "Still runs": runs, "Not committed or pushed": left}
  return "\n".join([f"The last wish: {me.wish}", _told(sorted((one for one in rows if one["does"] != "paused"), key=lambda one: (one["name"] != me.name, one["does"] not in "asks halted"))), *(f"{what}: {', '.join(those)}" for what, those in parts.items() if those)] + ["This session can be closed"] * (not runs and not left))

async def pause_others(on=True):  # in each project. It wakes only those that it held
  own = (await bash("echo $FURB_SESSION")).strip()
  rows = [one for one in await _furb("sessions") if one["id"] != own and (one["does"] == "paused") != on]
  those = {one["id"]: f"{one['name']}@{one['top'].rpartition('/')[2]}" for one in rows if on or one["id"] in me.paused}
  if not those: raise Refused("No other agent is left for that. `furb sessions` shows each, and `furb resume NAME` wakes one")
  if on: me.paused += those
  got = await asyncio.gather(*[_furb("run", one, code="pause()\n" if on else "resume()\n") for one in those], return_exceptions=True)
  if not on: me.paused = [one for one, x in zip(those, got) if isinstance(x, Exception)]
  return "\n".join(f"{name}: {x if isinstance(x, Exception) else 'paused' if on else 'goes on'}" for name, x in zip(those.values(), got))

async def btw(question: str):
  transcript[me.sent:] = [t for t in transcript[me.sent:] if program.get() not in t[0]]
  say(await consult(str, question, fork()), "@people")

@on("say")
def _held(who, text, *wants):
  if who[0] == "@":
    me.wish, me.spoke = text, me.spoke + 1
    if unnamed() and me.spoke in (1, 4, 12): tell("agents", 'This session has no name yet. Once its person names some work, begin your program with `if unnamed(): rename("Repair the tracker login")`: two to four words for what he wants, in his language. A greeting or a test names no work.')
  elif wants: _waits(who)

_said = set()

def _waits(who):  # who asked reads it once, and it costs him no reply
  why = "is paused, so your question waits until somebody resumes it" if "" in held else "was stopped by a person, so your question waits until one speaks there" if "@" in held else ""
  if why and "." in who and (who, why) not in _said:
    _said.add((who, why))
    _furb("run", who.rpartition(".")[0], code=f"tell({me.name!r}, 'It {why}')\n")

@on("call")
def _with(kind, name="", *_):
  if kind in ("pause", "stop"):
    for who in asks: _waits(who)
  if kind in ("pause", "resume") and not name:
    for one in me.began: _furb("run", one, code=f"{kind}()\n")

async def _late():
  """A command that runs long is told once, and an agent that nobody needs any more ends."""
  told, sent, quiet, step = [], me.sent, 0, max(5, min(900, settings["rest"] or 900))
  while await _more.wait():
    await asyncio.sleep(step)
    runs = [a for a in calls.values() if a.program and a.id[:4] == "bash" and not a.done()]
    quiet, sent = quiet + step if me.sent == sent else 0, me.sent
    if quiet >= 900 and (new := [a.id for a in runs if a.id not in told and a.at <= loop.time() - 900]):
      told += new
      tell("agents", f"{', '.join(new)} has run for 15 minutes. $TMPDIR/../jobs/{new[0]}/out holds what it wrote. Is that right?", "reply")
    if over := me.by and 0 < settings["rest"] <= quiet and not runs and not asks and not any(job["due"] for job in getattr(me, "jobs", {}).values()): _furb("end")
    if over or not me.by and not runs: _more.clear()

_more = asyncio.Event()
for kind in "say", "call": on(kind)(lambda *_: _more.set())
start(_late)
