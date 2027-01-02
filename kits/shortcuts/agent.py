# shortcuts: a person runs a command by !, and what he left for the end of the work comes then
COMMANDS = {"sh": "Run a shell command now, as a message that begins with ! does"}
vars(me).update({"stays": False} | vars(me))  # he stopped the work, so what waits stays until he speaks
_own = {"waits": False}

async def sh(line: str):
  out = await bash(line, ok=None)
  print(f"````\n{out.rstrip()}\n````" if out.strip() else "It wrote nothing", *[f"exit {out.code}"] * bool(out.code), sep="\n")

@on("done")
async def _rests(id, *_):
  """Once nothing runs any more, the first message that waits goes out, and the next one after the work on it."""
  if _own["waits"] or id[:4] == "look": return
  _own["waits"] = True
  try:
    while running: await asyncio.wait([*running.values()])
  finally: _own["waits"] = False
  if not (news or asks or me.stays or "" in held or any((a.program or a.id[:3] == "ask") and not a.done() for a in calls.values())): await call("look", __name__, "next", [])
on("run")(lambda *_: _rests(""))  # a program of his can end with no call, and so with no done

@on("call")
def _stopped(kind, *words): me.stays |= kind == "stop" and words[0] == ""
@on("say")
def _speaks(who, *_): me.stays = me.stays and who[:1] != "@"
