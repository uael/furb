"""questions: a person decides on a card with your weights."""
import furb
COMMANDS = {"away": "Work on without asking me, until I write again. Each choice takes its best answer"}
async def MINE():
  if me.away: yield "# Who wants to be asked nothing now\nme.away"
vars(me).update({"away": "", "took": [], "cards": {}} | vars(me))  # cards: the open ones, by their id. A compact takes what stands on a call, and a timer
_timers = {}

def choose(question, options: dict, many=False, his="", within=0, to="@people"):
  """Let a person decide, never in prose, and ask(str, .., "@people") for what he tells in his own words. Await one of your options, or a list with many=True. His own words end your program, so that you read them. Weigh first: {"red": [90, "its pros and cons", "a preview"]}, each in Markdown, where a fence `diff` and ![](shot.png) show. One of 70 or more is taken at once when no other has 70 or it leads by 20, and he can take it back. Not with his="The branch is gone for good", which says why nobody can undo it. With within=3600 your best holds after so many seconds with no answer."""
  rows = [{"value": name, "label": name, "weight": weight, "said": why, "shows": "\n\n".join(more)} for name, (weight, why, *more) in sorted(options.items(), key=lambda one: -one[1][0])]
  top, next_, *_ = [*(row["weight"] for row in rows), 0]
  if me.away and his: raise Refused(f"{me.away} is asked nothing now. Go on without it, and say so at the end")
  if his and within: raise Refused("his is for what nobody can undo, so no silence decides it: leave out within")
  led = bool(me.away or not (many or his) and top >= 70 and (next_ < 70 or top - next_ >= settings["lead"]) and settings["lead"] < 101)
  words = "ask", to, "list[str]" if many else "str", str(question), {"kind": "many" if many else "one", "options": rows, "free": True, "final": his, "led": led, "until": within and loop.time() + within}
  best = [row["value"] for row in rows if row["weight"] >= min(top, 70)] if many else rows[0]["value"]
  if not led:
    return _his((question, to), False, lambda: call(*words, made=lambda *got: _read(options, many, got)), not his and best, words[4]["until"])
  send("stop", send(*words))  # for the log alone
  _takes(question, best)
  got = loop.create_future()
  got.set_result(best)
  return got

def _open(): return {id: card for id, card in me.cards.items() if id in calls and not calls[id].done()}
def _late(id, why):
  if id not in _open(): return
  (question, _), _, best, _ = me.cards.pop(id)
  _takes(question, best)
  send("stop", id)
  tell(id, f"{why}, so your best holds")
  calls[id].set_result(best)
def _takes(question, best):
  if me.away: me.took.append(f"{str(question).splitlines()[0]} **{best if isinstance(best, str) else ', '.join(best)}**")

@on("begin")
async def _waits(*_):
  me.cards = _open()
  for id, (*_, until) in me.cards.items():
    if until and id not in _timers: _timers[id] = loop.call_at(until, _late, id, "Nobody answered in time")

def _his(question, free, begin, best=None, until=0):
  """The same question to a person stands open once."""
  for id, (asked, *_) in _open().items():
    if asked == question: raise Refused("It waits for your answer already" if hand.get() else f"He is asked that already: `await {id}`")
  a = begin()
  me.cards[a.id] = question, free, best, until
  start(_waits)
  return a

@on("done")
async def _beside(id, got=None, error=None, *_):
  """The agent reads his answer and acts on it while its program waits for something slow. Beside another question only his own words do."""
  if id in _timers: _timers.pop(id).cancel()
  if not (card := me.cards.pop(id, 0)) or error: return
  a, ((question, _), free, *_) = calls[id], card
  if me.reply in running and not a.heard: calls[me.reply].since = -20  # nobody awaits it, so it waits for no program
  tell("questions", f"His answer to “{str(question).strip().splitlines()[0]}”: {got}")
  await asyncio.sleep(3)
  slow = [b for b in calls.values() if b.program == a.program and not b.done()]
  if "reply" in a.program and a.program in running and slow and (a.exception() or free or not any(b.id in me.cards for b in slow)): tell(id, f"{a.program} still waits for {', '.join(map(str, slow))}, so do now what he asks for", "reply")

def _read(ways, many, got):
  """His own words end the program, so its agent reads them first."""
  got = [*got] if many else ["".join(got)]
  if own := [one for one in got if one not in ways]: raise Refused("Nothing is chosen. Act on his words first, and choose() again while it is open:\n" + "\n".join(own))
  return got if many else got[0]

def say(text, to="", about=""):
  # no pair of ‘ and ’ is sought: ’ is an apostrophe too
  said = re.sub(r"```.*?(```|$)|`[^`]*`|“[^”]*”|«[^»]*»|(?<!\w)\"[^\"\n]*\"|^ *>[^\n]*", "", str(text).strip(), flags=re.S | re.M)
  if len(said) > 80 and re.search(r"(?s)(\?(?=\W*$|\s)|[？؟])(?!’).{0,80}$", re.split(r"\n\s*\n", said)[-1]) and to[:1] in ("", "@") and program.get() and not (hand.get() or vars(me).get("voice") or _open()):
    raise Refused("Nothing is said yet: a question in prose is no card that he can answer. Ask by choose(), or by await ask(str, 'What happened then?', '@people') for his own words, and say() the rest with no question")
  return below["say"](text, to, about)

def ask(answer_type, message, to=""):
  if me.away and to[:1] == "@" and program.get(): raise Refused(f"{me.away} is asked nothing now. What you may decide goes by choose(), which keeps it for him. What needs his own yes is left out, and said at the end")
  begin = lambda: furb.ask(answer_type, message, to)
  return _his((message, to), answer_type is str, begin) if to[:1] == "@" else begin()

def away(task=""):
  """For a person who goes away or wants no questions: choose() takes the best until he writes again."""
  his = hand.get()[:1] == "@" and hand.get()
  me.away = his or next((name for name, _ in history[::-1] if name[0] == "@"), "@people")
  for id, (_, _, best, _) in _open().items():  # an open card is taken too, but for what nobody can undo
    if best: _late(id, f"{me.away} is away")
  tell(his or "away", task or "I am away: ask me nothing until I write again", "reply" if task else "")
  return "You are asked nothing until you write again. /decisions has what is taken for you, and takes it back"

@on("say")
def _back(who, *_):
  who = who.split(" ")[0]
  if who not in (me.away, "@people") or not me.away: return
  me.away, took, me.took = "", me.took, []
  if took: say("I took these without you, and /decisions takes one back:\n" + "\n".join(f"- {one}" for one in took), who)

sys.modules["choose"] = types.SimpleNamespace(**globals())  # for an open card of 0.5.0
