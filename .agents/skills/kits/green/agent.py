"""green: a command that must stay true while you work."""
async def MINE():  # it goes on after a compact, so it is told again then
  if me.green: yield "# What I keep true, and how each stands now\nkept()"
vars(me).update({"green": {}} | vars(me))  # each command, with why it broke, or "" while it holds

async def green(command: str, keep: bool = True) -> str:
  """Keep a command true, such as the tests of what you change: it must hold now, runs again after each write(), and wakes you when it breaks. So go on with your work and do not run it yourself. keep=False lets it go."""
  if not keep:
    if me.green.pop(command, None) is None: raise Refused(f"`{command}` is not kept. {kept() or 'Nothing is.'}")
    return f"`{command}` is let go."
  if why := _why(await _runs(command)): raise Refused(f"`{command}` does not hold now: {why}")  # in the program that asks, with what it wrote
  me.green[command] = ""
  return f"`{command}` holds, and runs again after each write()."

def kept(): return "Kept true, and run again after each write(): " + "; ".join(f"`{command}` {'breaks' if why else 'holds'}" for command, why in me.green.items()) if me.green else None

_open = {}  # the run of each command after the last write

def _runs(command): return bash(command, timeout=60 * settings["minutes"], ok=None)
def _why(out): return f"exit {out.code}\n{shorten(out, 4000)}" * bool(out.code)  # the code and no refusal: bash() takes exit 1 with no output for a search that found nothing, and `test -f a` proved a file that was not there

@on("done")
async def _wrote(id, value=None, error=None, *_):
  """A run that began before this write says nothing of now, so it is stopped. What a kit writes for itself is no work, and only the calls of an agent and of a person name a program."""
  if id[:5] != "write" or error or not (by := calls[id].program): return
  for old in _open.values(): old.cancel()
  await asyncio.gather(*[_again(command, by) for command in me.green])

async def _again(command, by):
  _open[command] = a = _runs(command)
  try: why = _why(await a)
  except Refused as x: why = str(x)
  if command not in me.green or bool(why) == bool(me.green[command]): return
  me.green[command] = why
  if why: tell("green", f"`{command}` breaks since your last write: {why}", by)  # by is reply12 or, for a command that a person typed, run12, so no model wakes for him
  else: tell("green", f"`{command}` holds again.")

if me.green and not any(kept() in t[1] for t in transcript): tell("green", kept())  # this file runs again when the kit comes back and at each new setting. The past says whether it still holds it, and no note beside it
