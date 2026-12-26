"""choose: a person decides on a card with your weights."""
import furb
COMMANDS = {"away": "Work on and ask me nothing: each choice takes its best answer until I write again"}
FIRST = {"away_now": lambda: me.away and f"{me.away} wants to be asked nothing now"}
vars(me).update({"away": "", "took": []} | vars(me))

def choose(question, options: dict, many=False, his="", within=0, to="@people"):
  """Let a person decide, never in prose. Await one of your options or his own words, and with many=True a list. Weigh first: {"red": [90, "its pros and cons", "a preview"]}, each in Markdown, where a fence `diff` and ![](shot.png) show. A best one of 70 that leads by 20 is taken at once, and he can take it back. Not with his="The branch is gone for good", which is why nobody can undo it. With within=3600 your best holds when nobody answered for so many seconds."""
  rows = sorted(options.items(), key=lambda one: -one[1][0])
  rows = [{"value": name, "label": name, "weight": weight, "said": why, "shows": "\n\n".join(more)} for name, (weight, why, *more) in rows]
  top, *rest = [row["weight"] for row in rows]
  if me.away and his: raise Refused(f"{me.away} is asked nothing now, and nobody else may allow this. Go on without it, and say so at the end")
  if his and within: raise Refused("his is for what nobody can undo, so no silence decides it: leave out within")
  led = bool(me.away) or not (many or his) and bool(rest) and top >= 70 and top - rest[0] >= settings["lead"]
  words = "ask", to, "list[str]" if many else "str", str(question), {"kind": "many" if many else "one", "options": rows, "free": True, "final": his, "led": led, "until": within and loop.time() + within}
  best = [row["value"] for row in rows if row["weight"] >= min(top, 70)]
  if not led:
    a = _his(call(*words, made=_many if many else _one), options)
    if within: a.late = loop.create_task(_late(a, within, best if many else best[0]))
    return a
  send("stop", send(*words))  # the log keeps it with its weights, and nobody is asked
  if me.away: me.took.append(f"{str(question).splitlines()[0]} **{', '.join(best if many else best[:1])}**")
  got = loop.create_future()
  got.set_result(best if many else best[0])
  return got

async def _late(a, within, best):
  await asyncio.sleep(within)
  if a.done(): return
  send("stop", a.id)
  tell(a.id, "Nobody answered in time, so your best holds")
  a.set_result(best)

def _his(a, ways=()):
  a.his, a.ways = True, [*ways]
  return a

@on("done")
async def _beside(id, *_):
  """An answer turns nothing while its program waits for something slow beside it, so its agent is asked for it. While another question stands there only his own words do that: they can be an order."""
  if not getattr(a := calls.get(id), "his", False): return
  if late := getattr(a, "late", None): late.cancel()
  await asyncio.sleep(3)
  slow = [b for b in calls.values() if b.program == a.program and not b.done()]
  if a.program not in running or not slow or a.exception(): return
  own = any(isinstance(one, str) and one not in getattr(a, "ways", ()) for one in (a.result() if isinstance(a.result(), list) else [a.result()]))
  if not own and any(getattr(b, "his", False) for b in slow): return
  tell(id, f"He answered: {a.result()}\n{a.program} still waits for {', '.join(b.id for b in slow)}, so nothing acts on it yet. Do now what it asks for, while that runs", "reply")

def _many(*got):
  if back := [one for one in got if one.strip()[-1:] in ("?", "\uff1f")]: raise Refused(f"Nothing is chosen yet, he asks back: {' '.join(back)}\nAnswer him in the question, and choose() again")
  return [*got]

def _one(*got): return _many("".join(got))[0]

def ask(answer_type, message, to=""):
  if me.away and to[:1] == "@" and program.get(): raise Refused(f"{me.away} is asked nothing now. Take it by choose(), which keeps it for him, or leave it out and say so at the end")
  a = furb.ask(answer_type, message, to)
  return _his(a, typing.get_args(answer_type)) if to[:1] == "@" else a

def away(task=""):
  """For a person who goes away or wants to be asked nothing: choose() takes the best answer until he writes again."""
  his = hand.get()[:1] == "@" and hand.get()
  me.away, me.took = his or next((name for name, _ in history[::-1] if name[0] == "@"), "@people"), []
  tell(his or "away", task or "I am away: ask me nothing until I write again", "reply" if task else "")
  return "You are asked nothing until you write again. /decisions has what is taken for you, and takes it back"

@on("say")
def _back(who, *_):
  if not me.away or who.split(" ")[0] not in (me.away, "@people"): return
  me.away, took = "", me.took
  if took: say("I took these without you, and /decisions takes one back:\n" + "\n".join(f"- {one}" for one in took), who.split(" ")[0])
